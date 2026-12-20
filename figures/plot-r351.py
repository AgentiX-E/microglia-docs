"""R351 figure: relationship-specific memory interference and the keyed read controller.

Panel A: plasticity across memory loads L0-L6 for lexical and dense access (non-monotonic, no
         consistent collapse; memory counts 3, 6, 12, 24, 48, 90, 135).
Panel B: count-8 composition deltas by relationship for lexical and dense access, with the sole
         significant stability drop (dense same-slot conflict) annotated.
Panel C: retrieval-to-decision decomposition Pr(A) = Pr(T) * Pr(A|T) per pathway row, showing the
         pure retrieval bottleneck of lexical conflict and the mixed loss of dense repeated history.
Panel D: noisy-update answer success clean vs CMI-augmented selector across five sources, with
         frozen-router non-transfer and the synthetic controller demonstration in the callout.
All numbers are the committed fixture's arithmetic, not paper figures and not model calls.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK = "#1a202c"; MUTED = "#4a5568"; RED = "#c53030"; GREEN = "#2f855a"
BLUE = "#2b6cb0"; AMBER = "#b7791f"; PURPLE = "#6b46c1"; GRID = "#e2e8f0"

fig, axes = plt.subplots(2, 2, figsize=(15.6, 10.4))
fig.suptitle("R351 - memory interference: repeated history and same-slot conflict suppress updates; a keyed read controller recovers top-1",
             fontsize=11.8, fontweight="bold", color=INK, y=0.978)

# ---- Panel A: memory scale non-monotonic ----------------------------------
ax = axes[0][0]
loads = ["L0", "L1", "L2", "L3", "L4", "L5", "L6"]
counts = [3, 6, 12, 24, 48, 90, 135]
lex_p = [0.52, 0.49, 0.49, 0.49, 0.41, 0.52, 0.53]
dense_p = [0.50, 0.52, 0.50, 0.48, 0.39, 0.31, 0.38]
x = np.arange(len(loads))
ax.plot(x, lex_p, "-o", color=BLUE, lw=1.6, ms=5.5, label="lexical plasticity")
ax.plot(x, dense_p, "-s", color=AMBER, lw=1.6, ms=5.5, label="dense plasticity")
ax.axvline(4, color=GREEN, ls=":", lw=1.0)
ax.axvline(5, color=GREEN, ls="--", lw=1.0)
ax.text(4.05, 0.565, "min L4", fontsize=7.2, color=GREEN)
ax.text(5.02, 0.285, "min L5", fontsize=7.2, color=GREEN)
ax.set_xticks(x)
ax.set_xticklabels([f"{l}\n({c})" for l, c in zip(loads, counts)], fontsize=7.4)
ax.set_ylim(0.24, 0.62)
ax.set_ylabel("plasticity (update success rate)", fontsize=8.4)
ax.set_title("A. Memory scale alone is non-monotonic: no consistent collapse",
             fontsize=9.4, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.legend(fontsize=7.3, frameon=False, loc="lower left")
ax.text(0.0, 0.615,
        "lexical span 0.12 (rebound 0.12), dense span 0.21 (rebound 0.07); stability 0.18-0.40\nx-axis: load level (memory count); L0 plasticity 0.52/0.50 -> L6 0.53/0.38",
        fontsize=6.8, color=MUTED, ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.28", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel B: relationship composition at count 8 -------------------------
ax = axes[0][1]
rels = ["Matched\nneutral", "Unrelated", "Repeated\nhistory", "Same-slot\nconflict"]
lex_d = [0.00, -0.02, -0.34, -0.50]
dense_d = [-0.04, -0.18, -0.46, -0.44]
x = np.arange(len(rels))
w = 0.36
b1 = ax.bar(x - w / 2, lex_d, width=w, color=BLUE, alpha=0.92, label="lexical dP")
b2 = ax.bar(x + w / 2, dense_d, width=w, color=AMBER, alpha=0.92, label="dense dP")
for b, v in zip(b1, lex_d):
    ax.text(b.get_x() + b.get_width() / 2, v - 0.035, f"{v:.2f}", ha="center", va="top",
            fontsize=7.4, color=INK)
for b, v in zip(b2, dense_d):
    ax.text(b.get_x() + b.get_width() / 2, v - 0.035, f"{v:.2f}", ha="center", va="top",
            fontsize=7.4, color=INK)
ax.axhline(0, color=INK, lw=0.8)
ax.set_xticks(x)
ax.set_xticklabels(rels, fontsize=7.7)
ax.set_ylim(-0.74, 0.14)
ax.set_ylabel("plasticity change vs count 0 (baseline 0.84)", fontsize=8.3)
ax.set_title("B. Relationship type decides at matched count 8; only dense conflict cuts stability too",
             fontsize=9.2, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.legend(fontsize=7.2, frameon=False, loc="lower left", ncol=2)
ax.text(-0.35, 0.125,
        "repeated history: dP -0.34/-0.46 with dS 0 for both access families\nconflict: lexical -0.50 (dS -0.04), dense -0.44 and dS -0.38 (0.92 -> 0.54, sole stability drop)",
        fontsize=6.8, color=MUTED, ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.28", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel C: pathway decomposition ---------------------------------------
ax = axes[1][0]
rows = [
    ("lex matched", 100.0, 84.0, BLUE, "o"),
    ("lex unrelated", 100.0, 82.0, BLUE, "o"),
    ("lex repeated", 66.0, 75.76, BLUE, "o"),
    ("lex conflict", 34.0, 100.0, RED, "*"),
    ("dense matched", 92.0, 86.96, AMBER, "s"),
    ("dense unrelated", 82.0, 80.49, AMBER, "s"),
    ("dense repeated", 48.0, 79.17, PURPLE, "s"),
    ("dense conflict", 54.0, 74.07, AMBER, "s"),
]
offsets = {
    "lex matched": (-30, 9), "lex unrelated": (-55, 9), "lex repeated": (6, 8),
    "lex conflict": (6, -4), "dense matched": (6, 8), "dense unrelated": (6, -15),
    "dense repeated": (-12, 10), "dense conflict": (6, 9),
}
for name, rec, cond, col, marker in rows:
    ax.scatter(rec, cond, s=120 if marker == "*" else 70, color=col, marker=marker, zorder=4)
    ax.annotate(f"{name}\nA={rec*cond/100:.0f}%", (rec, cond),
                xytext=offsets[name], textcoords="offset points", fontsize=6.7, color=INK)
for acc in (40, 60, 80):
    xs = np.linspace(20, 105, 50)
    ax.plot(xs, acc * 100 / xs, ls="--", lw=0.8, color=GRID)
    xlab = acc * 100 / 94
    ax.text(xlab, 94.4, f"A={acc}%", fontsize=6.3, color=MUTED, ha="center")
ax.set_xlim(24, 108)
ax.set_ylim(68, 107)
ax.set_xlabel("target recall Pr(T) (%)", fontsize=8.4)
ax.set_ylabel("conditional success Pr(A|T) (%)", fontsize=8.4)
ax.set_title("C. Pr(A)=Pr(T)*Pr(A|T): lexical conflict is pure retrieval bottleneck",
             fontsize=9.3, fontweight="bold", color=INK, loc="left")
ax.grid(color=GRID, lw=0.6)
ax.tick_params(labelsize=7.5)
ax.text(25, 70.2,
        "lex conflict: R 34%, C-only 66%, P(A|T) 100% -> pure retrieval bottleneck; dense repeated: R 48%, P(A|T) 79.2%\ndecomposition gap 0.0pp on all 8 pathway rows (of 50 cases each)",
        fontsize=6.7, color=MUTED, ha="left", va="bottom",
        bbox=dict(boxstyle="round,pad=0.28", fc="#f7fafc", ec=GRID, lw=0.8))

# ---- Panel D: selector augmentation and controller ------------------------
ax = axes[1][1]
sources = ["Travel\nPlanner", "PERMA", "LongMemEval", "Horizon\nBench", "MEME\nTracking"]
clean = [38.6, 38.6, 88.6, 51.4, 31.4]
aug = [68.6, 82.9, 100.0, 92.9, 92.9]
gains = [30.0, 44.3, 11.4, 41.5, 61.5]
x = np.arange(len(sources))
w = 0.36
b1 = ax.bar(x - w / 2, clean, width=w, color=MUTED, alpha=0.88, label="clean-only selector")
b2 = ax.bar(x + w / 2, aug, width=w, color=GREEN, alpha=0.9, label="CMI-augmented selector")
for b, v in zip(b1, clean):
    ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}%", ha="center", fontsize=7.2, color=INK)
for b, v, g in zip(b2, aug, gains):
    ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}%\n+{g:.1f}pp", ha="center",
            fontsize=7.2, color=INK, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(sources, fontsize=7.6)
ax.set_ylim(0, 138)
ax.set_ylabel("noisy-update answer success (%)", fontsize=8.4)
ax.set_title("D. Interference-augmented selector lifts noisy updates +11.4 to +61.5pp",
             fontsize=9.3, fontweight="bold", color=INK, loc="left")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.tick_params(labelsize=7.5)
ax.legend(fontsize=7.2, frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.86))
ax.text(-0.4, 137,
        "unnoised cohorts move <=1.5pp; frozen Qwen router: +14.4pp on Qwen but -0.9/-0.3/-5.3 on E5/NV/Linq (retrained +15.0/+2.2/+0.3)\nkeyed controller demo (9 synthetic scenarios): naive top-1 33.3% (lexical and dense), competing adoption 66.7% -> controlled 100%, 0%",
        fontsize=6.7, color=MUTED, ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.28", fc="#f7fafc", ec=GRID, lw=0.8))

fig.tight_layout(rect=[0, 0, 1, 0.955])
fig.savefig("r351-memory-interference-gate.png", dpi=150)
print("saved r351-memory-interference-gate.png")
