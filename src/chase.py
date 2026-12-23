"""Round 3: is a quiet over worth more in a chase, where it also pushes up the required rate?
Win probability for the chasing side from (overs left, runs needed, wickets down), fitted without the match being scored.
    python src/chase.py check T20        fit and calibration of the win model on real chases (no hypothesis is touched)
    python src/chase.py null T20 <seeds> bias on fake chases with no pressure
    python src/chase.py real T20         the real estimates
    python src/chase.py verdict"""
import os, sys, json, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from features import build, near_far
from estimate import ols, design, pool
from calibrate import R
SETS = {"T20": ["T20 r1", "T20 new"], "ODI": ["ODI r1", "One-day new"]}; OV = {"T20": 20, "ODI": 50}; FOLDS = 5


def basis(n, w): n = n / 10; return np.column_stack([np.ones_like(n), n, n**2, n**3 / 10, w, w**2, n * w, n**2 * w / 10])


def logit_fit(X, y, ridge=1e-2):
    m, s = X.mean(0), X.std(0); m[0], s[0] = 0, 1; s[s == 0] = 1; Z = (X - m) / s; b = np.zeros(Z.shape[1]); P = ridge * np.eye(len(b)); P[0, 0] = 1e-6
    obj = lambda b: np.logaddexp(0, Z @ b).sum() - y @ (Z @ b) + .5 * b @ P @ b; cur = obj(b)
    for _ in range(60):   # Newton with step halving, so it cannot overshoot
        p = 1 / (1 + np.exp(-np.clip(Z @ b, -30, 30))); d = np.linalg.solve((Z * (p * (1 - p))[:, None]).T @ Z + P, Z.T @ (y - p) - P @ b); t = 1.
        while obj(b + t * d) > cur and t > 1e-6: t /= 2
        new = obj(b + t * d); b = b + t * d if new <= cur else b
        if cur - new < 1e-7: break
        cur = new
    return m, s, b


def logit_pred(f, X): return 1 / (1 + np.exp(-np.clip(((X - f[0]) / f[1]) @ f[2], -30, 30)))


def win_model(S, L):
    """S: one row per over start (match_id, over, need, wd0, won). Adds wp0 (start of over) and wp1 (end), cross-fitted by match."""
    S = S.copy(); fold = pd.factorize(S.match_id)[0] % FOLDS; o = S.over.to_numpy(); w0, w1 = S.wd0.to_numpy(float), S.wd1.to_numpy(float); n0, n1 = S.need.to_numpy(float), S.need1.to_numpy(float)
    y = S.won.to_numpy(float); p0, p1 = np.full(len(S), np.nan), np.full(len(S), np.nan); h = 0 if L == 20 else 1; B0, B1 = basis(n0, w0), basis(n1, w1)
    for k in range(FOLDS):
        for t in range(L):
            tr = (fold != k) & (abs(o - t) <= h); f = logit_fit(B0[tr], y[tr]); a = (fold == k) & (o == t); p0[a] = logit_pred(f, B0[a]); a = (fold == k) & (o == t - 1); p1[a] = logit_pred(f, B1[a])
    p1 = np.where(n1 <= 0, 1., np.where(w1 >= 10, 0., np.where(o == L - 1, np.where(n1 == 1, .5, 0.), p1)))   # finished matches need no model
    S["wp0"], S["wp1"] = p0, p1; return S


def table(B, M, L):
    """Chase overs with win probability before and after. M: match_id, won, target."""
    O = build(B, 120); C = O[(O.innings == 2) & (O.over < L)].merge(M, on="match_id"); C["need"] = C.goal - C.score0; C["need1"] = C.need - C.runs; C["wd1"] = np.minimum(C.wd0 + C.wk, 10)
    C = win_model(C[C.need > 0], L); C["dwp"] = C.wp1 - C.wp0
    N = near_far(O).merge(C[["iid", "over", "wp0", "dwp", "need"]], on=["iid", "over"]).dropna(subset=["dwp"]).reset_index(drop=True)
    return O, C, N


def nf(N, y, L, extra=None, unit=1.):
    X = design(N, True, L); X = X if extra is None else np.column_stack([X, extra]); b, s = ols(N[y], np.column_stack([N.q + N.q3, -N.q3]), X, N.match_id, N.iid); return b[1] * unit, s[1] * unit


def estimates(B, M, L):
    O, C, N = table(B, M, L); F = near_far(O); F = F[(F.innings == 1) & (F.over < L)].reset_index(drop=True); p = N.wp0.to_numpy(); ex = np.column_stack([p, p**2, p**3]); live = ((p > .1) & (p < .9))
    out = {"dwp": nf(N, "dwp", L, ex, 100), "dwp no wp control": nf(N, "dwp", L, None, 100)}
    D = N[live].reset_index(drop=True); q = D.wp0.to_numpy(); out["dwp live"] = nf(D, "dwp", L, np.column_stack([q, q**2, q**3]), 100)
    for y in ("cw", "runs"): out["chase " + y] = nf(N, y, L, None, 1 / N[y].mean()); out["first " + y] = nf(F, y, L, None, 1 / F[y].mean())
    J = C[C.ok & (C.wk == 0)]; X = np.column_stack([pd.get_dummies(J.over, drop_first=True, dtype=float), J.wp0, J.wp0**2, J.wp0**3]); b, s = ols(J.dwp, J.q, X, J.match_id); own = (100 * b[0], 100 * s[0])
    j = J[(J.wp0 > .1) & (J.wp0 < .9)]; X = np.column_stack([pd.get_dummies(j.over, drop_first=True, dtype=float), j.wp0, j.wp0**2, j.wp0**3]); b, s = ols(j.dwp, j.q, X, j.match_id)
    out["own over"] = own; out["own over live"] = (100 * b[0], 100 * s[0]); out["n"] = len(N); out["n live"] = int(live.sum()); out["n first"] = len(F); out["matches"] = int(C.match_id.nunique()); return out


def load(g):
    from calibrate import GROUPS
    s, f, x = GROUPS[g]; L = OV[f]; B = pd.read_parquet(os.path.join(R, "data", s + ".parquet"), filters=[("fmt", "==", f), ("gender", "==", x)]).drop(columns=["bowler_name", "out_id"])
    Z = pd.read_parquet(os.path.join(R, "data", "outcomes.parquet")); t1 = B[B.innings == 1].groupby("match_id").rt.sum(); Z = Z[Z.match_id.isin(t1.index)]; Z["goal"] = Z.match_id.map(t1) + 1; a = len(Z)
    Z = Z[Z.method.isna() & Z.chase_won.notna() & (Z.overs == L) & (Z.t_overs.isna() | (Z.t_overs == L)) & (Z.t_runs.isna() | (Z.t_runs == Z.goal))]
    return B[B.match_id.isin(Z.match_id)], Z[["match_id", "goal"]].assign(won=Z.chase_won), a


def both(f):
    x = [load(g) for g in SETS[f]]; return pd.concat([i[0] for i in x], ignore_index=True), pd.concat([i[1] for i in x], ignore_index=True), sum(i[2] for i in x)


def fake(g, s, press=0., cpl=.8):
    from simulate import sim, PAR
    c = json.load(open(os.path.join(R, "results", "calibration.json")))[g]; f = c["fmt"]; p = PAR[f]
    x = sim(p["n"], p["ov"], p["w"], p["d"], p["set"], p["new"], press, c["pitch"], c["drift"], 9000 + s, c["mood"], .6, 0., cpl)
    B = pd.DataFrame(x[:, :8], columns="match_id innings over bowler batter non_striker rt cw".split()); B["wk"] = B.cw; B["wd"] = B["nb"] = 0; B["rb"] = B.rt
    g1 = B[B.innings == 1].groupby("match_id").rt.sum() + 1; cum = B.groupby(["match_id", "innings"]).rt.cumsum(); goal = B.match_id.map(g1)
    B = B[(B.innings == 1) | (cum - B.rt < goal)].reset_index(drop=True); t2 = B[B.innings == 2].groupby("match_id").rt.sum().reindex(g1.index).fillna(0)   # stop once the target is reached
    return B, pd.DataFrame(dict(match_id=g1.index, goal=g1.values, won=np.where(t2 >= g1, 1., np.where(t2 == g1 - 1, .5, 0.)))), f


def one(a):
    g, s, pr, cpl = a; B, M, f = fake(g, s, pr, cpl); return [dict(group=g, seed=s, press=pr, cpl=cpl, k=k, b=v[0], se=v[1]) for k, v in estimates(B, M, OV[f]).items() if isinstance(v, tuple)]


if __name__ == "__main__":
    c = sys.argv[1]; f = sys.argv[2] if len(sys.argv) > 2 else "T20"
    if c == "check":
        B, M, a = both(f); O, C, N = table(B, M, OV[f]); print(f, "chases", len(M), "of", a, "chasing side won", round(M.won.mean(), 3)); y = C.won; p = C.wp0.clip(1e-4, 1 - 1e-4)
        print("log loss", round(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean(), 4), "Brier", round(((y - p)**2).mean(), 4), "missing", C.dwp.isna().sum(), "sd of change per over", round(C.dwp.std(), 4))
        T = C.groupby(pd.cut(C.wp0, np.linspace(0, 1, 11))).agg(pred=("wp0", "mean"), won=("won", "mean"), drift=("dwp", "mean"), n=("won", "size")); print(T.round(4)); T.to_csv(os.path.join(R, "results", f"win_model_{f}.csv"))
        print((100 * C.groupby(C.over // (OV[f] // 10)).dwp.mean()).round(2).to_dict())
    elif c == "null":
        n = int(sys.argv[3]); pr = float(sys.argv[4]) if len(sys.argv) > 4 else 0.; cpl = float(sys.argv[5]) if len(sys.argv) > 5 else .8
        with ProcessPoolExecutor(int(os.environ.get("WORKERS", 5))) as ex: r = pd.DataFrame([d for l in ex.map(one, [(g, s, pr, cpl) for g in SETS[f] for s in range(n)]) for d in l])
        r.to_csv(os.path.join(R, "results", f"chasenull_{f}_{pr}_{cpl}.csv"), index=False); q = r.groupby(["group", "k"]).b.agg(["mean", lambda v: v.std() / len(v)**.5]); q.columns = ["bias", "se"]; print(f, pr, cpl); print(q.unstack(0).round(4).to_string())
    elif c == "real":
        B, M, a = both(f); e = estimates(B, M, OV[f]); e["group matches"] = [len(load(g)[1]) for g in SETS[f]]; json.dump(e, open(os.path.join(R, "results", f"chase_{f}.json"), "w"), indent=1, default=float); print(f, "done")
    elif c == "verdict":
        Z = {}; show = lambda t, x, u: print(f"  {t:58s} {x[0]:+7.3f} [{x[0]-1.96*x[1]:+.3f}, {x[0]+1.96*x[1]:+.3f}] {u}")
        for f in SETS:
            e = json.load(open(os.path.join(R, "results", f"chase_{f}.json"))); n = pd.read_csv(os.path.join(R, "results", f"chasenull_{f}_0.0_0.8.csv")); w = {g: i for g, i in zip(SETS[f], e["group matches"])}; W = sum(w.values()); a = {}
            for k in [k for k in e if isinstance(e[k], list) and k != "group matches"]:
                d = n[n.k == k].groupby("group").b; bias = sum(w[g] * d.mean()[g] for g in w) / W; sb = sum((w[g] / W)**2 * d.var()[g] / d.size()[g] for g in w)**.5
                a[k] = tuple(e[k]) + (0.,) if k.startswith("own") else (e[k][0] - bias, float(np.hypot(e[k][1], sb)), bias)
            a["chase minus first cw"] = (a["chase cw"][0] - a["first cw"][0], float(np.hypot(a["chase cw"][1], a["first cw"][1]))); Z[f] = a; print(f, "chases", e["matches"], "overs", e["n"], "live", e["n live"])
            for k, x in a.items(): p = "dwp" in k or "own" in k; show(k + (f"  (bias removed {x[2] * (1 if p else 100):+.3f})" if len(x) > 2 else ""), x if p else (100 * x[0], 100 * x[1]), "win points" if p else "%")
            o = abs(a["own over"][0]); lo, hi = a["dwp"][0] - 1.96 * a["dwp"][1], a["dwp"][0] + 1.96 * a["dwp"][1]; print(f"  as share of the quiet over's own worth: {-a['dwp'][0]/o:+.1%} to bowlers [{-hi/o:+.1%}, {-lo/o:+.1%}]")
        m = {g: json.load(open(os.path.join(R, "results", f"matched_{g.replace(' ', '')}.json"))) for v in SETS.values() for g in v}
        for t in ("unmatched", "matched"):
            for nm, gs in (("T20", SETS["T20"]), ("one-day", SETS["ODI"]), ("both", SETS["T20"] + SETS["ODI"])):
                for i, k in enumerate(("changed", "kept", "changed minus kept")): x = pool(*[m[g][t][i] for g in gs]); Z[f"{t} {nm} {k}"] = tuple(map(float, x)); show(f"{t} {nm}: {k}", (100 * x[0], 100 * x[1]), "%")
        json.dump(Z, open(os.path.join(R, "results", "round3.json"), "w"), indent=1)
