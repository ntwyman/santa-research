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
