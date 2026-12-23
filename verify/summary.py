"""Every headline verdict re-judged with fresh, larger simulation runs, at each mood setting, and with no correction. Writes verify/summary.csv"""
import os, json, math, glob
import numpy as np, pandas as pd
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); key = lambda g: g.replace(" ", "")
BI = {tuple(os.path.basename(f)[5:-4].rsplit("_", 1)): pd.read_csv(f) for f in glob.glob(f"{R}/verify/bias_*.csv")}
def est(g, k, c):
    b, s = json.load(open(f"{R}/results/real2_{key(g)}.json"))[k]
    if c is None: return b, s
    n = BI.get((key(g), c)); 
    if n is None: return None
    x = n[n.k == k].b; return b - x.mean(), math.hypot(s, x.std() / len(x)**.5)
def pool(v):
    if any(i is None for i in v): return None
    w = np.array([i[1]**-2 for i in v]); return float(w @ [i[0] for i in v] / w.sum()), float(w.sum()**-.5)
T = [("R1 new T20 wickets", ["T20 new"], "cw", 100), ("R2 new T20 runs", ["T20 new"], "runs", 100), ("R3 late one-day wickets", ["One-day new", "ODI women"], "late cw", 100), ("R4 first-class wickets", ["First-class new"], "cw", 100),
     ("R5a T20 boundaries", ["T20 r1", "T20 new"], "bd", 100), ("R6 T20 net runs to batters", ["T20 r1", "T20 new"], "value val", 1), ("Round 1 T20 wickets", ["T20 r1"], "cw", 100), ("All T20 wickets", ["T20 r1", "T20 new"], "cw", 100), ("All T20 runs", ["T20 r1", "T20 new"], "runs", 100),
     ("New one-day wickets", ["One-day new"], "cw", 100), ("All one-day wickets", ["ODI r1", "One-day new"], "cw", 100), ("All red-ball wickets", ["Test r1", "First-class new"], "cw", 100), ("One-day first innings net runs", ["ODI r1", "One-day new"], "value val", 1)]
rows = []
for t, gs, k, u in T:
    r = {"test": t}
    for nm, c in (("no correction", None), ("mood 0", "0.0"), ("mood 0.8 (planned)", "0.8"), ("mood 1.6", "1.6")):
        x = pool([est(g, k, c) for g in gs]); r[nm] = "" if x is None else f"{u*x[0]:+.2f} [{u*(x[0]-1.96*x[1]):+.2f}, {u*(x[0]+1.96*x[1]):+.2f}]"
        if nm.endswith("(planned)") and x: r["p"] = round(math.erfc(abs(x[0] / x[1]) / 2**.5), 4)
    rows.append(r)
D = pd.DataFrame(rows); D.to_csv(f"{R}/verify/summary.csv", index=False); print(D.to_string())
