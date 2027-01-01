"""Figures for chapter 4 (Series 2, Volume I): wide and long format (diagram), weekly revenue."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import style as S

CHAN = {"Shop": S.BLUE, "Social": S.VIOLET, "Website": S.ORANGE}


def _table(ax, x0, y0, headers, rows, widths, col_colors=None, h=0.34, size=8.5):
    x = x0
    for j, (e, w) in enumerate(zip(headers, widths)):
        ax.add_patch(Rectangle((x, y0), w, h, fc="#e7e6e0", ec=S.AXIS, lw=0.6))
        c = (col_colors or {}).get(e, S.INK)
        ax.text(x + w / 2, y0 + h / 2, e, ha="center", va="center", fontsize=size, weight="bold", color=c)
        x += w
    for i, row in enumerate(rows):
        x = x0
        for j, (v, w) in enumerate(zip(row, widths)):
            ax.add_patch(Rectangle((x, y0 - (i + 1) * h), w, h, fc="white", ec=S.AXIS, lw=0.6))
            c = CHAN.get(v, S.INK) if isinstance(v, str) and v in CHAN else S.INK
            ax.text(x + w / 2, y0 - (i + 0.5) * h, v, ha="center", va="center", fontsize=size, color=c)
            x += w


def fig_wide_long(name="ch04-wide-long.png"):
    S.setup()
    fig, ax = plt.subplots(figsize=(8.4, 2.9))
    ax.set_xlim(0, 10.6); ax.set_ylim(0.3, 3.5); ax.axis("off"); ax.grid(False)
    ax.text(0.1, 3.3, "Wide format: one column per channel", fontsize=9, color=S.INK, weight="bold")
    _table(ax, 0.1, 2.85, ["year", "Shop", "Social", "Website"],
           [["2023", "594", "123", "422"], ["2024", "558", "129", "503"], ["2025", "561", "146", "618"]],
           [0.8, 1.0, 1.0, 1.0], col_colors=CHAN)
    ax.text(6.0, 3.3, "Long format: one row per observation", fontsize=9, color=S.INK, weight="bold")
    rows = [[a, c, v] for c, vs in [("Shop", ["594", "558", "561"]), ("Social", ["123", "129", "146"]), ("Website", ["422", "503", "618"])]
            for a, v in zip(["2023", "2024", "2025"], vs)]
    _table(ax, 6.0, 2.85, ["year", "channel", "revenue"], rows[:7], [0.8, 1.2, 0.9], h=0.3, size=8)
    ax.text(8.0, 0.5, "… (9 rows in all)", fontsize=7.5, ha="center", color=S.MUTED)
    for (xa, xb, y, txt, ytxt) in [(4.1, 5.8, 2.0, "pivot_longer / melt", 2.2), (5.8, 4.1, 1.2, "pivot_wider / pivot", 0.82)]:
        ax.add_patch(FancyArrowPatch((xa, y), (xb, y), arrowstyle="-|>", mutation_scale=14, color=S.INK2, lw=1.4))
        ax.text((xa + xb) / 2, ytxt, txt, ha="center", fontsize=8, color=S.INK2)
    S.save(fig, name)


def fig_weeks(weekly, year=2025, target_week=45, name="ch04-weeks.png"):
    """total weekly revenue, year N against year N-1 (ISO weeks), with the week of the Monday table marked"""
    S.setup()
    tot = weekly.groupby(["iso_year", "week"], as_index=False)["amount"].sum()
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    for a, c, lab, lw in [(year - 1, S.MUTED, str(year - 1), 1.6), (year, S.BLUE, str(year), 2.2)]:
        d = tot[(tot.iso_year == a) & (tot.week <= 52)].sort_values("week")
        ax.plot(d["week"], d["amount"] / 1000, color=c, lw=lw)
        ax.text(d["week"].iloc[-1] + 0.6, d["amount"].iloc[-1] / 1000, lab, color=c, va="center", fontsize=9)
    v = tot[(tot.iso_year == year) & (tot.week == target_week)]["amount"].iloc[0] / 1000
    ax.scatter([target_week], [v], color=S.ORANGE, zorder=5, s=36)
    ax.annotate(f"week {target_week}: Monday table", (target_week, v), xytext=(target_week - 17, v + 12), fontsize=8.5, color=S.ORANGE,
                arrowprops=dict(arrowstyle="-", color=S.ORANGE, lw=0.8))
    ax.set_xlabel("ISO week"); ax.set_ylabel("weekly revenue ($ thousand)")
    ax.set_xlim(1, 57)
    S.save(fig, name)
