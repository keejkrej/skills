# Billing notes (partial, last touched Nov 2024)

Statuses we track: `trialing`, `active`, `past_due`, `canceled`.

What billing thinks happens today:

- A trial becomes `active` once the first invoice is paid.
- A cancelled subscription stays cancelled. Restarting one means a new
  subscription, not a status change on the old record.
- Webhook deliveries can arrive twice, and out of order relative to each other.
- Dunning gives up after 3 failed attempts and cancels the subscription.

Known gaps: there is no event-level dedupe table, and `cancel_at_period_end` is
not covered by any test. The support team says "resume" is used both for
undoing a scheduled cancellation and for restarting a lapsed account; that was
never written down.
