#!/usr/bin/env python3
"""R299: the in-fold ceiling, and the gate that cannot do better.

Left: what the same admission rule earns when it is fit on the record it scores, and what it earns when it is
fit on half of that record and scored on the other half. The gap is the price of the caveat the last two rounds
carried in prose. Middle and right: every outcome-blind threshold, as a share of the whole fold, so the
abstained cases count as no change. Nothing in those panels reaches the as-shipped line except two cells that
reverse between the folds, which is the result.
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
# The docs repository is a sibling of the SDK checkout, not its parent.
SDK = REPO / "microglia" if (REPO / "microglia").exists() else REPO
REPORT = json.loads((SDK / "experiments" / "r299" / "ceiling.json").read_text())

FOLDS = ["dev", "train"]
ARMS = [
    ("family", "family key + guard", "#2f6f9f"),
    ("family_shape_only", "family key, shape only", "#c2703d"),
]
INK = "#22262b"
MUTED = "#8a8f98"


def tidy(ax) -> None:
    ax.tick_params(colors=MUTED, labelsize=8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def ceiling_panel(ax) -> None:
    width = 0.36
    for index, (arm, _, colour) in enumerate(ARMS):
        for offset, (field, hatch) in enumerate([("inSample", ""), ("crossFit", "///")]):
            xs, ys = [], []
            for fold_index, fold in enumerate(FOLDS):
                ys.append(REPORT["folds"][fold]["stability"][arm]["strict"][field]["netPp"])
                xs.append(fold_index + (index * 2 + offset - 1.5) * width)
            ax.bar(xs, ys, width, color=colour, hatch=hatch, edgecolor="white", linewidth=0.6)
            for x, y in zip(xs, ys):
                ax.text(
                    x,
                    y + (0.45 if y >= 0 else -0.45),
                    f"{y:+.1f}",
                    ha="center",
                    va="bottom" if y >= 0 else "top",
                    fontsize=7,
                    color=INK,
                )
    ax.set_xticks(range(len(FOLDS)), FOLDS)
    ax.margins(x=0.08, y=0.2)
    ax.axhline(0, color=INK, linewidth=0.8)
    ax.set_ylabel("net per citation (pp)")
    ax.set_title("Same rule, fit on its own record vs on half of it", loc="left", fontsize=10, color=INK)
    handles = [Patch(facecolor=colour, label=label) for _, label, colour in ARMS]
    handles += [
        Patch(facecolor=MUTED, label="in sample"),
        Patch(facecolor=MUTED, hatch="///", edgecolor="white", label="cross-fit"),
    ]
    ax.legend(handles=handles, frameon=False, fontsize=7, loc="upper left")
    tidy(ax)


def sweep_panel(ax, keys, title, xlabel, xlim) -> None:
    styles = [
        ("coverageMax", "pack coverage (max)", "#2f6f9f", "o"),
        ("coverageMin", "pack coverage (min item)", "#2f8f6a", "s"),
        ("questionTokens", "question tokens", "#a8443a", "^"),
    ]
    for key, label, colour, marker in styles:
        if key not in keys:
            continue
        for fold, style in (("dev", "-"), ("train", "--")):
            xs = [reading["threshold"] for reading in REPORT["sweeps"][key][fold]]
            ys = [reading["deltaOfCorpusPp"] for reading in REPORT["sweeps"][key][fold]]
            ax.plot(
                xs,
                ys,
                linestyle=style,
                marker=marker,
                markersize=3.5,
                color=colour,
                linewidth=1.2,
                label=f"{label} · {fold}",
            )
    ax.axhline(0, color=INK, linewidth=0.8)
    ax.set_xlim(*xlim)
    ax.set_xlabel(xlabel)
    ax.set_title(title, loc="left", fontsize=10, color=INK)
    ax.legend(frameon=False, fontsize=6.5, loc="lower right")
    tidy(ax)


figure, axes = plt.subplots(1, 3, figsize=(14.2, 3.9), gridspec_kw={"width_ratios": [1.1, 1.0, 1.0]})
ceiling_panel(axes[0])
sweep_panel(
    axes[1],
    {"coverageMax", "coverageMin"},
    "Pack coverage: no threshold moves the fold by a point",
    "coverage floor (keep a case at or above this)",
    (-0.01, 0.32),
)
axes[1].set_ylabel("delta over the whole fold (pp)")
sweep_panel(
    axes[2],
    {"questionTokens"},
    "Question length: the same shape",
    "question tokens (keep a case at or above this)",
    (-0.5, 17),
)
figure.suptitle(
    "R299 — the selector's gain is in-fold, and no outcome-blind gate replaces it",
    x=0.008,
    ha="left",
    fontsize=11,
    color=INK,
)
figure.tight_layout(rect=(0, 0, 1, 0.93))
out = HERE / "r299-ceiling.png"
figure.savefig(out, dpi=200)
print(out)
