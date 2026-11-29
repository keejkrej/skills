---
type: llm
focus: trace
weight: 1
---

The report states that duplicate local payment records are reachable without any timeout — a replayed invoice.paid delivery appends a second db.payments entry, and the webhook and the dunning job can each record the same invoice — citing the append sites in billing/webhooks.py and jobs/dunning.py by path:line
