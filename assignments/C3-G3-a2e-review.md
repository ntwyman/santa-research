# G3 — Independent proof review of the A2e "two-ceiling last-return" optimality claim  (Antigravity / Gemini)

Third family (author A2 is Codex). Budget ~60–90 min model time; ≤ 15 CPU-min container compute. Credits are fixed — focus.

Claim H9: `research/A2e/proof.md` (sections "Charges and the physical search", "Reservation representation",
"States and minimization", "Lower estimate of unavoidable price", "Complementary global relaxation", "Choosing the ceilings",
"Two ceilings for unrestricted pair purchases" and anything they depend on) proves that **every** feasible partition of the
canonical instance costs at least F(U) + min(C_0 + 1, min stored final price), and the run `experiments/E-A2e/split20000.csv`
yields 0 — i.e. the plan `data/ub_a2b.json` (10,245,623,436) is globally optimal. Implementation: `research/A2e/` (relax.sh,
split.py, the C/C++ sources they build).

This is the project's most consequential claim. Be adversarial. Reason from `start_here.md` §2 and the proof; do NOT read
any other reviewer's output (A1 is reviewing independently in parallel).
Check in particular:
1. The last-return argument: every feasible plan either stays within all ceilings or has a last transition from outside to
   inside; the seed generated there (price C_{i+1}+1+charge, single room floor((100e+s_i−2c)/5), or the paid-class variant)
   dominates it. Is the "outside" condition d_{i+1} > C_{i+1} exactly what pruning removes, including pruning by the
   peak/pressure test d+h > C (h lower-bounds *future* peaks — so a pruned path might be inside now but outside later:
   is it covered by a later last-return seed?) and including adaptive cutoffs that lower C_i?
2. Ceilings that *rise* (pressure variant, J rising by g_i at multiples of 8): the original argument required nonincreasing
   ceilings. Is the modified recurrence and seed price correct when C_i > C_{i+1}?
3. Adaptive ceilings chosen from the computation itself: is the self-consistency argument valid?
4. The two classes (clean w=0 / paid w>0), the f_i projection that forces excess ≥ 1 for paid paths at zero volume slack, and
   seeds crossing classes.
5. Merges (89 synthetic merges at width 23), dominance lookups, exact-fill, pooled strips, and any instrumented limit:
   are any transitions dropped (the claim says 0 omitted D/E transitions — check how that is verified)?
6. Arithmetic/representation: slot widths, the large-slot marker, 64-bit prices, infinity sentinel.
7. Final formula and that the terminal check really covers all excess values at the end.
Write `research/G3/review.md`; verdict ACCEPT / ACCEPT-WITH-CONDITIONS / REJECT with precise gap or counterexample.
Small exact checks may use `tools/oracle/` via `compute/run.sh`. Branch `g3-review`; commit; no push.
