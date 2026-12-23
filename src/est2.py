"""All round 2 estimates from one table of overs. The same function runs on real and on calibrated fake cricket."""
import numpy as np, pandas as pd
from features import build, near_far
from estimate import contrast, ols, design

KEY = ["match_id", "innings", "over"]


def remaining(O, ov):
    """Expected runs still to come at (over, wickets), first innings, by backward induction with light shrinkage."""
    F = O[(O.innings == 1) & (O.over < ov)]; V = np.zeros((ov + 1, 11))
    base = F.groupby("over").runs.mean().reindex(range(ov)).to_numpy()
    for o in range(ov - 1, -1, -1):
        d = F[F.over == o]; nx = d.runs + V[o + 1][np.minimum(d.wd0 + d.wk, 10)]
        s = nx.groupby(d.wd0).agg(["sum", "size"])
        for w in range(10):
            prior = base[o] * (1 - w / 14) + V[o + 1][w]; a, n = s.loc[w] if w in s.index else (0, 0)
            V[o, w] = (a + 25 * prior) / (n + 25)
    return V


def estimates(B, fmt, K=None):
    O = build(B, 120); L = {"T20": 20, "ODI": 50}.get(fmt, 0)
    e = B.assign(bd=(B.rb >= 4).astype(int)).groupby(KEY).bd.sum().reset_index()
    if K is not None: e = e.merge(K, on=KEY, how="left").fillna(0)
    N = near_far(O).merge(e, on=KEY); out = {"n": len(N), "base_cw": N.cw.mean(), "base_runs": N.runs.mean()}
    for y in ("cw", "runs", "bd") + (("caught", "bowledlbw") if K is not None else ()): out[y] = contrast(N, L, y=y)[:2]
    if K is not None:
        N["cdiff"] = N.caught / N.caught.mean() - N.bowledlbw / N.bowledlbw.mean() + 1; out["caught-bowled"] = contrast(N, L, y="cdiff")[:2]
    b2 = O[["iid", "over", "bowler"]].assign(over=O.over + 2).rename(columns={"bowler": "b2"}); S = N.merge(b2, on=["iid", "over"])
    S = S[S.bowler == S.b2].reset_index(drop=True); out["n_same"] = len(S)
    for y in ("cw", "runs"): out["same bowler " + y] = contrast(S, L, y=y)[:2]
    if fmt == "ODI": out["late cw"] = contrast(N[N.over >= 40].reset_index(drop=True), L)[:2]
    if L:
        V = remaining(O, L); I = N[(N.innings == 1) & (N.over < L)].merge(O[["iid", "over", "wd0", "wk"]].rename(columns={"wd0": "w0", "wk": "wk_k"}), on=["iid", "over"])
        w0, o = I.w0.to_numpy(), I.over.to_numpy(); w1 = np.minimum(w0 + I.wk_k.to_numpy(), 10)
        I["val"] = I.runs + V[o + 1, w1] - V[o, w0]; I["wcost"] = V[o + 1, w1] - V[o + 1, w0]
        X = design(I, True, L)
        for y in ("val", "runs", "wcost"):
            b, s = ols(I[y], np.column_stack([I.q + I.q3, -I.q3]), X, I.match_id, I.iid); out[("value " + y)] = (b[1], s[1])   # in runs
        J = O[(O.innings == 1) & O.ok & (O.wk == 0)]; out["runs saved per SD"] = -np.polyfit(J.q, J.runs - J.groupby("over").runs.transform("mean"), 1)[0]
        out["wicket cost"] = float((V[1:L, 0:8] - V[1:L, 1:9]).mean())
    return out
