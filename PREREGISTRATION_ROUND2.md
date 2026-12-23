# Round 2: tests fixed before any new match was tested

Written 2026-12-22. Known beforehand: all of round 1, and for the new matches only their counts, average rates and dot-ball
autocorrelation. No wicket-after-dots, runs-after-dots, boundary, dismissal-type or value result had been computed on them.

## Why
Round 1 judged effects against zero or a rounded 1% allowance. New simulations show that is not good enough: with no pressure
at all the runs estimate can reach +2% in T20, and batters drifting between moods can push wicket estimates down by 2 to 4%.

## Calibrated null
For each group of matches the simulator's pitch spread, pitch drift and batter mood are tuned so dot counts correlate across
overs as in the real matches. The estimator is run on that tuned cricket with NO pressure. That average is the bias.
**Adjusted effect = real estimate minus bias**, with both uncertainties combined. A mood is assumed to move log wicket risk by
0.8 of what it moves dot-ball log odds; 0 and 1.6 are reported as sensitivity.

## New data (no overlap with round 1)
Men's T20: Syed Mushtaq Ali, Super Smash, SA20, ILT20, LPL, BPL, MLC, Nepal PL, Mzansi SL. One-Day Cup. First-class: County
Championship, Sheffield Shield, Plunket Shield. Women's T20 leagues: WBBL, WPL (calibration fits worst; reported, not decisive).

## Hypotheses (adjusted effects, per 1 SD of dots, near minus far as in round 1)
- **R1:** new men's T20: wickets in the next over go up. Supported if the 95% interval is above 0.
- **R2:** new men's T20: runs in the next over go up. Same rule.
- **R3:** late one-day overs (41 to 50), One-Day Cup and women's ODIs pooled by inverse variance: wickets go up. Same rule.
  This tests the +9.2% lead from men's ODIs, which is excluded.
- **R4:** first-class cricket: no meaningful effect on wickets. Supported if the interval is inside -3% to +3%.
  "Pressure" if it is above 0.
- **R5 (mechanism, all men's T20):** boundaries in the next over go up, interval above 0; and caught dismissals rise more than
  bowled and lbw together (interval of the difference above 0; not calibrated, since simulation has no dismissal types).
- **R6 (is it worth it?, first innings, all men's T20):** score each over as runs plus the change in expected remaining runs, so
  a wicket is charged at its real cost. Prediction: after a quiet over the next over is net BETTER for the batting side,
  interval above 0. If the interval is below 0, pressure helps the bowlers.

R1, R2, R4 and R6 are the headline tests; Holm-adjusted p-values are reported for R1, R2 and R6. Round 1's H1 to H3 and H5 are re-judged with calibration
and reported whatever happens.

## Checks
- **C1:** calibration error (rmse of autocorrelations) under 0.01, otherwise the group is flagged.
- **C2:** planted 5% on calibrated T20 is recovered within 1.5 points after adjustment.
- **C3:** captains might react to a quiet over by changing the next bowler. Repeat using only overs whose bowler also bowled the
  previous over at that end. R1/H1 are called fragile if the sign flips.

Power, stated in advance: if the T20 effect is 4%, R1 has roughly a two in three chance of showing it.
