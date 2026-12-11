#!/usr/bin/env python3
"""Draw the 8 × 4 cm table of contents figure for the Digital Discovery benchmark."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "results_dd"
OUT = REPO / "outline_dd_figures"
MODELS = ["TLb-EI-HFEI", "GPb-UC-HFEI"]
CONTROLS = ["SFGP-UC", "RandomHF"]
WIDTH, HEIGHT = 8 / 2.54 * 72, 4 / 2.54 * 72
INK, SOFT = "#183447", "#526977"
LOW, LOW_BG = "#286caa", "#e7f1f9"
HIGH, HIGH_BG = "#a94e1b", "#f9ebdc"
RESULT, TRACK = "#006f72", "#dce6e8"


def comparison_counts():
    """Count early discovery against both controls in each top-ten overlap group."""
    benchmarks = pd.read_csv(DATA / "suite_benchmarks.csv").set_index("task")
    first = pd.read_csv(DATA / "suite_first.csv")
    primary = first.loc[
        (first.metric == "attainment") & first.a.isin(MODELS) & first.b.isin(CONTROLS)
    ]
    lower = primary.pivot(index=["task", "a"], columns="b", values="lo")
    # A missing model or control must not silently change a denominator.
    expected = pd.MultiIndex.from_product([benchmarks.index, MODELS], names=["task", "a"])
    lower = lower.loc[expected, CONTROLS]
    assert lower.notna().all().all()
    ahead = lower.gt(0).all(axis=1).unstack("a")
    shared = benchmarks.top10_overlap_ties.gt(0)
    counts = []
    for mask in (shared, ~shared):
        group = ahead.loc[benchmarks.index[mask]]
        counts.append((int(group.to_numpy().sum()), group.size))
    return counts


def molecule(ax, x, y):
    # A six-membered ring and a short branch represent molecular candidates.
    angles = np.deg2rad([90, 150, 210, 270, 330, 30])
    ring = np.column_stack((x + 5.2 * np.cos(angles), y + 5.2 * np.sin(angles)))
    ax.add_patch(Polygon(ring, closed=True, fill=False, edgecolor=INK, lw=1.1))
    ax.plot([ring[5, 0], x + 7.5, x + 10], [ring[5, 1], y + 4.6, y + 3],
            color=INK, lw=1.1)
    ax.plot([x - 2.5, x], [y - 1.8, y - 3.1], color=INK, lw=0.75)


def crystal(ax, x, y):
    # Two offset square faces and their bonds form a lattice cell.
    face = np.array([[-5, -3.7], [1.6, -3.7], [1.6, 3], [-5, 3]])
    faces = np.stack((face, face + [4, 3])) + [x, y]
    for corners in faces:
        ax.add_patch(Polygon(corners, closed=True, fill=False, edgecolor=SOFT, lw=0.75))
    for front, back in zip(*faces):
        ax.plot([front[0], back[0]], [front[1], back[1]], color=SOFT, lw=0.75)
    for px, py in faces.reshape(-1, 2):
        ax.add_patch(Circle((px, py), 1.05, facecolor=INK, edgecolor="white", lw=0.2))


def sources(ax):
    molecule(ax, 19, 82)
    crystal(ax, 44, 81)
    ax.plot([32, 32], [73, 69], color=SOFT, lw=1)
    ax.plot([17, 17, 48, 48], [63, 69, 69, 63], color=SOFT, lw=1)

    # Fast simulation and reference measurement, as in the original Fig. 1a.
    ax.add_patch(FancyBboxPatch((6.5, 42.5), 21, 15, boxstyle="round,pad=0,rounding_size=1.5",
                                facecolor=LOW_BG, edgecolor=LOW, lw=1.3))
    ax.plot([17, 17], [42, 38], color=LOW, lw=1.2)
    ax.plot([11.5, 22.5], [37.5, 37.5], color=LOW, lw=1.4)
    ax.plot([9.8, 13, 16, 19, 22.2, 24.3], [47.5, 48.3, 52.2, 47.8, 51.5, 52.7],
            color=LOW, lw=1)
    flask = [(45.2, 57.4), (45.2, 51.3), (39.2, 40.1), (39.8, 38.7),
             (56.2, 38.7), (56.8, 40.1), (50.8, 51.3), (50.8, 57.4)]
    ax.add_patch(Polygon(flask, closed=True, facecolor=HIGH_BG, edgecolor=HIGH, lw=1.25))
    ax.add_patch(Polygon([(41.1, 41), (54.9, 41), (52.2, 46), (43.8, 46)], color=HIGH, lw=0))
    ax.plot([43.6, 52.4], [57.7, 57.7], color=HIGH, lw=1.4)


def draw(path_stem):
    counts = comparison_counts()
    with plt.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}):
        fig = plt.figure(figsize=(WIDTH / 72, HEIGHT / 72), dpi=600)
        ax = fig.add_axes([0, 0, 1, 1], xlim=(0, WIDTH), ylim=(0, HEIGHT))
        ax.set_axis_off()

        def text(x, y, value, size, *, color=INK, bold=False, align="center"):
            return ax.text(x, y, value, fontsize=size, color=color, va="center", ha=align,
                           weight="bold" if bold else "normal", linespacing=1.08)

        text(32, 103, "Candidates", 8.65, bold=True)
        text(108, 103, "Equal budget", 8.65, bold=True)
        text(185.6, 103, "Earlier discovery", 8.1, bold=True)
        for x in (64, 146):
            ax.annotate("", xy=(x + 6.3, 58), xytext=(x - 3.5, 58),
                        arrowprops={"arrowstyle": "-|>", "color": SOFT, "lw": 1.15,
                                    "mutation_scale": 7.6, "shrinkA": 0, "shrinkB": 0})

        sources(ax)
        text(17.7, 23, "Low\nfidelity", 7.3, color=LOW, bold=True)
        text(51.2, 23, "High\nfidelity", 7.3, color=HIGH, bold=True)

        # Equal bar lengths denote equal spending. The MFBO split is schematic.
        left, width = 80, 56
        text(108, 84, "Multi-fidelity BO", 7.9, bold=True)
        text(108, 74, "Neural · GP", 7.3)
        for i, (name, colour) in enumerate((("LF", LOW), ("HF", HIGH))):
            ax.add_patch(Rectangle((left + i * width / 2, 58), width / 2, 11,
                                   facecolor=colour, edgecolor="white", lw=0.45))
            text(left + (i + 0.5) * width / 2, 63.5, name, 7.4, color="white", bold=True)
        text(108, 46, "Single-fidelity BO", 7.7, bold=True)
        text(108, 32.5, "and random\nhigh-fidelity sampling", 7.15)
        ax.add_patch(Rectangle((left, 11), width, 11, facecolor=HIGH, lw=0))
        text(108, 16.5, "HF", 7.4, color="white", bold=True)

        # Each square is a benchmark–surrogate comparison, coloured for a gain over both controls.
        for y, label, gap, (wins, total) in zip(
            (78, 40), ("Top-ten overlap", "No overlap"), (5.5, 11), counts
        ):
            text(159, y + 7, label, 8, align="left")
            text(159, y - 7, f"{wins}/{total}", 13.8, color=RESULT, bold=True, align="left")
            for offset, ink, fill in ((-gap / 2, LOW, LOW_BG), (gap / 2, HIGH, HIGH_BG)):
                ax.add_patch(Circle((211 + offset, y - 6.6), 4.5, facecolor=fill,
                                    edgecolor=ink, lw=1, alpha=0.83))
            for i in range(total):
                colour = RESULT if i < wins else "white"
                edge = RESULT if i < wins else SOFT
                ax.add_patch(Rectangle((159 + 5.15 * i, y - 20), 3.9, 4.3,
                                       facecolor=colour, edgecolor=edge, lw=0.5))
        text(190, 9, "comparisons won", 7.3)

        renderer = fig.canvas.get_renderer()
        for label in ax.texts:
            if label.get_text():
                box = ax.transData.inverted().transform_bbox(label.get_window_extent(renderer))
                assert box.x0 >= 2 and box.x1 <= WIDTH - 2 and box.y0 >= 2 and box.y1 <= HEIGHT - 2, (label.get_text(), box)

        stem = Path(path_stem)
        fig.savefig(stem.with_suffix(".pdf"), metadata={"CreationDate": None})
        fig.savefig(stem.with_suffix(".png"), dpi=600, facecolor="white")
        plt.close(fig)
    with Image.open(stem.with_suffix(".png")) as saved:
        pixels = saved.convert("RGB")
    pixels.save(stem.with_suffix(".png"), dpi=(600, 600), optimize=True)
    pixels.save(stem.with_suffix(".tif"), dpi=(600, 600), compression="tiff_lzw")
    return counts


if __name__ == "__main__":
    print(draw(OUT / "toc_graphic"))
