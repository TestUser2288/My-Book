"""Tools for chapter 2 (dashboards): Series 2, Volume IV.

Loading the shop's data, star schema, weekly metrics, pandas equivalents of "DAX", security by region, and all the chapter's figures.
The mock-ups are generic DRAWINGS made with matplotlib: no commercial product's interface is reproduced.
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

import style as S

SALES_TAX = 0.20
GRAY, GRAY2 = "#e8e7e1", "#c9c8bf"
GREEN_TEXT, RED_TEXT = "#107953", "#c13c3c"      # the palette's green and red, darkened for text (contrast >= 4.5:1, even on the pink background)


# ------------------------------------------------------------------------------------------------------------------ data
def load(folder):
    """all the useful tables + the fact table `sales` (one row per order line)"""
    read = lambda n, **k: pd.read_csv(os.path.join(folder, n + ".csv"), **k)
    d = {"orders": read("orders", parse_dates=["order_date"]), "lines": read("order_lines"), "products": read("products"), "customers": read("customers", parse_dates=["signup_date"]),
         "returns": read("returns"), "sessions": read("web_sessions", parse_dates=["date"]), "stock": read("daily_stock", parse_dates=["date"]), "cities": read("cities"),
         "budget": read("budget_actual_2025"), "days": read("daily_activity", parse_dates=["date"]),
         "deliveries": read("deliveries", parse_dates=["order_date", "ship_date", "delivery_date"]), "campaigns": read("campaigns"), "benchmark": read("industry_benchmark")}
    sales = d["lines"].merge(d["orders"][["order_id", "order_date", "channel", "customer_id", "promo_code"]], on="order_id").merge(d["products"][["product_id", "category", "purchase_cost"]], on="product_id")
    sales["margin_before_tax"] = sales["amount"] / (1 + SALES_TAX) - sales["quantity"] * sales["purchase_cost"]
    sales["year"], sales["month"] = sales["order_date"].dt.year, sales["order_date"].dt.month
    d["sales"] = sales
    return d


def star_schema(d):
    """the shop's star schema: one fact table and four dimensions"""
    sales = d["sales"]
    dates = pd.DataFrame({"date": pd.date_range("2023-01-01", "2025-12-31")})
    dates["year"], dates["quarter"], dates["month"] = dates["date"].dt.year, dates["date"].dt.quarter, dates["date"].dt.month
    dates["week_start"] = dates["date"].dt.to_period("W-SUN").dt.start_time
    dates["weekday"] = dates["date"].dt.dayofweek + 1
    dates = dates.merge(d["days"][["date", "promo_active"]], on="date", how="left")
    dim_product = d["products"][["product_id", "product_name", "category", "supplier", "selling_price", "purchase_cost"]].copy()
    dim_customer = d["customers"][["customer_id", "city", "acquisition_channel", "loyalty_card", "birth_year"]].merge(d["cities"][["city", "region"]], on="city", how="left")
    dim_channel = pd.DataFrame({"channel": ["Shop", "Website", "Social"], "type": ["physical", "online", "online"]})
    fact = sales[["line_id", "order_id", "order_date", "channel", "customer_id", "product_id", "quantity", "unit_price", "discount_pct", "amount", "margin_before_tax"]].rename(columns={"order_date": "date"})
    return {"fact_sales": fact, "dim_date": dates, "dim_product": dim_product, "dim_customer": dim_customer, "dim_channel": dim_channel}


def check_star(star):
    """row counts of the tables, uniqueness of the dimension keys, fact rows with no match (orphans)"""
    f = star["fact_sales"]
    keys = {"dim_date": ("date", "date"), "dim_product": ("product_id", "product_id"), "dim_customer": ("customer_id", "customer_id"), "dim_channel": ("channel", "channel")}
    rows = []
    for dim, (kf, kd) in keys.items():
        t = star[dim]
        rows.append((dim, len(t), bool(t[kd].is_unique), int((~f[kf].isin(t[kd])).sum())))
    return pd.DataFrame(rows, columns=["dimension", "rows", "unique_key", "orphan_facts"])


# ------------------------------------------------------------------------------------------------------------------ metrics
def weekly_series(d):
    """metrics by week (Monday to Sunday); deliveries: week of DELIVERY (we only know about what has been delivered); sessions and stockouts: 2025 only"""
    sales = d["sales"].copy()
    sales["week"] = sales["order_date"].dt.to_period("W-SUN").dt.start_time
    w = sales.groupby("week").agg(revenue=("amount", "sum"), margin=("margin_before_tax", "sum"), orders=("order_id", "nunique"))
    w["order_value"] = w["revenue"] / w["orders"]
    w["margin_rate"] = w["margin"] / (w["revenue"] / (1 + SALES_TAX))
    deliv = d["deliveries"][d["deliveries"]["delivery_date"] <= "2025-12-31"].copy()
    deliv["week"] = deliv["delivery_date"].dt.to_period("W-SUN").dt.start_time
    w["on_time"] = 1 - deliv.groupby("week")["late"].mean()
    ses = d["sessions"].copy()
    ses["week"] = ses["date"].dt.to_period("W-SUN").dt.start_time
    w["conversion"] = ses.groupby("week")["ordered"].mean()
    stock = d["stock"].copy()
    stock["week"] = stock["date"].dt.to_period("W-SUN").dt.start_time
    w["stockout"] = stock.groupby("week")["stockout"].mean()
    return w[w.index <= "2025-12-22"]


def limits(series, week, n=26, k=3):
    """mean and limits at ± k standard deviations, computed on the n weeks that come BEFORE `week`"""
    h = series[series.index < week].dropna().tail(n)
    return h.mean(), h.mean() - k * h.std(), h.mean() + k * h.std()


def week_kpis(d, start):
    """the metrics of the owner's page for the week that starts on `start`, and the same week a year earlier (364 days before)"""
    start = pd.Timestamp(start)
    w = weekly_series(d)
    out = {}
    for name, dt in (("this_week", start), ("last_year", start - pd.Timedelta(days=364))):
        out[name] = w.loc[dt] if dt in w.index else None
    return out, w


# ------------------------------------------------------------------------------------------------------------------ pandas equivalents of "DAX"
def revenue_by_month(d):
    sales = d["sales"]
    t = sales.pivot_table(index="month", columns="year", values="amount", aggfunc="sum")
    return t


def year_to_date(d, year):
    """revenue accumulated since the start of the year (equivalent of the "year to date" of a time measure)"""
    t = revenue_by_month(d)[year]
    return t.cumsum()


def revenue_by_region(d):
    """2025 revenue by fictional region (join: facts -> customers -> cities)"""
    star = star_schema(d)
    f = star["fact_sales"].merge(star["dim_customer"][["customer_id", "region"]], on="customer_id")
    return f[f["date"] >= "2025-01-01"].groupby("region")["amount"].sum()


# ------------------------------------------------------------------------------------------------------------------ generic drawings
def _box(ax, x, y, w, h, text, fc="#eef4fc", ec=S.BLUE, fs=8.5, bold=False, tc=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc or S.INK, weight="bold" if bold else "normal", linespacing=1.25)


def _arrow(ax, x1, y1, x2, y2, c=None):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=11, lw=1.3, color=c or S.MUTED))


def fig_flow():
    S.setup()
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.set_xlim(0, 1); ax.set_ylim(-0.02, 1.06); ax.axis("off")
    steps = [("1  Sources", "files, databases,\nonline services", "pd.read_csv, SQL"), ("2  Preparation", "clean, set types,\nmerge", "pandas, SQL"),
             ("3  Model", "facts, dimensions,\nrelationships", "tables linked\nby keys"), ("4  Measures", "formulas that\nrecalculate", "aggregation\nfunctions"),
             ("5  Visuals", "charts, cards,\ntables", "matplotlib,\nplotly"), ("6  Report", "one page,\nfilters", "figure + text"),
             ("7  Publishing", "sharing and\naccess", "file, server,\nemail"), ("8  Refresh", "scheduled\nrecalculation", "scheduled script")]
    for i, (t, bi, py) in enumerate(steps):
        col, row = i % 4, i // 4
        x, y = 0.02 + col * 0.245, 0.55 - row * 0.52
        _box(ax, x, y + 0.23, 0.19, 0.14, t, fc="#eef4fc", bold=True, fs=9)
        _box(ax, x, y + 0.12, 0.19, 0.09, bi, fc="white", ec=GRAY2, fs=8)
        _box(ax, x, y + 0.01, 0.19, 0.09, py, fc="#fdf1ec", ec=S.ORANGE, fs=8)
        if col < 3:
            _arrow(ax, x + 0.202, y + 0.3, x + 0.235, y + 0.3)
    ax.text(0.01, 1.045, "The flow of a dashboard tool (top: steps; middle: what the tool does; bottom: the equivalent by hand)", fontsize=8.5, va="top", color=S.INK2)
    S.save(fig, "ch02-bi-flow.png")


def fig_star(star):
    S.setup()
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    f = star["fact_sales"]
    _box(ax, 0.33, 0.39, 0.34, 0.22, f"fact_sales\n{len(f):,} rows" + "\n\nline_id, order_id\nquantity, price, amount, margin", fc="#eef4fc", ec=S.BLUE, bold=False, fs=9)
    dims = {"dim_date": (0.02, 0.76, "date", star["dim_date"]), "dim_product": (0.68, 0.76, "product_id", star["dim_product"]), "dim_customer": (0.02, 0.03, "customer_id", star["dim_customer"]), "dim_channel": (0.68, 0.03, "channel", star["dim_channel"])}
    for name, (x, y, key, t) in dims.items():
        cols = ", ".join(t.columns[1:3])
        _box(ax, x, y, 0.30, 0.21, f"{name}\n{len(t):,} rows" + f"\nkey: {key}\n{cols}…", fc="#e9f7f1", ec=S.AQUA, fs=8.2)
    for (x1, y1, x2, y2, lab, top) in [(0.17, 0.75, 0.40, 0.62, "date", True), (0.83, 0.75, 0.60, 0.62, "product_id", True), (0.17, 0.25, 0.40, 0.38, "customer_id", False), (0.83, 0.25, 0.60, 0.38, "channel", False)]:
        left, h = x1 < x2, 1 if top else -1
        ax.plot([x1, x2], [y1, y2], color=S.MUTED, lw=1.3)
        ax.text((x1 + x2) / 2 + (0.02 if left else -0.02), (y1 + y2) / 2 + 0.01 * h, lab, fontsize=8.5, color=S.INK2, ha="left" if left else "right", va="bottom" if top else "top")
        ax.text(x1 - (0.015 if left else -0.015), y1 - 0.035 * h, "1", fontsize=10, weight="bold", color=GREEN_TEXT, ha="center", va="center")
        ax.text(x2 + (0.02 if left else -0.02), y2 + 0.03 * h, "n", fontsize=10, weight="bold", color=S.BLUE, ha="center", va="center")
    S.save(fig, "ch02-star-schema.png")


def fig_visuals(d):
    S.setup()
    fig, axs = plt.subplots(2, 3, figsize=(9.4, 5.6))
    sales = d["sales"]; f25 = sales[sales["year"] == 2025]
    w = weekly_series(d)
    ax = axs[0, 0]; ax.axis("off")
    ax.text(0.5, 0.62, f"${f25['amount'].sum() / 1e6:.2f} million", ha="center", fontsize=22, color=S.BLUE, weight="bold")
    ax.text(0.5, 0.28, "2025 revenue", ha="center", fontsize=9)
    ax.set_title("Card: one number, read at a glance", loc="left", fontsize=9)
    ax = axs[0, 1]; cat = f25.groupby("category")["amount"].sum().sort_values()
    ax.barh(cat.index, cat.values / 1000, color=S.BLUE); ax.set_title("Bars: compare categories", loc="left", fontsize=9); ax.set_xlabel("$ thousand", fontsize=8); ax.grid(axis="y", visible=False); ax.tick_params(labelsize=8)
    ax = axs[0, 2]; ax.plot(w.index[-52:], w["revenue"].iloc[-52:] / 1000, color=S.BLUE, lw=1.6); ax.set_title("Line: follow a trend", loc="left", fontsize=9); ax.tick_params(labelsize=7); ax.set_ylabel("$ thousand / week", fontsize=8)
    ax.tick_params(axis="x", rotation=30)
    ax = axs[1, 0]; ax.axis("off")
    t = f25.groupby(["category", "channel"])["amount"].sum().unstack() / 1000
    cell = [[f"{v:,.0f}" for v in r] for r in t.values]
    tb = ax.table(cellText=cell, rowLabels=t.index, colLabels=t.columns, loc="center", cellLoc="right"); tb.auto_set_font_size(False); tb.set_fontsize(7.5); tb.scale(1, 1.25)
    for c in tb.get_celld().values():
        c.set_edgecolor(GRAY2)
    ax.set_title("Table: look up an exact value\n($ thousand)", loc="left", fontsize=9)
    ax = axs[1, 1]; g = f25.groupby("order_id").agg(n=("quantity", "sum"), m=("amount", "sum")); g = g.sample(1500, random_state=1)
    ax.scatter(g["n"] + np.random.default_rng(0).uniform(-0.2, 0.2, len(g)), g["m"], s=6, color=S.VIOLET, alpha=0.35); ax.set_title("Scatter plot: see a relationship", loc="left", fontsize=9); ax.set_xlabel("items in the order", fontsize=8); ax.set_ylabel("order value ($)", fontsize=8); ax.tick_params(labelsize=8)
    ax = axs[1, 2]; p = f25.groupby(["channel", "category"])["amount"].sum().unstack(); p = p.div(p.sum(axis=1), axis=0) * 100
    bottom = np.zeros(len(p)); cols = [S.BLUE, S.ORANGE, S.AQUA, S.VIOLET, S.RED, S.MUTED]
    for c, col in zip(p.columns, cols):
        ax.bar(p.index, p[c], bottom=bottom, color=col, label=c); bottom += p[c].values
    ax.set_title("100% bars: compare shares", loc="left", fontsize=9); ax.set_ylabel("% of revenue", fontsize=8); ax.legend(fontsize=7, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.12)); ax.tick_params(labelsize=8); ax.grid(axis="x", visible=False)
    fig.tight_layout()
    S.save(fig, "ch02-visuals.png")


def fig_marks(d):
    S.setup()
    f25 = d["sales"][d["sales"]["year"] == 2025]
    t = (f25.groupby(["category", "channel"])["amount"].sum().unstack() / 1000)[["Shop", "Website", "Social"]]
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.8))
    ax = axs[0]; x = np.arange(len(t)); w = 0.27
    for i, (c, col) in enumerate(zip(t.columns, [S.BLUE, S.ORANGE, S.AQUA])):
        ax.bar(x + (i - 1) * w, t[c], w, color=col, label=c)
    ax.set_xticks(x); ax.set_xticklabels(t.index, rotation=35, ha="right", fontsize=8); ax.legend(fontsize=7); ax.set_title("Position (bar length)", loc="left", fontsize=9); ax.set_ylabel("$ thousand", fontsize=8); ax.tick_params(axis="y", labelsize=8); ax.grid(axis="x", visible=False)
    ax = axs[1]; im = ax.imshow(t.values, cmap=S.SEQ, aspect="auto")
    ax.set_xticks(range(3)); ax.set_xticklabels(t.columns, fontsize=8); ax.set_yticks(range(len(t))); ax.set_yticklabels(t.index, fontsize=8); ax.grid(False)
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            ax.text(j, i, f"{t.values[i, j]:.0f}", ha="center", va="center", fontsize=7.5, color="white" if t.values[i, j] > t.values.max() * 0.55 else S.INK)
    ax.set_title("Color (intensity), $ thousand", loc="left", fontsize=9)
    ax = axs[2]
    for j, c in enumerate(t.columns):
        ax.scatter([j] * len(t), range(len(t)), s=t[c] * 4.5, color=[S.BLUE, S.ORANGE, S.AQUA][j], alpha=0.7)
    ax.set_xticks(range(3)); ax.set_xticklabels(t.columns, fontsize=8); ax.set_yticks(range(len(t))); ax.set_yticklabels(t.index, fontsize=8); ax.set_xlim(-0.6, 2.6); ax.set_ylim(-0.7, len(t) - 0.3); ax.invert_yaxis()
    ax.set_title("Size (area of the circle)", loc="left", fontsize=9)
    fig.tight_layout()
    S.save(fig, "ch02-marks.png")


def _kpi_card(ax, x, y, w, h, title, value, delta, ok=None, note=None):
    col = S.INK2 if ok is None else (GREEN_TEXT if ok else RED_TEXT)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.003,rounding_size=0.01", fc="white", ec=GRAY2, lw=1))
    ax.text(x + 0.012, y + h - 0.02, title, fontsize=8.2, va="top", color=S.INK2)
    ax.text(x + 0.012, y + h * 0.52, value, fontsize=13.5, va="center", color=S.INK, weight="bold")
    ax.text(x + 0.012, y + 0.012, delta, fontsize=7.8, va="bottom", color=col, linespacing=1.25)


def fig_cluttered_vs_ordered():
    S.setup()
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.4))
    rng = np.random.default_rng(3)
    ax = axs[0]; ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.set_title("A dashboard that drowns you (14 items, 9 colors)", loc="left", fontsize=9)
    ax.add_patch(Rectangle((0, 0), 1, 1, fc="white", ec=GRAY2))
    cols = ["#e34948", "#eb6834", "#e0a100", "#1baf7a", "#2a78d6", "#4a3aa7", "#d63384", "#17a2b8", "#6f42c1"]
    names = ["3D pie", "gauge", "line", "bars", "40-row table", "map", "gauge", "pie", "line", "bars", "scatter", "table", "gauge", "bars"]
    k = 0
    for r in range(4):
        for c in range(4):
            if k >= 14:
                break
            ax.add_patch(Rectangle((0.02 + c * 0.24, 0.76 - r * 0.24), 0.22, 0.2, fc=cols[k % 9], alpha=0.35, ec=cols[k % 9]))
            ax.text(0.13 + c * 0.24, 0.86 - r * 0.24, names[k], ha="center", va="center", fontsize=8)
            k += 1
    ax = axs[1]; ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.set_title("The same subject, tidied up (6 numbers, 3 charts, 1 alert color)", loc="left", fontsize=9)
    ax.add_patch(Rectangle((0, 0), 1, 1, fc="white", ec=GRAY2))
    for i in range(6):
        ax.add_patch(Rectangle((0.02 + i * 0.16, 0.72), 0.14, 0.24, fc="#eef4fc", ec=S.BLUE)); ax.text(0.09 + i * 0.16, 0.84, "number", ha="center", fontsize=8)
    ax.add_patch(Rectangle((0.02, 0.38), 0.58, 0.27, fc="#f5f5f2", ec=GRAY2)); ax.text(0.31, 0.51, "52-week trend", ha="center", fontsize=8)
    ax.add_patch(Rectangle((0.02, 0.1), 0.58, 0.25, fc="#f5f5f2", ec=GRAY2)); ax.text(0.31, 0.225, "deliveries and limits", ha="center", fontsize=8)
    ax.add_patch(Rectangle((0.63, 0.38), 0.35, 0.27, fc="#f5f5f2", ec=GRAY2)); ax.text(0.805, 0.51, "by channel", ha="center", fontsize=8)
    ax.add_patch(Rectangle((0.63, 0.1), 0.35, 0.25, fc="#fdecec", ec=S.RED)); ax.text(0.805, 0.225, "alerts", ha="center", fontsize=8, color=RED_TEXT)
    fig.tight_layout()
    S.save(fig, "ch02-cluttered-ordered.png")


def fig_layout():
    S.setup()
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.06); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 1, 1, fc="white", ec=GRAY2))
    zones = [(0.02, 0.76, 0.96, 0.2, "1  Key numbers (the most important one at top left)", "#eef4fc", S.BLUE), (0.02, 0.28, 0.6, 0.44, "2  Trend (where are we heading?)", "#f5f5f2", GRAY2),
             (0.64, 0.28, 0.34, 0.44, "3  Breakdown (where?)", "#f5f5f2", GRAY2), (0.02, 0.03, 0.96, 0.21, "4  Alerts and detail (what should we do?)", "#fdecec", S.RED)]
    for x, y, w, h, t, fc, ec in zones:
        low = t[0] in "23"                            # labels of the middle zones at the bottom: the reading arrow does not cross them
        ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=1.2)); ax.text(x + 0.012, y + 0.025 if low else y + h - 0.025, t, fontsize=9, va="bottom" if low else "top", color=S.INK)
    for (x1, y1, x2, y2) in [(0.1, 0.8, 0.92, 0.8), (0.92, 0.79, 0.12, 0.47), (0.12, 0.45, 0.9, 0.12)]:
        _arrow(ax, x1, y1, x2, y2, c=S.ORANGE)
    ax.text(0.5, 1.02, "\"Z\" reading path", ha="center", va="center", fontsize=9, color=S.ORANGE)
    S.save(fig, "ch02-layout.png")


def fig_levels():
    S.setup()
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.5))
    for i, (ax, t, sub) in enumerate(zip(axs, ["Overview", "Analysis", "Detail"], ["6 numbers, 3 charts: \"where do we stand?\"", "filters, comparisons: \"where is the gap?\"", "the list of rows: \"which orders?\""])):
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.add_patch(Rectangle((0, 0), 1, 1, fc="white", ec=GRAY2))
        ax.set_title(f"{i + 1}  {t}", loc="left", fontsize=10)
        if i == 0:
            for j in range(6):
                ax.add_patch(Rectangle((0.04 + j * 0.155, 0.74), 0.14, 0.2, fc="#eef4fc", ec=S.BLUE))
            ax.add_patch(Rectangle((0.04, 0.4), 0.6, 0.27, fc="#f5f5f2", ec=GRAY2)); ax.add_patch(Rectangle((0.67, 0.4), 0.285, 0.27, fc="#f5f5f2", ec=GRAY2))
            ax.add_patch(Rectangle((0.04, 0.08), 0.43, 0.27, fc="#f5f5f2", ec=GRAY2)); ax.add_patch(Rectangle((0.5, 0.08), 0.455, 0.27, fc="#fdecec", ec=S.RED)); ax.text(0.7275, 0.215, "alerts", ha="center", va="center", fontsize=7.5)
        elif i == 1:
            ax.add_patch(Rectangle((0.04, 0.82), 0.92, 0.12, fc="#fff7e0", ec="#e0a100")); ax.text(0.5, 0.88, "filters: period, channel, category", ha="center", va="center", fontsize=7.5)
            ax.add_patch(Rectangle((0.04, 0.1), 0.44, 0.65, fc="#f5f5f2", ec=GRAY2)); ax.add_patch(Rectangle((0.52, 0.1), 0.44, 0.65, fc="#f5f5f2", ec=GRAY2))
        else:
            for j in range(9):
                ax.add_patch(Rectangle((0.04, 0.82 - j * 0.085), 0.92, 0.07, fc="#f5f5f2" if j % 2 else "white", ec=GRAY2))
        ax.text(0.5, -0.06, sub, ha="center", fontsize=7.8, va="top", color=S.INK2)
    for a, b in [(0, 1), (1, 2)]:
        fig.text((a + 1) / 3 - 0.006, 0.52, "▶", fontsize=16, color=S.ORANGE, ha="center")
    fig.tight_layout()
    S.save(fig, "ch02-levels.png")


def fig_process():
    S.setup()
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    steps = ["Interview", "Paper\nsketch", "Prototype", "Five-second\ntest", "Publishing", "Usage\nmeasurement"]
    for i, t in enumerate(steps):
        x = 0.02 + i * 0.168
        _box(ax, x, 0.5, 0.12, 0.28, t, fc="#eef4fc", fs=8.5)
        if i < len(steps) - 1:
            _arrow(ax, x + 0.132, 0.64, x + 0.157, 0.64)
    ax.add_patch(FancyArrowPatch((0.584, 0.48), (0.248, 0.48), connectionstyle="arc3,rad=-0.35", arrowstyle="-|>", mutation_scale=12, lw=1.4, color=S.ORANGE))
    ax.text(0.416, 0.17, "go back as long as the user does not get it in 5 seconds", ha="center", fontsize=8.5, color=S.ORANGE)
    S.save(fig, "ch02-process.png")


def fig_owner_page(d, start="2025-12-22"):
    """THE owner's dashboard page (figure of the book); returns a dictionary of the values displayed"""
    S.setup()
    start = pd.Timestamp(start)
    kp, w = week_kpis(d, start)
    cur, prev = kp["this_week"], kp["last_year"]
    fig = plt.figure(figsize=(11, 7.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 1, 1, fc="#f6f6f3"))
    ax.text(0.02, 0.965, "The shop: where do we stand?", fontsize=15, weight="bold", color=S.INK, va="center")
    end = start + pd.Timedelta(days=6)
    ax.text(0.02, 0.93, f"Week of December {start.day} to {end.day}, 2025 (Monday to Sunday) · simulated data, refreshed on December 31, 2025 · definitions: see the KPI dictionary", fontsize=8.6, color=S.INK2, va="center")
    # cards
    def delta(a, b, fmt="%", inverse=False):
        if b is None or pd.isna(b):
            return "no history", None
        v = (a / b - 1) * 100 if fmt == "%" else (a - b) * 100
        ok = (v >= 0) != inverse
        return (f"{v:+.1f}% vs last year" if fmt == "%" else f"{v:+.1f} pts vs last year"), ok
    cards = []
    dd, ok = delta(cur["revenue"], prev["revenue"]); cards.append(("Revenue", f"${cur['revenue']:,.0f}", dd, ok))
    dd, ok = delta(cur["orders"], prev["orders"]); cards.append(("Orders", f"{cur['orders']:.0f}", dd, ok))
    dd, ok = delta(cur["order_value"], prev["order_value"]); cards.append(("Average order value", f"${cur['order_value']:.2f}", dd, ok))
    dd, ok = delta(cur["margin_rate"], prev["margin_rate"], "pts"); cards.append(("Gross margin rate", f"{cur['margin_rate'] * 100:.1f}%", dd, ok))
    dd, ok = delta(cur["on_time"], prev["on_time"], "pts")
    mh, loh, _ = limits(w["on_time"], start)
    if cur["on_time"] < loh:                       # below its usual limits: the card turns red, whatever the comparison with last year
        ok, dd = False, f"usual: {mh * 100:.0f}%\n{dd}"
    cards.append(("On-time deliveries", f"{cur['on_time'] * 100:.0f}%", dd, ok))
    m, lo, hi = limits(w["conversion"], start)
    cards.append(("Website conversion", f"{cur['conversion'] * 100:.1f}%", "no history\nbefore 2025", None))
    for i, (t, v, dl, ok) in enumerate(cards):
        _kpi_card(ax, 0.02 + i * 0.1625, 0.77, 0.152, 0.13, t, v, dl, ok)
    # 52-week trend
    a1 = fig.add_axes([0.05, 0.38, 0.52, 0.30]); ws = w[["revenue"]].copy(); cur52 = ws.loc[start - pd.Timedelta(weeks=51):start, "revenue"] / 1000
    before = ws["revenue"].shift(52).loc[cur52.index] / 1000
    a1.plot(cur52.index, before.values, color=S.MUTED, lw=1.4, label="same week, last year"); a1.plot(cur52.index, cur52.values, color=S.BLUE, lw=2, label="2025")
    a1.set_title("Revenue by week ($ thousand)", loc="left", fontsize=9.5); a1.legend(fontsize=8.5, loc="upper left"); a1.tick_params(labelsize=8.5, labelcolor=S.INK2)
    # by channel
    a2 = fig.add_axes([0.65, 0.37, 0.31, 0.31]); sales = d["sales"]
    def channel(a, b):
        return sales[(sales["order_date"] >= a) & (sales["order_date"] <= b)].groupby("channel")["amount"].sum().reindex(["Shop", "Website", "Social"]) / 1000
    c1, c0 = channel(start, start + pd.Timedelta(days=6)), channel(start - pd.Timedelta(days=364), start - pd.Timedelta(days=358))
    x = np.arange(3); a2.bar(x - 0.2, c0.values, 0.38, color=S.MUTED, label="last year"); a2.bar(x + 0.2, c1.values, 0.38, color=S.BLUE, label="this week")
    a2.set_xticks(x); a2.set_xticklabels(c1.index); a2.set_title("By channel ($ thousand)", loc="left", fontsize=9.5); a2.set_ylim(0, 1.25 * max(c0.max(), c1.max())); a2.legend(fontsize=8.5, loc="upper right"); a2.grid(axis="x", visible=False); a2.tick_params(labelsize=8.5, labelcolor=S.INK2)
    # on-time deliveries with limits
    a3 = fig.add_axes([0.05, 0.06, 0.38, 0.22]); lh = w["on_time"].dropna().iloc[-26:] * 100; m, lo, hi = limits(w["on_time"], start)
    a3.plot(lh.index, lh.values, color=S.BLUE, marker="o", ms=3); a3.axhline(m * 100, color=S.MUTED, lw=1); a3.axhline(lo * 100, color=S.RED, lw=1, ls="--")
    right = a3.get_yaxis_transform(); a3.text(1.01, m * 100, f"usual\n{m * 100:.0f}%", transform=right, fontsize=8.5, color=S.INK2, va="center"); a3.text(1.01, lo * 100, f"limit\n{lo * 100:.0f}%", transform=right, fontsize=8.5, color=RED_TEXT, va="center")
    a3.set_title("On-time deliveries (%), last 26 weeks", loc="left", fontsize=9.5); a3.tick_params(labelsize=8.5, labelcolor=S.INK2)
    # alerts
    ax.add_patch(Rectangle((0.5, 0.06), 0.46, 0.22, fc="#fdecec", ec=S.RED, lw=1.1)); ax.text(0.51, 0.265, "To look at this week", fontsize=9.5, weight="bold", color=RED_TEXT, va="top")
    alerts = []
    for name, col, fmt, low in (("On-time deliveries", "on_time", "{:.0f}%", True), ("Website conversion", "conversion", "{:.1f}%", True), ("Stockouts on the 20 tracked products", "stockout", "{:.0f}%", False)):
        m, lo, hi = limits(w[col], start); v = cur[col]
        if (low and v < lo) or ((not low) and v > hi):
            alerts.append(f"• {name}: {fmt.format(v * 100)} (usual: {fmt.format(m * 100)})")
    if not alerts:
        alerts = ["• no metric outside its limits"]
    for i, t in enumerate(alerts):
        ax.text(0.51, 0.222 - i * 0.045, t, fontsize=9, color=S.INK, va="top")
    ax.text(0.51, 0.09, "Alert threshold: mean of the previous 26 weeks ± 3 standard deviations.", fontsize=8, color=S.INK2, va="bottom")
    S.save(fig, "ch02-dashboard.png")
    return {"cards": cards, "alerts": alerts}


def fig_bi_comparison():
    S.setup()
    fig, ax = plt.subplots(figsize=(7.4, 5.0))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.axhline(5, color=GRAY2, lw=1); ax.axvline(5, color=GRAY2, lw=1)
    pts = {"Power BI": (7.6, 7.3), "Tableau": (8.6, 5.9), "Qlik": (6.2, 7.8), "Looker": (3.0, 8.0), "Metabase": (6.5, 2.6), "Superset": (3.4, 3.4)}
    for k, (x, y) in pts.items():
        ax.scatter(x, y, s=260, color=S.BLUE, alpha=0.75, zorder=3); ax.text(x, y - 0.75, k, ha="center", fontsize=9)
    ax.set_xlabel("← work mostly through code and modeling  ·  work mostly through clicks and drag-and-drop →", fontsize=8.5)
    ax.set_ylabel("← free use,                                          governed use, →\nfor analysts                               for a whole company", fontsize=8.5)
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    ax.set_title("Indicative positioning, from the public documentation: a tendency,\nnot a measurement (to be checked)", fontsize=8.5, loc="left")
    S.save(fig, "ch02-bi-positioning.png")


def fig_dax(d):
    S.setup()
    t = revenue_by_month(d)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    ax = axs[0]; months = np.arange(1, 13)
    ax.plot(months, t[2024] / 1000, color=S.MUTED, label="2024 (same period last year)"); ax.plot(months, t[2025] / 1000, color=S.BLUE, lw=2.2, label="2025")
    ax.set_xticks(months); ax.set_title("Monthly revenue ($ thousand)", loc="left", fontsize=9.5); ax.legend(fontsize=7.5)
    ax = axs[1]
    ax.plot(months, t[2024].cumsum() / 1000, color=S.MUTED); ax.plot(months, t[2025].cumsum() / 1000, color=S.BLUE, lw=2.2); ax.set_xticks(months); ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}"); ax.set_title("Year to date ($ thousand)", loc="left", fontsize=9.5)
    for ax in axs:
        ax.set_xlabel("month", fontsize=8.5); ax.tick_params(labelsize=8.5)
    fig.tight_layout()
    S.save(fig, "ch02-dax-last-year.png")


def fig_rls(d):
    S.setup()
    r = revenue_by_region(d) / 1000
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    axs[0].bar(r.index, r.values, color=S.BLUE); axs[0].set_title("Management's view: all regions", loc="left", fontsize=9)
    axs[1].bar(r.index, [r.values[0] if i == 0 else 0 for i in range(len(r))], color=S.BLUE); axs[1].set_title("The Region 1 manager's view (row filter)", loc="left", fontsize=9)
    for ax in axs:
        ax.tick_params(labelsize=8.5); ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("$ thousand (2025)", fontsize=8.5)
    fig.tight_layout()
    S.save(fig, "ch02-row-security.png")


def fig_other_tools():
    S.setup()
    fig, ax = plt.subplots(figsize=(9.2, 3.4))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    blocks = [("Semantic model", "centralized\ndefinitions"), ("Queries", "SQL on the source\nor in-memory copy"), ("Visuals and\ndashboards", "browser"), ("Governance", "access rights, versions,\naudit")]
    for i, (t, s) in enumerate(blocks):
        x = 0.02 + i * 0.245
        _box(ax, x, 0.35, 0.195, 0.35, t, fc="#eef4fc", bold=True, fs=9)
        ax.text(x + 0.0975, 0.28, s, ha="center", va="top", fontsize=8, color=S.INK2)
        if i < 3:
            _arrow(ax, x + 0.207, 0.52, x + 0.235, 0.52)
    ax.text(0.5, 0.92, "The four building blocks found, in different proportions, in every dashboard tool", ha="center", fontsize=9)
    S.save(fig, "ch02-bi-blocks.png")


def all_figures(d):
    star = star_schema(d)
    fig_flow(); fig_star(star); fig_visuals(d); fig_marks(d); fig_cluttered_vs_ordered(); fig_layout(); fig_levels(); fig_process()
    res = fig_owner_page(d); fig_bi_comparison(); fig_dax(d); fig_rls(d); fig_other_tools()
    return res
