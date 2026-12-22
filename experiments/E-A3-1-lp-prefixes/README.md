# E-A3-1 — Set-partitioning LP (pure and with suffix-count cuts) on the sample and the 1k prefix

**Hypothesis (H1, BLACKBOARD).** The set-partitioning LP, certified by an exactly dual-feasible π, is
strictly stronger than R7 on canonical prefixes.

**Source revision.** `tools/lp/colgen.py`, `tools/lpcert/check_dual.py` at commit `009bee3` (branch `a3-lp`).
Image `santa-research-compute:1` (highspy 1.9.0, numpy 2.2.1), `compute/run.sh` defaults (2 CPU, 4 GiB, 300 s).

**Datasets / objective.** Standalone objective `Σ(L+1+max g)`, W=100, L=3, no offset.
- `data/sample_data.json` (sha256 `0ab8c11f…bd92c`, copied from santai `data/` @ `7faa387`).
  **It is NOT the canonical 100-prefix** (checked: its capacities differ from the first 100 canonical
  capacities). Inherited optimum 941 and R7 = 941 refer to this sample.
- Canonical prefix n=1000 of `data/santas_list_capacities.json` (sha256 `1cd1b759…778f`).

**Formulations.** LP = covering form of set partitioning (same value: columns closed under nonempty
subsets, monotone cost). LP+V = LP plus suffix-count cuts `Σ_{g: max g ≥ t} x_g ≥ r_t = max(1,⌈S_t/W⌉)`
(rank-1 CG cuts of the scaled suffix cover rows; they make the relaxation dominate the volume LB).
Exact pricing per m: `(L+1+m) − ν_m − π_m − KS_m(W−c_m)`, ν_m = Σ_{t≤m}σ_t.

**Command.** `compute/run.sh . OUT 'python tools/lp/colgen.py DATA [--n 1000] [--cuts] --out /out/X [--mip 20] [--tlim 240|250]'`
then on host `python3 -I tools/lpcert/check_dual.py DATA OUT/X.cert.json --strict`.
Parameters: D = 2^24, no stabilisation, start columns = singletons, add best column per m with rc < −1e−9.
Column generation stops only when exact float pricing finds no column with rc < −1e−9 over **all** columns.

## Results

| Instance | Variant | CG iters | columns | LP value (float) | **certified LB** (checker, exact) | volume LB | R7 (inherited) | best known UB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| sample (100) | LP | 43 | 1,627 | 927.418 | 928 | 932 | 941 | 941 (inherited optimum) |
| sample (100) | LP+V | 37 | 1,979 | 938.897 | **939** | 932 | 941 | 941 |
| 1k prefix | LP | 83 | 45,270 | 115,117.940 | 115,118 | 115,091 | 115,237 (POC wider: 115,251) | 115,545 (POC best-fit, not re-verified here) |
| 1k prefix | LP+V | 82 | 45,961 | 115,199.020 | **115,200** | 115,091 | 115,237 / 115,251 | 115,545 |

Evidence level: certified LBs are **verified prefix-only standalone LBs** (exact integer recomputation of
pricing over all columns by the independent checker; `dual_feasible: true`, zero repair). Pending A2 review
of the checker. LP values are empirical (floating point). 10k prefix: not attempted (see E-A3-2: the naive
restricted master already costs 197 CPU-s at 1k).

Sample MIP on generated LP+V columns (restricted, not a global bound): plan of cost 944 (18 groups),
validated by `validation/check.py` (plan sha256 `bd5f7887…37dd`); worse than the inherited optimum 941.

**Verifier status.** All four certificates pass `check_dual.py --strict`. Checker self-test
`tools/lpcert/test_check_dual.py` (seeds 1, 2; 600 random tiny instances incl. zero/W sizes, negative π):
exact value agreement with brute-force pricing, `ceil(V/D) ≤ OPT` (subset DP) in every case.

**Resources.** sample both variants ≈ 1 CPU-s; 1k LP+V 197 CPU-s (single thread); 1k LP 76 CPU-s.

**Artifacts** (certificates committed in `certs/`; res/plan JSON kept out of git):

| file | sha256 |
|---|---|
| certs/s100.cert.json | d6060122ba61111604050e32285d5671bf6fe40c99ae2c16e0958f1522f48ae2 |
| certs/s100c.cert.json | fa72ce96900f0bb05311fa42a795191e36ff355ecce33fd3196584ca14ec3671 |
| certs/p1k.cert.json | 3a7958206777e4f0d018291a1839fea9c3aca61bb9d71d5adf386ef5630fbaa4 |
| certs/p1kc.cert.json | cb0a0cae689c23ba25528a9368ab454150668489e03739087dfde62ed54a6d24 |
| certs/s100c.plan.json | bd5f788761467115acb8371a8e78f607dae7b0abfa9ed0da934048c21f7637dd |
| s100.res / s100c.res / p1k.res / p1kc.res | 41e4cd37… / 4e7d5a60… / ec619420… / c8674756… |

**Interpretation.** H1 is **refuted on both tested instances**: LP+V < R7 (939 vs 941; 115,200 vs 115,237).
On 1k the LP+V gain over volume is 109 vs R7's 146 (wider DP 160). The pure LP is weaker than the volume
bound on the sample (928 < 932) and only slightly above it on 1k. See `research/A3/README.md` §4 for why.

**Limitations.** Two instances only; no stabilisation; 10k not run; 1k UB not reproduced.
