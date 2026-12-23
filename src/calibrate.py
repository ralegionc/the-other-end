"""Tune fake cricket to each group of real matches using ONLY dot-ball patterns (never wickets after dots).
Pitch spread, pitch drift and batter mood are chosen so dot counts correlate across overs as they really do.
    python src/calibrate.py grid T20 | python src/calibrate.py fit"""
import os, sys, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from scipy.optimize import nnls
from simulate import sim, PAR
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAG = (1, 3, 5, 7, 9, 13, 17)
GROUPS = {"T20 r1": ("balls", "T20", "male"), "ODI r1": ("balls", "ODI", "male"), "Test r1": ("balls", "Test", "male"),
          "T20 new": ("balls2", "T20", "male"), "T20 women new": ("balls2", "T20", "female"), "One-day new": ("balls2", "ODI", "male"),
          "ODI women": ("balls", "ODI", "female"), "First-class new": ("balls2", "Test", "male")}


def acf(B):
    """Opposite-end correlation of dot counts, among overs with 6 legal balls and no wicket in either."""
    i = B.groupby(["match_id", "innings"], sort=False).ngroup()
    d = ((B.rt == 0) & (B.wd == 0) & (B.nb == 0)).astype(int); l = ((B.wd == 0) & (B.nb == 0)).astype(int)
    O = pd.DataFrame(dict(i=i, o=B.over, d=d, l=l, w=B.wk)).groupby(["i", "o"], as_index=False).sum()
    O = O[(O.l == 6) & (O.w == 0)]; g = O.groupby(O.o.clip(upper=120)).d; O["q"] = (O.d - g.transform("mean")) / g.transform("std")
    r = []
    for h in LAG:
        m = O.merge(O.assign(o=O.o + h), on=["i", "o"]); r.append(m.q_x.corr(m.q_y))
    return r


def one(a):
    f, pi, dr, mo, s = a; p = PAR[f]
    x = sim(p["n"], p["ov"], p["w"], p["d"], p["set"], p["new"], 0., pi, dr, s, mo)
    B = pd.DataFrame(x[:, :8], columns="match_id innings over bowler batter non_striker rt wk".split()); B["wd"] = B["nb"] = 0
    return (f, pi, dr, mo, *acf(B))


def real(k):
    s, f, g = GROUPS[k]; return [k] + acf(pd.read_parquet(os.path.join(R, "data", s + ".parquet"), filters=[("fmt", "==", f), ("gender", "==", g)],
                                          columns=["match_id", "innings", "over", "rt", "wd", "nb", "wk"]))


if __name__ == "__main__":
    cols = [f"l{h}" for h in LAG]
    if sys.argv[1] == "grid":
        f = sys.argv[2]; J = [(f, p, d, m, 7 + i) for i, (p, d, m) in enumerate(itertools.product((0., .2, .35), (0., .04, .08), (0., .2, .4)))]
        with ProcessPoolExecutor(4) as ex: G = pd.DataFrame(list(ex.map(one, J)), columns=["fmt", "pitch", "drift", "mood"] + cols)
        G.to_csv(os.path.join(R, "results", f"grid_{f}.csv"), index=False); print(f, len(G))
    elif sys.argv[1] == "real":
        with ProcessPoolExecutor(4) as ex: A = pd.DataFrame(list(ex.map(real, GROUPS)), columns=["group"] + cols)
        A.to_csv(os.path.join(R, "results", "acf_real.csv"), index=False); print(A.round(3).to_string())
    else:
        A = pd.read_csv(os.path.join(R, "results", "acf_real.csv")).set_index("group"); out = {}
        for k in A.index:
            G = pd.read_csv(os.path.join(R, "results", f"grid_{GROUPS[k][1]}.csv"))
            F = lambda p, d, m: np.column_stack([np.ones_like(p), p**2, d**2, m**2, p**4, m**4, p**2 * m**2, p**2 * d**2, d**2 * m**2])
            co = np.linalg.lstsq(F(G.pitch, G.drift, G.mood), G[cols], rcond=None)[0]
            pp, dd, mm = [v.ravel() for v in np.meshgrid(np.linspace(0, .42, 43), np.linspace(0, .1, 26), np.linspace(0, .5, 51), indexing="ij")]
            P = F(pp, dd, mm) @ co; e = ((P - A.loc[k].to_numpy())**2).sum(1); j = e.argmin()
            out[k] = dict(fmt=GROUPS[k][1], pitch=pp[j], drift=dd[j], mood=mm[j], rmse=(e[j] / len(LAG))**.5)
            print(f"{k:16s} pitch {pp[j]:.2f} drift {dd[j]:.3f} mood {mm[j]:.2f} rmse {out[k]['rmse']:.4f}")
        json.dump(out, open(os.path.join(R, "results", "calibration.json"), "w"), indent=1)
