"""Figures of Chapter 3 (shared style build/style.py). Each function writes a PNG into figures/."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle  # noqa: E402
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK, INK2, MUTED, GRID, AXIS, SURFACE, setup, save as _save  # noqa: E402

setup()


def _number_axes(fig):
    """Comma for thousands and no trailing zeros on the numeric axes (dates and fixed labels are left alone)."""
    from matplotlib.ticker import ScalarFormatter, FuncFormatter
    def f(v, _):
        if abs(v - round(v)) < 1e-9:
            t = f"{int(round(v)):,}"
        else:
            t = f"{v:.2f}".rstrip("0").rstrip(".")
        return t.replace("-", "\u2212")
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            if isinstance(axis.get_major_formatter(), ScalarFormatter):
                axis.set_major_formatter(FuncFormatter(f))


def save(fig, name):  # noqa: F811
    _number_axes(fig)
    _save(fig, name)


def num(x, n=0):
    return f"{x:,.{n}f}"


MONTHS = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]


def _month_axis(ax, step=2, year=True):
    import matplotlib.dates as mdates
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=range(1, 13, step)))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: MONTHS[mdates.num2date(v).month - 1] + (f"\n{mdates.num2date(v).year}" if (mdates.num2date(v).month == 1 or not year) else "")))


def _box(ax, x, y, w, h, title, text, color, txt_col="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015", fc=color, ec="none"))
    ax.text(x + w / 2, y + h - 0.07, title, ha="center", va="top", fontsize=11.5, color=txt_col, fontweight="bold")
    ax.text(x + w / 2, y + h - 0.2, text, ha="center", va="top", fontsize=9, color=txt_col, linespacing=1.35)


def fig_four_questions():
    fig, ax = plt.subplots(figsize=(10.4, 3.7))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    items = [("Descriptive", "What happened?", "\"963 orders\nin January 2025\"", BLUE),
             ("Diagnostic", "Why?", "\"the promotion adds\nabout 19% to orders\"", "#256abf"),
             ("Predictive", "What will happen?", "\"about 1,014 orders\nin January 2026\"", VIOLET),
             ("Prescriptive", "What should we do?", "\"contact these customers,\nnot those\"", "#c4430f")]
    w, gap = 0.21, 0.045
    for i, (t, q, ex, c) in enumerate(items):
        x = 0.01 + i * (w + gap)
        _box(ax, x, 0.30, w, 0.62, t, f"{q}\n\n{ex}", c)
        if i < 3:
            ax.add_patch(FancyArrowPatch((x + w + 0.004, 0.61), (x + w + gap - 0.004, 0.61), arrowstyle="-|>", mutation_scale=14, color=INK2, lw=1.4))
    ax.annotate("", xy=(0.99, 0.15), xytext=(0.01, 0.15), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.2))
    ax.text(0.01, 0.06, "the past, known", fontsize=9, color=MUTED, ha="left")
    ax.text(0.99, 0.06, "the action, to be decided", fontsize=9, color=MUTED, ha="right")
    ax.text(0.5, 0.06, "more assumptions, more possible value, more risk", fontsize=9, color=MUTED, ha="center")
    ax.set_title("A predictive model answers the third question, not the fourth", loc="left", fontsize=11)
    save(fig, "ch03-four-questions.png")


def fig_baselines(R, M):
    r = R[R["h"] == 1].copy()
    r["date"] = pd.PeriodIndex(r["target"], freq="M").to_timestamp()
    fig, ax = plt.subplots(figsize=(10.2, 4.4))
    ax.plot(r["date"], r["actual"], color=INK, lw=2.4, marker="o", ms=4)
    series = [("naive (previous month)", RED, "--"), ("seasonal × growth", ORANGE, "-"), ("Poisson regression", BLUE, "-")]
    for name, c, ls in series:
        ax.plot(r["date"], r[name], color=c, lw=1.6, ls=ls)
    last = r.iloc[-1]
    ax.text(last["date"] + pd.Timedelta(days=12), last["actual"], "actual", color=INK, va="center", fontsize=9.5, fontweight="bold")
    ax.text(last["date"] + pd.Timedelta(days=12), r.iloc[-1]["Poisson regression"] - 55, "Poisson", color=BLUE, va="center", fontsize=9.5)
    ax.text(r["date"].iloc[0] + pd.Timedelta(days=40), 1480, "naive: it copies\nthe month before", color=RED, fontsize=9.5, ha="left")
    ax.annotate("seasonal × growth", xy=(r["date"].iloc[7], r["seasonal × growth"].iloc[7]), xytext=(r["date"].iloc[5], 620), color=ORANGE, fontsize=9.5, ha="center", arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.8))
    _month_axis(ax, 2)
    ax.set_xlim(r["date"].iloc[0] - pd.Timedelta(days=15), last["date"] + pd.Timedelta(days=75))
    ax.set_ylim(550, 1950)
    ax.set_ylabel("orders per month")
    ax.set_title("Forecast one month ahead, the orders of 2025 are tracked well by a model that knows the calendar", loc="left", fontsize=10.5)
    save(fig, "ch03-baselines.png")


def fig_january(d, f_promo, f_without, low, high):
    M = d["M"]
    x = M.index.to_timestamp()
    fig, ax = plt.subplots(figsize=(10.2, 4.3))
    ax.plot(x, M.values, color=INK, lw=2, marker="o", ms=3.5)
    t = pd.Timestamp("2026-01-01")
    ax.errorbar([t], [f_promo], yerr=[[f_promo - low], [high - f_promo]], color=VIOLET, capsize=5, lw=2, marker="o", ms=7, zorder=5)
    ax.plot([t], [f_without], marker="D", color=ORANGE, ms=7, ls="none")
    ax.plot([x[-1], t], [M.values[-1], f_promo], color=VIOLET, lw=1.2, ls=":")
    ax.text(t + pd.Timedelta(days=20), f_promo, f"{num(f_promo)} with the sales,\nrange {num(low)} to {num(high)}", color=VIOLET, va="center", fontsize=9.5)
    ax.text(t + pd.Timedelta(days=20), f_without - 25, f"{num(f_without)} without the sales", color=ORANGE, va="center", fontsize=9.5)
    ax.annotate("January 2025: 963", xy=(pd.Timestamp("2025-01-01"), M.loc["2025-01"]), xytext=(pd.Timestamp("2024-08-01"), 540), color=INK2, fontsize=9, arrowprops=dict(arrowstyle="-", color=MUTED))
    _month_axis(ax, 3)
    ax.set_xlim(x[0] - pd.Timedelta(days=20), t + pd.Timedelta(days=280))
    ax.set_ylim(450, 1950)
    ax.set_ylabel("orders per month")
    ax.set_title("January 2026: about 1,000 orders, and the decision on the winter sales weighs about a hundred", loc="left", fontsize=10.5)
    save(fig, "ch03-january-2026.png")


def fig_calendar():
    fig, ax = plt.subplots(figsize=(10.4, 3.5))
    ax.set_xlim(2023.0, 2026.1); ax.set_ylim(0, 3.4); ax.axis("off")
    def row(y, cutoff, label, col_c):
        ax.add_patch(Rectangle((cutoff - 1, y), 1, 0.55, fc="#cde2fb", ec="none"))
        ax.add_patch(Rectangle((cutoff, y), 0.25, 0.55, fc=col_c, ec="none"))
        ax.plot([cutoff, cutoff], [y - 0.1, y + 0.65], color=INK, lw=2)
        ax.text(cutoff - 0.5, y + 0.275, "features: the previous\n12 months", ha="center", va="center", fontsize=8.8, color=INK)
        ax.text(cutoff + 0.125, y + 0.275, "90 d", ha="center", va="center", fontsize=8.8, color="white", fontweight="bold")
        ax.text(cutoff, y + 0.78, label, ha="center", fontsize=9.3, color=INK, fontweight="bold")
    row(2.0, 2024.5, "cutoff of June 30, 2024: TRAINING", BLUE)
    row(0.75, 2025.5, "cutoff of June 30, 2025: TEST", ORANGE)
    ax.text(2023.05, 3.2, "A model may only know what existed at the cutoff date", fontsize=10.5, color=INK, fontweight="bold")
    ax.annotate("at the test cutoff, these 90 days are in the past:\nthe training labels are known", xy=(2024.63, 1.97), xytext=(2023.05, 1.3), fontsize=8.8, color=INK2, va="center",
                arrowprops=dict(arrowstyle="->", color=MUTED, relpos=(0.95, 0.75)))
    for a in range(2023, 2027):
        ax.plot([a, a], [0.2, 0.3], color=AXIS); ax.text(a, 0.05, str(a), ha="center", fontsize=8.5, color=MUTED)
    ax.plot([2023, 2026], [0.3, 0.3], color=AXIS, lw=1)
    save(fig, "ch03-cutoff-calendar.png")


FEATURE_NAMES = {"orders_12m": "orders over 12 months", "orders_3m": "orders over 3 months", "recency": "days since the last order", "order_rate": "orders per month\nsince the first order",
                 "n_categories": "categories bought", "amount_12m": "amount over 12 months ($)", "avg_order": "average order value ($)", "website_share": "share of orders on the website",
                 "return_rate": "return rate", "loyalty_card": "loyalty card"}


def fig_tree(tree, names):
    t = tree.tree_
    leaves = []
    def order(n):
        if t.children_left[n] == -1:
            leaves.append(n)
        else:
            order(t.children_left[n]); order(t.children_right[n])
    order(0)
    pos = {}
    def place(n, depth):
        if t.children_left[n] == -1:
            pos[n] = (leaves.index(n), -depth)
        else:
            l, r = t.children_left[n], t.children_right[n]
            place(l, depth + 1); place(r, depth + 1)
            pos[n] = ((pos[l][0] + pos[r][0]) / 2, -depth)
    place(0, 0)
    n_leaves = len(leaves)
    fig, ax = plt.subplots(figsize=(12.4, 5.0))
    ax.set_xlim(-0.6, n_leaves - 0.4); ax.set_ylim(-3.6, 0.5); ax.axis("off")
    n_tot = t.n_node_samples[0]
    for n, (x, y) in pos.items():
        share = t.value[n][0] / t.value[n][0].sum()
        if t.children_left[n] != -1:
            for c, lab in [(t.children_left[n], "yes"), (t.children_right[n], "no")]:
                xc, yc = pos[c]
                ax.plot([x, xc], [y - 0.16, yc + 0.2], color=AXIS, lw=1.2, zorder=1)
                ax.text((x + xc) / 2 + (-0.08 if lab == "yes" else 0.08), (y + yc) / 2 + 0.08, lab, fontsize=8.5, color=MUTED, ha="right" if lab == "yes" else "left")
            name = names[t.feature[n]]
            txt = f"{FEATURE_NAMES.get(name, name)}\n≤ {t.threshold[n]:.1f}?"
            ax.text(x, y, txt, ha="center", va="center", fontsize=8.6, color=INK, bbox=dict(boxstyle="round,pad=0.35", fc="#e8f0fb", ec=AXIS), zorder=3)
        else:
            col = BLUE if share[1] >= 0.5 else MUTED
            txt = f"{round(100 * t.n_node_samples[n] / n_tot)}% of customers\n{round(100 * share[1])}% buy again"
            ax.text(x, y, txt, ha="center", va="center", fontsize=8.4, color=INK, bbox=dict(boxstyle="round,pad=0.35", fc="#fcfcfb", ec=col, lw=1.6), zorder=3)
    ax.set_title("A tree of depth 3: the number of orders in the year comes before everything else", loc="left", fontsize=10.5)
    save(fig, "ch03-tree.png")


def fig_calibration_gain(y, p, p_ref, tab_cal, parts=None):
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.3))
    ax = axes[0]
    ax.plot([0, 1], [0, 1], color=MUTED, lw=1, ls="--")
    ax.plot(tab_cal["predicted"], tab_cal["observed"], color=BLUE, marker="o", ms=5)
    ax.text(0.5, 0.2, "on the diagonal:\nwhat is announced\nhappens", color=MUTED, fontsize=9, ha="left")
    ax.set_xlim(0, 0.9); ax.set_ylim(0, 0.9)
    ax.set_xlabel("announced probability (decile average)"); ax.set_ylabel("observed share of repurchases")
    ax.set_title("The announced probabilities hold true", loc="left", fontsize=10.5)
    ax = axes[1]
    n = len(y)
    for sc, c, lab in [(p, BLUE, "model"), (p_ref, ORANGE, "recency alone")]:
        o = np.argsort(-sc, kind="stable")
        cum = np.r_[0, np.cumsum(np.asarray(y)[o]) / np.sum(y)]
        ax.plot(np.arange(n + 1) / n, cum, color=c, lw=2)
    ax.plot([0, 1], [0, 1], color=MUTED, lw=1, ls="--")
    o = np.argsort(-p, kind="stable"); k20 = int(0.2 * n); g20 = np.cumsum(np.asarray(y)[o])[k20 - 1] / np.sum(y)
    ax.plot([0.2, 0.2], [0, g20], color=INK2, lw=0.9, ls=":"); ax.plot([0, 0.2], [g20, g20], color=INK2, lw=0.9, ls=":")
    ax.text(0.23, 0.10, f"20% contacted:\n{num(g20 * 100)}% of the buyers", fontsize=9, color=INK)
    ax.text(0.33, 0.62, "model", color=BLUE, fontsize=9.5, fontweight="bold", ha="right")
    ax.annotate("recency alone", xy=(0.45, 0.593), xytext=(0.62, 0.42), color=ORANGE, fontsize=9.5, fontweight="bold", arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.8))
    ax.text(0.80, 0.66, "at random", color=MUTED, fontsize=9, rotation=40)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.02)
    ax.set_xlabel("share of customers contacted (highest scores first)"); ax.set_ylabel("share of buyers reached")
    ax.set_title(f"Contacting 20% of customers reaches {num(g20 * 100)}% of repurchases", loc="left", fontsize=10.5)
    save(fig, "ch03-calibration-gain.png")


def fig_leakage(a_honest, a_leak, a_ref):
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    names = ["recency alone", "honest model", "with the one\nfeature too many"]
    vals = [a_ref, a_honest, a_leak]
    cols = [MUTED, BLUE, RED]
    ax.barh(names[::-1], vals[::-1], color=cols[::-1], height=0.55)
    for i, v in enumerate(vals[::-1]):
        ax.text(v + 0.006, i, num(v, 3), va="center", fontsize=10, color=INK)
    ax.set_xlim(0.5, 0.86); ax.grid(axis="y", visible=False)
    ax.set_xlabel("AUC on the test cutoff (the axis starts at 0.5: chance)")
    ax.set_title("A feature computed after the cutoff \"improves\" the AUC by 0.07", loc="left", fontsize=10.5)
    save(fig, "ch03-leakage.png")


def fig_threshold(p, margin, cost, effect_rel, effect_abs):
    o = np.sort(p)[::-1]
    k = np.arange(1, len(o) + 1)
    h1 = np.cumsum(effect_abs * margin - cost + 0 * o)
    h2 = np.cumsum(effect_rel * o * margin - cost)
    share = k / len(o)
    fig, ax = plt.subplots(figsize=(9.6, 4.2))
    ax.plot(share, h1, color=RED, lw=2); ax.plot(share, h2, color=BLUE, lw=2)
    ax.axhline(0, color=MUTED, lw=0.8)
    i2 = int(np.argmax(h2))
    ax.plot([share[i2]], [h2[i2]], marker="o", color=BLUE, ms=7)
    ax.text(share[i2] + 0.03, h2[i2] + 90, f"maximum: {num(share[i2] * 100)}% contacted,\n\\${num(h2[i2])} of expected margin", color=BLUE, fontsize=9.5, va="bottom")
    ax.annotate("assumption B: +10% of the probability\n(the margin depends on the score)", xy=(0.72, h2[int(0.72 * len(o))]), xytext=(0.64, 480), color=BLUE, fontsize=9.5, ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.8))
    ax.annotate("assumption A: +3 points for everyone\n(money is lost everywhere)", xy=(0.30, h1[int(0.30 * len(o))]), xytext=(0.40, -2350), color=RED, fontsize=9.5, ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=RED, lw=0.8))
    ax.set_ylim(-2800, 1150)
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of customers contacted (highest scores first)"); ax.set_ylabel("cumulative expected margin ($)")
    ax.set_title("The best threshold depends on the effect of the campaign, which the model does not give", loc="left", fontsize=10.5)
    save(fig, "ch03-threshold-cost.png")


def fig_drift(tab):
    fig, ax = plt.subplots(figsize=(10.0, 4.3))
    x = np.arange(len(tab))
    ax.plot(x, tab["observed"] * 100, color=INK, lw=2.4, marker="o")
    ax.plot(x, tab["predicted_frozen"] * 100, color=RED, lw=1.8, marker="s", ms=5)
    ax.plot(x, tab["predicted_season"] * 100, color=BLUE, lw=1.8, marker="^", ms=6)
    ax.set_xticks(x); ax.set_xticklabels(tab["label"], fontsize=9)
    ax.text(x[-1] + 0.1, tab["observed"].iloc[-1] * 100 - 0.3, "observed", color=INK, fontsize=9.5, fontweight="bold", va="center")
    ax.text(x[-1] + 0.1, tab["predicted_frozen"].iloc[-1] * 100, "frozen model", color=RED, fontsize=9.5, fontweight="bold", va="center")
    ax.text(x[-1] + 0.1, tab["predicted_season"].iloc[-1] * 100 + 0.3, "with the season", color=BLUE, fontsize=9.5, fontweight="bold", va="center")
    for i, a in enumerate(tab["auc"]):
        ax.text(i, 31.5, f"AUC {num(a, 2)}", ha="center", fontsize=8.8, color=MUTED)
    ax.set_ylim(30, 57); ax.set_xlim(-0.3, len(tab) - 1 + 1.0)
    ax.set_ylabel("share of customers who buy again (%)")
    ax.set_title("The AUC stays stable; the probabilities come loose when the season changes", loc="left", fontsize=10.5)
    save(fig, "ch03-drift.png")


def fig_leaderboard(R, opt):
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.3), gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.42})
    ax = axes[0]
    top = R.sort_values("cv", ascending=False).head(8).reset_index(drop=True)
    y = np.arange(len(top))[::-1]
    lab = [f"{r.family} #{int(r.id)}" for r in top.itertuples()]
    ax.errorbar(top["cv"], y, xerr=top["cv_sd"], fmt="o", color=BLUE, capsize=3, ms=6)
    ax.plot(top["test"], y, marker="D", color=ORANGE, ls="none", ms=6)
    ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=9)
    ax.set_xlim(0.700, 0.745); ax.grid(axis="y", visible=False)
    ax.text(0.7005, y[1], "●  temporal validation\n    (mean ± standard deviation\n    across folds)", color=BLUE, fontsize=8.5, va="center")
    ax.text(0.7005, y[3], "◆  test: cutoff set aside", color=ORANGE, fontsize=8.5, va="center")
    ax.set_xlabel("AUC")
    ax.set_title("The top eight are tied", loc="left", fontsize=10.5)
    ax = axes[1]
    for m, c, lab in [(500, RED, "validation on 500 customers"), (4000, BLUE, "validation on 4,000 customers")]:
        s = opt[opt["validation"] == m]
        ax.plot(s["candidates"], s["gap"] * 100, color=c, marker="o", lw=2)
    ax.set_xscale("log"); ax.set_xticks([1, 5, 20, 60, 200]); ax.set_xticklabels(["1", "5", "20", "60", "200"])
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.text(1.1, 0.95, "validation on\n500 customers", color=RED, fontsize=9.5, fontweight="bold")
    ax.text(1.1, -0.28, "validation on 4,000 customers", color=BLUE, fontsize=9.5, fontweight="bold")
    ax.set_ylim(-0.6, 1.5)
    ax.set_xlabel("number of models tried"); ax.set_ylabel("winner's score on the validation set\nminus its score on the rest\n(points of AUC)", fontsize=9)
    ax.set_title("The more you try, the more the winner is flattered", loc="left", fontsize=10.5)
    save(fig, "ch03-leaderboard.png")
