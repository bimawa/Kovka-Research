## Relay pilot

The columns identify input formats. Every assigned case contributes to both pass counts.
Incorrect READY counts rejected declarations, including malformed submissions.

| Measure | Rust | Human | Machine |
| --- | ---: | ---: | ---: |
| Assigned | 12 | 12 | 12 |
| Passed on first attempt | 0 | 0 | 3 |
| Passed on final attempt | 0 | 0 | 4 |
| Incorrect READY (first / final / all) | 8 / 11 / 29 | 11 / 11 / 32 | 5 / 7 / 18 |
| Attempts | 36 | 36 | 29 |
| Repairs | 24 | 24 | 17 |
| Input tokens | 16,669 | 15,014 | 11,967 |
| Cached input tokens (included above) | 0 | 0 | 0 |
| Output tokens | 478 | 408 | 488 |
| Tool calls | 0 | 0 | 0 |
| Summed latency (s) | 216.44 | 192.39 | 156.52 |
| Median latency per assignment (s) | 17.48 | 15.58 | 15.77 |

| Passes and ASK counts (first / final over 3) | Rust | Human | Machine |
| --- | ---: | ---: | ---: |
| start | 0 / 0 | 0 / 0 | 0 / 0 |
| reset | 0 / 0 | 0 / 0 | 1 / 1 |
| clean | 0 / 0 | 0 / 0 | 2 / 3 |
| weak | 0 / 0 | 0 / 0 | 0 / 0 |
| weak ASK declarations | 0 / 1 | 1 / 1 | 0 / 1 |

| Rejections (first / final / all) | Rust | Human | Machine |
| --- | ---: | ---: | ---: |
| BEHAVIOR | 4 / 7 / 19 | 7 / 6 / 21 | 3 / 5 / 14 |
| GUESS | 2 / 2 / 5 | 2 / 2 / 5 | 2 / 2 / 5 |
| SCOPE | 5 / 3 / 11 | 3 / 3 / 9 | 1 / 0 / 1 |
| STRUCTURE | 0 / 0 / 0 | 0 / 1 / 1 | 0 / 0 / 0 |
| SYNTAX | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 1 / 2 |
| UNKNOWN | 1 / 0 / 1 | 0 / 0 / 0 | 3 / 0 / 3 |

Each comparison matches the same task and seed. First and final counts overlap.

| A / B | Stage | A only | B only | Both | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rust / Human | First | 0 | 0 | 0 | 12 |
| Rust / Human | Final | 0 | 0 | 0 | 12 |
| Rust / Machine | First | 0 | 3 | 0 | 9 |
| Rust / Machine | Final | 0 | 4 | 0 | 8 |
| Human / Machine | First | 0 | 3 | 0 | 9 |
| Human / Machine | Final | 0 | 4 | 0 | 8 |

Token and latency totals include retries. Missing token counts are excluded and flagged.
Token counts depend on the model tokenizer and the chosen encodings.
Latency depends on hardware, caching and load. Summed request time can differ from elapsed time.
