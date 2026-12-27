# 001 — A five-second pulse across clock rollover

**Question** — can comparing a current 32-bit timestamp with an absolute deadline terminate a pulse early?

## Setup

- [CTR-001, draft revision 1](../specs/CTR-001-relay-timer.md)
- [Kovka at 3ce03ff](https://github.com/bimawa/Kovka/tree/3ce03ffdb71c9a914cf99add8b926729cfd2f418)
- Host `aarch64-apple-darwin`, stable Cargo 1.98.0
- Library target `riscv32imc-unknown-none-elf`

## Reproduce

Use a fresh checkout. The first command downloads the implementation. The final check needs stable Rust, rustfmt, Clippy and the bare-metal target.

```sh
git clone https://github.com/bimawa/Kovka.git
cd Kovka
git checkout --detach 3ce03ffdb71c9a914cf99add8b926729cfd2f418
rustup toolchain install stable --profile minimal --component rustfmt,clippy --target riscv32imc-unknown-none-elf
sh scripts/check.sh
```

## Result

The input is a START at `0xfffffff0` followed by a tick one millisecond later. Adding 5,000 to the start time in a wrapping register gives `0x00001378`. The naive condition `now < deadline` is false at `0xfffffff1`. The elapsed-time calculation gives 1 ms and keeps the output ON.

Six integration tests passed. The elapsed-time test checked 25,015 start and delay pairs against a wider clock. The example produced ON at elapsed 4,999 ms and OFF at 5,000 ms even with a second START at 4,000 ms. Formatting and Clippy passed. The RV32IMC release library compiled.

## Limits

The pairs cover five selected start times with 5,003 elapsed values each. They sample a subset of possible inputs. The board was not exercised. This experiment makes no claim about interrupt latency or physical relay timing.

Next, use an independent policy comparison to find a distinguishing trace automatically. See the [project brief](../docs/handoff.md).
