"""R342 figure: write-side falsification gate on the real R323 reading (zero new calls).

Panel A: FGSE commit rule - five clean lessons commit, harmful examine rejected; gain-only writer
         would admit it (harmful committed 1 -> 0), the local analogue of FGSE's 3.6% -> 10.6% ablation.
Panel B: beta recalibration - regression tolerance pinned to the measured flip-noise floor (0.125),
         with the FGSE reported ablation (P_fail 5.0% -> 18.6%, harmful 3.6% -> 10.6%) as reference.
Panel C: accuracy x cost frontier (open self-host vs closed cloud) with the correct-use low-ground
         and the FGSE write-gate niche marked; microglia R342 is a reference, not a public rank.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK = "#1a202c"
MUTED = "#4a5568"
RED = "#c53030"
GREEN = "#2f855a"
BLUE = "#2b6cb0"
AMBER = "#b7791f"
PURPLE = "#6b46c1"
GRID = "#e2e8f0"

fig, axes = plt.subplots(1, 3, figsize=(19, 5.6))
fig.suptitle("R342 - write-side falsification gate (FGSE Eq.6-8) on real data (zero new calls)",
             fontsize=13, fontweight="bold", color=INK, y=0.99)

# ---- Panel A: gain-only vs full commit gate --------------------------------
ax = axes[0]
lessons = ["heat", "cool", "clean", "put", "puttwo", "examine"]
gain = [0.6923, 0.5, 0.4828, 0.2373, 0.2195, 0.0968]
gain_only_commit = [1, 1, 1, 1, 1, 1]
full_commit = [1, 1, 1, 1, 1, 0]
x = list(range(len(lessons)))
w = 0.36
ax.bar([i - w / 2 for i in x], gain_only_commit, w, color=RED, alpha=0.9, label="gain-only writer")
ax.bar([i + w / 2 for i in x], full_commit, w, color=GREEN, alpha=0.85, label="full FGSE Eq.8")
for i, g in enumerate(gain):
    ax.text(i, 1.04, f"{g:.3f}", ha="center", fontsize=7.4, color=MUTED, rotation=45)
ax.axhline(0.03, color=AMBER, linestyle="--", linewidth=1.0)
ax.text(5.0, 0.06, "eta=0.03", fontsize=7.2, color=AMBER, ha="right")
ax.set_xticks(x)
ax.set_xticklabels(lessons, fontsize=8.6, color=INK, rotation=25)
ax.set_yticks([0, 1])
ax.set_yticklabels(["reject", "commit"], fontsize=8.6)
ax.set_ylim(0, 1.35)
ax.set_title("A · gain-only admits the harmful lesson; Eq.8 blocks it (1 -> 0)",
             fontsize=10.2, fontweight="bold", color=INK)
ax.text(0.5, -0.30, "examine carries all 5 control-only losses (P_fail 0.1613, D_reg 0.1613)",
        ha="center", fontsize=7.8, color=MUTED, transform=ax.transAxes)
ax.legend(fontsize=7.2, loc="lower left")
ax.grid(axis="y", color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)

# ---- Panel B: beta recalibration + FGSE ablation reference -----------------
ax = axes[1]
ax.set_title("B · beta recalibrated to noise; FGSE ablation (reference)",
             fontsize=10.5, fontweight="bold", color=INK)
# local: harmful P_fail / D_reg vs the recalibrated beta (noise floor)
labels = ["P_fail\n(examine)", "D_reg\n(examine)", "beta =\nflip-noise floor", "paper beta\n(0.01)"]
vals = [0.1613, 0.1613, 0.125, 0.01]
cols = [RED, RED, BLUE, MUTED]
for i, (v, c) in enumerate(zip(vals, cols)):
    ax.bar(i, v, width=0.55, color=c, alpha=0.9)
    ax.text(i, v + 0.004, f"{v:.4f}", ha="center", fontsize=8.0, color=c, fontweight="bold")
ax.set_xticks(range(4))
ax.set_xticklabels(labels, fontsize=8.0, color=INK)
ax.set_ylabel("rate / damage", fontsize=9)
ax.set_ylim(0, 0.20)
ax.text(0.5, 0.93, "report correction: removing falsification probes -> P_fail 5.0% -> 18.6%,\nharmful updates 3.6% -> 10.6% (18.6% is the P_fail rate, not harmful updates)",
        ha="center", va="top", fontsize=7.4, color=MUTED, transform=ax.transAxes)
ax.grid(axis="y", color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)

# ---- Panel C: accuracy x cost frontier -------------------------------------
ax = axes[2]
pts = [
    ("Mem0", 92.5, 6.8, False),
    ("Zep/Graphiti", 90.2, 5.76, True),
    ("MemOS", 88.83, 4.15, True),
    ("supermemory", 94.0, 5.0, False),
    ("Letta/MemGPT", 74.0, 14.2, True),
    ("A-MEM", 70.6, 20.0, True),
    ("MIRIX-2.0", 72.6, 18.0, True),
]
off = {
    "Mem0": (6, 6), "Zep/Graphiti": (6, -11), "MemOS": (-4, 6),
    "supermemory": (6, 4), "Letta/MemGPT": (6, 4), "A-MEM": (-2, -12), "MIRIX-2.0": (6, 4),
}
for name, acc, tok, is_open in pts:
    col = BLUE if is_open else AMBER
    mk = "o" if is_open else "s"
    ax.scatter(tok, acc, s=100, color=col, marker=mk, zorder=4, edgecolor="white", linewidth=0.9)
    ax.annotate(name, (tok, acc), xytext=off[name], textcoords="offset points", fontsize=7.4, color=col)
for name, acc, tok, dx in [("MINTEval", 27.9, 138.8, -54), ("MemTrapBench", 42.0, 40.0, 5), ("CAUSAL-LOCOMO", 81.6, 15.0, 8)]:
    ax.scatter(tok, acc, s=150, color=RED, marker="X", zorder=5, edgecolor="white", linewidth=0.9)
    ax.annotate(name, (tok, acc), xytext=(dx, -12), textcoords="offset points", fontsize=7.4, color=RED, fontweight="bold")
ax.text(60, 55, "FGSE writes lessons as falsifiable hypotheses:\n39.8 WebArena / 78.8 AppWorld,\nharmful updates 3.6% (paper, closed-source method)",
        fontsize=7.2, color=AMBER,
        bbox=dict(boxstyle="round,pad=0.3", fc="#fffaf0", ec=AMBER, alpha=0.9))
ax.scatter(0.05, 0.5, s=130, color=PURPLE, marker="*", zorder=6)
ax.annotate("R342 zero-call write gate\n(reference, not a public rank)", (0.05, 0.5), xytext=(7, 8),
            textcoords="offset points", fontsize=7.2, color=PURPLE)
ax.set_xlabel("approx. input tokens per query (K)", fontsize=9)
ax.set_ylabel("reported benchmark accuracy (%)", fontsize=9)
ax.grid(color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)
ax.legend(handles=[
    plt.Line2D([], [], color=BLUE, marker="o", ls="", label="open self-host"),
    plt.Line2D([], [], color=AMBER, marker="s", ls="", label="closed cloud"),
    plt.Line2D([], [], color=RED, marker="X", ls="", label="correct-use niche (low-ground)"),
    plt.Line2D([], [], color=PURPLE, marker="*", ls="", label="microglia R342 (reference)"),
], fontsize=7.0, loc="lower right", framealpha=0.9)
ax.set_title("C · accuracy x cost frontier (write-gate niche added)", fontsize=10.5, fontweight="bold", color=INK)

plt.tight_layout(rect=[0, 0, 1, 0.95])
OUT = "/workspace/microglia-docs/figures/r342-falsification-write-gate.png"
fig.savefig(OUT, dpi=150, bbox_inches="tight")
print(f"wrote {OUT}")
