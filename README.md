# The Other End

**Do dot balls at one end create wickets at the other?** Cricket calls it "bowling in partnerships". I tested it on 16,770
men's matches, ball by ball, including 5,219 set aside to check the claim after it was made.

1. **In T20 and one-day cricket, yes.** A quiet over makes a wicket in the next over about 4% to 5% more likely.
2. **In first-class cricket, no.** No version of the analysis shows an increase. A small decrease cannot be ruled out.
3. **It is worth almost nothing, setting or chasing.** Batters hit back, and the runs they take cancel the extra wickets. The
   quiet over is valuable for the runs it saves, not for the wickets it "builds".

![Wicket effect by format, in old and new matches](figures/1_replication.png)

"Quiet" means about 1.2 to 1.5 more dot balls than usual. In T20 the effect is one extra wicket for every 67 such overs.

## What it is worth

![Value of a quiet over in runs](figures/2_what_it_is_worth.png)

In a T20 first innings, a quieter over saves about 2.8 runs. The next over brings slightly more wickets (worth 0.05 runs to
the bowling side) and more runs (costing 0.12). Net: +0.07 runs to the *batting* side, 95% interval -0.02 to +0.16.
In one-day first innings it is also close to zero: a quiet over saves 2.4 runs, the next adds 0.05 for the bowling side [-0.03, +0.12].

### And in a chase?

Pressure should pay most here, because dots also push up the required rate. It does not.

![Win probability after a quiet over in a chase](figures/4_chases.png)

A quiet over costs a T20 chasing side 2.2 points of win probability, required rate included. The next over then changes it by
+0.08 points [-0.04, +0.20], in the *batters'* favour if anything. In one-day chases the batters gain a little: +0.09
[+0.03, +0.15]. This uses 9,528 T20 and 2,960 one-day chases and a win model that is accurate to about 1.5 points in every band.

## Why the obvious method is wrong

![False effects on simulated cricket](figures/3_the_trap.png)

A hard pitch gives dots *and* wickets. A wicket brings in a new batter, who blocks, so wickets also cause dots. On simulated
cricket with no pressure at all, the simple comparison still reports a 4% to 15% effect.

1. **Compare two overs from the same end:** the one just bowled and the one before it. Pitch affects both, fresh pressure only the latest.
2. **Measure what bias is left.** The simulator is tuned until its dot-ball patterns match each real competition, then the
   method is run on it with no pressure. That bias is subtracted.

## Round 2 tests, fixed before the new matches were tested

| Test | Result | Verdict |
|---|---|---|
| R1: new T20 leagues, wickets go up | +4.6% [+1.1, +8.0] | **Supported** (Holm p = 0.02), but [leans on the bias correction](#verification) |
| R2: new T20 leagues, runs go up | +1.8% [+0.7, +2.9] | **Supported** (Holm p = 0.005) |
| R3: one-day overs 41 to 50, new data, wickets go up | +10.6% [+3.8, +17.4] | **Supported** |
| R4: first-class, no meaningful effect (within 3%) | -1.0% [-2.5, +0.5] | **Supported**, but [leans on the bias correction](#verification) |
| R5: T20 boundaries go up *and* catches rise more than bowled/lbw | +2.7% [+1.7, +3.7]; +0.5% [-3.7, +4.7] | Half: boundaries yes, catches no. **Not supported** as written |
| R6: the next T20 over is net better for batters | +0.07 runs [-0.02, +0.16] | **Not supported** (close to zero either way) |

New data: Syed Mushtaq Ali, Super Smash, SA20, ILT20, LPL, BPL, MLC, Nepal PL and Mzansi SL (T20); One-Day Cup, with women's
ODIs for R3; County Championship, Sheffield Shield and Plunket Shield (first-class).

## What round 2 corrected in round 1

- **The T20 runs effect was inflated.** Round 1 said +3.7%. About 1.4 points of that came from the method. It is now +2.3%.
- **The method hid some wickets.** Batters drift between attacking and defending, which pushes the estimates down. Corrected,
  round 1's T20 effect is +4.7% [+2.7, +6.8], ODIs +2.2% [-0.2, +4.6] and Tests +0.3% [-2.0, +2.6].
- Pooling both rounds (not planned): T20 +4.7% [+2.9, +6.5], one-day +3.6% [+1.6, +5.6], first-class and Tests -0.6% [-1.9, +0.7].
- Two round 1 failures still stand: it is not specifically the batter who faced the dots who falls, and **no bowler can be shown to
  be special at earning wickets for partners.** See [round 1](docs/round1/ROUND1.md).

## Is it just the captain's choice of bowler? Unresolved

When the next bowler had also bowled the previous over from that end, round 2's T20 effect fell to +0.7% [-2.8, +4.1]. If the
effect needs a bowling change, it may be the captain's doing and not pressure.

- **Matched test (round 3).** Changed overs were reweighted to look like kept ones. Changed minus kept: +1.5 points
  [-2.4, +5.4] in T20, +1.0 [-2.0, +3.9] with one-day added. No clear difference, but too wide to rule one out.
- In those matched T20 overs the effect was small and unclear in *both* groups: +1.4% [-1.0, +3.8] changed, 0.0% [-3.0, +2.9]
  kept (bias not removed). So it may be weaker in the situations where captains usually keep a bowler on.
- For pressure: captains do not bring on better or worse bowlers after a quiet over (they keep the same one about 1 point more often), and comparing each bowler only with himself
  the effect remains, +3.6% [+1.7, +5.5] and +7.1% [+3.0, +11.1] in the two T20 sets (unplanned, bias not removed).

## Round 3 tests

Fixed before any win-probability or matched result, but on matches already used above.

| Test | Result | Verdict |
|---|---|---|
| A1: T20 chasing side's win chance falls in the next over | +0.08 points [-0.04, +0.20] | **Not supported** |
| A2: that payoff is within 10% of the quiet over's own worth | -3.6% [-9.0, +1.8] (minus = to batters) | **Supported**: small |
| A3: T20 wicket effect larger in chases than first innings | +3.1 points [-0.4, +6.6] | **Not supported** (and [not blind](DEVIATIONS.md)) |
| A4: A1 for one-day chases | +0.09 points [+0.03, +0.15] | **Not supported**: the opposite sign |
| B1, B2: effect differs when the bowler is kept | see above | **Unresolved** |

## Verification

- **Rebuilt from the raw files:** every result on real matches came out the same.
- **Recomputed with separate code** ([verify/](verify)): new parser, SQL features and a published regression package. All six men's
  datasets gave the same number of overs, and the wicket, runs, boundary and dismissal-type estimates agree to 0.01 points. The value,
  matched-bowler and captain checks agree closely too, and a different win model also finds no payoff in chases.
- **Fresh simulations** with 15 to 30 new seeds per setting, to see which verdicts depend on the bias correction:

| Wickets in the next over | No correction | Mood has no link to wickets | Planned setting | Double the link |
|---|---|---|---|---|
| New T20 leagues alone (R1) | +3.0% [-0.4, +6.4] | +2.7% [-0.7, +6.2] | +4.0% [+0.6, +7.5] | +5.3% [+1.9, +8.8] |
| All T20 | +3.9% [+2.2, +5.5] | +3.4% [+1.8, +5.1] | +4.2% [+2.6, +5.9] | +5.1% [+3.4, +6.7] |
| New one-day matches alone | +5.8% [+2.3, +9.2] | +5.0% [+1.5, +8.5] | +6.2% [+2.8, +9.7] | +6.6% [+3.1, +10.1] |
| All one-day | +2.7% [+0.9, +4.5] | +1.9% [+0.0, +3.7] | +3.7% [+1.9, +5.6] | +4.8% [+2.9, +6.6] |
| New first-class (R4) | -1.9% [-3.4, -0.5] | -2.5% [-4.0, -1.0] | -1.2% [-2.8, +0.4] | +0.7% [-0.8, +2.3] |

The new T20 leagues point the same way every time, but are only clearly above zero with the planned correction or a stronger one.
The T20 claim is firm because of all the T20 matches together, not because the new leagues prove it alone. The new one-day matches
do hold up alone at every setting. R2 (runs), R5's boundaries and R6 keep their verdicts at every setting.

## Limits

- Observational data. The bias correction is only as good as the simulator. It assumes how far a batter's mood moves wicket
  risk; from no link to double the assumed one, the pooled T20 effect ranges from +3.4% to +5.1%, always clear of zero.
- Women's T20 leagues are inconclusive (+1.6% [-3.8, +7.1]) and the simulator fits them poorly.
- Round 1 found the T20 effect weaker since 2021 and in internationals. That was not retested.
- This tests *fresh* pressure. Pressure that builds over many overs would be partly cancelled.
- The win-probability test can rule out a large payoff, not find a tiny one: 5% more wickets alone is worth only about 0.1 points.
- The one-day chase gain is small and leans on the bias correction (+0.04 [-0.02, +0.10] without it).
- Win probability ignores who is batting and bowling, except through the same controls as the other tests.
- "Batters hit back" is inferred from runs and boundaries. There is no shot data.
- Tests were written in local files with recorded hashes, not a public registry.

## Related work

"Hunting in Pairs" (working paper, hosted by Johan Fourie) asks whether a *better* partner helps a bowler and appears to find
no effect. I could only read search extracts, not the paper. The question here is what the partner *just did*.

## Run it

One command rebuilds every number and figure from the raw files, then runs the tests. Cricsheet JSON zips go in `data/raw/` (tests, odis, t20s, ipl, bbl, cpl, psl, ntb) and `data/raw2/` (sma, ssm, sat, ilt, lpl, bpl,
mlc, npl, msl, wbb, wpl, rlc, cch, ssh, pks).

```
pip install -r requirements.txt
python src/run_all.py        # about 20 minutes on 16 threads
```

The separate checks also need `pip install duckdb pyfixest scikit-learn`; see the first lines of each file in `verify/`.

Plans: [round 1](PREREGISTRATION.md), [round 2](PREREGISTRATION_ROUND2.md), [round 3](PREREGISTRATION_ROUND3.md), [deviations](DEVIATIONS.md).
Data: [Cricsheet](https://cricsheet.org), which withholds matches involving Afghanistan's men.
Code: [MIT licence](LICENSE).
