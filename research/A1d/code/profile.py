"""Gap profile: UB partial excess vs engine partial LB at checkpoints. Usage: profile.py PLAN.json OUT.txt [block]"""
import json, sys
c = json.load(open('data/santas_list_capacities.json'))['input']['capacities']
P = json.load(open(sys.argv[1])); n = len(c); op = [0]*n
for g in P: op[max(g)] += 1
B = S = acc = 0; part = [0]*n
for t in range(n-1, -1, -1):
    S += c[t]; B += op[t]; acc += (B - (-(-S//100))) * (4 if t == 0 else 1); part[t] = acc
rows = {int(r[1]): r for r in (l.split() for l in open(sys.argv[2]) if l.startswith('P '))}
blk = int(sys.argv[3]) if len(sys.argv) > 3 else 10000
G = {a: part[a] - int(r[2]) for a, r in rows.items()}
viol = [a for a in G if G[a] < 0]
print('checkpoints', len(G), 'violations', len(viol), 'final a', min(G), 'G', G[min(G)], 'trace(pools,exits,merges)', rows[min(G)][3:6])
inc = []
for a in range(n - blk, -1, -blk):
    hi = a + blk
    if a in G and (hi in G or hi >= n):
        inc.append((a, G[a] - (G[hi] if hi < n else 0)))
vals = [d for _, d in inc]
if vals:
    import statistics as st
    print('per-block', blk, 'min', min(vals), 'max', max(vals), 'mean', round(st.mean(vals), 1), 'sd', round(st.pstdev(vals), 1))
    print('top blocks', sorted(inc, key=lambda x: -x[1])[:8])
    print('bottom blocks', sorted(inc, key=lambda x: x[1])[:5])
