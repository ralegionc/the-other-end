"""Round 3: result of every T20 and one-day match (winner, rain rule, chase target) -> data/outcomes.parquet"""
import os, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
import orjson, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse, parse2


def one(a):
    d, comp = a; z = zipfile.ZipFile(os.path.join(parse.ROOT, "data", d, comp + "_json.zip")); r = []
    for n in z.namelist():
        if not n.endswith(".json"): continue
        j = orjson.loads(z.read(n)); i = j["info"]; o = i.get("outcome", {}); inn = [x for x in j["innings"] if not x.get("super_over")]
        if len(inn) < 2: continue
        t = inn[1].get("target", {}); w = o.get("winner"); res = o.get("result")
        win = 1.0 if w == inn[1]["team"] else 0.0 if w else 0.5 if res == "tie" else float("nan")
        r.append((n[:-5], win, o.get("method"), t.get("runs"), t.get("overs"), i.get("overs"), i["dates"][0]))
    return pd.DataFrame(r, columns=["match_id", "chase_won", "method", "t_runs", "t_overs", "overs", "date"])


if __name__ == "__main__":
    J = [("raw", c) for c in parse.FMT if parse.FMT[c] != "Test"] + [("raw2", c) for c in parse2.GRP if parse2.GRP[c] != "Test"]
    with ProcessPoolExecutor(5) as ex: M = pd.concat(ex.map(one, J)).drop_duplicates("match_id")
    for c in ("t_runs", "t_overs"): M[c] = pd.to_numeric(M[c])
    M.to_parquet(os.path.join(parse.ROOT, "data", "outcomes.parquet"), index=False)
    print(len(M), "matches", M.chase_won.value_counts(dropna=False).to_dict(), M.method.value_counts(dropna=False).to_dict()); print(M.isna().sum().to_dict())
