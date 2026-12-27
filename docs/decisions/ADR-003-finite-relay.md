# ADR-003 — Check relay transitions separately from trace search and code generation

**Status** — accepted for this experiment only. The repeated START policy remains open.

## Context

The [vision](../vision.md) asks reviewers to distinguish a choice left open by a requirement from a defect. **D** is [CTR-001 revision 1](../../specs/CTR-001-relay-timer.md), a draft requiring an active START to keep the saved time. **W** is [EXP-001 revision 1](../../specs/EXP-001-relay-choice.md), a separate research contract allowing either keep or save now on that row alone. Expiry comes first in both: START at expiry begins a new pulse. W neither revises D nor authorizes a policy change.

## Decision

Keep the [workspace](ADR-001-workspace.md) small and separate four responsibilities around the [canonical program](ADR-002-peer-inputs.md):

- **Smith** proposes 5,000 ms tables. Idle `Keep` behaves like `Clear`, so Smith uses one representative. Two choices per idle row and three per active row give `2³ × 3³ = 216` candidates. Smith cannot approve them.
- **Anvil** checks the chosen contract's duration and successor relation. It interprets candidate actions independently of the expected relation, without calling the interpreter, reference, proposer, generator or trace search.
- **Forge** lowers the actual W-admitted programs to standalone code at build time. Require exactly one ignore and one restart program, identified by `Active.Start`, not enumeration order. Check each against D separately.
- **Hammer** searches from boot for differing sampled outputs. For example, `Start 0, Start 1, Tick 5000` distinguishes ignore (OFF) from restart (ON). Both choices are allowed by W; retaining the pulse on RESET violates both contracts.

## Why a finite check

Under the contract's wrapping clock and observation assumptions, use `Idle` or the unsigned modular age capped at 5,000 ms. All ages at or above the cap expire before any rule can inspect them. Younger ages must stay distinct: keeping age 1 and saving age 0 both command ON now but imply different expiry times. Compare successor ages, not just outputs, for `(1 + 5,001) × 3 = 15,006` state/event cases per program. Reusing the interpreter as the oracle could hide a shared mistake.

## Consequences

Exhaustiveness applies only to those abstract transitions. It depends on the IR, the abstraction and Anvil's encoding of the selected revision. Tests cover particular executions. Hammer's shortest witness minimizes observations within its search bounds; no witness there does not establish equivalence. Neither the check nor a cross-build proves the lowering correct or measures a physical relay.

A replacement Smith must submit validated candidates for the same checks. A replacement backend must preserve sampled behavior and needs fresh comparison and target evidence. Neither requires a live model or KnowledgeQuery. Revisit the abstraction if rules can observe absolute time, expired age or additional state; revise the contract separately with human approval before changing policy.
