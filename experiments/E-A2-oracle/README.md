# E-A2-oracle · H0 falsification, cycle 1

**Question.** Can R7 overcharge a feasible history, especially when trimming
is forced or high excess returns to a tracked level? Reject any bound
above the exact optimum. Require agreement across both original engines
and their diagnostic copies. See the [pre-test plan](../../research/A2/plan.md)
and [report](../../research/A2/report.md).

**Result on 2026-12-22.** Empirical pass on 648 distinct standalone cases
and nine settings, 5,832 comparisons per pinned binary. Zero overestimates
and zero engine disagreements. The physical residual search certified
all 648 witnesses. The harness rejected the inflated integer, cost-only
truncation and three cases with aggregate exits disabled. Both CLIs
rejected six inputs outside stated assumptions. These tests confer no
full-dataset LB promotion.

## Sources and inputs

* Original small solver and independent enumeration at `9587af7`.
  Full replay at `c87a3209a69fc28c8ee24ee789a5dbf7e9dca582`.
  Receipt recheck at `cb68789a663f48f229b38ef2cd821e4ca7e6a75f`.
* Nick Twyman's read-only santai `7faa387a614086a4bf81cc23319c506b53d26f85`
  supplies `solvers/experiments/math/r7/levels.cpp`,
  `solvers/experiments/lead/r6/audit.cpp`, `problem.py` and
  `solvers/exact_small.py`. Santa `4a98808175106314e61b787cf946f55cba4b1dc8`
  supplies `tools/solvers/exact_window.py` and
  `tools/lb/fixtures-slices.json`. [Staging](../../research/A2/stage.sh)
  reads the Git blobs directly into scratch. Source hashes are in
  [summary.json](summary.json).
* Canonical `data/santas_list_capacities.json` SHA-256
  `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f`.
  [Generator](../../tools/oracle/cases.py) seed 20261222. Unit-test seed
  991. The 600 short cases include six prefixes, six slices, the complete
  ordered length-four product on {2,45,55,95} and directed adversarial
  families. Deduplicate by ordered vector. Add 31 longer constructions
  with twos preceding heavy groups and the 17 Santa fixtures with reported
  excess at most five.
* All R7 comparisons use W=100, L=3, no required group count, one charge
  of 4+maximum local index per group. Prefixes and isolated slices are
  standalone. Separate offset tests solve six slices again at L=3+start.
  No R7 score was used for that objective.
* Run K in {1,2,4,2048} for H=C=4. At K=4 additionally test every
  other pair with 3 ≤ C ≤ H ≤ 5. Set `R7_POOL=1`, allow five seconds per
  invocation. The wrapper's 300 s overall limit still applies.

## Reproduction

From the worktree root with the pinned local clones in [PROVENANCE](../../PROVENANCE.md)
and a fresh scratch path, run

```sh
sh research/A2/run.sh .a2-replay
compute/run.sh "$PWD" "$PWD/.a2-replay/out" \
  'PYTHONPATH=tools/oracle python research/A2/measure.py python research/A2/recheck.py'
cmp experiments/E-A2-oracle/summary.json .a2-replay/out/summary.json
```

The first command stages locally then runs [inside.sh](../../research/A2/inside.sh)
through `compute/run.sh`. The second independently certifies all costs,
checks row hashes and recalculates coverage. All solver computation used
the pinned `santa-research-compute:1` image, Python 3.12, clang++ 14
`-O3 -std=c++17` with assertions, no network, two CPUs, 4 GiB, 300 s wall
per run. CPU is measured inside Docker for the driver and waited children,
wall by monotonic time. Pilot timings use process times for children.
The final wrapper uses child resource usage. Times exclude Docker startup.

| Docker run, in order | CPU s | Wall s | Outcome |
|---|---:|---:|---|
| Two original oracle methods | 0.2136 | 0.2190 | Four tests passed |
| Forced markers and early comparator | 1.5341 | 1.6064 | Six tests and three forced cases passed |
| Split-minima probe search | 1.7840 | 1.7873 | Found both types of split |
| Residual method and fixture pilot | 0.5450 | 0.5930 | Seven tests and 17 fixtures passed |
| Broken trim and exit pilot | 2.7651 | 2.7716 | Uniform 55s masked the H=5 exit defect |
| Revised probe with overly strict equality check | 2.6746 | 2.6723 | Stopped on a legitimate 12 below 13 at K=1 |
| Revised probe with inequality check | 2.4941 | 2.4987 | Detected all planted errors |
| Full replay including build and tests | 34.7639 | 33.8766 | Passed |
| Residual and receipt recheck | 0.2479 | 0.2363 | Passed |
| **Total** | **47.0223** | **46.2612** | Within 600 CPU s |

The diagnostic pilot mistakenly required tightness on [55,55,45,45].
The actual test is bound ≤ optimum on every case and equality between
implementations. The failed diagnostic input remains in the final suite.

## Artifacts

The compact [receipt](summary.json) includes cross-check counts, offsets,
negative controls, per-configuration and union coverage, and SHA-256
hashes. `cases.jsonl` rows give family, sizes, exact optimum and local
witness. `results.jsonl` rows give zero-based case, K/H/C triple, common
bound, native P count and coverage flags. [Flag definitions](../../research/A2/report.md#measured-branch-coverage)
distinguish expansion from use on a minimizing path. Raw rows are
regenerable and retained locally under `local/replay/out` outside Git.

| Artifact | SHA-256 |
|---|---|
| cases.jsonl | `961eb0532cf50380999ae6531fce0f7a224515817918cdda735fe0773fea85d8` |
| results.jsonl | `ad249ef9a5f97a20473b255aae017f57ec0afbeef02679742943434df6cc27c1` |
| summary.json | `49737d49b9a16a92c516b1f68c16a9ab28d88d4ec4938bad9ed9356f0672c6d9` |
