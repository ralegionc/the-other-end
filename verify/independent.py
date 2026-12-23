"""Second implementation, sharing no code with src/: own parser, DuckDB SQL features, pyfixest regressions, boosted-tree win model.
Written from the plans, to catch bugs a rebuild would repeat. Raw estimates only (before the simulator's bias is removed).
    python verify/independent.py "T20 new" """
import sys, os, json, zipfile, glob
from concurrent.futures import ProcessPoolExecutor
import duckdb, numpy as np, pandas as pd, pyfixest as pf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = {"T20 r1": ("raw", "t20s ipl bbl cpl psl ntb", 20), "T20 new": ("raw2", "sma ssm sat ilt lpl bpl mlc npl msl", 20), "ODI r1": ("raw", "odis", 50),
     "One-day new": ("raw2", "rlc", 50), "Test r1": ("raw", "tests", 0), "First-class new": ("raw2", "cch ssh pks", 0)}
BOWLER = {"bowled", "caught", "lbw", "caught and bowled", "stumped", "hit wicket"}


def read(a):
    folder, comp = a; balls, games = [], []
    with zipfile.ZipFile(f"{R}/data/{folder}/{comp}_json.zip") as z:
        for name in (n for n in z.namelist() if n.endswith(".json")):
            g = json.loads(z.read(name)); info = g["info"]
            if info["gender"] != "male": continue
            ids = info.get("registry", {}).get("people", {}); pid = lambda x: ids.get(x, x); mid = name.removesuffix(".json"); real = [i for i in g["innings"] if "super_over" not in i or not i["super_over"]]
            for no, inn in enumerate(real, 1):
                seq = 0
                for ov in inn.get("overs", ()):
                    for d in ov["deliveries"]:
                        x = d.get("extras", {}); fell = [w["kind"] for w in d.get("wickets", ()) if not w["kind"].startswith("retired") or w["kind"] == "retired out"]; seq += 1
                        balls.append((mid, no, ov["over"], seq, pid(d["bowler"]), pid(d["batter"]), pid(d["non_striker"]), d["runs"]["total"], d["runs"]["batter"], "wides" in x, "noballs" in x, len(fell),
                                      sum(k in BOWLER for k in fell), sum(k.startswith("caught") for k in fell), sum(k in ("bowled", "lbw") for k in fell)))
            if len(real) > 1:
                o = info.get("outcome", {}); t = real[1].get("target", {})
                games.append((mid, .5 if o.get("result") == "tie" else None if "winner" not in o else float(o["winner"] == real[1]["team"]), o.get("method"), t.get("overs"), t.get("runs"), info.get("overs")))
    return balls, games


Q = """
create table b as select *, dense_rank() over (order by m, inn) i, least(ov, 120) o1, (not wide and not nob)::int legal, (not wide)::int faced, (tot = 0 and not wide and not nob)::int dot from raw;
create table e as select o1, avg(cw) ecw, avg(dot) edot from b group by o1;
create table x as select b.*, ecw, edot from b join e using (o1);
create macro lr(a, e, k) as ln((a + k) / (e + k));
create table rb as with t as (select bowler p, m, sum(cw) c, sum(ecw) ec, sum(dot) d, sum(edot) ed from x group by all)
  select p, m, lr(sum(c) over w - c, sum(ec) over w - ec, 8) rc, lr(sum(d) over w - d, sum(ed) over w - ed, 40) rd from t window w as (partition by p);
create table rs as with t as (select bat p, m, sum(cw) c, sum(ecw) ec, sum(dot) d, sum(edot) ed from x group by all)
  select p, m, lr(sum(c) over w - c, sum(ec) over w - ec, 8) rc, lr(sum(d) over w - d, sum(ed) over w - ed, 40) rd from t window w as (partition by p);
create table o as with t as (select i, m, inn, ov, arg_min(bowler, seq) bw, count(distinct bowler) nb, arg_min(bat, seq) s, arg_min(ns, seq) n, sum(legal) legal, sum(dot) dots, sum(tot) runs, sum(cw) cw, sum(wk) wk, sum((rb >= 4)::int) bd, sum(ct) ct, sum(bl) bl from x group by all)
  select *, least(ov, 120) o1, coalesce(sum(wk) over p, 0) wd, coalesce(sum(runs) over p, 0) score, (legal = 6 and nb = 1) ok, least(ov // 5, 24) blk from t window p as (partition by i order by ov rows between unbounded preceding and 1 preceding);
create table z as select blk, avg(dots) mu, stddev_samp(dots) sd from o where ok group by blk;
create table oq as select o.*, case when ok then (dots - mu) / sd end q from o left join z using (blk);
create table fo as select i, bat, ov, sum(faced) f from x group by all;
create table goal as select m, sum(tot) + 1 goal from b where inn = 1 group by m;
create table cu as select i, bat, ov, sum(f) over (partition by i, bat order by ov) c from fo;
create table bf as select a.i, a.ov, coalesce(x1.c, 0) bs, coalesce(x2.c, 0) bn from o a asof left join cu x1 on x1.i = a.i and x1.bat = a.s and x1.ov < a.ov asof left join cu x2 on x2.i = a.i and x2.bat = a.n and x2.ov < a.ov;
create table lg as select *, lag(ov) over w o_1, lag(ov, 2) over w o_2, lag(ov, 3) over w o_3, lag(ok) over w ok1, lag(ok, 3) over w ok3, lag(wk) over w + lag(wk, 2) over w + lag(wk, 3) over w w123, lag(q) over w q1, lag(q, 3) over w q3,
  lag(bw) over w bw1, lag(bw, 2) over w bw2, lag(s) over w s1, lag(n) over w n1, lag(wd) over w wd1, lag(score) over w score1 from oq window w as (partition by i order by ov);
create table kp as select * from lg where nb = 1 and ok1 and ok3 and w123 = 0 and o_1 = ov - 1 and o_2 = ov - 2 and o_3 = ov - 3;
create table k1 as select kp.*, bs, bn from kp join bf on bf.i = kp.i and bf.ov = kp.o_1;
create table k2 as select k1.*, r0.rc rc0, r0.rd rd0 from k1 join rb r0 on r0.p = k1.bw and r0.m = k1.m;
create table k3 as select k2.*, r1.rc rc1, r1.rd rd1 from k2 join rb r1 on r1.p = k2.bw1 and r1.m = k2.m;
create table k4 as select k3.*, a.rc ac, a.rd ad from k3 left join rs a on a.p = k3.s1 and a.m = k3.m;
create table k5 as select k4.*, c.rc cc, c.rd cd from k4 left join rs c on c.p = k4.n1 and c.m = k4.m;
create table d as select i, k5.m, inn, ov, o1, cw, runs, bd, ct, bl, bw, bw2, q1, q3, wd1 wd, ln(1 + least(bs, bn)) lo, ln(1 + greatest(bs, bn)) hi, (least(bs, bn) = 0)::int zero, rc0, rd0, rc1, rd1, ac + cc bc, ad + cd bd2, (inn = 2)::int chase,
  case when inn = 2 and $L > 0 then greatest(-5, least(25, (goal - score1) / greatest($L - (ov - 1), 1))) else 0 end rr from k5 left join goal on goal.m = k5.m;
"""


def fit(d, y, L, extra=""):
    """near minus far = coefficient on q1 when y ~ q1 + (q1 + q3): put q3 = s - q1."""
    d = d.assign(s=d.q1 + d.q3).fillna({"bc": 0, "bd2": 0}); d["lo2"], d["hi2"], d["rr2"] = d.lo**2, d.hi**2, d.rr**2
    f = f"{y} ~ q1 + s + lo + hi + lo2 + hi2 + zero + rc0 + rd0 + rc1 + rd1 + bc + bd2" + (" + rr + rr2" if L else "") + extra + " | i + o1 + wd"
    # y = a*q1 + b*q3 = (a - b)*q1 + b*s
    m = pf.feols(f, d, vcov={"CRV1": "m"}); return float(m.coef()["q1"]), float(m.se()["q1"])


if __name__ == "__main__":
    g = sys.argv[1]; folder, comps, L = G[g]
    with ProcessPoolExecutor(3) as ex: got = list(ex.map(read, [(folder, c) for c in comps.split()]))
    seen, raw, games = set(), [], []
    for b, h in got:
        ids = {r[0] for r in b} - seen; seen |= ids; raw += [r for r in b if r[0] in ids]; games += [r for r in h if r[0] in ids]
    raw = pd.DataFrame(raw, columns="m inn ov seq bowler bat ns tot rb wide nob wk cw ct bl".split()); con = duckdb.connect(); con.execute("set threads=4; set memory_limit='6GB'")
    for q in Q.replace("$L", str(L)).split(";\n"):
        if q.strip(): con.execute(q)
    d = con.sql("select * from d").df(); out = {"matches": len(seen), "n": len(d), "base cw": d.cw.mean(), "base runs": d.runs.mean()}
    for y in ("cw", "runs", "bd"): b, s = fit(d, y, L); out[y] = (b / d[y].mean(), s / d[y].mean())
    d["cb"] = d.ct / d.ct.mean() - d.bl / d.bl.mean(); out["caught-bowled"] = fit(d, "cb", L)
    if L == 50: l = d[d.ov >= 40]; b, s = fit(l, "cw", L); out["late cw"] = (b / l.cw.mean(), s / l.cw.mean())
    e = d[d.bw == d.bw2]; b, s = fit(e, "cw", L); out["same bowler cw"] = (b / e.cw.mean(), s / e.cw.mean()); out["n_same"] = len(e)
    if L:
        for nm, c in (("first cw", 0), ("chase cw", 1)): h = d[d.chase == c]; b, s = fit(h, "cw", L); out[nm] = (b / h.cw.mean(), s / h.cw.mean())
        # chases: gradient-boosted win model with monotone constraints, 5-fold by match
        from sklearn.ensemble import HistGradientBoostingClassifier as H
        t = pd.DataFrame(games, columns="m won method tov trun sched".split()); c = con.sql("select * from o join goal using (m) where inn = 2").df().merge(t, on="m"); all_ = c.m.nunique()
        c = c[c.method.isna() & c.won.notna() & (c.sched == L) & (c.tov.isna() | (c.tov.astype(float) == L)) & (c.trun.isna() | (c.trun.astype(float) == c.goal)) & (c.ov < L)].copy(); c["need"] = c.goal - c.score; c = c[c.need > 0]; c["need1"] = c.need - c.runs
        F = lambda left, need, wd: np.column_stack([left, need, wd, need / np.maximum(left, 1)]); left = (L - c.ov).to_numpy(float); w1 = np.minimum(c.wd + c.wk, 10).to_numpy(float)
        A, B = F(left, c.need.to_numpy(float), c.wd.to_numpy(float)), F(left - 1, c.need1.to_numpy(float), w1); fold = pd.factorize(c.m)[0] % 5; p0, p1 = np.zeros(len(c)), np.zeros(len(c))
        for k in range(5):
            j = (fold != k) & (c.won != .5).to_numpy(); h = H(max_iter=150, learning_rate=.06, max_leaf_nodes=15, min_samples_leaf=300, monotonic_cst=[0, -1, -1, -1], random_state=k).fit(A[j], c.won.to_numpy()[j]); p0[fold == k] = h.predict_proba(A[fold == k])[:, 1]; p1[fold == k] = h.predict_proba(B[fold == k])[:, 1]
        p1 = np.where(c.need1 <= 0, 1, np.where(w1 >= 10, 0, np.where(left == 1, np.where(c.need1 == 1, .5, 0), p1))); c["wp"], c["dwp"] = p0, 100 * (p1 - p0)
        v = d.merge(c[["i", "ov", "wp", "dwp"]], on=["i", "ov"]); v["w2"], v["w3"] = v.wp**2, v.wp**3; out["dwp"] = fit(v, "dwp", L, " + wp + w2 + w3"); out["n dwp"] = len(v); out["chases"] = int(c.m.nunique()); out["log loss"] = float(-np.mean(c.won * np.log(p0.clip(1e-4)) + (1 - c.won) * np.log((1 - p0).clip(1e-4))))
    json.dump(out, open(f"{R}/verify/{g.replace(' ', '')}.json", "w"), indent=1, default=float); print(g, "done", len(d))
