# E-A2c · Cycle 2 incumbent sweep

**Question.** Can the accepted A2b plan be improved by choosing windows
from its own suffix-excess profile and freeing all groups led in each
window? See the [plan](../../research/A2c/plan.md), [method, calibration
and negative results](../../research/A2c/README.md).

**Result on 2026-12-22.** A complete disjoint sweep saved zero minutes,
as did both wider retries and all ten paired pilot locations. No candidate
was emitted. The original accepted UB passed the unchanged independent
checker again. The 16-minute positive control on v14 is excluded. The
[checker stdout](check.json) records 300,000 items, 68,247 groups,
cost 10,245,623,436 and volume LB 10,245,575,846.

## Inputs and revisions

* Base `d5a2bbc8747815fcbee95b1b8811f37ea33f7473`. Ranking `534627a`,
  original pilot `7f0a8c7`, paired pruning tests `5ff2e26`, grid and
  wider trials `7bfe48a`, controls and combination
  `c31bbb23f5964cb11feb8c3bdf3bece2ed076fc0`, audit and results
  `05661366bb49e64c2a0fa197deb2e74799865537`.
* Canonical `data/santas_list_capacities.json` SHA-256
  `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f`.
  Accepted `data/ub_a2b.json` SHA-256
  `efd2339af17f74f3f326f7c6da53c34665ce0ec49683e6964cf617c331457ca4`.
  Calibration and controls only use prior `data/santa_v14.json` SHA-256
  `92bcaac968e045c4e2ddec5e376a47f62c58e578a0965d3275742feb3c656a25`.
* All UB trials start independently from A2b. W=100, L=3, original
  index costs, no use of residual capacity in frozen groups. The main
  sweep is deterministic. Seed 905 applies only to small tests of the
  extra pruning. The six prior A2b locations are used for retrospective
  calibration. No external plans were read.

## Reproduction

Run from the branch root with pinned local Docker image
`santa-research-compute:1` (Python 3.12, clang++ 14, C++17, -O3, assertions
enabled). The [replay](../../research/A2c/replay.sh) writes a new temporary
checkpoint directory inside the worktree, checks numerical results against
the recorded CSVs ignoring timing, and uses the original validator.

```sh
sh research/A2c/replay.sh
```

For a quick audit of the recorded files use

```sh
MEM=2g compute/run.sh "$PWD" "$PWD/experiments/E-A2c/local" \
  'python research/A2c/verify.py && python3 -I validation/check.py data/santas_list_capacities.json data/ub_a2b.json'
```

The original run split odd and even ranks into two concurrent jobs.
The replay runs them serially for convenience. Every run used
`compute/run.sh` with no network, MEM=2g, at most two CPUs, and the
default 300 s ceiling. Rows are flushed after each window. Repeating
the same batch with its checkpoint resumes at the next window. The
two primary batches used a soft 155 s cutoff between windows, and the
wider retries used 165 s. Neither primary job required a restart.

## What the tables measure

* [ranking.csv](ranking.csv) stores every 1k block's rank, peak 100-index
  excess sum, total excess and earliest peak start, on A2b then v14.
* [sweep.csv](sweep.csv) includes all 322 A2b rows. The 300 `odd` and
  `even` rows form the complete grid. `pilot` and `paired` are matched
  peak windows on ranks 2–5 and multiples of 50 using [p−200,p+300)
  for peak start p, D=12 and E=4. `wide` rechecks the two grid fallback
  intervals. Rank and block identify the source of a window. [a,b) is
  its actual leader range, [lo,hi) the rank range in the incumbent by
  increasing maximum. Both are zero-based. Old and new are the exact
  original-index charges for those members. D bounds positive residual
  slots, E bounds excess. Grid D=12, E=4 except D=9, E=2 at the head.
  Retries use D=15, E=4.
* `tie` means a traced plan reached the incumbent charge. `fallback`
  retains it because no plan within the scan restrictions passed that
  budget. `base` is the volume accounting term on the scan input.
  `states` sums forward destination counts, `peak` is the largest layer.
  A positive row would record its patch SHA-256 and whether selected.
* [control.csv](control.csv) records four v14-only checks. The same
  replacement is recovered twice, with SHA-256
  `1c36089c93f6171661a95611efe9003ea564602bc9e9f87a3508f97d2339bf01`.
  The raw control replacement is reproducible and excluded from Git.
* [runs.csv](runs.csv) records CPU and wall seconds per Docker job.
  Per-window times include Python preparation and traceback plus waited
  child CPU. Job totals also include compilation where applicable, input
  loading, diagnostics and tests. Wall times overlap for the grid jobs.

## Cost and yield

| Work | Job CPU s | UB minutes saved |
|---|---:|---:|
| Complete grid (300 windows) | 254.5719 | 0 |
| Two wider grid retries | 37.6934 | 0 |
| Ranking, pilots, controls and audits | 45.4088 | 0 |
| **All work** | **337.6741** | **0** |

A same-grid full pass was measured directly at **4.24 CPU-minutes**,
or **4.87** with the two wider retries. Observed yield was 0 minutes
saved per CPU-minute. A deterministic repeat on this UB with these same
limits should cost about as much and yield zero. This gives no estimate
of the gain on shifted cuts or another incumbent. The complete grid
sampled every ranking stratum with zero gains, so the marginal-return
stopping condition applied after the two retries. Total use was 5.63
of the authorized 150 CPU-minutes.

## Artifact SHA-256

| File | Digest |
|---|---|
| ranking.csv | `51392f6af65fe835cbdd6df34cc46d58579654e8a48c82a695aeec35e5df1f0b` |
| sweep.csv | `83ceb3827f651aa7c9d14a269031dec3879f0827d27aae28b2d048b5d54e090f` |
| control.csv | `a552a173e5dd9796f73feac1eafe3eff5146802a53f3e3b92ebaef6fd02f8cc7` |
| runs.csv | `e4036db9c3166800c9cd83b8088ae05cb2a491917931891a7a02e8108b831eae` |
| check.json | `8c60fbeeaad00a95339c0f34c55e376d011eae1b3c48453aa6907bc29ed99c02` |
