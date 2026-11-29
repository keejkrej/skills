# TLA+ formalization

Read this before writing a model. The goal is narrow: state the reconstructed machine precisely enough that a checker can search its interleavings, and record honestly what the model does and does not cover. The model is a second opinion on the reconstruction, not a replacement for it.

## When to model

Model when at least one is true:

- The user asked for a TLA model or formal specification.
- The machine has concurrent actors, retries, duplicate delivery, or cross-service transitions where prose reasoning is unreliable.
- A safety property is disputed or expensive to get wrong (money, entitlements, irreversible provisioning).
- A proposed change needs a specification to argue against before code is written.

Do not model a single-writer CRUD enum with no concurrency, no retries, and no external actor. A bounded search over states nobody can reach adds cost without reducing risk. When an explicit statechart already exists and is trustworthy, model the risky protocol around it instead of restating it.

Formalization is step 6, after reconstruction. A model written from the schema alone encodes guesses; a model written from the reconstruction has evidence behind each action.

## The claim before the model

Write the claim down before writing an action. If it does not fit in a short table, the question is not ready to model.

| Field | Content |
| --- | --- |
| Property | The invariant or temporal property stated exactly, and what a violation would mean in product terms |
| Coverage | The entry points, actions, and transitions the model claims to represent |
| Bounds | Inputs, actors, jobs, attempts, and time steps the check covers |
| Environment | Scheduler/fairness, runtime, store, OS, provider, and clock assumptions the claim relies on |
| Exclusions | Behaviors deliberately outside the claim, each with a reason |
| Identity | Target revision, module and config version or hash, checker and version, exact command |

A checked result belongs to exactly that tuple. If the implementation, the property, the bounds, the modeled semantics, or an assumption changes, the result is stale: re-run before citing it, or label it stale and say what changed. "Formally verified" is not a synonym for bug-free; a clean check is a clean check of this claim.

Reusing model text — a shared module, invariant, or earlier model — is allowed with its source, revision, and compatible semantics, bounds, and assumptions. What matters is status: carrying a checked result into this target as evidence requires a fresh check, whereas a run with no checker may still reuse text and label the model **unchecked**. A clean result elsewhere does not transfer.

## Trusted base

List what a reader has to trust, and keep it reviewable: the exact property statement, the model body's semantics (handwritten `Init`, actions, guards, frames, `Next` and its fairness), the modeled semantics and mapping to code, the checker and version, and every external assumption about runtime, hardware, OS, library, or provider. Unlike generated proof output, a TLA+ model body is checker input: review its actions and guards against the reconstruction, not just its size. What is mechanical here is trace length and state count, not the model's meaning.

For TLC this is finite-state model checking of a bounded abstraction. It is not a proof about source code or binaries, and a clean run must not be described as "verified code". The Anthropic/Theorem work this skill draws on proves properties over compiled RISC-V instructions in Rocq, with a different trusted base (ISA and Linux semantics, theorem statements, proof checker). That is a different, in places stronger, method: do not import its numbers, its language, or its credibility into a TLC result. Its economy of not reviewing generated proof volume does not transfer, because a TLA+ model body is hand-written specification rather than generated output.

## Tooling and consent

- Check what exists before planning a run: `java -version`, `tla2tools.jar` on disk or on a known path, `tlc` on `PATH`.
- Do not install Java, TLA+, an IDE, or a package that bundles them without explicit consent. Installing changes the user's environment and is outside a read-only audit.
- If a checker is unavailable and the user declines installation, write the model if it is still useful and label it **unchecked**. State the exact reason: no Java runtime, no `tla2tools.jar`, or permission not given.
- Record the tool and version used, the exact command, the constants, and whether the run completed.
- An alternative checker is acceptable if the report names it and its output. TLC is the default because it ships with the tools.
- If the model is written in PlusCal, record the translation command and keep both the PlusCal source and the generated TLA+ module; the checked artifact is the generated module plus its config.

## Bounded abstraction

Every model is smaller than the code. Choose the abstraction deliberately and write down the loss.

1. **Pick the property first.** Write the safety invariant in one sentence before choosing variables. Variables exist to express that invariant and the actions that threaten it.
2. **Bound the actors.** Two workers, two jobs, two attempts are usually enough to expose interleaving bugs. Symmetry reduction makes interchangeable actors cheap.
3. **Bound the data.** Finite sets of IDs; a small enum of statuses; a counter instead of a timestamp.
4. **Choose granularity at committed effects.** One transaction is one atomic action. If two writes can be observed separately by another actor, they are two actions. If the code can crash between them, they are two actions with a crash action between.
5. **Model the doubt, not the decoration.** If duplicate charging is the question, do not represent charges as a set: a set silently deduplicates the exact bug you are hunting. Use a sequence or a counter and assert at-most-once over it.
6. **Make failure a first-class action.** Duplicate delivery, reordering, timeout, crash, and stale lease are actions, not comments. A model without them proves properties of a system that cannot fail.

The abstraction mapping is mandatory and belongs in the report:

| Model element | Implementation evidence | Abstraction choice | Consequence |
| --- | --- | --- | --- |
| `Workers = {w1, w2}` | `worker/pool.ts:30`, pool size from env | two symmetric workers | interleavings up to two workers; three-way races not searched |
| `Jobs = {j1, j2}` | `orders` rows | two jobs, no shared customer | per-row independence assumed; cross-row coupling not modeled |
| `MaxAttempts = 2` | `RETRY_MAX` default 3 | bound 2 | attempt-3 boundary not checked |
| `MaxClock = 2`, `clock` | wall clock plus cron sweep | bounded monotone counter with `Tick` | real-time drift, timezone, scheduler latency not modeled; the bound is not a duration |
| `Claim(w, j)` | `service/claim.ts:120` in one transaction | atomic compare-and-set | valid only if the transaction really is atomic; see note |
| `Complete(j)` | `worker/complete.ts:55` | status write with the effect treated as post-commit | effect failure after commit not modeled |
| — | email side effect | omitted | duplicate email not checked |

Every model action maps to a reconstructed transition with `path:line`, and every reconstructed transition either maps to an action or is listed as omitted with the reason. An unmapped action is a modeling decision to defend, not a detail to skip.

## Module shape

Constants, variables, `Init`, `Next`, invariants. Keep the spec readable; comments carry the evidence paths. This skeleton is illustrative — it is not tied to a specific repository and is not meant to be copied unexamined.

```tla
---- MODULE JobLease ----
EXTENDS Naturals, FiniteSets

CONSTANTS Workers, Jobs, MaxAttempts, MaxClock

VARIABLES state, owner, attempts, clock

vars == <<state, owner, attempts, clock>>

TypeOK ==
    /\ state    \in [Jobs -> {"queued", "running", "done", "failed"}]
    /\ owner    \in [Jobs -> SUBSET Workers]
    /\ attempts \in [Jobs -> 0..MaxAttempts]
    /\ clock    \in 0..MaxClock

Init ==
    /\ state    = [j \in Jobs |-> "queued"]
    /\ owner    = [j \in Jobs |-> {}]
    /\ attempts = [j \in Jobs |-> 0]
    /\ clock    = 0

\* service/claim.ts:120 -- single transaction, guarded by status and empty owner
Claim(w, j) ==
    /\ state[j] = "queued"
    /\ owner[j] = {}
    /\ state' = [state EXCEPT ![j] = "running"]
    /\ owner' = [owner EXCEPT ![j] = {w}]
    /\ UNCHANGED <<attempts, clock>>

\* worker/complete.ts:55
Complete(j) ==
    /\ state[j] = "running"
    /\ state' = [state EXCEPT ![j] = "done"]
    /\ owner' = [owner EXCEPT ![j] = {}]
    /\ UNCHANGED <<attempts, clock>>

\* worker/retry.ts:31 -- requeue below the attempt bound
Requeue(j) ==
    /\ state[j] = "running"
    /\ attempts[j] < MaxAttempts
    /\ state'    = [state EXCEPT ![j] = "queued"]
    /\ owner'    = [owner EXCEPT ![j] = {}]
    /\ attempts' = [attempts EXCEPT ![j] = attempts[j] + 1]
    /\ UNCHANGED clock

\* worker/retry.ts:44 -- exhausted attempts become terminal
Fail(j) ==
    /\ state[j] = "running"
    /\ attempts[j] = MaxAttempts
    /\ state' = [state EXCEPT ![j] = "failed"]
    /\ owner' = [owner EXCEPT ![j] = {}]
    /\ UNCHANGED <<attempts, clock>>

\* models the passage of time; bounded so the state space stays finite
Tick ==
    /\ clock < MaxClock
    /\ clock' = clock + 1
    /\ UNCHANGED <<state, owner, attempts>>

Next ==
    \/ \E w \in Workers, j \in Jobs: Claim(w, j)
    \/ \E j \in Jobs: Complete(j) \/ Requeue(j) \/ Fail(j)
    \/ Tick

Spec == Init /\ [][Next]_vars

AtMostOneOwner == \A j \in Jobs: Cardinality(owner[j]) <= 1
OwnerImpliesRunning == \A j \in Jobs: owner[j] /= {} => state[j] = "running"

====
```

Notes that matter more than the syntax:

- Every variable must have a constrained next value in each action: either assign `x' = ...` or include `x` in an `UNCHANGED`. This is not only a syntax concern. A primed variable left unconstrained can take an arbitrary value in the next state, which introduces behavior the implementation cannot produce and can generate spurious counterexamples. Conversely, silently adding `UNCHANGED` to a variable the action should update freezes it and hides a real transition. Check each action's frame explicitly against the writes in the reconstructed transition.
- `TypeOK` is not decoration. A type error in a state predicate often means the model is exploring values the implementation cannot represent.
- `owner` as a set of workers makes "two owners" expressible. If the implementation stores one nullable owner id, model the set only if a second writer could produce two; otherwise the abstraction is wrong.
- `Tick` is bounded by `MaxClock`. Without a bound, an incrementing counter makes the state space infinite and TLC never closes the search. With the bound, a state where every job is terminal and the clock is exhausted has no enabled action, so a config that sets `CHECK_DEADLOCK FALSE` is suppressing an expected terminal deadlock. Confirm it is intended; do not suppress a deadlock that might be a missing transition.
- The skeleton has no crash, duplicate, or lease-expiry action. Adding those is the point of a real model; the omission is visible in the mapping table.

## Invariants

Write the safety properties first, as state predicates over the model variables.

Properties often already exist outside the model: a fuzz or property test that must always pass, an RFC or protocol document, a reference implementation to compare against, an ADR. No-crash, idempotence, roundtrip, ordering, and equivalence are common shapes. Record the provenance next to each invariant and its limits: a test asserts what its author thought to check, so a requirement derived from it can be incomplete or wrong, and a passing suite says nothing about inputs it never generates. Prefer the artifact's stated rule over your paraphrase, and cite it.

| Kind | Example | Caution |
| --- | --- | --- |
| Mutual exclusion | `\A j: Cardinality(owner[j]) <= 1` | Trivial if the variable is a set assigned once; meaningful only when two actions can add owners |
| Terminal stability | `state[j] = "done" => ...` needs history or an action guard | State predicates cannot say "was never reopened"; guard the `Next` actions instead, or add a history variable |
| Effect uniqueness | `\A j: counts[j] <= 1` with an explicit counter | A set would deduplicate the bug away |
| Referential | `owner[j] /= {} => state[j] = "running"` | Catches partial writes that clear state but not owner |
| Per-entity bound | `\A j \in Jobs: attempts[j] <= MaxAttempts` | Often implied by `TypeOK`; keep it only if an action could exceed the bound |

An invariant that cannot fail is still worth keeping when it asserts a type or a coupling; label it as structural. The interesting invariant is the one a plausible interleaving can break.

Do not strengthen an invariant until the model fails; first confirm the property is actually required. A model tuned to pass has no evidential value.

## Fairness and liveness

Add liveness only for a property the user or the product actually requires, such as "every accepted job eventually reaches done or failed". Liveness needs fairness, and fairness is an assumption about the scheduler that the implementation may not satisfy.

```tla
EventuallyTerminal ==
    \A j \in Jobs:
        (state[j] \in {"queued", "running"}) ~> (state[j] \in {"done", "failed"})

FairSpec ==
    Init /\ [][Next]_vars
         /\ \A w \in Workers, j \in Jobs: WF_vars(Claim(w, j))
         /\ \A j \in Jobs: WF_vars(Complete(j)) /\ WF_vars(Requeue(j)) /\ WF_vars(Fail(j))
```

- `WF_vars(A)` means: if `A` stays enabled forever, it eventually happens. `SF_vars` is stronger and rarely justified.
- Fairness on the whole disjunction `Next` is weak and can hide starvation between actions; prefer per-action fairness for the action you claim must happen.
- Liveness under fairness assumes the system does not crash and the scheduler is fair. If crash tolerance matters, model `Crash` explicitly and state whether liveness excludes it.
- TLC checks temporal properties over the finite behavior graph; a liveness violation comes with a loop trace. Read the loop before concluding.
- Keep the liveness set small. Each property multiplies checking cost and each fairness assumption is a claim about the runtime.

## Configuration and bounds

Put constants in a `.cfg` next to the module, not in the module body.

```text
\* JobLease.cfg -- illustrative
SPECIFICATION Spec

CONSTANTS
    Workers = {w1, w2}
    Jobs = {j1, j2}
    MaxAttempts = 2
    MaxClock = 2

INVARIANTS
    TypeOK
    AtMostOneOwner
    OwnerImpliesRunning

CHECK_DEADLOCK
    FALSE
```

`SPECIFICATION Spec` tells TLC to check the temporal formula, including any fairness you added. Use `INIT Init` and `NEXT Next` instead only when you deliberately want to explore the raw action relation without the specification's fairness or stuttering behavior; do not mix the two styles in one config. Add a `PROPERTIES` block only when the module's `Spec` carries the fairness the property needs; a liveness property checked against an unfair spec fails for reasons that say nothing about the implementation.

- Start with the smallest bounds that can express the bug, then increase one dimension at a time. A run with millions of states is not more convincing if the abstraction is wrong.
- Record every constant value in the report. "Model checked" without bounds is not reproducible.
- Use `SYMMETRY` only for genuinely interchangeable values, and only if the invariants are symmetric. An asymmetric invariant plus symmetry reduction can hide violations.
- `CHECK_DEADLOCK FALSE` is a deliberate choice when a terminal state legitimately has no enabled action, for example when the bounded clock is exhausted and every job is done. Explain it. Do not suppress deadlock to hide a missing transition; if the deadlock state was not expected, that is a model or implementation finding.
- Keep one config per question. A config that checks five unrelated invariants makes a violation trace harder to attribute.

## Running TLC

With `tla2tools.jar` already present:

```sh
java -jar tla2tools.jar -config JobLease.cfg JobLease.tla
```

Equivalent classpath form:

```sh
java -cp tla2tools.jar tlc2.TLC -config JobLease.cfg JobLease.tla
```

Run TLC from `.agents/formal-verification-audit/specs/`, or pass `-metadir` with a path inside the artifact tree, so any checkpoint or metadata files it writes stay within the confined write boundary.

Record the exact command, tool version, constants, and result. Read the output for:

- `Model checking completed. No error has been found` — clean for these bounds and invariants.
- `N states generated, M distinct states found, 0 states left on queue` — the search closed. A non-zero queue with an early stop means checking started but did not complete: classify it `inconclusive`, not `unchecked`.
- `Error: Invariant <name> is violated` followed by a trace — a counterexample to triage.
- `Error: Deadlock reached` — a state with no enabled action. Decide whether that state is a real terminal condition, a missing action, or an artifact of the bounded clock; do not wave it away.
- `Temporal properties were violated` — a lasso-shaped trace; check fairness assumptions before blaming the implementation.
- A timeout, interruption, memory error, or early stop — the run is **inconclusive**, not clean and not `unchecked`. Reduce bounds or simplify, record how far checking got, and say what was reduced.

## Status labels

Use exactly one status per model, and `not-requested` when the report has no model:

| Label | Meaning | Required detail |
| --- | --- | --- |
| `checked-clean` | TLC completed with no violation for the stated bounds and invariants | Command, version, constants, states generated/distinct |
| `checked-violation` | TLC found a violation | Invariant/property, trace summary, triage result |
| `unchecked` | No checking occurred: no checker run began, or the model was never submitted to one | Reason: no runtime, no tools, no consent, or checking never started. Say explicitly that no run began |
| `inconclusive` | Checking started but did not finish or did not close the search: timeout, interruption, memory exhaustion, early stop | How far it got, the bound hit, and what remains unsearched; what was reduced or left unchecked |
| `not-requested` | No model was built (report-level status) | Why formalization was out of scope |

Never use "verified", "proven", or "correct" as a model status. A clean check is evidence about the abstraction. A stale result keeps its original status and is marked stale with what changed; staleness is not a sixth status.

## Triaging a counterexample

1. **Map the trace to implementation.** Translate each model action to its `path:line`. If the sequence is reachable in code, it is a confirmed finding; record it with the same evidence standard as any other finding.
2. **Check for an abstraction artifact.** The implementation may prevent the interleaving the model allowed: a transaction that is actually atomic, a lock the model omitted, a constraint the model did not encode. Fix the model only with evidence, and record the change and why.
3. **Check the specification.** The invariant may be stronger than the product requires, or the fairness assumption may be wrong. Confirm with the requirement source; do not silently weaken the invariant to make the run green.
4. **If the trace is unreachable but suspicious**, record it as suspected with the missing evidence. Do not upgrade it to confirmed because a model found it.

Keep a model-change log in the report: revision, what changed (model, spec, bounds, semantics), the evidence that justified it, and whether earlier results still stand. Preserve the intended property across revisions instead of adjusting it to fit the model. A patch that makes a run green by changing what is asserted, by loosening a bound that hid the interleaving, or by editing the implementation to satisfy the model is not evidence — it is the failure mode the source article calls reward hacking. Never weaken the property or the code merely to obtain a clean result; re-check after any change and mark superseded runs stale.

## What a check does not establish

- It does not prove the implementation matches the model. The mapping is a human argument, and any unmapped behavior is outside the check.
- It does not exceed its bounds. Two workers and two jobs do not cover three, and a bounded attempt counter does not cover an unbounded one.
- It does not model real time, network partitions, or scheduler behavior unless you added actions for them.
- It does not validate the requirement. A clean check of the wrong invariant is a clean check of the wrong invariant.
- It does not replace the reconstruction, the findings, or the unknowns list. The report's factual sections stand on code evidence.
- It does not survive change. A result is bound to the revision, model/config identity, bounds, and assumptions it ran under; after any of those move, the old result is stale, not current.

State the limits in the same section as the result, tied to the claim identity from above. The honest sentence is: "TLC found no violation of `AtMostOneOwner` and `OwnerImpliesRunning` for two workers, two jobs, and at most two attempts at revision `<sha>`; the abstraction omits lease expiry and email delivery, so duplicate delivery after expiry remains unmodeled."
