#!/usr/bin/env python3
"""R320: where the harm is — a mutation audit of the 1,534-question BIRD dev cell.

Left — every pre-registered stratum with its 95% interval and its own minimum detectable effect:
the overall cell, the two served-rule strata, and the four coverage bands. The yellow band marks
+/-5pp. Nothing clears its own resolution: the weakest coverage band is negative (-2.24pp
[-5.21, +0.74]) and the two-rule stratum is -1.18pp [-3.96, +1.60], both unresolved.

Right — the descriptive per-database scan (11 unadjusted intervals, so about half a false positive is
expected): superhero is the only cell whose interval excludes zero before any correction and is
labelled a candidate for the next registration, not a finding.

Text — mutation carries the effect: memory rewrote the SQL in 902 of 1,534 rows (58.80%) and the 632
unchanged rows flip no outcome; among the 165 flipped rows the rewrite is correct 49.09% of the time
[41.57%, 56.65%], a coin flip. Only 3 of 84 losses are execution failures.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r320-harm-audit.png"
REPO = HERE.parent.parent / "microglia"
RECORD = REPO / "eval" / "results" / "poc-harm-audit-r320.json"

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
AMBER = "#b7791f"
BLUE = "#2b6cb0"
GREEN = "#2f855a"
GRID = "#e2e8f0"

record = json.loads(RECORD.read_text())
report = record["report"]

# The overall cell is recomputed from the classes so the figure cannot drift from the record.
classes = report["classes"]
n = report["n"]
delta = (classes["gained"] - classes["lost"]) / n * 100
discordant = classes["gained"] + classes["lost"]
half_width = 1.96 * math.sqrt(discordant) / n * 100
mde = 2.802 * math.sqrt((discordant / n) / n) * 100
STRATA: list[tuple[str, float, float, float, float]] = [
    ("overall", delta, delta - half_width, delta + half_width, mde),
]
for entry in report["byServedRules"]:
    cell = entry["cell"]
    STRATA.append(
        (
            f"rules served = {entry['rules']}",
            cell["deltaPp"],
            cell["ciLowPp"],
            cell["ciHighPp"],
            cell["mdePp"],
        )
    )
for entry in report["byCoverage"]:
    cell = entry["cell"]
    high = "1" if entry["high"] is None else str(entry["high"])
    STRATA.append(
        (
            f"coverage [{entry['low']}, {high})",
            cell["deltaPp"],
            cell["ciLowPp"],
            cell["ciHighPp"],
            cell["mdePp"],
        )
    )

fig, (left, right) = plt.subplots(1, 2, figsize=(15.8, 6.4), gridspec_kw={"width_ratios": [1.25, 1]})
fig.patch.set_facecolor("white")

y = list(range(len(STRATA)))[::-1]
left.axvspan(-5, 5, color="#fefcbf", alpha=0.6, zorder=0)
for bound in (-5, 5):
    left.axvline(bound, color=AMBER, linestyle="--", linewidth=1.0, zorder=1)
left.axvline(0, color="#a0aec0", linewidth=1.0, zorder=1)
for yi, (label, point, low, high, mde_value) in zip(y, STRATA):
    colour = BLUE if label == "overall" else (GREEN if label.startswith("rules") else INK)
    left.errorbar(
        point,
        yi,
        xerr=[[point - low], [high - point]],
        fmt="o",
        color=colour,
        ecolor=colour,
        elinewidth=1.9,
        capsize=4,
        markersize=7,
        zorder=3,
    )
    left.plot([point - mde_value, point + mde_value], [yi - 0.28, yi - 0.28], color="#cbd5e0",
              linewidth=1.5, solid_capstyle="butt", zorder=2)
    left.text(max(high, point + mde_value) + 0.5, yi,
              f"{point:+.2f}pp [{low:+.2f}, {high:+.2f}]  MDE {mde_value:.2f}pp",
              fontsize=8.4, color=INK, va="center")
left.set_yticks(y)
left.set_yticklabels([row[0] for row in STRATA], fontsize=9.8, color=INK)
left.set_xlim(-9.4, 9.8)
left.set_ylim(-0.7, len(STRATA) - 0.3)
left.set_xlabel("delta vs none (pp), 95% paired interval; grey bar = minimum detectable effect",
                fontsize=9.8, color=MUTED)
left.set_title(
    "Every stratum sits inside its own resolution\n"
    "seven pre-registered strata · band = ±5pp · zero significant cells",
    fontsize=12.0, color=INK, loc="left", pad=10,
)
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)

# ---- right: descriptive per-database scan ------------------------------------------------
dbs = report["byDatabase"]
order = sorted(dbs, key=lambda entry: entry["cell"]["deltaPp"])
ys = list(range(len(order)))
for yi, entry in zip(ys, order):
    cell = entry["cell"]
    colour = BLUE if cell["deltaPp"] >= 0 else RED
    right.errorbar(
        cell["deltaPp"],
        yi,
        xerr=[[cell["deltaPp"] - cell["ciLowPp"]], [cell["ciHighPp"] - cell["deltaPp"]]],
        fmt="o",
        color=colour,
        ecolor=colour,
        elinewidth=1.8,
        capsize=3,
        markersize=6,
        zorder=3,
    )
    right.text(
        cell["ciHighPp"] + 0.5,
        yi,
        f"{cell['deltaPp']:+.2f}pp [{cell['ciLowPp']:+.2f}, {cell['ciHighPp']:+.2f}] n={cell['n']}",
        fontsize=7.6,
        color=INK,
        va="center",
    )
right.axvline(0, color="#a0aec0", linewidth=1.0, zorder=1)
right.set_yticks(ys)
right.set_yticklabels([entry["dbId"] for entry in order], fontsize=8.4, color=INK)
right.set_xlim(-15.5, 21.5)
right.set_xlabel("delta vs none (pp), 95% paired interval", fontsize=9.8, color=MUTED)
right.set_title(
    "Per-database scan: descriptive only\n"
    "11 unadjusted intervals · one candidate, no confirmatory claim",
    fontsize=11.4, color=INK, loc="left", pad=10,
)
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)

rule_stats = report["rules"]
execution = report["execution"]
mutation = report["mutation"]
fig.text(
    0.5,
    0.045,
    f"mutation carrier: {mutation['mutated']} of {n:,} rows rewritten ({mutation['rate'] * 100:.2f}%) · "
    f"{mutation['unchanged']} unchanged rows flip 0 outcomes · change precision "
    f"{mutation['precision'] * 100:.2f}% [{mutation['precisionLow'] * 100:.2f}%, {mutation['precisionHigh'] * 100:.2f}%] · "
    f"breakages {execution['breakages']}/{execution['lost']} ({execution['share'] * 100:.2f}%)\n"
    f"rule ledger: {rule_stats['served']} rules served · hurt {rule_stats['hurt']} · helped {rule_stats['helped']} · "
    f"hurt-only {rule_stats['hurtOnly']} · both {rule_stats['hurtAndHelped']} · "
    f"top-ten share {rule_stats['topTenShare'] * 100:.2f}% of {rule_stats['lossLinks']} loss links",
    ha="center",
    va="center",
    fontsize=8.6,
    color=MUTED,
    linespacing=1.5,
)
fig.tight_layout(rect=(0, 0.095, 1, 1))
fig.savefig(OUT, dpi=170)
print(OUT)
