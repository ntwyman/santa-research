"""Regenerate A2g inputs with A2g's own generator and check them against upper.csv.
Usage (repo root): python3 research/A4b/gen_a2g.py OUTDIR"""
import csv, hashlib, sys
sys.path.insert(0, 'research/A2g')
from data import draw, raw_input
out = sys.argv[1]
seen = set()
for r in csv.DictReader(open('experiments/E-A2g/upper.csv')):
    key = (r['kind'], int(r['seed']), int(r['n']))
    if key in seen: continue
    seen.add(key)
    b = raw_input(draw(*key))
    assert hashlib.sha256(b).hexdigest() == r['sha'], key
    open(f"{out}/{key[0]}-{key[1]}-{key[2]}.txt", 'wb').write(b)
print(len(seen), 'inputs regenerated, all hashes match upper.csv')
