"""Round 2 checks on fake cricket: do wickets AND runs estimates stay honest when batters drift between moods?
    python src/simulate2.py T20"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from simulate import sim, PAR
from features import build, near_far, dot_acf
from estimate import contrast
SC = {"null, drifting pitch": (0., .35, .06, 0.), "null, moods": (0., .2, .03, .4), "null, both": (0., .35, .06, .4), "planted 5%, moods": (.05, .2, .03, .4)}


def one(a):
    f, k, s = a; p = PAR[f]; pr, pi, dr, mo = SC[k]
    x = sim(p["n"], p["ov"], p["w"], p["d"], p["set"], p["new"], pr, pi, dr, 900 + s, mo)
    B = pd.DataFrame(x[:, :9], columns="match_id innings over bowler batter non_striker rt cw out_id".split()); B["wk"] = B.cw; B["wd"] = B["nb"] = 0
    B["bd"] = (B.rt >= 4).astype(int)
    O = build(B, 120); N = near_far(O).merge(B.groupby(["match_id", "innings", "over"]).bd.sum().reset_index(), on=["match_id", "innings", "over"])
    L = {"T20": 20, "ODI": 50}.get(f, 0); r = []
    for y in ("cw", "runs", "bd"):
        c = contrast(N, L, y=y); r.append(dict(fmt=f, case=k, seed=s, y=y, b=100 * c[0], se=100 * c[1]))
    a = dot_acf(O, (1, 3)); r[0].update(acf1=a[1], acf3=a[3]); return r


if __name__ == "__main__":
    f = sys.argv[1]; n = 6 if f == "T20" else 3
    with ProcessPoolExecutor(6 if f == "T20" else 3) as ex: R = pd.DataFrame(itertools.chain.from_iterable(ex.map(one, [(f, k, s) for k in SC for s in range(n)])))
    R.to_csv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", f"simulation2_{f}.csv"), index=False)
    print(f); print(R.pivot_table(index="case", columns="y", values="b").round(2)); print(R.groupby("case")[["acf1", "acf3"]].mean().round(3)); print("se of mean", (R.groupby("y").se.mean() / n**.5).round(2).to_dict())
