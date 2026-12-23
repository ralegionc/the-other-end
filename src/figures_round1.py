"""Figures from results/*.json.   python src/figures.py"""
import os, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
r = {f: json.load(open(os.path.join(R, "results", f"main_{f}_male.json"))) for f in ("T20", "ODI", "Test")}
C = {"T20": "#338ced", "ODI": "#e76624", "Test": "#00a888"}; NM = {"T20": "T20", "ODI": "ODI", "Test": "Test"}
BG, INK, MUT, GR = "#191919", "#ffffff", "#b5b4ae", "#383838"
plt.rcParams.update({"font.family": "Segoe UI", "figure.facecolor": BG, "axes.facecolor": BG, "text.color": INK, "axes.labelcolor": MUT,
                     "xtick.color": MUT, "ytick.color": MUT, "axes.edgecolor": GR, "font.size": 12})


def clean(a, ax="y"):
    for s in ("top", "right", "left", "bottom"): a.spines[s].set_visible(False)
    a.tick_params(length=0); a.grid(axis=ax, color=GR, lw=.7); a.set_axisbelow(True)


# 1. ripple
fig, ax = plt.subplots(figsize=(11, 6.6)); fig.subplots_adjust(left=.09, right=.9, top=.79, bottom=.17)
clean(ax); ax.axhline(0, color=MUT, lw=1)
for f in r:
    x = list(range(1, 7)); b = [100 * r[f]["ripple"][str(h)][0] for h in x]; s = [196 * r[f]["ripple"][str(h)][1] for h in x]
    ax.fill_between(x, [i - j for i, j in zip(b, s)], [i + j for i, j in zip(b, s)], color=C[f], alpha=.13, lw=0)
    ax.plot(x, b, color=C[f], lw=2.2, marker="o", ms=8, mec=BG, mew=2)
    ax.annotate(NM[f], (1, b[0]), (-14, 0), textcoords="offset points", ha="right", va="center", color=INK, weight="bold")
ax.set_xticks(range(1, 7), ["next over\nother end", "2nd\nsame end", "3rd\nother end", "4th\nsame end", "5th\nother end", "6th\nsame end"])
ax.set_xlim(.55, 6.2); ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0")
ax.set_ylabel("change in wicket chance")
fig.text(.09, .925, "Only T20 shows a bump, and it is gone one over later", size=19, weight="bold")
fig.text(.09, .855, "Wicket chance in the overs after a quiet over (per 1.2 to 1.5 extra dot balls), compared within the same innings.\nBands are 95% intervals.", color=MUT, size=11.5, va="center")
fig.text(.09, .03, "Men's cricket, 2001-2026, Cricsheet. Lines below zero probably reflect spells of careful batting; figure 2 cancels lasting effects like that.", color=MUT, size=10)
fig.savefig(os.path.join(R, "docs", "round1", "1_ripple.png"), dpi=170); plt.close(fig)

# 2. verdicts
fig, axs = plt.subplots(1, 2, figsize=(11.5, 5.6), sharey=True); fig.subplots_adjust(left=.09, right=.97, top=.68, bottom=.17, wspace=.1)
for a, k, t in ((axs[0], "nf", "Wickets in the next over"), (axs[1], "runs_nf", "Runs in the next over")):
    clean(a, "x"); a.axvline(0, color=MUT, lw=1); a.set_title(t, loc="left", weight="bold", size=13, color=INK)
    if k == "nf": a.axvspan(-1, 1, color="#ffffff", alpha=.07, lw=0)
    for i, f in enumerate(r):
        b, s = 100 * r[f][k][0], 196 * r[f][k][1]
        a.plot([b - s, b + s], [2 - i] * 2, color=C[f], lw=2.5, solid_capstyle="round"); a.plot(b, 2 - i, "o", ms=11, color=C[f], mec=BG, mew=2)
        a.annotate(f"{b:+.1f}%", (b, 2 - i), (0, 13), textcoords="offset points", ha="center", weight="bold")
    a.set_xlim(-4.6, 6.8); a.set_ylim(-.5, 2.6); a.xaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0")
axs[0].set_yticks([2, 1, 0], ["T20", "ODI", "Test"], color=INK, weight="bold", size=13)
fig.text(.09, .9, "After a quiet T20 over, batters hit out: more runs and more wickets", size=18, weight="bold")
fig.text(.09, .81, "Effect of the over just bowled minus the effect of the same end's previous over, so pitch cancels out. Lines are 95% intervals.", color=MUT, size=11.5)
fig.text(.09, .04, "Grey band: size of false effect this method can produce in simulated cricket. Per 1 standard deviation of dot balls.", color=MUT, size=10)
fig.savefig(os.path.join(R, "docs", "round1", "2_verdicts.png"), dpi=170)
