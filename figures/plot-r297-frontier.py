#!/usr/bin/env python3
"""R297 frontier: published memory systems on LoCoMo, accuracy against retrieved context, by licence.

The R293 version of this plot carried numbers but not the thing a reader needs to place them: who can
actually run each system. A leaderboard that mixes a closed hosted service with an Apache-2.0 repository
is comparing a price with a proof. Markers now carry that distinction, and the caption says where each
classification comes from, because a licence claim is as checkable as a score.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent

# (label, tokens per query in thousands, LoCoMo overall accuracy %, licence class)
POINTS = [
    ("Mem0", 1.0, 64.2, "both"),
    ("Zep", 1.4, 85.2, "both"),
    ("EverMemOS", 2.2, 93.1, "open"),
    ("MemOS", 2.4, 80.8, "open"),
    ("MemU", 4.0, 66.4, "open"),
    ("MemoryOS", 5.6, 59.9, "open"),
]

STYLE = {
    "open": dict(marker="o", color="#1f4e79", label="open source, self-hostable"),
    "both": dict(marker="^", color="#7a5195", label="open core + hosted cloud"),
    "closed": dict(marker="s", color="#c0392b", label="closed cloud service"),
}

fig, ax = plt.subplots(figsize=(10.6, 6.4))

ax.axvspan(0.6, 1.35, color="#eaf0f4", zorder=0)
ax.text(
    0.98,
    95.4,
    "microglia\ncost band",
    fontsize=8,
    color="#33607d",
    rotation=90,
    ha="center",
    va="top",
)
ax.annotate(
    "microglia has no recall score by design: it is a gate layer\n"
    "above a host's memory, 0 model calls and ¥0, and its\n"
    "contribution is the net gain it adds against memory-off.",
    xy=(1.34, 78),
    xytext=(2.7, 88.5),
    fontsize=8.5,
    color="#33607d",
    ha="left",
    va="top",
    arrowprops=dict(arrowstyle="-", color="#8aa8bd", linewidth=0.9, shrinkA=2, shrinkB=2),
)

for label, tokens, accuracy, licence in POINTS:
    style = STYLE[licence]
    ax.scatter(tokens, accuracy, s=90, zorder=3, edgecolor="white", linewidth=1.2, **style)
    ax.annotate(
        label,
        (tokens, accuracy),
        textcoords="offset points",
        xytext=(8, 5),
        fontsize=9.5,
        color="#222222",
    )

ax.set_xlabel("retrieved context per query (thousands of tokens, LoCoMo)", fontsize=10)
ax.set_ylabel("LoCoMo overall accuracy (%)", fontsize=10)
ax.set_title(
    "Published memory systems: accuracy against context cost, marked by who can run them",
    fontsize=11.5,
    loc="left",
)
ax.set_xlim(0.6, 6.2)
ax.set_ylim(55, 97)
ax.grid(color="#e8e8e8", linewidth=0.8)
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)

handles = [
    Line2D([], [], linestyle="", markersize=8, **{k: v for k, v in STYLE[key].items() if k != "label"}, label=STYLE[key]["label"])
    for key in ("open", "both", "closed")
]
handles.append(Line2D([], [], linestyle="", marker="o", color="#b0b0b0", markersize=8, label="no system in this class reports a LoCoMo score"))
ax.legend(handles=handles, fontsize=8.5, frameon=False, loc="lower right")

fig.text(
    0.01,
    0.015,
    "Licences checked at source: EverMemOS Apache-2.0 (EverMind-AI/EverMemOS); MemOS, MemU, MemoryOS open repositories; "
    "Mem0 and Zep publish an open core and a hosted service.\n"
    "LongMemEval-S has one public reading in this set (EverMemOS 91.7%), so it is not plotted: a one-point leaderboard is a claim, not a comparison.",
    fontsize=7.4,
    color="#555555",
)

fig.tight_layout(rect=(0, 0.07, 1, 1))
out = HERE / "r297-frontier.png"
fig.savefig(out, dpi=150)
print(f"wrote {out}")
