"""Rebuild everything from the raw zips: tables, simulations, estimates, verdicts, figures, tests.
    python src/run_all.py [jobs]      each stage waits for the one before; steps inside a stage run side by side"""
import os, sys, time, subprocess
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = int(sys.argv[1]) if len(sys.argv) > 1 else 2
F3 = ("T20", "ODI", "Test"); G4 = ("T20 r1", "T20 new", "ODI r1", "One-day new"); W = "3"
S = [("parse", 1, [["parse.py"]]),
     ("parse the rest", 1, [["parse2.py", "1"], ["parse2.py", "2"], ["outcomes.py"]]),
     ("over tables", J, [["make_overs.py", f, g] for f, g in (("T20", "male"), ("ODI", "male"), ("Test", "male"), ("T20", "female"), ("ODI", "female"))]),
     ("round 1 simulations", J, [["simulate.py", f] for f in F3] + [["simulate2.py", f] for f in F3] + [["check_who.py"]]),
     ("round 1 tests", J, [["main.py", f, "male"] for f in F3] + [["main.py", f, "female"] for f in ("T20", "ODI")] + [["run_who.py", f] for f in F3] + [["robust.py", f] for f in F3]),
     ("calibration", J, [["calibrate.py", "grid", f] for f in F3] + [["calibrate.py", "real"]]), ("calibration fit", 1, [["calibrate.py", "fit"]]),
     ("bias, round 2", J, [["null2.py", W, "10", ".8", "0", "T20 r1", "T20 new", "T20 women new"], ["null2.py", W, "8", ".8", "0", "Test r1", "First-class new"], ["null2.py", W, "8", ".8", "0", "ODI r1", "One-day new", "ODI women"],
                           ["null2.py", W, "4", "0", "0", "T20 r1", "T20 new", "First-class new"], ["null2.py", W, "4", "1.6", "0", "T20 r1", "T20 new", "First-class new"], ["null2.py", W, "5", ".8", ".05", "T20 r1"]]),
     ("bias, round 3", J, [["chase.py", "null", "T20", "10", "0"], ["chase.py", "null", "ODI", "8", "0"], ["chase.py", "null", "T20", "10", ".05"]] + [["chase.py", "null", f, "6", "0", c] for f in ("T20", "ODI") for c in ("0", "1.6")]),
     ("real estimates", J, [["real2.py", g] for g in ("T20 r1", "T20 new", "T20 women new", "ODI r1", "One-day new", "ODI women", "Test r1", "First-class new")] + [["captain.py", g] for g in G4]
      + [["chase.py", "check", f] for f in ("T20", "ODI")] + [["chase.py", "real", f] for f in ("T20", "ODI")] + [["matched.py", "real", g] for g in G4]),
     ("verdicts", 1, [["verdict2.py"], ["chase.py", "verdict"]]), ("figures", J, [["figures_round1.py"], ["figures.py"], ["figures3.py"]])]


def run(a):
    n = "_".join(a).replace(" ", "").replace(".py", ""); env = dict(os.environ, OPENBLAS_NUM_THREADS="1", WORKERS=W, PYTHONIOENCODING="utf-8")
    with open(os.path.join(R, "results", "logs", n + ".txt"), "w", encoding="utf-8") as f: c = subprocess.run([sys.executable, os.path.join(R, "src", a[0]), *a[1:]], stdout=f, stderr=subprocess.STDOUT, env=env, cwd=R).returncode
    return n, c


if __name__ == "__main__":
    for d in ("results/logs", "figures", "docs/round1"): os.makedirs(os.path.join(R, d), exist_ok=True)
    t0 = time.time()
    for name, j, steps in S:
        with ThreadPoolExecutor(j) as ex: bad = [n for n, c in ex.map(run, steps) if c]
        print(f"{time.time() - t0:6.0f}s  {name}: {len(steps)} steps" + (f"  FAILED: {bad}, see results/logs" if bad else ""), flush=True)
        if bad: sys.exit(1)
    sys.exit(subprocess.run([sys.executable, "-m", "pytest", "-q", "tests"], cwd=R).returncode)
