# Round 3: chases and the kept-bowler doubt

Written 2026-12-22, before any win-probability estimate or matched comparison was computed on real matches.

**These are not fresh matches.** The same innings fed the wicket and runs results of rounds 1 and 2. Known beforehand: all of
those results, including the unmatched kept-bowler estimates. Not known: any effect on win probability, any split of the
next-over effect by first innings and chase, any matched comparison. Looked at while building: the win model's fit on real
chases, how well matching balances the groups, and results on simulated cricket.

## A. Does it pay in a chase?
Win probability for the chasing side comes from overs left, runs needed and wickets down, cross-fitted so no match is scored by
a model that saw it. Outcome: change in win probability during over k. Because it starts from the score AFTER the quiet over,
the higher required rate is already counted; what is left is whether the next over goes better or worse than the position
deserves. Near minus far, innings fixed effects and controls as before, plus a cubic in win probability. (Without the cubic,
the simulated bias is 0.26 to 0.28 points; with it, 0.00 to 0.03.) Bias from simulated chases that stop at the target is
subtracted. Rain-affected and no-result matches are excluded; a tie counts as half a win.

- **A1 (men's T20, both rounds pooled):** the chasing side's win probability falls in the over after a quiet one.
  Supported if the 95% interval is below 0. If it is above 0, batters come out ahead.
- **A2 (size):** call the payoff "small" if the whole interval is within 10% of what the quiet over itself is worth, either way.
- **A3:** the wicket effect is larger in chases than in first innings, men's T20. Supported if the difference is above 0.
- **A4 (secondary):** A1 for men's one-day chases.
- Also reported: chases still alive (win probability 10% to 90%), and the runs effect in chases.

Power, stated in advance: in simulation, a planted 5% rise in wickets moves win probability by only about 0.1 points per
quiet over, against about 2.3 for the quiet over itself. The expected standard error is about 0.06. So A1 will probably miss an
effect that comes from wickets alone; A2 is the test this design is good at.

## B. Is the effect missing when the bowler is kept?
Changed overs are reweighted to match kept overs on stage, wickets, innings, required rate, both bowlers' and batters' ratings,
batters' time at the crease, and dots in overs k-1, k-2 and k-3. Overs with a predicted chance of being kept outside 5% to 95%
are dropped.

- **B1 (men's T20):** changed minus kept, wickets. **B2:** the same with one-day added.
- Interval excludes 0: who bowls next matters, and the main claim must be narrowed. Interval inside -3% to +3%: doubt removed.
  Anything else: **unresolved**, and the README must say so.

Power, stated in advance: the standard error for B1 is likely near 2 points, so "unresolved" is the most likely outcome.
