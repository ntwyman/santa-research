"""Read native final frontier metadata, as a diagnostic only."""
from data import *
import struct

root=Path('experiments/E-A2g')
out=[]
for path in sorted((root/'local').glob('cert-*.bin')):
    with path.open('rb') as f:
        n,band,i=map(int,f.readline().split())
        if i!=-1:continue
        limit,J,cuts=map(int,f.readline().split())
        vals=[]
        for z in range(75):
            m,=struct.unpack('<I',f.read(4))
            for _ in range(m):
                # Key, cost, level, parent. Stored parent is seed cut + 1
                # or zero for descent from the empty start.
                price,e,parent=struct.unpack('<16xqiI',f.read(32))
                assert e==z//5 and parent<=n
                vals.append((price,parent-1))
        assert not f.read()
    if not path.with_suffix('.csv').exists():continue
    with path.with_suffix('.csv').open() as f:r=list(csv.DictReader(f))[-1]
    if r['end']!='0':continue
    assert int(r['cuts'])==cuts and int(r['J'])==J
    val=min([J+1]+[p for p,_ in vals])
    assert val==int(r['price'])
    out.append((path.stem[5:],len(vals),val,int(J+1==val),
                sum(p==val and x==-1 for p,x in vals),sum(p==val and x>=0 for p,x in vals)))
with (root/'origins.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['spec','size','price','fallback','from_empty','from_seed'])
    w.writerows(out)
