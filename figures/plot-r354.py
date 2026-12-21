"""R354 figure: evidence-linked memory — storing each insight with the run it came from lets
an agent descend to evidence when a lesson is wrong, out of scope or conflicting; this recovers
memory-induced degradation at a bounded read cost.

Panel A: per-suite scores for no memory, same insights only and evidence-linked memory.
Panel B: gain and regression counts per benchmark for evidence-linked memory.
Panel C: build-budget scaling and cross-model replication.
Panel D: deterministic evidence-descent policy replay (12 synthetic episodes).
All numbers are the committed fixture's arithmetic, not model calls.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK = "#1a202c"; MUTED = "#4a5568"; RED = "#c53030"; GREEN = "#2f855a"
BLUE = "#2b6cb0"; AMBER = "#b7791f"; PURPLE = "#6b46c1"; GRID = "#e2e8f0"

fig, axes = plt.subplots(2, 2, figsize=(15.6, 10.4))
fig.suptitle("R354 - evidence-linked memory: insights linked to source runs cut memory-induced degradation at 1.17x test cost",
             fontsize=11.4, fontweight="bold", color=INK, y=0.978)

# ---- Panel A: per-suite scores --------------------------------------------
ax = axes[0][0]
suites = ["ALF\nseen", "ALF\nunseen", "Sci\nseen", "Sci\nunseen", "PlanCraft\nnormal", "PlanCraft\nchallenge", "Tau3\nretail", "App\nWorld"]
none = [94.4, 94.3, 83.7, 72.3, 56.3, 86.8, 75.4, 72.7]
ins = [96.7, 97.3, 94.9, 88.7, 73.0, 85.1, 86.8, 73.7]
wt = [98.7, 98.8, 96.1, 93.3, 81.3, 88.2, 89.5, 75.8]
x = np.arange(len(suites))
w = 0.27
ax.bar(x - w, none, width=w, color=MUTED, alpha=0.85, label="no memory (avg 79.5)")
ax.bar(x, ins, width=w, color=BLUE, alpha=0.9, label="insights only (avg 87.0)")
ax.bar(x + w, wt, width=w, color=GREEN, alpha=0.9, label="evidence-linked (avg 90.2)")
for xi, v in zip(x - w, none):
    ax.text(xi, v + 1.0, f"{v:.1f}", ha="center", fontsize=6.0, color=INK)
for xi, v in zip(x, ins):
    ax.text(xi, v + 1.0, f"{v:.1f}", ha="center", fontsize=6.0, color=INK)
for xi, v in zip(x + w, wt):
    ax.text(xi, v + 1.0, f"{v:.1f}", ha="center", fontsize=6.0, color=GREEN, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(suites, fontsize=6.8)
ax.set_ylim(0, 118)
ax.set_ylabel("score (success rate / mean score)", fontsize=8.4)
ax.set_title("A. Evidence-linked memory is best on all 8 suites (+3.2 over same insights)",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.legend(fontsize=6.6, frameon=False, loc="upper left", ncol=1, bbox_to_anchor=(0.01, 0.99))

# ---- Panel B: gain and regression -----------------------------------------
ax = axes[0][1]
bench = ["ALFWorld", "ScienceWorld", "PlanCraft", "Tau3-bench", "AppWorld"]
gain = [8.7, 20.0, 52.7, 2.3, 29.0]
reg = [1.7, 3.3, 3.0, 5.3, 12.7]
y = np.arange(len(bench))
h = 0.36
ax.barh(y - h / 2, gain, height=h, color=GREEN, alpha=0.9, label="gain count (higher better)")
ax.barh(y + h / 2, reg, height=h, color=RED, alpha=0.85, label="regression count (lower better)")
for yi, g, r in zip(y, gain, reg):
    ax.text(g + 0.8, yi - h / 2, f"{g:.1f}", va="center", fontsize=7.0, color=INK)
    ax.text(r + 0.8, yi + h / 2, f"{r:.1f}", va="center", fontsize=7.0, color=INK)
ax.set_yticks(y)
ax.set_yticklabels(bench, fontsize=7.5)
ax.invert_yaxis()
ax.set_xlim(0, 86)
ax.set_xlabel("tasks moved, averaged over trials", fontsize=8.4)
ax.set_title("B. Highest gain in 4/5 benchmarks and lowest regression in 5/5",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="x", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.legend(fontsize=6.6, frameon=False, loc="lower right")
ax.text(0.98, 0.97,
        "overall regression: linked 4.5% vs same insights 6.5% vs rerun 9.7%\n"
        "gain over rerun: linked +35pp vs insights +27pp vs prior +7-14pp\n"
        "7 of 8 suites lower; error/out-of-scope regressions halved",
        transform=ax.transAxes, fontsize=6.4, color=MUTED, ha="right", va="top",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel C: build budget and cross-model --------------------------------
ax = axes[1][0]
labels = ["No\nmemory", "AWM\nx9 build", "Reasoning\nBank x3", "ExpeL\nx3 build", "Same\ninsights", "Evidence\nlinked"]
vals = [79.5, 83.8, 82.8, 83.3, 87.0, 90.2]
cols = [MUTED, AMBER, AMBER, AMBER, BLUE, GREEN]
x = np.arange(len(labels))
ax.bar(x, vals, width=0.62, color=cols, alpha=0.9)
for xi, v in zip(x, vals):
    ax.text(xi, v + 0.35, f"{v:.1f}", ha="center", fontsize=7.4, color=INK, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=6.9)
ax.set_ylim(74, 94)
ax.set_ylabel("average score over suites", fontsize=8.4)
ax.set_title("C. Even 9x build budget does not close the gap; 1.17x test cost buys +3.2",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.text(0.02, 0.98,
        "cross-model (GLM-5.3-flash): no memory 71.2 -> same insights 90.9 -> linked 92.7\n"
        "linked best on all 3 suites (+21.5 over no memory, +1.8 over same insights)\n"
        "test-time cost: 1.17x for +3.2 points (~5.3% extra cost per point)",
        transform=ax.transAxes, fontsize=6.4, color=MUTED, ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel D: descent replay ----------------------------------------------
ax = axes[1][1]
pols = ["Insights\nonly", "Always\ndescend", "Triggered\ndescend", "Evidence\ngate"]
succ = [16.6667, 58.3333, 58.3333, 91.6667]
reads = [0.0, 1.1667, 0.9167, 0.9167]
x = np.arange(4)
ax.bar(x, succ, width=0.56, color=[RED, AMBER, BLUE, GREEN], alpha=0.9)
for xi, v, r in zip(x, succ, reads):
    ax.text(xi, v + 2.2, f"{v:.1f}%", ha="center", fontsize=8.0, color=INK, fontweight="bold")
    ax.text(xi, max(v / 2, 8), f"{r:.2f} reads\n/episode", ha="center", va="center", fontsize=6.5, color="white", fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(pols, fontsize=7.5)
ax.set_ylim(0, 132)
ax.set_ylabel("synthetic episode success (%)", fontsize=8.4)
ax.set_title("D. Evidence gate recovers 91.7% at 0.92 reads/episode; triggers save reads",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.text(0.5, 0.97,
        "12 synthetic episodes: 4 correct, 3 wrong, 2 out of scope, 1 conflicting, 2 failed-source\n"
        "gate recovers wrong 0->3, out-of-scope 0->1, conflicting 0->1, failed-source 0->2\n"
        "only failure: unlinked untriggered out-of-scope episode; never worse than insights only",
        transform=ax.transAxes, fontsize=6.4, color=MUTED, ha="center", va="top",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))

fig.tight_layout(rect=[0, 0, 1, 0.955])
fig.savefig("/workspace/microglia-docs/figures/r354-evidence-link-gate.png", dpi=170, facecolor="white")
print("wrote r354-evidence-link-gate.png")
