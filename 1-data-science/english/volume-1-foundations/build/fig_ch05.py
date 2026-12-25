"""Chapter 5 figures. Run: python build/fig_ch05.py [name ...]
Reads data/shop.db (created by the code of section 5.1.3)."""
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle
from style import *  # noqa

setup()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def er_schema():
    tables = {  # name: (color, [(label, column)])
        "categories": (AQUA, [("PK", "category_id"), ("", "name")]),
        "products": (AQUA, [("PK", "product_id"), ("", "name"), ("FK", "category_id"), ("", "list_price")]),
        "order_lines": (ORANGE, [("PK FK", "order_id"), ("PK FK", "product_id"), ("", "quantity"), ("", "unit_price")]),
        "orders": (BLUE, [("PK", "order_id"), ("FK", "customer_id"), ("", "order_date"), ("", "channel"),
                          ("", "amount"), ("", "delivery_days"), ("", "satisfaction")]),
        "customers": (VIOLET, [("PK", "customer_id"), ("", "first_name"), ("", "last_name"), ("", "city"),
                               ("", "signup_date"), ("", "phone"), ("FK", "referrer_id")]),
    }
    order = ["categories", "products", "order_lines", "orders", "customers"]
    W, GAP, HT, HR = 2.85, 1.0, 0.5, 0.42          # box width, gap, title height, row height
    fig, ax = plt.subplots(figsize=(15, 4.6))
    ax.set_xlim(-0.2, len(order) * (W + GAP) + 0.6)
    ax.set_ylim(-0.4, 3.7)
    ax.axis("off")
    ax.grid(False)
    pos = {}   # (table, column) -> (x_left, x_right, y_center)
    ytop = 3.5
    for i, name in enumerate(order):
        color, cols = tables[name]
        x0 = i * (W + GAP)
        h = HT + HR * len(cols)
        ax.add_patch(Rectangle((x0, ytop - h), W, h, facecolor=SURFACE, edgecolor=color, lw=1.4, zorder=2))
        ax.add_patch(Rectangle((x0, ytop - HT), W, HT, facecolor=color, edgecolor=color, lw=1.4, zorder=3, alpha=0.9))
        ax.text(x0 + W / 2, ytop - HT / 2, name, color="white", ha="center", va="center", fontsize=10, fontweight="bold", zorder=4)
        for j, (label, col) in enumerate(cols):
            y = ytop - HT - HR * (j + 0.5)
            if label:
                ax.text(x0 + 0.1, y, label, color=ORANGE if "PK" in label else VIOLET, fontsize=7.5, fontweight="bold",
                        va="center", zorder=4)
            ax.text(x0 + 0.62 if "PK FK" not in label else x0 + 0.78, y, col, color=INK, fontsize=8.8, va="center", zorder=4)
            pos[(name, col)] = (x0, x0 + W, y)

    def link(fk, pk, fk_side, pk_side):
        (a0, a1, ya), (b0, b1, yb) = pos[fk], pos[pk]
        xa = a0 if fk_side == "l" else a1
        xb = b0 if pk_side == "l" else b1
        ax.plot([xa, xb], [ya, yb], color=INK2, lw=1.1, zorder=1)
        sgn = lambda x0, x1: 1 if x1 > x0 else -1
        ax.text(xa + 0.14 * sgn(xa, xb), ya + 0.1, "N", color=INK2, fontsize=8.5, fontweight="bold", ha="center", va="bottom")
        ax.text(xb - 0.14 * sgn(xa, xb), yb + 0.1, "1", color=INK2, fontsize=8.5, fontweight="bold", ha="center", va="bottom")

    link(("products", "category_id"), ("categories", "category_id"), "l", "r")
    link(("order_lines", "product_id"), ("products", "product_id"), "l", "r")
    link(("order_lines", "order_id"), ("orders", "order_id"), "r", "l")
    link(("orders", "customer_id"), ("customers", "customer_id"), "r", "l")
    # self-referencing relationship: referrals (loop to the right of the customers table)
    _, xr, y1 = pos[("customers", "referrer_id")]
    _, _, y2 = pos[("customers", "customer_id")]
    xs = xr + 0.45
    ax.plot([xr, xs, xs, xr], [y1, y1, y2, y2], color=INK2, lw=1.1, zorder=1)
    ax.text(xr + 0.12, y1 + 0.1, "N", color=INK2, fontsize=8.5, fontweight="bold", ha="center", va="bottom")
    ax.text(xr + 0.12, y2 + 0.1, "1", color=INK2, fontsize=8.5, fontweight="bold", ha="center", va="bottom")
    ax.text(xs + 0.07, (y1 + y2) / 2, "referral", color=INK2, fontsize=8.5, rotation=90, va="center", ha="left")
    save(fig, "ch05-er-schema.png")


def monthly_revenue():
    con = sqlite3.connect(os.path.join(ROOT, "data", "shop.db"))
    df = pd.read_sql_query(
        "SELECT substr(order_date, 1, 7) AS month, SUM(amount) AS revenue FROM orders GROUP BY month ORDER BY month", con)
    df["mean3"] = df.revenue.rolling(3).mean()
    df["total"] = df.revenue.cumsum()
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.9), gridspec_kw={"wspace": 0.28})
    ax = axes[0]
    x = np.arange(12)
    ax.bar(x, df.revenue, color=BLUE, alpha=0.55, width=0.7)
    ax.plot(x[2:], df.mean3[2:], color=ORANGE, marker="o", ms=4)
    ax.text(-0.3, 3250, "— three-month moving average", color=ORANGE, fontsize=9, ha="left", va="center")
    ax.set_xticks(x, [m[5:] for m in df.month])
    ax.set_xlabel("month of 2025")
    ax.set_ylabel("revenue ($)")
    ax.set_title("Monthly revenue")
    ax.grid(axis="x", visible=False)
    ax = axes[1]
    ax.plot(x, df.total, color=VIOLET, marker="o", ms=4)
    ax.fill_between(x, df.total, color=VIOLET, alpha=0.1)
    ax.text(0, 22500, f"total for the year: ${df.total.iloc[11]:,.0f}", color=VIOLET, fontsize=9.5, ha="left")
    ax.set_xticks(x, [m[5:] for m in df.month])
    ax.set_xlabel("month of 2025")
    ax.set_title("Cumulative revenue since January")
    ax.grid(axis="x", visible=False)
    save(fig, "ch05-monthly-revenue.png")


if __name__ == "__main__":
    names = sys.argv[1:] or ["er_schema", "monthly_revenue"]
    for n in names:
        globals()[n]()
