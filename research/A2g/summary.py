"""Join the independent receipts, time series, generated inputs and checked plans."""
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from data import *
from upper import score, profile, label
import sys

root=Path('experiments/E-A2g')
def table(stem):
    with (root/(stem+'.csv')).open() as f:
        return list(csv.DictReader(f))


def groups_by(rows,fields):
    data=defaultdict(list)
    for r in rows:
        data[tuple(r[k] for k in fields.split())].append(r)
    return data


def number(rows,key):
    return sum(Decimal(row[key]) for row in rows)


def covered(rows,start,key):
    for r in rows:
        assert start==int(r['start'])
        assert int(r['end'])!=start
        start=int(r['end'])
    assert start==key


def paired(final,local):
    r7=groups_by(table('r7'),'kind seed')
    lower=groups_by(table('r7_values'),'kind seed n')
    methods=groups_by(table('h9'),'kind seed n W L k tail free')
    retries=groups_by(table('strong'),'kind seed n W L')
    result=[]
    for u in table('upper'):
        key=tuple(u[k] for k in 'kind seed n W L k tail free'.split())
        kind=key[0]
        seed,n,W,L,k,tail,free=map(int,key[1:])
        s=draw(kind,seed,n)
        assert digest(raw_input(s))==u['sha']
        vol=volume(s,W,L)
        assert int(u['vol'])==vol
        ub=int(u['ub'])
        if local:
            raw=(root/'local'/('-'.join(key)+'.plan')).read_bytes()
            assert digest(raw)==u['plan']
            plan=json.loads(raw)
            assert score(s,plan,W,L)==ub and len(plan)==int(u['groups'])
            assert max(profile(s,plan,W))==int(u['max_b'])
        x=dict(kind=kind,seed=seed,n=n,W=W,L=L,k=k,tail=tail,free=free,ub=ub,above_volume=ub-vol,
               ub_s=u['cpu_s'],ub_rss=u['rss_kib'])
        chunks=methods.pop(key,[])
        if chunks and chunks[-1]['end']=='0':
            covered(chunks,n,0)
            assert all(r['plan']==u['plan'] and r['ub']==u['ub'] for r in chunks)
            assert number(chunks,'drop_D')==number(chunks,'drop_E')==0
            gap=-int(chunks[-1]['price'])
            assert gap>=0
            x.update(h9=ub-gap,gap=gap,h9_s=number(chunks,'cpu_s'),
                     h9_rss=max(int(r['rss_kib']) for r in chunks),h9_peak=max(int(r['peak']) for r in chunks),
                     cuts=chunks[-1]['cuts'],J=chunks[-1]['J'],merges=number(chunks,'merges'))
        elif final:raise ValueError(key)
        if W==100 and key[:3] in lower:
            val,=lower[key[:3]]
            assert val['sha']==u['sha']
            y=int(val['L'+str(L)])
            assert vol<=y<=ub
            rows=r7[key[:2]]
            ix=next(i for i,r in enumerate(rows) if int(r['start'])<n<=int(r['end']))
            covered(rows[:ix+1],0,int(rows[ix]['end']))
            sec=number(rows[:ix],'cpu_s')+Decimal(val['cpu_batch'])
            x.update(r7=y,r7gap=ub-y,r7_s=sec,
                     r7_rss_bound=max(int(r['rss_kib']) for r in rows[:ix+1]))
        best=ub
        for retry in retries.pop(key[:5],[]):
            assert retry['sha']==u['sha'] and int(retry['vol'])==vol
            if local:
                spec=label(kind,seed,n,W,L,retry['k'],retry['tail'],retry['free'])
                raw=(root/'local'/(spec+'.plan')).read_bytes()
                assert digest(raw)==retry['plan']
                assert score(s,json.loads(raw),W,L)==int(retry['ub'])
            best=min(best,int(retry['ub']))
        assert max(x.get('r7',vol),x.get('h9',vol))<=best
        x['best']=best
        if 'h9' in x: x['final_h9_gap']=best-x['h9']
        if 'r7' in x: x['final_r7_gap']=best-x['r7']
        result.append(x)
    assert not methods and not retries
    return sorted(result,key=lambda r: (r['seed'],r['n'],r['kind'],r['W'],r['L']))


if __name__=='__main__':
    actual=paired('--final' in sys.argv,'--local' in sys.argv)
    with (root/'paired.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in actual for k in r)),lineterminator='\n')
        w.writeheader()
        w.writerows(actual)
    runs=table('runs')
    assert all(Decimal(r['wall_s'])<=300 for r in runs) and len(set(r['job'] for r in runs))==len(runs)
    total=number(runs,'cpu_s')
    print(len(runs),'receipts, CPU',total,'remaining',10800-total)
    assert total<=10800
    for n in STOPS:
        for method,key in [('h9','gap'),('r7','r7gap')]:
            rows=[r for r in actual if r['W']==100 and r['L']==3 and r['n']==n and key in r]
            if not rows:continue
            print(n,method,len(rows),[r[key] for r in rows],round(sum(r[method+'_s'] for r in rows),2))
