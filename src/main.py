"""Registered tests on real matches for one format.   python src/main.py T20 male"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from features import lagged, near_far
from estimate import specs, contrast, ols, design
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f, g = sys.argv[1:3]; L = {"T20": 20, "ODI": 50}.get(f, 0)
O = pd.read_parquet(os.path.join(R, "data", f"overs_{f}_{g}.parquet"))
out = {"fmt": f, "gender": g}
D = lagged(O); out["n_lag"] = len(D); out["base"] = D.cw.mean(); out["specs"] = specs(D, L)
N = near_far(O); out["n_nf"] = len(N); out["nf"] = contrast(N, L); out["nf_noFE"] = contrast(N, L, fe=False)
out["runs_nf"] = contrast(N, L, y="runs")
# K3: known truths, innings FE
m = D.cw.mean(); new = (np.minimum(D.s_bf, D.ns_bf) < 6).astype(float)
b, s = ols(D.cw, np.column_stack([new, D.bowler_cw]), design(D, False), D.match_id, D.iid)
out["K3"] = {"new_batter": (b[0] / m, s[0] / m), "bowler_rating": (b[1] / m, s[1] / m)}
# dose: by dot count, innings FE, reference = modal count
ref = int(D.dots.mode()[0]); lv = [d for d in range(7) if d != ref]
b, s = ols(D.cw, np.column_stack([D.dots == d for d in lv]), design(D, True, L), D.match_id, D.iid)
out["dose"] = {"ref": ref, "n": D.dots.value_counts().sort_index().to_dict(), "b": {d: (b[i] / m, s[i] / m) for i, d in enumerate(lv)}}
# ripple: quiet over k-h, state before it, no wicket in it
rip = {}
for h in range(1, 7):
    H = D if h == 1 else lagged(O, h); b, s = ols(H.cw, H.q, design(H, True, L), H.match_id, H.iid); rip[h] = (b[0] / H.cw.mean(), s[0] / H.cw.mean())
out["ripple"] = rip
# H7: partner lift
X = design(D.assign(bowler_cw_x=0, bowler_dot_x=0), True, L)
iid = pd.factorize(D.iid)[0]; n = np.bincount(iid); dm = lambda v: v - (np.bincount(iid, v) / n)[iid]
Xd = np.column_stack([dm(X[:, j]) for j in range(X.shape[1])]); y = dm(D.cw.to_numpy(float))
D["res"] = y - Xd @ np.linalg.lstsq(Xd.T @ Xd, Xd.T @ y, rcond=None)[0]
half = pd.factorize(D.match_id.sort_values())[0]; D["half"] = pd.Series(half, index=D.match_id.sort_values().index) % 2
T = D.pivot_table(index="bowler_x", columns="half", values="res", aggfunc=["mean", "size"]).fillna(0)
A = pd.DataFrame({"h0": T["mean"][0], "h1": T["mean"][1], "n0": T["size"][0], "n1": T["size"][1]}); A["n"] = A.n0 + A.n1
A["lift"] = (A.h0 * A.n0 + A.h1 * A.n1) / A.n / m
S = A[(A.n >= 300) & (A.n0 > 50) & (A.n1 > 50)]; rng = np.random.default_rng(1)
r = S.h0.corr(S.h1); bs = [(lambda q: q.h0.corr(q.h1))(S.iloc[rng.integers(0, len(S), len(S))]) for _ in range(2000)]
out["H7"] = {"bowlers": len(S), "r": r, "ci": list(np.percentile(bs, [2.5, 97.5]))}
A.to_csv(os.path.join(R, "results", f"partners_{f}_{g}.csv"))
json.dump(out, open(os.path.join(R, "results", f"main_{f}_{g}.json"), "w"), indent=1, default=float)
pc = lambda t: f"{100*t[0]:+.2f}% [{100*(t[0]-1.96*t[1]):+.2f}, {100*(t[0]+1.96*t[1]):+.2f}]"
print(f"== {f} {g}  n={len(D)}/{len(N)} base={m:.4f}"); print(" NEAR-FAR", pc(out["nf"]), " near %.4f far %.4f" % out["nf"][2:], " noFE", pc(out["nf_noFE"]))
print(" RUNS", pc(out["runs_nf"])); print(" specs", {k: pc(v) for k, v in out["specs"].items()}); print(" K3", {k: pc(v) for k, v in out["K3"].items()})
print(" dose ref", ref, {k: pc(v) for k, v in out["dose"]["b"].items()}); print(" ripple", {k: pc(v) for k, v in rip.items()}); print(" H7", out["H7"])
