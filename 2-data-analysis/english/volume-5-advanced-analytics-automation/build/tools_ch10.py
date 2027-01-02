"""Tools for the Volume V project (workbook, chapter 10): "an automated reporting pipeline that feeds a dashboard".

The project ASSEMBLES the chapters: the star-schema warehouse (chapter 1), the loading pipeline and its checks (chapter 2, `tools_ch02`), a forecast (chapter 3),
and a management alert (in the spirit of chapter 4). This module holds only what the other chapters do not have: a second fact table (deliveries), the 2023-2024
history, the metrics in SQL, the forecast for January 2026, the rendering of the dashboard page, and its delivery by email to a local TEST server.
Everything is simulated (Volume III datasets + chapter 2's landing folder); nothing is written to the repository (everything goes to a temporary folder).
"""
import base64
import calendar
import io
import os
import smtplib
import sys
from email.message import EmailMessage

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_ch02 as P  # noqa: E402

DATA = P.DATA
SALES_TAX = 1.2   # example sales tax of 20%, included in the prices

DDL_EXTRA = """
CREATE TABLE dim_date(date DATE PRIMARY KEY, month VARCHAR, year INTEGER, month_number INTEGER);
CREATE TABLE fact_delivery(order_id INTEGER PRIMARY KEY, order_date DATE, carrier VARCHAR, delivery_mode VARCHAR,
                           ship_date DATE, delivery_date DATE, promised_days INTEGER, late INTEGER);
"""

KPI_VIEW = """
CREATE OR REPLACE VIEW v_kpi_month AS
SELECT strftime(l.order_date, '%Y-%m') AS month,
       count(DISTINCT l.order_id)                                      AS orders,
       sum(l.amount) / 1.2                                             AS revenue,
       sum(l.amount) / 1.2 - sum(l.quantity * p.purchase_cost)         AS margin,
       (sum(l.amount) / 1.2) / count(DISTINCT l.order_id)              AS avg_order,
       sum(CASE WHEN l.channel = 'Website' THEN l.amount ELSE 0 END) / sum(l.amount) AS website_share
FROM fact_line l JOIN dim_product p USING (product_id)
GROUP BY 1
"""

LATE_VIEW = """
CREATE OR REPLACE VIEW v_late_month AS
SELECT strftime(order_date, '%Y-%m') AS month, count(*) AS deliveries, avg(late) AS late_rate
FROM fact_delivery GROUP BY 1
"""


def open_warehouse(data=DATA):
    """New warehouse: chapter 2's dimensions, `dim_date`, `fact_delivery`, and the two metric views. Returns (connection, set of known customers)."""
    con = P.new_warehouse("project")
    customers = P.load_dimensions(con, data)
    con.execute(DDL_EXTRA)
    con.execute("INSERT INTO dim_date SELECT CAST(d AS DATE), strftime(d, '%Y-%m'), year(d), month(d) "
                "FROM generate_series(DATE '2023-01-01', DATE '2026-12-31', INTERVAL 1 DAY) t(d)")
    con.execute(KPI_VIEW)
    con.execute(LATE_VIEW)
    return con, customers


def load_history(con, data=DATA):
    """Loads the 2023-2024 history once (a single "history" delivery); can be rerun (merge on line_id)."""
    orders = pd.read_csv(os.path.join(data, "orders.csv"))
    lines = pd.read_csv(os.path.join(data, "order_lines.csv"))
    h = lines.merge(orders, on="order_id")
    h = h[h["order_date"] < "2025-01-01"][P.COLS].assign(file="history", order_date=lambda x: pd.to_datetime(x["order_date"]))
    con.register("hist", h)
    con.execute("INSERT OR REPLACE INTO fact_line SELECT line_id, order_id, order_date, customer_id, channel, product_id, quantity, amount, file FROM hist")
    con.unregister("hist")
    return len(h)


def load_deliveries(con, data=DATA):
    """Loads `deliveries.csv` with its checks: unique key, consistent dates (order <= shipping <= delivery). Returns (rows loaded, rows rejected)."""
    d = pd.read_csv(os.path.join(data, "deliveries.csv"), parse_dates=["order_date", "ship_date", "delivery_date"])
    cols = ["order_id", "order_date", "carrier", "delivery_mode", "ship_date", "delivery_date", "promised_days", "late"]
    ok = ~d["order_id"].duplicated() & (d["ship_date"] >= d["order_date"]) & (d["delivery_date"] >= d["ship_date"])
    con.register("dlv", d[ok][cols])
    con.execute("INSERT OR REPLACE INTO fact_delivery SELECT * FROM dlv")
    con.unregister("dlv")
    return int(ok.sum()), int((~ok).sum())


def metrics(con):
    """The monthly metrics, calculated ONCE, in the SQL view (joined with the late-delivery rate)."""
    return con.execute("SELECT k.*, r.late_rate FROM v_kpi_month k LEFT JOIN v_late_month r USING (month) ORDER BY month").df()


def forecast_next_month(orders, h=12):
    """Forecast for the next month: same month last year x growth over the last 12 months, with a range drawn from past errors (chapter 3's simple method).

    `orders`: monthly series (index = 'YYYY-MM', at least 36 months to estimate the error over 12 months). Returns (forecast, low, high, past relative errors)."""
    s = orders.astype(float).reset_index(drop=True)

    def forecast(o):
        g = s.iloc[o - 12:o].sum() / s.iloc[o - 24:o - 12].sum()
        return s.iloc[o - 12] * g

    n = len(s)
    errors = np.array([s.iloc[o] / forecast(o) - 1 for o in range(max(24, n - h), n)])
    p = forecast(n)
    low, high = np.quantile(errors, [0.1, 0.9])
    return p, p * (1 + low), p * (1 + high), errors


def fmt(x, nd=1, sign=False):
    """Number for a reader: comma for thousands, decimal point (1,234.5)."""
    return f"{x:+,.{nd}f}" if sign else f"{x:,.{nd}f}"


def dashboard_page(kpi, forecast, alerts, statuses, title="Monthly Report of the Shop", report_month=None):
    """HTML of a ONE-PAGE dashboard (cards + three charts + alerts + pipeline status). `kpi`: monthly metrics; `forecast`: (p, low, high) for the next month;
    `alerts`: list of (severity, message); `statuses`: dict month -> status of the last load. The charts are embedded (encoded image): a single file."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from style import setup, BLUE, ORANGE, MUTED, INK
    setup()
    k = kpi.copy()
    k["year"], k["m"] = k["month"].str[:4].astype(int), k["month"].str[5:].astype(int)
    y25, y24 = k[k["year"] == 2025].set_index("m"), k[k["year"] == 2024].set_index("m")
    report_month = report_month or y25.index.max()
    cur = y25.loc[report_month]
    prev = y24.loc[report_month]
    fig, ax = plt.subplots(1, 3, figsize=(11.2, 3.1), gridspec_kw={"width_ratios": [1.5, 1.2, 0.9]})
    x = np.arange(1, 13)
    ax[0].plot(x, y24["revenue"].reindex(x) / 1000, color=MUTED, lw=1.6, label="2024")
    ax[0].plot(y25.index, y25["revenue"] / 1000, color=BLUE, lw=2.2, label="2025")
    ax[0].set_xticks(x)
    ax[0].set_title("Revenue before tax by month ($ thousand)", loc="left", fontsize=10)
    ax[0].legend(frameon=False, fontsize=8, loc="upper left")
    ax[1].plot(y25.index, y25["late_rate"] * 100, color=ORANGE, lw=2.2, marker="o", ms=3.5)
    ax[1].set_xticks(x)
    ax[1].set_ylim(0, None)
    ax[1].set_title("Late deliveries (%)", loc="left", fontsize=10)
    p, low, high = forecast
    ax[2].bar(["Jan. 2025\n(actual)", "Jan. 2026\n(forecast)"], [y25.loc[1, "orders"], p], color=[MUTED, BLUE], width=0.55)
    ax[2].errorbar([1], [p], yerr=[[p - low], [high - p]], color=INK, capsize=4, lw=1.4)
    ax[2].set_title("Orders: January", loc="left", fontsize=10)
    ax[2].tick_params(axis="x", labelsize=8)
    for a in ax:
        a.grid(axis="x", visible=False)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130)
    plt.close(fig)
    img = base64.b64encode(buf.getvalue()).decode()

    def card(label, value, delta=None):
        d = f"<div class='d'>{delta}</div>" if delta else ""
        return f"<div class='c'><div class='l'>{label}</div><div class='v'>{value}</div>{d}</div>"

    change = lambda a, b: fmt((a / b - 1) * 100, 0, sign=True) + "% in one year"
    cards = "".join([card("Revenue before tax", "$" + fmt(cur["revenue"], 0), change(cur["revenue"], prev["revenue"])),
                     card("Gross margin", "$" + fmt(cur["margin"], 0), change(cur["margin"], prev["margin"])),
                     card("Orders", fmt(cur["orders"], 0), change(cur["orders"], prev["orders"])),
                     card("Average order before tax", "$" + fmt(cur["avg_order"], 2)),
                     card("Website share", fmt(cur["website_share"] * 100, 1) + "%"),
                     card("Late deliveries", fmt(cur["late_rate"] * 100, 1) + "%")])
    al = "".join(f"<li><b class='{s.lower()}'>{s}</b> {m}</li>" for s, m in alerts) or "<li>No alerts.</li>"
    st = "".join(f"<span class='s {'ok' if v == 'SUCCESS' else 'ko'}'>{m[5:]} {'✔' if v == 'SUCCESS' else '✘'}</span>" for m, v in statuses.items())
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title><style>
body{{font-family:DejaVu Sans,sans-serif;margin:0;padding:16px 20px;color:#0b0b0b;background:#fcfcfb;width:1060px}}
h1{{font-size:19px;margin:0}} .sub{{color:#52514e;font-size:12px;margin:2px 0 12px}}
.k{{display:flex;gap:10px}} .c{{border:1px solid #c3c2b7;border-radius:6px;padding:8px 12px;width:142px;background:#fff}}
.l{{font-size:11px;color:#52514e;white-space:nowrap}} .v{{font-size:22px;font-weight:bold;margin-top:2px}} .d{{font-size:11px;color:#52514e}}
img{{width:1060px;margin-top:10px}} ul{{font-size:12px;margin:6px 0 8px 18px;padding:0}} .critical,.warning{{margin-right:6px}} .critical{{color:#b3261e}} .warning{{color:#9a5b00}}
.s{{display:inline-block;font-size:11px;border:1px solid #c3c2b7;border-radius:4px;padding:1px 6px;margin-right:4px}} .ok{{color:#1a6b2f}} .ko{{color:#b3261e;font-weight:bold}}
h2{{font-size:13px;margin:8px 0 0}}</style>
<h1>{title}</h1><div class="sub">{calendar.month_name[report_month]} 2025 · simulated data · produced by the pipeline, with no manual step</div>
<div class="k">{cards}</div><img src="data:image/png;base64,{img}">
<h2>Alerts</h2><ul>{al}</ul><h2>2025 loads (by month)</h2><div>{st}</div></html>"""


def send(html, host, port, subject, body, recipients=("owner@shop.example",), sender="reports@shop.example"):
    """Sends the page as an attachment to a LOCAL test SMTP server (never to a real one). Returns the number of bytes sent."""
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = subject, sender, ", ".join(recipients)
    msg.set_content(body)
    msg.add_attachment(html, subtype="html", filename="dashboard.html")   # text: encoded in UTF-8 by the library
    with smtplib.SMTP(host, port, timeout=10) as s:
        s.send_message(msg)
    return len(msg.as_bytes())
