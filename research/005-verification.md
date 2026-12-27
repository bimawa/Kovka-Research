# 005 — A defect or a missing decision?

**Question** — Can an independent checker reject restart under the draft yet accept two disagreeing policies under a weaker rule on exactly the same inputs?

**Status** — [ADR-003](../docs/decisions/ADR-003-finite-relay.md) scopes Anvil to a finite relay checker. The broader checks below are proposals, not a general verifier, a formal proof or a board result.

## What the disagreement means

Freeze **D**, [CTR-001 draft revision 1](../specs/CTR-001-relay-timer.md). **W**, [EXP-001 revision 1](../specs/EXP-001-relay-choice.md), changes just `Start` while still active after expiry processing. D keeps the saved start; W permits keeping it or replacing it with the current sample. W is a separate research contract, not a revision of D.

[Experiment 003](003-relay-policies.md) compares the Rust ignore reference with independent unwrapped-deadline candidates on the host. Its first disagreement within bounds is `Start 0, Start 1, Tick 5000` (ms). Both return ON twice. The original pulse then expires; the replacement has aged only 4,999 ms. **OFF versus ON** refutes restart under D. It does not establish that either program conforms on other inputs.

## What the finite checker covers

Anvil takes a [validated program](../docs/decisions/ADR-002-peer-inputs.md), requires a 5,000 ms pulse and checks one transition for each combination of pre-expiry state and event. The states are idle or active at ages `0..=5000` ms. The last bucket includes every age at or above expiry: all become idle before the event can inspect them. This relies on the sampled-clock assumption and the fixed expiry rule.

A full check covers `(1 + 5001) × 3 = 15,006` abstract transitions per program and contract, not 15,006 traces. Anvil independently interprets the candidate action and compares the resulting idle state or age with the contract’s allowed successors. It does not call the IR step function, Smith, Hammer or Forge. The sampled command follows from the successor. This checks the table under that abstraction, not the concrete clock arithmetic or generated code.

Hammer separately searches for **observable** disagreements within [003’s bounds](003-relay-policies.md). A change of saved time alone is not a witness. As a negative control, change only `Active.Reset` in ignore from `Clear` to `Keep`. Both contracts must reject it: `Start 0, Reset 0` should end OFF, but the mutant stays ON. Matching the repeated-Start example alone would miss this defect.

## Evidence worth borrowing

[DafnyCert](https://arxiv.org/abs/2611.15548) is direct prior art. Its [§§2.1–2.4](https://arxiv.org/html/2611.15548v1#S2.SS1) distinguish verifying one method from verifying two deterministic methods against the *same* specification and replaying a valid disagreement. Its strength harness compares contract-permitted results, including modified state; uniqueness alone does not establish existence. For the relay, compare **sampled commands** across histories. Different saved times matter only if a later sample exposes them.

- [Dafny’s proof dependencies](https://dafny.org/blog/2023/10/27/proof-dependencies/) can warn about contradictory assumptions, but warnings can miss cases. Require reachable examples rather than silence.
- [Verus](https://verus-lang.github.io/verus/guide/) uses SMT-assisted reasoning about executable Rust. Try it for a source-level step invariant, not as evidence about compiler output.
- [F\*’s effect refinements](https://fstar-lang.org/tutorial/book/part4/part4_pure.html#ghost-and-div) distinguish total from partial correctness. A step must return, not merely give the right answer if it returns.
- [Lean’s tactics](https://lean-lang.org/doc/reference/latest/Tactic-Proofs/) construct kernel-checkable terms. For larger domains, evaluate [rechecking the exact statement, dependencies and permitted axioms](https://lean-lang.org/doc/reference/latest/ValidatingProofs/#validating-comparator) against independent definitions.

## Proposed extension: check the requirements themselves

This separate trace-tree experiment would test coverage, realizability and uniqueness. It is not Anvil’s current age enumeration or Hammer’s current gap set.

**Hammer searches.** For a new small domain, start at `0` or `0xfffffff0`, first offset zero, then nondecreasing offsets from `{0, 1, 4999, 5000, 5001}` ms. Take every event at each sample, up to three samples, including all prefixes. Reduce timestamps modulo 2³² only at the interface. This permits rollover and ties without a full counter cycle. Neither candidate selects legal inputs.

**Anvil checks independently.** Regenerate that tree and evaluate the frozen rules from idle, without calling Hammer’s oracle.

1. Require a legal nonempty trace and a reachable prefix exercising each required guard. Report an impossible precondition or dead guard separately. At each reachable state and legal input, distinguish no matching rule from matching clauses admitting no common successor and command. Report the prefix and clauses. To detect unrealizable requirements, work backwards: leaves succeed; each earlier node needs, for **every** next input, **some** permitted response leading to success. A dead optional branch alone need not defeat boot.
2. Interpret two fixed, deterministic, loop-free step models, always-keep and always-replace. For each separately check boot and every input edge against the selected relation, carrying its own state forward. Require a legal successor and the specified post-event command, without looking ahead. A pair qualifies only if both pass the entire domain and a shared trace distinguishes them. Replay from boot; independently exclude every shorter length before calling it shortest.
3. For uniqueness, compare *all* viable rule runs on identical inputs, not just those two models. Surface differing commands for review unless covered by explicit human-approved variation. Check resource clauses separately: e.g., count allocations per step against zero under a named cost model. Missing cost semantics, timeout or incomplete coverage means `Unknown` for that claim.

Trust the rule encoding, independent enumerator, interpreter, checker and any proof kernel or accepted axioms, not search, agents or proof generators. Bind each [record](008-traceability.md) to rule and model digests, assumptions, observation, domain, target, tool versions, budgets and replay data. Changed inputs make it stale.

**Next falsification.** Expect both models under W, only keep under D. Force `Reset` to require ON as well as OFF: boot must lose. A candidate that fails only on `Reset` must invalidate the pair despite replaying the witness. These checks concern finite models, not Rust equivalence or physical timing.
