# Cycle 5 · A4b — Independent review and stress test of the generality results  (Claude, agent e4bcfce8)

Branch `a4b-general-review` from main (commit in prompt). Budget ≤ 3 CPU-h container compute, ≤ 3 concurrent containers.

A2g (Codex, author-only) claims the two-ceiling certificate closed the gap on all 79 new canonical-alphabet instances
(1k–300k; three generating laws) and 60 (W,L) grid trials (`research/A2g/README.md`, `experiments/E-A2g/`).
You may now read A2's materials (your clean-room phase is over), but verify with **your own** cert.cpp wherever possible.
1. **Replay** a stratified sample of A2g's claimed optima with your implementation and A2g's incumbents: all three
   100k instances, the 300k shuffled instance if affordable, and ≥ 10 smaller ones incl. the iid case that needed a
   retry. Validate each incumbent with `validation/check.py`-equivalent logic for its instance (write a small checker for
   arbitrary instance files if needed). Report agreement/disagreement.
2. **Hard families** (design your own; justify): e.g. many heavy items (>50), long runs of identical sizes, many twos,
   sizes near W/2, adversarial orderings that create high incumbent excess, small W relative to sizes, L=0 and large L.
   For each: incumbent quality, whether the certificate closes, residual, CPU/memory scaling, and failure modes
   (blow-up, non-closure). Validate certificate claims against `tools/oracle/` where n is small.
3. If your cert.cpp needs parameter changes for other W/L, state them; any change must keep the proof's assumptions
   (canonical alphabet unless you use A2g's general extension — if you do, review that extension's argument too).
Deliverable `research/A4b/README.md`: confirmed / refuted / open per claim, plus a map of where the method works and
where it struggles. End with the COMMON.md report format.
