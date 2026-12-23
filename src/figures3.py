"""Round 3 figure: what a quiet over does to the chasing side's chance of winning."""
import os, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Z = json.load(open(os.path.join(R, "results", "round3.json")))
B, G, BG, INK, MUT, GR = "#338ced", "#e76624", "#191919", "#ffffff", "#b5b4ae", "#383838"
plt.rcParams.update({"font.family": "Segoe UI", "figure.facecolor": BG, "axes.facecolor": BG, "text.color": INK, "xtick.color": MUT, "ytick.color": INK, "font.size": 12})
fig, ax = plt.subplots(figsize=(11, 5.6)); fig.subplots_adjust(left=.27, right=.95, top=.77, bottom=.13); ax.axvline(0, color=MUT, lw=1)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0); ax.grid(axis="x", color=GR, lw=.7); ax.set_axisbelow(True); yt, yl = [], []
for i, (f, nm) in enumerate((("T20", "T20 chases"), ("ODI", "One-day chases"))):
    for j, (k, t, c) in enumerate((("own over", "The quiet over itself", B), ("dwp", "The over after it", G))):
        b, s = Z[f][k][:2]; y = i * 2.7 + j; ax.barh(y, b, height=.5, color=c); ax.plot([b - 1.96 * s, b + 1.96 * s], [y, y], color=INK, lw=1.6); yt.append(y); yl.append(t)
        ax.text(max(b + 1.96 * s, 0) + .05, y, f"{b:+.2f}", va="center", weight="bold", size=13)
    ax.text(-.36, i * 2.7 - .62, nm, transform=ax.get_yaxis_transform(), weight="bold", size=14, va="center")
ax.set_yticks(yt, yl); ax.set_ylim(4.3, -1); ax.set_xlim(-2.5, .7); ax.set_xticks([-2, -1, 0]); ax.xaxis.set_major_formatter(lambda v, _: f"{v:+.0f}" if v else "0")
fig.text(.03, .92, "In a chase, the quiet over hurts. The over after it does not", size=17, weight="bold")
fig.text(.03, .84, "Change in the batting side's chance of winning, in percentage points, for a quiet over (about 1.2 to 1.5 extra dots).\nThe higher required rate is already counted in the first bar. White lines: 95% intervals.", color=MUT, size=11, va="center")
fig.text(.03, .03, "Men's cricket, rain-affected matches excluded. Data: Cricsheet.", color=MUT, size=10); fig.savefig(os.path.join(R, "figures", "4_chases.png"), dpi=170)
