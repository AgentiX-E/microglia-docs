"""R355 figure: anti-persistence — storing synthesized abstractions reproduces the errors
they were distilled from, while the trajectories stay useful; discarding guidance after
use leads nine-setting success at the lowest call cost.

Panel A: mean held-out success across the nine backbone x benchmark settings.
Panel B: persist vs discard deltas in the four settings that compare them.
Panel C: success vs per-task LLM-call cost, plus the three sensitivity sweeps.
Panel D: deterministic 12-episode replay (selector, discard vs persist, reproduction).
All numbers are the committed fixture's arithmetic, not model calls.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK = "#1a202c"; MUTED = "#4a5568"; RED = "#c53030"; GREEN = "#2f855a"
BLUE = "#2b6cb0"; AMBER = "#b7791f"; PURPLE = "#6b46c1"; GRID = "#e2e8f0"

fig, axes = plt.subplots(2, 2, figsize=(15.6, 10.4))
fig.suptitle("R355 - anti-persistence: discarding synthesized guidance avoids error reproduction at the lowest call cost",
             fontsize=11.4, fontweight="bold", color=INK, y=0.978)

# ---- Panel A: mean success across nine settings ---------------------------
ax = axes[0][0]
methods = ["ReAct", "Reflexion", "ExpeL", "AutoRefine", "Traj.\nmem.", "Abs.\nmem.", "Joint\nmem.", "Anti-\npersist."]
vals = [40.6444, 52.8667, 44.9889, 46.7111, 53.5, 48.9556, 49.3222, 59.8778]
cols = [MUTED, MUTED, MUTED, MUTED, BLUE, PURPLE, AMBER, GREEN]
x = np.arange(len(methods))
ax.bar(x, vals, width=0.62, color=cols, alpha=0.9)
for xi, v in zip(x, vals):
    ax.text(xi, v + 0.8, f"{v:.1f}", ha="center", fontsize=7.2, color=INK, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(methods, fontsize=7.2)
ax.set_ylim(0, 78)
ax.set_ylabel("mean held-out success over 9 settings (%)", fontsize=8.4)
ax.set_title("A. Anti-persistence 59.9 vs trajectory 53.5 and Reflexion 52.9 (+6.4 / +7.0)",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.text(0.98, 0.98,
        "best in 7 of 9 cells; loses Gemma ALF to Reflexion 98.0 and\n"
        "Gemma Sci to Joint 56.3\n"
        "beats trajectory and abstraction memory in 9/9 cells,\n"
        "joint memory in 8/9; abs and joint trail traj in 7/9 each",
        transform=ax.transAxes, fontsize=6.4, color=MUTED, ha="right", va="top",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel B: persist vs discard ------------------------------------------
ax = axes[0][1]
settings = ["Llama-4-Scout\nALFWorld", "Llama-4-Scout\nWebShop", "Qwen3-Coder-Next\nALFWorld", "Qwen3-Coder-Next\nWebShop"]
discard = [54.7, 46.3, 96.0, 54.0]
persist = [26.7, 34.0, 92.7, 47.3]
delta = [28.0, 12.3, 3.3, 6.7]
y = np.arange(len(settings))
h = 0.36
ax.barh(y - h / 2, discard, height=h, color=GREEN, alpha=0.9, label="discard guidance (anti-persistence)")
ax.barh(y + h / 2, persist, height=h, color=RED, alpha=0.85, label="persist guidance as abstraction")
for yi, d, p, dd in zip(y, discard, persist, delta):
    ax.text(d + 1.2, yi - h / 2, f"{d:.1f}", va="center", fontsize=7.0, color=INK, fontweight="bold")
    ax.text(p + 1.2, yi + h / 2, f"{p:.1f}", va="center", fontsize=7.0, color=INK)
    ax.text(104, yi, f"+{dd:.1f}pp", va="center", ha="right", fontsize=7.4, color=GREEN, fontweight="bold")
ax.set_yticks(y)
ax.set_yticklabels(settings, fontsize=7.2)
ax.invert_yaxis()
ax.set_xlim(0, 106)
ax.set_xlabel("held-out success (%)", fontsize=8.4)
ax.set_title("B. Discard beats persist in 4/4 settings (+3.3 to +28.0pp)",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="x", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.legend(fontsize=6.4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)

# ---- Panel C: cost vs success + sweeps ------------------------------------
ax = axes[1][0]
pts = [
    ("trajectory", 9.4978, 53.5, BLUE),
    ("abstraction", 10.17, 48.9556, PURPLE),
    ("joint", 9.4811, 49.3222, AMBER),
    ("anti-persistence", 9.3056, 59.8778, GREEN),
]
for name, cx, cy, col in pts:
    ax.scatter(cx, cy, s=95 if name == "anti-persistence" else 65, color=col, zorder=3)
for name, cx, cy, col in pts:
    offset = (0.04, 0.7) if name != "anti-persistence" else (0.04, 0.5)
    ax.annotate(f"{name} ({cx:.2f}, {cy:.1f})", xy=(cx, cy), xytext=(cx + offset[0], cy + offset[1]),
                fontsize=6.8, color=col, fontweight="bold")
ax.set_xlim(9.0, 10.45)
ax.set_ylim(46, 64)
ax.set_xlabel("mean per-task LLM calls after the final update (lower better)", fontsize=8.4)
ax.set_ylabel("mean held-out success (%)", fontsize=8.4)
ax.set_title("C. Anti-persistence is top-left: highest success at 9.31 calls (lowest)",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.text(0.02, 0.03,
        "gamma: .98/.99/.998/1 -> ALF 90/87.3/96/88.7 (default best, non-monotone)\n"
        "budgets: B=1/5/10 -> ALF 86/96/91.3; B^=3/5/10/20 -> 90/92/96/92\n"
        "skills: none 23.0 / useful 40.0 / toxic 20.0; filter abs 38.7->46.0, anti 56.0->44.0",
        transform=ax.transAxes, fontsize=6.0, color=MUTED, ha="left", va="bottom",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel D: deterministic replay ----------------------------------------
ax = axes[1][1]
pols = ["No\nmemory", "None\nonly", "Always\nstrategic", "Bandit\npersist", "Bandit\ndiscard"]
succ = [33.3333, 33.3333, 58.3333, 50.0, 91.6667]
calls = [0.0, 0.0, 1.0, 0.8333, 0.9167]
reprod = [0, 0, 5, 4, 0]
x = np.arange(5)
ax.bar(x, succ, width=0.56, color=[MUTED, MUTED, AMBER, RED, GREEN], alpha=0.9)
for xi, v, c, r in zip(x, succ, calls, reprod):
    ax.text(xi, v + 2.2, f"{v:.1f}%", ha="center", fontsize=7.8, color=INK, fontweight="bold")
    ax.text(xi, max(v / 2, 8), f"{c:.2f} calls\n{r} reproduced",
            ha="center", va="center", fontsize=6.4, color="white", fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(pols, fontsize=7.2)
ax.set_ylim(0, 130)
ax.set_ylabel("synthetic episode success (%)", fontsize=8.4)
ax.set_title("D. Discarding guidance: 91.7% with 0 reproduced errors vs 50.0% when persisting",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.text(0.5, 0.97,
        "12 episodes: selector picks per mode with 4-episode warmup; persist contaminates a family once\n"
        "bandit discard 11/12 (1.00 calls per success) vs bandit persist 6/12 (1.67) vs strategic 7/12 (1.71)\n"
        "exploration bonus changes 4 selections (indices 5, 6, 8, 9 of the replay)",
        transform=ax.transAxes, fontsize=6.4, color=MUTED, ha="center", va="top",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))

fig.tight_layout(rect=[0, 0, 1, 0.955])
fig.savefig("/workspace/microglia-docs/figures/r355-anti-persistence-gate.png", dpi=170, facecolor="white")
print("wrote r355-anti-persistence-gate.png")
