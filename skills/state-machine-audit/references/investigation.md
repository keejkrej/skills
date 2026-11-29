# Investigation: coverage, reconstruction, and checks

This is the working reference for steps 2–5 of `SKILL.md`. Read the coverage section before the first search, and the record schema and checks before writing a machine up.

## Contents

- [Coverage method](#coverage-method)
- [Discovery log and coverage ledger](#discovery-log-and-coverage-ledger)
- [Search matrix](#search-matrix)
- [Writers and readers](#writers-and-readers)
- [Machine record schema](#machine-record-schema)
- [Reconstruction discipline](#reconstruction-discipline)
- [Check catalogue](#check-catalogue)
- [Requirement provenance](#requirement-provenance)
- [Prioritization](#prioritization)
- [Sampling and honest coverage claims](#sampling-and-honest-coverage-claims)
- [Anti-patterns](#anti-patterns)

## Coverage method

Coverage is built by walking **strata** (the inventory categories in `SKILL.md`) and, inside each, working from persistence outward. A defensible order:

1. Read the repository layout and name each deployable unit: apps, services, packages, workers, jobs, migrations, infrastructure.
2. Enumerate the persistence schema. Status columns, enums, and lifecycle timestamps are the densest source of named and unnamed state.
3. Enumerate entrypoints that mutate: routes, handlers, consumers, webhooks, cron, CLI, admin tooling, scripts, backfills.
4. Enumerate outbound effects and the coordination primitives around them.
5. Enumerate explicit machinery so it is not mistaken for the whole inventory.
6. Only then read business logic in depth, starting from the writers found above.

The order matters because business logic names its concepts, while the schema and entrypoints expose states nobody bothered to name. Reading logic first produces a flattering inventory of the machines the authors know about.

Close the loop: after reconstruction, every enum in the schema and every consumer/entrypoint should map to a machine, be explicitly ruled out with a reason, or be logged as not examined. That closure is what separates "inventory" from "sample".

## Discovery log and coverage ledger

Keep two tables in your working notes; the report includes a condensed version.

**Discovery log** — one row per query or pattern:

| ID | Query or pattern | Scope | Hits | Reviewed | Machines found | Note |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | `status` column grep | `db/migrations/` | 14 | 14 | 4 | 9 rows are enum values, 5 are copies in views |
| D2 | queue consumer registration | `apps/worker/` | 6 | 6 | 3 | one consumer wraps two machines |

**Coverage ledger** — one row per stratum or meaningful sub-area:

| Stratum / area | Paths examined | Status | Machines |
| --- | --- | --- | --- |
| Persistence: `orders` | `db/schema.sql`, `db/migrations/*` | covered | M1, M2 |
| Scheduled jobs | `apps/worker/cron/` | examined-empty | none |
| Billing provider sync | `services/billing/` | not examined | unknown |

Statuses: `covered`, `examined-empty`, `not-examined`, `blocked` (with the blocker). Counts must come from what you actually opened, not from what the search returned.

## Search matrix

These patterns are starting points, not the inventory. Run them over the target revision, excluding vendored and generated paths, and follow every hit to its writer.

| Target | Patterns / places |
| --- | --- |
| Named status | `status`, `state`, `phase`, `stage`, `lifecycle`, `result`; SQL `CREATE TYPE ... AS ENUM`; `CHECK (... IN (...))`; ORM enum declarations |
| Status vocabulary | the literal values found in schema/enums, searched as strings to find comparisons and writes the type system misses |
| Lifecycle timestamps | `(deleted\|archived\|published\|paid\|shipped\|completed\|expires\|revoked\|verified\|confirmed)_at`, `timestamp null`, `datetime null` |
| Boolean state | `is_[a-z]`, `has_[a-z]`, `can_[a-z]`, `enabled`, `disabled`, `active`, `inactive`, `archived`, `verified` |
| Retries | `retry`, `attempt`, `max_attempts`, `maxAttempts`, `backoff`, `jitter`, `dead_letter`, `poison` |
| Queues and jobs | `enqueue`, `dequeue`, `publish`, `subscribe`, `consumer`, `worker`, `job`, `outbox`, `visibility_timeout`, `ack`, `nack` |
| Locking and concurrency | `FOR UPDATE`, `lock`, `lease`, `claim`, `advisory`, `version`, `optimistic`, `compare_and_set`, `SERIALIZABLE` |
| Sessions and tokens | `session`, `token`, `refresh`, `expires`, `revoked`, `jti`, `oauth` |
| Webhooks and callbacks | `webhook`, `callback`, `signature`, `event_type`, `idempotency`, `replay` |
| Provider mirrors | provider SDK names, `synced_at`, `provider_status`, `external_id`, status-mapping functions |
| Scheduling | `cron`, `schedule`, `every`, `setInterval`, `sweep`, `reaper`, `timeout` |
| Explicit machinery | statechart libraries, workflow/saga engines, step functions, queue framework config |
| Intent claims | `README`, `docs/`, ADRs, OpenAPI/proto comments, tests and fixtures for the same fields |

Schema-level facts beat string searches: a column default, a `NOT NULL`, or a missing constraint changes which states are reachable. Read the current schema, then the migrations that produced it, including backfills and destructive changes.

## Writers and readers

For each candidate field or group, build a writer map before writing transitions.

| Surface | Writer (`path:line`) | Trigger | Guard | Sets | Side effect | Transaction |
| --- | --- | --- | --- | --- | --- | --- |
| `orders.status` | `api/orders.ts:88` | `POST /orders/:id/cancel` | owner, status in `(pending, paid)` | `cancelled` | refund enqueue | yes |
| `orders.status` | `worker/ship.ts:41` | fulfillment callback | none beyond payload | `shipped` | email | no |

What to capture per writer:

- Entry path: route, consumer, scheduler, admin endpoint, migration, script.
- Guard: authorization, validation, status precondition, feature flag, tenant scope, provider response.
- Field set and whether it is a blind write, a partial update, or a compare-and-set.
- Side effects and their ordering relative to the write, and whether they are inside the transaction.
- Error handling: what remains when the side effect fails or the process dies.

Then inventory readers. Readers encode assumptions that act like guards: a dashboard that treats `paid_at IS NOT NULL` as paid, a job that selects `WHERE status = 'pending'` and never sees a new status, an authorization check that trusts a boolean. A reader that disagrees with a writer is a consistency finding.

Cross-layer checks:

- Defaults at insert and at migration time (`DEFAULT 'pending'`, backfilled values) can create states no runtime path writes.
- ORM lifecycle hooks, model callbacks, and database triggers may transition state invisibly in application code.
- Validation in the API and constraints in the database can disagree; the database wins for reachable states.
- Soft delete, cascade, and retention jobs are writers too.
- Admin/manual tooling often bypasses the guard the public path enforces; treat it as a writer with its own rules.
- Multi-tenant scope: a machine may be per-row, per-tenant, or global; the same code can behave differently at each scope.

## Machine record schema

Use one record per machine. A table plus short prose is easier to verify than prose alone.

| Field | Content |
| --- | --- |
| ID and name | Stable ID (`M1`), human name, and the concept it controls |
| Representation | `explicit`, `implicit`, or `hybrid`, plus where the values are declared (type, schema, constants, guarded writes) |
| Owner and scope | Subsystem(s) that write it; per-row / per-tenant / global; shared across services? |
| States | Observed values and derived states, including `unset`, soft-deleted, and legacy backfill values |
| Events | Inbound triggers that can change it: user action, webhook, job, timeout, admin |
| Guards | Ordered conditions evaluated before the write, including auth and validation |
| Transitions | `from` → event → guard → `to`, with side effects and evidence per row |
| Illegal / ambiguous | Events arriving in states with no handler; whether they are rejected, ignored, or throw; transitions with guards that can overlap |
| Terminal behavior | What is terminal in code vs what is intended; can a terminal state be left? |
| Retry and duplicate | Attempt limits, backoff, dedupe and idempotency keys, replay handling |
| Time | Expiry, timeout, lease renewal, clock source, timezone, sweeper cadence |
| Concurrency | Locks, isolation, CAS, lost-update risk, atomicity boundary |
| Side effects | Emails, payments, provisioning, published events, and ordering guarantees |
| Evidence | Index of every `path:line` used |
| Confidence | `confirmed` (traced and reachable), `probable`, or `suspected` |
| Requirement source | Per rule: code, docs, test, or assumption |
| Unknowns | What could not be determined and what evidence would settle it |

Transition rows are the core. Write them in evaluation order, not alphabetically, and quote the decisive guard expression rather than paraphrasing it. Derived state gets its own note: when several booleans form a state, record the precedence the readers use.

## Reconstruction discipline

- **Read guards in execution order.** A check that runs after the write does not guard it. Short-circuit evaluation matters when a later condition assumes an earlier one succeeded.
- **Distinguish unset from false.** Nullable columns, missing keys, and zero values often mean different states than the defaults suggest.
- **Assume comments and names can be stale.** Type names describe intent at authoring time; the writer set describes reality.
- **Treat tests as asserted examples.** A test proves that a path exists, not that it is the only path or that the assertions match production data.
- **Follow configuration.** Environment flags, plan tiers, provider modes, and tenant settings select different guard branches. Record which branch is default and whether a non-default branch is reachable in production.
- **Include failure paths.** Catch blocks, rollback gaps, and retries that occur outside the transaction create states the happy path never mentions.
- **Account for old data.** A migration or backfill may produce values the current code cannot produce and may not handle.
- **Keep the external system in the model when it is part of the state.** A local `paid` flag mirrored from a provider is one machine with two writers, one of which is a network call that can arrive twice or out of order.
- **Never silently resolve contradictions.** If two writers disagree, the reconstruction has both rows and a conflict note; the finding explains the consequence.

## Check catalogue

Run the checks that apply and record the reason for any that do not. Safety invariants come first; liveness and operability follow.

| # | Check | Question | Typical finding |
| --- | --- | --- | --- |
| 1 | Safety invariant | What must never be true? One active lease, one charge, no terminal → active, no shipment before payment | Two writers can each satisfy their own guard and violate the global property |
| 2 | Reachability and dead ends | Is every declared state reachable? Does every non-terminal state have an outgoing path? | A state only old data can reach; an error state with no retry or manual exit |
| 3 | Idempotency and duplicates | What happens when the same event arrives twice? Is the dedupe key scoped correctly? | At-least-once delivery re-runs a side effect; dedupe key ignores tenant or event type |
| 4 | Ordering and staleness | Can an older event overwrite a newer one? Is there a version or sequence check? | Late webhook reverts a cancellation; retry with stale payload wins |
| 5 | Races and atomicity | Is the check-then-act window protected? Does the transaction cover every write it must? | Double-claim between two workers; read-modify-write lost update |
| 6 | Partial failure | What state remains if the process dies between the write and the side effect? | Paid locally, never provisioned; dual write with no outbox |
| 7 | Overlapping writers | Do two subsystems write the same field under different rules? | Admin tool skips a guard; sync job resets local status |
| 8 | Time | Who enforces expiry? Clock source, timezone, sweeper interval, lease renewal | Expired lease still honored; expiry only checked by a job that can be late |
| 9 | Provider divergence | Can local and provider disagree? Are unknown provider states handled? | Local `refunded`, provider `failed`; unknown enum value crashes the handler |
| 10 | Authorization and visibility | Do state-dependent permissions hold on every path? | A user can force a transition the UI hides; a read leaks a draft |
| 11 | Deletion and retention | What happens to in-flight work when the row is deleted or redacted? | Consumer resurrects a deleted record; audit trail lost |
| 12 | Operability | Can stuck states be detected and resolved? Are manual transitions logged? | No query or alert distinguishes stuck from slow |

For each finding, name the check, the concrete sequence, the evidence, and whether the sequence was observed, traced, or only suspected. A check that cannot be evaluated because evidence is missing belongs in unknowns, not in the defect list.

## Requirement provenance

Every rule in a reconstruction has one of four sources:

| Source | Meaning | Use in findings |
| --- | --- | --- |
| Code | Enforced by a guard, constraint, trigger, or permission at runtime | Observed behavior; safe to call a defect when it violates a stated invariant |
| Docs / ADR | Claimed in prose or design material | Disagreement with code is an ambiguity or drift finding, not automatically a code bug |
| Test | Asserted for a sampled path | Shows intent for that path; absence elsewhere is a coverage gap |
| Assumption | Reasonable but unconfirmed product intent | Ask before assigning severity; never present as fact |

Separate "the code allows X" from "X is wrong". The first is observation. The second needs a requirement. When the requirement is missing, the finding is "undefined case" with a product question attached.

## Prioritization

Score each finding on severity and confidence, then order by the product. Do not inflate a style preference into a correctness issue.

| Severity | Meaning |
| --- | --- |
| Critical | Irreversible harm on a plausible path: double charge, data loss, unauthorized state change |
| High | Stuck, duplicated, or inconsistent state on a common path, or an unhandled event that is expected from a provider |
| Medium | Edge case, operational burden, recovery requires manual intervention |
| Low | Clarity, naming, redundant representation with no observed behavioral consequence |

| Confidence | Meaning |
| --- | --- |
| Confirmed | Traced end to end and reachable with the current code and configuration |
| Probable | Code path is clear; environment, data, or provider behavior not verified |
| Suspected | Inferred from structure; needs runtime evidence or a reproduction |

Type each finding as `defect`, `unspecified case`, `ambiguity`, `coverage gap`, or `maintainability`. A critical-severity suspected issue is still a question; say what evidence would raise it to confirmed.

## Sampling and honest coverage claims

When the audit is time-boxed, sample by consequence, not convenience:

1. Money, identity, authorization-adjacent, and irreversible effects.
2. Cross-service and async protocols, where duplicate and ordering failures live.
3. Long-lived lifecycle entities (subscriptions, accounts, deployments).
4. High-write-volume CRUD with retries.
5. Reporting and derived read models.

Declare the sample: strata covered, machines found versus reconstructed, entrypoints not opened, and the reason. "Prioritized over payment, fulfillment, and auth; notification and analytics not examined" is an honest and useful coverage statement. "All state machines" is only allowed when the closure check above passes across every enumerated stratum, and even then the report says which revision and which runtime branches were out of reach.

If access is blocked (private provider docs, missing service, unreadable generated code), record it as `blocked` with the specific blocker and what would unblock it. Blocked areas do not become silent omissions.

## Anti-patterns

- Grepping enum names and calling the result an inventory.
- Trusting the type name, the comment, or the doc over the writer set.
- Describing the intended statechart instead of the executed one.
- Reporting an unreachable code path as a live bug without saying it is unreachable.
- Treating every long conditional or boolean pair as a defect.
- Letting the proposed fix leak into the reconstruction.
- Building a TLA+ model before the transitions are reconstructed.
- Claiming exhaustive coverage without a discovery log.
- Omitting a stratum because it looked boring.
