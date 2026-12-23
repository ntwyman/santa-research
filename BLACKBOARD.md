# Blackboard

Hypotheses, findings, decisions and queue. IDs are stable. Status: open / active / supported / refuted / retired.
Author ≠ sole reviewer. Global claims need a theorem + independent review + full replay (start_here.md §5).

## Framing (lead, from start_here.md §2)

F(P) = L·B_0 + Σ_t B_t with B_t = #groups with max ≥ t; B_t ≥ ⌈S_t/W⌉. Excess over volume LB = (L+1)·x_0 + Σ_{t≥1} x_t,
x_t = B_t − ⌈S_t/W⌉ ≥ 0. Current UB−volume = 47,630; R7 claims 41,611 of it is forced; 6,019 open.

## Hypotheses

| ID | Statement / question | Owner | Reviewer | Status | Depends |
|---|---|---|---|---|---|
| H0 | Inherited R7 LB 10,245,617,457 is a valid global bound | santai (inherited) | A2 (adversarial), A1 (proof audit), G1 (Gemini) | **ACCEPTED** (D7) — G1 ACCEPT sound for all K≥1; earlier: E001 replay reproduced; A2 adversarial: 0 overestimates in 5,832 comparisons over 648 certified optima (493 pooled, 98 merge, 196 aggregate-exit), negative controls caught; A1 author-audit: no soundness gap, consolidated invariant in research/A1/r7-audit.md; independent Gemini review G1 running | — |
| H1 | LP relaxation of set partitioning (columns = feasible groups, cost L+1+max) is strictly stronger than R7 on canonical prefixes; any dual-feasible π gives a checkable certificate LB=Σπ, since exact pricing over all columns is a knapsack per max index computable in O(nW) total | lead | A3 author, A2 review | **refuted** (A3, d997ee6): LP 928/115,118; LP+suffix cuts 939/115,200 < R7 941/115,237 on sample/1k | — |
| H2 | R7 loss is dominated by pooling/aggregate fictitious states; a representation that keeps witness-compatibility (e.g. incomparable envelopes) closes a measurable part of the gap without state blow-up | santai r8–r11 | A1 | open | H0 |
| H4 | Exact offset-preserving local re-optimisation over windows larger than santa's (≤28 groups), targeted by LB/excess diagnostics, can find v14 improvements (existence shown by F3 near 111k) by our own methods | lead | A2 | **supported** (A2b 004793f): six exactly re-optimised windows (≈1.4k indices, ~300 groups each, residual-slot limit D 9–15, excess limit E 2–4) save 3+4+6+16+8+3 = 40 → UB 10,245,623,436 | F3 |
| H6 | (A1 R1) Most of R7's 6,019 is trim loss: K-scaling on suffix windows (last 2k gap 27/14/7/7 at K=2k/8k/32k/64k; last 10k 171→94 at 2k→8k) predicts full K=8192 gap ≈3,300 (gain ≈2,700). Falsified if full K=8192 gain < 1,000 | A1 | G1 validity for all K; replay by 2nd engine | **supported** (E003): full K=8192 = 10,245,620,055 on both engines, +2,598. E004 K=32768 running | H0 |
| H5 | Lagrangian hybrid (A3 §5): F ≥ Σπ + Σ_m min(0,rc*_m(π,σ)) + DP_σ, DP_σ = R7 DP with per-position weights σ_t ≥ 0. Contains R7 and LP+cuts as special cases. Needs (a) proof that R7 holds for arbitrary σ ≥ 0, (b) cheap test on 1k at (π_LP,σ_LP): gain > 37.98 over Σσr beats R7 | A3 | A1 (proof), Gemini (proof), A2 (checker) | **parked** (A3b fa45211): gain 0 at (π_LP,σ_LP); on R7→LP segment falls monotonically 115,237→115,200 on 1k. Mechanism: σ_LP>0 only where LP has zero excess; DP places integral excess where σ=0. Weighted engine kept (`tools/hybrid/`). Full bundle ascent not funded | H0 |
| H7 | State selection at trim (which K−1 states stay exact) can raise the final R7 bound at fixed K (G2 counterexamples). Every selection rule is valid (G1 §1.3(c)). Open question: is there a cheap rule that gains at scale? A1's Pareto/dominance/coarsening variants gave ~0 at K=2048 (G8) | G2 | A1c (oracle-tested) | **retired for cheap rules** (A1c 4111866): fill/credit/lookahead-1,2/coarse gain ≤ +1 at fixed K, cost 2–2.5× CPU; 4×K beats all by 13–112 at equal CPU | H0 |
| H8 | R7 with H=C=5 and large K closes much of the remaining gap (window scaling suggests full-data gap ≈700 at K=98,304) | A1 | E006 replay both engines | active: E006 running | H0, F18 |
| H9 | A2e "two-ceiling last-return" incumbent-relative relaxation proves LB = UB = 10,245,623,436 (global optimality of A2b plan) | A2 (Codex) | G3 (Gemini proof), A1 (Claude proof + adversarial tests), lead replay | **Under review** — G3 (Gemini, a8957d8): ACCEPT-WITH-CONDITIONS (proof sound, implementation faithful: clean-room Python DP bit-identical on 60 cases + long slices, 41,817 adversarial checks 0 overestimates, 3 mutants caught); condition = full independent replay → met by E007. Awaiting A1e (Claude adversarial + proof) before acceptance | F5-like; new method |
| H3 | Boundary decomposition: exists a provable contraction/charging rule that lets exact local bounds on blocks be summed into a global bound despite crossing groups | lead | A1 | **retired as bound route** (A1 R3 theorem: summed interval bounds ≤ global DP pooled at same cuts); kept only as checkpointed-certificate format for parallel replay | — |

## Findings
- F1 (lead, 2026-12-22): canonical data and v14 hashes match charter; independent checker `validation/check.py` (no shared code) gives v14 = 10,245,623,476, 68,247 groups, volume LB 10,245,575,846. Reproduced.

- F2 (lead): E001 — R7 LB 10,245,617,457 reproduced by both santai engines in fresh sandbox (clang 14), 380 CPU-s. Reproducibility only.
- F3 (lead): E002 — an external valid plan (reference only, not adoptable) costs 10,245,623,436 = v14 − 40. v14 is NOT optimal. Net gain localised: [111k,112k) −17, [59k,60k) −6, [125k,126k) −6, others small.
- F4 (A2, 7ad0322): independent exact oracle (subset DP + enumeration + physical-residual certifier) in `tools/oracle/`. R7 empirical pass; suite catches inflated bound, cost-only truncation, suppressed aggregate exits. Evidence local to instances.
- F5 (A3): certificate theorem — for any π and σ≥0, F ≥ ⌈Σπ + Σσ_t r_t + Σ_m min(0,rc*_m)⌉ (distinct groups have distinct maxima). Lead checked proof: correct. Exact O(nW) checker `tools/lpcert/check_dual.py`, ~1 CPU-s on 300k; reproduces volume LB. Not yet attacked by A2.
- F6 (A3): `data/sample_data.json` (100 items, opt 941) is NOT the canonical 100-prefix.
- F7 (A1, 73ef1b2): exact identities — excess over volume LB is a ±1 walk; excess = (size-weighted item→leader distance + leader-weighted waste − rounding credit)/W (=47,630 on v14). Proofs use only: sizes 2 or 5k, 5|W, 0<c≤W, L≥0.
- F8 (A1): partial gap G(a) grows ~linearly (114–328 per 10k, mean 202): no concentrated region. Partial LB ≤ v14 partial at all 600 checkpoints.
- F9 (A1): three sound trim refinements falsified at K=2048 (Pareto cost/waste pools +0/+3; dominance filtering +0; graded coarsening +1 at 2× CPU). Loss is the single defragmented pooled state at the cut.
- F10 (A1, hazard): an unsound DP variant passed "LB ≤ v14 at every checkpoint" while reporting fake gains — UB-consistency cannot detect unsound pruning; every DP change must pass `tools/oracle/` exact tests.
- F11 (A2b): new verified UB 10,245,623,436 (= reference plan cost, but structurally distinct: shares 37,381 groups with reference vs v14's 37,535; 173 of 952 new groups coincide). Exact window neighbourhoods of ~300 groups beat santa's exhausted ≤36-group neighbourhoods. Tighter excess limits (E=2) missed gains.
- F13 (A2c, a110a68): all 300 disjoint 1k-index windows (leader-grouped, ~200–250 groups, D=12/E=4, two at D=15) of the accepted UB are conditionally locally optimal; 4.24 CPU-min for the full grid. Positive control: fixed boundaries missed a 16-min v14 gain that shifted endpoints recover. Excess-peak ranking put 5/6 known targets in v14 top 16.
- F14 (A1b, 9f9c8fd): on suffix windows m=500..2000, R7 K=32768 = exact floor (K=8192 loses 0/0/3/7); UB is exactly optimal on 5 consecutive freed sets covering the last ~4k items (conditional mode, 372 brute-force checks). Geometric fit of K-scaling (gain ×0.449 per 4×K) → conjecture: UB slack ≈1,260 (range 500–2,000), LB loss at K=32768 ≈950.
- F15 (A1b) — **REFUTED as a theorem by G2 (83c7b28; lead re-ran verify_ce.py: 3/3 PASS)**. Counterexamples at H=C=4: CE1b c=[65,60,95,35,65,5,60], K=2: R7 30, alternative selection 33 = OPT; CE2 single trim with credits, K=4: 22 vs 23. Holds only for a single isolated trim, single credit class, uniform waste. Original claim: cost-ranked trim already gives the pooled state the max achievable cost; no alternative ranking can raise it, so cost-to-go ranking cannot reduce pooling loss. Fix must reduce pooled capacity.
- F16 (A2d, d40616c): UB conditionally locally optimal on half-shifted 1k grid (301 windows) and aligned + shifted 2k grids (301 windows, covering every adjacent 1k pair); positive controls recover all six v14 gains (40). 37.2 CPU-min. Tension with F14's slack estimate (~1,260): either the slack needs rearrangements longer than 2k indices / outside D,E limits, or the K-extrapolation overstates slack. E005 (K=98,304) discriminates.
- F17 (E005, both engines — confirmed): R7 K=98,304 = 10,245,621,297, only +75 over K=32768 (predicted ≈520; ratio 0.064 vs 0.449 before). 11,600 CPU-s, 341 MB. Trim loss is nearly exhausted on full data; the geometric fit (F14) is falsified. Remaining 2,139 gap is either structural R7 loss not controlled by K (aggregate H=4/C=4 clipping, ten-slot merge, reservation relaxation) or real UB slack requiring rearrangements beyond 2k windows (F16).
- F18 (A1d, 578dd22): at large K the binding relaxation is the aggregate exit at e ≥ H (156 exits vs 48 pools on the H=4 K=32768 path), not trim pooling. H 4→5 at K=32768 on full data: +635 → 10,245,621,857 (A1 instrumented engine; replay E006 running). 10→16 slots: +1; H=6: 0 (10k window). At H=5 K-scaling works again (30k window gap 188→121→54). Gap per 10k block 2–132; worst [60k,70k), [200k,210k), [40k,50k), [20k,30k). G1 conclusion covers 3≤H≤5, C≤H, all K → no new proof obligation.

## Decisions
- D1 (2026-12-22): Operator preflight confirmed by Nick (subscription, $0 API). Specialists launched via Paseo.
- D2: Computation runs in `compute/run.sh` Docker sandbox. Old controller git-publication unit tests excluded from R7 replay (need git; not scientific).
- D3 (2026-12-22, Nick approved): E002 diagnostics may target our own local re-optimisation (e.g. [111k,112k)); plans found must be built solely by our methods, never from the reference plan contents; reports disclose the targeting source.
- D4 (2026-12-22, Nick approved): Antigravity (Gemini) may be used. Quota currently replaced by a fixed credit allotment → use sparingly, for third-family independent review of consequential claims (R7 proof, LP certificate), within the 3-specialist cap.
- D5 (2026-12-22, Nick approved): R7 full runs at K=8192 on both engines; if gain ≥ 1,500, K=32768 runs (~1 CPU-hour each, parallel chunks allowed) without further approval.
- D6 (lead): promote A2b plan as accepted UB (strict improvement, independently validated). v14 retained as previous.
- D7 (lead): accept R7 LB 10,245,617,457 as project checkpoint. Basis: precise statement + 2 independent proof audits (A1 Claude, G1 Gemini; G1 part 1 committed 3a6372a before reading A1), adversarial testing (A2 Codex), 2 full replays. Not machine-proved. Accepted gap 5,979. Validity for every K ≥ 1 (≤100,000 per code guard) covers E003.
- F12 (G1): A3b's nth_element-tie concern is unfounded (strict `cost < cut`); G1 part-1 proof also discharges H5 Claim W for σ ≥ 0. Code limits: K ≤ 100,000, H ≤ 5 (widen types beyond).
- D8 (lead): accept R7 K=8192 LB 10,245,620,055 (same accepted proof, valid for all K; two engines agree). Gap 3,381.
- D9 (2026-12-22, Nick approved): cycle 2 budget 4 CPU-hours (beyond E004). Allocation: A2c UB sweep ≤150 CPU-min, A1b gap split ≤60, lead reserve 30. Nick open to more if useful.
- D10 (2026-12-22, Nick approved): R7 K=98,304 on both engines (~7 CPU-h, beyond the D9 cycle-2 budget). E005.
- D11 (lead): accept R7 K=32768 LB 10,245,621,222 (E004, both engines agree). Gap 2,214.
- D12 (2026-12-22 ~20:45 GMT, Nick): push main to GitHub after accepted checkpoints (done: a9ce159). Nick offline ~12 h; all CPU allocations pre-authorized for that window (local compute only; no paid credits/permission changes).
- D13 (lead): accept R7 K=98,304 LB 10,245,621,297 (E005, both engines agree). Gap 2,139. No further K increases planned.

## Queue
1. Finish E001 (R7 full replay, both engines). 2. A1/A2/A3 first-cycle assignments (see STATE.md). 3. H4 targeted exact window re-optimisation — launch when a specialist slot frees.
