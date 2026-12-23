"""A4b: general W/L version of the A4 small-instance tests of cert.cpp against the exact oracle (tools/oracle/exact.py).
Usage (repo root): python3 research/A4/test.py BINARY [NCASES] [SEED]
Checks, for every case and incumbent U (optimal and deliberately suboptimal):
  exact mode (A huge, wide D): reported delta == OPT - F(U)  (all reductions on/off)
  any parameter set with zero drops: reported delta <= OPT - F(U)
  K unlimited: dominance / exact-fill on or off give the same delta."""
import os, random, subprocess, sys, collections
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools", "oracle"))
from exact import solve as _solve, score as _score
CW, CL = 100, 3
def solve(sizes): return _solve(sizes, CW, CL)
def score(sizes, groups): return _score(sizes, groups, CW, CL)

BIN = sys.argv[1]
NC = int(sys.argv[2]) if len(sys.argv) > 2 else 300
rng = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
stats = collections.Counter()

def run(sizes, groups, args):
    args = args + ["--W", str(CW), "--L", str(CL)]
    inp = f"{len(sizes)}\n{' '.join(map(str, sizes))}\n{len(groups)}\n{' '.join(str(max(g)) for g in groups)}\n"
    p = subprocess.run([BIN] + args, input=inp, capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        raise SystemExit(f"FAIL rc={p.returncode} args={args} sizes={sizes} groups={groups}\n{p.stderr}")
    f = dict(kv.split("=", 1) for kv in p.stdout.split()[1:])
    return int(f["min_delta"]), int(f["dropped_E"]) + int(f["dropped_big"]), int(f["merges"]), int(f["cutoffs"])

def clampW(xs):
    return [x if x <= CW else 5 * rng.randint(1, CW // 5) for x in xs]

def gen_sizes_raw():
    n = rng.randint(2, int(os.environ.get("A4_NMAX", "12")))
    kind = rng.choice(["mixed", "twos", "heavy", "tight", "small"])
    if kind == "mixed":
        return [2 if rng.random() < 0.3 else 5 * rng.randint(1, 20) for _ in range(n)]
    if kind == "twos":
        return [2 if rng.random() < 0.7 else rng.choice([45, 50, 90, 95, 100]) for _ in range(n)]
    if kind == "heavy":
        return [2 if rng.random() < 0.2 else 5 * rng.randint(8, 20) for _ in range(n)]
    if kind == "small":
        return [rng.choice([2, 2, 5, 10, 15]) for _ in range(n)]
    out = []  # tight: chunks summing to 100 with twos in fives
    while len(out) < n:
        k = rng.choice([[50, 50], [45, 45, 10], [2] * 5 + [90], [30, 30, 40], [95, 5], [2] * 10 + [80]])
        out += rng.sample(k, len(k))
    return out[:n]

def gen_sizes():
    return clampW(gen_sizes_raw())

def incumbents(sizes, opt_groups):
    n = len(sizes)
    yield "opt", opt_groups
    yield "single", [[i] for i in range(n)]
    order = list(range(n)); rng.shuffle(order)
    groups = []
    for i in order:  # random first fit
        for g in groups:
            if sum(sizes[j] for j in g) + sizes[i] <= CW and rng.random() < 0.8:
                g.append(i); break
        else:
            groups.append([i])
    yield "ff", groups
    big = max(opt_groups, key=len)
    if len(big) > 1:
        rest = [g for g in opt_groups if g is not big]
        k = rng.randint(1, len(big) - 1)
        yield "split", rest + [big[:k], big[k:]]

def rand_params():
    if os.environ.get("A4_FAMILY") == "zero":  # C = 0 at every cut, J may grow every step
        return ["--A", "0", "--cbase", "0", "--ccap", "0", "--cdiv", "1", "--gper", rng.choice(["1", "1", "2"]),
                "--D", "23", "--E", "14", "--K", rng.choice(["1@0", "2@0", "1000000@0"])]
    if rng.random() < 0.5:  # low ceilings, frequent paid growth: stresses seeds, J and f
        p = ["--A", str(rng.choice([0, 0, 1])), "--cbase", str(rng.choice([0, 1])),
             "--ccap", str(rng.choice([0, 1, 2])), "--cdiv", str(rng.choice([1, 2])),
             "--gper", str(rng.choice([1, 1, 2, 3])), "--D", "23", "--E", "14",
             "--K", rng.choice(["1@0", "2@0", "1@5,2@2,1000@0", "1000000@0"])]
        if rng.random() < 0.2: p.append("--nodom")
        return p
    p = ["--A", str(rng.choice([0, 0, 1, 2, 4, 36])), "--cbase", str(rng.choice([0, 1, 2, 5, 18])),
         "--ccap", str(rng.choice([0, 1, 3, 6, 80])), "--cdiv", str(rng.choice([1, 2, 5])),
         "--gper", str(rng.choice([1, 2, 3, 8])), "--D", str(rng.choice([2, 3, 4, 23])),
         "--E", str(rng.choice([1, 2, 3, 14, 30])),
         "--K", rng.choice(["1@0", "2@0", "3@0", "1@6,1000@0", "5@0", "1000000@0"])]
    if rng.random() < 0.3: p.append("--nodom")
    if rng.random() < 0.3: p.append("--noexact")
    return p

EXACT = ["--A", "1000000000", "--D", "40", "--E", "14", "--K", "1000000000@0"]
for case in range(NC):
    CW = rng.choice([10, 15, 20, 30, 45, 50, 60, 90, 95, 100, 105, 110, 120])
    CL = rng.choice([0, 0, 1, 3, 10, 100, 1000])
    stats[f"W{CW}"] += 1
    sizes = gen_sizes()
    opt, og = solve(sizes)
    for name, U in incumbents(sizes, og):
        FU = score(sizes, U)
        gap = opt - FU
        for extra in ([], ["--nodom"], ["--noexact"], ["--nodom", "--noexact"]):
            d, drop, mg, _ = run(sizes, U, EXACT + extra)
            assert drop == 0 and mg == 0
            if d != gap:
                raise SystemExit(f"EXACT MISMATCH {d} != {gap} {extra} sizes={sizes} U={U}")
        stats["exact"] += 1
        d, drop, _, _ = run(sizes, U, [])  # certificate defaults
        assert drop == 0 and d <= gap, (sizes, U, d, gap)
        stats["default_eq" if d == gap else "default_lt"] += 1
        for _ in range(6):
            p = rand_params()
            d, drop, mg, cut = run(sizes, U, p)
            stats["rand_merges"] += mg > 0
            stats["rand_cutoffs"] += cut > 0
            if drop:
                stats["rand_dropped"] += 1
                continue
            if d > gap:
                raise SystemExit(f"OVERESTIMATE {d} > {gap} params={p} sizes={sizes} U={U}")
            stats["rand_ok"] += 1
            stats["rand_eq" if d == gap else "rand_lt"] += 1
            if gap < 0:
                stats["subopt_detected" if d < 0 else "subopt_missed"] += 1
            # differential: with K unlimited the reductions do not change the result
            if "1000000@0" in p and not drop:
                base = [x for x in p if x not in ("--nodom", "--noexact")]
                rs = [run(sizes, U, base + e) for e in ([], ["--nodom"], ["--noexact"])]
                ds = {x[0] for x in rs}
                if any(x[2] for x in rs):  # two-room merges relax; results may differ
                    stats["diff_skipped_merge"] += 1
                elif len(ds) != 1:
                    raise SystemExit(f"DIFFERENTIAL {ds} params={base} sizes={sizes} U={U}")
                stats["diff_ok"] += 1
        stats["incumbents"] += 1
        stats["suboptimal_U"] += gap < 0
    stats["cases"] += 1
print("PASS", dict(stats))
