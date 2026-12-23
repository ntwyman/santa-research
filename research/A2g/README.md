# Does H9 transfer to new instances?

**Yes on these samples.** At W=100, L=3 the unchanged two-ceiling
method matched a first-pass physical plan in 20 of 21 trials through
100,000 items. A wider search closed the remaining gap of 14 minutes
against the original lower bound. R7 matched the best plan in 13 of
the same 21 trials. One further 300,000-item H9 trial also closed.
The evidence supports trying H9 on this family with new orderings.
No worst-case resource or closure guarantee follows.

This is an **author-only** study. The reviewed D14 conclusion applies to
the original input. Here all instances are newly generated and all
objectives are standalone. A closure means that a scored, feasible plan
and the computed lower bound agree in integer minutes. Large instances
have no independent optimality review. See the
[replay and data dictionary](../../experiments/E-A2g/README.md),
[paired results](../../experiments/E-A2g/paired.csv) and
[proof assumptions and general-size extension](general.md).

## Main comparison

Use fixed empirical frequencies rounded to each length, i.i.d. draws
from the same histogram, and a correlated sequence that repeats the
previous value with probability 1/5 and draws afresh otherwise.
Seeds 20261223, 20261224 and 20261225 contribute at 1k and 10k.
Only the first contributes at 100k. High-index ends are shared across
lengths within each stream. All figures below are descriptive.

| Items | Trials | H9 first pass | H9 best plan | R7 best plan | Positive R7 gaps in minutes |
|--:|--:|--:|--:|--:|:--|
|1,000|9|9|9|9|none|
|10,000|9|9|9|4|4, 5, 6, 6, 15|
|100,000|3|2|3|0|16, 21, 78|

The 100k results isolate the incumbent effect.

| Law | First feasible cost | H9 lower bound = best feasible cost | R7 lower bound |
|:--|--:|--:|--:|
|fixed|1,137,607,584|1,137,607,584|1,137,607,568|
|iid|1,143,536,472|1,143,536,458|1,143,536,437|
|runs|1,140,201,524|1,140,201,524|1,140,201,446|

On the iid input the first gaps were 14 and 35. The H9 terminal
minimum had an ancestor at the empty start, with no width merges.
This suggested a physically attainable price. A post hoc wider beam
found a plan at that price with the same 22,844 groups. The checked
partition supplies the upper bound. Holding both lower bounds fixed
leaves gaps of 0 and 21. No other trial needed a retry.

**Separate scale check.** Extend the primary fixed stream to 300,000
items. Its block shuffles exhaust the full original histogram.
The measured optimum is **10,241,253,958** minutes, with 68,247 groups,
27,980 minutes over volume and 23,508 paid rank cuts. There was no
300k R7 comparison. Linear extrapolation of the observed 100k R7
time alone gives about 6,200 CPU seconds for one such run.

Across the main series, the additional 57 grid points and the
full-length case, H9 matched 78 of 79 first plans and all 79 best
plans. Every H9 scan reached zero with zero D or E omissions and zero
width merges. All terminal minima had representatives from the empty
start. No minimum came from a return seed or the J+1 fallback.
This leaves limited evidence on inputs where those relaxations
determine the final price.

## Cost of the methods

Cell entries are **mean CPU seconds / maximum peak RSS in KiB** at
W=100, L=3. The two H9 columns split first-plan generation from the
bound. The separate retry cost 37.91 s and 1,092,476 KiB. Solver
figures exclude compilation, orchestration and Python verification.
The [ledger](../../experiments/E-A2g/runs.csv) includes those costs.

| Items | Physical beam | H9 bound | R7 bound |
|--:|--:|--:|--:|
|1,000|0.63 / 37,540|2.70 / 21,772|19.70 / 86,260|
|10,000|2.27 / 71,496|82.29 / 64,616|209.72 / 87,640|
|100,000|7.89 / 266,188|293.96 / 85,916|2,074.48 / 92,676|
|300,000|20.10 / 698,144|712.69 / 127,120|unmeasured|

At 100k the three H9 solves and all four witness searches took
943.48 solver CPU seconds in total, versus 6,223.43 for R7 alone.
The beam's saved parents account for its growing memory demand.
R7 uses the same transitions, K=32768 and H=C=5, with checkpoint
I/O, a smaller scratch table and shared endpoints. Its RSS column
is an upper estimate for each endpoint. The original unmodified
executable took 21.76–22.33 s and 202,948–206,116 KiB on the primary
1k inputs. The [replay notes](../../experiments/E-A2g/README.md)
explain the comparison and cross-checks.

## What the parameter grid says

At n=1,000, seed 20261223, **60/60** H9 prices match the first
physical plan. The 12 W=100 R7 comparisons also agree. There are three
underlying input streams here. Reusing sizes at different W and L tests
the parameter changes without increasing the number of random draws.
The tests are too short to exercise the paid limit. None hits a rank
cut, including the high frontier peak at W=105.

| W | L values per law | H9 CPU s, sum of 12 solves | Peak retained keys | Peak H9 RSS KiB |
|--:|:--|--:|--:|--:|
|90|0, 1, 3, 10|35.5|192,350|34,244|
|95|0, 1, 3, 10|28.2|85,820|19,680|
|100|0, 1, 3, 10|37.4|106,225|21,788|
|105|0, 1, 3, 10|32.1|269,747|50,964|
|110|0, 1, 3, 10|31.3|162,750|31,044|

**All nonnegative loading costs on these 15 inputs.** Let g be the
ceiling of mass divided by W. Every plan has cost a + mL, where
m ≥ g. In 14 of the 15 law/capacity pairs, a plan attaining the L=0
bound already has g groups. The same plan is then optimal for all L ≥ 0.
For the run-structured input at W=110, g=210. The measured equalities
and the two feasible plans instead imply

    optimum(L) = min(106808 + 211 L, 106810 + 210 L).

Indeed any plan with at least 211 groups costs at least the first line
by the L=0 bound. A plan with 210 groups costs at least the second
line by subtracting 3·210 from the L=3 bound of 107440 and then
adding 210 L. Both lines are attained. The change of group count occurs
at L=2 where both cost 107230. This reasoning extends the observations
without extrapolating the running time or changing the executable's
integer weight limits. [loading.py](loading.py) checks the premises
and writes [all 15 curves](../../experiments/E-A2g/loading.csv).

## How much does the paid limit matter?

[Control](../../experiments/E-A2g/constant.csv) on the original
primary witnesses, changing only the paid K schedule. With 20,000
throughout, all six gaps stay zero. Peak retained keys at 10k fell
from 216,871 (maximum over the three inputs) to 40,642. A limit on
paid keys leaves clean keys uncapped.

| Length | H9 CPU s with tail increases | H9 CPU s with fixed K | Rank cuts with fixed K |
|--:|--:|--:|--:|
|1,000|9.39|4.80|141|
|10,000|324.89|67.12|2,405|

These are sums over three inputs per length. The 10k cases start
inside the raised K region of the main schedule. At 100k most cuts
run under the smaller limit. Thus a single per-item extrapolation
from the 10k default can substantially overstate the cost. This
control supports trying K=20,000 first, then increasing it if the
paid fallback or an artificial path leaves a residual. It does
not imply that changing K preserves a bound on other inputs.

## Limits and next experiment

The loads are supported on ten sizes from 2 through 45. Every
incumbent in the main comparison had peak excess at most two.
Nearby W and L were varied only on short inputs. The correlated
law implements modest repetition. It says little about long sorted
blocks, many sizes just over half capacity or multiple exceptional
residues. Breaking the volume approximation could force excess
beyond E or grow the uncapped clean frontier. Even the tiny mixed
reservation prototype sometimes visits more states than unit rooms.
See [general.md](general.md) for the correctness conditions and state
counts.

A useful next test would keep the histogram fixed and lengthen runs
deliberately, then add a separate heavy-item family. Record peak
incumbent excess, clean states, dropped transitions and terminal
origins as well as gaps. A positive price gap with an unmerged
physical ancestry suggests improving the witness first. A minimum
with artificial ancestry calls for examining the relaxation. A
failed coverage check gives no certificate.
