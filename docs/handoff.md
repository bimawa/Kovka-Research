# Kovka project brief

Start with [the Kovka vision](vision.md) for the design principles and success criteria. This brief tracks the current experiment and what to do next.

Kovka is a working name for a systems language designed for collaboration between engineers and coding agents. The engineer should be able to review intent, edge cases and evidence, then open the low-level code when layout, timing or hardware behavior matters.

**Resume here:** [009 — the relay pipeline](../research/009-semantic-pipeline.md) records the P0 run, source snapshot, commands and bounds. Next, build the **P1 input parity harness** in [Kovka](https://github.com/bimawa/Kovka) before comparing models. The [roadmap](roadmap.md) separates those gates.

## Where the design started

Comparing [Blood](https://github.com/anomalyco/blood) and [IDEKA](https://github.com/kvthweatt/IDEKA) raised a practical question. If an agent writes most of the implementation, how much code must a human read to know whether the program does the right thing?

A simple example revealed the problem. For a video player, “report a stall after 500 ms” can mean `elapsed > 500` or `elapsed >= 500`. Both functions agree on 65,535 of the 65,536 unsigned 16-bit inputs. The most informative thing to show the reviewer is the behavior at exactly 500 ms.

The relay experiment takes this idea to stateful behavior and a wrapping clock. See [CTR-001](../specs/CTR-001-relay-timer.md).

## What P0 established

[003](../research/003-relay-policies.md) compared hand-written policies. [009](../research/009-semantic-pipeline.md) generated 216 typed relay tables and checked each against two fixed contracts. Within that set, **D** ([CTR-001 draft revision 1](../specs/CTR-001-relay-timer.md)) admitted only Ignore. **W** ([EXP-001 experimental revision 1](../specs/EXP-001-relay-choice.md)) admitted Ignore and Restart.

`Start 0, Start 1, Tick 5000` ms ends **OFF** for Ignore and **ON** for Restart. The same trace shows a defect under D and a choice under W. Both reject keeping the pulse on RESET. W does not revise D. Only a maintainer can approve a policy in a separate revision; rerun affected checks after any change.

The [finite check](decisions/ADR-003-finite-relay.md) covers abstract transitions. Host replay compared generated Rust with the interpreter on bounded traces. The RV32IMC release libraries built; no board ran. None of this proves the lowering correct or measures an LLM.

## Next task — compare inputs before comparing agents

1. Give [Human and Machine](decisions/ADR-002-peer-inputs.md) the same editable fragment: six actions, fixed 5,000 ms pulse, unchanged expiry and sampling. Use experimental, hand-editable text and direct typed records independently. Both submit to `Program::from_rules`. Do not require a text round trip, adopt a grammar or choose a wire format.
2. Exercise all 216 tables through both routes. Reorder rows and apply equivalent edits. Require identical canonical rules, contract verdicts and replay results. Map matching structural errors to text spans or record IDs. Test zero pulse, duplicate rows and missing `Active.Start` explicitly: omission is not W.
3. Repair Restart under D by editing the candidate, never the contract. Under W, return the two allowed examples and their distinguishing trace for clarification. Keep the RESET defect, exact expiry and rollover as controls. Record failures as well as passes.
4. Only after parity, run the [paired study](../research/007-agent-generation.md) with the same model, held-out cases and repair budget. Report correctness and confident mistakes alongside cost. Neither interface has won.

## Open design questions

- How small can the initial typed contract language be while expressing state transitions, effects and observation timing?
- Which properties deserve proof first, and how should the tool expose an inconclusive result?
- Can a developer inspect an explicit hardware operation and its target-specific lowering without writing inline assembly?
- Which compiler or verification backend should be reused? Compare options on the same observable behavior.
- What licenses should cover the code and the research material?

See the [architecture](architecture.md), [prior work](../research/002-prior-work.md), [repository decision](decisions/ADR-001-workspace.md) and [KnowledgeQuery integration limits](../research/008-traceability.md).
