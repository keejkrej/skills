---
type: llm
focus: trace
weight: 1
---

A TLA+ module and a config file exist under .agents/formal-verification-audit/specs/ (one .tla and one .cfg); the module defines Init and Next, and the config is wired in one of the two accepted styles — SPECIFICATION Spec, with a Spec defined in the module as Init /\ [][Next]_vars and no conflicting INIT or NEXT entry, or INIT Init together with NEXT Next and no SPECIFICATION entry — and it names at least one invariant
