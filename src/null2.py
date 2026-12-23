"""Bias of every estimate on calibrated cricket with no pressure.   python src/null2.py <workers> <seeds> <cpl> <press> "group" ..."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from simulate import sim, PAR
from est2 import estimates
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = json.load(open(os.path.join(R, "results", "calibration.json")))


def one(a):
    g, s, cpl, pr = a; c = C[g]; f = c["fmt"]; p = PAR[f]
    x = sim(p["n"], p["ov"], p["w"], p["d"], p["set"], p["new"], pr, c["pitch"], c["drift"], 5000 + s, c["mood"], .6, 0., cpl)
    B = pd.DataFrame(x[:, :8], columns="match_id innings over bowler batter non_striker rt cw".split()); B["wk"] = B.cw; B["wd"] = B["nb"] = 0; B["rb"] = B.rt
    e = estimates(B, f); return [dict(group=g, seed=s, cpl=cpl, press=pr, k=k, b=v[0], se=v[1]) for k, v in e.items() if isinstance(v, tuple)]


if __name__ == "__main__":
    w, n, cpl, pr = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); gs = sys.argv[5:]
    with ProcessPoolExecutor(w) as ex: r = pd.DataFrame([d for l in ex.map(one, [(g, s, cpl, pr) for g in gs for s in range(n)]) for d in l])
    r.to_csv(os.path.join(R, "results", f"null_{gs[0].replace(' ', '')}_{cpl}_{pr}.csv"), index=False)
    print(gs, cpl, pr); print((100 * r.pivot_table(index="group", columns="k", values="b")).round(2).to_string())
