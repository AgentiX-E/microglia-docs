#!/usr/bin/env python3
"""R310: one committed store, two dispatches, and the noise the grid was measuring.

Left — pass^4 of the three arms in R309 and R310. No treatment changed on the reference arm between
the dispatches; it still moved 0.750 -> 0.875. The memory arms restored the same committed digest in
both dispatches (`8d3ae4e3...`, 12 items, no distillation) and moved the other way.

Right — the three paired contrasts of the same two dispatches with their 95% intervals and the
-5pp revert bar. The same store gave net +12.50pp then -10.00pp; R311 makes the below-bar branch
require an interval that excludes zero, so neither reading can revert on its point estimate alone.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r310-two-dispatch-swing.png"
REPO = HERE.parent.parent / "microglia"
RESULTS = REPO / "eval" / "results"

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
BAND = "#f6e05e"
GRID = "#e2e8f0"


def load(tag: str) -> dict:
    return json.loads((RESULTS / f"{tag}.json").read_text())


def pass4(tag: str, arm: str) -> float:
    doc = json.loads((RESULTS / "history" / f"{tag}-arm-{arm}.json").read_text())
    return float(doc["metrics"]["pass4"])


def flips(tag_a: str, tag_b: str, arm: str) -> int:
    def outcomes(tag: str) -> dict:
        doc = json.loads((RESULTS / "history" / f"{tag}-arm-{arm}.json").read_text())
        return {row["id"]: bool(row["passed_all"]) for row in doc["per_task"]}

    a, b = outcomes(tag_a), outcomes(tag_b)
    return sum(1 for key in a if a[key] != b[key])


r309, r310 = load("poc-three-arm-r309"), load("poc-three-arm-r310")

fig, (left, right) = plt.subplots(1, 2, figsize=(13.6, 5.6), gridspec_kw={"width_ratios": [1, 1.18]})
fig.patch.set_facecolor("white")

# ---- left: pass^4 by arm ---------------------------------------------------------
arms = ["reference", "held", "memory"]
labels = ["reference\n(no memory)", "held\n(fixed pack)", "memory\n(re-rank)"]
x = range(len(arms))
w = 0.36
vals_309 = [pass4("r309", arm) for arm in arms]
vals_310 = [pass4("r310", arm) for arm in arms]
left.bar([i - w / 2 for i in x], vals_309, w, color="#a0aec0", label="R309 · pinned build", zorder=2)
left.bar([i + w / 2 for i in x], vals_310, w, color=BLUE, label="R310 · committed snapshot", zorder=2)
for i, (a, b) in enumerate(zip(vals_309, vals_310)):
    left.text(i - w / 2, a + 0.012, f"{a:.3f}", ha="center", fontsize=8.4, color=INK)
    left.text(i + w / 2, b + 0.012, f"{b:.3f}", ha="center", fontsize=8.4, color=INK)
    left.text(i, 0.02, f"{flips('r309', 'r310', arms[i])}/40 flipped", ha="center", fontsize=8.5, color=MUTED)
left.set_ylim(0, 1.0)
left.set_xticks(list(x))
left.set_xticklabels(labels, fontsize=9, color=INK)
left.set_ylabel("pass^4", fontsize=9, color=MUTED)
left.set_title("Same tasks, same model, same seed — the reference arm moves too", fontsize=11.5, color=INK, loc="left", pad=12)
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
left.legend(frameon=False, fontsize=8.6, loc="upper right")

# ---- right: contrasts with intervals ---------------------------------------------
contrasts = ["knowledge", "selection", "net"]
names = ["knowledge\nreference -> held", "selection\nheld -> memory", "net\nreference -> memory"]
ypos = list(range(len(contrasts)))
right.axvspan(-5, 5, color=BAND, alpha=0.25, zorder=0)
right.axvline(0, color="#a0aec0", linewidth=1, zorder=1)
right.axvline(-5, color=MUTED, linewidth=0.9, linestyle="--", zorder=1)
for idx, contrast in enumerate(contrasts):
    for tag, color, offset, label in [
        ("r309", "#805ad5", +0.16, "R309" if idx == 0 else None),
        ("r310", BLUE, -0.16, "R310" if idx == 0 else None),
    ]:
        row = load(f"poc-three-arm-{tag}")["reading"][contrast]
        delta = row["deltaPp"]
        low, high = row["ciLowPp"], row["ciHighPp"]
        y = idx + offset
        right.plot([low, high], [y, y], color=color, linewidth=1.6, zorder=3)
        right.plot([low, low], [y - 0.07, y + 0.07], color=color, linewidth=1.3, zorder=3)
        right.plot([high, high], [y - 0.07, y + 0.07], color=color, linewidth=1.3, zorder=3)
        right.scatter([delta], [y], s=42, color=color, zorder=4, label=label)
        right.text(delta, y + (0.16 if tag == "r309" else -0.28), f"{delta:+.2f}pp", ha="center", fontsize=8.2, color=color)
right.set_yticks(ypos)
right.set_yticklabels(names, fontsize=9, color=INK)
right.set_xlim(-32, 34)
right.set_ylim(2.62, -0.62)
right.set_xlabel("paired delta (pp) with 95% interval; shaded band = ±5pp bar", fontsize=8.8, color=MUTED)
right.set_title("The identical store gave +12.50pp then -10.00pp net", fontsize=11.5, color=INK, loc="left", pad=12)
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
right.legend(frameon=False, fontsize=8.6, loc="lower right")

fig.tight_layout()
fig.savefig(OUT, dpi=150, facecolor="white", bbox_inches="tight")
print(f"wrote {OUT}")
