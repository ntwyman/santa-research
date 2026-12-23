# Does H9 transfer to new instances?

This is an **author-only** study. The reviewed D14 conclusion applies to
the original input. Here all instances are newly generated and all
objectives are standalone. A closure means that a scored, feasible plan
and the computed lower bound agree in integer minutes. Large instances
have no independent optimality review. See the
[replay and data dictionary](../../experiments/E-A2g/README.md),
[paired results](../../experiments/E-A2g/paired.csv) and
[proof assumptions and general-size extension](general.md).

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
