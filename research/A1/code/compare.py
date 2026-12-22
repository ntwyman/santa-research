"""Compare R7 partial-min profile with v14 partial excess sum_{t>=a} u_t x_t (u_0=4). Usage: compare.py OUT.txt [OUT2 ...]"""
import json, sys
c = json.load(open('data/santas_list_capacities.json'))['input']['capacities']
P = json.load(open('data/santa_v14.json'))
n = len(c); opens = [0]*n
for g in P: opens[max(g)] += 1
B = S = 0; part = [0]*(n+1); acc = 0
for t in range(n-1, -1, -1):
    S += c[t]; B += opens[t]; x = B - (-(-S//100)); acc += x*(4 if t == 0 else 1); part[t] = acc
for f in sys.argv[1:]:
    rows = [l.split() for l in open(f) if l.startswith('P ')]
    neg = [(int(r[1]), int(r[2]), part[int(r[1])]) for r in rows if int(r[2]) > part[int(r[1])]]
    last = rows[-1]; a = int(last[1])
    print(f, 'a', a, 'R7partial', last[2], 'v14partial', part[a], 'gap', part[a]-int(last[2]),
          'trims', last[3], 'fictPools', last[4], 'wasteGap', last[5], 'states', last[6], 'VIOLATIONS', len(neg), neg[:3])
