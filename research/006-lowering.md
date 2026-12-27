# 006 — Lowering the sampled relay

**Question** — Can a direct LLVM translation preserve every sampled command on the relay corpus, fit the Rust baseline’s resource limits and reject unsupported hardware operations without an intermediate MLIR dialect?

**Status** — The [finite relay experiment](../docs/decisions/ADR-003-finite-relay.md) uses Forge to emit Rust. Direct LLVM lowering, a backend comparison and the hardware probe below are proposals. [Experiment 001](001-relay-timer.md) records a Rust RV32IMC library build, not a proof or a board run.

## What must survive lowering?

Freeze [CTR-001 draft revision 1](../specs/CTR-001-relay-timer.md) as **D**, including event order and the requirement to observe expiry before a full clock cycle elapses. The separate research contract [EXP-001 revision 1](../specs/EXP-001-relay-choice.md) (**W**) differs only on an unexpired active Start: keep or replace the saved start. D only keeps it. For `Start 0, Start 1, Tick 5000`, restart ends ON instead of OFF and fails D. W does not revise D.

At build time Forge lowers each W-admitted [typed program](../docs/decisions/ADR-002-peer-inputs.md) to a standalone `no_std` Rust step. The caller owns the optional saved timestamp; absence means idle at boot. The [15,006 abstract transitions](005-verification.md) check the input table, not the emitted Rust. A separate host comparison checks each compiled step’s command and saved timestamp against its IR execution at every prefix in [Hammer’s bounded corpus](003-relay-policies.md). Neither check establishes general compiler correctness.

For a **future** direct backend, try this single-assignment lowering of **D**. Encode idle as `(false, 0)` at boot and after every transition so subtraction never reads an uninitialized timestamp. `Event` is `Tick | Start | Reset`.

```text
step(active: bit, saved: u32, now: u32, e: Event) -> ((bit, u32), bit)
  age: u32     = sub.wrap.u32(now, saved)
  expired: bit = active & uge.u32(age, 5000)
  live: bit    = active & !expired
  on: bit      = (e != Reset) & (live | (e == Start))
  start: u32   = select(on, select(live, saved, now), 0)
  return ((on, start), on)
```

Only the last bit is sampled, once. At `Start 0xfffffff0, Start 0x1378`, age on the second event is 5,000: `live` is false, `on` true, and `start` becomes `0x1378`. No OFF sample escapes. A subsequent `Tick 0x1379` must still return ON.

## Which routes deserve a trial?

- **LLVM first:** lower age to [`sub i32`](https://llvm.org/docs/LangRef.html#sub-instruction) without `nuw` or `nsw` (overflow could otherwise produce poison), then [`icmp uge`](https://llvm.org/docs/LangRef.html#icmp-instruction). LLVM lists [RV32I and the M and C extensions](https://llvm.org/docs/RISCVUsage.html#base-isas); that does not establish a working Forge toolchain.
- **MLIR → LLVM:** try [full conversion](https://mlir.llvm.org/docs/DialectConversion/#modes-of-conversion) with unsupported operations illegal before [LLVM translation](https://mlir.llvm.org/docs/TargetLLVMIR/). Test whether this catches omissions the direct emitter misses. Legality alone cannot detect a wrong comparison.
- **Cranelift:** [0.139.1 target lookup](https://docs.rs/cranelift-codegen/0.139.1/src/cranelift_codegen/isa/mod.rs.html#109-125) lists RISC-V 64, not 32. Compare host traces separately; do not rank host code against RV32 binaries.
- **CompCert:** [manual §§1.2–1.4.1](https://compcert.org/man/manual001.html) covers preservation from CompCert C syntax trees to abstract assembly, not Forge-to-C or linking. Its listed RV32 convention is ILP32D, not the proposed ILP32.
- **Bedrock2:** [compiler correctness](https://github.com/mit-plv/bedrock2/blob/master/README.md#compiler-overview) relates memory and I/O traces under initial-machine assumptions. A trial would need to relate returned samples to that model and establish entry conditions, not assume ESP32-C3 compatibility.

## A separate hardware probe

Require `swap32.acq_rel(p: AtomicRam<u32>, x: u32) -> u32` to exchange one aligned word atomically and return its old value with acquire/release ordering in RAM. Require [Zaamo](https://docs.riscv.org/reference/isa/unpriv/a-st-ext.html) and a [region permitting word swaps](https://docs.riscv.org/reference/isa/priv/machine.html#pma). Reject RV32IMC rather than insert a lock. On a suitable RV32IMAC profile inspect for `amoswap.w.aqrl`.

This does not order device I/O. A separate device write must preserve width and count; [volatile](https://llvm.org/docs/LangRef.html#volatile-memory-accesses) alone supplies neither synchronization nor ordering against ordinary stores. To order prior RAM writes before a device output, constrain compiler motion and inspect for [FENCE W,O](https://docs.riscv.org/reference/isa/unpriv/rv32.html#fence) where the platform classifies that register as output. A SIMD preference may fall back to scalar lanes; a required instruction may not. [Cache cleaning](https://docs.riscv.org/reference/isa/unpriv/cmo.html#Zicbom) is not buffer zeroing or secure erasure.

## Next experiment

Replay the Hammer corpus and draft examples against the Rust reference, generated ignore step and both proposed LLVM routes in one RV32 simulator. Pin optimization settings and an [ILP32 wrapper](https://riscv-non-isa.github.io/riscv-elf-psabi-doc/#integer-cc): opaque state pointer, time and event in `a0–a2`, result in `a0`. Save linked disassembly, register-preservation checks, stack alignment and linker maps. Require no allocation and no increase over Rust in linked step bytes or maximum stack; report unresolved bounds as unknown.

Build offline in two clean paths. Key incremental artifacts by canonical IR, dependencies, contract, assumptions, target features, ABI, tools, flags and linker script. Change one function; compare incremental bytes with a clean rebuild and record both build times. Prefer direct lowering only if it passes the same checks. Mutate `uge` to `ugt`: missing the final OFF error at `0x1379` invalidates the harness. Agreement cannot establish physical timing.