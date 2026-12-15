#!/usr/bin/env python3
"""R319: the full BIRD dev cell (1,534 questions) with an auditable usage bill.

Left — the paired `full vs none` interval of the R319 full dev run (-0.20pp [-1.83, 1.43], p=0.8763,
MDE 2.35pp, resolved-null) drawn beside the three R300 800-question contrasts so the resolution of the
whole BIRD dev lane is read at one scale; the dashed lines mark the 5pp noise bar.

Right — what the run cost: 5,173 calls over 1,534 questions, 71.21% cache hit, USD 0.4603 (CNY 3.3130)
off-peak, versus the R300 800-question cell; per-question calls and USD are compared directly because
the two runs differ in both sample and arms. Closing `gap/bird-full-dev` moves the matrix from 7 gaps to 6.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r319-bird-full-dev.png"
REPO = HERE.parent.parent / "microglia"
FULL = REPO / "eval" / "results" / "poc-sota-bird-dev-R319-bird-dev-bill.json"
R300 = REPO / "eval" / "results" / "poc-sota-bird-dev-R300-aggregate-screen.json"
MATRIX = REPO / "eval" / "results" / "poc-public-matrix-r319.json"

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
AMBER = "#b7791f"
BLUE = "#2b6cb0"
GREEN = "#2f855a"
SLATE = "#4a5568"
GRID = "#e2e8f0"

full = json.loads(FULL.read_text())
r300 = json.loads(R300.read_text())
matrix = json.loads(MATRIX.read_text())

r300_full = next(a for a in r300["arms"] if a["arm"] == "full")
r300_one = next(a for a in r300["arms"] if a["arm"] == "full-one")
r300_decl = next(a for a in r300["arms"] if a["arm"] == "full-declarative")
r319 = full["arms"][0]

ROWS = [
    ("R319 full dev 1,534: full vs none", r319["delta_pp"], r319["ci_low_pp"], r319["ci_high_pp"], BLUE),
    ("R300 800: full vs none", r300_full["delta_pp"], r300_full["ci_low_pp"], r300_full["ci_high_pp"], SLATE),
    ("R300 800: full-declarative vs none", r300_decl["delta_pp"], r300_decl["ci_low_pp"], r300_decl["ci_high_pp"], SLATE),
    ("R300 800: full-one vs none", r300_one["delta_pp"], r300_one["ci_low_pp"], r300_one["ci_high_pp"], AMBER),
]

fig, (left, right) = plt.subplots(1, 2, figsize=(15.6, 6.2), gridspec_kw={"width_ratios": [1.45, 1]})
fig.patch.set_facecolor("white")

# ---- left: paired intervals across the BIRD dev lane ---------------------------------------
y = list(range(len(ROWS)))[::-1]
left.axvline(0, color=INK, linewidth=1.0, zorder=1)
for bound in (-5, 5):
    left.axvline(bound, color=GRID, linestyle="--", linewidth=1.1, zorder=0)
for yi, (label, delta, low, high, colour) in zip(y, ROWS):
    left.plot([low, high], [yi, yi], color=colour, linewidth=2.2, zorder=3)
    left.plot([delta], [yi], marker="o", markersize=8, color=colour, zorder=4)
    left.text(high + 0.25, yi, f"{delta:+.2f}pp [{low:+.2f}, {high:+.2f}]", va="center", ha="left",
              fontsize=9.8, color=INK)
left.set_yticks(y)
left.set_yticklabels([row[0] for row in ROWS], fontsize=10.2, color=INK)
left.set_xlim(-6.4, 9.2)
left.set_xlabel("delta vs none (pp), 95% McNemar interval", fontsize=10.5, color=INK)
left.set_title(
    f"BIRD dev paired contrasts: all resolved-null\n"
    f"R319 full dev -0.20pp [−1.83, +1.43], p=0.8763, MDE 2.35pp",
    fontsize=12.5, color=INK, loc="left", pad=10,
)
left.grid(axis="x", color=GRID, zorder=0)
left.set_axisbelow(True)
for spine in ("top", "right"):
    left.spines[spine].set_visible(False)
left.spines["left"].set_color(GRID)
left.spines["bottom"].set_color(GRID)


# ---- right: what the bill buys -----------------------------------------------------------
cases = [
    ("R319 full dev (1,534 q,\n2 arms)", 1534, full["calls"], full["usage"]["usd"], GREEN),
    ("R300 800 (800 q,\n4 arms)", 800, r300["calls"], r300["usage"]["usd"], SLATE),
]
metric_names = ["calls / question", "USD / question (milli-USD)"]
x = [0, 1]
width = 0.34
calls_per = [c[2] / c[1] for c in cases]
usd_milli = [c[3] / c[1] * 1000 for c in cases]
b1 = right.bar([i - width / 2 for i in x], calls_per, width, color=BLUE, zorder=3)
b2 = right.bar([i + width / 2 for i in x], usd_milli, width, color=AMBER, zorder=3)
for bars, fmt in ((b1, "{:.2f}"), (b2, "{:.2f}")):
    for bar in bars:
        right.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.12, fmt.format(bar.get_height()),
                   ha="center", va="bottom", fontsize=9.8, color=INK, fontweight="bold")
right.set_xticks(x)
right.set_xticklabels([c[0] for c in cases], fontsize=9.8, color=INK)
right.set_ylabel("per question", fontsize=10.5, color=INK)
right.set_title(
    "What the full-dev bill buys\n"
    "USD 0.4603 (CNY 3.3130) · 5,173 calls · 71.21% cache hit · 13/13 gates",
    fontsize=12.5, color=INK, loc="left", pad=10,
)
right.grid(axis="y", color=GRID, zorder=0)
right.set_axisbelow(True)
for spine in ("top", "right"):
    right.spines[spine].set_visible(False)
right.spines["left"].set_color(GRID)
right.spines["bottom"].set_color(GRID)
right.set_ylim(0, max(calls_per + usd_milli) * 1.32)
right.legend([b1, b2], metric_names, frameon=False, fontsize=9.4, loc="upper right")
census = matrix["census"]
fig.tight_layout(rect=(0, 0.045, 1, 1))
fig.text(0.5, 0.012,
         f"dashed lines: ±5pp resolution bar · R319 accuracy 55.08% with memory vs 55.28% without "
         f"(81 gained, 84 lost of 1,534) · matrix now: {census['contrasts']} contrasts · "
         f"{census['qcri']['complete']}/{census['qcri']['rows']} QCRI · {census['gaps']} gaps · "
         f"${census['cost']['usd']:.4f} (CNY {census['cost']['cny']:.4f}) over {census['cost']['calls']} calls",
         ha="center", va="bottom", fontsize=9.4, color=MUTED)
fig.savefig(OUT, dpi=170, bbox_inches="tight", facecolor="white")
print(f"wrote {OUT}")
