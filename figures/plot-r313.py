#!/usr/bin/env python3
"""R313: the three-arm lane served through CortexJournal over cortex's own SqliteStorage.

Left — pass^4 of the three arms on dispatch 49319894560. Both memory arms restored the committed
snapshot (8d3ae4e3..., 12 items, zero distillation) into cortex's storage and served the funnel
12 -> 12 -> 12; both record memoryLayer = {kind: cortex, storage: SqliteStorage, admit: 0.5}.
The reference arm opens no store and records no layer.

Right — the three contrasts with their 95% intervals against the 5pp revert bar. All three are
UNRESOLVED: at n=40 one draw cannot clear the 7.5pp noise floor R312 measured, so this dispatch
buys the mechanism (cortex as the memory layer), not a verdict on the effect.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r313-cortex-journal.png"
REPO = HERE.parent.parent / "microglia"
RESULTS = REPO / "eval" / "results"

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
AMBER = "#b7791f"
GRID = "#e2e8f0"

record = json.loads((RESULTS / "poc-three-arm-r313.json").read_text())
reading = record["reading"]


def arm_pass4(arm: str) -> float:
    doc = json.loads((RESULTS / "history" / f"r313-arm-{arm}.json").read_text())
    return float(doc["metrics"]["pass4"])


def layer_of(arm: str):
    doc = json.loads((RESULTS / "history" / f"r313-arm-{arm}.json").read_text())
    return (doc.get("tau2") or {}).get("memoryLayer")


fig, (left, right) = plt.subplots(1, 2, figsize=(13.6, 5.6), gridspec_kw={"width_ratios": [1, 1.15]})
fig.patch.set_facecolor("white")

# ---- left: pass^4 by arm, with the memory layer recorded on each arm ----------------
arms = ["reference", "held", "memory"]
names = ["reference\n(no memory)\nno store, no layer", "held\n(fixed pack)\ncortex, admit 0.5", "memory\n(re-rank)\ncortex, admit 0.5"]
colors = ["#a0aec0", BLUE, AMBER]
for i, arm in enumerate(arms):
    value = arm_pass4(arm)
    left.bar(i, value, 0.52, color=colors[i], zorder=2, edgecolor="white", linewidth=0.6)
    left.text(i, value + 0.015, f"{value:.3f}", ha="center", fontsize=9.2, color=INK)
    assert (layer_of(arm) is None) == (arm == "reference")
left.set_ylim(0, 1.12)
left.set_xlim(-0.55, 2.55)
left.set_xticks(range(len(arms)))
left.set_xticklabels(names, fontsize=8.4, color=INK)
left.set_ylabel("pass^4", fontsize=9, color=MUTED)
left.set_title("Cortex serves the snapshot: 12 -> 12 -> 12 on both memory arms", fontsize=11.5,
               color=INK, loc="left", pad=12)
left.text(0.02, 0.98, "digest 8d3ae4e3... · 12 items · rows 0 / distilled 0",
          transform=left.transAxes, fontsize=8.4, color=MUTED, va="top")
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)

# ---- right: the three contrasts with intervals against the 5pp bar -------------------
keys = ["knowledge", "selection", "net"]
labels = ["knowledge (reference -> held)", "selection (held -> memory)", "net (reference -> memory)"]
ys = list(range(len(keys)))[::-1]
right.axhspan(-5, 5, color="#fefcbf", alpha=0.6, zorder=0)
right.axhline(5, color=AMBER, linestyle="--", linewidth=1.0, zorder=1)
right.axhline(-5, color=AMBER, linestyle="--", linewidth=1.0, zorder=1)
right.axhline(0, color="#cbd5e0", linewidth=1.0, zorder=1)
for y, key in zip(ys, keys):
    item = reading[key]
    color = RED if item["deltaPp"] < 0 else BLUE
    right.errorbar(item["deltaPp"], y,
                   xerr=[[item["deltaPp"] - item["ciLowPp"]], [item["ciHighPp"] - item["deltaPp"]]],
                   fmt="o", color=color, ecolor=color, elinewidth=1.6, capsize=4, markersize=6, zorder=3)
    right.text(item["ciHighPp"] + 0.8, y + 0.18,
               f"{item['deltaPp']:+.2f}pp  ·  lost {item['lost']} / gained {item['gained']}  ·  MDE {item['detectablePp']:.1f}pp",
               fontsize=8.1, color=INK, va="center")
right.set_yticks(ys)
right.set_yticklabels(labels, fontsize=8.8, color=INK)
right.set_xlim(-26, 34)
right.set_ylim(-0.75, len(keys) - 0.15)
right.set_xlabel("pass^4 delta (pp) with 95% interval", fontsize=9, color=MUTED)
right.set_title("All three contrasts UNRESOLVED — the 5pp bar sits inside the noise floor", fontsize=11.5,
                color=INK, loc="left", pad=12)
right.text(0.02, 0.04,
           "UNRESOLVED x3 · additive residue 0.00pp · $0.2523 (¥1.8), 1,958 calls",
           transform=right.transAxes, fontsize=8.2, color=MUTED)
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)

fig.tight_layout()
fig.savefig(OUT, dpi=150, facecolor="white")
print(f"wrote {OUT}")
