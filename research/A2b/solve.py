"""Generate reproducible window replacements and assemble only strict gains."""
import json
from pathlib import Path
import sys

from search import cost, dp, load, window
from head import head

OUT = Path("/out")


def solve(spec, sizes, groups):
    a,b,width,cap = map(int, spec.split(","))
    lo,hi = window(groups, a, b)
    old = groups[lo:hi]
    info, new = (head if not a else dp)(sizes, old, width, cap)
    gain = cost(old)-cost(new) if new is not None else None
    info.update(a=a, b=b, lo=lo, hi=hi, gain=gain)
    if new is not None:
        info.update(new=cost(new), new_count=len(new))
    path = OUT/(spec+".json")
    path.write_text(json.dumps(dict(info=info, groups=new), separators=(",", ":")))
    print(json.dumps(info), flush=True)


def assemble(specs, sizes, groups):
    records = [json.loads((OUT/(s+".json")).read_bytes()) for s in specs]
    updated = []
    last = 0
    gain = 0
    for row in sorted(records, key=lambda z: z["info"]["lo"]):
        info, new = row["info"], row["groups"]
        lo,hi = window(groups, info["a"], info["b"])
        assert last <= lo < hi and (lo,hi) == (info["lo"],info["hi"])
        assert sorted(sum(groups[lo:hi], [])) == sorted(sum(new, []))
        assert all(sum(sizes[i] for i in g) <= 100 for g in new)
        delta = cost(groups[lo:hi])-cost(new)
        assert delta == info["gain"] and delta > 0
        gain += delta
        updated.extend(groups[last:lo])
        updated.extend(new)
        last = hi
    updated.extend(groups[last:])
    assert cost(updated)+gain == cost(groups) == 10245623476
    print("saving", gain, "total", cost(updated), "groups", len(updated))
    (OUT/"a2b.json").write_text(json.dumps(updated, separators=(",", ":"))+"\n")


if __name__ == "__main__":
    sizes, groups = load()
    if sys.argv[1] == "assemble":
        assemble(sys.argv[2:], sizes, groups)
    else:
        for spec in sys.argv[1:]:
            solve(spec, sizes, groups)
