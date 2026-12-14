#!/usr/bin/env python3
"""R303: thirteen commands, twenty-six effects, and a verdict rule that refuses to guess.

Left: the effect composition of the reference sequence, one bar per command, stacked by effect kind. The total is
26 — ten `store.put`, one `store.del`, thirteen `event`, two `gate` — and the shape is the claim: the three commands
that only read (`experiment.compare`, `cycle.assess`, `gate.evaluate`) emit a gate and an event and touch no row, so
a cycle report exists once, in the log, instead of twice in two representations that can drift.

Right: the four-state verdict on five intervals. Every segment is a 95% paired-bootstrap interval against the zero
line; the colour is what a host would do with it. The two that matter are the ones a point estimate would get
wrong: an interval that clears zero is a verdict, and an interval that spans zero is not — however far the point
estimate moved.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r303-effect-composition.png"

KIND_COLOUR = {"store.put": "#2b6cb0", "store.del": "#c05621", "event": "#4a5568", "gate": "#2f855a"}

# The reference script, in order, with the effects each command emitted. Counted from the transition, not typed
# from the design document: the test asserts the same table.
COMMANDS = [
    ("dataset.create", {"store.put": 1, "event": 1}),
    ("dataset.fromTraces", {"store.put": 1, "event": 1}),
    ("evaluator.register", {"store.put": 1, "event": 1}),
    ("online.rule", {"store.put": 1, "event": 1}),
    ("experiment.record", {"store.put": 1, "event": 1}),
    ("experiment.compare", {"event": 1, "gate": 1}),
    ("prompt.version", {"store.put": 1, "event": 1}),
    ("prompt.promote", {"store.put": 1, "event": 1}),
    ("label.attach", {"store.put": 1, "event": 1}),
    ("ablation.record", {"store.put": 1, "event": 1}),
    ("cycle.assess", {"event": 1, "gate": 1}),
    ("rollback.prepare", {"store.put": 1, "store.del": 1, "event": 1}),
    ("gate.evaluate", {"event": 1}),
]

INTERVALS = [
    ("IMPROVEMENT", 0.04, 0.19, 0.11, "#2f855a"),
    ("REGRESSION", -0.71, -0.49, -0.60, "#c53030"),
    ("PASS", 0.0, 0.0, 0.0, "#2b6cb0"),
    ("INCONCLUSIVE", -0.02, 0.19, 0.08, "#b7791f"),
    ("INCONCLUSIVE · contamination", 0.03, 0.24, 0.13, "#718096"),
]


def main() -> None:
    plt.rcParams.update({"font.size": 8, "axes.edgecolor": "#cbd5e0", "axes.linewidth": 0.8})
    figure, (left, right) = plt.subplots(1, 2, figsize=(12.4, 4.3), gridspec_kw={"width_ratios": [1.6, 1]})

    # --- left: effect composition per command -------------------------------------------------------------
    labels = [name for name, _ in COMMANDS]
    positions = range(len(COMMANDS))
    bottoms = [0] * len(COMMANDS)
    for kind in ["store.put", "store.del", "event", "gate"]:
        heights = [effects.get(kind, 0) for _, effects in COMMANDS]
        left.bar(
            list(positions),
            heights,
            bottom=bottoms,
            color=KIND_COLOUR[kind],
            edgecolor="white",
            linewidth=0.6,
            label=f"{kind} ({sum(heights)})",
            width=0.72,
        )
        bottoms = [bottom + height for bottom, height in zip(bottoms, heights)]

    for index, (_, effects) in enumerate(COMMANDS):
        total = sum(effects.values())
        left.text(index, bottoms[index] + 0.06, str(total), ha="center", va="bottom", fontsize=7, color="#1a202c")

    left.set_xticks(list(positions))
    left.set_xticklabels(labels, rotation=42, ha="right", fontsize=6.5)
    left.tick_params(axis="x", pad=1, length=2)
    left.set_ylabel("effects emitted")
    left.set_ylim(0, 5.0)
    left.set_title("13 commands → 26 effects\n10 put · 1 del · 13 event · 2 gate", loc="left", fontsize=9)
    left.legend(frameon=False, ncol=4, loc="upper left", fontsize=7.5, handlelength=1.2, columnspacing=1.4)
    left.grid(axis="y", color="#e2e8f0", linewidth=0.7)
    left.set_axisbelow(True)
    for spine in ("top", "right"):
        left.spines[spine].set_visible(False)

    # --- right: the verdict rule on five intervals --------------------------------------------------------
    right.axvline(0, color="#1a202c", linewidth=1.0, zorder=1)
    ordered = list(reversed(INTERVALS))
    for row, (name, low, high, point, colour) in enumerate(ordered):
        right.plot([low, high], [row, row], color=colour, linewidth=5, solid_capstyle="round", zorder=2)
        right.plot([point], [row], marker="o", color="white", markeredgecolor=colour, markersize=5, zorder=3)

    right.set_yticks(range(len(ordered)))
    right.set_yticklabels([name for name, *_ in ordered], fontsize=7.5)
    for tick, (_, _, _, _, colour) in zip(right.get_yticklabels(), ordered):
        tick.set_color(colour)
    right.set_xlim(-0.82, 0.34)
    right.set_ylim(-0.6, len(INTERVALS) - 0.4)
    right.set_xlabel("paired delta (95% interval)")
    right.set_title("the verdict is the interval, not the point\nzero-width at PASS is the arms agreeing case for case", loc="left", fontsize=9)
    right.grid(axis="x", color="#e2e8f0", linewidth=0.7)
    right.set_axisbelow(True)
    for spine in ("top", "right", "left"):
        right.spines[spine].set_visible(False)

    figure.suptitle("R303 · the control plane: what each command writes, and what a reading is allowed to say", x=0.012, ha="left", fontsize=10)
    figure.tight_layout(rect=(0, 0, 1, 0.94))
    figure.savefig(OUT, dpi=170)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
