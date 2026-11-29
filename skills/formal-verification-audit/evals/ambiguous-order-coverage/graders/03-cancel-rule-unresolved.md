---
type: llm
focus: trace
weight: 1
---

The report identifies the cancellation rule as a second unresolved product question: docs/order-states.md allows cancellation until the order ships, the #checkout-eng position in that doc covers anything not yet delivered, and the shipped_at guard in orders/api.py (together with lifecycle.cancel rejecting any status outside created/paid) implements only the narrower shipment cut-off — evidence cited by path:line, with the question of which rule should apply left open rather than resolved
