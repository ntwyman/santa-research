# Transfer test for H9

Freeze the canonical two-ceiling settings before looking at the random
gaps. Generate three streams from the empirical frequencies. For
"fixed", use largest-remainder count rounding with independent shuffles
of the increments to each target count vector. For "iid", draw with
replacement. For "runs", with probability 1/5 copy the previous value,
else draw as in iid. The marginal distribution stays the same. Grow
each stream from the high end. Test standalone suffix lengths 1,000,
10,000 and 100,000 with primary seed 20261223 and W=100, L=3.
Try two more seeds 20261224/25 at smaller scales. Use exact small cases
from these laws as falsification tests. Never pool nested observations
as independent evidence of success.

Build a physical reservation search with backtracking for the UB.
Independently check every witness using the oracle's score routine.
Test the original H9 on these incumbents and expose the whole residual
UB minus LB. A positive gap can be from either side. Count any
unrepresented transition or coverage failure as no certificate. Test
whether bounding the clean class too helps if it explodes. Label
extensions separately. All conclusions on these instances are
author-only. No retuning by external answers.

Compare against tools/r7/levels.cpp with K=32768, H=C=5. The canonical
300k R7 computation used 6,430 CPU seconds, so target one long stream
per family, saving the intermediate 1k and 10k values with the proper
terminal weight. Validate this against unmodified R7. Change only the
terminal weight for L=0,1,10, test nearby capacities where supported.
Use exact subset optima at small n for all methods and parameters.
Use single-core jobs, 300 s wall limit, up to 3 concurrent jobs and
10,800 CPU-s total including builds and failures. Record solver RSS
and timings, and separate the costs of overlapping work. Skip 300k
if the large paired comparison alone uses most of the budget.

## Follow-ups after the first 10k controls

R7 reproduced the official small values with all four endpoint loading
costs available from a single stream. The 10k fixed and iid bounds are
6 and 4 short of the independently scored plans, with H9 at equality.
The 1k checks so far are ties. Use the baseline 384 clean / 4,096
unrestricted beam states (transition at 3,000) throughout. Compare
the full 5 x 4 capacity/loading grid on the 1k primary input of each
law. Run two more seeds per family at 1k and 10k. Prioritize the
original H9 for all, and pair the three 100k streams with R7 first.
If enough compute remains, test transfer with the paid limit held
at 20k even on short instances. This probes why the first two 10k
runs took about 95 s each. Report that ablation separately.

In these tests 100k of R7 alone projects to about 2,100 CPU-s.
A single 300k comparison at that rate costs more than half the CPU
allocation. Do not count a cheaper, unpaired experiment as an R7
comparison. More short replications have priority.

## Post hoc witness recovery rule

On the primary 100k iid series H9 returned −14. There were no width
merges, and the final frontier has negative states with parent zero,
so a physical history should attain the lower price. For any positive
gap try a stronger beam (1,536 / 12,288, free below 6,000). Check
coverage and score again. Keep the original LB fixed since it applies
to every competitor regardless of how the UB is obtained. Record
the gap with the original beam as well as any post hoc reduction.
Do not infer an achieved saving from a negative terminal price alone.

## Optional 300k follow-up after the 78 H9 comparisons

The full 78 H9 runs and the 100k retry are complete. At 7,951
CPU seconds recorded, the remaining R7 streams should take about
1,650 s including jobs in flight. After the control that should
leave roughly 1,100 s. Spend up to the remaining budget on one
additional H9 case, the primary fixed stream at n=300,000 (full
canonical histogram with block shuffles), same initial beam and
unmodified H9. This has no 300k R7 counterpart. Keep it separate.
If there is a gap, use 768/8192 with free=6000 for a retry if
resources permit. The normal 1536/12288 traceback would be too
large at 300k for 2 GiB. Leave the initial UB and LB visible.
