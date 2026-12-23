"""Many more fake seasons per simulator setting, with seeds the project never used.   python verify/bias_seeds.py <workers> <seeds> <coupling> "group" """
import os, sys; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, "src"))
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from null2 import one
if __name__ == "__main__":
    w, n, c, g = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    with ProcessPoolExecutor(w) as ex: r = pd.DataFrame([d for l in ex.map(one, [(g, 100 + s, c, 0.) for s in range(n)]) for d in l])
    r.to_csv(os.path.join(R, "verify", f"bias_{g.replace(' ', '')}_{c}.csv"), index=False); x = 100 * r[r.k == "cw"].b; print(g, "coupling", c, "wicket bias", round(x.mean(), 2), "+-", round(1.96 * x.std() / n**.5, 2))
