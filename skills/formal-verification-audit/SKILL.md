---
name: formal-verification-audit
description: >-
  Evidence-backed formal verification audit: find the implicit, explicit, and
  ad-hoc state machines a codebase already runs, reconstruct each one from
  code, and optionally check a bounded TLA+ model of it. Inventories where
  status, lifecycle, queue, retry, session, or provider state is encoded, and
  reports behavior with file:line evidence, keeping recommendations separate
  from facts. Use when asked for a "formal verification audit", to "formally
  verify state machines", to "find all implicit state machines", to audit
  lifecycle, status, or protocol consistency, to explain why a record gets
  stuck or processed twice, to map every writer of a status field, or to
  formalize a protocol before changing it. Read-only by default. Checking
  covers a bounded abstraction, not the implementation: no general source or
  binary proof, and no claim that the code is bug-free.
---

# Formal verification audit

A codebase already contains state machines; most are not called that. They live in a status column, a pair of booleans that can disagree, a nullable timestamp, a retry counter, a queue message, and a webhook handler that each know part of the truth. The failure mode is to list the obvious enums, describe the design someone intended, and present the difference as bugs. This skill inventories what exists, reconstructs what the code actually does — including rules that contradict each other — and reports it with evidence. State-machine discovery is the method; where it pays, a bounded TLA+ model and a model checker test the reconstructed rules. It is an audit, not an automatic prover: it does not prove the implementation correct and does not claim the code is bug-free. Changes are recommended, not made.

## Outcome

A run is complete when all of these are true:

1. `.agents/formal-verification-audit/report.md` follows `references/report-template.md` and stands alone.
2. Scope and coverage are labeled **exhaustive** or **prioritized/sampled**, backed by a discovery log, and the strata not examined are named.
3. Every inventoried machine is either reconstructed with a representation classification, states, events, guards, transitions, side effects, and `path:line` evidence, or explicitly marked not examined with the reason.
4. Prioritized findings separate observed facts from inferences and from product assumptions, each with impact and confidence.
5. Formalization status is exactly one of: `checked-clean`, `checked-violation`, `inconclusive`, `not-requested`, or `unchecked` with the reason. No model is described as proof of the implementation.
6. Unknowns, dead ends, and coverage gaps are first-class items, not omissions.

A grep for `status`, an enum dump, a proposed redesign, or a `.tla` file with no abstraction mapping is not a completed audit.

## Rules

1. **Read-only, with a confined write boundary.** Do not edit implementation code, tests, schema, migrations, or configuration. Every file this run creates goes under `.agents/formal-verification-audit/`; nothing else. Run read-only commands by default. Do not run tests, builds, installs, migrations, or reproduction scripts that can write `__pycache__`, dependency caches, coverage data, build output, database state, or other scratch or generated files outside the artifact directory unless the user explicitly approves that specific command. If a read requires executing code, ask first and state where its output will go. Fixes are recommendations. Changing the target while auditing it invalidates the evidence.
2. **Evidence or it is not a finding.** Every state-producing write and every guard cites `path:line`. Code is the primary evidence; docs and tests are claims about it, not substitutes.
3. **Reconstruct, do not redesign.** Describe what runs today, including contradictory guards, dead branches, and behavior only reachable through old data. The reconstruction section never contains the fix you would prefer.
4. **Coverage claims need method.** "All state machines" is a claim about a documented search over enumerated strata. Without that, say prioritized or sampled, and list what was excluded.
5. **Requirements have provenance.** Mark each rule as enforced by code, claimed by docs/ADR, asserted by a test, or assumed and needing product confirmation. Only the last is a question for a human.
6. **A model is an abstraction with a stated claim.** Before checking, write the claim: property, actions and entry points covered, bounds on inputs, actors, and time, environment and scheduler assumptions, and explicit exclusions. Model checking shows that abstraction satisfies that property within those bounds; it never proves the implementation correct, and "formally verified" is not a synonym for bug-free. Tie a result to the target revision and the model/config identity, and treat it as stale when implementation, property, bounds, semantics, or assumptions change.
7. **Impact before style.** A naming preference, a long `if` chain, or a redundant enum is not a defect by itself. Rank by consequence; label maintainability observations as such.
8. **Review the claim and model semantics, not the generated volume.** The trusted base is the exact property, the model body's semantics (handwritten `Init`/actions/guards/frames/`Next`), the abstraction mapping, the checker and version, and any external runtime, hardware, OS, or library assumption. Review those; trace length and state counts are mechanical output. Reuse of model text needs provenance, compatible assumptions and bounds, and an honest status: carrying a checked result forward into a new target requires a fresh check, while reused text in a run with no checker remains **unchecked**, not prohibited. Another target's clean result does not transfer.

## Artifacts

```text
.agents/formal-verification-audit/
  report.md
  specs/                  # only when formalization is requested or useful
    <machine>.tla
    <machine>.cfg
```

The templates in `references/` are starting points. `report.md` is generated evidence for one repository at one revision; do not carry a previous audit's content into a new one. All run-created files, including scratch notes and command output, stay under `.agents/formal-verification-audit/`. Keep models small and bounded, and put the abstraction mapping in the report rather than only in comments.

## Workflow

### 1. Frame the request

Pin the target: repository path, revision, and the question behind the audit ("why do payouts get stuck", "inventory everything", "can this double-charge"). Confirm the run is read-only unless the user asked for more, note whether formalization is in scope, and check which tooling already exists.

Ask the user only when the answer changes the work: ambiguous service scope, consent to install a checker, or whether an observed behavior is intended. Anything the code can answer, answer from the code. Without an explicit "all", plan prioritized coverage over a declared set of strata and say so up front.

### 2. Build the coverage inventory

Enumerate before reading deeply. Walk each stratum and record every path examined:

| Stratum | Enumerate |
| --- | --- |
| Persistence | Tables/collections, enum types, status/state/phase columns, lifecycle timestamps, constraints, migrations and backfills |
| Inbound events | HTTP mutations, webhooks, queue consumers, cron/scheduled jobs, CLI commands, admin actions |
| Outbound effects | Emails, payments, provisioning calls, published events, outbox rows |
| Coordination | Locks, leases, transactions, idempotency keys, retry wrappers, dedupe stores |
| Integrations | Provider status mirrors, OAuth/token lifecycle, sync cursors |
| Explicit machinery | Statecharts, workflow engines, job frameworks, sagas |

Keep a discovery log: the query or pattern, the scope it ran over, hit counts, what was reviewed, and which machines it produced. Cover every stratum at least once; record an empty stratum as examined-empty rather than skipping it. The final report condenses this log; keep the counts honest.

### 3. Discover candidates from writes and events

Start where state changes and where the outside world pushes in — not from filenames. For each candidate, find **writers first**, then readers, then guards. A field with three writers and no shared guard is a machine even when nobody named it.

| Signal | Why it is a lead |
| --- | --- |
| `status`, `state`, `phase`, `stage`, `result` | The named case; still verify writers and permitted values |
| `*_at` timestamps and nullable lifecycle columns | Encode state by presence or age; expiry and deletion hide here |
| `is_*`, `has_*`, `can_*`, `enabled`, `active`, `verified` | Implicit machines spread over booleans that can disagree |
| `retry`, `attempt`, `backoff`, `dead_letter` | Retry and terminal semantics, often duplicated per worker |
| Locks, leases, claims, `version`, compare-and-set on `updated_at` | Concurrency machines with no visible state name |
| Queue messages, outbox rows, events, callbacks | Distributed transitions; the message itself carries state |
| Sessions, tokens, `expires_at`, `revoked_at` | Time- and revocation-driven machines |
| Provider payloads and local status mirrors | External states copied incompletely into local fields |
| Tests, fixtures, ADRs, comments | Claims about intent; compare with code, never substitute for it |

Treat every hit as a lead, not an inventoried machine. Merge fields that one writer group transitions together; split fields owned by different subsystems. A single row can hold several machines (payment, fulfillment, notification) that share a table.

### 4. Reconstruct each machine

Read the writers and guards in evaluation order, across every layer that touches the field: request validation, service logic, ORM hooks, database constraints and triggers, consumers, scheduled jobs, and provider webhooks. Record each machine with the schema in `references/investigation.md`.

Classify the representation:

- **Explicit** — a declared enum or statechart with named transition rules in one place.
- **Implicit** — state inferred from booleans, nullability, timestamps, counters, message presence, or control flow.
- **Hybrid** — a named status that other fields or side effects can contradict.

Reconstruct behavior as executed, including rules that disagree. When two writers permit different transitions, record both and the conflict; do not silently pick the one that looks intended. Where behavior depends on configuration, environment, provider response, or clock, record the branch and what selects it. Cite `path:line` for every state-producing write and guard, and state confidence per machine.

### 5. Test the reconstruction

For each important machine, run the checks in `references/investigation.md`: safety invariants first, then reachability and dead ends, idempotency and duplicates, ordering and stale events, races and atomicity, partial failure and crash windows, overlapping writers, time and timeouts, and provider divergence.

A finding needs a concrete path: a reachable event sequence, a guard that cannot hold, two writers that disagree, or an unhandled branch with an event that reaches it. "This looks fragile" without a scenario is a question, not a finding. Say plainly when a scenario is suspected but unproven.

### 6. Formalize where it pays (optional)

Build a TLA+ model when the user asked for one, or when concurrency, retries, or cross-service protocols carry risk that prose reasoning cannot settle. Read `references/tla-plus.md` first. Non-negotiables: bounded constants and finite sets, `Init`/`Next` at the same granularity as the reconstructed events, invariants for the safety properties that matter, fairness only where a liveness claim needs it, and an abstraction mapping from every model element to implementation evidence.

Write the claim before the actions: property verbatim, actions and entry points covered, bounds, assumptions, exclusions. Candidate properties usually already exist — a fuzz or property test, an RFC, a reference implementation, an ADR — as no-crash, idempotence, roundtrip, or equivalence; record that provenance and its limits, because a test-derived requirement can be incomplete or wrong. Keep a model-change log with evidence for every change to model, spec, or bounds, and preserve the intended property across revisions: never weaken the property or the implementation to reach green.

Run a checker if one is already available. Do not install Java, TLA+ tools, or any dependency without explicit consent; if the user approves an install, record the tool and version. If no checker run begins, label the model **unchecked** and say why. If a run starts but times out, is interrupted, or exhausts memory, label it **inconclusive** and record how far it got. A clean check means the abstraction satisfies the stated invariants within its bounds — never that the implementation is correct.

### 7. Write the report

Use `references/report-template.md`. Order: executive summary; scope and coverage; architecture and writer map; machine inventory; per-machine reconstruction; prioritized findings; formal models and check status; recommendations; unknowns and open questions. Add Mermaid only when a diagram is clearer than the transition table; derive it from the reconstruction and mark edges the code does not clearly guard.

Facts and recommendations are different sections. A finding states what happens, the evidence, the impact, and the confidence. A recommendation is ordered by risk reduction per unit of change, names what evidence would confirm it, and does not rewrite the factual sections.

### 8. Close

Before replying, verify:

- [ ] Scope names repository, revision, date, and mode.
- [ ] Coverage is labeled exhaustive or prioritized; the discovery log supports it.
- [ ] Every reconstructed machine has evidence; every unreconstructed machine has a stated reason.
- [ ] Every finding cites evidence and a requirement source.
- [ ] Every model has a status from `checked-clean`, `checked-violation`, `inconclusive`, or `unchecked`; `not-requested` appears only when no model was built.
- [ ] Unknowns and unexamined strata are listed, not implied away.
- [ ] No file outside `.agents/formal-verification-audit/` was created or modified, except explicitly approved command outputs.

## Boundaries

Security scanning, exploit analysis, implementation rewrites, refactors, and performance work are separate follow-ups. Offer them; do not fold them in silently. The audit may point at a fix; it does not perform one unless the user explicitly changes the task.

## References

| File | Read it when |
| --- | --- |
| `references/origin.md` | You need the source advice and what this skill does and does not take from it. |
| `references/investigation.md` | Before the coverage pass, and again before reconstructing or testing a machine. Holds search patterns, the machine record schema, and the check catalogue. |
| `references/tla-plus.md` | A TLA+ model is requested or clearly useful. |
| `references/report-template.md` | Before writing `report.md`. |

## Source

"LLMs are making formal software verification feasible at a much larger scale" — Anthropic Frontier Red Team with [Theorem](https://theorem.dev/), published 2026-10-22, <https://www.anthropic.com/research/formal-verification>. It reports Rocq proofs over compiled RISC-V (239 entry points in 123 OSS-Fuzz libraries, ≤64 MB inputs, single-threaded static Linux binaries) and names its trusted base as the ISA/OS models, the theorem statements, and the proof checker. This skill takes only its framing — scoped claims, trusted-base review, test-derived specs, reuse with provenance. TLC checking here is a different method and gains no credibility from those numbers, which are the article's claims, not this skill's.
