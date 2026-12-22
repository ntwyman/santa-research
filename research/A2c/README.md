# A2c · Whole-road sweep of the accepted A2b plan

**Negative result under explicit search limits.** The 300 disjoint
1,000-index windows together covered all 68,247 groups and 300,000 items.
None yielded a strict improvement. The independent checker reconfirmed
**10,245,623,436 minutes** for [the accepted plan](../../data/ub_a2b.json).
No replacement plan was generated. The observed return was **0 minutes
saved per CPU-minute**. I stopped under the assignment's marginal-return
rule after resolving the two grid windows that needed wider searches.

[Per-window results](../../experiments/E-A2c/sweep.csv) ·
[Block ranking](../../experiments/E-A2c/ranking.csv) ·
[Resources and reproduction](../../experiments/E-A2c/README.md) ·
[Pre-test plan](plan.md)

## Where to search

Use the incumbent's actual suffix-count excess
`x[t] = B[t] - ceil(S[t]/100)`. For each block [a,a+1000) take the
largest sum over any 100 consecutive x values contained in that block.
Break ties by larger block sum, then smaller a. This unweighted feature
treats the first position like every other position. The search objective
itself retains the full cost of the first group. A peak indicates many
extra open groups sustained over a stretch of road. It can also indicate
unavoidable excess. A prefix sum of x gives all scores in linear time.

[rank.py](rank.py) uses only the canonical sizes and the plan being ranked.
The A2b search uses its own ranks. The six previously known locations are
looked up **after** ranking, for calibration only. No external plan file
was accessed and no further E002 location was used.

| Start | v14 peak | v14 rank / 300 | A2b peak | A2b rank / 300 |
|---:|---:|---:|---:|---:|
| 0 | 32 | 202 | 32 | 202 |
| 46000 | 73 | 16 | 66 | 20 |
| 59000 | 77 | 12 | 69 | 16 |
| 111000 | 82 | 9 | 65 | 21 |
| 125000 | 88 | 7 | 82 | 8 |
| 202000 | 145 | 1 | 142 | 1 |

On v14, the top 10 contained three of six prior targets and the top 16
contained five. On A2b, five still ranked in the top 21 even after their
earlier gains were realized. Both rankings missed the head at those
cutoffs. These six targets are a retrospective check on location, with
no independent estimate of prospective hit rate. Each former A2b window
also had up to 200 indices of padding on each side.

## Precise neighborhood and coverage

Sort the accepted A2b groups by maximum original index. For j = 0 to 299
free the groups with maximum in [1000j,1000j+1000), including every member
even below the left endpoint. Keep every other group fixed, including
its spare capacity. Reassign the freed items among themselves. No new
maximum is required to lie inside the interval. Charge 4 plus the
**original maximum index** for each new group. Thus the neighborhoods
are disjoint by their original groups even if their item spans overlap.

Use the [A2b exact scan construction and pruning](../A2b/README.md#conditional-optimality-argument).
The neighborhood includes the incumbent as fallback. D limits the number
of simultaneously positive residual slots after reservations. E limits
opened groups above the running volume count at each scan step.

* **Full windows** keep the same group count and use size-10 packets
  of five twos, scanning at the packet's highest index. Vary all
  placements and openings under D=12, E=4. In the absence of the caps,
  reassigning twos by descending group maximum gives the packet form
  without increasing any maximum. This is conditional on exactly full
  groups.
* **Head [0,1000)** includes all groups with unused capacity. Use the
  A2b size-5 or size-10 reservation choices and actual item-volume
  counts, D=9, E=2. Any final group count within those limits is allowed.
* The original grid had 298 matching scans and two fallbacks. At
  [140000,141000) and [271000,272000) no scan at D=12, E=4 reached
  the old cost or better. Raising D to 15 with E=4 produced matching
  scans in both. Together the primary grid and these two retries show
  **conditional local optimality** for every listed grid interval at
  its final limits. The separate peak pilots have their own limits.
* Each primary window contained 202–246 groups and 984–1,014 items.
  [combine.py](combine.py) checks the row costs and membership and
  selects a maximum-gain disjoint subset of positive replacements by
  original group ranks. Here that subset was empty. No global lower
  bound follows from the local charges.

## Why endpoints matter

The [v14 controls](../../experiments/E-A2c/control.csv) use the known A2b
example at identical D=8, E=3. Both solvers failed to reach the old cost
on [111000,112000) and found the same 16-minute improvement on
[111700,112100), reducing 10,854,831 to 10,854,815. This positive control
does not count toward A2c savings. It shows that choosing the right block
can still miss a gain when its boundaries freeze useful groups.

Ten peak-centered pilots were also run on A2b, each with both implementations.
They used [p−200,p+300) about the winning 100-position stretch [p,p+100),
at ranks 2–5 and multiples of 50. Nine tied, one fell back, none improved.
This covers only ten such sets. The grid result leaves shifted windows,
freer cross-boundary assignments and higher limits open. If revisited,
test windows spanning neighboring blocks where an excess peak straddles
the existing cut. The endpoint control gives a reason to change which
groups are freed before increasing the caps generally.

## Exactness of the extra pruning

The full-window solver reuses A2b's forward search and traceback unchanged.
[build.sh](build.sh) compiles the same main function against a new
[future-cost estimate](future.h). It is used only to discard a prefix
when its exact charge plus a lower estimate for all remaining steps
exceeds the incumbent budget. No coalesced room enters a candidate.

Let e denote excess and s the current packet volume slack in five-unit
increments. At a fixed scan depth, live room sums to s+20e. Combining
all rooms into one can carry every continuation. For e=0,1,2 compute a
backward cost from that one room. Try each distinct fitting placement
and opening with A2b's exact destination excess and original-index step
length. If a fifth slot appears combine the two smallest. Each action
preserves the ability to assign all still-planned contents, possibly with
more flexibility. Equal keys at one depth determine e via the sum. Memoize
those minima.

For e at least three, drop slot locations. From at least three either
stay at charge three per unit distance or on a volume rise allow a return
to exactly two with all remaining room combined. Every real exit has this
form since excess drops by at most one on a rise and cannot drop otherwise.
For a known floor e of at least four, the next floor is e less the rise.
Charge that next floor and recurse. These entries lower-bound all higher
excesses too. Terminal positive excess is infeasible in these full windows.
Backward induction therefore bounds the remaining charge of every allowed
physical continuation. The original-index distance multiplier uses −4
as the last sentinel. All comparisons use integer arithmetic.

The new pruning matched 120 independent small subset optima and 120
randomized comparisons to the original A2b engine. On the ten matched
pilots the summed per-window CPU fell from 23.89 to 13.98 seconds. Some
easy windows got slower. No general speedup or global certificate is
claimed.
