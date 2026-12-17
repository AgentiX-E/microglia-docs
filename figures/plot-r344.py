"""R344 figure: bounded retention / TraceRetain "Similarity is not Utility" (pure arithmetic, zero calls).

Panel A: similarity vs Precision@5 under 75% noisy writes - unbounded memory has the HIGHEST mean
         similarity (0.87) but the LOWEST precision (12.4%); failed distractors sit closest to the query.
Panel B: Precision@5 clean -> noisy - FIFO-K50 collapses (15.8 -> 3.8) while TraceRetain-CEM is flat
         (16.9 -> 16.6); only retention-aware scorers reach sign-test significance (p<0.05).
Panel C: accuracy x cost frontier (open self-host vs closed cloud) with the bounded-retention niche
         and microglia R344 reference position; capacity ratio 400/50 = 8x footprint reduction.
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
fig.suptitle("R344 - bounded memory retention (TraceRetain similarity-not-utility, zero new calls)",
             fontsize=12.3, fontweight="bold", color=INK, y=0.97)

# ---- Panel A: similarity is not utility ------------------------------------
ax = axes[0]
policies = ["Unbounded", "FIFO-K50", "TR-Linear-K50", "TR-CEM-K50"]
sim = [0.87, 0.81, 0.83, 0.82]
prec_noisy = [0.124, 0.038, 0.154, 0.166]
x = range(4)
ax.plot(x, sim, color=BLUE, marker="o", lw=2, label="mean retrieval similarity")
ax.plot(x, prec_noisy, color=RED, marker="s", lw=2, label="Precision@5 (noisy)")
for i in x:
    ax.text(i, sim[i] + 0.02, f"{sim[i]:.2f}", ha="center", fontsize=7.6, color=BLUE, fontweight="bold")
    ax.text(i, prec_noisy[i] + 0.02, f"{prec_noisy[i]*100:.1f}%", ha="center", fontsize=7.6, color=RED)
ax.text(3.95, 0.46, "Unbounded: highest similarity\n(0.87), lowest precision (12.4%) -\nfailed distractors sit closest to\nthe query in embedding space.",
        ha="right", fontsize=7.0, color=AMBER, va="top",
        bbox=dict(boxstyle="round,pad=0.3", fc="#fffaf0", ec=AMBER, alpha=0.92))
ax.set_xticks(list(x))
ax.set_xticklabels(policies, fontsize=7.7, color=INK, rotation=12)
ax.set_ylabel("score (0-1)", fontsize=9)
ax.set_ylim(0, 0.98)
ax.set_title("A · Similarity ≠ Utility (75% noisy writes)", fontsize=10.2, fontweight="bold", color=INK)
ax.legend(fontsize=7.0, loc="center right", framealpha=0.9)
ax.grid(axis="y", color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)

# ---- Panel B: Precision@5 clean -> noisy retention -------------------------
ax = axes[1]
clean = [20.2, 15.8, 16.1, 16.9]
noisy = [12.4, 3.8, 15.4, 16.6]
w = 0.36
for i in x:
    ax.bar(i - w/2, clean[i], w, color=MUTED, alpha=0.6, label="clean" if i == 0 else "")
    col = GREEN if i >= 2 else RED
    ax.bar(i + w/2, noisy[i], w, color=col, alpha=0.9, label="noisy (75%)" if i == 0 else "")
    ax.text(i - w/2, clean[i] + 0.5, f"{clean[i]:.1f}", ha="center", fontsize=7.0, color=MUTED)
    ax.text(i + w/2, noisy[i] + 0.5, f"{noisy[i]:.1f}", ha="center", fontsize=7.0, color=col, fontweight="bold")
ax.text(2.5, 21.5, "sign test vs no memory:\nTR-CEM p=0.012, TR-Linear p=0.022 (sig.)\nUnbounded p=0.065, FIFO p=0.109 (n.s.)",
        ha="center", va="top", fontsize=6.9, color=MUTED)
ax.set_xticks(list(x))
ax.set_xticklabels(policies, fontsize=7.7, color=INK, rotation=12)
ax.set_ylabel("Precision@5 (%)", fontsize=9)
ax.set_ylim(0, 26)
ax.set_title("B · bounded retention stays flat; cache heuristics collapse", fontsize=9.9, fontweight="bold", color=INK)
ax.legend(fontsize=7.2, loc="upper right", framealpha=0.9)
ax.grid(axis="y", color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)

# ---- Panel C: accuracy x cost frontier -------------------------------------
ax = axes[2]
pts = [
    ("Mem0", 88.0, 2.5, True),
    ("Zep/Graphiti", 94.7, 14.2, False),
    ("MemOS", 88.83, 4.8, True),
    ("supermemory", 94.0, 5.0, False),
    ("Letta/MemGPT", 74.0, 14.2, True),
    ("A-MEM", 70.6, 20.0, True),
    ("MIRIX-2.0", 72.6, 18.0, True),
]
off = {"Mem0": (6, 6), "Zep/Graphiti": (6, -11), "MemOS": (-4, 6),
       "supermemory": (6, 4), "Letta/MemGPT": (6, 4), "A-MEM": (-2, -12), "MIRIX-2.0": (6, 4)}
for name, acc, tok, is_open in pts:
    col = BLUE if is_open else AMBER
    mk = "o" if is_open else "s"
    ax.scatter(tok, acc, s=100, color=col, marker=mk, zorder=4, edgecolor="white", linewidth=0.9)
    ax.annotate(name, (tok, acc), xytext=off[name], textcoords="offset points", fontsize=7.4, color=col)
for name, acc, tok, dx in [("MINTEval", 27.9, 138.8, -54), ("MemTrapBench", 42.0, 40.0, 5), ("CAUSAL-LOCOMO", 81.6, 15.0, 8)]:
    ax.scatter(tok, acc, s=150, color=RED, marker="X", zorder=5, edgecolor="white", linewidth=0.9)
    ax.annotate(name, (tok, acc), xytext=(dx, -12), textcoords="offset points", fontsize=7.4, color=RED, fontweight="bold")
ax.text(58, 52, "Bounded-retention niche: at capacity, similarity-\n/FIFO eviction keeps failed distractors;\nscore-ranked eviction keeps precision.\nK=50 vs 400 = 8x smaller footprint.",
        fontsize=7.0, color=AMBER,
        bbox=dict(boxstyle="round,pad=0.3", fc="#fffaf0", ec=AMBER, alpha=0.9))
ax.scatter(0.05, 0.5, s=130, color=PURPLE, marker="*", zorder=6)
ax.annotate("R344 zero-call bounded-retention gate\n(reference, not a public rank)", (0.05, 0.5), xytext=(7, 8),
            textcoords="offset points", fontsize=7.2, color=PURPLE)
ax.set_xlabel("approx. input tokens per query (K)", fontsize=9)
ax.set_ylabel("reported benchmark accuracy (%)", fontsize=9)
ax.grid(color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)
ax.legend(handles=[
    plt.Line2D([], [], color=BLUE, marker="o", ls="", label="open self-host"),
    plt.Line2D([], [], color=AMBER, marker="s", ls="", label="closed cloud"),
    plt.Line2D([], [], color=RED, marker="X", ls="", label="correct-use niche (low-ground)"),
    plt.Line2D([], [], color=PURPLE, marker="*", ls="", label="microglia R344 (reference)"),
], fontsize=7.0, loc="lower right", framealpha=0.9)
ax.set_title("C · accuracy x cost frontier (bounded-retention niche)", fontsize=10.5, fontweight="bold", color=INK)

plt.subplots_adjust(top=0.88, hspace=0.32, wspace=0.28)
plt.tight_layout(rect=[0, 0, 1, 0.92])
OUT = "/workspace/microglia-docs/figures/r344-bounded-retention-gate.png"
fig.savefig(OUT, dpi=150, bbox_inches="tight")
print(f"wrote {OUT}")
