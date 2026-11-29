# Report template

Copy this into `.agents/formal-verification-audit/report.md` and replace every placeholder. Keep the numbered order. Delete a section only when it genuinely does not apply, and say why in one line rather than leaving a silent gap. Facts live in sections 1–7; recommendations live in section 8 and never leak upward.

# Formal verification audit: `<repo>`

| | |
| --- | --- |
| Target | `<repo path>` at `<revision / branch / commit>` |
| Date | `<YYYY-MM-DD>` |
| Mode | read-only audit; all run-created files under `.agents/formal-verification-audit/` |
| Audit status | `<complete / partial / blocked>` |
| Coverage | `<exhaustive / prioritized/sampled>` |
| Formalization | `<checked-clean / checked-violation / inconclusive / unchecked / not-requested>` |

## 1. Executive summary

`<Three to six sentences: what was audited, how many machines were found and reconstructed, the dominant risk pattern, and the most consequential finding. State the coverage limit here, not only in section 2.>`

| Count | Value |
| --- | --- |
| Strata examined | `<n>` of `<n>` |
| Candidate machines inventoried | `<n>` |
| Machines reconstructed | `<n>` |
| Machines partially reconstructed | `<n>` |
| Prioritized findings | `<n>` |
| Confirmed high/critical findings | `<n>` |
| Models `checked-clean` / `checked-violation` / `inconclusive` / `unchecked` | `<n>` / `<n>` / `<n>` / `<n>` |

| ID | Severity | Finding | Machine |
| --- | --- | --- | --- |
| F1 | `<Critical/High/Medium/Low>` | `<one line>` | M1 |

If the audit is partial, the summary says what was not examined before it lists any success.

## 2. Scope and coverage

### In scope

- `<services, packages, schema areas, runtime entrypoints>`

### Out of scope

- `<areas deliberately excluded, with the reason: separate service, no access, different concern>`

### Method

Discovery ran over `<revision>` against the strata defined for this audit. The log below records patterns, scope, hit counts, and what was reviewed.

| ID | Query or pattern | Scope | Hits | Reviewed | Machines found |
| --- | --- | --- | --- | --- | --- |
| D1 | `<pattern>` | `<path>` | `<n>` | `<n>` | M1, M2 |

### Coverage ledger

| Stratum / area | Paths examined | Status | Machines | Note |
| --- | --- | --- | --- | --- |
| Persistence | `<paths>` | `<covered / examined-empty / not-examined / blocked>` | M1 | |

### Coverage statement

`<One honest sentence. Examples: "Every status enum and every queue consumer in apps/api and apps/worker was examined; admin scripts and the analytics pipeline were not. Coverage is prioritized, weighted toward payment and fulfillment." Or, when exhaustive: "Every stratum was examined across the repository; generated clients and vendored code were excluded. Closure: each schema enum and consumer maps to a machine or a recorded rule-out.">`

### Blockers

`<Missing access, unavailable services, private provider docs. If none, say none.>`

## 3. Architecture and writer map

`<Short description of how state moves between the surfaces below. Name the stores, the async boundary, and any external system that can write state.>`

| State surface | Store | Writers (`path:line`) | Readers | Notes |
| --- | --- | --- | --- | --- |
| `orders.status` | `orders.status` column | `api/orders.ts:88`, `worker/ship.ts:41` | `api/orders.ts:140`, `jobs/reaper.ts:22` | two writers, different guards |

Add a diagram only if it clarifies the writer topology. Flowcharts are usually better than state diagrams here.

```mermaid
flowchart LR
  API[API handlers] --> DB[(orders.status)]
  WH[Provider webhook] --> DB
  DB --> Worker[fulfillment worker]
```

## 4. Machine inventory

| ID | Machine | Representation | States | Writers | Scope | Risk | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M1 | `<order lifecycle>` | `<explicit / implicit / hybrid>` | `<n>` | `<n>` | `<per-row / per-tenant / global>` | `<Critical/High/Medium/Low>` | `<reconstructed / partial / not examined>` |

`<One line on how the inventory was closed: e.g. "All 14 status-bearing columns and all 6 queue consumers are represented above; scripts/backfill_2024.sql is recorded under M3.">`

## 5. Per-machine reconstruction

Repeat this block per machine. Use one transition table per machine; long machines may split by event source, but keep the state set in one place.

### M1 — `<machine name>`

| | |
| --- | --- |
| Representation | `<explicit / implicit / hybrid>` — `<where values are declared>` |
| Owner | `<subsystem(s)>` |
| Scope | `<per-row / per-tenant / global>` |
| Confidence | `<confirmed / probable / suspected>` |
| Requirement source | `<code / docs / tests / assumption — per rule, note deviations>` |

**States**

| State | Meaning | How it is represented | Reachable? |
| --- | --- | --- | --- |
| `pending` | `<meaning>` | `<enum / boolean combination / timestamp null>` | `<yes / only via backfill / no>` |

**Transitions**

| # | From | Event | Guard | To | Side effects | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | `pending` | cancel request | owner and status in `(pending, paid)` | `cancelled` | refund enqueued | `api/orders.ts:88` |

**Illegal and ambiguous cases**

| Event in state | Current behavior | Intended? | Evidence |
| --- | --- | --- | --- |
| `ship` while `cancelled` | ignored by handler, 200 returned | `<unknown>` | `worker/ship.ts:41` |

**Terminal, retry, and duplicate behavior**

`<Which states are terminal in code, whether they can be left, attempt limits, backoff, dedupe scope, replay handling.>`

**Time and concurrency**

`<Expiry and timeout enforcement, clock source, lease renewal, transaction boundary, isolation, compare-and-set, lost-update exposure.>`

**Conflicts and derived state**

`<Where two guards disagree, where booleans can contradict, which precedence readers apply. Do not resolve the conflict here.>`

**Requirement provenance**

- `<Rule>: code at <path:line> / docs at <path> / test at <path> / assumption, needs product confirmation.`

**Unknowns**

- `<What could not be determined; what evidence would settle it.>`

If a state diagram is clearer than the table, add it here and mark edges that the code does not clearly guard.

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> paid: payment captured
  pending --> cancelled: cancel
  paid --> shipped: fulfillment callback
  paid --> cancelled: cancel (guard unverified)
  note right of cancelled: no outgoing edge in code
```

## 6. Prioritized findings

Order by severity, then confidence. Each finding is an observation with impact; the fix is in section 8.

| ID | Machine | Type | Severity | Confidence | Summary |
| --- | --- | --- | --- | --- | --- |
| F1 | M1 | `<defect / unspecified case / ambiguity / coverage gap / maintainability>` | `<Critical>` | `<Confirmed>` | `<one line>` |

### F1 — `<finding title>`

- **Machine:** M1
- **Type / severity / confidence:** `<type>` / `<severity>` / `<confidence>`
- **Requirement source:** `<code invariant at path:line / doc at path / test at path / assumption>`

**Observed**

`<What the code does, stated as fact, with the decisive condition quoted.>`

**Sequence**

1. `<event>`
2. `<guard evaluates ...>`
3. `<write at path:line>`
4. `<side effect or inconsistent reader>`

**Impact**

`<Consequence in product terms: duplicate charge, stuck order, lost notification. Say which path is affected and how often it is plausible, without inventing frequency data.>`

**Evidence**

- `<path:line>`
- `<path:line>`

**Open questions**

- `<Only if the finding depends on unconfirmed product intent.>`

Do not put a proposed fix in this section. A one-line pointer to `R1` is enough.

## 7. Formal models and check status

| Model | Machine | Question | Invariants / properties | Bounds | Command | Result | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `specs/JobLease.tla` | M1 | `<can two workers own one job?>` | `AtMostOneOwner`, `OwnerImpliesRunning` | 2 workers, 2 jobs, 2 attempts | `java -jar tla2tools.jar -config JobLease.cfg JobLease.tla` | `<n>` distinct states, no error | `checked-clean` |

**Claim** — fill this before reading any result. A result is valid only for this tuple. **With more than one model row, repeat Claim, Trusted base, Abstraction mapping, and Limits per model** under a `### <model>` heading; if blocks are shared, label each as shared or give the per-model override, so every row maps to exactly one property, bounds set, and identity.

| Field | Value |
| --- | --- |
| Property | `<exact invariant/property, and what a violation would mean>` |
| Coverage | `<entry points, actions, transitions the model represents>` |
| Bounds | `<inputs, actors, jobs, attempts, time steps>` |
| Environment assumptions | `<scheduler/fairness, runtime, store, OS, provider, clock>` |
| Exclusions | `<what the claim leaves out, with reason>` |
| Identity | `<target revision + module/config version or hash + checker version>` |
| Staleness | `<current / stale since <change>>` |

**Trusted base**

`<One to three lines: the property statement, the model body semantics (actions, guards, frames, Next, fairness), the mapping, the checker and version, and the external assumptions (runtime, hardware, OS, library, provider) a reader must accept. TLC gives finite-state model checking of an abstraction, not a proof about code, and not "bug-free".>`

**Abstraction mapping**

| Model element | Implementation evidence | Abstraction choice | Consequence |
| --- | --- | --- | --- |
| `<Workers>` | `<worker/pool.ts:30>` | `<two symmetric workers>` | `<races above two workers not searched>` |

**Limits**

`<What the model omits, what the bounds do not cover, and what a clean result therefore does not establish. If no model was built, replace this section with one line: "No model was requested; reasoning about concurrency is limited to the sequences in section 6.">`

Status labels are `checked-clean`, `checked-violation`, `inconclusive`, `unchecked`, and `not-requested`. An unexecuted model is `unchecked`; a run that started but did not finish is `inconclusive`. Neither is described as verified. A clean check is evidence about the bounded abstraction, not proof that the implementation is correct. When implementation, property, bounds, semantics, or assumptions change, mark the result stale and re-check; do not carry an old green forward.

## 8. Recommendations

Separate from the facts above. Order by risk reduction per unit of change. Each recommendation names the finding it addresses and the evidence that would confirm the fix.

### R1 — `<action>`

- **Addresses:** F1
- **Change:** `<smallest change that closes the gap: add a guard, a constraint, a dedupe key, a terminal state, an outbox row>`
- **Why this before the rest:** `<risk reduced, reversibility, blast radius>`
- **Confirmation:** `<test, reproduction, or model run that would show the finding is closed>`
- **Do not:** `<adjacent change that would expand scope>`

Recommendations may propose a fuller redesign, but label it as a redesign with its own cost and migration risk. Do not present a redesign as the only reading of the findings.

## 9. Unknowns and open questions

| ID | Unknown | Why unresolved | What would settle it | Owner |
| --- | --- | --- | --- | --- |
| U1 | `<is shipping after cancel intended?>` | `<no doc, conflicting tests>` | `<product decision or provider contract>` | `<product>` |

Coverage gaps belong here too when they are not findings: an unexamined service, a generated module, a runtime branch that could not be reached.

## Appendix A — Evidence index

| Path | Lines | Used for |
| --- | --- | --- |
| `<path>` | `<12-40>` | M1 transitions |

## Appendix B — Full discovery log

`<Optional. Include the complete search log when coverage is claimed exhaustive or when the condensed table in section 2 omits reviewed-but-empty areas.>`
