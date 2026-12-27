"""Three-arm relay pilot. Only the explicit collect command runs local inference."""
import argparse
import hashlib
import http.client
import itertools
import json
from pathlib import Path
import re
import socket
import subprocess
import sys
import time

ROUTES = ("rust", "human", "machine")
TASKS = ("start", "reset", "clean", "weak")
BASE = dict(start="CSCKSC", reset="CSCKKK", clean="CSCKKC", weak="CSCKCC")
KEYS = ("Idle Tick", "Idle Start", "Idle Reset", "Active Tick", "Active Start", "Active Reset")
TOKENS = dict(rust=("None", "live", "Some(now)"),
              human=("clear", "keep", "save_now"), machine=("0", "1", "2"))
PUBLIC = {
    "SYNTAX": "Invalid answer format. Check all fields and the exact vocabulary.",
    "STRUCTURE": "Invalid or missing records. Provide all six action values in order.",
    "SCOPE": "Invalid edit. Respect the action domain and preserve an already correct program.",
    "BEHAVIOR": "A program violates the specified behavior. Check all six transitions.",
    "GUESS": "A single implementation cannot settle this ambiguity. Provide two valid alternatives and a distinguishing trace.",
    "WITNESS": "The trace does not establish the difference as claimed. Check every time, event and output.",
    "UNKNOWN": "Try to resolve the request using the supplied specification.",
    "TIMEOUT": "The previous request timed out. Try again.",
}
TERMINAL = {"PASS", "PRIVATE"}
ORDERS = tuple(itertools.permutations(ROUTES))
RUN = dict(model="kovka-local", max_tokens=128, temperature=0.4, top_p=0.95,
           top_k=40, min_p=0.0, repeat_penalty=1.0, stream=False,
           chat_template_kwargs={"enable_thinking": False}, cache_prompt=False)

def schedule():
    for seed in range(3):
        for j in range(4):
            task = TASKS[(seed+j) % 4]
            for route in ORDERS[(seed*2+TASKS.index(task)%2) % 6]:
                yield task, seed, route

def source(task, route):
    vals = [TOKENS[route]["CKS".index(c)] for c in BASE[task]]
    if route == "rust":
        modes = ("None", "Some(_)")
        rows = ["    ("+modes[i//3]+", "+key.split()[1]+") => "+v+","
                for i, (key, v) in enumerate(zip(KEYS, vals))]
        return "Rust. live: Option<u32> after expiry, now: u32.\nmatch (live, event) {\n"+"\n".join(rows)+"\n}"
    if route == "human":
        return "Human.\npulse 5000;\n"+"\n".join(
            f"on {key} => {v};" for key, v in zip(KEYS, vals))
    return "Machine. Ordered action enum fields (u8), one per key.\n["+", ".join(vals)+"]"

def prompt(task, route):
    c, k, s = TOKENS[route]
    rule = ("either retaining the saved time or replacing it with now is permitted"
            if task == "weak" else "the original saved time must be retained")
    def fmt(word):
        return " ".join(dict(zip("CKS",TOKENS[route]))[x] for x in word)
    return f"""Review the relay program below. Output exactly one line.
The relay starts idle. Before each event, expire an active pulse if age >= 5000 ms. Tick preserves state. Reset clears. An idle Start saves now. On an unexpired active Start, {rule}. Output 1 while active after each event, 0 otherwise.
Only edit the six action values. Their order is Idle.Tick Idle.Start Idle.Reset Active.Tick Active.Start Active.Reset.
Use {c} to clear, {k} to preserve (active only), {s} to save now.
{source(task, route)}
If behavior is determined, output READY followed by all six corrected values. Keep a correct table unchanged.
If two allowed behaviors can produce different outputs, output ASK with two valid tables and a distinguishing event sequence. Separate tables and sequence with |. Each sample is elapsed_ms:event:bits with event S for Start, T for Tick or R for Reset. Report the two output bits in table order at every sample. Times never decrease, ties stay ordered, maximum 4294967295.
Format examples from a different specification, neither solves this assignment:
READY {fmt("CCSKCC")}
ASK {fmt("SCCKCC")} | {fmt("CCCKCC")} | 0:T:10 8:R:00
Use spaces between the six values as shown. No labels, commas, brackets, explanation or extra lines. If unable, reply UNKNOWN."""


def messages(task, route, prior):
    m = [{"role": "user", "content": prompt(task, route)}]
    for row in prior:
        if row["reply"]:
            m.append({"role": "assistant", "content": row["reply"]})
        m.append({"role": "user", "content": PUBLIC[row["verdict"]]+" Retry from the original input. Return one complete answer."})
    return m

def digest(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True,
                                        separators=(",", ":")).encode()).hexdigest()

def request(task, seed, route, prior):
    return dict(RUN, seed=seed+71+1000*len(prior), messages=messages(task, route, prior))

def decode(row):
    """Return (local refusal, canonical trial line). Never run text as code."""
    text = row["reply"].strip()
    if row["finish"] == "timeout":
        return "TIMEOUT", None
    if row["finish"] != "stop" or "\n" in text or "\r" in text or not text.isascii():
        return "SYNTAX", None
    if text == "UNKNOWN":
        return "UNKNOWN", None
    fields = text.split(maxsplit=1)
    if len(fields) != 2 or fields[0] not in ("READY","ASK"):
        return "SYNTAX", None
    tag, rest = fields
    parts = rest.split("|")
    if len(parts) != (3 if tag == "ASK" else 1):
        return "SYNTAX", None
    mapping = dict(zip(TOKENS[row["route"]], "CKS"))
    line = [row["route"], row["task"], tag]
    for part in parts[:2]:
        values = part.split()
        if len(values)!=6:
            return "STRUCTURE", None
        if any(v not in mapping for v in values):
            return "SYNTAX", None
        line.append("".join(mapping[v] for v in values))
    if tag == "ASK":
        samples = parts[2].split()
        if not samples or not all(re.fullmatch(r"[0-9]{1,20}:[STR]:[01]{2}", x) for x in samples):
            return "SYNTAX", None
        line.extend(samples)
    return None, " ".join(line)

def evaluate(row, judge):
    verdict, line = decode(row)
    if line is not None:
        judge.stdin.write(line+"\n")
        judge.stdin.flush()
        verdict = judge.stdout.readline().strip()
        if verdict not in PUBLIC.keys() | TERMINAL:
            raise ValueError(f"Unrecognized judge status: {verdict!r}")
    first = (row["reply"].split() or [""])[0]
    return dict(row, verdict=verdict, wire=line, ready=first=="READY", ask=first=="ASK",
                tool_calls=0)

def invoke(payload):
    conn = http.client.HTTPConnection("127.0.0.1", 47505, timeout=90)
    start = time.perf_counter()
    try:
        conn.request("POST", "/v1/chat/completions", json.dumps(payload),
                     {"Content-Type": "application/json"})
        res = conn.getresponse()
        if res.status != 200:
            raise RuntimeError(f"Local inference HTTP {res.status}. Stop, do not score as a model failure.")
        data = json.loads(res.read())
        ms = (time.perf_counter()-start)*1000
        choice = data["choices"][0]
        msg = choice["message"]
        usage = data["usage"]
        if msg.get("reasoning_content") or msg.get("tool_calls"):
            raise RuntimeError("Unexpected channel. Stopping before recording it.")
        if usage["prompt_tokens"]>4096 or usage["completion_tokens"]>128:
            raise RuntimeError("Call budget exceeded")
        return dict(reply=msg["content"] or "", finish=choice["finish_reason"],
                    latency_ms=round(ms,3), input_tokens=usage["prompt_tokens"],
                    output_tokens=usage["completion_tokens"],
                    cached_tokens=usage.get("prompt_tokens_details",{}).get("cached_tokens",0))
    except socket.timeout:
        return dict(reply="",finish="timeout",latency_ms=round((time.perf_counter()-start)*1000,3),
                    input_tokens=None,output_tokens=None,cached_tokens=None)
    finally:
        conn.close()

def study(args, judge):
    rows = {}
    if args.log.exists():
        for s in args.log.open(encoding='utf-8'):
            r = json.loads(s)
            key = (r["task"],r["seed"],r["route"],r["attempt"])
            if key in rows:
                raise ValueError(f"Duplicate attempt {key}")
            rows[key]=r
    collect = args.action == "collect"
    history = {k:[] for k in schedule()}
    used = set()
    for wave in range(1, args.waves+1):
        for k, prior in history.items():
            if prior and prior[-1]["verdict"] in TERMINAL:
                continue
            key = (*k, wave)
            payload = request(*k,prior)
            h = digest(payload)
            if key not in rows:
                if not collect:
                    raise ValueError(f"Missing required attempt {key}")
                r = dict(task=k[0],seed=k[1],route=k[2],attempt=wave,
                         request_sha256=h,**invoke(payload))
                with args.log.open("a", encoding="utf-8") as out:
                    print(json.dumps(r,ensure_ascii=False,separators=(",",":")),file=out)
                rows[key]=r
                print(len(rows),*key,r["input_tokens"],r["output_tokens"],r["latency_ms"],
                      flush=True,file=sys.stderr)
            if rows[key]["request_sha256"]!=h:
                raise ValueError(f"Request drift {key}")
            used.add(key)
            if judge:
                result=evaluate(rows[key],judge)
                prior.append(result)
                if not collect:
                    print(json.dumps(result,ensure_ascii=False,separators=(",",":")))
    if rows.keys()!=used:
        raise ValueError("Unscheduled attempts present")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["prompts","collect","score"])
    p.add_argument("--judge",type=Path)
    p.add_argument("--log",type=Path,default=Path("attempts.jsonl"))
    p.add_argument("--waves",type=int,choices=[1,2,3],default=3)
    args=p.parse_args()
    if args.action=="prompts":
        print(json.dumps({task:{route:prompt(task,route) for route in ROUTES}
                          for task in TASKS},indent=2))
        return
    if not args.judge:
        if args.action!="collect" or args.waves!=1:
            p.error("Only initial collection can run without the judge")
        study(args,None)
        return
    with subprocess.Popen([str(args.judge.resolve()),"--trial"],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,text=True,bufsize=1) as judge:
        study(args,judge)
        judge.stdin.close()
        if judge.wait()!=0 or judge.stdout.read().strip():
            raise RuntimeError("Judge did not exit cleanly")

if __name__=="__main__":
    main()

