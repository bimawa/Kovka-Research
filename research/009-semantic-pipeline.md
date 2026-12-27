# 009 — Can the relay checks distinguish a policy choice from a defect?

**Yes, within this experiment.** [CTR-001 draft revision 1](../specs/CTR-001-relay-timer.md) (**D**) admits Ignore but rejects Restart. [EXP-001 experimental revision 1](../specs/EXP-001-relay-choice.md) (**W**) allows either action on each still-active Start. Both reject keeping the pulse on Reset. W does not revise D or approve a policy.

## Finite model

Smith enumerated 216 distinct 5,000 ms tables through the [shared IR validator](../docs/decisions/ADR-002-peer-inputs.md): `Clear` or `SaveNow` on three idle rows, plus `Keep` as a third choice on three active rows. Idle `Keep` behaves like `Clear`. Among these `2³ × 3³` tables, D admitted one and W admitted two. This does not enumerate every implementation of W.

Anvil checked duration, then compared successor ages against an independent [transition relation](../docs/decisions/ADR-003-finite-relay.md), without calling the IR interpreter. Each admission covered **15,006 cases**: idle or age 0–5,000 ms, times three events. The last bucket represents all expired ages. Expiry precedes the event; only the final command is sampled. The wrapping clock requires observing expiry before a full cycle elapses from the saved start.

## Bounded host replay

Hammer started idle and tried lengths 1–3, first event at elapsed 0, then gaps `0, 1, 4000, 4999, 5000, 5001` ms in order. For each gap it tried `Tick, Start, Reset`, preserving equal-time order. First shortest visible differences at raw origin `0`:

- **Choice:** `Start 0, Start 1, Tick 5000` gave Ignore `ON ON OFF`, Restart `ON ON ON`. At 1 ms the saved times differed but both commands were ON. The last sample refutes Restart under D, not W.
- **Defect:** changing only Ignore's `Active.Reset` from `Clear` to `Keep` gave `ON ON` instead of `ON OFF` on `Start 0, Reset 0`. The table was structurally valid but failed both contracts.

Forge lowered the two W-admitted tables to standalone Rust. At **each** origin (`0`, `0xfffffff0`), both compiled functions matched their interpreted commands and saved times on all **1,029 traces, 3,027 samples** counting repeated prefixes. Ignore's commands also matched the unchanged reference. The [003 deadline comparison](003-relay-policies.md) still found Restart's witness at trace 463 and none for Ignore at either origin.

Separate tests used elapsed times. Across rollover from `0xfffffff0`, `Start 0, Start 5000, Tick 9999, Tick 10000` gave `ON ON ON OFF` for both. From origin `1`, `Start 0, Tick 4294967295` gave `ON OFF` at a gap of 2³² − 1 ms.

## Reproduce the snapshot

Use [Kovka 0f366d6](https://github.com/bimawa/Kovka/tree/0f366d635ba88df2c37e27c1d155da02e70ae891) for the corrected P0 experiment. [Kovka-Research 7717d77](https://github.com/bimawa/Kovka-Research/tree/7717d77eee8354abea588fdb4193586a5fa0f10c) contains D; the EXP-001 Markdown has SHA-256 `ded3354841d17496be2152e3421791265308ed057c244ed5faba83fb11881e89`.

**Correction before P1.** The initial 29-test run (local input digest `54818488b49cd198e5f1b31ee5ca20879bca24fb10f663a72f58d30fb74befc1`) missed a diagnostic defect: the first duplicate encountered won. Reordering two repeated keys could change the error. The corrected run passed **31 tests** and reproduced the same admissions, witnesses and replay counts. The two new IR tests cover all 15 pairs in both orders and mixed failures: `ZeroPulse` first, then duplicates in `KEYS` order, then missing keys in `KEYS` order.

From the pinned Kovka root, compare the aggregate SHA-256 with `a6c8bb0b0c8189264294378209abff305c05bf8aa5d4614b1d89a3a9c5f6ae3f`. Run Hammer alone or the full check, which includes it:

```sh
(printf '%s\n' Cargo.toml Cargo.lock scripts/check.sh; find crates experiments -type f \( -name '*.rs' -o -name Cargo.toml \)) | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256
cargo +stable run --locked --example hammer
sh ./scripts/check.sh
```

- **Host** — `aarch64-apple-darwin`, rustc `1.98.0 (88d9e12ae)`, Cargo `1.98.0 (797e8a9bc)`. Formatting, Clippy with warnings denied, 31 tests (7 IR, 6 model, 6 original, 12 Hammer) and the `trace` and `hammer` examples passed.
- **Cross-build** — release libraries including generated `no_std` code compiled for `riscv32imc-unknown-none-elf`. Host debug and RV32IMC release `OUT_DIR/relay.rs` both had SHA-256 `5576ef9ea87b07314fe0f8cf5e433d135119d7fb7cb6ed8deef5bb8b43ed660e`. This compares emitted source, not machine code. No board ran.

## Falsification: late expiry in Forge

In a disposable copy only, change `now.wrapping_sub(saved) < {pulse}` to `now.wrapping_sub(saved) <= {pulse}` in `experiments/relay-generated/forge.rs`. From that copy's root:

```sh
cargo +stable test --offline --locked --example hammer pipeline::tests::forge_and_reference_agree_with_ir_at_every_bounded_prefix -- --exact
```

The test failed as expected (exit 101) on `[(0, Start), (5000, Tick)]`. Both generated functions stayed ON with saved time 0; both IR programs were idle, OFF. The mutation is not part of the snapshot.

## Limit and next test

Only the abstract transition check was exhaustive. Replay does not prove the interpreter or lowering correct. [Next](../docs/roadmap.md), submit equivalent edits in opposite orders through independent Human (text) and Machine (typed record) inputs. Require identical canonical rules and outputs, then omit `Active.Start` and require the same missing-key error. Any mismatch or required Machine-to-text round trip refutes parity before comparative model trials.