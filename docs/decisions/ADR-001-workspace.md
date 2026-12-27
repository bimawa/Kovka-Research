# ADR-001 — Keep the first workspace small

**Status** — current setup, subject to review.

## Context

The project needs a place to run experiments, a place to review requirements and an existing tool for tracing documentation. It should be possible to build a reference model with a clean checkout and no local database.

## Decision

Keep [Kovka](https://github.com/bimawa/Kovka), [Kovka Research](https://github.com/bimawa/Kovka-Research) and [KnowledgeQuery](https://github.com/bimawa/KnowledgeQuery) as independent sibling repositories. Keep the parent directory outside Git. Record exact source revisions when reporting results.

Use Rust for the reference model and a bare-metal RV32IMC library as the first build target. Espressif's [ESP32-C3 training prerequisites](https://docs.espressif.com/projects/rust/no_std-training/02_2_software.html) specify the corresponding Rust target. Keep host-only examples outside the library.

## Consequences

The project can change its contract representation while the language design is still open. A cross-repository link to a moving branch is useful for navigation. Experiments need a commit hash for reproducibility.

The proposed compiler, verifier, agent and test tools can begin as modules or crates in Kovka. Revisit repository boundaries if an independent release, reuse by another project or separate ownership warrants a split.
