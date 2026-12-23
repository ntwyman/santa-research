from data import *
from collections import defaultdict
import sys
sys.path.insert(0,'tools/oracle')
from exact import score


def beam(s,W,L,k,tail,free):
    data = (f'{len(s)} {W} {L} {k} {tail} {free}\n'+' '.join(map(str,s))+'\n').encode()
    out,stats=timed(['/tmp/beam'],data)
    row=list(map(int,out.split()))
    if row==[-1]:
        return None,stats
    excess,visited,peak,*actions=row
    groups=[]
    slots=defaultdict(list)
    credit=0
    for i,action in zip(reversed(range(len(s))),reversed(actions),strict=True):
        x=action&31
        if s[i]==2 and credit:
            assert x==31
            groups[prepaid].append(i)
            credit-=1
            continue
        if x==0:
            g=len(groups)
            groups.append([])
            x=W//5
        else:
            g=slots[x].pop()
        groups[g].append(i)
        if s[i]==2:
            prepaid=g
            need=2 if action&32 else 1
            credit=4 if need==2 else 1
        else: need=s[i]//5
        assert x>=need
        if x>need: slots[x-need].append(g)
    assert score(s,groups,W,L)==volume(s,W,L)+excess
    stats.update(visited=visited,peak=peak)
    return groups,stats


def label(kind,seed,n,W,L,k,tail,free):
    return f'{kind}-{seed}-{n}-{W}-{L}-{k}-{tail}-{free}'


def readplan(name,s,W,L):
    groups=json.loads((OUT/(name+'.plan')).read_bytes())
    score(s,groups,W,L)
    return groups


def profile(s,groups,W):
    heads=set(map(max,groups))
    count=mass=0
    result=[]
    for i in reversed(range(len(s))):
        count+=i in heads
        mass+=s[i]
        result.append(count-(mass+W-1)//W)
    return result[::-1]


def run(kind,seed,n,W,L,k,tail,free):
    name=label(kind,seed,n,W,L,k,tail,free)
    if (OUT/('ub-'+name+'.csv')).exists(): return
    s=draw(kind,seed,n)
    groups,stats=beam(s,W,L,k,tail,free)
    result=dict(kind=kind,seed=seed,n=n,W=W,L=L,k=k,tail=tail,free=free,
                sha=digest(raw_input(s)),vol=volume(s,W,L))
    if groups is not None:
        b=profile(s,groups,W)
        data=json.dumps(groups,separators=(',',':')).encode()+b'\n'
        (OUT/(name+'.plan')).write_bytes(data)
        result.update(ub=score(s,groups,W,L),groups=len(groups),max_b=max(b),plan=digest(data))
        assert result['ub']==result['vol']+sum(b)+L*b[0] and min(b)>=0
    record(OUT/('ub-'+name+'.csv'),{**result,**stats})


if __name__=='__main__':
    for spec in sys.argv[1:]:
        kinds,seeds,ns,Ws,Ls,k,tail,free=spec.split(':')
        for kind in kinds.split(','):
            for seed in map(int,seeds.split(',')):
                for W in map(int,Ws.split(',')):
                    for L in map(int,Ls.split(',')):
                        for n in map(int,ns.split(',')):
                            run(kind,seed,n,W,L,int(k),int(tail),int(free))
