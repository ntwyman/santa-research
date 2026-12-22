"""Weighted exact optimum min_P sum_t sigma_t B_t(P) for tiny instances.

Copy of tools/oracle/exact.py `solve` (A2, sha256 42086d9c...f60a at main 35ec51e) with ONLY the group
charge changed: a group with maximum index h costs nu_h = sum_{t<=h} sigma_t instead of L+1+h.
(Since sum_t sigma_t B_t = sum_groups nu_{max g}.)  With sigma = (L+1,1,...,1), nu_h = L+1+h and this is
the original objective. Python integers throughout; exponential (n <= 14).
Second, independent method `wenumerate` (copy of enumerate_optimum, same change) for n <= 8.
"""
from functools import cache
from itertools import accumulate


def wsolve(sizes, sigma, W=100):
    sizes = tuple(sizes); nu = list(accumulate(sigma))
    assert len(nu) == len(sizes) and all(type(s) is int and s >= 0 for s in sigma)
    assert all(type(x) is int and 0 <= x <= W for x in sizes)
    full = (1 << len(sizes)) - 1

    @cache
    def weight(mask):
        if not mask:
            return 0
        top = mask.bit_length() - 1
        return sizes[top] + weight(mask ^ (1 << top))

    @cache
    def best(mask):
        if not mask:
            return 0
        charge = nu[mask.bit_length() - 1]
        if weight(mask) <= W:
            return charge
        leader = 1 << (mask.bit_length() - 1)
        rest = mask ^ leader
        answer = charge + best(rest)
        companions = rest
        while companions:
            if weight(leader | companions) <= W:
                answer = min(answer, charge + best(rest ^ companions))
            companions = (companions - 1) & rest
        return answer

    return best(full)


def wenumerate(sizes, sigma, W=100):
    sizes = tuple(sizes); nu = list(accumulate(sigma)); blocks = []; least = None

    def visit(i):
        nonlocal least
        if i == len(sizes):
            cost = sum(nu[b[-1]] for b in blocks)
            least = cost if least is None else min(least, cost); return
        for b in blocks:
            if sizes[i] + sum(sizes[j] for j in b) <= W:
                b.append(i); visit(i + 1); b.pop()
        blocks.append([i]); visit(i + 1); blocks.pop()

    visit(0)
    return least
