"""Deterministic streams. All standalone instances share the same high end."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import random

OUT = Path('/out')
DATA = Path('data/santas_list_capacities.json')
SEED = 20261223
KINDS = ('fixed','iid','runs')
STOPS = (1000,10000,100000,300000)


def digest(b):
    return hashlib.sha256(b).hexdigest()


raw = DATA.read_bytes()
assert digest(raw) == '1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f'
freq = Counter(json.loads(raw)['input']['capacities'])
alphabet = sorted(freq)
total = sum(freq.values())
del raw


def draw(kind,seed,n):
    rng = random.Random(10*seed+KINDS.index(kind))
    out = []
    if kind == 'fixed':
        old = Counter()
        for m in (*[x for x in STOPS if x<n],n):
            counts = Counter({x:m*freq[x]//total for x in alphabet})
            order = sorted(alphabet,key=lambda x: -(m*freq[x]%total))
            counts.update(order[:m-sum(counts.values())])
            part = list((counts-old).elements())
            rng.shuffle(part)
            out.extend(part)
            assert len(out)==m
            old=counts
    else:
        draws = rng.choices(alphabet,weights=[freq[x] for x in alphabet],k=n)
        # Use a separate random stream for the copy indicators so growing
        # the sequence never changes earlier draws.
        copy = random.Random(100*seed+17)
        for x in draws:
            out.append(out[-1] if kind=='runs' and out and copy.randrange(5)==0 else x)
    return out[::-1]


def raw_input(s):
    return (str(len(s))+'\n'+' '.join(map(str,s))+'\n').encode()


def volume(s,W,L):
    v = mass = 0
    for x in reversed(s):
        mass+=x
        v+=(mass+W-1)//W
    return v+L*((mass+W-1)//W)


def record(path,values):
    new = not path.exists()
    with path.open('a') as f:
        out=csv.DictWriter(f,fieldnames=values,lineterminator='\n')
        if new: out.writeheader()
        out.writerow(values)
    print(*values.values(),flush=True)


def timed(argv,stdin):
    import tempfile,os,time,subprocess
    # wait4 reports the individual Linux process peak, even with multiple calls.
    with tempfile.TemporaryFile() as src, tempfile.TemporaryFile() as dst:
        src.write(stdin)
        src.seek(0)
        start=time.monotonic()
        with subprocess.Popen(argv,stdin=src,stdout=dst) as p:
            _,status,r=os.wait4(p.pid,0)
            p.returncode=os.waitstatus_to_exitcode(status)
            wall=time.monotonic()-start
            assert p.returncode==0,(argv,p.returncode)
        dst.seek(0)
        return dst.read().decode(),dict(cpu_s=round(r.ru_utime+r.ru_stime,6),
            wall_s=round(wall,6),rss_kib=r.ru_maxrss)
