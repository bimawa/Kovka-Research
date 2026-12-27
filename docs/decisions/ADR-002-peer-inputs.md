# ADR-002 — Give Human and Machine the same input boundary

**Status** — accepted for the relay experiment only. This does not approve a relay policy.

## Context

The [vision](../vision.md) calls for editable source and predictable agent input. Making a machine print source and parse it back would tie both to a grammar. Letting it build unchecked programs would create a second set of rules.

## Decision

Human (editable text) and Machine (typed records) are peer producers. Both submit a pulse and a sequence of rules to `Program::from_rules`. Neither the producer's syntax tree nor a serialization, host language or backend defines the intermediate representation (IR).

- `Stamp` is an unsigned 32-bit millisecond clock reading. `Span` is an unsigned 32-bit duration in milliseconds. The pulse is a `Span`.
- A `Rule` has `mode: Mode` (`Idle`, `Active`), `event: Event` (`Tick`, `Start`, `Reset`) and `action: Action` (`Clear`, `Keep`, `SaveNow`).
- `State` starts `Idle` or becomes `Active(Stamp)` with a saved start. Expire first when the unsigned modular age reaches the pulse, then select the resulting mode's event rule. Clear to idle, keep that state or save the current stamp as active. Sample ON only if active afterward.

The constructor requires a nonzero pulse and exactly one rule per `(Mode, Event)`. It returns an opaque `Program` or the same `IrError` for either producer. Report `ZeroPulse` first, then the first `Duplicate(mode, event)` in `KEYS` order, then the first `Missing(mode, event)` in `KEYS` order. Even identical duplicate rows fail. Producers associate the pulse or key with source locations or record IDs outside the IR; provenance changes neither the error identity nor program equality.

In the [P1 experiment](../../research/010-peer-inputs.md), locate the second occurrence of the chosen duplicate key in the original input, not in canonical order. Human returns a half-open UTF-8 byte range. Machine returns `{ id, index }`, with the zero-based index in the submitted array. Two rows may share an ID; neither uniqueness nor sorting is a precondition. Recompute locations after editing. A missing key points to the end of the text or to the record collection, not an invented row.

For example, with a 5,000 ms pulse, Human can supply these rows in canonical order:

- `Idle.Tick → Clear`, `Idle.Start → SaveNow`, `Idle.Reset → Clear`
- `Active.Tick → Keep`, `Active.Start → Keep`, `Active.Reset → Clear`

Machine can supply the same six rows in reverse order, from `Active.Reset` to `Idle.Tick`. Both yield the program above. Canonicalization orders keys; it does not rewrite actions.

## Consequences

Trust the shared validator for structure, not either producer for intent. [Contract checking](ADR-003-finite-relay.md) is separate. The relay parser belongs to the host experiment, not the core or firmware. Revisit transport and schema versioning when independent tools must exchange or persist programs.
