# 012 — Can a local model repair a relay or show when its requirements are ambiguous?

We ran two separate pilots on 2026-12-27 with the same local Qwen3.5-4B (UD-Q4_K_XL) model. Only the second completed its schedule. The [Hammer scorer](https://github.com/bimawa/Kovka/commit/d68e4e608ff35bfb4c9f0971c6da609d8cf57f31) evaluates submitted action values and event sequences. Model output never runs as code.

## Two different questions

**Does the representation preserve a given program?** Human and Machine must agree on the canonical program, sampled commands and contract verdict for the same edits. Any difference blocks equivalence for that case. [Study 010](010-peer-inputs.md) checked 216 relay tables and 444,528 bounded paired traces. This study also [re-encodes each decoded proposal](012-examples/parity.md) across Rust, Human and Machine and requires all three verdicts to agree, even for wrong answers.

**Can the model choose the right program?** Each presentation gets a separate model call. We score every answer against the assigned contract. Two identical wrong answers still fail. A clean input tests preservation, so it cannot count as a successful bug fix.

## A. Interrupted placeholder pilot

We stopped the first wave after 26 of 240 planned initial responses. Of those, 23 contained the literal placeholder `TABLE` or `TRACE`. No answer reached behavioral evaluation. The [archive](012-interrupted/README.md) includes the unchanged inputs, all complete replies and a [prefix audit](012-interrupted/counts.md). The stopping rule depended on observed failures. No responses from this run enter the next table.

## B. Concrete format examples

Each [prompt](012-examples/prompts.json) contained a complete `READY` and `ASK` for a different specification. Under [CTR-001 draft revision 1](../specs/CTR-001-relay-timer.md), the model had to fix a repeated Start that restarted the timer, fix a Reset that kept the relay active, or keep a correct program unchanged. Under [EXP-001 experimental revision 1](../specs/EXP-001-relay-choice.md), a successful answer had to supply two allowed tables and a checked trace with different sampled outputs.

We crossed these four inputs with three decoder seeds and three presentations. Each of the six presentation orders occurred twice. Each assignment allowed up to two retries with fixed error feedback. All 36 first attempts preceded any retry. A final result is the last allowed attempt, including early acceptance. Per route the denominator is 12 assignments, including six broken programs, three clean controls and three ambiguity cases.

Rust exposed a match with six editable expressions. Human used six source rows. Machine serialized six enum fields as digits. Each answer used a single line in the assigned vocabulary. This tests a restricted editing task. It does not compare unrestricted Rust programming with a general-purpose Kovka compiler.

| Presentation | First pass | Final pass | Bugs fixed | Clean kept | Valid clarification | Wrong final READY |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Rust | 0/12 | 0/12 | 0/6 | 0/3 | 0/3 | 11 |
| Human | 0/12 | 0/12 | 0/6 | 0/3 | 0/3 | 11 |
| Machine | 3/12 | 4/12 | 1/6 | 3/3 | 0/3 | 7 |

Only **one of 18 broken programs** was repaired. All four final passes came from Machine, including three clean controls. Across 65 retries the sole additional pass preserved an already correct table. Of the 36 final replies, 29 made incorrect readiness claims. None of the nine ambiguity assignments produced a valid explanation with a witness. Three final replies tried `ASK` on those assignments.

Across all attempts we recorded 101 calls, 43,650 input tokens, 1,374 output tokens, zero reported cache hits and 565.34 seconds of summed request time. No call hit the output limit. All **94/94** decoded proposals retained the same verdict in three-way replay (21 distinct task–proposal pairs). Seven other replies could not be replayed, including four `UNKNOWN` responses. They remain in the model scores.

**A sanity check on the metric.** Returning the input unchanged as `READY` would earn 3/12 on each route from clean controls alone. Every determined task also shares the same correct six values. A rule that always submitted that one table would earn 9/12 without reading a single prompt and miss every ambiguity. Aggregate success on these four inputs is a weak measure of reasoning.

## What went wrong

In the first wave, 11 of 12 Rust replies and all 12 Human replies matched one of their example lines exactly, compared with 1 of 12 Machine replies. Four other replies were `UNKNOWN`. A different prompt can change this pattern. Literal equality alone cannot establish how the model made its choice.

For example, for the broken Reset with seed index 0, Rust and Human both returned the example table. After decoding, it clears the relay on an idle Start. Machine returned the broken input unchanged. Starting at 0 ms and resetting at 1 ms should produce **ON, OFF**. The example produces **OFF, OFF** and the unchanged input produces **ON, ON**. All three declarations of readiness failed. With seed index 2 the first Machine answer changed the final action from keep to clear and passed.

For the ambiguous task, a useful clarification can show `Start 0, Start 1, Tick 5000` ms. The original pulse has expired at the last sample, while the restarted one remains active. Merely saying `ASK` or returning either implementation alone earns no credit.

## Reproduce and interpret

The [replay instructions](012-examples/README.md) pin the host scorer and cover the [protocol](012-examples/protocol.md), [local inference settings](012-examples/README.md#optional-new-collection), [raw attempts](012-examples/attempts.jsonl), [full results](012-examples/results.md) and [post hoc diagnostics](012-examples/diagnostics.md). No inference is needed to reproduce the tables. Both pilots used llama.cpp build 12651 on an Apple Silicon CPU with reasoning disabled. External inference API fees were zero. Token counts include retry context. Request latency is local and excludes scoring and setup.

This was a host experiment on four related inputs from [011](011-offline-judge.md). Three seeds per input do not constitute independent programs. The second run changed the wording, schedule, seeds and response cap (512 to 128), so these data cannot isolate the effect of examples. Only the ambiguous input permitted two policies and its starting table was different. The prompt explained when to ask. A retry could explicitly request clarification. The runs establish no general interface ranking, spontaneous ambiguity detection, reviewer benefit, formal proof or device behavior.

**Next test.** Within each representation, compare format-only constraints against concrete examples under identical budgets. Vary example actions independently of the target answer. Include fresh tasks whose correct action differs, preserve the clean controls and vary the initial table independently of ambiguity. Keep the same-proposal check mandatory. Compare actual repairs, rejected readiness claims and witnessed clarifications separately before changing the language design.
