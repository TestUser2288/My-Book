"""Figures for section 4.8 (complexity). Usage: python build/fig_ch04c.py [name ...]"""
import os
import sys
from timeit import repeat

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib.pyplot as plt
import numpy as np
from style import *  # noqa

setup()


def timing(f, number):
    return min(repeat(f, number=number, repeat=5)) / number


def complexity():
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.9), gridspec_kw={"wspace": 0.32})

    # (a) theoretical growth
    ax = axes[0]
    n = np.linspace(1, 30, 300)
    curves = [("log n", np.log2(n), AQUA), ("n", n, BLUE),
              ("n log n", n * np.log2(n), VIOLET), ("n²", n**2, ORANGE),
              ("2ⁿ", 2.0**n, RED)]
    for name, y, c in curves:
        ax.plot(n, y, color=c, lw=1.8)
    ax.set_yscale("log")
    ax.set_ylim(0.8, 3e9)
    ax.set_xlim(1, 33)
    # direct labels (to the right of the curves, shifted to avoid collisions)
    pos = {"log n": 1.6, "n": 38, "n log n": 150, "n²": 1500, "2ⁿ": 1e9}
    for name, y, c in curves:
        ax.text(30.6, pos[name], name, color=c, va="center", fontsize=10)
    ax.set_title("(a) Operations by size n (logarithmic vertical axis)")
    ax.set_xlabel("data size n")
    ax.set_ylabel("number of operations")

    # (b) measurement: list versus set
    ax = axes[1]
    sizes = [1_000, 3_000, 10_000, 30_000, 100_000, 300_000]
    t_list, t_set = [], []
    for size in sizes:
        as_list = list(range(size))
        as_set = set(as_list)
        t_list.append(timing(lambda: -1 in as_list, 100))
        t_set.append(timing(lambda: -1 in as_set, 100_000))
    ax.loglog(sizes, np.array(t_list) * 1e6, color=ORANGE, marker="o", ms=4)
    ax.loglog(sizes, np.array(t_set) * 1e6, color=BLUE, marker="o", ms=4)
    ax.set_xlim(7e2, 1.2e6)
    ax.text(sizes[-1] * 1.25, t_list[-1] * 1e6, "list\n(linear)", color=ORANGE, va="center", fontsize=10)
    ax.text(sizes[-1] * 1.25, t_set[-1] * 1e6, "set\n(constant)", color=BLUE, va="center", fontsize=10)
    ax.set_title("(b) Measured time: searching for an absent element")
    ax.set_xlabel("size n")
    ax.set_ylabel("microseconds (log-log scales)")
    save(fig, "ch04-complexity.png")


if __name__ == "__main__":
    names = sys.argv[1:] or [n for n, f in list(globals().items()) if callable(f) and f.__module__ == "__main__" and n not in ("setup", "save", "timing")]
    for n in names:
        globals()[n]()
