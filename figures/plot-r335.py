#!/usr/bin/env python3
"""R335: the two remaining zero-call G1 cost levers, from committed artefacts.

Panel A — judge cost cascade (left): baseline vs cascade calls, input and output tokens, from
          poc-judge-cost-cascade-r335.json. Paying an LLM judge per rubric per check is the baseline;
          a cheap prefilter plus composite scoring plus compact output is the cascade.
Panel B — conservative lever stacking (middle): prefix-cache + batch + off-peak, from
          poc-prefix-batch-schedule-r335.json. The honest conservative bill is compared with the
          naive multiplication of headline discounts (~1% folklore) that no provider honours.
Panel C — accuracy x token-cost frontier (right): which architecture occupies which corner of
          long-horizon memory evaluation, product type distinguished. Competitor numbers are
          published/self-reported, are reference only, and are NOT microglia scores. microglia
          itself claims no public leaderboard rank; its contribution is the zero-call falsifiable
          evidence chain. Zero model calls, CNY 0 spent this round.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r335-cost-cascade-and-frontier.png"
REPO = HERE.parent.parent / "microglia"
JUDGE = json.loads((REPO / "eval" / "results" / "poc-judge-cost-cascade-r335.json").read_text())
SCHED = json.loads((REPO / "eval" / "results" / "poc-prefix-batch-schedule-r335.json").read_text())

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
GREEN = "#2f855a"
AMBER = "#b7791f"
BLUE = "#2b6cb0"
GRID = "#e2e8f0"

fig, axes = plt.subplots(1, 3, figsize=(18, 5.4))
fig.suptitle("R335 — Zero-call cost levers + competitive frontier (CNY 0)", fontsize=14, fontweight="bold", color=INK)

# ---- Panel A: judge cascade ----
ax = axes[0]
t = JUDGE["totals"]
labels = ["LLM calls", "Input tokens", "Output tokens"]
baseline = [t["baselineCalls"], t["baselineInputTokens"], t["baselineOutputTokens"]]
cascade = [t["cascadeCalls"], t["cascadeInputTokens"], t["cascadeOutputTokens"]]
# Scale each pair to its own baseline (100) so different units share one axis.
base_pct = [100, 100, 100]
casc_pct = [100 * c / b for b, c in zip(baseline, cascade)]
x = range(len(labels))
w = 0.36
ax.bar([i - w / 2 for i in x], base_pct, w, label="baseline (per-rubric judge)", color=RED, zorder=3)
ax.bar([i + w / 2 for i in x], casc_pct, w, label="cascade (prefilter+composite+toon)", color=GREEN, zorder=3)
ax.set_xticks(list(x))
ax.set_xticklabels(labels, fontsize=10)
ax.set_ylabel("% of baseline (per metric)", fontsize=10, color=INK)
ax.set_title("A · Judge cost cascade\nprefilter 0.75, verdict change 8.33%", fontsize=11, color=INK)
for i, v in enumerate(casc_pct):
    ax.text(i + w / 2, v + 2, f"{v:.1f}", ha="center", fontsize=9, fontweight="bold", color=GREEN)
ax.legend(fontsize=8, loc="upper right")
ax.grid(axis="y", color=GRID, zorder=0)
ax.set_axisbelow(True)

# ---- Panel B: conservative lever stacking ----
ax = axes[1]
c = SCHED["cost"]
bars = ax.bar(
    ["baseline", "conservative\n(cache+batch+offpeak)", "naive\n(multiplied)"],
    [c["baselineCost"], c["optimizedCost"], c["naiveStackedCost"]],
    color=[RED, GREEN, AMBER], width=0.6, zorder=3,
)
ax.set_ylabel("cost units per workload", fontsize=10, color=INK)
ax.set_title("B · Conservative stacking, not 1% folklore\nschedule factor 0.5 (two 0.5 levers do not multiply)", fontsize=11, color=INK)
for bar, val, pct in zip(bars, [c["baselineCost"], c["optimizedCost"], c["naiveStackedCost"]],
                         [0, c["conservativeSavingPct"], c["naiveStackedSavingPct"]]):
    tag = "baseline" if pct == 0 else f"-{pct:.1f}%"
    ax.text(bar.get_x() + bar.get_width() / 2, val + 0.05, tag, ha="center", fontsize=9.5, fontweight="bold", color=INK)
ax.text(0.5, 0.06, "naive product is a labelled counterexample, not a bill a provider honours",
        transform=ax.transAxes, ha="center", fontsize=8, color=MUTED,
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID))
ax.grid(axis="y", color=GRID, zorder=0)
ax.set_axisbelow(True)

# ---- Panel C: accuracy x token-cost frontier ----
ax = axes[2]
# Published / self-reported numbers from the 2026-12 memory-leaderboard snapshot.
# (label, long-horizon accuracy %, mean tokens per retrieval (thousands), product type)
pts = [
    ("MemOS", 89.2, 5.4, "open"),
    ("EverOS", 82.75, 8.559, "open"),
    ("Hindsight", 81.99, 9.0, "open"),
    ("Mem0 cloud", 77.68, 17.395, "closed"),
    ("Letta", 77.12, 14.188, "open"),
    ("Supermemory", 73.53, 15.238, "closed"),
    ("Zep/Graphiti", 79.8, 1.862, "open"),
    ("Recalld", 87.8, 0.46, "closed"),
]
for label, acc, tok, kind in pts:
    col = BLUE if kind == "open" else AMBER
    marker = "o" if kind == "open" else "s"
    ax.scatter(tok, acc, s=110, color=col, marker=marker, zorder=3, edgecolor="white", linewidth=0.8)
    ax.annotate(label, (tok, acc), xytext=(4, 4), textcoords="offset points", fontsize=8.4, color=INK)
ax.set_xlabel("mean tokens per retrieval (thousands, ↓ cheaper)", fontsize=10, color=INK)
ax.set_ylabel("long-horizon memory accuracy (%, reference)", fontsize=10, color=INK)
ax.set_xlim(-1, 20.5)
ax.set_title("C · Accuracy × cost frontier (published, not microglia)\nblue=open self-host · amber=closed cloud", fontsize=11, color=INK)
ax.grid(color=GRID, zorder=0)
ax.set_axisbelow(True)
ax.text(0.02, 0.04, "microglia: no public rank; contribution = zero-call falsifiable evidence chain",
        transform=ax.transAxes, ha="left", fontsize=8, color=MUTED,
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID))

fig.tight_layout(rect=(0, 0.02, 1, 0.94))
fig.savefig(OUT, dpi=160, bbox_inches="tight")
print(f"wrote {OUT}")
