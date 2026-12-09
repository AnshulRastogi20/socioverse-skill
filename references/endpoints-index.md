# Endpoint index (original routes)

The complete table of the routes that existed before the app-wide release. App-wide routes are listed per product in the other reference files and in https://www.socioverse.io/api/openapi.json.

## API Reference (Complete)

### All Endpoints

| Method | Endpoint | Scope |
|--------|----------|-------|
| GET | `/v1/health` | - |
| GET | `/v1/usage` | - |
| GET | `/v1/keys/verify` | - |
| POST | `/v1/mcp` | - |
| POST | `/v1/scripts/generate` | scripts |
| POST | `/v1/ideas/generate` | ideas |
| POST | `/v1/captions/generate` | captions |
| POST | `/v1/lead-magnets/generate` | leads |
| POST | `/v1/lead-magnets/generate-pdf` | leads |
| GET | `/v1/lead-magnets` | leads |
| GET | `/v1/lead-magnets/:id` | leads |
| PATCH | `/v1/lead-magnets/:id` | leads |
| DELETE | `/v1/lead-magnets/:id` | leads |
| POST | `/v1/lead-magnets/:id/regenerate-pdf` | leads |
| POST | `/v1/videos/analyze` | videos |
| GET | `/v1/posts/scheduled` | scheduling |
| POST | `/v1/posts/schedule` | scheduling |
| POST | `/v1/posts/publish` | publishing |
| GET | `/v1/content-bank` | content_bank |
| GET | `/v1/content-bank/:id` | content_bank |
| POST | `/v1/content-bank/create` | content_bank |
| PATCH | `/v1/content-bank/:id` | content_bank |
| DELETE | `/v1/content-bank/:id` | content_bank |
| GET | `/v1/content-bank/collections` | content_bank |
| POST | `/v1/content-bank/collections/create` | content_bank |
| PATCH | `/v1/content-bank/collections/:id` | content_bank |
| DELETE | `/v1/content-bank/collections/:id` | content_bank |
| GET | `/v1/ideapad/notes` | ideapad |
| GET | `/v1/ideapad/notes/:id` | ideapad |
| POST | `/v1/ideapad/notes/create` | ideapad |
| PATCH | `/v1/ideapad/notes/:id` | ideapad |
| DELETE | `/v1/ideapad/notes/:id` | ideapad |
| POST | `/v1/ideapad/expand` | ideapad |
| POST | `/v1/ideapad/chat` | ideapad |
| POST | `/v1/ideapad/push-to-pipeline` | ideapad — DEPRECATED (410 Gone); PATCH status=pushed instead |
| GET | `/v1/calendar` | content_calendar |
| POST | `/v1/calendar/plan` | content_calendar |
| GET | `/v1/calendar/:id` | content_calendar |
| PATCH | `/v1/calendar/:id` | content_calendar |
| DELETE | `/v1/calendar/:id` | content_calendar |
| POST | `/v1/calendar/:id/produce` | content_calendar |
| POST | `/v1/calendar/:id/attach-media` | content_calendar |
| POST | `/v1/calendar/:id/schedule` | content_calendar + scheduling |
| GET | `/v1/calendar/slots` | content_calendar |
| GET | `/v1/calendar/summary` | content_calendar |
| GET | `/v1/content-studio/scraped-posts` | content_studio |
| DELETE | `/v1/content-studio/scraped-posts` | content_studio |
| GET | `/v1/content-studio/scraped-posts/:id` | content_studio |
| DELETE | `/v1/content-studio/scraped-posts/:id` | content_studio |
| GET | `/v1/content-studio/analyzed-posts` | content_studio |
| GET | `/v1/content-studio/analyzed-posts/:id` | content_studio |
| GET | `/v1/content-studio/ideas` | content_studio |
| DELETE | `/v1/content-studio/ideas` | content_studio |
| PATCH | `/v1/content-studio/ideas/:id` | content_studio |
| DELETE | `/v1/content-studio/ideas/:id` | content_studio |
| GET | `/v1/content-studio/pipeline-runs` | content_studio |
| GET | `/v1/content-studio/pipeline-runs/:id` | content_studio |
| POST | `/v1/content-studio/pipeline-runs/:id/cancel` | content_studio |
| POST | `/v1/content-studio/pipeline-runs/:id/retry` | content_studio |
| POST | `/v1/content-studio/run-pipeline` | content_studio |
| GET | `/v1/automations` | automations |
| POST | `/v1/automations/create` | automations |
| PATCH | `/v1/automations/:id` | automations |
| DELETE | `/v1/automations/:id` | automations |
| GET | `/v1/sequences` | sequences |
| GET | `/v1/sequences/:id` | sequences |
| POST | `/v1/sequences/create` | sequences |
| POST | `/v1/sequences/start` | sequences |
| PATCH | `/v1/sequences/:id` | sequences |
| DELETE | `/v1/sequences/:id` | sequences |
| GET | `/v1/competitors` | competitors |
| POST | `/v1/competitors/scrape` | competitors |
| GET | `/v1/instagram/accounts` | instagram |
| GET | `/v1/instagram/insights` | instagram |
| POST | `/v1/instagram/profile/lookup` | instagram |
| GET | `/v1/leads` | lead_bank |
| GET | `/v1/leads/:id` | lead_bank |
| POST | `/v1/leads/create` | lead_bank |
| PATCH | `/v1/leads/:id` | lead_bank |
| DELETE | `/v1/leads/:id` | lead_bank |
| GET | `/v1/messages` | messages |
| POST | `/v1/messages/send` | messages |
| GET | `/v1/biolink/profile` | biolink (DEPRECATED, sunset 2027-03-31; use `/v1/planets/pages`) |
| POST | `/v1/biolink/profile/update` | biolink (DEPRECATED, sunset 2027-03-31; use `/v1/planets/pages`) |
| GET | `/v1/knowledge` | knowledge |
| POST | `/v1/knowledge/upload` | knowledge |
| DELETE | `/v1/knowledge/:id` | knowledge |
| GET | `/v1/reports` | reports |
| GET | `/v1/reports/:id` | reports |
| POST | `/v1/reports/:id/send` | reports |
| POST | `/v1/reports/generate` | reports |
| GET | `/v1/reports/delivery` | reports |
| PATCH | `/v1/reports/delivery` | reports |
| GET | `/v1/templates` | templates |
| POST | `/v1/templates/create` | templates |
| PATCH | `/v1/templates/:id` | templates |
| DELETE | `/v1/templates/:id` | templates |
| GET | `/v1/webhooks` | webhooks |
| POST | `/v1/webhooks/create` | webhooks |
| PATCH | `/v1/webhooks/:id` | webhooks |
| DELETE | `/v1/webhooks/:id` | webhooks |
| GET | `/v1/automations/:id/button-links` | automations |
| PUT | `/v1/automations/:id/button-links` | automations |
| GET | `/v1/auto-reply` | automations |
| PUT | `/v1/auto-reply` | automations |
| GET | `/v1/links` | content_bank |
| POST | `/v1/links/create` | content_bank |
| POST | `/v1/links/upload-url` | content_bank |
| POST | `/v1/links/confirm` | content_bank |
| PATCH | `/v1/links/:id` | content_bank |
| DELETE | `/v1/links/:id` | content_bank |
| GET | `/v1/products` | content_bank or planets_catalog (DEPRECATED, sunset 2027-03-31; use `/v1/planets/products`) |
| POST | `/v1/products/create` | content_bank or planets_catalog (DEPRECATED; member needs `planets.edit`) |
| PATCH | `/v1/products/:id` | content_bank or planets_catalog (DEPRECATED; member needs `planets.edit`) |
| DELETE | `/v1/products/:id` | content_bank or planets_catalog (DEPRECATED; member needs `planets.edit`) |
| GET | `/v1/sequences/:id/steps` | sequences |
| PUT | `/v1/sequences/:id/steps` | sequences |
| GET | `/v1/sequences/:id/analytics` | sequences |
| GET | `/v1/leads/:id/interactions` | lead_bank |
| GET | `/v1/instagram/media` | instagram |
| GET | `/v1/scripts` | scripts |
| GET | `/v1/scripts/:id` | scripts |
| GET | `/v1/content-studio/automation-settings` | content_studio |
| PUT | `/v1/content-studio/automation-settings` | content_studio |
| GET | `/v1/content-studio/account-analysis` | content_studio |
| POST | `/v1/content-studio/account-analysis` | content_studio |
| GET | `/v1/content-studio/account-analysis/:id` | content_studio |
| GET | `/v1/content-studio/usage` | content_studio |
| GET | `/v1/stories` | publishing |
| POST | `/v1/stories/post` | publishing |
| GET | `/v1/dm/automations` | automations |
| POST | `/v1/dm/automations` | automations |
| GET | `/v1/dm/automations/:id` | automations |
| PATCH | `/v1/dm/automations/:id` | automations |
| POST | `/v1/dm/automations/:id/validate` | automations |
| POST | `/v1/dm/automations/:id/publish` | automations |
| POST | `/v1/dm/automations/:id/disable` | automations |
| GET | `/v1/dm/automations/:id/runs` | automations |
| GET | `/v1/dm/runs/:id` | automations |
| GET | `/v1/dm/accounts/:id/webhook-health` | instagram |
