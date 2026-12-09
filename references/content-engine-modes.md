# Content engine modes (detail)

The step-by-step playbooks behind `/socioverse status | intel | ideate | review | produce | schedule | pipeline`. SKILL.md holds the summary; read the mode you are running.

## Mode 1: Status

**Command:** `/socioverse status`

Performs a full account health check.

### Steps:
1. `GET /v1/health` - verify key validity
2. `GET /v1/usage` - 30-day usage stats
3. `GET /v1/keys/verify` - active scopes
4. `GET /v1/instagram/accounts` - connected accounts
5. `GET /v1/competitors` - tracked competitors count
6. `GET /v1/automations` - active automations count
7. `GET /v1/leads/summary` - total leads (`data.total`)

### Output:
Present a dashboard table:
```
┌─────────────────────────────────────────┐
│ SOCIOVERSE STATUS                       │
├─────────────────────────────────────────┤
│ API Key:      sk_live_ab12...  ✓ Active │
│ Scopes:       21/21 enabled            │
│ Plan:         Growth                    │
│ Rate:         58/60 remaining          │
│ Daily:        847/1000 remaining       │
├─────────────────────────────────────────┤
│ IG Accounts:  2 connected              │
│ Competitors:  5 tracked                │
│ Automations:  3 active                 │
│ Leads:        127 total                │
│ Posts queued:  12 scheduled            │
└─────────────────────────────────────────┘
```

---

## Mode 2: Intel

**Command:** `/socioverse intel [--analyze-count N] [--competitors ID1,ID2]`

Builds an intelligence brief from competitor data and knowledge base.

### Parameters:
| Flag | Default | Description |
|------|---------|-------------|
| `--analyze-count` | 6 | Number of top posts to deep-analyze |
| `--competitors` | all | Specific competitor IDs (comma-sep) |
| `--skip-scrape` | false | Use existing scraped posts only |

### Steps:

#### Step 1: Pull Knowledge Context
```
GET /v1/knowledge
```
Read all knowledge documents to understand the user's brand voice, audience, and positioning. This context informs all downstream generation.

#### Step 2: Scrape Competitors (async)
```
POST /v1/competitors/scrape
{ "max_reels_per_competitor": 12, "post_types": ["reel", "carousel", "image"] }
```
`max_reels_per_competitor` is capped at 50 by the worker. If `--competitors` is specified, add `"settings": { "competitor_ids": [...] }` (a top-level `competitor_ids` is ignored and every active competitor is scraped).

Response includes `data.pipeline_run_id` (proxied routes wrap the function's output as `{ success, data, meta }`). The scrape runs asynchronously - the response returns BEFORE the posts are queryable. Do not try to read scraped-posts immediately.

#### Step 3: Wait for the scrape run to finish, then read posts

Poll the pipeline run until terminal:
```
GET /v1/content-studio/pipeline-runs/{pipeline_run_id}
```
Response includes:
- `status`: `queued | running | completed | partial | failed | cancelled`
- `is_terminal`: `true` only when status is completed/failed/cancelled. A `partial` run (finished with some failures) keeps `is_terminal: false`, so also stop polling on `status: "partial"`
- `items_processed`, `items_failed`: scrape progress
- `posts_attached`: count of scraped_posts created by this run

Poll every 3-5s until `is_terminal: true` or `status: "partial"`. Typical scrape runs complete in 30-90s depending on batch size.

Then fetch the actual posts:
```
GET /v1/content-studio/scraped-posts?pipeline_run_id={pipeline_run_id}&limit=50
```
Or all unprocessed posts across runs:
```
GET /v1/content-studio/scraped-posts?status=unprocessed&limit=50
```

Sort by engagement (response is already ordered by `created_at desc`; sort client-side by `views_count + likes_count*3 + comments_count*5` for engagement-weighted ranking).

**scraped_posts response schema:**
```json
{
  "id": "uuid",
  "competitor_id": "uuid",
  "ig_username": "handle",
  "ig_post_id": "DYrrccWCqNR",
  "post_url": "https://www.instagram.com/reel/DYrrccWCqNR/",
  "shortcode": "DYrrccWCqNR",
  "post_type": "reel | image | carousel",
  "caption": "...",
  "views_count": 50000,
  "likes_count": 3200,
  "comments_count": 124,
  "thumbnail_url": "https://...",
  "permanent_thumbnail_url": "https://cdn.socioverse.io/...",
  "video_url": "https://...",
  "image_urls": ["...", "..."] ,
  "carousel_count": 5,
  "is_ad": false,
  "is_paid_partnership": false,
  "is_affiliate": false,
  "outlier_score": 2.4,
  "status": "unprocessed | analyzing | analyzed | failed",
  "posted_at": "2026-03-07T20:00:00Z",
  "created_at": "2026-03-07T22:00:00Z",
  "transcript": "Verbatim spoken + on-screen text",
  "transcript_status": "pending | available | unavailable | failed",
  "transcribed_at": "..."
}
```
**Field-naming gotcha:** counts are `views_count`, `likes_count`, `comments_count` (with the `s`) - NOT `view_count` / `like_count` / `comment_count`. Instagram does NOT expose share or save counts to third-party scrapers, so there is no `shares_count` or `saves_count`. The `shortcode` field is derived server-side from `post_url`.

**Ranking:** prefer `outlier_score` (the over-performance signal vs. the creator's own baseline, observed range ~0.10-5.42) over raw `views_count`. View counts can lag or read 0 on freshly scraped reels depending on the upstream scraper payload; `outlier_score`, `likes_count`, and `comments_count` are reliable. Sort top posts by `outlier_score` desc.

The transcript appears once the reel has been analyzed via `POST /v1/videos/analyze`. Use the transcript verbatim when building intelligence briefs - it's the actual hook delivery and word-for-word framing the competitor used, which is more replicable than a paraphrased summary. For image/carousel posts, transcript is always null (status stays `pending`).

#### Step 4: Analyze Top Posts
For each of the top `--analyze-count` posts:
```
POST /v1/videos/analyze
{ "scraped_post_id": "{id}" }
```
This produces **structural "Emotional DNA"** of the post (not a transcript). The verbatim transcript - the literal words spoken / shown - lives separately on `scraped_posts.transcript` and is written as a side-effect of the same call.

So after analyze you have two complementary artifacts per reel:
- `scraped_posts.transcript` - what was said, word for word
- `analyzed_reels.analysis` - why it works (hook formula, psychological mechanism, structural blueprint, etc.)

**How transcription is triggered (important):** transcription is NOT automatic on scrape and there is NO separate `/transcribe` endpoint. It happens *only* as a side-effect of `POST /v1/videos/analyze` on a reel. Freshly scraped reels stay `transcript_status:"pending"` with empty `transcript` until you analyze them. Flow: `scrape` → poll `pipeline-runs` → `videos/analyze` each reel → re-read `scraped-posts`, now `transcript_status:"available"`. If analyze fails (e.g. transient Gemini overload), the post is left analyzable again - just re-call `videos/analyze`; the gateway now surfaces the real underlying error (e.g. `Gemini API error: 503`) instead of a generic message.

#### Step 5: Generate Intelligence Brief
```
GET /v1/content-studio/analyzed-posts?limit=20
```

**analyzed-posts response schema:**
```json
{
  "id": "uuid",
  "scraped_post_id": "uuid",
  "raw_idea": "Abstract reusable template (e.g. 'Public failure reframed as proof of expertise')",
  "analysis": {
    "emotional_core": "Relatable struggle - validation",
    "psychological_mechanism": "Loss aversion via missed-opportunity framing",
    "metaphor_meaning": "none",
    "structural_blueprint": "Hook → contradiction → reveal → CTA",
    "hook_formula": "Bold counterclaim + proof tease",
    "transformation_arc": "Viewer starts believing X, ends believing Y",
    "emotional_journey": "inadequacy → recognition → hope → motivation",
    "replication_guide": "Apply hook structure to your niche",
    "non_negotiable_elements": "Vulnerability + concrete proof",
    "visual_elements": "Direct-to-camera, natural light",
    "audio_elements": "Conversational pacing, no music",
    "tone": "..."
  },
  "metadata": { "topic": "Marketing", "tags": ["hooks"], "audience": "Solo founders", "multimodal_analysis": true, "post_type": "reel" },
  "status": "unprocessed | refining | refined | processed | failed",
  "source_type": "reel | image | carousel | scheduled",
  "scheduled_post_id": null,
  "created_at": "...",
  "processed_at": null
}
```
`metadata` is only returned by `GET /v1/content-studio/analyzed-posts/{id}`; the list omits it. `source_type: "scheduled"` rows are auto-analyses of your own scheduled posts made during caption generation.
**Note:** `analysis` is returned as a JSON object directly (not a stringified blob). For image/carousel posts, sub-keys shift slightly: `visual_composition`, `color_psychology`, `slide_narrative_arc`, `swipe_triggers`, `information_architecture` may appear instead of `audio_elements`. Status meanings: `unprocessed` = analysis ready but no idea generated yet; `refined` = idea was generated from this analysis.

Synthesize into an intelligence brief:

```markdown
# Intelligence Brief - {date}

## Top Performing Hooks
1. [hook] - why it works
2. [hook] - why it works
3. [hook] - why it works

## Format Patterns
- Reels: [what's working]
- Carousels: [what's working]
- Static: [what's working]

## Emotional Triggers
- [trigger 1]: engagement level
- [trigger 2]: engagement level

## Content Gaps (opportunities)
- [gap 1]
- [gap 2]

## Recommended Angles for This Week
- [angle 1]
- [angle 2]
- [angle 3]
```

#### Step 6: Store Brief
Save intelligence brief to IdeaPad for reference:
```
POST /v1/ideapad/notes/create
{ "title": "Intel Brief - {date}", "body": "{brief}", "tags": ["intel", "weekly"], "color": "blue" }
```

### Output:
Display the intelligence brief and confirm it's saved to IdeaPad.

---

## Mode 3: Ideate

**Command:** `/socioverse ideate [--topic TOPIC] [--count N] [--from-intel] [--platform PLATFORM] [--goal GOAL]`

Generates content ideas and pushes them to IdeaPad for user review.

### Parameters:
| Flag | Default | Description |
|------|---------|-------------|
| `--topic` | from intel/knowledge | Specific topic to ideate around |
| `--count` | 10 | Number of ideas to generate |
| `--from-intel` | true | Use latest intelligence brief as context |
| `--platform` | instagram | Target platform |
| `--goal` | general | awareness, engagement, conversion, general |
| `--use-api-gen` | false | Use Socioverse's built-in idea generator |

### Steps:

#### Step 1: Gather Context

**From Knowledge Base:**
```
GET /v1/knowledge
```
Extract brand pillars, voice guidelines, audience profile, and positioning.

**From Intelligence (if --from-intel):**
```
GET /v1/ideapad/notes?tag=intel&limit=1
```
Pull latest intelligence brief for trend context.

**From Instagram Insights:**
```
GET /v1/instagram/insights
```
Pull recent performance data - what formats/times performed best.

**From Studio (avoid repeats):**
```
GET /v1/content-studio/ideas?status=approved&limit=20
```
Check recent approved ideas to avoid duplication.

#### Step 2: Generate Ideas

**Option A - AI-native generation (default):**
Use the gathered context to generate ideas following this framework:

| # | Format | Hook (first line) | Angle/Message | Pillar | Expected Impact |
|---|--------|-------------------|---------------|--------|-----------------|
| 1 | Reel | [hook] | [angle] | [pillar] | High/Med/Low |

**Content Mix:**
- 4 educational (teach something actionable)
- 3 personal/story (founder journey, behind-the-scenes)
- 2 engagement-bait (polls, questions, hot takes)
- 1 promotional (product, offer, CTA)

**Hook Rules:**
- Pattern interrupt OR bold claim OR curiosity gap
- Never generic ("5 tips for..." is banned)
- First line must earn the second line
- Reference specific numbers, names, or situations

**Option B - Socioverse API generation (--use-api-gen):**
```
POST /v1/ideas/generate
{ "user_topic": "{topic}", "batch_size": {count} }
```
Or from analyzed posts:
```
POST /v1/ideas/generate
{ "analyzed_reel_ids": [...], "batch_size": {count} }
```

#### Step 3: Push to IdeaPad

For EACH generated idea:
```
POST /v1/ideapad/notes/create
{
  "title": "{hook}",
  "body": "For Reels/Videos:\n**Pillar:** {pillar} | **Format:** {format}\n\n**Hook:** {hook_line}\n\n**Script:** {script_or_talking_points_and_flow}\n\n**Caption:** {caption}\n\nFor Carousels:\n**Pillar:** {pillar} | **Format:** {format}\n\n**Hook:** {hook_line}\n\n**Slides:**\n1. {slide_1}\n2. {slide_2}\n\n**Caption:** {caption}",
  "tags": ["{format}", "{pillar}", "batch-{date}"],
  "color": "{color based on format: reel=purple, carousel=green, static=yellow}",
  "post_type": "{format}",
  "source": "skill"
}
```

#### Step 4: AI-Expand Top Ideas (optional)

For the top 3 flagged ideas, expand them using Socioverse AI:
```
POST /v1/ideapad/expand
{ "note_id": "{id}" }
```
This adds detailed concept breakdown, suggested visuals, and script outline.

### Output:
Display the idea table with all 10 ideas. Confirm pushed to IdeaPad. Tell user:
> "{count} ideas pushed to your IdeaPad. Open Socioverse → IdeaPad to expand them with AI, then either Schedule them on the calendar or Push the best ones to your content pipeline. Run `/socioverse review` to see them grouped by stage."

---

## Mode 4: Review

**Command:** `/socioverse review [--status STATUS] [--iterate]`

Pulls the current state of IdeaPad and shows ideas grouped by **journey stage**.

> **Unified ideas model (v1.5):** IdeaPad notes and Studio "Idea Inbox" ideas now live in ONE
> table (`content_ideas`), distinguished by `origin` (`manual`/`skill` = IdeaPad, `competitor` = Inbox).
> The two API surfaces are origin-filtered VIEWS of the same store — `/v1/ideapad/notes` returns
> manual/skill, `/v1/content-studio/ideas` returns competitor. Both keep their existing request/response
> shapes (the gateway maps the unified `stage` to the old `status` words), so your existing calls are
> unchanged.
>
> IdeaPad note stages (via `/v1/ideapad/notes`, mapped from the unified `stage`):
> - `draft` — captured, not yet expanded
> - `expanded` — AI-enriched (`ai_expanded` populated)
> - **planned** — a `content_calendar` slot references it (derived, not a stored status)
> - `pushed` — advanced toward production (unified stage = `approved`/`scripted`/`produced`)
>
> So "advancing" an idea = either **plan it on the calendar** (`POST /v1/calendar/plan` with
> `content_idea_id`) or **PATCH its status to `pushed`** (`PATCH /v1/ideapad/notes/:id`
> `{ "status": "pushed" }`). The old `POST /v1/ideapad/push-to-pipeline` is **RETIRED (410 Gone)** —
> there is no longer a separate pipeline to push into.

### Parameters:
| Flag | Default | Description |
|------|---------|-------------|
| `--status` | all | Filter: draft, expanded, pushed |
| `--iterate` | false | Iterate on expanded ideas (expand further, refine) |
| `--batch` | latest | Which batch to review (date or "all") |

### Steps:

#### Step 1: Pull IdeaPad State
```
GET /v1/ideapad/notes?limit=100
```
Derive each note's stage: `pushed` (has `pushed_idea_id`) > `expanded` (has `ai_expanded`) > `draft`.
To detect **planned** notes, cross-reference `GET /v1/calendar?from=...&to=...` and match `ideapad_note_id`.

#### Step 2: Display Review Dashboard

```
┌─────────────────────────────────────────────────┐
│ IDEAPAD REVIEW - Batch 2026-05-17               │
├─────────────────────────────────────────────────┤
│ 🚀 Pushed (4)  → ready for scripts              │
│   1. "I automated my entire..." [Reel]          │
│   2. "Stop posting at 9am..." [Carousel]        │
│   3. "My client fired me..." [Reel]             │
│   4. "The $0 tool that..." [Reel]               │
├─────────────────────────────────────────────────┤
│ 📅 Planned on calendar (2)                       │
│   5. "AI will replace..." [Reel] · Jun 28        │
│   6. "Here's my morning..." [Static] · Jul 2     │
├─────────────────────────────────────────────────┤
│ ✨ Expanded — ready to act (1)                   │
│   7. "Unpopular opinion..." [Carousel]          │
├─────────────────────────────────────────────────┤
│ 📝 Draft (3)                                     │
│   8. "I spent 47 hours..." [Reel]               │
│   9. "Your competitors..." [Carousel]           │
│  10. "The real reason..." [Reel]                │
└─────────────────────────────────────────────────┘
```

#### Step 3: Iterate on Expanded ideas (if --iterate)

For each expanded idea, use AI chat to expand further:
```
POST /v1/ideapad/chat
{
  "note_id": "{id}",
  "messages": [
    { "role": "user", "content": "Expand this into a full content brief with: 1) Opening hook delivery (first 3 seconds), 2) Core message structure, 3) CTA strategy, 4) Visual/format notes" }
  ]
}
```

Update the note with the expanded brief:
```
PATCH /v1/ideapad/notes/{id}
{ "body": "{original + expanded brief}" }
```

### Output:
Display review dashboard. If `--iterate`, show expanded briefs. Prompt:
> "Ready to produce? Run `/socioverse produce` to generate scripts and push to Content Bank."

---

## Mode 5: Produce

**Command:** `/socioverse produce [--ideas ID1,ID2] [--format FORMAT] [--push-to-bank]`

Takes selected ideas and produces full content - scripts, carousels (HTML→PNG), captions (short+long) - then pushes to Content Bank.

### Parameters:
| Flag | Default | Description |
|------|---------|-------------|
| `--ideas` | all expanded | Specific idea IDs to produce |
| `--format` | auto | Force format: reel, carousel, static |
| `--push-to-bank` | true | Auto-push to Content Bank |
| `--generate-caption` | true | Auto-generate captions via /write-caption logic |
| `--collection` | auto | Content Bank collection to push to |
| `--carousel-style` | socioverse-violet | Style preset for carousels |

### Steps:

#### Step 1: Load Ideas to Produce
```
GET /v1/ideapad/notes?status=expanded
```
(IdeaPad has no `approved` status — produce from expanded notes, or pass `--ideas` to target specific ones.)
Or if `--ideas` specified, fetch each:
```
GET /v1/ideapad/notes/{id}
```
Response includes `ai_expanded` field with full concept breakdown.

#### Step 2: Load Context for Production
```
GET /v1/knowledge
```
Pull brand voice, style guidelines, and audience context. This informs caption tone, carousel copy density, and script hooks.

#### Step 3: Create Collection for This Batch
```
POST /v1/content-bank/collections/create
{ "name": "Week of {date}", "description": "Produced batch from {date} pipeline run", "color": "#7c3aed" }
```

#### Step 4: Produce Each Idea

**For Reels:**

Advance the idea (unified model — no separate pipeline push). The idea id IS the script's idea_id:
```
PATCH /v1/ideapad/notes/{id}
{ "status": "pushed" }
```
(For a competitor-origin idea use `PATCH /v1/content-studio/ideas/{id} { "status": "approved" }`.)

Then generate script:
```
POST /v1/scripts/generate
{ "idea_id": "{idea_id}", "user_custom_idea": "{expanded brief from ai_expanded}" }
```
Response: `{ "success": true, "data": { "success": true, "script_id": "uuid", "revision_number": 1, "provider": "gemini" } }`. The idea must be at stage `approved` or `scripted`.

Script output includes: hook, scene breakdown, voiceover text, text overlays, CTA, and timing.

---

**For Carousels (integrated /social-media-carousel workflow):**

Build a full carousel using these production rules:

**Structure (7-slide framework):**
1. Cover slide: Hook from the idea (pattern interrupt or bold claim)
2. Slide 2-5: Content slides (1 key point per slide)
3. Slide 6: Summary/recap
4. Slide 7: CTA slide

**Design Rules:**
- Dimensions: 1080x1350px (4:5 ratio for Instagram/LinkedIn)
- MANDATORY: Alternate light/dark slides throughout
- Max 30-40 words per content slide
- Gradient palette rotation between slides
- Brand logo on every slide (bottom-right, semi-transparent)
- Font pairing: Bold sans-serif heading + regular body

**Style Presets:**
| Preset | Colors | Use for |
|--------|--------|---------|
| socioverse-violet | Purple gradients, white text | Default/product |
| gradient | Multi-color shifting gradients | Educational |
| pink-flow | Pink/coral, soft shadows | Story/personal |
| dark-mode | Near-black, neon accents | Technical |
| clean-white | White bg, bold black text | Minimalist |

**Production Steps:**
1. Generate slide content from idea's `hookline`, `bullets`, and `details`
2. Create HTML files per slide using CSS variables for theming
3. Screenshot each HTML to PNG (1080x1350) using Chrome DevTools or Playwright
4. Upload PNGs to get public media URLs

**Slide HTML template structure:**
```html
<div class="slide" style="width:1080px;height:1350px;...">
  <div class="content">
    <h1>{heading}</h1>
    <p>{body}</p>
  </div>
  <img class="logo" src="{brand_logo}" />
  <span class="slide-number">{n}/{total}</span>
</div>
```

---

**For Static Posts:**

Generate visual direction + caption-focused content.

---

#### Step 5: Generate Captions (integrated /write-caption workflow)

For EACH produced piece, generate two caption variants:

**Caption Generation Rules (voice-native):**
- Authentic, first person, no corporate speak
- Never start with "I'm excited to share" or "So..."
- Failures are content - vulnerability > polish
- CTA must feel natural, not forced

**Variant 1 - SHORT (50-100 words):**
- Punchy opener (hook from the content)
- 2-3 lines of value
- Soft CTA or question
- 3-5 relevant hashtags

**Variant 2 - LONG (150-250 words):**
- Hook line (earns the scroll-stop)
- Story/context (why this matters)
- Core value delivery (the meat)
- CTA with clear next step
- Line breaks for readability
- 10-15 hashtags

**For carousel captions specifically:**
- Reference "swipe" or slide count
- Tease what's on the last slide
- Ask which slide resonated most

**Using Socioverse API for caption generation:**
If the content is already scheduled:
```
POST /v1/captions/generate
{ "scheduled_post_id": "{id}" }
```
Response: `{ "success": true, "data": { "success": true, "caption": "... #contentcreator #reels", "video_analysis": { "suggested_hashtags": [...] } } }`. Hashtags are inside the `caption` text; there is no separate `hashtags` field.

Or generate manually using knowledge base context and write-caption rules above.

#### Step 6: Push to Content Bank

For each produced content piece:
```
POST /v1/content-bank/create
{
  "media_type": "{reel|carousel|image}",
  "media_url": "{url - rendered video/first carousel slide}",
  "caption_draft": "{long caption variant}",
  "tags": ["{pillar}", "{format}", "batch-{date}"],
  "collection_id": "{collection_id from step 3}",
  "thumbnail_url": "{thumbnail/cover slide URL}",
  "notes": "SHORT CAPTION:\n{short variant}\n\n---\nFULL SCRIPT/BRIEF:\n{script or slide content}"
}
```

The API stores one `media_url` per item. Multi-slide carousel media can only be added in the app.

#### Step 7: Tag produced ideas

IdeaPad status is journey-based (draft/expanded/pushed) — don't invent a `produced` status. Mark
produced ideas with a tag instead, so they stay filterable without breaking the lifecycle model:
```
PATCH /v1/ideapad/notes/{id}
{ "tags": [...existing, "produced"] }
```

### Output:
Display production summary table:
```
┌─────────────────────────────────────────────────────────────────┐
│ PRODUCTION COMPLETE                                              │
├─────────────────────────────────────────────────────────────────┤
│ # │ Idea                      │ Format   │ Slides │ Status      │
│ 1 │ "I automated my..."       │ Reel     │ -      │ ✓ In Bank   │
│ 2 │ "Stop posting at 9am..."  │ Carousel │ 7      │ ✓ In Bank   │
│ 3 │ "My client fired me..."   │ Reel     │ -      │ ✓ In Bank   │
│ 4 │ "The $0 tool that..."     │ Carousel │ 8      │ ✓ In Bank   │
├─────────────────────────────────────────────────────────────────┤
│ Content Bank: 4 items added to "Week of 2026-05-19"            │
│ Captions: 8 variants generated (4 short + 4 long)              │
│ Carousel PNGs: 15 slides rendered                               │
└─────────────────────────────────────────────────────────────────┘
```

Prompt:
> "Content ready in your Content Bank. Run `/socioverse schedule` to distribute across the week."

---

## Mode 6: Schedule

**Command:** `/socioverse schedule [--week DATE] [--times SLOTS] [--accounts ACCT] [--from-bank COLLECTION]`

Pulls content from Content Bank and schedules across the week.

### Parameters:
| Flag | Default | Description |
|------|---------|-------------|
| `--week` | next Monday | Target week (YYYY-MM-DD) |
| `--times` | 9:00,12:00,18:00 IST | Posting time slots |
| `--accounts` | all connected | Specific IG account IDs |
| `--from-bank` | latest collection | Collection ID or "unscheduled" |
| `--priority` | reels-first | Ordering: reels-first, carousels-first, mixed |

### Steps:

#### Step 1: Get Connected Accounts
```
GET /v1/instagram/accounts
```
Account fields: the handle is `ig_username` (there is NO `username` / `handle` / `account_username` / `name` field - match on `ig_username`). Connection state is `connection_status` ("active" / etc.), and `is_active` is a derived boolean (`connection_status === "active"`). Use the `id` field as `instagram_account_id` elsewhere.

#### Step 2: Pull Content from Bank
```
GET /v1/content-bank?collection_id={id}&status=unused
```
Or get all unscheduled:
```
GET /v1/content-bank?status=unused&limit=100
```

#### Step 3: Get Existing Schedule (avoid conflicts)
```
GET /v1/posts/scheduled
```
Map existing scheduled slots to avoid double-booking.

#### Step 4: Build Schedule Grid

Default posting times (IST, converted to UTC):
- Morning: 09:00 IST (03:30 UTC)
- Midday: 12:00 IST (06:30 UTC)
- Evening: 18:00 IST (12:30 UTC)

Distribution rules:
- Reels get prime slots (morning + evening)
- Carousels get midday slots
- Max 2 posts per day per account
- Interleave accounts if multiple connected
- Weekends get 1 post/day max

#### Step 5: Schedule Each Post
For each content item matched to a slot:
```
POST /v1/posts/schedule
{
  "caption": "{caption from content bank item}",
  "scheduled_at": "{ISO 8601 UTC timestamp}",
  "instagram_account_id": "{account_id}",
  "media_url": "{media_url from content bank}",
  "media_type": "{reel|image|story}",
  "thumbnail_url": "{public https JPEG, reels only}",
  "use_as_cover": true
}
```
`media_type` accepts: `reel`, `image`, `carousel`, or `story`, but a `carousel` scheduled here fails at publish (this endpoint creates no slide children): schedule carousels from the app. `thumbnail_url` becomes the Instagram reel cover only with `use_as_cover: true`. For `story`, omit/leave caption empty — stories do not display feed captions.

##### Trial Reels
A reel can go out as an Instagram Trial Reel (shown to non-followers first). Add to the schedule body:
```
  "trial": true,
  "graduation_strategy": "SS_PERFORMANCE",   // or "MANUAL"
  "duration_seconds": 42                       // optional, checked against 3 s - 15 min
```
- `SS_PERFORMANCE` (default): Instagram shares it with followers automatically if it performs with non-followers.
- `MANUAL`: it stays a trial until the owner shares it from the Instagram app.
- Reels only: `trial` with any other `media_type`, or `graduation_strategy` without `trial: true`, returns 400 INVALID_REQUEST.
- Needs a public professional (Business or Creator) account; Instagram may hold the feature back from some accounts. If Instagram refuses, the post fails with a plain message in `error_message`; schedule it again with `trial` off to post normally (in the app: open the post, turn Trial Reel off, press Retry). Errors that are not about the trial (bad URL, rate limit) keep Instagram's own message.
- `GET /v1/posts/scheduled` returns `is_trial` and `trial_graduation_strategy`; `/v1/posts/publish` uses the setting stored at schedule time.
- The agent tool `schedule_post` takes the same `trial`, `graduation_strategy` and `duration_seconds` arguments.

##### Posting Stories (v1)
Stories use a dedicated endpoint that pulls from the same scheduled_posts → create-instagram-container → publish-instagram-reel pipeline.

```
POST /v1/stories/post
{
  "instagram_account_id": "{account_id}",
  "image_url": "{publicly reachable JPEG/PNG, ideally 1080x1920 9:16}",
  "scheduled_at": "{ISO 8601 UTC, OR omit to publish ASAP}",
  "content_bank_item_id": "{optional, links the story back to its bank source}"
}
```
- Stories expire 24h after publish (Meta).
- v1 limitations (Meta API): no stickers, link sticker, polls, music, mention sticker, or carousel stories. Only static image. Add stickers/links manually if needed.
- Quota: 100 published API posts per IG account per 24h, shared across feed posts + reels + stories.

```
GET /v1/stories
```
Returns the workspace's stories newest first (paged: `limit` default 20, max 50; optional `status` filter).

#### Step 6: Update Content Bank Status
```
PATCH /v1/content-bank/{id}
{ "status": "scheduled" }
```

### Output:
Display the schedule grid:
```
┌──────────────────────────────────────────────────────────┐
│ SCHEDULE - Week of 2026-05-19                            │
├──────────────────────────────────────────────────────────┤
│ Mon 09:00 IST │ @personal   │ Reel: "I automated..."  ✓ │
│ Mon 18:00 IST │ @socioverse │ Reel: "The $0 tool..."  ✓ │
│ Tue 09:00 IST │ @personal   │ Reel: "My client..."    ✓ │
│ Tue 12:00 IST │ @socioverse │ Carousel: "Stop post.." ✓ │
│ Wed 09:00 IST │ @personal   │ Reel: "47 hours..."     ✓ │
│ ...                                                      │
├──────────────────────────────────────────────────────────┤
│ Total: 9 posts scheduled across 2 accounts               │
└──────────────────────────────────────────────────────────┘
```

---

## Mode 7: Pipeline (Full Orchestration)

**Command:** `/socioverse pipeline [--week DATE] [--analyze-count N] [--idea-count N] [--auto]`

Runs the complete content lifecycle end-to-end with strategic pause points.

### Parameters:
| Flag | Default | Description |
|------|---------|-------------|
| `--week` | next Monday | Target week |
| `--analyze-count` | 6 | Posts to deep-analyze |
| `--idea-count` | 10 | Ideas to generate |
| `--auto` | false | Skip pauses (fully autonomous) |
| `--resume` | - | Resume from: review, produce, schedule |

### Full Pipeline Flow:

```
┌─────────────────────────────────────────────────────────────┐
│                    SOCIOVERSE PIPELINE                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐              │
│  │ KNOWLEDGE│───▶│  INTEL   │───▶│  IDEATE  │              │
│  │   BASE   │    │ Scrape + │    │ Generate │              │
│  │          │    │ Analyze  │    │ + Push   │              │
│  └──────────┘    └──────────┘    └──────────┘              │
│                                        │                     │
│                                        ▼                     │
│                                  ┌──────────┐               │
│                                  │ IDEAPAD  │               │
│                                  │ User     │               │
│                                  │ Reviews  │  ◀── PAUSE 1  │
│                                  └──────────┘               │
│                                        │                     │
│                                        ▼                     │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐              │
│  │ SCHEDULE │◀───│ CONTENT  │◀───│ PRODUCE  │              │
│  │ Distribute│   │   BANK   │    │ Scripts  │              │
│  │ + Post   │    │  Store   │    │ + Media  │              │
│  └──────────┘    └──────────┘    └──────────┘              │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Execution:

**Phase 1 - Intelligence (auto):**
Runs `/socioverse intel --analyze-count {N}` internally.

**Phase 2 - Ideation (auto → PAUSE):**
Runs `/socioverse ideate --from-intel --count {N}` internally.

**⏸ PAUSE 1** (unless `--auto`):
> "Ideas pushed to IdeaPad. Expand them and plan on the calendar or push to your pipeline in the Socioverse UI. Then: `/socioverse pipeline --resume review`"

**Phase 3 - Review + Iterate (auto):**
Runs `/socioverse review --iterate` internally. Expands the latest ideas.

**Phase 4 - Production (auto):**
Runs `/socioverse produce --push-to-bank` internally.

**Phase 5 - Scheduling (auto):**
Runs `/socioverse schedule --week {date} --from-bank {collection}` internally.

### Auto Mode (--auto):
Skips pause. Uses AI judgment to auto-approve top-scoring ideas (top 60% by expected impact). Produces and schedules without human review. Good for established accounts with consistent content pillars.

---
