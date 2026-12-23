"""Unregistered: is the T20 effect really the captain's choice of next bowler?   python src/captain.py "T20 r1" """
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from calibrate import GROUPS, R
from features import build, near_far
from estimate import contrast, ols, design
g = sys.argv[1]; s, f, x = GROUPS[g]; L = {"T20": 20, "ODI": 50}.get(f, 0)
B = pd.read_parquet(os.path.join(R, "data", s + ".parquet"), filters=[("fmt", "==", f), ("gender", "==", x)]).drop(columns=["bowler_name", "out_id"])
O = build(B, 120); N = near_far(O); b2 = O[["iid", "over", "bowler"]].assign(over=O.over + 2).rename(columns={"bowler": "b2"}); N = N.merge(b2, on=["iid", "over"])
N["same"] = (N.bowler == N.b2).astype(float); N["n_b"] = N.groupby("bowler").over.transform("size"); out = {}
sh = lambda k, b, e: (out.__setitem__(k, (b, e)), print(f"  {k:52s} {100*b:+6.2f} [{100*(b-1.96*e):+.2f}, {100*(b+1.96*e):+.2f}]"))
print(g, len(N), "same bowler share", round(N.same.mean(), 3))


def X0(d): return np.column_stack([design(d, True, L)])
def two(d, y, extra=None):
    X = X0(d); X = X if extra is None else np.column_stack([X, extra]); Z = np.column_stack([d[y], d.q + d.q3, -d.q3, X]).astype(float); fs = [pd.factorize(d.iid)[0], pd.factorize(d.bowler)[0]]; n = [np.bincount(i) for i in fs]
    for _ in range(25):
        for i, c in zip(fs, n): 
            for j in range(Z.shape[1]): Z[:, j] -= (np.bincount(i, Z[:, j]) / c)[i]
    b, e = ols(Z[:, 0], Z[:, 1:3], Z[:, 3:], d.match_id); m = d[y].mean(); return b[1] / m, e[1] / m


D = N[N.n_b >= 20].reset_index(drop=True)
# 1. who does the captain bring on?
X = design(N.assign(bowler_cw=0, bowler_dot=0), True, L)
for y, t in (("same", "keeps same bowler (points)"), ("bowler_cw", "next bowler wicket rating (log pts)"), ("bowler_dot", "next bowler dot rating (log pts)")):
    b, e = ols(N[y], np.column_stack([N.q + N.q3, -N.q3]), X, N.match_id, N.iid); sh("captain: " + t, b[1], e[1])
# 2. does the effect survive comparing each bowler with himself?
for y in ("cw", "runs"): sh(y + ": every next bowler has own baseline", *two(D, y))
# 3. same vs changed, one regression with interaction
s_ = N.same.to_numpy(); q1, q3 = N.q.to_numpy(), N.q3.to_numpy(); X = np.column_stack([design(N, True, L), s_])
for y in ("cw", "runs"):
    xs = np.column_stack([(q1 + q3) * (1 - s_), -q3 * (1 - s_), q1 * s_ + q3 * s_, -q3 * s_])
    b, e = ols(N[y], xs, X, N.match_id, N.iid); m = N[y].mean(); sh(y + ": bowler changed", b[1] / m, e[1] / m); sh(y + ": bowler kept", b[3] / m, e[3] / m)
    # difference: reparametrise changed = kept + diff
    xs = np.column_stack([(q1 + q3) * (1 - s_), -q3, (q1 + q3) * s_, -q3 * (1 - s_)]); b, e = ols(N[y], xs, X, N.match_id, N.iid); sh(y + ": changed minus kept", b[3] / m, e[3] / m)
json.dump(out, open(os.path.join(R, "results", f"captain_{g.replace(' ', '')}.json"), "w"), indent=1, default=float)
