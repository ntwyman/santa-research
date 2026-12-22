# E-A2d · Scale and boundary sensitivity

**Hypothesis.** Shifting the 1k grid or freeing every pair of adjacent
1k blocks may expose a cheaper reassignment on the accepted A2b plan.
See the [pre-test plan](../../research/A2d/plan.md) and
[neighborhood definition and limitations](../../research/A2d/README.md).

## Revisions and data

Base `1d9e95e21ecc1735685d88e6a19acb0a67a8d75f`. Original grid driver
`ff79900`, batch gate `650b5b9`, five-slot estimator and tests `6539e27`,
timing snapshot `39412a7`, assembly and replay `96dd0d3` and `6723571`,
component analysis `a4f9139`. The replay adds a task-index stop to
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
