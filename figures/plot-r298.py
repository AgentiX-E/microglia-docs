#!/usr/bin/env python3
"""R298: the three arms, and the correction they carry.

Four panels over one population: how many items each identity leaves in the store, how many of them the
four rules admit, how much of the fold the policy then abstains on, and what the replay nets. The bars are
grouped by fold because the folds disagree about the level and agree about the ordering.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
# The docs repository is a sibling of the SDK checkout, not its parent.
SDK = REPO / "microglia" if (REPO / "microglia").exists() else REPO
REPORT = json.loads((SDK / "experiments" / "r298" / "identity-replay.json").read_text())

ARMS = [
    ("statement", "statement key", "#8a8f98"),
    ("family", "family key + guard", "#2f6f9f"),
    ("family_shape_only", "family key, shape only", "#c2703d"),
]
FOLDS = ["dev", "train"]


def value(fold: str, arm: str, pick) -> float:
    return pick(REPORT["folds"][fold]["arms"][arm])


def bars(ax, pick, title: str, fmt: str, ylim=None) -> None:
    width = 0.26
    for index, (key, _, colour) in enumerate(ARMS):
        xs = [position + (index - 1) * width for position in range(len(FOLDS))]
        ys = [value(fold, key, pick) for fold in FOLDS]
        drawn = ax.bar(xs, ys, width, label=_, color=colour, edgecolor="white", linewidth=0.6)
        for rect, y in zip(drawn, ys):
            ax.annotate(
                fmt.format(y),
                (rect.get_x() + rect.get_width() / 2, y),
                textcoords="offset points",
                xytext=(0, 3),
                ha="center",
                fontsize=7.2,
                color="#333333",
            )
    ax.set_xticks(range(len(FOLDS)))
    ax.set_xticklabels([f"{fold} (n={REPORT['folds'][fold]['n']})" for fold in FOLDS], fontsize=8.5)
    ax.set_title(title, fontsize=9.5, loc="left")
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.7)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    if ylim is not None:
        ax.set_ylim(*ylim)


figure, axes = plt.subplots(2, 2, figsize=(9.6, 6.4), dpi=200)
figure.subplots_adjust(left=0.08, right=0.98, top=0.88, bottom=0.1, hspace=0.42, wspace=0.22)

bars(axes[0][0], lambda arm: arm["items"], "items left in the store", "{:.0f}", (0, 1050))
bars(axes[0][1], lambda arm: arm["admitted"], "items admitted by the four rules", "{:.0f}", (0, 15))
bars(axes[1][0], lambda arm: arm["policy"]["abstain_rate"] * 100, "share of the fold abstained on (%)", "{:.1f}", (0, 110))
bars(axes[1][1], lambda arm: arm["policy"]["replay_net_pp"], "replay net gain (pp)", "{:+.2f}", (-0.1, 1.4))

handles, labels = axes[0][0].get_legend_handles_labels()
figure.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.08, 0.955), ncol=3, frameon=False, fontsize=8.5)
figure.suptitle(
    "R298 · the same recordings, three units of experience\n"
    "the shape-only arm reproduces R297's dev reading exactly; the guarded arm is what the product does",
    fontsize=10.5,
    x=0.08,
    ha="left",
    y=0.995,
)
axes[1][1].annotate(
    "p = 0.121 (dev), 0.0009 (train) on the shape-only arm\n"
    "p = 1.0 (dev), 0.063 (train) on both others",
    xy=(0.02, 0.95),
    xycoords="axes fraction",
    fontsize=7,
    color="#555555",
    va="top",
)
figure.savefig(HERE / "r298-identity.png", facecolor="white")
print("wrote r298-identity.png")
