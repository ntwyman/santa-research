# A5 — Literature and novelty check (cycle 5)

Author: A5 (claude-opus-5-5), branch `a5-literature`. CPU: none (web search only, generic
mathematical queries; no repository content, data or names were sent out).
Evidence labels: **[V]** bibliographic details confirmed by a search result in this session (title,
venue, year; DOI where shown). **[M]** from memory, not re-verified this session. **[D]** derived here,
elementary, not reviewed. **Cycle-5 reference check (A5b, 2026-12-24):** every bibliography entry's
authors, year, venue, volume/issue, pages and DOI were checked against publisher metadata (Crossref;
DataCite for LIPIcs) or DBLP. Results are marked **[V]** (confirmed) or **[unverified-after-check]**.
Statements about a paper's *content* rest on abstracts and secondary summaries
unless stated. I did not read any full paper end to end.

## 1. The problem is known: 1|p-batch, s_j, b|C_max with p_j = L+1+j (≡ CVRP on a half-line)

**Exact identification [D, from the definitions in the cited abstracts].** Put job j = index j,
size s_j = c_j, machine capacity B = W, processing time p_j = L+1+j. A batch's time is the largest
processing time in it, max_{j∈G}(L+1+j) = L+1+max G, and the makespan of a single batching machine
is the sum of batch times. So F(P) is exactly the makespan of
**single parallel-batching machine scheduling with non-identical job sizes, 1|p-batch, s_j, b=W|C_max**
(Uzsoy 1994 [1]; definition as stated in [6]). Our instance is the special case in which the
processing times are all distinct, consecutive integers, and the input order is processing-time order.

Equivalently it is the **capacitated vehicle routing problem on a path with the depot at one end,
unsplittable demands, and a fixed cost per vehicle**: tour cost ∝ distance to its farthest customer.
Labbé, Laporte & Mercure [8] study exactly this cost structure (fleet size plus distance) on trees;
the line is the path special case. The approximation literature (Hamaguchi & Katoh [9], Becker [10],
Wu & Lu [11]) uses distance only, i.e. L = 0.

Applicability caveats: in the batching literature p_j is arbitrary; nothing there exploits
"p_j = consecutive integers". Results that bound the number of *distinct* processing times
(arc-flow [6]) do not help here, since all 300,000 are distinct.

**Complexity.**
- General problem: NP-hard (Uzsoy [1]); it contains bin packing when all p_j are equal ([6] attributes
  this reduction to [1]), so it is **strongly NP-hard** and has no ratio better than 3/2 unless P = NP
  (Zhang et al. [2], who give 3/2 for a restricted case and 7/4 in general).
- With p_j = L+1+j **[D]**: still strongly NP-hard if L is part of the input. Any plan with m groups
  costs between m(L+1) and m(L+n), so with L+1 > n² minimising cost minimises the group count, i.e.
  solves bin packing. With L = 0 and zero sizes allowed, put the k bin-packing items at the last k
  indices and n−k zero-size items before them, with n ≥ k². Then fewer groups are again always better.
  Complexity for **fixed** L with strictly positive sizes from a fixed small alphabet, which covers the
  canonical instance, is **unknown to me**. I found no result on it.
- Tree/path CVRP: NP-hard on trees [8]. On a line with unsplittable demands there is a tight
  5/3-approximation [11]. The search snippets do not show whether the depot is at an endpoint.

**Known bounds.**
- The project's **volume bound** is the classical **edge (cut) bound** of tree CVRP: every edge must
  be crossed by at least ⌈(demand beyond it)/Q⌉ vehicles (Hamaguchi & Katoh [9], as described in [10]).
  On a half-line this is B_t ≥ ⌈S_t/W⌉. With L added it is exactly LB_volume. It is also the optimum
  of the **splittable** relaxation **[D]**: farthest-first full loads attain every ⌈S_t/W⌉
  simultaneously. Asano et al. (cited in [10]) give instances where OPT/edge-bound = 4/3. So the bound
  alone can be weak in the worst case, although it is within 0.5 ppm on this instance.
- Batching literature: Dupont & Dhaenens-Flipo [3] give a branch-and-bound with dominance.
  Parsa et al. [4] use set partitioning with branch-and-price (to which [6] appears to attribute instances "up to 500 jobs"; attribution inferred).
  Muter [5] uses column-and-cut generation. Trindade et al. [6] use an arc-flow model whose size depends
  on the numbers of distinct sizes θ and distinct processing times δ, not on n. This solves very large n
  only when δ is small. Their reported scale (up to 10⁸ jobs) is from the abstract and not checked.
  **[unverified-after-check]** Uzsoy's heuristics include FFLPT (first-fit in longest-processing-time
  order). A secondary source says only that he proposed "bin-packing-based heuristics" for makespan.
  This is the batching name for the "farthest-first" construction.
- Unit sizes are easy: with identical job sizes, full batches in LPT order are optimal. This is
  classical, and [7] treats bounded p-batching (DP for ΣC_j). **[unverified-after-check]** The likely
  canonical citation for full-batch LPT is Lee, Uzsoy & Martin-Vega (1992), *Operations Research*
  40(4):764–775, doi:10.1287/opre.40.4.764 [V bibliographic]. I could not confirm that it contains the
  makespan result.

**Kaggle/Santa.** The Kaggle Santa series includes *Packing Santa's Sleigh* (2013–14, 3D packing with
an ordering requirement) and *Santa's Uncertain Bags* (Dec 2016, stochastic weights). Neither has the
max-index cost [V, competition listings only]. I found no prior statement of this exact puzzle and did
not search with instance-specific terms, so this is **unverified**. Lot-sizing does not match: there is
no inventory or time-phased demand.

**Consequence for scale (conjecture).** The published exact methods for 1|s_j,B|C_max certify
hundreds of jobs, or any number of jobs only when there are few distinct (p, s) values. I found no
report of certified optimality at n = 3×10⁵ with all p_j distinct. A 300,000-job certified optimum
would be well outside the reported range. I can only say "not found", not "first".

## 2. The method: closest relatives

The certificate has five ingredients. Each is matched against the literature below.

| Ingredient of H9 | Closest known idea | Same | Different |
|---|---|---|---|
| (a) Suffix-count identity, costs as excess over the per-suffix volume bound | Edge/cut bound of tree CVRP [9, 10]; potential/reduced-cost reweighting | Cost decomposes over cuts. The bound is the per-cut count. | Pricing **relative to the incumbent's per-cut excess b_i** is not standard. The price d_i equals g(path) − g(U) at the same cut, i.e. A*-style reweighting by the incumbent's prefix cost, which is an *upper*, not a lower, estimate. That makes plain pruning on d_i unsound, which is why (d) is needed. |
| (b) Prune if d_i + h_i(e) > ceiling (lookahead h, f) | **Bounded DP / B&B in DP**, Morin & Marsten [14]; fathoming via relaxation plus incumbent; A* / IDA* [22] | Fathom a state whose cost-so-far plus an admissible completion bound exceeds a threshold | Threshold is **per-cut and adaptive** (C_i from the incumbent's excess profile, J_i from a rank cut), not a global UB. h, f bound the *maximum future price excursion*, not the final cost. |
| (c) Final dichotomy F ≥ F(U) + min(J₀+1, M) | **Threshold-cutoff exactness**: IDA* ([22]; a bounded pass either finds a solution ≤ T or proves > T); Ukkonen's cutoff in banded edit distance [23] | Same logical form. A threshold-bounded search returns either the exact value inside the threshold or the certificate "≥ threshold+1". | In IDA* and Ukkonen, f or diagonal values are **monotone along a path**, so a cut path never comes back. Here d_i is **non-monotone** (charges u_i(e_i − b_i) can be negative), so cut paths can re-enter. |
| (d) **Return seeds**: at every cut insert, for each (e, c, class), one state with a single room = total slack from identity (1), priced at Θ_{i+1}+1+q | (i) **State-space relaxation**, Christofides–Mingozzi–Toth [13] (and decremental SSR [16]); (ii) **relaxed decision diagrams** (merge operator ⊕) [17, 18]; (iii) **SMA\*** backed-up f-values of forgotten nodes [25]; (iv) **X-drop** pruning [24] | (i) The seed is a CMT-style projection of the state onto (e, c, class), and identity (1) recovers the relaxed room. (ii) It is a merged node over-approximating many real states. (iii) A dropped node's cost is remembered as a bound, not discarded. (iv) Pruning a path that falls too far behind the best/reference. | (i) CMT use the relaxed space *as the whole DP*. Here it is used **only at re-entry points**, and the exact state is kept elsewhere. (ii) A DD merge takes the min of the *tracked* costs of the merged nodes. The seed's price comes from the **pruning threshold itself** (they were outside, so they cost ≥ Θ+1). Pruned states need not be stored or enumerated. (iii) SMA* backs bounds up to a parent in a tree and regenerates the subtree. Here nothing is regenerated, and the bound is injected *forward* at the re-entry cut. (iv) X-drop is heuristic precisely because scores can recover. The seed is the device that makes an X-drop-like cut exact. **I found no precedent for (d).** |
| (e) "Last return" covering argument: only the last re-entry of each pruned path must be represented, and history before it is irrelevant | Witness-preservation induction in relaxed DP/DD proofs [17]; Markov/sufficient-statistic arguments in DP | Induction that some retained state dominates every real witness | Choosing **the last re-entry** as the single point of representation, with the "ends outside" case discharged by J₀+1, is the new proof device. I found no precedent. |
| Paid/clean two-ceiling split; rank-chosen J_i fixed post hoc | Restricted DDs / beam (width cap) [18]; RUB/local-bound filtering and threshold caching in DD-B&B [19, 20] | Width control by ranking on a bound; per-node thresholds | Here the rank cut only *selects a threshold*. Soundness comes from (b)+(d) for any threshold sequence, so the width cap costs only tightness, never validity. That is the property DD-B&B gets from exact cutsets [18], obtained here by a different route. |
| Dominance, exact fill, room merge | Dominance in B&B (Ibaraki [15]); bin-completion/perfect-fit dominance in bin packing **[M]** | Standard dominance and relaxation reductions | Instance-specific details only |
| Search around an incumbent | Corridor method [21] | DP restricted to a neighbourhood of a reference solution | Corridor method is a heuristic with no bound. H9 converts the "corridor" into a certificate via (c)+(d). |

**Is the "return seed priced at previous ceiling + 1 covering the last re-entry" known?** Targeted
searches found nothing. Searches covered DP pruning with re-insertion of relaxed states, restricted/
relaxed DD hybrids, X-drop exactness, and memory-bounded search. The nearest relatives are SMA* [25]
(bound retained for forgotten nodes) and relaxed DD merging [17, 18] (one node over-approximates
several). Both differ in the way stated above. **Verdict on (d)+(e): no precedent found.** This is a
negative search result, not a proof of novelty. A DD/DP-B&B specialist should be asked, e.g. the
authors of [18–20].

## 3. Round 7 reservation DP and the LP results

**R7 ≈ a width-K relaxed decision diagram over an excess-layered state space.** Pooling the states
beyond K into one optimistic state per credit value is a merge operator in the sense of [17, 18]. The
three relaxation conditions there are what R7's witness-preservation proof establishes.
"Excess level 0..H−1 plus aggregate bucket" is a CMT-style state-space relaxation [13] of the excess
coordinate. The observed K-saturation (+2,598, +1,167, +75) fits the known behaviour of relaxed DDs:
bound quality depends on *which* nodes merge, not only on width. Recent work on merge heuristics
(Nafar & Römer, *CP 2024*, LIPIcs 307, 21:1–21:17, doi:10.4230/LIPIcs.CP.2024.21 [V bibliographic;
content seen only in a snippet]) addresses this.

**Reservations.** Replacing size-2 items with 5/10 reservations is an optimum-preserving change of
representation that rests on divisibility, since every other size is a multiple of 5. Loose analogues
are dual-feasible functions and coefficient reduction for knapsack rows **[M]**. I found no exact
precedent and it is not worth a citation hunt.

**LP weaker than the DP.** The set-partitioning LP is the Dantzig–Wolfe master used by Parsa et al.
[4] and Muter [5] for this scheduling problem. The suffix-count cuts are rank-1 Chvátal–Gomory cuts
(as A3 notes). A DP over the *joint* state of all open groups is a (huge) extended formulation whose
LP is the DP itself. It is not decomposed per batch, so it can be stronger than the per-batch DW LP.
That R7 beats LP+V on the tested small instances is consistent with this. It is not surprising, but I
found no paper reporting it for this problem. That the Lagrangian hybrid adds nothing is consistent
with Geoffrion [12]: the Lagrangian bound equals optimisation over the convex hull of the kept
subproblem. **[D]** If the R7 relaxation already dominates on the dualised rows, no gain is expected.
Arc-flow [6] has an LP that is generally expected to equal the DW (pattern) LP. Valério de Carvalho
(1999) proved this equality for cutting stock [V per secondary sources]. Its transfer to the batch model
of [6] is **[unverified-after-check]**. So it would
inherit the same weakness and is also impractical at δ = 300,000.

## 4. Verdict, terminology and required citations

**Verdict: a novel combination of known ideas, plus one ingredient for which I found no precedent.**
- The problem is **known** (1|p-batch, s_j, b|C_max; CVRP on a path with fixed vehicle cost). The
  canonical case is a special case with consecutive distinct processing times.
- Bounded DP against an incumbent [14], state-space relaxation [13], relaxed/restricted DDs [17, 18]
  and threshold-cutoff exactness [22, 23] are known.
- The **last-return seed** (re-inject a CMT-relaxed state priced at threshold + 1 at each possible
  re-entry, making a non-monotone, incumbent-relative threshold search exact) was **not found** in the
  literature searched.

**Suggested terminology.**
- "incumbent-relative (reference-path) pricing" for d_i.
- "threshold-bounded DP with re-entry relaxation" or "last-return relaxation" for the whole method.
- "re-entry seed" for the seed.
- "edge (cut) bound / splittable relaxation" for the volume bound.
- Call the result "an **optimality certificate for a given incumbent**" rather than "a lower-bound
  method". The bound can never exceed F(U) + J₀ + 1 and needs a near-optimal U. Ceilings must grow with
  the incumbent's suboptimality, and states with them.
- In the batching literature the problem is "1|p-batch, s_j ≤ B|C_max" (alias "single batch-processing
  machine with non-identical job sizes, makespan").

**Must cite:** [1] (problem class, NP-hardness), [2] (inapproximability context), [6] (state of the art
exact; why it does not apply to δ = n), [4] or [5] (set-partitioning/CG for this problem), [8]
(identical cost structure on trees), [9] or [10] (the volume bound is the edge bound), [13], [14],
[17]/[18], [22] or [23] (method ancestry).

### Overclaiming in `reports/writeup.md` (exact sentences, with suggested fixes)

1. L1, title "**…ordered capacitated partition problem**". This is not an overclaim, but the write-up
   never says the problem is known. Add to §1: "This is the single batch-processing machine
   makespan problem with non-identical job sizes (1|p-batch, s_j, b|C_max) with p_j = L+1+j, and the
   path case of CVRP with a fixed vehicle cost [Uzsoy 1994; Labbé et al. 1991]."
2. L16 "This gives the *volume bound*". Say it is the classical edge/cut bound (splittable relaxation)
   [Hamaguchi & Katoh 1998], so it is not presented as new.
3. L56 "**Two-ceiling last-return certificate (new).**" Say "(new in our search of the literature; it
   combines bounded DP [Morin & Marsten 1976], state-space relaxation [CMT 1981] and threshold-cutoff
   exactness [Korf 1985; Ukkonen 1985])". "New" is unqualified as written.
4. L58 "Track **every** competing reservation path's signed running difference d_i = Σ u_t(e_t − b_t)
   from U." Not true as written, because states are pruned. Use "Track the incumbent-relative price d_i of
   each retained state".
5. L63 "The method succeeds where Round 7 stalls **because** it never prices a state in absolute terms."
   This causal claim is untested. Say "One plausible reason is…", or cite a controlled comparison.
6. L63 "pruned competitors are accounted for **exactly once**, at their last return". The proof needs
   *at least* one dominating representative (the seed at the last return). Paths may also be
   represented by retained states and by other seeds. Use "every pruned competitor is covered at its
   last return".
7. L62 "This gives F(P) ≥ F(U) + min(J₀ + 1, M)." State the limitation alongside: the bound never
   exceeds F(U)+J₀+1, so the method certifies a near-optimal incumbent and does not replace a
   general-purpose lower bound.
8. L80 "the certificate closed the gap **every time**. One case first needed a wider search…". This is
   author-only, and the first pass closed 78/79. Use "closed the gap in all 79 cases after one
   incumbent retry (78/79 at first pass; author-only, not independently reviewed)".
9. L86 "The set-partitioning LP, including suffix cuts, **is weaker than** Round 7 (928 / 939 vs 941 on
   the 100-item sample)." This generalises from two small instances (100-item sample, 1k prefix). Use "was
   weaker on both tested instances". "Its Lagrangian hybrid with Round 7 also gives no gain" was
   tested on the same two instances only, and the hybrid's validity proof is still open
   (`research/A3b/proof-obligations.md`, "Claim W", not proved). Say so.
10. L87 "Summing per-interval bounds **can never** beat one global DP pooled at the same cuts." This is
    true only for that DP family (GRAVEYARD G9, theorem A1 R3, author-proved). Say "…can never beat
    the R7 DP pooled at the same cuts (A1, R3)".
11. L76 "That covers implementation error in either program, unless both programs share the same
    misreading of the text." The clean-room check covers *independent* implementation errors. It does
    not cover an error in the certificate text or proof itself. Both programs implement that text, and
    the Lean proof covers the abstract theorem, not the run. Add that clause.
12. L52 "The bound is valid for every K and every 3 ≤ H ≤ 5 with C ≤ H." Add the evidence level:
    "reviewed (G1, A1), not machine-checked".

None of these change the certified number. They are wording and evidence-level fixes.

## 5. Annotated bibliography (25)

1. **Uzsoy, R. (1994).** Scheduling a single batch processing machine with non-identical job sizes.
   *Int. J. Production Research* 32(7):1615–1635. doi:10.1080/00207549408957026. [V] Defines the problem
   class and proves makespan and ΣC NP-hard. Gives heuristics. *Applies exactly* with p_j = L+1+j.
2. **Zhang, G., Cai, X., Lee, C.-Y., Wong, C.K. (2001).** Minimizing makespan on a single batch
   processing machine with nonidentical job sizes. *Naval Research Logistics* 48(3):226–240.
   doi:10.1002/nav.4. [V] 3/2 for a restricted case (best possible unless P=NP), 7/4
   in general.
3. **Dupont, L., Dhaenens-Flipo, C. (2002).** Minimizing the makespan on a batch machine with
   non-identical job sizes: an exact procedure. *Computers & OR* 29(7):807–819.
   doi:10.1016/S0305-0548(00)00078-2. [V] B&B with dominance. Content not read.
4. **Rafiee Parsa, N., Karimi, B., Husseinzadeh Kashan, A. (2010).** A branch and price algorithm to minimize
   makespan on a single batch processing machine with non-identical job sizes. *Computers & OR*
   37(10):1720–1730. doi:10.1016/j.cor.2009.12.007. [V; authors from Crossref]
   Set-partitioning/column generation. Instances up to 500 jobs according to [6]; matching that citation to this paper is my inference.
5. **Muter, İ. (2020).** Exact algorithms to minimize makespan on single and parallel batch processing
   machines. *EJOR* 285(2):470–483. doi:10.1016/j.ejor.2020.01.065. [V] Column-and-cut generation.
6. **Trindade, R.S., de Araujo, O.C.B., Fampa, M. (2021).** Arc-flow approach for single
   batch-processing machine scheduling. *Computers & OR* 134:105394. doi:10.1016/j.cor.2021.105394;
   arXiv:2010.12052. [V] Exact arc-flow model. Size grows with the numbers of distinct sizes and
   processing times, not with n. It does not scale when all p_j are distinct.
7. **Brucker, P., Gladky, A., Hoogeveen, H., Kovalyov, M.Y., Potts, C.N., Tautenhahn, T., van de Velde,
   S.L. (1998).** Scheduling a batching machine. *J. Scheduling* 1(1):31–54.
   doi:10.1002/(SICI)1099-1425(199806)1:1<31::AID-JOS4>3.0.CO;2-R. [V] Foundational p-batching
   (unit size). Bounded-capacity DPs.
8. **Labbé, M., Laporte, G., Mercure, H. (1991).** Capacitated vehicle routing on trees. *Operations
   Research* 39(4):616–622. doi:10.1287/opre.39.4.616. [V] Fleet-size-plus-distance objective, which is
   our cost with L. NP-hard. Bin-packing bounds, a heuristic and an enumerative algorithm. The path is a
   special case.
9. **Hamaguchi, S., Katoh, N. (1998).** A capacitated vehicle routing problem on a tree. *ISAAC '98*,
   LNCS 1533:399–407 (publisher pages; some indexes give 397–406). doi:10.1007/3-540-49381-6_42. [V] Edge lower bound, which on a path is our volume bound, and
   a 1.5-approximation (splittable).
10. **Becker, A. (2018).** A tight 4/3 approximation for capacitated vehicle routing in trees.
    *APPROX/RANDOM 2018*, LIPIcs 116, 3:1–3:15. doi:10.4230/LIPIcs.APPROX-RANDOM.2018.3. [V] Uses the same edge bound.
    Instances at 4/3 × bound exist (Asano et al.).
11. **Wu, Y., Lu, X. (2022).** Capacitated vehicle routing problem on line with unsplittable demands.
    *J. Comb. Optim.* 44(3):1953–1963. doi:10.1007/s10878-020-00565-5. [V] Tight 5/3-approximation on
    the line. Depot position not checked.
12. **Geoffrion, A.M. (1974).** Lagrangean relaxation for integer programming. *Mathematical
    Programming Study* 2:82–114. doi:10.1007/BFb0120690. [V] The Lagrangian bound equals optimisation over the convex hull of the kept
    constraints. Explains why the LP–R7 hybrid adds nothing.
13. **Christofides, N., Mingozzi, A., Toth, P. (1981).** State-space relaxation procedures for the
    computation of bounds to routing problems. *Networks* 11(2):145–164. doi:10.1002/net.3230110207.
    [V] Map the DP state space to a smaller one to get bounds. Ancestor of R7's excess bucket and of the
    seed projection.
14. **Morin, T.L., Marsten, R.E. (1976).** Branch-and-bound strategies for dynamic programming.
    *Operations Research* 24(4):611–627. doi:10.1287/opre.24.4.611. [V] Fathom DP states with
    relaxation bounds plus an incumbent. Ancestor of the h/f tests.
15. **Ibaraki, T. (1977).** The power of dominance relations in branch-and-bound algorithms. *J. ACM*
    24(2):264–279. doi:10.1145/322003.322010. [V] Dominance in B&B, the formal basis for the
    dominance and exact-fill reductions.
16. **Righini, G., Salani, M. (2008).** New dynamic programming algorithms for the resource constrained
    elementary shortest path problem. *Networks* 51(3):155–170. doi:10.1002/net.20212. [V] Decremental
    state-space relaxation, which interpolates between exact DP and CMT relaxation.
17. **Bergman, D., Cire, A.A., van Hoeve, W.-J., Hooker, J.N. (2014).** Optimization bounds from
    binary decision diagrams. *INFORMS J. Computing* 26(2):253–268. doi:10.1287/ijoc.2013.0561. [V]
    Width-limited relaxed DDs by node merging. R7 pooling is an instance of this.
18. **Bergman, D., Cire, A.A., van Hoeve, W.-J., Hooker, J.N. (2016).** Discrete optimization with
    decision diagrams. *INFORMS J. Computing* 28(1):47–66. doi:10.1287/ijoc.2015.0648. [V] DD-based
    B&B with relaxed DDs for dual bounds and restricted DDs for primal bounds. Exact cutsets.
19. **Gillard, X., Coppé, V., Schaus, P., Cire, A.A. (2021).** Improving the filtering of
    branch-and-bound MDD solver. *CPAIOR 2021*, LNCS 12735:231–247. doi:10.1007/978-3-030-78230-6_15; arXiv:2104.11951. [V] Rough upper
    bound (RUB) and local-bound pruning, which is like the h test.
20. **Coppé, V., Gillard, X., Schaus, P. (2024).** Decision diagram-based branch-and-bound with caching
    for dominance and suboptimality detection. *INFORMS J. Computing* 36(6):1522–1542.
    doi:10.1287/ijoc.2022.0340. [V] Cached per-state expansion thresholds. This is the closest DD
    analogue to per-cut ceilings. Worth checking against the seed idea.
21. **Sniedovich, M., Voß, S. (2006).** The corridor method: a dynamic programming inspired
    metaheuristic. *Control and Cybernetics* 35(3):551–578. No DOI found. [V] DP restricted to a neighbourhood of an
    incumbent. Heuristic only.
22. **Korf, R.E. (1985).** Depth-first iterative-deepening: an optimal admissible tree search.
    *Artificial Intelligence* 27(1):97–109. doi:10.1016/0004-3702(85)90084-0. [V] Threshold passes: the
    result is "solution ≤ T" or "optimum > T". This is the same logical form as min(J₀+1, M).
23. **Ukkonen, E. (1985).** Algorithms for approximate string matching. *Information and Control*
    64(1–3):100–118. doi:10.1016/S0019-9958(85)80046-2. [V] Cutoff/banded DP that is exact whenever the
    answer ≤ k. It relies on monotone diagonals, which H9 lacks.
24. **Zhang, Z., Schwartz, S., Wagner, L., Miller, W. (2000).** A greedy algorithm for aligning DNA
    sequences. *J. Computational Biology* 7(1–2):203–214. doi:10.1089/10665270050081478. [V] X-drop: prune cells
    that fall X below the best. Inexact because scores can recover, which is the problem the seeds solve.
25. **Russell, S. (1992).** Efficient memory-bounded search methods. *ECAI 1992* (Vienna), pp. 1–5 (per DBLP). No DOI. [V]
    SMA*: forgotten nodes keep a backed-up f-bound in the parent. Closest search-literature analogue to
    "pruned but still accounted for".

## Limitations

Abstracts and secondary summaries only. No full-text reading of [1]–[6], [8], [12], [25]. All 25
bibliography entries were checked against publisher or DBLP metadata (A5b). Content claims are still
based on abstracts. The search was in English and
web-indexed. Negative findings ("no precedent found") are weak evidence. A specialist in the
DD/DP-B&B community (refs 18–20) is the right independent check on novelty.
