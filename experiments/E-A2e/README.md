# E-A2e · Whole-road re-optimisation and a lower-bound test

**Question.** Could a competitor to A2b exploit arbitrary span, change
the number of groups or move spare capacity across the head boundary?
Instead of freezing any group outside a window, scan all actual items
in descending order. Restrict the accumulated price relative to A2b.
The [plan](../../research/A2e/plan.md) records the extensions made as
controls and full-size results arrived. The [argument](../../research/A2e/proof.md)
defines the neighbourhoods, last-return relaxation, slots and ceilings.
All lower bounds and exclusion arguments here are **author results for
review**. Review and independent full replay are outstanding.

## Inputs and scope

Branch `a2e-longrange` from `dde2b9702863113b3eacf9d195d0e498306a310b`.
Canonical n=300,000, W=100, L=3. The charge is 4 plus the maximum
original zero-based index of each group. Costs and bounds are integer
minutes. A2b has 68,247 groups, cost 10,245,623,436. Only the following
repository inputs are used for plans and sizes.

| File in `data/` | SHA-256 |
|---|---|
| `santas_list_capacities.json` | `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f` |
| `ub_a2b.json` | `efd2339af17f74f3f326f7c6da53c34665ce0ec49683e6964cf617c331457ca4` |
| `santa_v14.json` | `92bcaac968e045c4e2ddec5e376a47f62c58e578a0965d3275742feb3c656a25` |

`research/A2c/rank.py` checks pins. The calibration selects common
tight segments using `experiments/E-A2d/supports.csv`. No external plan
content was consulted. Only standalone head controls and `head_24`
have a prefix objective. Suffix and historical slices retain their
original offset. The other data trials include all 300,000 items.

## Physical searches

Let d be the accumulated difference in suffix group counts, from the
high end through each successive cut, with weight four at zero. At
the final cut it equals the exact price difference. A is an upper
limit on d at every cut. Negative d is unrestricted. D counts live
positive free rooms and E is opened groups above suffix volume rounded
up in groups. A physical search tests both sizes of reservation for
twos unless a row says otherwise. Every completed A2b physical run
reached **zero difference**, so the gain is **0 minutes per CPU-hour**
for each of them and overall. There is no new candidate.

| CSV stem | Restriction in addition to A | A | Peak states | Omitted D / E | Receipt CPU s |
|---|---|---:|---:|---:|---:|
| `ub_0` | none | 0 | 560,290 | 0 / 0 | 33.9601 plus pilot share |
| `ub_12` | none | 12 | 1,344,063 | 0 / 0 | 227.9534 |
| `ub_32` | D ≤ 25, E ≤ 14 | 32 | 4,254,815 | 24 / 0 | 2,351.6469 |
| `pairs2_ub_40` | D ≤ 25, E ≤ 14, ≤2 pair buys at i≥1173 | 40 | 1,163,887 | 95 / 0 | 816.9629 |
| `full_40` | freeze head, retain 67,978 full suffix groups | 40 | 300,566 | 0 / 0 | 163.6311 |

Thus every partition satisfying the 12-minute condition is covered,
including arbitrary changes to group count and membership. At 32 and
40 the comparison is against the specified reservation histories and
the incumbent as fallback. The 24 omissions occur in [61725,62725)
and the 95 in [61927,62927). There is no unlimited-width physical
claim for those two rows. The offset suffix is [1173,300000), mass
6,797,800, old cost 10,245,469,333. The head has mass 26,838 and cost
154,103. The suffix CSV uses local indices, so add 1173 to its cuts.

### Calibration

The earlier v14 plan costs 10,245,623,476. Standalone v14 head pilots
at A=0 and A=5 both saved 3 (`v14_0` and `v14_5`). On six common tight
segments, exponential search followed by bisection gave the following
minimum physical allowances to recover the known differences. All 52
trials are in [calibration.csv](calibration.csv), including the zero
gains. Each positive threshold also has a zero at threshold minus one.

| Segment | Known saving vs v14 | A2b peak d vs v14 | First A recovering saving |
|---|---:|---:|---:|
| [0,1173) | 3 | 5 | 0 |
| [46405,46951) | 4 | 21 | 21 |
| [59247,60098) | 6 | 22 | 22 |
| [111626,112541) | 16 | 23 | 23 |
| [125713,126046) | 8 | 22 | 22 |
| [202208,202753) | 3 | 37 | 37 |

A small allowance alone misses five of six historical improvements.
This motivated testing A=40 and covering histories that leave the
allowance and return. The control gains are already in A2b.

## Returning from outside the allowance

At the last return from above a ceiling, use a lower price and one
slot able to hold all remaining room. This gives a relaxation. Negative
terminal values are possible savings allowed by the relaxation. No
partition is inferred from them. No intermediate minimum is used as a
whole-road bound. A merge combines two slots in the relaxation when the
width is full. It is counted separately from an unrepresented opening.

| Complete CSV stem | Mode | Last ceiling | Final difference | Merges | Receipt CPU s |
|---|---|---:|---:|---:|---:|
| `k2000_ub_0` | hard K=2,000 | −6,253 | −6,265 | 0 | 20.7353 including tests |
| `k2000_g40_ub_0` | K=2,000 plus pooled strip G=40 | −4,417 | −4,461 | 0 | 79.2715 including tests |
| `k50000_ub_0` | hard K=50,000 | −1,080 | −1,099 | 0 | 342.1086 |
| `mk400000_ub_0` | hard K=400,000, merge on saturation | −293 | −332 | 627 | 2,273.2198 |
| `pressure_full_36` | offset suffix, fixed count, pressure A=36 | 0 | 0 | 89 | 232.6405 including controls |
| `head_24` | standalone unrestricted head, A=24 and final target 0 | 0 | 0 | 0 | 1.7435 |
| `cross` | free head and crossings, no pair buy at i≥1173, pressure A=36 | 0 | 0 | 89 | 188.7509 including tests |

These runs have zero omitted D or E transitions. The K=400,000
relaxation alone gives 10,245,623,436 − 332 = **10,245,623,104**.
Its 152 threshold cuts are reflected in the last row. The K=50,000
and K=400,000 trajectories also exclude an improvement with extra
suffix groups when the head is fixed, using their partial prices at
1459 and 1502 respectively. The proof accounts for the future pruning
test at both cuts. Combined with the zero head and fixed-count suffix
results, any cheaper partition must have a group crossing 1173.
`cross` separately requires some group with maximum at least 1173
and real load 97 or 99. These conditions need not involve the same
group.

### Partial trials excluded from terminal claims

| CSV stem | Last local cut | Minimum there | D / E omissions | Receipt CPU s | Reason to stop |
|---|---:|---:|---:|---:|---|
| `seed_ub_0` | 268781 | −56 | 0 / 0 | 141.7722 | fixed return price kept accumulating artificial savings |
| `pk50000_ub_0` | 250000 | −104 | 0 / 0 | 129.5895 | tested ranking after dominance for 50k steps only |
| `k200000_ub_0` | 23650 | −471 | 59 / 0 | 1,104.7940 | width lost transitions, superseded by MERGE from empty |
| `bound_full_40` | 169433 | −24 | 14 / 0 | 244.6370 including controls | fixed suffix return test lost transitions |

Unrepresented transitions disqualify the last two trials even for a
bound on the covered range. `bound_full_40` is in local suffix indices.
