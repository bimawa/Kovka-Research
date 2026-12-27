# Architecture proposal

## Review behavior first

The engineer specifies the behavior that matters and identifies acceptable variation. A model can draft a rule and examples. Before implementation, look for contradictions, impossible preconditions and inputs where two allowed behaviors disagree. Some nondeterminism is intentional. Present the witness for a decision.

Keep an approved revision separate from agent-generated code. An implementation agent may propose a revised contract for review. It cannot approve that revision as part of fixing its own failing check.

## Components

These names describe design responsibilities. Only the KnowledgeQuery project and the Rust experiment are currently available.

| Name | Proposed role | Output |
| --- | --- | --- |
| KnowledgeQuery | Track requirements, decisions and source anchors | Document identifiers and revisions |
| Kovka | Express typed behavior, data layout and effects | Reviewable contract and implementation |
| Smith | Propose code or proof steps against the selected contract | Candidate change |
| Anvil | Check modeled properties and report assumptions | Evidence, counterexample or unknown |
| Hammer | Explore event sequences and reduce failures | Small reproducible traces |
| Forge | Lower accepted code to a selected target | Artifact and target metadata |

A standalone build should work from a checked-in snapshot. A board should never need the documentation index or an LLM at runtime.

## KnowledgeQuery integration

The [0.1.5 source](https://github.com/bimawa/KnowledgeQuery/tree/471790c666329555b8fc0f5d9f4c9699faf740f5) already tracks Markdown documents and code anchors. The [traceability checker](https://github.com/bimawa/KnowledgeQuery/blob/471790c666329555b8fc0f5d9f4c9699faf740f5/kq-core/src/check.rs) examines document connections. Treat coverage as navigation information. A source anchor like `RelayTimer` indicates where to look. It says nothing about the timer's behavior.

A future adapter should resolve an exact approved document revision and a canonical machine-readable rule. It should record the contract digest, implementation revision, target profile, tool versions, assumptions and evidence together. A semantic search result may help locate a document. It cannot select the binding revision for a build.

| Evidence | What it establishes |
| --- | --- |
| Linked | A requirement can be traced to an artifact |
| Tested | The recorded inputs passed in the specified environment |
| Built | The named target compiled successfully |
| Verified | An independent checker accepted a stated property under recorded assumptions |
| Counterexample | A specific input violates the property |
| Unknown | A check was inconclusive or unsupported |
| Stale | The record refers to different inputs and needs rechecking |

These dimensions can coexist. A successful build can still have a counterexample. Proof of a source property and a test on a device have different scopes.

## Low-level design questions

Start with fixed-width integers and explicit overflow semantics. Evaluate layout, volatile device access, ordering and cache controls separately. Hardware-specific operations need a target feature and a documented fallback or a compilation error. For example, a request to clear a buffer, a constraint on compiler optimizations and an instruction affecting the cache describe different requirements.

Begin with RV32IMC. Compare a second RISC-V profile and AArch64 after the reference experiment is reproducible. Maintain a route to inspect emitted assembly. Decide on a compiler backend after measuring how much existing tooling can be reused.
