"""Use H9 with constant paid K=20k. Reuse the primary checked plans."""
from cert import *

for kind in KINDS:
    for n in (1000,10000):
        spec=label(kind,SEED,n,100,3,384,4096,3000)
        path=OUT/('constant-'+spec+'.csv')
        if path.exists():continue
        state=OUT/('constant-'+spec+'.bin')
        assert not state.exists()
        s=draw(kind,SEED,n)
        groups=readplan(spec,s,100,3)
        os.environ['LIMIT']='20000'
        out,stats=timed(['/tmp/road',str(state),'0','175'],payload(s,groups,36))
        end=n
        D=E=rows=peak=merges=0
        for line in out.splitlines():
            hi,lo,delta,r,p,at,wd,ed,tm,origin,merged,J,cuts=line.split()
            assert int(hi)==end>int(lo)
            end=int(lo)
            D+=int(wd)
            E+=int(ed)
            rows+=int(r)
            peak=max(peak,int(p))
            merges+=int(merged)
        record(path,dict(kind=kind,n=n,end=end,price=delta,J=J,cuts=cuts,rows=rows,
                         peak=peak,merges=merges,drop_D=D,drop_E=E,**stats))
        assert end==D==E==0 and int(delta)<=0
