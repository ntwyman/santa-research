"""Small exact and cross-engine regression for the new pruning rule."""
import os
from pathlib import Path
import random
import subprocess
import sys

sys.path.insert(0, str(Path("research/A2b").resolve()))
from search import dp
from test import make
sys.path.insert(0, str(Path("tools/oracle").resolve()))
from exact import solve


def main():
    rng = random.Random(905)
    blocks = [[45,45,10], [30,30,40], [25]*4, [10,20,25,45], [40,30,20,10],
              [45,40,5,10], [45,45]+[2]*5]
    for _ in range(120):
        sizes, old = make(rng,rng.choices(blocks[:6],k=3),0)
        weights = [x for x in sizes if x]
        local = []
        for group in old:
            local.append([sum(bool(x) for x in sizes[:i]) for i in group])
        v, _ = solve(weights, L=503)
        offset = [[i+500 for i in g] for g in local]
        info, new = dp([0]*500+weights,offset,12,4)
        assert new and info["base"] + info["excess"] == v
    for j in range(120):
        sizes,old=make(rng,rng.choices(blocks,k=rng.randrange(4,12)),1000)
        width,cap = rng.choice([4,8,12]),rng.randint(1,4)
        info,_=dp(sizes, old, width, cap)
        os.replace("/tmp/window","/tmp/fast")
        os.replace("/tmp/ref","/tmp/window")
        other,_=dp(sizes, old, width, cap)
        os.replace("/tmp/window","/tmp/ref")
        os.replace("/tmp/fast","/tmp/window")
        assert info["excess"] == other["excess"], (j,info,other)
    print("120 oracle and 120 differential cases passed")


if __name__ == "__main__":
    main()
