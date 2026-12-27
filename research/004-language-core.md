# 004 — Can a reviewer distinguish a requirement, a choice and a missing rule?

**Status: Research proposal for discussion.** The notation is illustrative, not an adopted grammar or an implemented language.

**Hypothesis:** Two engineers given only a typed transition contract can independently derive the same allowed output sequences and identify an omitted policy without reading the implementation. Start with finite values and explicit alternatives. Examples alone leave other inputs open; an executable function alone can hide a policy decision in a branch.

## One observation at a time

Let **D** denote [CTR-001 revision 1](../specs/CTR-001-relay-timer.md), a draft held fixed for comparison. Separate its behavior from a proposed implementation profile:

```text
Stamp = stamp(u32)                 Span = ms(u32)
Event = Start | Tick | Reset       Command = OFF | ON
State = Idle | Active(Stamp)

boot (Idle, OFF)
requires sampled_clock
step (s: State, now: Stamp, e: Event) -> (next: State, out: Command)
  live = case s
    Idle      => Idle
    Active(t) => if elapsed32(now, t) >= ms(5000) then Idle else Active(t)
  next = case (live, e)
    (q, Reset)         => Idle
    (q, Tick)          => q
    (Idle, Start)      => Active(now)
    (Active(t), Start) => Active(t)
  ensures out = (if next is Active then ON else OFF)

profile: external effects {} ; heap allocations per step = 0
```

`sampled_clock` requires nondecreasing underlying millisecond times, presented modulo 2³². Process ties in input order. For a pulse allowed to expire, sample at or after expiry before 2³² ms have elapsed since its start. Raw readings alone cannot establish this assumption: a whole cycle can look like zero elapsed time. A known violation puts the trace outside the contract, not in the passing set.

`Stamp` and `Span` are distinct. `elapsed32 : Stamp × Stamp → Span` subtracts the second reading from the first modulo 2³². Compare spans as unsigned values. Reject mixed units, out-of-range literals and arithmetic without an overflow rule. At `Start 0xfffffff0, Start 0x1378` the difference is exactly 5000. Expiry produces `Idle` internally, then Start saves `0x1378`. Sample once after the event: ON, ON, with no intervening OFF.

## What may vary?

For each admissible step, a contract maps `State × Stamp × Event` to a nonempty set of `(State, Command)` pairs. Exactly one case must match at each stage. Carry the selected successor into the next step; observe only the command.

- **Required:** D gives a singleton. Restarting an unexpired pulse violates D.
- **Intentional variation:** A weaker research relation **W**, not a revision, changes only the last Start arm to `allow {Active(t), Active(now)}`. It permits keeping or replacing the saved start at each such event.
- **Silence:** Deleting that arm leaves an uncovered input. Report it for review; infer neither permission nor a default. Overlapping cases are errors, not priority rules.

[Experiment 003](003-relay-policies.md) reports the first difference within its bounds: `Start 0, Start 1, Tick 5000` ends OFF for ignore and ON for restart. This host-only Rust Hammer compares the reference with independent unwrapped-deadline candidates. It does not evaluate this notation, prove refinement or exercise a board.

## Ownership, representation and cost

Give the caller sole ownership of the current state. A step consumes that value and returns its replacement. With no pointers, loops or recursion, this example needs at most one wrapping subtraction and one span comparison per step, no heap, garbage collector or mandatory runtime. That bounds abstract work, not cycles or stack bytes.

- [Rust borrowing](https://doc.rust-lang.org/reference/expressions/operator-expr.html#r-expr.operator.borrow.lifetime) restricts access during a mutable loan; [Rust representation](https://doc.rust-lang.org/reference/type-layout.html#r-layout.repr.rust.struct) need not preserve field order. Keep exclusive updates separate from layout guarantees.
- [Zig 0.15.2](https://ziglang.org/documentation/0.15.2/#Table-of-Operators) marks wrapping subtraction with `-%` but assigns [pointer lifetime](https://ziglang.org/documentation/0.15.2/#Lifetime-and-Ownership) to the programmer. Borrow the explicit operation; defer pointers.
- In [C draft N1570, §§6.2.5¶9, 6.3.1.1, 6.3.1.8, 6.5.6¶4](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf), unsigned results wrap, but narrow unsigned operands can promote to `int` before subtraction. Do not infer calculation width from storage.
- [Ada 2022 §3.5.4¶19](https://www.adaic.org/resources/add_content/standards/22aarm/html/AA-3-5-4.html) attaches modular arithmetic to types. [SPARK §§6.1.3–4](https://docs.adacore.com/spark2014-docs/html/lrm/subprograms.html#contract-cases) separates contract cases from global access. Similarly, require explicit effects even when empty.

The fragment exposes no byte layout or device access. Later, require tag encoding, offsets, size, alignment and byte order at binary boundaries, and separate permissions for device operations.

**Next test:** Give two readers the three rule variants without answers. Append another `Tick 5000` to the witness. Both should derive only OFF/OFF for D, either OFF/OFF or ON/ON for W, and reject the missing arm. Any disagreement or mixed pair challenges the proposal’s clarity.