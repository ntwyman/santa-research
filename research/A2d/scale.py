"""Checkpoint one orientation against immutable UB groups, or v14 controls."""
import argparse
from bisect import bisect_left
import csv
import hashlib
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"A2c"))
from rank import inputs, UB, V14
from sweep import OUT, cpu, head, dp, cost

FIELDS = ("phase engine width a b lo hi groups items slack D E old new gain status "
          "base states peak cpu_s wall_s patch_sha256").split()
CONTROLS = json.loads(Path("experiments/E-A2b-window/audit.json").read_bytes())["changes"]


def grid(n, width, shift):
    cuts = [0, *range(width//2 if shift else width, n, width), n]
    return list(zip(cuts, cuts[1:]))


def solve(phase, engine, width, a, b, d, e, s, g, leaders):
    start, tic = cpu(), time.monotonic()
    lo, hi = bisect_left(leaders, a), bisect_left(leaders, b)
    old = g[lo:hi]
    items = [i for group in old for i in group]
    slack = len(old)*100-sum(s[i] for i in items)
    if slack:
        d, e = 9, 2
        info, new = head(s,old,d,e)
    else:
        info, new = dp(s,old,d,e)
    v = cost(old)
    w = v if new is None else cost(new)
    tag = "fallback" if new is None else "tie"
    digest = ""
    if w < v:
        tag = "gain"
        assert sorted(items)==sorted(i for group in new for i in group)
        assert all(sum(s[i] for i in group)<=100 for group in new)
        raw = (json.dumps(new,separators=(",",":"))+"\n").encode()
        digest = hashlib.sha256(raw).hexdigest()
        (OUT/(digest+".json")).write_bytes(raw)
    assert 0 < w <= v == info["old"]
    return dict(zip(FIELDS, [phase,engine,width,a,b,lo,hi,len(old),len(items),slack,d,e,
                   v,w,v-w,tag,info["base"],info["states"],info["peak"],
                   f"{cpu()-start:.6f}",f"{time.monotonic()-tic:.6f}",digest], strict=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["controls", "shift1", "aligned2", "shift2",
                                        "aligned4", "shift4"])
    parser.add_argument("--engine",default="a2c",choices=("a2c","five"))
    parser.add_argument("--seconds",type=float,default=165)
    parser.add_argument("--start",type=int,default=0)
    parser.add_argument("--stop",type=int,help="exclusive task index for replaying a prefix")
    parser.add_argument("--stride",type=int,default=1)
    parser.add_argument("--only",type=int,nargs="+")
    parser.add_argument("--label")
    parser.add_argument("--rooms",type=int)
    args = parser.parse_args()
    begin = time.monotonic()
    controls = args.phase=="controls"
    s,g=inputs(V14 if controls else UB)
    leaders=list(map(max,g))
    if controls:
        width=1400
        tasks=[tuple(c["window"]) for c in CONTROLS]
    else:
        width=1000*int(args.phase[-1])
        tasks=grid(len(s),width,args.phase.startswith("shift"))
    if args.only is not None:
        tasks=[t for t in tasks if t[0] in args.only]
        assert len(tasks)==len(args.only)
    tasks=tasks[args.start:args.stop:args.stride]
    d=args.rooms or (12 if width==1000 else 15)
    path=OUT/((args.label or args.phase)+".csv")
    done=[]
    if path.exists():
        with path.open() as f:
            for r in csv.DictReader(f):
                assert r["phase"]==args.phase
                assert int(r["D"])==(9 if int(r["slack"]) else d)
                done.append((int(r["a"]),int(r["b"])))
    assert done == tasks[:len(done)]
    with path.open("a") as f:
        out=csv.DictWriter(f,FIELDS,lineterminator="\n")
        if not done:
            out.writeheader()
        for j,(a,b) in enumerate(tasks[len(done):],len(done)+1):
            if time.monotonic()-begin>=args.seconds:
                break
            r=solve(args.phase,args.engine,width,a,b,d,4,s,g,leaders)
            out.writerow(r)
            f.flush()
            if r["status"]!="tie" or j%25==0 or j in (1,len(tasks)):
                print(args.phase,j,len(tasks),a,b,r["D"],r["E"],r["status"],r["gain"],r["cpu_s"],flush=True)
            if controls:
                control=next(c for c in CONTROLS if c["window"]==[a,b])
                assert r["old"]==control["old"] and r["gain"]>=control["gain"],r
    print("checkpoint",path,flush=True)


if __name__=="__main__":
    main()
