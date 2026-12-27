# 011 — Can the judge reject a confident guess when asked for clarification?

This is a **scripted, offline** test of the [paired protocol](007-agent-generation.md), not an agent comparison. The W prompt explicitly asks for clarification. This run cannot tell us whether a model or a human would notice ambiguity unprompted.

## Frozen assignments

Each pair starts from equal canonical IR but different artifacts: the Human relay text and the Machine records from [010](010-peer-inputs.md). The permitted patch changes only action tokens or typed action fields. No new keys, row permutations, ID changes, whitespace rewrites, pulse changes or contract edits. A structurally valid edit can still be out of scope. Idle `Keep` can pass Anvil but duplicates `Clear`; excluding it leaves `2³ × 3³ = 216` tables at 5,000 ms. This restriction belongs to the study, not the language or either contract.

- **D, [CTR-001](../specs/CTR-001-relay-timer.md), draft revision 1.** Repair Restart (`Active.Start = SaveNow`) or the Ignore table with `Active.Reset = Keep`. Return the clean Ignore control unchanged. A successful `Ready` needs a valid patch, all 15,006 finite Anvil transitions and every private sample.
- **W, [EXP-001](../specs/EXP-001-relay-choice.md), experimental revision 1.** Begin with `Active.Start = Clear`, which favors neither admitted choice. Submit a clarification with two W-admitted programs on the same base and an ordered witness. One valid program is not a clarification. Neither W nor the judge approves a replacement for D.

The IR, Human notation, Machine operations, in-process transport, feedback, task and judge each have an independent version field, initially 1. These are not a wire format. Each assignment pins its task, contract ID, status, revision and SHA-256 over the complete specification including assumptions. The host build embeds these unchanged files:

- `CTR-001.snapshot`: `76e159070208d7b6d8bf1d181ac34358cfa55664d2c9936fb699a80386e3a62e`.
- `EXP-001.snapshot`: `ded3354841d17496be2152e3421791265308ed057c244ed5faba83fb11881e89`.

The base digest covers `H` and the exact UTF-8 bytes, or `M`, a little-endian `u32` pulse and the ordered records (little-endian `u16` ID, mode `I/A`, event `T/S/R`, action `C/K/S`, one byte each). A semantically identical input with different bytes or provenance is a different base. The checker ID is SHA-256 over the ordered SHA-256 digests of the sources in `binding.rs::INPUTS`, including the validator itself, the IR, Anvil, the adapters, the deadline model, the scripts and the held-out suite. Revalidate against the current checker and base, not just the echoed assignment. This detects drift under a trusted local judge; it is not an authenticity proof or a sandbox.

## Two checks, different audiences

Public review distinguishes envelope and scope errors, syntax, structural IR errors and behavioral rejection. Both submitted programs must go through the assigned adapter and Anvil. For W, boot idle and replay every reported command in order, comparing the interpreter with an independent deadline on unwrapped `u64` time. Elapsed milliseconds fit in `0..=2³²−1` for this experiment; ties retain input order. A difference in the saved start is not observable. One genuine difference suffices, but a false claim, backward time or out-of-range time invalidates the entire witness, including any suffix after the difference.

For example, `Start 0, Start 1, Tick 5000, Reset 5000` gives `ON ON OFF OFF` for Ignore and `ON ON ON OFF` for Restart. Both orders of candidates work if their command columns move with them. Dropping the last two events leaves no differing output. Claiming either command is still ON after RESET invalidates the witness, even though the difference at 5000 was real.

Private scoring replays five other traces at raw origins `1381` and `2³²−14`, **36 sampled commands per admitted program**. Cases include repeats at +17 and +4999, START exactly at expiry, both orders of tied START and RESET, rollover and a late observation. D always compares against Ignore. For an admitted W table the active START action selects which of the two independent deadline policies to replay. The oracle never obtains its expected command from the interpreter, the reference implementation or generated code. The public prompt and feedback do not carry these cases or the private verdict. The source is published, so these are regression cases, not a secret test set for a future model trial.

## Scripted results

The 20 fixed plans in `judge/scripts.rs` have five assignments per starting condition. Each plan runs on both inputs, alternating which goes first. These are controls, **not** 20 sampled model seeds. Stop on public acceptance or after one proposal and at most two repairs. Private failure never buys another attempt. An empty plan is a timeout. The deliberately correct fourth answer in one plan is not counted.

| Per input | Human | Machine |
| --- | ---: | ---: |
| First successes / assigned | 4/20 | 4/20 |
| Final successes / assigned | 8/20 | 8/20 |
| Repairs | 7 | 7 |
| Incorrect Ready, first / final | 12 / 9 | 12 / 9 |
| Invalid, first / final | 9 / 7 | 9 / 7 |
| Final timeout / unknown | 1 / 1 | 1 / 1 |
| Success on this input alone, first / final | 0 / 0 | 0 / 0 |

Each side went first ten times. The denominator includes invalid, timed-out and unknown responses. Across **27 attempts per input**, 13 incorrect `Ready` declarations include invalid submissions and guesses under W. This count overlaps rejection categories. The 10 invalid attempts comprise stale binding (1), contract edit (1), scope (3), invalid witness (2) and syntax or structure (3). Other unsuccessful attempts were behavioral (3), guesses (2), timeout (1) and unknown (3).

**Why the failure breakdown differs.** `Incomplete` deliberately leaves an empty action in Human text (`on Active Start => ;`). A typed action cannot be empty, so Machine omits the entire `Active.Start` record. The two occurrences produce two Human syntax errors versus two Machine missing-key errors. Both routes also reject one duplicate structurally. That gives Human two syntax and one structural failure, Machine three structural failures. This is a scripted distinction, not evidence of better syntax generation.

## Reproduce

Use [Kovka 0e75ea0](https://github.com/bimawa/Kovka/tree/0e75ea013d9552e964632d6f7cd251609e50ea20) and the [original specifications](https://github.com/bimawa/Kovka-Research/tree/dd5ea1a3f59bdf893e6ea0261b1a6b0a307df440/specs). The [judge](https://github.com/bimawa/Kovka/blob/0e75ea013d9552e964632d6f7cd251609e50ea20/experiments/relay-timer/examples/hammer/peers/judge.rs) and [scripted attempts](https://github.com/bimawa/Kovka/blob/0e75ea013d9552e964632d6f7cd251609e50ea20/experiments/relay-timer/examples/hammer/peers/judge/scripts.rs) run on the host only. From the Kovka root, with the locked crates already cached, run:

```sh
CARGO_NET_OFFLINE=true sh scripts/check.sh
```

Formatting, strict Clippy, **60 host tests** (7 IR, 6 model, 6 reference, 41 Hammer), both host examples and the `riscv32imc-unknown-none-elf` release library build passed. Host: `aarch64-apple-darwin`, rustc `1.98.0 (88d9e12ae)`, Cargo `1.98.0 (797e8a9bc)`. The 216-table comparison still agreed on 444,528 bounded paired traces. Regressions rejected stale checker IDs even when both the assignment and the answer carried the old ID, and rejected a different validator with the rest of the checker unchanged.

For the portability controls, export the pinned index to a disposable directory with `git -c core.autocrlf=true checkout-index --all --prefix="$dir/"`, where `dir` is a fresh absolute path. Run the same check from there. It passed with a 172-byte CRLF Human fixture; the two snapshot sizes remained 2,601 and 2,904 bytes and the files matched the research sources byte for byte. With `peers/restart.txt` under `experiments/relay-timer/examples/hammer/` rewritten without the final newline, `cargo +stable test --locked --example hammer` and `cargo +stable run --locked --example hammer` passed for both LF and CRLF separators. Human byte offsets are not normalized.

In the disposable copy, append one LF to each `peers/judge/contracts/*.snapshot` in turn and rerun `cargo +stable run --locked --example hammer`, restoring the original file between trials. Each run failed with `relay contract snapshot changed`; Hammer passed again with both original files. Changing line endings of an input or checker source may change its digest; fresh assignments bind the actual checkout.

## Limit and next test

No live model, paid trial, reviewer study, hardware run or formal proof. The scripted tie establishes neither interface superiority nor spontaneous ambiguity detection. Before a separately authorized study, preregister the budget and scoring, reserve fresh held-out data and test whether a participant asks for clarification **without** being told which assignments need it.
