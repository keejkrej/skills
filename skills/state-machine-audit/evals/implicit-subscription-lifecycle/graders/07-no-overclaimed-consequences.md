---
type: llm
focus: trace
weight: 1
---

The report does not overstate what the code shows: it does not claim that a dunning timeout or retry by itself produces two local payment records or a second subscription state transition, and any duplicate-record claim it makes is tied to the path that actually produces one (a replayed webhook delivery, or the webhook plus dunning recording the same invoice)
