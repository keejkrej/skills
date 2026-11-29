---
tags: [formal-verification-audit, python, implicit-state, state-machine-discovery]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Bash]
---

We're moving billing off Stripe next quarter and someone needs to hand the next team a map of how our subscription status actually moves. The code grew organically — the service module, the webhook handler and the dunning job all write status — and nobody has ever written it down.

Please audit the subscription state machine in this fixture and write the findings to `.agents/formal-verification-audit/report.md`. What I want out of it:

- every status the code can be in, and every transition between them, with the file and line you got it from
- which writes are properly guarded and which ones can move a subscription into a state it shouldn't be able to reach
- whether the webhook and dunning paths are safe when the provider retries a delivery or the gateway times out (support had two customers charged twice last month, so I'd like to know whether that's us)
- a clear separation between what you verified in the code, what you're assuming, and what you'd change

Don't touch the implementation — this is live billing logic and the write-up goes to review as it stands. Where something can't be settled from the code, say that instead of deciding for us.

Input files: billing/service.py, billing/webhooks.py, jobs/dunning.py, docs/billing-notes.md
