"""R345 figure: decision-critical memory / DC-Bench paired-accuracy protocol (zero calls).

Panel A: paired vs marginal accuracy per memory policy - paired refuses one-correct pairs; a
         constant default action reports 27.5% marginal and 0% paired.
Panel B: field selection - the ledger keeps observed action-changing fields (recall 1, precision 1)
         while similarity/recency selectors miss far-away critical fields and keep irrelevant ones.
Panel C: accuracy x cost frontier (open self-host vs closed cloud) with the decision-critical niche:
         ledger reaches 42.5% paired at 0.3239x full-history tokens; full history 46.25% at 3.09x.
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

fig, axes = plt.subplots(1, 3, figsize=(19.5, 5.8))
fig.suptitle("R345 - decision-critical memory: keep what changes the next action, score pairs (zero new calls)",
             fontsize=12.1, fontweight="bold", color=INK, y=0.97)

# ---- Panel A: paired vs marginal ------------------------------------------
ax = axes[0]
policies = ["Full\nhistory", "Recent\nwindow", "Retrieval\nmemory", "Summary\nmemory", "Ledger", "Default\naction"]
paired = [46.25, 22.5, 27.5, 18.75, 42.5, 0.0]
marginal = [66.25, 38.75, 42.5, 33.75, 63.75, 27.5]
x = list(range(len(policies)))
w = 0.38
ax.bar([i - w/2 for i in x], marginal, w, color=MUTED, alpha=0.55, label="marginal (per-trajectory)")
ax.bar([i + w/2 for i in x], paired, w, color=BLUE, alpha=0.9, label="paired (both must be right)")
for i in x:
    ax.text(i - w/2, marginal[i] + 1.2, f"{marginal[i]:g}", ha="center", fontsize=7.0, color=MUTED)
    ax.text(i + w/2, paired[i] + 1.2, f"{paired[i]:g}", ha="center", fontsize=7.0, color=BLUE, fontweight="bold")
ax.text(2.6, 78, "Default action: 27.5% marginal, 0% paired -\none-correct pairs do not earn credit.",
        ha="center", va="center", fontsize=7.0, color=RED,
        bbox=dict(boxstyle="round,pad=0.3", fc="#fff5f5", ec=RED, alpha=0.92))
ax.set_xticks(x); ax.set_xticklabels(policies, fontsize=7.4, color=INK)
ax.set_ylabel("accuracy (%)", fontsize=9); ax.set_ylim(0, 92)
ax.set_title("A - paired accuracy is stricter than marginal", fontsize=10.2, fontweight="bold", color=INK)
ax.legend(fontsize=7.0, loc="upper right", framealpha=0.9)
ax.grid(axis="y", color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)

# ---- Panel B: field selection ---------------------------------------------
ax = axes[1]
selectors = ["Similarity\nselector", "Recency\nselector", "Decision\nledger"]
recall = [0.3333, 0.0, 1.0]
precision = [0.3333, 0.0, 1.0]
x = list(range(len(selectors)))
ax.bar([i - w/2 for i in x], recall, w, color=AMBER, alpha=0.85, label="recall of critical fields")
ax.bar([i + w/2 for i in x], precision, w, color=GREEN, alpha=0.85, label="precision")
for i in x:
    ax.text(i - w/2, recall[i] + 0.025, f"{recall[i]:.4g}", ha="center", fontsize=7.2, color=AMBER)
    ax.text(i + w/2, precision[i] + 0.025, f"{precision[i]:.4g}", ha="center", fontsize=7.2, color=GREEN)
ax.text(1.05, 0.66, "Ledger rule: keep iff value and\naction both change\n(f1,f2,f6 kept; f3,f4 dropped; f5 unresolved)",
        ha="center", va="center", fontsize=6.9, color=MUTED,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=GRID, alpha=0.95))
ax.set_xticks(x); ax.set_xticklabels(selectors, fontsize=7.6, color=INK)
ax.set_ylabel("score (0-1)", fontsize=9); ax.set_ylim(0, 1.28)
ax.set_title("B - selection keeps only action-changing fields", fontsize=10.2, fontweight="bold", color=INK)
ax.legend(fontsize=7.0, loc="upper left", framealpha=0.9)
ax.grid(axis="y", color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)

# ---- Panel C: accuracy x cost frontier ------------------------------------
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
    ax.scatter(tok, acc, s=95, color=col, marker=mk, zorder=4, edgecolor="white", linewidth=0.9)
    ax.annotate(name, (tok, acc), xytext=off[name], textcoords="offset points", fontsize=7.2, color=col)
for name, acc, tok, dx in [("MINTEval", 27.9, 138.8, -54), ("MemTrapBench", 42.0, 40.0, 5), ("CAUSAL-LOCOMO", 81.6, 15.0, 8)]:
    ax.scatter(tok, acc, s=145, color=RED, marker="X", zorder=5, edgecolor="white", linewidth=0.9)
    ax.annotate(name, (tok, acc), xytext=(dx, -12), textcoords="offset points", fontsize=7.2, color=RED, fontweight="bold")
# DC-Bench reference points (paper, not microglia score)
ax.scatter(17.6, 41.7, s=110, color=GREEN, marker="^", zorder=5)
ax.annotate("full history\n46.25% paired / 17.6k", (17.6, 41.7), xytext=(8, 7), textcoords="offset points", fontsize=6.8, color=GREEN)
ax.scatter(5.7, 37.5, s=110, color=GREEN, marker="^", zorder=5)
ax.annotate("DC-Ledger (paper)\n37.5% L2 / 5.7k", (5.7, 37.5), xytext=(8, -18), textcoords="offset points", fontsize=6.8, color=GREEN)
ax.text(58, 50, "Decision-critical niche: ledger keeps\naction-changing fields at 0.3239x tokens\n(demo paired 42.5% vs best baseline 27.5%,\nlong-distance 35% vs 12.5%).",
        fontsize=7.0, color=AMBER,
        bbox=dict(boxstyle="round,pad=0.3", fc="#fffaf0", ec=AMBER, alpha=0.9))
ax.scatter(0.05, 0.5, s=130, color=PURPLE, marker="*", zorder=6)
ax.annotate("R345 zero-call decision-critical gate\n(reference, not a public rank)", (0.05, 0.5), xytext=(7, 8),
            textcoords="offset points", fontsize=7.2, color=PURPLE)
ax.set_xlabel("approx. input tokens per query (K)", fontsize=9)
ax.set_ylabel("reported benchmark accuracy (%)", fontsize=9)
ax.grid(color=GRID, linestyle=":", linewidth=0.8, alpha=0.7)
ax.legend(handles=[
    plt.Line2D([], [], color=BLUE, marker="o", ls="", label="open self-host"),
    plt.Line2D([], [], color=AMBER, marker="s", ls="", label="closed cloud"),
    plt.Line2D([], [], color=RED, marker="X", ls="", label="correct-use niche (low-ground)"),
    plt.Line2D([], [], color=GREEN, marker="^", ls="", label="DC-Bench paper reference"),
    plt.Line2D([], [], color=PURPLE, marker="*", ls="", label="microglia R345 (reference)"),
], fontsize=6.8, loc="lower right", framealpha=0.9)
ax.set_title("C - accuracy x cost frontier (decision-critical niche)", fontsize=10.2, fontweight="bold", color=INK)

plt.subplots_adjust(top=0.88, hspace=0.32, wspace=0.26)
plt.tight_layout(rect=[0, 0, 1, 0.92])
OUT = "/workspace/microglia-docs/figures/r345-decision-critical-memory-gate.png"
fig.savefig(OUT, dpi=150, bbox_inches="tight")
print(f"wrote {OUT}")
