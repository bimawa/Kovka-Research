"""Summarize scored JSONL attempts for a complete three-route relay pilot."""

import argparse
import json
import math
from collections import Counter, defaultdict
from itertools import combinations, product
from statistics import median

ROUTES = ("rust", "human", "machine")
TASKS = ("start", "reset", "clean", "weak")
TERMINAL = {"PASS", "PRIVATE"}
KNOWN = TERMINAL | {"SYNTAX", "STRUCTURE", "SCOPE", "BEHAVIOR", "GUESS", "WITNESS", "UNKNOWN", "TIMEOUT"}


def check_row(row, seeds):
    if not isinstance(row, dict):
        raise ValueError("expected a JSON object")
    if row["route"] not in ROUTES or row["task"] not in TASKS:
        raise ValueError("unexpected route or task")
    for key, low, high in (("seed", 0, seeds - 1), ("attempt", 1, 3)):
        if type(row[key]) is not int or not low <= row[key] <= high:
            raise ValueError(f"expected {key} in {low}..{high}")
    if not isinstance(row["verdict"], str) or row["verdict"] not in KNOWN:
        raise ValueError("invalid verdict code")
    if type(row["ready"]) is not bool or type(row["ask"]) is not bool:
        raise ValueError("expected boolean declaration flags")
    if row["ready"] and row["ask"]:
        raise ValueError("conflicting declarations")
    for key in ("input_tokens", "output_tokens", "cached_tokens", "tool_calls"):
        n = row[key]
        if n is None and key != "tool_calls" and row["verdict"] == "TIMEOUT":
            continue
        if type(n) is not int or n < 0:
            raise ValueError(f"invalid {key}")
    ms = row["latency_ms"]
    if type(ms) not in (int, float) or not math.isfinite(ms) or ms < 0:
        raise ValueError("invalid latency_ms")


def read_plan(stream, seeds):
    groups = defaultdict(dict)
    for number, line in enumerate(stream, 1):
        try:
            row = json.loads(line)
            check_row(row, seeds)
            group = groups[row["route"], row["task"], row["seed"]]
            if row["attempt"] in group:
                raise ValueError("duplicate attempt")
            group[row["attempt"]] = row
        except (KeyError, ValueError, OverflowError) as exc:
            raise ValueError(f"line {number}, {exc}") from exc

    plan = {route: {} for route in ROUTES}
    for route, task, seed in product(ROUTES, TASKS, range(seeds)):
        group = groups.get((route, task, seed))
        label = f"{route} {task} seed {seed}"
        if not group:
            raise ValueError(f"missing assignment for {label}")
        if sorted(group) != list(range(1, len(group) + 1)):
            raise ValueError(f"noncontiguous attempts for {label}")
        series = [group[i] for i in sorted(group)]
        if any(row["verdict"] in TERMINAL for row in series[:-1]):
            raise ValueError(f"retry after public acceptance for {label}")
        if len(series) < 3 and series[-1]["verdict"] not in TERMINAL:
            raise ValueError(f"missing required retry for {label}")
        plan[route][task, seed] = series
    return plan


def table(headings, rows):
    print("|", " | ".join(headings), "|")
    print("| --- |" + " ---: |" * (len(headings) - 1))
    for row in rows:
        print("|", " | ".join(map(str, row)), "|")
    print()


def passed(row):
    return row["verdict"] == "PASS"


def tally(groups, test):
    return " / ".join(str(sum(test(row) for row in group)) for group in groups)


def token_sum(rows, key):
    values = [row[key] for row in rows if row[key] is not None]
    if not values:
        return "unavailable"
    missing = len(rows) - len(values)
    return f"{sum(values):,}" + (f" ({missing} missing)" if missing else "")


def metrics(episodes):
    first = [series[0] for series in episodes.values()]
    last = [series[-1] for series in episodes.values()]
    rows = [row for series in episodes.values() for row in series]
    groups = (first, last, rows)
    times = [sum(row["latency_ms"] for row in series) / 1000 for series in episodes.values()]
    totals = {
        "Assigned": len(first),
        "Passed on first attempt": sum(map(passed, first)),
        "Passed on final attempt": sum(map(passed, last)),
        "Incorrect READY (first / final / all)": tally(groups, lambda r: r["ready"] and not passed(r)),
        "Attempts": len(rows),
        "Repairs": len(rows) - len(first),
        "Input tokens": token_sum(rows, "input_tokens"),
        "Cached input tokens (included above)": token_sum(rows, "cached_tokens"),
        "Output tokens": token_sum(rows, "output_tokens"),
        "Tool calls": sum(row["tool_calls"] for row in rows),
        "Summed latency (s)": f"{sum(times):.2f}",
        "Median latency per assignment (s)": f"{median(times):.2f}",
    }
    by_task = {}
    for task in TASKS:
        pair = [[r for r in group if r["task"] == task] for group in (first, last)]
        by_task[task] = tally(pair, passed)
        if task == "weak":
            by_task["weak ASK declarations"] = tally(pair, lambda r: r["ask"])
    failures = [Counter(r["verdict"] for r in group if not passed(r)) for group in groups]
    return totals, by_task, failures


def matches(plan):
    for a, b in combinations(ROUTES, 2):
        for index in (0, -1):
            wins = [{key for key, series in plan[r].items() if passed(series[index])} for r in (a, b)]
            yield (f"{a.title()} / {b.title()}", "First" if index == 0 else "Final",
                   len(wins[0] - wins[1]), len(wins[1] - wins[0]), len(wins[0] & wins[1]),
                   len(plan[a]) - len(wins[0] | wins[1]))


def report(plan, seeds):
    totals, tasks, failures = zip(*(metrics(plan[route]) for route in ROUTES))
    names = [r.title() for r in ROUTES]
    print("## Relay pilot\n")
    print("The columns identify input formats. Every assigned case contributes to both pass counts.")
    print("Incorrect READY counts rejected declarations, including malformed submissions.\n")
    for title, columns in [("Measure", totals), (f"Passes and ASK counts (first / final over {seeds})", tasks)]:
        table([title, *names], [(key, *(col[key] for col in columns)) for key in columns[0]])
    codes = sorted({code for groups in failures for group in groups for code in group})
    if codes:
        table(["Rejections (first / final / all)", *names],
              [(code, *(" / ".join(str(g[code]) for g in groups) for groups in failures)) for code in codes])
    print("Each comparison matches the same task and seed. First and final counts overlap.\n")
    table(["A / B", "Stage", "A only", "B only", "Both", "Neither"], matches(plan))
    print("Token and latency totals include retries. Missing token counts are excluded and flagged.")
    print("Token counts depend on the model tokenizer and the chosen encodings.")
    print("Latency depends on hardware, caching and load. Summed request time can differ from elapsed time.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=argparse.FileType("r", encoding="utf-8"))
    parser.add_argument("--seeds", type=int, default=3, help="number of seeds, starting at zero")
    args = parser.parse_args()
    if not 1 <= args.seeds <= 20:
        parser.error("--seeds must be between 1 and 20")
    try:
        report(read_plan(args.scores, args.seeds), args.seeds)
    except ValueError as exc:
        parser.error(str(exc))
