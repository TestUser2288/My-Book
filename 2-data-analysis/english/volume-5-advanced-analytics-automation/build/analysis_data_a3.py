#!/usr/bin/env python3
"""SIMULATED data for Series 2 (Data Analyst), Volume III "Analysis": fixed seeds, everything is fictional.

Same setting as Volumes I and II (the shop: `shop_data_a1.py`, copied here unchanged); datasets made for analysis are added to it.
Usage: python build/analysis_data_a3.py -> writes data/ (a few seconds).

BUILT-IN TRUTH
==============
Copies from Volume I: customers, products, orders, order_lines, returns, daily_activity (truth of Volume I: promotion +18% orders, advertising +1.5% per $1,000 a week,
    rain -8% Shop / +5% Website, season, trend +6% a year, day of week; see `shop_data_a1.py`).
daily_incidents.csv: a version of `daily_activity` with INCIDENTS added, listed in `truth_incidents.csv`: website outage (3 days at 45% of the expected level), large business order (+$4,200),
    entry error (revenue x10 on one day), exceptional closure of the shop (2 days), a day recorded twice.
ab_email.csv (12,000 contacts of a mailing list, half of them customers, split at random 50/50): test of an email subject line; open rate A 22% / B about 25%; 7-day purchase rate A 3.0% / B 3.4% (true effect +0.4 point: NOT significant
    at this sample size); order value ~ lognormal; novelty effect (the gap in open rates shrinks over the sending hours).
ab_site.csv (about 40,000 sessions, 50/50 intended): redesign of the checkout page; the effect comes entirely from MOBILE (+0.75 point on mobile, 0 on desktop);
    broken sample ratio: B loses 20% of its "desktop" sessions (a bot filter applied to B only): observed split about 52/48 (SRM).
web_sessions.csv (about 127,000 sessions in 2025): source (direct, organic, paid, email, social, referral), device, page views, duration, funnel (add to cart -> checkout started -> order); the 6,078 orders
    of the Website channel in 2025 are attached to them (column `order_id`); conversion by source: email 9%, direct 7%, organic 4%, referral 3.5%, paid 3%, social 2%.
campaigns.csv: monthly spend in 2025 by paid source (paid, email, social) with impressions and clicks.
budget_actual_2025.csv: 2025 budget (actual 2024 x 1.08, with a few planning errors by category) and actuals, by month x category x channel (revenue, quantities, average price, margin).
industry_benchmark.csv: FICTIONAL median and quartiles of an industry for 12 indicators (to compare with the shop's).
monthly_income_statement.csv (36 months) and annual_balance_sheet.csv (2023-2025): the shop's accounts; revenue before tax = with tax / 1.2 (example sales tax of 20%), purchases = quantities x purchase cost, fixed rent, fixed + variable staff costs,
    delivery per order, bank fees 1.5% of revenue, marketing = campaigns, depreciation; inventory, receivables, payables, cash, loan.
deliveries.csv (Website and Social orders, 3 years): ship and delivery dates, carrier A/B/C (C: slower, with more damaged parcels), delays in December; purchase_orders.csv (orders placed with suppliers):
    promised and actual lead times, quantities received (Supplier E is unreliable); daily_stock.csv (20 products x 2025): level, sales, stockout, reorder point.
employees.csv (64 employees of the GROUP the shop belongs to, warehouse and head office included; they are not the people paid by the shop's income statement), employee_years.csv (employee x year 2021-2025) and departures.csv: job, site, tenure, salary, overtime, absences, rating; truth: the risk of leaving
    rises with overtime and with a salary below the median for the job, and falls after a recent promotion; a 3% pay gap between women and men that the job does not explain (to be discussed with care).
"""
import os
import numpy as np
import pandas as pd

import shop_data_a1 as A1

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")
SALES_TAX = 0.20


def daily_incidents(days, seed=8001):
    rng = np.random.default_rng(seed)
    j = days.copy()
    truth = []
    j["ca_site"] = np.nan
    j = j.assign(incident="")
    d = pd.to_datetime(j["date"])
    def idx(s): return int(np.where(j["date"] == s)[0][0])
    for s in ("2025-03-12", "2025-03-13", "2025-03-14"):
        i = idx(s); old = j.loc[i, "order_count"]; j.loc[i, "order_count"] = int(old * 0.45); j.loc[i, "revenue"] = round(j.loc[i, "revenue"] * 0.45, 2)
        truth.append((s, "site_outage", "Website orders at zero: orders and revenue cut to 45% of the expected level"))
    i = idx("2025-06-18"); j.loc[i, "revenue"] = round(j.loc[i, "revenue"] + 4200, 2); truth.append(("2025-06-18", "b2b_order", "+$4,200 (large order from a business)"))
    i = idx("2025-09-09"); j.loc[i, "revenue"] = round(j.loc[i, "revenue"] * 10, 2); truth.append(("2025-09-09", "entry_error", "revenue x10"))
    for s in ("2025-04-28", "2025-04-29"):
        i = idx(s); j.loc[i, ["order_count", "revenue"]] = [int(j.loc[i, "order_count"] * 0.55), round(j.loc[i, "revenue"] * 0.55, 2)]
        truth.append((s, "shop_closure", "exceptional closure: about 45% fewer sales"))
    dup = j[j["date"] == "2025-10-20"].copy()
    j = pd.concat([j, dup], ignore_index=True).sort_values("date", kind="stable").reset_index(drop=True)
    truth.append(("2025-10-20", "duplicate_day", "the day appears twice"))
    for s, k, _ in truth:
        j.loc[j["date"] == s, "incident"] = k
    j = j.drop(columns=["ca_site"])
    return j.drop(columns=["incident"]), pd.DataFrame(truth, columns=["date", "type", "description"])


def ab_email(customers, seed=8022):
    rng = np.random.default_rng(seed)
    n = 12000
    is_customer = np.r_[np.ones(6000, int), np.zeros(n - 6000, int)][rng.permutation(n)]     # mailing list: 6,000 customers + 6,000 contacts who never bought
    grp = rng.permutation(np.r_[np.zeros(n // 2, int), np.ones(n // 2, int)])
    hour = rng.integers(0, 24, n)                       # sending hour (0..23)
    opens = rng.random(n) < np.where(grp == 1, 0.22 + 0.035 + 0.02 * np.exp(-hour / 6.0) - 0.01, 0.22)
    click = opens & (rng.random(n) < 0.18)
    buys = rng.random(n) < np.where(grp == 1, 0.034, 0.030)
    amount = np.where(buys, np.exp(rng.normal(4.3, 0.7, n)), 0.0)
    return pd.DataFrame({"contact_id": np.arange(1, n + 1), "group": np.where(grp == 1, "B", "A"), "send_hour": hour, "is_customer": is_customer,
                         "opened": opens.astype(int), "clicked": click.astype(int), "purchase_7d": buys.astype(int), "amount_7d": amount.round(2)})


def ab_site(seed=8003):
    rng = np.random.default_rng(seed)
    n = 40000
    day = pd.Timestamp("2025-06-02") + pd.to_timedelta(rng.integers(0, 21, n), unit="D")
    grp = rng.integers(0, 2, n)
    device = rng.choice(["mobile", "desktop", "tablet"], n, p=[0.58, 0.36, 0.06])
    # the bot filter is applied to B only: B loses 20% of its "desktop" sessions
    lost = (grp == 1) & (device == "desktop") & (rng.random(n) < 0.20)
    new = rng.random(n) < 0.55
    p = 0.032 + (grp == 1) * np.where(device == "mobile", 0.0075, 0.0) + 0.006 * (~new)
    conv = rng.random(n) < p
    amount = np.where(conv, np.exp(rng.normal(4.4, 0.6, n)), 0.0)
    df = pd.DataFrame({"session_id": np.arange(1, n + 1), "date": day.strftime("%Y-%m-%d"), "group": np.where(grp == 1, "B", "A"), "device": device,
                       "new_visitor": new.astype(int), "ordered": conv.astype(int), "amount": amount.round(2)})
    return df[~lost].reset_index(drop=True)


SOURCES = ["direct", "organic", "paid", "email", "social", "referral"]
CONV = {"direct": 0.07, "organic": 0.04, "paid": 0.03, "email": 0.09, "social": 0.02, "referral": 0.035}
SHARE = {"direct": 0.28, "organic": 0.34, "paid": 0.14, "email": 0.07, "social": 0.12, "referral": 0.05}


def sessions(orders, seed=8004):
    rng = np.random.default_rng(seed)
    c = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")].reset_index(drop=True)
    n_ord = len(c)
    N = n_ord / sum(SHARE[s] * CONV[s] for s in SOURCES)
    ns = {s: int(round(N * SHARE[s])) for s in SOURCES}
    ord_src = rng.choice(SOURCES, n_ord, p=np.array([SHARE[s] * CONV[s] for s in SOURCES]) / sum(SHARE[s] * CONV[s] for s in SOURCES))
    rows = []
    days = pd.date_range("2025-01-01", "2025-12-31")
    day_weights = pd.Series(1.0 + 0.5 * np.isin(days.month, [11, 12]) + 0.2 * (days.dayofweek >= 5), index=days)
    day_weights = (day_weights / day_weights.sum()).values
    ord_index = {s: list(np.where(ord_src == s)[0]) for s in SOURCES}
    for s in SOURCES:
        without = max(ns[s] - len(ord_index[s]), 0)
        dates = rng.choice(days, without, p=day_weights)
        for d in dates:
            rows.append((s, pd.Timestamp(d), -1))
        for k in ord_index[s]:
            rows.append((s, pd.Timestamp(c.loc[k, "order_date"]), int(c.loc[k, "order_id"])))
    df = pd.DataFrame(rows, columns=["source", "date", "order_id"]).sample(frac=1, random_state=5).reset_index(drop=True)
    n = len(df)
    df["session_id"] = np.arange(1, n + 1)
    df["device"] = rng.choice(["mobile", "desktop", "tablet"], n, p=[0.58, 0.36, 0.06])
    conv = df["order_id"] > 0
    df["page_views"] = np.where(conv, 6 + rng.poisson(4, n), 1 + rng.poisson(2.2, n))
    df["duration_s"] = np.where(conv, rng.gamma(4, 90, n), rng.gamma(1.6, 60, n)).round(0).astype(int)
    df["new_visitor"] = (rng.random(n) < np.where(df["source"] == "email", 0.15, 0.55)).astype(int)
    cart = conv | (rng.random(n) < 0.10)
    checkout = conv | (cart & (rng.random(n) < 0.35))
    df["add_to_cart"] = cart.astype(int)
    df["checkout_started"] = checkout.astype(int)
    df["ordered"] = conv.astype(int)
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    df = df.sort_values(["date", "session_id"]).reset_index(drop=True)
    df["session_id"] = np.arange(1, n + 1)
    df["order_id"] = df["order_id"].where(df["order_id"] > 0, np.nan)
    return df[["session_id", "date", "source", "device", "new_visitor", "page_views", "duration_s", "add_to_cart", "checkout_started", "ordered", "order_id"]]


def campaigns(sess, seed=8005):
    rng = np.random.default_rng(seed)
    month = pd.period_range("2025-01", "2025-12", freq="M")
    rows = []
    for s, base, cpc in (("paid", 3100, 0.62), ("email", 600, 0.15), ("social", 1600, 0.45)):
        for m in month:
            seas = 1.0 + 0.5 * (m.month in (11, 12)) + 0.2 * (m.month in (3, 4, 5))
            spend = base * seas * np.exp(rng.normal(0, 0.08))
            clicks = spend / cpc * np.exp(rng.normal(0, 0.06))
            rows.append((str(m), s, round(spend, 2), int(clicks * rng.uniform(25, 40)), int(clicks)))
    return pd.DataFrame(rows, columns=["month", "source", "spend", "impressions", "clicks"])


def budget_actual(orders, lines, prod, seed=8006):
    rng = np.random.default_rng(seed)
    x = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id").merge(prod[["product_id", "category", "purchase_cost"]], on="product_id")
    x["year"] = x["order_date"].str[:4].astype(int); x["month"] = x["order_date"].str[5:7].astype(int)
    x["margin"] = x["amount"] / (1 + SALES_TAX) - x["quantity"] * x["purchase_cost"]
    g = x.groupby(["year", "month", "category", "channel"]).agg(ca=("amount", "sum"), quantity=("quantity", "sum"), margin=("margin", "sum")).reset_index()
    r25 = g[g["year"] == 2025].drop(columns="year").rename(columns={"ca": "revenue_actual", "quantity": "quantity_actual", "margin": "margin_actual"})
    r24 = g[g["year"] == 2024].drop(columns="year").rename(columns={"ca": "rev_24", "quantity": "q_24", "margin": "m_24"})
    b = r25.merge(r24, on=["month", "category", "channel"], how="left")
    plan = {c: rng.uniform(0.95, 1.08) for c in b["category"].unique()}
    b["revenue_budget"] = (b["rev_24"] * 1.08 * b["category"].map(plan)).round(2)
    b["quantity_budget"] = (b["q_24"] * 1.05 * b["category"].map(plan)).round(0)
    b["margin_budget"] = (b["m_24"] * 1.08 * b["category"].map(plan)).round(2)
    b["avg_price_budget"] = (b["revenue_budget"] / b["quantity_budget"]).round(2)
    b["avg_price_actual"] = (b["revenue_actual"] / b["quantity_actual"]).round(2)
    out = b[["month", "category", "channel", "revenue_budget", "revenue_actual", "quantity_budget", "quantity_actual", "avg_price_budget", "avg_price_actual", "margin_budget", "margin_actual"]].copy()
    for c in ["revenue_actual", "margin_actual"]:
        out[c] = out[c].round(2)
    return out.sort_values(["month", "category", "channel"]).reset_index(drop=True)


def benchmark():
    rows = [("Gross margin rate (before tax)", "%", 38.0, 33.0, 42.0), ("Return rate (lines)", "%", 5.5, 3.5, 8.5), ("Average order value", "$", 92.0, 70.0, 118.0), ("Website conversion rate", "%", 2.6, 1.8, 3.8),
            ("Website share of revenue", "%", 35.0, 20.0, 50.0), ("Inventory turnover (per year)", "times", 4.2, 3.0, 5.8), ("Stockout rate", "%", 4.0, 2.0, 7.0),
            ("On-time deliveries", "%", 92.0, 86.0, 96.0), ("Customer acquisition cost", "$", 18.0, 11.0, 27.0), ("Customers active at 12 months", "%", 42.0, 30.0, 55.0),
            ("Staff costs as a share of revenue", "%", 24.0, 19.0, 29.0), ("Annual email unsubscribe rate", "%", 18.0, 12.0, 25.0)]
    return pd.DataFrame(rows, columns=["indicator", "unit", "industry_median", "quartile_1", "quartile_3"])


def accounts(orders, lines, prod, camp, seed=8007):
    rng = np.random.default_rng(seed)
    x = lines.merge(orders[["order_id", "order_date"]], on="order_id").merge(prod[["product_id", "purchase_cost"]], on="product_id")
    x["month"] = x["order_date"].str[:7]
    g = x.groupby("month").agg(revenue_with_tax=("amount", "sum"), purchases=("purchase_cost", lambda s: 0.0)).reset_index()
    g["purchases"] = x.assign(a=x["quantity"] * x["purchase_cost"]).groupby("month")["a"].sum().values
    g["revenue_before_tax"] = g["revenue_with_tax"] / (1 + SALES_TAX)
    count = orders.assign(month=orders["order_date"].str[:7]).groupby("month").size().values
    count_remote = orders[orders["channel"] != "Shop"].assign(month=orders["order_date"].str[:7]).groupby("month").size().values
    cm = camp.groupby("month")["spend"].sum()
    g["marketing"] = [cm.get(m, 0.0) if m.startswith("2025") else cm.get("2025" + m[4:], 0.0) * (0.82 if m.startswith("2024") else 0.7) for m in g["month"]]
    n = len(g)
    g["stock_change"] = rng.normal(0, 600, n).round(0)
    g["staff_costs"] = (7500 + 0.04 * g["revenue_before_tax"] + rng.normal(0, 300, n) + np.where(g["month"].str[:4] == "2025", 700, 0)).round(0)
    g["rent_utilities"] = np.where(g["month"].str[:4] == "2025", 5400, 5100).astype(float)
    g["delivery"] = (count_remote * 4.2 + 0.0).round(0)
    g["bank_fees"] = (0.015 * g["revenue_with_tax"]).round(0)
    g["depreciation"] = 1900.0
    g["other_costs"] = (2000 + rng.normal(0, 200, n)).round(0)
    g["gross_margin"] = (g["revenue_before_tax"] - g["purchases"] + g["stock_change"]).round(0)
    g["operating_income"] = (g["gross_margin"] - g[["staff_costs", "rent_utilities", "delivery", "bank_fees", "depreciation", "other_costs", "marketing"]].sum(axis=1)).round(0)
    out = g[["month", "revenue_before_tax", "purchases", "stock_change", "gross_margin", "staff_costs", "rent_utilities", "marketing", "delivery", "bank_fees", "depreciation", "other_costs", "operating_income"]].copy()
    for c in ["revenue_before_tax", "purchases", "marketing"]:
        out[c] = out[c].round(0)
    balance = []
    cumulative = 0.0
    for yr in (2023, 2024, 2025):
        d = g[g["month"].str[:4] == str(yr)]
        ca = d["revenue_before_tax"].sum(); purch = d["purchases"].sum()
        result = d["operating_income"].sum(); cumulative += result * 0.7           # net income, approximated: 70% of operating income (tax and interest)
        inventory = purch / 4.4 * (1 + 0.02 * (yr - 2023)); receivables = ca / 12 * 0.35; payables = purch / 12 * 1.4
        fixed = 95000 - 7800 * (yr - 2023)
        loan = 90000 - 15000 * (yr - 2023)
        equity = 150000 + cumulative
        other = ca * 0.06
        cash = equity + loan + payables + other - fixed - inventory - receivables
        balance.append((yr, round(fixed), round(inventory), round(receivables), round(cash), round(payables), round(other), round(equity), round(loan), round(ca), round(result)))
    balance = pd.DataFrame(balance, columns=["year", "net_fixed_assets", "inventory", "receivables", "cash", "payables", "other_liabilities", "equity", "loan", "revenue_before_tax", "operating_income"])
    return out, balance


def logistics(orders, prod, lines, seed=8008):
    rng = np.random.default_rng(seed)
    e = orders[orders["channel"] != "Shop"].copy().reset_index(drop=True)
    n = len(e)
    dc = pd.to_datetime(e["order_date"])
    carrier = rng.choice(["Carrier A", "Carrier B", "Carrier C"], n, p=[0.45, 0.35, 0.20])
    base = np.select([carrier == "Carrier A", carrier == "Carrier B"], [2.0, 2.6], 3.4)
    december = (dc.dt.month == 12).values.astype(float)
    ship_days = np.clip(np.round(rng.gamma(2.0, 0.5, n) + 0.3 + 0.5 * december + 0.5 * (dc.dt.dayofweek.values >= 4)), 0, 8).astype(int)
    transit_days = np.clip(np.round(base + rng.gamma(2.0, 0.6, n) + 0.8 * december + 0.8 * (e["delivery_mode"].values == "Pickup point")), 1, 20).astype(int)
    promised = 6
    total = ship_days + transit_days
    damaged = rng.random(n) < np.select([carrier == "Carrier A", carrier == "Carrier B"], [0.010, 0.014], 0.035)
    deliv = pd.DataFrame({"order_id": e["order_id"], "order_date": e["order_date"], "channel": e["channel"], "delivery_mode": e["delivery_mode"], "carrier": carrier,
                        "ship_date": (dc + pd.to_timedelta(ship_days, unit="D")).dt.strftime("%Y-%m-%d"), "delivery_date": (dc + pd.to_timedelta(total, unit="D")).dt.strftime("%Y-%m-%d"),
                        "promised_days": promised, "damaged": damaged.astype(int)})
    deliv["late"] = (total > promised).astype(int)
    # restocking
    m = 1500
    supplier = rng.choice([f"Supplier {c}" for c in "ABCDEFGH"], m)
    promised_d = rng.choice([7, 10, 14, 21], m)
    p_slip = np.where(supplier == "Supplier E", 0.45, 0.10)
    actual_d = np.maximum(1, np.round(promised_d * (1 + rng.normal(0.0, 0.1, m)) + np.where(rng.random(m) < p_slip, rng.integers(3, 15, m), 0))).astype(int)
    q_ord = rng.choice([50, 100, 200, 400], m)
    q_rec = np.minimum(q_ord, np.round(q_ord * np.where(supplier == "Supplier E", rng.uniform(0.7, 1.0, m), rng.uniform(0.96, 1.0, m)))).astype(int)
    d0 = pd.Timestamp("2023-01-01") + pd.to_timedelta(rng.integers(0, 1095, m), unit="D")
    purch_ord = pd.DataFrame({"purchase_id": np.arange(1, m + 1), "supplier": supplier, "product_id": rng.integers(1, 121, m), "order_date": d0.strftime("%Y-%m-%d"), "promised_days": promised_d,
                        "actual_days": actual_d, "ordered_quantity": q_ord, "received_quantity": q_rec}).sort_values("order_date").reset_index(drop=True)
    # daily stock: 20 products, reorder-point policy
    daily_sales = lines.merge(orders[["order_id", "order_date"]], on="order_id")
    daily_sales = daily_sales[daily_sales["order_date"] >= "2025-01-01"]
    top = daily_sales.groupby("product_id")["quantity"].sum().sort_values(ascending=False).head(20).index
    days = pd.date_range("2025-01-01", "2025-12-31")
    rows = []
    for p in top:
        v = daily_sales[daily_sales["product_id"] == p].groupby("order_date")["quantity"].sum().reindex(days.strftime("%Y-%m-%d"), fill_value=0).values
        mean = v.mean()
        inventory = int(mean * 25); reorder = int(mean * 9); q_order = int(mean * 30) + 5
        arrivals = {}
        for i, d in enumerate(days):
            inventory += arrivals.pop(i, 0)
            sold = min(int(v[i]), inventory)
            inventory -= sold
            out = int(v[i] > sold)
            rows.append((int(p), d.strftime("%Y-%m-%d"), inventory, int(v[i]), out, reorder))
            if inventory <= reorder and not any(k > i for k in arrivals):
                arrivals[i + int(rng.choice([7, 10, 14])) + (0 if rng.random() > 0.15 else int(rng.integers(3, 10)))] = q_order
    daily_stk = pd.DataFrame(rows, columns=["product_id", "date", "closing_stock", "demand", "stockout", "reorder_point"])
    return deliv, purch_ord, daily_stk


def hr(seed=8009):
    rng = np.random.default_rng(seed)
    jobs = {"Shop assistant": (1950, 0.35, "Shop"), "Cashier": (1850, 0.25, "Shop"), "Logistics": (2000, 0.20, "Warehouse"), "Service agent": (2100, 0.10, "Head office"), "Manager": (3300, 0.07, "Shop"), "Administrative": (2600, 0.03, "Head office")}
    n = 64
    job = rng.choice(list(jobs), n, p=[v[1] for v in jobs.values()])
    gender = rng.choice(["F", "M"], n, p=[0.55, 0.45])
    hired = pd.Timestamp("2015-01-01") + pd.to_timedelta(rng.integers(0, 365 * 10, n), unit="D")
    rows, departures = [], []
    for i in range(n):
        base = jobs[job[i]][0]
        for yr in range(2021, 2026):
            start = pd.Timestamp(f"{yr}-01-01")
            if hired[i] > pd.Timestamp(f"{yr}-12-31"):
                continue
            tenure = max((start - hired[i]).days / 365.25, 0)
            salary = base * (1 + 0.012 * min(tenure, 15)) * (1 - 0.03 * (gender[i] == "F")) * (1.02 ** (yr - 2021)) * np.exp(rng.normal(0, 0.03))
            overtime = max(0.0, rng.normal(6 if job[i] in ("Logistics", "Manager") else 3, 3))
            promo = rng.random() < 0.08
            rows.append([i + 1, yr, job[i], jobs[job[i]][2], gender[i], round(tenure, 1), round(salary, 0), round(overtime, 1), int(rng.poisson(6 + 0.5 * overtime)), round(float(np.clip(rng.normal(3.4, 0.7), 1, 5)), 1), int(promo)])
    df = pd.DataFrame(rows, columns=["employee_id", "year", "job", "site", "gender", "tenure", "monthly_gross_salary", "monthly_overtime_hours", "absence_days", "rating", "promotion"])
    med = df.groupby(["job", "year"])["monthly_gross_salary"].transform("median")
    ratio = df["monthly_gross_salary"] / med
    prom3 = df.groupby("employee_id")["promotion"].transform(lambda s: s.rolling(3, min_periods=1).max())
    lin = -2.6 + 0.07 * df["monthly_overtime_hours"] - 3.0 * (ratio - 1) - 0.8 * prom3 - 0.3 * (df["rating"] - 3.4) - 0.03 * np.minimum(df["tenure"], 10)
    p = 1 / (1 + np.exp(-lin))
    leaves = rng.random(len(df)) < p
    df["left_during_year"] = leaves.astype(int)
    # drop the years after the departure
    out, seen = [], set()
    for r in df.itertuples(index=False):
        if r.employee_id in seen:
            continue
        out.append(r)
        if r.left_during_year:
            seen.add(r.employee_id)
            reason = rng.choice(["resignation", "end of contract", "dismissal", "retirement"], p=[0.62, 0.18, 0.12, 0.08])
            departures.append((r.employee_id, f"{r.year}-{int(rng.integers(1, 13)):02d}-15", reason))
    df2 = pd.DataFrame(out, columns=df.columns).reset_index(drop=True)
    emp = df2.sort_values("year").groupby("employee_id").last().reset_index()[["employee_id", "job", "site", "gender"]]
    return emp, df2, pd.DataFrame(departures, columns=["employee_id", "departure_date", "reason"])


def generate(folder=DATA):
    os.makedirs(folder, exist_ok=True)

    def write(df, name):
        df.to_csv(os.path.join(folder, name), index=False)
        print(f"{name:34s} {len(df):>8d} rows")

    cus, prod, orders, lines, ret, days = A1.universe()
    orders = orders.fillna({"promo_code": ""})
    for name, df in [("customers.csv", cus), ("products.csv", prod), ("orders.csv", orders), ("order_lines.csv", lines), ("returns.csv", ret), ("daily_activity.csv", days)]:
        write(df, name)
    j, v = daily_incidents(days)
    write(j, "daily_incidents.csv"); write(v, "truth_incidents.csv")
    write(ab_email(cus), "ab_email.csv"); write(ab_site(), "ab_site.csv")
    s = sessions(orders)
    write(s, "web_sessions.csv")
    camp = campaigns(s)
    write(camp, "campaigns.csv")
    write(budget_actual(orders, lines, prod), "budget_actual_2025.csv")
    write(benchmark(), "industry_benchmark.csv")
    cr, balance = accounts(orders, lines, prod, camp)
    write(cr, "monthly_income_statement.csv"); write(balance, "annual_balance_sheet.csv")
    deliv, purch_ord, daily_stk = logistics(orders, prod, lines)
    write(deliv, "deliveries.csv"); write(purch_ord, "purchase_orders.csv"); write(daily_stk, "daily_stock.csv")
    emp, ey, spend = hr()
    write(emp, "employees.csv"); write(ey, "employee_years.csv"); write(spend, "departures.csv")


if __name__ == "__main__":
    generate()
