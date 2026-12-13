#!/usr/bin/env python3
"""R301b: what the twenty-fifth gate actually withholds, and what each arm buys.

Left: over ten certified cases handing the gate 90 candidates, the shipped gate withholds 77, a budget-only
gate withholds 63, and a gate with no thresholds withholds 0. The 14 between the first two are the value
signals' share — the number that used to be an adjective.

Middle: the same thing case by case, because an aggregate can hide a gate that withholds everything on two
cases and nothing on the rest. Each row is a certified case, each column an arm, each square the candidates
that arm withheld; the nesting full >= blind >= floor is visible as squares only ever appearing leftward.

Right: the replay's own growth. Twenty-one gates, 266 cases, and cases per gate between 11 and 13 the whole
way — the readback got wider by adding gates, not by inflating the ones it had.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SDK = REPO / "microglia" if (REPO / "microglia").exists() else REPO
MANIFEST = json.loads((SDK / "eval" / "manifests" / "proposer-gate.json").read_text())
REPLAY = json.loads((SDK / "eval" / "results" / "negative-effect-replay.json").read_text())

INK = "#22262b"
MUTED = "#8a8f98"
HARM = "#b4483c"
HELP = "#2f6f9f"
PALE = "#c9ccd2"
WASH = "#e8e6e0"

ARMS = ("full", "blind", "floor")
CASES = MANIFEST["cases"]
TOTAL = sum(c["expected"]["candidates"] for c in CASES)
WITHHELD = {arm: sum(c["expected"]["arms"][arm]["withheld"] for c in CASES) for arm in ARMS}


def tidy(ax) -> None:
    ax.tick_params(colors=MUTED, labelsize=8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(PALE)
    ax.spines["bottom"].set_color(PALE)


fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.4), gridspec_kw={"width_ratios": [0.95, 1.35, 1.0]})

# Left: the three arms, as the candidates each withholds.
ax = axes[0]
labels = ["full\n(all five signals)", "blind\n(cost only)", "floor\n(no threshold)"]
values = [WITHHELD[arm] for arm in ARMS]
colours = [INK, HELP, PALE]
bars = ax.bar(labels, values, color=colours, width=0.6)
for bar, value in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width() / 2, value / 2 if value > 12 else value + 1.6, str(value),
            ha="center", va="center" if value > 12 else "bottom", fontsize=9,
            color="white" if value > 12 else INK)
ax.axhline(TOTAL, color=PALE, linewidth=0.9, linestyle=(0, (3, 2)))
ax.text(2.42, TOTAL + 1.2, f"{TOTAL} candidates", fontsize=6.8, color=MUTED, ha="right")
ax.annotate("", xy=(0.42, WITHHELD["full"]), xytext=(0.42, WITHHELD["blind"]),
            arrowprops=dict(arrowstyle="<->", color=HARM, linewidth=0.9))
ax.text(0.5, WITHHELD["full"] + 3.0, f"{WITHHELD['full'] - WITHHELD['blind']} candidates =", fontsize=6.8,
        color=HARM, ha="left")
ax.text(0.5, WITHHELD["full"] - 6.0, "the value signals' share", fontsize=6.8, color=HARM, ha="left")
ax.set_ylim(0, TOTAL + 10)
ax.set_ylabel("candidates withheld", color=MUTED, fontsize=8)
ax.set_title("What each arm withholds, over 10 cases", fontsize=9, color=INK, loc="left")
tidy(ax)

# Middle: case by case, so an average cannot hide a gate that only fires twice.
ax = axes[1]
ids = [c["id"] for c in CASES]
for column, arm in enumerate(ARMS):
    for row, case in enumerate(CASES):
        reading = case["expected"]["arms"][arm]
        candidates = case["expected"]["candidates"]
        share = reading["withheld"] / candidates if candidates else 0.0
        colour = INK if share == 1 else (HELP if reading["withheld"] > 0 else WASH)
        ax.add_patch(plt.Rectangle((column - 0.42, row - 0.42), 0.84, 0.84,
                                   facecolor=colour, edgecolor="white", linewidth=0.8))
        if reading["withheld"] > 0:
            ax.text(column, row, str(reading["withheld"]), ha="center", va="center", fontsize=6.4,
                    color="white" if share == 1 else INK)
ax.set_xlim(-0.6, 2.6)
ax.set_ylim(-0.6, len(CASES) - 0.4)
ax.set_xticks(range(len(ARMS)), [f"`{arm}`" for arm in ARMS], fontsize=7.5)
ax.set_yticks(range(len(CASES)), [f"{i} · {c['expected']['candidates']} cand" for i, c in zip(ids, CASES)],
              fontsize=6.6)
ax.invert_yaxis()
for side in ("top", "right", "left", "bottom"):
    ax.spines[side].set_visible(False)
ax.tick_params(colors=MUTED, length=0)
ax.set_title("Case by case: squares only ever appear leftward (nesting)", fontsize=9, color=INK, loc="left")

# Right: the replay's growth — gates added, not cases inflated.
ax = axes[2]
history = [("R285", 13, 170), ("R286", 14, 186), ("R287", 15, 198), ("R288", 16, 212), ("R289", 17, 225),
           ("R290", 18, 237), ("R291", 19, 247), ("R292", 20, 255), ("R301b", 21, 266)]
gates = [row[1] for row in history]
cases = [row[2] for row in history]
ax.plot(gates, cases, marker="o", markersize=4, color=INK, linewidth=1.2)
ax.plot([gates[-1]], [cases[-1]], marker="o", markersize=7, color=HARM)
ax.annotate(f"21 gates, {cases[-1]} cases\n{cases[-1] / gates[-1]:.1f} per gate",
            xy=(gates[-1], cases[-1]), xytext=(13.3, 246), fontsize=6.8, color=HARM,
            arrowprops=dict(arrowstyle="-", color=PALE, linewidth=0.8))
ax.set_ylim(160, 290)
ax.set_xlabel("gates in the replay", color=MUTED, fontsize=8)
ax.set_ylabel("certified cases", color=MUTED, fontsize=8)
ax.set_title("Wider by adding gates, not by inflating cases", fontsize=9, color=INK, loc="left")
tidy(ax)

fig.suptitle(
    f"R301b — the gate withholds {WITHHELD['full']} of {TOTAL} candidates; cost alone would withhold {WITHHELD['blind']}",
    fontsize=10,
    color=INK,
    x=0.008,
    ha="left",
    y=0.985,
)
fig.tight_layout(rect=(0, 0.02, 1, 0.94))
fig.savefig(HERE / "r301b-arm-matrix.png", dpi=200)
print("wrote", HERE / "r301b-arm-matrix.png")
