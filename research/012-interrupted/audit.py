"""Audit a stopped first-wave prefix without pretending that a full plan ran."""
from collections import Counter
import json
from pathlib import Path
import re

from trial import ROUTES, decode, digest, request, schedule

def require(ok, message):
    if not ok:
        raise ValueError(message)

def main():
    rows = [json.loads(line) for line in Path("attempts.jsonl").open(encoding="utf-8")]
    keys = [(r["task"], r["seed"], r["route"]) for r in rows]
    require(len(rows) == 26 and keys == list(schedule())[:26], "different interruption point")
    for i, row in enumerate(rows, start=1):
        h = digest(request(row["task"], row["seed"], row["route"], []))
        require(row["attempt"] == 1 and h == row["request_sha256"], f"request mismatch {i}")
        code, line = decode(row)
        require(code in ("SYNTAX", "STRUCTURE") and line is None, f"unexpected decoded row {i}")
        require(row["cached_tokens"] == 0, "unexpected prompt reuse")
    print("| Route | Recorded | Placeholder | Syntax | Field count | At limit | Input tokens | Output tokens |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for route in (*ROUTES, "total"):
        group = [r for r in rows if r["route"] == route or route == "total"]
        codes = Counter(decode(r)[0] for r in group)
        vals = [route.title(), len(group),
                sum(bool(re.search(r"\b(?:TABLE|TRACE)\b",r["reply"])) for r in group),
                codes["SYNTAX"], codes["STRUCTURE"],
                sum(r["finish"]=="length" for r in group),
                sum(r["input_tokens"] for r in group),
                sum(r["output_tokens"] for r in group)]
        print("| " + " | ".join(map(str,vals)) + " |")
    print(f"\nSummed request latency was {sum(r['latency_ms'] for r in rows)/1000:.2f} s.")
if __name__=="__main__":
    main()
