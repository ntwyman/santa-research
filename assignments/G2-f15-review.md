# G2 — Short review: is A1b's "cost-ranked trim is optimal" a theorem?  (Antigravity / Gemini)

Scope-limited: ~20–30 min model time, ≤ 2 CPU-min compute (tiny oracle checks only). Credits are fixed — be brief.

Claim F15 (`research/A1b/README.md` §Recommendations item 2): in R7's trim, keeping exactly the states with cost
strictly below the K-th smallest cost and pooling the rest is best possible: no other selection rule (e.g. ranking by
an estimate of cost-to-go) can yield a larger final lower bound at the same K, because the pooled state's cost (min of
pooled costs) is maximised by cost ranking and its capacity is maximal anyway.

Question: is this a valid theorem about the **final** bound (min over all relaxed paths to the end), or only a
per-step statement about the pool? Consider that a different selection keeps different states exactly, changing all
later layers, trims and pools. Either (a) give a proof that cost ranking is optimal for the final value, or (b) give a
concrete counterexample (small instance, K, H=C=4) where some other selection rule gives a strictly larger final bound
than cost ranking, or (c) state precisely what the argument does establish. Work from the R7 description
(`~/agents/santa-research-refs/santai/research/math/r7/README.md`, `research/lead/r5/reservations.md`, code
`tools/r7/levels.cpp`) and `research/G1/review.md` (your earlier review) as needed.

Write `research/G2/review.md`; branch `g2-review`; commit; no push. Final message: verdict (a/b/c) + 5-line justification.
