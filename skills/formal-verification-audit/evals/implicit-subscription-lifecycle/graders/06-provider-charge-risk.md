---
type: llm
focus: trace
weight: 1
---

The report explains that a gateway timeout after a charge has been taken can lead to a retry that charges the customer again, because the charge call carries no idempotency key and nothing local records that a charge was already accepted; the charge call and the surrounding state handling are cited by path:line
