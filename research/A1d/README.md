# A1d · Where is the remaining LB loss? It is the aggregate exit (H=4)

Author A1 (Opus). Branch `a1d-structural` from dde2b97. Evidence: `experiments/E-A1d-01-structural/`.

## Headline

**At large K, the H=4 aggregate exit, not trim pooling, is the binding relaxation.** Raising the threshold to
H=C=5, a setting already allowed by `tools/r7/levels.cpp` and covered by G1's accepted proof (3 ≤ H ≤ 5, 3 ≤ C ≤ H),
gives on the full data at K=32,768:

| run (full data, my engine `levels_x`, NSLOT=10) | bound | Δ vs accepted | gap to UB 10,245,623,436 | cheapest-path events (pools / exits / merges) |
|---|---:|---:|---:|---|
| H=C=4, K=32768 (reproduces accepted D11) | 10,245,621,222 | 0 | 2,214 | 48 / **156** / 20 |
| H=C=4, K=32768, **16 slots** | 10,245,621,223 | +1 | 2,213 | 58 / 153 / 0 |
| (E005, lead) H=C=4, K=98304 | 10,245,621,297 | +75 | 2,139 | — |
| **H=C=5, K=32768** | **10,245,621,857** | **+635** | **1,579** | 164 / 4 / 49 |

Each change was tested on its own at K=32768:
- (a) H 4→5: **+635**.
- (b) 10→16 slots: **+1**. Merges disappear from the path but are not what binds.
- (c) H 5→6: 0 on the 10k window. The other candidate, the 5-lb/10-lb reservation choice, is not a relaxation: it is
  exact by the reservation equivalence (r5; G1 §1.2 row 1). Exact fill and the slack equation are exact too. The only
  relaxations are trim pooling, the ten-slot merge and the e ≥ H aggregate.

### Mechanism

The aggregate exit pools all slack into one slot (r7 README; G1 row 6), so it acts as a second "defragmentation
teleport" alongside the trim pool (F9). Its price is roughly one opening without a rise (to e=H), a few steps charged
at C, and then an exit at the next rise. As K grows, the trim pool's price (≈ the cut) goes up, and the cheapest path
switches to the aggregate exit. Evidence:
- On the last-10k window at H=4, the cheapest path goes from 5 pools / 3 exits (K=32768) to **0 pools / 6 exits**
  (K=98304), and the bound moves only +1 (1470 → 1471).
- On full data at K=32768, the path uses 156 exits against 48 pools.
- This explains why E005 gained only +75 for 3× K.

With H=5, exits need e=5 and cost more. The path goes back to pools (4 exits), and **K-scaling resumes**. On the 10k
window at H=5, K=32768 → 98304 gives 1481 → **1510** (+29), against +1 at H=4. The UB partial is 1,521, so the
remaining window gap is 11, about the boundary effect measured on exact windows (F14).

### Last-10k window (UB partial 1,521)

| K | H=4 | H=5 | H=6 | 16 slots, H=4 | 16 slots, H=5 |
|---:|---:|---:|---:|---:|---:|
| 8192 | 1427 | 1427 | 1427 | — | — |
| 32768 | 1470 (5/3/0) | 1481 (8/0/0) | 1481 | 1469 | 1479 |
| 98304 | 1471 (0/6/0) | **1510** (2/0/0) | — | — | — |

### Last-30k window (UB partial 4,761 at a=270000; 3,213 at a=280000)

| a | H=4 K=32768 | H=5 K=32768 | H=5 K=98304 |
|---:|---:|---:|---:|
| 280000 (last 20k) | 3096 (gap 117) | 3121 (92) | **3178 (35)** |
| 270000 (last 30k) | 4573 (gap 188) | 4640 (121) | **4707 (54)** |

At H=5, tripling K cuts the 30k-window gap from 121 to 54. If the full data behaved in proportion, which is a
**conjecture**, H=5 at K=98,304 would bring the full gap from 1,579 to roughly 700, a gain of about 880. That would
leave very little room for UB slack.

## Where the gap accrues (question 1)

Profile of `G(a) = UB partial − engine partial` per 10k block. There were 0 violations at 300 checkpoints in both
runs.

* H=4, K=32768: per-block min 10, max 164, mean 73.8, sd 37.8. **Not uniform.** The largest blocks are
  [60k,70k) 164, [200k,210k) 159, [40k,50k) 142, [20k,30k) 130, [50k,60k) 109. The smallest are [80k,90k) 10 and
  [130k,140k) 13. Block gap correlates with aggregate exits on the cheapest checkpoint path (r = 0.5, a rough proxy).
* H=5, K=32768: per-block min 2, max 132, mean 52.6, sd 33.2. The same blocks lead: 60k 132, 200k 131, 40k 107,
  20k 103. This is either UB slack or LB loss that is still left. These blocks are the natural targets for
  exact-window UB work (A2-type) and for checking K-scaling at H=5.

## Proof obligations (question 3); for routing to G-review, not marked proved here

* **H=C=5 (the gain).** No new mathematics. G1's accepted review covers `levels.cpp` for 3 ≤ H ≤ 5, 3 ≤ C ≤ H and every
  K ≥ 1, including key widths: tracked slot sum ≤ ⌊499/5⌋ = 99 < 128. Needed for acceptance: **(i)** replay with the
  unmodified `tools/r7/levels.cpp 32768 5 5`. My prediction is that it prints exactly 10245621857. My engine's
  transitions are byte-for-byte the same logic, and it matched the original at H=4 and H=5 on the 100/1k/3k prefixes.
  **(ii)** A second-engine replay (`tools/r7/audit.cpp`) at H=5, if it supports that parameter. **(iii)** A brief
  reviewer confirmation that G1's H ≤ 5 argument covers C=5 (C ≤ H) at the exit charge of H−1 = 4.
* `levels_x.cpp` itself changes only: NSLOT as a parameter (the default 10 reproduces the original), path counters that
  never affect any decision, optional STOP/PERIOD output, and a guard raised to H ≤ 6 (with a static_assert on the
  7-bit width). **None of this is needed for the H=5 bound.**
* The 16-slot and H=6 variants gained nothing and carry new code obligations (key encoding, width), so they are **not
  proposed**.

## Validity testing (F10)

`levels_x` at NSLOT=10 and 16, H ∈ {4,5} and also H=6 (C ∈ {4,6}), K ∈ {1,2,4,16}: `tools/oracle/check.py`, 600
cases each, no overestimate. `--marker` passes. At NSLOT=10 the output is identical to `tools/r7/levels.cpp` on the
canonical 100/1k/3k prefixes at (K,H) = (64,4), (512,4), (512,5). NSLOT=16 gives the same values there.

## Recommendation

1. Accept the H=C=5 K=32768 bound after replay (i)–(iii). **Gap 2,214 → 1,579.**
2. Next LB compute: **H=5 at K=98,304** on both engines, about 6.5–7 CPU-h each (B used 6,540 CPU-s at K=32768;
   K-scaling is slightly superlinear). The 10k window gained +29 for 3× K at H=5 against +1 at H=4. The 30k window gained +67
   (gap 121 → 54), which points to a full-data gain of several hundred, about 880 if proportional. That is a
   conjecture; it is not checked on full data.
3. H=6 and more slots are not worth running at current K. Re-check them only if the path trace at H=5 and higher K
   shows exits or merges dominating again (at H=5, K=32768: 4 exits, 49 merges, 164 pools).
4. Target UB work at blocks [60k,70k), [200k,210k), [40k,50k), [20k,30k).

## Limitations

* One engine and one run per configuration. The H=5 bound is not yet replayed on the unmodified binary.
* The window results (10k suffix) may not transfer to interior blocks.
* The path counters describe one cheapest path (ties keep the first), not all relaxation use.
* A full H=5 K=49,152 run was started and stopped at about 41 min (≈ 2,450 CPU-s spent, no result) to stay within the
  8 CPU-hour authorization.
