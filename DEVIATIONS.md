# Deviations from the preregistration

**1. H6 estimator replaced (2026-12-22, before H6 was run on real data).** Check K2 failed: on simulated matches
with no batter-specific pressure, the registered over-fixed-effects estimator returned +44%. That version is void.
Replacement: only the first ball of over k. Regress dismissal on the striker's excess dots in over k-1 and the
non-striker's excess dots, innings fixed effects and the same controls; the effect is striker minus non-striker,
per dot. It must pass K2 (simulated interval covering 0) or H6 stays void.

**2. A3 was not blind (found 2026-12-22, after round 3 ran).** The round 3 plan says no first-innings and chase split of the
next-over effect was known. That is wrong. Round 1's robustness checks had already reported it for T20 wickets (+2.7% first
innings, +5.7% chases, no bias correction). A3 is therefore a recheck of a known pattern. It failed anyway. The plan file is
left as it was locked. The win-probability results (A1, A2, A4) were not known.

**3. Round 1 simulation figures replaced (2026-12-22).** A full rebuild from the raw files matched every saved result except round
1's three simulation files. Those had been run before batter moods were added to the simulator, which changed its random
draws. They and figure 3 now come from the final code. The planted 5% effect comes back as 5.2% to 6.0% (previously 4.4% to
6.2%), and the largest false effect of the final method is 0.6% (previously 1.0%). No result on real matches changed.
