# KovkaAI workspace

Read `Kovka-Research/docs/handoff.md` first. This directory groups three independent Git repositories. Work from the appropriate checkout and read its own AGENTS.md before editing.

| Directory | Responsibility |
| --- | --- |
| Kovka | Rust reference models, build checks and future language tooling |
| Kovka-Research | Contracts, research logs, decisions and the design brief |
| KnowledgeQuery | Existing requirements and traceability tools |

Use English for public project files and commit messages. Keep unrelated changes in their own checkout. Run `git status --short --branch` in each repository you plan to change.

The first task is described in the project brief. Preserve the draft status of CTR-001. The current model covers sampled logical behavior. Explain exactly which tests, cross-builds or measurements you performed.

For the full local check run `(cd Kovka && sh scripts/check.sh)` after installing the prerequisites in Kovka/README.md. The workspace root does not need a Git repository.
