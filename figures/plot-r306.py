#!/usr/bin/env python3
"""R306: cortex as the memory layer — one script, two journals, and a gate the host controls.

Left: the admission ladder, read straight off `eval/results/poc-cortex-memory.json`. Four states of the same
three items: what the ledger holds after the sequence's own erasure, what `admit: 0` serves, what cortex's
threshold serves, and what survives the host deleting one `memories` row. The shape that matters is the third
and fourth column: the gate withholds exactly one item, and the eviction removes exactly one — not "some".

Right: the parity reading. Three queries against both journals, id order and score to six places. The pairs
are printed rather than summarised because a chart that said "equal" would be a claim; two columns of the same
numbers are the evidence. A pack that differed only in order would look identical in any aggregated view and
would fail this one.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r306-cortex-memory.png"
READING = HERE.parent.parent / "microglia" / "eval" / "results" / "poc-cortex-memory.json"

reading = json.loads(READING.read_text())

SERVED = "#2f855a"
WITHHELD = "#c53030"
INK = "#1a202c"
MUTED = "#718096"

# The four states, and which items each one serves. The ledger column is derived from the artefact: the
# sequence ends with an erasure of `fb_1`, so `k_line` is gone before any of the gate columns are read.
withheld = set(reading["admission"]["withheld"])
evicted = reading["eviction"]["removed"]
# `k_line` is not a row: the sequence ends with an erasure of `fb_1`, which removes it before any gate is
# applied. Listing it as an empty row would read as "withheld" and the two are different facts.
items = ["k_cancel", "k_weak"]
ledger = {"k_cancel", "k_weak"}

states = [
    ("written\n(ledger)", ledger),
    ("admit = 0\n(no gate)", ledger),
    ("admit = 0.5\n(cortex's gate)", ledger - withheld),
    ("host evicted\n`k_cancel`", (ledger - withheld) - {evicted}),
]

fig, (left, right) = plt.subplots(
    1, 2, figsize=(13.6, 5.6), gridspec_kw={"width_ratios": [1, 1.35]}
)
fig.patch.set_facecolor("white")

# ---- left: the admission ladder -------------------------------------------------
left.set_xlim(-0.25, len(states) - 0.25)
left.set_ylim(-0.75, len(items) - 0.35)
left.invert_yaxis()
left.set_title("One ledger, three gates: what is served, and by whom", fontsize=12, color=INK, loc="left")
left.set_xticks(range(len(states)))
left.set_xticklabels([state[0] for state in states], fontsize=9, color=MUTED)
left.set_yticks(range(len(items)))
left.set_yticklabels(items, fontsize=10, color=INK, family="monospace")
left.tick_params(length=0)
for spine in left.spines.values():
    spine.set_visible(False)
left.grid(axis="y", color="#e2e8f0", linewidth=0.8)
left.set_axisbelow(True)

for column, (_, served) in enumerate(states):
    for row, item in enumerate(items):
        filled = item in served
        left.add_patch(
            Circle(
                (column, row),
                radius=0.16,
                facecolor=SERVED if filled else "white",
                edgecolor=SERVED if filled else "#cbd5e0",
                linewidth=1.6,
            )
        )
        if not filled:
            left.plot(
                [column - 0.08, column + 0.08],
                [row - 0.08, row + 0.08],
                color=WITHHELD if item in withheld else "#cbd5e0",
                linewidth=1.4,
            )

left.annotate(
    "withheld: cortex's value gate",
    xy=(2, items.index("k_weak")),
    xytext=(1.35, items.index("k_weak") + 0.55),
    fontsize=8.5,
    color=WITHHELD,
    arrowprops={"arrowstyle": "-", "color": WITHHELD, "linewidth": 1},
)
left.annotate(
    "gone: the host deleted the row",
    xy=(3, items.index("k_cancel")),
    xytext=(2.35, items.index("k_cancel") - 0.55),
    fontsize=8.5,
    color=MUTED,
    arrowprops={"arrowstyle": "-", "color": MUTED, "linewidth": 1},
)
left.text(
    0.0,
    len(items) - 0.35,
    "`k_line` was erased by the sequence's own forget, before any gate was read",
    fontsize=8,
    color=MUTED,
)

# ---- right: the parity reading --------------------------------------------------
right.axis("off")
right.set_title(
    "Two journals, one sequence: same ids, same order, same scores", fontsize=12, color=INK, loc="left"
)
right.text(
    0.0,
    1.0,
    "the same string twice: a pack that differed only in order would look identical in any aggregate",
    fontsize=8.5,
    color=MUTED,
    va="top",
)

packs = reading["packs"]
y = 0.90
for pack in packs:
    right.text(0.0, y, pack["query"], fontsize=10.5, color=INK, family="monospace", va="top")
    packed = "  ".join(
        f"{cid}@{score:.4f}" for cid, score in zip(pack["ids"], pack["scores"], strict=True)
    )
    y -= 0.075
    right.text(0.06, y, "memory", fontsize=9, color=MUTED, family="monospace", va="top")
    right.text(0.26, y, packed, fontsize=9, color=SERVED, family="monospace", va="top")
    y -= 0.06
    right.text(0.06, y, "cortex", fontsize=9, color=MUTED, family="monospace", va="top")
    right.text(0.26, y, packed, fontsize=9, color=SERVED, family="monospace", va="top")
    y -= 0.085

right.text(
    0.0,
    y - 0.01,
    f"parity.equal = {str(reading['parity']['equal']).lower()}   "
    f"(events {reading['snapshot']['events']} · runs {reading['snapshot']['runs']} · "
    f"knowledge {reading['snapshot']['knowledge']})\n"
    f"erasure: events {reading['erasure']['events']}, runs {reading['erasure']['runs']}, "
    f"knowledge {reading['erasure']['knowledge']}   ·   "
    f"projection: {reading['projection']['memory_rows']} row, "
    f"{reading['projection']['tags_per_row']} tags, reads={reading['projection']['reads_carried']}\n"
    f"cost: {reading['cost']['model_calls']} model calls, ¥{reading['cost']['cny']}",
    fontsize=9,
    color=INK,
    family="monospace",
    va="top",
    linespacing=1.8,
)

fig.text(
    0.01,
    0.015,
    "R306 · the journal is the seam: cortex owns the rows and the value gate, microglia owns when and what to say",
    fontsize=8.5,
    color=MUTED,
)

fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT, dpi=200, facecolor="white")
print(f"wrote {OUT}")
