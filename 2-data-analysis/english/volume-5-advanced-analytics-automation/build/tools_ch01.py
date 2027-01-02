#!/usr/bin/env python3
"""Tools for Chapter 1 (Volume V, Series 2): "Data Warehouses and Modeling".

- `Con`: a thin wrapper around a DuckDB connection, so that the book's ```sql blocks (run by fill.py with `pd.read_sql_query(…, con)`) work
  on DuckDB as they do on sqlite3 (`executescript`, `commit`, `cursor`).
- `open_db(D)`: an IN-MEMORY DuckDB database with the `src` schema (the shop's "operational database"; the shipping fees charged, absent from the previous
  volumes, are computed there by a simple, deterministic rule: free for store pickup or from $80 of order value, $5.90 for home delivery, $3.90 for a pickup point).
- `build_star(con)`: the complete script of the star schema (`dwh` schema), the "reference" version of the SQL shown in the book.
- `write_histories(D)`: writes `data/ch01-customer-history.csv` and `data/ch01-product-history.csv` (customers changing cities, products
  being reclassified; seed 8101). Usage: `python build/tools_ch01.py` (regenerates these two files).
- `fig_*` functions: the chapter's figures (diagrams drawn with matplotlib, no logo, no screenshot of a product).
No file is written outside `figures/`, `data/ch01-*`, and a temporary folder (TMPDIR) that is deleted after use.
"""
import os
import sys
import warnings

import duckdb
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings("ignore", message="pandas only supports SQLAlchemy")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")


class _Cursor:
    """The minimal cursor pandas expects: execute / description / fetchall / close."""

    def __init__(self, d):
        self.d = d
        self.description = None

    def execute(self, sql, *a):
        self.d.execute(sql, *a)
        self.description = self.d.description
        return self

    def fetchall(self):
        return self.d.fetchall()

    def fetchone(self):
        return self.d.fetchone()

    def close(self):
        pass


class Con:
    def __init__(self, d=None):
        self.d = d or duckdb.connect(":memory:")

    def cursor(self):
        return _Cursor(self.d)

    def execute(self, sql, *a):
        return self.d.execute(sql, *a)

    def executescript(self, sql):
        self.d.execute(sql)

    def sql(self, sql):
        return self.d.sql(sql)

    def df(self, sql):
        return self.d.execute(sql).df()

    def commit(self):
        pass

    def close(self):
        self.d.close()


def open_db(D=DATA):
    """In-memory database with the `src` schema (a copy of the operational database); returns a `Con`."""
    con = Con()
    con.executescript("CREATE SCHEMA src")
    for t in ["customers", "products", "order_lines", "returns", "deliveries", "daily_stock"]:
        con.executescript(f"CREATE TABLE src.{t} AS SELECT * FROM read_csv_auto('{D}/{t}.csv')")
    con.executescript(f"""CREATE TABLE src.orders AS
        SELECT o.*, CASE WHEN o.delivery_mode = 'Store pickup' OR t.total >= 80 THEN 0.0
                         WHEN o.delivery_mode = 'Home delivery' THEN 5.9 ELSE 3.9 END AS shipping_fee
        FROM read_csv_auto('{D}/orders.csv') o
        JOIN (SELECT order_id, SUM(amount) AS total FROM src.order_lines GROUP BY 1) t USING (order_id)""")
    con.executescript(f"CREATE TABLE src.income_statement AS SELECT * FROM read_csv_auto('{D}/monthly_income_statement.csv')")
    return con



SQL_STAR = [
    "CREATE SCHEMA IF NOT EXISTS dwh",
    """CREATE TABLE dwh.dim_date AS
        SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER) AS date_key, CAST(d AS DATE) AS date,
               year(d) AS year, quarter(d) AS quarter, month(d) AS month,
               strftime(d, '%Y-%m') AS year_month, isodow(d) AS weekday, isodow(d) >= 6 AS is_weekend
        FROM generate_series(DATE '2023-01-01', DATE '2025-12-31', INTERVAL 1 DAY) AS t(d)""",
    """CREATE TABLE dwh.dim_product AS
        SELECT 0 AS product_key, -1 AS product_id, 'unknown' AS product_name, 'unknown' AS category, 'unknown' AS supplier, NULL AS list_price
        UNION ALL
        SELECT row_number() OVER (ORDER BY product_id), product_id, product_name, category, supplier, selling_price FROM src.products""",
    """CREATE TABLE dwh.dim_customer AS
        SELECT 0 AS customer_key, -1 AS customer_id, 'unknown' AS city, 'unknown' AS acquisition_channel, 'unknown' AS loyalty_card, NULL AS signup_year,
               'unknown' AS age_band
        UNION ALL
        SELECT row_number() OVER (ORDER BY customer_id), customer_id, city, acquisition_channel, CASE WHEN loyalty_card = 1 THEN 'Loyalty card' ELSE 'No card' END,
               year(signup_date),
               CASE WHEN 2025 - birth_year < 30 THEN 'under 30' WHEN 2025 - birth_year < 45 THEN '30-44'
                    WHEN 2025 - birth_year < 60 THEN '45-59' ELSE '60 and over' END
        FROM src.customers""",
    """CREATE TABLE dwh.dim_channel AS
        SELECT row_number() OVER (ORDER BY channel, delivery_mode) AS channel_key, channel, delivery_mode
        FROM (SELECT DISTINCT channel, delivery_mode FROM src.orders)""",
    """CREATE TABLE dwh.dim_promotion AS
        SELECT 1 AS promo_key, 'No code' AS promo_code, 'No promotion' AS promo_family
        UNION ALL SELECT 2, 'SALE', 'Seasonal' UNION ALL SELECT 3, 'LOYALTY', 'Retention' UNION ALL SELECT 4, 'HELLO', 'Acquisition'""",
    """CREATE TABLE dwh.dim_carrier AS
        SELECT row_number() OVER (ORDER BY carrier) AS carrier_key, carrier FROM (SELECT DISTINCT carrier FROM src.deliveries)""",
    """CREATE TABLE dwh.fact_sales AS
        SELECT l.line_id, l.order_id,
               CAST(strftime(CAST(o.order_date AS DATE), '%Y%m%d') AS INTEGER) AS date_key,
               k.customer_key, p.product_key, ch.channel_key, pr.promo_key,
               l.quantity, l.unit_price, l.discount_pct,
               l.amount AS amount_with_tax, l.amount / 1.2 AS amount_before_tax, l.quantity * sp.purchase_cost AS purchase_cost
        FROM src.order_lines l
        JOIN src.orders o USING (order_id)
        JOIN src.products sp USING (product_id)
        JOIN dwh.dim_customer k ON k.customer_id = o.customer_id
        JOIN dwh.dim_product p ON p.product_id = l.product_id
        JOIN dwh.dim_channel ch ON ch.channel = o.channel AND ch.delivery_mode = o.delivery_mode
        JOIN dwh.dim_promotion pr ON pr.promo_code = COALESCE(o.promo_code, 'No code')""",
    """CREATE TABLE dwh.fact_orders AS
        SELECT o.order_id, CAST(strftime(CAST(o.order_date AS DATE), '%Y%m%d') AS INTEGER) AS date_key, k.customer_key, ch.channel_key, pr.promo_key,
               COUNT(*) AS line_count, SUM(l.amount) AS amount_with_tax, MAX(o.shipping_fee) AS shipping_fee
        FROM src.orders o JOIN src.order_lines l USING (order_id)
        JOIN dwh.dim_customer k ON k.customer_id = o.customer_id
        JOIN dwh.dim_channel ch ON ch.channel = o.channel AND ch.delivery_mode = o.delivery_mode
        JOIN dwh.dim_promotion pr ON pr.promo_code = COALESCE(o.promo_code, 'No code')
        GROUP BY ALL""",
    """CREATE TABLE dwh.fact_returns AS
        SELECT r.return_id, r.line_id, CAST(strftime(CAST(r.return_date AS DATE), '%Y%m%d') AS INTEGER) AS date_key,
               v.date_key AS sale_date_key, v.customer_key, v.product_key, v.channel_key, r.reason, r.refund_amount
        FROM src.returns r JOIN dwh.fact_sales v USING (line_id)""",
    """CREATE TABLE dwh.fact_deliveries AS
        SELECT l.order_id, ch.channel_key, t.carrier_key,
               CAST(strftime(CAST(l.order_date AS DATE), '%Y%m%d') AS INTEGER) AS order_date_key,
               CAST(strftime(CAST(l.ship_date AS DATE), '%Y%m%d') AS INTEGER) AS ship_date_key,
               CAST(strftime(CAST(l.delivery_date AS DATE), '%Y%m%d') AS INTEGER) AS delivery_date_key,
               date_diff('day', CAST(l.order_date AS DATE), CAST(l.ship_date AS DATE)) AS prep_days,
               date_diff('day', CAST(l.ship_date AS DATE), CAST(l.delivery_date AS DATE)) AS transit_days,
               date_diff('day', CAST(l.order_date AS DATE), CAST(l.delivery_date AS DATE)) AS total_days,
               l.promised_days, l.late, l.damaged
        FROM src.deliveries l JOIN dwh.dim_channel ch ON ch.channel = l.channel AND ch.delivery_mode = l.delivery_mode
        JOIN dwh.dim_carrier t ON t.carrier = l.carrier""",
    """CREATE TABLE dwh.fact_stock AS
        SELECT CAST(strftime(CAST(s.date AS DATE), '%Y%m%d') AS INTEGER) AS date_key, p.product_key, s.closing_stock, s.demand, s.stockout, s.reorder_point
        FROM src.daily_stock s JOIN dwh.dim_product p USING (product_id)""",
]


def sql_for(table):
    """The reference statement that creates `dwh.<table>`."""
    return next(s for s in SQL_STAR if f"CREATE TABLE dwh.{table} AS" in s)


def build_star(con):
    for s in SQL_STAR:
        con.executescript(s)
    return con


# ----------------------------------------------------------------------------------------------------- simulated histories (slowly changing dimensions)
def write_histories(D=DATA, seed=8101):
    """Versions of the customers' addresses (10% have moved) and product reclassifications (8 products on July 1, 2024). Fixed seed."""
    rng = np.random.default_rng(seed)
    cu = pd.read_csv(os.path.join(D, "customers.csv"), parse_dates=["signup_date"])
    cities = sorted(cu["city"].unique())
    weights = cu["city"].value_counts().reindex(cities).to_numpy() / len(cu)
    rows = []
    moved = rng.random(len(cu)) < 0.10
    for i, r in enumerate(cu.itertuples()):
        start = r.signup_date
        earliest = max(start, pd.Timestamp("2023-01-01")) + pd.Timedelta(days=60)
        days = (pd.Timestamp("2025-10-01") - earliest).days
        if moved[i] and days > 30:
            when = earliest + pd.Timedelta(days=int(rng.integers(0, days)))
            p = weights.copy()
            p[cities.index(r.city)] = 0
            previous = cities[rng.choice(len(cities), p=p / p.sum())]
            rows.append((r.customer_id, previous, start, when - pd.Timedelta(days=1), 0))
            rows.append((r.customer_id, r.city, when, pd.Timestamp("9999-12-31"), 1))
        else:
            rows.append((r.customer_id, r.city, start, pd.Timestamp("9999-12-31"), 1))
    h = pd.DataFrame(rows, columns=["customer_id", "city", "start_date", "end_date", "current"])
    for c in ["start_date", "end_date"]:
        h[c] = h[c].dt.strftime("%Y-%m-%d")
    h.to_csv(os.path.join(D, "ch01-customer-history.csv"), index=False)

    pr = pd.read_csv(os.path.join(D, "products.csv"))
    cats = sorted(pr["category"].unique())
    chosen = rng.choice(pr["product_id"].to_numpy(), 8, replace=False)
    rows = []
    for r in pr.itertuples():
        if r.product_id in chosen:
            others = [c for c in cats if c != r.category]
            previous = others[int(rng.integers(0, len(others)))]
            rows.append((r.product_id, previous, "2023-01-01", "2024-06-30", 0))
            rows.append((r.product_id, r.category, "2024-07-01", "9999-12-31", 1))
        else:
            rows.append((r.product_id, r.category, "2023-01-01", "9999-12-31", 1))
    pd.DataFrame(rows, columns=["product_id", "category", "start_date", "end_date", "current"]).to_csv(os.path.join(D, "ch01-product-history.csv"), index=False)
    return h



# ----------------------------------------------------------------------------------------------------- figures (drawn diagrams, no logo)
def _plt():
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    import style
    style.setup()
    return plt, FancyBboxPatch, style


def _canvas(plt, w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w * 10)
    ax.set_ylim(0, h * 10)
    ax.axis("off")
    ax.grid(False)
    return fig, ax


def _box(ax, FBP, x, y, w, h, title, body=(), fc="#ffffff", ec="#52514e", tc="#0b0b0b", fs=9.5, lw=1.2, italic=False):
    ax.add_patch(FBP((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=1.2", fc=fc, ec=ec, lw=lw))
    if title:
        ax.text(x + w / 2, y + h - 2.2, title, ha="center", va="top", fontsize=fs, fontweight="bold", color=tc)
    for i, l in enumerate(body):
        ax.text(x + 1.6, y + h - 6.6 - i * 3.5, l, ha="left", va="top", fontsize=fs - 1.6, color="#2b2a28", style="italic" if italic else "normal")


def _arrow(ax, x0, y0, x1, y1, col="#52514e", txt=None, ls="-", lw=1.4, fs=8.2, dy=1.6, style="-|>"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle=style, color=col, lw=lw, ls=ls, shrinkA=0, shrinkB=0))
    if txt:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, txt, ha="center", va="bottom", fontsize=fs, color=col)


def fig_layers(name="ch01-layers.png"):
    plt, FBP, st = _plt()
    fig, ax = _canvas(plt, 11.0, 4.6)
    cols = [("#e9e8e2", "Sources", ["operational systems", "files, APIs", "(external)"]),
            ("#dbe9fb", "Staging area", ["raw, dated copy", "no business rule", "(src)"]),
            ("#cde2fb", "Warehouse", ["cleaned, modeled", "star schema", "(dwh)"]),
            ("#fbe3d6", "Data marts", ["by topic and users", "aggregates, views", "(mart)"]),
            ("#e1f3ea", "Uses", ["dashboard", "Excel workbook", "report, API"])]
    w, g, x = 19.0, 2.8, 2.0
    for i, (fc, t, l) in enumerate(cols):
        _box(ax, FBP, x, 14, w, 21, t, l, fc=fc, fs=10.5)
        if i < 4:
            _arrow(ax, x + w + 0.2, 24.5, x + w + g - 0.2, 24.5)
        x += w + g
    ax.text(2, 41.5, "Each arrow is a written, tested, and rerunnable process (ETL or ELT): Chapter 2.", fontsize=9.2, color="#52514e", ha="left")
    ax.text(2, 7, "The further right you go: the cleaner and better described the data, the less detail kept from each source, the closer to a decision.",
            fontsize=8.8, color="#52514e", ha="left")
    ax.text(2, 3.2, "Never fix a value by hand in the warehouse: fix the rule that produces it.", fontsize=8.8, color="#52514e", ha="left")
    st.save(fig, name)


def fig_star(name="ch01-star.png"):
    plt, FBP, st = _plt()
    fig, ax = _canvas(plt, 11.0, 7.4)
    center = (34, 22, 32, 27)
    _box(ax, FBP, *center, "fact_sales", ["one order line", "quantity, unit_price", "amount_with_tax", "amount_before_tax", "purchase_cost", "order_id (degenerate)"], fc="#fbe3d6", ec="#eb6834", lw=1.8, fs=10.5)
    dims = [("dim_date", ["date_key", "year, quarter, month", "year_month, weekday", "is_weekend"], 2, 52),
            ("dim_customer", ["customer_key", "city, age_band", "acquisition_channel", "loyalty_card"], 36, 52),
            ("dim_product", ["product_key", "product_name, category", "supplier", "list_price"], 70, 52),
            ("dim_channel", ["channel_key", "channel", "delivery_mode"], 2, -1),
            ("dim_promotion", ["promo_key", "promo_code", "promo_family"], 70, -1)]
    for t, l, x, y in dims:
        _box(ax, FBP, x, y, 28, 20, t, l, fc="#cde2fb", ec="#2a78d6", fs=10)
    for (t, l, x, y) in dims:
        bx, by = x + 14, y + (0 if y > 40 else 20)
        tx = np.clip(bx, 38, 62)
        ty = 49 if y > 40 else 22
        ax.annotate("", xy=(tx, ty), xytext=(bx, by), arrowprops=dict(arrowstyle="-", color="#2a78d6", lw=1.3))
    ax.text(50, 19.5, "5 foreign keys (surrogates):\ndate_key, customer_key, product_key,\nchannel_key, promo_key", fontsize=8.3, color="#52514e", ha="center", va="top")
    ax.set_ylim(-3, 74)
    st.save(fig, name)


def fig_snowflake(name="ch01-snowflake.png"):
    plt, FBP, st = _plt()
    fig, ax = _canvas(plt, 11.0, 4.3)
    ax.text(2, 41, "Star: the dimension is flat", fontsize=10.5, fontweight="bold", ha="left")
    _box(ax, FBP, 2, 18, 21, 18, "fact_sales", ["product_key", "amount_before_tax"], fc="#fbe3d6", ec="#eb6834")
    _box(ax, FBP, 30, 14, 22, 24, "dim_product", ["product_key", "product_name", "category", "family", "supplier"], fc="#cde2fb", ec="#2a78d6")
    _arrow(ax, 23.2, 27, 29.8, 27, style="-")
    ax.text(57, 41, "Snowflake: the dimension is normalized", fontsize=10.5, fontweight="bold", ha="left")
    _box(ax, FBP, 57, 18, 19, 18, "fact_sales", ["product_key", "amount_before_tax"], fc="#fbe3d6", ec="#eb6834", fs=9)
    _box(ax, FBP, 81, 22, 17, 18, "dim_product", ["product_key", "product_name", "category_key"], fc="#cde2fb", ec="#2a78d6", fs=9)
    _box(ax, FBP, 81, 0.5, 17, 16, "dim_category", ["category_key", "category", "family"], fc="#cde2fb", ec="#2a78d6", fs=9)
    _arrow(ax, 76.2, 27, 80.8, 30, style="-")
    _arrow(ax, 89.5, 21.8, 89.5, 16.7, style="-")
    ax.text(101, 24, "one more\njoin for\nevery\nquery", fontsize=8.6, color="#52514e", ha="left", va="center")
    ax.set_xlim(0, 114)
    st.save(fig, name)


def fig_four_revenues(vals, name="ch01-four-revenues.png"):
    plt, FBP, st = _plt()
    fig, ax = plt.subplots(figsize=(10.4, 3.8))
    names = list(vals)[::-1]
    v = [vals[k] for k in names]
    cols = [st.ORANGE if "query" in k else st.BLUE for k in names]
    ax.barh(names, [x / 1000 for x in v], color=cols, height=0.6)
    for i, x in enumerate(v):
        ax.text(x / 1000 + 8, i, f"{x / 1000:,.0f}", va="center", fontsize=9.5, color=st.INK)
    ax.set_xlim(0, max(v) / 1000 * 1.18)
    ax.set_xlabel("2025 revenue ($ thousand)")
    ax.grid(axis="y", visible=False)
    ax.set_title('Four "2025 revenues" for the same shop: three definitions and one mistake', loc="left", fontsize=10.5)
    st.save(fig, name)


def fig_revenue_by_category(df, name="ch01-revenue-category.png"):
    plt, FBP, st = _plt()
    fig, ax = plt.subplots(figsize=(10.4, 4.0))
    cols = [st.BLUE, st.ORANGE, st.AQUA, st.VIOLET, st.RED, st.MUTED]
    end = {c: df[c].iloc[-1] / 1000 for c in df.columns}
    pos, last = {}, -99
    for c in sorted(end, key=end.get):
        pos[c] = max(end[c], last + 2.6)
        last = pos[c]
    for c, color in zip(df.columns, cols):
        ax.plot(df.index, df[c] / 1000, color=color, lw=1.8, label=c)
        ax.text(len(df) - 0.6, pos[c], " " + c, va="center", fontsize=8.6, color=color)
    ax.set_xticks(range(0, len(df), 3))
    ax.set_xticklabels([df.index[i] for i in range(0, len(df), 3)], rotation=0, fontsize=8.4)
    ax.set_xlim(-0.5, len(df) + 3.2)
    ax.set_ylabel("Monthly revenue before tax\n($ thousand)")
    ax.set_title("Revenue before tax by category and by month, read from the star", loc="left", fontsize=10.5)
    st.save(fig, name)


def fig_fact_types(name="ch01-fact-types.png"):
    plt, FBP, st = _plt()
    fig, axes = plt.subplots(1, 3, figsize=(11.0, 3.9))
    rng = np.random.default_rng(3)
    ax = axes[0]
    t = np.sort(rng.uniform(0, 30, 16))
    ax.vlines(t, 0, rng.uniform(0.4, 1.0, 16), color=st.BLUE, lw=2)
    ax.set_title('Transaction\n"one row per event"', fontsize=9.6)
    ax.set_xlabel("time (irregular)")
    ax.set_yticks([])
    ax = axes[1]
    t = np.arange(0, 30, 3)
    ax.vlines(t, 0, [0.8, 0.7, 0.9, 0.6, 0.55, 0.65, 0.4, 0.5, 0.45, 0.7], color=st.AQUA, lw=3)
    ax.set_title('Periodic snapshot\n"one row per entity and per day"', fontsize=9.6)
    ax.set_xlabel("time (regular)")
    ax.set_yticks([])
    ax = axes[2]
    ax.set_xlim(-1.2, 10)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    ax.grid(False)
    milestones = ["order", "shipment", "delivery"]
    for row, n in enumerate([3, 2, 1]):
        y = 3.2 - row * 1.25
        for k in range(3):
            filled = k < n
            ax.add_patch(plt.Rectangle((0.2 + k * 3.2, y), 3.0, 0.8, fc=st.ORANGE if filled else "#ffffff", ec=st.ORANGE, lw=1.2, alpha=0.9 if filled else 1))
            if k == 0:
                ax.text(-0.1, y + 0.4, ["day 3", "day 2", "day 1"][row], ha="right", va="center", fontsize=8, color=st.MUTED)
            ax.text(1.7 + k * 3.2, y + 0.4, milestones[k] if filled else "(empty)", ha="center", va="center", fontsize=8.2, color="#ffffff" if filled else st.MUTED)
    ax.text(5, 0.25, "the same row is completed\nas the milestones go by", ha="center", va="center", fontsize=8.6, color=st.INK2)
    ax.set_title('Accumulating snapshot (milestones)\n"one row per process"', fontsize=9.6)
    fig.tight_layout()
    st.save(fig, name)


def fig_grain(n, name="ch01-grain.png"):
    plt, FBP, st = _plt()
    fig, ax = _canvas(plt, 11.0, 3.2)
    lab = [("order line", n[0], "#fbe3d6", "#eb6834", 22), ("order", n[1], "#cde2fb", "#2a78d6", 18), ("day", n[2], "#e1f3ea", "#1baf7a", 14)]
    x = 3
    for i, (t, c, fc, ec, h) in enumerate(lab):
        y = 15 - h / 2
        ax.add_patch(FBP((x, y), 28, h, boxstyle="round,pad=0.0,rounding_size=1.2", fc=fc, ec=ec, lw=1.4))
        ax.text(x + 14, 15 + 2.2, t, ha="center", va="center", fontsize=10.5, fontweight="bold", color="#0b0b0b")
        ax.text(x + 14, 15 - 2.6, f"{c:,} rows", ha="center", va="center", fontsize=10, color="#2b2a28")
        if i < 2:
            _arrow(ax, x + 28.6, 15, x + 36.4, 15, col="#52514e")
            ax.text(x + 32.5, 18.2, "roll up", ha="center", va="bottom", fontsize=8.6, color="#52514e")
        x += 36.5
    ax.text(3, 1.0, "Going from a fine grain to a coarse one is always possible; the reverse is impossible: the detail is lost.", fontsize=9, color="#52514e")
    ax.set_ylim(0, 28)
    st.save(fig, name)


def fig_scd2(name="ch01-scd2.png"):
    plt, FBP, st = _plt()
    import matplotlib.dates as md
    fig, axes = plt.subplots(2, 1, figsize=(10.4, 4.6), sharex=True, gridspec_kw={"height_ratios": [1, 1]})
    d = lambda s: pd.Timestamp(s)
    start, end_obs = d("2023-01-01"), d("2025-12-31")
    purchases = [d(x) for x in ["2023-03-12", "2023-09-30", "2024-02-18", "2024-05-02", "2024-11-21", "2025-04-09", "2025-10-14"]]
    move = d("2024-08-15")
    ax = axes[0]
    ax.barh([0], [(end_obs - start).days], left=[md.date2num(start)], height=0.5, color=st.ORANGE, alpha=0.9)
    ax.text(md.date2num(d("2024-07-01")), 0, 'Type 1: "City C" for the whole history (the old value is overwritten)', ha="center", va="center", color="white", fontsize=9)
    ax.set_yticks([])
    ax.set_title('A customer who changes cities on August 15, 2024: are all seven purchases "from City C"?', loc="left", fontsize=10)
    ax = axes[1]
    ax.barh([0], [(move - start).days], left=[md.date2num(start)], height=0.5, color=st.BLUE)
    ax.barh([0], [(end_obs - move).days], left=[md.date2num(move)], height=0.5, color=st.AQUA)
    ax.text(md.date2num(d("2023-11-01")), 0, "version 1: City A", ha="center", va="center", color="white", fontsize=9)
    ax.text(md.date2num(d("2025-03-01")), 0, "version 2: City C", ha="center", va="center", color="white", fontsize=9)
    ax.axvline(md.date2num(move), color=st.INK, lw=1)
    ax.text(md.date2num(move) + 6, 0.42, "move (August 15, 2024)", fontsize=8.4, va="bottom", ha="left")
    ax.set_yticks([])
    for a in axes:
        a.plot([md.date2num(x) for x in purchases], [-0.42] * len(purchases), "v", color=st.INK, ms=6)
        a.set_ylim(-0.6, 0.8)
        a.grid(False)
    axes[0].text(md.date2num(d("2023-01-10")), 0.42, "▼ = one purchase", fontsize=8.4, va="bottom")
    axes[1].xaxis_date()
    ticks = ["2023-01-01", "2023-07-01", "2024-01-01", "2024-07-01", "2025-01-01", "2025-07-01"]
    axes[1].set_xticks([md.date2num(d(x)) for x in ticks])
    axes[1].set_xticklabels(["Jan 2023", "Jul 2023", "Jan 2024", "Jul 2024", "Jan 2025", "Jul 2025"])
    axes[1].text(md.date2num(start), -1.0, "Type 2: one row per version, with its validity period; each purchase joins the version valid on that day", fontsize=9, ha="left", va="top", clip_on=False)
    fig.tight_layout()
    st.save(fig, name)


def fig_scd_effect(df, name="ch01-scd-effect.png"):
    plt, FBP, st = _plt()
    fig, ax = plt.subplots(figsize=(10.4, 3.8))
    x = np.arange(len(df))
    ax.bar(x - 0.2, df["type1"] / 1000, 0.4, color=st.ORANGE, label="type 1: current city")
    ax.bar(x + 0.2, df["type2"] / 1000, 0.4, color=st.BLUE, label="type 2: city at the time of purchase")
    ax.set_xticks(x)
    ax.set_xticklabels(df.index)
    ax.set_ylabel("2024 revenue with tax ($ thousand)")
    ax.legend(loc="upper right")
    ax.grid(axis="x", visible=False)
    ax.set_title("The same 2024 revenue by city, depending on how history is handled", loc="left", fontsize=10.5)
    st.save(fig, name)


def fig_bus(name="ch01-bus.png"):
    plt, FBP, st = _plt()
    procs = ["Sales (lines)", "Orders (headers)", "Returns", "Deliveries", "Daily stock", "Purchase orders"]
    dims = ["Date", "Customer", "Product", "Channel", "Promotion", "Carrier", "Supplier"]
    m = [[1, 1, 1, 1, 1, 0, 0], [1, 1, 0, 1, 1, 0, 0], [1, 1, 1, 1, 0, 0, 0], [1, 0, 0, 1, 0, 1, 0], [1, 0, 1, 0, 0, 0, 0], [1, 0, 1, 0, 0, 0, 1]]
    fig, ax = plt.subplots(figsize=(10.4, 3.9))
    ax.grid(False)
    for i, row in enumerate(m):
        for j, v in enumerate(row):
            ax.add_patch(plt.Rectangle((j, len(m) - 1 - i), 0.94, 0.88, fc=st.BLUE if v else "#f0efec", ec="white"))
            if v:
                ax.text(j + 0.47, len(m) - 1 - i + 0.44, "●", ha="center", va="center", color="white", fontsize=12)
    ax.set_xlim(0, len(dims))
    ax.set_ylim(0, len(m))
    ax.set_xticks([j + 0.47 for j in range(len(dims))])
    ax.set_xticklabels(dims, fontsize=9.2)
    ax.xaxis.tick_top()
    ax.set_yticks([len(m) - 1 - i + 0.44 for i in range(len(m))])
    ax.set_yticklabels(procs, fontsize=9.2)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    fig.text(0.01, -0.02, 'Columns: conformed dimensions (defined once, shared). Rows: measured processes (one fact table each). "Purchase orders": described, not built here.', fontsize=8.4, color=st.INK2)
    st.save(fig, name)


def fig_parquet(size, name="ch01-parquet.png"):
    plt, FBP, st = _plt()
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 3.8), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axes[0]
    s = size.sort_values()
    colors = [st.ORANGE if i == "amount_with_tax" else st.BLUE for i in s.index]
    ax.barh(s.index, s.values / 1024, color=colors, height=0.62)
    for i, v in enumerate(s.values):
        ax.text(v / 1024 + 4, i, f"{v / 1024:,.0f} KB" if v >= 1024 else "< 1 KB", va="center", fontsize=8.6)
    ax.set_xlim(0, s.max() / 1024 * 1.25)
    ax.set_xlabel("space taken by each column in the Parquet file (KB)")
    ax.grid(axis="y", visible=False)
    ax.set_title("Reading one column: read only its share", loc="left", fontsize=10)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.grid(False)
    for k, yr in enumerate([2023, 2024, 2025]):
        on = yr == 2025
        ax.add_patch(plt.Rectangle((0.3 + k * 3.2, 2.2), 2.9, 2.6, fc=st.AQUA if on else "#f0efec", ec=st.AQUA if on else st.AXIS, lw=1.5))
        ax.text(1.75 + k * 3.2, 3.5, f"year={yr}\n/…parquet", ha="center", va="center", fontsize=9, color="white" if on else st.MUTED)
    ax.text(5, 1.2, "WHERE year = 2025:\nonly the folder year=2025 is opened\n(partition pruning)", ha="center", va="center", fontsize=9, color=st.INK2)
    ax.set_title("Partitioning: leave the other years closed", loc="left", fontsize=10)
    fig.tight_layout()
    st.save(fig, name)


def fig_storage_compute(name="ch01-storage-compute.png"):
    plt, FBP, st = _plt()
    fig, ax = _canvas(plt, 11.0, 4.3)
    _box(ax, FBP, 3, 28, 24, 12, "Users", ["dashboards,", "notebooks, APIs"], fc="#e9e8e2")
    for i, (t, c, u) in enumerate([("Compute A", "#cde2fb", "finance team"), ("Compute B", "#cde2fb", "marketing team"), ("Compute C", "#cde2fb", "nightly load")]):
        _box(ax, FBP, 36, 32 - i * 10.5 + 5, 22, 8.5, t, [u], fc=c, ec="#2a78d6", fs=9.2)
        _arrow(ax, 27.2, 34, 35.8, 41.5 - i * 10.5 + 0.2, style="-|>", lw=1.0)
        _arrow(ax, 58.2, 41.2 - i * 10.5, 66.8, 25 + 2.0, style="-|>", lw=1.0)
    _box(ax, FBP, 67, 10, 28, 24, "Shared storage", ["files in columns,", "compressed, partitioned", "(object storage)"], fc="#fbe3d6", ec="#eb6834")
    ax.text(3, 13, "Compute units start, stop,\nand scale independently:\nyou pay for what you use.", fontsize=8.8, color="#52514e", va="top")
    ax.set_ylim(0, 46)
    st.save(fig, name)


if __name__ == "__main__":
    h = write_histories()
    print(len(h), "customer versions;", int((h["current"] == 0).sum()), "former addresses")
