---
id: CTR-001
revision: 1
status: draft
---

# CTR-001 — Sampled relay timer

**Question for review** — should START during an active pulse be ignored or extend the pulse? Revision 1 models the ignore policy so that the two behaviors can be compared. It is a draft experiment. This front matter is a proposed convention for Kovka.

## Observable interface

Each observation supplies a 32-bit unsigned millisecond timestamp and one event. The output is the logical relay command after processing that observation. There are two states, idle and active with a saved start time. Boot begins idle with the output OFF.

The clock advances monotonically modulo 2³². Events are discrete and processed in the given order, including events with equal timestamps. If a pulse is allowed to expire, it must be observed at or after expiry before a full 2³² ms has elapsed since its start. Otherwise the timestamp cannot distinguish a new counter cycle from an earlier one.

## Transition rule

At each observation, expire the current pulse first if the unsigned difference `(now - started_at) mod 2^32` is at least 5,000 ms. Then apply the event to the resulting state.

| Event | Idle | Active |
| --- | --- | --- |
| Tick | Stay idle | Keep the original start |
| Start | Save the current time and become active | Keep the original start |
| Reset | Stay idle | Discard the timer and become idle |

Output ON exactly when the resulting state is active. A START at expiry begins a new pulse with no intermediate OFF sample. A START one millisecond before expiry has no effect.

## Distinguishing examples

Each row begins at boot. Times are milliseconds. Hex values are raw counter readings.

| Inputs in order | Expected outputs | Reason |
| --- | --- | --- |
| Tick 0, Start 10, Reset 11, Tick 12 | OFF, ON, OFF, OFF | Reset clears the pulse |
| Start 0, Start 4000, Tick 5000 | ON, ON, OFF | A restart policy would return ON at 5000 |
| Start 0, Start 5000, Tick 9999, Tick 10000 | ON, ON, ON, OFF | Expiry precedes the new event |
| Start 0xfffffff0, Tick 0xfffffff1, Tick 0x1377, Tick 0x1378 | ON, ON, ON, OFF | Clock rolls over during the pulse |

## Exclusions

The model only describes sampled commands. Physical switching latency, GPIO polarity, power loss, switch bounce and interrupt scheduling require a board-specific contract. No exact wall-clock switching time is implied between observations.

[Reference implementation](https://github.com/bimawa/Kovka/blob/3ce03ffdb71c9a914cf99add8b926729cfd2f418/experiments/relay-timer/src/lib.rs) · [Experiment log](../research/001-relay-timer.md)
