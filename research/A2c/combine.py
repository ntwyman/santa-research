"""Check all checkpoint records and choose a maximum-saving disjoint subset."""
from bisect import bisect_left, bisect_right
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

from rank import inputs, profile, ranking

OUT = Path("/out")


def select(rows):
    options = sorted((int(r["hi"]), int(r["lo"]), i, int(r["gain"]))
                     for i,r in enumerate(rows) if int(r["gain"])>0)
    ends = [hi for hi, *_ in options]
    best = [(0, [])]
    for hi, lo, i, gain in options:
        value, chosen = best[bisect_right(ends, lo)]
        best.append((value+gain, chosen+[i]) if value+gain > best[-1][0] else best[-1])
    return best[-1]


def cost(groups):
    return sum(max(g)+4 for g in groups)


def main(names):
    sizes, groups = inputs()
    assert cost(groups)==10245623436
    leaders = list(map(max,groups))
    ranks = ranking(profile(sizes,groups))
    records = []
    for name in names:
        with (OUT/(name+".csv")).open() as f:
            rows = list(csv.DictReader(f))
        assert rows and all(r["run"]==name for r in rows)
        records.extend(rows)
    for r in records:
        a,b,lo,hi,old,new,gain,block = (int(r[k]) for k in ("a","b","lo","hi","old","new","gain","block"))
        assert lo == bisect_left(leaders, a) and hi == bisect_left(leaders, b)
        assert ranks[block][0]==int(r["rank"])
        assert int(r["items"])==sum(map(len,groups[lo:hi]))
        assert hi-lo==int(r["groups"])
        assert cost(groups[lo:hi])==old and old-new==gain>=0
        assert r["status"] in ("tie","fallback","gain")
        assert (gain>0)==(r["status"]=="gain")==bool(r["patch_sha256"])
        if gain:
            raw = (OUT/(r["patch_sha256"]+".json")).read_bytes()
            assert sha256(raw).hexdigest()==r["patch_sha256"]
            patch = json.loads(raw)
            assert cost(patch)==new
            assert sorted(i for g in patch for i in g)==sorted(i for g in groups[lo:hi] for i in g)
            assert all(sum(sizes[i] for i in g)<=100 for g in patch)
    saving, kept = select(records)
    last = 0
    candidate = []
    for i in kept:
        r=records[i]
        lo,hi = int(r["lo"]),int(r["hi"])
        assert lo>=last
        candidate.extend(groups[last:lo])
        candidate.extend(json.loads((OUT/(r["patch_sha256"]+".json")).read_bytes()))
        last=hi
        print("use",r["run"],r["rank"],r["a"],r["b"],r["gain"])
    candidate.extend(groups[last:])
    assert cost(candidate) == cost(groups)-saving
    if saving:
        (OUT/"a2c.json").write_text(json.dumps(candidate,separators=(",",":"))+"\n")
    with (OUT/"sweep.csv").open("w") as f:
        out=csv.DictWriter(f,list(records[0])+["selected"],lineterminator="\n")
        out.writeheader()
        for i,r in enumerate(records):
            out.writerow(dict(r, selected=int(i in kept)))
    print("windows",len(records),"gain",saving,"groups",len(candidate),"cost",cost(candidate))


if __name__=="__main__":
    main(sys.argv[1:])
