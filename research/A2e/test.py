"""Compare with the independent subset DP and exhaustive band-limited search."""
from pathlib import Path
import random
import subprocess
import sys
sys.path.insert(0, "tools/oracle")
from cases import suite
from exact import solve

def case(s, old, A):
    return f"{len(s)} {A}\n"+' '.join(map(str,s))+'\n'+' '.join(map(str,old))+'\n'

def brute(s, old, A):
    best = 0
    def visit(i, available, used, base, delta):
        nonlocal best
        if i<0:
            best=min(best, delta)
            return
        base+=old[i]
        step=4 if i==0 else 1
        v=delta+(used-base)*step
        if v>A: return
        for r in set(available):
            if r>=s[i]:
                rest=list(available)
                rest[rest.index(r)]-=s[i]
                visit(i-1, rest, used, base, v)
        if v+step<=A:
            visit(i-1, available+[100-s[i]], used+1, base, v+step)
    visit(len(s)-1,[],0,0,0)
    return best

def main():
    rng=random.Random(20261223)
    cases=[]
    for _, s, _ in suite():
        cases.append((case(s,[1]*len(s),1000),solve(s)[0]-sum(i+4 for i in range(len(s)))))
    print("subset",len(cases),flush=True)
    for _ in range(240):
        s=rng.choices([2,2,2,5,10,15,20,25,30,35,40,45],k=rng.randint(5,9))
        A=rng.choice([0,1,2,4,8])
        old=[0]*len(s)
        slots=[]
        for i in reversed(range(len(s))):
            fit=[j for j,x in enumerate(slots) if x>=s[i]]
            if fit and rng.random()<0.9:
                slots[rng.choice(fit)]-=s[i]
            else:
                slots.append(100-s[i])
                old[i]=1
        cases.append((case(s,old,A),brute(s,old,A)))
    # The high-end group has room for a size five from the other end.
    # Its suffix counts meet volume except for the singleton at zero.
    s=[5]+[25]*4000+[45,25,25]
    old=[1]+[0,0,0,1]*1000+[0,0,1]
    cases.append((case(s,old,0),-4))
    raw=str(len(cases))+'\n'+''.join(x for x,_ in cases)
    lines=subprocess.check_output(['/tmp/road'],input=raw,text=True).splitlines()
    for (data,result),line in zip(cases,lines,strict=True):
        assert list(map(int,line.split()))==[result,0,0],(data[:140],result,line)
    print('plus 240 exhaustive band cases and a 4004-item long exchange passed')

if __name__=='__main__':
    main()
