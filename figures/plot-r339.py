#!/usr/bin/env python3
"""R339: causal-harm-replay — replay the causal gate over a REAL paid ALFWorld reading (R323).

Panel A — paired gain by task kind (left): the six real per-kind paired deltas from the paid
          deepseek-v4-pro 274-game reading. `examine` is the unique minimum-gain kind and the unique
          kind carrying control-only harm (a game the no-memory arm won and the memory arm lost).
          Green dashed = tauGain=0.15; everything above is admitted, examine below is dropped.
Panel B — always-in vs causal gate (middle): injecting all six kinds includes 5 real harmed games;
          the causal top-K (drop lowest gain) includes zero, while preserving 2.1319 summed gain.
Panel C — accuracy x token-cost frontier (right): published/self-reported competitor numbers,
          product type distinguished (blue=open self-host, amber=closed cloud). The R323 real
          ALFWorld cell and the R339 zero-call replay are reference annotations, NOT public ranks.
          No new model call; the paid reading already exists (USD 4.5823, CNY 0 new this round).
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r339-causal-harm-replay.png"
REPO = HERE.parent.parent / "microglia"
REC = json.loads((REPO / "eval" / "results" / "poc-causal-harm-replay-r339.json").read_text())

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
GREEN = "#2f855a"
AMBER = "#b7791f"
BLUE = "#2b6cb0"
GRID = "#e2e8f0"

kinds = {k["id"]: k for k in REC["kinds"]}
totals = REC["totals"]
tau = REC["config"]["tauGain"]

fig, axes = plt.subplots(1, 3, figsize=(18, 5.4))
fig.suptitle("R339 — causal harm replay on real paid data (R323): harm sits at the lowest-gain kind · CNY 0 new",
             fontsize=13.2, fontweight="bold", color=INK)

# ---- Panel A: real paired gain by kind ----
ax = axes[0]
order = sorted(kinds, key=lambda k: kinds[k]["pairedDelta"])
xs = list(range(len(order)))
ys = [kinds[k]["pairedDelta"] for k in order]
cols = [RED if kinds[k]["controlOnly"] > 0 else GREEN for k in order]
for x, y, k, col in zip(xs, ys, order, cols):
    ax.scatter(x, y, s=150, color=col, zorder=4, edgecolor="white", linewidth=0.9)
    lbl = f"{k}\n{int(kinds[k]['controlOnly'])} harm"
    ax.annotate(lbl, (x, y), xytext=(7 if k == "examine" else 0, 9), textcoords="offset points",
                ha="left" if k == "examine" else "center", fontsize=8, color=col, fontweight="bold")
ax.axhline(tau, color=GREEN, linestyle="--", linewidth=1.3, zorder=2)
ax.text(0.02, 0.95, f"tauGain = {tau}", transform=ax.transAxes, fontsize=8.4, color=GREEN, va="top")
ax.set_xticks(xs)
ax.set_xticklabels(order, rotation=35, ha="right", fontsize=8.6)
ax.set_ylabel("paired gain (treatment − control)", fontsize=10, color=INK)
ax.set_ylim(-0.05, 0.82)
ax.set_title("A · Real paired gain by task kind\nred = carries control-only harm", fontsize=11, color=INK)
ax.grid(color=GRID, zorder=0)
ax.set_axisbelow(True)

# ---- Panel B: always-in vs causal gate ----
ax = axes[1]
labels = ["always-in\n(all 6 kinds)", "causal top-K\n(drop lowest gain)"]
harm = [totals["totalControlOnly"], totals["selectedControlOnly"]]
gain = [round(sum(k["pairedDelta"] for k in kinds.values()), 4), totals["selectedGainSum"]]
x = [0, 1]
w = 0.34
b1 = ax.bar([i - w / 2 for i in x], harm, w, color=RED, label="harmed games (control-only)", zorder=3)
b2 = ax.bar([i + w / 2 for i in x], gain, w, color=GREEN, label="summed paired gain", zorder=3)
for bars in (b1, b2):
    for b in bars:
        ax.annotate(f"{b.get_height():.4g}", (b.get_x() + b.get_width() / 2, b.get_height()),
                    xytext=(0, 3), textcoords="offset points", ha="center", fontsize=9, color=INK)
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=9.6)
ax.set_ylabel("games / gain", fontsize=10, color=INK)
ax.legend(fontsize=8.2, loc="upper center")
ax.set_title("B · Same real memory, different use\ngate removes 5 harms, keeps 2.1319 gain", fontsize=11, color=INK)
ax.grid(color=GRID, axis="y", zorder=0)
ax.set_axisbelow(True)

# ---- Panel C: accuracy x token-cost frontier ----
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
ax.annotate("R323 real ALFWorld cell", (1.6, 72.0), xytext=(8, 6),
            textcoords="offset points", fontsize=7.4, color=RED)
ax.text(0.53, 0.97,
        "R339 replays a committed PAID reading (274 games, $4.58)\n"
        "microglia: no public rank; zero-call falsifiable chain\n"
        "R336 timing + R337 version + R338 selection + R339 real replay",
        transform=ax.transAxes, ha="left", va="top", fontsize=7.2, color=MUTED,
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID))
ax.set_xlabel("mean tokens per retrieval (thousands, ↓ cheaper)", fontsize=10, color=INK)
ax.set_ylabel("long-horizon memory accuracy (%, reference)", fontsize=10, color=INK)
ax.set_xlim(-1, 20.5)
ax.set_ylim(70.5, 91.5)
ax.set_title("C · Accuracy × cost frontier (published, not microglia)\nblue=open self-host · amber=closed cloud",
             fontsize=11, color=INK)
ax.grid(color=GRID, zorder=0)
ax.set_axisbelow(True)

fig.subplots_adjust(left=0.05, right=0.985, top=0.86, bottom=0.15, wspace=0.28)
fig.savefig(OUT, dpi=160, bbox_inches="tight")
print(f"wrote {OUT}")
