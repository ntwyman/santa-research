"""Deterministic standalone cases for W=100, L=3. Offsets are metadata only."""

import itertools
import json
from pathlib import Path
import random

SEED = 20261222
DATA = Path(__file__).resolve().parents[2] / "data/santas_list_capacities.json"
OUTSIDE = ((0,), (1,), (3, 97), (51, 49, 2), (99, 1, 0), (33, 34, 33))


def generate():
    rng = random.Random(SEED)
    items = json.loads(DATA.read_bytes())["input"]["capacities"]
    for n in (1, 4, 8, 10, 12, 14):
        yield "prefix", tuple(items[:n]), 0
    for start in (17, 75, 1043, 7777, 151999, 299988):
        yield "slice", tuple(items[start:start + 12]), start

    # A shared bucket must actually overflow at K=1,2,4. Fail if a marker is absent.
    for sizes in [(10,) * 11, (15, 25, 30, 40, 20, 5, 2, 35, 15, 10, 45, 2),
                  (5, 10, 15, 20, 25, 30, 35, 40, 45, 2, 2, 2)]:
        yield "forced", sizes, 0

    # The left and right pieces can share trips even where neither alone can improve.
    for a in (55, 60, 70, 80, 95):
        for m in (2, 3, 5):
            yield "cross", (a,) * m + (100 - a,) * m, 0
            yield "cross", (100 - a,) * m + (a,) * m, 0

    yield "history-trap", (55, 60, 40, 45), 0

    # Small complete ordered product. Includes permutations of tight complements.
    for sizes in itertools.product((2, 45, 55, 95), repeat=4):
        yield "grid", sizes, 0
    for a in (2, *range(5, 101, 5)):
        yield "repeat", (a,) * 12, 0

    # Suffix sums visit 95,97,99,101,103,105; each credit phase matters.
    for m in range(1, 11):
        for end in ((95,), (50, 45), (90,), (55, 40)):
            yield "residue", (2,) * m + end, 0
            yield "residue", end + (2,) * m, 0
    # Tail first hits e=H. One last volume rise at index zero brings e back to H-1.
    for small, count in ((20, 7), (10, 9)):
        yield "exit", (small,) + (55,) * count, 0
    # The eleventh slot merges 20+30, still too small for the twelfth heavy.
    yield "exit", (45, 55, 70, 80) + (55,) * 9, 0
    yield "merge", (45,) + (55,) * 12, 0
    for m in range(11, 15):
        for a in (55, 60, 65, 70, 75, 80, 85, 90, 95):
            yield "heavy", (a,) * m, 0
    for _ in range(20):
        # Eleven live residuals force the slot limit without necessarily hitting H.
        yield "slots", tuple(rng.choices((70, 75, 80, 85, 90, 95), k=13)), 0

    for family, alphabet in [
        ("twos", (2,) * 8 + (5, 10, 45, 90, 95)),
        ("histories", (2, 10, 15, 25, 30, 35, 40, 45, 50, 55, 65)),
        ("mixed", (2, 2, 5, 40, 55, 55, 60, 65, 70, 90, 95, 100)),
    ]:
        for _ in range(50):
            yield family, tuple(rng.choices(alphabet, k=rng.randint(8, 12))), 0


def suite():
    seen = set()
    for family, sizes, offset in generate():
        if sizes not in seen:
            seen.add(sizes)
            yield family, sizes, offset


def split_cases():
    # Enough twos for alternatives with waste differing by 5 at equal credit.
    # All fit beside mandatory heavies. Generate explicit witnesses for certify().
    for tail in [
        (95, 95, 80, 95, 90, 60, 95),
        (95,) * 10,
        (95,) * 8 + (55,) * 7,
        (55, 95, 60, 95, 80, 90) * 3,
        (55,) * 10 + (95,) * 6,
    ]:
        for count in (10, 13, 17, 20, 26, 35, 51):
            if sum((100 - x) // 2 for x in tail) < count:
                continue
            groups = []
            left = count
            for j, x in enumerate(tail):
                take = min(left, (100 - x) // 2)
                groups.append([count + j, *range(left - take, left)])
                left -= take
            yield (2,) * count + tail, groups
