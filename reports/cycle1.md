# Cycle 1 — state of the union (2026-12-22)

## Checkpoint
| | Value | Status |
|---|---:|---|
| UB | **10,245,623,436** | verified (A2b exact window re-optimisation of v14, −40) |
| LB | **10,245,620,055** | accepted (R7 proof, independently reviewed; K=8192, both engines agree) |
| Gap | **3,381** (0.33 ppm) | was 6,019 inherited |
| Running | R7 at K=32768, both engines (E004) | pre-approved (D5) |

Inherited vs reproduced: data/v14 hashes, v14 cost, volume LB and R7 K=2048 LB all independently reproduced.
R7 proof: two independent audits (A1 Claude; G1 Gemini, ACCEPT for all K) + adversarial A2 (Codex). Not machine-proved.

## New knowledge
- v14 was not optimal; ~300-group exact windows find gains that ≤36-group neighbourhoods missed (F11).
- R7's loss is mainly the cap K (trim pooling), not structure: gap 6,019 → 3,381 at 4× K. Three "smarter trim" ideas at fixed K gave ~0 (G8).
- Set-partitioning LP (+ suffix cuts) and the LP/R7 Lagrangian hybrid are weaker than R7 (G6, G7); but a general exact O(nW) certificate theorem/checker exists (F5).
- Block decomposition can never beat a global DP (G9).
- Exact identities for excess (F7); gap accrues uniformly along the road (F8).
- Hazard: UB-consistency checks cannot detect unsound DP pruning (F10).

## Usage
Model: A1, A3 Opus 5.5; A2 Codex; G1 Gemini (fixed credits); Fable 5.2 unavailable (credits).
CPU: 30.3 CPU-min within cycle envelope + 34.7 (E003) + E004 (est. 2–2.5 CPU-h) under D5.

## Proposed cycle 2
1. LB: after E004, decide on larger K (needs code-limit change >100,000 + review) vs A1's cost-to-go-ranked trim
   (must beat 4×K at equal CPU on windows and pass oracle) and checkpointed certificates for parallel replay.
2. UB: A2 sweeps windows chosen by our own diagnostics across the whole road (needs a CPU budget; est. 1–4 CPU-h).
3. Theory: A1 route R2 — exact suffix-window optima to split remaining gap into relaxation loss vs real UB slack.
