# A2d · Moving and removing the 1k boundaries

[Pre-test plan](plan.md) · [Results, CPU and reproduction](../../experiments/E-A2d/README.md)

**Conditional local optimality on the listed grids.** Every shifted 1k
window at its final limits and every 2k window in both orientations
matched the accepted cost. No strict improvement was available in any
of these scans. The independent checker confirmed the unchanged
**10,245,623,436-minute UB**. Observed savings per CPU-minute were zero
at both scales. No new candidate was emitted.

The two zero-gain scales trigger the predeclared stop. The 4k grids
and optional peak-centered trials were skipped. The result leaves open
changes across more than two adjoining blocks, non-full repartitions
of a full window, different permitted histories and exchanges involving
frozen groups. It supplies no global lower bound. A different follow-up
would allow spare capacity to move between the head and a distant full
block while explicitly accounting for the cost of all changed maxima.

## What each window tests

Sort the pinned [A2b plan](../../data/ub_a2b.json) by maximum original
item index. For [a,b), free every group whose maximum lies in the interval,
including members below a. Reassign just those items. Every other group
is frozen. A group costs its **original maximum index plus four**, with
no requirement that the new maximum remain inside the interval.

The half-shifted 1k grid runs from [0,500) through [299500,300000).
The aligned and half-shifted 2k grids together enumerate all 299 unions
of two adjacent A2c blocks, plus the two single blocks at the ends.
Each orientation partitions the original groups exactly once. Distinct
orientations may overlap. [assemble.py](assemble.py) checks endpoints,
ranks, membership counts and prices. It verifies any positive patch
against the exact original members and capacity, then maximizes total
savings over disjoint original group ranks using A2c's interval selection.
Only the A2b rows enter that selection.

* Full groups use the [A2b packet scan](../A2b/README.md#conditional-optimality-argument)
  with fixed group count and zero spare capacity at the end. Pack five
  twos at a time in descending order, charging at the largest index of
  each packet. Limit the simultaneous positive residual slots D to 12 at
  1k and 15 at 2k. Limit excess groups E above running packet volume to 4.
* Use A2b's head scan with size-5 and size-10 reservations for any window
  with spare capacity, D=9 and E=2. On the shifted 1k grid, [0,500) has
  61 units of spare capacity and [500,1500) has one. The first window of
  each 2k grid has all 62 units. This scan uses actual item volume.
* The incumbent is always a fallback. A tie means a traced scan matched
  its charge. At D=12 the 1k windows starting at 139500 and 270500
  returned no scan at or below budget. Rechecking each at D=15, E=4
  produced a tie. The initial trials and both retries are recorded.

## Pruning and controls

We keep the [A2c forward search and lower estimate](../A2c/README.md#exactness-of-the-extra-pruning).
The [five-slot variant](build.sh) delays coalescence in the estimate
until a sixth slot appears. This merges the two smallest remaining
capacities. A merged slot can accept all future contents of both slots,
preserving the lower-estimate argument. The excess levels, integer
distance charges, terminal condition, physical D and E, dominance and
traceback are unchanged. No merged slot is used in a proposed plan.

The original estimator ran the shifted 1k grid, its retries and the
first 28 aligned and 13 shifted 2k windows. The five-slot variant ran
the remaining 2k windows after matching 120 small exact optima and 120
comparisons to A2b (seed 905). Each engine first recovered all six known
v14 gains on their original windows using the larger-grid settings.
Per-window CPU summed over those controls was 124.30 seconds with the
original estimate and 63.22 with five slots. These are paired timings.
The whole-grid means mix engines and locations, so they describe this
sweep and do not isolate the effect of width.

## Do the new boundaries split known changes?

[supports.py](supports.py) connects a group of v14 to a group of A2b
whenever they share an item. Each connected component contains exactly
the same members on both sides. It can be exchanged independently under
the original capacity constraint. Six components have nonzero savings.
All other components have equal prices on the two sides.

| v14 group maxima, inclusive | Old groups | Saving | Aligned 1k | Shifted 1k | Aligned 2k | Shifted 2k |
|---|---:|---:|:---:|:---:|:---:|:---:|
| 425–738 | 56 | 3 | fits | split | fits | fits |
| 46493–46627 | 26 | 4 | fits | split | fits | fits |
| 59689–59814 | 30 | 6 | fits | fits | fits | fits |
| 111923–112014 | 24 | 16 | split | fits | split | fits |
| 125925–126009 | 25 | 8 | split | fits | split | fits |
| 202530–202664 | 40 | 3 | fits | fits | fits | fits |

Here “fits” means that **one window frees all the old groups of the
component**. It makes no claim about the D/E needed for the resulting
packet or reservation history. This is retrospective geometry using only
the two repository plans. The separate positive controls use the actual
A2b trial windows on v14, including their padding. All 40 minutes of
savings were already in the incumbent.
