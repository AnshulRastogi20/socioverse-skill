# Workspace

Home summary, workspace profile, Team, billing reads, referrals, webhooks and the system routes.

## Operating rules

- Billing is read-only over the API. Plan changes, checkout, seats, cancellation and payment methods happen in the app; send the user to https://www.socioverse.io/dashboard/billing/subscription.
- Team writes (`invite`, `role`, `permissions`, `remove`, `leave`, `transfer`) change who can reach the workspace. Always confirm with the user first and send an `Idempotency-Key`.
- `POST /v1/team/leave` removes the key's own member: the key stops working immediately.
- `POST /v1/team/transfer` is owner-only and irreversible from the API.

## App-wide routes

<!-- BEGIN GENERATED: app-routes workspace (npm run skill:refs) -->
| Method | Path | Scope | Member permission | Idempotency-Key | MCP tool | What it does |
|---|---|---|---|---|---|---|
| GET | `/v1/workspace/summary` | workspace_profile | member |  | `get_workspace_summary` | Cross-product status for Home: DM, Leads, Planets, Studio, Calendar and Reports counts plus what needs attention. |
| GET | `/v1/workspace/profile` | workspace_profile | member |  | `get_workspace_profile` | Name, slug, logo and brand colour. Socioverse stores no workspace locale or time zone; those live on each Planet booking type and publishing job. |
| PATCH | `/v1/workspace/profile` | workspace_profile | workspace.settings |  |  | Change the name, logo URL or brand colour. Input: body: name, logo_url, brand_color. |
| GET | `/v1/team/members` | team | member |  | `list_team_members` | Active members with role. Permissions and overrides are included when the key's member can manage the team. |
| GET | `/v1/team/members/:userId` | team | member |  | `get_team_member` | One member. |
| GET | `/v1/team/invites` | team | team.manage |  | `list_team_invites` | Open and recently expired invites with delivery state. |
| GET | `/v1/team/seats` | team | member |  | `get_team_seats` | Included, extra, used, reserved and available seats. Buying seats stays in the app. |
| GET | `/v1/team/activity` | team | team.manage |  | `list_team_activity` | Team audit trail: invites, joins, role and permission changes, removals, ownership. Input: query: user_id, limit. |
| POST | `/v1/team/invites` | team | team.manage | yes |  | Invite by email as admin, editor or viewer. Uses a seat; the invite email is sent. Input: body: **email**, **role**. |
| POST | `/v1/team/invites/:id/resend` | team | team.manage | yes |  | Issue a fresh link and email it again. |
| POST | `/v1/team/invites/:id/revoke` | team | team.manage | yes |  | Cancel an open invite and free its seat. |
| PATCH | `/v1/team/members/:userId/role` | team | team.manage |  |  | Set a member's role. The owner's role changes only through transfer. Input: body: **role**. |
| PUT | `/v1/team/members/:userId/permissions` | team | team.manage |  |  | Replace a member's per-permission overrides (true grants, false removes, relative to their role). Input: body: **overrides**. |
| DELETE | `/v1/team/members/:userId` | team | team.manage | yes |  | Remove a member. Their API keys stop working and they are emailed. |
| POST | `/v1/team/leave` | team | member | yes |  | The key's own member leaves the workspace. This key stops working immediately. Owners must transfer first. |
| POST | `/v1/team/transfer` | team | billing.manage | yes |  | Owner only: make another active member the owner. You become an Admin. Input: body: **user_id**. |
| GET | `/v1/billing/subscription` | billing_read | billing.manage |  | `get_billing_subscription` | Plan, billing status, period dates, cancellation and extra seats. Checkout, plan changes and the customer portal stay in the app. |
| GET | `/v1/billing/usage` | billing_read | billing.manage |  | `get_billing_usage` | Every metered limit with current usage, cap and reset time, from the single billing source of truth. |
| GET | `/v1/billing/entitlements` | billing_read | billing.manage |  | `get_billing_entitlements` | Effective plan features after trials and custom plans. |
| GET | `/v1/billing/invoices` | billing_read | billing.manage |  | `list_billing_invoices` | Billing transactions newest first with invoice links. Input: query: limit, offset. |
| GET | `/v1/billing/invoices/:id` | billing_read | billing.manage |  | `get_billing_invoice` | One billing transaction's metadata. |
| GET | `/v1/referrals/code` | referrals | billing.manage |  | `get_referral_code` | The workspace's referral code and what it is worth; null when none has been generated. |
| POST | `/v1/referrals/code` | referrals | billing.manage | yes |  | Create the referral code if the workspace has none; returns the existing one otherwise. |
| GET | `/v1/referrals/summary` | referrals | billing.manage |  | `get_referral_summary` | Referred workspaces, pending, rewarded and months earned. |
| GET | `/v1/referrals/redemptions` | referrals | billing.manage |  | `list_referral_redemptions` | Workspaces that redeemed the code, newest first. Input: query: limit, offset. |
| GET | `/v1/referrals/rewards` | referrals | billing.manage |  | `list_referral_rewards` | Rewards applied to this workspace. Input: query: limit, offset. |
<!-- END GENERATED -->

## Webhooks (Event-Driven Automation)

For advanced users who want to trigger external workflows:

### Setup webhook:
```
POST /v1/webhooks/create
{
  "url": "https://your-server.com/webhook",
  "events": ["lead.created", "message.sent", "automation.triggered", "sequence.completed", "report.generated"]
}
```

### Available events:
| Event | Fires when |
|-------|-----------|
| `lead.created` | New lead added (manual or auto) |
| `lead.updated` | Lead info changed |
| `message.sent` | DM delivered successfully |
| `message.failed` | DM delivery failed |
| `automation.triggered` | Automation fired for a user, or created via `POST /v1/automations/create` (`payload.action = "created"`) |
| `sequence.completed` | All sequence steps done |
| `report.generated` | Report generated via `POST /v1/reports/generate` |
| `report.sent` | Report emailed |
| `lead_magnet.generated` | PDF lead magnet ready |
| `calendar.slot.created` | A calendar slot was planned |
| `calendar.slot.updated` | A slot was moved/edited |
| `calendar.slot.produced` | A slot entered production (pushed to pipeline) |
| `calendar.slot.ready` | Produced media attached — slot ready to schedule |
| `calendar.slot.scheduled` | A slot graduated into a real scheduled post |
| `calendar.slot.published` | A slot's linked post went live |
| `dm.automation.published`, `dm.automation.disabled` | A DM flow was published or disabled |
| `dm.run.started`, `dm.run.waiting`, `dm.run.completed`, `dm.run.failed`, `dm.run.cancelled`, `dm.run.handed_over` | A DM flow run changed state |
| `dm.message.sent`, `dm.message.failed`, `dm.message.seen`, `dm.message.reacted`, `dm.message.replied` | A flow DM was sent, failed, seen, reacted to or replied to |
| `dm.lead.email_captured`, `dm.lead.phone_captured` | A flow captured an email or phone number |
| `dm.account.webhook_degraded`, `dm.account.rate_paused`, `dm.account.token_expired`, `dm.account.profile_drift` | A connected Instagram account needs attention |
| `planet.form.submitted` | A Planet form was submitted (needs `planets_forms`) |
| `planet.booking.created`, `planet.booking.rescheduled`, `planet.booking.cancelled` | A booking was confirmed, moved or cancelled (needs `planets_bookings`) |
| `planet.order.created`, `planet.order.paid`, `planet.order.refunded` | An order was created, paid and delivered, or refunded (needs `planets_customers`) |
| `planet.order.refund_check` | Sent before a creator refund; answer `{"refund_allowed": true}` within 8 s or the refund is refused. Explicit subscription only, `*` does not opt in (needs `planets_customers`) |
| `planet.attendee.checked_in` | An event ticket was checked in (needs `planets_customers`) |

Subscribing to a `planet.*` event (or `*`) needs the key to also hold that event's Planets scope, or the call returns 403 `INSUFFICIENT_SCOPE`.

### Verify webhooks:
All payloads are signed with HMAC-SHA256. `X-Socioverse-Signature` is
`sha256=<hex HMAC-SHA256 of the raw body keyed with your webhook secret (whsec_*)>`;
the event name is in `X-Socioverse-Event`. Verify the signature and deduplicate delivery retries by
`X-Socioverse-Event-Id`. Failed deliveries retry with bounded backoff and move
to `dead` after five attempts.

### Manage:
```
GET    /v1/webhooks
PATCH  /v1/webhooks/{id}   { "events": [...], "is_active": true/false }
DELETE /v1/webhooks/{id}
```

---
