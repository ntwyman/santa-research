"""Try to falsify the two-ceiling bound with exact offset optima and long controls."""
import csv
import os
import random
import subprocess

from calibrate import inputs, counts, V14, trial
from test import case, solve

rng = random.Random(127173)
for offset in (0,1,1173,202208):
    data = []
    for _ in range(150):
        sizes = rng.choices([2]*5+[5,10,25,35,45,50,55,60,90,95,100], k=rng.randint(6,12))
        value, _ = solve(sizes, L=offset+3)
        rooms = []
        leaders = [0]*len(sizes)
        for i in reversed(range(len(sizes))):
            choices = [j for j,r in enumerate(rooms) if r >= sizes[i]]
            if choices and rng.random()<0.8:
                rooms[rng.choice(choices)] -= sizes[i]
            else:
                rooms.append(100-sizes[i])
                leaders[i] = 1
        incumbent = sum(i+offset+4 for i,x in enumerate(leaders) if x)
        data.append((case(sizes,leaders,rng.choice([0,1,7,36])),value-incumbent))
    raw = str(len(data))+'\n'+''.join(x for x,_ in data)
    for limit in [0,3,64,20000]:
        lines = subprocess.check_output(['/tmp/road'],input=raw,text=True,
                                        env=dict(os.environ,LIMIT=str(limit),OFFSET=str(offset)))
        loose = 0
        for (_,expected),row in zip(data,lines.splitlines(),strict=True):
            actual,d,e = map(int,row.split())
            assert actual <= expected and d == e == 0
            loose += actual < expected
        print('offset',offset,'limit',limit,'tested',len(data),'loose',loose,flush=True)

# The high 95 must take both twos for equality with volume. One credit
# travels through 4,000 forced singletons. Without the early pair the
# old plan cannot improve. The old price exceeds the optimum by four.
os.environ['LIMIT'] = '20000'
s = [2]+[100]*4000+[2,95]
leaders = set(range(len(s))) - {len(s)-2}
gain,_ = trial(s,leaders,0,len(s),36)
assert gain >= 4
print('4003 items with a necessary early pair, bound on gain',gain,flush=True)

s,g = inputs(V14)
leaders,_ = counts(s,g)
seen = set()
with open('experiments/E-A2e/calibration.csv') as f:
    for row in csv.DictReader(f):
        a,b,gain = [int(row[k]) for k in ('a','b','gain')]
        if a in seen:
            continue
        seen.add(a)
        upper,_ = trial(s,leaders,a,b,36)
        assert upper >= gain
        print('v14',a,b,'known gain',gain,'bound on gain',upper,flush=True)
assert len(seen)==6
