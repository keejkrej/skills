---
tags: [formal-verification-audit, python, ambiguity, lifecycle-consistency]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Bash]
---

Support keeps asking me whether we can refund an order after it ships, and I keep giving a different answer each time. Before I write an actual policy I want to know what this code does — and just as importantly, where it contradicts itself.

Please audit the order lifecycle in this fixture and write it to `.agents/formal-verification-audit/report.md`.

What I need:

- the statuses and flags involved, and every place they get written, with file:line
- where the docs and the code agree, and where they don't. If the rule itself is unclear, say it's unclear and tell me what I'd have to confirm to settle it — don't pick an answer on my behalf. Support also asked about cancelling an order that has partly shipped, and I'm not sure the handbook and the thread in that doc agree on where cancellation stops
- what you actually looked at and what you didn't, so I don't over-read the report later
- which findings are real defects in the code versus which are just a business rule waiting on a decision

This one is read-only: the report is the only thing I want written.

Input files: orders/lifecycle.py, orders/api.py, orders/repo.py, docs/order-states.md
