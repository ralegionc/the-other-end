"""Check K1: fake cricket with a known answer. Which estimator recovers it?
Pitch varies by innings and drifts, batters settle in, wickets bring in blockers, players differ in skill.
    python src/simulate.py
"""
import os, sys, json, itertools
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd, numba as nb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from features import build, lagged, near_far, dot_acf
from estimate import ols, design, contrast

PAR = {"T20": dict(ov=20, n=7000, w=.052, d=.36, set=.35, new=12), "ODI": dict(ov=50, n=2600, w=.026, d=.52, set=.5, new=20),
       "Test": dict(ov=110, n=1700, w=.0163, d=.73, set=.8, new=30)}


@nb.njit(cache=True)
def sim(n, ov, w, d, sett, new, press, pitch, drift, seed, mood=0., rho=.6, rebound=0., cpl=.8):
    np.random.seed(seed); npl = 600
    bw = np.exp(np.random.normal(0, .2, npl)); bd = np.random.normal(0, .2, npl)
    tw = np.exp(np.random.normal(0, .3, npl)); td = np.random.normal(0, .25, npl)
    out = np.empty((n * 2 * ov * 6, 10), np.int64); r = 0
    ld = np.log(d / (1 - d))
    for m in range(n):
        ground = np.random.normal(0, pitch * .7)
        for inn in range(2):
            z = ground + np.random.normal(0, pitch * .7)
            bat = np.random.choice(npl, 11, False); bow = np.random.choice(npl, 6, False)
            order = np.argsort(tw[bat] + np.random.normal(0, .15, 11)); bat = bat[order]
            faced = np.zeros(11); a, b, nxt = 0, 1, 2; q = 0.; tot = 0; pr = -1
            md = 0.
            for o in range(ov):
                md = rho * md + np.random.normal(0, mood * np.sqrt(1 - rho * rho))
                z = z + np.random.normal(0, drift)
                e1 = (o // 8) % 2 * 2 if o % 2 == 0 else (o // 8) % 2 * 2 + 1
                B = bow[e1]; dots = 0
                for k in range(6):
                    s = bat[a]; un = np.exp(-faced[a] / new)
                    tail = .12 * max(a, b)
                    pw = w * bw[B] * tw[s] * np.exp(z + sett * un + .5 * tail - .25 + cpl * md) * (1 + press * q)
                    lo = ld + bd[B] + td[s] + .7 * z + .9 * un - .1 - md - rebound * q
                    u = np.random.random(); run = 0; wk = 0
                    if u < pw: wk = 1
                    elif np.random.random() > 1 / (1 + np.exp(-lo)):
                        v = np.random.random(); run = 1 if v < .65 else 2 if v < .75 else 4 if v < .93 else 6
                    dots += run == 0
                    out[r] = (m, inn + 1, o, B, s, bat[b], run, wk, s if wk else -1, 0); r += 1
                    faced[a] += 1
                    if wk:
                        if nxt > 10: break
                        a = nxt; nxt += 1
                    elif run == 1: a, b = b, a
                if wk and nxt > 10 and a != nxt - 1: break
                if wk and nxt > 10: 
                    break
                q = (dots - 6 * d) / np.sqrt(6 * d * (1 - d)); a, b = b, a
    return out[:r]


def one(a):
    fmt, press, seed, pitch, drift = a; p = PAR[fmt]
    x = sim(p["n"], p["ov"], p["w"], p["d"], p["set"], p["new"], press, pitch, drift, seed)
    B = pd.DataFrame(x[:, :9], columns="match_id innings over bowler batter non_striker rt cw out_id".split())
    B["wk"] = B.cw; B["wd"] = 0; B["nb"] = 0; B["rb"] = B.rt
    O = build(B, 120); L = {"T20": 20, "ODI": 50}.get(fmt, 0); acf = dot_acf(O)
    D = lagged(O); m = D.cw.mean(); r = {}
    f = ols(D.cw, D.q, design(D, True, L), D.match_id, D.iid); r["inningsFE"] = (f[0][0] / m, f[1][0] / m)
    f = ols(D.cw, D.q, design(D, False), D.match_id); r["naive"] = (f[0][0] / m, f[1][0] / m)
    N = near_far(O); r["near-far"] = contrast(N, L)[:2]; r["near-far noFE"] = contrast(N, L, fe=False)[:2]
    return [dict(fmt=fmt, press=press, seed=seed, pitch=pitch, drift=drift, spec=k, b=v[0], se=v[1], n=len(N), **{f"acf{h}": c for h, c in acf.items()}) for k, v in r.items()]


if __name__ == "__main__":
    fmts = sys.argv[1:] or list(PAR)
    jobs = [(f, p, s, pi, dr) for f in fmts for p, pi, dr in ((0., .2, .03), (.05, .2, .03), (0., .35, .06)) for s in range(4)]
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    with ProcessPoolExecutor(4) as ex:
        R = pd.DataFrame(itertools.chain.from_iterable(ex.map(one, jobs)))
    R.to_csv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", f"simulation_{'_'.join(fmts)}.csv"), index=False)
    print(R.groupby("fmt")[["n"]].mean()); print(R.groupby(["fmt", "spec"]).se.mean().unstack().round(4))
    print(R.pivot_table(index=["fmt", "pitch", "press"], columns="spec", values="b").round(4))
    print(R.groupby(["fmt", "pitch"])[[c for c in R if c.startswith("acf")]].mean().round(3))
