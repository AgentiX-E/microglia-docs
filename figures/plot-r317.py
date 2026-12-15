#!/usr/bin/env python3
"""R317: gate one - the three-lane offline eval and the closed ALFWorld lane.

Left — accuracy against the USD bill of the run that produced it: the three tau2 retail cross-fit
arms (114 tasks, pass^4), the BIRD dev baseline and treatments (800 questions, EX) and the five
ALFWorld arms read by R186/R188 (274 games, success@1). Harness and memory layer are open source
(MIT); the backbone LLM is the closed DeepSeek API.

Right — all nine published contrasts with their 95% intervals, the +/-5pp resolution band and each
contrast's minimum detectable effect. ALFWorld's registered bank effect is the one significant row
(+24.45pp, BENEFIT); the remaining eight are unresolved (3 tau2, above 5pp) or resolved nulls
(3 BIRD + 2 ALFWorld, below 5pp).
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r317-public-matrix.png"
REPO = HERE.parent.parent / "microglia"
RESULTS = REPO / "eval" / "results"

INK = "#1a202c"
MUTED = "#718096"
BLUE = "#2b6cb0"
AMBER = "#b7791f"
GREEN = "#2f855a"
GRID = "#e2e8f0"

record = json.loads((RESULTS / "poc-public-matrix-r317.json").read_text())
census = record["census"]
arms = record["arms"]
contrasts = record["contrasts"]
by_id = {row["id"]: row for row in contrasts}

fig, (left, right) = plt.subplots(1, 2, figsize=(15.6, 6.2), gridspec_kw={"width_ratios": [1, 1.55]})
fig.patch.set_facecolor("white")

# ---- left: accuracy x cost ---------------------------------------------------------------
handles = []
ARM_COLORS = {"reference": "#a0aec0", "held": BLUE, "memory": AMBER}
ARM_LABELS = {"reference": "no memory", "held": "held (fixed pack)", "memory": "memory (re-rank)"}
for row in arms:
    name = row["arm"]
    left.scatter(row["cost"]["usd"], row["accuracy"] * 100, s=70, color=ARM_COLORS.get(name, MUTED),
                 zorder=3, edgecolor="white", linewidth=1.0)
    handles.append(Line2D([], [], marker="o", linestyle="", markersize=6.5,
                          color=ARM_COLORS.get(name, MUTED),
                          label=f"tau2 {ARM_LABELS.get(name, name)} · {row['accuracy'] * 100:.2f}%"))

bird = [row for row in contrasts if row["lane"] == "bird-dev"]
baseline = bird[0]["baselineAccuracy"] if bird else 0.0
bird_cost = bird[0]["cost"]["usd"] if bird else 0.0
left.scatter([bird_cost], [baseline * 100], s=90, marker="*", color=INK, zorder=4, linewidths=0)
handles.append(Line2D([], [], marker="*", linestyle="", markersize=9, color=INK,
                      label=f"BIRD dev none · {baseline * 100:.2f}% · ${bird_cost:.2f}"))
for index, row in enumerate(bird):
    x = bird_cost + (index - 1) * 0.020
    y = row["candidateAccuracy"] * 100
    left.scatter(x, y, s=54, marker="^", color=GREEN, zorder=4, edgecolor="white", linewidth=0.8)

alf = [row for row in contrasts if row["lane"] == "alfworld"]
alf_points = []
for row in alf:
    for arm_key, accuracy in (("baseline", row["baselineAccuracy"]), ("candidate", row["candidateAccuracy"])):
        if (arm_key, row["baselineArm"] if arm_key == "baseline" else row["candidateArm"]) not in alf_points:
            alf_points.append((arm_key, row["baselineArm"] if arm_key == "baseline" else row["candidateArm"]))
seen_alf: dict[tuple[float, str], float] = {}
for row in alf:
    for arm_name, accuracy in ((row["baselineArm"], row["baselineAccuracy"]),
                               (row["candidateArm"], row["candidateAccuracy"])):
        seen_alf[(row["cost"]["usd"], arm_name)] = accuracy
markers = {"none@anyline": "s", "always-in@anyline": "P", "always-in@kind+anyline": "D",
           "always-in@turn": "v", "always-in@turnplacebo": "X"}
offset = 0.0
for (cost_usd, arm_name), accuracy in sorted(seen_alf.items()):
    marker = markers.get(arm_name, "o")
    left.scatter(cost_usd + offset, accuracy * 100, s=62, marker=marker, color=AMBER, zorder=4,
                 edgecolor="white", linewidth=0.8)
    offset += 0.012 if offset == 0.0 else -0.012
    if offset > 0.03:
        offset = 0.0
alf_best = max(accuracy for accuracy in seen_alf.values())
handles.append(Line2D([], [], marker="D", linestyle="", markersize=6.5, color=AMBER,
                      label=f"ALFWorld arms · 71.90%–{alf_best * 100:.2f}% · $0.42/$0.86"))
labels = {
    "none@anyline": (0.72, 69.0, "none 71.90%"),
    "always-in@anyline": (0.72, 95.0, "anyline 93.80%"),
    "always-in@kind+anyline": (0.84, 99.0, "kind+anyline 96.35%"),
    "always-in@turnplacebo": (0.45, 99.2, "turn/placebo 96.35/97.08%"),
}
for arm_name, (x, y, text) in labels.items():
    left.annotate(text, (x, y), fontsize=6.9, color=INK, ha="left", va="center")

left.legend(handles=handles, loc="lower right", fontsize=6.7, frameon=False,
            handletextpad=0.4, borderaxespad=0.2, labelspacing=0.5)
left.set_xlabel("run bill (USD; paid dispatches already recorded)", fontsize=9, color=MUTED)
left.set_ylabel("accuracy (%)", fontsize=9, color=MUTED)
left.set_title("Accuracy x cost: 3 tau2 arms + 3 BIRD treatments + 5 ALFWorld arms", fontsize=10.8,
               color=INK, loc="left", pad=12)
left.set_xlim(0.22, 1.24)
left.set_ylim(56, 103)
left.text(0.02, 0.98,
          "open-source harness (MIT) + cortex memory · closed-source DeepSeek API backbone\n"
          f"{census['cost']['calls']:,} calls · ${census['cost']['usd']:.4f} ≈ CNY {census['cost']['cny']:.2f}",
          transform=left.transAxes, fontsize=8.2, color=MUTED, va="top", linespacing=1.4)
left.tick_params(length=0, colors=MUTED)
for name, spine in left.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
left.grid(color=GRID, linewidth=0.8, zorder=0)

# ---- right: contrasts, intervals, MDE and noise ------------------------------------------
order = [
    ("alfworld/kind+anyline-vs-none-anyline", "ALFWorld bank vs none"),
    ("alfworld/kind+anyline-vs-anyline", "ALFWorld bank vs anyline"),
    ("alfworld/turn-vs-turnplacebo", "ALFWorld turn vs placebo"),
    ("tau2-crossfit/knowledge", "tau2 knowledge"),
    ("tau2-crossfit/selection", "tau2 selection"),
    ("tau2-crossfit/net", "tau2 net"),
    ("bird-dev/full-vs-none", "BIRD full"),
    ("bird-dev/full-one-vs-none", "BIRD full-one"),
    ("bird-dev/full-declarative-vs-none", "BIRD full-decl"),
]
NOISE_COLOR = {"unresolved": AMBER, "resolved-null": BLUE, "significant": GREEN}
ys = list(range(len(order)))[::-1]

right.axvspan(-5, 5, color="#fefcbf", alpha=0.65, zorder=0)
for x in (-5, 5):
    right.axvline(x, color=AMBER, linestyle="--", linewidth=1.0, zorder=1)
right.axvline(0, color="#a0aec0", linewidth=1.0, zorder=1)

for y, (cid, label) in zip(ys, order):
    row = by_id[cid]
    color = NOISE_COLOR[row["noise"]["state"]]
    right.errorbar(row["deltaPp"], y,
                   xerr=[[row["deltaPp"] - row["ciLowPp"]], [row["ciHighPp"] - row["deltaPp"]]],
                   fmt="o", color=color, ecolor=color, elinewidth=1.8, capsize=4,
                   markersize=7, zorder=3)
    mde = row["mdePp"]
    right.plot([row["deltaPp"] - mde, row["deltaPp"] + mde], [y - 0.26, y - 0.26],
               color="#cbd5e0", linewidth=1.4, solid_capstyle="butt", zorder=2)
    right.text(max(row["ciHighPp"], row["deltaPp"] - mde) + 0.8, y,
               f"{row['deltaPp']:+.2f}pp [{row['ciLowPp']:+.2f}, {row['ciHighPp']:+.2f}]  "
               f"p={row['p']:.4f}  MDE {mde:.2f}pp\n{row['verdict']} · {row['noise']['state']}",
               fontsize=6.9, color=INK, va="center", linespacing=1.3)

right.set_yticks(ys)
right.set_yticklabels([label for _, label in order], fontsize=8.4, color=INK)
right.set_xlim(-9, 58)
right.set_ylim(-0.7, 8.7)
right.set_xlabel("delta (percentage points)", fontsize=9, color=MUTED)
right.set_title(
    "9 contrasts: band = ±5pp, grey bar = MDE, 1 significant / 3 unresolved / 5 resolved-null",
    fontsize=10.4, color=INK, loc="left", pad=12)
right.text(0.02, 0.985,
           f"QCRI {census['qcri']['complete']}/{census['qcri']['rows']} rows · "
           f"{census['decisive']}/{census['dimensions']} decisive dims · {census['gaps']} gaps · "
           "3 lanes offline via microglia eval",
           transform=right.transAxes, fontsize=7.8, color=MUTED, va="top")
right.tick_params(length=0, colors=MUTED)
for name, spine in right.spines.items():
    spine.set_visible(name in ("left", "bottom"))
    spine.set_color("#cbd5e0")
right.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)

legend_handles = [
    Line2D([], [], marker="o", linestyle="", color=GREEN, markersize=7, label="significant (BENEFIT)"),
    Line2D([], [], marker="o", linestyle="", color=BLUE, markersize=7, label="resolved-null"),
    Line2D([], [], marker="o", linestyle="", color=AMBER, markersize=7, label="unresolved (MDE > 5pp)"),
]
right.legend(handles=legend_handles, loc="lower right", fontsize=7.0, frameon=False, labelspacing=0.45)

fig.tight_layout()
fig.savefig(OUT, dpi=170)
print(OUT)
