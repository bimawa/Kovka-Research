# Architecture proposal

## Review behavior first

The [vision](vision.md) gives the engineer control of observable behavior and acceptable variation. An agent can propose a contract change separately, never approve one to fix a failing implementation. A maintainer must record the decision in a new revision and rerun affected checks.

For `Start 0, Start 1, Tick 5000` ms, Ignore ends **OFF**, Restart **ON**. Restart violates [CTR-001 draft revision 1](../specs/CTR-001-relay-timer.md) (D). [EXP-001 experimental revision 1](../specs/EXP-001-relay-choice.md) (W) permits either action on an unexpired active START, so the difference raises a question for review. A missing rule is neither permission nor a default. Neither policy is approved.

## Two inputs, one program

[ADR-002](decisions/ADR-002-peer-inputs.md) treats **Human** (experimental editable text) and **Machine** (typed records) as independent producers. Requiring Machine to print and reparse text would make a grammar compulsory. Allowing it to bypass validation would give it different semantics. Human should not need an agent to edit the same program.

Both routes submit a duration and rows to `Program::from_rules` in `kovka-ir`. A nonzero pulse and exactly one action per mode/event key yield a canonical six-row program. Row order, text spans and record IDs do not determine behavior. The interpreter expires the pulse first, applies the selected action, then samples once. Structural acceptance says nothing about whether the result satisfies D or W.

[Experiment 010](../research/010-peer-inputs.md) exercised both routes on the same six action slots. The host harness compares structural errors by key, not location: a duplicate points to a byte range in Human and to the original array index plus record ID in Machine. Locations apply to one input snapshot. No permanent grammar, wire format or [agent performance result](../research/007-agent-generation.md) follows from this experiment.

## Components

[ADR-003](decisions/ADR-003-finite-relay.md) separates four responsibilities within the [Rust workspace](decisions/ADR-001-workspace.md). [009](../research/009-semantic-pipeline.md) records their first joint run, not a general compiler or verifier.

- **Smith** enumerates 216 candidate tables deterministically. It omits idle `Keep` as a behavioral alias of `Clear`; the IR does not rewrite actions. This search space does not exhaust all behaviors W permits.
- **Anvil** checks duration and compares candidate successor ages with the selected contract, independently of Smith, the interpreter, search and lowering. Each admission covers 15,006 abstract state/event cases. Ages at or above 5,000 ms share a bucket because expiry precedes the event. A rule that inspected expired age would invalidate that abstraction.
- **Forge** lowers the two W-admitted tables to standalone `no_std` Rust at build time. The caller owns the saved timestamp. Checking the table cannot catch a mistranslated expiry comparison in the emitted code.
- **Hammer** searches from boot for different sampled commands, not just different saved times. Separately, host replay compares both state and command against the interpreter and Ignore's output against the unchanged reference. The [independent deadline comparison](../research/003-relay-policies.md) remains a control. Agreement within bounds is not equivalence.

All relay claims assume expiry is observed before a full counter cycle elapses for a pulse left to expire. Raw timestamps cannot reveal a missed cycle. Tests of logical commands cannot establish pin timing.

## KnowledgeQuery integration

[KnowledgeQuery at `471790c`](https://github.com/bimawa/KnowledgeQuery/tree/471790c666329555b8fc0f5d9f4c9699faf740f5) is independent. Its Markdown index can find a requirement, but the [full trace scan](https://github.com/bimawa/KnowledgeQuery/blob/471790c666329555b8fc0f5d9f4c9699faf740f5/kq-core/src/docs.rs#L300-L336) misses `specs/` and its filename parser does not recognize `CTR-`. Even for recognized documents, a numeric revision can fall back to 1 and graph status `active` does not mean approved. The [checker](https://github.com/bimawa/KnowledgeQuery/blob/471790c666329555b8fc0f5d9f4c9699faf740f5/kq-core/src/check.rs) measures links, not conformance. An anchor locates a comment; changing a link target alone can leave stale evidence looking current.

[008](../research/008-traceability.md) documents these limits and proposes an offline snapshot, not an implemented adapter. Bind the exact document and rule digests to the revision, status and human decision. Bind each claim to its assumptions, implementation, tools, bounds, target and artifact. Never reuse D's verdict for W just because the trace matches. Neither builds nor firmware should require a live index or LLM.

## Reading the evidence

| Evidence | What it establishes |
| --- | --- |
| Linked | A requirement can be traced to an artifact |
| Tested | The recorded inputs passed in the specified environment |
| Built | The named target compiled successfully |
| Finite check | A checker covered every case in the named abstract domain |
| Verified | An independent proof check established the stated property under recorded assumptions |
| Counterexample | A specific input violates the property |
| Unknown | A check was inconclusive or unsupported |
| Stale | The record refers to different inputs and needs rechecking |

These claims can coexist. A successful build can still have a counterexample. P0 provides no formal proof or device measurement.

## Open questions

- Can both inputs expose the same failure and support the same repair without losing the original location or changing the requirement?
- How can we check that concrete wrapping time refines the age model? How should a reviewer distinguish contradictory requirements, unreachable guards and incomplete search? See [005](../research/005-verification.md).
- Which [lowering](../research/006-lowering.md) preserves sampled behavior and meets measured size and stack limits on RV32IMC? How can a reviewer inspect layout, device access and ordering in the emitted instructions? Clearing a buffer and controlling a cache require different guarantees. Which operations must fail to compile on an unsupported target?
