# Kovka Research

Can an engineer catch a wrong implementation **and** an ambiguous requirement without reading a generated program line by line?

We are starting with a millisecond timer on a small RISC-V target. The experiment separates three questions.

1. **Intent** — What happens if START is pressed twice?
2. **Implementation** — Does the timer honor the chosen policy across a clock rollover?
3. **Target** — Which claims survive compilation and which require measurements on the board?

## Read the project

| Start here | Contents |
| --- | --- |
| [Project vision](docs/vision.md) | Why Kovka exists, who decides what and how to measure success |
| [Project brief](docs/handoff.md) | Context for a new contributor or Codex session and the next experiment |
| [Architecture](docs/architecture.md) | Proposed language, tool boundaries and evidence model |
| [ADR-001](docs/decisions/ADR-001-workspace.md) | Repository layout and the first target |
| [CTR-001](specs/CTR-001-relay-timer.md) | Draft behavior, assumptions and concrete traces |
| [Experiment 001](research/001-relay-timer.md) | Reproduction steps and limits of the initial results |
| [Prior work](research/002-prior-work.md) | Sources and design questions |
| [Research guide](research/README.md) | How to add an experiment |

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
