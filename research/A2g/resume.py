"""Force two R7 restarts per 1k stream. Compare to uninterrupted prices."""
from r7 import build, solve
from data import KINDS, SEED, OUT, record, draw, Path, csv, digest, raw_input
import subprocess

build()
src=Path('/tmp/r7.cpp')
old=src.read_text()
test='count%100==0 && i && double(clock())/CLOCKS_PER_SEC>=180'
assert old.count(test)==1
src.write_text(old.replace(test,'count==300 || count==700'))
subprocess.run(['clang++','-O3','-std=c++17',str(src),'-o','/tmp/r7'],check=True)
with (OUT/'official.csv').open() as f:
    official={r['kind']:int(r['lower']) for r in csv.DictReader(f)}
for kind in KINDS:
    with (OUT/f'r7-{kind}-{SEED}-100000-values.csv').open() as f:
        ref,=[r for r in csv.DictReader(f) if r['n']=='1000']
    s=draw(kind,SEED,1000)
    assert ref['sha']==digest(raw_input(s))
    name='resume-'+kind
    assert not (OUT/(name+'.bin')).exists()
    total=[]
    for expected in [300,700,1000]:
        prices,end,stats=solve(s,name)
        assert end==expected
        total.append(stats)
    vals=prices[1000][0]
    assert vals==[int(ref['L'+str(L)]) for L in [0,1,3,10]]
    assert vals[2]==official[kind]
    record(OUT/'resume.csv',dict(kind=kind,n=end,L0=vals[0],L1=vals[1],L3=vals[2],L10=vals[3],
             cpu_s=round(sum(t['cpu_s'] for t in total),6),
             wall_s=round(sum(t['wall_s'] for t in total),6),
             rss_kib=max(t['rss_kib'] for t in total)))
