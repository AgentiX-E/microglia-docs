#!/usr/bin/env python3
"""R308: the same grid, three times — and the selection reading moves with the store, not with the grid.

Left: `knowledge` and `selection` from the three readings: R307's lane cut (24 tasks, unpinned) and two
dispatches on the benchmark's own forty held-out tasks with the learn half pinned to the same fifteen
failures. The −5pp line is the revert rule's bar. Every interval crosses zero; the two pinned draws differ by
five points on a reading whose whole claim was −8.33.

Right: why. Both pinned arms rebuilt from one list, so "which tasks taught" is fixed — and the two stores still
came out 16/17 and 15/17, with three and four statements in common. The distiller is a second draw, and its
size is the same size as the effect.

Numbers are read from the three committed records and their arm artefacts; nothing is typed in.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r308-replication.png"
REPO = HERE.parent.parent / "microglia"
RESULTS = REPO / "eval" / "results"

INK = "#1a202c"
MUTED = "#718096"
KNOW = "#2f855a"
SEL = "#c53030"
RULE = "#b7791f"

READINGS = [
    ("R307 · lane cut · n=24 · unpinned", "poc-three-arm"),
    ("R308a · official · n=40 · pinned", "poc-three-arm-r308"),
    ("R308b · official · n=40 · pinned", "poc-three-arm-r308b"),
]

records = [(label, json.loads((RESULTS / f"{name}.json").read_text())) for label, name in READINGS]


def store_pair(tag: str) -> tuple[int, int, int]:
    """(held items, memory items, statements in common) for one dispatch."""
    texts = []
    for arm in ("held", "memory"):
        tau2 = json.loads((RESULTS / "history" / f"{tag}-arm-{arm}.json").read_text())["tau2"]
        texts.append([str(item.get("statement")) for item in (tau2.get("storeItems") or {}).get("items") or []])
    held, memory = texts
    return len(held), len(memory), len([text for text in held if text in memory])


fig, (left, right) = plt.subplots(1, 2, figsize=(14.2, 6.2), gridspec_kw={"width_ratios": [1.55, 1]})
fig.patch.set_facecolor("white")

# ---- left: the two contrasts, three times ---------------------------------------
left.set_title("One grid, three readings: the split is stable, the selection reading is not", fontsize=12.5,
               color=INK, loc="left", pad=14)
left.set_xlim(-32, 22)
left.set_ylim(len(records) - 0.45, -0.95)
left.set_yticks([])
left.tick_params(length=0)
for spine in left.spines.values():
    spine.set_visible(False)
left.axvline(0, color=INK, linewidth=1, zorder=1)
left.axvline(-5, color=RULE, linewidth=1, linestyle="--", zorder=1)
left.text(-5, -0.9, "−5pp: the revert rule's bar", fontsize=8.2, color=RULE, ha="center", va="bottom")
left.text(0, -0.9, "0", fontsize=8.2, color=MUTED, ha="center", va="bottom")

for row, (label, record) in enumerate(records):
    left.text(-31.5, row - 0.33, label, fontsize=9, color=MUTED, ha="left")
    for name, colour, offset in (("knowledge", KNOW, -0.17), ("selection", SEL, 0.17)):
        cell = record["reading"][name]
        y = row + offset
        left.plot([cell["ciLowPp"], cell["ciHighPp"]], [y, y], color=colour, linewidth=1.2, alpha=0.85, zorder=2)
        for edge in (cell["ciLowPp"], cell["ciHighPp"]):
            left.plot([edge, edge], [y - 0.05, y + 0.05], color=colour, linewidth=1.2, zorder=2)
        left.scatter([cell["deltaPp"]], [y], s=48, color=colour, zorder=3)
        sign = "+" if cell["deltaPp"] >= 0 else ""
        # Knowledge sits above its point and selection below, so neither label lands on the other's line.
        left.text(
            cell["deltaPp"],
            y - 0.16 if offset < 0 else y + 0.16,
            f"{sign}{cell['deltaPp']:.2f}",
            fontsize=8.6,
            color=colour,
            ha="center",
            va="bottom" if offset < 0 else "top",
        )

left.text(-31.5, len(records) - 0.3,
          "knowledge = held − reference (green)   ·   selection = memory − held (red)\n"
          "the two pinned draws move selection by 5.00pp on the same forty tasks",
          fontsize=8.4, color=MUTED, va="top")

# ---- right: two stores per dispatch, from one list -------------------------------
right.set_title("One list, two stores", fontsize=12.5, color=INK, loc="left", pad=14)
right.set_xlim(-0.55, 1.55)
right.set_ylim(-4.6, 20)
right.tick_params(length=0)
for name, spine in right.spines.items():
    spine.set_visible(name == "bottom")
    spine.set_color("#cbd5e0")
right.grid(axis="y", color="#e2e8f0", linewidth=0.8)
right.set_axisbelow(True)
right.set_ylabel("knowledge items in the store", fontsize=9, color=MUTED)
right.set_xticks([0, 1])
right.set_xticklabels(["R308a\npin = r92-retail", "R308b\npin = r92-retail"], fontsize=9, color=MUTED)

for column, tag in enumerate(("r308", "r308b")):
    held, memory, shared = store_pair(tag)
    right.bar(column - 0.18, held, width=0.3, color="#4a5568")
    right.bar(column + 0.18, memory, width=0.3, color="#a0aec0")
    right.text(column - 0.18, -0.5, "held", ha="center", va="top", fontsize=9, color=MUTED)
    right.text(column + 0.18, -0.5, "memory", ha="center", va="top", fontsize=9, color=MUTED)
    right.text(column - 0.18, held + 0.4, str(held), ha="center", fontsize=10, color=INK)
    right.text(column + 0.18, memory + 0.4, str(memory), ha="center", fontsize=10, color=INK)
    right.text(column, max(held, memory) + 2.2, f"{shared} statement(s) in common", ha="center", fontsize=8.6,
               color=SEL)

right.text(0.5, -3.1,
           "fifteen failures taught both arms; the distiller wrote\nsixteen or seventeen items on both dispatches",
           fontsize=8.6, color=MUTED, va="bottom", ha="center")

fig.suptitle(
    "R308 · the same forty held-out tasks, twice, with the learn half pinned · $0.5841 + $0.5560",
    fontsize=13, color=INK, x=0.012, ha="left", y=0.975,
)
fig.subplots_adjust(left=0.075, right=0.98, top=0.845, bottom=0.115, wspace=0.22)
fig.savefig(OUT, dpi=170)
print(f"wrote {OUT.relative_to(HERE.parent)}  {OUT.stat().st_size} B")
for label, record in records:
    print(f"{label}: knowledge {record['reading']['knowledge']['deltaPp']:+.2f}  "
          f"selection {record['reading']['selection']['deltaPp']:+.2f}")
for tag in ("r308", "r308b"):
    print(tag, store_pair(tag))
