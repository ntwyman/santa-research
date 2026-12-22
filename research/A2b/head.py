from search import cost, load, window
import json
import subprocess
import sys
import time


def head(sizes, old, width, cap):
    seq = sorted((i for group in old for i in group), reverse=True)
    mass = base = 0
    for i in seq:
        if (mass+99)//100 < (mass+sizes[i]+99)//100:
            base += i+4
        mass += sizes[i]
    data = f"{len(seq)} {width} {cap} {cost(old)-base}\n"
    data += "".join(f"{i} {sizes[i]}\n" for i in seq)
    start = time.monotonic()
    out = subprocess.check_output(["/tmp/head"], input=data, text=True)
    v, peak, states, excess, *actions = map(int, out.split())
    assert v == base
    info = dict(width=width, cap=cap, old=cost(old), base=base, excess=excess,
                states=states, peak=peak, count=len(old), items=len(seq),
                seconds=round(time.monotonic()-start, 4))
    if excess < 0:
        return info, None
    groups, rooms = [], []
    credit = 0
    for i, action in zip(seq, actions, strict=True):
        room = action & 31
        if sizes[i] == 2 and credit:
            assert room == 31
            groups[prepaid].append(i)
            credit -= 1
            continue
        if room:
            j = rooms.index(room)
        else:
            j = len(groups)
            groups.append([])
            rooms.append(20)
        groups[j].append(i)
        if sizes[i] == 2:
            credit = 4 if action & 32 else 1
            prepaid = j
            rooms[j] -= 2 if action & 32 else 1
        else:
            rooms[j] -= sizes[i]//5
    assert min(rooms) >= 0 and cost(groups) == base+excess <= cost(old)
    assert sorted(sum(old, [])) == sorted(sum(groups, []))
    assert all(sum(sizes[i] for i in g) <= 100 for g in groups)
    return info, sorted(groups, key=max)


if __name__ == "__main__":
    sizes, groups = load()
    for args in sys.argv[1:]:
        b, width, cap = map(int, args.split(","))
        _, hi = window(groups, 0, b)
        info, new = head(sizes, groups[:hi], width, cap)
        print(b, json.dumps(info), "gain", None if new is None else info["old"]-cost(new), flush=True)
