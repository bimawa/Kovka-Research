# 002 — Prior work and design questions

This reading list records design questions drawn from project documentation and papers. It contains no comparative performance measurements.

| Primary source | Relevant idea | Question for Kovka |
| --- | --- | --- |
| [Blood](https://github.com/anomalyco/blood) | Incremental checking, property-based tests and finite model checking | Can a changed rule invalidate only the evidence that depends on it? |
| [IDEKA](https://github.com/kvthweatt/IDEKA) | Explicit descriptions of effects and data representation | Which effects must an engineer see when reviewing a peripheral driver? |
| [DafnyCert](https://arxiv.org/abs/2611.15548) | Look for admissible implementations that return different outputs | Can a short event trace reveal a missing decision about repeated START? |
| [Microsoft Verus Proof Synthesis](https://github.com/microsoft/verus-proof-synthesis) | Use language models to propose and repair proof steps for Rust programs | How often can an agent discharge an obligation while leaving a fixed contract untouched? |
| [MIT bedrock2](https://github.com/mit-plv/bedrock2) | Study the relationship between source-level reasoning and RISC-V execution | Which assumptions enter at each step from a model to an executable? |
| [Google DeepMind code verification](https://github.com/google-deepmind/code-verification) | Link specification review to machine-code evidence and checked proofs | How should an evidence record identify the exact binary and its assumptions? |
| [Espressif ESP32-C3 training](https://docs.espressif.com/projects/rust/no_std-training/02_2_software.html) | A reproducible Rust target for embedded experiments | Which checks can run on a developer machine before board testing? |

## Proposed comparison

Use [CTR-001](../specs/CTR-001-relay-timer.md) as the common case. Give each approach the same assumptions and observable outputs. Record whether it detects the rollover defect, identifies the repeated-START choice, produces a readable witness and reports inconclusive results honestly. Keep tool setup time separate from checking time.

The main hypothesis is that a reviewer can resolve the ambiguous case faster from two concrete traces than from a generated implementation. Measure that with reviewers before making productivity claims.
