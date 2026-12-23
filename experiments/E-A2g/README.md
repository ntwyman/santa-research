# E-A2g · Transfer of the split ceiling bound

**Hypothesis.** A bounded beam on physical groups can supply an incumbent
close enough for the reviewed H9 settings to certify optimality on new
samples from the same alphabet. Compare closure, gap and resources with
R7. Probe sensitivity to the input law, length, capacity W and loading L.
See the [design and amendments](../../research/A2g/plan.md),
[results](../../research/A2g/README.md) and
[scope of the argument](../../research/A2g/general.md). All new large
results are **author-only**, including equalities.

## Inputs and objective

Base revision `dc32a96e43a53e8ce41c75ff5aeed6680d4a4fd3`. Core drivers
are from `fec541e` (data/R7), `77ec1a4` (UB, adapter), `3c86860` (H9,
tests), `e4fccc9` (matrix), `1f1583a` (mixed), `3ca934d` (control) and
`13d7bce` (retries). Use the final branch tree for collection and audit.
Only the histogram of the repository input is used. Hashes cover source,
data, witness identities and result tables as described below.

Each trial is standalone, with zero-based indices and objective
sum of L+1+max(group) in minutes. No offset. Use the volume reference
sum of ceil(suffix mass/W) over all nonempty suffixes plus L times the
full-set ceiling. [data.py](../../research/A2g/data.py) uses Python
Random(10·seed+j) with j=0,1,2 respectively.

* **fixed** shuffles the increments between cumulative histograms
  at 1k, 10k, 100k, 300k as applicable. Use largest remainders for
  each target, break ties by increasing size.
* **iid** uses weighted draws with replacement from sorted sizes.
* **runs** starts with fresh weighted draws as above. After the first,
  copy the previous emitted item instead with probability 1/5, using
  independent Random(100·seed+17) and randrange(5).

Reverse the result before solving. The high-index end is common
within one law and seed, so lengths are nested. W=100, L=3 for the
main series, seed 20261223 through 100k and 20261224/25 through 10k.
For the first seed at 1k cross W in {90,95,100,105,110} with L in
{0,1,3,10}, reusing the main point. R7 applies to W=100 only.

## Exact settings and checks

[beam.cpp](../../research/A2g/beam.cpp) uses D=23, E=14, tracks
unmerged physical rooms and traceback, and ranks by excess cost plus
the future excess assuming openings can wait until forced by volume.
Break ties by packed rooms and layer. Keep 384 keys overall above
index 2999, using only reservations for five twos there. At i<3000
also allow pairs and keep 4096. For residual H9 gaps, retry with
1536/12288 and switch at i<6000, retaining the original H9 price.
Each plan is scored by `tools/oracle/exact.py::score` for exact cover,
capacity and objective. Also check the profile against volume.
The trusted canonical checker is unchanged and is not used on generated
instances.

For W=100, L=3 use unmodified `research/A2e/road.cpp`,
`-DREENTRY -DSPLIT -DPRESSURE -DTAIL`, D=23, E=14, A=36, growth one
at indices divisible by eight and zero otherwise. Paid K is 20,000,
200,000 below index 16,000 and 1,000,000 below index 1173.
The clean class has no K limit. See the
[reviewed argument](../../research/A2e/certificate.md). For other
parameters [adapt.py](../../research/A2g/adapt.py) substitutes W and
the terminal weight L+1 in a temporary source. The control omits
`-DTAIL` on original settings, keeping K=20,000 throughout.
Require terminal coverage and zero dropped transitions.
A signed terminal price is added to the **first** UB. A new feasible
UB can close a gap without rerunning the bound.

[R7 driver](../../research/A2g/r7.py) instruments
`tools/r7/levels.cpp` at K=32768, H=C=5. Each batch persists the
ordered state rows of all layers and the far table, count, mass,
slack and base. Hash scratch is unused when reading a frontier, then
cleared before reusing it as a destination. Each layer can hold
K+4 rows after trimming (fewer than K strictly cheaper plus up to five
credit values). Fits and openings for one destination come from one
source layer each. Even allowing both packet choices, ten fits, one
opening and six far returns, 22·(K+4)+6 fits in the reduced 2^20 slots.
This change affects memory and timing. Hash collisions still compare
full keys, with traversal in insertion order. No change to transitions
or trim.

Charge unit weights throughout R7. At any endpoint take the volume
reference above plus min over e of (minimum unit-weight excess cost
in layer e + L·e), including the far class at e=5. This restores the
standalone weight L+1. All entries in a layer receive the same
surcharge at termination and trim preserves that layer's minimum.
Unit weights allow continuation to the next length. Check the three
1k, L=3 endpoints against the original executable and check all four
L values through length 12 against the subset oracle. Times at nested
endpoints must never be summed for budget accounting.

## Replay

Use the repository root of a fresh checkout, pinned local image
`santa-research-compute:1` and an initially absent
`experiments/E-A2g/local`. [run.sh](../../research/A2g/run.sh)
wraps `compute/run.sh` with CPUS=1, MEM=2g, default 300 s wall and
no network. At most three streams ran concurrently. The following
equivalent serial order avoids overlap. Loop counts are maxima,
with early stop on completion. If a loop ends before the endpoint,
repeat that loop with a new CPU allowance. Do not reuse old local
plans or binary frontiers across builds.

```sh
set -eu
d=research/A2g
sh "$d/run.sh" r7check 'python research/A2g/r7.py build && clang++ -O3 -std=c++17 /tmp/r7.cpp -o /tmp/r7 && clang++ -O3 -std=c++17 tools/r7/levels.cpp -o /tmp/official && python research/A2g/r7check.py'
sh "$d/run.sh" tiny 'sh research/A2g/build.sh beam && sh research/A2g/build.sh adapt && python research/A2g/tiny.py'
sh "$d/run.sh" mixed 'python research/A2g/mixed.py'
sh "$d/run.sh" primal1 'sh research/A2g/build.sh beam && python research/A2g/upper.py fixed,iid,runs:20261223:1000,10000,100000:100:3:384:4096:3000'
set --
for n in 1000 10000 100000; do
  for kind in fixed iid runs; do
    set -- "$@" "$kind-20261223-$n-100-3-384-4096-3000"
  done
done
sh "$d/series.sh" main fixed 12 "$@"
for kind in fixed iid runs; do
  sh "$d/r7.sh" "$kind" 20261223 100000 13
done
sh "$d/run.sh" widen1 'sh research/A2g/build.sh beam && python research/A2g/strengthen.py iid-20261223-100000-100-3-1536-12288-6000'
sh "$d/matrix.sh" grid 4
sh "$d/matrix.sh" rep 6
for seed in 20261224 20261225; do
  for kind in fixed iid runs; do
    sh "$d/r7.sh" "$kind" "$seed" 10000 3
  done
done
```

The short control and the separate full-length follow-up use

```sh
sh "$d/run.sh" constant 'sh research/A2e/relax.sh -DSPLIT -DPRESSURE && LIMIT=20000 python research/A2e/seed_test.py && python research/A2g/ablation.py'
sh "$d/run.sh" resume 'python research/A2g/resume.py'
sh "$d/run.sh" primal300 'sh research/A2g/build.sh beam && python research/A2g/upper.py fixed:20261223:300000:100:3:384:4096:3000'
sh "$d/series.sh" big fixed 5 fixed-20261223-300000-100-3-384-4096-3000
```

## Reading the evidence

* [upper.csv](upper.csv) and [strong.csv](strong.csv) store the beam
  parameters, checked scores, peak excess, SHA-256 of input and witness,
  and solver resource use. The input bytes are decimal n, newline,
  space-separated decimal sizes, newline. Plans are compact JSON
  lists of groups of local indices in generated order, plus a newline.
  Bulky plans and native checkpoints are kept outside Git in `local/`.
  Recompute witnesses with the beam command, then check their hashes.
* [h9.csv](h9.csv) has one row per invocation, from start down to end,
  half-open [end,start). Only end=0 yields a standalone price. The
  checkpointed J and cut count are cumulative, row and merge counts
  incremental. [origins.csv](origins.csv) independently scans the
  terminal native table for the minimum and counts its representatives
  by origin. This is diagnostic, as only a checked physical partition
  establishes feasibility. [constant.csv](constant.csv) is separate.
* [r7.csv](r7.csv) records forward counts of items consumed from the
  high end. [r7_values.csv](r7_values.csv) gives standalone values and
  CPU within the current invocation at a nested endpoint.
  [official.csv](official.csv) contains the three original comparisons.
  [resume.csv](resume.csv) records a second check. Force R7 to save at
  300 and 700 items and reload for the next process. The three 1,000
  item endpoints match the uninterrupted values for all four L.
* [paired.csv](paired.csv) joins by law, seed, length, W and L.
  `gap` and `r7gap` subtract the respective lower bounds from the
  original checked UB. The `final_*` gaps use the best scored plan after
  any retry. Empty entries mean no comparison was made. `h9_s` sums
  solver CPU over contiguous invocations. `r7_s` adds preceding full
  invocations to the within-batch CPU from the solver clock. Solver
  peak RSS in KiB uses Linux wait4. The R7 bound on RSS includes the
  rest of the batch containing the endpoint. Beam time and RSS are
  separate. They exclude Python traceback and scoring. The 2 GiB
  limit applies to the entire job.
* [runs.csv](runs.csv) is the budget ledger. It includes builds,
  Python work and waited-for descendants via `research/A2/measure.py`.
  Timings of individual solvers, nested endpoints and retries must
  not be added again. The sum of job wall times counts parallel work
  multiple times. Measured times, batch boundaries and binary
  checkpoints can depend on the machine.
* [tiny.csv](tiny.csv) has 24 cases per W,L pair, n=9 through 12,
  cycling the three laws, seeds 20261223 through 20261246.
  The small beam (128/512, switch at 3000) achieved 480/480 subset
  optima. The adapted H9 price was exact in 2,880/2,880 trials across
  beam, oracle and singleton incumbents and A in {0,36}.
  All 144 R7 small checks satisfied LB ≤ subset optimum. Unmodified
  R7 and the instrumented build agreed at all three direct endpoints.
  The constant-K build also ran the existing A2e test against
  `tools/oracle` (1,800 checks, three loose, zero violations).
  [mixed.csv](mixed.csv) records the general-size reduction checks
  including item lists, seed 20261223 for the random cases. Both
  packet searches matched all 122 subset optima. These tests
  exercise implementations. They do not prove correctness at scale.

## Result and resource accounting

Of the 21 W=100, L=3 trials through 100k, H9 closed 20 on the first
pass and 21 after one scored retry. R7 closed 13. Its remaining
gaps at 100k were 16, 21 and 78. All 60 primary 1k grid results closed
with H9, including three points already in the main series. The
unpaired fixed 300k run closed at 10,241,253,958 minutes. The single
300k observation, nested lengths and repeated grid inputs restrict
what can be inferred about other distributions. See the
[report](../../research/A2g/README.md) for individual scores,
timings and the fixed-K control.

Total across 72 container jobs was **10,463.9468 CPU s** (2.907
CPU-h out of 3) and **10,516.9959 summed wall s**. Maximum individual
wall was 207.0929 s. All exit codes were zero. R7 stream jobs alone
used 7,512.7115 CPU s. All new equalities remain author-only.

## Audit and hashes

After a fresh run use these host-side checks in the repository root.
The collection script replaces the compact tables with the new
measurements. The local audit rechecks each saved partition and its
input. The terminal scan expects the native little-endian 32-byte
state layout used by the image.

```sh
python3 -B research/A2g/checkpoint.py
python3 -B research/A2g/summary.py --local --final
python3 -B research/A2g/trace.py
python3 -B research/A2g/loading.py
python3 -B research/A2g/audit.py
```

For the committed evidence alone, before a rerun, use

```sh
shasum -a 256 -c experiments/E-A2g/SHA256SUMS
python3 -B research/A2g/audit.py
```

The [manifest](SHA256SUMS) covers the repository histogram source,
solvers, scripts, reports and compact CSV files. Input and witness
hashes appear in the two beam tables. The table-only audit regenerates
inputs, checks continuity, method coverage, arithmetic and CPU totals.
It does not reconstruct plans or independently re-solve a large case.
