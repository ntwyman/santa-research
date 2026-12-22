# Whole-road searches and last re-entry

This is an author argument for review. The grid output is conditional
optimality evidence. Global lower bounds from the separate relaxation
need independent review of this argument, the implementation and data
replay before promotion. No global optimality is assumed.

## Charges and the physical search

Let U be the fixed, feasible, canonical incumbent. Scan the actual items
from n−1 down to 0. At cut i, after placing item i, write V_i for the
ceiling of suffix volume divided by 100, s_i for 100 V_i minus that
volume, b_i for B_i(U)−V_i and e for our number of opened groups minus
V_i. The rise r_i = V_i−V_{i+1} is 0 or 1. Empty suffix counts are zero.
Let u_0 = 4 and u_i = 1 for i > 0. Accumulate the exact signed difference

    d_n = 0
    d_i = d_{i+1} + u_i (e − b_i).

Summing charges gives d_0 = F(P)−F(U). A conditional question for A ≥ 0
is whether **any partition** has d_0 < 0 and d_i ≤ A everywhere. No
group is frozen. The difference may go arbitrarily far below zero and
may increase again. This condition does not imply a maximum group span,
a limit on the number of changed groups, or the same terminal group count.

### Reservation representation

The capacity is 100. Every ordinary size is a positive multiple of five
at most 100. All other items have size two. Use A2b's physical reservation
scan on *every item*. At an uncovered two buy either a slot of size 5
for a pair, or size 10 for five twos, including this one. Give the next
one or four twos to that reservation before buying another. Leftover
credit at the end is allowed. All reservations and ordinary items go
to real groups, with a new group opened exactly when its first real
member is seen. Thus every physical run expands to a feasible partition.

Conversely, in any feasible P a group with t twos has ordinary items
leaving at least 5 ceil(2t/5) units available. Buy packets of five,
then a pair for a remainder of one or two, or one more packet for a
remainder of three or four. List these reservations in descending order
of original group maximum. Reassign the ordered twos to this list,
using each reservation fully before the next. For each two at i the
reservations in groups with maximum at least i cover the number of
twos seen through i, by the old assignment. Its new group therefore
has original maximum at least i. Unneeded reservations and empty groups
may disappear. No suffix count, hence no d_i, increases. Consequently
it suffices to carry reservation paths, including when testing a band.

### States and minimization

State after a step consists of e, outstanding credit c in 0 through 4
and the sorted multiset R of positive free rooms in units of five.
Write w for the number of size-5 pair reservations bought. Then

    5 sum(R) + 2 c + w = 100 e + s_i.

A covered two reduces credit, an uncovered two consumes 1 or 2 room
units and sets credit, and an ordinary item consumes its size divided
by five. A placement in existing room changes e to e−r on the new step.
An opening changes it to e−r+1. Only nonnegative excess is possible.
For each identical key retain the lowest price. Outstanding credit
already has its destination and uses no further capacity. All choices
of future placements depend only on this state and the unprocessed input.
Even when a different past reaches it, its own reservation will cover
the same number of upcoming twos.

Two further eliminations reuse A2b's [physical scan](../A2b/README.md)
and [dominance code](../A2b/residual.h).

* Within the chosen ordinary or reservation size x, take an exact room
  x when present. In any alternative continuation, put x there and
  transfer that room's later contents (total at most x) to the place
  previously intended for x. A new opening may be postponed or removed.
  Covered twos travel with the corresponding reservations. Future group
  counts can only decrease.
* If another reachable state at equal e and credit and no higher price
  has two rooms replaced by their sum, its one room can take both sets
  of planned future contents. A chain of these dominance steps ends
  because the number of rooms strictly decreases. A merge in this test
  is a lookup of an existing key.

Both replacements preserve an upper restriction on each future d_i.
Room and excess implementation limits are **instrumented**. For a
claim without such limits we require zero dropped transitions in
every block, including when the frontier is resumed. An exact-fill
or dominance choice can be made first because a no-more-expensive
continuation still exists. The zero-drop check then applies to every
remaining transition required by the argument.

When there are width omissions the physical comparison is still valid
for reservation paths with at most D live positive rooms and e ≤ E at
every step. In the exact-room exchange, take the residual of the old
destination after placing x and add it to the residual of the exact
room. The one remaining room has exactly that sum at every future
step. It is live only if at least one of the two would have been live.
If x would have opened a group, open it later only when the first
remaining item assigned to either place arrives. Until then both the
count and number of live rooms can only be smaller. The same sum
argument holds when using a dominating key. Neither replacement raises
e. Include the incumbent as an available fallback in such restricted
comparisons. There is no assertion that arbitrary groupings convert
within these two caps.

### Lower estimate of unavoidable price

For excess e after i the next excess is at least
t = max(0,e−r_{i−1}). Continuing with these smallest possible excesses
lower-bounds the excess at every subsequent step by induction. Store

    h_0(e) = A
    h_i(e) = max(0, u_{i−1}(t−b_{i−1}) + h_{i−1}(t)).

For the physical band, d_i+h_i(e) is a lower bound on the maximum
of current and subsequent d values, with A added only to the terminal
value. Prune when it exceeds A. This enforces the final limit zero and
preserves all improvements staying within the band. Monotonicity in e
also justifies skipping an opening when even the no-opening price
fails. If the minimum surviving final value is zero, U itself attains
the optimum within the stated neighborhood.

## Complementary global relaxation

Use A=0 for this calculation. Let C_n=0 and choose **nonincreasing**
integer ceilings in scan order, C_i ≤ C_{i+1}. They may depend on the
completed computation at that layer. Consider them fixed once the run
has produced them. Then d_i+h_i(e)>C_i excludes every continuation
which stays inside the ceilings, since h lower-bounds a peak and no
later ceiling is higher. The same holds with the weaker prior ceiling
C_{i+1} during generation.

In addition to the empty start, on each step i generate fictitious
states for every e with 0 ≤ e < b_i, and each credit c. Set

    price = C_{i+1} + 1 + u_i (e−b_i)
    room = floor((100 e + s_i − 2 c)/5).

Skip negative room. Use one room of this size, deleting it when zero.
This permits a larger set of continuations because it can receive the
union of all contents destined for the old rooms. The real remaining
room is at most this much by the slack equation and w ≥ 0. The price
uses the **old** ceiling even when the new ceiling decreases. Apply
the same peak test. These states supply no candidate groups.

To see why this covers every feasible price, convert any P to a
no-more-expensive reservation path. If its final d_0 exceeds C_0, the
integer C_0+1 lower-bounds it. Otherwise choose its **last transition**
from d_{i+1}>C_{i+1} to d_i≤C_i, or start at the empty suffix if it was
never outside. On such a transition the charge is strictly negative,
so e < b_i, and the seed just described costs at most d_i. From this
point the real path stays inside every subsequent ceiling. Its future
contents fit the seed. Every minimization and exchange above preserves
a continuation with prices no larger at all later cuts. This statement
uses only the capacity of a possibly fictitious slot, never its origin
or a limit of 100 on its size. Thus the physical placement rules on
the relaxed states preserve a representative. The peak test cannot
eliminate its last representative. This argument does not sum losses
or assume that costs of different intervals are independent.

### Choosing the ceilings

For each generated layer first combine identical states. If more than
K states remain, let p be the (K+1)-st smallest integer score d+h,
counting ties. For the hard cutoff set C_i=p−1, keeping only scores
strictly below p. Otherwise keep the previous ceiling. All generated
scores passed the earlier test so C_i ≤ C_{i+1}. Removing a tied price
class in full ensures every deleted score is strictly above the new
ceiling. With no cutoff the ceiling stays zero. In the diagnostic PRICED
variant the rank is taken among undominated states. The same
score cutoff then applies to all keys. This can retain more than K.

An optional variant keeps C_i=min(C_{i+1},p−1+G) with G≥0.
Pool states of scores p through C_i separately at each e and credit.
Use the minimum price and one slot equal to the maximum total room
in that pool. Its price is at most each member's and its slot can
carry each member's planned contents. The slack equation still holds
for the representative with maximum room, and the price need not
come from that same history. G=0 is the hard cutoff above.

In all adaptive runs the reported final difference is

    min(C_0 + 1, minimum stored final price).

Add this value **once** to F(U) to obtain the proposed global lower
bound. If no final state remains, use C_0+1 alone. An intermediate
minimum, checkpoint price, or best surviving seed is not a global bound.

## Implementation checks

The code tracks levels through 14 and all five credits. Physical slots
fit in five bits. The current relaxed build uses up to 23 such slots
with a marker for the one possible pooled value ≥31 and 13 bits for
its value. A generated large slot can only shrink until the next pool.
Its size is at most floor((1,400+99)/5)=299. Repacking a pool builds
one slot from scratch. The dominance lookup combines only pairs
summing to at most 19. The original hard cutoff pilot used 24 slots
and an eight-bit extension with an assertion on representability.
The actual b_i on U never exceeds four, so room at re-entry is at
most 79 and no additional large slot can arise in that pilot. Every
charge uses signed 64-bit integers. Even the sum of the maximum
possible single-step group counts over 300,003 units of distance is
below 10^11 for a physical plan. For adaptive cutoffs a new score is
at least the previous minimum of prices and ceilings less the
incumbent charge on the step. A cutoff can subtract one more. Seeds
start one above an earlier ceiling before applying the step charge.
This bounds the total possible downward movement by the sum of
incumbent charges plus the number of steps.
The code uses a separate infinity sentinel far above finite prices.

Runs store the entire frontier, ceiling and step number between
batches. The native checkpoint is for the same build and platform.
No trimmed row count or final cost is fed back as an initial state.
The in-repository records are progress and result tables. Reproduction
starts from the empty suffix.

## Full suffix and changing ceilings

At the first positive cut a=1173 with zero free room in U, every
group meeting the suffix lies wholly inside it. Indeed the mass there
equals 100 times its count of touching groups. All these groups are
full. Fix the head and keep this suffix count. Every new suffix group
must be full too. Its number of twos is a multiple of five by reduction
modulo five, so the reservation conversion uses only batches of five.
Any deletion of a whole group in the conversion would leave too little
capacity. In fact all free room and all outstanding credit must vanish
at the last step. The physical code disables pairs and forces e=0 at
the end. It scans actual items. In local coordinates position 0 has
weight a+4. This is the exact original-index objective restricted to
the suffix. The CSV coordinates for this variant are local, so add a
to get road coordinates, also for a nonnegative seed origin.

In a last-return test on this class, the slack identity has w=0. Only
integer room totals are possible, so a return needs 100 e+s−2c
nonnegative and divisible by five. The single-slot continuation and
all pruning arguments still apply. A constant-ceiling test hit its
implementation width limit and is excluded from any bound claim.

The separate pressure test uses predetermined, sometimes rising ceilings.
In increasing local order set

    p_0 = 0,  p_{i+1} = max(0, p_i + 4 b_i − 1)
    C_0 = 0,  C_i = max(A, min(80, 18 + floor(p_i/5)))  for i > 0.

C_n is nonnegative. Its particular shape affects running time and
strength only. Since p_i ≤ p_{i+1}+1, the ceiling can rise by at most
one unit on a scan step. A last re-entry now requires

    C_{i+1} + 1 + u_i (e−b_i) ≤ C_i.

For a rise also try e=b_i. Larger e cannot qualify. Use exactly the
same lower price C_{i+1}+1 plus that step's charge as before. Replace
the zero term inside the peak recurrence at i>0 by A−C_i. At zero
set h_0(0)=A and for positive excess use a prohibitive value. Inductively
d+h_i(e) lower-bounds A plus the maximum future d_j−C_j including
the current cut, with infeasible terminal excess rejected. Hence the
test d+h_i(e)≤A includes every path that will remain within the future
ceilings. The last-return proof needs no other monotonicity assumption.
A zero minimum excludes strict improvements without imposing any
spending limit, subject to the fixed head and full suffix count.

The PRESSURE and MERGE relaxations handle a saturated slot array by merging
the two smallest old slots before inserting a new residual. The sum
can accept all contents of the two sets without affecting future credit.
The width is 23 and total room at most 299 units, so this sum is at
most floor(2·299/23)=26. At most one slot can require the extension
field. Every such merge is counted separately from unrepresented
openings. The ordinary physical runs never pool any rooms.

## Limiting early pairs while freeing the head

For the two-pair mode the scan is again over all actual road positions,
with all group counts possible. Permit at most two pair purchases while
i≥1173. Below 1173 lift this restriction. At an uncovered two credit
is zero. From the slack identity w equals the *previous* volume slack
modulo five, since 100 e is divisible by five. With w≤2 this residue
recovers the exact count before each such purchase. Ordinary placements
and the other reservation type leave w unchanged. The exchange and
dominance rules never change the sequence of reservation choices.
The claim here concerns this explicit construction, since an arbitrary
partition need not have a conversion satisfying the early pair cap.

## Excluding extra suffix groups from a strict improvement

Use the complete K=50,000 run with no omissions, separately from the
full-suffix calculation. The last stored cut before 1173 is j=1459.
There the reported minimum is −1102 and the adaptive ceiling is −1080.
Every earlier ceiling (earlier in scan order) is at least −1080.
The incumbent pays 39 excess units on cuts 1173 through 1458 inclusive.

Suppose a suffix-only partition improves with k≥1 extra groups, holding
the head fixed. Equivalently the candidate suffix and the old head can
be combined into a better plan. Its difference d at cut a=1173 satisfies

    d_a ≤ −(a+3) k − 1 = −1176 k − 1,

since all lower cuts carry exactly k extra groups, with weight four at
zero. Convert just the suffix to a reservation history. Its counts only
decrease. If the count falls to the volume minimum this contradicts
the full-count result. Otherwise use k for the remaining positive
difference. The inequality continues to hold. On every cut from j
down to a we have d ≤ d_a+39 ≤ −1138, by nonnegative candidate excess.

For this contradiction the last-return induction only needs to reach j.
One must still check the future peak test even though the induction
stops early. At cuts down through j, choose the last re-entry before
or at j (or the initial state). From it down to j the path stays within
the computed ceilings. For a test along this stretch, the future
volume-only projection cannot exceed the path's actual relative charge
down to a, in particular on [a,j]. After cut a the projected excess is
at most k. The **very next** step below a has a volume rise because the
suffix has zero volume slack and every item is positive. Subsequently
the projected excess never exceeds k−1. Thus the peak projected price
there is at most

    d_a + 1176 (k−1) ≤ −1177.

This is below every ceiling used before reaching j. Hence no projected
future peak can eliminate the last representative needed through j.
Its price there would be at most −1138, contradicting the recorded
minimum −1102. Fewer than the old 67,978 suffix groups are impossible
by volume. This argument does not add two independent local bounds.
It excludes a specific kind of improving history using the whole-road
frontier and an exact charge for every lower cut.

The larger K=400,000 output supplies a second version with more margin.
Use j=1502, ceiling −293 and minimum −333. Replace 39 by 43, the excess
sum over [1173,1502). Thus d on [1173,1502] would be at most −1134.
The projection below 1173 is unchanged. The contradiction now compares
−1134 with −333. Both recorded minima at j are strictly below the
ceiling plus one, so they are the actual minima of those frontiers.

## Two necessary features of a strict improvement

The separate standalone head [0,1173) has cost 154,103 in U. Use the
physical peak test with A=24, last returns with old ceiling 24, and
terminal target zero. All group counts are allowed. For a better plan
that exits the band, take the last return to price at most 24. From
there the price stays at most 24 and ends strictly negative. The
terminal margin in the peak test is therefore safe. The computed
minimum is zero with no omissions. The head cannot improve by itself.

The suffix costs 10,245,469,333 at its original offset. The full-count
pressure result and extra-group argument exclude any smaller price
for that suffix by itself. If no group crosses a, the two costs add,
even if both parts change arbitrarily. Hence any cheaper plan must have
a group with members on both sides of 1173.

For a different necessary condition, use PRESSURE with A=36 on all
300,000 items. Allow any group count, crossings and head choices,
but permit no pair purchases at i≥1173. In this region w=0.
Keep all and only nonnegative multiples of five for the available
room in a return seed there. Below 1173 either reservation is possible,
and w may be positive. Use the general floor formula there. No group
is frozen. Use h_0(e)=A for all e. The result is zero with no omissions,
so a better plan cannot admit this reservation conversion.

Specifically, a group with t twos can use packets of five only when
its capacity after ordinary items is at least 10 ceil(t/5). This
condition is also sufficient, allowing unused credit. If it fails,
write t=5q+r with 0≤r<5. The capacity after ordinary items is a
multiple of five and at least 2t. Thus r=1 or 2 and that capacity is
exactly 10q+5. The group has real load 95+2r, either 97 or 99.
If no group led at or above 1173 has such a load, assign only
ten-unit packets to those groups and the usual reservations to the
others. In the reassignment by descending old maxima, the ten-unit
packets can cover all twos with index at least 1173. No pair can be
needed there. This proves that some high group in any cheaper plan
has load 97 or 99. It need not be the crossing group.

## Two ceilings for unrestricted pair purchases

SPLIT applies the pressure test on the entire road, with all excesses
allowed at the end. Set h_0(e)=A for every e, and at i>0 use the
recurrence with current term A−C_i. The clean class has w=0. The
paid class has w>0.
Both physical and relaxed paths can change class only from clean to
paid. Exact fill and the dominance test preserve the waste at a step.
The two-smallest merge preserves the sum of rooms. The key and the
layer (e,c) determine w by the slack identity, even in a synthetic
state. There is no pooling across waste classes.

Use the pressure ceiling C for clean states. Paid states have ceiling
J_i ≤ C_i. Start with J_n=C_n. Let g_i be 1 at indices divisible by
8 and 0 elsewhere. The provisional J_i is min(C_i,J_{i+1}+g_i).
The final J_i can be lower. In particular J_0≤0. The pressure peak
test with h works for both classes since C is the larger ceiling at
every cut.

Generate returns for clean paths at price C_{i+1}+1 plus the charge,
with 100e+s_i−2c nonnegative and divisible by five. A paid return
may have a clean or paid predecessor. Use the lower predecessor
ceiling J_{i+1}, giving price J_{i+1}+1 plus the charge. The total
T=100e+s_i−2c must be positive. A single slot of floor((T−1)/5) is
at least the real room and leaves waste in [1,5]. When T is a
positive multiple of five both types of seed matter. For either
class it suffices to try e<b_i and, when C can rise or g_i=1, e=b_i.
Each relevant ceiling can rise by at most one. This includes a real
return from outside C to inside J.

For paid states the projected excess on the next step can be raised
by one when it would be zero with zero volume slack. Define

    f_0(e) = 0
    t = max(e−r_{i−1}, 1 if s_{i−1}=0 else 0)
    f_i(e) = max(0, u_{i−1}(t−b_{i−1}) − g_{i−1} + f_{i−1}(t)).

At any future cut, excess is at least the projection by induction
and J has increased by at most the intervening sum of g. Thus a paid
state with d+f_i(e)>J_i cannot stay inside all later ceilings.
If more than K paid states pass at the provisional J_i, set J_i one
below the (K+1)-st smallest passing score d+f_i(e). Keep exactly the
paid states at or below this threshold. Leave clean states alone.

Fix the resulting ceilings. If a physical price ends outside its
class ceiling, it is at least J_0+1. Otherwise its last return to
the relevant class ceiling (or the empty start) has a representative
that can follow the rest of the reservation decisions at no higher
price in the same classes. A seed may reduce the positive waste but
never to zero. All later choices stay available. Neither test can
prune the last such representative. Hence the smaller of J_0+1 and
the stored terminal minimum is a lower bound on the optimum difference.
This uses the full sequence of chosen ceilings, without any assumption
that J is monotone. As for the single-ceiling tests, require zero
unrepresented width and excess transitions.

### Application to the canonical input

The instance run uses A=36 and K=20,000 for i≥16000, K=200,000
for 1173≤i<16000, and K=1,000,000 below 1173. These are price
selection parameters only. The calculation neither prescribes
any pair purchase nor freezes groups at either index. The
[complete table](../../experiments/E-A2e/split20000.csv) reports
zero omitted D/E transitions, 89 two-room relaxations and 22,824
rank cutoffs, ending at J_0=C_0=0 and minimum zero. The fallback
J_0+1 is one, so a stored price actually achieves zero.

Assume these calculation results. A strictly cheaper partition would
convert to a reservation path with d_0≤−1. It would end inside either
terminal ceiling. The last-return induction would produce a stored
price at most −1, a contradiction. Thus under the argument and
implementation above the lower bound is 10,245,623,436. The
[checked plan](../../experiments/E-A2e/check.json) attains this price.
This implication is independent of every other run in the experiment.
It is proposed for independent verification, with no uniqueness claim.
