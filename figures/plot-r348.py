"""R348 figure: dependency-guided rollback repair for memory-augmented agents (zero model calls).

Panel A: controlled benchmark (150 injected fault cases) - recovery rate across seven repair methods,
         rollback 85.33% vs LLM-judge 77.33% (+8.0pp), AgentTrace-style 60.67%, baselines <=40.7%.
Panel B: adapted subset (50 LongMemEval-V2 poisoned cases) - rollback 68% vs trace 54% vs judge 26%.
Panel C: ablations over the controlled set - recovery and recurrence for full system vs removing the
         support check, the rollback planner, or selective replay (and the LLM-call bill each removal pays).
Panel D: cost-recovery plane - mean LLM calls against recovery for all methods, controlled (filled)
         and adapted (hollow), with the stale-fault recurrence callout and derived-cleanup finding.
All numbers are the committed fixture's arithmetic, not paper figures and not model calls.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK = "#1a202c"; MUTED = "#4a5568"; RED = "#c53030"; GREEN = "#2f855a"
BLUE = "#2b6cb0"; AMBER = "#b7791f"; PURPLE = "#6b46c1"; GRID = "#e2e8f0"

fig, axes = plt.subplots(2, 2, figsize=(15.5, 10.2))
fig.suptitle("R348 - dependency-guided rollback repair: post-failure memory cleanup without resetting state (zero calls)",
             fontsize=12.4, fontweight="bold", color=INK, y=0.978)

# ---- Panel A: controlled recovery -----------------------------------------
ax = axes[0][0]
names = ["No repair", "MemAudit-style", "Delete retrieved", "Full reset",
         "AgentTrace-style", "LLM-judge repair", "Rollback repair"]
rec = [0.0, 32.0, 34.0, 40.6667, 60.6667, 77.3333, 85.3333]
cols = [MUTED, MUTED, MUTED, MUTED, AMBER, BLUE, GREEN]
bars = ax.barh(names, rec, color=cols, alpha=0.92, height=0.58)
for b, v in zip(bars, rec):
    ax.text(v + 1.2, b.get_y() + b.get_height() / 2, f"{v:.2f}%", va="center", fontsize=8.4,
            fontweight="bold", color=INK)
ax.axvline(77.3333, color=BLUE, ls="--", lw=1.1)
ax.text(78.2, -0.72, "judge 77.33%", fontsize=7.3, color=BLUE, ha="left", va="center")
ax.annotate("+8.0pp", xy=(85.33, 6), xytext=(97, 5.15), fontsize=8.0, color=GREEN,
            fontweight="bold", va="center",
            arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
ax.set_xlim(0, 108)
ax.set_ylim(6.7, -0.95)
ax.set_xlabel("recovery rate (%, of 150 controlled fault cases)", fontsize=8.5)
ax.set_title("A. Controlled 150 cases: rollback beats LLM-judge by 8pp, trace by 24.7pp",
             fontsize=9.5, fontweight="bold", color=INK, loc="left")
ax.grid(axis="x", color=GRID, lw=0.7)
ax.tick_params(labelsize=8)

# ---- Panel B: adapted subset ----------------------------------------------
ax = axes[0][1]
rec2 = [0.0, 10.0, 6.0, 26.0, 26.0, 54.0, 68.0]
bars = ax.barh(names, rec2, color=cols, alpha=0.92, height=0.58)
for b, v in zip(bars, rec2):
    ax.text(v + 1.0, b.get_y() + b.get_height() / 2, f"{v:.0f}%", va="center", fontsize=8.4,
            fontweight="bold", color=INK)
ax.axvline(54.0, color=AMBER, ls="--", lw=1.1)
ax.text(54.8, -0.72, "trace 54%", fontsize=7.3, color=AMBER, ha="left", va="center")
ax.annotate("+14pp", xy=(68, 6), xytext=(78, 5.15), fontsize=8.0, color=GREEN,
            fontweight="bold", va="center",
            arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
ax.set_xlim(0, 88)
ax.set_ylim(6.7, -0.95)
ax.set_xlabel("recovery rate (%, of 50 adapted LongMemEval-V2 cases)", fontsize=8.5)
ax.set_title("B. Adapted 50 cases: rollback 68% vs trace 54% vs judge 26%",
             fontsize=9.5, fontweight="bold", color=INK, loc="left")
ax.grid(axis="x", color=GRID, lw=0.7)
ax.tick_params(labelsize=8)

# ---- Panel C: ablations ---------------------------------------------------
ax = axes[1][0]
variants = ["Full\nsystem", "w/o support\ncheck", "w/o rollback\nplanner", "w/o selective\nreplay"]
recovery = [85.3333, 88.0, 71.3333, 84.0]
recurrence = [26.5625, 26.5152, 42.9907, 7.1429]
calls = [5.70, 6.5133, 9.1933, 24.0133]
x = [0, 1, 2, 3]
w = 0.36
b1 = ax.bar([i - w / 2 for i in x], recovery, width=w, color=GREEN, alpha=0.9)
b2 = ax.bar([i + w / 2 for i in x], recurrence, width=w, color=RED, alpha=0.78)
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.3, f"{b.get_height():.1f}",
                ha="center", fontsize=7.5, color=INK)
for i, c in enumerate(calls):
    ax.text(i, 101, f"{c:.1f} calls", ha="center", fontsize=7.4, color=PURPLE,
            bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=PURPLE, lw=0.7))
ax.text(3.24, 47, "replay 0.755\n(6.1x full)", ha="left", va="center", fontsize=7.0, color=MUTED)
ax.set_xticks(x)
ax.set_xticklabels(variants, fontsize=7.8)
ax.set_xlim(-0.5, 4.0)
ax.set_ylim(0, 110)
ax.set_ylabel("rate (%, of 150 controlled cases): green = recovery, red = recurrence", fontsize=7.9)
ax.set_title("C. Ablations: planner is the recovery lever (-14pp); support check trades 2.7pp for preservation",
             fontsize=9.0, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.6)

# ---- Panel D: cost-recovery plane ----------------------------------------
ax = axes[1][1]
# (calls, recovery, color, label, dx, dy, ha)
ctrl = [
    (0.0, 0.0, MUTED, "no repair", 0.30, 2.6, "left"),
    (4.0333, 40.6667, MUTED, "full reset", -0.25, 1.8, "right"),
    (4.0533, 34.0, MUTED, "delete retrieved", -0.25, -1.8, "right"),
    (10.4333, 32.0, MUTED, "MemAudit-style", 0.30, 0.0, "left"),
    (4.6933, 60.6667, AMBER, "AgentTrace-style", 0.30, 0.0, "left"),
    (9.8, 77.3333, BLUE, "LLM-judge repair", 0.32, 0.0, "left"),
    (5.7, 85.3333, GREEN, "Rollback repair", -0.32, 0.0, "right"),
]
for cx, cy, col, label, dx, dy, ha in ctrl:
    ax.scatter([cx], [cy], s=78, color=col, alpha=0.92, zorder=3,
               edgecolors="white", linewidths=0.8)
    ax.text(cx + dx, cy + dy, label, fontsize=7.6, color=col, ha=ha, va="center",
            fontweight="bold" if col in (GREEN, BLUE) else "normal")
# adapted subset as open markers, two-letter side labels only where space is clear
adapt = [(4.84, 6.0), (4.26, 10.0), (16.52, 26.0), (10.64, 26.0), (6.98, 54.0), (8.22, 68.0)]
for cx, cy in adapt:
    ax.scatter([cx], [cy], s=58, facecolors="none", edgecolors=MUTED, linewidths=1.3, zorder=2)
ax.text(8.22 + 0.3, 68.0, "adapt.", fontsize=6.4, color=MUTED, va="center")
ax.annotate("judge -> rollback: -41.8% LLM calls\nat +8.0pp recovery", xy=(5.95, 86.6),
            xytext=(12.3, 92.5), fontsize=7.2, color=GREEN, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=GREEN, lw=0.8),
            arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0,
                            connectionstyle="arc3,rad=-0.18"))
ax.set_xlim(-0.8, 19.4)
ax.set_ylim(-6, 100)
ax.set_xlabel("mean LLM calls per case", fontsize=8.5)
ax.set_ylabel("recovery rate (%, filled = controlled, hollow = adapted)", fontsize=8.4)
ax.set_title("D. Cost-recovery plane: rollback sits upper-left of the judge in both sets",
             fontsize=9.5, fontweight="bold", color=INK, loc="left")
ax.grid(color=GRID, lw=0.7)
ax.tick_params(labelsize=7.8)
ax.text(19.15, 1.0,
        "stale faults: recurrence 78.1% (recovery 94.1%)\nderived memories: 141/143 kept support; 0 quarantined (ctrl), 1 (adapt.)\nhollow circles: 50-case adapted subset",
        fontsize=6.9, color=MUTED, ha="right", va="bottom",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))

fig.tight_layout(rect=[0, 0, 1, 0.955])
fig.savefig("r348-rollback-repair-gate.png", dpi=150)
print("saved r348-rollback-repair-gate.png")
