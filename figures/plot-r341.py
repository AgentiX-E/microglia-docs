"""R341 figure: real-data adversarial sub-leaderboard replay.

Panel A: always-in vs causal-gated arms on the real R323 reading (harm 5 -> 0, gain retained 95.66%).
Panel B: regression-to-noise decision (net gain 24.45pp > 15.58pp floor; harm 2.54% < 12.5% flip).
Panel C: accuracy x cost frontier with the correct-use low-ground and the open-source CAUSAL-LOCOMO note.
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
fig.suptitle("R341 - replay the causal gate on a real adversarial reading (zero new calls)",
             fontsize=13, fontweight="bold", color=INK, y=0.99)

# ---- Panel A: two arms ------------------------------------------------------
ax = axes[0]
arms = ["always-in", "causal-gated"]
harm = [5, 0]
gain = [28.3, 27.1]  # illustrative shared-scale bar, not a claimed metric
x = [0, 1]
w = 0.34
b1 = ax.bar([i - w / 2 for i in x], harm, w, color=RED, alpha=0.9, label="control-only harms")
ax2 = ax.twinx()
b2 = ax2.bar([i + w / 2 for i in x], gain, w, color=GREEN, alpha=0.85, label="total gain (a.u.)")
for i, v in enumerate(harm):
    ax.text(i - w / 2, v + 0.12, str(v), ha="center", fontsize=9, color=RED, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(arms, fontsize=9.5, color=INK)
ax.set_ylabel("control-only harms (games)", fontsize=9, color=RED)
ax2.set_ylabel("gain (relative bars)", fontsize=9, color=GREEN)
ax.set_ylim(0, 6.2)
ax2.set_ylim(0, 40)
ax.set_title("A · gate drops the sole harm kind, keeps 95.66% of gain",
             fontsize=10.5, fontweight="bold", color=INK)
ax.text(0.5, -0.20, "dropped kind = examine (lowest paired gain 0.0968, carries all 5 harms)",
        ha="center", fontsize=8.0, color=MUTED, transform=ax.transAxes)
ax.grid(axis="y", color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)

# ---- Panel B: regression-to-noise ------------------------------------------
ax = axes[1]
ax.set_title("B · net gain clears the lane's noise floor (WikiTrace)",
             fontsize=10.5, fontweight="bold", color=INK)
# magnitude comparison (top two bars) + two rate comparisons below
ax.barh(2, 24.4526, height=0.40, color=GREEN, alpha=0.9)
ax.barh(1, 15.5843, height=0.40, color=MUTED, alpha=0.8)
ax.text(24.4526 + 0.3, 2, "24.45 pp", va="center", fontsize=8.6, color=GREEN, fontweight="bold")
ax.text(15.5843 + 0.3, 1, "15.58 pp floor", va="center", fontsize=8.6, color=MUTED)
ax.text(0, -0.15, "harm rate 2.54% < flip rate 12.5%", va="center", fontsize=8.8,
        color=GREEN, fontweight="bold", transform=ax.transData)
ax.text(0, -0.55, "both hold -> replicationVerified = true", va="center", fontsize=8.6,
        color=INK, transform=ax.transData)
ax.text(0, -0.90, "change one number -> its verdict flips to false", va="center", fontsize=7.8,
        color=MUTED, transform=ax.transData)
ax.set_yticks([1, 2])
ax.set_yticklabels(["noise floor", "net gain"], fontsize=9, color=INK)
ax.set_ylim(-1.2, 2.6)
ax.set_xlim(0, 30)
ax.set_xlabel("percentage points", fontsize=9)
ax.grid(axis="x", color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)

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
ax.annotate("CAUSAL-LOCOMO data is open-source:\nper-memory useful/harmful labels +\ns_det scoring -> zero-API gate replay",
            xy=(15, 81.6), xytext=(52, 52), fontsize=7.2, color=RED,
            arrowprops=dict(arrowstyle="->", color=RED, lw=1.0))
ax.scatter(0.05, 0.5, s=130, color=PURPLE, marker="*", zorder=6)
ax.annotate("R341 zero-call replay\n(reference, not a public rank)", (0.05, 0.5), xytext=(7, 8),
            textcoords="offset points", fontsize=7.2, color=PURPLE)
ax.set_xlabel("approx. input tokens per query (K)", fontsize=9)
ax.set_ylabel("reported benchmark accuracy (%)", fontsize=9)
ax.grid(color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)
ax.legend(handles=[
    plt.Line2D([], [], color=BLUE, marker="o", ls="", label="open self-host"),
    plt.Line2D([], [], color=AMBER, marker="s", ls="", label="closed cloud"),
    plt.Line2D([], [], color=RED, marker="X", ls="", label="correct-use niche (low-ground)"),
    plt.Line2D([], [], color=PURPLE, marker="*", ls="", label="microglia R341 (reference)"),
], fontsize=7.0, loc="lower right", framealpha=0.9)
ax.set_title("C · accuracy x cost frontier (open label note added)", fontsize=10.5, fontweight="bold", color=INK)

plt.tight_layout(rect=[0, 0, 1, 0.95])
OUT = "/workspace/microglia-docs/figures/r341-adversarial-subleaderboard.png"
fig.savefig(OUT, dpi=150, bbox_inches="tight")
print(f"wrote {OUT}")
