"""Use pinned standalone H9 on one checked plan per row. Resume full states."""
from upper import *
import os


def payload(s,groups,A):
    leaders=['0']*len(s)
    for g in groups: leaders[max(g)]='1'
    return (f'{len(s)} {A}\n'+' '.join(map(str,s))+'\n'+' '.join(leaders)+'\n').encode()


def single(s,groups,W,L,A=36):
    os.environ.update(SIZE_W=str(W),LOAD_L=str(L),LIMIT='20000')
    out,_=timed(['/tmp/road'],b'1\n'+payload(s,groups,A))
    delta,wd,ed=map(int,out.split())
    assert wd==ed==0 and delta<=0
    return score(s,groups,W,L)+delta


def batch(spec,seconds):
    kind,seed,n,W,L,k,tail,free=spec.split('-')
    seed,n,W,L,k,tail,free=map(int,(seed,n,W,L,k,tail,free))
    path=OUT/('cert-'+spec+'.csv')
    start=n
    if path.exists():
        with path.open() as f:
            previous=list(csv.DictReader(f))[-1]
            start=int(previous['end'])
            if start==0 or int(previous['drop_D'])+int(previous['drop_E']): return
    s=draw(kind,seed,n)
    groups=readplan(spec,s,W,L)
    planhash=digest((OUT/(spec+'.plan')).read_bytes())
    with (OUT/('ub-'+spec+'.csv')).open() as f:
        source=next(csv.DictReader(f))
        assert planhash==source['plan'] and source['sha']==digest(raw_input(s))
    ub=score(s,groups,W,L)
    assert int(source['ub'])==ub and max(profile(s,groups,W))<=14
    os.environ.update(SIZE_W=str(W),LOAD_L=str(L),LIMIT='20000')
    state=OUT/('cert-'+spec+'.bin')
    assert state.exists()==(start<n)
    data=payload(s,groups,36)
    out,stats=timed(['/tmp/road',str(state),'0',str(seconds)],data)
    end=start
    D=E=rows=peak=merges=0
    for x in out.splitlines():
        high,lo,delta,r,p,at,wd,ed,tm,origin,merged,J,cuts=x.split()
        assert int(high)==end>int(lo)
        end=int(lo)
        D+=int(wd)
        E+=int(ed)
        rows+=int(r)
        merges+=int(merged)
        peak=max(peak,int(p))
    assert end<start
    record(path,dict(kind=kind,seed=seed,n=n,W=W,L=L,k=k,tail=tail,free=free,ub=ub,
                     start=start,end=end,price=delta,J=J,cuts=cuts,rows=rows,peak=peak,merges=merges,
                     drop_D=D,drop_E=E,plan=planhash,**stats))
    if not end: assert int(delta)<=0


if __name__=='__main__':
    import time
    t=time.monotonic()
    for spec in sys.argv[1:]:
        left=int(205-(time.monotonic()-t))
        if left<10:break
        batch(spec,left)
