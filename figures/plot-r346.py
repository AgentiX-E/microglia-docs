"""R346 figure: the generic host-integration contract's corroboration arithmetic (zero calls).

Panel A: confidence of a distilled negative rule as distinct tasks corroborate it, under the default
         policy (base prior 0.35, activationThreshold 0.60, minSupport 0.80, untested empirical 0.50).
         The default rule interpreter caps candidate trust/weight at 0.80 (clarify/abstain),
         0.60 (outcome code) and 0.55 (reasoned down-rating).
Panel B: distinct tasks required to reach `active` for each signal, plus the same-taskId case that
         never corroborates (scoreKnowledge keeps one strongest observation per taskId ?? runId).
"""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK = "#1a202c"; MUTED = "#4a5568"; RED = "#c53030"; GREEN = "#2f855a"
BLUE = "#2b6cb0"; AMBER = "#b7791f"; PURPLE = "#6b46c1"; GRID = "#e2e8f0"

def logit(p): return math.log(p / (1 - p))
def sigmoid(x): return 1 / (1 + math.exp(-x))

BASE = 0.35
FACTOR = 0.775  # 0.55 + 0.45 * empirical(0.5) for an unapplied item
THRESH = 0.60

def conf(n, trust, weight):
    return sigmoid(logit(BASE) + n * weight * logit(trust)) * FACTOR

signals = [
    ("Clarify / abstain\n(trust 0.80, weight 0.80)", 0.80, 0.80, GREEN),
    ("Outcome code\n(trust 0.60, weight 0.60)", 0.60, 0.60, BLUE),
    ("Down-rating + reason\n(trust 0.55, weight 0.55)", 0.55, 0.55, AMBER),
]
def crossing(trust, weight):
    n = 1
    while conf(n, trust, weight) < THRESH:
        n += 1
    return n

counts = {label: crossing(t, w) for label, t, w, _ in signals}
assert counts[signals[0][0]] == 2, counts
assert counts[signals[1][0]] == 8, counts
assert counts[signals[2][0]] == 17, counts

fig, axes = plt.subplots(1, 2, figsize=(15.5, 5.6), gridspec_kw={"width_ratios": [1.35, 1.0]})
fig.suptitle("R346 - host integration contract: corroboration arithmetic under the default policy (zero calls)",
             fontsize=12.1, fontweight="bold", color=INK, y=0.97)

# ---- Panel A: confidence curves -------------------------------------------
ax = axes[0]
ns = list(range(0, 21))
for label, trust, weight, color in signals:
    ys = [conf(n, trust, weight) * 100 for n in ns]
    ax.plot(ns, ys, color=color, lw=2.2, label=label)
    n_star = crossing(trust, weight)
    y_star = conf(n_star, trust, weight) * 100
    ax.plot([n_star], [y_star], marker="o", color=color, ms=7, zorder=5)
    dx, dy = {"Clarify / abstain\n(trust 0.80, weight 0.80)": (1.4, 17.5),
              "Outcome code\n(trust 0.60, weight 0.60)": (0.5, 6.0),
              "Down-rating + reason\n(trust 0.55, weight 0.55)": (0.5, -9.5)}[label]
    ax.annotate(f"n={n_star}: {y_star:.1f}%", xy=(n_star, y_star), xytext=(n_star + dx, y_star + dy),
                fontsize=7.8, color=color, fontweight="bold")
ax.axhline(THRESH * 100, color=RED, ls="--", lw=1.3)
ax.text(4.2, THRESH * 100 + 2.6, "activationThreshold 0.60", ha="left", fontsize=7.8, color=RED)
ax.axhspan(0, THRESH * 100, color=GRID, alpha=0.35)
ax.text(0.3, 22, "candidate - stored, not injected", fontsize=7.6, color=MUTED)
ax.set_xlim(0, 20); ax.set_ylim(0, 100)
ax.set_xticks(range(0, 21, 2))
ax.set_xlabel("distinct tasks corroborating the same scope + reasonCode", fontsize=8.5)
ax.set_ylabel("confidence (scoreKnowledge, untested empirical 0.5)", fontsize=8.5)
ax.set_title("A. One task, one observation: confidence rises only with distinct tasks",
             fontsize=9.5, fontweight="bold", color=INK)
ax.grid(axis="y", color=GRID, lw=0.7)
ax.legend(fontsize=7.2, loc="lower right", frameon=False)
ax.tick_params(labelsize=7.5)

# ---- Panel B: distinct tasks to active ------------------------------------
ax = axes[1]
labels = ["Clarify /\nabstain", "Outcome\ncode", "Down-rating\n+ reason"]
vals = [crossing(t, w) for _, t, w, _ in signals]
cols = [s[3] for s in signals]
bars = ax.bar(labels, vals, color=cols, alpha=0.9, width=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.4, str(v), ha="center", fontsize=10.5,
            fontweight="bold", color=INK)
ax.set_ylim(0, 24)
ax.set_ylabel("distinct tasks before a rule becomes active", fontsize=8.5)
ax.set_title("B. Distinct tasks to active - and the identity that never gets there",
             fontsize=9.5, fontweight="bold", color=INK)
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=8.0)
ax.text(0.5, 22.9, "Session id as taskId: 20 attempts, 1 identity -> 0 active rules",
        ha="center", va="center", fontsize=7.4, color=RED,
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=RED, lw=0.9))
ax.text(0.5, 21.2, "candidate.trust = min(event.trust, ceiling); weight = ceiling",
        ha="center", va="center", fontsize=7.2, color=MUTED)

fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig("r346-host-corroboration-arithmetic.png", dpi=150)
print("counts", vals)
