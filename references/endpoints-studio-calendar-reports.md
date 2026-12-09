# Studio, Calendar and Reports

## App-wide routes: Studio

<!-- BEGIN GENERATED: app-routes studio (npm run skill:refs) -->
| Method | Path | Scope | Member permission | Idempotency-Key | MCP tool | What it does |
|---|---|---|---|---|---|---|
| GET | `/v1/content-studio/summary` | content_studio | member |  | `get_content_studio_summary` | Competitors, scraped and analysed posts, ideas by stage, scripts by status and recent pipeline runs. |
| POST | `/v1/competitors` | competitors | studio.edit |  |  | Track an Instagram account. Subject to the plan's competitor limit. Input: body: **ig_username**, display_name, notes, scrape_frequency. |
| GET | `/v1/competitors/:id` | competitors | member |  | `get_competitor` | One tracked competitor with scrape history counts. |
| PATCH | `/v1/competitors/:id` | competitors | studio.edit |  |  | Pause, resume, relabel or change schedule. Input: body: is_active, display_name, notes, scrape_frequency. |
| DELETE | `/v1/competitors/:id` | competitors | studio.edit |  |  | Stop tracking. Scraped posts already stored stay. |
| GET | `/v1/content-studio/ai-settings` | studio_settings | member |  | `get_content_ai_settings` | Creator preferences for generation: tone, language, hooks, adaptation mode and learned patterns. Provider and model routing are not part of this. |
| PATCH | `/v1/content-studio/ai-settings` | studio_settings | studio.edit |  |  | Change generation preferences. Input: body: custom_instructions, tone_preferences, avoid_topics, preferred_hooks, output_mode, output_language, use_own_ideas, copy_level. |
| GET | `/v1/content-studio/feedback/summary` | studio_settings | member |  | `get_generation_feedback_summary` | Ratings and feedback on generated ideas and scripts over a window. Input: query: days. |
| PATCH | `/v1/scripts/:id` | scripts | studio.edit |  |  | Edit the script text or move it through its lifecycle. Editing the content increments revision_number. Input: body: script_content, status, script_format, estimated_duration_seconds. |
| DELETE | `/v1/scripts/:id` | scripts | studio.edit |  |  | Delete a script. The idea it came from stays. |
<!-- END GENERATED -->

## App-wide routes: Calendar

<!-- BEGIN GENERATED: app-routes calendar (npm run skill:refs) -->
_No app-wide routes in this product._
<!-- END GENERATED -->

## App-wide routes: Reports

<!-- BEGIN GENERATED: app-routes reports (npm run skill:refs) -->
| Method | Path | Scope | Member permission | Idempotency-Key | MCP tool | What it does |
|---|---|---|---|---|---|---|
| GET | `/v1/reports/overview` | reports | reports.view |  | `get_reports_overview` | Messages, automations, accounts, follower change, media published and new leads for a range of at most 90 days. Optional instagram_account_id narrows to one account. Input: query: **from**, **to**, instagram_account_id. |
| GET | `/v1/reports/audience` | reports | reports.view |  | `get_audience_report` | Daily follower snapshots per connected account for a range of at most 90 days. Optional instagram_account_id narrows to one account. Input: query: **from**, **to**, instagram_account_id. |
| GET | `/v1/reports/media` | reports | reports.view |  | `get_media_report` | Posts, likes, comments, type mix and top posts from the Instagram media cache for a range of at most 90 days. Optional instagram_account_id narrows to one account. Input: query: **from**, **to**, instagram_account_id. |
| GET | `/v1/reports/automation` | reports | reports.view |  | `get_automation_report` | Daily DMs sent and failed, top automations, V2 run outcomes and sequence enrolments for a range of at most 90 days. Optional instagram_account_id narrows to one account. Input: query: **from**, **to**, instagram_account_id. |
<!-- END GENERATED -->

## Studio (Direct Access)

For power users who want granular control over the content pipeline:

### Browse scraped posts:
```
GET /v1/content-studio/scraped-posts?post_type=reel&status=unprocessed&competitor_id={id}&pipeline_run_id={run_id}&transcript_status=available
GET /v1/content-studio/scraped-posts/{id}
```
Supported filters: `post_type` (reel/image/carousel), `status` (unprocessed/analyzing/analyzed/failed), `competitor_id`, `pipeline_run_id` (matches the scrape_batch_id from the scrape run), `transcript_status` (pending/available/unavailable/failed). Full response schema is in `content-engine-modes.md`, Mode 2 Step 3.

### Delete scraped posts (hard delete):
```
DELETE /v1/content-studio/scraped-posts/{id}                 # one post
DELETE /v1/content-studio/scraped-posts?competitor_id={id}   # filtered bulk (same filters as GET)
DELETE /v1/content-studio/scraped-posts?all=true             # purge ALL scraped posts for the tenant
```
Bulk delete mirrors the GET filters. An unfiltered request without `?all=true` returns 400 to prevent accidental wipes. Returns `{ deleted: true, count: N }`.

### Poll async pipeline runs:
```
GET /v1/content-studio/pipeline-runs?pipeline_type=scrape&status=running
GET /v1/content-studio/pipeline-runs/{id}
```
`POST /v1/competitors/scrape` and `POST /v1/content-studio/run-pipeline` are async and return `data.pipeline_run_id`. Poll the `:id` endpoint every 3-5s until `is_terminal: true` or `status: "partial"` (finished with some failures; `is_terminal` stays false), then read the results from scraped-posts / analyzed-posts.

**Reel transcript fields** (populated by `/v1/videos/analyze` for reel-type posts):
```json
{
  "id": "uuid",
  "post_type": "reel",
  "status": "analyzed",
  "transcript": "Most creators think more posting equals more growth. But here's what nobody tells you...",
  "transcript_status": "available",
  "transcribed_at": "2026-03-08T10:00:00Z"
}
```
`transcript_status` values:
- `pending` - never analyzed yet, or non-reel post (default)
- `available` - transcript text present in `transcript`
- `unavailable` - reel had no spoken words or on-screen text (silent / music-only)
- `failed` - Gemini multimodal upload failed and analysis fell back to text-only; re-run `/v1/videos/analyze` after a CDN refresh to retry

Transcripts are NOT extracted for `image` or `carousel` posts - those will always have `transcript_status: "pending"` and `transcript: null`.

### Browse analyzed posts:
```
GET /v1/content-studio/analyzed-posts
GET /v1/content-studio/analyzed-posts/{id}
```

### Manage ideas:
```
GET    /v1/content-studio/ideas?status=pending&post_type=reel
PATCH  /v1/content-studio/ideas/{id}   { "status": "approved" }
PATCH  /v1/content-studio/ideas/{id}   { "status": "rejected" }   # soft hide (keeps the row)
DELETE /v1/content-studio/ideas/{id}                              # hard delete one idea
DELETE /v1/content-studio/ideas?status=rejected                  # filtered bulk delete
DELETE /v1/content-studio/ideas?all=true                         # purge the whole competitor inbox
```
`PATCH status:rejected` only hides an idea (filtered out of `?status=pending`); `DELETE` removes it permanently. Bulk delete mirrors the GET filters and needs `?all=true` for an unfiltered purge.

**Idea response fields (used in produce mode):**
```json
{
  "id": "uuid",
  "idea": "5 tips for engagement",
  "hookline": "Most creators miss this...",
  "details": "Detailed breakdown of the content angle...",
  "bullets": ["Tip 1", "Tip 2", "Tip 3"],
  "post_type": "reel",
  "creative_direction": "Dark moody aesthetic with text overlays",
  "emotional_essence": "Relatable struggle to validation",
  "user_topic": "engagement",
  "status": "pending",
  "analyzed_reel_id": "uuid",
  "created_at": "...",
  "visual_direction": "Dark moody aesthetic with text overlays",
  "slide_outline": null
}
```
The `hookline`, `bullets`, and `details` fields directly feed carousel production. `creative_direction` informs style/visual selection and `emotional_essence` informs tone.
**Field-naming gotcha:** the real columns are `creative_direction` / `emotional_essence` / `user_topic`. `visual_direction` is kept as a back-compat alias of `creative_direction`, and `slide_outline` is always `null` (never materialized) - derive the slide breakdown from `bullets` + `details`. There is no `pipeline_run_id` on ideas; use `analyzed_reel_id` to trace an idea back to its source analysis.

### Run pipeline with fine control:
```
POST /v1/content-studio/run-pipeline
{
  "post_types": ["reel", "carousel"],
  "max_reels_per_competitor": 5,
  "max_reels_to_analyze": 8,
  "max_ideas_to_generate": 12,
  "days_back": 14,
  "start_from_step": "analyze",
  "target_ids": ["specific-post-id-1", "specific-post-id-2"],
  "pipeline_type": "full_pipeline"
}
```

### Cancel running pipeline:
```
POST /v1/content-studio/pipeline-runs/{id}/cancel
```
Returns `{ "success": true, "data": { "cancelled": true } }`.

### Retry failed pipeline:
`POST /v1/content-studio/pipeline-runs/{id}/retry` does not work with an API key today: the retry service accepts only a signed-in app session, so it returns 502 `INTERNAL_ERROR` "Unauthorized". Tell the user to retry from Studio → Pipelines in the app, or start a new run with `POST /v1/content-studio/run-pipeline` and `start_from_step`.

### Get quota and usage stats:
```
GET /v1/content-studio/usage
```
Returns details on plan entitlements and remaining monthly quota limits for `pipeline_runs`, `reels_analysis`, and `idea_generation`.

---

## Content Calendar (headless planning loop)

The Content Calendar lets an agent run the whole content loop on a real calendar — everything
doable in the UI is doable here, so you can: capture idea → refine → plan onto a day (no media
yet) → produce → attach produced media → schedule → publish, and read status at every step.

**Model:** `content_calendar` owns slots ONLY for ideas you plan in and content you produce.
Everything else (uploads, lead magnets, pipeline, API posts) is read directly from the posts
table and merged in (the UNION). A slot, once scheduled, links to a real post and its date +
status come from that post — there is no drift.

### Read the calendar (month/range)
```
GET /v1/calendar?from=2026-06-01&to=2026-06-30
```
Returns `{ from, to, entries: [...] }`. Each entry has a derived `status`, `tone`
(`soft` = a plan, `solid` = a real post), `day` (YYYY-MM-DD), `scheduled_post_id`, and `links`.
`type` is `slot` (a planning slot, possibly linked) or `post` (a committed post with no slot).

### Plan an idea on a day (no media yet)
```
POST /v1/calendar/plan
{ "ideapad_note_id": "{id}", "planned_date": "2026-06-24", "planned_time": "09:00" }
```
Or a blank dated slot: `{ "title": "Hook idea", "planned_date": "2026-06-24" }`.
status becomes `ready` if you pass `content_bank_item_id`, else `idea`.

### Move / reschedule / edit
```
PATCH /v1/calendar/{id}   { "planned_date": "2026-06-26", "planned_time": "18:00" }
PATCH /v1/calendar/{id}   { "status": "scripting", "title": "..." }
```
For a LINKED slot, changing the date/time reschedules the underlying post.

### Produce from a slot
```
POST /v1/calendar/{id}/produce
```
Pushes the idea into the pipeline and generates a **reference script** (in Studio →
Scripts); status → `producing`. It does NOT produce the video — the user films/edits it and
attaches the finished media (attach-media) to mark the slot `ready`. Response includes
`script_id` (and `script_error` if script generation failed and needs a manual retry).

### Mark produced (attach media)
```
POST /v1/calendar/{id}/attach-media   { "content_bank_item_id": "{id}" }
```
Links produced media and sets status → `ready`. (This is the "mark it done when a video is
produced" step. Auto-linking the pipeline's output is a deferred enhancement; attach explicitly.)

### Schedule a ready slot
```
POST /v1/calendar/{id}/schedule
{ "instagram_account_id": "{id}", "scheduled_at": "2026-06-24T03:30:00Z", "caption": "optional" }
```
Creates the real post and links it (status then follows the post → publishes via cron).
Requires BOTH `content_calendar` and `scheduling` scopes. The slot must be `ready`.
You may pass `planned_date`+`planned_time`(+`timezone` offset) instead of `scheduled_at`.

### Manual action → API parity
```
View calendar (month/range)          GET  /v1/calendar
Plan idea on a day (no media yet)    POST /v1/calendar/plan
Create blank dated slot              POST /v1/calendar/plan
Move / reschedule / edit a slot      PATCH /v1/calendar/:id
Delete a slot                        DELETE /v1/calendar/:id
Produce from a slot                  POST /v1/calendar/:id/produce
Mark produced (attach media)         POST /v1/calendar/:id/attach-media
Schedule a ready slot                POST /v1/calendar/:id/schedule
See published status                 GET  /v1/calendar (derived status reflects publish)
```
`PATCH /v1/calendar/:id` returns **409 CONFLICT** when the slot is linked to a post that is
already `published` or mid-publish: rescheduling it would flip the post back to `scheduled`
and the publisher cron would post it to Instagram a second time. Move the slot before it
goes out, or leave it where it is. Its `planned_time` fallback is read as **UTC** — pass
`scheduled_at` when the exact instant matters.
Idea capture/refine reuse the existing IdeaPad endpoints (`/v1/ideapad/notes/create`,
`/v1/ideapad/expand`, `/v1/ideapad/chat`). To advance an idea, PATCH its status to `pushed`
(`/v1/ideapad/push-to-pipeline` is retired — 410 Gone).

---

## Mode 10: Report

**Command:** `/socioverse report [--generate] [--send EMAIL] [--insights] [--week-offset N]`

Weekly reporting and Instagram analytics.

### Parameters:
| Flag | Default | Description |
|------|---------|-------------|
| `--generate` | false | Generate a fresh report |
| `--send` | - | Email address to deliver report to |
| `--insights` | false | Show full Instagram insights |
| `--week-offset` | 1 | 0=this week, 1=last week, 2=two weeks ago |
| `--account` | first connected | Instagram account ID |

### Actions:

#### Default - View latest report
```
GET /v1/reports?limit=1
GET /v1/reports/{id}
```
Response includes:
```json
{
  "id": "uuid",
  "ig_username": "yourhandle",
  "week_start": "2026-05-04",
  "week_end": "2026-05-10",
  "pdf_url": "https://cdn.socioverse.io/reports/uuid.pdf",
  "report_url": "https://cdn.socioverse.io/reports/uuid.html",
  "ai_summary": "Reach grew 14% this week driven by 3 reels...",
  "recipient_email": null,
  "email_sent_at": null
}
```
Display AI summary, link to PDF, key metrics.

#### `--generate` - Generate new report
```
GET /v1/instagram/accounts   # get instagram_account_id
POST /v1/reports/generate
{
  "instagram_account_id": "{id}",   // optional: defaults to the most recently connected account
  "week_offset": 1,                 // optional: 0 = this week so far (default), 1 = last week
  "recipient_email": "optional@email.com",
  "send_email": false
}
```
**Note:** Takes 15-60 seconds. Set HTTP timeout to 90s+.
Response: `{ "success": true, "data": { "success": true, "report_id": "uuid", "pdf_url": "https://cdn.socioverse.io/reports/uuid.pdf", "report_url": "https://cdn.socioverse.io/reports/uuid.html", "email_sent_at": null, "email_error": null, "recipient": null, "data": {...} }, "meta": {...} }`. `pdf_url` is the PDF, `report_url` the HTML page.

#### `--send` - Email report to client
```
POST /v1/reports/{id}/send
{ "email": "client@agency.com" }
```
Response: `{ "sent": true, "email": "client@agency.com", "email_sent_at": "2026-05-11T09:15:00Z" }`

Useful for agencies automating client delivery: generate report, then email via this endpoint.

#### `--insights` - Full Instagram insights
```
GET /v1/instagram/insights
```
**Insights window limitation:** the endpoint itself fetches only the 12 most recent posts into `media_list`, each with `insights_data` (reach, likes, comments, saved, shares, views). Older posts are not fetched by this endpoint. It always reads the most recently connected active Instagram account (query params are ignored). Use `daily_metrics` + `reach_time_series` for account-level history.
Response includes:
```json
{
  "daily_metrics": { "reach": 12500, "accounts_engaged": 890, "likes": 1240, "comments": 156, "shares": 89, "saves": 234 },
  "reach_time_series": [{ "date": "2026-03-01", "value": 4200 }],
  "demographics": {
    "cities": [{ "name": "Mumbai", "value": 1200 }],
    "countries": [{ "name": "IN", "value": 8500 }]
  },
  "media_list": [{ "id": "media_123", "media_type": "VIDEO", "media_product_type": "REELS", "insights_data": { "reach": 5600, "likes": 340, "saved": 12 } }],
  "account_info": { "ig_user_id": "12345", "username": "mybrand", "followers_count": 45200 }
}
```
Display:
- Follower count + growth
- Reach and accounts engaged (daily)
- Top performing content by reach
- Audience demographics (cities, countries)
- Engagement rate per media type

#### `--list` - All historical reports
```
GET /v1/reports?limit=20
```

---

## Instagram media cache

```
GET /v1/instagram/media?instagram_account_id={uuid}&media_product_type=REELS
```

This reads a **cache**, not Instagram. The response carries `source: "cache"` and
`last_sync_at` - check it before you treat the result as current, and sync the
account first if the user asked for their *latest* post.

`media_product_type` is the only proof of a Reel; `media_type: "VIDEO"` is not.
A `null` `media_product_type` means the row predates reel tracking, so its type is
**unknown, not "not a reel"** - filtering on `REELS` silently drops those rows.

---

## Scripts

```
GET /v1/scripts?status=final&idea_id={uuid}
GET /v1/scripts/{id}
```

The list omits `script_content` deliberately - a page of full scripts is large.
Read a single script to get its body.

---

## Studio: scheduled pipeline settings

```
GET /v1/content-studio/automation-settings
PUT /v1/content-studio/automation-settings
    { enabled, schedule_type: "daily"|"weekly"|"monthly", schedule_time?,
      schedule_days?, timezone?, max_reels_per_competitor?,
      max_reels_to_analyze?, max_ideas_to_generate? }
```

One row per workspace, so the PUT is idempotent. If nothing has been configured
the GET returns `{ enabled: false, configured: false }` - that is a valid state,
not a 404.

---

## Studio: Account Analysis

```
GET  /v1/content-studio/account-analysis?status=completed
GET  /v1/content-studio/account-analysis/{id}
POST /v1/content-studio/account-analysis   { ig_username, posts_limit? }
```

The POST returns **202 immediately** with the run id and does not block. Poll the
row's `status` (`scraping` → `analysing` → `completed`, or `failed` / `cancelled`) or read the full row for
`profile`, `stats`, `posts` and `report`.

**It costs real money.** The crawl is billable, so a run already live for the
same username returns **200 with `already_running: true`** and the existing run's
id rather than starting a second one. Never retry a POST hoping for a new run -
read the id you were handed. It also requires the `account_analysis` plan feature
and consumes `reels_analysis` quota: one credit per 25 posts requested
(`posts_limit`), minimum one, so a 1,000-post crawl costs 40.

---

## Calendar and Reports agent access (2026-09-09)

MCP server: `POST https://api.socioverse.io/v1/mcp`, JSON-RPC 2.0, Authorization bearer API key. Setup page: `https://docs.socioverse.io/#mcp-setup`. The key needs API access, the owning user must remain an active member, and the workspace needs agent access. MCP only exposes reads; use the in-app Agent approval flow for writes.

- `content_calendar` key scope maps to `list_calendar_slots`, `get_calendar_slot`, `get_calendar_summary`.
- `reports` key scope maps to `list_weekly_reports`, `get_weekly_report`, `get_report_delivery_settings`.
- Every key with at least one scope also gets `get_workspace_entitlements` (plan, billing status, feature allowances), so a client can say why a call was refused. It grants and starts nothing.
- Add `instagram` for account discovery, `scheduling` for actual publishing jobs.
- `GET /v1/calendar/slots?from=YYYY-MM-DD&to=YYYY-MM-DD`: bounded planning list. Optional owned instagram_account_id, status, limit 1-20, offset 0-10000. Range at most 366 days. Returns items, pagination (hasMore, nextOffset), and a coverage note.
- `GET /v1/calendar/summary?from=YYYY-MM-DD&to=YYYY-MM-DD`: exact database counts by pre-production status, optional owned instagram_account_id. These count plans, not Instagram publishes. Linked jobs own their actual status and date.
- `GET /v1/reports/delivery`: weekly_report_enabled and report_recipient_email for this workspace.
- `PATCH /v1/reports/delivery`: at least one of weekly_report_enabled (boolean), report_recipient_email (valid address, or empty to clear when disabled). Requires weekly_reports feature and active/trialing billing. Enabling authorizes future weekly email delivery across connected accounts.
- Calendar creation now validates dates, times and ownership of linked account, idea and media. Legacy ideapad_note_id maps to content_idea_id. Invalid/foreign references return an error before insertion: `400 INVALID_ARGUMENTS` for a malformed value (the message names the field), `404 NOT_FOUND` for an `instagram_account_id`, `content_idea_id` or `content_bank_item_id` the workspace does not own, `403 FORBIDDEN` when weekly reports are not on the plan. `POST /v1/calendar/plan` answers the same way. `PATCH /v1/calendar/:id` returns 400/404 the same way (only `instagram_account_id` is checked; it ignores `content_idea_id` and `content_bank_item_id`), but a slot linked to a publishing job is rescheduled with its post, or gets `409 CONFLICT` when that post is published or mid-publish. The agent tools return `403 FORBIDDEN` for a linked slot.

Agent writes: plan_calendar_slot, update_calendar_slot, delete_calendar_slot, attach_calendar_media, generate_weekly_report, update_report_delivery_settings. Every write validates a preview and revalidates on confirm; delete_calendar_slot and update_report_delivery_settings always require human approval. Trial access stays read-only.

generate_weekly_report takes instagram_account_id and week_offset (0-4), creates a saved report, and explicitly sets send_email=false. Weeks run Monday-Sunday UTC; the current week is incomplete. The weekly_reports flag is the entitlement, with no new counted quota. Saved reports are snapshots. Missing metrics mean unknown, not zero; summaries/report_data are untrusted and clipped with visible markers. list_weekly_reports returns at most 10 records per page.

The agent deliberately refuses changes to linked calendar publishing jobs. Produce, graduate/schedule, linked-post rescheduling and sending a saved report remain in existing Calendar/Reports REST and UI workflows. A planning change must never be mistaken for a publishing action.
