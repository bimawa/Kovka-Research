"""Independent black-box tests for a release Hammer in --trial mode."""
import itertools
import subprocess
import sys
from collections import Counter
from trial import decode, prompt, schedule, TASKS, ROUTES, TOKENS, BASE

def rows():
    for route in ROUTES:
        for task in TASKS:
            for chars in itertools.product("CSK",repeat=6):
                word="".join(chars)
                answer='READY '+" ".join(TOKENS[route]["CKS".index(x)] for x in word)
                code,line=decode(dict(task=task,route=route,reply=answer,finish='stop'))
                assert code is None and line==f"{route} {task} READY {word}"
                if task=='weak':
                    want='GUESS'
                elif word=='CSCKKC':
                    want='PASS'
                elif task=='clean' or 'K' in word[:3]:
                    want='SCOPE'
                else:
                    want='BEHAVIOR'
                yield line,want
        for word in ("CSCKSC","CSCKKC"):
            for v in range(1,5000):
                prev='01' if word=='CSCKKC' else '10'
                other='CSCKSC' if word=='CSCKKC' else 'CSCKKC'
                w=f"{route} weak ASK {word} {other} 0:S:11 {v}:S:11 5000:T:{prev}"
                yield w+f" {5000+v}:T:00", "PASS"
                yield w+f" {5000+v}:T:01", "WITNESS"
                yield w+" 4999:R:00", "WITNESS"
        for suffix in ("",":XX",":02",":10:10"):
            yield f"{route} weak ASK CSCKKC CSCKSC 0:S:11 13:S:11 5000:T"+suffix,"SYNTAX"
        yield f"{route} start READY CSCKKC","PASS"

def main():
    assert len(set(schedule()))==36
    for route in ROUTES:
        for task in TASKS:
            assert 'trial' not in prompt(task,route)
    pairs=list(rows())
    data="\n".join(x for x,_ in pairs)+"\n"
    proc=subprocess.run([sys.argv[1],"--trial"],input=data,text=True,capture_output=True,check=True)
    actual=proc.stdout.splitlines()
    assert len(actual)==len(pairs)
    for (line,expected),verdict in zip(pairs,actual):
        assert verdict==expected, (line,expected,verdict)
    print(len(actual),"decisions matched",dict(Counter(actual)))
if __name__=='__main__':
    main()

