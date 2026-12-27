# Kovka project brief

Start with [the Kovka vision](vision.md) for the design principles and success criteria. This brief tracks the current experiment and what to do next.

Kovka is a working name for a systems language designed for collaboration between engineers and coding agents. The engineer should be able to review intent, edge cases and evidence, then open the low-level code when layout, timing or hardware behavior matters.

**Resume here:** [012 — three-arm pilots](../research/012-three-arm-pilot.md) covers the local model runs. [010](../research/010-peer-inputs.md) covers input parity and [011](../research/011-offline-judge.md) the scripted judge. From `Kovka/`, run `sh scripts/check.sh` for tests, the RV32IMC library build and both host examples. This does not run inference. See the [roadmap](roadmap.md) for the larger study.

## Where the design started

Comparing [Blood](https://github.com/anomalyco/blood) and [IDEKA](https://github.com/kvthweatt/IDEKA) raised a practical question. If an agent writes most of the implementation, how much code must a human read to know whether the program does the right thing?

A simple example revealed the problem. For a video player, “report a stall after 500 ms” can mean `elapsed > 500` or `elapsed >= 500`. Both functions agree on 65,535 of the 65,536 unsigned 16-bit inputs. The most informative thing to show the reviewer is the behavior at exactly 500 ms.

The relay experiment takes this idea to stateful behavior and a wrapping clock. See [CTR-001](../specs/CTR-001-relay-timer.md).

## What P0 established

[003](../research/003-relay-policies.md) compared hand-written policies. [009](../research/009-semantic-pipeline.md) generated 216 typed relay tables and checked each against two fixed contracts. Within that set, **D** ([CTR-001 draft revision 1](../specs/CTR-001-relay-timer.md)) admitted only Ignore. **W** ([EXP-001 experimental revision 1](../specs/EXP-001-relay-choice.md)) admitted Ignore and Restart.

`Start 0, Start 1, Tick 5000` ms ends **OFF** for Ignore and **ON** for Restart. The same trace shows a defect under D and a choice under W. Both reject keeping the pulse on RESET. W does not revise D. Only a maintainer can approve a policy in a separate revision; rerun affected checks after any change.

The [finite check](decisions/ADR-003-finite-relay.md) covers abstract transitions. Host replay compared generated Rust with the interpreter on bounded traces. The RV32IMC release libraries built; no board ran. None of this proves the lowering correct or measures an LLM.

## What P1 established

[Human and Machine](decisions/ADR-002-peer-inputs.md) edited the same six action slots in opposite orders. Human parsed a hand-editable Restart fixture; Machine used typed records directly. Both reached the same canonical IR, Anvil verdicts and bounded replays across 216 tables. Repairing `Active.Start` under D changed the candidates, never the contract. Under W, Hammer returned the distinguishing trace for review. The broken RESET, exact expiry and rollover remain controls.

Keep the shared diagnostic priority: zero pulse, duplicates in `KEYS` order, then missing keys in `KEYS` order. For a duplicate, report the second occurrence of the selected key. Machine needs both `id` and the zero-based index in the submitted array because IDs may repeat. Human reports a byte range. Missing `Active.Start` is an error, not permission to choose.

**Offline judge.** Hammer now issues the same tasks through both adapters. D requires a repair of Restart or a broken RESET, or an unchanged clean program. W requires two admitted alternatives and a trace with different sampled commands at any step, in either order. Validate every event and claim, including the suffix. A single W-admitted program is still a guess. Idle `Keep` is outside the paired domain even when Anvil accepts it.

Keep versions, exact base bytes or typed records, snapshot digests, checks and assumptions bound to each assignment. Never edit a contract to repair a candidate. Keep held-out data and verdicts out of feedback. Score first and last responses over all assignments, including invalid responses, timeouts and unknowns. The limit is three attempts, not three repairs. These are scripted controls, not model scores.

**Three-arm pilots.** Keep the Qwen3.5-4B CPU runs separate. The [interrupted pilot](../research/012-interrupted/README.md) recorded 26 of 240 planned first replies. None reached behavioral evaluation. The [completed pilot](../research/012-examples/README.md) used concrete response examples in all three formats. Four inputs × three seeds × three presentations gave 36 assignments, not 36 independent problems. Rust was a fixed six-slot baseline.

**Same proposal, same verdict.** Identical Human and Machine edits must have zero semantic divergence. In [three-way replay](../research/012-examples/parity.md), **94/94 decoded proposals** preserved their actions, samples and verdicts across Rust, Human and Machine (21 distinct task–proposal pairs, 282 evaluations). Seven undecodable replies remained in the model scores. Agreement includes rejected proposals; it does not measure the model's ability to choose an answer.

**Different proposals, different outcomes.** Machine passed 4/12 final assignments; Rust and Human each passed 0/12. Three passes kept correct inputs unchanged. Across all routes the model fixed 1/18 broken programs, supplied 0/9 valid clarifications and made 29 incorrect final `READY` claims. No general ranking follows. Use the two archive READMEs for offline replay, not new collection.

## Next task — separate response format from example content

Compare format-only constraints with concrete examples within each presentation under identical budgets. Vary example actions independently of the correct answer. Use fresh tasks with different correct tables, retain clean controls and vary the starting table independently of ambiguity. Keep same-proposal replay mandatory. The larger [007 study](../research/007-agent-generation.md) remains pending. Do not run a model or spend money without separate authorization.

## Open design questions

- How small can the initial typed contract language be while expressing state transitions, effects and observation timing?
- Which properties deserve proof first, and how should the tool expose an inconclusive result?
- Can a developer inspect an explicit hardware operation and its target-specific lowering without writing inline assembly?
- Which compiler or verification backend should be reused? Compare options on the same observable behavior.
- What licenses should cover the code and the research material?

See the [architecture](architecture.md), [prior work](../research/002-prior-work.md), [repository decision](decisions/ADR-001-workspace.md) and [KnowledgeQuery integration limits](../research/008-traceability.md).
