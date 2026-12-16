#!/usr/bin/env python3
"""R328: zero-call no-op stall mechanics of memory harm and gain, from the committed artefact.

Left  — mean terminal no-op run per outcome class, treatment vs control, for each backbone. A
        terminal run is the trailing streak of refused actions a game never escaped; the pro
        regression arm's 25.6-step terminal stall against the control's 0.0 is the signal.
Right — induced-regression and broken-gain rates at K=10 with Wilson 95% intervals. Induced =
        treatment stalled but control did not (memory + harm co-occur); broken = control stalled
        but treatment did not (memory + gain co-occur). Both are over the eligible outcome set.

Every number is read from poc-stall-mechanics-r328.json, which recomputes byte-for-byte from the
archived ALFWorld audit. Zero model calls, CNY 0 spent.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r328-stall-mechanics.png"
REPO = HERE.parent.parent / "microglia"
RECORD = json.loads((REPO / "eval" / "results" / "poc-stall-mechanics-r328.json").read_text())

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
GREEN = "#2f855a"
AMBER = "#c05621"
GRID = "#e2e8f0"

models = RECORD["models"]
K = 10
classes = ["gain", "regression", "bothWin", "bothLose"]
class_label = {"gain": "Gain\n(saved)", "regression": "Regression\n(broken)",
               "bothWin": "Both win", "bothLose": "Both lose"}

fig, (left, right) = plt.subplots(1, 2, figsize=(15, 6.4))
fig.suptitle(
    "R328 - zero-call stall mechanics: memory harm is a terminal no-op loop, the mirror of gain",
    fontsize=13, color=INK, fontweight="bold",
)

# Left: mean terminal no-op run by class, treatment vs control, grouped per model.
n_groups = len(models) * len(classes)
x = np.arange(n_groups)
width = 0.36
treat_vals, ctrl_vals, labels = [], [], []
tick_positions = []
for mi, model in enumerate(models):
    for ci, key in enumerate(classes):
        cls = next((c for c in model["classes"] if c["key"] == key), None)
        treat_vals.append(cls["treatment"]["meanTerminalRun"] if cls else 0)
        ctrl_vals.append(cls["control"]["meanTerminalRun"] if cls else 0)
        labels.append(f"{model['model'].replace('deepseek-', '')}\n{class_label[key]}")
        tick_positions.append(mi * (len(classes) + 1) + ci)
x = np.array(tick_positions, dtype=float)
left.bar(x - width / 2, treat_vals, width, color=BLUE, label="Memory (treatment)", zorder=3)
left.bar(x + width / 2, ctrl_vals, width, color=AMBER, label="No memory (control)", zorder=3)
left.set_xticks(x)
left.set_xticklabels(labels, fontsize=8, color=INK)
left.set_ylabel("mean terminal no-op run (steps)", fontsize=10, color=INK)
left.set_title("Terminal stall by outcome class", fontsize=11, color=INK, fontweight="bold")
left.grid(axis="y", color=GRID, zorder=0)
left.legend(fontsize=8.5, loc="upper left")

# Right: induced regression vs broken gain at K=10 with Wilson intervals.
right_mech = RECORD["overall"]
m = next((row for row in right_mech if row["threshold"] == K), right_mech[-1])
cats = ["Induced regression\n(memory + harm)", "Broken gain\n(memory + benefit)"]
rates = [m["inducedRegression"]["ratePct"], m["brokenGain"]["ratePct"]]
los = [m["inducedRegression"]["ciLowPct"], m["brokenGain"]["ciLowPct"]]
his = [m["inducedRegression"]["ciHighPct"], m["brokenGain"]["ciHighPct"]]
counts = [(m["inducedRegression"]["count"], m["inducedRegression"]["eligible"]),
          (m["brokenGain"]["count"], m["brokenGain"]["eligible"])]
cols = [RED, GREEN]
for i in range(2):
    err = [[rates[i] - los[i]], [his[i] - rates[i]]]
    right.bar(i, rates[i], color=cols[i], width=0.5, alpha=0.85, zorder=3)
    right.errorbar(i, rates[i], yerr=err, fmt="none", ecolor=INK, capsize=8, elinewidth=1.6, zorder=4)
    right.text(i, his[i] + 2.5, f"{rates[i]:.2f}%  ({counts[i][0]}/{counts[i][1]})\n[{los[i]:.2f}, {his[i]:.2f}]",
               ha="center", va="bottom", fontsize=9.5, color=cols[i], fontweight="bold")
right.set_xticks([0, 1])
right.set_xticklabels(cats, fontsize=9.5, color=INK)
right.set_ylabel(f"share of eligible games at K={K} (%)", fontsize=10, color=INK)
right.set_ylim(0, 78)
right.set_title(f"Stall shift at K={K} (Wilson 95%)", fontsize=11, color=INK, fontweight="bold")
right.grid(axis="y", color=GRID, zorder=0)

fig.text(0.5, 0.015,
         "Descriptive co-occurrence over archived temperature-zero runs; no counterfactual replay, no model calls, no rank claimed.",
         ha="center", fontsize=8.5, color=MUTED, style="italic")
fig.tight_layout(rect=(0, 0.035, 1, 0.94))
fig.savefig(OUT, dpi=170, bbox_inches="tight")
print(f"wrote {OUT}")
