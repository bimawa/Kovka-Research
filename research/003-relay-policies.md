# 003 — When does a second Start change the relay output?

**Question** — can three or fewer observations distinguish ignoring a repeated Start from restarting the five-second pulse, even across clock rollover?

**Status** — observed in a host-only Rust experiment. The policy remains a draft for human review.

## First disagreement

Yes. At both clock origins, Hammer found the same first shortest witness within the search bounds, trace **#463**. Times are elapsed milliseconds; the last column shows the raw clock for the rollover run.

```text
Event  Elapsed  Ignore  Restart  Clock from 0xfffffff0
Start        0  ON      ON       0xfffffff0
Start        1  ON      ON       0xfffffff1
Tick      5000  OFF     ON       0x00001378
```

The second Start changes no visible output at 1 ms. It moves only Restart's expiry to 5,001 ms. At the original expiry, Ignore has switched the command OFF while Restart still reports ON.

[CTR-001 draft revision 1](https://github.com/bimawa/Kovka-Research/blob/7717d77eee8354abea588fdb4193586a5fa0f10c/specs/CTR-001-relay-timer.md) (**D**) requires keeping the original start during an unexpired pulse. Restart violates D. The later [EXP-001 experimental revision 1](../specs/EXP-001-relay-choice.md) (**W**) allows either keeping the saved start or replacing it with the current sample at that transition alone. W neither revises D nor approves Restart.

## How Hammer searched

Each trace begins idle. The [Rust reference](https://github.com/bimawa/Kovka/blob/3ce03ffdb71c9a914cf99add8b926729cfd2f418/experiments/relay-timer/src/lib.rs) uses a wrapping 32-bit clock and elapsed subtraction. The independent candidate logic uses an unwrapped 64-bit deadline, with Ignore as a control and Restart as the alternative. Both sides check expiry first, process the event, then compare logical outputs. They share the event type and pulse duration.

Hammer searched independently from `0` and `0xfffffff0`, in order of length 1, 2, 3. The first event occurs at elapsed 0. Subsequent steps use lexicographic `(gap, event)` order with gaps `[0, 1, 4000, 4999, 5000, 5001]` ms since the previous observation. Every step tries `Tick`, `Start`, `Reset` in that order. Equal-time events retain input order.

Restart stopped at the first mismatch. The Ignore control found none in all `3 + 3 × 18 + 3 × 18² = 1,029` traces per origin.

Two separate four-event replays at origin 0 were **not** part of the search:

- `Start 0, Start 4000, Tick 5000, Tick 9000`: Ignore returned `ON ON OFF OFF`; Restart returned `ON ON ON OFF`.
- `Start 0, Start 5000, Tick 9999, Tick 10000`: both returned `ON ON ON OFF`. Expiry precedes Start, so a fresh pulse begins without an intermediate OFF sample.

## Reproduce

The first run used [Kovka base 3ce03ff](https://github.com/bimawa/Kovka/tree/3ce03ffdb71c9a914cf99add8b926729cfd2f418) plus an intermediate local Hammer implementation. The base alone lacks Hammer. [Experiment 009](009-semantic-pipeline.md) pins the corrected P0 source for the **31-test rerun**, which retained this deadline comparison. From that Kovka root, run Hammer alone or the workspace check, which includes Hammer:

```sh
cargo +stable run --locked --example hammer
sh ./scripts/check.sh
```

- **First run, host** — `aarch64-apple-darwin`, rustc `1.98.0 (88d9e12ae)`, Cargo `1.98.0 (797e8a9bc)`. The check passed rustfmt, Clippy with warnings denied, **12 tests** (six original, six Hammer) and both host examples (`trace`, `hammer`).
- **Cross-build** — the `no_std` release library compiled for `riscv32imc-unknown-none-elf`. No board ran the experiment.

## Limits and next test

Bounded agreement is not a proof. The run measured neither performance nor physical switching. D requires observing expiry before a full counter cycle elapses. [Experiment 009](009-semantic-pipeline.md) tested a gap one millisecond short of that limit at origin `1`. Replaying `Start 0, Tick 4294967295` at the two original origins would test the deadline comparison on that gap. Any output other than `ON OFF` would refute agreement with D.
