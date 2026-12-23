# A4 — certificate.md read as a specification (clean-room review)

Reviewer: A4 (cycle 4). Inputs read: `start_here.md` §2/§5, `research/A2e/certificate.md`,
`research/A2e/proof.md`, the data files, `tools/oracle/` (test oracle) and `compute/`.
No A2/A2b/A2e/G3/A1e source or review was read. The implementation in
[cert.cpp](cert.cpp) was written from the certificate text alone.

Verdict: the certificate is **implementable as written**. I found no step that
I could not justify from the text, and no logical gap in the bound argument
(sections 1–5). The points below are places where the text leaves a choice
open, uses undefined vocabulary, or where I had to decide. None of them
affects validity; several affect the *aggregate counts* (states, merges),
so aggregate agreement with A2 is only expected where the choices coincide.

## Ambiguities and decisions

| # | Where | Ambiguity | Decision taken in cert.cpp | Validity impact |
|---|---|---|---|---|
| 1 | §4 Reductions 1 (dominance) | "skip a key if another **stored** key …": when the check happens (before/after the paid test, at generation or at expansion) and whether a skipped key is still "retained" and ranked is not stated. | Check at **expansion** of the table at cut i+1, against that final retained table. Dominated keys stay in the table, count as retained and take part in the next rank. | None: the dominator has the same (e,c), the same room total (so the same w and class), the same h/f and no higher price, so it survives every test the dominated key survives; chains end because rooms strictly decrease. |
| 2 | §4 Selecting J | "Among distinct paid keys after the h test" — includes seeds and dominated keys? | Yes, all distinct paid keys of the layer (expansions + seeds) after the h test. | None (any J_i ≤ Ĵ_i with full retention ≤ J_i is valid). Affects cutoff counts. |
| 3 | §4 Reductions 3 | "Its use is counted as a merge" — per generated child, per surviving child, or per distinct key? | Count a merge for every child that used it **and passed the h test**, before de-duplication. | None; count semantics only. Must be reported with this definition. |
| 4 | §4 Reductions 4 | `dropped_E` is defined only for "an opening at 15 passing the h test after the reductions". Seeds with e > E are not discussed (cannot happen on the canonical data, max b = 4). | Count openings to E+1 that pass h at E+1 (after exact fill); also count, unconditionally, any seed with e > E. | None if zero. |
| 5 | §6 "Omitted width transitions" | With the two-smallest merge at D = 23 the specified transitions never omit a state for width; the omission counter belongs to A2's 5-bit/marker encoding, which the certificate describes only as an implementation fact. | My key stores multiplicities of rooms 1..19 plus a list of at most 4 rooms ≥ 20. Overflow of that list is counted as `dropped_big` and must be 0 (the analogue of the width/encoding check). | None if zero. |
| 6 | §4 Return states | "also e = b_i when C_i > C_{i+1} or g_i = 1" — whether the condition applies per class (C-rise for clean, g for paid). | Generate e = b_i for **both** classes when either holds. | None (extra seeds only lower the bound); slightly more states than a per-class reading. |
| 7 | §2 table / §4 Exact fill | Exact fill "fix the choice of x, including the reservation type": per type for uncovered twos. Rooms ≥ 20 (merged/seed rooms) can equal x = 20 for a size-100 item. | Exact fill independently for pair (x=1) and packet (x=2); applies to any room equal to x, including a room of exactly 20. | None. |
| 8 | §4 Reductions 4 | "If t ≥ 0 and even the price at t fails the h test" is stated as a justification, not as a required step. | Implemented as an early skip of the whole state (all moves). | None (h monotone, opening price ≥ placement price). |
| 9 | §4 h test vs. dedup | Order of h test and min-merging of equal keys. | h test per candidate before insertion. | None: h depends on (e, price) only. |
| 10 | §6 numerics | "Pressure is at most 15n" — "pressure" is never defined in the certificate (leftover from proof.md's PRESSURE build flag). | Not needed; all arithmetic int64 with the bounds re-derived below. | Editorial. |
| 11 | §6 "Retained states summed over cuts" | Whether dominated keys or the empty start count. | Sum over cuts n−1..0 of the table size after the paid test (dominated keys included, cut n excluded). | Count semantics only. |
| 12 | §3 | C is defined for i ≥ 1 through p_i; C_0 = 0 is a separate convention and is **essential** (it makes (2) an equality at cut 0 and gives J_0 ≤ 0). The text states it but does not flag it as essential. | C_0 = 0 hard-coded; checked C_i ≤ C_{i+1}+1 for all i. | Editorial. |
| 13 | §2 States | Whether states violating (1) (w < 0) can arise from the relaxations. | Every inserted state is checked: 100e + s_i − 5ΣR − 2c ≥ 0 (abort otherwise). Never triggered. | Guard. |
| 14 | §6 Representation | Bound on rooms: the text proves ≤ 26 for merged rooms and ≤ 299 total. Seeds create single rooms ≤ ⌊(100·b+99)/5⌋ ≤ 99 on this data. | Rooms stored as uint16 (no 5-bit packing assumption). | None. |

## Points checked and found sound (as an independent reviewer)

- Price identity: Σ_G(4+max G) = 4B_0 + Σ_{i≥1}B_i, so d_0 = F(P)−F(U) with u_0 = 4, u_i = 1 (recomputed as a CHECK in the code: F(U) from groups equals Σu_iB_i(U)).
- Identity (1) is preserved by all four transition types (checked by hand: ordinary −a_i; covered two −2 on both sides; pair −5+2+1; packet −10+8; opening +100).
- t = −1 forces an opening: by (1) the old room total is below x (asserted in code).
- Monotonicity of h and f in e (asserted numerically for every cut and e ≤ E+1).
- Seed completeness: a return needs charge ≤ Θ_i − Θ_{i+1} − 1 ≤ 0 since every relevant ceiling rises by at most one (C by construction, J by J_i ≤ J_{i+1}+g_i), and a paid return from a clean predecessor is covered because C_{i+1} ≥ J_{i+1}.
- Rank cutoff: any J_i ≤ Ĵ_i with full retention of scores ≤ J_i is admissible; the specific v−1 choice is heuristic. (A mutant using J = v, which retains ties, is therefore still valid — confirmed it passes the oracle tests.)
- Terminal fallback: clean outside ⇒ d_0 ≥ C_0+1 = 1 ≥ J_0+1.

## Not covered by this review

The reservation reduction of §2 (any partition → reservation path with no larger B_i) is a mathematical argument; I re-read it and agree, but my tests check it only indirectly (exact-mode equality with the oracle on ≤ 12 items).
