# Kovka project brief

Start with [the Kovka vision](vision.md) for the design principles and success criteria. This brief tracks the current experiment and what to do next.

Kovka is a working name for a systems language designed for collaboration between engineers and coding agents. The engineer should be able to review intent, edge cases and evidence, then open the low-level code when layout, timing or hardware behavior matters.

## Where the design started

Comparing [Blood](https://github.com/anomalyco/blood) and [IDEKA](https://github.com/kvthweatt/IDEKA) raised a practical question. If an agent writes most of the implementation, how much code must a human read to know whether the program does the right thing?

A simple example revealed the problem. For a video player, “report a stall after 500 ms” can mean `elapsed > 500` or `elapsed >= 500`. Both functions agree on 65,535 of the 65,536 unsigned 16-bit inputs. The most informative thing to show the reviewer is the behavior at exactly 500 ms.

The relay experiment takes this idea to stateful behavior and a wrapping clock. See [CTR-001](../specs/CTR-001-relay-timer.md).

## What exists

- [Kovka](https://github.com/bimawa/Kovka) contains a Rust reference implementation, host tests, an example trace and a bare-metal library build check.
- This repository records experiments and draft decisions.
- [KnowledgeQuery](https://github.com/bimawa/KnowledgeQuery) is an independent Git and Markdown knowledge system. Its existing links can help locate implementation evidence.

Kovka syntax, a verifier, a compiler and a KnowledgeQuery adapter are proposals. No formal proof or hardware run is claimed.

## Next task for Codex

Build a host-side experiment that compares two candidate policies for a repeated START. Keep the existing reference policy intact. Implement the alternative in experiment code and search for a short trace that produces a different logical output. Report the first disagreement with the event times and both results.

Acceptance criteria

1. Exercise at least the ignore and restart policies. Identify a disagreement without requiring the reviewer to read Rust.
2. Show that equivalent policies yield no witness within the stated search space. Document the exact bounds.
3. Include a rollover trace and a START exactly at expiry.
4. Run the existing workspace checks and report host and cross-target results separately.
5. Leave policy approval to a human. Record the chosen rule in a new contract revision once approved.

## Open design questions

- How small can the initial typed contract language be while expressing state transitions, effects and observation timing?
- Which properties deserve proof first, and how should the tool expose an inconclusive result?
- Can a developer inspect an explicit hardware operation and its target-specific lowering without writing inline assembly?
- Which compiler or verification backend should be reused? Compare options on the same observable behavior.
- What licenses should cover the code and the research material?

See the [architecture](architecture.md), [prior work](../research/002-prior-work.md) and [repository decision](decisions/ADR-001-workspace.md).
