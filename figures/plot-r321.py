#!/usr/bin/env python3
"""R321: can a usage-side gate recover the negative effect? The observable ceiling on BIRD dev.

Left — Mann-Whitney AUC for each of the eight pre-call features over the 165 flipped rows, with the
null band 0.5 +/- 2 null standard errors (0.4098, 0.5902). Every feature sits inside it; the
Holm-adjusted p is 1.0000 for all eight.

Right — the delta each cross-fitted threshold policy realises against `none`, beside the oracle
ceiling of +5.28pp (81 gained of 1,534) and the record's own MDE of 2.35pp. The best policy recovers
+0.46pp (8.64% of the ceiling).

Text — the record reads `no-gate`: a threshold on what the lane already observes cannot buy back the
negative effect, so the next spend has to create new information.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r321-gate-headroom.png"
REPO = HERE.parent.parent / "microglia"
RECORD = REPO / "eval" / "results" / "poc-gate-headroom-r321.json"

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
AMBER = "#b7791f"
BLUE = "#2b6cb0"
GREEN = "#2f855a"
GRID = "#e2e8f0"

record = json.loads(RECORD.read_text())
report = record["report"]
features = report["features"]
policies = sorted(report["policies"], key=lambda entry: entry["deltaPp"], reverse=True)
n = report["n"]
null_se = report["nullSe"]
mde = report["mdePp"]
ceiling = report["ceiling"]["oracleDeltaPp"]

fig, (left, right) = plt.subplots(1, 2, figsize=(15.8, 6.4), gridspec_kw={"width_ratios": [1.05, 1.15]})
fig.patch.set_facecolor("white")

# ---- left: AUC of the eight features against the null band ------------------------------
order = sorted(features, key=lambda entry: entry["auc"], reverse=True)
ys = list(range(len(order)))[::-1]
left.axvspan(0.5 - 2 * null_se, 0.5 + 2 * null_se, color="#fefcbf", alpha=0.65, zorder=0)
left.axvline(0.5, color="#a0aec0", linewidth=1.0, zorder=1)
for yi, entry in zip(ys, order):
    colour = BLUE if entry["auc"] >= 0.5 else RED
    left.plot([0.5, entry["auc"]], [yi, yi], color="#cbd5e0", linewidth=1.4, zorder=2)
    left.plot(entry["auc"], yi, "o", color=colour, markersize=8, zorder=3)
    offset = 0.012 if entry["auc"] >= 0.5 else -0.012
    align = "left" if entry["auc"] >= 0.5 else "right"
    left.text(
        entry["auc"] + offset,
        yi,
        f"{entry['auc']:.3f}  z {entry['z']:+.2f}  p {entry['p']:.3f}",
        fontsize=8.2,
        color=INK,
        va="center",
        ha=align,
    )
left.set_yticks(ys)
left.set_yticklabels([entry["name"] for entry in order], fontsize=9.8, color=INK)
left.set_xlim(0.335, 0.645)
left.set_ylim(-0.7, len(order) - 0.3)
left.set_xlabel("AUC over 165 flipped rows (1 = gained, 0 = lost); band = ±2 null SE", fontsize=9.6, color=MUTED)
left.set_title(
    "No pre-call feature separates a gain from a loss\n"
    "8 features · Holm-adjusted p = 1.0000 for all · none clears the gate",
    fontsize=11.8, color=INK, loc="left", pad=10,
)
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)

# ---- right: realised delta of each cross-fitted policy ----------------------------------
x = list(range(len(policies)))
values = [entry["deltaPp"] for entry in policies]
colours = [GREEN if value > 0 else (RED if value < 0 else "#a0aec0") for value in values]
right.bar(x, values, color=colours, width=0.62, zorder=3)
right.axhline(0, color="#a0aec0", linewidth=1.0, zorder=2)
right.axhline(ceiling, color=GREEN, linestyle="--", linewidth=1.4, zorder=1)
right.text(len(policies) - 0.45, ceiling + 0.18, f"oracle ceiling {ceiling:+.2f}pp", fontsize=8.4,
           color=GREEN, ha="right", va="bottom")
right.axhspan(-mde, mde, color="#fefcbf", alpha=0.55, zorder=0)
for bound in (-mde, mde):
    right.axhline(bound, color=AMBER, linestyle=":", linewidth=1.0, zorder=1)
right.text(-0.45, mde + 0.16, f"MDE ±{mde:.2f}pp", fontsize=8.4, color=AMBER, ha="left", va="bottom")
for xi, entry in zip(x, policies):
    value = entry["deltaPp"]
    va = "bottom" if value >= 0 else "top"
    right.text(xi, value + (0.12 if value >= 0 else -0.12), f"{value:+.2f}", fontsize=8.2, color=INK,
               ha="center", va=va)
right.set_xticks(x)
right.set_xticklabels([entry["feature"] for entry in policies], rotation=24, ha="right", fontsize=8.8, color=INK)
right.set_ylim(-1.8, 6.4)
right.set_ylabel("realised delta vs none (pp)", fontsize=9.6, color=MUTED)
right.set_title(
    "Best cross-fitted gate recovers +0.46pp of a +5.28pp ceiling\n"
    "when-overlap ≤ 0.263 · 1,029 rows kept · 58 gained, 51 lost · 8.64% of ceiling",
    fontsize=11.4, color=INK, loc="left", pad=10,
)
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)

fig.text(
    0.5,
    0.045,
    f"n={n:,} · none {report['accuracy']['none'] * 100:.2f}% vs memory {report['accuracy']['memory'] * 100:.2f}% "
    f"(delta {report['accuracy']['deltaPp']:+.2f}pp) · oracle accuracy {report['ceiling']['oracleAccuracy'] * 100:.2f}% · "
    f"oracle ceiling {ceiling:+.2f}pp · MDE {mde:.2f}pp · null SE {null_se:.4f}\n"
    f"verdict: {report['verdict']} · actionable features: {len(report['actionable'])} · "
    f"highest AUC {order[0]['auc']:.4f} ({order[0]['name']}, z {order[0]['z']:+.2f}, Holm p 1.0000)",
    ha="center",
    va="center",
    fontsize=8.6,
    color=MUTED,
    linespacing=1.5,
)
fig.tight_layout(rect=(0, 0.095, 1, 1))
fig.savefig(OUT, dpi=170)
print(OUT)
