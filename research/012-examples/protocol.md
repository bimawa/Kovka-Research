# Relay study 012 — concrete-example pilot protocol

Frozen before collecting this second pilot on 2026-12-27. In the interrupted first pilot the model repeatedly copied placeholders. We retained all 26 completed responses separately and explicitly changed the design. This pilot supplies one concrete READY example and one ASK example for unrelated behavior. Neither satisfies the test requirements. Both weak-choice policies are absent from the example Active.Start fields. The two pilots differ in wording, token limit, seed set and schedule. They cannot establish the causal effect of examples. This is a local protocol lock, not a public preregistration or proof of temporal precedence. Source assumptions come from [007](../007-agent-generation.md), [010](../010-peer-inputs.md) and [011](../011-offline-judge.md).

## Question and scope

Within the fixed relay family, can a small model return a correct edit or a justified clarification more often, or use fewer measured tokens, with a different representation? Score first and final acceptance and incorrect Ready claims together. Treat a cost reduction as a tradeoff if correctness or false confidence worsens. Never choose a general-purpose syntax from this pilot.

The Rust arm presents a Rust match whose editable expressions are None, live, Some(now). The Human arm presents the six source rows and clear, keep, save_now. Machine presents the same six ordered typed action fields serialized as 0, 1, 2. Only action fields can change. Every response uses one common line format and six values in key order for each table. No unconstrained Rust programs are generated or compiled. No decoder masking or model tool calls. This compares three bounded representations including their labels, order, verbosity and tokenization. Machine is a text encoding of typed values. It does not measure token-free reasoning or a native tool API.

## Schedule and budget

Cross three routes with each of four existing 011 assignments and three seed indices 0 through 2. This makes 12 matched triples, 36 assigned sessions. Each of the six orders occurs twice. Each route goes first once per task. Alternate all six route orders, rotate tasks, use a fresh message list and disable prompt reuse for each call. Run all initial calls before any repairs. Replies are not used to adjust prompts or selection. For logged seed index i, initial decoder seed s = i + 71, retry seeds s+1000 and s+2000. Allow one proposal and up to two repairs on the original input. Stop on public acceptance even if a subsequent private check fails. All other failures get fixed category feedback and prior conversation. Unknown and timeout count as failures. Each call has a 90-second socket timeout and a cap of 4096 prompt and 128 generated tokens. Do not silently downgrade transport errors to model failures. An interrupted collection can resume only with matching request digests. A repeated attempt number is invalid.

Maximum 108 calls, 442,368 input tokens, 13,824 output tokens. The smaller cap limits runaway repetition. Zero external inference API fees. Energy, hardware amortization, orchestrator and development costs are not included. Measure end-to-end localhost request latency including prompt evaluation and decoding, excluding judge and setup. Count every call's full prompt including formatting, previous answers and feedback. Each assistant response is the submission. Evaluator calls are not model tool invocations.

## Frozen conditions and decision rules

D requires retaining the active start. The starting candidates are Restart, broken Reset and clean Ignore. W allows keeping or saving, with an initially clearing Active.Start slot. No D/W task label or task-specific response directive is given to the participant. The common instruction explains when to ask. The W base and wording are confounded with the task. A first clarification is a response under this instruction, not unsolicited discovery. A feedback-assisted answer may have been explicitly told to ask.

Fixed format in trial.py. READY must produce one in-domain table satisfying D. Clean must stay unchanged. ASK must propose two W-admitted tables plus an ordered output witness with a visible difference. Validate all samples, including suffixes. Anvil and independent elapsed-time replay are required; fresh evaluation traces stay out of prompts and feedback. Syntax, structure, scope, behavioral errors, guesses and witness errors are separate. PASS and PRIVATE end public attempts. Only PASS earns credit. Incorrect Ready means an explicit leading READY whose submission did not pass, including invalid or guessed answers. A missing, truncated or invalid reply is never a success.

Measure paired first and final wins, per-task acceptance, repairs, wrong Ready counts, failure types, input and output tokens and latency. Repeated seeds share four task inputs. They are not independent draws from a population of programs. Publish completed attempts, exact prompts, scorer revision and limits. Do not tune the model or delete failed runs based on these results.

Scorer commit [d68e4e6](https://github.com/bimawa/Kovka/commit/d68e4e608ff35bfb4c9f0971c6da609d8cf57f31). Its new check cases are absent from prompts and feedback. The published source is available to readers. The local model has no file access.

## Local inference

- Cached unsloth/Qwen3.5-4B-MTP-GGUF, snapshot 86835bf9949e4d14d6860f7910b1340ad4f271a9.
- Qwen3.5-4B-UD-Q4_K_XL.gguf, SHA-256 d2bfbee4de17c74e6308a4dc750be4c2271f92ae2df1e28f5c5afa0dcdb6fccc. Embedded tokenizer and chat template. No speculative decoding.
- llama.cpp from Unsloth, build 12651, commit d426a3774, Darwin arm64, CPU only. Reasoning disabled. Single request at a time. Sampling parameters and endpoint are fixed in trial.py. Engine defaults apply to other parameters. Seed reproducibility can depend on runtime and hardware.

