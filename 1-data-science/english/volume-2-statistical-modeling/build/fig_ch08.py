"""Chapter 8 figures produced by a script (palette from build/style.py).
Usage: python3 build/fig_ch08.py [cube] [rsm]      (no argument: everything)
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cube():
    """Cube of the 8 means of the replicated 2^3 design (A: packaging, B: price, C: reminder)."""
    style.setup()
    f3 = pd.read_csv(os.path.join(ROOT, "data", "ch08-factorial-2p3.csv"))
    m = f3.groupby(["A", "B", "C"])["orders"].mean()
    fig, ax = plt.subplots(figsize=(6.6, 5.2))
    ax.set_axis_off()
    dx, dy = 0.9, 0.7                                   # oblique offset for factor C

    def pos(a, b, c):
        return (a + dx * (c + 1) / 2 * 1.0, b + dy * (c + 1) / 2 * 1.0)

    # edges
    for a in (-1, 1):
        for b in (-1, 1):
            ax.plot(*zip(pos(a, b, -1), pos(a, b, 1)), color=style.AXIS, lw=1.2, zorder=1)
    for c in (-1, 1):
        for a, b, a2, b2 in [(-1, -1, 1, -1), (-1, 1, 1, 1), (-1, -1, -1, 1), (1, -1, 1, 1)]:
            ax.plot(*zip(pos(a, b, c), pos(a2, b2, c)), color=style.AXIS, lw=1.2, zorder=1)
    vmin, vmax = m.min(), m.max()
    for (a, b, c), val in m.items():
        x, y = pos(a, b, c)
        t = (val - vmin) / (vmax - vmin)
        ax.scatter([x], [y], s=1900, color=style.SEQ(0.15 + 0.8 * t), zorder=3, edgecolor="white", linewidth=1.5)
        ax.text(x, y, f"{val:.1f}", ha="center", va="center", fontsize=11, zorder=4,
                color="white" if t > 0.45 else style.INK, fontweight="bold")
    # factor labels
    ax.annotate("", xy=(1.55, -1.55), xytext=(-1.0, -1.55), arrowprops=dict(arrowstyle="->", color=style.INK2))
    ax.text(0.3, -1.85, "A: packaging  standard (−) → gift (+)", ha="center", color=style.INK2, fontsize=9)
    ax.annotate("", xy=(-1.75, 1.15), xytext=(-1.75, -1.0), arrowprops=dict(arrowstyle="->", color=style.INK2))
    ax.text(-1.95, 0.1, "B: price  regular (−) → promotion (+)", rotation=90, va="center", ha="right", color=style.INK2, fontsize=9)
    ax.annotate("", xy=(3.0, -0.62), xytext=(2.45, -1.04), arrowprops=dict(arrowstyle="->", color=style.INK2))
    ax.text(2.45, -1.35, "C: reminder\nemail (−) → social\nmedia (+)", ha="left", va="top", color=style.INK2, fontsize=9)
    ax.set_xlim(-2.6, 4.2)
    ax.set_ylim(-2.1, 2.4)
    ax.set_title("Mean weekly orders at the 8 corners of the 2³ design", color=style.INK, pad=10)
    style.save(fig, "ch08-cube-2p3.png")


def rsm():
    """Response surface of the kiln setting: contour lines, central composite design, optimum."""
    style.setup()
    import statsmodels.formula.api as smf
    d = pd.read_csv(os.path.join(ROOT, "data", "ch08-ccd-firing.csv"))
    mod = smf.ols("success ~ x1 + x2 + I(x1**2) + I(x2**2) + x1:x2", d).fit()
    p = mod.params
    b = np.array([p["x1"], p["x2"]])
    B = np.array([[p["I(x1 ** 2)"], p["x1:x2"] / 2], [p["x1:x2"] / 2, p["I(x2 ** 2)"]]])
    xs = -0.5 * np.linalg.solve(B, b)
    g1, g2 = np.meshgrid(np.linspace(-1.8, 1.8, 200), np.linspace(-1.8, 1.8, 200))
    z = p["Intercept"] + p["x1"] * g1 + p["x2"] * g2 + p["I(x1 ** 2)"] * g1**2 + p["I(x2 ** 2)"] * g2**2 + p["x1:x2"] * g1 * g2
    fig, ax = plt.subplots(figsize=(6.4, 5.2))
    cs = ax.contourf(g1, g2, z, levels=np.arange(60, 90, 2.5), cmap=style.SEQ, alpha=0.9)
    lines = ax.contour(g1, g2, z, levels=np.arange(65, 85, 5), colors="white", linewidths=0.8)
    ax.clabel(lines, fmt="%d", fontsize=8)
    cen = d[(d.x1 == 0) & (d.x2 == 0)]
    fact = d[(d.x1.abs() == 1) & (d.x2.abs() == 1)]
    axial = d[(d.x1.abs() > 1.2) | (d.x2.abs() > 1.2)]
    ax.scatter(fact.x1, fact.x2, s=45, color=style.ORANGE, zorder=4, label="factorial points (4)")
    ax.scatter(axial.x1, axial.x2, s=45, marker="s", color=style.VIOLET, zorder=4, label="axial points (4)")
    ax.scatter(cen.x1, cen.x2, s=45, marker="D", color="white", edgecolor=style.INK, zorder=4, label="center (5 replicates)")
    ax.scatter([xs[0]], [xs[1]], s=140, marker="*", color=style.RED, edgecolor="white", zorder=5, label="estimated optimum")
    ax.set_xlabel("x₁: coded temperature (1000 °C + 40 °C × x₁)")
    ax.set_ylabel("x₂: coded duration (6 h + 1 h × x₂)")
    ax.set_title("Fitted surface of the rate of defect-free pieces (%)")
    ax.grid(False)
    ax.set_xlim(-1.8, 1.8)
    ax.set_ylim(-1.8, 1.8)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, fontsize=8)
    fig.colorbar(cs, ax=ax, label="% of defect-free pieces", shrink=0.85)
    style.save(fig, "ch08-rsm-contours.png")


if __name__ == "__main__":
    targets = sys.argv[1:] or ["cube", "rsm"]
    if "cube" in targets:
        cube()
    if "rsm" in targets:
        rsm()
