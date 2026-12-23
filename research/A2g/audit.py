"""Check the complete paired design from the small tracked tables alone."""
from summary import paired, table, number, groups_by
from data import SEED, KINDS
from upper import label
from matrix import matrix
from decimal import Decimal
from itertools import product

def key(r):
    return (r['kind'],)+tuple(int(r[k]) for k in ('seed','n','W','L'))

def index(rows,fn):
    d={fn(r):r for r in rows}
    assert len(d)==len(rows)
    return d

primary=set(product(KINDS,[SEED],[1000,10000,100000],[100],[3]))
required=primary|set(matrix('grid'))|set(matrix('rep'))
assert len(required)==78
rows=paired(True,False)
assert [{k:str(v) for k,v in r.items()} for r in rows]==[
    {k:v for k,v in r.items() if v} for r in table('paired')]
pairs=index(rows,key)
assert pairs.keys()==required|{('fixed',SEED,300000,100,3)}
assert {k[:3] for k in required if k[3]==100}==set(index(table('r7_values'),
       lambda r:(r['kind'],int(r['seed']),int(r['n']))))
assert {k for k,r in pairs.items() if 'r7' in r}=={k for k in required if k[3]==100}
assert set(index(table('strong'),key))=={k for k,r in pairs.items() if r['gap']}
origins=index(table('origins'),lambda r:r['spec'])
assert len(origins)==len(pairs)
for k,r in pairs.items():
    t=origins[label(*k,384,4096,3000)]
    assert int(t['price'])==-r['gap']
    assert int(t['from_empty'])+int(t['from_seed'])+int(t['fallback'])>0
bench=index(table('official'),lambda r:r['kind'])
restart=index(table('resume'),lambda r:r['kind'])
assert set(bench)==set(restart)==set(KINDS)
for kind,x in bench.items():
    assert int(x['lower'])==pairs[kind,SEED,1000,100,3]['r7']
    for L in [0,1,3,10]:
        assert int(restart[kind]['L'+str(L)])==pairs[kind,SEED,1000,100,L]['r7']
control=index(table('constant'),lambda r:(r['kind'],SEED,int(r['n']),100,3))
assert control.keys()=={k for k in primary if k[2]<100000}
for k,r in control.items():
    assert r['end']==r['drop_E']==r['drop_D']=='0'
    assert pairs[k]['ub']+int(r['price'])<=pairs[k]['best']
assert number(table('tiny'),'trials')==2880 and len(table('mixed'))==122
jobs=table('runs')
assert len(index(jobs,lambda r:r['job']))==len(jobs)
assert all(r['rc']=='0' and Decimal(r['wall_s'])<=300 for r in jobs)
assert number(jobs,'cpu_s')<=10800
print(len(jobs),'jobs',number(jobs,'cpu_s'),'CPU seconds',number(jobs,'wall_s'),'summed wall')
for n,group in sorted(groups_by(rows,'n').items(),key=lambda p:int(p[0][0])):
    main=[r for r in group if r['W']==100 and r['L']==3]
    for g in ([main] if main==group else [group,main]):
        for m in ('h9','r7'):
            p=[r for r in g if m in r]
            if not p:continue
            gaps=[r['gap' if m=='h9' else 'r7gap'] for r in p]
            final=[r['final_'+m+'_gap'] for r in p]
            print(*n,m,len(p),gaps.count(0),final.count(0),'remaining',sorted(x for x in final if x))
