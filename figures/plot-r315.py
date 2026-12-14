#!/usr/bin/env python3
"""R315: pooling the two split directions of tau2 retail into one 114-task cross-fit.

Left — pass^4 of the three arms pooled over 114/114 tasks (bars), with the official fold (40 tasks)
and the reversed official-swapped fold (74 tasks) as dots. Every task is answered once by a store
that never trained on it, at four trials (the board's pass^4 scale).

Right — the pooled knowledge / selection / net contrasts with their task-clustered 95% intervals,
beside the two folds' own deltas. The pooled MDE is 10.13 / 10.71 / 12.04pp (predicted 8-13pp) and
every contrast stays UNRESOLVED; the folds disagree in sign on knowledge and net.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r315-crossfit.png"
REPO = HERE.parent.parent / "microglia"
RESULTS = REPO / "eval" / "results"
HISTORY = RESULTS / "history"

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
AMBER = "#b7791f"
GRID = "#e2e8f0"

record = json.loads((RESULTS / "poc-crossfit-arms-r315.json").read_text())
reading = record["reading"]
folds = {fold["label"]: fold for fold in reading["folds"]}

ARMS = ["reference", "held", "memory"]
ARM_FILES = {"reference": "reference", "held": "held", "memory": "memory"}


def pass4(prefix: str, arm: str) -> float:
    doc = json.loads((HISTORY / f"{prefix}-arm-{ARM_FILES[arm]}.json").read_text())
    return float(doc["metrics"]["pass4"])


fig, (left, right) = plt.subplots(1, 2, figsize=(13.8, 5.8), gridspec_kw={"width_ratios": [1, 1.3]})
fig.patch.set_facecolor("white")

# ---- left: pooled pass^4 with the two folds as dots ---------------------------------
names = ["reference\n(no memory)", "held\n(fixed pack)", "memory\n(re-rank)"]
colors = ["#a0aec0", BLUE, AMBER]
pooled = [pass4("r315-official", arm) * 40 / 114 + pass4("r315-swapped", arm) * 74 / 114
          for arm in ARMS]
for i, arm in enumerate(ARMS):
    official = pass4("r315-official", arm)
    swapped = pass4("r315-swapped", arm)
    value = pooled[i]
    left.bar(i, value, 0.52, color=colors[i], zorder=2, edgecolor="white", linewidth=0.6)
    left.text(i, max(value, official, swapped) + 0.018, f"{value:.4f}".rstrip("0").rstrip("."),
              ha="center", fontsize=9.6, color=INK)
    for j, fv in enumerate((official, swapped)):
        jitter = (j - 0.5) * 0.14
        left.scatter([i + jitter], [fv], s=26, color=INK, alpha=0.6, zorder=4, linewidths=0)
left.set_ylim(0.55, 0.86)
left.set_xlim(-0.55, 2.55)
left.set_xticks(range(len(ARMS)))
left.set_xticklabels(names, fontsize=9, color=INK)
left.set_ylabel("pass^4", fontsize=9, color=MUTED)
left.set_title("114-task cross-fit pooled pass^4: 0.693 / 0.737 / 0.746", fontsize=11.5, color=INK,
               loc="left", pad=12)
left.text(0.02, 0.98,
          "bars = 114/114 pooled · dots = official (40) & swapped (74) · 4 trials · cortex layer",
          transform=left.transAxes, fontsize=8.2, color=MUTED, va="top")
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)

# ---- right: pooled contrasts with intervals, and the folds' own deltas ----------------
keys = ["knowledge", "selection", "net"]
labels = ["knowledge\n(reference -> held)", "selection\n(held -> memory)", "net\n(reference -> memory)"]
ys = list(range(len(keys)))[::-1]
right.axhspan(-5, 5, color="#fefcbf", alpha=0.6, zorder=0)
right.axhline(5, color=AMBER, linestyle="--", linewidth=1.0, zorder=1)
right.axhline(-5, color=AMBER, linestyle="--", linewidth=1.0, zorder=1)
right.axhline(0, color="#cbd5e0", linewidth=1.0, zorder=1)
fold_order = ["official", "swapped"]
fold_markers = ["o", "s"]
fold_colors = [MUTED, "#4a5568"]
for y, key in zip(ys, keys):
    c = reading[key]
    color = RED if c["deltaPp"] < 0 else BLUE
    for j, label in enumerate(fold_order):
        f = folds[label][key]
        jitter = (j - 0.5) * 0.11
        right.scatter([f["deltaPp"]], [y + jitter], s=26, color=fold_colors[j], alpha=0.75, zorder=2,
                      marker=fold_markers[j], linewidths=0)
    right.errorbar(c["deltaPp"], y,
                   xerr=[[c["deltaPp"] - c["ciLowPp"]], [c["ciHighPp"] - c["deltaPp"]]],
                   fmt="o", color=color, ecolor=color, elinewidth=1.8, capsize=4, markersize=7, zorder=3)
    agree = reading["agreeInSign"][key]
    right.text(max(c["ciHighPp"], max(folds[f][key]["deltaPp"] for f in fold_order)) + 1.2, y,
               f"{c['deltaPp']:+.2f}pp [{c['ciLowPp']:+.2f}, {c['ciHighPp']:+.2f}]  ·  p={c['p']:.4f}  ·  "
               f"MDE {c['detectablePp']:.2f}pp\n"
               f"verdict {c['verdict']['state']} · folds agree in sign: {'yes' if agree else 'no'}",
               fontsize=7.6, color=INK, va="center", linespacing=1.35)
right.set_yticks(ys)
right.set_yticklabels(labels, fontsize=9, color=INK)
right.set_xlim(-18, 44)
right.set_ylim(-0.55, 2.55)
right.set_xlabel("delta (pass^4 percentage points)", fontsize=9, color=MUTED)
right.set_title("Pooled contrasts stay UNRESOLVED (band = ±5pp)", fontsize=11.5, color=INK,
                loc="left", pad=12)
right.text(0.02, 0.98,
           "circle = pooled 95% CI · dots = official and swapped folds · 22,647 calls · $3.0985 ≈ ¥22.3",
           transform=right.transAxes, fontsize=8.2, color=MUTED, va="top")
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)

fig.tight_layout()
fig.savefig(OUT, dpi=170)
print(OUT)
