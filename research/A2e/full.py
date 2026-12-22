"""Same number of groups on the complete full suffix. No internal anchors."""
import csv
import os
from pathlib import Path
import random
import sys
from grid import solve, inputs, UB, V14, FIELDS
from calibrate import trial, counts
sys.path.insert(0,'tools/oracle')
from exact import solve as oracle


def test(seed):
    rng=random.Random(142)
    for _ in range(120):
        s=[]
        for j in range(2):
            s.extend(rng.choice([[40,35,25],[45,35,10,10],[40,30,20,10],[45,45,2,2,2,2,2]]))
        perm=rng.sample(range(len(s)),len(s))
        mid=next(i+1 for i in range(len(s)) if sum(s[:i+1])==100)
        old={max(perm[:mid]),max(perm[mid:])}
        w=[0]*len(s)
        for i,x in zip(perm,s):
            w[i]=x
        optimum,_=oracle(w,L=503)
        # With offset 500 an extra group costs more than all displacement.
        gain,_=trial([0]*500+w,{j+500 for j in old},500,500+len(s),1000)
        assert gain==sum(i+504 for i in old)-optimum
        if seed:
            for allowance in [0,1,3]:
                upper,_=trial([0]*500+w,{j+500 for j in old},500,500+len(s),allowance)
                assert upper>=gain
    print('120 full offset oracle comparisons passed',flush=True)
    s,prior=inputs(V14)
    old,_=counts(s,prior)
    with open('experiments/E-A2e/calibration.csv') as f:
        for row in csv.DictReader(f):
            a,b,gain,allowance,ans=[int(row[k]) for k in ['a','b','gain','allowance','recovered']]
            if a and (ans==gain or allowance==int(row['incumbent_peak'])-1):
                val,elapsed=trial(s,old,a,b,allowance)
                assert val>=ans if seed else val==ans
                print(a,b,allowance,val,round(elapsed,6),flush=True)


if __name__=='__main__':
    seed='--seed' in sys.argv
    if sys.argv[1]=='test':
        test(seed)
    else:
        s,g=inputs(UB)
        a=1173
        tail=[[i-a for i in group] for group in g if max(group)>=a]
        assert sum(s[a:])==100*len(tail)
        os.environ['OFFSET']=str(a)
        if seed: FIELDS.append('origin')
        prefix='bound_' if seed else ''
        if '--pressure' in sys.argv:
            prefix='pressure_'
            FIELDS.append('merges')
        solve(prefix+'full_'+sys.argv[1],s[a:],tail,int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
