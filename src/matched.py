"""Round 3: kept versus changed bowler, with the changed overs reweighted to look like the kept ones.
    python src/matched.py balance "T20 r1"   who gets kept, and does matching work (no outcome is used)
    python src/matched.py real "T20 r1"      the estimates"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from calibrate import GROUPS, R
from features import build, near_far
from estimate import design
from chase import logit_fit, logit_pred
OV = {"T20": 20, "ODI": 50}


def wols(y, x, X, w, cl, fe):
    """Weighted least squares with innings fixed effects and match-clustered errors."""
    Z = np.column_stack([y, x, X]).astype(float); f = pd.factorize(fe)[0]; n = np.bincount(f, w); n[n == 0] = 1
    for j in range(Z.shape[1]): Z[:, j] -= (np.bincount(f, w * Z[:, j]) / n)[f]
    Z *= np.sqrt(w)[:, None]; p = x.shape[1]; W = Z[:, 1 + p:]; G = W.T @ W; G[np.diag_indices_from(G)] += 1e-8 * np.trace(G) / len(G)
    r = Z[:, :1 + p] - W @ np.linalg.solve(G, W.T @ Z[:, :1 + p]); A = np.linalg.inv(r[:, 1:].T @ r[:, 1:]); b = A @ r[:, 1:].T @ r[:, 0]; s = r[:, 1:] * (r[:, 0] - r[:, 1:] @ b)[:, None]
    c = pd.factorize(cl)[0]; S = np.column_stack([np.bincount(c, s[:, j]) for j in range(p)]); return b, np.sqrt(np.diag(A @ S.T @ S @ A))


def prepare(B, L):
    O = build(B, 120); N = near_far(O); b2 = O[["iid", "over", "bowler"]].assign(over=O.over + 2).rename(columns={"bowler": "b2"}); N = N.merge(b2, on=["iid", "over"])
    N["same"] = (N.bowler == N.b2).astype(float); N["q2"] = N.q2.fillna(0); X = design(N, True, L); c = np.column_stack([np.ones(len(N)), X, N.q, N.q2, N.q3, N.q * N.bowler_cw, N.q2**2])
    c = c[:, np.r_[True, c[:, 1:].std(0) > 0]]; p = np.clip(logit_pred(logit_fit(c, N.same.to_numpy()), c), 1e-3, 1 - 1e-3)
    ok = (p > .05) & (p < .95); w = np.where(N.same == 1, 1., p / (1 - p)); return N[ok].reset_index(drop=True), w[ok], p, O


COLS = ["over", "wd0", "innings", "bowler_cw", "bowler_dot", "s_bf", "ns_bf", "q", "q2", "q3"]


def smd(N, w): s = N.same.to_numpy() == 1; return {c: tuple(((np.average(N[c][s]) - np.average(N[c][~s], weights=v[~s])) / N[c].std()).round(3) for v in (np.ones(len(N)), w)) for c in COLS}


def diff(N, w, L, y="cw"):
    """(changed, kept, changed minus kept), each near minus far, relative to the mean."""
    s = N.same.to_numpy(); q, q3 = N.q.to_numpy(), N.q3.to_numpy(); X = np.column_stack([design(N, True, L), s, N.q2]); m = np.average(N[y], weights=w); r = []
    b, e = wols(N[y], np.column_stack([(q + q3) * (1 - s), -q3 * (1 - s), (q + q3) * s, -q3 * s]), X, w, N.match_id, N.iid); r += [(b[1] / m, e[1] / m), (b[3] / m, e[3] / m)]
    b, e = wols(N[y], np.column_stack([(q + q3) * (1 - s), -q3, (q + q3) * s, -q3 * (1 - s)]), X, w, N.match_id, N.iid); return r + [(b[3] / m, e[3] / m)]


if __name__ == "__main__":
    g = sys.argv[2]; s, f, x = GROUPS[g]; L = OV[f]
    B = pd.read_parquet(os.path.join(R, "data", s + ".parquet"), filters=[("fmt", "==", f), ("gender", "==", x)]).drop(columns=["bowler_name", "out_id"]); N, w, p, O = prepare(B, L)
    k = N.same == 1; ess = w[~k].sum()**2 / (w[~k]**2).sum(); z = smd(N, w)
    if sys.argv[1] == "balance": print(g, "kept", int(k.sum()), "changed", int((~k).sum()), "effective changed", int(ess), "dropped", round(1 - len(N) / len(p), 3), "\n ", z)
    else:
        d = diff(N, w, L); u = diff(N, np.ones(len(w)), L); json.dump(dict(matched=d, unmatched=u, kept=int(k.sum()), changed=int((~k).sum()), ess=float(ess), smd=z), open(os.path.join(R, "results", f"matched_{g.replace(' ', '')}.json"), "w"), indent=1, default=float); print(g, "done")
