"""Suffix-count profile comparison of two plans. python3 -I compare.py DATA PLAN_A PLAN_B"""
import json, sys, collections
c = json.load(open(sys.argv[1]))['input']['capacities']; n = len(c)
def prof(p):
    B = [0]*(n+1)
    for g in p: B[max(g)] += 1
    out = [0]*n; s = 0
    for t in range(n-1, -1, -1): s += B[t]; out[t] = s
    return out
a, b = (prof(json.load(open(f))) for f in sys.argv[2:4])
bk = collections.Counter()
for t in range(n):
    if a[t] != b[t]: bk[t//1000] += b[t]-a[t]
print({k: x for k, x in sorted(bk.items()) if x})
