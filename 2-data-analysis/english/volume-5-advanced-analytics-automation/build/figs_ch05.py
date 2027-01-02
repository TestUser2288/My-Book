"""Figures of Chapter 5 (Volume V): drawn diagrams and charts of results. Shared style: build/style.py."""
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from style import AQUA, BLUE, INK, INK2, MUTED, ORANGE, RED, VIOLET, save, setup  # noqa: E402

LIGHT = {BLUE: "#e8f1fc", ORANGE: "#fdeee7", AQUA: "#e3f6ee", VIOLET: "#ebe8f6", RED: "#fbe6e6", MUTED: "#efeeea"}


def box(ax, x, y, w, h, title, sub="", color=BLUE, size=9.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=LIGHT[color], ec=color, lw=1.4))
    ax.text(x + w / 2, y + h * (0.72 if "\n" in sub else 0.64 if sub else 0.5), title, ha="center", va="center", fontsize=size, color=INK, weight="bold")
    if sub:
        ax.text(x + w / 2, y + h * (0.32 if "\n" in sub else 0.28), sub, ha="center", va="center", fontsize=size - 1.8, color=INK2)


def arrow(ax, x0, y0, x1, y1, color=INK2, style="-|>", lw=1.4, rad=0.0, ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=12, color=color, lw=lw, connectionstyle=f"arc3,rad={rad}", linestyle=ls))


def fig_harness(name="ch05-harness.png"):
    setup()
    fig, ax = plt.subplots(figsize=(11.6, 4.6))
    ax.set_xlim(0, 11.8)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    box(ax, 0.1, 3.0, 1.9, 1.0, "Question", '"2024 revenue\nby channel?"', MUTED, 9.5)
    box(ax, 2.35, 3.0, 2.2, 1.0, "Prompt", "schema, rules, examples", VIOLET, 9.5)
    box(ax, 4.9, 3.0, 1.9, 1.0, "Model", "black box, not reliable", ORANGE, 9.5)
    ax.text(7.05, 4.25, "everything from here on is ordinary code", fontsize=9, color=BLUE, style="italic")
    box(ax, 7.05, 3.0, 2.1, 1.0, "1. Validation", "SELECT only, known\ntables and columns", BLUE, 9.5)
    box(ax, 9.45, 3.0, 2.2, 1.0, "2. Bounded execution", "read-only,\nlimits on rows and time", BLUE, 9.5)
    for x0, x1 in ((2.0, 2.35), (4.55, 4.9), (6.8, 7.05), (9.15, 9.45)):
        arrow(ax, x0, 3.5, x1, 3.5)
    box(ax, 7.05, 0.9, 2.1, 1.1, "3. Check", "reference or\nhuman review", BLUE, 9.5)
    box(ax, 9.45, 0.9, 2.2, 1.1, "Result", "+ log of the attempt", AQUA, 9.5)
    arrow(ax, 10.5, 3.0, 8.6, 2.0)
    arrow(ax, 9.15, 1.45, 9.45, 1.45)
    box(ax, 2.7, 0.9, 3.5, 1.1, "Error message", "syntax, unknown column,\nexecution error", RED, 9.5)
    arrow(ax, 7.8, 3.0, 6.2, 1.7, color=RED, rad=-0.1)
    arrow(ax, 3.9, 2.0, 3.5, 3.0, color=RED, rad=0.1, ls="--")
    ax.text(0.1, 2.3, "3 attempts at most,\nthen we stop and\na person takes over", fontsize=8.8, color=RED, va="top")
    ax.text(0.1, 0.25, "A refused query is not a failure of the system: it is the system doing its job.", fontsize=9, color=INK2)
    save(fig, name)


def fig_prompt(name="ch05-prompt-anatomy.png"):
    setup()
    fig, ax = plt.subplots(figsize=(10.4, 3.6))
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 3.6)
    ax.axis("off")
    layers = [("Role\nand task", '"Write ONE\nSELECT query\nin the DuckDB\ndialect"', VIOLET), ("Context", "who reads it,\nfor what use,\nwhich period", MUTED),
              ("Schema", "tables, columns,\ntypes,\ndescriptions,\nsample values", BLUE), ("Business\nrules", 'definition of\nrevenue, "60 names\nfor 120 products"', AQUA),
              ("Examples", "2 or 3 pairs\nquestion\n→ query", ORANGE), ("Output\nformat", '"one query,\nnothing else"', RED)]
    w = 1.58
    for i, (t, s_, c) in enumerate(layers):
        ax.add_patch(FancyBboxPatch((0.1 + i * 1.7, 1.0), w, 1.95, boxstyle="round,pad=0.02,rounding_size=0.12", fc=LIGHT[c], ec=c, lw=1.4))
        ax.text(0.1 + i * 1.7 + w / 2, 2.62, t, ha="center", va="center", fontsize=9.5, color=INK, weight="bold")
        ax.text(0.1 + i * 1.7 + w / 2, 1.72, s_, ha="center", va="center", fontsize=8.2, color=INK2, linespacing=1.3)
    ax.text(5.2, 3.3, "A prompt is a document: it holds what a new colleague would need to know to get the answer right", ha="center", fontsize=10, color=INK)
    ax.annotate("", xy=(10.2, 0.8), xytext=(0.1, 0.8), arrowprops=dict(arrowstyle="-|>", color=INK2))
    ax.text(5.2, 0.4, "more useful context = better answers, but more tokens to pay for, and a limited window", ha="center", fontsize=9, color=INK2)
    save(fig, name)


def fig_temperature(logits, name="ch05-temperature.png"):
    """Probabilities of the next token for three temperatures, from the real (recorded) scores of the small model."""
    setup()
    tokens = [j.replace("\n", "⏎") for j in logits["tokens"]][:8]
    s = np.array(logits["scores"][:8])
    fig, axes = plt.subplots(1, 3, figsize=(10.6, 3.5), sharey=True)
    for ax, T, c in zip(axes, (0.3, 1.0, 2.0), (BLUE, VIOLET, ORANGE)):
        p = np.exp((s - s.max()) / T)
        p = p / p.sum()
        ax.barh(range(len(p))[::-1], p * 100, color=c, height=0.65)
        ax.set_yticks(range(len(p))[::-1])
        ax.set_yticklabels([f'"{j.strip() or j}"' for j in tokens], fontsize=9)
        ax.set_title(f"temperature {T}", fontsize=10, loc="left")
        for yi, v in zip(range(len(p))[::-1], p * 100):
            ax.text(v + 1, yi, f"{v:.0f}", va="center", fontsize=8.5, color=INK2)
        ax.set_xlim(0, 105)
        ax.grid(False)
    fig.subplots_adjust(bottom=0.2)
    fig.supxlabel("probability of the next token (%, among the 8 most likely; same scale on all three charts)", fontsize=9, color=INK2)
    save(fig, name)


def fig_tokens(rows, name="ch05-tokens.png"):
    """rows: list of (label, number of tokens); logarithmic scale."""
    setup()
    fig, ax = plt.subplots(figsize=(10.2, 3.5))
    lab = [l for l, _ in rows][::-1]
    val = [v for _, v in rows][::-1]
    cols = [BLUE if v < 8000 else (ORANGE if v < 200000 else RED) for v in val]
    ax.barh(lab, val, color=cols, height=0.6)
    ax.set_xscale("log")
    ax.axvline(8000, color=MUTED, lw=1, ls="--")
    ax.text(8000 * 1.1, len(lab) - 0.45, "order of magnitude of a modest\ncontext window (8,000 tokens)", fontsize=8.5, color=INK2, va="top")
    for y, v in enumerate(val):
        ax.text(v * 1.12, y, f"{v:,.0f} tokens", va="center", fontsize=9, color=INK)
    ax.set_xlim(20, 4e8)
    ax.set_xlabel("tokens (logarithmic scale)")
    ax.grid(False)
    save(fig, name)


def fig_statuses(tab, name="ch05-statuses.png"):
    """tab: DataFrame indexed by the source, columns = statuses (counts)."""
    setup()
    order = ["correct", "ran but wrong", "execution error", "refused"]
    colors = {"correct": AQUA, "ran but wrong": RED, "execution error": ORANGE, "refused": BLUE}
    tab = tab.reindex(columns=order, fill_value=0)
    fig, ax = plt.subplots(figsize=(10.4, 0.75 * len(tab) + 1.9))
    left = np.zeros(len(tab))
    for st in order:
        v = tab[st].to_numpy()
        ax.barh(range(len(tab))[::-1], v, left=left, color=colors[st], height=0.55, label=st)
        for y, (g, x) in enumerate(zip(left, v)):
            if x > 0:
                ax.text(g + x / 2, len(tab) - 1 - y, str(int(x)), ha="center", va="center", color="white", fontsize=10, weight="bold")
        left = left + v
    ax.set_yticks(range(len(tab))[::-1])
    ax.set_yticklabels(tab.index, fontsize=9.5)
    ax.set_xlabel("number of questions (out of 20)")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.12), fontsize=9)
    ax.set_xticks(range(0, 21, 4))
    ax.grid(False)
    save(fig, name)


def fig_synth(real, sets, name="ch05-synthetic.png"):
    """Compares the real data and the synthetic datasets: amounts, unit prices, seasonality."""
    setup()
    fig, axes = plt.subplots(1, 3, figsize=(10.8, 3.6))
    ax = axes[0]
    bins = np.linspace(0, 400, 41)
    ax.hist(real["amount"].clip(upper=400), bins=bins, density=True, color=MUTED, alpha=0.55, label="real")
    for (name_j, df), c in zip(sets.items(), (BLUE, ORANGE)):
        ax.hist(df["amount"].clip(upper=400), bins=bins, density=True, histtype="step", color=c, lw=1.8, label=name_j)
    ax.set_title("amount of a line ($, capped at 400)", fontsize=10, loc="left")
    ax.legend(fontsize=8)
    ax.set_yticks([])
    ax = axes[1]
    pr = real["unit_price"].round(2)
    ax.hist(pr, bins=np.linspace(0, 150, 61), density=True, color=MUTED, alpha=0.55)
    for (name_j, df), c in zip(sets.items(), (BLUE, ORANGE)):
        ax.hist(df["unit_price"], bins=np.linspace(0, 150, 61), density=True, histtype="step", color=c, lw=1.8)
    ax.set_title("unit price ($)", fontsize=10, loc="left")
    ax.set_yticks([])
    ax = axes[2]
    m = np.arange(1, 13)
    ax.plot(m, [100 * (real.drop_duplicates("order_id")["order_date"].dt.month == k).mean() for k in m], color=MUTED, lw=3, label="real")
    for (name_j, df), c in zip(sets.items(), (BLUE, ORANGE)):
        ax.plot(m, [100 * (df.drop_duplicates("order_id")["order_date"].dt.month == k).mean() for k in m], color=c, lw=1.8, marker="o", ms=3)
    ax.set_xticks(m)
    ax.set_title("share of orders by month (%)", fontsize=10, loc="left")
    ax.set_ylim(0, None)
    save(fig, name)
