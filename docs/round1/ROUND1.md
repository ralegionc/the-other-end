# The Other End: round 1 (superseded)

Kept for the record. Round 2 found this round's runs estimate was inflated by the method. See the main README.

**Do dot balls at one end create wickets at the other?** Cricket calls it "bowling in partnerships". I tested it on
11,551 men's matches, ball by ball.

**In T20, yes, a little. In ODIs and Tests, no clear sign of it. And no bowler can be shown to be special at it.**

![Effects on wickets and runs in the next over](./2_verdicts.png)

After a quieter T20 over (about 1.3 extra dot balls), the bowler at the other end is 4.1% more likely to take a wicket
(95% interval 2.3% to 5.9%). That is about one extra wicket for every 77 such overs. The next over also goes for
3.7% *more* runs, which suggests why: batters try to catch up, and sometimes it costs them.

![Wicket chance in the overs after a quiet over](./1_ripple.png)

## Results against the tests fixed in advance

| Test | Result | Verdict |
|---|---|---|
| H1: T20 wickets go up | +4.1% [+2.3, +5.9] | **Supported** (Holm p = 0.00004) |
| H2: ODI wickets go up | +1.6% [-0.5, +3.7] | Unclear |
| H3: Test wickets go up | -1.3% [-3.5, +0.9] | Unclear |
| H4: bigger in T20 than Tests | +5.4 points [+2.6, +8.3] | **Supported** |
| H5: T20 runs go up too | +3.7% [+3.1, +4.3] | **Supported** |
| H6: the batter who faced the dots is the one who falls (T20) | -0.7% per dot [-4.7, +3.4] | Not supported |
| H7: some bowlers reliably earn wickets for partners (T20) | split-half r = -0.10 [-0.29, +0.07] | **Not supported** |

H7 also fails in ODIs (r = 0.00) and Tests (r = -0.01), so there is no ranking here. Any list of "best partners" from this
data would be mostly luck.

## Why the obvious method is wrong

A hard pitch gives dots *and* wickets, and a new batter blocks, so wickets also cause dots. I built simulated cricket with
**no** pressure effect at all. The simple analysis still reported +4% to +15%. Comparing within an innings left up to +4%.

So I compare two overs from the same end: the one just bowled, and the one before it. Pitch affects both. Fresh pressure
affects only the latest. On simulated cricket this gives at most 1% false effect on average, and finds a planted 5% effect as
5.2% to 6.0%.

## Trying to break the T20 result (not planned in advance)

- Holds in first innings (+2.7%) and chases (+5.7%), with the batter on strike held fixed (+4.1%), and with both batters settled (+4.0%).
- A placebo comparing two older overs finds nothing clear (+1.5% [-1.1, +4.2]).
- **Weaker since 2021** (+2.3% [-0.2, +4.7]) than before (+6.9%).
- **Weaker in internationals** (+1.5% [-1.3, +4.2]) than in leagues (+6.5%).
- Strongest in overs 7 to 15 (+6.4%), and absent in overs 4 to 6 (-0.8%).
- ODI overs 41 to 50 show +9.2% [+4.1, +14.4]. It fits the T20 story, but it is one of many slices, so treat it as a lead.
- Women's T20 (+3.1% [-0.9, +7.0]) and ODIs (+2.6% [-1.9, +7.0]) lean the same way but are too uncertain to confirm it.

## Limits

- Observational data. The method removes what lasts across overs, not everything.
- A short defensive mood that fades within an over or two would push the estimates down, perhaps most in Tests and ODIs.
- Pressure that builds over many overs and stays would be partly cancelled, so this tests *fresh* pressure.
- "Batters try to catch up" is inferred from runs. There is no shot or ball-tracking data.
- The registered H6 method failed its simulation check and was replaced before touching real data: see [DEVIATIONS.md](../../DEVIATIONS.md).
- Tests were written in a local file ([PREREGISTRATION.md](../../PREREGISTRATION.md)), not a public registry.

## Related work

"Hunting in Pairs" (working paper, hosted by Johan Fourie) asks whether a *better* partner helps a bowler and appears to find
no effect. I could only read search extracts, not the paper. The question here is what the partner *just did*.

## Run it

Put the Cricsheet JSON zips (tests, odis, t20s, ipl, bbl, cpl, psl, ntb) in `data/raw/`, then:

```
pip install -r requirements.txt
python src/parse.py
python src/simulate.py T20                 # also ODI, Test
python src/make_overs.py T20 male          # also ODI, Test; female for T20, ODI
python src/main.py T20 male
python src/check_who.py
python src/run_who.py T20
python src/robust.py T20
python src/figures.py
python -m pytest tests
```

Data: [Cricsheet](https://cricsheet.org). Matches involving Afghanistan's men are withheld by the source.
