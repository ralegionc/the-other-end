"""Step 2: balls -> one row per over k, describing over k-1 (the exposure), over k (the outcome)
and the state of the innings BEFORE over k-1 began. Same code runs on real and simulated balls."""
import numpy as np, pandas as pd

INN = ["match_id", "innings"]


def loo(df, who, y, e, m):
    """Leave-this-match-out shrunken ratio of actual to expected for each player."""
    g = df.groupby([who, "match_id"], sort=False)[[y, e]].sum()
    tot = g.groupby(level=0, sort=False).transform("sum") - g
    r = (tot[y] + m) / (tot[e] + m)
    return np.log(r)


def build(B, maxover):
    B = B.copy()
    B["iid"] = B.groupby(INN, sort=False).ngroup()
    B["legal"] = ((B.wd == 0) & (B.nb == 0)).astype(np.int8)
    B["faced"] = (B.wd == 0).astype(np.int8)
    B["dot"] = ((B.rt == 0) & (B.legal == 1)).astype(np.int8)
    B["ob"] = B.over.clip(upper=maxover)
    for y in ("cw", "dot", "rt"):
        B["e_" + y] = B.groupby("ob")[y].transform("mean")
    # player ratings, leave-one-match-out
    keys = {}
    for who, tag in (("bowler", "bo"), ("batter", "ba")):
        for y, m in (("cw", 8.0), ("dot", 40.0)):
            keys[f"{tag}_{y}"] = loo(B, who, y, "e_" + y, m)
    # balls faced so far by striker, before this ball
    B["bf"] = B.groupby(["iid", "batter"], sort=False).faced.cumsum() - B.faced
    gb = B.groupby(["iid", "over"], sort=True)
    O = gb.agg(match_id=("match_id", "first"), bowler=("bowler", "first"), nb_=("bowler", "nunique"),
               s=("batter", "first"), ns=("non_striker", "first"), legal=("legal", "sum"), dots=("dot", "sum"),
               runs=("rt", "sum"), cw=("cw", "sum"), wk=("wk", "sum"), e_cw=("e_cw", "sum"), e_dot=("e_dot", "sum"),
               innings=("innings", "first")).reset_index()
    # balls faced at over start for both batters: balls faced through earlier overs
    f = B.groupby(["iid", "batter", "over"], sort=True).faced.sum().rename("f").reset_index()
    f["cum"] = f.groupby(["iid", "batter"]).f.cumsum()
    f = f.sort_values("over")
    for c in ("s", "ns"):
        q = O[["iid", "over", c]].rename(columns={c: "batter"}).sort_values("over")
        q["i"] = q.index
        r = pd.merge_asof(q, f[["iid", "batter", "over", "cum"]], on="over", by=["iid", "batter"], allow_exact_matches=False)
        O[c + "_bf"] = r.set_index("i").cum.reindex(O.index).fillna(0)
    for c, tag in (("bowler", "bo"), ("s", "ba"), ("ns", "ba")):
        ix = pd.MultiIndex.from_arrays([O[c], O.match_id])
        for y in ("cw", "dot"):
            O[f"{c}_{y}"] = keys[f"{tag}_{y}"].reindex(ix).fillna(0).to_numpy()
    g = O.groupby("iid", sort=False)
    O["wd0"] = g.wk.cumsum() - O.wk
    O["score0"] = g.runs.cumsum() - O.runs
    for y, m in (("cw", 1.5), ("dots", 20.)):  # innings so far, before this over
        e = "e_cw" if y == "cw" else "e_dot"
        O["past_" + y] = np.log((g[y].cumsum() - O[y] + m) / (g[e].cumsum() - O[e] + m))
    first = O[O.innings == 1].groupby("match_id").runs.sum()
    O["target"] = np.where(O.innings == 2, O.match_id.map(first) + 1, np.nan)
    O["ob"] = O.over.clip(upper=maxover)
    # standardise quietness within blocks of over number
    blk = np.minimum(O.over // 5, maxover // 5)
    ok = (O.legal == 6) & (O.nb_ == 1)
    mu = O[ok].groupby(blk[ok]).dots.mean(); sd = O[ok].groupby(blk[ok]).dots.std()
    O["q"] = np.where(ok, (O.dots - blk.map(mu)) / blk.map(sd), np.nan)
    O["ok"] = ok
    return O


def lagged(O, h=1):
    """Pair over k-h (exposure and pre-state) with over k (outcome)."""
    P = O[["iid", "over", "q", "dots", "ok", "wk", "bowler", "bowler_cw", "bowler_dot", "s", "ns", "s_bf", "ns_bf", "s_cw", "ns_cw",
           "s_dot", "ns_dot", "wd0", "score0", "past_cw", "past_dots", "target"]].copy()
    P["over"] += h
    K = O[["iid", "over", "match_id", "innings", "bowler", "bowler_cw", "bowler_dot", "cw", "runs", "legal", "nb_", "ob", "s"]]
    D = K.merge(P, on=["iid", "over"], suffixes=("", "_x"))
    D = D[D.ok & (D.wk == 0) & (D.nb_ == 1)]   # exposed over: 6 legal balls, one bowler, no wicket
    return D.reset_index(drop=True)


def near_far(O):
    """Over k, with quietness of over k-1 (near) and k-3 (far, same end), same two batters together throughout."""
    D = lagged(O, 1)
    for h in (2, 3):
        P = O[["iid", "over", "q", "wk", "ok"]].copy(); P["over"] += h
        D = D.merge(P.rename(columns={"q": f"q{h}", "wk": f"wk{h}", "ok": f"ok{h}"}), on=["iid", "over"])
    D = D[(D.wk2 == 0) & (D.wk3 == 0) & D.ok3]
    return D.reset_index(drop=True)


def dot_acf(O, lags=(1, 3, 5, 7, 9, 13, 19)):
    """Correlation of quietness between overs h apart from opposite ends. Uses no wicket outcome."""
    r = {}
    for h in lags:
        P = O[["iid", "over", "q"]].copy(); P["over"] += h
        d = O[["iid", "over", "q"]].merge(P, on=["iid", "over"]).dropna(); r[h] = d.q_x.corr(d.q_y)
    return r
