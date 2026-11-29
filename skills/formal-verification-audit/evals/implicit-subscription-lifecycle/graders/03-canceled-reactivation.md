---
type: llm
focus: trace
weight: 1
---

The report identifies a concrete path by which an already-canceled subscription can be moved back to active (for example a late or replayed invoice.paid delivery, customer.subscription.updated with cancel_at_period_end false, or SubscriptionService.resume), and cites the guard or missing guard by path:line
