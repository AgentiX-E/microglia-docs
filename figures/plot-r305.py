#!/usr/bin/env python3
"""R305: thirteen events, four lines, and the assertion that the two routes draw one screen.

Left: the stream a cycle becomes, one row per event, coloured by type. Ten colours for thirteen rows is the
reading: `TEXT_MESSAGE_CONTENT` is the only type that repeats, four times, and those four are the screen. Every
other type appears exactly once, which is what makes the shape a contract rather than a dump — a producer that
merged the four lines into one delta would still render, and only the count would notice.

Right: the two routes to a tree. The bundled renderer reads the report's facts; the custom renderer reads four
lines and resolves them against the catalogue. `sameTree` compares the two, and the case that keeps that
comparison from being a tautology is the one in amber: change one digit in the text and the trees must differ.
Two renderers that both read the text agree no matter what it says.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r305-presentation.png"

TYPE_COLOUR = {
    "RUN_STARTED": "#2b6cb0",
    "STATE_SNAPSHOT": "#2c7a7b",
    "STEP_STARTED": "#4a5568",
    "STATE_DELTA": "#2f855a",
    "STEP_FINISHED": "#4a5568",
    "TEXT_MESSAGE_START": "#805ad5",
    "TEXT_MESSAGE_CONTENT": "#b7791f",
    "TEXT_MESSAGE_END": "#805ad5",
    "CUSTOM": "#c53030",
    "RUN_FINISHED": "#2b6cb0",
}

# The thirteen events, in the order `toAgUiStream` writes them, with what each one carries.
EVENTS = [
    ("RUN_STARTED", "run:cyc_1:4 · thread cycle:cyc_1"),
    ("STATE_SNAPSHOT", "cycle · revision · catalogue · cases"),
    ("STEP_STARTED", "measure"),
    ("STATE_DELTA", "delta · ci95 · cost · contamination · blockers"),
    ("STEP_FINISHED", "measure"),
    ("TEXT_MESSAGE_START", "msg:cyc_1"),
    ("TEXT_MESSAGE_CONTENT", "root = Card([...])"),
    ("TEXT_MESSAGE_CONTENT", "header = CardHeader(...)"),
    ("TEXT_MESSAGE_CONTENT", "metric = Metric(...)"),
    ("TEXT_MESSAGE_CONTENT", "gate = GateBadge(...)"),
    ("TEXT_MESSAGE_END", "msg:cyc_1"),
    ("CUSTOM", "interrupt · proposal + its hash"),
    ("RUN_FINISHED", "run:cyc_1:4"),
]

READINGS = [
    ("13", "events"),
    ("10", "types"),
    ("4", "text deltas"),
    ("2,025 B", "on the wire"),
    ("5df36994010f8e2e", "stream sha"),
]


def main() -> None:
    figure = plt.figure(figsize=(12.4, 5.3))
    grid = figure.add_gridspec(1, 2, width_ratios=[1.02, 1.0], wspace=0.16)
    left = figure.add_subplot(grid[0, 0])
    right = figure.add_subplot(grid[0, 1])

    # --- left: the stream, one row per event -------------------------------------------------------------
    left.set_xlim(0, 1)
    left.set_ylim(-1.2, len(EVENTS) + 1.1)
    left.axis("off")

    for index, (kind, detail) in enumerate(EVENTS):
        y = len(EVENTS) - index
        colour = TYPE_COLOUR[kind]
        left.add_patch(
            FancyBboxPatch(
                (0.004, y - 0.3),
                0.028,
                0.6,
                boxstyle="round,pad=0.004,rounding_size=0.015",
                facecolor=colour,
                edgecolor="none",
                alpha=0.18,
            )
        )
        left.text(0.018, y, str(index + 1), ha="center", va="center", fontsize=7, color="#4a5568")
        left.text(0.062, y, kind, ha="left", va="center", fontsize=7.6, color=colour, family="monospace")
        left.text(0.40, y, detail, ha="left", va="center", fontsize=7.0, color="#4a5568")

    left.set_title(
        "thirteen events, ten types: only the text repeats\n"
        "the four amber rows are the screen — every other type arrives once",
        loc="left",
        fontsize=9,
        pad=10,
    )
    left.text(
        0.004,
        -0.95,
        "snapshot carries what does not change, delta carries what the measurement produced:\n"
        "split by lifetime, so dropping the delta draws a frame with no readings",
        fontsize=7.2,
        color="#4a5568",
        ha="left",
        va="bottom",
    )

    # --- right: two routes, one tree -----------------------------------------------------------------------
    right.set_xlim(0, 1)
    right.set_ylim(0, 10)
    right.axis("off")

    def box(x: float, y: float, width: float, height: float, title: str, body: str, colour: str) -> float:
        right.add_patch(
            FancyBboxPatch(
                (x, y),
                width,
                height,
                boxstyle="round,pad=0.012,rounding_size=0.03",
                facecolor=colour,
                edgecolor="none",
                alpha=0.12,
            )
        )
        right.text(x + 0.035, y + height - 0.45, title, fontsize=8.2, color=colour, va="center")
        right.text(x + 0.035, y + height - 1.15, body, fontsize=6.9, color="#2d3748", va="center")
        return y + height / 2

    top = box(0.01, 6.3, 0.55, 2.3, "bundled", "bundledNodes(facts)\nthe seven facts, built\nstraight into a tree", "#2b6cb0")
    bottom = box(0.01, 3.4, 0.55, 2.3, "custom", "renderLines(4 lines)\nparse → resolve against\nthe catalogue → bind", "#2f855a")
    middle = box(0.64, 4.55, 0.36, 3.0, "sameTree", "= true\n\n4 nodes = 4 lines\ncanonical JSON", "#1a202c")

    for source in (top, bottom):
        right.annotate(
            "",
            xy=(0.635, middle + (0.35 if source is top else -0.35)),
            xytext=(0.565, source),
            arrowprops=dict(arrowstyle="-|>", color="#a0aec0", lw=1.2, shrinkA=2, shrinkB=2),
        )

    # The one case that makes the comparison mean something.
    right.add_patch(
        FancyBboxPatch(
            (0.01, 0.2),
            0.99,
            2.5,
            boxstyle="round,pad=0.012,rounding_size=0.03",
            facecolor="#b7791f",
            edgecolor="none",
            alpha=0.13,
        )
    )
    right.text(
        0.045,
        2.25,
        "…and one digit changed in the text reads false",
        fontsize=8.0,
        color="#975a16",
        va="center",
    )
    right.text(
        0.045,
        1.35,
        'Metric("pass^1", 0.41, 0.02) instead of 0.4\n'
        "→ the two trees differ.\n"
        "Two renderers that both read the text\nwould agree whatever it said.",
        fontsize=6.9,
        color="#975a16",
        va="center",
    )

    right.set_title(
        "two routes, one tree — and the case that proves they are not one route",
        loc="left",
        fontsize=9,
        pad=10,
    )

    figure.suptitle(
        "R305 · what a person sees: 13 events over 10 types, 4 lines, and two renderers that must agree",
        fontsize=10.5,
        color="#1a202c",
        x=0.008,
        ha="left",
        y=0.988,
    )
    readings = "   ".join(f"{value} {label}" for value, label in READINGS)
    figure.text(0.008, 0.008, readings, fontsize=7.6, color="#4a5568", ha="left", va="bottom")

    figure.tight_layout(rect=(0, 0.05, 1, 0.935))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUT, dpi=200, facecolor="white")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
