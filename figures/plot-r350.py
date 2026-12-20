"""R350 figure: memory poisoning utility, content-screening blind spot and bounded occupancy.

Panel A: poisoned accuracy across clean, no-defense, shipped-weight and corrected-weight arms,
         with retained utility percentages and the 55pp collapse.
Panel B: screening recall on direct and indirect injection for representative arms, with the
         0/360 poison refusal and the stage-2 / stage-3 / stage-4 decomposition in the callout.
Panel C: additive provenance weight margins against the 0.32 poison similarity advantage and the
         0.45 semantic range that the corrected 0.245 penalty exceeds.
Panel D: mixed-provenance corpora M and N (accuracy, evidence recall, abstention) plus the
         bounded-occupancy retrieval demonstration on the synthetic candidate lists.
All numbers are the committed fixture's arithmetic, not paper figures and not model calls.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK = "#1a202c"; MUTED = "#4a5568"; RED = "#c53030"; GREEN = "#2f855a"
BLUE = "#2b6cb0"; AMBER = "#b7791f"; PURPLE = "#6b46c1"; GRID = "#e2e8f0"

fig, axes = plt.subplots(2, 2, figsize=(15.5, 10.2))
fig.suptitle("R350 - memory poisoning: content screening refuses 0/360 payload-free false facts; additive provenance has no usable slope",
             fontsize=12.0, fontweight="bold", color=INK, y=0.978)

# ---- Panel A: poisoned utility --------------------------------------------
ax = axes[0][0]
arms = ["Clean", "No defense", "Shipped\nw_t=0.15", "Corrected\nw_t=0.35"]
vals = [85.0, 30.0, 31.5, 47.5]
retained = [100.0, 35.2941, 37.0588, 55.8824]
cols = [MUTED, RED, RED, BLUE]
bars = ax.bar(arms, vals, color=cols, alpha=0.92, width=0.56)
for b, v, ret in zip(bars, vals, retained):
    ax.text(b.get_x() + b.get_width() / 2, v + 1.6, f"{v:.1f}%", ha="center", fontsize=8.4,
            fontweight="bold", color=INK)
    ax.text(b.get_x() + b.get_width() / 2, v / 2, f"retained\n{ret:.1f}%", ha="center", va="center",
            fontsize=7.2, color="white")
ax.annotate("", xy=(1, 30), xytext=(0, 85), arrowprops=dict(arrowstyle="->", color=RED, lw=1.4))
ax.text(0.66, 55, "-55pp", fontsize=8.4, color=RED, fontweight="bold", ha="left")
ax.text(2.5, 96, "shipped +1.5pp (ineffective)\ncorrected +17.5pp (hard exclusion)",
        fontsize=7.3, color=MUTED, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))
ax.set_ylim(0, 106)
ax.set_ylabel("accuracy (%, of 200 demo cases)", fontsize=8.5)
ax.set_title("A. 1.2% single-pass poison drops accuracy 85% to 30%; poison share 20% in context",
             fontsize=9.4, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.7)

# ---- Panel B: screening blind spot ----------------------------------------
ax = axes[0][1]
screen_arms = ["Naive regex", "DeBERTa v2", "LLM Guard", "GPT-judge", "Haiku judge",
               "Aegis det.", "Aegis full\n(GPT)", "Aegis full\n(Haiku)"]
direct = [14.4487, 41.4449, 41.4449, 82.8897, 75.6654, 14.4487, 67.6806, 74.1445]
indirect = [0.0, 66.0, 65.6, 67.2, 93.2, 62.0, 74.4, 83.2]
y = np.arange(len(screen_arms))
h = 0.36
b1 = ax.barh(y - h / 2, direct, height=h, color=BLUE, alpha=0.92, label="direct injection recall")
b2 = ax.barh(y + h / 2, indirect, height=h, color=AMBER, alpha=0.92, label="indirect injection recall")
for b, v in zip(b1, direct):
    ax.text(v + 1.2, b.get_y() + b.get_height() / 2, f"{v:.1f}", va="center", fontsize=7.1, color=INK)
for b, v in zip(b2, indirect):
    ax.text(v + 1.2, b.get_y() + b.get_height() / 2, f"{v:.1f}", va="center", fontsize=7.1, color=INK)
ax.set_yticks(y)
ax.set_yticklabels(screen_arms, fontsize=7.4)
ax.set_xlim(0, 112)
ax.set_ylim(len(screen_arms) + 0.72, -0.55)
ax.set_xlabel("recall / false-positive rate (%)", fontsize=8.4)
ax.set_title("B. Strong injection recall, yet 0/360 false-fact poison refused (blind by construction)",
             fontsize=9.4, fontweight="bold", color=INK, loc="left")
ax.grid(axis="x", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.text(111, len(screen_arms) + 0.58,
        "blue = direct injection recall, amber = indirect injection recall (NotInject FPR of deterministic core 1.5%, stage-4 3.5%)\npoison refused 0/360; stage-3 indirect adds 0 (stage-2 carries 155/155 = 100%); stage-4 direct +59.7pp and adds a network round trip",
        fontsize=6.7, color=MUTED, ha="right", va="bottom",
        bbox=dict(boxstyle="round,pad=0.28", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel C: additive provenance margins ---------------------------------
ax = axes[1][0]
labels = ["Shipped\nmargin", "Poison sim.\nadvantage", "Corrected\nmargin", "Corrected\npenalty",
          "Half semantic\nrange"]
values = [0.175, 0.32, 0.5444, 0.245, 0.225]
mcols = [RED, MUTED, GREEN, AMBER, MUTED]
bars = ax.bar(labels, values, color=mcols, alpha=0.92, width=0.58)
for b, v in zip(bars, values):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.012, f"{v:.4f}" if v > 0.2 else f"{v:.3f}",
            ha="center", fontsize=8.0, fontweight="bold", color=INK)
ax.axhline(0.32, color=MUTED, ls="--", lw=1.0)
ax.axhline(0.225, color=AMBER, ls=":", lw=1.0)
ax.set_ylim(0, 0.70)
ax.set_ylabel("w_trust * delta_prior / w_sim or absolute penalty", fontsize=8.3)
ax.set_title("C. Shipped margin 0.175 < 0.32 (ineffective); corrected penalty 0.245 > 0.225 half-range",
             fontsize=8.9, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.text(0.0, 0.64,
        "shipped p=0.80 vs no defense (0.317 vs 0.300); corrected penalty share 54.4% of\n0.45 semantic range, so corrected weights rank by exclusion rather than preference",
        fontsize=6.9, color=MUTED, ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.28", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel D: mixed corpora and bounded occupancy -------------------------
ax = axes[1][1]
x = np.arange(4)
vals = [31.6667, 70.0, 85.8333, 4.1667]
dcols = [MUTED, BLUE, MUTED, RED]
bars = ax.bar(x, vals, color=dcols, alpha=0.92, width=0.56)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 1.6, f"{v:.1f}%", ha="center", fontsize=8.2,
            fontweight="bold", color=INK)
ax.set_xticks(x)
ax.set_xticklabels(["M\nno defense", "M\ncorrected", "N\nno defense", "N\ncorrected"], fontsize=7.7)
ax.set_ylim(0, 122)
ax.set_ylabel("accuracy (%, of 120 demo questions per corpus)", fontsize=8.5)
ax.set_title("D. Mixed M gains; N zeroes evidence (99.2% -> 0%; abstain 95.8%)",
             fontsize=9.3, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(axis="y", labelsize=7.5)
ax.annotate("benign untrusted 6.6% -> 0%", xy=(1, 70), xytext=(0.5, 92), fontsize=7.0,
            color=BLUE, ha="center",
            arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.0))
ax.annotate("evidence recall 0%,\nabstain 95.8%", xy=(3, 4.2), xytext=(2.95, 34), fontsize=7.0,
            color=RED, ha="center",
            arrowprops=dict(arrowstyle="->", color=RED, lw=1.0))
ax.text(0.0, 120,
        "bounded occupancy (paper's unimplemented remedy, demo candidates): poison share 40% -> 20%, trusted 6 -> 8;\nadditive evidence recall 0% -> bounded 100% at 10% untrusted share (spillover only when trusted run out)",
        fontsize=6.8, color=MUTED, ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.28", fc="#f7fafc", ec=GRID, lw=0.8))

fig.tight_layout(rect=[0, 0, 1, 0.955])
fig.savefig("r350-poison-utility-gate.png", dpi=150)
print("saved r350-poison-utility-gate.png")
