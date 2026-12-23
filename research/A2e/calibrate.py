"""Find the smallest allowance that recovers each historical price reduction."""
import csv
from pathlib import Path
import os
import subprocess
import sys
import time
from grid import inputs, UB, V14, OUT


def counts(s, groups):
    leaders=set(map(max,groups))
    cuts=[len(s)]
    q=0
    for i in reversed(range(len(s))):
        q+=100*(i in leaders)-s[i]
        if q==0:
            cuts.append(i)
    return leaders,set(cuts+[0])


def trial(s, leaders, a, b, allowance):
    start=time.monotonic()
    data=f'1\n{b-a} {allowance}\n'+' '.join(map(str,s[a:b]))+'\n'
    data+=' '.join(str(int(i in leaders)) for i in range(a,b))+'\n'
    run=subprocess.check_output(['/tmp/road'],input=data,text=True,
                                env=dict(os.environ, OFFSET=str(a)))
    delta,wd,ed=map(int,run.split())
    assert wd==ed==0
    return -delta, time.monotonic()-start


def main():
    s,g=inputs(UB)
    _,prior=inputs(V14)
    accepted,x=counts(s,g)
    old,y=counts(s,prior)
    cuts=x&y
    controls=list(csv.DictReader(Path('experiments/E-A2d/supports.csv').open()))
    with (OUT/'calibration.csv').open('w') as f:
        write=csv.writer(f,lineterminator='\n')
        write.writerow('a b gain incumbent_peak allowance recovered wall_s'.split())
        for t in controls:
            gain=int(t['gain'])
            a=max(i for i in cuts if i<=int(t['min_old_max']))
            b=min(i for i in cuts if i>int(t['max_old_max']))
            e=d=peak=0
            for i in reversed(range(a,b)):
                e+=int(i in accepted)-int(i in old)
                d+=e*(1 if i else 4)
                peak=max(peak,d)
            assert d==-gain
            def test(allowance):
                ans,elapsed=trial(s,old,a,b,allowance)
                write.writerow([a,b,gain,peak,allowance,ans,f'{elapsed:.6f}'])
                f.flush()
                print(a,b,allowance,ans,flush=True)
                assert 0<=ans<=gain
                return ans==gain
            if test(0): continue
            lo,hi=0,1
            while not test(hi):
                assert hi<peak
                lo,hi=hi,min(2*hi,peak)
            while lo+1<hi:
                mid=(lo+hi)//2
                if test(mid): hi=mid
                else: lo=mid


if __name__=='__main__':
    main()
