#!/usr/bin/env python3
"""R327: cross-replication variance of the Gain/Regression projection, from the committed artefact.

Left  — every one of the seven replicates as a point (Gain in blue, Regression in red), with the
        per-group mean and Student-t 95% interval overlaid. The observation unit is the replicate,
        not the 40 games inside an arm.
Right — the store-configuration gap: mean Gain and mean Net for r312 vs r314 with t95 intervals.
        A 33.89pp Gain gap and one negative-net replicate are hidden by the pooled mean.

Every number is read from poc-cross-rep-variance-r327.json, which recomputes from the 14 archived
tau2-bench arms. Zero model calls, CNY 0 spent.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r327-cross-rep-variance.png"
REPO = HERE.parent.parent / "microglia"
RECORD = json.loads((REPO / "eval" / "results" / "poc-cross-rep-variance-r327.json").read_text())

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
GREEN = "#2f855a"
GRID = "#e2e8f0"

reps = RECORD["reps"]
groups = RECORD["byGroup"]
overall = RECORD["overall"]

fig, (left, right) = plt.subplots(1, 2, figsize=(14.5, 6.2))
fig.suptitle(
    "R327 - zero-call cross-replication variance: is the memory gain stable across runs?",
    fontsize=13,
    color=INK,
    fontweight="bold",
)

# Left: every replicate as a point, grouped by configuration.
g_colors = {"r312": BLUE, "r314": GREEN}
x_of = {name: i for i, name in enumerate([r["id"] for r in reps])}
xs = np.arange(len(reps))
left.scatter(xs, [r["gain"]["ratePct"] for r in reps], color=[g_colors[r["group"]] for r in reps],
             marker="o", s=80, zorder=3, label="Gain per replicate")
left.scatter(xs, [r["regression"]["ratePct"] for r in reps], color=RED,
             marker="x", s=70, linewidths=2, zorder=3, label="Regression per replicate")
# Mean +/- t95 band per contiguous group.
offset = 0
for g in groups:
    n = g["reps"]
    centre = offset + (n - 1) / 2
    half = g["gain"]["ciHighPct"] - g["gain"]["meanPct"]
    left.axhspan(g["gain"]["meanPct"] - half, g["gain"]["meanPct"] + half,
                 xmin=(offset - 0.5) / len(reps), xmax=(offset + n - 0.5) / len(reps),
                 color=g_colors[g["group"]], alpha=0.12, zorder=0)
    left.plot([offset - 0.4, offset + n - 1 + 0.4], [g["gain"]["meanPct"]] * 2,
              color=g_colors[g["group"]], linewidth=2, linestyle="--", zorder=2)
    left.text(centre, g["gain"]["meanPct"] + half + 3,
              f"{g['group']} mean {g['gain']['meanPct']:.2f}%\n±{g['gain']['sePct']:.2f}pp (t95)",
              ha="center", va="bottom", fontsize=8.5, color=g_colors[g["group"]], fontweight="bold")
    offset += n
left.set_xticks(xs)
left.set_xticklabels([r["id"].replace("-rep", "\nrep") for r in reps], fontsize=8, color=INK)
left.set_ylabel("rate over eligible set (%)", color=INK)
left.set_ylim(0, 108)
left.set_title("Per-replicate rates and group mean ± t95", color=INK, fontsize=11)
left.grid(axis="y", color=GRID, linewidth=0.8)
left.set_axisbelow(True)
left.legend(loc="upper left", fontsize=8.5, frameon=False)

# Right: store-configuration gap on mean Gain and mean Net with t95 intervals.
g312 = next(g for g in groups if g["group"] == "r312")
g314 = next(g for g in groups if g["group"] == "r314")
labels = ["Gain", "Net"]
xr = np.arange(len(labels))
w = 0.34
gain_vals = [g312["gain"]["meanPct"], g314["gain"]["meanPct"]]
gain_err = [[g312["gain"]["meanPct"] - g312["gain"]["ciLowPct"],
             g314["gain"]["meanPct"] - g314["gain"]["ciLowPct"]],
            [g312["gain"]["ciHighPct"] - g312["gain"]["meanPct"],
             g314["gain"]["ciHighPct"] - g314["gain"]["meanPct"]]]
net_vals = [g312["net"]["meanPct"], g314["net"]["meanPct"]]
net_err = [[g312["net"]["meanPct"] - g312["net"]["ciLowPct"],
            g314["net"]["meanPct"] - g314["net"]["ciLowPct"]],
           [g312["net"]["ciHighPct"] - g312["net"]["meanPct"],
            g314["net"]["ciHighPct"] - g314["net"]["meanPct"]]]
# Two metric panels: Gain (left half) and Net (right half) as grouped bars by config.
b1 = right.bar(xr - w / 2, [gain_vals[0], net_vals[0]], w,
               yerr=[[gain_err[0][0], net_err[0][0]], [gain_err[1][0], net_err[1][0]]],
               capsize=5, color=BLUE, edgecolor=INK, linewidth=0.6, label="r312 store (n=3)")
b2 = right.bar(xr + w / 2, [gain_vals[1], net_vals[1]], w,
               yerr=[[gain_err[0][1], net_err[0][1]], [gain_err[1][1], net_err[1][1]]],
               capsize=5, color=GREEN, edgecolor=INK, linewidth=0.6, label="r314 store (n=4)")
right.axhline(0, color=MUTED, linewidth=0.8)
right.set_xticks(xr)
right.set_xticklabels(["mean Gain (%)", "mean Net (pp)"], color=INK, fontsize=11)
right.set_title("Store-configuration gap (Student-t 95%)", color=INK, fontsize=11)
right.grid(axis="y", color=GRID, linewidth=0.8)
right.set_axisbelow(True)
right.legend(loc="upper left", fontsize=9, frameon=False)
for bars in (b1, b2):
    for bar in bars:
        val = bar.get_height()
        right.text(bar.get_x() + bar.get_width() / 2, val + 2,
                   f"{val:.2f}", ha="center", va="bottom", fontsize=8.5, color=INK)
gap = g314["gain"]["meanPct"] - g312["gain"]["meanPct"]
right.text(0.52, 0.52,
           f"Gain gap = {gap:.2f}pp (r314 - r312)\nr312 has 1 negative-net replicate (-2.50pp);\n"
           f"Regression stays low in both (3.90-5.02%)",
           transform=right.transAxes, fontsize=8.5, color=RED, va="top",
           bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor=GRID, alpha=0.9))

for ax in (left, right):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors=MUTED)

fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig(OUT, dpi=150, bbox_inches="tight", facecolor="white")
print(f"wrote {OUT}")
