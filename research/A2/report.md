# A2 · Adversarial review of Round 7

**Empirical finding for H0.** Neither pinned engine exceeded the exact
standalone optimum on any of 648 distinct inputs under nine parameter
settings. Both agreed on all 5,832 comparisons. The suite caught cost-only
truncation on four items and missing aggregate exits at every supported
threshold. The evidence is local to these instances. H0 still requires
the proof review and independent full-data replay.

[Experiment and commands](../../experiments/E-A2-oracle/README.md) ·
[Machine-readable receipt](../../experiments/E-A2-oracle/summary.json) ·
[Oracle usage](../../tools/oracle/README.md)

## Independent oracle

I committed both [small methods](../../tools/oracle/exact.py) at
`9587af7` using the ordered partition specification before reading either
predecessor implementation. They use Python integers throughout. Invalid
sizes and charges, negative capacity or an oversized item raise an error.
The empty input has optimum zero. W=0 admits only zero-sized items.

* For nonempty index mask S fix its largest index j. Every partition
  contains exactly one block consisting of j and a subset A of the other
  indices. Minimize L+1+j plus the optimum on the complement over all such
  blocks of weight at most W. This accounts for each possible partition by
  its first block, including interleaved blocks. If S fits, its one-block
  solution attains the mandatory charge of j. Cached subset sums and
  backpointers give O(3^n) arithmetic operations and O(2^n) space. Check
  the returned partition for nonempty blocks, coverage, index types,
  uniqueness, capacities and cost.
* Separately, visit indices in increasing order and append each to any
  feasible existing block or start the next block. Block order by first use
  gives one leaf per partition. Score only at leaves. This method uses
  neither masks nor a suffix objective.

After reading the predecessors I added a [third check](../../tools/oracle/certify.py)
for longer witnesses, using the physical residual idea also used by
`santa/src/bin/exact_dp.rs`. Start from a verified feasible cost U. Scan
descending indices, try every distinct residual that fits and a new group,
and retain the cheapest partial charge for each sorted tuple of residuals.
Keep full groups in the tuple. At one depth, equal tuples admit identical
future choices, since only remaining space and group count matter. Pay the
new group count at each step, weighted by L+1 at zero. This is exactly the
suffix identity. In each unprocessed nonempty suffix, at least one group,
the volume count and the number of items strictly above W/2 are all lower
bounds on group count. Use their **maximum** (omit volume at W=0). Discard
states whose charge plus these remaining floors reaches U. If no state
survives, every strictly cheaper solution has been excluded. This search
can be exponential. No exchange, reservation, clipping or pooling rule
enters it.

## Cross-checks and scope

* Independent enumeration matched the subset solver on 2,730 ordered
  grid tests with W=3, sizes 0 through 3, lengths 0 through 5 and L in
  {0,5}, plus 200 seeded eight-item tests and five edge cases. These
  include all zeroes and a fixed charge of 10^30. Invalid inputs and
  bad partitions were rejected. The certificate tests also check rejection
  of suboptimal singleton partitions.
* All 600 small standalone cases matched pinned `santai/solvers/exact_small.py`,
  with both witnesses rescored. The two subset recurrences coincide in
  choosing the maximum index. On the 352 cases of length at most eight,
  explicit enumeration and `santa/tools/solvers/exact_window.py`'s
  `brute_force_opt` also agreed. Four further general cases, including
  zeroes, W=97 and W=1000, matched santai and enumeration.
* Added 31 long synthetic cases with 10 to 51 twos preceding mandatory
  heavy groups. Each witness fits the twos into those groups. Added all
  17 cases in Santa's `fixtures-slices.json` with recorded excess at most
  five, lengths 50 to 87. Checked each sequence against the canonical
  vector and independently certified the stored Rust oracle result.
  This comparison uses the committed output of `exact_dp`. I did not
  rebuild Rust. Finally, the physical residual check certified **all 648**
  witnesses, including the 600 small ones.
* Both pinned CLIs rejected all six probes with zero or nonstandard sizes
  at K=1, H=C=4, exit 1 and no stdout. These inputs are **outside stated
  assumptions**. The in-domain alphabet is 2 or positive multiples of
  five through 100. The dataset itself has a narrower alphabet.

The six genuine prefixes (lengths 1, 4, 8, 10, 12 and 14) are prefix-only.
R7 was always compared with standalone W=100, L=3 optima. For each of six
additional 12-item slices I separately solved with L=3+a, cross-checked
with santai, and verified the offset charge on the new witness. Both
columns below concern isolated slices. They impose no global boundary.

| Start a | Standalone optimum | Original-index optimum | Groups in shifted witness |
|---:|---:|---:|---:|
| 17 | 40 | 108 | 4 |
| 75 | 52 | 427 | 5 |
| 1043 | 52 | 5267 | 5 |
| 7777 | 59 | 46721 | 6 |
| 151999 | 33 | 456030 | 3 |
| 299988 | 32 | 899996 | 3 |

## Measured branch coverage

Each cell counts distinct inputs with at least one event during expansion.
The last row takes the union across settings. A branch hit may occur on a
discarded path. Tight means the returned integer equalled this input's
optimum. Each row has denominator 648.

| K / H / C | Trim | Shared bucket | Different costs | Slot merge | Exit | Exit at 0 | Split trim | Split aggregate | Tight |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 / 4 / 4 | 493 | 421 | 211 | 73 | 137 | 48 | 38 | 29 | 501 |
| 2 / 4 / 4 | 382 | 371 | 292 | 73 | 131 | 47 | 38 | 29 | 529 |
| 4 / 4 / 4 | 286 | 279 | 316 | 73 | 130 | 47 | 37 | 28 | 574 |
| 2048 / 4 / 4 | 35 | 35 | 316 | 88 | 130 | 47 | 4 | 28 | 628 |
| 4 / 3 / 3 | 291 | 284 | 340 | 58 | 195 | 73 | 54 | 31 | 551 |
| 4 / 4 / 3 | 286 | 279 | 316 | 73 | 130 | 47 | 37 | 11 | 572 |
| 4 / 5 / 3 | 284 | 277 | 320 | 83 | 70 | 26 | 47 | 15 | 576 |
| 4 / 5 / 4 | 284 | 277 | 321 | 83 | 70 | 26 | 48 | 19 | 583 |
| 4 / 5 / 5 | 284 | 277 | 321 | 83 | 70 | 26 | 48 | 25 | 584 |
| Union | 493 | 421 | 346 | 98 | 196 | 74 | 55 | 31 | — |

* **P** counts inputs with native `levels` trim markers under `R7_POOL=1`.
  All three forced cases required at least one P per small-cap run. The
  pinned `audit` emits no such marker. [Probes](cover.py) in scratch copies
  reproduced native trim counts and agreed with one another on all event
  flags. Both original and both instrumented outputs had to match.
* **B** requires at least two removed states in the same credit bucket
  during one trim. **D** records competing costs at an identical tracked
  key. **M** requires a positive eleventh slot. **E** records an actual
  offer back to a tracked level from the aggregate, **Z** at index zero.
* **T** and **F** detect a trim or aggregate bucket where no candidate
  simultaneously minimizes cost and waste. Compare the minimum waste
  among cost minimizers to the unconditional minimum. In an audit trim
  use negative live room in place of waste, equivalent at fixed suffix,
  level and credit. These hits concern the candidates immediately offered
  to that bucket. They cannot establish feasibility of earlier histories.

## Discriminating failures in intentionally broken engines

The scalar negative control returned 5 on [2], whose optimum is 4. A
nonzero exit, malformed stdout, timeout or missing required P also failed.
The following [mutations](mutations.py) were applied only to scratch copies.

**Keeping just the cheapest state fails.** On [55,60,40,45] at K=1,
H=C=4 the mutant returned 16 against 13 from groups {0,3} and {1,2}.
After processing the three rightmost items the cheaper partial plan has
45+40 together and 60 alone, leaving 15 and 40 free. The other plan has
60+40 together and 45 alone, leaving 55 free. It costs one more so far
but avoids a new group costing four. Cutting between indices 1 and 2
would lose both crossings. This length is minimal for this mutant on
ordinary multiples of five. The first two items scanned admit at most one
state per level. Trimming only at the final step still preserves a minimum.
Unmodified R7 returned 12 at K=1 by pooling the cheaper cost with enough
room, and 13 at K=2,4,2048 for H=C=4.

**Suppressing aggregate exits fails.** At K=4 and C=H each heavy tail
first reaches excess H, then the item at index zero fits while the volume
count rises. Losing that exit overcharges by four. Each heavy item needs
its own group, so the witnesses attain every suffix's heavy count.

| H | Ordered sizes | Exact and pinned R7 | Exit suppressed |
|---:|---|---:|---:|
| 3 | 20 then seven 55s | 56 | 60 |
| 4 | 10 then nine 55s | 81 | 85 |
| 5 | 45, 55, 70, 80 then nine 55s | 126 | 130 |

The H=5 case forces an eleventh slot to merge 20 and 30 before the last
55 arrives. Their combined 50 still cannot take it. As a control, 45
followed by twelve 55s also has optimum 126, but merging 45 and 45 now
permits an extra placement. Both pinned and exit-suppressed calculations
give 121 at K=4, H=C=5. This illustrates how an event can fire while a
different relaxation masks its effect.

## Risk ranking and remaining questions

1. **Competing costs across a cut.** Start with the four-item case above.
   Any replacement for pooling must preserve the more expensive history's
   affordable continuation, including assignments across both sides.
2. **Twos against nearly full groups.** Vary suffix sums through
   95, 97, 99, 101, 103 and 105. Include runs long enough for five pair
   reservations versus two five-delivery reservations. These can have
   equal credit and different waste. A refinement tying room to a cheapest
   history can silently lose a continuation.
3. **High excess with a final rise.** Combine repeated items above 50 with
   either tight or loose eleventh-slot merges. This distinguishes an exit
   or endpoint charging error from a merge that has already relaxed it away.

No in-domain R7 counterexample surfaced. The suite does not establish
large-n arithmetic safety, validate the full canonical number, prove the
reservation exchange, or justify summing slice results. The selected
fixtures favor small excess. Before promoting a refinement, repeat these
controls and trace any strengthened bound through T and F buckets, checking
the continuation of every removed history. No change to the accepted
global bound follows from this work.
