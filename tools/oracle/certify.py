"""Prove a supplied witness optimal on some easy longer instances, or raise."""

from exact import score


def certify(sizes, groups, W=100, L=3):
    """Exhaust all *strictly cheaper* alternatives. Return the checked objective.

    Store a sorted tuple of remaining capacities, INCLUDING full groups. The
    depth fixes the unprocessed prefix, so minimum partial cost per tuple is
    sufficient. Use original units. No reservation, trim or aggregate states.
    """
    upper = score(sizes, groups, W, L)
    mass = heavy = 0
    floors = [0] * len(sizes)
    for i in reversed(range(len(sizes))):
        mass += sizes[i]
        heavy += 2 * sizes[i] > W
        floors[i] = max(1, heavy, (mass + W - 1) // W if W else 1)
    # Remaining contribution from indices strictly below i; B_0 has weight L+1.
    pending = sum(floors) + L * (floors[0] if floors else 0)
    states = {(): 0}
    for i in reversed(range(len(sizes))):
        unit = 1 if i else L + 1
        pending -= floors[i] * unit
        after = {}
        x = sizes[i]
        for rooms, paid in states.items():
            def offer(new):
                cost = paid + unit * len(new)
                if cost + pending < upper:
                    key = tuple(sorted(new))
                    if cost < after.get(key, upper):
                        after[key] = cost

            offer(rooms + (W - x,))
            for j, room in enumerate(rooms):
                if room >= x and (not j or rooms[j - 1] != room):
                    offer(rooms[:j] + (room - x,) + rooms[j + 1:])
        states = after
        if not states:
            return upper
    if states:
        if min(states.values()) < upper:
            raise ValueError(f"cheaper plan exists: {min(states.values())} < {upper}")
    return upper
