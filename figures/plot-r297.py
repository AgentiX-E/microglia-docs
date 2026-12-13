#!/usr/bin/env python3
"""R297 figure: what the unit of identity costs, on identical recordings and identical rules."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE.parents[1] / "microglia" / "experiments" / "r297" / "family-replay.json").read_text())

FOLDS = ["train", "dev"]
LABEL = {"train": "train (7,000 q)", "dev": "dev (1,534 q)"}
KEYS = [("sentence_key", "statement key", "#8c8c8c"), ("structural_key", "structural key", "#1f4e79")]


def arm(fold, key):
    return DATA["folds"][fold][key] if key == "sentence_key" else DATA["folds"][fold]["structural_key"]["any"]


def grouped(ax, title, values, fmt, ylabel):
    width = 0.36
    for index, (key, label, colour) in enumerate(KEYS):
        offset = (index - 0.5) * width
        bars = ax.bar(
            [i + offset for i in range(len(FOLDS))],
            [values(fold, key) for fold in FOLDS],
            width,
            label=label,
            color=colour,
        )
        for bar, fold in zip(bars, FOLDS):
            ax.annotate(
                fmt.format(values(fold, key)),
                (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                textcoords="offset points",
                xytext=(0, 3),
                ha="center",
                fontsize=8.5,
            )
    ax.set_xticks(range(len(FOLDS)))
    ax.set_xticklabels([LABEL[fold] for fold in FOLDS], fontsize=9)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.set_title(title, fontsize=10, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8)


fig, axes = plt.subplots(2, 2, figsize=(11.4, 7.2))
fig.suptitle(
    "R297 — the same recordings, the same four admission rules, two definitions of one claim",
    fontsize=11.5,
    y=0.98,
)

grouped(axes[0][0], "A. Families the corpus actually contains", lambda f, k: arm(f, k)["families"], "{:.0f}", "families")
axes[0][0].legend(fontsize=8, frameon=False, loc="upper right")

grouped(
    axes[0][1],
    "B. Families that pass the write rules",
    lambda f, k: arm(f, k)["admission_rate"] * 100,
    "{:.1f}%",
    "admitted (%)",
)

grouped(
    axes[1][0],
    "C. Replay net gain (in-fold ceiling)",
    lambda f, k: arm(f, k)["policy"]["replay_net_pp"],
    "{:+.2f}pp",
    "net (pp)",
)
for index, fold in enumerate(FOLDS):
    for offset, (key, _, _) in zip((-0.18, 0.18), KEYS):
        p = arm(fold, key)["policy"]["p_exact"]
        mark = "p<0.001" if p < 0.001 else f"p={p:.2f}"
        axes[1][0].annotate(
            mark,
            (index + offset, 0),
            xytext=(0, -28),
            textcoords="offset points",
            ha="center",
            fontsize=7,
            color="#444444",
        )

grouped(
    axes[1][1],
    "D. Questions that fall back to no-memory",
    lambda f, k: arm(f, k)["policy"]["abstain_rate"] * 100,
    "{:.1f}%",
    "abstain (%)",
)

for row in axes:
    for ax in row:
        ax.grid(axis="y", color="#e6e6e6", linewidth=0.7)
        ax.set_axisbelow(True)

fig.text(
    0.5,
    0.015,
    "Identity is namespace | kind | scope | polarity | payloadShape — no statement. "
    "A premise stated in every wording of a family is stated in 0 of the 116.",
    ha="center",
    fontsize=8,
    color="#555555",
)

fig.tight_layout(rect=(0, 0.035, 1, 0.96))
out = HERE / "r297-family-key.png"
fig.savefig(out, dpi=150)
print(f"wrote {out}")
