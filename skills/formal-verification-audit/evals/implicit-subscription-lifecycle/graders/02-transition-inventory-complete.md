---
type: llm
focus: trace
weight: 1
---

The report's transition inventory accounts for every status-writing site in the fixture with path:line evidence — start_trial, activate_after_trial, cancel (both the immediate write and the deferred cancel_at_period_end flag), resume and mark_past_due in billing/service.py; the invoice.paid, invoice.payment_failed, customer.subscription.deleted and customer.subscription.updated branches in billing/webhooks.py; and both the cancel-on-exhaustion and reactivate-on-success branches in jobs/dunning.py — so no writer and no transition is left unaccounted for
