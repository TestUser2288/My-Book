"""Tools of chapter 7 (variances, price-volume-mix): breakdown of a revenue or margin variance, shared by the book and the workbook."""
import numpy as np
import pandas as pd


def pvm_revenue(df, key, qb="quantity_budget", qa="quantity_actual", rb="revenue_budget", ra="revenue_actual"):
    """Breaks the revenue variance (actual - budget) down into volume, mix and price effects, at the grain `key` (list of columns).
    volume = (Qa - Qb) x overall average budget price; mix = sum (Qa_i - Qa x share_b_i) x Pb_i; price = sum Qa_i x (Pa_i - Pb_i).
    Returns a dict with the effects and their sum (which equals the total variance, apart from rounding)."""
    g = df.groupby(key)[[qb, qa, rb, ra]].sum()
    Qb, Qa = g[qb].sum(), g[qa].sum()
    Pb = g[rb] / g[qb]
    Pa = g[ra] / g[qa]
    avg_pb = g[rb].sum() / Qb
    share_b = g[qb] / Qb
    volume = (Qa - Qb) * avg_pb
    mix = ((g[qa] - Qa * share_b) * Pb).sum()
    price = (g[qa] * (Pa - Pb)).sum()
    return {"volume": float(volume), "mix": float(mix), "price": float(price), "total": float(volume + mix + price), "variance": float(g[ra].sum() - g[rb].sum())}


def pvm_margin(df, key, qb="quantity_budget", qa="quantity_actual", mb="margin_budget", ma="margin_actual"):
    """Same logic for the margin: volume, mix and unit margin (the unit margin combines price and cost)."""
    g = df.groupby(key)[[qb, qa, mb, ma]].sum()
    Qb, Qa = g[qb].sum(), g[qa].sum()
    ub = g[mb] / g[qb]
    ua = g[ma] / g[qa]
    avg_ub = g[mb].sum() / Qb
    share_b = g[qb] / Qb
    volume = (Qa - Qb) * avg_ub
    mix = ((g[qa] - Qa * share_b) * ub).sum()
    unit = (g[qa] * (ua - ub)).sum()
    return {"volume": float(volume), "mix": float(mix), "unit_margin": float(unit), "total": float(volume + mix + unit), "variance": float(g[ma].sum() - g[mb].sum())}


# ----------------------------------------------------------------------------------------------- figures
def waterfall(name, steps, title, ylabel="$ thousand"):
    """Waterfall: `steps` = list of (label, value); the first one is a level (budget), the next ones are effects, the last one a level (actual)."""
    import matplotlib.pyplot as plt
    from style import setup, save, BLUE, AQUA, RED, MUTED
    setup()
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.set_axisbelow(True)
    cum = 0.0
    n = len(steps)
    for i, (label, v) in enumerate(steps):
        if i == 0 or i == n - 1:
            top = v if i == 0 else cum
            ax.bar(i, top, color=MUTED if i == 0 else BLUE, width=0.6)
            ax.text(i, top, f"{top / 1000:,.1f}", ha="center", va="bottom", fontsize=8)
            if i == 0:
                cum = v
        else:
            low = cum if v >= 0 else cum + v
            ax.bar(i, abs(v), bottom=low, color=AQUA if v >= 0 else RED, width=0.6)
            ax.text(i, max(cum, cum + v), f"{v / 1000:+,.1f}", ha="center", va="bottom", fontsize=8)
            cum += v
    ax.set_xticks(range(n)); ax.set_xticklabels([s[0] for s in steps], fontsize=8)
    lo = min(steps[0][1], cum) * 0.9
    ax.set_ylim(lo, max(steps[0][1], cum) * 1.05 + 1)
    ax.set_ylabel(ylabel + " (truncated axis)"); ax.set_title(title, loc="left")
    ax.yaxis.set_major_formatter(lambda x, p: f"{x / 1000:,.0f}")
    save(fig, name)


def fishbone(name, branches, effect, title=None):
    """Fishbone (Ishikawa) diagram, drawn: `branches` = {category: [causes]}; `effect` = text of the head."""
    import matplotlib.pyplot as plt
    from style import setup, save, BLUE, ORANGE, MUTED, INK2
    setup()
    fig, ax = plt.subplots(figsize=(9.2, 4.4))
    ax.set_xlim(0, 11.6); ax.set_ylim(0, 6); ax.axis("off"); ax.grid(False)
    ax.annotate("", xy=(9.6, 3), xytext=(0.3, 3), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=2))
    ax.text(9.7, 3, effect, va="center", ha="left", fontsize=8.5, color="white", bbox=dict(boxstyle="round,pad=0.4", fc=BLUE, ec="none"), wrap=True)
    for k, cat in enumerate(branches):
        up = k % 2 == 0
        x0 = 2.6 + 2.9 * (k // 2)
        y1 = 5.3 if up else 0.7
        ax.plot([x0, x0 + 0.9], [y1, 3], color=ORANGE, lw=1.6)
        ax.text(x0 - 0.05, y1 + (0.18 if up else -0.18), cat, ha="center", va="bottom" if up else "top", fontsize=8.5, color=ORANGE, fontweight="bold")
        for j, cause in enumerate(branches[cat]):
            f = (j + 1) / (len(branches[cat]) + 1)
            xc = x0 + 0.9 * f
            yc = y1 + (3 - y1) * f
            ax.plot([xc - 0.5, xc], [yc, yc], color=MUTED, lw=0.9)
            ax.text(xc - 0.55, yc, cause, ha="right", va="center", fontsize=6.8)
    if title:
        ax.set_title(title, loc="left")
    save(fig, name)
