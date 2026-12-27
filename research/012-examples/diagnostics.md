## Additional diagnostics

Counts show first / final / all attempts. These overlapping checks were added after collection began. They do not change scoring or feedback.

| Measure | Rust | Human | Machine |
| --- | ---: | ---: | ---: |
| Decoded answer | 11 / 12 / 35 | 12 / 11 / 35 | 9 / 11 / 24 |
| Exact example line | 11 / 11 / 33 | 12 / 9 / 30 | 1 / 0 / 1 |
| Exact example on retry | 0 / 11 / 22 | 0 / 9 / 18 | 0 / 0 / 0 |
| ASK on weak task | 0 / 1 / 3 | 1 / 1 / 4 | 0 / 1 / 3 |
| READY on weak task | 2 / 2 / 5 | 2 / 2 / 5 | 2 / 2 / 5 |
| Incorrect READY identical to input | 0 / 0 / 0 | 0 / 0 / 0 | 5 / 7 / 17 |
| Correct unchanged clean control | 0 / 0 / 0 | 0 / 0 / 0 | 2 / 3 / 3 |
| Correct repair on start or reset | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 1 / 1 |
| Correct clarification | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

An exact example match ignores surrounding whitespace. An unchanged READY compares the six decoded actions to the assigned input. Neither measure establishes why the model produced that answer. Re-decoding reproduced all wire values. A separate check of the decoded tables and event sequences agreed with Hammer on acceptance for every proposal. It uses the same text decoder.
