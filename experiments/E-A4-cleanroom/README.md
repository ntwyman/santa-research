# E-A4-cleanroom — independent clean-room replay of the optimality certificate

**Status:** ub_a2b reproduced (min_delta = 0, zero omissions). The v14 check is incomplete (budget).

**Hypothesis.** An implementation written only from `research/A2e/certificate.md`
(no A2/A2b/A2e source, no G3/A1e review) reproduces the certificate's final
difference `min{J_0+1, M} = 0` for the incumbent `data/ub_a2b.json` with zero
omitted transitions. It also returns a value ≤ −40 for `data/santa_v14.json`, which is
40 above the optimum.

**Source revision.** `research/A4/cert.cpp` at commit `8b5da0e`
(SHA-256 `42c06c7ce77cd82a51e058aefb9c19aa61bbd9b86c4621451222bf1bbb61780a`) for
both full runs. The `--every` option (commit `7fd6ade`) adds output only and was
used for the block comparison. Driver: `research/A4/run_full.sh`. Input
converter: `research/A4/prep.py`. Tests: `research/A4/test.py`. Specification
review: [research/A4/review.md](../../research/A4/review.md).

**Dataset and objective.** All 300,000 items of `data/santas_list_capacities.json`
at their original indices, standalone (true) objective Σ(4 + max G), W = 100.
Incumbents `data/ub_a2b.json` (F = 10,245,623,436) and `data/santa_v14.json`
(F = 10,245,623,476). Both incumbents were checked with `validation/check.py`.

**Parameters (identical to the certificate).** A = 36, C from p (18 + ⌊p/5⌋, capped at 80),
g_i = 1 iff 8 | i, D = 23, E = 14, K = 20,000 (i ≥ 16,000), 200,000
(1,173 ≤ i < 16,000) and 1,000,000 (i < 1,173). Dominance and exact fill were on.
The run is deterministic, with no seed. Interpretation choices are listed in review.md.

**Command.** From the repository root, with the input `TAG.txt` from prep.py and `cert.cpp` in OUTDIR:

```sh
python3 -I research/A4/prep.py data/santas_list_capacities.json data/ub_a2b.json OUT/ub.txt
sh research/A4/run_full.sh OUT ub        # repeated compute/run.sh jobs, CPUS=1, 240 s CPU each
```

Each job resumes the full frontier from a binary checkpoint (fingerprinted on
the input and parameters). The checkpoints are kept outside Git.

## Results

### Incumbent ub_a2b (certificate configuration)

| Quantity | A4 (this run) | A2 certificate / E007 |
|---|---:|---:|
| Final `min_delta` = min{J_0+1, M} | **0** | 0 |
| J_0 | 0 | 0 |
| M (least stored final price) | 0 | 0 (implied) |
| Dropped E / dropped big-room (width analogue) | 0 / 0 | 0 / 0 |
| Two-smallest-room merges | 89 | 89 |
| Most retained states at one cut | 1,412,903 at cut 202,615 | 1,412,903 at cut 202,615 |
| Retained states summed over cuts n−1..0 | 4,571,666,344 | 4,662,310,653 (−1.94 %) |
| Paid rank cutoffs | 22,142 | 22,824 (−3.0 %) |
| CPU | 1,464 s (7 jobs, 1 CPU each) | ~300 batches of ≤ 205 s |

**Verifier status:** the incumbent was checked by `validation/check.py`. The lower
bound value comes from my implementation, which was tested as described below.
Under the certificate's theorem (§5), and given zero omissions, every feasible
partition costs at least 10,245,623,436 + 0, which equals F(U). **This
independently reproduces the optimality certificate** (computer-assisted:
reviewed argument plus a second, independent implementation).

### Block-by-block comparison with A2 (cuts 300,000 → 245,000)

I took per-1,000-cut rows from a separate replay
(`ub_blocks_300000_245000.csv`) and compared them with `experiments/E-A2e/split20000.csv`.
A2's first batch had the same configuration over this range.

- `min_delta` at the end of each block is identical in **55/55** blocks.
- The paid ceiling J at the block end is identical in 46/55 blocks. Otherwise mine is higher by 1–2.
- Rows per block: mine are 0 to 3.05 % fewer (total 740,540,310 vs 753,765,940).
  Cumulative cutoffs at 245,000 are 4,303 vs 4,453.
- The per-block peak is identical in 23/55 blocks.

**Interpretation:** the clean search appears identical. The global peak is identical
in size and cut, the merges are identical, and the block minima and final values are
identical. A small systematic difference remains in the paid-state population: A2
keeps more paid rows and cuts more often. Probe variants of my code
(cuts 300,000 → 299,000) did not reproduce A2's numbers for any of these choices:
seed-range readings; f without the t' raise; dominance strict, by type or by class;
g-index shifts; and rank-at-K. The certificate text does not determine
which paid keys enter the dominance check or the ranking (review.md items 1–2),
so the aggregate rows and cutoffs are **not expected to coincide exactly**.
Validity does not depend on any of these choices. I did not consult A2's source to resolve the
difference, as the independence rules required.

### Incumbent santa_v14: **incomplete, stopped for budget at cut 24,072**

I used the same configuration with b_i, C and the seeds recomputed from v14. The run
reached cut 24,072 with zero omissions. The checkpoint is resumable. **No bound
value is claimed:** the final value exists only at cut 0.

| Quantity at cut 24,072 | Value |
|---|---:|
| Paid ceiling J | −57 |
| Least stored price | −76 (a frontier price, **not** a bound) |
| States in the frontier | 1,749,528 |
| Peak so far | 1,874,139 at cut 24,075 |
| Retained so far | 8,572,077,212 |
| Cutoffs / merges / dropped E / dropped big | 22,032 / 61,299 / 0 / 0 |
| CPU | 3,842 s in 16 jobs, plus about 60 s for a job killed at the stop |

The v14 search is much heavier than the ub search. Over cuts 65k → 24k its
frontier reaches 0.6–1.9 M states. The ub run covered cuts 74,342 → 2,594 in
two 240-s jobs, with 56k–86k states at those job boundaries. Its prices run up to about 130 below zero, so the
unlimited clean class (all prices ≤ C_i ≥ 36) holds a much wider price band.
In the last job the rate fell to about 1.2k cuts per 240 s. Finishing would need
an estimated 1–1.6 more CPU-h, over A4's 2 CPU-h budget.

Two observations bear on the eventual check:
- J is already as low as −105 (cut 55,892). If J_0 ends at −41 or below, the fallback J_0+1 alone
  makes the value ≤ −40, and the check says little about M.
- A value > −40 would be an overestimate. It would refute the implementation or the theorem.

**To resume** (same build and platform; `v14-resume/` is kept untracked in this directory):

```sh
D=experiments/E-A4-cleanroom/v14-resume; chmod -R a+rwX $D
CPUS=1 compute/run.sh "$PWD" $D "/out/cert-v14 --input /out/v14.txt --ckpt /out/v14.ckpt --csv /out/v14.csv --cpu-limit 240"
# repeat while it exits with status 3 (CHECKPOINT); the final line is RESULT ... min_delta=...
```

## Small-instance tests (tools/oracle exact optimum)

`python3 research/A4/test.py BIN NCASES SEED` ran in the container on 2–12
items. The size families were mixed, mostly twos, heavy, tight-to-100 and small.
Each case used four incumbents: optimal, all singletons, random first fit, and
optimal with a group split. The recorded final pass is in
[tests.txt](tests.txt): seeds 41 (500 cases, default families) and 42
(200 cases, zero-ceiling family), with `cert.cpp` at `7fd6ade`.

- **Exact mode** (A = 10⁹, D = 40, unlimited K): the reported value equals
  OPT − F(U) **exactly** for all 1,980 + 788 incumbents (1,794 suboptimal).
  This held with dominance and exact fill on/off in all four combinations, so
  the transitions, reservation choices and identity (1) reproduce exact optima.
- **Certificate defaults:** the value equals OPT − F(U) in every case (no overestimate).
- **Random small parameters** (A, C base/cap/divisor, g period 1–8, K = 1–5,
  D = 2–23, E = 1–14, with or without dominance or exact fill), plus a zero-ceiling family
  (C ≡ 0, g every step): 15,562 runs with zero omissions and **no overestimate**.
  The value was < 0 in all 9,738 runs with a suboptimal incumbent.
  1,994 runs were strictly below the gap, so seeds, cutoffs and merges
  were exercised: 6,217 + 2,547 runs had paid cutoffs and 1,369 had merges.
  Runs with dropped transitions (small E) were excluded, as the theorem requires.
- **Differential:** with unlimited K and no merges, dominance and exact fill on/off give identical values
  (3,900 checks). With merges at small D, values can legitimately differ: merges relax the bound.
  My first version of this test wrongly expected equality there; the counterexample
  was traced to merges, not to a bug.
- Earlier batches (seed 23: 500 cases; seed 31: 300 zero-family cases) also passed.
- **Mutation tests** (150–400 cases each) caught 7 of 10 deliberate bugs:
  - paid-seed price +1;
  - paid-seed room −1;
  - no e = b_i seeds on a ceiling rise;
  - h test off by one;
  - paid seed priced from C;
  - f raise t' + 1;
  - skipping openings when the item fits.

  The test-power limits are these:
  - Clean-seed price +1 and f without −g are **not detected** on ≤ 12 items, even in the
    zero-ceiling family. They change the reported value in a few cases but never above the
    true gap. These two components rest on the proof review and code inspection only.
  - `J = v` (ties retained) was not detected. It is not a bug: any J ≤ Ĵ with full retention is admissible.

## Limitations

- This is not a formal proof. It has the same theorem and different code; both
  implementations share the certificate's argument.
- Memory was not instrumented. The live container use of the v14 run was 123 MiB at 80k states.
  For the 1.41 M-state peak, the table layout (40 B per state, two tables,
  77 MB of lookahead arrays) gives an estimated ≲ 0.5 GB, within the 4 GiB limit.
- Bulky checkpoints are not in Git. Only the v14 resume set is kept on disk (untracked).

## Resources

Total A4 container CPU is about 6,700 s (1.87 CPU-h, within the 2 CPU-h budget):

| Item | CPU |
|---|---:|
| ub full run | 1,464 s |
| v14 partial run | about 3,900 s |
| Block-comparison replay and probes | about 280 s |
| Speed probe | 100 s |
| Oracle and mutation test batches | about 970 s |

All jobs used `compute/run.sh` (no network, 1–2 CPUs, 4 GiB, ≤ 300 s wall).

## Artifact hashes (SHA-256)

| Artifact | SHA-256 |
|---|---|
| `research/A4/cert.cpp` (full runs) | `42c06c7ce77cd82a51e058aefb9c19aa61bbd9b86c4621451222bf1bbb61780a` |
| `research/A4/cert.cpp` (tests, `7fd6ade`) | `0198441d31f47bc6aab94347be4ce6a3d356e1bcf558571767a312584543f23d` |
| `research/A4/test.py` (final tests) | `f4f52d2daeaebb0e3972726159390491e3ac8eca6292b09026a88081b415c978` |
| ub input `ub.txt` (prep.py) | `6028e9f170bd78ee99de7f897e7ef19e6a072e20e866a791cf822bfe081860ad` |
| v14 input `v14.txt` (prep.py) | `09235dfcda3d6eff1df5c748459be054472b5350c9ecc0613a538a7eef056b49` |
| `ub.csv` | `560c57bd9407bad61d4fa20dffca7f3f998f7ca68eb29543d68066f70815b912` |
| `ub.log` | `160f6f0b22051c93ace2259ba458123ee1ffed18f0e043b4e2d4ea2cd478caed` |
| `v14.csv` | `e94bd8727dca5cd5635171b70a2db84c46a23bc3364b89c8dddc440dcfa95583` |
| `v14.log` | `3694bf8a67349fb58971f5435387608b4dcca1ead1f21a9db6483f43c4a3b030` |
| `v14-resume/v14.ckpt` (untracked, 70 MB) | `e8d223603ea37c9cfe0b99a0a3b727d387d85c13d22ebca248c43c116fc383bd` |
| `v14-resume/cert-v14` (untracked, aarch64 build) | `1ab6952ec4b9dfa14eb917c7f9a4aaa69863657170e9f4344188025439076eba` |
