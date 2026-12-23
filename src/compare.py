"""Do two result folders agree?   python src/compare.py <old results> <new results>"""
import sys, os, glob, json
import numpy as np, pandas as pd
a, b = sys.argv[1:3]; worst, bad, n = 0., [], 0


def flat(x, k=""):
    if isinstance(x, dict): return {q: v for i in x for q, v in flat(x[i], f"{k}/{i}").items()}
    if isinstance(x, list): return {q: v for i, y in enumerate(x) for q, v in flat(y, f"{k}/{i}").items()}
    return {k: x}


def read(p): return flat(json.load(open(p))) if p.endswith("json") else flat({str(c): v.tolist() for c, v in pd.read_csv(p).items()})


for p in sorted(glob.glob(os.path.join(a, "*.json")) + glob.glob(os.path.join(a, "*.csv"))):
    f = os.path.basename(p); q = os.path.join(b, f)
    if not os.path.exists(q): bad.append(f + " missing"); continue
    x, y = read(p), read(q); n += len(x)
    if x.keys() != y.keys(): bad.append(f + " has different fields"); continue
    for k in x:
        u, v = x[k], y[k]
        if isinstance(u, (int, float)) and isinstance(v, (int, float)):
            if u != u and v != v: continue
            d = abs(u - v); worst = max(worst, d if d == d else np.inf)
            if not d < 1e-6: bad.append(f"{f}{k}: {u} vs {v}")
        elif u != v: bad.append(f"{f}{k}: {u} vs {v}")
print(n, "numbers compared, largest difference", worst); print("\n".join(bad[:int(sys.argv[3]) if len(sys.argv) > 3 else 30]) or "everything matches"); sys.exit(bool(bad))
