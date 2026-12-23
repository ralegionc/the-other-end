"""Round 2 estimates on real matches for one group.   python src/real2.py "T20 new" """
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
from calibrate import GROUPS, R
from est2 import estimates
for g in sys.argv[1:]:
    s, f, x = GROUPS[g]; B = pd.read_parquet(os.path.join(R, "data", s + ".parquet"), filters=[("fmt", "==", f), ("gender", "==", x)]).drop(columns=["bowler_name", "out_id"])
    K = pd.read_parquet(os.path.join(R, "data", "kinds2.parquet" if s == "balls2" else "kinds.parquet"))
    e = estimates(B, f, K); json.dump(e, open(os.path.join(R, "results", f"real2_{g.replace(' ', '')}.json"), "w"), indent=1, default=float); print(g, "done")
