"""Build data/overs_<fmt>.parquet (men) and _w (women) from data/balls.parquet."""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from features import build, dot_acf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f = sys.argv[1]; g = sys.argv[2]
B = pd.read_parquet(os.path.join(R, "data", "balls.parquet"), filters=[("fmt", "==", f), ("gender", "==", g)])
O = build(B, 120); O.to_parquet(os.path.join(R, "data", f"overs_{f}_{g}.parquet"), index=False)
print(f, g, len(O), {k: round(v, 3) for k, v in dot_acf(O).items()})
