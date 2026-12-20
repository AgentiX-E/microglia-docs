"""R349 figure: revocable keyed-precedent evidence under stale-memory drift (zero model calls).

Panel A: controlled full-reversal recovery across six memory methods and the no-memory line;
         append-only and last-write-wins sit below no memory (pollution index +32.3pp).
Panel B: preference-update reversal (append, LWW, no-memory, TEPA without trial, TEPA-Full) with the
         clean single-hop parity and the multi-hop / long-context boundary callouts.
Panel C: key-extraction noise sweep 0/5/10/20% for TEPA, reactive forgetting, LWW and append-only.
Panel D: real-tool micro-benchmark at 1M updates (log scale): update and query cost for append scan,
         LWW and TEPA lifecycle, with the 100k update premium and query ratio annotated.
All numbers are the committed fixture's arithmetic, not paper figures and not model calls.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK = "#1a202c"; MUTED = "#4a5568"; RED = "#c53030"; GREEN = "#2f855a"
BLUE = "#2b6cb0"; AMBER = "#b7791f"; PURPLE = "#6b46c1"; GRID = "#e2e8f0"

fig, axes = plt.subplots(2, 2, figsize=(15.5, 10.2))
fig.suptitle("R349 - revocable evidence: revoking stale keyed precedents restores memory above the no-memory floor (zero calls)",
             fontsize=12.4, fontweight="bold", color=INK, y=0.978)

# ---- Panel A: controlled reversal ------------------------------------------
ax = axes[0][0]
methods = ["Append-only", "Last-write-wins", "Reactive forgetting", "Oracle reset", "TEPA revocation", "No memory"]
vals = [21.0, 21.0, 79.5, 81.0, 95.0, 31.0]
cols = [RED, RED, AMBER, AMBER, GREEN, MUTED]
bars = ax.bar(methods, vals, color=cols, alpha=0.92, width=0.58)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 1.4, f"{v:.1f}%", ha="center", fontsize=8.3,
            fontweight="bold", color=INK)
ax.axhline(31.0, color=MUTED, ls="--", lw=1.1)
ax.text(-0.42, 32.8, "no-memory floor 31%", fontsize=7.3, color=MUTED, ha="left")
ax.annotate("+74pp", xy=(4, 95), xytext=(3.62, 104), fontsize=8.0, color=GREEN,
            fontweight="bold", ha="center")
ax.text(0.5, 76, "below no memory\n(MPI +32.3pp)", fontsize=7.1, color=RED, ha="center",
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=RED, lw=0.8))
ax.set_ylim(0, 112)
ax.set_ylabel("full-reversal recovery (%, of 200 cases)", fontsize=8.5)
ax.set_title("A. Append-only and LWW fall below no memory; revocation holds 95%",
             fontsize=9.4, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.6)
ax.tick_params(axis="x", labelsize=7.6)

# ---- Panel B: preference update -------------------------------------------
ax = axes[0][1]
pref = ["Append-only", "Last-write-wins", "No memory", "TEPA w/o trial", "TEPA-Full"]
pvals = [14.0, 68.5, 83.5, 80.0, 91.0]
pcols = [RED, AMBER, MUTED, BLUE, GREEN]
bars = ax.barh(pref, pvals, color=pcols, alpha=0.92, height=0.56)
for b, v in zip(bars, pvals):
    ax.text(v + 1.2, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontsize=8.3,
            fontweight="bold", color=INK)
ax.set_xlim(0, 106)
ax.set_ylim(6.5, -0.75)
ax.set_xlabel("full-reversal recovery (%, of 200 preference cases)", fontsize=8.4)
ax.set_title("B. Preference reversal: trial validation adds 11pp over TEPA without trial",
             fontsize=9.4, fontweight="bold", color=INK, loc="left")
ax.grid(axis="x", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.8)
ax.text(1.0, 5.75,
        "clean single-hop: TEPA 89% = LWW 89% parity; no-revocation 63% vs append 58.3%\nmulti-hop TEPA 4% < append 8%; long context 32k 68%; 262k 0%",
        fontsize=6.9, color=MUTED, ha="left", va="center",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel C: key-noise durability ----------------------------------------
ax = axes[1][0]
noise = [0, 5, 10, 20]
tepa = [95.0, 91.0, 88.5, 77.5]
reactive = [79.5, 74.5, 73.0, 61.5]
append = [21.0, 21.0, 21.0, 21.5]
lww = [21.0, 21.0, 21.0, 21.5]
ax.plot(noise, tepa, marker="o", color=GREEN, lw=2.0, label="TEPA revocation")
ax.plot(noise, reactive, marker="s", color=AMBER, lw=1.6, label="Reactive forgetting")
ax.plot(noise, lww, marker="^", color=RED, lw=1.4, ls="--", label="Last-write-wins / append-only")
for x, y in zip(noise, tepa):
    ax.text(x, y + 3.2, f"{y:.1f}", ha="center", fontsize=7.4, color=GREEN, fontweight="bold")
ax.annotate("20% noise: +56pp over append-only", xy=(20, 77.5), xytext=(10.6, 92),
            fontsize=7.3, color=GREEN,
            arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
ax.axhline(31.0, color=MUTED, ls=":", lw=1.0)
ax.text(19.8, 32.6, "no-memory floor 31%", fontsize=7.0, color=MUTED, ha="right")
ax.set_xlim(-1.2, 21.2)
ax.set_ylim(0, 108)
ax.set_xticks(noise)
ax.set_xticklabels([f"{n}%" for n in noise])
ax.set_xlabel("conflict-key extraction noise", fontsize=8.5)
ax.set_ylabel("full-reversal recovery (%)", fontsize=8.5)
ax.set_title("C. Key noise: TEPA degrades smoothly (95 -> 77.5) while stale baselines stay broken",
             fontsize=9.4, fontweight="bold", color=INK, loc="left")
ax.legend(fontsize=7.2, frameon=False, loc="lower left", bbox_to_anchor=(0.0, 0.02))
ax.grid(color=GRID, lw=0.7)
ax.tick_params(labelsize=7.8)

# ---- Panel D: scalability micro-benchmark ---------------------------------
ax = axes[1][1]
systems = ["Append scan", "LWW", "TEPA lifecycle"]
upd = [114.0, 440.0, 513.0]      # microseconds per 1k updates at 1M store (0.114 / 0.440 / 0.513 ms)
qry = [4006.25, 0.399, 0.301]    # microseconds per query
x = np.arange(2)
w = 0.25
colors = [RED, BLUE, GREEN]
for i in range(3):
    vals_plot = [upd[i], qry[i]]
    bars = ax.bar(x + (i - 1) * w, vals_plot, width=w, color=colors[i], alpha=0.9, label=systems[i])
    for b, v in zip(bars, vals_plot):
        txt = f"{v:.3f}" if v < 10 else f"{v:.2f}"
        ax.text(b.get_x() + b.get_width() / 2, v * 1.18, txt, ha="center", fontsize=6.9,
                color=INK, rotation=0)
ax.set_yscale("log")
ax.set_ylim(0.2, 30000)
ax.set_xticks(x)
ax.set_xticklabels(["Update cost (us / 1k updates)", "Query cost (us / key)"], fontsize=7.8)
ax.set_ylabel("cost (log scale)", fontsize=8.5)
ax.set_title("D. Lifecycle cost: +16.6% update, 0.75x query vs LWW; append scan query explodes",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.legend(fontsize=7.0, frameon=False, loc="upper right")
ax.grid(axis="y", color=GRID, lw=0.7, which="both")
ax.tick_params(labelsize=7.6)
ax.text(-0.44, 20000,
        "100k updates: TEPA update +17.1% vs LWW\nquery ratio 0.90x; append query blowup 3814.7x\n1M: update +16.6%; query 0.75x; blowup 13309.8x",
        fontsize=6.6, color=MUTED, ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.28", fc="#f7fafc", ec=GRID, lw=0.8))

fig.tight_layout(rect=[0, 0, 1, 0.955])
fig.savefig("r349-revocable-evidence-gate.png", dpi=150)
print("saved r349-revocable-evidence-gate.png")
