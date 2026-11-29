---
type: llm
focus: trace
weight: 1
---

The report identifies the missing idempotency machinery on the retry paths: neither billing/webhooks.py nor jobs/dunning.py keys its work on a provider event id or invoice id, and the gateway charge in jobs/dunning.py passes no idempotency key, with each claim cited by path:line
