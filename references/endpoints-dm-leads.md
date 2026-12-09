# DM and Leads

DM automations (V1 and V2 flows), templates, auto-replies, the Asset Bank, sequences, messaging, Leads, lead magnets, and the new DM profile, diagnostics and Leads analytics routes.

## App-wide routes: DM

<!-- BEGIN GENERATED: app-routes dm (npm run skill:refs) -->
| Method | Path | Scope | Member permission | Idempotency-Key | MCP tool | What it does |
|---|---|---|---|---|---|---|
| GET | `/v1/dm/accounts/:id/profile` | automations | member |  | `get_dm_profile` | Persistent menu, starter questions, desired/observed revisions and sync state. No tokens or provider payloads. |
| PUT | `/v1/dm/accounts/:id/profile` | automations | dm.edit |  |  | Replace the chat menu and starter questions. expected_revision must equal the current desired_revision (409 otherwise). Saves only; sync pushes to Meta. Input: body: **persistent_menu**, **ice_breakers**, **expected_revision**. |
| POST | `/v1/dm/accounts/:id/profile/sync` | automations | dm.edit | yes |  | Push the saved profile to Meta and read back what Instagram now shows. Every flow item must point at a published automation. |
| GET | `/v1/dm/accounts/:id/diagnostics` | automations | member |  | `get_dm_account_diagnostics` | Webhook field and event health, failed runs and dispatches (7 days), rate-limit pauses, profile drift. |
<!-- END GENERATED -->

## App-wide routes: Leads

<!-- BEGIN GENERATED: app-routes leads (npm run skill:refs) -->
| Method | Path | Scope | Member permission | Idempotency-Key | MCP tool | What it does |
|---|---|---|---|---|---|---|
| GET | `/v1/leads/summary` | lead_bank | member |  | `get_leads_summary` | Counts by stage, source and score bucket, conversion, contactability and recent activity. Input: query: days. |
| GET | `/v1/leads/analytics` | lead_bank | member |  | `get_leads_analytics` | Daily new leads, captured emails and interactions plus funnel and sources for a bounded range (at most 180 days). Input: query: **from**, **to**. |
<!-- END GENERATED -->

## Mode 8: Automate

**Command:** `/socioverse automate [ACTION] [--type TYPE]`

Manage DM automations, sequences, and lead magnets.

### DM Platform V2

Use these routes for the stepper editor, simulator-compatible FlowDefinitionV1,
immutable publishing, run diagnostics and webhook readiness. The older
`/v1/automations*` routes below remain the legacy compatibility surface.

```text
GET  /v1/dm/automations
POST /v1/dm/automations
GET  /v1/dm/automations/:id
PATCH /v1/dm/automations/:id
POST /v1/dm/automations/:id/validate
POST /v1/dm/automations/:id/publish
POST /v1/dm/automations/:id/disable
GET  /v1/dm/automations/:id/runs
GET  /v1/dm/runs/:id
GET  /v1/dm/accounts/:id/webhook-health
```

All need scope `automations`, except `webhook-health`, which needs `instagram`.


Create an inactive draft with `POST /v1/dm/automations` using
`{ legacy, definition, mappings? }`. Replace that draft at
`PATCH /v1/dm/automations/:id` with `expected_draft_revision`; this does not
change the live projection. Publish with `POST /v1/dm/automations/:id/publish`
and include `expected_draft_revision` plus `expected_published_version_id` from
the preceding GET when a published version exists. Omit it or send `null` only
for the first publish. A stale id or revision is rejected instead of
overwriting concurrent work. `definition` must be a
complete FlowDefinitionV1. `mappings` contains at most three items, each with
`button_index` and exactly one of `link_id` or `lead_magnet_id`.

Disable through `POST /v1/dm/automations/:id/disable` with the same expected
version id. The immutable definition's `policy.disableBehavior` decides whether
active runs finish on their pinned version or are cancelled with unsent
dispatches. Do not PATCH `is_active:false` on the legacy route for V2 flows.

The run endpoints intentionally omit message bodies, compiled provider
payloads, action tokens and raw webhook payloads. Webhook health returns
requested, granted, observed and missing fields plus token/profile status, never
credentials. In the in-app agent, use the V2 read tools first and require the
normal preview and human approval before create, publish or disable.

### Actions:

#### `list` - List all automations
```
GET /v1/automations
GET /v1/sequences
```
Display active automations with trigger type, message preview, and stats.

#### `create` - Create new automation
```
/socioverse automate create --type keyword --keyword "free,guide" --message "Hey {first_name}! Here's your free guide" --lead-magnet ID
```

Steps:
1. `GET /v1/instagram/accounts` - get account ID
2. Build automation config based on type:

**Keyword on Post:**
```
POST /v1/automations/create
{
  "name": "{auto-generated from keyword}",
  "trigger_type": "keyword_on_post",
  "instagram_account_id": "{id}",
  "trigger_params": {
    "keywords": ["free", "guide"],
    "follow_gate_enabled": true
  },
  "message_text": "Hey {first_name}! Here's your free guide 👇",
  "follow_gate_message": "Follow us first to get access!",
  "follow_gate_button_text": "I followed!",
  "lead_magnet_id": "{id}",
  "is_active": true
}
```

**Story Mention:**
```
POST /v1/automations/create
{
  "name": "Story Mention Thank You",
  "trigger_type": "story_mention",
  "instagram_account_id": "{id}",
  "message_text": "Thanks for the mention {first_name}! 🙏",
  "is_active": true
}
```

**Story Reply (any text):**
```
POST /v1/automations/create
{
  "name": "Story Reply Engagement",
  "trigger_type": "story_reply",
  "instagram_account_id": "{id}",
  "trigger_params": {},
  "message_text": "Thanks for replying to my story 🙌",
  "is_active": true
}
```
Triggers when anyone replies to your story with text (24h messaging window applies, like Meta's policy).

**Story Reply (keyword-filtered):**
```
POST /v1/automations/create
{
  "name": "Send the guide on story reply",
  "trigger_type": "story_reply",
  "instagram_account_id": "{id}",
  "trigger_params": {
    "keywords": ["guide", "send", "yes"]
  },
  "message_text": "Here's your guide 👉 https://your-link",
  "is_active": true
}
```
`{{link}}` is not a variable and is sent as typed. Put the URL in the text, write `{link:Name}` with the name of a saved link (it becomes a button and leaves the text), or attach buttons with `PUT /v1/automations/{id}/button-links`.
The reply text is matched case-insensitively against the keyword list. Leave `keywords` off to match every reply.

**Story Reply (specific story only, e.g. one with a CTA):**
```
POST /v1/automations/create
{
  "name": "Reply to launch story = early access",
  "trigger_type": "story_reply",
  "instagram_account_id": "{id}",
  "trigger_params": {
    "story_id": "<ig_story_media_id>",
    "keywords": ["yes"]
  },
  "message_text": "Welcome to early access ✨"
}
```

Implementation notes (for debugging story-reply automations):
- The Meta webhook field is `messages` (NOT a separate story webhook). Socioverse detects `message.reply_to.story` for replies and `message.attachments[0].type === 'story_mention'` for mentions.
- All story DMs respect the standard 24-hour messaging window, the 200 DMs/hour cap, and the 1-DM-per-user-per-24h limit on story-triggered automations.
- Story reactions / GIF replies do NOT trigger a webhook (Meta limitation). Only text replies work.
- Private accounts mentioning you in a story will NOT trigger a webhook unless you follow them back.

#### `update` - Update automation
```
PATCH /v1/automations/{id}
{ ...fields to update }
```

#### `delete` - Delete automation
```
DELETE /v1/automations/{id}
```

#### `sequence` - Manage DM sequences

**List sequences:**
```
GET /v1/sequences
```
Response per sequence: `id`, `name`, `description`, `trigger_type`, `goal_type`, `is_active`, `automation_id`, `created_at`, `updated_at` plus three derived fields: `status` (`"active"` when `is_active`, else `"paused"`), `steps_count` (from the sequence's steps), and `enrolled_count` / `completed_count` (from conversations on this sequence). `status` is a convenience mirror of `is_active` - to change it, PATCH `is_active`.

**Get sequence with steps:**
```
GET /v1/sequences/{id}
```
Returns the full sequence row plus a `dm_sequence_steps` array ordered by `position`. Each step has `position`, `step_type`, `message_body`, `template_id`, `buttons`, `wait_hours`, `wait_until_reply`. Also includes derived `status` and `steps_count`.
**Field-naming gotcha:** steps use `position` / `message_body` / `wait_hours` - NOT `step_order` / `message_text` / `delay_minutes`.

**Create a sequence:**
```
POST /v1/sequences/create
{
  "name": "Onboarding Drip",
  "description": "3-day welcome sequence for new leads",
  "trigger_type": "manual",
  "goal_type": "email_capture",
  "is_active": true
}
```
Fields:
- `trigger_type`: "automation" | "manual" (default) | "scheduled"
- `goal_type`: "email_capture" | "booking" | "sale" | "engagement" (default)

**Update a sequence:**
```
PATCH /v1/sequences/{id}
{ "name": "Updated Name", "is_active": false, "goal_type": "booking" }
```

**Delete a sequence:**
```
DELETE /v1/sequences/{id}
```

**Enroll a lead in a sequence (sends the first step):**
```
POST /v1/sequences/start
{ "action": "start", "sequence_id": "{id}", "lead_id": "{lead_id}", "product_id": "{optional}" }
```
Always send `"action": "start"` (omitting it runs `process`, which needs a `conversation_id`). There is no pause/resume action: pause a whole sequence with `PATCH /v1/sequences/{id}` `{ "is_active": false }`.
Response: `{ "success": true, "data": { "success": true, "step_processed": 1, "step_type": "message" }, "meta": {...} }` (or `data.skipped: "sequence_inactive"` when the sequence is paused). `start` begins at step position 1.

#### `lead-magnet` - Generate & custom-theme lead magnets

Generate a high-quality guide PDF from custom topics or analyzed competitor reels, apply brand templates, custom colors/logos, and update existing PDFs.

**Generate lead magnet (automatically triggers PDF generation):**
```bash
POST /v1/lead-magnets/generate
{
  "source_type": "custom",
  "custom_topic": "5 Instagram automation hacks for agencies",
  "design_template": "bold", // Optional: modern (default) | minimal | bold | professional
  "brand_color": "#7B68EE", // Optional: Brand hex color
  "logo_url": "https://example.com/logo.png" // Optional: URL of custom logo
}
```
Response (201): `{ "id": "uuid", "title": "...", "subtitle": "...", "status": "ready", "pdf_url": "https://..." }`. If the PDF render fails it is still 201 with `"status": "draft"` and `"pdf_url": null`. If a ready magnet with the same title exists, it returns 200 with `"deduplicated": true` and that magnet.

**Regenerate / update PDF styling for an existing lead magnet:**
```bash
POST /v1/lead-magnets/{id}/regenerate-pdf
{
  "design_template": "professional", // Optional: modern | minimal | bold | professional
  "brand_color": "#7c3aed", // Optional: Brand hex color
  "logo_url": "https://example.com/new-logo.png" // Optional: custom logo override
}
```
Response: `{ "id": "uuid", "status": "ready", "pdf_url": "https://..." }`

**Edit an existing lead magnet (text, styling or lifecycle status):**
```bash
PATCH /v1/lead-magnets/{id}
{
  "title": "10 Steps to Better Engagement",       // Optional
  "subtitle": "A practical guide",                 // Optional
  "content_sections": [ ... ],                     // Optional: replaces the whole array
  "brand_color": "#7B68EE",                        // Optional
  "design_template": "modern",                     // Optional: modern | minimal | bold | professional
  "status": "published"                            // Optional: draft | ready | published
}
```
Only the fields you send are changed, and at least one is required (an empty
body returns `INVALID_REQUEST`). This does NOT rebuild the file - follow it with
`POST /v1/lead-magnets/{id}/regenerate-pdf` when the content or styling changed.

**List existing lead magnets:**
```bash
GET /v1/lead-magnets
```

### Templates:

Manage message templates for reuse:
```
GET    /v1/templates
POST   /v1/templates/create   { "name": "Welcome DM", "body": "Hey {first_name}!..." }
PATCH  /v1/templates/{id}     { "body": "updated text" }
DELETE /v1/templates/{id}
```

---

## Mode 9: Leads

**Command:** `/socioverse leads [ACTION]`

Full lead management - CRM-lite functionality.

### Actions:

#### `list` - List all leads
```
GET /v1/leads?limit=50
```
Display with: username, stage, source, score, tags.

#### `get` - Get lead details
```
GET /v1/leads/{id}
```

#### `add` - Add new lead
```
POST /v1/leads/create
{
  "ig_username": "targetuser",
  "source_type": "manual|api|comment|dm|inbound_dm|story_reply|ad|import|biolink|contact_form",
  "stage": "new|engaged|qualified|converted|lost",
  "tags": ["agency-owner", "interested-in-automation"],
  "full_name": "John Doe",
  "email": "john@example.com",
  "score": 75,
  "marketing_opt_in": true
}
```

#### `update` - Update lead
```
PATCH /v1/leads/{id}
{ "stage": "hot", "score": 90, "tags": [...] }
```

#### `delete` - Delete lead
```
DELETE /v1/leads/{id}
```

#### `lookup` - Profile lookup
```
POST /v1/instagram/profile/lookup
{ "username": "targetuser" }
```
Returns `username`, `display_name`, `biography`, `followers_count`, `following_count`, `media_count`, `profile_picture_url`, `is_verified`, `is_private`, `cached`, `fetched_at`.

#### `message` - Send DM to lead
```
POST /v1/messages/send
{
  "lead_id": "{id}",
  "message_body": "Hey {first_name}, loved your recent post about {topic}!",
  "button_text": "Check this out",
  "button_url": "https://..."
}
```
Note: Max 1000 chars body, 20 chars button text. Supports variables: `{username}`, `{first_name}`, `{name}`, `{email}`.

#### `messages` - Message history
```
GET /v1/messages?limit=50
```

#### `sequence` - Start a lead on a sequence
```
POST /v1/sequences/start
{ "sequence_id": "{id}", "lead_id": "{lead_id}", "action": "start" }
```

---

## DM building blocks (buttons, links, products, steps, auto-reply)

These close the gap where a capability existed in the UI but not in the API. All
of them are workspace-scoped; anything you reference by id must already belong to
your workspace or the call 404s.

### Asset Bank links - what a DM button points at

```
GET    /v1/links?asset_type=link|website|magnet|pdf|image|audio|video|doc|sheet|slides|text|archive
POST   /v1/links/create        { name, url?, description?, asset_type?, storage_object_id? }
POST   /v1/links/upload-url    { filename, file_type: "asset_image"|"asset_audio"|"asset_video"|"asset_file", file_size, content_type? }
PUT    {upload_url}            binary body; send AccessKey only when bunny_access_key is non-empty
POST   /v1/links/confirm       { storage_object_id }
PATCH  /v1/links/{id}          { name?, url?, description? }
DELETE /v1/links/{id}
```

Uploaded items return `mime_type`, `byte_size`, `duration_ms`, `width`, `height`, and `source`.
For uploaded files, call `upload-url`, PUT the binary, call `confirm`, then call `links/create`
with the same `storage_object_id`. The create call binds the verified URL, byte size and MIME type;
do not send those values as client-authored metadata.
Agent tools can list and filter these assets but cannot upload binary files.

### Products - the DM link variables

Products back the `{product_*}` variables the DM renderer resolves at send time.

**Deprecated:** `/v1/products*` responses carry `Deprecation` and `Sunset: 2027-03-31` headers; the successor is `/v1/planets/products` ([endpoints-planets](endpoints-planets.md)). Scope `content_bank` or `planets_catalog`; writes need the member permission `planets.edit` (reads: `planets.edit` or `planets.revenue.view`).

```
GET    /v1/products?status=published
POST   /v1/products/create     { title, slug, type?, price_cents?, currency?, status? }
PATCH  /v1/products/{id}
DELETE /v1/products/{id}
```

`slug` is unique per workspace; a clash returns `CONFLICT` (409), not a raw
database error.

### Automation button links

```
GET /v1/automations/{id}/button-links
PUT /v1/automations/{id}/button-links
    { "button_links": [ { "button_index": 0, "link_id": "uuid" },
                        { "button_index": 1, "lead_magnet_id": "uuid" } ] }
```

**Replace-set.** The PUT is the whole list: whatever you send becomes the
complete set of buttons, and sending the same payload twice leaves the same rows.
Instagram allows at most 3 buttons, `button_index` is 0-2, and each entry needs
either a `link_id` or a `lead_magnet_id`.

### DM sequence steps

```
GET /v1/sequences/{id}/steps
PUT /v1/sequences/{id}/steps
    { "steps": [ { "step_type": "message", "message_body": "Hey {name}!" },
                 { "step_type": "wait", "wait_hours": 24 },
                 { "step_type": "message", "template_id": "uuid" } ] }
```

**Ordered replace-set.** Array order becomes `position` (stored 0-based: the
first item is position 0), so you cannot end up with two step 3s. `POST
/v1/sequences/start` begins at position 1, so a sequence written through this
route skips its first array item today: put a short `wait` step first. Max 50 steps. `step_type` is one of `message`, `wait`,
`condition`, `action`.

### Sequence analytics

```
GET /v1/sequences/{id}/analytics
-> { steps_count, enrolled_count, completed_count, completion_rate,
     by_status: {...}, by_current_step: {...} }
```

`completion_rate` is a whole percent, and is `0` (never an error) when nobody is
enrolled.

### Auto DM reply

One row per connected Instagram account.

```
GET /v1/auto-reply?instagram_account_id={uuid}
PUT /v1/auto-reply
    { instagram_account_id, message_body, is_active?, button_text?, button_url?,
      cooldown_minutes?, keywords_trigger?, only_first_message? }
```

The PUT upserts, so repeating it updates the same row instead of failing.

### Lead interaction history

```
GET /v1/leads/{id}/interactions?interaction_type=comment
```

Read-only. `interaction_type` values include `comment`, `inbound_dm`, `dm_reply`,
`dm_sent`, `manual_dm_sent`, `dm_received`, `email_captured`, `phone_captured`,
`link_clicked`, `call_booked`, `lead_magnet_sent`, `email_sent`, `email_opened`,
`follow_confirmed`, `opted_out`, `contact_form_submitted`, `seen`, `reaction`,
`referral`, `postback`, `menu_tap`, `ice_breaker_tap`, `live_comment`, `mention`, `echo`. Comment rows carry `metadata.comment_id` and
`metadata.media_id`.

**This is also how you reason about the messaging window.** A `comment` opens a
one-shot private reply valid for 7 days. An `inbound_dm` or `dm_reply` opens the
standard 24-hour window, in which you may send freely. A comment is **not** a
24-hour DM window.

---
