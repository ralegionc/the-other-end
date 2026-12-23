"""Step 1: Cricsheet zips -> data/overs.parquet (one row per over) and data/balls_<fmt>.parquet.

    python -I src/parse.py
Zips are parsed in parallel, read in place, never extracted.
"""
import os, zipfile
from concurrent.futures import ProcessPoolExecutor
import orjson
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
FMT = {"tests": "Test", "odis": "ODI", "t20s": "T20", "ipl": "T20", "bbl": "T20", "cpl": "T20",
       "psl": "T20", "ntb": "T20"}
CREDITED = {"bowled", "caught", "lbw", "caught and bowled", "stumped", "hit wicket"}
NOT_OUT = {"retired hurt", "retired not out"}


def parse_zip(comp):
    z = zipfile.ZipFile(os.path.join(RAW, comp + "_json.zip"))
    rows, matches = [], []
    for n in z.namelist():
        if not n.endswith(".json"):
            continue
        d = orjson.loads(z.read(n)); info = d["info"]; mid = n[:-5]
        reg = info.get("registry", {}).get("people", {})
        matches.append((mid, comp, FMT[comp], info["gender"], str(info["dates"][0]), info.get("venue"),
                        info.get("balls_per_over", 6)))
        for ii, inn in enumerate(d["innings"]):
            if inn.get("super_over"):
                continue
            for o in inn.get("overs", []):
                for b in o["deliveries"]:
                    ex = b.get("extras", {})
                    ws = [w for w in b.get("wickets", []) if w["kind"] not in NOT_OUT]
                    cred = [w for w in ws if w["kind"] in CREDITED]
                    rows.append((mid, ii + 1, o["over"], reg.get(b["bowler"], b["bowler"]), b["bowler"],
                                 reg.get(b["batter"], b["batter"]), reg.get(b["non_striker"], b["non_striker"]),
                                 b["runs"]["batter"], b["runs"]["total"], ex.get("wides", 0), ex.get("noballs", 0),
                                 len(ws), len(cred),
                                 reg.get(cred[0]["player_out"], cred[0]["player_out"]) if cred else None))
    B = pd.DataFrame(rows, columns="match_id innings over bowler bowler_name batter non_striker rb rt wd nb wk cw out_id".split())
    M = pd.DataFrame(matches, columns="match_id comp fmt gender date venue bpo".split())
    return B, M


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        out = list(ex.map(parse_zip, FMT))
    M = pd.concat([m for _, m in out]).drop_duplicates("match_id")
    B = pd.concat([b.merge(m[["match_id", "comp", "fmt", "gender"]], on="match_id") for b, m in out])
    B = B[B.comp == B.match_id.map(M.set_index("match_id").comp)]
    M.to_parquet(os.path.join(ROOT, "data", "matches.parquet"), index=False)
    B.to_parquet(os.path.join(ROOT, "data", "balls.parquet"), index=False)
    print(M.groupby(["fmt", "gender"]).agg(n=("match_id", "size"), first=("date", "min"), last=("date", "max")))
    print(B.groupby(["fmt", "gender"]).agg(balls=("rt", "size"), runs=("rt", "sum"), credited=("cw", "sum"), wk=("wk", "sum")))
    print(M.bpo.value_counts())
    g = B.groupby(["match_id", "innings", "over"]).bowler.nunique()
    print("overs", len(g), "with 2+ bowlers", (g > 1).sum())
    o = B.drop_duplicates(["match_id", "innings", "over"])[["match_id", "innings", "over", "bowler", "fmt"]]
    p = o.assign(over=o.over + 1).merge(o, on=["match_id", "innings", "over"], suffixes=("_p", ""))
    print("consecutive overs by same bowler", (p.bowler == p.bowler_p).sum(), "of", len(p))
