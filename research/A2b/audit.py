"""Verify the provenance of the edits separately from global feasibility."""
import hashlib
import json
from pathlib import Path


def main():
    v14 = Path("data/santa_v14.json").read_bytes()
    assert hashlib.sha256(v14).hexdigest() == "92bcaac968e045c4e2ddec5e376a47f62c58e578a0965d3275742feb3c656a25"
    sizes = json.loads(Path("data/santas_list_capacities.json").read_bytes())["input"]["capacities"]
    before = sorted(json.loads(v14), key=max)
    after = json.loads(Path("candidates/a2b.json").read_bytes())
    assert len(before) == len(after) == 68247
    intervals = [(0, 1200), (45800, 47200), (58800, 60200), (110800, 112200),
                 (124800, 126200), (201800, 203200)]
    rows = []
    fixed = set(range(len(before)))
    for a,b in intervals:
        ids = [j for j,g in enumerate(before) if a <= max(g) < b]
        fixed.difference_update(ids)
        old = [before[j] for j in ids]
        new = [after[j] for j in ids]
        items = sorted(x for g in old for x in g)
        assert items == sorted(x for g in new for x in g)
        v = sum(4+max(g) for g in old)
        w = sum(4+max(g) for g in new)
        assert w < v
        if a:
            # One additional group forces excess throughout [0, min(items)].
            mass = volume = 0
            for i in reversed(items):
                previous = (mass+99)//100
                mass += sizes[i]
                if (mass+99)//100 > previous:
                    volume += i+4
            assert mass == 100*len(old)
            assert v < volume + min(items) + 4
        rows.append(dict(window=[a,b], group_ranks=[min(ids),max(ids)+1], items=len(items),
                         old=v, new=w, gain=v-w))
    assert all(before[j] == after[j] for j in fixed)
    print(json.dumps(dict(untouched=len(fixed), gain=sum(r["gain"] for r in rows),
                          changes=rows), indent=2))


if __name__ == "__main__":
    main()
