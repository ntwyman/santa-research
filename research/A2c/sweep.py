"""Checkpoint exact conditional searches on the pinned A2b incumbent."""
import argparse
from bisect import bisect_left
import csv
import hashlib
import json
from pathlib import Path
import resource
import sys
import time

from rank import inputs, profile, ranking
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "A2b"))
from search import cost, dp
from head import head

OUT = Path("/out")
FIELDS = ("run engine rank block a b lo hi groups items D E old new gain status "
          "base states peak cpu_s wall_s patch_sha256").split()


def cpu():
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+child.ru_utime+child.ru_stime


def solve(name, engine, task, sizes, groups, leaders):
    rank, block, a, b, d, e = task
    tic, start = time.monotonic(), cpu()
    lo, hi = bisect_left(leaders, a), bisect_left(leaders, b)
    old = groups[lo:hi]
    assert old and 0 <= a < b <= len(sizes)
    if a == 0:
        info, new = head(sizes, old, d, e)
    else:
        info, new = dp(sizes, old, d, e)
    value = cost(old)
    proposed = value if new is None else cost(new)
    assert info["old"] == value and proposed <= value
    tag = "fallback" if new is None else "tie"
    digest = ""
    if proposed < value:
        assert sorted(sum(old, [])) == sorted(sum(new, []))
        assert all(sum(sizes[x] for x in g) <= 100 for g in new)
        tag = "gain"
        raw = (json.dumps(new, separators=(",", ":"))+"\n").encode()
        digest = hashlib.sha256(raw).hexdigest()
        (OUT/(digest+".json")).write_bytes(raw)
    return dict(zip(FIELDS, [name,engine,rank,block,a,b,lo,hi,len(old),sum(map(len,old)),d,e,
                    value,proposed,value-proposed,tag,info["base"],info["states"],info["peak"],
                    f"{cpu()-start:.6f}",f"{time.monotonic()-tic:.6f}",digest], strict=True))


def tasks(specs, ranks):
    for spec in specs:
        mode, first, last, stride, left, right, d, e = spec.split(",")
        for rank in range(int(first), int(last)+1, int(stride)):
            block, peak_at = ranks[rank]
            anchor = {"peak": peak_at, "block": block}[mode]
            a, b = max(0,anchor-int(left)), min(300000,anchor+int(right))
            if a < 1000:
                a, b = 0, max(1000, b)
            yield rank, block, a, b, (9 if a == 0 else int(d)), (2 if a == 0 else int(e))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run")
    parser.add_argument("engine")
    parser.add_argument("spec", nargs="+", help="mode,first,last,stride,left,right,D,E")
    parser.add_argument("--seconds", type=float, default=225)
    args = parser.parse_args()
    start = time.monotonic()
    s, g = inputs()
    leaders = list(map(max,g))
    ranks = {v[0]:(k,v[3]) for k,v in ranking(profile(s,g)).items()}
    path = OUT/(args.run+".csv")
    entries = list(tasks(args.spec, ranks))
    done = []
    if path.exists():
        with path.open() as f:
            for row in csv.DictReader(f):
                assert row["engine"] == args.engine
                done.append(tuple(int(row[k]) for k in ("rank","block","a","b","D","E")))
    assert done == entries[:len(done)]
    with path.open("a") as out:
        writer = csv.DictWriter(out, FIELDS, lineterminator="\n")
        if not done:
            writer.writeheader()
        for i, task in enumerate(entries[len(done):], len(done)+1):
            if time.monotonic()-start > args.seconds:
                break
            row = solve(args.run,args.engine,task,s,g,leaders)
            writer.writerow(row)
            out.flush()
            if row['gain'] or i%10 == 0 or len(entries) <= 10 or i == len(entries):
                print(args.run, i, "/", len(entries), task, row['status'], row['gain'],
                      row['states'], row['cpu_s'], flush=True)


if __name__ == "__main__":
    main()
