"""Tools for chapter 10 (marketing and web analytics): loading, confidence intervals, margin per order, MADE-UP simulations (multi-touch journeys, control group, consent)."""
import os
import numpy as np
import pandas as pd

D = os.environ.get("DATA") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
SALES_TAX = 0.20
SOURCES = ["direct", "organic", "paid", "email", "social", "referral"]


def load():
    s = pd.read_csv(os.path.join(D, "web_sessions.csv"), parse_dates=["date"])
    c = pd.read_csv(os.path.join(D, "campaigns.csv"))
    orders = pd.read_csv(os.path.join(D, "orders.csv"), parse_dates=["order_date"])
    lines = pd.read_csv(os.path.join(D, "order_lines.csv"))
    prod = pd.read_csv(os.path.join(D, "products.csv"))
    return s, c, orders, lines, prod


def wilson(k, n, z=1.96):
    """Wilson interval for a proportion (k successes out of n)"""
    p = k / n
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return center - half, center + half


def order_margins(orders, lines, prod):
    """one row per order: revenue with tax, revenue before tax, gross margin before tax, customer, customer's first order?"""
    x = lines.merge(prod[["product_id", "purchase_cost"]], on="product_id")
    x["margin"] = x["amount"] / (1 + SALES_TAX) - x["quantity"] * x["purchase_cost"]
    o = x.groupby("order_id").agg(revenue_with_tax=("amount", "sum"), margin=("margin", "sum")).reset_index()
    o["revenue"] = o["revenue_with_tax"] / (1 + SALES_TAX)          # before tax
    m = orders[["order_id", "customer_id", "order_date", "channel"]].merge(o, on="order_id")
    m = m.sort_values(["order_date", "order_id"])
    m["first_order"] = ~m.duplicated("customer_id")
    return m


def made_up_journeys(n=4000, seed=10):
    """MADE-UP multi-touch journeys (the real sessions have only one source): a list of sources per journey, all converted"""
    rng = np.random.default_rng(seed)
    start = {"social": 0.30, "paid": 0.25, "organic": 0.30, "referral": 0.05, "direct": 0.05, "email": 0.05}
    middle = {"organic": 0.30, "social": 0.20, "paid": 0.15, "email": 0.20, "direct": 0.10, "referral": 0.05}
    end = {"direct": 0.40, "email": 0.25, "organic": 0.18, "paid": 0.10, "social": 0.04, "referral": 0.03}
    draw = lambda d: str(rng.choice(list(d), p=list(d.values())))
    journeys = []
    for _ in range(n):
        k = int(rng.choice([1, 2, 3, 4, 5], p=[0.35, 0.25, 0.20, 0.12, 0.08]))
        if k == 1:
            journeys.append([draw(end)])
        else:
            journeys.append([draw(start)] + [draw(middle) for _ in range(k - 2)] + [draw(end)])
    return journeys


def attribution(journeys, model):
    credit = dict.fromkeys(SOURCES, 0.0)
    for p in journeys:
        k = len(p)
        if model == "last click":
            w = [0] * (k - 1) + [1]
        elif model == "first click":
            w = [1] + [0] * (k - 1)
        elif model == "linear":
            w = [1 / k] * k
        elif model == "U-shaped":
            w = [1.0] if k == 1 else ([0.5, 0.5] if k == 2 else [0.4] + [0.2 / (k - 2)] * (k - 2) + [0.4])
        for s, x in zip(p, w):
            credit[s] += x
    tot = sum(credit.values())
    return {s: v / tot for s, v in credit.items()}


def holdout_test(n=60000, control_share=0.2, seed=11):
    """MADE-UP control group: an audience sees the ad (exposed) or not (control, random draw); 3% baseline purchases, +0.3 point caused by the ad;
    "last click" credits the ad with all the purchases of exposed people who clicked before buying, including those who would have bought anyway"""
    rng = np.random.default_rng(seed)
    exposed = rng.random(n) >= control_share
    base = rng.random(n) < 0.030
    extra = (rng.random(n) < 0.0031) & exposed
    purchase = base | extra
    clicked = exposed & (rng.random(n) < np.where(purchase, 0.42, 0.04))
    return pd.DataFrame({"exposed": exposed.astype(int), "purchase": purchase.astype(int), "clicked": clicked.astype(int)})


CONSENT = {"direct": 0.85, "email": 0.95, "organic": 0.75, "paid": 0.65, "social": 0.55, "referral": 0.70}


def tool_view(s, seed=12):
    """MADE-UP TOOL VIEW: only sessions whose visitor accepted tracking (or has no blocker) are measured; the rate depends on the source"""
    rng = np.random.default_rng(seed)
    keep = rng.random(len(s)) < s["source"].map(CONSENT).values
    return s[keep].copy()


def duplicate_events(s, rate=0.03, seed=13):
    """MADE-UP EVENTS: for 3% of orders, the "purchase" event fires twice (the confirmation page is reloaded)"""
    rng = np.random.default_rng(seed)
    ev = s.loc[s["ordered"] == 1, ["session_id", "order_id"]].copy()
    dup = ev[rng.random(len(ev)) < rate]
    return pd.concat([ev, dup], ignore_index=True).sample(frac=1, random_state=3).reset_index(drop=True)
