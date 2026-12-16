#!/usr/bin/env python3
"""R336: PreCoMem predictive-surprisal gate replicated at zero model cost, from committed records.

Panel A — reliability-gated update signal (left): four fixture turns in the (reliability, effective
          surprisal) plane. The two highlighted turns share raw surprisal 0.8; only retrieval
          concentration differs, so diffuse retrieval downgrades CORRECT to PROFILE — the
          harm-avoidance mechanism behind "memory used from noisy evidence hurts".
Panel B — the three closed-form updates (middle): MAINTAIN reinforces, CORRECT softly decays only
          contradicted beliefs (zeta=0 is unchanged), PROFILE writes a hypothesis strictly below
          the 0.80 FACT promotion threshold.
Panel C — accuracy x token-cost frontier (right): published/self-reported competitor numbers,
          product type distinguished (blue=open self-host, amber=closed cloud). PreCoMem (NeurIPS
          2026, full code not yet public) is added as a reference. These are NOT microglia scores.
          microglia claims no public leaderboard rank; its contribution is the zero-call falsifiable
          evidence chain. Zero model calls, CNY 0 spent this round.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r336-predictive-surprisal-gate.png"
REPO = HERE.parent.parent / "microglia"
REC = json.loads((REPO / "eval" / "results" / "poc-predictive-surprisal-gate-r336.json").read_text())
CFG = REC["config"]

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
GREEN = "#2f855a"
AMBER = "#b7791f"
BLUE = "#2b6cb0"
GRID = "#e2e8f0"

turns = {t["id"]: t for t in REC["turns"]}
ACT_COLOR = {"MAINTAIN": GREEN, "PROFILE": AMBER, "CORRECT": RED}

fig, axes = plt.subplots(1, 3, figsize=(18, 5.4))
fig.suptitle("R336 — PreCoMem predictive-surprisal gate, zero model calls (CNY 0)",
             fontsize=14, fontweight="bold", color=INK)

# ---- Panel A: reliability vs effective surprisal ----
ax = axes[0]
for tid, t in turns.items():
    col = ACT_COLOR[t["action"]]
    ax.scatter(t["reliability"], t["effectiveSurprisal"], s=150, color=col,
               marker="o", zorder=3, edgecolor="white", linewidth=0.8)
    ax.annotate(f"{tid}\n{t['action']}", (t["reliability"], t["effectiveSurprisal"]),
                xytext=(5, 6), textcoords="offset points", fontsize=8, color=INK)
# Highlight the matched-raw contrast pair.
cc = turns["correct_concentrated"]
cd = turns["correct_diffuse"]
ax.plot([cc["reliability"], cd["reliability"]],
        [cc["effectiveSurprisal"], cd["effectiveSurprisal"]],
        color=MUTED, linestyle="--", linewidth=1.2, zorder=2)
ax.axvline(CFG["thetaLow"], color=GRID, linewidth=1)
ax.text(0.05, 0.95, "theta_low=0.2  theta_high=0.6", transform=ax.transAxes,
        fontsize=8.5, color=MUTED, va="top")
ax.text(0.5, 0.05, "matched raw=0.8: diffuse rho 0.89->0.32 downgrades CORRECT->PROFILE",
        transform=ax.transAxes, ha="center", fontsize=8, color=MUTED,
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID))
ax.set_xlabel("retrieval reliability rho = 1 - H(top-K)  (-> concentrated)", fontsize=10, color=INK)
ax.set_ylabel("effective surprisal x = rho x S_raw", fontsize=10, color=INK)
ax.set_xlim(0.2, 1.02)
ax.set_ylim(-0.03, 0.85)
ax.set_title("A · Reliability-gated update signal\nnoisy retrieval suppresses the update",
             fontsize=11, color=INK)
ax.grid(color=GRID, zorder=0)
ax.set_axisbelow(True)

# ---- Panel B: three closed-form updates ----
ax = axes[1]
labels, before, after, colors = [], [], [], []
for t in turns.values():
    for m in t["maintainUpdates"]:
        labels.append(f"MAINTAIN {m['id']}")
        before.append(m["before"]); after.append(m["after"]); colors.append(GREEN)
    for c in t["correctUpdates"]:
        labels.append(f"CORRECT {c['id']}\nzeta={c['contradictionSeverity']}")
        before.append(c["before"]); after.append(c["after"]); colors.append(RED)
x = range(len(labels))
w = 0.36
ax.bar([i - w / 2 for i in x], before, w, label="before", color="#cbd5e0", zorder=3)
for i, (a, col) in enumerate(zip(after, colors)):
    ax.bar([i + w / 2][0], a, w, color=col, zorder=3)
    ax.text(i + w / 2, a + 0.02, f"{a:.2f}", ha="center", fontsize=8.5, fontweight="bold", color=col)
ax.axhline(CFG["promote"], color=AMBER, linestyle=":", linewidth=1.2)
ax.text(len(labels) - 0.5, CFG["promote"] + 0.02, "FACT promote=0.80",
        fontsize=8, color=AMBER, ha="right")
ax.set_xticks(list(x))
ax.set_xticklabels(labels, fontsize=7.6)
ax.set_ylabel("belief confidence weight", fontsize=10, color=INK)
ax.set_ylim(0, 1.05)
ax.set_title("B · Three closed-form updates\nMAINTAIN reinforces, CORRECT decays only contradicted",
             fontsize=11, color=INK)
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
# PreCoMem reference: SOTA accuracy claim, code not yet public -> no token figure, plot as star at a
# clearly-labelled approximate position with a note (reference only, not a measured microglia score).
ax.scatter(10.5, 90.6, s=230, color=RED, marker="*", zorder=4, edgecolor="white", linewidth=0.8)
ax.annotate("PreCoMem (NeurIPS'26, code pending)", (10.5, 90.6), xytext=(-6, -16),
            textcoords="offset points", fontsize=7.6, color=RED, ha="center")
ax.set_xlabel("mean tokens per retrieval (thousands, ↓ cheaper)", fontsize=10, color=INK)
ax.set_ylabel("long-horizon memory accuracy (%, reference)", fontsize=10, color=INK)
ax.set_xlim(-1, 20.5)
ax.set_title("C · Accuracy × cost frontier (published, not microglia)\nblue=open self-host · amber=closed cloud",
             fontsize=11, color=INK)
ax.grid(color=GRID, zorder=0)
ax.set_axisbelow(True)
ax.text(0.02, 0.30, "microglia: no public rank; contribution = zero-call falsifiable evidence chain",
        transform=ax.transAxes, ha="left", fontsize=8, color=MUTED,
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID))

fig.tight_layout(rect=(0, 0.02, 1, 0.94))
fig.savefig(OUT, dpi=160, bbox_inches="tight")
print(f"wrote {OUT}")
