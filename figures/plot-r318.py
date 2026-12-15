#!/usr/bin/env python3
"""R318: gate two - the backflow admission gate over 32 candidates (16 clean + 16 probes).

Left — where the 32 candidates landed: 16 clean rows from the R300 run admitted, 16 injected probes
intercepted, with the count per ladder rung (holdout-leak 4, eval-contamination 4, lineage-broken 2,
oracle-failed 2, empty-patch-passes 2, duplicate 2) and the interception rate 0.5000 with its Wilson
95% interval [0.3363, 0.6637].

Right — the strict six-rung ladder in priority order: contamination reasons outrank case-quality
reasons, and the first rung that fires is the reason recorded. The gate reads no labels; the command
asserts every verdict against the registered expectation (dirty 16/16 intercepted, clean 16/16
admitted, 0 false rejects).
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r318-backflow.png"
REPO = HERE.parent.parent / "microglia"
RESULT = REPO / "eval" / "results" / "poc-backflow-r318.json"

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
AMBER = "#b7791f"
BLUE = "#2b6cb0"
GREEN = "#2f855a"
SLATE = "#4a5568"
GRID = "#e2e8f0"

record = json.loads(RESULT.read_text())
audit = record["audit"]
totals = audit["totals"]
reasons = {entry["reason"]: entry["count"] for entry in audit["reasons"]}
probes = record["probes"]

ROWS = [
    ("admitted (clean slice)", totals["admitted"], GREEN, "admit"),
    ("holdout-leak", reasons["holdout-leak"], RED, "reject"),
    ("eval-contamination", reasons["eval-contamination"], RED, "reject"),
    ("lineage-broken", reasons["lineage-broken"], AMBER, "reject"),
    ("oracle-failed", reasons["oracle-failed"], BLUE, "reject"),
    ("empty-patch-passes", reasons["empty-patch-passes"], BLUE, "reject"),
    ("duplicate", reasons["duplicate"], SLATE, "reject"),
]

fig, (left, right) = plt.subplots(1, 2, figsize=(15.6, 6.4), gridspec_kw={"width_ratios": [1, 1.35]})
fig.patch.set_facecolor("white")

# ---- left: where the 32 candidates landed ------------------------------------------------
labels = [row[0] for row in ROWS]
values = [row[1] for row in ROWS]
colors = [row[2] for row in ROWS]
y = list(range(len(ROWS)))[::-1]

left.barh(y, values, color=colors, height=0.62, zorder=3)
left.set_yticks(y)
left.set_yticklabels(labels, fontsize=10.5, color=INK)
left.set_xlim(0, max(values) * 1.28)
left.set_xlabel("candidates", fontsize=10.5, color=INK)
left.set_title(
    f"32 candidates: {totals['admitted']} admitted, {totals['rejected']} intercepted\n"
    f"interception {totals['interceptionRate']:.4f} · Wilson 95% [{totals['wilsonLow']:.4f}, {totals['wilsonHigh']:.4f}]",
    fontsize=12.5, color=INK, loc="left", pad=10,
)
for yi, value in zip(y, values):
    left.text(value + 0.25, yi, str(value), va="center", ha="left", fontsize=10.5, color=INK, fontweight="bold")
left.grid(axis="x", color=GRID, zorder=0)
left.set_axisbelow(True)
for spine in ("top", "right"):
    left.spines[spine].set_visible(False)
left.spines["left"].set_color(GRID)
left.spines["bottom"].set_color(GRID)
left.text(
    0.01, -0.17,
    f"probes: dirty {probes['intercepted']}/{probes['dirty']} intercepted · clean {probes['clean']}"
    f" admitted, {probes['falseRejects']} false rejects · gate reads no labels",
    transform=left.transAxes, fontsize=9.6, color=MUTED,
)

# ---- right: the strict six-rung ladder ---------------------------------------------------
right.set_xlim(0, 10)
right.set_ylim(0, 10)
right.axis("off")
right.set_title(
    "The ladder, in strict priority order — the first rung that fires is the reason",
    fontsize=12.5, color=INK, loc="left", pad=10,
)

LADDER = [
    ("1", "holdout-leak", "flagged holdout, or digest in frozen holdoutDigests", RED, "4"),
    ("2", "eval-contamination", "exposedInEval, or digest in exposedDigests", RED, "4"),
    ("3", "lineage-broken", "digest mismatch, or suiteRevision ≠ release", AMBER, "2"),
    ("4", "oracle-failed", "oracle does not match expected (whitespace-normalised)", BLUE, "2"),
    ("5", "empty-patch-passes", "empty patch matches expected — a vacuous case", BLUE, "2"),
    ("6", "duplicate", "identical content already admitted earlier in the batch", SLATE, "2"),
]

top = 8.65
step = 1.42
for index, (rank, name, detail, colour, count) in enumerate(LADDER):
    yy = top - index * step
    box = FancyBboxPatch(
        (0.15, yy - 0.52), 9.55, 1.05,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        linewidth=1.1, edgecolor=colour, facecolor=colour + "14", zorder=2,
    )
    right.add_patch(box)
    right.text(0.62, yy, rank, ha="center", va="center", fontsize=13, fontweight="bold", color=colour)
    right.text(1.12, yy + 0.17, name, ha="left", va="center", fontsize=11.4, fontweight="bold", color=INK)
    right.text(1.12, yy - 0.27, detail, ha="left", va="center", fontsize=9.4, color=MUTED)
    right.text(9.34, yy, f"n={count}", ha="right", va="center", fontsize=11, color=colour, fontweight="bold")

right.text(
    0.15, 9.58,
    "contamination outranks case quality outranks duplicate",
    fontsize=9.6, color=MUTED, ha="left", va="center",
)
right.text(
    0.15, 0.18,
    "admitted when no rung fires: oracle passes AND empty patch fails, lineage intact, uncontaminated, unique",
    fontsize=9.6, color=GREEN, ha="left", va="center",
)

fig.tight_layout(rect=(0, 0.02, 1, 1))
fig.savefig(OUT, dpi=150)
print(f"wrote {OUT}")
