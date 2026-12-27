"""Replay identical proposals across all three adapters without any inference."""
from collections import Counter
import subprocess
import sys

from summarize import read_plan
from trial import ROUTES, decode

# Deliberately independent of the participant decoder's lookup table.
VOCAB = {
    "human": dict(C="clear", K="keep", S="save_now"),
    "machine": dict(C="0", K="1", S="2"),
    "rust": dict(C="None", K="live", S="Some(now)"),
}


def render(route, wire):
    _, task, tag, *args = wire.split()

    def table(word):
        return " ".join(VOCAB[route][c] for c in word)

    if tag == "READY" and len(args) == 1:
        reply = "READY " + table(args[0])
    elif tag == "ASK" and len(args) > 2:
        reply = "ASK " + " | ".join((table(args[0]), table(args[1]), " ".join(args[2:])))
    else:
        raise ValueError("unexpected proposal")
    err, result = decode(dict(task=task, route=route, reply=reply, finish="stop"))
    if err or result.split() != [route, task, tag, *args]:
        raise ValueError("representation changed the proposal")
    return result


def replay(judge, rows):
    counts = Counter()
    seen = set()
    lines = []
    expected = []
    for row in rows:
        err, wire = decode(row)
        if wire != row["wire"] or (err and err != row["verdict"]):
            raise ValueError("decode mismatch")
        if wire is None:
            counts["excluded"] += 1
            continue
        seen.add(wire.split(" ", 1)[1])
        counts[wire.split()[2]] += 1
        for route in ROUTES:
            lines.append(render(route, wire))
            expected.append(row["verdict"])
    if not lines:
        raise ValueError("no proposals")
    actual = subprocess.run([judge, "--trial"], input="\n".join(lines) + "\n",
                            capture_output=True, text=True, check=True).stdout.splitlines()
    if len(actual) != len(expected):
        raise ValueError("missing or extra verdicts")
    for line, got, want in zip(lines, actual, expected):
        if got != want:
            raise ValueError(f"route disagreement for {line}, got {got}, expected {want}")
    n = counts["READY"] + counts["ASK"]
    print("## Same-proposal check\n")
    print(f"All **{n}/{n}** decoded proposals preserved their actions, samples and exact Hammer verdict "
          f"through Rust, Human and Machine ({len(lines)} evaluations). "
          f"These comprise {counts['READY']} READY and {counts['ASK']} ASK submissions, "
          f"including duplicates and rejected proposals. There were {len(seen)} distinct task–proposal pairs.\n")
    print(f"Excluded {counts['excluded']} responses with no decoded proposal. "
          "They still count in the study denominators.\n")
    print("This post hoc check holds the proposed behavior fixed. It re-encodes each decoded submission "
          "in every vocabulary, decodes it again and replays the three adapters. "
          "It detects a changed action, trace or verdict on this corpus. "
          "It cannot establish general equivalence or reliably correct model answers.")


if __name__ == "__main__":
    plan = read_plan(sys.stdin, 3)
    replay(sys.argv[1], (r for groups in plan.values() for seq in groups.values() for r in seq))
