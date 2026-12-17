"""R343 figure: judge variance decomposition / MVP protocol (pure arithmetic, no new calls).

Panel A: kappa deflation - raw exact-match overstates chance-corrected kappa; local demo 23pp vs
         the 2606.19544 MT-Bench cohort mean 38.6pp (reference only, never a verdict).
Panel B: four MVP pillars vs their trust thresholds (alpha, position flip, rank shift, PPI half-width)
         plus the consistency-bias paradox guard.
Panel C: accuracy x cost frontier (open self-host vs closed cloud) with the judge-variance niche
         and microglia R343 reference position; the real R323 signal clears noise by 1.57x.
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
fig.suptitle("R343 - judge variance decomposition (MVP protocol) over a neutral matrix (zero new calls)",
             fontsize=12.6, fontweight="bold", color=INK, y=0.97)

# ---- Panel A: kappa deflation ----------------------------------------------
ax = axes[0]
labels = ["local demo\n(exact match)", "local demo\n(Cohen kappa)", "MT-Bench\nEM (ref)", "MT-Bench\nkappa (ref)"]
vals = [0.84, 0.61, 0.809, 0.423]
cols = [BLUE, GREEN, MUTED, MUTED]
for i, (v, c) in enumerate(zip(vals, cols)):
    ax.bar(i, v, width=0.55, color=c, alpha=0.9)
    ax.text(i, v + 0.012, f"{v:.3f}", ha="center", fontsize=8.0, color=c, fontweight="bold")
ax.text(0.5, 0.94, "deflation 23pp (local)", ha="center", fontsize=8.2, color=RED, fontweight="bold")
ax.text(2.5, 0.60, "cohort mean Δκ 38.6pp\n(range 33.8-41.3, ref only)",
        ha="center", fontsize=7.4, color=MUTED)
ax.set_xticks(range(4))
ax.set_xticklabels(labels, fontsize=7.9, color=INK)
ax.set_ylabel("agreement", fontsize=9)
ax.set_ylim(0, 1.05)
ax.set_title("A · raw agreement overstates kappa (deflation)", fontsize=10.2, fontweight="bold", color=INK)
ax.grid(axis="y", color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)

# ---- Panel B: four MVP pillars, margin over trust gate (normalised) --------
ax = axes[1]
# Each pillar is a safety ratio: >=1.0 clears the gate. alpha uses val/thr;
# flip/rank/ppi are lower-is-better and use thr/val.
pillars = [
    ("test-retest\nalpha", "0.8235 >= 0.80", 0.8235 / 0.80),
    ("position\nflip rate", "0.0833 <= 0.10", 0.10 / 0.0833),
    ("rank shift\n(judges)", "1 <= 3", 3.0 / 1.0),
    ("PPI half\nwidth", "0.0438 <= 0.10", 0.10 / 0.0438),
]
for i, (name, note, ratio) in enumerate(pillars):
    ax.bar(i, ratio, width=0.55, color=GREEN, alpha=0.9)
    ax.text(i, ratio + 0.10, f"{ratio:.2f}x", ha="center", fontsize=8.0, color=GREEN, fontweight="bold")
    ax.text(i, 0.10, note, ha="center", fontsize=6.6, color="white", rotation=90, va="bottom")
ax.axhline(1.0, color=RED, linestyle="--", linewidth=1.1)
ax.text(3.45, 1.04, "gate 1.0x", fontsize=7.2, color=RED, ha="right")
ax.set_xticks(range(4))
ax.set_xticklabels([p[0] for p in pillars], fontsize=8.0, color=INK)
ax.set_ylim(0, 2.55)
ax.set_ylabel("margin over gate (>=1 clears)", fontsize=8.6)
ax.set_title("B · four MVP pillars clear their trust gates", fontsize=10.2, fontweight="bold", color=INK)
ax.text(0.5, 0.96, "paradox guard: alpha>0.95 AND bias>0.10 -> fail (here 0.82/0.08 -> clear)",
        ha="center", va="top", fontsize=7.0, color=MUTED, transform=ax.transAxes)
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
ax.text(58, 52, "Judge-variance niche: a raw-agreement win can be\n23-41pp deflation; rank shifts up to 14 places.\nR323 real signal clears noise 24.45/15.58 = 1.57x.",
        fontsize=7.1, color=AMBER,
        bbox=dict(boxstyle="round,pad=0.3", fc="#fffaf0", ec=AMBER, alpha=0.9))
ax.scatter(0.05, 0.5, s=130, color=PURPLE, marker="*", zorder=6)
ax.annotate("R343 zero-call judge-variance gate\n(reference, not a public rank)", (0.05, 0.5), xytext=(7, 8),
            textcoords="offset points", fontsize=7.2, color=PURPLE)
ax.set_xlabel("approx. input tokens per query (K)", fontsize=9)
ax.set_ylabel("reported benchmark accuracy (%)", fontsize=9)
ax.grid(color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)
ax.legend(handles=[
    plt.Line2D([], [], color=BLUE, marker="o", ls="", label="open self-host"),
    plt.Line2D([], [], color=AMBER, marker="s", ls="", label="closed cloud"),
    plt.Line2D([], [], color=RED, marker="X", ls="", label="correct-use niche (low-ground)"),
    plt.Line2D([], [], color=PURPLE, marker="*", ls="", label="microglia R343 (reference)"),
], fontsize=7.0, loc="lower right", framealpha=0.9)
ax.set_title("C · accuracy x cost frontier (judge-variance niche)", fontsize=10.5, fontweight="bold", color=INK)

plt.subplots_adjust(top=0.88, hspace=0.32, wspace=0.28)
plt.tight_layout(rect=[0, 0, 1, 0.92])
OUT = "/workspace/microglia-docs/figures/r343-judge-variance-decomposition.png"
fig.savefig(OUT, dpi=150, bbox_inches="tight")
print(f"wrote {OUT}")
