import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd, numpy as np
from simulate import sim, PAR
from who import who
r = []
for s in range(4):
    p = PAR["T20"]; x = sim(p["n"], 20, p["w"], p["d"], p["set"], p["new"], .05 * (s % 2), .35, .06, 50 + s)
    B = pd.DataFrame(x[:, :9], columns="match_id innings over bowler batter non_striker rt cw out_id".split()); B["wk"] = B.cw; B["wd"] = B["nb"] = 0
    r.append(who(B)[:2]); print("K2 sim", s, np.round(r[-1], 4))
r = np.array(r); m = r[:, 0].mean(); se = np.sqrt((r[:, 1]**2).sum()) / 4
print(f"K2 mean {m:.4f} [{m-1.96*se:.4f}, {m+1.96*se:.4f}]")
