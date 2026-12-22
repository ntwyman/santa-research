"""Print sum_{t>=a} u_t x_t for a plan at given a's. Usage: partials.py PLAN.json a1 a2 ..."""
import json, sys
c = json.load(open('data/santas_list_capacities.json'))['input']['capacities']
P = json.load(open(sys.argv[1])); n = len(c); op = [0]*n
for g in P: op[max(g)] += 1
B = S = acc = 0; part = {}
want = set(map(int, sys.argv[2:]))
for t in range(n-1, -1, -1):
    S += c[t]; B += op[t]; acc += (B - (-(-S//100))) * (4 if t == 0 else 1)
    if t in want: part[t] = acc
print(json.dumps(part))
