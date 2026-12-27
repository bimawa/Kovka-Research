# Research log

| ID | Question | Status |
| --- | --- | --- |
| [001](001-relay-timer.md) | Can a five-second pulse survive counter rollover? | Host tests and cross-build |
| [002](002-prior-work.md) | Which existing techniques should Kovka evaluate? | Source review |
| [003](003-relay-policies.md) | When do Ignore and Restart first disagree? | Bounded host search over hand-written policies |
| [004](004-language-core.md) | Can readers distinguish a requirement, an allowed choice and a missing rule? | Proposed notation and reader study |
| [005](005-verification.md) | Is a disagreement a defect or a choice the contract permits? | Finite checker in 009; broader requirements checks proposed |
| [006](006-lowering.md) | Can direct LLVM lowering match the Rust baseline? | Rust generation in 009; backend comparison and hardware probe proposed |
| [007](007-agent-generation.md) | Can an agent repair a program through typed edits as well as through text? | Larger paired model and reviewer study pending; see 012 for the pilots |
| [008](008-traceability.md) | Which evidence still applies after a change? | KnowledgeQuery source review and offline adapter proposal |
| [009](009-semantic-pipeline.md) | Can the same relay checks expose both a permitted choice and a broken RESET? | P0: exhaustive abstract transitions, bounded host replay of generated Rust and RV32IMC cross-build |
| [010](010-peer-inputs.md) | Do text and typed edits yield the same programs, errors and replay? | P1: 216 tables, diagnostic locations and bounded host replay; no model trials |
| [011](011-offline-judge.md) | Can a paired judge distinguish a repair, a clarification and a confident guess? | P1: frozen offline tasks, scripted scoring and held-out replay; no model trials |
| [012](012-three-arm-pilot.md) | How often does Qwen3.5-4B solve the relay tasks in Rust, Human and Machine formats? | CPU pilots: [interrupted prefix](012-interrupted/README.md) and [36 completed assignments](012-examples/README.md). One repair in 18 cases; [94/94 same-proposal verdicts agreed](012-examples/parity.md) |

## Adding an experiment

Use the next available numeric prefix and a short descriptive filename. Start with a question that could be answered either way.

Include the contract revision, source revision, target and tool versions. Give exact commands, input data and a compact description of the observed result. Include a counterexample or a failed hypothesis when available. Separate simulation, physical measurements and proofs. End with a limitation and a next test that could change the conclusion.

Keep raw credentials, personal conversations, private paths and generated build directories out of the log.
