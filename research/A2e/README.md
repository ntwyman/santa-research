# A2e · Can a distant rearrangement save time?

**Proposed matching lower bound.** The unrestricted two-ceiling
relaxation gives **10,245,623,436**, equal to the verified incumbent.
The computation finished with both ceilings and the best retained
difference equal to zero. It used 89 optimistic room merges, with
zero unrepresented transitions. Independent argument review, code
review and full replay are required before promotion. Start with
[the proof and its application](proof.md#two-ceilings-for-unrestricted-pair-purchases)
and [the recorded results](../../experiments/E-A2e/README.md#primary-result-for-review).

The physical scan found **no saving** over `data/ub_a2b.json`. All
68,247 groups can change. Every partition whose running excess cost
never exceeds 12 minutes tied or lost to the incumbent. This includes
unbounded group span and changes to the number of groups. The 32 and
40 minute searches have narrower coverage. They omitted 24 and 95
openings respectively, and the latter also caps early pair purchases.

The controls explain why a negative result at 12 is insufficient.
Five of six known v14 changes require at least 21 minutes of temporary
overspend on the common tight segments, one as much as 37. So the
second test asks what a history **outside** the search can gain if
it comes back in. Its result is an optimistic price, never an
instruction to change the incumbent.

- [Development plan and decisions](plan.md)
- [Argument, including the last-return and two-ceiling proofs](proof.md)
- [All results, controls, resource accounting and replay commands](../../experiments/E-A2e/README.md)

## Guide for review

1. Check the actual-item reservation reduction. In each old group round
   the space for twos to a multiple of five, split it into packets, and
   allocate the ordered twos against packets sorted by old maximum.
   At every cut these packets cover at least as many twos as are needed.
   Suffix counts cannot increase.
2. Check `road.cpp` against the price recurrence. The only relevant
   history at a given cut is excess group count, prepaid twos, positive
   residual rooms and the least price. Exchange an exact fit or look
   up a real coarser key before branching. The physical build uses
   `build.sh`. The relaxation uses `relax.sh`, `seed.h` and the same
   A2b hash table, with an extension for a single large room.
3. For each hypothetical better path consider its **last** entry into
   the computed price ceilings. A single room holding the union of
   the real rooms at this entry, with a price no higher than the true
   one, suffices. Insert all possible such states as the scan proceeds.
   Some may be impossible histories. This is the only reason to allow
   the search to use nonphysical rooms apart from explicit pooling.
4. In `-DSPLIT -DPRESSURE -DTAIL` the number of five-unit reservations
   used so far is either zero or positive. It is recoverable by the
   slack equation and cannot decrease along physical paths. A path
   with positive waste cannot match volume when volume slack is zero.
   Use the less expensive adaptive calculation only on this class.
   In particular a seed with waste divisible by five can stand for
   either zero waste or strictly positive waste. Generate both where
   possible, with their respective prices and rooms.
5. Check the terminal fallback, capacity and excess overflow counts,
   integer range, checkpoint restoration and original-index charges.
   `audit.py` checks the recorded tables and input arithmetic.
   `replay.sh` runs the two-ceiling calculation fresh and `compare.py`
   checks aggregate counts across timing-dependent checkpoint breaks.
   Neither script replaces review of the argument or an independent
   implementation.

## Separate structural checks

The head and remaining suffix of the incumbent separate at index
1173. Under the author argument, neither can improve alone at any
group count. In a different test allow the head and all other groups
to exchange items but prohibit pair buys above the split. This also
excludes an improvement. Combining the necessary conditions, any
cheaper partition would need both a crossing and some group led at or
above 1173 with load 97 or 99. A group meeting one condition might
not meet the other. These checks use only the relevant component
results. They do not depend on the two-ceiling test.
