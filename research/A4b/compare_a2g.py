"""Join my cert results with A2g's paired.csv. Usage: python3 research/A4b/compare_a2g.py OUT"""
import csv, sys, re
out = sys.argv[1]
mine = {}
for l in open(f'{out}/results.txt'):
    tag = l.split()[0]
    if 'RESULT' in l:
        f = dict(re.findall(r'(\w+)=(\S+)', l))
        mine[tag] = f
paired = {tuple(r[k] for k in ('kind','seed','n','W','L')): r for r in csv.DictReader(open('experiments/E-A2g/paired.csv'))}
w = csv.writer(sys.stdout)
w.writerow(['tag','UB','my_LB','a2g_h9_LB','agree','my_min_delta','a2g_gap','a2g_best','closed_vs_best','merges','dropped','cutoffs','peak','my_cpu'])
agree = n = 0
for tag, f in sorted(mine.items(), key=lambda kv: (int(kv[0].split('-')[2]) if kv[0].split('-')[1].isdigit() and len(kv[0].split('-'))>5 else 0, kv[0])):
    p = tag.split('-')
    if len(p) != 8: continue
    r = paired[tuple(p[:5])]
    lb = int(f['LB'])
    ok = lb == int(r['h9'])
    n += 1; agree += ok
    w.writerow([tag, f['FU'], lb, r['h9'], ok, f['min_delta'], r['gap'], r['best'], lb == int(r['best']), f['merges'],
                int(f['dropped_E']) + int(f['dropped_big']), f['cutoffs'], f['peak'], f['cpu']])
print(f'# {agree}/{n} lower bounds identical to A2g', file=sys.stderr)
