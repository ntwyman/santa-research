"""Independent plan checker for arbitrary instances (A4b).
Usage: python3 -I check_any.py INPUT PLAN W L
INPUT: text 'n\\n sizes...\\n' (A2g format) or a JSON list of sizes.
PLAN : JSON list of groups of zero-based indices.
Checks strict int types, nonempty groups, range, uniqueness, full coverage,
capacity W; prints JSON with the exact objective sum(L+1+max G), the volume
bound and the peak incumbent excess b. Exit status 1 on any violation."""
import json, sys

def load_sizes(path):
    raw = open(path).read()
    if raw.lstrip().startswith('['):
        sizes = json.loads(raw)
    else:
        tok = raw.split()
        n = int(tok[0]); sizes = [int(x) for x in tok[1:]]
        assert len(sizes) == n, "length mismatch"
    for x in sizes:
        assert type(x) is int and x > 0, "sizes must be positive ints"
    return sizes

def check(sizes, groups, W, L):
    n = len(sizes)
    assert type(groups) is list and groups, "plan must be a nonempty list"
    seen = bytearray(n)
    cost = 0
    heads = [0] * (n + 1)
    for g in groups:
        assert type(g) is list and g, "empty or non-list group"
        tot = 0
        for i in g:
            assert type(i) is int and 0 <= i < n, f"bad index {i!r}"
            assert not seen[i], f"duplicate index {i}"
            seen[i] = 1
            tot += sizes[i]
        assert tot <= W, f"capacity exceeded: {tot} > {W}"
        m = max(g)
        cost += L + 1 + m
        heads[m] += 1
    assert all(seen), "missing indices"
    # volume bound and incumbent excess profile
    vol = 0; mass = 0; cnt = 0; maxb = 0; V0 = 0
    for i in range(n - 1, -1, -1):
        mass += sizes[i]; cnt += heads[i]
        V = -(-mass // W)
        vol += V; maxb = max(maxb, cnt - V); V0 = V
    vol += L * V0
    return dict(n=n, W=W, L=L, groups=len(groups), cost=cost, volume_lb=vol,
                above_volume=cost - vol, max_b=maxb)

if __name__ == "__main__":
    inp, plan, W, L = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    try:
        r = check(load_sizes(inp), json.load(open(plan)), W, L)
    except AssertionError as ex:
        print(json.dumps({"valid": False, "error": str(ex)})); sys.exit(1)
    r["valid"] = True
    print(json.dumps(r))
