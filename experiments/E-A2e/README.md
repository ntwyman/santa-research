# E-A2e · Whole-road re-optimisation and a lower-bound test

**Proposed zero gap, pending independent review.** The unrestricted
two-ceiling relaxation reached 10,245,623,436, the exact price of
the incumbent independently rechecked by [validation/check.py](check.json).
No improved UB was found. The proposed lower bound uses only the
two-ceiling calculation, original inputs and reservation argument.
The other runs document how the method was developed and tested.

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

## Primary result for review

In [split20000.csv](split20000.csv) all 300,000 positions, crossings,
group counts and pair choices are covered by the last-return argument.
Classify paths according to whether they have bought a five-unit
reservation for two twos yet. The first such purchase wastes one unit
of capacity permanently. From then on, a path must have positive
excess at every cut with zero volume slack. Use separate price
ceilings for the two classes, accounting for changes of class at a
return. See [the two-ceiling proof](../../research/A2e/proof.md#two-ceilings-for-unrestricted-pair-purchases).

| Parameter or check | Value |
|---|---|
| Original price and verified UB | 10,245,623,436 |
| Pressure A, permitted increase in J | 36, up to one at multiples of eight |
| Paid-state K in descending order | 20,000 on [16000,300000), 200,000 on [1173,16000), 1,000,000 below 1173 |
| Total retained states over all layers | 4,662,310,653 |
| Largest layer | 1,412,903 at 202615 |
| Adaptive cutoffs | 22,824 |
| Synthetic merges at width 23 | 89, including 2 in [202422,203422) and 87 in [62160,63160) |
| Omitted D / E transitions | 0 / 0 |
| Terminal ceilings C and J | 0 and 0 |
| Final price difference including fallback | min(0, J+1) = 0 |
| Proposed global LB | **10,245,623,436** |
| Five split jobs, including compilation | 792.1367 CPU-s |

K controls the choice of J. The K limits never apply to states with
zero pair waste. Every exclusion made by lowering J is covered by
the last-return argument. Intermediate minima can be negative. For
example the block ending at 202422 has minimum −97 and J=−63.
The proposed bound uses the terminal row only. It covers every
partition subject to verification of the proof, implementation and
calculation. It gives no uniqueness information.

**Next action.** Independently review the conversion of twos, both
seed prices and waste residues, pruning against future ceilings,
the 89 slot merges and terminal fallback. Replay all positions
from empty using the instructions below. The author's checks do
not count as independent promotion review.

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

## Validation and controls

- `test.py` compared 600 standalone `tools/oracle` subset optima
  (suite seed 20261222), 240 explicit band optima (seed 20261223)
  and a 4,004-item transfer saving four. The first E=10 development
  run `tests` failed the zero-omission assertion on a 14-item case,
  returning the right price but two excess skips. `test14` passed
  at E=14. All reported data runs use E=14.
- `seed_test.py` checks a one-sided bound on 1,800 instances derived
  from the same 600, with seed 90523. `adaptive1` incorrectly fed a
  positive allowance to the adaptive mode and failed the input guard.
  `adaptive2` used zero. Tiny K, pooled and forced-merge tests were
  included. The D=2 MERGE stress test at K=8 counted 11,518 merges.
- `full.py test` compares against 120 exact fully packed offset-500
  instances (seed 142) and the five non-head calibration cases near
  their thresholds. See [physical](fulltests.txt), [fixed returns](seedtests.txt)
  and [pressure](pressuretests.txt). The latter two test upper limits
  on savings and can be loose.
- `pairs_test.py` directly enumerates reservation choices without
  dominance or exact fill for 250 cases at offsets 1168, 1170, 1173
  and 1250 (seed 41770). It checks equality for the two-pair physical
  mode, and the correct inequality against unrestricted spending for
  the zero-early-pair relaxation.
- `splitcheck` ran `seed_test.py` at paid limits 0, 1, 8 and 20,000.
  All 7,200 comparisons passed, with 252, 179, 62 and 3 loose bounds
  respectively. `splitstress` passed 1,800 more with the tail schedule
  and 1,800 with D=2, limit 8, forcing 26,975 merges. `splitcontrols`
  adds 600 independent random instances (seed 127173) at offsets
  0, 1, 1173 and 202208, each compared with the exact optimum at
  four limits. All 2,400 bounds were safe. On a constructed 4,003-item
  crossing requiring an early pair the bound allows exactly four
  minutes, the true saving. The six old v14 segments allow at least
  their known improvements. See [splitcontrols.txt](splitcontrols.txt).

These tests can falsify pruning rules. They do not certify the code
for the canonical data. `audit.py` checks both plans, charges, the
volume floor, boundary calculations, contiguous rows, omissions and
receipts separately from the C++ engine.

## Reproduction and timing

Start at the repository root. Source milestones are `d95b23d` (physical),
`c313724` (fixed returns), `4724e48` (first adaptive), `a3ba993` (pooled),
`c0e3496` (rank after dominance), `a33bb41` (offset controls), `100725c`
(full suffix), `caa929c` (suffix returns), `af8a6c1` (two pairs),
`d986328` (pressure and width relaxation), `ac70c8b` (MERGE), `4ffa502`
(head driver), `7945831` (crossings), `c8ea827` (two ceilings) and
`bae043b` (tail schedule). The first split job used `c8ea827` above
212422, where the tail schedule makes no change. The final branch
includes build and replay helpers. `research/A2b/residual.h` supplies
the storage and dominance search. Programs build with clang++ C++17
-O3, assertions enabled. No random choices in data searches.

All solver jobs ran under `compute/run.sh`, no network, CPUS=1,
MEM=2g, wall limit 300 s, at most three concurrently. [runs.csv](runs.csv)
records per-container wall and CPU seconds including builds and tests
via `research/A2/measure.py`, counting both failed checks. CSV block
CPU is diagnostic only. Do not add it to the receipt CPU. The 53
receipts recovered after the pause total 8,225.2628 CPU-s including
the first 34 (4,488.4715). The three pre-pause trajectories were
collected from disk. Only the final 5,025 items of `pairs2_ub_40`
needed further computation. After the first split job the host shell
reported a parse error because its script had been updated during
execution. The container returned 0 and saved the complete frontier
at 212422. The revised checked script continued from that point.

The complete ledger has 65 receipts, 9,243.4364 CPU-s in total
(2.5676 CPU-h), leaving 19,556.5636 CPU-s of the authorized 28,800.
Of that total, 1,018.1736 CPU-s were incurred after recovery.
Receipt `verify` ran the input and table checks on the completed
earlier trajectories, followed by the trusted checker on the full
incumbent. The final table audit also includes the split calculation.
[SHA256SUMS](SHA256SUMS) pins all compact result files and the
principal source and input dependencies. To verify the archived
results locally from the repository root, run

```sh
shasum -a 256 -c experiments/E-A2e/SHA256SUMS
python3 -B research/A2e/audit.py
```

### Replaying the unrestricted two-ceiling result

Use a new directory writable by the container user. This command
recomputes from the empty suffix, sequentially in bounded jobs. It
also checks the final aggregate row count, peak state count, merges,
cuts, J, price and omissions against the recorded run. Reuse the
same path only to continue an interrupted replay with matching code.

```sh
d=$(mktemp -d)
chmod 777 "$d"
sh research/A2e/replay.sh "$d"
```

For any other trajectory, use a separate fresh `d` as above. Dispatch
a job with the following shell function. Repeat a grid command with
the same output until `lo` reaches the specified stop or zero. The
driver restores all states, scores and thresholds from the binary
frontier. CPU cutoffs vary the row boundaries. The grid stops early
at a large layer or CPU limit, preserving the exact next step.

```sh
run_a2e_batch() {
    MEM=2g CPUS=1 compute/run.sh "$PWD" "$d" "python research/A2/measure.py sh -ec '$1'"
}
run_a2e_batch 'sh research/A2e/build.sh && python research/A2e/grid.py 12 --seconds 180'
```

The following table gives equivalent in-container commands. Prefix
the script paths with `research/A2e/`, use `sh` for the build script
and `python` for the driver. Chain with `&&` as above. Use a smaller
soft CPU limit if needed. The pilot and full attempts used 140–220 s
limits or explicit stops. Partial tests list their exact final cuts.

| Receipt labels | Build | Driver and environment |
|---|---|---|
| tests, test14 | build.sh | `test.py` (current E=14) |
| pilots, band0-1 | build.sh | `grid.py 0 --control`, `grid.py 5 --control`, `grid.py 0 --stop 290000`, then `grid.py 0` |
| band12-*, band32-* | build.sh | `grid.py 12 --seconds 180` or `grid.py 32 --seconds 210` |
| calibration | build.sh | `calibrate.py` |
| pair40-* | build.sh -DPAIRS=2 | `pairs_test.py` once, `grid.py 40 --pairs 2 --seconds 200` |
| full40-* | build.sh -DFULL | `full.py test` once, `full.py 40 0 150` |
| seed0-1 | relax.sh | `seed_test.py`, `grid.py 0 --seed --stop 268781` |
| adaptive1, adaptive2 | relax.sh | `KEEP=1` and `KEEP=8` with `seed_test.py`, `KEEP=2000` with `grid.py 0 --seed` |
| gpilot | relax.sh | `GUARD=40 KEEP=2000` with `grid.py 0 --seed`, check guarded tiny K with `seed_test.py` |
| k50-* | relax.sh at 4724e48 | `KEEP=50000` with `grid.py 0 --seed` (see below) |
| price50-1 | relax.sh | `PRICED=1 KEEP=50000` with `grid.py 0 --seed --stop 250000` |
| k200000-* | relax.sh | `KEEP=200000` with `grid.py 0 --seed --stop 23650 --seconds 220` |
| mergetest | relax.sh -DMERGE -DSTRESS | `STRESS=1 KEEP=8` with `seed_test.py`, also check normal -DMERGE with KEEP=400000 |
| wide400000-* | relax.sh -DMERGE | `KEEP=400000` with `grid.py 0 --seed --merge --seconds 220` |
| return40-1 | relax.sh -DFULL | `full.py test --seed`, `full.py 40 169433 180 --seed` |
| pressure-* | relax.sh -DFULL -DPRESSURE | `full.py test --seed --pressure` once, `full.py 36 0 185 --seed --pressure` |
| head1 | relax.sh -DMERGE | `headproof.py 24` |
| cross-1 | relax.sh -DPAIRS=0 -DPRESSURE | `pairs_test.py --relax`, `cross.py` |
| splitcheck, splitcontrols | relax.sh -DSPLIT -DPRESSURE | `LIMIT=0,1,8,20000` separately with `seed_test.py`, then `split_test.py` |
| splitstress | same plus -DTAIL or -DSTRESS | `LIMIT=20000` or `LIMIT=8 STRESS=1` respectively with `seed_test.py` |
| split20000-* | relax.sh -DSPLIT -DPRESSURE -DTAIL | `LIMIT=20000` with `split.py` |

The first adaptive runs without pooling used 24 slots and an
eight-bit extension. Current relaxation builds have 23 slots and a
13-bit extension. To reproduce the older K=50,000 run with its
original layout, stage the older version inside a fresh output
directory. The same procedure works for K=2,000 without GUARD.
Use the original 137459 boundary if checking the intermediate row
at 1459. Adjust the soft CPU limit to reach that boundary exactly
before starting the second part.

```sh
git archive 4724e48 research/A2e | tar -x -C "$d"
sed 's|research/A2e/|/out/research/A2e/|g' "$d/research/A2e/relax.sh" > "$d/old.sh"
run_a2e_batch 'sh /out/old.sh && KEEP=50000 python /out/research/A2e/grid.py 0 --seed --stop 137459 --seconds 220'
run_a2e_batch 'sh /out/old.sh && KEEP=50000 python /out/research/A2e/grid.py 0 --seed --seconds 220'
```

Columns `hi,lo` cover [lo,hi) in descending order. `rows` sums retained
states, `peak,at` give the largest layer and its position. `min_delta`
is the current minimum including any applicable ceiling fallback.
`origin` is one attaining seed location, −1 for an original path
or when no origin is reported. A pooled-strip origin can be n.
`cuts` counts cumulative rank cutoffs. `merges` and `dropped_D/E`
count events within that row. Compact progress tables are committed.
Native checkpoints in the ignored local directory are temporary,
platform-specific and unnecessary for fresh reproduction.
