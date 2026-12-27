# Kovka Research

Can an engineer catch a wrong implementation **and** an ambiguous requirement without reading a generated program line by line?

Our first case is a five-second relay timer with a wrapping millisecond clock. The experiment separates three questions.

1. **Intent** — What happens if START is pressed twice?
2. **Implementation** — Does the timer honor the chosen policy across a clock rollover?
3. **Target** — Which claims survive compilation and which require measurements on the board?

**P0 result.** For `Start 0, Start 1, Tick 5000` (ms), Ignore ends **OFF** and Restart ends **ON**. Restart violates [CTR-001 draft revision 1](specs/CTR-001-relay-timer.md). The separate [EXP-001 research contract](specs/EXP-001-relay-choice.md) permits either choice on an unexpired pulse. The same trace now shows a decision for the reviewer. Neither policy is approved.

[Experiment 009](research/009-semantic-pipeline.md) records exhaustive checks of a finite transition model, bounded host comparisons of generated Rust and an RV32IMC library build. These results are not a formal proof or a board measurement.

**P1 offline checks.** Identical Human and Machine edits must produce the same program and behavior. [Experiment 010](research/010-peer-inputs.md) found no divergence in canonical IR, contract verdicts or bounded replay across 216 tables. [Experiment 011](research/011-offline-judge.md) scores scripted repairs and clarification requests.

**P1 model pilots.** [Experiment 012](research/012-three-arm-pilot.md) tested Rust, Human and Machine with Qwen3.5-4B on CPU. The [interrupted run](research/012-interrupted/README.md) is separate from the [completed pilot](research/012-examples/README.md) with concrete response examples. All 94 decoded proposals kept the same verdict across formats. Yet the model repaired only **1 of 18** broken programs. Three more passes preserved correct inputs. These four inputs establish no general winner. The [larger study](research/007-agent-generation.md) remains pending.

## Read the project

| Start here | Contents |
| --- | --- |
| [Project vision](docs/vision.md) | Why Kovka exists, who decides what and how to measure success |
| [Project brief](docs/handoff.md) | Current results and the next task |
| [Roadmap](docs/roadmap.md) | Experiments, dependencies and acceptance criteria |
| [Architecture](docs/architecture.md) | Proposed language, tool boundaries and evidence model |
| [ADR-001](docs/decisions/ADR-001-workspace.md) | Repository layout and the first target |
| [ADR-002](docs/decisions/ADR-002-peer-inputs.md) and [ADR-003](docs/decisions/ADR-003-finite-relay.md) | Decisions for the relay experiment: peer inputs and independent transition checks |
| [CTR-001](specs/CTR-001-relay-timer.md) and [EXP-001](specs/EXP-001-relay-choice.md) | Draft rule (D) and weaker experimental rule (W), with assumptions and examples |
| [Experiment 001](research/001-relay-timer.md) and [003](research/003-relay-policies.md) | Rollover counterexample and bounded search over hand-written policies |
| [Prior work](research/002-prior-work.md) and [research log](research/README.md) | Sources, proposals, run reports and how to add an experiment |

## Set up the workspace

Clone the three independent repositories into an empty directory. Keeping them side by side lets an editor or Codex work across the project.

```sh
mkdir -p KovkaAI
cd KovkaAI
git clone https://github.com/bimawa/Kovka-Research.git
git clone https://github.com/bimawa/Kovka.git
git clone https://github.com/bimawa/KnowledgeQuery.git
cp -n Kovka-Research/workspace/AGENTS.md ./AGENTS.md
```

Open the parent folder in your editor. Start with [Kovka](https://github.com/bimawa/Kovka) to run the experiment. [KnowledgeQuery](https://github.com/bimawa/KnowledgeQuery) provides the starting point for tracing requirements to code. The integration is proposed.

The first reference model is written in Rust. Language syntax, proof tooling and the licensing of the new repositories remain open decisions.
