# The Other End: tests fixed before any result was seen

Written 2026-12-22, after parsing the data and choosing the estimator on simulated cricket, and before any
relation between dot balls and later wickets was computed on real matches. Seen beforehand: match and ball
counts, average wicket and dot rates, and how dot counts correlate between overs. This is a local file with
a recorded hash, not an entry in a public registry.

## Question
Bowler A bowls a quiet over. Is bowler B, at the other end, then more likely to take a wicket?

## Sample
Men's Tests, ODIs and T20s (internationals, IPL, BBL, CPL, PSL, Blast) from Cricsheet. Women's ODIs and T20s
are a replication. Exposed overs have six legal balls, one bowler and no wicket.

## Measure
Quietness q = dot balls (no run of any kind) in the over, standardised within format and five-over block.
Outcome = wickets credited to B in the next over. Effects are per 1 SD of q, relative to the average wicket rate.

## Primary estimator: near minus far
Regress B's wickets on q of the over just gone (k-1) and q of the over two earlier from the same end (k-3),
same two batters in throughout, with innings fixed effects, over number, wickets down, balls faced by both
batters, ratings of both batters and both bowlers, and required rate in chases. The effect is the k-1
coefficient minus the k-3 coefficient. Pitch and conditions act on both; fresh pressure acts on the near one.
Errors clustered by match. It understates pressure that lasts three overs undiminished.

## Hypotheses
- **H1 (T20), H2 (ODI), H3 (Tests):** the effect is positive. Supported if the 95% interval is wholly above
  +1% (the largest average bias in simulation, rounded). "No meaningful effect" if it is wholly inside -3% to +3%. Otherwise
  unclear. Holm-adjusted p-values across the three are also reported.
- **H4:** the effect is larger in T20s than in Tests (95% interval of the difference above 0).
- **H5 (the mechanism):** after a quiet over T20 batters attack, so runs in the next over go UP on the same
  near-minus-far contrast (95% interval above 0).
- **H6 (who feels it):** within over k, the batter who faced more of the dots in over k-1 is more likely to be
  the one dismissed, per ball, T20s (over fixed effects, 95% interval above 0).
- **H7 (the ranking):** some bowlers really do earn wickets for partners. For each bowler, average B's wickets
  above expectation in overs following theirs, within innings; split matches into odd and even. Supported if
  the split-half correlation among bowlers with 300+ such overs is above 0 (95% bootstrap interval).
  If H7 fails, no ranking is presented as real.

## Checks
- **K1:** simulation, near-minus-far bias at most 1% on average with no pressure, planted 5% recovered within 1.5 points. (Passed before writing.)
- **K2:** H6 estimator gives an interval covering 0 on simulated matches with no batter-specific pressure. If not, H6 is void.
- **K3:** known truth recovered in real data: a batter new to the crease is easier to dismiss, and higher-rated bowlers take more wickets.
- **K4:** if the standard error in a format exceeds 1.5%, a null there is called underpowered.

## Also reported, not tests
The naive estimate, the plain innings-fixed-effects estimate, effects at one to six overs' distance, effect by dot count
including maidens, and women's cricket.
