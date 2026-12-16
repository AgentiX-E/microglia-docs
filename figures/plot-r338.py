#!/usr/bin/env python3
"""R338: causal-memory-selection (CMI, arXiv 2605.17641) replicated at zero model cost.

Panel A — semantic similarity vs causal gain (left): every candidate memory placed by its semantic
          score (x) and causal gain g=doMemory-doNone (y). The trap is visible: the two highest
          semantic-similarity memories (h1, h2) have NEGATIVE causal gain — they are harmful. Colour
          marks ground-truth kind; the selection rule reads only the scores, never the kind.
Panel B — semantic top-K vs causal top-K (middle): ranking by semantic similarity admits two harmful
          memories into the top-K; ranking by causal gain admits three useful memories and no harm.
          This is the user's directive #8 in one picture: "how memory is used" (selection criterion)
          flips the sign of the effect, at identical memory content.
Panel C — accuracy x token-cost frontier (right): published/self-reported competitor numbers, product
          type distinguished (blue=open self-host, amber=closed cloud). CMI / CAUSAL-LOCOMO and
          microglia are reference annotations, NOT public leaderboard scores. Zero model calls, CNY 0.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r338-causal-memory-selection.png"
REPO = HERE.parent.parent / "microglia"
REC = json.loads((REPO / "eval" / "results" / "poc-causal-memory-selection-r338.json").read_text())

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
GREEN = "#2f855a"
AMBER = "#b7791f"
BLUE = "#2b6cb0"
GRID = "#e2e8f0"
KIND_COLOR = {"useful": GREEN, "harmful": RED, "irrelevant": MUTED}

memories = REC["memories"]
totals = REC["totals"]

fig, axes = plt.subplots(1, 3, figsize=(18, 5.4))
fig.suptitle("R338 — causal memory selection (CMI): filter by causal gain, not similarity · zero calls (CNY 0)",
             fontsize=13.5, fontweight="bold", color=INK)

# ---- Panel A: semantic score vs causal gain ----
ax = axes[0]
for m in memories:
    col = KIND_COLOR[m["kind"]]
    ax.scatter(m["semanticScore"], m["causalGain"], s=140, color=col, zorder=4,
               edgecolor="white", linewidth=0.9)
    ax.annotate(f"{m['id']}", (m["semanticScore"], m["causalGain"]),
                xytext=(5, 5), textcoords="offset points", fontsize=8.6, color=col, fontweight="bold")
ax.axhline(REC["config"]["tauGain"], color=GREEN, linestyle="--", linewidth=1.3, zorder=2)
ax.axhline(0, color=GRID, linewidth=1)
ax.text(0.02, 0.06, f"tauGain = {REC['config']['tauGain']} (green dashed)",
        transform=ax.transAxes, fontsize=8, color=GREEN)
ax.text(0.52, 0.06, "harmful memories sit ABOVE in similarity but BELOW zero in causal gain",
        transform=ax.transAxes, ha="center", fontsize=7.6, color=MUTED,
        bbox=dict(boxstyle="round,pad=0.3", fc="#fff5f5", ec=RED))
ax.set_xlabel("semantic similarity (retrieval rank)", fontsize=10, color=INK)
ax.set_ylabel("causal gain g = doMemory - doNone", fontsize=10, color=INK)
ax.set_xlim(0.45, 0.98)
ax.set_ylim(-0.28, 0.55)
ax.set_title("A · The similarity trap\ngreen=useful · red=harmful · grey=irrelevant",
             fontsize=11, color=INK)
ax.grid(color=GRID, zorder=0)
ax.set_axisbelow(True)

# ---- Panel B: semantic top-K vs causal top-K composition ----
ax = axes[1]
groups = [
    ("semantic top-K", totals["semanticTopK"], totals["semanticHarmfulInTopK"], totals["semanticUsefulInTopK"]),
    ("causal top-K", totals["causalTopK"], totals["causalHarmfulInTopK"], totals["causalUsefulInTopK"]),
]
by_id = {m["id"]: m for m in memories}
for gi, (label, ids, nh, nu) in enumerate(groups):
    x = gi
    y = 0.0
    for mid in ids:
        col = KIND_COLOR[by_id[mid]["kind"]]
        ax.bar(x, 1, bottom=y, width=0.55, color=col, zorder=3, edgecolor="white")
        ax.text(x, y + 0.5, mid, ha="center", va="center", fontsize=9, color="white", fontweight="bold")
        y += 1
    ax.text(x, y + 0.18, f"{nu} useful / {nh} harmful", ha="center", fontsize=9.5,
            color=GREEN if nh == 0 else RED, fontweight="bold")
ax.set_xticks([0, 1])
ax.set_xticklabels([g[0] for g in groups], fontsize=10.5, color=INK)
ax.set_ylabel("ranked memories (top-K=3)", fontsize=10, color=INK)
ax.set_ylim(-0.1, 4.1)
ax.set_yticks([])
ax.set_title("B · Same memories, different selection rule\nsimilarity admits harm; causality excludes it",
             fontsize=11, color=INK)

# ---- Panel C: accuracy x token-cost frontier (published, not microglia) ----
ax = axes[2]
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
ax.scatter(1.6, 72.0, s=200, color=RED, marker="*", zorder=4, edgecolor="white", linewidth=0.8)
ax.annotate("CAUSAL-LOCOMO / CMI", (1.6, 72.0), xytext=(8, 6),
            textcoords="offset points", fontsize=7.4, color=RED)
ax.text(0.53, 0.97,
        "CMI selects by causal usefulness, not similarity\n"
        "microglia: no public rank; zero-call falsifiable chain\n"
        "R336 timing + R337 version-competition + R338 selection",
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

fig.subplots_adjust(left=0.05, right=0.985, top=0.86, bottom=0.13, wspace=0.28)
fig.savefig(OUT, dpi=160, bbox_inches="tight")
print(f"wrote {OUT}")
