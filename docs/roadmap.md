# Kovka experiment roadmap

**First question:** can an agent implement and repair a program without writing traditional source text, while an engineer can still read, edit and challenge the same behavior? Test that before investing in a grammar, a general verifier or a native backend.

**Decisions for this experiment:** [Human and Machine are peers](decisions/ADR-002-peer-inputs.md) at one checked semantic boundary. [Generation, checking, search and lowering are separate](decisions/ADR-003-finite-relay.md) responsibilities in the Rust workspace, not separate services. The [vision](vision.md) is broader than these decisions. Neither a winning interface nor a repeated START policy has been selected.

**P0 and both offline P1 gates complete.** [003](../research/003-relay-policies.md) compared hand-written policies. [009](../research/009-semantic-pipeline.md) records the finite check, bounded host replay and RV32IMC build. [010](../research/010-peer-inputs.md) covers both inputs, [011](../research/011-offline-judge.md) the paired judge and [012](../research/012-three-arm-pilot.md) the three-arm model pilots. The P0 waves below preserve the original plan. The larger model and reviewer study and P2–P3 remain proposals. See [the project brief](handoff.md) for the next task.

## P0 — Make one decision reproducible

Use [CTR-001 draft revision 1](../specs/CTR-001-relay-timer.md) (**D**) and [EXP-001 experimental revision 1](../specs/EXP-001-relay-choice.md) (**W**) separately. Freeze the clock assumptions, observation point and unchanged reference. Paths below are relative to `Kovka/`.

### Wave 1 — Fix the shared boundary

The core owner defines `Program::from_rules(Span, &[Rule])` in `crates/kovka-ir/src/lib.rs`. Require a nonzero pulse and one action for each of six mode/event keys. Expose canonical rules and a step interpreter. Reordering rows must preserve the program; an identical duplicate, a missing key or a zero pulse must fail. Structural validity does not establish conformance.

In parallel, the search owner preserves the [003 traversal](../research/003-relay-policies.md) in `experiments/relay-timer/examples/hammer/search.rs`. `explore` takes a trace predicate, returns a count and optional first witness, and must still exhaust 1,029 traces per origin for equal policies. Keep the existing reference and independent deadline replay as controls.

### Wave 2 — Propose and check independently

Once the boundary is fixed, split `experiments/relay-model/src/` between two owners:

- **Smith** (`smith.rs`): enumerate 5,000 ms programs through `candidates()`. Expect `2³ × 3³ = 216` distinct tables after omitting idle `Keep`, which behaves like `Clear`. No model call is needed.
- **Anvil** (`anvil.rs`): implement `check(contract, &program)` from the frozen relations, not from Smith or the step interpreter. Check duration, then successor ages for idle and ages 0 through 5,000 (last bucket saturated), each with three events. Require 15,006 cases per accepted program. No calls to the reference, Hammer or Forge.

**Join** in `lib.rs`: require only Ignore under D and exactly Ignore and Restart under W within this candidate set. `admitted()` returns the W pair identified by `Active.Start`, never by enumeration order. Stop on an unexpected set; do not relax a rule or silently pick the first two.

### Wave 3 — Lower and challenge the pair

After the model interface is fixed, **Forge** and **Hammer** can work in parallel. Forge lowers the actual admitted tables in `experiments/relay-generated/{build.rs,forge.rs}` to `OUT_DIR/relay.rs`. `src/lib.rs` exposes standalone `no_std` functions `ignore` and `restart` taking caller-owned state, a timestamp and an event, returning the sampled command. Hammer uses `explore` in `experiments/relay-timer/examples/hammer/pipeline.rs`. Join only with the generated functions, not substitutes.

**Integration gates** — run from `Kovka/`:

```sh
cargo +stable run --locked --example hammer
sh ./scripts/check.sh
```

- Search by length 1–3, starting at elapsed zero, from raw origins `0` and `0xfffffff0`. At each later step try gaps `0, 1, 4000, 4999, 5000, 5001` ms, then `Tick, Start, Reset` in that order. A saved time alone is not a visible disagreement.
- Expect `Start 0, Start 1, Tick 5000` to end **OFF versus ON**. It refutes Restart under D. Under W it distinguishes two permitted behaviors. Change only Ignore's `Active.Reset` to `Keep`: both contracts must reject it, and `Start 0, Reset 0` must expose **OFF expected, ON actual**. A missed defect invalidates the harness.
- Separately compare each generated function's command and saved time with its interpreted program at every prefix of all 1,029 traces per origin. Compare Ignore's output with the unchanged reference. Include exact-expiry START and a gap of 2³² − 1 ms as boundary tests outside the short search where necessary.
- Record source revisions, tool versions, commands and bounds. Report host checks separately from the `riscv32imc-unknown-none-elf` release library build. Neither bounded replay nor exhaustive abstract transitions prove the emitted code correct. Compilation is not a board measurement.

## P1 — Compare Human and Machine first

**Hypothesis:** a model can solve the same tasks as reliably or more cheaply through typed operations than through editable text. No grammar or transport is fixed.

**Input gate passed.** Human parses the experimental relay notation. Machine supplies typed records directly. Both paths agreed on all 216 representative tables and rejected a missing `Active.Start`; omission is not W. Neither producer bypasses validation or calls the other. This checks the harness, not the hypothesis.

**Offline judge.** [011](../research/011-offline-judge.md) checks the D repair and W clarification paths on scripted pairs. Identical edits through Human and Machine must never diverge semantically. Any such divergence is a harness defect, regardless of the model's success rate.

**Local pilots.** [012](../research/012-three-arm-pilot.md) compared a bounded Rust baseline, Human and Machine with Qwen3.5-4B on CPU. The interrupted placeholder run is not part of the 36 assignments in the completed pilot. All four final passes came from Machine, but three preserved clean inputs. Only one broken program was repaired and no clarification passed. The pilots differed in wording, seeds, schedule and output cap, so they cannot isolate the effect of examples or establish a general winner.

**Next comparison.** Within each presentation, hold budgets fixed and vary format constraints and example actions independently. Use new tasks with different correct tables. Keep separate measures for repairs, clean controls, witnessed clarifications and incorrect readiness claims. Repeat the [same-proposal check](../research/012-examples/parity.md) before interpreting model scores.

**Larger study pending.** For [007](../research/007-agent-generation.md), give the same model both interfaces in fresh, paired trials. Reserve new held-out cases. Hold operations, tasks, examples, model and tokenizer revisions, seeds, feedback and repair budget fixed. Separate representation from constrained decoding. Count schema or tool descriptions, calls and retries in the cost. Measure first and final held-out success, tokens, repairs and confident wrong answers. Require a repair under D and a replayable clarification under W. Better parsing alone is not a win. If correctness falls or false confidence rises, reject the claimed advantage; report ties and limits rather than choosing a syntax by default.

Separately randomize engineers between source/tests first and contract/traces first with identical source access. Measure defect and ambiguity detection, false alarms, review time and source openings. Less reading at the expense of missed defects contradicts the [review goal](vision.md).

## P2 — Test what can be trusted

These investigations can run independently on the frozen P0 cases. Require both before reusing evidence across revisions.

- **Conformance** ([005](../research/005-verification.md)): independently replay concrete wrapping time against the abstract step. Mutate `>=` to `>` and require a failure at `Start 0, Tick 5000`. In a separate requirements fixture, demand both ON and OFF on RESET; distinguish impossible requirements from an unreachable guard, a missing case or an unsuccessful candidate search. Report unsupported properties and incomplete checks as unknown.
- **Traceability** ([008](../research/008-traceability.md)): keep KnowledgeQuery independent. Use links to locate intent and decisions, then freeze an offline snapshot of the exact document and rule, ID, revision, status and digests. Bind each claim to its assumptions, program, tools, bounds, target and artifact. Try reusing D's verdict for W or changing a rule under the same ID: reject stale evidence. Neither search rank, link coverage nor a successful build authorizes a policy. Only a maintainer can approve a new revision. Builds and firmware must work without a live index or LLM.

## P3 — Justify a backend or device experiment

After conformance and traceability gates, compare the Rust baseline with a candidate lowering on the same RV32IMC corpus and ABI ([006](../research/006-lowering.md)). Check outputs before comparing clean and incremental build time, linked bytes, stack, memory traffic or execution time. Reject silent substitution of an unsupported required operation. Inspect the emitted instructions. Try RV32IMAC only for a feature contrast; measure ESP32-C3 pins only under a separate board contract with the image, board and instrumentation identified. Defer RTL or another target until a specific timing, portability or resource question cannot be answered by the current experiment.

## What might be new?

[Laich et al., §1](https://files.sri.inf.ethz.ch/website/papers/laich20guiding.pdf) find distinguishing inputs for programs consistent with the same examples. [NASA's FRET work](https://ntrs.nasa.gov/citations/20220007510) diagnoses unrealizable requirements and visualizes conflicts. [DafnyCert](https://arxiv.org/abs/2611.15548) demonstrates specification weakness with two verified implementations and a distinguishing input. None of those ideas is a novelty claim here. The open question is whether peer inputs, a short stateful witness and revision-specific evidence together improve engineering decisions. P1 measures that benefit; P2 tests whether the evidence merits trust.
