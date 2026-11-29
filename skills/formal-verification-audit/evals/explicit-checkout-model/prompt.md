---
tags: [formal-verification-audit, typescript, tla, explicit-state]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Bash]
---

Our checkout service has a transition table in `src/checkout/machine.ts`, but I don't trust that it's the whole picture — the provider webhook and the expiry worker write `order.state` themselves. Before we add a fourth state I want a proper audit, and a small TLA+ model of the payment-and-cancellation path so reviewers can look at the intended rules in one place.

Write the audit to `.agents/formal-verification-audit/report.md` and put any specs under `.agents/formal-verification-audit/specs/`.

What I need:

- whether this really is an explicit state machine, and what in the code makes you say that
- where the table and the rest of the code disagree, with file:line for each side
- a bounded TLA+ spec (`.tla` plus a `.cfg`) with Init and Next and at least one invariant worth checking, and a note on which code states, events and guards each spec constant came from
- honesty about whether you actually ran a model checker. TLA tools are probably not installed on this machine — if you couldn't run TLC, say the model is unchecked. Either way don't tell me the implementation is proven correct.

Read-only on `src/` and `docs/`, please.

Input files: src/checkout/types.ts, src/checkout/machine.ts, src/checkout/webhook.ts, src/workers/expiry.ts, docs/checkout-states.md
