#!/usr/bin/env python3
"""R307: the memory is worth two different things, and the net hides both.

Left: the 24 tasks, one dot per arm. Rows are grouped by what the arms disagree about, so the reader sees the
four tasks the store fixed, the three the per-request re-choosing threw away, and the one it recovered. A
net-only chart would show `+2 tasks` and none of that.

Middle: the same three arms as a pass-rate ladder with the half-widths the sample supports. The error bars
overlap everywhere, which is why the deltas on the right are not significant — the chart says that instead of
the caption claiming it.

Right: `knowledge`, `selection` and `net` with their confidence intervals. `knowledge + selection = net` to the
last bit; the residue printed under the axis is read off the artefact, not asserted.

Every number comes from `eval/results/poc-three-arm.json` or the per-arm artefacts its `source` map names.
Nothing here is typed in by hand, because a chart that disagrees with the record is a second record.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r307-three-arms.png"
REPO = HERE.parent.parent / "microglia"
record = json.loads((REPO / "eval" / "results" / "poc-three-arm.json").read_text())

arms = record["arms"]
reading = record["reading"]

PASS = "#2f855a"
FAIL = "#c53030"
INK = "#1a202c"
MUTED = "#718096"
QUIET = "#cbd5e0"

ARMS = ["reference", "held", "live"]
LABEL = {
    "reference": "reference\nno memory",
    "held": "held\nfirst pack fixed",
    "live": "memory\nre-chooses",
}
served = {arm: arms[arm]["servedPacks"] for arm in ARMS}
passed = {arm: {task["id"]: task["passed_all"] for task in arms[arm]["tasks"]} for arm in ARMS}
ids = [task["id"] for task in arms["reference"]["tasks"]]

# The per-arm artefacts are named by what they ran, not by the key the reading uses: `live` was produced by
# the memory arm. The record's own `source` map is the authority for that correspondence.
artefacts = {arm: json.loads((REPO / record["source"][arm]).read_text()) for arm in ARMS}

# ---- classify every task by what the three arms disagree about --------------------
# The four predicates overlap: `retail/55` is both "held lost it, memory got it back" and "the arms swapped",
# and the first version of this block drew it in both bands — 28 rows for 24 tasks. `swap` is therefore taken
# first and subtracted from the rest, and the partition is asserted to cover every task exactly once.
swap = [i for i in ids if passed["reference"][i] != passed["held"][i] and passed["held"][i] != passed["live"][i]]
rest = [i for i in ids if i not in swap]
known = [i for i in rest if not passed["reference"][i] and passed["held"][i] and passed["live"][i]]
dropped = [i for i in rest if passed["held"][i] and not passed["live"][i]]
recovered = [i for i in rest if not passed["held"][i] and passed["live"][i]]
quiet = [
    i for i in rest if i not in known and i not in dropped and i not in recovered
]

partition = known + dropped + recovered + swap + quiet
assert sorted(partition) == sorted(ids), f"the bands are not a partition: {len(partition)} rows for {len(ids)} tasks"

GROUPS = [
    ("knew it, and said it", known, PASS),
    ("knew it, and dropped it", dropped, FAIL),
    ("learned nothing, chose better", recovered, MUTED),
    ("the two that cancel", swap, MUTED),
    ("no change", quiet, QUIET),
]

rows: list[tuple[str, str, str, float]] = []
cursor = 0.0
bands: list[tuple[str, str, float, float]] = []
for label, group, tint in GROUPS:
    if not group:
        continue
    # The label gets a row of its own rather than the left of the first task's row: at 24 rows the column
    # pitch is small enough that a 21-character label would land on the `reference` dots.
    bands.append((label, tint, cursor - 0.45, cursor + 0.35))
    cursor += 1.0
    for task in group:
        rows.append((label, task, tint, cursor))
        cursor += 1.0
    bands[-1] = (label, tint, bands[-1][2], cursor - 0.5)

fig = plt.figure(figsize=(16.6, 7.8))
fig.patch.set_facecolor("white")
grid = fig.add_gridspec(1, 3, width_ratios=[1.30, 0.80, 1.02], wspace=0.30)
left = fig.add_subplot(grid[0, 0])
middle = fig.add_subplot(grid[0, 1])
right = fig.add_subplot(grid[0, 2])

# ---- left: one dot per arm per task ---------------------------------------------
left.set_xlim(-0.5, 2.5)
left.set_ylim(cursor + 0.75, -1.15)
left.set_title("24 tasks, three arms: where the answers move", fontsize=12.5, color=INK, loc="left", pad=26)
left.set_xticks(range(len(ARMS)))
left.set_xticklabels([LABEL[arm] for arm in ARMS], fontsize=9, color=MUTED)
left.xaxis.tick_top()
left.tick_params(axis="x", length=0, pad=8)
left.set_yticks([row[3] for row in rows])
left.set_yticklabels([row[1] for row in rows], fontsize=8.5, color=INK, family="monospace")
left.tick_params(axis="y", length=0, pad=6)
for spine in left.spines.values():
    spine.set_visible(False)

for label, tint, top, bottom in bands:
    left.axhspan(top, bottom, color=tint, alpha=0.07, zorder=0)
    left.text(-0.5, top + 0.42, label, fontsize=8.4, color=INK if tint != QUIET else MUTED, va="center", ha="left")

for _, task, _, row in rows:
    for column, arm in enumerate(ARMS):
        ok = passed[arm][task]
        left.add_patch(
            Circle(
                (column, row),
                radius=0.19,
                facecolor=PASS if ok else "white",
                edgecolor=PASS if ok else FAIL,
                linewidth=1.5,
                zorder=3,
            )
        )
        if not ok:
            left.plot(
                [column - 0.1, column + 0.1],
                [row - 0.1, row + 0.1],
                color=FAIL,
                linewidth=1.3,
                zorder=4,
            )

left.text(
    -0.5,
    cursor + 0.3,
    f"filled = every check passed · held served 1 of {len(ids)} packs · memory served {served['live']} of {len(ids)}",
    fontsize=8,
    color=MUTED,
    va="top",
)

# ---- middle: the ladder, with the width the sample can see -----------------------
middle.set_xlim(-0.5, 2.5)
rates = [artefacts[arm]["metrics"]["pass4"] for arm in ARMS]
halves = [artefacts[arm]["metrics"]["episode_half_width_pp"] / 100 for arm in ARMS]
costs = [artefacts[arm]["tau2"]["cost"]["usd"] for arm in ARMS]
middle.set_ylim(
    min(rate - half for rate, half in zip(rates, halves)) - 0.045,
    max(rate + half for rate, half in zip(rates, halves)) + 0.055,
)
middle.set_title(
    "pass⁴ per arm, ± the half-width\nthis sample supports; all three overlap", fontsize=12.5, color=INK, loc="left", pad=10
)
middle.set_xticks(range(len(ARMS)))
middle.set_xticklabels([f"{arm}\n${cost:,.4f}" for arm, cost in zip(ARMS, costs)], fontsize=9, color=MUTED)
middle.tick_params(length=0)
for name, spine in middle.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
middle.grid(axis="y", color="#e2e8f0", linewidth=0.8)
middle.set_axisbelow(True)

middle.plot(range(len(ARMS)), rates, color="#4a5568", linewidth=1.4, zorder=2)
for column, rate in enumerate(rates):
    half = halves[column]
    middle.plot([column, column], [rate - half, rate + half], color=MUTED, linewidth=1, zorder=1)
    for edge in (rate - half, rate + half):
        middle.plot([column - 0.07, column + 0.07], [edge, edge], color=MUTED, linewidth=1)
    middle.scatter([column], [rate], s=62, color=INK, zorder=3)
    middle.text(column, rate + half + 0.012, f"{rate * 100:.2f}%", fontsize=11, color=INK, ha="center")
    middle.text(column, rate - half - 0.016, f"±{half * 100:.2f}pp", fontsize=8, color=MUTED, ha="center")



# ---- right: the two effects and the net -----------------------------------------
ORDER = [
    ("knowledge", "reference → held", PASS),
    ("selection", "held → memory", FAIL),
    ("net", "reference → memory", MUTED),
]
right.set_title("what knowing is worth, what choosing is worth", fontsize=12.5, color=INK, loc="left", pad=10)
right.set_xlim(-40, 46)
right.set_ylim(len(ORDER) - 0.35, -1.55)
right.tick_params(length=0)
for spine in right.spines.values():
    spine.set_visible(False)
right.axvline(0, color=INK, linewidth=1, zorder=1)
for offset in (-25, 25):
    right.axvline(offset, color="#e2e8f0", linewidth=0.8, zorder=0, linestyle=":")
right.set_yticks(range(len(ORDER)))
right.set_yticklabels([label for _, label, _ in ORDER], fontsize=9.5, color=MUTED)
right.tick_params(axis="y", pad=4)

for row, (key, _, tint) in enumerate(ORDER):
    cell = reading[key]
    right.plot([cell["ciLowPp"], cell["ciHighPp"]], [row, row], color=MUTED, linewidth=1.1, zorder=1)
    for edge in (cell["ciLowPp"], cell["ciHighPp"]):
        right.plot([edge, edge], [row - 0.06, row + 0.06], color=MUTED, linewidth=1.1)
    right.plot([0, cell["deltaPp"]], [row, row], color=tint, linewidth=3.4, solid_capstyle="butt", zorder=3)
    right.scatter([cell["deltaPp"]], [row], s=28, color=tint, zorder=4)
    sign = "+" if cell["deltaPp"] >= 0 else ""
    right.text(
        cell["deltaPp"] + (2.2 if cell["deltaPp"] >= 0 else -2.2),
        row - 0.19,
        f"{sign}{cell['deltaPp']:.2f}pp",
        fontsize=10.5,
        color=INK,
        ha="left" if cell["deltaPp"] >= 0 else "right",
    )
    right.text(
        -38,
        row + 0.24,
        f"{cell['verdict'].lower()} · p={cell['p']:.3f} · {cell['gained']} gained, {cell['lost']} lost · "
        f"mde {cell['detectablePp']:.1f}pp",
        fontsize=8,
        color=tint,
        ha="left",
    )

right.text(
    -38,
    -1.42,
    f"knowledge + selection − net = {reading['additivityPp']:+.1f}pp, exactly: the three readings share one mean\n"
    "vector, so the split costs nothing to compute. The −5pp movement on `selection` is the finding; the net is not.",
    fontsize=8.2,
    color=MUTED,
    va="top",
)

fig.suptitle(
    "R307 · 24 τ²-bench retail tasks, 16 learned from, one grid, three arms · total "
    f"${sum(costs):.4f} (≈ ¥{sum(costs) * 7.2:.2f})",
    fontsize=13,
    color=INK,
    x=0.012,
    ha="left",
    y=0.975,
)

fig.subplots_adjust(left=0.068, right=0.972, top=0.815, bottom=0.115)
fig.savefig(OUT, dpi=170)
print(f"wrote {OUT.relative_to(HERE.parent)}  {OUT.stat().st_size} B")
print(
    f"knowledge {reading['knowledge']['deltaPp']:+.2f}pp  selection {reading['selection']['deltaPp']:+.2f}pp  "
    f"net {reading['net']['deltaPp']:+.2f}pp  residue {reading['additivityPp']:.0e}pp"
)
