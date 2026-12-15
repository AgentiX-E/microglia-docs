#!/usr/bin/env python3
"""R316: the public matrix - every certified reading on accuracy x cost, with its noise marked.

Left — accuracy (pass^4 for tau2 retail, EX for BIRD dev) against the USD bill of the run that
produced it: the three tau2 cross-fit arms (114 tasks) and the BIRD dev baseline/candidate arms
(800 questions). Harness and memory layer are open source (MIT); the backbone LLM is the closed
DeepSeek API.

Right — the six published contrasts with their 95% intervals, beside the +/-5pp resolution band and
each contrast's minimum detectable effect. The three tau2 contrasts are UNRESOLVED above 5pp; the
three BIRD contrasts are resolved nulls below 5pp; none is significant.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r316-public-matrix.png"
REPO = HERE.parent.parent / "microglia"
RESULTS = REPO / "eval" / "results"

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
AMBER = "#b7791f"
GREEN = "#2f855a"
GRID = "#e2e8f0"

record = json.loads((RESULTS / "poc-public-matrix-r316.json").read_text())
census = record["census"]
arms = record["arms"]
contrasts = record["contrasts"]

fig, (left, right) = plt.subplots(1, 2, figsize=(15.2, 6.0), gridspec_kw={"width_ratios": [1, 1.45]})
fig.patch.set_facecolor("white")

# ---- left: accuracy x cost ---------------------------------------------------------------
ARM_COLORS = {"reference": "#a0aec0", "held": BLUE, "memory": AMBER}
ARM_LABELS = {"reference": "no memory", "held": "held (fixed pack)", "memory": "memory (re-rank)"}
from matplotlib.lines import Line2D  # noqa: E402

handles = []
for row in arms:
    name = row["arm"]
    left.scatter(row["cost"]["usd"], row["accuracy"] * 100, s=74, color=ARM_COLORS.get(name, MUTED),
                 zorder=3, edgecolor="white", linewidth=1.0)
    handles.append(Line2D([], [], marker="o", linestyle="", markersize=7,
                          color=ARM_COLORS.get(name, MUTED),
                          label=f"tau2 {ARM_LABELS.get(name, name)} · {row['accuracy'] * 100:.2f}%"
                                f" · ${row['cost']['usd']:.2f}"))

bird = [row for row in contrasts if row["lane"] == "bird-dev"]
baseline = bird[0]["baselineAccuracy"] if bird else 0.0
bird_cost = bird[0]["cost"]["usd"] if bird else 0.0
left.scatter([bird_cost], [baseline * 100], s=90, marker="*", color=INK, zorder=4, linewidths=0)
handles.append(Line2D([], [], marker="*", linestyle="", markersize=9, color=INK,
                      label=f"BIRD dev none · {baseline * 100:.2f}% · ${bird_cost:.2f}"))
candidate_text = []
for index, row in enumerate(bird):
    x = bird_cost + (index - 1) * 0.022
    y = row["candidateAccuracy"] * 100
    left.scatter(x, y, s=58, marker="^", color=GREEN, zorder=4, edgecolor="white", linewidth=0.8)
    candidate_text.append(f"{row['candidateArm']} {y:.2f}%")
handles.append(Line2D([], [], marker="^", linestyle="", markersize=6, color=GREEN,
                      label="BIRD dev treatments · " + " / ".join(candidate_text)))
left.legend(handles=handles, loc="lower right", fontsize=6.9, frameon=False,
            handletextpad=0.4, borderaxespad=0.2, labelspacing=0.55)

left.set_xlabel("run bill (USD; paid dispatches already recorded)", fontsize=9, color=MUTED)
left.set_ylabel("accuracy (%)", fontsize=9, color=MUTED)
left.set_title("Accuracy x cost: 3 tau2 arms + 3 BIRD treatments", fontsize=11.5, color=INK,
               loc="left", pad=12)
left.set_xlim(0.28, 1.14)
left.set_ylim(57, 78)
left.text(0.02, 0.98,
          "open-source harness (MIT) + cortex memory · closed-source DeepSeek API backbone\n"
          f"{census['cost']['calls']:,} calls · ${census['cost']['usd']:.4f} ≈ CNY {census['cost']['cny']:.2f}",
          transform=left.transAxes, fontsize=8.2, color=MUTED, va="top", linespacing=1.4)
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(color=GRID, linewidth=0.8, zorder=0)

# ---- right: contrasts, intervals, MDE and noise ------------------------------------------
order = [
    ("tau2-crossfit/knowledge", "tau2 knowledge"),
    ("tau2-crossfit/selection", "tau2 selection"),
    ("tau2-crossfit/net", "tau2 net"),
    ("bird-dev/full-vs-none", "BIRD full"),
    ("bird-dev/full-one-vs-none", "BIRD full-one"),
    ("bird-dev/full-declarative-vs-none", "BIRD full-decl"),
]
by_id = {row["id"]: row for row in contrasts}
NOISE_COLOR = {"unresolved": AMBER, "resolved-null": BLUE, "significant": RED}
ys = list(range(len(order)))[::-1]

right.axvspan(-5, 5, color="#fefcbf", alpha=0.65, zorder=0)
for x in (-5, 5):
    right.axvline(x, color=AMBER, linestyle="--", linewidth=1.0, zorder=1)
right.axvline(0, color="#a0aec0", linewidth=1.0, zorder=1)

for y, (cid, label) in zip(ys, order):
    row = by_id[cid]
    color = NOISE_COLOR[row["noise"]["state"]]
    right.errorbar(row["deltaPp"], y,
                   xerr=[[row["deltaPp"] - row["ciLowPp"]], [row["ciHighPp"] - row["deltaPp"]]],
                   fmt="o", color=color, ecolor=color, elinewidth=1.8, capsize=4,
                   markersize=7, zorder=3)
    # MDE whisker beneath the row: the interval the sample could resolve at 80% power.
    mde = row["mdePp"]
    right.plot([row["deltaPp"] - mde, row["deltaPp"] + mde], [y - 0.26, y - 0.26],
               color="#cbd5e0", linewidth=1.4, solid_capstyle="butt", zorder=2)
    right.text(max(row["ciHighPp"], row["deltaPp"] - mde) + 0.6, y,
               f"{row['deltaPp']:+.2f}pp [{row['ciLowPp']:+.2f}, {row['ciHighPp']:+.2f}]  "
               f"p={row['p']:.4f}  MDE {mde:.2f}pp\n{row['verdict']} · {row['noise']['state']}",
               fontsize=7.2, color=INK, va="center", linespacing=1.35)

right.set_yticks(ys)
right.set_yticklabels([label for _, label in order], fontsize=8.8, color=INK)
right.set_xlim(-9, 43)
right.set_ylim(-0.7, 5.7)
right.set_xlabel("delta (percentage points)", fontsize=9, color=MUTED)
right.set_title("6 contrasts: band = ±5pp, grey bar = MDE, 0 significant / 3 unresolved / 3 resolved-null",
                fontsize=10.8, color=INK, loc="left", pad=12)
right.text(0.02, 0.98,
           f"QCRI {census['qcri']['complete']}/{census['qcri']['rows']} rows · "
           f"{census['decisive']}/{census['dimensions']} decisive dims · {census['gaps']} gaps",
           transform=right.transAxes, fontsize=8.2, color=MUTED, va="top")
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)

fig.tight_layout()
fig.savefig(OUT, dpi=170)
print(OUT)
