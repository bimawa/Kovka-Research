# Pilot B — concrete format examples

See the [study report](../012-three-arm-pilot.md), [frozen protocol](protocol.md), [twelve input prompts](prompts.json), [raw attempts](attempts.jsonl), [results](results.md), [additional diagnostics](diagnostics.md) and [same-proposal replay](parity.md). [Pilot A](../012-interrupted/README.md) is a separate, interrupted run.

## Offline replay

The recorded answers can be checked without downloading a model, running inference or executing any model-generated code. The original host was `aarch64-apple-darwin` with Python 3.11.6, rustc 1.98.0 and Cargo 1.98.0. The scripts use the Python standard library. Use a local [Kovka](https://github.com/bimawa/Kovka) Git clone that contains [the scoring revision](https://github.com/bimawa/Kovka/commit/d68e4e608ff35bfb4c9f0971c6da609d8cf57f31) and a preinstalled Rust toolchain.

Run from this directory, with `KOVKA` pointing to the local Kovka clone. The snippet builds an isolated copy and writes scores to a temporary directory.

```sh
set -eu
shasum -a 256 -c frozen.sha256
shasum -a 256 -c artifacts.sha256
tmp=$(mktemp -d)
rev=d68e4e608ff35bfb4c9f0971c6da609d8cf57f31
git -C "$KOVKA" archive "$rev" > "$tmp/scorer.tar"
mkdir "$tmp/scorer"
tar -xf "$tmp/scorer.tar" -C "$tmp/scorer"
(
  cd "$tmp/scorer"
  cargo +stable build --locked --offline --release --example hammer --target-dir "$tmp/target"
)
HAMMER="$tmp/target/release/examples/hammer"
python3 -B trial.py prompts | diff - prompts.json
python3 -B trial.py score --judge "$HAMMER" > "$tmp/scores.jsonl"
python3 -B summarize.py "$tmp/scores.jsonl" > "$tmp/results.md"
python3 -B diagnose.py < "$tmp/scores.jsonl" > "$tmp/diagnostics.md"
python3 -B parity.py "$HAMMER" < "$tmp/scores.jsonl" > "$tmp/parity.md"
diff parity.md "$tmp/parity.md"
diff results.md "$tmp/results.md"
diff diagnostics.md "$tmp/diagnostics.md"
python3 -B validator.py "$HAMMER"
python3 -B synthetic.py "$HAMMER"
```

The scorer reconstructs each request from the input, preceding replies and fixed feedback. It checks request hashes, assignment membership, retries and stopping conditions. The summary checks completeness and counts every assigned case. The validator exercises 98,745 decisions, including all six-slot value combinations and distinguishing traces in both table orders. The synthetic controls test the accounting on known successes and malformed logs. Keep Python assertions enabled.

The frozen manifest covers the pre-run scripts, protocol and prompts. The artifact manifest records the completed log, reports and post hoc checks. Hashes help detect drift. They do not independently attest when an experiment was performed.

## Optional new collection

A fresh sample can differ across machines and builds. Use the model file, digest, engine revision and sampling settings in the [protocol](protocol.md). In another shell set `GGUF` to the local file. Start the same CPU-only server with the following options.

```sh
shasum -a 256 "$GGUF"
export LLAMA_CACHE="$(mktemp -d)"
llama-server -m "$GGUF" --host 127.0.0.1 --port 47505 \
  -c 4608 -np 1 -t 5 -ngl 0 --device none --no-op-offload \
  --no-webui --reasoning off --chat-template-kwargs '{"enable_thinking":false}' \
  --cache-ram 0 --alias kovka-local
```

With the scorer built above, run these commands in the replay shell. Each new run gets its own log.

```sh
new=$(mktemp -d)
python3 -B -u trial.py collect --judge "$HAMMER" --log "$new/attempts.jsonl"
python3 -B trial.py score --judge "$HAMMER" --log "$new/attempts.jsonl" > "$new/scores.jsonl"
python3 -B summarize.py "$new/scores.jsonl"
python3 -B diagnose.py < "$new/scores.jsonl"
```

Only `collect` invokes the local model. Stop the server when done. The published run used one initial proposal and up to two feedback retries per assignment. The three presentations vary in vocabulary and length. A difference here can motivate a new controlled test with more than four inputs.
