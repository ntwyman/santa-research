"""Run complete road, or the standalone v14 prefix ending at its first empty cut."""
import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0,'research/A2c')
from rank import inputs, UB, V14

OUT=Path('/out')
FIELDS='hi lo min_delta rows peak at dropped_D dropped_E cpu_s'.split()

def solve(name, sizes, groups, band, stop, seconds):
    n=len(sizes)
    assert sorted(i for g in groups for i in g)==list(range(n))
    leaders=[0]*n
    for g in groups:
        leaders[max(g)]=1
    data=f"{n} {band}\n"+' '.join(map(str,sizes))+'\n'+' '.join(map(str,leaders))+'\n'
    csvpath=OUT/(name+'.csv')
    checkpoint=OUT/(name+'.bin')
    high=n
    if csvpath.exists():
        for row in csv.DictReader(csvpath.open()):
            assert high==int(row['hi'])
            high=int(row['lo'])
        assert checkpoint.exists()
    else:
        assert not checkpoint.exists()
    assert 0<=stop<high<=n
    with csvpath.open('a') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        if high==n: writer.writerow(FIELDS)
        with subprocess.Popen(['/tmp/road',str(checkpoint),str(stop),str(seconds)],
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
            proc.stdin.write(data)
            proc.stdin.close()
            for j,line in enumerate(proc.stdout):
                cells=line.split()
                assert len(cells)==len(FIELDS) and int(cells[0])==high
                high=int(cells[1])
                writer.writerow(cells)
                stream.flush()
                if j%10==0 or high==stop or cells[6:8]!=['0','0']:
                    print(name,line.strip(),flush=True)
            assert proc.wait()==0
    print(name,'next cut',high,flush=True)

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('band',type=int)
    arg.add_argument('--seconds',type=int,default=180)
    arg.add_argument('--stop',type=int,default=0)
    arg.add_argument('--control',action='store_true')
    arg.add_argument('--seed',action='store_true')
    arg.add_argument('--pairs',type=int)
    arg.add_argument('--merge',action='store_true')
    a=arg.parse_args()
    if a.seed: FIELDS.append('origin')
    prefix='seed_' if a.seed else ''
    if a.pairs is not None: prefix=f'pairs{a.pairs}_'
    if a.merge: FIELDS.append('merges')
    if 'KEEP' in os.environ:
        assert a.seed and a.band==0
        FIELDS.extend(['ceiling','cuts'])
        prefix='k'+os.environ['KEEP']+'_'
        if a.merge: prefix='m'+prefix
        if 'PRICED' in os.environ: prefix='p'+prefix
        if 'GUARD' in os.environ: prefix+='g'+os.environ['GUARD']+'_'
    s,g=inputs(V14 if a.control else UB)
    if a.control:
        s=s[:1173]
        g=[x for x in g if max(x)<len(s)]
    solve(prefix+('v14_' if a.control else 'ub_')+str(a.band),s,g,a.band,a.stop,a.seconds)
