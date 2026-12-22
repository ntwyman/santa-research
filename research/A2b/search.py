"""Repartition all v14 groups with a maximum in a half-open interval."""

import bisect
import json
from pathlib import Path
import subprocess
import sys
import time

DATA = Path("data/santas_list_capacities.json")
V14 = Path("data/santa_v14.json")
TARGETS = (111000, 59000, 125000, 46000, 202000)


def load():
    return (json.loads(DATA.read_bytes())["input"]["capacities"],
            sorted(json.loads(V14.read_bytes()), key=max))


def cost(groups):
    return sum(max(g)+4 for g in groups)


def packets(sizes, old):
    members = sorted((x for group in old for x in group), reverse=True)
    twos = [x for x in members if sizes[x] == 2]
    assert len(twos) % 5 == 0
    atoms = [[x] for x in members if sizes[x] != 2]
    atoms.extend(twos[j:j+5] for j in range(0, len(twos), 5))
    atoms.sort(reverse=True)
    return atoms


def dp(sizes, old, width, cap, relaxed=False, saving=0):
    assert all(sum(sizes[x] for x in g) == 100 for g in old)
    atoms = packets(sizes, old)
    mass = base = 0
    inputs = []
    for atom in atoms:
        weight = sum(sizes[x] for x in atom)
        assert weight % 5 == 0
        if (mass+99)//100 < (mass+weight+99)//100:
            base += atom[0]+4
        inputs.append((atom[0], weight//5))
        mass += weight
    limit = cost(old)-base-saving
    assert limit >= 0
    data = f"{len(atoms)} {width} {cap} {int(relaxed)} {limit}\n"
    data += "".join(f"{i} {x}\n" for i, x in inputs)
    start = time.monotonic()
    out = subprocess.check_output(["/tmp/window"], input=data, text=True)
    v, peak, states, excess, *actions = map(int, out.split())
    assert v == base
    info = dict(width=width, cap=cap, relaxed=relaxed, saving=saving, old=cost(old), base=base,
                excess=excess, states=states, peak=peak, count=len(old),
                items=sum(map(len, old)), seconds=round(time.monotonic()-start, 4))
    if excess < 0:
        return info, None
    assert 0 <= excess <= limit
    if relaxed:
        return info, None
    groups, room = [], []
    for atom, (_, units), before in zip(atoms, inputs, actions, strict=True):
        if not before:
            j = len(groups)
            groups.append([])
            room.append(20)
        else:
            j = room.index(before)
        groups[j].extend(atom)
        room[j] -= units
    assert len(groups) == len(old) and not any(room)
    assert cost(groups) == base+excess
    assert sorted(sum(old, [])) == sorted(sum(groups, []))
    return info, sorted(groups, key=max)


def window(groups, a, b):
    leaders = list(map(max, groups))
    return bisect.bisect_left(leaders, a), bisect.bisect_left(leaders, b)


def trial(sizes, groups, a, b, width, cap, lower, saving=0):
    lo, hi = window(groups, a, b)
    info, new = dp(sizes, groups[lo:hi], width, cap, lower, saving)
    info.update(a=a, b=b, lo=lo, hi=hi)
    print(json.dumps(info), flush=True)
    return info, new


if __name__ == "__main__":
    sizes, groups = load()
    for args in sys.argv[1:]:
        trial(sizes, groups, *map(int, args.split(",")))
