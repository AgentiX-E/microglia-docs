#!/usr/bin/env python3
"""R323: does the ALFWorld pack gain travel to a second backbone, deepseek-v4-pro?

Left — accuracy on the 274 games for the four cells of the 2x2 model x pack design, with
Wilson 95% intervals: deepseek-flash without/with the pack (R186) and deepseek-v4-pro
without/with the pack (R323). The gain is positive on both backbones and larger on the weaker
one (+24.45pp -> +37.96pp), while the weaker backbone stays far below the stronger one.

Right — the same four cells on accuracy x cost: x is the arm's own off-peak bill over 274
games (USD), y is success@1. The pro control is the most expensive arm and the least accurate;
the pack lowers both cost and failure on both backbones.

Text — registered R1 and R3 misses: the point estimate sits above the [+9.8,+31.8] band and
22,657 calls exceed the 16,000 cap because the weaker control spends 47.8 calls a game.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r323-alfworld-backbone.png"
REPO = HERE.parent.parent / "microglia"
PRO = json.loads((REPO / "eval" / "results" / "history" / "alfworld-r323-reading.json").read_text())
FLASH = json.loads((REPO / "eval" / "results" / "history" / "alfworld-r186-reading.json").read_text())

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
GREEN = "#2f855a"
GRID = "#e2e8f0"

def wilson(k: int, n: int) -> tuple[float, float]:
    z = 1.959963984540054
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return centre - half, centre + half

pro_reading = PRO["readings"][0]
flash_reading = next(r for r in FLASH["readings"]
                     if r["treatment"] == "always-in@kind+anyline" and r["control"] == "none@anyline")

cells = [
    ("flash", "none", "deepseek-flash\nnone", flash_reading["wins"]["none@anyline"], 274,
     0.4244, MUTED),
    ("flash", "pack", "deepseek-flash\n+ pack", flash_reading["wins"]["always-in@kind+anyline"], 274,
     0.2085, BLUE),
    ("pro", "none", "deepseek-v4-pro\nnone", pro_reading["wins"]["none@anyline"], 274,
     2.7967, MUTED),
    ("pro", "pack", "deepseek-v4-pro\n+ pack", pro_reading["wins"]["always-in@kind+anyline"], 274,
     1.7857, GREEN),
]

fig, (left, right) = plt.subplots(1, 2, figsize=(15.8, 6.6), gridspec_kw={"width_ratios": [1.1, 1.05]})
fig.patch.set_facecolor("white")

# ---- left: accuracy bars with Wilson intervals --------------------------------------------
xs = [0, 1, 3, 4]
for x, (_, _, label, wins, games, _, colour) in zip(xs, cells):
    rate = wins / games * 100
    lo, hi = wilson(wins, games)
    lo, hi = lo * 100, hi * 100
    left.bar(x, rate, color=colour, width=0.66, alpha=0.88, zorder=3)
    left.errorbar(x, rate, yerr=[[rate - lo], [hi - rate]], fmt="none", ecolor=INK, elinewidth=1.2,
                  capsize=4, zorder=4)
    left.text(x, hi + 2.2, f"{rate:.2f}%\n{wins}/{games}", fontsize=8.5, color=INK, ha="center", va="bottom")
left.axhline(0, color="#a0aec0", linewidth=1.0, zorder=2)
left.text(0.5, 121, "flash  +24.45 pp", fontsize=9.2, color=BLUE, ha="center")
left.text(3.5, 121, "pro  +37.96 pp", fontsize=9.2, color=GREEN, ha="center")
left.plot([0, 1], [116, 116], color=BLUE, linewidth=1.0)
left.plot([0, 0], [113, 116], color=BLUE, linewidth=1.0)
left.plot([1, 1], [113, 116], color=BLUE, linewidth=1.0)
left.plot([3, 4], [116, 116], color=GREEN, linewidth=1.0)
left.plot([3, 3], [113, 116], color=GREEN, linewidth=1.0)
left.plot([4, 4], [113, 116], color=GREEN, linewidth=1.0)
left.set_xticks(xs)
left.set_xticklabels([cell[2] for cell in cells], fontsize=9.0, color=INK)
left.set_ylim(0, 132)
left.set_ylabel("success@1 on 274 ALFWorld games (%)", fontsize=9.6, color=MUTED)
left.set_title(
    "The pack travels, and grows where the backbone is weaker\n"
    "flash 71.90 -> 96.35% · pro 5.84 -> 43.80% · Wilson 95% intervals",
    fontsize=11.2, color=INK, loc="left", pad=10,
)
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)

# ---- right: accuracy x cost ---------------------------------------------------------------
for (lane, kind, label, wins, games, usd, colour) in cells:
    rate = wins / games * 100
    x = usd
    right.scatter(x, rate, s=90, color=colour, zorder=4, edgecolor="white", linewidth=1.0)
    dx = 0.05 if lane == "flash" else -0.05
    ha = "left" if lane == "flash" else "right"
    name = "deepseek-flash" if lane == "flash" else "deepseek-v4-pro"
    offsets = {
        ("flash", "pack"): (0.25, 78, "left"),
        ("flash", "none"): (0.50, 50, "left"),
        ("pro", "pack"): (1.25, 62, "right"),
        ("pro", "none"): (1.55, 23, "right"),
    }
    ox, oy, oha = offsets[(lane, kind)]
    right.annotate(
        f"{name}\n{'none' if kind == 'none' else '+ pack'}\n{rate:.2f}% · \${usd:.3f}",
        (x, rate), xytext=(ox, oy),
        fontsize=8.0, color=INK, ha=oha, va="center",
        arrowprops=dict(arrowstyle="-", color="#cbd5e0", linewidth=1.0),
    )
right.plot([0.2085, 1.7857], [96.35, 43.80], color=BLUE, linewidth=1.1, linestyle="--", alpha=0.55, zorder=2)
right.plot([0.4244, 2.7967], [71.90, 5.84], color=MUTED, linewidth=1.1, linestyle="--", alpha=0.55, zorder=2)
right.set_xscale("log")
right.set_xlim(0.16, 4.4)
right.set_ylim(-6, 110)
right.set_xlabel("arm's own off-peak bill over 274 games (USD, log scale)", fontsize=9.6, color=MUTED)
right.set_ylabel("success@1 (%)", fontsize=9.6, color=MUTED)
right.set_title(
    "Accuracy × cost: neither pro arm beats either flash arm\n"
    "pro + pack \\$1.786 · pro none \\$2.797 · flash + pack \\$0.209 · flash none \\$0.424",
    fontsize=10.9, color=INK, loc="left", pad=10,
)
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(color=GRID, linewidth=0.8, zorder=0)

fig.text(
    0.5, 0.062,
    f"R323: 120/274 vs 16/274 · paired +37.96pp [+31.75, +44.16], p=0.0, mde 10.92pp · "
    f"held-out +33.58pp, seen +42.14pp · engagement 97.08%, harm 1.88%",
    fontsize=9.3, color=INK, ha="center", va="center",
)
fig.text(
    0.5, 0.022,
    f"16 slices, all deepseek-v4-pro, pricing.matches:true, off_peak · $4.5823 ≈ ¥32.99 over 22,657 calls "
    f"(R1 band miss: +6.16pp above upper bound; R3 call cap miss: 1.42x) · easy stratum -31.25pp (5/16 lost)",
    fontsize=9.0, color=MUTED, ha="center", va="center",
)
fig.tight_layout(rect=(0, 0.095, 1, 1))
fig.savefig(OUT, dpi=170)
print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
