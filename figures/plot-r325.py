#!/usr/bin/env python3
"""R325: the zero-call ALFWorld submission package on the accuracy x cost plane.

Left — our four audited arms: success@1 against the arm's own audited cost per game (CNY, log axis).
        Marker shape separates the control from the memory-pack arm; colour separates backbones.
Right — reported ALFWorld success rates from competitor papers and aggregators, coloured by product
        type. Costs are not disclosed by those sources, so they are labelled n/d rather than invented.
        The rows use different harnesses, models and reporting rules: they are a landscape, not a
        like-for-like leaderboard, and no rank is claimed from them.

Every number on the left is re-derived from the committed R325 package, which itself recomputes from
the R324 public matrix and the per-game audit. Zero model calls, CNY 0 spent.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r325-submission-accuracy-cost.png"
REPO = HERE.parent.parent / "microglia"
PACKAGE = json.loads((REPO / "eval" / "results" / "poc-alfworld-submission-r325.json").read_text())

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
GREEN = "#2f855a"
ORANGE = "#b7791f"
GREY = "#a0aec0"
GRID = "#e2e8f0"

COLORS = {
    "open-source harness + closed API": BLUE,
    "closed-source cloud": RED,
    "open-weight": GREEN,
    "open-source": ORANGE,
}

fig, (left, right) = plt.subplots(1, 2, figsize=(15.5, 6.6))
fig.suptitle(
    "R325 - ALFWorld zero-call submission package: verified accuracy x cost vs a reported landscape",
    fontsize=13,
    color=INK,
    fontweight="bold",
)

# Left: our audited arms, priced per game from their own bills.
for arm in PACKAGE["arms"]:
    cost = arm["cost"]["cnyPerGame"]
    rate = arm["successRatePct"]
    is_pack = arm["arm"] == "always-in@kind+anyline"
    color = RED if arm["model"] == "deepseek-v4-pro" else BLUE
    marker = "o" if is_pack else "s"
    label = f'{arm["model"]} / {"pack" if is_pack else "control"}'
    left.scatter(cost, rate, s=135, marker=marker, color=color, edgecolor="white", linewidth=1, zorder=3)
    left.annotate(
        f'{label}\n{rate:.2f}%  CNY {cost:.4f}/game',
        (cost, rate),
        xytext=(7, 6) if is_pack else ((7, -18) if arm["model"] == "deepseek-flash" else (-118, 10)),
        textcoords="offset points",
        fontsize=9,
        color=INK,
    )
left.set_xscale("log")
left.set_xlabel("audited cost per game (CNY, log scale)")
left.set_ylabel("success@1 (%)")
left.set_title("Our four audited arms (274 games each, QCRI 9/9)", fontsize=11, color=INK)
left.grid(True, color=GRID, linewidth=0.8)
left.set_axisbelow(True)
left.set_ylim(0, 108)
left.set_xlim(0.0035, 0.12)
left.plot([], [], "o", color=GREY, label="memory pack")
left.plot([], [], "s", color=GREY, label="control")
left.plot([], [], "o", color=BLUE, label="deepseek-flash")
left.plot([], [], "o", color=RED, label="deepseek-v4-pro")
left.legend(loc="center left", fontsize=8, frameon=True)

# Right: landscape rows with reported rates; cost is explicitly not disclosed.
landscape = [
    ("Procedural Graph (Gemini 3.1 Pro)", 100.0, "closed-source cloud", "aggregator"),
    ("SkillZip (Gemini 3 Pro)", 99.1, "closed-source cloud", "aggregator"),
    ("WikiTrace (deepseek-v4-flash)", 98.8, "open-source", "2611.14320"),
    ("RSIPO (Qwen2.5-7B)", 98.6, "open-weight", "aggregator"),
    ("Anti-Persistence (Qwen3-Coder-Next)", 96.0, "open-source", "2610.27406"),
    ("microglia flash pack (DeepSeek API)", 96.35, "open-source harness + closed API", "R325"),
    ("MemArbiter (open-weight)", 92.5, "open-weight", "2608.02113"),
    ("MemHarness (Qwen2.5-7B)", 85.2, "open-source", "2607.28272"),
    ("microglia pro pack (DeepSeek API)", 43.80, "open-source harness + closed API", "R325"),
]
landscape.sort(key=lambda row: row[1])
names = [row[0] for row in landscape]
rates = [row[1] for row in landscape]
colors = [COLORS[row[2]] for row in landscape]
y = range(len(names))
right.barh(list(y), rates, color=colors, height=0.62)
right.set_yticks(list(y))
right.set_yticklabels(names, fontsize=8.5)
for idx, row in enumerate(landscape):
    right.text(row[1] + 0.8, idx, f"{row[1]:.1f}%  cost n/d  [{row[3]}]", va="center", fontsize=8, color=INK)
right.set_xlabel("reported success rate (%)")
right.set_title("Reported ALFWorld landscape - different harnesses, no rank claimed", fontsize=11, color=INK)
right.set_xlim(0, 132)
right.grid(axis="x", color=GRID, linewidth=0.8)
right.set_axisbelow(True)

fig.text(
    0.012,
    0.015,
    "Left: CNY per game = the audited arm bill / 274 games (flash pack CNY 0.0055; pro pack CNY 0.0469). "
    "Right: competitor rates are paper/aggregator reports with undisclosed costs and different harnesses; "
    "the two panels must not be merged into one leaderboard.",
    fontsize=8.2,
    color=MUTED,
)
fig.tight_layout(rect=(0, 0.045, 1, 0.94))
fig.savefig(OUT, dpi=170, bbox_inches="tight")
print(OUT)
