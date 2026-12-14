#!/usr/bin/env python3
"""R302: every gate in the readback, and the first per-dimension ablation matrix.

Left: the twenty-four gates in the table, each showing how many of its ablation dimensions decide at least one
certified verdict (solid) and how many are declared structurally unable to (pale). This is the dimension-level
reading H3 cannot make: H3 is satisfied by one loud signal, so a gate with three quiet ones used to look the same
as a gate with none.

Middle: the fifteen dimensions whose certified ablations never flipped a verdict, and how each was resolved. Eleven
were corpus gaps in which the isolating case was already in the fixture - nobody had asked the ablation there, only
as a hold on a case where a stricter rung decided. One needed a new case (the context-pollution budget rung, whose
existing case also carried a task log). Three are structural and are declared with a reason the corpus verifies.

Right: what the round bought, as three before/after pairs. The table got wider by adding gates, the matrix got
deeper by reading the same certified bytes at a level nobody had read them at, and the coverage statement turned
from a sentence into arithmetic (24 in the table + 1 slice = 25 gates).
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
REPLAY = json.loads((SDK / "eval" / "results" / "negative-effect-replay.json").read_text())

INK = "#22262b"
MUTED = "#8a8f98"
HARM = "#b4483c"
HELP = "#2f6f9f"
PALE = "#c9ccd2"
WASH = "#e8e6e0"

SIGNALS = REPLAY["signals"]
TOTALS = REPLAY["totals"]
COVERAGE = REPLAY["coverage"]

DECLARED = {"schema-drift / docs-placement", "consistency-admission / good", "experience-gate / s1"}


def tidy(ax) -> None:
    ax.tick_params(colors=MUTED, labelsize=8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(PALE)
    ax.spines["bottom"].set_color(PALE)


fig, axes = plt.subplots(1, 3, figsize=(13.8, 6.9), gridspec_kw={"width_ratios": [1.55, 0.95, 0.7]})

# Left: per gate, decisive vs declared dimensions.
ax = axes[0]
rows = []
for gate, dims in SIGNALS.items():
    decisive = sum(1 for cell in dims.values() if cell["flipped"] > 0)
    rows.append((gate, decisive, len(dims)))
rows.sort(key=lambda row: (-row[2], row[0]))
names = [row[0] for row in rows]
for index, (gate, decisive, total) in enumerate(rows):
    ax.barh(index, decisive, color=INK, height=0.62)
    if total > decisive:
        ax.barh(index, total - decisive, left=decisive, color=PALE, height=0.62)
    ax.text(total + 0.08, index, f"{decisive}/{total}", va="center", fontsize=5.8, color=MUTED)
ax.set_yticks(range(len(rows)), names, fontsize=6.4)
ax.invert_yaxis()
ax.set_xlim(0, max(row[2] for row in rows) + 0.9)
ax.set_xlabel("ablation dimensions", color=MUTED, fontsize=8)
ax.set_title("Every gate's dimensions: does each one decide anything?", fontsize=9, color=INK, loc="left")
tidy(ax)

# Middle: how the fifteen quiet dimensions were resolved.
ax = axes[1]
verdicts = [
    ("already had the\nisolating case", 11, HELP),
    ("needed a case", 1, INK),
    ("declared structural", 3, PALE),
]
labels = [row[0] for row in verdicts]
values = [row[1] for row in verdicts]
bars = ax.bar(labels, values, color=[row[2] for row in verdicts], width=0.6)
for bar, value in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width() / 2, value + 0.25, str(value), ha="center", va="bottom",
            fontsize=9, color=INK)
ax.set_ylim(0, 13.2)
ax.set_ylabel("dimensions that never flipped", color=MUTED, fontsize=8)
ax.set_title("15 quiet dimensions, 12 quiet by accident", fontsize=9, color=INK, loc="left")
ax.text(0.02, 0.94, "12 closed, 0 excused without a proof", transform=ax.transAxes, fontsize=6.6, color=HARM)
tidy(ax)

# Right: what the round bought, as four plain before/after lines. A dumbbell plot was the first attempt and it
# was worse than useless: the differences span 1 to 45, so one shared x-axis turned every row into a lie.
ax = axes[2]
pairs = [
    ("gates in the table", 21, COVERAGE["in_table"]),
    ("certified cases", 266, TOTALS["cases"]),
    ("ablation dimensions", 52, sum(len(d) for d in SIGNALS.values())),
    ("hypotheses", 5, 6),
    ("gates covered", 21, COVERAGE["gates"]),
]
ax.set_xlim(0, 1)
ax.set_ylim(0, len(pairs) + 0.4)
for index, (label, before, after) in enumerate(pairs):
    row = len(pairs) - index - 0.5
    ax.text(0.0, row + 0.14, label, fontsize=7, color=INK, ha="left", va="bottom")
    ax.text(0.06, row - 0.14, str(before), fontsize=8.5, color=MUTED, ha="left", va="center")
    ax.text(0.30, row - 0.14, "\u2192", fontsize=8, color=PALE, ha="left", va="center")
    ax.text(0.42, row - 0.14, str(after), fontsize=8.5, color=HARM, ha="left", va="center")
ax.set_xticks([])
ax.set_yticks([])
for side in ("top", "right", "left", "bottom"):
    ax.spines[side].set_visible(False)
ax.set_title("What the round bought", fontsize=9, color=INK, loc="left")

fig.suptitle(
    f"R302 — {COVERAGE['gates']} gates covered ({COVERAGE['in_table']} in the table + {COVERAGE['slices']} slice), "
    f"{TOTALS['cases']} certified cases, and {sum(1 for d in SIGNALS.values() for c in d.values() if c['flipped'] > 0)}"
    f" of {sum(len(d) for d in SIGNALS.values())} ablation dimensions decisive",
    fontsize=10,
    color=INK,
    x=0.008,
    ha="left",
    y=0.985,
)
fig.subplots_adjust(left=0.135, right=0.985, top=0.90, bottom=0.075, wspace=0.28)
fig.savefig(HERE / "r302-ablation-matrix.png", dpi=200)
print("wrote", HERE / "r302-ablation-matrix.png")
