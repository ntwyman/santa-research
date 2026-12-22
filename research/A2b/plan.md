# H4 falsification plan

Can v14 be improved inside a contiguous run of more than 36 groups by
maximum index? Use the 1k target locations authorized in D3. Load only
the canonical vector and v14. Crossings are allowed among the freed items.
Keep all other assignments fixed. Optimize original-index charge.

First inspect v14 for group waste and local suffix-count excess around
each target. If freed groups are full and the weight of a new group at the
left endpoint exceeds all available excess, every improving solution has
the same count and zero waste. Five twos must then travel together in the
sense of a reservation of size 10. Try a right-to-left DP over physical
residuals in units of five, merging identical tuples only. Test the exact
mechanism on small examples, then try a window inside the first target
and verify all plan changes independently. The main risk is state growth
across hundreds of items. If necessary bound a neighborhood by explicit
conditions on suffix excess, or decompose at selected cuts. Accept only
strict full-plan improvements and record which negatives are conditional.
