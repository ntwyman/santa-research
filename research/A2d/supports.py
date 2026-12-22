"""Locate the cost-changing components in the two pinned internal plans."""
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "A2c"))
from rank import inputs, V14
from combine import cost


def owners(groups, sizes):
    result = [-1] * len(sizes)
    for j, group in enumerate(groups):
        assert group and sum(sizes[i] for i in group) <= 100
        for i in group:
            assert 0 <= i < len(sizes) and result[i] == -1
            result[i] = j
    assert -1 not in result
    return result


def components(old, new, sizes):
    before, after = owners(old, sizes), owners(new, sizes)
    seen = set()
    for start in range(len(old)):
        if start in seen:
            continue
        left, right, stack = set(), set(), [start]
        while stack:
            j = stack.pop()
            if j in left:
                continue
            left.add(j)
            for i in old[j]:
                k = after[i]
                if k not in right:
                    right.add(k)
                    stack.extend(before[x] for x in new[k])
        assert left.isdisjoint(seen)
        seen.update(left)
        charge = cost(old[j] for j in left) - cost(new[k] for k in right)
        if charge:
            assert sorted(x for j in left for x in old[j]) == sorted(x for k in right for x in new[k])
            yield charge, len(left), max(old[min(left)]), max(old[max(left)])


def main():
    sizes, old = inputs(V14)
    _, new = inputs()
    changes = json.loads(Path("experiments/E-A2b-window/audit.json").read_bytes())["changes"]
    parts = list(components(old, new, sizes))
    assert sum(c[0] for c in parts) == cost(old) - cost(new) == 40
    grids = [(1000, 0), (1000, 500), (2000, 0), (2000, 1000)]
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("gain groups min_old_max max_old_max aligned1 shift1 aligned2 shift2".split())
    for (gain, count, first, last), c in zip(parts, changes, strict=True):
        assert c["window"][0] <= first <= last < c["window"][1] and gain == c["gain"]
        fits = [int((first - s)//w == (last - s)//w) for w, s in grids]
        writer.writerow([gain, count, first, last, *fits])


if __name__ == "__main__":
    main()
