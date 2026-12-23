# Scope of the two-ceiling argument

This is a transfer argument for review. The new computations and the
extensions below are **author-only**. The [reviewed instance
certificate](../A2e/certificate.md) concerns one particular input.

## What changes with the instance

For positive integer sizes at most W and nonnegative integer L the cost
is the sum of L+1+max(G) over groups. Scan from the last index to
zero. The charge at cut i is the number of groups opened so far, with
weight 1 except for weight L+1 at zero. Use the same weight on excess
over the suffix volume lower bound V = ceil(suffix mass/W).
All price differences and thresholds are integral. No property of
the ordering, randomness, frequency of twos or group count is used.

For H9 assume every size is 2 or a positive multiple of five.
A path has waste w in original units, c prepaid twos and
residual rooms R in units of five. Let e be the number of groups
opened minus V, b the incumbent's corresponding excess, and
s = W V − suffix mass. Then

    5 sum(R) + 2c + w = W e + s.

For W divisible by five, the reservation argument for twos is unchanged.
For t twos in an old group, use floor(t/5) packets of size 10.
Remainders 1 and 2 require another 5 units of capacity, and 3 and
4 require 10. This consumes exactly 5 ceil(2t/5). The old group
has at least that much room after its ordinary items. The proof
in the linked certificate assigns twos to these reservations
without increasing any group maximum.
Use W/5 units on every opening, and W wherever the code computes slack,
waste and seed room. A paid path has w > 0, so it still forces positive
excess whenever s = 0. The two lookaheads project excess down by the
next rise, bounded below by zero (one at a zero-slack cut for a paid
path). Change the charge at zero in **both** recurrences and the actual
scan. They remain nondecreasing in current excess. Exact fill can
delay an opening, since the two sets of future contents fit into W/5
units. Dominance by a stored room sum still preserves waste. Testing
sums only through 19 simply changes which valid comparisons are made.

The coefficient 4 in the pressure update p' = max(0,p+4b-1) is part
of the ceiling policy. It stays 4 when L changes. The essential facts
are that C can rise by at most one, J ≤ C, and J can rise by at most
g (zero or one). A return needs e < b or, on a possible rise, e = b.
Seed prices use the **preceding** class ceiling plus one and the new
charge, taking the smaller preceding ceiling J for a paid destination.
For T = W e + s − 2c, the clean seed requires T a nonnegative multiple
of five and has room T/5. The paid seed requires T positive and has
room floor((T−1)/5). Either seed can carry its real class's remaining
contents. Once the realized ceilings are fixed, the lookaheads can
only remove an inside path if it exits later. Thus the last-return
argument and fallback min(J at zero + 1, stored terminal minimum)
still apply. A poor incumbent can make the calculation intractable
even though none of the algebra needs a small gap.

### Tested implementation envelope

The original engine fixes W=100 and uses 4 plus an optional nonnegative
offset. The [adapter](adapt.py) admits W in {90,95,100,105,110}, resets
the terminal weight to L+1 for 0 ≤ L ≤ 10 and leaves the rest of the
SPLIT policy intact. The primary series uses the original binary build.
All tested sizes fit. With E=14, the sum of all rooms is at most
floor((15·110−1)/5) = 329. At width 23 the smallest two sum to at most
floor(2·329/23) = 28. Newly opened residuals are at most 21. Thus only
the single seed room can require the large-room field (13 bits).
The positive-residual array, marker 31, seed insertion and exact-fit
lookup are safe in these ranges. The pressure array and the counters
use the same bounds as H9 with the new weights. Even allowing b up
to 14 and trial excess up to 15, a charge has magnitude at most
165. With at most 300,000 steps, scores and ceilings fit easily in
signed 64-bit arithmetic. A returned price requires all seeds to
fit, no unrepresented D or E transition, no assertion failure, and
completion through zero. These are properties checked per run.
The physical beam may discard many states because its only output
of interest is a feasible partition, checked separately.

L below zero can invalidate monotonicity or the one-unit argument.
With fractional charges the last-return price increment of 1 needs
a corresponding integral rescaling. Zero-size items need distinct
opening and nonempty-group rules. If W is not divisible by five,
rounding the capacity left by ordinary items **up** to a multiple
of five can exceed it. For example, W=102 permits a size-100 item
and one two in the same group. The size-5 reservation cannot fit.
Bigger capacities may also need wider keys, more seed levels and a
different merge bound. If b is high (e.g. a long stretch of items
just above W/2), a return can require excess beyond E, and the
uncapped clean frontier may grow too large. Neither a failed run
nor an incomplete table gives a terminal bound.

## General positive integer sizes, on paper

The simplest exact reduction takes room quantum q=1. Every item is
ordinary. No credits or pair waste exist, so there is only the clean
class. Merge all free room at a return, and use the pressure lookahead
and the single terminal fallback C at zero + 1. Sorted positive rooms
are now integer partitions of at most W(E+1)−1 units, rather than
about one fifth as many units for q=5. Many more states become
possible. This observation gives correctness, with no runtime guarantee.

For a larger divisor q of W, take multiples of q as ordinary and
consider first just one exceptional size a. Let H=q/gcd(q,a).
Reserve h copies at once in ceil(ha/q) room units, 1 ≤ h ≤ H when
the reservation fits. This wastes q ceil(ha/q)−ha units. For each
old group with t such copies use floor(t/H) full packets and a packet
for the remainder. Together they occupy exactly ceil(ta/q) room
units since Ha is divisible by q. The old remaining capacity is a
multiple of q at least ta. Sorting packets by old maximum and feeding
the copies in descending index order preserves the suffix-count
inequality. There are H credit values. Buy a new packet only when
the copy is uncovered. Waste is nondecreasing. The clean and paid
seed formulas now use q and T = W e + s − a c. For (a,q)=(2,5) the
reviewed engine uses just lengths 2 and 5 because both round a
short remainder to the needed capacity with spare credit allowed.

### Several exceptional sizes

A naive independent rounding per exceptional size is unsound. At
W=100 a 95, a 2 and a 3 fit together, but rounding the 2 and 3
separately to 5 each would reject that group. Instead use **mixed
reservations**. For m exceptional sizes a_j, a packet is a nonzero
vector h of counts. It occupies ceil((a·h)/q) units and incurs the
corresponding rounding waste. It suffices to allow vectors of total
count at most q whose rounded capacity fits one group.

To see sufficiency, within each old group repeatedly take q remaining
exceptional items in any order when that many remain. Among the q+1
partial sums including zero, two coincide modulo q. Remove the
nonempty intervening block as one packet of exactly divisible mass.
When fewer than q items remain, put any remainder in one final packet.
Only this last packet can round up, so total rounded capacity fits.
Keep the old group label on each packet, with its original maximum.

Process exceptional copies in descending index order. Whenever a
credit of the required type exists in an already purchased packet,
consume one. Otherwise buy an unused packet requesting this type
whose old group maximum is as large as possible, and consume the
current copy. This purchase is always possible with maximum at least
the current index i. Indeed, requests of that type in groups with
old maximum at least i cover all its copies seen through i by the old
assignment. All earlier purchased packets had old maximum at least
their purchase index, hence above i by induction. At an uncovered
copy all their requests for this type have been consumed. The count
through i exceeds those consumed requests, so some eligible unused
packet remains. A covered copy already goes to a packet with a
sufficiently high maximum. Thus no group maximum goes up. The order
of activation can differ from old group order, and several packets
can offer outstanding credit for the same type.

The DP stores aggregate credits c_j because the capacity has already
been reserved. On an uncovered type j it tries each fitting packet
with h_j ≥ 1, adding the other credits even when some are already
positive. It may allow leftover terminal credits. The invariant is

    q sum(R) + a·c + w = W e + s.

Waste w never decreases. Use T = W e + s − a·c, a clean seed for
nonnegative multiples of q, and a paid seed with floor((T−1)/q)
room if T is positive. Each preserves its class and can carry the
real continuation. The class tests and price proof require no
reference to the labels of the prepaid items. This is a mathematical
extension only. No executable bounds in this study depend on it.

### Cost of the extension

At most binom(m+q,q)−1 possible packets occur before capacity
screening. Credit vectors need not have small componentwise bounds
like H−1 in the single-type case. Even with an admissible excess
limit E the slack equation allows up to binom(m+M,m) vectors where
M=floor((W(E+1)−1)/min(a_j)). There are also sorted residual multisets
with total at most floor((W(E+1)−1)/q). An upper count is the sum
of integer partition numbers up to that total, or their bounded-length
analogues with slot merging. These are loose product bounds before
dominance and price tests. Enumerating all credits at a return alone
can dominate. Without a safe E cutoff the allowed excess may grow
with n. The paid K limit bounds retained paid states only, leaving
clean states and the cost of candidate generation unbounded by K.

## Prototype check of mixed reservations

[mixed.py](mixed.py) implements a small exact search for the reduction.
It charges the full original cost at each opening, enumerates all
placements and memoizes (position, rooms, outstanding counts). Forbidding
overbooking is safe in this test because the conversion above requests
exactly the available copies of every type. Both q=1 and the stated
mixed quantum matched the independent subset oracle in all 122 cases
(244 comparisons). This exercises the reduction alone, without H9's
last-return relaxation.

The results in [mixed.csv](../../experiments/E-A2g/mixed.csv) include
two constructed inputs and 120 seeded cases with 6 to 10 items. Mixed
packets visited more memo states in 70 of 122 cases. Median ratio of
mixed to q=1 state counts was 1.118. Totals were 40,983 versus 44,724,
so a few substantial reductions change the aggregate direction. Neither
representation consistently wins, even at this scale. The state counts
also omit the cost of generating packet choices.
