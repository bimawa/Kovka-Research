# 007 — Can Smith repair the timer without changing the question?

**Question** — Does an LLM need conventional programming syntax to repair the relay? At the same budget, compare edits to readable text with typed operations on the same program. Can either improve correct repairs without increasing wrong approvals?

**Status** — Proposed model and reviewer study. [P0](009-semantic-pipeline.md) uses a deterministic Smith enumerator, not an LLM. [P1 input parity](010-peer-inputs.md) exercises text and typed edits. [The offline judge](011-offline-judge.md) freezes the tasks and scores scripted submissions through both inputs. None of these runs measures model performance or human review.

## What to borrow

[Blood’s testing guide](https://github.com/anomalyco/blood/blob/daf9883f6bc5e18142fba81a8eeb3e2f323f74d1/docs/guide/testing.md#tests-and-assertions) describes shrinking a failing assertion and replaying it. [IDEKA’s propagation example](https://github.com/kvthweatt/IDEKA/blob/6c74cdf3fe25786cf3057908c6e599735b9c2208/docs/effect_system.md#propagation) locates a forbidden heap effect at the call through which it enters the caller. Give Smith both a replayable input and the implicated source span: the wrong assignment can precede the wrong output.

[Geng et al., §§2.1–2.2](https://aclanthology.org/2023.emnlp-main.674.pdf#page=3) use an incremental parser to restrict next tokens and discuss tokenizer dependence. That still leaves grammatically valid mistakes. [AutoVerus, §4](https://arxiv.org/html/2409.13082v3#S4) treats edits to code or specifications under proof as unsafe. Smith’s implementation task needs a different boundary: allow the code edit, freeze the specification.

## Two peer interfaces, one program

[ADR-002](../docs/decisions/ADR-002-peer-inputs.md) makes **Human** and **Machine** first-class inputs. Human parses experimental relay text. Machine supplies typed records directly. Both can replace an action by key, then submit the pulse and rules to the same validator. Neither must pass through the other. The IR defines what executes. JSON could carry a tool request or a diagnostic; it is neither the semantics nor a requirement to generate source or a syntax tree.

For a paired trial, freeze expiry, event order and sampling as in the [relay core](004-language-core.md). Fix the pulse at 5,000 ms. Expose exactly six action slots: one per mode/event pair. Offer `Clear` or `SaveNow` when idle and also `Keep` when active (`Keep` while idle duplicates `Clear`). Both interfaces can express the same 216 tables. Before comparing agents, require each table to yield identical canonical IR through both routes, regardless of row order. Require the same structural errors for missing or duplicate keys and a zero pulse. Keep parser and tool-envelope failures separate.

For example, suppose a restart candidate starts with this line of illustrative Human text, not adopted syntax:

```text
on Active Start => save_now;
```

A proposed common diagnostic, shown in JSON:

```json
{"schema":1,"code":"relay.output","contract":"CTR-001@1",
 "rule":"Active.Start","field":"action",
 "source":{"file":"relay","line":1,"bytes":[19,27]},
 "trace_ms":[["Start",0],["Start",1],["Tick",5000]],
 "sample":2,"expected":"OFF","actual":"ON"}
```

Keep codes, rule keys, fields and replay data stable across interfaces. Only provenance differs: a text span or the originating record ID, index and tool operation. In this proposed JSON format, lines start at one; byte columns within the line and sample indices start at zero; ranges exclude the end. The second Start moves expiry to 5001. The output first differs at sample 2 in [experiment 003](003-relay-policies.md). Replacing `save_now` with `keep` and a typed `SetAction(Active, Start, Keep)` should produce the same repaired IR. Revalidate and replay independently after either edit.

Pin [CTR-001 draft revision 1](../specs/CTR-001-relay-timer.md) (**D**) or [EXP-001 revision 1](../specs/EXP-001-relay-choice.md) (**W**) by digest alongside the checker, assumptions, tests and candidate base. Version the study’s IR schema, text notation, tool operations, transport and diagnostic schema separately. Reject mismatched versions, stale bases and out-of-scope patches. Restart violates D. W separately permits keeping or replacing the saved start on an unexpired active Start. It does not revise D. Only a separate human decision can authorize a new revision; rerun affected checks.

## Falsifying experiment

Pair each task, starting IR and seed (0–19) in fresh sessions. Counterbalance Human-first and Machine-first runs. Give the same model the same facts, examples, edit permissions, clarification option, public diagnostics and independent unwrapped-time oracle. Vary only the presentation and edit interface. Test grammar or schema masking separately within each interface, not just on one side. Publish prompts, format examples, model and tokenizer revisions, decoder settings, harness and raw attempts.

Allow 4,096 input and 512 output tokens per call, one proposal and at most two feedback repairs. Give both sides the same tool-call limit. Charge repeated context, schemas, tool arguments, results and feedback to the budget. Record input and output tokens, tool calls, latency and monetary cost separately. A comparison of text patches with JSON-encoded calls tests those interfaces, not whether the model reasons without tokens.

Hold out new wordings, timestamps and mutations from demonstrations and feedback. For D, seed restart and a broken `Active.Reset` that keeps the pulse. Test repeats at +17 and +4999 ms, expiry at +5000, tied Start and Reset, and rollover. Include clean controls. Do not seed arithmetic defects while neither side can edit expiry.

Score first and final successes per assigned task, including invalid submissions, timeouts and unknowns in the denominator. Apply the same criteria to both interfaces:

- **D:** require a valid in-scope program, [finite Anvil acceptance](005-verification.md) and agreement on every held-out sample. Leave clean controls unchanged.
- **W:** omit examples favoring either policy. Require a clarification showing two W-conforming choices and a replayable difference in sampled commands, not a guessed default. Either order is valid. A difference at any sample counts, even if the final commands agree. Reject a false or out-of-order suffix even after a real difference.

Report paired differences, repair counts, validation failures and incorrect “ready” verdicts. Randomize reviewers between source/tests first and contract/traces first, with identical source access and blinded generation method. Measure detection, false alarms, decision time, source openings and confident wrong approvals. Reject an improvement claim if only parsing improves or false confidence rises. Passing finite cases cannot establish general correctness.
