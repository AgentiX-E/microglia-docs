#!/usr/bin/env python3
"""R324: factorial variance decomposition of the ALFWorld 2x2 grid and the RR(k) recovery curves.

Left — the four cells of the model x harness grid (274 games each) with Wilson 95% intervals:
deepseek-flash and deepseek-v4-pro crossed with none@anyline and always-in@kind+anyline. Values are
shown in the cells, with the decomposition printed beside them: HV = 254.83 pp^2, MV = 890.71 pp^2,
HV/MV = 0.2861x, ranking reversals 0/1, descriptive sum-of-squares shares model 77.5% / harness
21.5% / interaction 1.0% (no inferential eta^2 with one run per cell).

Right — RR(k), the probability a trajectory returns from a NO_OP anomaly to a task-advancing state
within k in {1, 3, 5, 10} steps, for the four cells, with Wilson 95% bands over anomaly episodes.

Text — the R324 zero-call audit corrects the R323.1 harm summary: every harm on both backbones ends
at the 50-turn cap, but 8/10 are budget_exhausted and 2/10 end at step 50 with the environment's own
done flag. The pack accelerates recovery most at k=1 on flash (+25.68pp) and less on pro (+7.86pp),
whose recovery saturates near 77% by k=10 against flash's 97%.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r324-factorial-recovery.png"
REPO = HERE.parent.parent / "microglia"
FACT = json.loads((REPO / "eval" / "results" / "poc-factorial-matrix-r324.json").read_text())
AUDIT = json.loads((REPO / "eval" / "results" / "history" / "alfworld-audit-r324.json").read_text())

INK = "#1a202c"
MUTED = "#718096"
RED = "#c53030"
BLUE = "#2b6cb0"
GREEN = "#2f855a"
ORANGE = "#b7791f"
GRID = "#e2e8f0"

MODELS = ["deepseek-flash", "deepseek-v4-pro"]
HARNESSES = ["none@anyline", "always-in@kind+anyline"]
LABEL = {"none@anyline": "none", "always-in@kind+anyline": "+ pack"}
COLOR = {
    ("deepseek-flash", "none@anyline"): MUTED,
    ("deepseek-flash", "always-in@kind+anyline"): BLUE,
    ("deepseek-v4-pro", "none@anyline"): ORANGE,
    ("deepseek-v4-pro", "always-in@kind+anyline"): GREEN,
}

cell = {(c["model"], c["harness"]): c for c in FACT["cells"]}
fig, (left, right) = plt.subplots(1, 2, figsize=(15.8, 6.8), gridspec_kw={"width_ratios": [1.0, 1.08]})
fig.patch.set_facecolor("white")

# ---- left: 2x2 cells ------------------------------------------------------------
x_positions = [0.0, 1.0, 2.7, 3.7]
labels = []
for model in MODELS:
    for harness in HARNESSES:
        labels.append(f"{'flash' if model == 'deepseek-flash' else 'pro'}\n{LABEL[harness]}")
for x, (model, harness) in zip(x_positions, [(m, h) for m in MODELS for h in HARNESSES]):
    c = cell[(model, harness)]
    rate = c["accuracy"] * 100
    lo = c["interval"]["low"] * 100
    hi = c["interval"]["high"] * 100
    colour = COLOR[(model, harness)]
    left.bar(x, rate, width=0.66, color=colour, alpha=0.88, zorder=3)
    left.errorbar(x, rate, yerr=[[rate - lo], [hi - rate]], fmt="none", ecolor=INK, elinewidth=1.2,
                  capsize=4, zorder=4)
    left.text(x, hi + 2.5, f"{rate:.2f}%\n{c['wins']}/{c['n']}", fontsize=8.8, color=INK,
              ha="center", va="bottom")
left.plot([0, 1], [112, 112], color=MUTED, linewidth=1.0)
left.plot([0, 0], [109, 112], color=MUTED, linewidth=1.0)
left.plot([1, 1], [109, 112], color=MUTED, linewidth=1.0)
left.text(0.5, 114.5, "+24.45 pp", fontsize=9.0, color=BLUE, ha="center")
left.plot([2.7, 3.7], [112, 112], color=MUTED, linewidth=1.0)
left.plot([2.7, 2.7], [109, 112], color=MUTED, linewidth=1.0)
left.plot([3.7, 3.7], [109, 112], color=MUTED, linewidth=1.0)
left.text(3.2, 114.5, "+37.96 pp", fontsize=9.0, color=GREEN, ha="center")
left.set_xticks(x_positions)
left.set_xticklabels(labels, fontsize=8.8, color=INK)
left.set_ylim(0, 128)
left.set_ylabel("success@1 on 274 ALFWorld games (%)", fontsize=9.6, color=MUTED)
left.set_title(
    "2x2 model x harness grid: model variance dominates this pair\n"
    "HV 254.83 pp2 / MV 890.71 pp2 = 0.2861x · flips 0/1 · shares 77.5% / 21.5% / 1.0%",
    fontsize=10.6, color=INK, loc="left", pad=10,
)
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
left.text(2.0, 124.5, "interaction +13.51 pp\n(max residual 3.38 pp)", fontsize=8.3, color=MUTED,
          ha="center", va="top")

# ---- right: RR(k) curves --------------------------------------------------------
ks = FACT["recovery"]["ks"]
recovery = {(c["model"], c["harness"]): c for c in FACT["recovery"]["cells"]}
for model in MODELS:
    for harness in HARNESSES:
        c = recovery[(model, harness)]
        xs = [k for k in ks if c["perK"][str(k)]["rate"] is not None]
        ys = [c["perK"][str(k)]["rate"] * 100 for k in xs]
        lo = [y - c["perK"][str(k)]["low"] * 100 for k, y in zip(xs, ys)]
        hi = [c["perK"][str(k)]["high"] * 100 - y for k, y in zip(xs, ys)]
        colour = COLOR[(model, harness)]
        right.plot(xs, ys, marker="o", markersize=5.2, linewidth=1.8, color=colour, zorder=4,
                   label=f"{'flash' if model == 'deepseek-flash' else 'pro'} {LABEL[harness]}")
        right.fill_between(xs, [y - d for y, d in zip(ys, lo)], [y + h for y, h in zip(ys, hi)],
                           color=colour, alpha=0.14, linewidth=0, zorder=2)
right.set_xticks(list(ks))
right.set_xlim(0.4, 10.6)
right.set_ylim(35, 104)
right.set_xlabel("k (steps after the first anomalous step of a run)", fontsize=9.6, color=MUTED)
right.set_ylabel("RR(k): recovered within k steps (%)", fontsize=9.6, color=MUTED)
right.set_title(
    "Recovery from a NO_OP anomaly: the pack helps at k=1, pro stays stuck\n"
    "k=1: flash 57.90 -> 83.58% (+25.68 pp) · pro 46.85 -> 54.71% (+7.86 pp)",
    fontsize=10.6, color=INK, loc="left", pad=10,
)
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(color=GRID, linewidth=0.8, zorder=0)
right.legend(loc="lower right", fontsize=8.3, frameon=False, labelcolor=INK)

fig.text(
    0.5, 0.062,
    "R324 zero-call audit: RR(k) over 341 / 1019 / 616 / 1080 anomaly episodes (flash pack / flash none / pro pack / pro none); "
    "anomaly = 'Nothing happens.' reply, invariant count == invalid_actions in all 1,096 archived games",
    fontsize=8.9, color=INK, ha="center", va="center",
)
fig.text(
    0.5, 0.022,
    "Correction to R323.1: all 10 harms (5 flash, 5 pro) end at the 50-turn cap; 8/10 budget_exhausted True, "
    "2/10 environment done at step 50 (flash 1, pro 1). No model calls; $0.",
    fontsize=8.9, color=MUTED, ha="center", va="center",
)
fig.tight_layout(rect=(0, 0.10, 1, 1))
fig.savefig(OUT, dpi=170)
print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
