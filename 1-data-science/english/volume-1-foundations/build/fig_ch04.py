"""Chapter 4 figures (the ones that need a careful drawing).
The chapter's other figures are produced by the book's own code (section 4.5) through fill.py.
Run: python build/fig_ch04.py [name ...]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from style import *  # noqa
from shop_data import orders

setup()


def _grid(ax, x0, y0, values, color, text_color=INK, alpha=0.35, ghost=None, size=0.9, fmt="{:.0f}"):
    """Draws a grid of cells (rows from top to bottom) starting at the top-left corner (x0, y0)."""
    v = np.atleast_2d(values)
    for i in range(v.shape[0]):
        for j in range(v.shape[1]):
            x, y = x0 + j, y0 - i - 1
            faded = ghost is not None and ghost[i, j]
            ax.add_patch(Rectangle((x + 0.04, y + 0.04), 0.92, 0.92, facecolor=color, alpha=0.12 if faded else alpha,
                                   edgecolor=color, lw=1.0, ls="--" if faded else "-"))
            ax.text(x + 0.5, y + 0.5, fmt.format(v[i, j]).replace("-", "−"), ha="center", va="center",
                    fontsize=10 * size, color=MUTED if faded else text_color)


def broadcasting():
    A = np.array([[120, 150, 90, 140], [90, 100, 120, 70], [60, 50, 90, 105]])
    m = A.mean(axis=0)
    R = A - m
    fig, ax = plt.subplots(figsize=(11, 3.7))
    ax.set_xlim(-0.3, 22.3)
    ax.set_ylim(-1.4, 4.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.grid(False)
    # A
    _grid(ax, 0, 3, A, BLUE)
    ax.text(2, 3.4, "A: sales\n(3 channels × 4 weeks)", ha="center", va="bottom", color=INK, fontsize=9.5)
    ax.text(5.1, 1.5, "−", fontsize=22, ha="center", va="center", color=INK2)
    # m, stretched
    ghost = np.array([[False] * 4, [True] * 4, [True] * 4])
    _grid(ax, 6.2, 3, np.tile(m, (3, 1)), ORANGE, ghost=ghost)
    ax.text(8.2, 3.4, "m: weekly means\n(1 row × 4 columns)", ha="center", va="bottom", color=INK, fontsize=9.5)
    ax.text(8.2, -0.45, "faded rows: virtual copies\nmade by broadcasting", ha="center",
            fontsize=8.5, color=MUTED, va="top")
    ax.text(11.3, 1.5, "=", fontsize=22, ha="center", va="center", color=INK2)
    _grid(ax, 12.4, 3, R, AQUA)
    ax.text(14.4, 3.4, "A − m: gap to the\nweek's mean", ha="center", va="bottom", color=INK, fontsize=9.5)
    ax.text(14.4, -0.45, "positive: better than the mean;\nnegative: worse", ha="center", fontsize=8.5,
            color=MUTED, va="top")
    # short reminder of the shapes
    ax.text(20.5, 2.5, "shapes\n(3, 4) − (4,)\n→ (3, 4)", ha="center", va="center", fontsize=10, color=VIOLET,
            bbox=dict(boxstyle="round,pad=0.5", fc="none", ec=VIOLET, lw=1))
    save(fig, "ch04-broadcasting.png")


def anatomy():
    rng = np.random.default_rng(4)
    weeks = np.arange(1, 13)
    social = 100 + 4 * weeks + rng.normal(0, 8, 12)
    website = 80 + 3 * weeks + rng.normal(0, 8, 12)
    fig = plt.figure(figsize=(10.5, 5.4))
    fig.patch.set_edgecolor(ORANGE)
    fig.patch.set_linewidth(3)
    ax = fig.add_axes([0.25, 0.2, 0.5, 0.58])
    ax.plot(weeks, social, color=BLUE, marker="o", ms=4, label="Social")
    ax.plot(weeks, website, color=VIOLET, marker="s", ms=4, label="Website")
    ax.set_title("Weekly sales ($)")
    ax.set_xlabel("week")
    ax.set_ylabel("sales")
    ax.legend(loc="upper left")
    ax.set_xticks([1, 4, 8, 12])
    # dashed frame = the Axes area (in matplotlib's sense: everything drawn inside the coordinate system)
    ax.add_patch(Rectangle((0, 0), 1, 1, transform=ax.transAxes, fill=False, ec=ORANGE, lw=1.2, ls=(0, (4, 3)),
                           clip_on=False))
    kw = dict(fontsize=9.5, color=INK, va="center", arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.9, shrinkA=2, shrinkB=2))

    def note(text, target, pos):
        ax.annotate(text, xy=target, xycoords="axes fraction", xytext=pos, textcoords="axes fraction", **kw)

    # right
    note("ax.set_title(…)", (0.70, 1.04), (1.08, 1.12))
    note("ax.plot(…): a line\n(Line2D object)", (0.97, 0.9), (1.08, 0.82))
    note("dashed frame: the Axes,\nthe drawing area (a figure\ncan hold several)", (1.0, 0.45), (1.08, 0.45))
    note("ax.grid(…): the grid", (0.8, 0.15), (1.08, 0.12))
    # left
    note("ax.legend()", (0.02, 0.91), (-0.58, 0.95))
    note("ax.set_ylabel(…)", (-0.1, 0.5), (-0.58, 0.55))
    note("ticks and\ntheir labels", (-0.02, 0.2), (-0.58, 0.18))
    # bottom
    note("ax.set_xlabel(…)", (0.5, -0.19), (0.5, -0.33))
    fig.text(0.015, 0.96, "Figure: the whole page (solid orange border)", fontsize=10.5, color=ORANGE, weight="bold", va="top")
    save(fig, "ch04-anatomy.png")


def truncated_axis():
    df = orders()
    order = ["Social", "Website"]
    means = df.groupby("channel")["satisfaction"].mean().reindex(order)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.7), gridspec_kw={"wspace": 0.3})
    for ax, (ymin, ymax, title, col) in zip(axes, [(3.70, 3.80, "Truncated axis: the gap looks huge", RED),
                                                   (0, 5, "Full axis: the gap is tiny", BLUE)]):
        ax.bar(order, means.values, color=col, alpha=0.65, width=0.5)
        ax.set_ylim(ymin, ymax)
        ax.set_title(title, color=INK)
        ax.set_ylabel("average satisfaction (1 to 5)")
        ax.grid(axis="x", visible=False)
        for i, v in enumerate(means.values):
            ax.text(i, v + (ymax - ymin) * 0.02, f"{v:.2f}", ha="center", fontsize=9.5, color=INK)
    save(fig, "ch04-truncated-axis.png")


if __name__ == "__main__":
    names = sys.argv[1:] or ["broadcasting", "anatomy", "truncated_axis"]
    for n in names:
        globals()[n]()
