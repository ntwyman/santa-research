# Cycle 5 · A5 — Literature and novelty check of the two-ceiling last-return certificate  (new Claude Opus agent)

Branch `a5-literature` from main (commit in prompt). Web search/fetch allowed for **generic mathematical queries only**:
never paste repository content, data, names, emails or the instance into external services. CPU: negligible.

Read `reports/writeup.md` and `research/A2e/certificate.md` (method), `research/A2g/README.md` (generality), and
start_here.md §2 (problem). Then answer, with citations (author, year, venue, DOI/URL) and exact applicability conditions:
1. **The problem.** Is this ordered capacitated partition / "farthest-house round-trip" objective a known problem
   (e.g. batching with max-index cost, single-vehicle delivery on a line with capacity, bin packing with ordered
   costs, lot-sizing, the Santa/Kaggle-style puzzles)? Known complexity (NP-hard?), exact methods, bounds.
2. **The method.** Closest known relatives of the certificate: dominance-based or incumbent-relative dynamic programming,
   bounded DP with pruning against an upper bound, "last re-entry"/reachability arguments, state-space relaxation
   (Christofides–Mingozzi–Toth), DP with state merging/aggregation, decision diagrams (relaxed/restricted MDDs,
   Bergman et al.), A*/branch-and-bound with admissible heuristics. For each: what is the same, what differs.
   Is the "return seed priced at previous ceiling + 1 covering the last re-entry of pruned paths" known?
3. **Round 7-style reservation DP** and the LP results (set-partitioning LP weaker than the DP) — known analogues?
4. Verdict: novel / novel combination of known ideas / known (with reference). Suggest correct terminology and
   the references a write-up must cite. Push back on any overclaiming in `reports/writeup.md` (list exact sentences).
Write `research/A5/literature.md` (concise; annotated bibliography ≤ 25 entries). Label anything you could not verify.
End with the COMMON.md report format.
