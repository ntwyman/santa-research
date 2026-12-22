"""Seeded comparisons with explicit physical assignments at small n."""
import random

from search import cost, dp
from head import head


def brute(sizes, old):
    items = sorted(sum(old, []), reverse=True)
    best = cost(old)
    room = []

    def visit(j, price):
        nonlocal best
        if j == len(items):
            best = min(price, best)
            return
        if price >= best:
            return
        i = items[j]
        for h in range(len(room)):
            if sizes[i] <= room[h]:
                room[h] -= sizes[i]
                visit(j+1, price)
                room[h] += sizes[i]
        room.append(100-sizes[i])
        visit(j+1, price+4+i)
        room.pop()
    visit(0, 0)
    return best


def make(rng, blocks, offset):
    data = [0]*offset
    tagged = [(x,j) for j,b in enumerate(blocks) for x in b]
    rng.shuffle(tagged)
    groups = [[] for _ in blocks]
    for size,j in tagged:
        data.extend([0]*rng.randrange(4))
        groups[j].append(len(data))
        data.append(size)
    return data, groups


def main():
    rng = random.Random(1441)
    full = [[45, 40, 15], [30, 35, 35], [45, 45, 10],
            [45, 45]+[2]*5, [40, 40, 10, 5, 5], [25]*4]
    for _ in range(90):
        blocks = rng.choices(full, k=2)
        data, old = make(rng, blocks, 500)
        opt = brute(data, old)
        _, new = dp(data, old, 15, 5)
        assert cost(new) == opt, (old, new, opt)
        info, _ = dp(data, old, 2, 1, True)
        assert 0 <= info["excess"] <= opt-info["base"]
    for _ in range(140):
        blocks = [[rng.choice((2, 2, 2, 5, 20, 35, 40, 45))]
                  for _ in range(rng.randint(1, 9))]
        data, old = make(rng, blocks, rng.choice((0, 5, 100)))
        opt = brute(data, old)
        _, new = head(data, old, 10, 5)
        assert cost(new) == opt, (old, new, opt)
    print("90 full and 140 spare-capacity windows matched exhaustive assignments")


if __name__ == "__main__":
    main()
