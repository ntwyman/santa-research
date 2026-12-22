"""Exact small ordered partitions. Python integers throughout. See start_here §2."""

from functools import cache


def _validate(sizes, W, L):
    for x in (W, L, *sizes):
        if type(x) is not int or x < 0:
            raise ValueError("sizes, capacity and charge must be nonnegative integers")
    if any(x > W for x in sizes):
        raise ValueError("infeasible item larger than capacity")


def score(sizes, groups, W=100, L=3):
    """Check a local witness and return its cost. For original indices add offset to L."""
    _validate(sizes, W, L)
    remaining = set(range(len(sizes)))
    total = 0
    for group in groups:
        if not group:
            raise ValueError("empty group")
        for index in group:
            if type(index) is not int or index not in remaining:
                raise ValueError("bad or duplicate index")
            remaining.remove(index)
        if sum(sizes[i] for i in group) > W:
            raise ValueError("capacity exceeded")
        total += L + 1 + max(group)
    if remaining:
        raise ValueError("missing indices")
    return total


def solve(sizes, W=100, L=3):
    """Return (optimum, partition in local indices) by anchored subset DP."""
    sizes = tuple(sizes)
    _validate(sizes, W, L)
    full = (1 << len(sizes)) - 1

    @cache
    def weight(mask):
        if not mask:
            return 0
        top = mask.bit_length() - 1
        return sizes[top] + weight(mask ^ (1 << top))

    # At each step retain the rest mask as a backpointer.
    @cache
    def best(mask):
        if not mask:
            return 0, 0
        charge = L + mask.bit_length()
        if weight(mask) <= W:
            return charge, 0
        leader = 1 << (mask.bit_length() - 1)
        rest = mask ^ leader
        answer = charge + best(rest)[0], rest
        companions = rest
        while companions:
            if weight(leader | companions) <= W:
                tail = rest ^ companions
                answer = min(answer, (charge + best(tail)[0], tail))
            companions = (companions - 1) & rest
        return answer

    value = best(full)[0]
    groups = []
    mask = full
    while mask:
        tail = best(mask)[1]
        groups.append([i for i in range(len(sizes)) if (mask ^ tail) & (1 << i)])
        mask = tail
    best.cache_clear()
    weight.cache_clear()
    if score(sizes, groups, W, L) != value:
        raise ArithmeticError("inconsistent DP witness")
    return value, groups


def enumerate_optimum(sizes, W=100, L=3):
    """Tiny independent check. Grow blocks left-to-right in order of first use."""
    sizes = tuple(sizes)
    _validate(sizes, W, L)
    blocks = []
    least = None

    def visit(i):
        nonlocal least
        if i == len(sizes):
            cost = sum(L + 1 + block[-1] for block in blocks)
            if least is None or cost < least:
                least = cost
            return
        for block in blocks:
            if sizes[i] + sum(sizes[j] for j in block) <= W:
                block.append(i)
                visit(i + 1)
                block.pop()
        blocks.append([i])
        visit(i + 1)
        blocks.pop()

    visit(0)
    return least
