#!/usr/bin/env python3
"""R329: cross-task memory-harm comparability, from the committed artefact.

Left  — repair-per-break exchange ratio on ALFWorld and BIRD, with the 1.0 break-even line and
        the 1.393 rate-parity hurdle measured on BIRD. ALFWorld sits far above break-even (memory
        pays); BIRD sits below it (memory costs more than it returns).
Right — the paired net effect with its own published interval: ALFWorld positive, BIRD negative.
        The two intervals are NOT compared by width (different harnesses); only the sign is shared.

The point: memory harm is not one mechanism. On ALFWorld it is a usage-side terminal no-op stall
that co-occurs with flips but leaves a net positive effect; on BIRD it is a content-side imported
identifier plus a gate that recovers only 19% of its ceiling, leaving a net negative effect. Zero
model calls, CNY 0 spent.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r329-cross-task-harm.png"
REPO = HERE.parent.parent / "microglia"
RECORD = json.loads((REPO / "eval" / "results" / "poc-cross-task-harm-r329.json").read_text())

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"      # harm / negative
GREEN = "#2f855a"    # benefit / positive
AMBER = "#b7791f"    # break-even reference
GRID = "#e2e8f0"

tasks = {t["task"]: t for t in RECORD["tasks"]}
alf = tasks["alfworld"]
bird = tasks["bird"]

alf_ex = alf["exchange"]["countExchange"]
bird_ex = bird["exchange"]["countExchange"]
# The published BIRD parity hurdle (required repair rate / break rate).
bird_hurdle = 1.3932

fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(12, 5.2))
fig.suptitle("R329 — Memory harm is not one mechanism (zero-call, ¥0)", fontsize=13.5, fontweight="bold", color=INK)

# ---- Left: exchange ratio ----
names = ["ALFWorld\nsuccess@1", "BIRD\nexec. accuracy"]
exchanges = [alf_ex, bird_ex]
colors = [GREEN if alf_ex >= 1 else RED, GREEN if bird_ex >= 1 else RED]
bars = ax_l.bar(names, exchanges, color=colors, width=0.55, zorder=3)
ax_l.axhline(1.0, color=AMBER, linestyle="--", linewidth=1.6, zorder=2)
ax_l.axhline(bird_hurdle, color=MUTED, linestyle=":", linewidth=1.4, zorder=2)
# ALFWorld dwarfs the scale; log axis keeps all values legible on one panel.
ax_l.set_yscale("log")
ax_l.set_ylim(0.7, 60)
ax_l.set_ylabel("repairs per break (log scale)", fontsize=10, color=INK)
for bar, val in zip(bars, exchanges):
    ax_l.text(bar.get_x() + bar.get_width() / 2, val * 1.15, f"{val:.3g}", ha="center", va="bottom", fontsize=11, fontweight="bold", color=INK)
ax_l.set_title("Exchange ratio — does memory pay?", fontsize=11.5, color=INK)
ax_l.grid(axis="y", color=GRID, zorder=0)
ax_l.set_axisbelow(True)
# Reference-line labels in axes-fraction coordinates, parked at the far left clear of both bars.
ax_l.text(0.02, 1.06, "break-even 1.0", color=AMBER, fontsize=8.4, ha="left", va="bottom",
          transform=ax_l.get_yaxis_transform())
ax_l.text(0.02, 1.5, "BIRD parity 1.393", color=MUTED, fontsize=8.2, ha="left", va="bottom",
          transform=ax_l.get_yaxis_transform())

# ---- Right: net effect with intervals ----
labels = ["ALFWorld\nnet success", "BIRD\nnet accuracy"]
nets = [alf["netPp"], bird["netPp"]]
los = [alf["netInterval"]["lowPct"] - alf["netPp"], bird["netInterval"]["lowPct"] - bird["netPp"]]
his = [alf["netInterval"]["highPct"] - alf["netPp"], bird["netInterval"]["highPct"] - bird["netPp"]]
ypos = [1, 0]
for y, net, lo, hi, col in zip(ypos, nets, los, his, [GREEN, RED]):
    ax_r.errorbar(net, y, xerr=[[abs(lo)], [hi]], fmt="o", color=col, ecolor=col, capsize=6, markersize=10, zorder=3)
ax_r.axvline(0, color=INK, linewidth=1.2, zorder=2)
ax_r.set_yticks(ypos)
ax_r.set_yticklabels(labels, fontsize=10)
ax_r.set_xlabel("paired net effect (percentage points)", fontsize=10, color=INK)
ax_r.set_title("Net effect — opposite directions, intervals exclude 0", fontsize=11.5, color=INK)
ax_r.grid(axis="x", color=GRID, zorder=0)
# Annotate with the exact interval text from the record.
ax_r.text(alf["netPp"], 0.18, f"{alf['netPp']:+.2f}pp  [{alf['netInterval']['lowPct']:.2f}, {alf['netInterval']['highPct']:.2f}]", ha="center", fontsize=9, color=GREEN)
ax_r.text(bird["netPp"], 1.18, f"{bird['netPp']:.2f}pp  [{bird['netInterval']['lowPct']:.2f}, {bird['netInterval']['highPct']:.2f}]", ha="center", va="top", fontsize=9, color=RED)

# Mechanism annotations.
ax_l.text(0.5, -0.24,
          "ALFWorld: usage-side stall, net positive   |   BIRD: content-side + weak gate, net negative",
          transform=ax_l.transAxes, ha="center", fontsize=8.5, color=MUTED,
          bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID))

fig.tight_layout(rect=(0, 0.02, 1, 0.95))
fig.savefig(OUT, dpi=160, bbox_inches="tight")
print(f"wrote {OUT}")
