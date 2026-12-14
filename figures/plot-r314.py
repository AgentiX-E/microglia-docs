#!/usr/bin/env python3
"""R314: four replicated three-arm grids averaged per task before pairing.

Left — pass^4 of the three arms on dispatch 49331595834: bars are the average over the four grids,
dots are the four individual draws. Every grid restored digest 8d3ae4e3... (12 items, zero
distillation) into cortex's SqliteStorage and served the funnel 12 -> 12 -> 12.

Right — the three contrasts: the aggregate delta with its task-clustered 95% interval and the four
single-draw deltas beside it. The aggregate MDE is 0.50-0.60x the mean single-draw MDE (variance
gain 2.84-4.09, pairing gain 1.46-2.01), yet all three contrasts stay UNRESOLVED: a 5pp-resolvable
grid on 40 tasks prices at R around 9-16 (about CNY 16-29).
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r314-replicate-aggregate.png"
REPO = HERE.parent.parent / "microglia"
RESULTS = REPO / "eval" / "results"
HISTORY = RESULTS / "history"

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
AMBER = "#b7791f"
GRID = "#e2e8f0"

record = json.loads((RESULTS / "poc-replicate-aggregate-r314.json").read_text())
reading = record["reading"]
replicates = int(reading["replicates"])

ARMS = ["reference", "held", "memory"]


def pass4(arm: str, rep: int) -> float:
    doc = json.loads((HISTORY / f"r314-rep{rep}-arm-{arm}.json").read_text())
    return float(doc["metrics"]["pass4"])


fig, (left, right) = plt.subplots(1, 2, figsize=(13.8, 5.7), gridspec_kw={"width_ratios": [1, 1.25]})
fig.patch.set_facecolor("white")

# ---- left: aggregate bars with the individual draws --------------------------------
names = ["reference\n(no memory)", "held\n(fixed pack)", "memory\n(re-rank)"]
colors = ["#a0aec0", BLUE, AMBER]
for i, arm in enumerate(ARMS):
    draws = [pass4(arm, rep) for rep in range(1, replicates + 1)]
    mean = sum(draws) / len(draws)
    left.bar(i, mean, 0.52, color=colors[i], zorder=2, edgecolor="white", linewidth=0.6)
    label_y = max(mean, max(draws)) + 0.016
    left.text(i, label_y, f"{mean:.4f}".rstrip("0").rstrip("."), ha="center", fontsize=9.6, color=INK)
    for j, value in enumerate(draws):
        jitter = (j - (replicates - 1) / 2) * 0.09
        left.scatter([i + jitter], [value], s=22, color=INK, alpha=0.55, zorder=4, linewidths=0)
left.set_ylim(0.75, 1.02)
left.set_xlim(-0.55, 2.55)
left.set_xticks(range(len(ARMS)))
left.set_xticklabels(names, fontsize=9, color=INK)
left.set_ylabel("pass^4", fontsize=9, color=MUTED)
left.set_title("Four grids averaged per task: 0.875 / 0.9125 / 0.925", fontsize=11.5, color=INK,
               loc="left", pad=12)
left.text(0.02, 0.98, "bars = mean over R=4 · dots = each draw · digest 8d3ae4e3... · funnel 12 -> 12 -> 12",
          transform=left.transAxes, fontsize=8.2, color=MUTED, va="top")
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)

# ---- right: aggregate contrast with its interval and the single draws ---------------
keys = ["knowledge", "selection", "net"]
labels = ["knowledge\n(reference -> held)", "selection\n(held -> memory)", "net\n(reference -> memory)"]
ys = list(range(len(keys)))[::-1]
right.axhspan(-5, 5, color="#fefcbf", alpha=0.6, zorder=0)
right.axhline(5, color=AMBER, linestyle="--", linewidth=1.0, zorder=1)
right.axhline(-5, color=AMBER, linestyle="--", linewidth=1.0, zorder=1)
right.axhline(0, color="#cbd5e0", linewidth=1.0, zorder=1)
for y, key in zip(ys, keys):
    c = reading[key]
    color = RED if c["deltaPp"] < 0 else BLUE
    for j, entry in enumerate(c["perReplicate"]):
        jitter = (j - (len(c["perReplicate"]) - 1) / 2) * 0.1
        right.scatter([entry["deltaPp"]], [y + jitter], s=16, color=MUTED, alpha=0.7, zorder=2, marker="o",
                      linewidths=0)
    right.errorbar(c["deltaPp"], y,
                   xerr=[[c["deltaPp"] - c["ciLowPp"]], [c["ciHighPp"] - c["deltaPp"]]],
                   fmt="o", color=color, ecolor=color, elinewidth=1.8, capsize=4, markersize=7, zorder=3)
    right.text(max(c["ciHighPp"], max(p["deltaPp"] for p in c["perReplicate"])) + 0.8, y,
               f"{c['deltaPp']:+.2f}pp [{c['ciLowPp']:+.2f}, {c['ciHighPp']:+.2f}]  ·  "
               f"ratio {c['mdeRatio']:.2f} · gain {c['varianceGain']:.2f} · pairing {c['pairingGain']:.2f}\n"
               f"MDE {c['mdePp']:.2f} vs single {c['meanSingleMdePp']:.2f}pp",
               fontsize=7.6, color=INK, va="center", linespacing=1.35)
right.set_yticks(ys)
right.set_yticklabels(labels, fontsize=8.5, color=INK)
right.set_xlim(-22, 54)
right.set_ylim(-0.75, len(keys) - 0.15)
right.set_xlabel("pass^4 delta (pp): aggregate with 95% interval, grey dots = single draws", fontsize=8.8,
                 color=MUTED)
right.set_title("All three UNRESOLVED — MDE cut to 0.50-0.60x, still above the 5pp bar", fontsize=11.5,
                color=INK, loc="left", pad=12)
right.text(0.02, 0.04,
           "7,955 calls · $1.0129 (CNY 7.3) · 4 draws x 40 tasks · 5pp needs R around 9-16 grids",
           transform=right.transAxes, fontsize=8.0, color=MUTED)
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)

fig.tight_layout()
fig.savefig(OUT, dpi=150, facecolor="white")
print(f"wrote {OUT}")
