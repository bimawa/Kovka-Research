"""Check the collector, accounting and rejection of incomplete plans without a model."""
from pathlib import Path
from types import SimpleNamespace
import subprocess
import io
import contextlib
import sys
import tempfile
import json

import trial
import summarize

def reply(task,route):
    mapping=dict(zip("CKS",trial.TOKENS[route]))
    def slots(word):
        return " ".join(mapping[x] for x in word)
    ignore=slots("CSCKKC")
    restart=slots("CSCKSC")
    if task=="weak":
        return "ASK "+ignore+" | "+restart+" | 0:S:11 39:S:11 5000:T:01 5039:T:00"
    return "READY "+ignore

def main(judge):
    with tempfile.TemporaryDirectory() as tmp:
        log=Path(tmp)/"scripted.jsonl"
        with log.open('w',encoding='utf-8') as stream:
            for task,seed,route in trial.schedule():
                prior=[]
                for attempt in (1,2,3):
                    ok=attempt>=seed%4+1
                    msg=reply(task,route) if ok else "READY TABLE"
                    row=dict(task=task,seed=seed,route=route,attempt=attempt,
                             request_sha256=trial.digest(trial.request(task,seed,route,prior)),
                             reply=msg,finish="stop",input_tokens=400,output_tokens=7,
                             cached_tokens=0,latency_ms=200.5)
                    print(json.dumps(row),file=stream)
                    if ok:break
                    prior.append(dict(row,verdict="STRUCTURE"))
        opts=SimpleNamespace(action="score",waves=3,log=log)
        text=io.StringIO()
        with subprocess.Popen([str(judge),"--trial"],stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,text=True) as cli:
            with contextlib.redirect_stdout(text):
                trial.study(opts,cli)
            cli.stdin.close()
            assert cli.wait()==0
        raw=text.getvalue()
        plan=summarize.read_plan(io.StringIO(raw),3)
        for route in trial.ROUTES:
            groups=plan[route].values()
            assert len(groups)==12 and sum(len(g) for g in groups)==24
            assert sum(g[0]["verdict"]=="PASS" for g in groups)==4
            assert sum(g[-1]["verdict"]=="PASS" for g in groups)==12
        for broken in [raw+raw.splitlines(True)[0],raw.rsplit("\n",2)[0],
                       raw.replace('"PASS"', '"MADE_UP"',1)]:
            try:
                summarize.read_plan(io.StringIO(broken),3)
            except ValueError:
                continue
            raise AssertionError("accepted invalid input")
        print("Synthetic controls passed. 36 assignments, 72 responses, three invalid logs rejected.")
if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())

