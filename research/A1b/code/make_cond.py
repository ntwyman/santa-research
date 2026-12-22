"""Conditional instance: free every group of PLAN whose leader (max) is in [A, HI) (HI optional, default n).
All other groups stay frozen (with their unused space). Absent items -> 0.
Writes OUT (n + masked sizes) and prints JSON {low, ulast, U, plan_cost_freed, base, n_groups, n_items, n_below}.
U = plan's cost on the freed groups minus base, i.e. the plan's own value of the DP objective."""
import json, sys
plan, A, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
HI = int(sys.argv[4]) if len(sys.argv) > 4 else 10**9
c = json.load(open('data/santas_list_capacities.json'))['input']['capacities']; n = len(c); L = 3
P = json.load(open(plan)); freed = [g for g in P if A <= max(g) < HI]
items = sorted(i for g in freed for i in g); low = items[0]
m = [0] * n
for i in items: m[i] = c[i]
S = 0; V = [0] * n
for t in range(n - 1, -1, -1): S += m[t]; V[t] = -(-S // 100)
base = (L + low) * V[low] + sum(V[low:])
cost = sum(L + 1 + max(g) for g in freed)
open(out, 'w').write(f"{n}\n" + " ".join(map(str, m)) + "\n")
print(json.dumps(dict(A=A, HI=HI, low=low, ulast=L + 1 + low, U=cost - base, plan_cost_freed=cost, base=base,
                      n_groups=len(freed), n_items=len(items), n_below=sum(i < A for i in items))))
