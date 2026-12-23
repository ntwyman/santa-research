"""Compute and check the exact loading envelopes implied by the grid."""
from summary import table, groups_by
from data import SEED, draw
from pathlib import Path
import csv

p=[r for r in table('upper') if int(r['seed'])==SEED and int(r['n'])==1000]
prices={(r['kind'],r['W'],r['L']):r for r in table('paired')
        if int(r['seed'])==SEED and int(r['n'])==1000}
assert len(p)==len(prices)==60
curves=[]
for (kind,W),group in groups_by(p,'kind W').items():
    g=(sum(draw(kind,SEED,1000))+int(W)-1)//int(W)
    assert {int(r['L']) for r in group}=={0,1,3,10}
    lines=set()
    for r in group:
        val=prices[kind,W,r['L']]
        assert val['gap']=='0' and val['h9']==r['ub']
        m=int(r['groups'])
        lines.add((int(r['ub'])-int(r['L'])*m,m))
    low=min(lines)
    high=min(lines,key=lambda x:x[1])
    assert high[1]==g and lines=={low,high}
    assert any(int(r['L'])==0 and int(r['ub'])==low[0] for r in group)
    assert any(int(r['L'])==3 and int(r['ub'])==high[0]+3*g for r in group)
    # Any plan has g groups (apply L=3), or at least g+1 (apply L=0).
    assert 0<=low[1]-g<=1
    crossing=''
    if low!=high:
        assert low[1]==g+1
        crossing=high[0]-low[0]
    for r in group:
        assert int(r['ub'])==min(x+int(r['L'])*m for x,m in lines)
    curves.append((kind,int(W),g,*low,*high,crossing))
with Path('experiments/E-A2g/loading.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['kind','W','volume_groups','base1','groups1','base2','groups2','crossing'])
    w.writerows(sorted(curves))
