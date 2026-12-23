"""Real minus calibrated null, pooling and verdicts -> results/round2.json"""
import os, sys, json, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.stats import norm
from calibrate import GROUPS, R
from estimate import pool
N = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(R, "results", "null_*.csv"))]); P = lambda c: N[(N.cpl == c) & (N.press == 0)]
E = {g: json.load(open(os.path.join(R, "results", f"real2_{g.replace(' ', '')}.json"))) for g in GROUPS}


def adj(g, k, c=.8):
    b, s = E[g][k]; n = P(c); n = n[(n.group == g) & (n.k == k)].b
    if len(n) == 0: return b, s, np.nan
    return b - n.mean(), np.hypot(s, n.std(ddof=1) / len(n)**.5), n.mean()


def show(t, x, u=100, unit="%"): print(f"  {t:44s} {u*x[0]:+6.2f}{unit} [{u*(x[0]-1.96*x[1]):+.2f}, {u*(x[0]+1.96*x[1]):+.2f}]" + (f"  bias removed {u*x[2]:+.2f}" if len(x) > 2 and x[2] == x[2] else ""))


O = {}
for g in GROUPS:
    print(g, "n", E[g]["n"], "same-bowler n", E[g]["n_same"]); O[g] = {}
    for k in E[g]:
        if isinstance(E[g][k], list): O[g][k] = adj(g, k); show(k, O[g][k], 1 if k.startswith("value") else 100, " runs" if k.startswith("value") else "%")
a, b = "T20 r1", "T20 new"; V = {}
V["R1 new T20 wickets"] = O[b]["cw"]; V["R2 new T20 runs"] = O[b]["runs"]; V["R3 late one-day"] = pool(O["One-day new"]["late cw"], O["ODI women"]["late cw"])
V["R4 first-class wickets"] = O["First-class new"]["cw"]; V["R5a boundaries all T20"] = pool(O[a]["bd"], O[b]["bd"]); V["R5b caught minus bowled/lbw"] = pool(O[a]["caught-bowled"], O[b]["caught-bowled"])
V["R6 value to batting, all T20 (runs)"] = pool(O[a]["value val"], O[b]["value val"])
V["H1 recal T20 wickets"] = O[a]["cw"]; V["H2 recal ODI"] = O["ODI r1"]["cw"]; V["H3 recal Test"] = O["Test r1"]["cw"]; V["H5 recal T20 runs"] = O[a]["runs"]
V["all T20 wickets"] = pool(O[a]["cw"], O[b]["cw"]); V["all T20 runs"] = pool(O[a]["runs"], O[b]["runs"]); V["all one-day men wickets"] = pool(O["ODI r1"]["cw"], O["One-day new"]["cw"]); V["all red-ball wickets"] = pool(O["Test r1"]["cw"], O["First-class new"]["cw"])
V["C3 all T20 same bowler wickets"] = pool(O[a]["same bowler cw"], O[b]["same bowler cw"]); V["C3 all T20 same bowler runs"] = pool(O[a]["same bowler runs"], O[b]["same bowler runs"])
V["value: runs part"] = pool(O[a]["value runs"], O[b]["value runs"]); V["value: wicket part"] = pool(O[a]["value wcost"], O[b]["value wcost"])
print("VERDICTS")
for k, x in V.items(): r = "runs)" in k or k.startswith("value"); show(k, x, 1 if r else 100, " runs" if r else "%")
p = {k: 2 * norm.sf(abs(V[k][0] / V[k][1])) for k in V if k[:2] in ("R1", "R2", "R6")}; c = 0
for i, k in enumerate(sorted(p, key=p.get)): c = max(c, min(1, (3 - i) * p[k])); print("  Holm", k, round(p[k], 5), round(c, 5))
for c in (0., .8, 1.6): print("  coupling", c, "all T20 wickets"); show("", pool(adj(a, "cw", c), adj(b, "cw", c))); show("first-class", adj("First-class new", "cw", c)); show("value", pool(adj(a, "value val", c), adj(b, "value val", c)), 1, " runs")
print("  runs saved by quiet over per SD", E[a]["runs saved per SD"], E[b]["runs saved per SD"], "wicket cost", E[a]["wicket cost"], E[b]["wicket cost"], "base", E[a]["base_cw"], E[a]["base_runs"])
json.dump({"V": {k: list(x[:2]) for k, x in V.items()}, "O": {g: {k: list(x) for k, x in d.items()} for g, d in O.items()}, "p": p}, open(os.path.join(R, "results", "round2.json"), "w"), indent=1, default=float)
