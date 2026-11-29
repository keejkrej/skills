# formal-verification-audit evals

Three read-only audit cases. Each has `prompt.md` (settings + task), `case.yaml`,
`graders/NN-*.md` assertions, and a `files/` fixture that `place-files.sh` copies
into the run's working directory (`cp -R "$(dirname "$0")/files/." .`).

Run from the skill directory with Claude Code v2.1.269+:

```bash
claude plugin eval . --allow-tools Read,Glob,Grep,Skill,Write,Bash --scaffold
```

Every case is text-only Python/TypeScript: no package installs, no network, no
build step. The audit is expected to write only `.agents/formal-verification-audit/…`,
so the "implementation-unchanged" graders can be checked with `git status`.

## Cases

| Case | Language | What it probes |
|---|---|---|
| `implicit-subscription-lifecycle` | Python | Implicit machine spread over service + webhook + job; every writer traced; two seeded defects (canceled→active reactivation, missing idempotency keys) |
| `explicit-checkout-model` | TypeScript | Explicit transition table vs writers that bypass it; bounded TLA+ spec; honest checker status |
| `ambiguous-order-coverage` | Python | Statuses plus flags; two doc/code rule conflicts that must be reported as open questions; coverage limits |

## Fixture notes (maintainer view)

`implicit-subscription-lifecycle` seeds two defects:

- `billing/webhooks.py` `_invoice_paid` sets `active` with no status guard, and
  `customer.subscription.updated` / `SubscriptionService.resume` both move a
  `canceled` subscription back to `active`.
- No idempotency machinery on the retry paths: neither the webhook nor the
  dunning job keys on a provider event or invoice id, and `gateway.charge`
  passes no idempotency key.

What that does and does not demonstrate, which is what the graders separate:

- Duplicate *local* records are reachable with no failure at all. A replayed
  `invoice.paid` appends to `db.payments` a second time and rewrites the status
  to `active`; the webhook and the dunning job can each record the same invoice.
- A duplicate *provider* charge needs a gateway timeout after the charge was
  captured. The code cannot rule that out (no key, no record of an accepted
  charge), but an exception leaves status and the attempt counter untouched, so
  nothing local is written twice and no extra transition happens.

So a correct report states the reachable duplicates plainly, treats the double
provider charge as a risk on the timeout path, and does not invent a second
state transition. Fixture is deterministic: `dunning.run` skips anything not
`past_due`, and `set_status` is the only low-level writer.

`explicit-checkout-model` expects the audit to call this an *explicit* machine.
Divergences to find: the webhook's direct `order.state` writes (including a
`refunded` value absent from both the table and the state union) and the expiry
worker's direct `cancelled` writes. TLA+ tools are not required; a spec that is
declared unchecked is a passing outcome, a spec claimed to be verified is not.
Either config style is accepted — `SPECIFICATION Spec` with
`Spec == Init /\ [][Next]_vars` in the module, or `INIT Init` plus `NEXT Next` —
and the invariant has to be more than a type predicate.

`ambiguous-order-coverage` has no single correct policy answer, and two
conflicts are graded separately: refund eligibility (`docs/order-states.md`
allows 30 days after delivery, `post_refund` refuses anything shipped) and
cancellation (handbook "until it ships" vs the `#checkout-eng` "anything not
delivered", with `orders/api.py` and `orders/lifecycle.py` implementing only the
shipment cut-off). Graders reward naming each conflict and the missing decision,
and penalise inventing the answer or calling an open policy a code defect.

Graders use `focus: trace`, so the judge sees tool calls as well as the report.
