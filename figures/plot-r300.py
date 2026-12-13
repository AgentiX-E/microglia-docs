#!/usr/bin/env python3
"""R300: where the damage sits, and what refusing it would cost.

Left: the partition R294 published, re-read under two markers. Every cell has one sign — the aggregate
half is negative in both folds and under both predicates, and the rest is not — and the aggregate half is
also the easier half, so difficulty cannot explain it. Middle: what the screen does to the pack a question
receives, because content and dose change together and a one-claim pack is its own treatment. Right: what
the screen leaves of the corpus and of the store, which is the price.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SDK = REPO / "microglia" if (REPO / "microglia").exists() else REPO
REPORT = json.loads((SDK / "experiments" / "r300" / "aggregate-screen.json").read_text())

INK = "#22262b"
MUTED = "#8a8f98"
HARM = "#b4483c"
HELP = "#2f6f9f"
PALE = "#c9ccd2"


def tidy(ax) -> None:
    ax.tick_params(colors=MUTED, labelsize=8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(PALE)
    ax.spines["bottom"].set_color(PALE)


fig, axes = plt.subplots(1, 3, figsize=(13.4, 4.2), gridspec_kw={"width_ratios": [1.25, 1.0, 1.0]})

# Left: the partition, four groups (fold x marker), two bars each.
ax = axes[0]
groups = [("dev", "narrow"), ("dev", "wide"), ("train", "narrow"), ("train", "wide")]
positions = range(len(groups))
agg = [REPORT["folds"][fold]["partitions"][marker]["agg"]["deltaPp"] for fold, marker in groups]
rest = [REPORT["folds"][fold]["partitions"][marker]["rest"]["deltaPp"] for fold, marker in groups]
ax.bar([i - 0.2 for i in positions], agg, width=0.38, color=HARM, label="pack holds an aggregate")
ax.bar([i + 0.2 for i in positions], rest, width=0.38, color=HELP, label="pack holds none")
ax.axhline(0, color=INK, linewidth=0.9)
for i, (a, r) in enumerate(zip(agg, rest)):
    ax.text(i - 0.2, a - 0.14, f"{a:+.1f}", ha="center", va="top", fontsize=7, color=INK)
    ax.text(i + 0.2, r + 0.14, f"{r:+.1f}", ha="center", va="bottom", fontsize=7, color=INK)
ax.set_xticks(list(positions), [f"{fold}\n{marker}" for fold, marker in groups])
ax.set_ylabel("paired delta, pp", color=MUTED, fontsize=8)
ax.set_ylim(-4.2, 2.6)
ax.set_title("Aggregate claims hurt; the rest do not", fontsize=9, color=INK, loc="left")
tidy(ax)
ax.legend(fontsize=7, frameon=False, loc="lower left", ncol=1)

# Middle: what the screen does to the pack (dev).
ax = axes[1]
packs = REPORT["folds"]["dev"]["packs"]["narrow"]
sizes = ["0", "1", "2"]
before = [packs["before"].get(size, 0) for size in sizes]
after = [packs["after"].get(size, 0) for size in sizes]
x = range(len(sizes))
ax.bar([i - 0.2 for i in x], before, width=0.38, color=PALE, label="as recorded")
ax.bar([i + 0.2 for i in x], after, width=0.38, color=INK, label="aggregates removed")
for i, (b, a) in enumerate(zip(before, after)):
    if b:
        ax.text(i - 0.2, b + 18, str(b), ha="center", fontsize=7, color=MUTED)
    ax.text(i + 0.2, a + 18, str(a), ha="center", fontsize=7, color=INK)
ax.set_xticks(list(x), ["0 claims", "1 claim", "2 claims"])
ax.set_ylabel("dev questions", color=MUTED, fontsize=8)
ax.set_ylim(0, 1620)
ax.set_title("Content and dose move together (dev)", fontsize=9, color=INK, loc="left")
tidy(ax)
ax.legend(fontsize=7, frameon=False, loc="upper left")

# Right: the price — questions still served, with the store size written on the bars.
ax = axes[2]
off = REPORT["folds"]["dev"]["stores"]["off"]
narrow = REPORT["folds"]["dev"]["stores"]["narrow"]
names = ["screen off", "narrow screen"]
total = REPORT["folds"]["dev"]["cases"]
served = [off["covered"], narrow["covered"]]
abstained = [total - entry["covered"] for entry in (off, narrow)]
x = range(2)
ax.bar(list(x), served, width=0.5, color=HELP, label="served")
ax.bar(list(x), abstained, bottom=served, width=0.5, color=PALE, label="abstained")
for i, (s, entry) in enumerate(zip(served, [off, narrow])):
    ax.text(i, s / 2, f"{s:,}\n{s / total:.0%}", ha="center", va="center", fontsize=8, color="white")
    ax.text(i, s + 26, f"{entry['items']} items", ha="center", fontsize=7, color=MUTED)
ax.set_xticks(list(x), names)
ax.set_ylabel("dev questions", color=MUTED, fontsize=8)
ax.set_ylim(0, 1700)
ax.set_title("The price: a third of the store, a tenth of the corpus", fontsize=9, color=INK, loc="left")
tidy(ax)
ax.legend(fontsize=7, frameon=False, loc="lower right")

fig.tight_layout()
fig.savefig(HERE / "r300-aggregate-screen.png", dpi=180, facecolor="white")
print("wrote", HERE / "r300-aggregate-screen.png")
