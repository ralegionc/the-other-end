"""Which verdicts rest on the bias correction? And are the quoted standard errors honest?"""
import os, json, glob
import numpy as np, pandas as pd
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); r = lambda f: json.load(open(f"{R}/results/{f}.json"))
N = pd.concat([pd.read_csv(f) for f in glob.glob(f"{R}/results/null_*.csv")]); E = {g: r("real2_" + g.replace(" ", "")) for g in N.group.unique()}
show = lambda t, b, s: print(f"  {t:40s} {b:+6.2f} [{b-1.96*s:+.2f}, {b+1.96*s:+.2f}]  p {__import__('math').erfc(abs(b/s)/2**.5):.4f}")
for g, k in (("T20 new", "cw"), ("T20 new", "runs"), ("T20 r1", "cw"), ("ODI r1", "cw"), ("One-day new", "cw"), ("One-day new", "late cw"), ("ODI women", "late cw"), ("First-class new", "cw"), ("Test r1", "cw")):
    b, s = E[g][k]; print(g, k); show("raw, no correction", 100 * b, 100 * s)
    for c in (0, .8, 1.6):
        n = N[(N.group == g) & (N.k == k) & (N.cpl == c) & (N.press == 0)].b
        if len(n): show(f"corrected, coupling {c}", 100 * (b - n.mean()), 100 * np.hypot(s, n.std(ddof=1) / len(n)**.5))
print("standard errors: spread of estimates across fake seasons / quoted standard error (should be near 1)")
Z = N[(N.press == 0)]; q = Z.groupby(["group", "cpl", "k"]).agg(sd=("b", "std"), se=("se", "mean"), n=("b", "size")); q["r2"] = (q.sd / q.se)**2
for k in ("cw", "runs", "bd", "value val", "late cw"):
    x = q.xs(k, level="k"); d = (x.n - 1).sum(); print(f"  {k:10s} {(np.sum(x.r2 * (x.n - 1)) / d)**.5:.2f}  (+-{(1 / (2 * d))**.5:.2f})")
C = pd.concat([pd.read_csv(f).assign(f=f) for f in glob.glob(f"{R}/results/chasenull_*_0.0_*.csv")]); x = C[C.k == "dwp"].groupby(["f", "group"]).agg(sd=("b", "std"), se=("se", "mean"), n=("b", "size")); d = (x.n - 1).sum(); print(f"  chase dwp  {(np.sum((x.sd / x.se)**2 * (x.n - 1)) / d)**.5:.2f}  (+-{(1 / (2 * d))**.5:.2f})")
