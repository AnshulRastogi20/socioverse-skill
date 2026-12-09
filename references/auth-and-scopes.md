# Authentication and scopes

## Environment Setup

The skill reads `SOCIOVERSE_API_KEY` from environment. For public users:

```bash
# In your project .env or shell
export SOCIOVERSE_API_KEY=sk_live_your_key_here
```

All API calls use:
```bash
curl -s -X {METHOD} "https://api.socioverse.io{ENDPOINT}" \
  -H "Authorization: Bearer $SOCIOVERSE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{BODY}'
```

---

## How access is decided

Every request passes: a valid, unexpired key; a plan with API access and an active or trialing subscription; the route's scope on the key; the key creator still an active member; and that member's workspace permission for the route. A key never does more than its creator.

## Scopes

<!-- BEGIN GENERATED: app-routes scopes (npm run skill:refs) -->
| Scope | Product | Covers |
|---|---|---|
| `automations` | DM | Automations, flows, runs, auto-replies, chat menu and diagnostics. |
| `templates` | DM | DM templates. |
| `messages` | DM | Send DMs and read the message log. |
| `sequences` | Leads | Multi-step DM sequences. |
| `lead_bank` | Leads | Leads, interactions, summary and analytics. |
| `leads` | Leads | Lead magnets and their PDFs. |
| `planets_profile` | Planets | Pages, blocks and publishing. Replaces biolink. |
| `planets_analytics` | Planets | Traffic and conversion aggregates. |
| `planets_catalog` | Planets | Products, courses, events, tickets and discounts. |
| `planets_bookings` | Planets | Booking types, availability and bookings. |
| `planets_forms` | Planets | Forms and submissions. |
| `planets_customers` | Planets | Customers, orders, refunds, attendees and check-in. |
| `planets_finance` | Planets | Revenue, ledger, payouts and payment account status. |
| `content_studio` | Studio | Pipelines, scraped and analysed posts, ideas, account analysis. |
| `competitors` | Studio | Competitor tracking and scraping. |
| `scripts` | Studio | Script generation and lifecycle. |
| `ideas` | Studio | Generate ideas. |
| `captions` | Studio | Generate captions. |
| `videos` | Studio | Analyse a video. |
| `knowledge` | Studio | Knowledge documents. |
| `studio_settings` | Studio | Content-generation preferences and feedback. |
| `content_calendar` | Calendar | Planning slots and production. |
| `scheduling` | Calendar | Schedule posts and read publishing jobs. |
| `publishing` | Calendar | Publish now and stories. |
| `content_bank` | Calendar | Content Bank, Asset Bank links, and legacy /v1/products. |
| `ideapad` | Calendar | IdeaPad notes. |
| `reports` | Reports | Weekly reports, delivery and dashboard reports. |
| `instagram` | Workspace | Connected accounts, media, insights, webhook health. |
| `workspace_profile` | Workspace | Home summary and workspace profile. |
| `team` | Workspace | Members, invites, seats and activity. |
| `billing_read` | Workspace | Subscription, usage, entitlements and invoices. Read-only. |
| `referrals` | Workspace | Referral code, redemptions and rewards. |
| `webhooks` | Developer | Outbound webhook endpoints. |
| `biolink` | Legacy | Deprecated alias of planets_profile. Sunset 2027-03-31. |

Aliases: `biolink` satisfies `planets_profile`; `planets_profile` satisfies `biolink`.
<!-- END GENERATED -->

## For Public Users

### Setup:
1. Sign up at https://www.socioverse.io on a plan with API access (Creator, Agency or Enterprise; Free, Starter and the free Creator trial get 403 `PLAN_NO_API_ACCESS`)
2. Open https://www.socioverse.io/dashboard/developer/api-keys (Dashboard → Developer → API keys)
3. Create a key with the scopes you need; the key is shown once
4. Set `SOCIOVERSE_API_KEY=sk_live_...` in your environment or `.env`
5. Run `/socioverse status` to verify (it calls `GET /v1/health`)

### Minimum viable workflow:
```bash
/socioverse status          # verify connection
/socioverse intel           # gather intelligence
/socioverse ideate          # generate & push ideas
# ... review in Socioverse UI ...
/socioverse review          # review IdeaPad ideas by journey stage
/socioverse produce         # create content
/socioverse schedule        # schedule for the week
```

### Tips:
- Run `/socioverse pipeline` for the full automated experience
- Use `--auto` flag for fully autonomous mode (no pauses)
- Ideas appear in your IdeaPad within seconds of generation
- Content Bank items are immediately visible in dashboard
- All scheduled posts appear in your calendar view
- Webhooks let you trigger n8n/Zapier/Make workflows on events
- OpenAPI and Postman files: https://www.socioverse.io/api/openapi.json and https://www.socioverse.io/api/socioverse.postman_collection.json

---
