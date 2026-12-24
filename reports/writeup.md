# Certified optimum for a 300,000-item ordered capacitated partition problem

*Write-up, santa-research, 2026-12-24. Every figure has a record in this repository (see `STATE.md`, `BLACKBOARD.md`).*

## 1. Problem

The data are ordered integer sizes c₀,…,c₂₉₉,₉₉₉. Each size is 2 or a positive multiple of 5 that is at most 100, and the total is 6,824,638.
Partition the indices into groups, each with total size at most W = 100, and minimise

F(P) = Σ_groups (L + 1 + max index), with L = 3.

Groups may interleave arbitrarily. Positions matter, and equal sizes at different positions are distinct items.
The objective is the delivery time on one road: one round trip per group, travelling out to the farthest house in it.
This is a known problem. It is single-machine batch scheduling to minimise makespan with non-identical job sizes, 1|p-batch, s_j, b=W|C_max, with processing time p_j = L+1+j [Uzsoy 1994]. It is also the path case of capacitated vehicle routing with a fixed cost per trip [Labbé, Laporte & Mercure 1991]. The general problem is strongly NP-hard. See `research/A5/literature.md`.

**Suffix-count identity.** Let B_t be the number of groups whose maximum index is at least t. Then F = L·B₀ + Σ_t B_t, and B_t ≥ ⌈S_t/W⌉, where S_t is the total size of the items from t onward.
This gives the *volume bound*, 10,245,575,846. It is the classical edge/cut bound, i.e. the optimum when deliveries may be split [Hamaguchi & Katoh 1998].
Any plan's cost exceeds the volume bound by the weighted sum of its *excess* x_t = B_t − ⌈S_t/W⌉.

## 2. Result

**OPT = 10,245,623,436.** The plan `data/ub_a2b.json` (68,247 groups, the minimum possible count) attains it.
The certificate is described in §4. We inherited a plan costing 10,245,623,476 and a bound of 10,245,617,457, a gap of 6,019. The gap is now 0.

| Milestone | UB | LB | Gap |
|---|---:|---:|---:|
| Inherited (santa v14, santai Round 7, K = 2,048) | 10,245,623,476 | 10,245,617,457 | 6,019 |
| Exact window re-optimisation (A2b) | 10,245,623,436 | — | 5,979 |
| Round 7 bound, K = 8,192 / 32,768 / 98,304 | — | …620,055 / …621,222 / …621,297 | 3,381 / 2,214 / 2,139 |
| Round 7 bound, H = C = 5, K = 32,768 | — | 10,245,621,857 | 1,579 |
| Two-ceiling last-return certificate (A2e) | — | **10,245,623,436** | **0** |

## 3. Upper bound

The incumbent v14 had survived a wide range of local searches. These included windows of up to 28 groups, straddle LNS over 36 groups, beam LNS, CP-SAT, crossover and pair descent.

We then re-optimised windows of about 300 groups (roughly 1,400 indices) exactly:
- Free the groups whose leader lies in the window.
- Keep all other groups fixed.
- Repack the freed items exactly with a residual-capacity DP over reservation paths.

Six windows saved 3 + 4 + 6 + 16 + 8 + 3 = 40 minutes. The window locations came from a diagnostic comparison with an external reference plan, which the owner approved. No content of that plan was used.

Afterwards, sweeps of every 1k and 2k window, aligned and shifted, found no further gain. This is consistent with the plan being optimal.

## 4. Lower bounds

**Round 7 reservation DP (inherited, reviewed).** The DP scans from the far end. Each state records:
- the excess level (0 to H−1, with an aggregate bucket for H and above);
- up to ten residual slots, in units of 5 lb;
- credit for size-2 items, which are bought as 5- or 10-lb "reservations" (an exact change of representation).

Above K states per level, the extra states are pooled into one optimistic state per credit value. The bound is valid for every K and every 3 ≤ H ≤ 5 with C ≤ H. Two independent reviews (Claude, Gemini) and adversarial exact testing (Codex) support this; it is reviewed, not machine-checked. In literature terms, Round 7 is a width-limited relaxed decision diagram [Bergman et al. 2014] over a state-space relaxation [Christofides, Mingozzi & Toth 1981].

At H = 4 the gains from raising K collapsed: +2,598, +1,167, then +75. Diagnosis showed that the binding relaxation at large K is the exit from the aggregate bucket. Raising H to 5 recovered +560. Cheap alternative state-selection rules did not help, even though small counterexamples show that cost ranking is not optimal in general. The family's best value, 10,245,621,857, lies 1,579 below the optimum.

**Two-ceiling last-return certificate.** It is new as far as our literature search found. It combines bounded dynamic programming [Morin & Marsten 1976], state-space relaxation [Christofides, Mingozzi & Toth 1981] and threshold-cutoff exactness in the style of IDA* [Korf 1985; Ukkonen 1985]. The return seed has no precedent that we found. This works relative to the incumbent U.
- Scan the items. Track the incumbent-relative price d_i = Σ u_t(e_t − b_t) of each retained state.
- Prune states whose difference, plus a lookahead lower bound h (or f) on their future peak, exceeds an adaptive price ceiling. There are two ceilings: C for paths without wasted 5-lb capacity, and J ≤ C for paths with it.
- A pruned real path may come back inside the ceilings. Its **last return** is represented by a *seed*: a single room as large as the path's total slack, priced at (previous ceiling + 1 + step charge), which is no more than the real path's price.
- A path that ends outside is bounded by J₀ + 1.

This gives F(P) ≥ F(U) + min(J₀ + 1, M). The bound can never exceed F(U) + J₀ + 1. It is an optimality certificate for a given incumbent, not a general-purpose lower bound. On the canonical data the run gives J₀ = M = 0. The run kept 4.66 × 10⁹ states in total (peak layer 1.41 × 10⁶) and used about 13 CPU-minutes.
One plausible reason the method succeeds where Round 7 stalls is that it never prices a state in absolute terms; this has not been tested in a controlled comparison. It only needs to show that no competitor ever gets cheaper than U. Every pruned competitor is covered at its last return.

## 5. Verification

| Check | By | Result |
|---|---|---|
| Plan validity and cost | independent checker (`validation/check.py`) | valid, 10,245,623,436 |
| Proof review and clean-room Python DP | G3 (Gemini) | accept; bit-identical on 60 cases and on long slices; 41,817 adversarial checks; mutants caught |
| Proof re-derivation and adversarial attack | A1e (Claude) | no flaw; 51,802 evaluations, about 36,500 with suboptimal incumbents, 0 violations |
| Full replay | lead (E007) | exact aggregate match |
| Lean 4 formalisation | A1f/A1g (Claude) | sorry-free, standard axioms only. Proves the cost identities, the abstract last-return theorem, plan→path conversion, and the exact-fill/dominance simulation. `optimality_canonical` assumes only the run-table semantics and the final values |
| Clean-room C++ reimplementation from the certificate text only | A4 (Claude) | **final 0** on the full data with zero dropped transitions; identical peak layer, merges and J₀; total states within 1.9% (paid-key details are unspecified in the text); 0 overestimates in 15,562 small runs |

**Remaining trust.** The Lean theorem does not inspect the C++ run. It still needs to be shown that the run realises the stated table semantics: zero-room normalisation, lookahead arrays equal to h and f, no dropped transitions, and int64 range. The independent clean-room reimplementation, written by a different model family, reaches the same final value. That covers independent implementation error in either program, unless both programs share the same misreading of the text. It does not cover an error in the certificate text or the proof itself. Both programs implement that text, and the Lean proof covers the abstract theorem, not the run. Two deliberate one-off bugs (a clean seed overpriced by 1, and dropping −g in f) were not caught by small tests. Those two points rest on the proof, the Lean definitions and code reading.

## 6. Generality (author results, independently replayed)

On 79 new instances with the same alphabet (1k–300k items, three generating laws), the certificate closed the gap in all 79 cases after one incumbent retry: 78 of 79 closed at the first pass. A4 later replayed all 80 of these bounds with its own code and got identical results (F24). Round 7 closed 13 of the 21 comparable cases.

All 60 (W, L) grid trials also closed. A prototype for general integer sizes using mixed reservations matched exact optima on 122 small cases. There is no worst-case guarantee. An independent stress test (A4b, author-only) found the method cheap whenever the incumbent's excess over the volume bound stays ≤ 2. It breaks down in two ways: (1) many items above W/2 saturate the room array, giving millions of merges and 1–3 GB frontiers; (2) long runs or a small W make the volume bound loose, so the excess limit must grow. An exact-mode setting (A = 10⁹, valid under the same theorem) certified some of the instances where the default parameters failed.

## 7. Negative results worth keeping

- The set-partitioning LP, including suffix cuts, was weaker than Round 7 on both instances tested (the 100-item sample: 928 / 939 vs 941; the 1k prefix). Its Lagrangian hybrid with Round 7 gave no gain on the same two instances. The hybrid is valid for any σ ≥ 0, as G1 discharged Claim W (F12), but only a single ascent direction was tested.
- Summing per-interval bounds can never beat the Round 7 DP pooled at the same cuts (A1, route R3, author-proved).
- Checking only "LB ≤ UB at every checkpoint" cannot detect unsound pruning. Every DP change needed exact small-instance oracles.
- Local optimality of every 1k and 2k window was consistent with global optimality here. It was not a proof of it.

## 8. Process

The work used Paseo-coordinated agents from three model families. Authors never reviewed their own claims.
All computation ran in a network-less Docker sandbox. Every decision is recorded in Git (BLACKBOARD D1–D16, experiments E001–E007).
Two Codex usage-limit pauses were recovered from committed checkpoints without loss.

## References
- Bergman, D., Cire, A.A., van Hoeve, W.-J., Hooker, J.N. (2014). Optimization bounds from binary decision diagrams. *INFORMS J. Computing* 26(2):253–268. doi:10.1287/ijoc.2013.0561
- Christofides, N., Mingozzi, A., Toth, P. (1981). State-space relaxation procedures for the computation of bounds to routing problems. *Networks* 11(2):145–164. doi:10.1002/net.3230110207
- Hamaguchi, S., Katoh, N. (1998). A capacitated vehicle routing problem on a tree. *ISAAC '98*, LNCS 1533:399–407. doi:10.1007/3-540-49381-6_42
- Korf, R.E. (1985). Depth-first iterative-deepening: an optimal admissible tree search. *Artificial Intelligence* 27(1):97–109. doi:10.1016/0004-3702(85)90084-0
- Labbé, M., Laporte, G., Mercure, H. (1991). Capacitated vehicle routing on trees. *Operations Research* 39(4):616–622. doi:10.1287/opre.39.4.616
- Morin, T.L., Marsten, R.E. (1976). Branch-and-bound strategies for dynamic programming. *Operations Research* 24(4):611–627. doi:10.1287/opre.24.4.611
- Ukkonen, E. (1985). Algorithms for approximate string matching. *Information and Control* 64(1–3):100–118. doi:10.1016/S0019-9958(85)80046-2
- Uzsoy, R. (1994). Scheduling a single batch processing machine with non-identical job sizes. *Int. J. Production Research* 32(7):1615–1635. doi:10.1080/00207549408957026

Bibliographic details were checked against publisher metadata. An annotated bibliography of related work is in `research/A5/literature.md`.
