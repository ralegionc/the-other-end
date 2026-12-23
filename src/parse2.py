"""Round 2 parse: unused competitions (data/raw2), plus dismissal kind for every ball of both rounds.
    python src/parse2.py 1   -> data/kinds.parquet (round 1: caught / bowled+lbw per over)
    python src/parse2.py 2   -> data/balls2.parquet, data/matches2.parquet"""
import os, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
import orjson, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse
GRP = dict(sma="T20", ssm="T20", sat="T20", ilt="T20", lpl="T20", bpl="T20", mlc="T20", npl="T20", msl="T20", wbb="T20", wpl="T20",
           rlc="ODI", cch="Test", ssh="Test", pks="Test")


def kinds(a):
    d, comp = a; z = zipfile.ZipFile(os.path.join(parse.ROOT, "data", d, comp + "_json.zip")); r = []
    for n in z.namelist():
        if n.endswith(".json"):
            for ii, inn in enumerate(orjson.loads(z.read(n))["innings"]):
                if inn.get("super_over"): continue
                for o in inn.get("overs", []):
                    k = [w["kind"] for b in o["deliveries"] for w in b.get("wickets", [])]
                    if k: r.append((n[:-5], ii + 1, o["over"], sum(x in ("caught", "caught and bowled") for x in k), sum(x in ("bowled", "lbw") for x in k)))
    return pd.DataFrame(r, columns=["match_id", "innings", "over", "caught", "bowledlbw"])


def z2(comp):
    parse.RAW = os.path.join(parse.ROOT, "data", "raw2"); parse.FMT = GRP; return parse.parse_zip(comp)


if __name__ == "__main__":
    D = os.path.join(parse.ROOT, "data")
    with ProcessPoolExecutor(5) as ex:
        if sys.argv[1] == "1":
            K = pd.concat(ex.map(kinds, [("raw", c) for c in parse.FMT])).drop_duplicates(["match_id", "innings", "over"])
            K.to_parquet(os.path.join(D, "kinds.parquet"), index=False); print("kinds", len(K), K.caught.sum(), K.bowledlbw.sum())
        else:
            ks = ex.submit(list, []) ; out = list(ex.map(z2, GRP)); k2 = pd.concat(ex.map(kinds, [("raw2", c) for c in GRP]))
            M = pd.concat([m for _, m in out]).drop_duplicates("match_id")
            B = pd.concat([b.merge(m[["match_id", "comp", "fmt", "gender"]], on="match_id") for b, m in out])
            old = set(pd.read_parquet(os.path.join(D, "matches.parquet")).match_id); assert not old & set(M.match_id)
            M.to_parquet(os.path.join(D, "matches2.parquet"), index=False); B.to_parquet(os.path.join(D, "balls2.parquet"), index=False)
            k2.to_parquet(os.path.join(D, "kinds2.parquet"), index=False)
            print(M.groupby(["fmt", "gender"]).agg(n=("match_id", "size"), a=("date", "min"), b=("date", "max")), B.groupby(["fmt", "gender"]).agg(balls=("rt", "size"), w=("cw", "sum")))
