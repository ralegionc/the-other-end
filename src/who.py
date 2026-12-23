"""H6 (Deviation 1): on the FIRST ball of the next over, does it matter which batter faced the dots?"""
import numpy as np, pandas as pd
from estimate import ols
from features import loo


def who(B):
    B = B.copy(); B["iid"] = B.groupby(["match_id", "innings"], sort=False).ngroup()
    B["faced"] = (B.wd == 0).astype(int); B["dot"] = ((B.rt == 0) & (B.wd == 0) & (B.nb == 0)).astype(int)
    B["e_cw"] = B.groupby("over").cw.transform("mean"); B["e_dot"] = B.groupby("over").dot.transform("mean")
    sk = {y: loo(B, "batter", y, "e_" + y, m) for y, m in (("cw", 8.), ("dot", 40.))}
    bw = loo(B, "bowler", "cw", "e_cw", 8.)
    B["bf"] = B.groupby(["iid", "batter"], sort=False).faced.cumsum() - B.faced
    B["wd0"] = B.groupby("iid", sort=False).wk.cumsum() - B.wk
    P = B.groupby(["iid", "over", "batter"]).agg(d=("dot", "sum"), n=("faced", "sum"), e=("e_dot", "sum")).reset_index()
    P["x"] = P.d - P.e; P["over"] += 1
    W = B.groupby(["iid", "over"]).wk.sum().rename("w").reset_index(); W["over"] += 1
    F = B.drop_duplicates(["iid", "over"]); F = F[F.faced == 1].merge(W[W.w == 0], on=["iid", "over"])
    for c, t in (("batter", "s"), ("non_striker", "n")):
        F = F.merge(P[["iid", "over", "batter", "x", "n"]].rename(columns={"batter": c, "x": "x" + t, "n": "n" + t}), on=["iid", "over", c], how="left")
    F = F.rename(columns={"ns": "n_s"}).fillna({"xs": 0, "xn": 0, "n_s": 0, "nn": 0})
    ix = pd.MultiIndex.from_arrays([F.batter, F.match_id]); bf = np.log1p(F.bf); bx = pd.MultiIndex.from_arrays([F.bowler, F.match_id])
    X = np.column_stack([F.n_s, bf, bf**2, F.bf == 0, sk["cw"].reindex(ix).fillna(0), sk["dot"].reindex(ix).fillna(0), bw.reindex(bx).fillna(0),
                         pd.get_dummies(F.over, drop_first=True, dtype=float), pd.get_dummies(F.wd0, drop_first=True, dtype=float)]).astype(float)
    # b_s*xs + b_n*xn = b_s*(xs+xn) - (b_s-b_n)*xn
    b, s = ols(F.cw, np.column_stack([F["xs"] + F["xn"], -F["xn"]]), X, F.match_id, F.iid); m = F.cw.mean()
    return b[1] / m, s[1] / m, len(F)
