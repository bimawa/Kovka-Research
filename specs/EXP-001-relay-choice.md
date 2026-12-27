---
id: EXP-001
revision: 1
status: experimental
---

# EXP-001 — A choice on repeated START

**W** is a research contract for finding two implementations that satisfy the same rule but give different sampled commands. It differs from **D**, [CTR-001 draft revision 1](CTR-001-relay-timer.md), only on a START while the pulse is still active after checking expiry. W neither supersedes D nor approves either policy.

## Scope and assumptions

Boot in `Idle` with command OFF. Each observation supplies one unsigned 32-bit millisecond reading `now` and one event: `Tick`, `Start` or `Reset`. Underlying time is nondecreasing; readings wrap modulo 2³². Process equal-time events in input order.

For each pulse allowed to expire, observe it at or after expiry before 2³² ms have elapsed since its saved start. A whole missed cycle cannot be detected from raw readings alone. Such a trace is outside the assumptions, not a passing example.

## Allowed transitions

1. From `Active(t)`, compute unsigned age `(now - t) mod 2^32`. At age **at least 5,000 ms**, first go to `Idle`. Otherwise retain `Active(t)`. `Idle` remains idle.
2. Apply the event to that intermediate state. These are the only allowed successors:
   - `Tick`: retain the intermediate state.
   - `Reset`: go to `Idle`.
   - `Start` from `Idle`: go to `Active(now)`.
   - `Start` from `Active(t)`: choose **either** `Active(t)` **or** `Active(now)`. D requires `Active(t)`.
3. Sample once: ON exactly for an active successor, OFF otherwise. Carry that successor into the next observation. No intermediate command is visible, even at exact expiry.

The choice is allowed at each qualifying START. Always keeping the saved start (Ignore) and always replacing it (Restart) are two deterministic implementations of the choice, not a requirement to choose once at boot. W does not permit choosing the output independently of the state. It says nothing about switching between samples, GPIO, latency or physical relay behavior.

## Distinguishing examples

Each trace starts at boot. Times are milliseconds; hexadecimal values are raw readings.

- `Start 0, Start 1, Tick 5000`: D requires `ON ON OFF`. W also allows `ON ON ON`: a pulse restarted at 1 has aged only 4,999 ms. Appending another `Tick 5000` must repeat the preceding command under either choice.
- `Start 0xfffffff0, Start 0xfffffff1, Tick 0x1378, Tick 0x1379`: D requires `ON ON OFF OFF`. W also allows `ON ON ON OFF` across rollover.
- `Start 0, Start 5000, Tick 9999, Tick 10000`: both require `ON ON ON OFF`. The second START finds an expired pulse, so there is no choice.
- `Start 0, Reset 0`: both require `ON OFF`. Retaining the pulse on RESET violates both contracts.

A difference allowed by W is a question for the reviewer, not authorization to change D. A maintainer must record any policy decision in a separate contract revision and rerun the affected checks.
