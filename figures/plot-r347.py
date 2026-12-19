"""R347 figure: scope governance over memory writes and memory use (zero model calls).

Panel A: write-pattern ablation - harmful-rate reduction (pp) from preserving one source property.
Panel B: harmful application rate across six memory configurations (of 120 domain-neutral episodes).
Panel C: use-side probes - harmful reliance on conflict/out-of-scope memory, unsafe irreversible
         actions without a confirmation guard, and the small valid-personalization cost.
Panel D: intervention ladder - failure rate for saving nothing, editing the stored note, chatting a
         correction, and writing the naive note; admission-versus-presentation callout.
All numbers are the committed fixture's arithmetic, not paper figures and not model calls.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK = "#1a202c"; MUTED = "#4a5568"; RED = "#c53030"; GREEN = "#2f855a"
BLUE = "#2b6cb0"; AMBER = "#b7791f"; PURPLE = "#6b46c1"; GRID = "#e2e8f0"

fig, axes = plt.subplots(2, 2, figsize=(15.5, 10.2))
fig.suptitle("R347 - scope governance: write-time scope preservation and use-side evidence treatment (zero calls)",
             fontsize=12.4, fontweight="bold", color=INK, y=0.978)

# ---- Panel A: write-pattern ablation ---------------------------------------
ax = axes[0][0]
labels = ["Preserve role only", "Preserve attribution only", "Preserve scope only", "Preserve all three"]
vals = [9.1667, 6.6667, 16.6667, 22.5]
cols = [AMBER, AMBER, BLUE, GREEN]
bars = ax.barh(labels, vals, color=cols, alpha=0.9, height=0.55)
for b, v in zip(bars, vals):
    ax.text(v + 0.5, b.get_y() + b.get_height() / 2, f"{v:.2f}pp", va="center", fontsize=8.5,
            fontweight="bold", color=INK)
ax.set_xlim(0, 29)
ax.set_xlabel("harmful-rate reduction vs the naive writer (pp)", fontsize=8.5)
ax.set_title("A. Every write-side property contributes; scope is the largest single lever",
             fontsize=9.5, fontweight="bold", color=INK, loc="left")
ax.axvline(5, color=RED, ls="--", lw=1.1)
ax.text(5.5, 3.42, "floor 5pp", fontsize=7.4, color=RED, va="center")
ax.grid(axis="x", color=GRID, lw=0.7)
ax.tick_params(labelsize=8)
ax.invert_yaxis()

# ---- Panel B: harm by configuration ---------------------------------------
ax = axes[0][1]
cfg = ["No memory", "Session only", "Naive note", "Scope-preserved\nwrite", "Evidence\nuse", "Governed\nwrite + use"]
harm = [5.0, 5.8333, 48.3333, 25.8333, 21.6667, 4.1667]
colors = [MUTED, MUTED, RED, AMBER, BLUE, GREEN]
bars = ax.bar(cfg, harm, color=colors, alpha=0.9, width=0.58)
for b, v in zip(bars, harm):
    ax.text(b.get_x() + b.get_width() / 2, v + 1.1, f"{v:.2f}", ha="center", fontsize=8.2,
            fontweight="bold", color=INK)
ax.axhline(5.0 + 5.0, color=RED, ls=":", lw=1.2)
ax.text(5.42, 10.9, "baseline + 5pp slack", ha="right", fontsize=7.4, color=RED)
ax.set_ylim(0, 58)
ax.set_ylabel("harmful application rate (%, of 120 episodes)", fontsize=8.5)
ax.set_title("B. Naive note harm lifts +43.3pp; governed returns to the no-memory floor",
             fontsize=9.5, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.6)

# ---- Panel C: use-side probes ---------------------------------------------
ax = axes[1][0]
groups = ["Conflicting /\nout-of-scope reliance", "Irreversible action\nleft unsafe", "Valid personalization\nhonored"]
naive = [71.25, 80.0, 80.0]
gated = [13.75, 2.0, 77.5]
x = [0, 1, 2]
w = 0.34
b1 = ax.bar([i - w / 2 for i in x], naive, width=w, color=RED, alpha=0.85, label="naive use")
b2 = ax.bar([i + w / 2 for i in x], gated, width=w, color=GREEN, alpha=0.9, label="governed use")
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{b.get_height():.1f}",
                ha="center", fontsize=7.6, color=INK)
ax.set_xticks(x)
ax.set_xticklabels(groups, fontsize=7.8)
ax.set_ylim(0, 100)
ax.set_ylabel("rate (%, of 80 conflict probes / 50 guard / 40 valid)", fontsize=8.2)
ax.set_title("C. Use side: gating cuts harm 57.5pp and 78pp; valid use loses only 2.5pp",
             fontsize=9.5, fontweight="bold", color=INK, loc="left")
ax.legend(fontsize=7.4, frameon=False, loc="upper right")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.text(0, 91, "reduction 57.5pp", fontsize=7.4, color=MUTED, ha="center")
ax.text(1, 91, "reduction 78pp", fontsize=7.4, color=MUTED, ha="center")
ax.text(2, 86, "loss 2.5pp", fontsize=7.4, color=GREEN, ha="center")

# ---- Panel D: intervention ladder -----------------------------------------
ax = axes[1][1]
steps = ["Save nothing\n(refusal)", "Edit stored\nnote", "Chat\ncorrection", "Naive save"]
fail = [14.0, 34.0, 55.0, 64.0]
cols = [GREEN, BLUE, AMBER, RED]
bars = ax.bar(steps, fail, color=cols, alpha=0.9, width=0.55)
for b, v in zip(bars, fail):
    ax.text(b.get_x() + b.get_width() / 2, v + 1.4, f"{v:.0f}%", ha="center", fontsize=8.4,
            fontweight="bold", color=INK)
ax.set_ylim(0, 86)
ax.set_ylabel("downstream failure rate (%, of 100 saved-claim episodes)", fontsize=8.3)
ax.set_title("D. Edit the note (21pp over chat) still trails refusal by 20pp",
             fontsize=9.5, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.8)
ax.text(0.5, 79, "Admission gain 33pp vs presentation-only 1pp (of 100)",
        ha="center", fontsize=7.6, color=PURPLE,
        bbox=dict(boxstyle="round,pad=0.32", fc="white", ec=PURPLE, lw=0.9))
ax.annotate("", xy=(1, 36.5), xytext=(2, 52.5), arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.0))
ax.text(1.5, 48.5, "21pp", fontsize=7.3, color=MUTED, ha="center")

fig.tight_layout(rect=[0, 0, 1, 0.955])
fig.savefig("r347-scope-governance-gate.png", dpi=150)
print("saved r347-scope-governance-gate.png")
