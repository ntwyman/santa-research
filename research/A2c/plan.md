# Cycle 2 · A2c pre-test plan

Does a road-wide exact local search still find savings after A2b? Rank
1,000-index blocks by the largest sum of actual incumbent suffix excess
over 100 consecutive positions contained in the block. Use total block
excess, then smaller index, to break ties. This favors sustained pressure
even if the rest of the block is easy. It can also pick intrinsically
expensive assignments. Excess is a targeting signal only.

Compute ranks independently on v14 and A2b. Report where the six prior
A2b blocks land, without using their identities for new selection.
Start from A2b for every scored replacement. Compare against itself at
the original indices, freezing all outside groups. Prefer E=4 where
practical since E=2 missed A2b improvements. Benchmark short padded
windows, test any pruning change on small exact problems, and measure
the tradeoff between cost and coverage before choosing the final stride.
Include lower-ranked regions across the road in the sample. Stop if
additional representative batches yield about zero or the 150 CPU-minute
limit approaches. Validate disjoint edits independently and verify the
whole candidate with the unmodified checker before reporting a UB.

## Sweep after the diagnostic pilot

Visit ranks 1–300 in 1,000-index disjoint leader blocks at D=12, E=4
(head D=9, E=2). Interleave adjacent ranks in two jobs to balance load.
This gives a systematic sample of each stratum and makes positive gains
directly composable. The pilot on 500-index peak windows at ranks 2–5
and every 50th rank had no gains. Test for sensitivity to boundaries and
large active sets around the highest peaks, especially fallback rows.
Keep a separate tally of gains per phase. Checkpoint after every row.
