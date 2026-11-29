# Origin and scope of the advice

## Source

- **Show:** David Senra — episode 57.
- **Episode title:** "Jensen Huang, AI & Why Founders Are Irreplaceable | Tobi Lütke, Shopify".
- **Apple title:** "There Is No Such Thing as Founder Succession | Tobi Lütke".
- **Published:** 2026-11-22. Second Tobi Lütke appearance on the show.
- **Primary page:** <https://www.davidsenra.com/episode/tobi-lutke-2>
- **Video:** <https://www.youtube.com/watch?v=w0oOxs0WKNk>
- **Relevant passage:** approximately 00:43:30–00:45:30, inside the official chapter starting at 35:59, "Insufficiently ambitious prompting".

Timestamps are approximate and drift with player, ad reads, and transcript alignment. The published page transcript is automatically generated speech recognition (ASR), so wording, punctuation, and proper nouns are unreliable in detail. Quotes below are short excerpts with obvious ASR artifacts normalized; they are evidence of the argument, not a verbatim court record.

## What was said

The passage is advice about how ambitiously to prompt a coding agent on a large, unfamiliar codebase. In sequence:

> "Find all implicit state machines in this code base,"

then, after that pass:

> "make them explicit,"

and then:

> "Now make a TLA model..."

The surrounding argument, paraphrased: most real systems already contain many small state machines that nobody declared, they are scattered across ad-hoc fields and handlers, and an agent that is asked directly can surface them because it can read the whole codebase at once. Making them explicit lets a reader see the cases. The model then gives a way to state what must hold and to check that all cases are covered. This paragraph is paraphrase, not quotation.

## What this skill takes

| Source element | Our operationalization |
| --- | --- |
| Find implicit state machines | A coverage-driven discovery pass over enumerated strata, starting from state writes and incoming events rather than filenames, with a discovery log so the claim is auditable. |
| Make them explicit | A per-machine reconstruction: states, events, guards, transitions, side effects, illegal and ambiguous cases, with `path:line` evidence. This is documentation of current behavior, not a refactor. |
| "Now make a TLA model" | An optional bounded TLA+ specification with an abstraction mapping and an explicit checker status: `checked-clean`, `checked-violation`, `inconclusive`, `unchecked`, or `not-requested`. |
| "All cases are specified" | A coverage and unknowns ledger. Model checking a bounded abstraction does not establish that the implementation is correct or that every runtime case is enumerated. |

The sequence matters. Discovery, reconstruction, and advice to formalize are distinct steps; a model built before the behavior is understood encodes the same misunderstanding as the code.

## What this skill does not claim

- The episode does not name **TLA+** specifically. It says "TLA model"; TLA+ is the practical specification language this skill interprets that as. Do not attribute the language choice to the speaker.
- The passage does not promise a fixed number of bugs, and the surrounding "thousand bugs" style rhetoric is not a guaranteed outcome. Findings depend on the codebase, the coverage achieved, and the time spent.
- There is no instruction in the source to edit implementation code, install tooling, or trust a model as proof. Read-only investigation, consent for installs, and the abstraction caveat are this skill's constraints, chosen because the audit is evidence work.
- The report structure, severity scale, and check catalogue are ours. They are not presented as the speaker's method.

## Why an audit, not a rewrite

Making a machine explicit in a document first is cheap and reversible. Rewriting the machine is expensive, changes behavior, and is hard to review against an undocumented baseline. An audit that records observed transitions and contradictions gives a later change something to diff against. Formalization is most valuable after that record exists, when the question is narrow enough to model.
