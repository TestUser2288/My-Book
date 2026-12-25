"""Chapter 2 figures. Run: python build/fig_ch02.py [name ...]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from style import *  # noqa

setup()


def discrete_distributions():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={"wspace": 0.3})
    ax = axes[0]
    k = np.arange(0, 13)
    ax.bar(k, stats.binom(20, 0.2).pmf(k), color=BLUE, width=0.7)
    ax.set_title("Binomial(20, 0.2): buyers among 20 visitors")
    ax.set_xlabel("number of buyers k")
    ax.set_ylabel("P(X = k)")
    ax.annotate("most likely:\n4 buyers (21.8%)", xy=(4, 0.218), xytext=(7, 0.19),
                color=INK2, fontsize=9, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax = axes[1]
    k = np.arange(0, 13)
    ax.bar(k, stats.poisson(3).pmf(k), color=ORANGE, width=0.7)
    ax.set_title("Poisson(3): orders in one hour")
    ax.set_xlabel("number of orders k")
    ax.set_ylabel("P(X = k)")
    save(fig, "ch02-discrete-distributions.png")


def continuous_distributions():
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.4), gridspec_kw={"wspace": 0.4})
    ax = axes[0]
    xs = np.linspace(-1, 11, 400)
    ax.plot(xs, stats.uniform(0, 10).pdf(xs), color=BLUE)
    ax.fill_between(xs, stats.uniform(0, 10).pdf(xs), color=BLUE, alpha=0.15)
    ax.set_title("Uniform on [0, 10]")
    ax.set_ylim(0, 0.3)
    ax.set_xlabel("x")
    ax.set_ylabel("density")
    ax = axes[1]
    xe = np.linspace(0, 10, 400)
    ax.plot(xe, stats.expon(scale=2).pdf(xe), color=ORANGE)
    ax.fill_between(xe, stats.expon(scale=2).pdf(xe), color=ORANGE, alpha=0.15)
    ax.set_title("Exponential (λ = 0.5)")
    ax.set_xlabel("waiting time (min)")
    ax = axes[2]
    xn = np.linspace(60, 180, 400)
    ax.plot(xn, stats.norm(120, 15).pdf(xn), color=AQUA)
    ax.fill_between(xn, stats.norm(120, 15).pdf(xn), color=AQUA, alpha=0.15)
    ax.set_title("Normal (μ = 120, σ = 15)")
    ax.set_xlabel("daily sales")
    save(fig, "ch02-continuous-distributions.png")


def normal_areas():
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    x = np.linspace(60, 180, 600)
    d = stats.norm(120, 15)
    ax.plot(x, d.pdf(x), color=INK2, lw=1.6)
    m = (x >= 105) & (x <= 135)
    ax.fill_between(x[m], d.pdf(x[m]), color=BLUE, alpha=0.35)
    t = x >= 150
    ax.fill_between(x[t], d.pdf(x[t]), color=ORANGE, alpha=0.7)
    ax.text(120, 0.012, "68.3%\n(μ ± σ)", ha="center", color=INK, fontsize=10)
    ax.annotate("P(X > 150) ≈ 2.3%", xy=(155, 0.0012), xytext=(150, 0.014), color=INK2,
                fontsize=10, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.set_xlabel("daily sales")
    ax.set_ylabel("density")
    ax.set_xticks([75, 90, 105, 120, 135, 150, 165])
    save(fig, "ch02-normal-areas.png")


def correlations():
    rng = np.random.default_rng(5)
    n = 250
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.0), gridspec_kw={"wspace": 0.25})
    def corr(rho):
        z = rng.normal(size=(n, 2))
        return z[:, 0], rho * z[:, 0] + np.sqrt(1 - rho**2) * z[:, 1]
    # the third draw is not plotted: it keeps the random sequence identical to the French figure
    strong, medium, _, negative = corr(0.9), corr(0.5), corr(0.0), corr(-0.9)
    x = rng.uniform(-2, 2, n)
    parabola = (x, x**2 + rng.normal(0, 0.15, n))
    for ax, (a, b), note in zip(axes, [strong, medium, negative, parabola], ["", "", "", " (U-shaped)"]):
        ax.scatter(a, b, s=9, color=BLUE, alpha=0.7, linewidths=0)
        ax.set_xticks([]); ax.set_yticks([])
        ax.grid(False)
        ax.set_title(f"measured ρ = {np.corrcoef(a, b)[0, 1]:+.2f}{note}", fontsize=10)
    save(fig, "ch02-correlations.png")


def lln():
    rng = np.random.default_rng(12)
    n = 5000
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.6), gridspec_kw={"wspace": 0.25})
    ax = axes[0]
    k = np.arange(1, n + 1)
    for c in [BLUE, ORANGE, AQUA, VIOLET]:
        x = rng.random(n) < 0.205
        ax.plot(k, np.cumsum(x) / k, color=c, lw=1.2, alpha=0.9)
    ax.axhline(0.205, color=INK2, lw=1, ls="--")
    ax.text(n * 0.98, 0.08, "dashed line: true value 0.205", ha="right", color=INK2, fontsize=9)
    ax.set_xscale("log")
    ax.set_ylim(0, 0.6)
    ax.set_xlabel("number of visitors observed (log scale)")
    ax.set_ylabel("proportion of buyers")
    ax.set_title("Law of large numbers: 4 experiments")
    ax = axes[1]
    for c in [BLUE, ORANGE, AQUA]:
        x = rng.standard_cauchy(n)
        ax.plot(k, np.cumsum(x) / k, color=c, lw=1.2)
    ax.set_xscale("log")
    ax.set_ylim(-12, 12)
    ax.set_xlabel("number of observations (log scale)")
    ax.set_ylabel("running mean")
    ax.set_title("When it fails: the Cauchy distribution")
    save(fig, "ch02-lln.png")


def clt():
    rng = np.random.default_rng(4)
    fig, axes = plt.subplots(1, 4, figsize=(12.5, 3.0), gridspec_kw={"wspace": 0.18}, sharey=False)
    for ax, n in zip(axes, (1, 2, 10, 50)):
        m = rng.exponential(1.0, size=(20000, n)).mean(axis=1)
        ax.hist(m, bins=45, density=True, color=BLUE, alpha=0.55, edgecolor="none")
        xs = np.linspace(max(0, m.min()), m.max(), 300)
        ax.plot(xs, stats.norm(1, 1 / np.sqrt(n)).pdf(xs), color=ORANGE, lw=1.8)
        ax.set_title(f"mean of n = {n}")
        ax.set_yticks([])
        ax.grid(False)
    save(fig, "ch02-clt.png")


if __name__ == "__main__":
    names = sys.argv[1:] or [n for n, f in list(globals().items()) if callable(f) and f.__module__ == "__main__" and n not in ("setup", "save")]
    for n in names:
        globals()[n]()
