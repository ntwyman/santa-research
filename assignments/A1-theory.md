# A1 — Theory / fresh eyes  (Claude Opus 5.5; Fable 5.2 unavailable — usage credits)

Branch `a1-theory`. Budget: model time ~60–90 min; ≤ 8 CPU-min container compute.

Goal: a concise first-principles mathematical framing, an independent audit of the inherited Round 7 reservation lower bound's key invariants, and 2–3 distinct routes to *global* gap reduction (6,019 min), each with a cheap falsification test. Prefer a new theorem or certificate over parameter tuning.

Deliverables (in `research/A1/`):
1. `framing.md` — definitions; the suffix-count identity; what excess x_t means structurally (where can x_t>0 be forced?); exactly which properties of the canonical alphabet (sizes 2 or multiples of 5, W=100, L=3) the inherited proofs use.
2. `r7-audit.md` — reason from the spec and the proofs (`santai/research/lead/r5/reservations.md`, `research/lead/round6.md`, `research/math/r7/README.md`, `research/math/force.md`, code `solvers/experiments/math/r7/levels.cpp`). For each step — reservation exchange, exact-fill exchange, ten-slot merge, trim/pool, aggregate entry/stay/exit, index-0 multiplier — state the invariant, whether it preserves a dominating representative of *every* real witness, and any gap. Flag anything that is "argued about one witness" rather than all histories. Severity-rank concerns. You are not required to re-derive everything; concentrate on pooling and aggregate exit.
3. `routes.md` — 2–3 candidate global routes. For each: mathematical question, mechanism, known limitations, minimal falsification experiment, continue criterion. Do NOT develop the set-partitioning LP / dual-pricing route (H1) — A3 owns it — but you may comment on how it relates theoretically (e.g. does LP dominate suffix-type bounds?).
4. Run the cheapest falsification for your leading route (small exact instances / canonical prefixes, in the container) and report.

Independence: do not ask A2/A3 for their conclusions. The Lead will route your strongest claim to an independent reviewer.
