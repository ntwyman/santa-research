# A2d · Boundary and scale test

Can moving or removing boundaries admit a cheaper assignment than the
aligned 1k A2c grid? Reuse the pinned A2b plan, original-index charges
and exact physical-residual construction. Change only the allowed windows
and stated scan limits. Repartition all members of groups led in each
interval, freezing all other groups. Include the clipped first and last
half-blocks in shifted grids so each phase covers the entire road.

First run the shifted 1k grid with the A2c limits. Independently require
the intended larger-grid settings to recover all six positive v14 controls
on their original A2b windows before starting the larger grids. Try D=15
and E=4 on full windows and D=9 and E=2 on windows with spare capacity.
Checkpoint every row. Check for fallbacks and compare CPU per window and
gain rates. A blocked cut may still matter after a shift, and large state
sets may be expensive. Validate edits against the unchanged input and
select a maximum-weight set of disjoint old group ranks. Stop after two
zero-gain scales or the 140 CPU-minute budget. Treat both orientations
as one scale. Proceed to 4k only if the stop rule and cost permit.
