#!/usr/bin/env python3
"""R300b: the same partition, read twice.

Left: the −2.98pp the write-side screen was proposed on, and the two causal arms that replaced it. The
observational bar has no interval because it has no randomisation; the causal ones do, and the answer is
that the point estimate moved from −3 to −0.25 with an upper bound below the registered +3pp. Middle: the
filter did run — an eighth of packs lose their last claim and the median drops 2 → 1 — which is what makes
the null a statement about content rather than about a filter that never fired. Right: five folds, three
cases either way, sign flipping twice: a null looks like this.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SDK = REPO / "microglia" if (REPO / "microglia").exists() else REPO
REPORT = json.loads((SDK / "experiments" / "r300" / "aggregate-readback.json").read_text())

INK = "#22262b"
MUTED = "#8a8f98"
HARM = "#b4483c"
HELP = "#2f6f9f"
PALE = "#c9ccd2"
WASH = "#e8e6e0"


def tidy(ax) -> None:
    ax.tick_params(colors=MUTED, labelsize=8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(PALE)
    ax.spines["bottom"].set_color(PALE)


fig, axes = plt.subplots(1, 3, figsize=(13.4, 4.2), gridspec_kw={"width_ratios": [1.15, 1.0, 1.0]})

# Left: the forest. Observational on top, hollow, because it has no interval.
ax = axes[0]
contrasts = {(c["left"], c["right"]): c for c in REPORT["contrasts"]}
observational = REPORT["observational"]["devNarrow"]["aggregatePacks"]
rows = [
    ("observational\n(906 questions)", observational["deltaPp"], None, None, MUTED),
    (
        "removed from the pack\n(800 paired)",
        contrasts[("full-declarative", "full")]["deltaPp"],
        contrasts[("full-declarative", "full")]["ciLowPp"],
        contrasts[("full-declarative", "full")]["ciHighPp"],
        HELP,
    ),
    (
        "truncated to one claim\n(800 paired)",
        contrasts[("full-one", "full")]["deltaPp"],
        contrasts[("full-one", "full")]["ciLowPp"],
        contrasts[("full-one", "full")]["ciHighPp"],
        HARM,
    ),
]
y = list(range(len(rows)))[::-1]
ax.axvspan(-4.6, -4.4, color=WASH, linewidth=0)
ax.axvline(0, color=INK, linewidth=0.9)
ax.axvline(3, color=HELP, linewidth=0.8, linestyle=(0, (3, 2)))
ax.text(3.05, 2.42, "registered\n+3pp", fontsize=6.5, color=HELP, va="top")
for yi, (label, delta, low, high, colour) in zip(y, rows):
    if low is None:
        ax.plot([delta], [yi], marker="o", markersize=7, markerfacecolor="white",
                markeredgecolor=colour, markeredgewidth=1.4)
    else:
        ax.plot([low, high], [yi, yi], color=colour, linewidth=2.0, solid_capstyle="round")
        ax.plot([delta], [yi], marker="o", markersize=6, color=colour)
        ax.text(high + 0.12, yi, f"{delta:+.2f}pp", fontsize=7, color=INK, va="center")
    if low is None:
        ax.text(delta + 0.18, yi + 0.28, f"{delta:+.1f}pp", fontsize=7, color=INK, va="bottom")
ax.set_yticks(y, [row[0] for row in rows])
ax.set_xlim(-4.6, 4.4)
ax.set_ylim(-0.7, 2.6)
ax.set_xlabel("paired delta against `full`, pp", color=MUTED, fontsize=8)
ax.set_title("The partition was selection", fontsize=9, color=INK, loc="left")
tidy(ax)

# Middle: what the filter did to the pack, stacked by size.
ax = axes[1]
arms = ["full", "full-declarative", "full-one"]
labels = ["full", "minus\naggregates", "one claim"]
order = ["0", "1", "2"]
colours = {"0": PALE, "1": HELP, "2": INK}
bottom = [0, 0, 0]
for size in order:
    values = [REPORT["shape"]["sizes"][arm][size] / REPORT["population"]["n"] * 100 for arm in arms]
    ax.bar(labels, values, bottom=bottom, color=colours[size], width=0.62,
           label=f"{size} claim{'s' if size != '1' else ''}")
    for i, value in enumerate(values):
        if value > 6:
            ax.text(i, bottom[i] + value / 2, f"{value:.0f}%", ha="center", va="center",
                    fontsize=7, color="white" if size != "0" else INK)
    bottom = [b + v for b, v in zip(bottom, values)]
ax.set_ylim(0, 100)
ax.set_ylabel("share of questions, %", color=MUTED, fontsize=8)

ax.set_title(f"The filter ran: {REPORT['shape']['emptyShare'] * 100:.1f}% empty, median 2 → 1", fontsize=9, color=INK, loc="left")
ax.legend(fontsize=6.6, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.40), ncol=3)
tidy(ax)

# Right: five folds, three cases either way.
ax = axes[2]
folds = [f["fold"] for f in REPORT["perFold"]]
decl = [f["declarativeDeltaPp"] for f in REPORT["perFold"]]
one = [f["oneDeltaPp"] for f in REPORT["perFold"]]
ax.axhline(0, color=INK, linewidth=0.9)
ax.plot(folds, decl, marker="o", markersize=6, color=HELP, linewidth=1.2, label="minus aggregates")
ax.plot(folds, one, marker="s", markersize=5, color=HARM, linewidth=1.2, label="one claim")
ax.set_xticks(folds, [str(f) for f in folds])
ax.set_xlabel("fold", color=MUTED, fontsize=8)
ax.set_ylabel("paired delta, pp", color=MUTED, fontsize=8)
ax.set_ylim(-6, 2.2)
ax.annotate("sign flips twice,\nwithin one case of zero", xy=(3, decl[3]), xytext=(2.35, 1.15),
            fontsize=6.6, color=MUTED,
            arrowprops=dict(arrowstyle="-", color=PALE, linewidth=0.8))
ax.set_title("A null, fold by fold", fontsize=9, color=INK, loc="left")
ax.legend(fontsize=7, frameon=False, loc="lower right")
tidy(ax)

fig.suptitle(
    "R300b — removing the aggregate claims costs 0.25pp; truncating to one claim costs 1.75pp",
    fontsize=10,
    color=INK,
    x=0.008,
    ha="left",
    y=0.985,
)
fig.tight_layout(rect=(0, 0.09, 1, 0.94))
fig.savefig(HERE / "r300b-aggregate-readback.png", dpi=200)
print("wrote", HERE / "r300b-aggregate-readback.png")
