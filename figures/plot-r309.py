#!/usr/bin/env python3
"""R309: the revert rule's blind spot, and the file that closes the other one.

Left — the decision map. The x axis is how many tasks a pair was graded on; the y axis is the delta in
points. The old rule fired anywhere below −5 pp with a served pack, which is the whole lower half of the
picture. The amended rule keeps that for a pair of forty or more tasks and hands the shaded band back as
`below-bar-under-powered`: the reading is kept, nothing is reverted, and it is not called `clear` either.
The four real readings are plotted where they were measured, with their intervals drawn vertically — the
R307 point is the one that made the case: −8.33 pp on twenty-four tasks, with an interval that runs from
−29pp to +12pp and therefore does not exclude zero.

Right — what a snapshot is, and the two numbers that make it a gate. The held arm writes the items and the
digest of their canonical form; the memory arm recomputes that digest before it loads the first item; both
artefacts then carry the same string, so "one store, served two ways" is read from two files rather than
inferred from a filename. The R308 numbers are beside it: the same fifteen failures, two builds, sixteen
and seventeen items with three or four statements in common.

Every number is read from a committed record; nothing is typed in.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r309-revert-floor.png"
REPO = HERE.parent.parent / "microglia"
RESULTS = REPO / "eval" / "results"

INK = "#1a202c"
MUTED = "#718096"
FIRES = "#c53030"
FLOOR = "#b7791f"
CLEAR = "#2f855a"
BAND = "#f6e05e"

READINGS = [
    ("R307 · lane cut · unpinned", "poc-three-arm"),
    ("R308a · official · pinned", "poc-three-arm-r308"),
    ("R308b · official · pinned", "poc-three-arm-r308b"),
]
SELECTION_FLOOR = 40
DELTA_BAR = -5.0


def selection_of(name: str) -> dict:
    return json.loads((RESULTS / f"{name}.json").read_text())["reading"]["selection"]


def store_pair(tag: str) -> tuple[int, int, int]:
    texts = []
    for arm in ("held", "memory"):
        tau2 = json.loads((RESULTS / "history" / f"{tag}-arm-{arm}.json").read_text())["tau2"]
        texts.append([str(item.get("statement")) for item in (tau2.get("storeItems") or {}).get("items") or []])
    held, memory = texts
    return len(held), len(memory), len([text for text in held if text in memory])


fig, (left, right) = plt.subplots(1, 2, figsize=(14.6, 6.4), gridspec_kw={"width_ratios": [1.32, 1]})
fig.patch.set_facecolor("white")

# ---- left: where the rule fires, before and after --------------------------------
left.set_title("The revert rule and the sample it now rests on", fontsize=12.5, color=INK, loc="left", pad=14)
left.set_xlim(0, 62)
left.set_ylim(-16.5, 7.5)
left.set_xlabel("paired tasks", fontsize=9, color=MUTED)
left.set_ylabel("selection delta (pp)", fontsize=9, color=MUTED)
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")

left.axhspan(-16.5, DELTA_BAR, xmin=0, xmax=SELECTION_FLOOR / 62, color=BAND, alpha=0.32, zorder=0)
left.axhline(DELTA_BAR, color=FLOOR, linewidth=1.1, linestyle="--", zorder=2)
left.axvline(SELECTION_FLOOR, color=FLOOR, linewidth=1.1, linestyle=":", zorder=2)
left.axhline(0, color=INK, linewidth=0.9, zorder=1)

left.text(30, -15.4, "below −5pp on fewer than 40 tasks:\n`below-bar-under-powered` — kept, not reverted",
          fontsize=8.6, color="#744210", ha="center", va="bottom")
left.text(60.4, DELTA_BAR + 0.4, "−5pp bar", fontsize=8.4, color=FLOOR, ha="right", va="bottom")
left.text(SELECTION_FLOOR + 0.8, 6.9, "40-task floor", fontsize=8.4, color=FLOOR, ha="left", va="top")
left.text(52, -10.5, "fires\n`below-bar-with-served-pack`", fontsize=8.8, color=FIRES, ha="center", va="center")
left.text(20, 6.6, "clear", fontsize=8.8, color=CLEAR, ha="center", va="top")

# Where each label goes, by hand: the two pinned readings share an x, so a rule would put them in one another.
PLACEMENT = {0: (-2.6, -3.4, "right"), 1: (2.2, 2.0, "left"), 2: (-3.0, 1.6, "right")}

for index, (label, name) in enumerate(READINGS):
    cell = selection_of(name)
    x, y = cell["paired"], cell["deltaPp"]
    colour = BAND if y < DELTA_BAR and x < SELECTION_FLOOR else (FIRES if y < DELTA_BAR else CLEAR)
    if colour == BAND:
        # The band is pale, so its markers are drawn in the bar's colour to stay legible on it.
        colour = FLOOR
    left.plot([x, x], [cell["ciLowPp"], cell["ciHighPp"]], color=colour, linewidth=1.1, alpha=0.75, zorder=3)
    for edge in (cell["ciLowPp"], cell["ciHighPp"]):
        left.plot([x - 0.7, x + 0.7], [edge, edge], color=colour, linewidth=1.1, zorder=3)
    left.scatter([x], [y], s=54, color=colour, zorder=4, edgecolor="white", linewidth=1.1)
    label_of = f"{label}\n{y:+.2f}pp · n={x} · [{cell['ciLowPp']:+.0f}, {cell['ciHighPp']:+.0f}]"
    dx, dy, align = PLACEMENT[index]
    left.annotate(
        label_of,
        xy=(x, y),
        xytext=(x + dx, y + dy),
        fontsize=8.2,
        color=INK,
        ha=align,
        va="bottom",
        arrowprops={"arrowstyle": "-", "color": MUTED, "linewidth": 0.8, "shrinkA": 2, "shrinkB": 4},
        zorder=5,
    )

# ---- right: the file, and the two digests that are one string --------------------
right.set_title("One store, served twice", fontsize=12.5, color=INK, loc="left", pad=14)
right.set_xlim(0, 10)
right.set_ylim(-1.2, 10)
right.axis("off")

boxes = [
    (0.3, 7.2, 3.5, 1.5, "held arm", "builds the store,\nwrites the snapshot"),
    (6.2, 7.2, 3.5, 1.5, "memory arm", "serves the same items,\nre-ranks every request"),
    (3.25, 4.2, 3.5, 1.6, "eval/stores/*.json", "items + sha256(canonical)"),
    (1.2, 1.1, 3.6, 1.5, "learning.storeDigest", "one string"),
    (5.2, 1.1, 3.6, 1.5, "learning.restored.digest", "the same string"),
]
for x, y, width, height, title, detail in boxes:
    right.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.06,rounding_size=0.12",
            linewidth=1,
            edgecolor="#cbd5e0",
            facecolor="#f7fafc",
        )
    )
    right.text(x + width / 2, y + height - 0.42, title, fontsize=8.8, color=INK, ha="center", va="center",
               family="monospace" if "learning" in title or "stores" in title else None)
    right.text(x + width / 2, y + 0.42, detail, fontsize=8.2, color=MUTED, ha="center", va="center")

for start, end in (
    ((2.05, 7.2), (4.1, 5.8)),
    ((4.1, 5.8), (7.95, 7.2)),
    ((3.0, 4.2), (3.0, 2.6)),
    ((7.6, 4.2), (7.0, 2.6)),
):
    right.add_patch(
        FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=11, color=MUTED, linewidth=1.1, shrinkA=2,
                        shrinkB=2)
    )

right.text(5.0, 3.55, "checked before the first item is written", fontsize=7.8, color=FLOOR, ha="center",
           va="bottom")

held, memory, shared = store_pair("r308b")
right.text(0.3, -0.1,
           f"R308, the state this closes: one pinned list, two builds —\n{held} items against {memory}, "
           f"{shared} statements in common",
           fontsize=8.2, color=FIRES, ha="left", va="bottom")
right.text(0.3, -0.78,
           "R309: one file, one digest, and a CI guard\nthat fails when the two strings differ",
           fontsize=8.2, color=MUTED, ha="left", va="bottom")

fig.suptitle(
    "R309 · the reading that could not be graded, and the instrument that can grade it",
    fontsize=13,
    color=INK,
    x=0.012,
    ha="left",
    y=0.975,
)
fig.subplots_adjust(left=0.062, right=0.985, top=0.86, bottom=0.11, wspace=0.16)
fig.savefig(OUT, dpi=170)
print(f"wrote {OUT.relative_to(HERE.parent)}  {OUT.stat().st_size} B")
for label, name in READINGS:
    cell = selection_of(name)
    print(f"{label}: selection {cell['deltaPp']:+.2f}pp n={cell['paired']} [{cell['ciLowPp']:+.2f}, {cell['ciHighPp']:+.2f}]")
print("r308b store:", store_pair("r308b"))
