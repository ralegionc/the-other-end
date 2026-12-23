"""Main figures from results/round2.json and results/simulation_*.csv"""
import os, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = json.load(open(os.path.join(R, "results", "round2.json"))); V, O = J["V"], J["O"]
B, G, A = "#338ced", "#e76624", "#00a888"; BG, INK, MUT, GR = "#191919", "#ffffff", "#b5b4ae", "#383838"
plt.rcParams.update({"font.family": "Segoe UI", "figure.facecolor": BG, "axes.facecolor": BG, "text.color": INK, "xtick.color": MUT, "ytick.color": INK, "font.size": 12})


def clean(a):
    for s in a.spines.values(): s.set_visible(False)
    a.tick_params(length=0); a.grid(axis="x", color=GR, lw=.7); a.set_axisbelow(True)


pct = lambda v, _: f"{v:+.0f}%" if v else "0"
# 1 replication
fig, ax = plt.subplots(figsize=(11, 7)); fig.subplots_adjust(left=.29, right=.95, top=.8, bottom=.13); clean(ax); ax.axvline(0, color=MUT, lw=1)
rows = [("T20", B, [("Round 1: internationals, IPL, BBL...", O["T20 r1"]["cw"], 0), ("New: 9 other leagues", O["T20 new"]["cw"], 1)]),
        ("One-day", G, [("Round 1: ODIs", O["ODI r1"]["cw"], 0), ("New: One-Day Cup", O["One-day new"]["cw"], 1)]),
        ("First-class", A, [("Round 1: Tests", O["Test r1"]["cw"], 0), ("New: 3 domestic leagues", O["First-class new"]["cw"], 1)])]
y = 0; yt, yl = [], []
for nm, c, it in rows:
    ax.text(-.4, y + .5, nm, transform=ax.get_yaxis_transform(), weight="bold", size=14, va="center")
    for t, e, new in it:
        b, s = 100 * e[0], 196 * e[1]; ax.plot([b - s, b + s], [y, y], color=c, lw=2.6, solid_capstyle="round")
        ax.plot(b, y, "o", ms=12, mfc=c if new else BG, mec=c, mew=2.5); ax.annotate(f"{b:+.1f}%", (b, y), (0, 13), textcoords="offset points", ha="center", weight="bold"); yt.append(y); yl.append(t); y += 1
    y += .7
ax.set_yticks(yt, yl, size=11.5); ax.set_ylim(y - .4, -.7); ax.xaxis.set_major_formatter(pct)
fig.text(.03, .93, "Dot balls create wickets at the other end in limited overs, not in first-class cricket", size=16.5, weight="bold")
fig.text(.03, .865, "Change in wicket chance in the next over after a quiet one (about 1.2 to 1.5 extra dots), with the method's own bias removed.\nFilled dots: matches never used before the claim was made. Lines: 95% intervals.", color=MUT, size=11, va="center")
fig.text(.03, .035, "Men's cricket. Data: Cricsheet.", color=MUT, size=10); fig.savefig(os.path.join(R, "figures", "1_replication.png"), dpi=170); plt.close(fig)
# 2 worth
E1 = [json.load(open(os.path.join(R, "results", f"real2_{k}.json"))) for k in ("T20r1", "T20new")]; sv = (E1[0]["runs saved per SD"] * E1[0]["n"] + E1[1]["runs saved per SD"] * E1[1]["n"]) / (E1[0]["n"] + E1[1]["n"])
it = [("Runs saved by the\nquiet over itself", sv, None, B), ("Next over: value of\nthe extra wickets", -V["value: wicket part"][0], V["value: wicket part"][1], B), ("Next over: extra\nruns given back", -V["value: runs part"][0], V["value: runs part"][1], G)]
fig, ax = plt.subplots(figsize=(11, 5)); fig.subplots_adjust(left=.2, right=.94, top=.74, bottom=.15); clean(ax); ax.axvline(0, color=MUT, lw=1)
for i, (t, v, s, c) in enumerate(it):
    ax.barh(i, v, height=.42, color=c); ax.text(max(v, 0) + .07, i, f"{v:+.2f} runs" if s else f"{v:+.1f} runs", va="center", weight="bold", size=13)
ax.set_yticks(range(3), [i[0] for i in it]); ax.set_ylim(2.6, -.6); ax.set_xlim(-.35, 3.4); ax.set_xticks([0, 1, 2, 3]); ax.xaxis.set_major_formatter(lambda v, _: f"{v:+.0f}" if v else "0")
n = V["R6 value to batting, all T20 (runs)"]
fig.text(.03, .91, "In T20 the quiet over is the prize. The wickets it brings barely add to it", size=17, weight="bold")
fig.text(.03, .82, "Worth to the bowling side in runs, first innings. Each wicket is charged at the runs it really costs the batting side.", color=MUT, size=11.5)
fig.text(.03, .035, f"Net effect of the next over, estimated directly: {n[0]:+.2f} runs to the BATTING side (95% interval {n[0]-1.96*n[1]:+.2f} to {n[0]+1.96*n[1]:+.2f}).", color=MUT, size=10.5)
fig.savefig(os.path.join(R, "figures", "2_what_it_is_worth.png"), dpi=170); plt.close(fig)
# 3 trap
S = pd.concat([pd.read_csv(os.path.join(R, "results", f"simulation_{f}.csv")) for f in ("T20", "ODI", "Test")]); S = S[(S.press == 0) & (S.pitch == .35)]; P = 100 * S.pivot_table(index="fmt", columns="spec", values="b")
fig, ax = plt.subplots(figsize=(11, 5)); fig.subplots_adjust(left=.3, right=.95, top=.74, bottom=.15); clean(ax); ax.axvline(0, color=MUT, lw=1)
for i, (k, t) in enumerate((("naive", "Simple comparison"), ("inningsFE", "Within the same innings"), ("near-far", "This project: last over\nminus the one before it"))):
    for f, c, m, dy in (("T20", B, "o", -.13), ("ODI", G, "s", 0), ("Test", A, "D", .13)): ax.plot(P.loc[f, k], i + dy, m, ms=12, color=c, mec=BG, mew=2, label=f if i == 0 else None)
ax.set_yticks(range(3), ["Simple comparison", "Within the same innings", "This project: last over\nminus that end's previous over"]); ax.set_ylim(2.5, -.5); ax.set_xlim(-1.5, 16); ax.xaxis.set_major_formatter(pct)
ax.legend(frameon=False, loc="lower right", labelcolor=INK, title="Simulated format", title_fontproperties={"size": 11})
fig.text(.03, .91, "Fake cricket with zero pressure: the simple method still finds it", size=17, weight="bold")
fig.text(.03, .82, "False effect of a quiet over on wickets in simulated matches where the true answer is 0. Pitch varies and changes during the innings.", color=MUT, size=11.5)
fig.text(.03, .035, "The remaining bias also depends on batters' moods, so it is measured for each competition and subtracted.", color=MUT, size=10.5)
fig.savefig(os.path.join(R, "figures", "3_the_trap.png"), dpi=170)
