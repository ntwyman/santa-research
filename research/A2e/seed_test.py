"""One-sided checks for last-return relaxation. Exhaustive checks on real inputs are separate."""
import os
import random
import subprocess
from test import case, solve, suite

rng=random.Random(90523)
data=[]
for family,s,_ in suite():
    opt,plan=solve(s)
    for variant in range(3):
        groups=[list(g) for g in plan]
        if variant==1:
            # Break some groups to create irregular incumbent excesses.
            for g in groups[:]:
                if len(g)>1 and rng.random()<0.6:
                    groups.append([g.pop()])
        if variant==2:
            groups=[[i] for i in range(len(s))]
        old=[int(i in set(map(max,groups))) for i in range(len(s))]
        value=sum(max(g)+4 for g in groups)
        data.append((case(s,old,0 if variant!=1 or 'KEEP' in os.environ else rng.randint(0,4)),opt-value))
raw=str(len(data))+'\n'+''.join(x for x,_ in data)
lines=subprocess.check_output(['/tmp/road'],input=raw,text=True).splitlines()
loose=merges=0
for (raw,delta),s in zip(data,lines,strict=True):
    lb,w,e,*counts=map(int,s.split())
    merges+=sum(counts)
    assert w==e==0 and lb<=delta,(raw,delta,s)
    loose+=lb<delta
if 'STRESS' in os.environ: assert merges>0
print('relaxation passed',len(lines),'loose',loose,'merges',merges)
