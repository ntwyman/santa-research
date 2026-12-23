# A4b — Independent review and stress test of the A2g generality results

Reviewer: A4 (Claude), cycle 5. Branch `a4b-general-review`. All lower bounds below
were computed with **my own** implementation (`research/A4b/cert.cpp`). It is my A4
clean-room `cert.cpp` generalised to capacity W and loading L. I used A2g's
material only for inputs (regenerated with A2g's `data.py`, hash-checked),
for incumbents (A2g's plans, re-validated by my checker) and as the claims under test.
Data, per-run tables and hashes are in [experiments/E-A4b](../../experiments/E-A4b/).

## Verdict per A2g claim

| # | A2g claim | Status | Evidence |
|---|---|---|---|
| 1 | 21 W=100, L=3 trials (1k ×9, 10k ×9, 100k ×3): H9 closes 20 on the first plan and 21 after one retry | **Confirmed** (independent code) | All 21 replayed. My lower bound equals A2g's H9 bound in every case and equals the best checked plan. iid-100k: −14 on the first plan (LB 1,143,536,458) and 0 on the retry plan. |
| 2 | Fixed 300k instance optimum is 10,241,253,958 | **Confirmed** | Final difference 0, 0 drops, 0 merges, 22,857 paid cutoffs. 1,196 s CPU (7 jobs), 131 MB peak RSS. |
| 3 | 60/60 grid points (W ∈ {90,95,100,105,110}, L ∈ {0,1,3,10}, n=1k) close | **Confirmed** | All 60 replayed (57 new points + 3 shared with the main series). 60/60 lower bounds are identical to A2g's and equal the checked plan's cost. |
| 4 | Every H9 scan has zero D/E omissions and zero width merges | **Confirmed** for my implementation | 80/80 runs: dropped_E = dropped_big = 0 and merges = 0. |
| 5 | Loading-cost curves (`loading.py`), e.g. runs/W=110: opt(L) = min(106808+211L, 106810+210L) | **Confirmed** | The argument is sound (below). My bounds for L = 0, 1, 3, 10 are 106,808 / 107,019 / 107,440 / 108,910, and each equals the formula. |
| 6 | `general.md`: H9 is valid for every W divisible by 5 and every L ≥ 0, with W/5 units per opening, W in the slack and seeds, and L+1 in both lookaheads and the scan | **Confirmed** (argument reviewed, and tested) | My generalisation follows exactly these substitutions. Oracle tests on W ∈ {10,…,120} and L ∈ {0,…,1000}: 1,032 exact-mode equalities and 5,763 random-parameter runs, with no overestimate. |
| 7 | `general.md`: mixed-reservation extension for general sizes (paper only) | **Argument checked, not implemented** | The pigeonhole packet split and the purchase-order argument are correct as written (below). Not tested at scale. |
| 8 | "The evidence supports trying H9 on this family with new orderings" | **Confirmed, with a sharp scope limit** | Holds for canonical-like laws (max incumbent excess b ≤ 2, few items > W/2). It **fails** on the hard families below. |
| 9 | R7 comparisons, beam/R7 costs, fixed-K control | Not reviewed | Outside my implementation. A2g's R7 numbers were not replayed. |

There are no refutations: no A2g bound disagrees with mine, and no plan is invalid.

## 1. Replay of A2g's claimed optima

- **Inputs.** `research/A4b/gen_a2g.py` regenerates all 22 distinct inputs with
  A2g's `data.py`. All SHA-256 values match `upper.csv`.
- **Incumbents.** All 80 plans (79 first plans + the iid-100k retry), copied from
  A2g's `local/`, were checked by `research/A4b/check_any.py`. It is a
  `validation/check.py`-equivalent for arbitrary W and L, and on the canonical
  data it reproduces the trusted checker's cost and volume bound. The checks are
  strict int types, nonempty groups, range, uniqueness, coverage, capacity and exact objective.
  All 80 are valid, and their costs equal the claimed UBs. Plan hashes match.
- **Bounds.** My `cert.cpp` used the certificate parameters (A=36, the C policy,
  g = 1 at 8 | i, D=23, E=14, K = 20k / 200k / 1M) with each instance's W and L.
  **80/80 lower bounds are identical to A2g's H9 values**
  ([a2g_replay.csv](../../experiments/E-A4b/a2g_replay.csv)). The sample covers
  everything, not a stratified subset: all three 100k instances, the 300k instance,
  all nine 10k instances, all 66 1k points, and the iid-100k instance under both
  of its incumbents.
- **Cost.** 300k: 1,196 s and 131 MB. 100k: 444–547 s each, 65–73 MB RSS. 10k: 96–237 s each, 36–59 MB. 1k: a few seconds.

Evidence level: the large equalities are now **checked by two independent
implementations** of the same reviewed theorem, with independently checked plans.
They are not formally verified.

## 2. Review of `general.md`

- **Twos with W ≡ 0 (mod 5).** The old group's room after its ordinary items is a multiple of 5
  and at least 2t. Then 5⌈2t/5⌉ fits, with packets of 10 plus one pair (r ∈ {1,2}) or one more packet (r ∈ {3,4}). ✔
  Identity (1) becomes 5ΣR + 2c + w = We + s, and with s < W every placement still has e ≥ 0. ✔
- **L.** Weight L+1 at cut 0 in the scan, h and f. Monotonicity in e needs only
  positive weights, so L ≥ 0 is enough. ✔ The p-update coefficient 4 is policy, not proof. ✔
- **Seeds.** T = We + s − 2c. The clean room is T/5 and the paid room is ⌊(T−1)/5⌋. Their waste stays in the class. ✔
- **Representation limits.** My key keeps the room multiplicities 1..23 and two rooms ≥ 24. Openings need W/5 − x ≤ 23, so **W ≤ 120**.
  Overflows are counted (`dropped_big`) and must be 0.
- **E.** The excess limit must cover max b and the excess that relaxed paths reach.
  W ≤ 120 with E = 14 was fine for the A2g data. It is **not** fine for small W:
  see smallW30 and W50 below, where dropped_E > 0 at E = 14.
- **Mixed reservations.** Split each old group's exceptional items into blocks
  of at most q items with mass divisible by q (pigeonhole on q+1 prefix sums mod q). Only the last
  block rounds up, and the total fits the old group's room, a multiple of q. ✔
  The purchase rule (consume a credit if one exists, otherwise buy the unused packet
  with the highest old maximum) always finds a packet with maximum ≥ i. Requests of type j in groups
  with max ≥ i number at least (#copies with index ≥ i) = consumed + 1, and all purchased
  requests are already consumed at an uncovered copy. ✔
  The "q·ΣR + a·c + w" invariant and both seed formulas follow. I agree it is correct. It is unimplemented here.
  The state count warning in `general.md` (credit vectors) is accurate.

## 3. Hard families (my design)

I generated 14 families with `research/A4b/families.py`, all in the canonical
alphabet (2 or multiples of 5, W ≡ 0 mod 5):

| Family | Construction | What it stresses |
|---|---|---|
| heavy30, heavy60 | 30% / 60% items in 55..95, the rest from the canonical histogram | items > W/2 force their own groups: the volume bound is loose and rooms accumulate |
| runs20, runs200 | blocks of identical sizes, mean length 20 / 200 | long runs, poor volume packing, high b |
| twos60 | 60% twos | the reservation layer and the paid class |
| half | 45 / 50 / 55 with 10% twos | sizes around W/2 |
| asc, desc | canonical histogram sorted by index | adversarial ordering, high b |
| saw40 | alternating blocks of 40 × 55 and 40 × 45 | b peaks (up to 18), deliberately adversarial |
| smallW30, W50 | W=30 (sizes 2..30) and W=50 (canonical sizes) | sizes large relative to W |
| L0, L1000, W120 | canonical i.i.d. with L=0, L=1000 and W=120 | the generalised weights and capacity |

**Incumbents** came from my own primal beam (`research/A4b/beam.cpp`). It uses the same
reservation transitions with traceback, keeps K states by price + volume projection,
and allows pairs only below index 3000. It has no width limit: the heavy families keep hundreds of open rooms.
Every plan was checked by `check_any.py`. On A2g's 1k instances it matches A2g's
optimal plans. On fixed-10k (K=4096) it matches. On runs-10k it is 23 worse.

**Small-n validation** ([fam_oracle.py](fam_oracle.py), n = 6–12, 12 instances per family, E=30):
504 certificate runs against the `tools/oracle` subset optimum, using the beam, optimal and singleton
incumbents. There was **no overestimate**. All 504 closed, and the beam was optimal in all 168 cases.

### Results

Notation: "default" means the certificate's parameters (A=36, C ≤ 80, K as in D14, D=23, E=max(14, max b+4),
or 40 where stated). **"Exact"** means the same theorem with **A = 10⁹** (so C_i = A for i ≥ 1, and C_0 = 0), unlimited K
and D=80. In exact mode no seed survives (seeds = 0 in every run) and no merge occurs. The run is then a pure
branch-and-bound over physical reservation paths, with the volume lookahead and terminal target d₀ ≤ 0. A
negative exact-mode value is therefore both a valid bound and the price of a real plan, which I did not reconstruct.
Each run was capped at 1–5 jobs of 200 s.

| Instance | Incumbent above volume / max b | Default | Exact (A=10⁹) | CPU s / peak RSS | Reading |
|---|---|---|---|---|---|
| twos60-2000 | 111 / 1 | **0** | – | 2 / 10 MB | closes |
| L1000-2000 | 180 / 1 | **0** | – | 10 / 20 MB | closes |
| W120-2000 | 118 / 1 | **0** | – | 15 / 21 MB | closes |
| L0-2000 | 181 / 1 | −10 | – | 10 / 18 MB | **closes** after a wider beam (K=32768) found a plan at 457,898 = LB |
| half-200 / half-500 | 122 / 3; 337 / 4 | **0 / 0** | – | <1 | closes |
| half-2000 | – | blow-up (9.5 M states at cut 1525, 513 dropped_big) | – | 201 / 1.7 GB | fails |
| heavy30-200 | 115 / 2 | −2 | – | 2 / 27 MB | **closes** after a wider beam (8,514 = LB) |
| heavy30-500 / -2000 | 496 / 4; 1428 / 3 | blow-up (2.1 M at cut 103; 9.5 M at cut 352 after 1,005 s) | blow-up (18.9 M at cut 455; 6.2 M at cut 1938) | ≥ 1,100 / 2.9 GB | fails in both modes |
| heavy60-2000 | 136,751 / 134 (E=138) | blow-up (12 M states at cut 1891) | – | 217 / 1.1 GB | fails |
| saw40-200 | 1768 / 18 | blow-up, 5,835 dropped_big | – | 210 / 2.9 GB | fails |
| saw40-500 | 2263 / 12 | −101 (D=23); −45 (D=80) | **0** in < 0.01 s | – | **certified optimal by exact mode**; default is loose |
| saw40-2000 | 10,969 / 13 | blow-up (8.5 M states, 6 dropped_E) | **0** in 0.01 s | 207 / 1.2 GB (default) | **certified by exact mode**, default fails |
| smallW30-200 | 42 / 1 | **0** | – | <1 | closes |
| smallW30-500 | 619 / 4 | −161 | **0** | 0.05 | exact certifies; default loose by 161 |
| smallW30-2000 | 2280 / 5 | E=14: 28 dropped_E (invalid); E=40: −489 | **−43** | 8 / 36 MB | exact: a plan 43 better exists, opt = 908,873; default loose by 446 |
| W50-200 | 220 / 3 | **0** | – | <1 | closes |
| W50-500 | 954 / 6 | −286 | **−113** | 4 / 37 MB | exact: beam 113 above opt = 58,357; default loose by 173 |
| W50-2000 | 7514 / 9 | blow-up, 34,869 dropped_E (E=14) | – | 399 | fails |
| runs20-200 | 277 / 5 | −115 (D=23 with 121k merges, and D=80 with 0 merges) | blow-up (31 M states at cut 93, 3.6 GB) | 5 / 72 MB (default) | **open**: −115 is a valid bound, but a wide beam doesn't improve the plan |
| runs20-500 / -2000, runs200-2000 | 1505 / 12; 17,741 / 17; 55,695 / 74 | blow-up (6–17 M states, up to 29.5 M merges) | – | ~210 each / 0.8–2.3 GB | fails |
| asc-2000, desc-2000 | 38,547 / 60; 29,377 / 68 | blow-up (11.7 M / 15.7 M states) | – | ~210 / 1.4–1.8 GB | fails |

All "blow-up" rows stopped at their job cap with a growing frontier. They give no bound. They are evidence of
intractability within ≈ 200–1,000 s, not proofs of it.

## 4. Map: where the method works and where it struggles

**Works (closes cheaply, ~linear cost):**
- Canonical-like laws: the fixed/iid/runs histograms of A2g, at every tested length up to 300k.
- Twos-heavy inputs (twos60).
- Any L from 0 to 1000, and W = 90…120.
- In each case the incumbent's max excess b is ≤ 2, items > W/2 are rare, and the room array never saturates
  (0 merges).
- Cost: about 4–5 ms per item at 100k–300k, with RSS ≤ 131 MB. The 10k cases cost 10–24 ms per item because they lie entirely in the K = 200k region.

**Struggles: three distinct failure modes.**
1. **Room-array saturation.** Many items > W/2 each open a group that keeps a residual room (heavy30/60,
   half, saw40, sorted orders). The D=23 array fills up, so the two-smallest merge fires millions of times. That
   relaxation makes paths cheaper than any real plan (stored prices −150…−400, and −2,400 at W=50) and the clean frontier explodes
   (5–24 M states, 1–3 GB) within a few hundred cuts. Raising D removes the merges (saw40-500: −101 → −45),
   but the clean class has no K limit, so the frontier stays large.
2. **High incumbent excess (b ≫ 2).** Long runs, sorted orders, small W and heavy items all make the volume bound
   loose: max b = 5 … 134. Returns then need e up to b, and seeds at C+1+(e−b) undercut the incumbent by up to
   b per step. E must be at least max b plus a margin, or transitions are dropped (smallW30, W50 and saw40 had
   dropped_E > 0 at E = 14). Even with a valid E the default policy leaves large residuals
   (−161, −286, −489) that exact mode shows are mostly relaxation slack.
3. **Weak incumbents.** My beam can be up to 113 above optimum (W50-500) or 43 above (smallW30-2000). There
   the certificate correctly reports a negative value. This is the intended behaviour, but it is not a closure.

**Exact mode is a useful complement.** On structured inputs with a good incumbent, A = 10⁹ (unlimited ceilings,
no returns) certified saw40-500, saw40-2000 and smallW30-500 in under 0.1 s each, where the default policy failed
or left −45…−161. It also exposed real improvements (W50-500, smallW30-2000). It fails on heavy30 and runs20,
like the default policy. **Recommendation:** for new instance classes, try a short exact-mode run first. If it
blows up, fall back to the default ceilings. Treat a negative exact-mode value as a signal to improve the
incumbent; a plan at that price exists.

## 5. Parameter changes for other W, L (state of my cert.cpp)

- `--W` must be a multiple of 5 with 10 ≤ W ≤ 120 (key layout). `--L` ≥ 0 sets the terminal weight to L+1 in the scan,
  h and f. W/5 units are used per opening and W in V, s, identity (1) and the seeds.
- Dominance tests room sums ≤ min(W/5 − 1, 23). For W=100 this is 19, the same as the certificate.
- E must be ≥ max b + margin. I used max(14, max b + 4), or 40. Every run must report dropped_E =
  dropped_big = 0, or it is not a certificate.
- A, the C policy, g, D and K are unchanged unless stated. These are all policy choices under the same theorem. The theorem
  needs only C_0 = 0, C_i ≤ C_{i+1} + 1, J_i ≤ min(C_i, J_{i+1} + g_i) and g ∈ {0,1}.
- Assumptions kept: canonical alphabet (2 or multiples of 5), W ≡ 0 (mod 5), L ≥ 0. A2g's mixed-reservation
  extension was not implemented.

## 6. Tests of my generalised cert.cpp

- [test.py](test.py) (A4 suite generalised): 260 cases, W ∈ {10,15,20,30,45,50,60,90,95,100,105,110,120},
  L ∈ {0,1,3,10,100,1000}, n ≤ 12.
  - **1,032/1,032** exact-mode values equal OPT − F(U), with dominance and exact fill on or off.
  - 5,763 random-parameter runs with no omissions and **no overestimate**.
  - All 3,597 runs with a suboptimal incumbent detected it.
- [fam_oracle.py](fam_oracle.py): 504 runs on the hard families at n ≤ 12, with no overestimate.
- The A2g replay is itself a large differential test against an independent implementation: 80/80 identical.

## Limitations

- The generalisation to W and L, the beam and the family experiments are mine alone, with **no independent
  review**. The family closures (including the exact-mode certificates) are author-only.
- The exact-mode claim "a negative value is attained by a plan" rests on seeds = 0 and merges = 0. I did not
  reconstruct those plans.
- The families are single seeds at n ≤ 2000. The blow-ups were observed under job caps. A larger budget
  might finish some (but heavy30-2000 had already used 1,005 s for 1,648 cuts with a growing frontier).
- Host contention (another agent's Lean build, load ≈ 500) made wall times unreliable. CPU figures are process CPU.
