"""Unregistered attempts to break the headline: near-minus-far in subsets.   python src/robust.py T20"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from features import near_far
from estimate import contrast, ols, design
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); f = sys.argv[1]; L = {"T20": 20, "ODI": 50}.get(f, 0)
O = pd.read_parquet(os.path.join(R, "data", f"overs_{f}_male.parquet")); M = pd.read_parquet(os.path.join(R, "data", "matches.parquet")).set_index("match_id")
N = near_far(O); N["comp"] = N.match_id.map(M.comp); N["year"] = N.match_id.map(M.date).str[:4].astype(int); med = N.year.median()
S = {"all": N.index >= 0, "innings 1": N.innings == 1, "innings 2": N.innings == 2, f"before {med:.0f}": N.year < med, f"{med:.0f} on": N.year >= med}
if f == "T20":
    S |= {"overs 4-6": N.over < 6, "overs 7-15": (N.over >= 6) & (N.over < 15), "overs 16-20": N.over >= 15, "internationals": N.comp == "t20s", "leagues": N.comp != "t20s"}
if f == "ODI": S |= {"overs 4-10": N.over < 10, "overs 11-40": (N.over >= 10) & (N.over < 40), "overs 41-50": N.over >= 40}
if f == "Test": S |= {"new ball (to 20)": N.over < 20, "after 20": N.over >= 20}
S |= {"both batters 10+ balls": np.minimum(N.s_bf, N.ns_bf) >= 10}
out = {}
for k, s in S.items():
    d = N[s].reset_index(drop=True); out[k] = contrast(d, L)[:2] + (len(d),)
# strike control: rating of the batter actually on strike at the start of over k, and whether strike is with the lower rated
d = N.copy(); st = np.where(d.s == d.s_x, 1, 0); X0 = design(d, True, L)
X = np.column_stack([X0, st, st * d.s_cw + (1 - st) * d.ns_cw, np.log1p(st * d.s_bf + (1 - st) * d.ns_bf)]); m = d.cw.mean()
b, s = ols(d.cw, np.column_stack([d.q + d.q3, -d.q3]), X, d.match_id, d.iid); out["strike held fixed"] = (b[1] / m, s[1] / m, len(d))
# same estimator with the pair-order placebo: k-3 vs k-5 cannot see fresh pressure if it lasts one over
P = O[["iid", "over", "q", "wk", "ok"]].copy(); d = N.copy()
for h in (4, 5):
    p = P.assign(over=P.over + h).rename(columns={"q": f"q{h}", "wk": f"wk{h}", "ok": f"ok{h}"}); d = d.merge(p, on=["iid", "over"])
d = d[(d.wk4 == 0) & (d.wk5 == 0) & d.ok5].reset_index(drop=True)
out["PLACEBO far (k-3) minus farther (k-5)"] = contrast(d, L, a="q3", b="q5")[:2] + (len(d),)
json.dump(out, open(os.path.join(R, "results", f"robust_{f}.json"), "w"), indent=1, default=float)
print("==", f)
for k, (b, s, n) in out.items(): print(f"  {k:40s} {100*b:+6.2f}% [{100*(b-1.96*s):+.2f}, {100*(b+1.96*s):+.2f}] n={n}")
