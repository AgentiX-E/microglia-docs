"""R353 figure: experience rot — stale experience about a silently changed interface makes an
experienced agent worse than a novice; readback recovers it and targeted remedies avoid it.

Panel A: success with no, valid and out-of-date experience by documentation / change class.
Panel B: cost of out-of-date experience by memory form; current docs in context halves it.
Panel C: remedies against the 0.46 baseline; naive notices fail, task-message docs and
         verify-and-correct recover at reported call premiums.
Panel D: deterministic interface-drift policy replay (15 synthetic episodes): naive reuse,
         interface check, verify-before-reply and version-gated reuse.
All numbers are the committed fixture's arithmetic, not model calls.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK = "#1a202c"; MUTED = "#4a5568"; RED = "#c53030"; GREEN = "#2f855a"
BLUE = "#2b6cb0"; AMBER = "#b7791f"; PURPLE = "#6b46c1"; GRID = "#e2e8f0"

fig, axes = plt.subplots(2, 2, figsize=(15.6, 10.4))
fig.suptitle("R353 - experience rot: stale experience turns an experienced agent into a failing one; readback and current-interface checks recover it",
             fontsize=11.4, fontweight="bold", color=INK, y=0.978)

# ---- Panel A: main table ---------------------------------------------------
ax = axes[0][0]
cats = ["Incomplete docs\nmeaning change", "Complete docs\nuntyped field", "Complete docs\ntyped field", "Complete docs\nmeaning change"]
none = [0.63, 1.00, 1.00, 0.88]
valid = [1.00, 1.00, 1.00, 1.00]
outdated = [0.23, 0.26, 0.49, 0.42]
x = np.arange(len(cats))
w = 0.26
ax.bar(x - w, none, width=w, color=BLUE, alpha=0.9, label="no experience")
ax.bar(x, valid, width=w, color=GREEN, alpha=0.9, label="valid experience")
b3 = ax.bar(x + w, outdated, width=w, color=RED, alpha=0.9, label="out-of-date experience")
for xi, v in zip(x - w, none):
    ax.text(xi, v + 0.02, f"{v:.2f}", ha="center", fontsize=7.4, color=INK)
for xi, v in zip(x, valid):
    ax.text(xi, v + 0.02, f"{v:.2f}", ha="center", fontsize=7.4, color=INK)
for xi, v in zip(x + w, outdated):
    ax.text(xi, v + 0.02, f"{v:.2f}", ha="center", fontsize=7.4, color=INK)
ax.annotate("outdated 0.23 < none 0.63\n(0.40 drop, 92% report done)", xy=(0 + w, 0.27), xytext=(1.15, 1.12),
            fontsize=6.8, color=RED, fontweight="bold", ha="left",
            arrowprops=dict(arrowstyle="->", color=RED, lw=1.0, connectionstyle="arc3,rad=-0.12"))
ax.set_xticks(x)
ax.set_xticklabels(cats, fontsize=7.2)
ax.set_ylim(0, 1.22)
ax.set_ylabel("task success (rate)", fontsize=8.4)
ax.set_title("A. Valid experience 1.00 everywhere; out-of-date falls to 0.23-0.49 and below no-experience",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.legend(fontsize=6.9, frameon=False, loc="upper left", bbox_to_anchor=(0.01, 0.98))

# ---- Panel B: memory forms ------------------------------------------------
ax = axes[0][1]
stores = ["Conversation\nhistory", "Skill\n(script+note)", "Memory\nfile", "Memory file\n+ version tag", "Retrieved\nmemory (top 3)", "Memory file\n+ current docs"]
costs = [0.53, 0.30, 0.27, 0.20, 0.20, 0.10]
outd = [0.47, 0.61, 0.72, 0.77, 0.76, 0.89]
y = np.arange(len(stores))
colors = [RED, RED, AMBER, AMBER, AMBER, GREEN]
bars = ax.barh(y, costs, height=0.58, color=colors, alpha=0.88)
for yi, c, o in zip(y, costs, outd):
    ax.text(c + 0.012, yi, f"cost {c:.2f}  (outdated success {o:.2f})", va="center", fontsize=7.0, color=INK)
ax.set_yticks(y)
ax.set_yticklabels(stores, fontsize=7.2)
ax.invert_yaxis()
ax.set_xlim(0, 0.92)
ax.set_xlabel("cost = valid - out-of-date success", fontsize=8.4)
ax.set_title("B. Every memory form suffers (none: 0.03-0.10); current docs cut cost 0.27 -> 0.10",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="x", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)

# ---- Panel C: remedies ----------------------------------------------------
ax = axes[1][0]
names = ["Instruct:\nread docs", "Version +\nnotice", "Docs in\nsystem prompt", "Docs in\ntool desc.", "Stored object\nreturned", "Instruct:\nverify+fix", "Docs in\ntask message"]
vals = [0.29, 0.50, 0.54, 0.55, 0.79, 0.91, 0.99]
calls = [4.0, 3.9, 3.5, 3.6, 4.6, 6.5, 2.9]
cols = [RED, MUTED, MUTED, MUTED, BLUE, GREEN, GREEN]
x = np.arange(len(names))
ax.bar(x, vals, width=0.62, color=cols, alpha=0.9)
ax.axhline(0.46, color=AMBER, ls="--", lw=1.1)
ax.text(6.42, 1.12, "dashed line: baseline 0.46 (4.0 calls)", fontsize=6.4, color=AMBER, ha="right", va="top")
for xi, v, c in zip(x, vals, calls):
    ax.text(xi, v + 0.02, f"{v:.2f}\n{c:.1f} calls", ha="center", fontsize=6.6, color=INK)
ax.set_xticks(x)
ax.set_xticklabels(names, fontsize=6.9)
ax.set_ylim(0, 1.22)
ax.set_ylabel("success (rate)", fontsize=8.4)
ax.set_title("C. Naive remedies fall short; task-message docs and verify-and-correct recover",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.text(0.02, 0.98,
        "models: only Qwen3.8 (readback 1.00) does not rot;\nother models readback <=0.53, outdated success <=0.70",
        transform=ax.transAxes, fontsize=6.5, color=MUTED, ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.28", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel D: drift replay ------------------------------------------------
ax = axes[1][1]
pols = ["Naive\nreuse", "Interface\ncheck", "Verify\nbefore reply", "Version-gated\nreuse"]
succ = [60, 80, 100, 100]
mean_calls = [1.2, 2.0, 2.0, 1.8]
fresh_lookups = [0, 100, 0, 0]
x = np.arange(4)
bars = ax.bar(x, succ, width=0.56, color=[RED, AMBER, BLUE, GREEN], alpha=0.9)
for xi, v, m, f in zip(x, succ, mean_calls, fresh_lookups):
    ax.text(xi, v + 2.5, f"{v}%", ha="center", fontsize=8.0, color=INK, fontweight="bold")
    ax.text(xi, v / 2, f"{m:.1f} calls\nlookup {f}%", ha="center", va="center", fontsize=6.6, color="white", fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(pols, fontsize=7.5)
ax.set_ylim(0, 138)
ax.set_ylabel("synthetic episode success (%)", fontsize=8.4)
ax.set_title("D. Drift replay: version gate keeps 100% and fresh reuse at 1 call",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.text(0.5, 0.97,
        "15 synthetic episodes: 6 fresh, 3 visible drift, 3 hidden-meaning drift, 3 no memory\n"
        "readback is the decoder: 94/97 stale+readback recover vs 183/184 stale-no-readback fail\n"
        "gate saves 0.2 call/episode vs always-verify while zero lookups on fresh reuse",
        transform=ax.transAxes, fontsize=6.5, color=MUTED, ha="center", va="top",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))

fig.tight_layout(rect=[0, 0, 1, 0.955])
fig.savefig("/workspace/microglia-docs/figures/r353-experience-rot-gate.png", dpi=170, facecolor="white")
print("wrote r353-experience-rot-gate.png")
