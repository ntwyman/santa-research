"""Check every A2g plan with check_any.py logic, compare with upper/strong.csv and
paired.csv, and write cert.cpp inputs. Usage: python3 research/A4b/validate_a2g.py INST PLANS OUT"""
import csv, hashlib, json, sys
sys.path.insert(0, 'research/A4b')
from check_any import load_sizes, check
inst, plans, out = sys.argv[1:4]
rows = list(csv.DictReader(open('experiments/E-A2g/upper.csv'))) + list(csv.DictReader(open('experiments/E-A2g/strong.csv')))
paired = {tuple(r[k] for k in ('kind','seed','n','W','L')): r for r in csv.DictReader(open('experiments/E-A2g/paired.csv'))}
w = csv.writer(open(f'{out}/validated.csv', 'w'))
w.writerow(['label','W','L','n','groups','cost','claimed_ub','volume_lb','above_volume','max_b','plan_sha_ok','a2g_h9','a2g_best'])
for r in rows:
    lab = '-'.join(r[k] for k in ('kind','seed','n','W','L','k','tail','free'))
    pb = open(f'{plans}/{lab}.plan','rb').read()
    sizes = load_sizes(f"{inst}/{r['kind']}-{r['seed']}-{r['n']}.txt")
    W, L = int(r['W']), int(r['L'])
    g = json.loads(pb)
    c = check(sizes, g, W, L)
    assert c['cost'] == int(r['ub']), lab
    p = paired[(r['kind'], r['seed'], r['n'], r['W'], r['L'])]
    w.writerow([lab, W, L, c['n'], c['groups'], c['cost'], r['ub'], c['volume_lb'], c['above_volume'], c['max_b'],
                hashlib.sha256(pb).hexdigest() == r['plan'], p['h9'], p['best']])
    with open(f'{out}/{lab}.in', 'w') as f:
        f.write(f"{len(sizes)}\n{' '.join(map(str, sizes))}\n{len(g)}\n{' '.join(str(max(x)) for x in g)}\n")
print(len(rows), 'plans valid; costs equal claimed UB')
