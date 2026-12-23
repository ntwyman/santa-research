from r7 import solve
from data import *
import sys
sys.path.insert(0,'tools/oracle')
from exact import solve as oracle

for kind in KINDS:
    s=draw(kind,SEED,1000)
    result,stats=timed(['/tmp/official','32768','5','5'],raw_input(s))
    prices,end,used=solve(s,'r7check')
    assert end==1000 and prices[end][0][2]==int(result)
    record(OUT/'official.csv',dict(kind=kind,n=end,lower=int(result),**stats,alt_cpu=used['cpu_s'],alt_rss=used['rss_kib']))
    for n in range(1,13):
        for j,L in enumerate([0,1,3,10]):
            assert prices[n][0][j]<=oracle(s[-n:],L=L)[0]
print('R7 endpoint checks and 144 oracle inequalities passed')
