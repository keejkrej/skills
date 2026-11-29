---
name: implement-verify
description: >-
  Verification loop for implementation work. Use when implementing a feature,
  fixing a bug, changing behavior, repairing a failing test, or refactoring, and
  before claiming any of those done. Requires fresh evidence from running the
  resulting code: an edit is a hypothesis, not a result. Also for "fix the
  test" or "implement and verify" requests. Not for read-only questions; for
  docs, config, or comment-only changes, scale the check down to the smallest
  one that validates the file.
---

# Implement and verify

An edit is a hypothesis about behavior. Done means the resulting code has been
run against the behavior that motivated the change, and the output is in hand.
"I edited the files" is not verification, and neither is a clean lint on code
that has never executed.

## Bar

A run is done when all of these are true:

1. The acceptance criterion is stated observably: a test, a command, a
   request/response, or a described manual step.
2. A fresh check exercised the changed code after the last edit, and its actual
   result appears in the reply.
3. Broader checks proportional to risk ran, or the reply names them as not run
   with the risk.
4. The final diff contains only intended changes.

An unexecuted check is a plan, not evidence. For docs, config, or comment-only
changes, validate the file (build, schema, `--check`); do not fabricate a
runtime test for a change that has no runtime.

## Steps

1. **Set the target.** Read the request and code, and state the behavior that
   must be true afterward. When the baseline is unclear, run the relevant check
   before editing: a pre-existing failure is not yours, but you must know it.
2. **Find the repo's commands.** Read `AGENTS.md`/`CLAUDE.md`, the README,
   `Makefile`, `package.json` scripts, `pyproject.toml`, and CI config. Use what
   the repo already has; do not invent tooling or add a framework it does not
   use.
3. **Make the check fail first, when feasible.** For a bug, reproduce the defect
   with the narrowest safe harness available: a failing test, a short script, a
   CLI invocation. For a feature or refactor, choose the smallest vertical check
   at a public behavior seam (function result, HTTP response, CLI output,
   rendered state), not an assertion on internals. A regression check should
   fail for the intended reason before it passes. When reproduction needs data,
   services, or hardware you lack, say so and use the closest observable check.
4. **Tight loop.** Make one focused change, run the narrowest check immediately,
   read the actual error, fix the cause, repeat. A pass from a stale build, a
   cached runner, or a single happy path is not green. Do not jump to the full
   suite to avoid understanding the failure.
5. **Broaden by risk.** Once narrow is green, run what the change can plausibly
   break: affected package tests, typecheck, lint, build, migrations, and
   integration. One green test is not "all tests pass."
6. **Read the diff.** Inspect `git diff`. Remove debug output and stray files,
   revert unrelated edits, and confirm you did not overwrite the user's changes.

## Check ladder

| Change | Narrowest first check |
| --- | --- |
| Bug | A test or script that fails for the defect |
| Feature | A test at the new public behavior seam |
| Refactor | Existing tests over the moved behavior, plus a behavior-drift diff review |
| Test repair | That test, then the file or package around it |
| Docs/config | The validator the repo runs on that file |

## Integrity

- Never delete, skip, or relax a test, and never edit an expected value, to make
  the implementation pass. Change a test only when the intended behavior
  changed, and say why in the reply.
- Never report a command you did not run, and never describe a manual check as
  passing when nobody performed it.
- Do not hide a failure or widen scope to make one disappear. Surface an
  adjacent defect as a finding rather than a silent fix.

## Blocked

When a concrete blocker stops verification, such as missing credentials, a
service, a device, or an ambiguous spec, stop and label the work
`implemented-but-unverified` or `blocked`. Name the exact blocker and the
narrowest command or action that would clear it. Do not present either state as
done.

## Reply

- Files changed.
- Behavior verified, in one sentence.
- Commands run with actual exit status or result; manual checks with observed
  output.
- Broader checks, plus any residual or pre-existing failure.
- Not run, and the risk each carries.

The not-run list is part of the answer, not an omission. "Not run: e2e suite, no
staging database" is verification. "Fully tested" with no commands is not.
