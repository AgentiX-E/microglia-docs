#!/usr/bin/env python3
"""R337: proactive-interference (PI-LLM) gate replicated at zero model cost, from committed records.

Panel A — log-linear reliability decay (left): recall reliability R(d)=base-slope*log2(1+d) plotted
          over same-key update depth, with fixture-measured points. Colour marks the error-stage
          shift RECENCY (shallow) -> PRIMACY (deep): as competing versions accumulate, errors drift
          from the second-newest toward the earliest value — the "unable to forget" harm.
Panel B — insertion bias + compaction recovery (middle): the maintenance mix (insert/update/delete)
          is insertion-heavy (b=0.82 > 0.80 ceiling), which is the harm source. Compacting competing
          versions (update/delete rather than insert) recovers reliability G(d), monotone in depth;
          a "forget the old values" instruction is inert (actual gain 0 despite claims).
Panel C — accuracy x token-cost frontier (right): published/self-reported competitor numbers,
          product type distinguished (blue=open self-host, amber=closed cloud). PI-LLM and MINTEval
          are added as interference-lens reference annotations (NOT microglia scores). microglia
          claims no public leaderboard rank; its contribution is the zero-call falsifiable evidence
          chain. Zero model calls, CNY 0 spent this round.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r337-proactive-interference-gate.png"
REPO = HERE.parent.parent / "microglia"
REC = json.loads((REPO / "eval" / "results" / "poc-proactive-interference-gate-r337.json").read_text())
CFG = REC["config"]

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
GREEN = "#2f855a"
AMBER = "#b7791f"
BLUE = "#2b6cb0"
GRID = "#e2e8f0"

keys = {k["id"]: k for k in REC["keys"]}
base = CFG["baseReliability"]
slope = CFG["decaySlope"]
mid = CFG["stageMidpoint"]
STAGE_COLOR = {"RECENCY": BLUE, "PRIMACY": RED}

fig, axes = plt.subplots(1, 3, figsize=(18, 5.4))
fig.suptitle("R337 — proactive-interference gate (PI-LLM), zero model calls (CNY 0)",
             fontsize=14, fontweight="bold", color=INK)

# ---- Panel A: log-linear reliability decay + error-stage shift ----
ax = axes[0]
xs = [d for d in range(0, 12)]
ys = [max(0.0, min(1.0, base - slope * math.log2(1 + d))) for d in xs]
ax.plot(xs, ys, color=MUTED, linestyle="--", linewidth=1.6, zorder=2,
        label="R(d)=base-slope*log2(1+d)")
for kid, k in keys.items():
    col = STAGE_COLOR[k["errorStage"]]
    ax.scatter(k["updateDepth"], k["measuredReliability"], s=130, color=col,
               zorder=4, edgecolor="white", linewidth=0.8)
    ax.annotate(f"{kid}\n{k['errorStage']}", (k["updateDepth"], k["measuredReliability"]),
                xytext=(5, 5), textcoords="offset points", fontsize=7.8, color=col)
ax.axvline(mid, color=GRID, linewidth=1)
ax.text(0.05, 0.95, f"error-stage midpoint = {mid}", transform=ax.transAxes,
        fontsize=8.5, color=MUTED, va="top")
ax.text(0.5, 0.05, "same key re-updated -> recall decays; errors drift RECENCY -> PRIMACY",
        transform=ax.transAxes, ha="center", fontsize=7.8, color=MUTED,
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID))
ax.set_xlabel("same-key update depth d", fontsize=10, color=INK)
ax.set_ylabel("recall reliability R(d)", fontsize=10, color=INK)
ax.set_xlim(-0.4, 11.5)
ax.set_ylim(0.2, 1.03)
ax.set_title("A · Log-linear decay + error-stage shift\nblue=RECENCY · red=PRIMACY",
             fontsize=11, color=INK)
ax.grid(color=GRID, zorder=0)
ax.set_axisbelow(True)

# ---- Panel B: insertion bias (top) + compaction recovery (bottom) ----
ax = axes[1]
ax.set_title("B · Insertion-heavy maintenance = harm source\ncompaction recovers; 'forget' instruction is inert (gain 0)",
             fontsize=11, color=INK)
# Top half: stacked maintenance-operation mix, drawn in axes fraction [0,1] y-band [0.58,0.9].
ops = CFG["ops"]
tot = ops["inserts"] + ops["updates"] + ops["deletes"]
segs = [("insert", ops["inserts"], RED), ("update", ops["updates"], GREEN), ("delete", ops["deletes"], BLUE)]
left = 0.0
for name, val, col in segs:
    w = val / tot
    ax.barh(0.74, w, left=left, height=0.16, color=col, zorder=3)
    ax.text(left + w / 2, 0.74, f"{name}\n{val}", ha="center", va="center",
            fontsize=8.2, color="white", fontweight="bold")
    left += w
ax.text(0.5, 0.94, f"insertion bias b = {REC['totals']['insertionBias']} (ceiling {REC['totals']['insertionCeiling']})",
        transform=ax.transAxes, ha="center", fontsize=9, color=RED, fontweight="bold")
# Bottom half: compaction-gain bars in axes fraction y-band [0.05,0.5], mapped via a twin scale.
ks_sorted = sorted((k for k in REC["keys"] if k["compactionGain"] > 0), key=lambda k: k["updateDepth"])
gains = [k["compactionGain"] for k in ks_sorted]
labels = [k["id"].replace("k-", "") for k in ks_sorted]
xpos = list(range(len(gains)))
bars = ax.bar(xpos, [g * 0.9 for g in gains], bottom=0.0, width=0.6, color=GREEN, zorder=3)
for x, g in zip(xpos, gains):
    ax.text(x, g * 0.9 + 0.02, f"+{g:.2f}", ha="center", fontsize=8, color=GREEN, fontweight="bold")
ax.set_xticks(xpos)
ax.set_xticklabels(labels, fontsize=7.8)
ax.text(0.5, 0.30, "compaction gain by depth (monotone ↑)",
        transform=ax.transAxes, ha="center", fontsize=7.6, color=MUTED)
ax.set_xlim(-0.7, len(gains) - 0.3)
ax.set_ylim(0, 1.0)
ax.set_yticks([])

# ---- Panel C: accuracy x token-cost frontier ----
ax = axes[2]
# Published / self-reported numbers from the 2026-12 memory-leaderboard snapshot.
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
# Interference-lens reference annotations (not microglia scores, no token figure published).
ax.scatter(1.6, 72.0, s=200, color=RED, marker="*", zorder=4, edgecolor="white", linewidth=0.8)
ax.annotate("PI-LLM GPT-5 high interference", (1.6, 72.0), xytext=(8, 6),
            textcoords="offset points", fontsize=7.4, color=RED)
ax.text(0.53, 0.97,
        "PI-LLM: recall decays with same-key updates\nMINTEval: 7 systems mean 27.9% under interference\n"
        "microglia: no public rank; zero-call falsifiable chain",
        transform=ax.transAxes, ha="left", va="top", fontsize=7.3, color=MUTED,
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID))
ax.set_xlabel("mean tokens per retrieval (thousands, ↓ cheaper)", fontsize=10, color=INK)
ax.set_ylabel("long-horizon memory accuracy (%, reference)", fontsize=10, color=INK)
ax.set_xlim(-1, 20.5)
ax.set_ylim(70.5, 91.5)
ax.set_title("C · Accuracy × cost frontier (published, not microglia)\nblue=open self-host · amber=closed cloud",
             fontsize=11, color=INK)
ax.grid(color=GRID, zorder=0)
ax.set_axisbelow(True)

fig.subplots_adjust(left=0.045, right=0.985, top=0.86, bottom=0.13, wspace=0.28)
fig.savefig(OUT, dpi=160, bbox_inches="tight")
print(f"wrote {OUT}")
