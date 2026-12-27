# Pilot A — interrupted placeholder run

On 2026-12-27 we stopped the [original plan](protocol.md) during its first wave. All of the first 13 replies contained a literal `TABLE` or `TRACE`. The collection had reached 26 complete responses by the time we stopped it. We preserved every completed request result in [attempts.jsonl](attempts.jsonl). The in-flight request was interrupted and has no result or usage record. No repairs were attempted.

Of 240 planned first calls, we recorded 9 Rust, 9 Human and 8 Machine responses. In that prefix, 23 contained a placeholder and 8 reached the 512-token output limit. These counts overlap. The decoder rejected 14 responses for syntax, including truncation, and 12 for field count. **Zero proposals reached behavioral evaluation.** The [counts](counts.md) include 8,987 input tokens, 4,699 output tokens and 290.38 seconds of summed request time for completed calls only.

## Check the recorded prefix

Run these commands from this directory with Python 3.11.6. They need no model or compiler.

```sh
set -eu
shasum -a 256 -c frozen.sha256
shasum -a 256 -c artifacts.sha256
python3 -B trial.py prompts | diff - prompts.json
python3 -B audit.py | diff - counts.md
```

The original command was `python3 -u trial.py collect --waves 1` in an empty run directory containing the script and frozen inputs, using the [same local server](../012-examples/README.md#optional-new-collection). The audit checks the exact schedule prefix, request hashes, cache counts and decoder rejections. The frozen manifest covers inputs. The second manifest records files added after stopping.

The early stop depended on the responses. The prefix is unbalanced and cannot rank the interfaces or estimate a full run. [Pilot B](../012-examples/README.md) uses concrete examples, different seeds, a shorter output cap and a smaller schedule. Its results stay separate.
