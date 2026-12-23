"""Real-scale positive control: slice [a,b) around a v14->UB change region (changed groups wholly inside).
F(v14|slice) - F(ub|slice) = known gain, so a sound engine must report <= -gain for U = v14|slice.
Usage: control.py ENGINE A LIMIT a b gain [offset]  (offset default a; 0 = renumbered objective, gain unchanged
when the changed group sets have equal size)"""
import json, os, subprocess, sys, time, resource
eng, A, lim, a, b, gain = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
off = int(sys.argv[7]) if len(sys.argv) > 7 else a
c = json.load(open('data/santas_list_capacities.json'))['input']['capacities']
def lead(plan):
    L = [0]*(b-a)
    for g in plan:
        h = [i for i in g if a <= i < b]
        if h: L[max(h)-a] = 1
    return L
for name in ('data/santa_v14.json', 'data/ub_a2b.json'):
    L = lead(json.load(open(name)))
    raw = f"1\n{b-a} {A}\n{' '.join(map(str, c[a:b]))}\n{' '.join(map(str, L))}\n"
    t = time.time()
    o = subprocess.run([eng], input=raw, capture_output=True, text=True, env=dict(os.environ, LIMIT=lim, OFFSET=str(off)))
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    FU = sum(i+off+4 for i, x in enumerate(L) if x)
    print(f"slice [{a},{b}) off={off} U={name} F(U)={FU} A={A} LIMIT={lim} -> {o.stdout.strip()} rc={o.returncode} wall={time.time()-t:.1f} cumcpu={r.ru_utime+r.ru_stime:.1f}"
          + (f"  REQUIRED <= {-gain}" if 'v14' in name else "  (UB: required <= 0)"), flush=True)
