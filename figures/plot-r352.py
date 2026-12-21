"""R352 figure: substrate routing — no single memory substrate dominates; read breadth is a
regime-dependent trade-off and a routed budget recovers both tasks.

Panel A: LoCoMo factual QA P4 by substrate across three backbones (M5 structural leads, at a
         12x-84x per-query latency premium over the fastest flat index).
Panel B: ALFWorld success and BigCodeBench-Hard Pass@1 on Qwen3-32B-AWQ, with the no-memory
         baseline and the regime winners (M7 planning, M2 coding; heavy stores cost without gain).
Panel C: attention mass by region (context vs retrieved) for QA and sequential decisions, with
         the cue-mass loss and the k-sweep endpoints annotated.
Panel D: 8-slot budget replay: naive wide, naive narrow and regime-routed read policies by task.
All numbers are the committed fixture's arithmetic, not model calls.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK = "#1a202c"; MUTED = "#4a5568"; RED = "#c53030"; GREEN = "#2f855a"
BLUE = "#2b6cb0"; AMBER = "#b7791f"; PURPLE = "#6b46c1"; GRID = "#e2e8f0"

fig, axes = plt.subplots(2, 2, figsize=(15.6, 10.4))
fig.suptitle("R352 - substrate routing: no single memory store dominates; breadth helps recall and hurts decisions; a regime-routed read recovers both",
             fontsize=11.6, fontweight="bold", color=INK, y=0.978)

substrates = ["M1", "M2", "M3", "M4", "M5", "M6", "M8", "M9", "M10", "M11"]
q8 = [0.540, 0.470, 0.562, 0.435, 0.648, 0.556, 0.509, 0.379, 0.589, 0.307]
q32 = [0.582, 0.487, 0.586, 0.452, 0.683, 0.573, 0.533, 0.399, 0.669, 0.274]
gm = [0.574, 0.555, 0.599, 0.476, 0.719, 0.592, 0.554, 0.0, 0.688, 0.330]

# ---- Panel A: LoCoMo P4 by substrate --------------------------------------
ax = axes[0][0]
x = np.arange(len(substrates))
w = 0.27
ax.bar(x - w, q8, width=w, color=BLUE, alpha=0.9, label="Qwen3-8B")
ax.bar(x, q32, width=w, color=AMBER, alpha=0.9, label="Qwen3-32B-AWQ")
ax.bar(x + w, gm, width=w, color=PURPLE, alpha=0.9, label="Gemma-4-26B-A4B")
ax.axvspan(4 - w * 1.5, 4 + w * 1.5, color=GREEN, alpha=0.10)
ax.text(4, 0.755, "M5 leads\n(all 3 models)", ha="center", va="bottom", fontsize=7.0,
        color=GREEN, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(substrates, fontsize=7.6)
ax.set_ylim(0, 0.92)
ax.set_ylabel("LoCoMo P4 (LLM-judge score)", fontsize=8.4)
ax.set_title("A. Factual QA: structural M5 wins at 12.3x-84.4x latency vs fastest flat",
             fontsize=9.4, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.6)
ax.legend(fontsize=6.9, frameon=False, loc="upper left", ncol=1, bbox_to_anchor=(0.01, 0.90))
ax.text(9.5, 0.875, "Gemma-4 omits M9 (MoE routing incompatible)", fontsize=6.4, color=MUTED, ha="right", va="top")

# ---- Panel B: ALFWorld TSR and BCB Pass@1 on Qwen3-32B ---------------------
ax = axes[0][1]
names = ["NM", "M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9", "M11"]
tsr = [22.4, 27.6, 21.6, 26.9, 26.9, 23.1, 23.9, 32.1, 22.4, 29.9, 26.9]
pass1 = [17.6, 18.2, 19.6, 18.2, 17.6, 16.2, 16.2, 17.6, 13.5, 14.2, 13.5]
x = np.arange(len(names))
w = 0.4
b1 = ax.bar(x - w / 2, tsr, width=w, color=BLUE, alpha=0.9, label="ALFWorld TSR (%)")
b2 = ax.bar(x + w / 2, pass1, width=w, color=AMBER, alpha=0.9, label="BigCodeBench-Hard Pass@1 (%)")
ax.axhline(22.4, color=MUTED, ls="--", lw=0.9)
ax.text(11.9, 23.1, "no-memory 22.4 (ALF)", fontsize=6.4, color=MUTED, ha="right", va="bottom")
ax.axhline(17.6, color=MUTED, ls=":", lw=0.9)
ax.text(11.9, 17.6, "no-memory 17.6 (BCB)", fontsize=6.4, color=MUTED, ha="right", va="top")
ax.annotate("M7 planning\n+9.7pp @1.23x", xy=(7 - w / 2, 32.1), xytext=(4.5, 35.4),
            fontsize=6.8, color=GREEN, fontweight="bold", ha="center",
            arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
ax.annotate("M2 coding\n+2.0pp @1.25x", xy=(2 + w / 2, 19.6), xytext=(2.2, 30.5),
            fontsize=6.8, color=GREEN, fontweight="bold", ha="center",
            arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
ax.text(0.02, 0.97,
        "heavy stores on BCB: M5 7.75x / M9 3.75x / M11 5.25x cost,\ndPass@1 -1.4 / -3.4 / -4.1pp (cost without gain)",
        transform=ax.transAxes, fontsize=6.5, color=MUTED, ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.28", fc="#f7fafc", ec=GRID, lw=0.8))
ax.set_xticks(x)
ax.set_xticklabels(names, fontsize=7.5)
ax.set_xlim(-0.6, 11.9)
ax.set_ylim(0, 44)
ax.set_ylabel("task success / Pass@1 (%)", fontsize=8.4)
ax.set_title("B. Sequential decisions: different substrate wins each regime",
             fontsize=9.4, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.legend(fontsize=6.9, frameon=False, loc="upper right", bbox_to_anchor=(1.0, 0.86))

# ---- Panel C: attention displacement --------------------------------------
ax = axes[1][0]
cats = ["Factual QA\n(LoCoMo)", "Sequential decision\n(ALFWorld)"]
context = [0.10, 0.17]
retrieved = [0.66, 0.44]
x = np.arange(2)
w = 0.34
b1 = ax.bar(x - w / 2, context, width=w, color=BLUE, alpha=0.9, label="context mass (task state + actions)")
b2 = ax.bar(x + w / 2, retrieved, width=w, color=AMBER, alpha=0.9, label="retrieved memory mass")
for b, v in zip(b1, context):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", fontsize=7.5, color=INK)
for b, v in zip(b2, retrieved):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", fontsize=7.5, color=INK)
ax.set_xticks(x)
ax.set_xticklabels(cats, fontsize=7.8)
ax.set_ylim(0, 0.88)
ax.set_ylabel("attention mass (head-summed)", fontsize=8.4)
ax.set_title("C. Same mechanism, different locus: retrieved mass crowds context and cue",
             fontsize=9.4, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.legend(fontsize=6.9, frameon=False, loc="upper right")
ax.text(0.02, 0.62,
        "k=1 -> k=5: cue mass loses ~4% (both tasks)\nQA P4 rises monotonically with k (10/10 substrates)\nALF M7 32.1% -> 25.0% as k widens; flat M1/M2\nfall below no-memory 22.4% at k=5",
        transform=ax.transAxes, fontsize=6.7, color=MUTED, ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel D: budget replay ------------------------------------------------
ax = axes[1][1]
policies = ["Naive wide\n(k=5)", "Naive narrow\n(k=1)", "Regime-routed\n(qa wide, decision narrow)"]
qa = [100, 0, 100]
dec = [0, 100, 100]
x = np.arange(3)
w = 0.34
b1 = ax.bar(x - w / 2, qa, width=w, color=BLUE, alpha=0.9, label="factual recall scenarios")
b2 = ax.bar(x + w / 2, dec, width=w, color=AMBER, alpha=0.9, label="sequential decision scenarios")
for b, v in zip(b1, qa):
    ax.text(b.get_x() + b.get_width() / 2, v + 2.5, f"{v}%", ha="center", fontsize=7.5, color=INK)
for b, v in zip(b2, dec):
    ax.text(b.get_x() + b.get_width() / 2, v + 2.5, f"{v}%", ha="center", fontsize=7.5, color=INK)
ax.set_xticks(x)
ax.set_xticklabels(policies, fontsize=7.8)
ax.set_ylim(0, 152)
ax.set_ylabel("scenario success (%)", fontsize=8.4)
ax.set_title("D. 8-slot budget replay: routing read breadth recovers both regimes",
             fontsize=9.4, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.legend(fontsize=7.0, frameon=False, loc="upper left", bbox_to_anchor=(0.01, 1.0))
ax.text(0.98, 0.985,
        "4 synthetic scenarios; 4 essential context items, 2 gold facts\nrouted table: factual QA -> M5, decision -> M7\nhistory-depth test: CR P4 6K->262K +0.19/+0.20/+0.20;\nadapter tuning M9 flat (span 0.04)",
        transform=ax.transAxes, fontsize=6.6, color=MUTED, ha="right", va="top",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))

fig.tight_layout(rect=[0, 0, 1, 0.955])
fig.savefig("/workspace/microglia-docs/figures/r352-substrate-routing-gate.png", dpi=170, facecolor="white")
print("wrote r352-substrate-routing-gate.png")
