# A2e · Can a long rearrangement improve the incumbent?

A2d freezes groups on either side of every trial. A whole-road scan
can change all 68,247 groups, move spare capacity and change group count.
The canonical UB has total spare capacity 62, all in groups led by
2, 17, 196 and 738. Its occupied suffix exactly matches its volume in
1,775 places. Competitors need not return to any of those cuts empty.

For the incumbent U and another plan P scan actual indices downward.
Let delta(t) be the sum over u >= t of the group count difference
B_u(P) - B_u(U), with weight four at zero. At the end this equals
F(P)-F(U). Try a conditional exact DP requiring delta(t) <= A at every
cut, initially A=0 and then positive. A path can pay extra cost early
and recover it later within this allowance. Use actual two-item credits
and permit both kinds of reservation anywhere. No packet boundaries,
fixed group count or fixed window endpoints. Instrument any space or
excess limits. Compare old and new costs only on the original indices.

First falsification tests: tiny cases against the independent subset
oracle, an engineered long move and a known improving v14 control.
Pilot tractability in the last few thousand positions and measure
how many states survive. Continue across the road if feasible. If the
allowance becomes expensive, try stronger admissible lookahead or
targeted large windows where the incumbent incurs high excess.
Qualify all negative results by the exact restrictions executed. A
changed UB requires a complete independently validated partition.
Log all trials including failures. Stop on diminishing information
or before 28,800 CPU-seconds. Keep to three concurrent 2 GiB jobs or
fewer, 300 seconds wall each.

## Additional diagnostic after A=0

A cheap band test can potentially yield an unconditional lower bound.
Any strictly better path either respects the band or re-enters it for
the **last** time at some i. In the latter case cost difference just
before i was at least A+1. On the re-entry step the new excess e is
strictly below the incumbent excess. Start a fictitious state just
after this step with the same e and credit, price A+1 plus that step's
relative charge, and a single slot large enough for all its live room.
Try all such seeds. This forgets earlier history only once per path.
The remaining suffix of the scan must stay within the band. If this
relaxation is cheap, test whether it excludes gains at least as large
as the remaining global gap. Stress-test the re-entry proof against
tiny exact optima. Any global bound is provisional pending review.

Fixed last-return seeds already confer about 30 minutes of false credit
in the first 30k positions. That slack makes the fixed-band search
progressively more expensive. Try a nonincreasing ceiling C, initially
zero. If a layer is too large, lower C just below the first excluded
integer price (including unavoidable future peak from volume rises).
This is a ceiling on the running cost difference, not a limit on how
many real paths may beat it. At the terminal cut take the smaller of
the best survivor and C+1. A better real history has to stay inside C
from its last re-entry onward. All seeds on step i must use the OLD
ceiling before that step. Track every decrease. Run exact-oracle,
small K and whole-road pilots before larger K.

## Keep information about near misses

The K=2,000 hard cutoff allows a 6,265-minute fictitious gain. Test
a second boundary a fixed number of minutes above the K-th score.
Keep states up to the inner cutoff exactly as before. In the extra
strip up to the outer ceiling group initially excluded states by
(actual excess, credit) and take minimum price and maximum total room
as a single slot. Beyond the outer ceiling apply last re-entry as
before. This preserves information from the previous frontier near
the cutoff without discarding any path that stays inside the ceiling.
Require zero unrepresented D/E overflows. Test K=1,8 first; compare
full data to K=2,000 hard clipping and scale up only if promising.

Test pricing the K cutoff after the same dominance lookup as expansion.
Only the chosen ceiling changes. Retain all keys under it and recheck
dominance at actual expansion. This avoids paying for dominated states
when setting K. Compare the ceiling after the first 50k positions at
K=50,000 and CPU before committing to a full pass.

## Wider physical test after calibration

The historical 202k gain costs 37 minutes of temporary overspend even
within the shortest common tight-cut interval. Try A=40 on the entire
suffix [1173,300000), freezing the groups below 1173 and retaining the
suffix group count. Both old and new suffix plans must be exactly full.
Every group uses a multiple of five twos. Therefore the descending
reassignment theorem needs only ten-unit reservations, with no internal
cuts or restriction on group span. Compare suffix cost per 10k positions
with the general A=32 search. Test the packet-only branch on the five
non-head positive controls and tiny fully packed examples.

The full suffix has far fewer states at A=40. Apply last re-entry there
at fixed A, using the exact credit and zero pair waste implied by full
groups. If this returns zero without omitted openings it excludes
*every* saving at that suffix group count. If it returns a negative
value record it only as a conditional bound. Compare to offset oracle
cases and the same historical non-head changes.

## Let the full suffix exchange with the head

An A=40 global extension can allow two 5-unit pair reservations before
1173, then unrestricted pairs, all 10-unit reservations throughout,
arbitrary crossing groups and any terminal group count. The two units
of pair waste match what is needed for 29,669 twos modulo five, but
neither their location nor a final fill is prescribed. The prior
waste w modulo five at each uncovered two equals current suffix
slack modulo five. As long as w ≤ 2 this uniquely identifies w.
Test on tiny independent reservation enumeration before a full pass.

At the fixed 40 ceiling, returns near index 202599 grant fictitious
credit that remains available even 20k indices later. Test whether
raising the ceiling *before* high-pressure stretches removes those
returns. In ascending local order let p[0]=0 and
p[i+1]=max(0,p[i]+4*b[i]-1), using only incumbent excess b. Set C[0]=0
and C[i]=max(36,min(80,18+floor(p[i]/5))) for i>0. This grants extra
margin ahead of runs averaging more than 0.25 excess. C can rise by
at most one in scan order, so e=b is also eligible for a seed. Use the
exact future ceilings in the volume lookahead. Recheck the construction
against full offset optima. Prioritize this test if the constant-return
pilot slows under accumulated fictitious credit.

The K=200,000 test hit 59 omitted width transitions near 62k. Discard
that trial as evidence of a bound. Rerun from the empty suffix with
higher K and the pressure proof's two-smallest merge enabled whenever
storage fills. Record all those relaxations and require no dropped
transitions. Test that code path with deliberately tiny slot capacity
and the independent oracle before running the normal width.

## Test for a necessary crossing

The pressure relaxation on the entire full suffix returns zero.
To lift the suffix count restriction, an extra suffix group would
need to save 1177 or more in charges from cuts at least 1173 to
pay for carrying that group through the frozen head. Use the K=50,000
global partial price already recorded at 1459 (39 incumbent excess
charges away) to exclude it, with a proof for the lookahead.
Independently test unrestricted optimality of the 1173-item head by
last re-entry at increasing ceilings. If both succeed, a strict gain
must cross index 1173, even if both sides change and group counts vary.

## After the pause

The original head minimum matched its price in the unrestricted return
test at 24. Together with the suffix and extra-group results, every
strict improvement would have to cross the cut. Test that interaction
directly. Start from the empty suffix and allow crossing, arbitrary
group count and all head choices, but use only five-two packets before
cut 1173. Re-entry on that side must have zero pair waste. This covers
all partitions whose groups led at or above 1173 are full. If the
result is zero, a crossing and distant waste are both necessary.
Compare on small offset inputs with independently enumerated
reservations. Use the position-dependent price calculation and retain
counts of every synthetic merge and any unrepresented transition.

## Try to cover all pair choices

The zero early-pair test has no omissions and gives zero. A real
reservation path can leave the class with w=0 only once. After a pair
purchase even one unit of waste prevents all 1,775 later potential
zero-slack matches that it encounters. This might erase spurious lower
prices injected into the positive-waste class given enough distance.

Keep the pressure ceiling C for w=0 on the entire road. For w>0 choose
a second ceiling J at most C. Let J grow by at most 1 on any step, but
lower it whenever necessary to retain only the first K positive-waste
states, excluding a whole score class at ties. Only w=0 can precede a
clean return. Either class can precede a return with w>0 so use J from
the previous cut for those seeds. Generate both w=0 and w=5 if waste
is zero modulo five. Compute an optimistic future peak using the
maximum possible J growth. Test tiny K against unrestricted optima
before attempting this on all 300k items. A final J below −1 can give
only a lower bound even if the minimum stored value is zero.

The first 40k steps show J recovering despite repeated cuts, with
spurious minima roughly 30 below J. The last 16k positions of the
prior K=400k pass included the final surviving seed at 14625. Use
K=20,000 on the paid layers until cut 16000, 200,000 below that and
1,000,000 below 1173, preserving a separate copy of the frontier at
16000. This limits artifacts near the last cuts where little distance
remains for their effect to decay. The proof works for any sequence
of K values. The clean class still has no cap.
