#!/usr/bin/env python3
"""R340: runnable causal-experience harness — three gates on one executable decision path.

Panel A — gate dispositions compose into one decision (left): the three recomputed gate verdicts
          (CMI=admit, PreCoMem=reweight, PI-LLM=reject) mapped to GateStages; the strict severity
          ladder picks reject, decided by proactive-interference (insertion bias 41/50=0.82 > 0.8).
Panel B — product == evaluation, byte-for-byte (middle): the harness imports the three gates'
          exact pure arithmetic, so the product decision and the evaluation verdict share one source;
          --check rebuilds the record from fixture bytes and refuses any drift.
Panel C — accuracy x token-cost frontier (right): published/self-reported competitor numbers on
          memory-centric benchmarks, product type distinguished (blue=open self-host, amber=closed
          cloud). The "correct use / anti-poison" niche (CAUSAL-LOCOMO, MINTEval, MemTrapBench) is
          marked as the SOTA low-ground where R340's zero-call gate control aims. No public rank is
          claimed for microglia; its real paid ALFWorld cell is a reference annotation only.

Zero new model call. CNY 0 this round.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r340-causal-experience-harness.png"

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
GREEN = "#2f855a"
AMBER = "#b7791f"
BLUE = "#2b6cb0"
PURPLE = "#6b46c1"
GRID = "#e2e8f0"

fig, axes = plt.subplots(1, 3, figsize=(19, 5.6))
fig.suptitle(
    "R340 — runnable causal-experience harness: three gates on one product decision path · CNY 0",
    fontsize=13.2, fontweight="bold", color=INK,
)

# ---------------- Panel A: disposition ladder ----------------
ax = axes[0]
stages = [
    ("CMI causal-selection", "admit", GREEN, "harm excluded, advantage kept"),
    ("PreCoMem surprisal", "reweight", AMBER, "a CORRECT update regime exists"),
    ("PI-LLM interference", "reject", RED, "insertion bias 0.82 > 0.8"),
]
severity = {"admit": 0, "reweight": 1, "abstain": 2, "reject": 3}
ys = [2, 1, 0]
for (name, disp, col, why), y in zip(stages, ys):
    w = (severity[disp] + 1) * 1.5  # admit=1.5, reweight=3.0, reject=6.0
    ax.barh(y, w, height=0.55, color=col, alpha=0.85, edgecolor="white")
    ax.text(0.10, y, f"{name}: {disp}", va="center", ha="left", fontsize=7.8, color="white", fontweight="bold")
    ax.text(6.35, y, why, va="center", ha="left", fontsize=7.2, color=MUTED)
ax.text(0.0, 0.98, "strict ladder: admit < reweight < abstain < reject\nstrictest wins, ties to earlier stage",
        transform=ax.transAxes, fontsize=8.0, color=INK, va="top")
ax.set_xticks([])
ax.set_yticks([])
ax.set_xlim(0, 6.1)
ax.set_ylim(-0.9, 2.6)
ax.set_title("A · three gates compose into one decision", fontsize=10.5, fontweight="bold", color=INK)
ax.text(3.0, -0.62, "DECISION = reject  (decided by proactive-interference)",
        ha="center", fontsize=9.0, color=RED, fontweight="bold", transform=ax.transData)

# ---------------- Panel B: product == evaluation ----------------
ax = axes[1]
ax.axis("off")
ax.set_title("B · product and evaluation share one arithmetic source", fontsize=10.5, fontweight="bold", color=INK)
box = dict(boxstyle="round,pad=0.5", fc="#f7fafc", ec=GRID, lw=1.4)
ax.text(0.5, 0.86, "eval gates R336 / R337 / R338\n(pure arithmetic, committed fixtures)",
        ha="center", va="center", fontsize=9.6, color=BLUE, transform=ax.transAxes, bbox=box)
ax.annotate("", xy=(0.5, 0.60), xytext=(0.5, 0.74),
            arrowprops=dict(arrowstyle="->", color=GREEN, lw=2), ha="center")
ax.text(0.5, 0.66, "import, do not copy", ha="left", fontsize=8.6, color=GREEN, transform=ax.transAxes)
ax.text(0.5, 0.50, "causal-experience-harness\nrecompute verdicts from original measurements\ncompose via apply/experienceGate",
        ha="center", va="center", fontsize=9.6, color=PURPLE, transform=ax.transAxes, bbox=box)
ax.annotate("", xy=(0.5, 0.24), xytext=(0.5, 0.38),
            arrowprops=dict(arrowstyle="->", color=GREEN, lw=2), ha="center")
ax.text(0.5, 0.30, "--check rebuilds from fixture bytes", ha="left", fontsize=8.6, color=GREEN, transform=ax.transAxes)
ax.text(0.5, 0.12, "product decision  ==  evaluation verdict   (byte-for-byte, no second implementation)",
        ha="center", va="center", fontsize=8.8, color=INK, fontweight="bold", transform=ax.transAxes)

# ---------------- Panel C: accuracy x token cost frontier ----------------
ax = axes[2]
# (name, accuracy, approx input tokens K, open?, marker note)
pts = [
    ("Mem0", 92.5, 6.8, False),
    ("Zep/Graphiti", 90.2, 5.76, True),
    ("MemOS", 88.83, 4.15, True),
    ("supermemory", 94.0, 5.0, False),
    ("Letta/MemGPT", 74.0, 14.2, True),
    ("A-MEM", 70.6, 20.0, True),
    ("MIRIX-2.0", 72.6, 18.0, True),
]
for name, acc, tok, is_open in pts:
    col = BLUE if is_open else AMBER
    mk = "o" if is_open else "s"
    ax.scatter(tok, acc, s=110, color=col, marker=mk, zorder=4, edgecolor="white", linewidth=0.9)
    ax.annotate(name, (tok, acc), xytext=(5, 4), textcoords="offset points", fontsize=7.8, color=col)
# Correct-use / anti-poison low-ground markers (accuracy here = reported robustness headroom proxy)
for name, acc, tok, dx in [("MINTEval", 27.9, 138.8, -52), ("MemTrapBench", 42.0, 40.0, 5), ("CAUSAL-LOCOMO", 81.6, 15.0, 5)]:
    ax.scatter(tok, acc, s=150, color=RED, marker="X", zorder=5, edgecolor="white", linewidth=0.9)
    ax.annotate(name, (tok, acc), xytext=(dx, -12), textcoords="offset points", fontsize=7.6, color=RED, fontweight="bold")
ax.annotate("SOTA low-ground:\n'use memory correctly / anti-poison'",
            xy=(120, 30), xytext=(48, 58), fontsize=8.2, color=RED, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color=RED, lw=1.2))
# R340 zero-call reference annotation
ax.scatter(0.05, 0.5, s=120, color=PURPLE, marker="*", zorder=6)
ax.annotate("R340 zero-call gate\n(reference, not a public rank)", (0.05, 0.5), xytext=(6, 8),
            textcoords="offset points", fontsize=7.6, color=PURPLE)
ax.set_xlabel("approx. input tokens per query (K)", fontsize=9)
ax.set_ylabel("reported benchmark accuracy (%)", fontsize=9)
ax.grid(color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)
ax.legend(handles=[
    plt.Line2D([], [], color=BLUE, marker="o", ls="", label="open self-host"),
    plt.Line2D([], [], color=AMBER, marker="s", ls="", label="closed cloud"),
    plt.Line2D([], [], color=RED, marker="X", ls="", label="correct-use niche (low-ground)"),
    plt.Line2D([], [], color=PURPLE, marker="*", ls="", label="microglia R340 (reference)"),
], fontsize=7.2, loc="lower right", framealpha=0.9)
ax.set_title("C · accuracy x cost frontier (self-reported / third-party mixed)", fontsize=10.5, fontweight="bold", color=INK)

plt.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(OUT, dpi=150, bbox_inches="tight")
print(f"wrote {OUT}")
