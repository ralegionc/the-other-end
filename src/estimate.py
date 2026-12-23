"""OLS with optional innings fixed effects and match-clustered errors, one coefficient of interest."""
import numpy as np, pandas as pd


def design(D, rich=True, limited=0):
    X = [pd.get_dummies(D.ob, drop_first=True, dtype=float).to_numpy(),
         pd.get_dummies(D.wd0, drop_first=True, dtype=float).to_numpy()]
    if rich:
        bf = np.log1p(D[["s_bf", "ns_bf"]].to_numpy(float)); lo, hi = bf.min(1), bf.max(1)
        c = [lo, hi, lo**2, hi**2, D.bowler_cw, D.bowler_dot, D.bowler_cw_x, D.bowler_dot_x,
             D.s_cw + D.ns_cw, D.s_dot + D.ns_dot]
        c += [(lo == 0).astype(float)]
        if limited:
            left = np.maximum(limited - D.over + 1, 1)
            rr = np.where(D.innings == 2, (D.target - D.score0) / left, 0).clip(-5, 25)
            c += [rr, (D.innings == 2).astype(float), rr**2]
        X.append(np.column_stack(c))
    return np.nan_to_num(np.column_stack(X))


def past(D):
    return np.column_stack([D.past_cw, D.past_dots])


def ols(y, x, X, cl, fe=None):
    """Coefficient(s) on x, clustered by cl; Frisch-Waugh on X."""
    y = np.asarray(y, float); x = np.asarray(x, float).reshape(len(y), -1)
    Z = np.column_stack([y, x, X])
    if fe is not None:
        f = pd.factorize(fe)[0]; n = np.bincount(f)
        for j in range(Z.shape[1]):
            Z[:, j] -= (np.bincount(f, Z[:, j]) / n)[f]
    else:
        Z = Z - Z.mean(0)
    p = x.shape[1]; W = Z[:, 1 + p:]
    G = W.T @ W; G[np.diag_indices_from(G)] += 1e-8 * (np.trace(G) / len(G))
    R = Z[:, :1 + p] - W @ np.linalg.solve(G, W.T @ Z[:, :1 + p])
    A = np.linalg.inv(R[:, 1:].T @ R[:, 1:]); b = A @ R[:, 1:].T @ R[:, 0]
    s = R[:, 1:] * (R[:, 0] - R[:, 1:] @ b)[:, None]
    c = pd.factorize(cl)[0]
    S = np.column_stack([np.bincount(c, s[:, j]) for j in range(p)])
    V = A @ S.T @ S @ A
    return b, np.sqrt(np.diag(V))


def specs(D, limited, y="cw", x="q"):
    """All candidate estimators, as effects relative to the mean of the outcome."""
    m = D[y].mean(); out = {}
    Xb, Xr = design(D, False), design(D, True, limited)
    def put(k, r): out[k] = (r[0][0] / m, r[1][0] / m)
    put("naive", ols(D[y], D[x], Xb, D.match_id))
    put("state", ols(D[y], D[x], Xr, D.match_id))
    put("state+past", ols(D[y], D[x], np.column_stack([Xr, past(D)]), D.match_id))
    full = ols(D[y], D[x], Xr, D.match_id, D.iid); put("inningsFE", full)
    # half-panel jackknife: removes the leading bias from wickets causing later quiet overs
    mid = D.groupby("iid").over.transform("median"); h = []
    for s in (D.over <= mid, D.over > mid):
        h.append(ols(D[y][s], D[x][s], Xr[s.to_numpy()], D.match_id[s], D.iid[s])[0][0])
    out["FEjack"] = ((2 * full[0][0] - np.mean(h)) / m, full[1][0] / m)
    return out


def contrast(D, limited, y="cw", fe=True, a="q", b="q3"):
    """near-minus-far: coefficient on q(k-1) minus coefficient on q(k-3). Returns contrast, se, near, far (relative)."""
    X = design(D, True, limited); m = D[y].mean()
    S = (D[a] + D[b]).to_numpy(); F = -D[b].to_numpy()
    # y = bn*q1 + bf*q3 ; writing q1 = S + F, q3 = -F:  bn*(S+F) - bf*F = bn*S + (bn-bf)*F
    bb, se = ols(D[y], np.column_stack([S, F]), X, D.match_id, D.iid if fe else None)
    return bb[1] / m, se[1] / m, bb[0] / m, (bb[0] - bb[1]) / m


def pool(*x):
    """Inverse-variance average of (estimate, se) pairs."""
    w = np.array([1 / i[1]**2 for i in x])
    return (w * [i[0] for i in x]).sum() / w.sum(), w.sum()**-.5
