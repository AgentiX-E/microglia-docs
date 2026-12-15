#!/usr/bin/env python3
"""R326: the zero-call Gain/Regression projection, plotted from the committed artefact.

Left — per backbone, the Gain rate (control-fail games rescued by memory) and the Regression rate
        (control-win games broken by memory), each with its Wilson 95% interval. The denominators
        differ: pro wins only 16 control games, so its five regressions are 31.25%, a harm the
        averaged +37.96pp delta hides.
Right — recovery RR(k) of the anomaly runs inside the broken games. Flash recovers 8 of 13 within
        10 steps; pro recovers 0 of 4, evidence that its regressions are persistent failure loops.

Every number is read from poc-gain-regression-r326.json, which recomputes from the R324 audit. Zero
model calls, CNY 0 spent.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r326-gain-regression.png"
REPO = HERE.parent.parent / "microglia"
RECORD = json.loads((REPO / "eval" / "results" / "poc-gain-regression-r326.json").read_text())

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
GREY = "#a0aec0"
GRID = "#e2e8f0"

pairs = RECORD["pairs"]
models = [p["model"].replace("deepseek-", "") for p in pairs]
gain = [p["gain"]["ratePct"] for p in pairs]
reg = [p["regression"]["ratePct"] for p in pairs]
gain_lo = [p["gain"]["ratePct"] - p["gain"]["ciLowPct"] for p in pairs]
gain_hi = [p["gain"]["ciHighPct"] - p["gain"]["ratePct"] for p in pairs]
reg_lo = [p["regression"]["ratePct"] - p["regression"]["ciLowPct"] for p in pairs]
reg_hi = [p["regression"]["ciHighPct"] - p["regression"]["ratePct"] for p in pairs]

fig, (left, right) = plt.subplots(1, 2, figsize=(14.5, 6.2))
fig.suptitle(
    "R326 - zero-call Gain/Regression projection: what one averaged delta hides",
    fontsize=13,
    color=INK,
    fontweight="bold",
)

# Left: Gain vs Regression with Wilson intervals.
x = np.arange(len(models))
width = 0.34
b1 = left.bar(x - width / 2, gain, width, yerr=[gain_lo, gain_hi], capsize=5,
              color=BLUE, label="Gain (rescued / control-fail)", edgecolor=INK, linewidth=0.6)
b2 = left.bar(x + width / 2, reg, width, yerr=[reg_lo, reg_hi], capsize=5,
              color=RED, label="Regression (broken / control-win)", edgecolor=INK, linewidth=0.6)
left.set_xticks(x)
left.set_xticklabels(models, color=INK, fontsize=11)
left.set_ylabel("rate over eligible set (%)", color=INK)
left.set_ylim(0, 105)
left.set_title("Gain vs Regression (Wilson 95% intervals)", color=INK, fontsize=11)
for idx, pair in enumerate(pairs):
    for bar, val, denom in (
        (b1[idx], gain[idx], pair["gain"]["eligible"]),
        (b2[idx], reg[idx], pair["regression"]["eligible"]),
    ):
        left.text(bar.get_x() + bar.get_width() / 2, val + 3,
                  f"{val:.2f}%\n(n={denom})", ha="center", va="bottom", fontsize=8.5, color=INK)
left.grid(axis="y", color=GRID, linewidth=0.8)
left.set_axisbelow(True)
left.legend(loc="upper right", fontsize=8.5, frameon=False)
left.text(0.52, 0.72,
          "pro: 5 of only 16 control wins\nbroken -> 31.25% Regression,\nmasked by +37.96pp BENEFIT",
          transform=left.transAxes, fontsize=8.5, color=RED, va="top",
          bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor=GRID, alpha=0.9))

# Right: recovery RR(k) of the broken games.
ks = [e["k"] for e in pairs[0]["recovery"]["perK"]]
for pair, color in zip(pairs, (BLUE, RED)):
    rates = [e["ratePct"] for e in pair["recovery"]["perK"]]
    counts = [e["recovered"] for e in pair["recovery"]["perK"]]
    total = pair["recovery"]["anomalyEpisodes"]
    name = pair["model"].replace("deepseek-", "")
    right.plot(ks, rates, marker="o", color=color, linewidth=2,
               label=f"{name}  ({counts[-1]}/{total} @ k=10)")
    for k, rate in zip(ks, rates):
        right.annotate(f"{rate:.0f}%", (k, rate), textcoords="offset points", xytext=(0, 7),
                       ha="center", fontsize=8, color=color)
right.set_xticks(ks)
right.set_xlabel("k (steps to recover from an anomaly run)", color=INK)
right.set_ylabel("RR(k): recovered / anomaly runs (%)", color=INK)
right.set_ylim(0, 75)
right.set_title("Recovery of broken-game anomalies", color=INK, fontsize=11)
right.grid(color=GRID, linewidth=0.8)
right.set_axisbelow(True)
right.legend(loc="lower right", fontsize=9, frameon=False)
right.text(0.03, 0.90, "pro: 0 / 4 anomaly runs recovered\n(persistent failure loops)",
           transform=right.transAxes, fontsize=9, color=RED, va="top",
           bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor=GRID, alpha=0.9))

for ax in (left, right):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors=MUTED)

fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig(OUT, dpi=150, bbox_inches="tight", facecolor="white")
print(f"wrote {OUT}")
