"""Charts of chapter 3 (distributed computing): diagrams and curves. Called from hidden blocks of the book and the workbook.
Usage: python build/fig_ch03.py [name ...]   (no argument: every chart that needs no data)"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style  # noqa: E402
from style import AQUA, BLUE, INK, INK2, MUTED, ORANGE, RED, VIOLET  # noqa: E402

style.setup()


def _box(ax, x, y, w, h, text, color=BLUE, fill=None, size=8.5, weight="regular"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc=fill or (color + "22"), ec=color, lw=1.3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, color=INK, fontweight=weight)


def _arrow(ax, p, q, color=INK2, style_="-|>", lw=1.2, rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style_, mutation_scale=10, color=color, lw=lw, connectionstyle=f"arc3,rad={rad}"))


def _blank(figsize, xlim, ylim):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off"); ax.grid(False)
    return fig, ax


def mapreduce():
    """Word count in three phases: map, shuffle, reduce."""
    fig, ax = _blank((9.2, 4.3), (0, 9.2), (0, 4.3))
    lines = ['"the parcel is here"', '"the parcel is broken"', '"the price is good"']
    for i, t in enumerate(lines):
        _box(ax, 0.1, 3.1 - 1.15 * i, 2.1, 0.8, f"Machine {i + 1}\n{t}", BLUE)
    ax.text(1.15, 4.05, "Split input", ha="center", fontsize=9, color=INK2)
    outputs = ["(the,1) (parcel,1)\n(is,1) (here,1)", "(the,1) (parcel,1)\n(is,1) (broken,1)", "(the,1) (price,1)\n(is,1) (good,1)"]
    for i, t in enumerate(outputs):
        _box(ax, 3.05, 3.1 - 1.15 * i, 1.95, 0.8, t, ORANGE, size=7.8)
        _arrow(ax, (2.2, 3.5 - 1.15 * i), (3.05, 3.5 - 1.15 * i))
    ax.text(4.0, 4.05, "1. map", ha="center", fontsize=9, color=ORANGE, fontweight="bold")
    ax.text(6.0, 4.05, "2. shuffle", ha="center", fontsize=9, color=VIOLET, fontweight="bold")
    groups = ["the → 1,1,1\nis → 1,1,1", "parcel → 1,1\nprice → 1", "here → 1\nbroken → 1\ngood → 1"]
    ys = [3.1, 1.95, 0.6]
    for i, t in enumerate(groups):
        _box(ax, 5.35, ys[i], 1.4, 0.8 if i < 2 else 1.1, t, VIOLET, size=7.8)
    for i in range(3):
        for j in range(3):
            _arrow(ax, (5.0, 3.5 - 1.15 * i), (5.35, ys[j] + 0.4), color=MUTED, lw=0.7)
    ax.text(8.1, 4.05, "3. reduce", ha="center", fontsize=9, color=AQUA, fontweight="bold")
    res = ["the: 3\nis: 3", "parcel: 2\nprice: 1", "here: 1\nbroken: 1\ngood: 1"]
    for i, t in enumerate(res):
        _box(ax, 7.45, ys[i], 1.5, 0.8 if i < 2 else 1.1, t, AQUA, size=7.8)
        _arrow(ax, (6.75, ys[i] + 0.4), (7.45, ys[i] + 0.4))
    ax.set_title("MapReduce: three phases; only the shuffle moves data between machines", fontsize=10)
    style.save(fig, "ch03-mapreduce.png")


def row_column():
    """Storage by rows and by columns."""
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.5))
    names = ["id", "channel", "amount"]
    data = [[1, "Website", 42.5], [2, "Shop", 18.0], [3, "Social", 63.2], [4, "Website", 27.9]]
    for ax in axes:
        ax.set_xlim(0, 10); ax.set_ylim(-0.7, 6.2); ax.axis("off"); ax.grid(False)
    ax = axes[0]
    ax.set_title("By rows (CSV, transactional databases)", fontsize=10)
    for j, n in enumerate(names):
        ax.text(1.0 + 2.6 * j + 1.1, 5.4, n, ha="center", fontsize=9, color=INK2, fontweight="bold")
    for i, row in enumerate(data):
        for j, v in enumerate(row):
            _box(ax, 1.0 + 2.6 * j, 4.2 - 1.05 * i, 2.2, 0.8, str(v), BLUE, size=8.5)
    ax.annotate("", xy=(9.2, 0.6), xytext=(9.2, 4.9), arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.4))
    ax.text(5.0, -0.45, "a whole row is read, column after column", ha="center", fontsize=8.5, color=ORANGE)
    ax = axes[1]
    ax.set_title("By columns (Parquet, analytical warehouses)", fontsize=10)
    colors = [BLUE, AQUA, VIOLET]
    for j, n in enumerate(names):
        ax.text(1.0 + 2.6 * j + 1.1, 5.4, n, ha="center", fontsize=9, color=INK2, fontweight="bold")
        for i, row in enumerate(data):
            _box(ax, 1.0 + 2.6 * j, 4.2 - 1.05 * i, 2.2, 0.8, str(row[j]), colors[j], size=8.5)
    ax.add_patch(plt.Rectangle((6.15, 0.35), 2.6, 4.9, fill=False, ec=ORANGE, lw=2, ls="--"))
    ax.text(5.0, -0.45, "only the requested column is read (here: amount)", ha="center", fontsize=8.5, color=ORANGE)
    style.save(fig, "ch03-row-column.png")


def spark_architecture():
    """Driver, resource manager and executors."""
    fig, ax = _blank((9.2, 4.6), (0, 9.2), (0, 4.6))
    _box(ax, 0.2, 1.7, 2.3, 1.6, "Driver program\n\nplan, DAG,\nscheduling", BLUE, size=8.5)
    _box(ax, 3.4, 3.65, 2.2, 0.7, "Resource manager", VIOLET, size=8.5)
    for i in range(3):
        y = 2.65 - 1.2 * i
        _box(ax, 6.2, y - 0.1, 2.8, 1.0, "", AQUA)
        ax.text(6.35, y + 0.7, f"Executor {i + 1}", fontsize=8.5, color=INK, fontweight="bold")
        for k in range(2):
            _box(ax, 6.35 + 1.25 * k, y, 1.15, 0.45, f"task {2 * i + k + 1}", ORANGE, size=7.6)
        _arrow(ax, (2.5, 2.5), (6.2, y + 0.35), color=MUTED, lw=0.9)
    _arrow(ax, (1.8, 3.3), (3.4, 3.95), color=VIOLET)
    _arrow(ax, (5.6, 3.95), (7.6, 3.6), color=VIOLET)
    ax.text(3.7, 3.1, "asks for\nexecutors", fontsize=7.8, color=VIOLET, ha="center")
    ax.text(3.75, 0.95, "tasks sent out,\nresults sent back", fontsize=7.8, color=INK2, ha="center")
    ax.set_title("Spark architecture: one driver, several executors, many tasks", fontsize=10)
    style.save(fig, "ch03-spark-architecture.png")


def windows():
    """Tumbling, sliding and session windows."""
    fig, axes = plt.subplots(3, 1, figsize=(9.0, 4.4), sharex=True)
    ev = [4, 11, 17, 26, 31, 34, 52, 58]
    titles = ["Tumbling windows of 20 s (each event falls in exactly one)", "Sliding windows of 20 s every 10 s (an event falls in two)", "Session windows (more than 12 s of silence)"]
    for ax, t in zip(axes, titles):
        ax.set_xlim(0, 62); ax.set_ylim(0, 1); ax.set_yticks([]); ax.grid(False)
        ax.set_title(t, fontsize=9, loc="left")
        ax.plot(ev, [0.16] * len(ev), "o", color=INK, ms=5)
    for k, d in enumerate(range(0, 60, 20)):
        axes[0].add_patch(plt.Rectangle((d + 0.3, 0.38), 19.4, 0.4, fc=[BLUE, AQUA, VIOLET][k] + "55", ec=[BLUE, AQUA, VIOLET][k]))
    for k, d in enumerate(range(-10, 60, 10)):
        axes[1].add_patch(plt.Rectangle((d + 0.3, 0.32 + 0.22 * (k % 2)), 19.4, 0.2, fc=[BLUE, ORANGE][k % 2] + "44", ec=[BLUE, ORANGE][k % 2]))
    for d0, d1 in [(4, 34 + 12), (52, 58 + 12)]:        # a session = from the first event to the last + the silence gap
        axes[2].add_patch(plt.Rectangle((d0, 0.38), min(d1, 62) - d0, 0.4, fc=AQUA + "55", ec=AQUA))
    axes[2].set_xlabel("event time (seconds)")
    fig.tight_layout()
    style.save(fig, "ch03-windows.png")


def amdahl():
    """Speedup from Amdahl's law for several parallel fractions."""
    n = np.arange(1, 65)
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    for p, c in [(0.5, RED), (0.9, ORANGE), (0.99, BLUE)]:
        s = 1 / ((1 - p) + p / n)
        ax.plot(n, s, color=c, lw=2)
        ax.plot([1, 64], [1 / (1 - p)] * 2, color=c, lw=0.8, ls=":")
        ax.text(64.5, s[-1], f"p = {p}\nceiling {1 / (1 - p):g}", color=c, fontsize=8.5, va="center")
    ax.plot(n, n, color=MUTED, lw=1, ls="--"); ax.text(9, 17, "ideal speedup", color=MUTED, fontsize=8.5, rotation=40)
    ax.set_xlim(1, 82); ax.set_ylim(0, 44)
    ax.set_xlabel("number of machines (or cores) n"); ax.set_ylabel("speedup S(n)")
    ax.set_title("Amdahl's law: the sequential part sets a ceiling")
    style.save(fig, "ch03-amdahl.png")


def skew(before, after, k_before, k_after):
    """Rows per partition before and after salting."""
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.4), sharey=True)
    for ax, v, c, t in [(axes[0], before, RED, f"Raw key: the largest partition = {k_before:.2f} × the mean"),
                        (axes[1], after, AQUA, f"Salted key: the largest partition = {k_after:.2f} × the mean")]:
        ax.bar(range(len(v)), np.asarray(v) / 1e3, color=c, width=0.7)
        ax.axhline(np.mean(v) / 1e3, color=INK2, lw=1, ls="--")
        ax.set_xlabel("partition number"); ax.set_title(t, fontsize=9)
        ax.grid(axis="x", visible=False); ax.set_xticks(range(len(v)))
    axes[0].set_ylabel("rows (thousands)")
    axes[0].text(len(before) - 0.5, np.mean(before) / 1e3, "mean", ha="right", va="bottom", fontsize=8, color=INK2)
    fig.tight_layout()
    style.save(fig, "ch03-skew.png")


if __name__ == "__main__":
    for f in sys.argv[1:] or ["mapreduce", "row_column", "spark_architecture", "windows", "amdahl"]:
        globals()[f]()
