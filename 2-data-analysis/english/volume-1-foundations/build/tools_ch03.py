"""Figures of chapter 3 (SQL): diagrams drawn with matplotlib (shared style of build/style.py) and charts drawn from the database.

Each function writes a PNG in figures/; the data of the charts are passed as arguments (computed by the chapter's SQL queries).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK, INK2, MUTED, GRID, AXIS

style.setup()


def _box(ax, x, y, w, h, title, rows, color=BLUE, keys=()):
    """one table: colored title + list of columns (the keys in bold)"""
    ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="round,pad=0.0,rounding_size=0.06", fc="white", ec=color, lw=1.4))
    ax.add_patch(Rectangle((x, y - 0.34), w, 0.34, fc=color, ec=color))
    ax.text(x + w / 2, y - 0.17, title, ha="center", va="center", color="white", fontsize=9.5, weight="bold")
    for i, c in enumerate(rows):
        ax.text(x + 0.1, y - 0.34 - 0.24 * (i + 0.8), c, fontsize=8, va="center", color=INK, weight="bold" if c in keys else "normal")


def schema(png="figures/ch03-schema.png"):
    fig, ax = plt.subplots(figsize=(9.4, 5.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.5); ax.axis("off"); ax.grid(False)
    cu = ["customer_id", "signup_date", "birth_year", "city", "acquisition_channel", "loyalty_card", "…"]
    od = ["order_id", "order_date", "order_time", "customer_id", "channel", "delivery_mode", "promo_code"]
    li = ["line_id", "order_id", "product_id", "quantity", "unit_price", "discount_pct", "amount"]
    pr = ["product_id", "product_name", "category", "selling_price", "purchase_cost", "supplier", "…"]
    re_ = ["return_id", "line_id", "return_date", "reason", "refund_amount"]
    da = ["date", "order_count", "revenue", "avg_temp", "rain_mm", "promo_active", "ad_spend"]
    _box(ax, 0.1, 5.3, 2.1, 2.3, "customers", cu, AQUA, ("customer_id",))
    _box(ax, 3.0, 5.3, 2.1, 2.3, "orders", od, BLUE, ("order_id", "customer_id"))
    _box(ax, 5.7, 5.3, 2.1, 2.3, "order_lines", li, VIOLET, ("line_id", "order_id", "product_id"))
    _box(ax, 5.7, 2.4, 2.1, 2.15, "products", pr, ORANGE, ("product_id",))
    _box(ax, 8.33, 5.3, 1.65, 1.9, "returns", re_, RED, ("return_id", "line_id"))
    _box(ax, 3.0, 2.4, 2.1, 2.3, "daily_activity", da, MUTED, ("date",))
    def link(a, b, txt_a, txt_b, ls="-", rad=0.0, dy=0.12):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-", color=INK2, lw=1.2, linestyle=ls, connectionstyle=f"arc3,rad={rad}"))
        ax.text(a[0] + 0.05, a[1] + 0.12, txt_a, fontsize=8.5, color=RED, ha="left", weight="bold")
        ax.text(b[0] - 0.05, b[1] + dy, txt_b, fontsize=8.5, color=RED, ha="right", weight="bold")
    link((2.2, 4.0), (3.0, 4.0), "1", "n")                       # customers - orders
    link((5.1, 4.0), (5.7, 4.0), "1", "n")                       # orders - lines
    ax.annotate("", xy=(6.75, 3.0), xytext=(6.75, 2.45), arrowprops=dict(arrowstyle="-", color=INK2, lw=1.2))
    ax.text(6.85, 2.5, "1", fontsize=8.5, color=RED, weight="bold"); ax.text(6.85, 2.8, "n", fontsize=8.5, color=RED, weight="bold")
    link((7.8, 4.0), (8.33, 4.0), "1", "0-1", dy=-0.24)                     # lines - returns
    ax.annotate("", xy=(4.05, 3.0), xytext=(4.05, 2.45), arrowprops=dict(arrowstyle="-", color=INK2, lw=1.2, linestyle=":"))
    ax.text(4.15, 2.72, "same date\n(1 day, n orders)", fontsize=7.5, color=INK2, va="center")
    ax.set_title("The six tables of the shop.db database: a line connects a key to the column that refers to it (1 = one, n = many)", fontsize=9.5)
    style.save(fig, os.path.basename(png))


def execution_order(png="figures/ch03-execution-order.png"):
    fig, ax = plt.subplots(figsize=(9.4, 3.1))
    ax.set_xlim(0, 10); ax.set_ylim(0, 3.2); ax.axis("off"); ax.grid(False)
    written = ["SELECT", "FROM / JOIN", "WHERE", "GROUP BY", "HAVING", "ORDER BY", "LIMIT"]
    run = ["FROM / JOIN", "WHERE", "GROUP BY", "HAVING", "SELECT\n(+ windows)", "ORDER BY", "LIMIT"]
    ax.text(0.0, 2.85, "In the order you write it", fontsize=9.5, weight="bold", color=INK)
    ax.text(0.0, 1.35, "In the order the engine computes it", fontsize=9.5, weight="bold", color=INK)
    for i, t in enumerate(written):
        ax.add_patch(FancyBboxPatch((0.05 + i * 1.4, 1.9), 1.25, 0.6, boxstyle="round,pad=0,rounding_size=0.08", fc="white", ec=AXIS, lw=1.2))
        ax.text(0.05 + i * 1.4 + 0.625, 2.2, t, ha="center", va="center", fontsize=8.5)
    for i, t in enumerate(run):
        c = ORANGE if t.startswith("SELECT") else BLUE
        ax.add_patch(FancyBboxPatch((0.05 + i * 1.4, 0.4), 1.25, 0.7, boxstyle="round,pad=0,rounding_size=0.08", fc=c, ec=c, lw=1.2, alpha=0.9))
        ax.text(0.05 + i * 1.4 + 0.625, 0.75, t, ha="center", va="center", fontsize=8.5, color="white", weight="bold")
        ax.text(0.05 + i * 1.4 + 0.625, 0.2, f"step {i + 1}", ha="center", va="center", fontsize=7.5, color=MUTED)
    style.save(fig, os.path.basename(png))


def _table(ax, x, y, title, cols, rows, widths, color=BLUE, highlighted=()):
    """small table of values, top left corner at (x, y)"""
    w = sum(widths); h = 0.3
    ax.text(x, y + 0.1, title, fontsize=8.5, weight="bold", color=color, va="bottom")
    cx = x
    for c, lw in zip(cols, widths):
        ax.add_patch(Rectangle((cx, y - h), lw, h, fc=color, ec="white", lw=0.8))
        ax.text(cx + lw / 2, y - h / 2, c, color="white", ha="center", va="center", fontsize=8, weight="bold")
        cx += lw
    for i, l in enumerate(rows):
        cx = x
        for j, (v, lw) in enumerate(zip(l, widths)):
            fc = "#fde7e0" if i in highlighted else "white"
            ax.add_patch(Rectangle((cx, y - h * (i + 2)), lw, h, fc=fc, ec=AXIS, lw=0.6))
            ax.text(cx + lw / 2, y - h * (i + 1.5), "" if v is None else str(v), ha="center", va="center", fontsize=8, color=INK if v is not None else MUTED)
            cx += lw
    return w


def joins(png="figures/ch03-joins.png"):
    fig, ax = plt.subplots(figsize=(9.6, 5.3))
    ax.set_xlim(0, 11); ax.set_ylim(0, 6); ax.axis("off"); ax.grid(False)
    _table(ax, 0.1, 5.6, "table a", ["k", "v"], [(1, "a"), (2, "b"), (3, "c")], [0.6, 0.6], AQUA)
    _table(ax, 1.8, 5.6, "table b", ["k", "w"], [(2, "x"), (3, "y"), (4, "z")], [0.6, 0.6], VIOLET)
    ax.text(3.6, 4.9, "Join on a.k = b.k: keys 2 and 3 exist on both sides,\nkey 1 only in a, key 4 only in b.", fontsize=8.5, va="top", color=INK2)
    _table(ax, 0.1, 3.7, "INNER JOIN", ["k", "v", "w"], [(2, "b", "x"), (3, "c", "y")], [0.6, 0.6, 0.6], BLUE)
    _table(ax, 2.5, 3.7, "LEFT JOIN", ["k", "v", "w"], [(1, "a", None), (2, "b", "x"), (3, "c", "y")], [0.6, 0.6, 0.6], BLUE, highlighted=(0,))
    _table(ax, 4.9, 3.7, "RIGHT JOIN", ["k", "v", "w"], [(2, "b", "x"), (3, "c", "y"), (4, None, "z")], [0.6, 0.6, 0.6], BLUE, highlighted=(2,))
    _table(ax, 7.3, 3.7, "FULL JOIN", ["k", "v", "w"], [(1, "a", None), (2, "b", "x"), (3, "c", "y"), (4, None, "z")], [0.6, 0.6, 0.6], BLUE, highlighted=(0, 3))
    ax.text(0.1, 1.55, "Pink rows: rows without a match, filled in with missing values (NULL).\n"
                       "INNER keeps only the matches; LEFT keeps all the rows of a; RIGHT all those of b; FULL keeps both.\n"
                       "CROSS JOIN looks at no key: it pairs each row of a with each row of b (here 3 × 3 = 9 rows).", fontsize=8.5, va="top", color=INK2)
    style.save(fig, os.path.basename(png))


def multiplication(png="figures/ch03-multiplication.png"):
    fig, ax = plt.subplots(figsize=(9.6, 3.2))
    ax.set_xlim(0, 11); ax.set_ylim(0, 3.7); ax.axis("off"); ax.grid(False)
    _table(ax, 0.1, 3.0, "daily_activity", ["date", "ad_spend"], [("Jan 3", 150)], [0.9, 1.4], ORANGE)
    _table(ax, 3.6, 3.0, "orders (3 that day)", ["order_id", "date"], [(101, "Jan 3"), (102, "Jan 3"), (103, "Jan 3")], [1.5, 0.9], BLUE)
    ax.annotate("", xy=(7.0, 2.35), xytext=(6.3, 2.35), arrowprops=dict(arrowstyle="->", color=INK2, lw=1.4))
    ax.text(6.65, 2.55, "JOIN on\nthe date", fontsize=7.5, ha="center", color=INK2)
    _table(ax, 7.3, 3.0, "result of the join", ["date", "ad_spend", "order_id"], [("Jan 3", 150, 101), ("Jan 3", 150, 102), ("Jan 3", 150, 103)], [0.7, 1.35, 1.55], VIOLET, highlighted=(1, 2))
    ax.text(0.1, 0.95, "SUM(ad_spend) before the join: \\$150.   SUM(ad_spend) after the join: 3 × 150 = \\$450.\n"
                       "Each row of the \"1\" table is copied as many times as it has matches in the \"n\" table:\n"
                       "any sum taken over the \"1\" table is then multiplied by the number of matches.", fontsize=9, va="top", color=INK)
    style.save(fig, os.path.basename(png))


def cte(png="figures/ch03-cte.png"):
    fig, ax = plt.subplots(figsize=(9.6, 2.9))
    ax.set_xlim(0, 11); ax.set_ylim(0, 3.1); ax.axis("off"); ax.grid(False)
    steps = [("orders +\norder_lines", "source tables", MUTED), ("customer_revenue", "WITH: 2025 revenue\nof each customer", BLUE),
             ("top10", "WITH: the top 10\nby revenue", AQUA), ("result", "final SELECT: share of\nthe top 10 in the total", ORANGE)]
    for i, (t, d, c) in enumerate(steps):
        x = 0.1 + i * 2.75
        ax.add_patch(FancyBboxPatch((x, 1.25), 2.2, 0.9, boxstyle="round,pad=0,rounding_size=0.1", fc=c, ec=c))
        ax.text(x + 1.1, 1.7, t, ha="center", va="center", color="white", fontsize=9.5, weight="bold")
        ax.text(x + 1.1, 0.75, d, ha="center", va="center", fontsize=8.3, color=INK2)
        if i < len(steps) - 1:
            ax.annotate("", xy=(x + 2.7, 1.7), xytext=(x + 2.25, 1.7), arrowprops=dict(arrowstyle="->", color=INK2, lw=1.4))
    ax.text(0.1, 2.75, "A query with CTEs reads from left to right, like a recipe: each step has a name and depends only on the previous ones.", fontsize=9, color=INK)
    style.save(fig, os.path.basename(png))


def deciles(shares, png="figures/ch03-deciles.png"):
    """shares: list of 10 shares (in %) of revenue by customer decile (from the biggest spenders to the smallest)"""
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    x = range(1, 11)
    ax.bar(x, shares, color=[BLUE if i > 1 else ORANGE for i in x], width=0.7)
    for i, p in zip(x, shares):
        ax.text(i, p + 0.7, f"{p:.1f}%", ha="center", fontsize=8.5, color=INK)
    ax.set_xticks(list(x)); ax.set_xlabel("customer decile (1 = the 10% who spend the most in 2025)"); ax.set_ylabel("share of revenue (%)")
    ax.set_ylim(0, max(shares) * 1.18); ax.grid(axis="x", visible=False)
    style.save(fig, os.path.basename(png))


def windows(months, revenue, running, avg3, png="figures/ch03-windows.png"):
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.5))
    ax = axs[0]
    ax.bar(range(len(months)), [c / 1000 for c in revenue], color="#9fc3f0", width=0.7, label="revenue of the month")
    ax.plot(range(len(months)), [m / 1000 for m in avg3], color=ORANGE, marker="o", ms=3.5, label="3-month moving average")
    ax.set_xticks(range(len(months))); ax.set_xticklabels([m[5:] for m in months], fontsize=8)
    ax.set_xlabel("month of 2025"); ax.set_ylabel("$ thousand"); ax.legend(fontsize=8, loc="upper left"); ax.set_title("Month by month, and smoothed")
    ax = axs[1]
    ax.plot(range(len(months)), [c / 1000 for c in running], color=BLUE, marker="o", ms=3.5)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}"); ax.set_ylim(0)
    ax.set_xticks(range(len(months))); ax.set_xticklabels([m[5:] for m in months], fontsize=8)
    ax.set_xlabel("month of 2025"); ax.set_ylabel("running total, $ thousand"); ax.set_title("Running total since January")
    fig.tight_layout()
    style.save(fig, os.path.basename(png))
