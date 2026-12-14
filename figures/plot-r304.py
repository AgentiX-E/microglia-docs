#!/usr/bin/env python3
"""R304: six stores behind one port, and what each of them is actually verified against.

Left: the conformance suite, split by the group each case belongs to, one stacked bar per engine. The point of
the chart is that the bars are the same height. `runConformance` was written for the SDK's two stores and is
reused unchanged for the four adapters that arrived this round — a second suite written against the adapters
would be a second definition of correct, and two definitions agree until they do not.

Right: what each bar is standing on. A full bar does not mean the adapter was verified end-to-end; it means the
sixteen cases pass, and the second column is the honest half of the reading: SQLite runs on a real engine,
Postgres runs its own statements (`$1` named parameters) on that same real engine — which proves syntax and
binding and says nothing about its type system or its `C` collation — and Cortex is checked against a real
`Storage` implementation rather than against Cortex itself. The amber cells are the round's stated boundary, not
debt: `pg.ts` and `remote.ts` carry the same sentences in their headers, where a reader will find them.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r304-store-matrix.png"

GROUP_COLOUR = {
    "rows": "#2b6cb0",
    "listings": "#4a5568",
    "the log": "#2f855a",
    "transactions": "#b7791f",
    "lifetime": "#805ad5",
}

# The five groups of `runConformance`, with the number of cases in each. Counted from the suite: 3 + 4 + 6 + 2 + 1.
GROUPS = [("rows", 3), ("listings", 4), ("the log", 6), ("transactions", 2), ("lifetime", 1)]
TOTAL = sum(count for _, count in GROUPS)

# The six engines, in the order `stores/index.ts` lists them, and what the sixteen cases run on for each.
ENGINES = [
    ("MemoryStore", "an in-process Map", "full"),
    ("JsonlStore", "a real file, and an in-memory sink", "full"),
    ("sqliteStore", "a real node:sqlite engine", "full"),
    ("pgStore", "its own statements, $n on a real engine", "partial"),
    ("remoteStore", "a real node:http socket", "full"),
    ("cortexStore", "a real cortex Storage implementation", "partial"),
]

# What the amber cells leave out. These are the sentences in `pg.ts` and `cortex.ts`, shortened.
GAPS = {
    "pgStore": "type system · C collation · concurrent on conflict",
    "cortexStore": "cortex's own transaction implementation",
}


def main() -> None:
    plt.rcParams.update({"font.size": 8, "axes.edgecolor": "#cbd5e0", "axes.linewidth": 0.8})
    figure, (left, right) = plt.subplots(1, 2, figsize=(12.4, 4.8), gridspec_kw={"width_ratios": [1, 1.25]})

    # --- left: the conformance suite, per engine ----------------------------------------------------------
    labels = [name for name, _, _ in ENGINES]
    positions = list(range(len(ENGINES)))
    bottoms = [0.0] * len(ENGINES)
    for group, count in GROUPS:
        heights = [count] * len(ENGINES)
        left.bar(
            positions,
            heights,
            bottom=bottoms,
            color=GROUP_COLOUR[group],
            edgecolor="white",
            linewidth=0.8,
            width=0.62,
            label=f"{group} ({count})",
        )
        bottoms = [bottom + height for bottom, height in zip(bottoms, heights)]

    for index in positions:
        left.text(index, TOTAL + 0.35, f"{TOTAL}/{TOTAL}", ha="center", va="bottom", fontsize=8, color="#1a202c")

    left.axhline(TOTAL, color="#1a202c", linewidth=0.9, linestyle=(0, (4, 3)), zorder=4)
    left.set_xticks(positions)
    left.set_xticklabels(labels, rotation=18, ha="right", fontsize=7.5)
    left.set_ylabel("conformance cases passing")
    left.set_ylim(0, TOTAL + 3.4)
    left.set_yticks([0, 4, 8, 12, 16])
    left.set_title(
        f"one suite, six engines, {TOTAL} cases each\nthe bars are the same height, which is the whole claim",
        loc="left",
        fontsize=9,
    )
    left.legend(frameon=False, ncol=5, loc="upper center", fontsize=7.2, handlelength=1.0, columnspacing=1.2)
    left.grid(axis="y", color="#e2e8f0", linewidth=0.7)
    left.set_axisbelow(True)
    for spine in ("top", "right"):
        left.spines[spine].set_visible(False)

    # --- right: what each bar stands on -------------------------------------------------------------------
    spacing = 1.52
    right.set_xlim(0, 1)
    # Room for six rows, a title gap above and the footnote below.
    right.set_ylim(-0.3, len(ENGINES) * spacing + 0.5)
    right.axis("off")

    for row, (name, against, kind) in enumerate(reversed(ENGINES)):
        y = row * spacing + 0.9
        colour = "#2f855a" if kind == "full" else "#b7791f"
        right.add_patch(
            FancyBboxPatch(
                (0.004, y - 0.24),
                0.108,
                0.48,
                boxstyle="round,pad=0.006,rounding_size=0.02",
                facecolor=colour,
                edgecolor="none",
                alpha=0.14,
            )
        )
        right.text(0.058, y, name, ha="center", va="center", fontsize=8, color="#1a202c")
        right.text(0.128, y, against, ha="left", va="center", fontsize=7.6, color=colour)
        if kind == "partial":
            # The gap sits in the empty half of the row above the next one, so no two rows can collide.
            right.text(
                0.128,
                y - 0.52,
                f"not verified: {GAPS[name]}",
                ha="left",
                va="center",
                fontsize=6.5,
                color="#975a16",
                style="italic",
            )

    right.set_title(
        "a full bar is not an end-to-end verification\n"
        "amber is the boundary the headers state, drawn instead of hidden",
        loc="left",
        fontsize=9,
        pad=10,
    )
    # In figure coordinates, not data coordinates: the right panel's data range is the row grid, and a
    # footnote placed in it moves whenever a row is added.
    figure.text(
        0.512,
        0.028,
        "the thirteen receipts compared by eval:parity are 112\u2013358 bytes each (2,016 B in total):\n"
        "thirteen identical bodies, not thirteen empty ones",
        fontsize=7.2,
        color="#4a5568",
        ha="left",
        va="bottom",
    )

    figure.suptitle(
        "R304 · six stores, one port: every engine runs the same sixteen cases, and each says what it ran them on",
        x=0.012,
        ha="left",
        fontsize=10,
    )
    figure.tight_layout(rect=(0, 0.075, 1, 0.93))
    figure.savefig(OUT, dpi=170)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
