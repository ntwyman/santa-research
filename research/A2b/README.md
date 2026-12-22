# H4 · Exact re-optimisation inside v14 windows

**Verified feasible UB candidate of 10,245,623,436 minutes**, 68,247
groups, saving **40 minutes** relative to v14. The independent checker
validated [the full plan](../../candidates/a2b.json). The
[edit audit](../../experiments/E-A2b-window/audit.json) checks each
window's exact member set and confirms 66,355 frozen groups are unchanged.
H4 succeeds as an existence claim. The Research Lead controls promotion.

[Commands, hashes, CPU use and verifier output](../../experiments/E-A2b-window/README.md)

## Scope

The [assignment](../../assignments/A2b-window.md) asks whether freeing
more than 36 groups near the authorized targets can improve v14.
[D3 and E002](../../experiments/E002-reference-plans/README.md) supplied
only the six **locations** for this search. I used the five in the
assignment and the additional 202k location listed in E002. No external
plan was opened, read, copied, polished or compared. All replacements
derive solely from the canonical capacities and v14 in `data/`.

For each 1,000-index target, extend both ends by 200 indices and clip the
left end at zero. Free precisely those v14 groups whose maximum lies in
the resulting half-open interval. Free all their members, including
members below the left endpoint. Retain all other groups intact. A new
maximum can lie anywhere in the freed set. No membership, order or
contiguity constraints apply within that set except for the reservation
representation and two explicit state limits below. The index cost is
always 4 plus the **original** maximum. These are disjoint group sets by
construction. Improvements in their actual charges add exactly.

## Findings

Each row reports an exact charge within the selected search neighborhood,
with the original v14 ranks and leader intervals half-open. D limits
positive residual slots, E limits excess over the running volume count.
These dimensions apply after reservations as described below.

| Leader interval | v14 ranks | Groups | Items | D | E | v14 charge | New charge | Saved |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [0,1200) | [0,275) | 275 | 1,196 | 9 | 2 | 161,262 | 161,259 | 3 |
| [45800,47200) | [10389,10713) | 324 | 1,404 | 12 | 4 | 15,070,451 | 15,070,447 | 4 |
| [58800,60200) | [13372,13697) | 325 | 1,401 | 12 | 4 | 19,334,350 | 19,334,344 | 6 |
| [110800,112200) | [25206,25537) | 331 | 1,398 | 12 | 4 | 36,903,825 | 36,903,809 | 16 |
| [124800,126200) | [28360,28664) | 304 | 1,404 | 12 | 4 | 38,155,428 | 38,155,420 | 8 |
| [201800,203200) | [45859,46192) | 333 | 1,403 | 15 | 3 | 67,440,790 | 67,440,787 | 3 |

The 1,892 freed groups contain 8,206 items. Only v14 determines the
membership of these six subproblems. Their individual scores need not
match a decomposition of the global suffix excess by index interval.

### Negative results and what changed

All trials below keep the same frozen groups and actual index charges
as the table unless an interval is specified explicitly. Zero means no
strict saving including the fallback.

* At D=15, E=2 the four later windows centered on 46k, 59k, 111k and
  125k targets all tied v14. At D=15, E=3 the respective savings were
  0, 6, 16 and 0. D=12, E=4 admitted the 4 and 8 minute improvements
  at 46k and 125k even with the smaller slot budget. A common limit of
  two excess groups would have missed useful reassignments.
* At 202k, raising E from 3 to 4 at D=15 still saved only three.
  On [0,1200), D=7 and E=2 saved two. D=9 and E=2 saved three, which
  D=9 and E=3 tied. The smaller [0,500) head neighborhood at D=7,
  E=1 or 2 tied v14.
* The unpadded [111000,112000) at D=8, E=3 found no scan within the
  old cost. The padded interval at the same limits saved 16. Changing
  endpoints changes the inventory of freed items. The same saving was
  attainable on [111700,112100) at D=8, E=3.
* Coalescing slots and aggregating untracked excess in a diagnostic
  relaxation did not certify unrestricted optimality on any of the five
  full windows. Additional capacity in frozen groups was never used.

The main lesson is to allow occasional high excess even where v14 itself
rarely needs it. A next experiment would rank new windows from v14 alone
by runs with many live residuals, then compare E=3 to E=4 while holding
D and the exact freed set fixed. Keep the witnessed full-plan score as
the acceptance test.

## Conditional optimality argument

Write D for the maximum number of positive residual slots and E for the
maximum allowed excess after any scan step. A slot is the unused room
in an opened group after reservations, measured in units of five. Full
groups have no slot. In each freed set permit the original plan as a
fallback. The new solutions considered are exactly the scan constructions
below with at most D live slots and excess at most E. These conditions
make the result conditional. There is no claim of unrestricted window or
global optimality.

### Full groups outside the head

Each of the five later windows contains only full v14 groups. The
[packet solver](search.py) requires the same group count. This costs
nothing in these five cases. For the freed items alone, let U be the
original-index suffix volume floor computed from their actual weights,
and m their minimum index. Their total mass is exactly 100 times the
old count. Fewer groups are impossible. An extra group forces an
additional unit of excess at every suffix starting at 0 through m,
so the price is at least U+m+4. The [audit](audit.py) verifies that this
already exceeds the old price in each case. Every improving solution
therefore has load 100 in every group. Since all ordinary sizes are multiples of five,
each full group uses a multiple of five twos. Combine consecutive fives
in decreasing order of the freed two-indices into size-10 packets. Scan
each packet at its largest index, retaining its five item identities.

This convention costs nothing before imposing D and E. For any full
partition order its groups by descending original maximum. Reassign
twos in descending index order, keeping each group's number of twos.
Every two above any given group's maximum originally belonged to a
higher group, so all such twos have already been assigned. No maximum
increases. Each group's reassigned twos now consist of whole packets.
The reverse expansion has exactly the scan's maxima. This also explains
why packet membership can be fixed without copying any incumbent group.

### Spare capacity at the head

All 62 units of v14 waste occur in the first 110 groups by maximum. For
the window starting at zero, [head.cpp](head.cpp) allows **any** terminal
group count compatible with the state limits. Scan individual items.
When a two has no existing credit, place either a size-5 reservation for
the current and next two, or a size-10 reservation for five twos starting
here. Covered twos go to that same group with no new placement. Unspent
credit and spare room may remain at the end. This uses the reservation
idea in santai `7faa387`, `research/lead/r5/reservations.md`. The search
keeps actual residuals, and [head.py](head.py) expands each choice.

Before applying the limits, a group with t twos can reserve exactly
5 ceil(2t/5) units. Use batches of five and then a pair reservation for
remainders 1 or 2, or a five-delivery reservation for 3 or 4. The
remaining room after ordinary items is divisible by five. Order these
reservations by descending group maximum. At each newly uncovered two,
the capacities of reservations belonging to groups whose maxima reach
this index suffice for all twos seen so far, by the original assignments.
Thus the next reservation can start here without raising any maximum.
Unneeded reservations may vanish. Conversely every constructed schedule
expands to feasible groups.

### Cost, transitions and pruning

For positions p in decreasing order use the original positions of the
atoms just defined. Let V be the running ceiling of scanned mass divided
by 100, and e the number of opened groups minus V. Use packet mass for
full windows and actual item mass for the head. Each unit rise of V at
position p contributes p+4 to the base. For every step add the destination
e times the difference between p and the next position, taking the final
next position to be −4. Telescoping gives exactly the sum of the group
charges, including across gaps. All arithmetic is integer.

* Both solvers try a fitting placement in each distinct residual size or
  open a new group. Equal rooms are interchangeable for future placements.
  A covered two only decrements credit. Prune excess above E or more than D
  live rooms. At equal sorted residuals, excess and credit, retain a
  minimum past charge. In full windows the sum of residual units determines
  e at a fixed step. In the head e and credit index separate layers.
* When a room fits exactly, moving the item there is sufficient. Move
  that room's future contents, of total size at most the item, to its
  previous destination. A planned opening there can be delayed until
  needed. While those future contents remain, their old room would have
  been live, so the other room staying live longer does not increase D.
  If the old slot would have filled completely, the destination then
  has the same remaining capacity as before the exchange. If it would
  stay underfilled, that old slot would itself remain live, covering any
  extra live destination. Openings never increase at a suffix. Apply
  this exchange to the fixed reservation sequence, carrying attached
  twos with their reservations.
* [residual.h](residual.h) drops a state if a reachable state of no higher
  cost in the same layer has exactly its residuals with one pair combined.
  Every continuation fits by assigning both sets of future contents to the
  combined slot. Its live count never exceeds theirs and the chain of
  dominance strictly reduces slot count. No synthetic state is used for
  plan generation.
* [window.cpp](window.cpp) requires zero terminal room. An excess larger
  than the number of remaining rises cannot recover. An additional
  cost-to-go estimate starts with all current room combined at e=0 and
  tries every physical placement until e becomes positive. On a rise at
  zero excess an opening is necessary. At positive excess forget slot
  locations. From at least e ≥ 2 the next excess is at least e minus the
  volume rise. From at least one, charge one and stay positive or, only on
  a rise, allow a free return to zero with all new room combined. Terminal
  positive excess is infeasible. This backward recurrence covers each
  physical continuation and can only undercharge. A larger slot can carry
  all the original contents. Prune only if past plus this estimate exceeds
  the trial budget. In the head the future floor is simply zero.
* Budget for a candidate is v14's cost on these members minus the base.
  Both drivers validate traceback with actual indices. The separate
  diagnostic relaxation in `window.cpp` merges the two smallest rooms
  at overflow and aggregates levels above E. It has no traceback and
  contributes no groups, optimality claims or accepted lower bound.

The canonical ordinary sizes are 5 through 45 in increments of five.
Seventeen seven-bit rooms fit in the 128-bit key with space for an
eighteenth temporary room during coalescence. At zero excess in the
future calculation, the slack before an opening is less than a need of
at most nine units, so after it there are at most nine slots. Costs are
signed 64-bit. Trace entries store a parent row and placement, with
assertions on the row range. The code targets these short canonical
windows. Its state count can grow rapidly with D and E.
