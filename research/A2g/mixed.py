"""Small exact prototype for the mixed-packet reduction only, without ceilings."""
from functools import cache
from itertools import combinations_with_replacement
import random
import sys
import time

sys.path.insert(0,'tools/oracle')
from exact import solve
from data import OUT, record, SEED


def mixed(s,W,L,q):
    assert W%q==0 and all(0<x<=W for x in s)
    a=sorted({x for x in s if x%q})
    zero=(0,)*len(a)
    seen=[]
    for i,x in enumerate(s):
        seen.append(tuple(s[:i+1].count(t) for t in a))
    choices=[[] for _ in a]
    for n in range(1,q+1):
        for indices in combinations_with_replacement(range(len(a)),n):
            req=(sum(a[j] for j in indices)+q-1)//q
            if req>W//q:continue
            h=tuple(indices.count(j) for j in range(len(a)))
            for j in set(indices): choices[j].append((req,h))
    @cache
    def price(i,R,c):
        if i<0:
            assert c==zero
            return 0
        def place(x,d):
            best=price(i-1,tuple(sorted(R+(W//q-x,))) if x<W//q else R,d)+i+1+L
            for j,y in enumerate(R):
                if y<x or (j and R[j-1]==y):continue
                rem=R[:j]+R[j+1:]
                if y>x:rem=tuple(sorted(rem+(y-x,)))
                best=min(best,price(i-1,rem,d))
            return best
        if s[i]%q==0:return place(s[i]//q,c)
        j=a.index(s[i])
        def consume(v):return v[:j]+(v[j]-1,)+v[j+1:]
        if c[j]:return price(i-1,R,consume(c))
        # No overbooking needed in the exact mixed-packet conversion.
        best=None
        for x,h in choices[j]:
            nxt=tuple(p+t for p,t in zip(c,h))
            if any(t>m for t,m in zip(nxt,seen[i])):continue
            val=place(x,consume(nxt))
            if best is None or val<best:best=val
        assert best is not None
        return best
    v=price(len(s)-1,(),zero)
    size=price.cache_info().currsize
    price.cache_clear()
    return v,size


def cases():
    yield [95,2,3],100,3,5
    yield [7,12,18,3,5,15,11,2,2],40,0,5
    rng=random.Random(SEED)
    for W,q in [(30,3),(40,4),(50,5),(100,5)]:
        for j in range(30):
            # Several distinct sizes may have the same residue.
            extra=rng.sample([x for x in range(1,W) if x%q],3)
            pool=extra*5+list(range(q,W+1,q))
            yield rng.choices(pool,k=6+j%5),W,[0,1,3,10][j%4],q


if __name__=='__main__':
    for ix,(s,W,L,q) in enumerate(cases()):
        target=solve(s,W,L)[0]
        values={}
        for quantum in (1,q):
            t=time.process_time()
            v,n=mixed(s,W,L,quantum)
            values['states'+str(quantum) if quantum==1 else 'states_q']=n
            values['cpu1' if quantum==1 else 'cpu_q']=round(time.process_time()-t,6)
            assert target==v
        record(OUT/'mixed.csv',dict(ix=ix,n=len(s),W=W,L=L,q=q,s=' '.join(map(str,s)),opt=target,**values))
