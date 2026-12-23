"""R6 (value in runs), the matched kept-bowler test and the captain checks, by other tools: remaining runs averaged directly instead of
backward induction, scikit-learn propensities, pyfixest regressions.   python verify/second_checks.py "T20 new" """
import os, sys, json, warnings; warnings.filterwarnings("ignore")
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, "src"))
import numpy as np, pandas as pd, pyfixest as pf
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from calibrate import GROUPS
from features import build, near_far
g = sys.argv[1]; s, f, x = GROUPS[g]; L = {"T20": 20, "ODI": 50}[f]
B = pd.read_parquet(f"{R}/data/{s}.parquet", filters=[("fmt", "==", f), ("gender", "==", x)]).drop(columns=["bowler_name", "out_id"]); O = build(B, 120); N = near_far(O)
O["bprev"] = O.bowler; N = N.merge(O[["iid", "over", "bprev"]].assign(over=O.over + 2), on=["iid", "over"]); N["kept"] = (N.bowler == N.bprev).astype(int); N["q2"] = N.q2.fillna(0)
bf = np.log1p(N[["s_bf", "ns_bf"]]); N["lo"], N["hi"] = bf.min(axis=1), bf.max(axis=1); N["lo2"], N["hi2"], N["zero"] = N.lo**2, N.hi**2, (N.lo == 0).astype(int); N["bc"], N["bd"] = N.s_cw + N.ns_cw, N.s_dot + N.ns_dot
N["rr"] = np.where(N.innings == 2, (N.target - N.score0) / np.maximum(L - N.over + 1, 1), 0).clip(-5, 25); N["rr2"] = N.rr**2; N["s13"] = N.q + N.q3
c = "lo + hi + lo2 + hi2 + zero + bowler_cw + bowler_dot + bowler_cw_x + bowler_dot_x + bc + bd + rr + rr2"; out = {}
def go(k, fml, d, term, m=1., w=None):
    a = pf.feols(fml, d, vcov={"CRV1": "match_id"}, weights=w); out[k] = (float(a.coef()[term]) / m, float(a.se()[term]) / m)
# R6: average runs actually scored from each (over, wickets) state on
F = O[(O.innings == 1) & (O.over < L)].copy(); F["rest"] = F.groupby("iid").runs.transform("sum") - F.score0; T = F.groupby(["over", "wd0"]).rest.agg(["mean", "size"])
fb = np.linalg.lstsq(np.column_stack([np.ones(len(F)), L - F.over, (L - F.over) * F.wd0, F.wd0]), F.rest, rcond=None)[0]
def V(o, w): p = fb @ [1, L - o, (L - o) * w, w]; a, n = T.loc[(o, w)] if (o, w) in T.index else (0, 0); return 0. if o >= L or w >= 10 else (a * n + 25 * max(p, 0)) / (n + 25)
tab = np.array([[V(o, w) for w in range(11)] for o in range(L + 1)]); I = N[(N.innings == 1) & (N.over < L)].merge(O[["iid", "over", "wd0", "wk"]].rename(columns={"wd0": "w0", "wk": "wkk"}), on=["iid", "over"])
I["val"] = I.runs + tab[I.over + 1, np.minimum(I.w0 + I.wkk, 10)] - tab[I.over, I.w0]; go("value raw runs", f"val ~ q + s13 + {c.replace(' + rr + rr2', '')} | iid + ob + wd0", I, "q")
# matched
D = pd.get_dummies(N[["over", "wd0"]].astype(str), dtype=float); C = [t for t in c.split(" + ")] + ["q", "q2", "q3", "innings"]; X = np.column_stack([D, N[C], N.q * N.bowler_cw, N.q2**2])
p = make_pipeline(StandardScaler(), LogisticRegression(C=1e3, max_iter=2000)).fit(X, N.kept).predict_proba(X)[:, 1]; N["w"] = np.where(N.kept == 1, 1., p / (1 - p)); M = N[(p > .05) & (p < .95)].copy()
for nm, d, w in (("matched", M, "w"), ("unmatched", M, None)):
    m = np.average(d.cw, weights=d.w if w else None); d["ch"] = 1 - d.kept; d["qc"], d["sc"] = d.q * d.ch, d.s13 * d.ch
    go(nm + " changed minus kept", f"cw ~ qc + sc + q + s13 + kept + q2 + {c} | iid + ob + wd0", d, "qc", m, w)
# captain
go("keeps same bowler", f"kept ~ q + s13 + {c} | iid + ob + wd0", N, "q"); K = N[N.groupby("bowler").over.transform("size") >= 20]; go("own bowler baseline", f"cw ~ q + s13 + {c} | iid + bowler + ob + wd0", K, "q", K.cw.mean())
e = json.load(open(f"{R}/results/real2_{g.replace(' ', '')}.json")); t = json.load(open(f"{R}/results/matched_{g.replace(' ', '')}.json")); h = json.load(open(f"{R}/results/captain_{g.replace(' ', '')}.json"))
ref = {"value raw runs": e["value val"], "matched changed minus kept": t["matched"][2], "unmatched changed minus kept": t["unmatched"][2], "keeps same bowler": h["captain: keeps same bowler (points)"], "own bowler baseline": h["cw: every next bowler has own baseline"]}
for k, v in out.items(): u = 1 if "value" in k else 100; print(f"{g:12s} {k:30s} second {u*v[0]:+.3f} se {u*v[1]:.3f} | project {u*ref[k][0]:+.3f} se {u*ref[k][1]:.3f}")
json.dump(out, open(f"{R}/verify/second_{g.replace(' ', '')}.json", "w"), indent=1)
