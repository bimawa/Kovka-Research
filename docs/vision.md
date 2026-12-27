# The Kovka vision

*You define. AI forges. Math verifies.*

Kovka is a proposed systems language for engineers who want to delegate implementation to an AI agent and retain control over observable behavior, resource use and hardware operations. Our goal is to make a small contract, a handful of decisive examples and independently checkable evidence enough for many reviews. The engineer can still inspect and edit the source and the generated instructions.

## What the reviewer should see

“Turn on the relay for five seconds when START arrives” leaves a decision open. If a second START arrives four seconds later, when should the relay turn off?

| Observation | Ignore another START while active | Restart the timer |
| --- | --- | --- |
| START at 0 s | ON | ON |
| START at 4 s | ON | ON |
| Tick at 5 s | **OFF** | **ON** |
| Tick at 9 s | OFF | OFF |

The reviewer can decide between these policies at the five-second mark. A program can satisfy a weak requirement while doing something its author never intended. We want Kovka to find short traces like this one, show the consequences and let the engineer specify which differences matter. Some variation may be intentional.

[CTR-001](../specs/CTR-001-relay-timer.md) models the first policy as a draft. Its scope is the sampled logical output. Measuring the physical relay requires a separate experiment.

## Who decides what

1. **The engineer defines intent.** Specify the observable behavior, permitted variation, timing assumptions, resource limits and target features. Review the cases that distinguish competing interpretations.
2. **The agent proposes an implementation.** Generate code, optimizations, tests and candidate proof steps against a fixed contract revision. If the contract needs to change, submit that change separately for human review. An agent cannot approve its own relaxation of a requirement.
3. **Independent tools check the claims.** Look for contradictions, impossible preconditions and missing cases. Check each property against the selected implementation and target. Return a concrete counterexample when possible. State the search bounds or report an inconclusive result when a property remains unresolved.

A proof establishes a property under stated assumptions. It cannot decide whether the engineer chose the right requirement. The reviewer should always know which assumptions remain and which properties still need tests or measurements.

## Language design priorities

- **Readable by people and predictable for agents.** Favor a small, unambiguous grammar, explicit semantics and a consistent way to express common operations. Keep source editable by hand. Give diagnostics stable identifiers, source locations, failing values and machine-readable details.
- **Contracts in the language.** Express types, state transitions, ownership, effects, allocation rules and resource limits alongside the interface. Define integer widths, overflow and memory layout explicitly. Check limits at compile time where the available model permits it.
- **Control over the hardware.** Provide typed operations for device access, atomics, memory ordering, SIMD and cache controls. For each operation, specify required target features, observable guarantees and what happens when support is absent. Distinguish clearing a buffer from influencing cache behavior. Make the generated assembly easy to inspect.
- **Predictable cost.** Support bare-metal programs without a mandatory runtime or garbage collector. Compare abstractions with direct implementations using code size, stack use, memory traffic and execution time.
- **Reproducible builds and checks.** Build from versioned inputs without a live model or documentation service. Reuse evidence only while the relevant contract, implementation, target, assumptions and tools remain valid.

## How the pieces fit

[KnowledgeQuery](https://github.com/bimawa/KnowledgeQuery) tracks requirements and decisions. In the proposed workflow, **Kovka** expresses the contract and program, **Smith** proposes changes, **Hammer** searches for distinguishing examples, **Anvil** checks proof obligations and **Forge** emits target code. These names describe responsibilities. The [architecture proposal](architecture.md) explains the boundaries and evidence model.

Start with Rust reference experiments on RV32IMC for ESP32-C3. Compare RV32IMAC next. Longer-term targets include RV64, AArch64, Cortex-M and x86-64. WebAssembly is a candidate. Each target needs its own evidence for hardware-specific claims.

## How we will judge the idea

Give engineers the same task with two review methods. One group reviews generated source and tests. The other starts with a contract, distinguishing traces and evidence, with access to the same source. Include both a deliberately ambiguous rule and an implementation defect such as a timer that expires early at rollover.

Measure how often reviewers catch each problem, how long decisions take and how often they need to inspect code. Record false confidence as well as successes. For agent workflows, measure correct solutions per attempt, repair cycles and token use. For toolchain choices, compare build and verification time, code size and runtime cost on the same inputs.

Start with the [relay experiment](../research/001-relay-timer.md). Evaluate [existing tools](../research/002-prior-work.md) before building new ones. Keep current results and the next task in the [project brief](handoff.md), and record durable design choices as architecture decisions.
