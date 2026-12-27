# 010 — Do text and typed edits produce the same relay program?

**Yes for the 216 representative tables tested.** The first P1 gate compares two inputs, not two models. It uses the [P0 checker and search](009-semantic-pipeline.md), [CTR-001 draft revision 1](../specs/CTR-001-relay-timer.md) (D) and [EXP-001 experimental revision 1](../specs/EXP-001-relay-choice.md) (W). Neither contract nor the reference changed.

## Reproduce

Use [Kovka 8b85e66](https://github.com/bimawa/Kovka/tree/8b85e666ef6a5f6bb0e1bcb238e4f267afa30520) and the [contract snapshot](https://github.com/bimawa/Kovka-Research/tree/803c0bbecaad5b3047e9e62932e101f5714b0c64/specs). From the Kovka root:

```sh
sh scripts/check.sh
```

The check passed formatting, strict Clippy, **44 host tests** (7 IR, 6 model, 6 reference, 25 Hammer), both examples and the `riscv32imc-unknown-none-elf` release library build. Host: `aarch64-apple-darwin`, rustc `1.98.0 (88d9e12ae)`, Cargo `1.98.0 (797e8a9bc)`. The input adapters run on the host, not in firmware.

## What was compared

The [harness](https://github.com/bimawa/Kovka/blob/8b85e666ef6a5f6bb0e1bcb238e4f267afa30520/experiments/relay-timer/examples/hammer/peers.rs) starts from two independently written Restart fixtures. Human parses `peers/restart.txt` and replaces one action token at a time. Machine edits typed records by key without passing through text. Both submit to `Program::from_rules`. Only the six action slots vary; the pulse is 5,000 ms.

For each Smith candidate, apply the same edits in opposite orders. Compare each result with the expected canonical program, reverse the rule rows and resubmit each input. Both orders agreed. Anvil returned the same verdicts, including rejection details, on both paths: one admission under D and two under W.

Replay the original pair from idle at raw origins `0` and `0xfffffff0`. Try one to three observations starting at elapsed zero, then gaps `0, 1, 4000, 4999, 5000, 5001` ms and events `Tick, Start, Reset` in that order. States and thus sampled commands matched at every observation: **216 × 2 × 1,029 = 444,528 paired traces**, or 1,307,664 paired samples counting repeated prefixes. This is bounded replay through one interpreter, not independent proof of that interpreter. The separate Forge comparison still covers only the two admitted policies.

- **Repair D:** Restart failed. Replacing `Active.Start` with `Keep` in each candidate yielded Ignore, which passed. No edit to D was needed.
- **Clarify W:** both passed. `Start 0, Start 1, Tick 5000` ended OFF for Ignore and ON for Restart at both origins. Ask which behavior is intended; missing `Active.Start` is not permission to choose.
- **Controls:** keeping the pulse on RESET failed both contracts; `Start 0, Reset 0` exposed the difference. At exact expiry `Start 0, Start 5000, Tick 9999, Tick 10000` yielded `ON ON ON OFF` for both policies, including across rollover.

## Failure cases and regressions

The [diagnostic tests](https://github.com/bimawa/Kovka/blob/8b85e666ef6a5f6bb0e1bcb238e4f267afa30520/experiments/relay-timer/examples/hammer/peers/tests.rs) compare the IR error separately from its location. Zero pulse wins, then duplicates by `KEYS`, then missing keys by `KEYS`. All 15 duplicate-key pairs agreed with opposite orders between producers. Ambiguous edits left both inputs unchanged. Malformed text and overflowing numbers failed at parsing, not contract checking.

**Repeated IDs.** An ID alone cannot identify the offending record. In the regression, `Active.Reset` repeats first, but `Active.Start` wins by key order. Its three occurrences share ID 22 at original indices 0, 3 and 5. Machine returned `{ id: 22, index: 3 }`, the second occurrence in the submitted array. Human reports a half-open UTF-8 byte range in the original text. See [ADR-002](../docs/decisions/ADR-002-peer-inputs.md).

**Line endings.** Before correction, two failures were reported with CRLF and five without a final LF. Tests assumed literal LF suffixes; reversing newline-bearing chunks could concatenate two statements. Hammer now inserts separators between logical rows. Only the reordered copy is reconstructed; Human still locates errors in the original bytes.

In a disposable workspace copy, rewrite `experiments/relay-timer/examples/hammer/peers/restart.txt` as the same seven lines with each separator and terminator combination, then run `sh scripts/check.sh` after each rewrite. All four physical files passed all 44 tests and the same replay count: LF (165 bytes), CRLF (172), LF without a final newline (164), CRLF without a final newline (170). The regression also checks the duplicate range after LF and CRLF input.

## Limit and next test

Two tested row orders do not cover every permutation. This host experiment establishes neither formal equivalence nor hardware timing nor a better agent interface. No model or reviewer trial ran. Next, dry-run the [proposed judge](007-agent-generation.md) offline: a guess under W must not score as a clarification, even if the guessed implementation passes W.
