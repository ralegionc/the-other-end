import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd, pytest
from estimate import ols, contrast
from features import build, near_far
from simulate import sim, PAR


@pytest.fixture(scope="module")
def O():
    p = PAR["T20"]; x = sim(300, 20, p["w"], p["d"], p["set"], p["new"], 0., .2, .03, 1)
    B = pd.DataFrame(x[:, :9], columns="match_id innings over bowler batter non_striker rt cw out_id".split())
    B["wk"] = B.cw; B["wd"] = B["nb"] = 0; return build(B, 120)


def test_fixed_effects_match_dummies():
    g = np.random.default_rng(0); f = np.repeat(np.arange(40), 10); x = g.normal(size=400) + f / 9; y = .5 * x + f + g.normal(size=400)
    X = g.normal(size=(400, 1)); b, _ = ols(y, x, X, f, f)
    d = np.column_stack([x, X, np.eye(40)[f]]); assert abs(b[0] - np.linalg.lstsq(d, y, rcond=None)[0][0]) < 1e-6


def test_contrast_is_near_minus_far(O):
    c, _, n, f = contrast(near_far(O), 20); assert abs(c - (n - f)) < 1e-9


def test_same_pair_and_no_wicket(O):
    N = near_far(O); assert ((N.wk == 0) & (N.wk2 == 0) & (N.wk3 == 0)).all()
    assert ((N.s == N.s_x) | (N.s == N.ns)).all()


def test_pre_state_excludes_exposed_over(O):
    o = O[O.over == 0]; assert (o.wd0 == 0).all() and (o.score0 == 0).all() and (o.s_bf == 0).all()


def test_exposed_bowler_differs():
    p = os.path.join(os.path.dirname(__file__), "..", "data", "overs_T20_male.parquet")
    if not os.path.exists(p): pytest.skip("no data")
    N = near_far(pd.read_parquet(p)); assert (N.bowler != N.bowler_x).all()


def test_runs_remaining_falls_with_overs_and_wickets(O):
    from est2 import remaining
    V = remaining(O, 20); assert (np.diff(V[:, 0]) < 0).all() and V[5, 0] > V[5, 6] and (V[20] == 0).all()


def test_new_matches_do_not_overlap():
    d = os.path.join(os.path.dirname(__file__), "..", "data")
    if not os.path.exists(os.path.join(d, "matches2.parquet")): pytest.skip("no data")
    a, b = (set(pd.read_parquet(os.path.join(d, f)).match_id) for f in ("matches.parquet", "matches2.parquet")); assert not a & b


def test_win_model_is_calibrated_and_ends_correctly():
    from chase import win_model
    g = np.random.default_rng(0); r = []
    for m in range(1500):
        goal, s, w = int(g.integers(120, 200)), 0, 0; k = []
        for o in range(20):
            if s >= goal or w >= 10: break
            x, d = int(g.poisson(8)), int(g.random() < .3); k.append([m, o, goal - s, goal - s - x, w, w + d]); s += x; w += d
        r += [i + [float(s >= goal)] for i in k]
    C = win_model(pd.DataFrame(r, columns="match_id over need need1 wd0 wd1 won".split()), 20)
    assert abs(C.wp0.mean() - C.won.mean()) < .02 and abs((C.wp1 - C.wp0).mean()) < .01
    assert (C.wp1[C.need1 <= 0] == 1).all() and (C.wp1[(C.over == 19) & (C.need1 > 1)] == 0).all()


def test_weighted_ols_matches_repeated_rows():
    from matched import wols
    g = np.random.default_rng(2); n = 300; f = np.repeat(np.arange(30), 10); x = g.normal(size=(n, 1)); X = g.normal(size=(n, 2)); y = x[:, 0] + f + g.normal(size=n); w = g.integers(1, 4, n)
    i = np.repeat(np.arange(n), w); assert abs(wols(y, x, X, w.astype(float), f, f)[0][0] - ols(y[i], x[i], X[i], f[i], f[i])[0][0]) < 1e-6


def test_simulated_chase_stops_at_target():
    from chase import fake
    if not os.path.exists(os.path.join(os.path.dirname(__file__), "..", "results", "calibration.json")): pytest.skip("not calibrated")
    B, M, _ = fake("T20 r1", 1); t = B[B.innings == 2].groupby("match_id").rt.agg(["sum", "last"]).join(M.set_index("match_id"))
    assert (t["sum"] - t["last"] < t.goal).all() and .3 < M.won.mean() < .7
