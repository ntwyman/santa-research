# E-A2d · Scale and boundary sensitivity

**Hypothesis.** Shifting the 1k grid or freeing every pair of adjacent
1k blocks may expose a cheaper reassignment on the accepted A2b plan.
See the [pre-test plan](../../research/A2d/plan.md) and
[neighborhood definition and limitations](../../research/A2d/README.md).

## Results on 2026-12-22

**Zero savings in both scales.** Each primary grid covers all 68,247
old groups and all 300,000 members. Charges sum to 10,245,623,436 for
each grid, before and after. The 1k grid yielded 299 ties and two
fallbacks, both resolved to ties on wider retries. All 301 larger
windows tied. The two larger orientations together include every pair
of adjacent 1k blocks. [Assembly](audit.txt) selected no changes. The
[trusted checker](check.json) reconfirmed the unchanged full UB, so
there is no duplicate candidate.

| Incumbent trials | Rows | Solve CPU s | Mean s | Median s | Max s | Saved min / CPU-min |
|---|---:|---:|---:|---:|---:|---:|
| Shifted 1k | 301 | 236.5301 | 0.7858 | 0.1888 | 36.8708 | 0 |
| 1k retries | 2 | 11.7275 | 5.8638 | 5.8638 | 11.2411 | 0 |
| Aligned 2k | 150 | 1003.6943 | 6.6913 | 1.2393 | 92.2665 | 0 |
| Shifted 2k | 151 | 769.5784 | 5.0965 | 1.4407 | 154.6695 | 0 |
| Both 2k grids | 301 | 1773.2727 | 5.8913 | 1.3220 | 154.6695 | 0 |

The shifted grids include two clipped half-blocks apiece. Restricting
to the 299 full-width primary trials per scale gives 0.7902 and 5.9190
CPU-seconds per window, respectively. The ratio mixes changes in D,
engine and locations. The slowest 2k window [23000,25000) alone used
154.67 CPU-seconds.

The result is conditional on the exact search restrictions described
in the method. It establishes neither a global lower bound nor an
unrestricted optimum for any interval. Both scales met the zero-gain
stop, so no 4k or optional peak-centered sweeps were run. The
[component analysis](supports.csv) indicates which historical v14 edits
would fit inside individual grid windows by their original leaders.

## Total resources

The six runs recovered at resume used 929.7683 CPU-seconds. Another
1305.0017 seconds including verification brought the total to
**2234.7700 seconds (37.2462 of 140 CPU-minutes)** across 18 runs.
The sum of their wall times was 2234.7995 seconds. These totals include
all solver runs from before the pause and exclude brief host bookkeeping.

| Runs including setup | CPU s | Summed wall s |
|---|---:|---:|
| Shifted 1k and retries | 251.3585 | 251.3531 |
| Aligned and shifted 2k | 1789.6657 | 1789.7026 |
| Controls and engine tests | 192.8168 | 192.8062 |
| Audit and checker | 0.9290 | 0.9376 |

All 18 container exit codes were zero. Editing the host loop to support
replay while two streams were running caused both old shells to exit
with a parse error after their last requested container had finished
(`shift2-4` and `aligned2-6`). I checked the revised script and resumed
each grid from its first missing row. The final audit checked every
interval in order against the input and the published rows. This
comparison used the original outputs. A second full sweep was not run.

## Revisions and data

Base `1d9e95e21ecc1735685d88e6a19acb0a67a8d75f`. Original grid driver
`ff79900`, batch gate `650b5b9`, five-slot estimator and tests `6539e27`,
timing snapshot `39412a7`, assembly and replay `96dd0d3` and `6723571`,
component analysis `a4f9139`, completed grids `52cbaf5` and final audit
`ffde0a8`. The replay adds a task-index stop to
reproduce the switch between engines independently of machine speed.

* `data/santas_list_capacities.json` SHA-256
  `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f`
* `data/ub_a2b.json` SHA-256
  `efd2339af17f74f3f326f7c6da53c34665ce0ec49683e6964cf617c331457ca4`
* `data/santa_v14.json` SHA-256
  `92bcaac968e045c4e2ddec5e376a47f62c58e578a0965d3275742feb3c656a25`

Each search starts from the same pinned plan. Capacity 100, L=3, full
300,000 item instance, original zero-based indices. Minimize the sum of
the group maxima plus four per group. All search parameters and charges
are integers. The sweeps are deterministic. Seed 905 applies only to
the oracle and differential tests. Only repository plans were used.
[SHA256SUMS](SHA256SUMS) pins the result tables, audit and checker output.
Verify with `shasum -a 256 -c SHA256SUMS` in this directory.

## Reproduction and accounting

Run at the repository root. [replay.sh](../../research/A2d/replay.sh)
uses a fresh output directory and serially replays both engines, all
controls, the shifted 1k retries, both larger grids, the assembly and
the independent checker. It compares all non-timing fields with the
committed rows.

```sh
sh research/A2d/replay.sh
```

For a quick audit of the published costs, boundaries, coverage and
control values, plus the independent full-plan check, use

```sh
MEM=2g compute/run.sh "$PWD" "$PWD/experiments/E-A2d/local" \
  'python research/A2/measure.py sh -ec "python research/A2d/assemble.py --recorded && python research/A2d/supports.py && python3 -I validation/check.py data/santas_list_capacities.json data/ub_a2b.json"'
```

The full replay checks v14 patch files regenerated from scratch. The
quick audit uses their recorded prices. The original assembly checked
each positive patch by SHA-256, exact sorted member set, group load and
original-index charge. Only the digests of control patches are retained.

All timed runs used `compute/run.sh` with pinned local image
`santa-research-compute:1`, no network, MEM=2g, two-CPU quota, 300 s
wall limit and at most two containers at a time. Solvers are serial,
C++17 with clang++ -O3 and assertions enabled. Batches stop between
windows, normally after 145 s. They append and flush each row before
starting the next. The first shifted 1k batch used a longer soft cutoff.
[The run ledger](runs.csv) gives seconds and exit codes, measured by
`research/A2/measure.py` including compilation, driver and children.
Per-row CPU is the smaller interval around that solve and traceback.
Sums of container wall times include overlap.

* `controls1` ran [six v14 cases](controls.csv) at the larger-grid limits.
  `check5` ran the regression tests then [the same cases](control5.csv)
  with five-slot pruning. Both recovered 3, 4, 6, 16, 8 and 3 minutes.
  The v14-only results are excluded from the incumbent savings.
* `shifted1` and `shift1-1` cover [shift1.csv](shift1.csv).
  `retry1` covers [retry1.csv](retry1.csv), D=15 for the two fallbacks.
  Other full windows at 1k use D=12. All full windows use E=4.
* `aligned2-*` cover [aligned2.csv](aligned2.csv) and `shift2-*` cover
  [shift2.csv](shift2.csv). Full 2k windows use D=15, E=4. Across all
  widths, spare capacity selects the head solver at D=9, E=2.
* Rows list nominal width, actual leader interval [a,b), old group
  ranks [lo,hi), groups, items and unused capacity in those groups.
  `base` is the scan's volume term. `states` sums forward destination
  counts and `peak` is the largest layer. All group costs refer to
  the actual freed members. A fallback keeps the old cost when no
  permitted scan matches it or improves it.
