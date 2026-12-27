"""Post hoc checks. No inference and no feedback to the model."""
import sys
from collections import Counter
from trial import BASE, ROUTES, decode, prompt
from summarize import read_plan

def command_sequence_is_valid(words):
    # The paired vocabulary admits exactly two weak tables and one draft table.
    if not words:
        return False
    _, task, mode, *fields = words.split()
    correct = "CSCKKC"
    if task != "weak":
        return mode == "READY" and fields == [correct]
    if mode != "ASK" or len(fields) < 3 or set(fields[:2]) != {correct, "CSCKSC"}:
        return False
    deadlines = [None, None]
    previous = 0
    diverged = False
    for word in fields[2:]:
        time, event, claimed = word.split(":")
        now = int(time)
        if not previous <= now < 2**32:
            return False
        previous = now
        for side, table in enumerate(fields[:2]):
            if deadlines[side] is not None and deadlines[side] <= now:
                deadlines[side] = None
            if event == "R":
                deadlines[side] = None
            if event == "S" and (deadlines[side] is None or table[4]=="S"):
                deadlines[side] = now+5000
        observed = "".join("1" if d is not None else "0" for d in deadlines)
        if claimed != observed:
            return False
        diverged |= observed[0]!=observed[1]
    return diverged

def mark(r):
    error, words = decode(r)
    if words != r["wire"] or (error is not None and r["verdict"] != error):
        raise ValueError("reply does not match recorded decoding")
    if (r["verdict"] == "PASS") != command_sequence_is_valid(words):
        raise ValueError("disagreement on acceptance")
    lines = prompt(r["task"], r["route"]).splitlines()
    examples = [line for line in lines if line.startswith(("READY ", "ASK "))]
    if len(examples) != 2:
        raise ValueError("unrecognized example layout")
    unchanged = words is not None and words.split()[2:] == ["READY",BASE[r["task"]]]
    return {
        "Decoded answer": words is not None,
        "Exact example line": r["reply"].strip() in examples,
        "Exact example on retry": r["attempt"] > 1 and r["reply"].strip() in examples,
        "ASK on weak task": r["task"] == "weak" and r["ask"],
        "READY on weak task": r["task"] == "weak" and r["ready"],
        "Incorrect READY identical to input": unchanged and r["verdict"]!="PASS",
        "Correct unchanged clean control": unchanged and r["task"]=="clean" and r["verdict"]=="PASS",
        "Correct repair on start or reset": r["task"] in ("start","reset") and r["verdict"]=="PASS",
        "Correct clarification": r["task"]=="weak" and r["verdict"]=="PASS",
    }

def main():
    groups = read_plan(sys.stdin,3)
    table = {}
    for route in ROUTES:
        counts = [Counter(),Counter(),Counter()]
        for replies in groups[route].values():
            for i, attempt in enumerate(replies):
                observed=mark(attempt)
                counts[2].update(observed)
                if i==0:
                    counts[0].update(observed)
                if i==len(replies)-1:
                    counts[1].update(observed)
        for label in counts[0]:
            table.setdefault(label,[]).append(" / ".join(str(c[label]) for c in counts))
    print("## Additional diagnostics\n")
    print("Counts show first / final / all attempts. These overlapping checks were added after collection began. They do not change scoring or feedback.\n")
    print("| Measure | Rust | Human | Machine |")
    print("| --- | ---: | ---: | ---: |")
    for k, cells in table.items():
        print("| " + " | ".join([k,*cells])+" |")
    print("\nAn exact example match ignores surrounding whitespace. An unchanged READY compares the six decoded actions to the assigned input. Neither measure establishes why the model produced that answer. Re-decoding reproduced all wire values. A separate check of the decoded tables and event sequences agreed with Hammer on acceptance for every proposal. It uses the same text decoder.")
if __name__=="__main__":
    main()
