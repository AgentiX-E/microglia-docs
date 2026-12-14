#!/usr/bin/env python3
"""R312: three identical draws at temperature 0 — the lane's run-to-run noise floor.

Left — pass^4 of the three arms across the three replicates (dispatch 49289342635). Every memory arm
restored the same committed digest (8d3ae4e3..., 12 items, zero distillation); the memory-free
reference arm still moved 0.850 -> 0.800 -> 0.875, i.e. 9 of 40 tasks split across three identical
draws.

Right — the three pairwise reference deltas with their 95% intervals against the 5pp revert bar. The
max |delta| is 7.50pp and the MDE is 15.7-19.8pp, so no single 40-task dispatch can grade HARM or
BENEFIT; the noise-floor record (poc-noise-floor.json) is what carries the floor beside every reading.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r312-noise-floor.png"
REPO = HERE.parent.parent / "microglia"
RESULTS = REPO / "eval" / "results"

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
AMBER = "#b7791f"
GRID = "#e2e8f0"

floor = json.loads((RESULTS / "poc-noise-floor.json").read_text())["reading"]
reading = floor["reading"] if "reading" in floor else floor


def arm_pass4(rep: int, arm: str) -> float:
    doc = json.loads((RESULTS / "history" / f"r312-rep{rep}-arm-{arm}.json").read_text())
    return float(doc["metrics"]["pass4"])


fig, (left, right) = plt.subplots(1, 2, figsize=(13.6, 5.6), gridspec_kw={"width_ratios": [1, 1.15]})
fig.patch.set_facecolor("white")

# ---- left: pass^4 by arm and replicate -------------------------------------------
arms = ["reference", "held", "memory"]
names = ["reference\n(no memory)", "held\n(fixed pack)", "memory\n(re-rank)"]
colors = ["#a0aec0", BLUE, AMBER]
w = 0.24
for i, arm in enumerate(arms):
    for j, rep in enumerate((1, 2, 3)):
        value = arm_pass4(rep, arm)
        xpos = i + (j - 1) * w
        left.bar(xpos, value, w, color=colors[i], alpha=0.55 + 0.15 * j, zorder=2,
                 edgecolor="white", linewidth=0.4)
        left.text(xpos, value + 0.012, f"{value:.3f}", ha="center", fontsize=7.2, color=INK, rotation=90,
                  va="bottom")
left.set_ylim(0, 1.12)
left.set_xticks(range(len(arms)))
left.set_xticklabels(names, fontsize=9, color=INK)
left.set_ylabel("pass^4", fontsize=9, color=MUTED)
left.set_title("3 identical draws at T=0: reference 0.850 / 0.800 / 0.875", fontsize=11.5, color=INK,
               loc="left", pad=12)
left.text(0.02, 0.98, "9 of 40 tasks split across the three draws", transform=left.transAxes,
          fontsize=8.6, color=MUTED, va="top")
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)

# ---- right: pairwise reference deltas with intervals -----------------------------
pairs = reading["pairs"]
labels = [f"{p['first'].replace('replicate-', 'R')} vs {p['second'].replace('replicate-', 'R')}" for p in pairs]
ys = list(range(len(pairs)))[::-1]
right.axhspan(-5, 5, color="#fefcbf", alpha=0.6, zorder=0)
right.axhline(5, color=AMBER, linestyle="--", linewidth=1.0, zorder=1)
right.axhline(-5, color=AMBER, linestyle="--", linewidth=1.0, zorder=1)
right.axhline(0, color="#cbd5e0", linewidth=1.0, zorder=1)
for y, pair in zip(ys, pairs):
    color = RED if pair["deltaPp"] < 0 else BLUE
    right.errorbar(pair["deltaPp"], y,
                   xerr=[[pair["deltaPp"] - pair["ciLowPp"]], [pair["ciHighPp"] - pair["deltaPp"]]],
                   fmt="o", color=color, ecolor=color, elinewidth=1.6, capsize=4, markersize=6, zorder=3)
    right.text(pair["ciHighPp"] + 0.8, y + 0.18,
               f"{pair['deltaPp']:+.2f}pp  ·  {pair['flips']}/40 flipped  ·  MDE {pair['detectablePp']:.1f}pp",
               fontsize=8.1, color=INK, va="center")
right.set_yticks(ys)
right.set_yticklabels(labels, fontsize=8.8, color=INK)
right.set_xlim(-26, 30)
right.set_ylim(-0.75, len(pairs) - 0.15)
right.set_xlabel("reference pass^4 delta (pp) with 95% interval", fontsize=9, color=MUTED)
right.set_title("Max |delta| 7.50pp, mean 5.00pp — the 5pp bar sits inside the floor", fontsize=11.5,
                color=INK, loc="left", pad=12)
right.text(0.02, 0.04,
           f"majority pass {reading['majorityPassRate'] * 100:.1f}%  ·  31 unanimous / 9 split  ·  $0.7725 (¥5.5), 5,889 calls",
           transform=right.transAxes, fontsize=8.2, color=MUTED)
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)

fig.tight_layout()
fig.savefig(OUT, dpi=150, facecolor="white")
print(f"wrote {OUT}")
