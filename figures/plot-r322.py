#!/usr/bin/env python3
"""R322: does the memory's content name the schema the question needs? A content-grounding audit.

Left — Mann-Whitney AUC over the 165 flipped rows for the eight deployable content features
(circles) and the four oracle diagnostics that read the gold query (diamonds), against the null
band 0.5 +/- 2 null standard errors. No deployable feature clears; the oracle diagnostics are
weak (grounded-share 0.587, Holm 0.211).

Right — paired delta of each descriptive stratum with its 95% interval. Rows whose served rules
name no table of the gold query read -5.12pp (raw p 0.035, one of six unadjusted cells), against
+0.78pp for rows that do; the deployable proxies ('names a database table', prescriptive) stay
unresolved.

Text — verdict `no-gate`: content mismatch is a real but small corner (16.56% of rows), and no
deployable content signal separates the rest.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r322-content-audit.png"
REPO = HERE.parent.parent / "microglia"
RECORD = REPO / "eval" / "results" / "poc-content-audit-r322.json"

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
oracle = report["oracle"]
strata = report["strata"]
n = report["n"]
null_se = report["nullSe"]
mde = report["mdePp"]
ceiling = report["ceiling"]["oracleDeltaPp"]
policies = sorted(report["policies"], key=lambda entry: entry["deltaPp"], reverse=True)
best = policies[0]

fig, (left, right) = plt.subplots(1, 2, figsize=(15.8, 6.6), gridspec_kw={"width_ratios": [1.12, 1.05]})
fig.patch.set_facecolor("white")

# ---- left: deployable features and oracle diagnostics against the null band ----------------
deployable = sorted(features, key=lambda entry: entry["auc"], reverse=True)
oracles = sorted(oracle, key=lambda entry: entry["auc"], reverse=True)
rows = [("deployable", entry) for entry in deployable] + [("oracle", entry) for entry in oracles]
ys = list(range(len(rows)))[::-1]
left.axvspan(0.5 - 2 * null_se, 0.5 + 2 * null_se, color="#fefcbf", alpha=0.65, zorder=0)
left.axvline(0.5, color="#a0aec0", linewidth=1.0, zorder=1)
for yi, (kind, entry) in zip(ys, rows):
    colour = BLUE if entry["auc"] >= 0.5 else RED
    marker = "o" if kind == "deployable" else "D"
    left.plot([0.5, entry["auc"]], [yi, yi], color="#cbd5e0", linewidth=1.3, zorder=2)
    left.plot(entry["auc"], yi, marker, color=colour, markersize=7.4 if kind == "deployable" else 6.4, zorder=3)
    offset = 0.010 if entry["auc"] >= 0.5 else -0.010
    align = "left" if entry["auc"] >= 0.5 else "right"
    label = f"{entry['auc']:.3f}  z {entry['z']:+.2f}  p {entry['p']:.3f}"
    if kind == "oracle":
        label += f"  Holm {entry['holm']:.3f}"
    left.text(entry["auc"] + offset, yi, label, fontsize=8.0, color=INK, va="center", ha=align)
left.set_yticks(ys)
left.set_yticklabels([f"{'◇ ' if kind == 'oracle' else ''}{entry['name']}" for kind, entry in rows], fontsize=9.3, color=INK)
left.set_xlim(0.325, 0.685)
left.set_ylim(-0.7, len(rows) - 0.3)
left.set_xlabel("AUC over 165 flipped rows (1 = gained, 0 = lost); band = ±2 null SE", fontsize=9.6, color=MUTED)
left.set_title(
    "No content feature separates a gain from a loss\n"
    "8 deployable features ∘ · Holm 0.836-1.000 · 4 oracle diagnostics ◇ (weak, none clears)",
    fontsize=11.4, color=INK, loc="left", pad=10,
)
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)

# ---- right: descriptive strata with 95% intervals -----------------------------------------
labels = [f"{entry['name']}\n{entry['value']}" for entry in strata]
x = list(range(len(strata)))
values = [entry["cell"]["deltaPp"] for entry in strata]
low = [entry["cell"]["deltaPp"] - entry["cell"]["ciLowPp"] for entry in strata]
high = [entry["cell"]["ciHighPp"] - entry["cell"]["deltaPp"] for entry in strata]
colours = [GREEN if value > 0 else (RED if value < 0 else "#a0aec0") for value in values]
right.bar(x, values, color=colours, width=0.62, zorder=3)
right.errorbar(x, values, yerr=[low, high], fmt="none", ecolor=INK, elinewidth=1.2, capsize=4, zorder=4)
right.axhline(0, color="#a0aec0", linewidth=1.0, zorder=2)
for xi, entry in zip(x, strata):
    value = entry["cell"]["deltaPp"]
    va = "bottom" if value >= 0 else "top"
    right.text(xi, value + (0.5 if value >= 0 else -0.5), f"{value:+.2f}pp", fontsize=8.3, color=INK,
               ha="center", va=va)
    right.text(xi, -14.2, f"n {entry['cell']['n']}\nMDE {entry['cell']['mdePp']:.1f}pp", fontsize=7.6,
               color=MUTED, ha="center", va="bottom")
right.set_xticks(x)
right.set_xticklabels(labels, fontsize=8.5, color=INK)
right.set_ylim(-14.5, 5.2)
right.set_ylabel("paired delta vs none (pp), 95% interval", fontsize=9.6, color=MUTED)
right.set_title(
    "Where rules name no gold table: −5.12pp on 254 rows\n"
    "yes 1,280 rows +0.78pp · raw p 0.035 (6 unadjusted cells)",
    fontsize=10.9, color=INK, loc="left", pad=10,
)
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)

fig.text(
    0.5, 0.062,
    f"n={n:,} · none {report['accuracy']['none']:.4f} / memory {report['accuracy']['memory']:.4f} · "
    f"delta {report['accuracy']['deltaPp']:+.2f}pp · oracle ceiling {ceiling:+.2f}pp · "
    f"MDE {mde:.2f}pp · null SE {null_se:.5f}",
    fontsize=9.4, color=INK, ha="center", va="center",
)
fig.text(
    0.5, 0.022,
    f"verdict {report['verdict']} · actionable {len(report['actionable'])} · best cross-fitted content gate "
    f"{best['feature']} {best['deltaPp']:+.2f}pp ({best['shareOfCeiling'] * 100:.2f}% of ceiling, "
    f"{best['kept']:,} rows kept)",
    fontsize=9.4, color=MUTED, ha="center", va="center",
)
fig.tight_layout(rect=(0, 0.095, 1, 1))
fig.savefig(OUT, dpi=170)
print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
