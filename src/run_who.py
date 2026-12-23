import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
from who import who
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); f = sys.argv[1]
B = pd.read_parquet(os.path.join(R, "data", "balls.parquet"), filters=[("fmt", "==", f), ("gender", "==", "male")])
b, s, n = who(B); json.dump([b, s, n], open(os.path.join(R, "results", f"who_{f}.json"), "w"), default=float)
print(f"H6 {f} per dot {100*b:+.2f}% [{100*(b-1.96*s):+.2f}, {100*(b+1.96*s):+.2f}] n={n}")
