"""Simulated datasets of Volume III (machine learning): the shop, 2025.

    python3 build/shop_data3.py   ->  writes data/customers_ml.csv, transactions.csv, interactions.csv, products_ml.csv

Tables
------
customers_ml.csv (12,000 customers, observed on 2025-12-31)
    Input features: age, city (City A…City T: 20 levels), acquisition_channel (Shop/Website/Social),
    device (mobile/pc/tablet, missing for ~15%), tenure_months, orders_12m,
    average_order (missing if no order), spend_12m, recency_days (days since the last order, 365 if none),
    returns_12m, average_satisfaction (1 to 5, missing for ~15%, more often when it is low),
    support_tickets_12m, loyalty_program (0/1), promos_received_12m, promo_share (share of purchases made on promotion, 0 to 1),
    email_open_rate (0 to 1), average_delivery_days (missing for ~12%), preferred_category (A to D), area_income (index).
    Targets: churn_90d (0/1: the customer places no order in the following 90 days; ~14%), spend_6m ($ over the following 6 months,
    many zeros), true_segment (0 to 3: latent class used to generate the behaviors; used to VALIDATE the unsupervised
    methods; never use it as an input feature).
    DELIBERATE TRAP (data leakage): orders_after_target = number of orders in the following 3 months. It is
    almost perfectly linked to churn_90d because it belongs to the future: keep it out of the input features.
transactions.csv (60,000 online orders)
    order_id, amount, hour (0-23), weekday (0-6), channel, known_device (0/1), billing_shipping_distance_km,
    orders_24h, account_age_days, foreign_ip (0/1), payment_method (card/transfer/e-wallet),
    hours_since_last_order, items, fraud (0/1: ~0.8%), fraud_type (0 = none, 1 = new account, 2 = account takeover).
interactions.csv (3,000 customers x 150 products, long format, ~6% of nonempty cells)
    customer_id, product_id, purchases, rating (1 to 5, filled in for ~25% of the rows).
products_ml.csv: product_id, category (A to D), price, is_new (0/1).
credit_default.csv: REAL dataset (UCI, "Default of Credit Card Clients", CC0 license) downloaded by build/download_credit.py.

Ground truth (do not reveal before the end of the studies)
    churn: logit = c + 0.002*recency + 3.0*[recency>150 and satisfaction<3.2] - 0.15*min(orders,6) + 2.5*[tickets>=3 and returns/orders>0.2]
            + 2.0*[promo_share>0.6 and no loyalty program] - 0.5*(email_open_rate-0.3) - 0.3*loyalty + city_effect(sd 0.5) + 0.004*(age-45)^2
            - 0.3*[Shop] + 0.7*[segment 0] + 0.8*[no order and tenure>24 months] - 1.8*[recency<40 and orders>=6]
            - 1.2*[150<spend_12m<450]
    segments: 0 occasional customers, 1 loyal customers, 2 bargain hunters, 3 big spenders (proportions 38/30/20/12%).
    fraud: type 1 (new account, high amount, distant addresses, night: partial clues) and type 2 (old account, unknown device, foreign IP, burst of orders).
"""
import os

import numpy as np
import pandas as pd


def _sigmoid(z):
    return 1 / (1 + np.exp(-z))


def customers_ml(n=12000, seed=3001):
    rng = np.random.default_rng(seed)
    seg = rng.choice(4, n, p=[0.38, 0.30, 0.20, 0.12])
    freq = np.array([1.5, 7.0, 4.0, 3.0])[seg] * rng.gamma(4, 0.25, n)
    order_mu = np.array([3.6, 3.7, 3.3, 4.7])[seg]
    promo_mu = np.array([0.15, 0.20, 0.75, 0.10])[seg]
    rec_scale = np.array([120, 35, 60, 70])[seg]
    sat_mu = np.array([3.4, 4.2, 3.6, 3.9])[seg]
    age = np.clip(np.round(rng.normal(np.array([34, 41, 29, 46])[seg], 11)), 18, 78).astype(int)
    channel_probs = np.array([[0.25, 0.35, 0.40], [0.40, 0.45, 0.15], [0.10, 0.35, 0.55], [0.45, 0.40, 0.15]])
    channel = np.array(["Shop", "Website", "Social"])[[rng.choice(3, p=channel_probs[s]) for s in seg]]
    cities = np.array([f"City {chr(65 + k)}" for k in range(20)])
    p_city = rng.dirichlet(np.full(20, 2.0))
    city_idx = rng.choice(20, n, p=p_city)
    city_effect = rng.normal(0, 0.5, 20)
    area_income = np.round(rng.normal(40, 10, 20), 1)
    device = np.array(["mobile", "pc", "tablet"])[rng.choice(3, n, p=[0.55, 0.35, 0.10])].astype(object)
    device[rng.random(n) < 0.15] = np.nan
    tenure = np.clip(np.round(rng.gamma(2.2, 14, n)), 1, 96).astype(int)
    orders = rng.poisson(freq)
    avg_order = np.round(np.exp(rng.normal(order_mu, 0.35)), 2)
    spend = np.where(orders > 0, np.round(orders * avg_order * rng.gamma(30, 1 / 30, n), 2), 0.0)
    recency = np.where(orders > 0, np.minimum(365, np.round(rng.exponential(rec_scale))), 365).astype(int)
    returns = rng.binomial(orders, 0.08 + 0.05 * (seg == 3))
    sat = np.clip(np.round(rng.normal(sat_mu, 0.7), 1), 1, 5)
    sat_obs = np.where(rng.random(n) < 0.10 + 0.15 * (sat < 3), np.nan, sat)
    tickets = rng.poisson(0.3 + 1.2 * np.maximum(0, 3.5 - sat))
    loyalty = rng.binomial(1, np.where(seg == 1, 0.65, 0.15))
    promos = rng.poisson(3 + 6 * (seg == 2))
    promo_share = np.clip(rng.normal(promo_mu, 0.12), 0, 1).round(3)
    open_rate = rng.beta(np.array([2, 5, 4, 3])[seg], np.array([6, 4, 3, 5])[seg]).round(3)
    delivery = np.where(rng.random(n) < 0.12, np.nan, np.round(rng.gamma(4, 0.9, n) + 1, 1))
    category = np.array(list("ABCD"))[[rng.choice(4, p=p) for p in np.array([[0.35, 0.30, 0.20, 0.15], [0.25, 0.25, 0.25, 0.25], [0.15, 0.20, 0.40, 0.25], [0.20, 0.15, 0.15, 0.50]])[seg]]]
    # target: 90-day churn (thresholds, interactions, city effect, latent class)
    s_eff = np.nan_to_num(sat_obs, nan=3.5)
    return_ratio = np.where(orders > 0, returns / np.maximum(orders, 1), 0)
    z0 = (0.002 * recency + 3.0 * ((recency > 150) & (s_eff < 3.2)) - 0.15 * np.minimum(orders, 6)
          + 2.5 * ((tickets >= 3) & (return_ratio > 0.2)) + 2.0 * ((promo_share > 0.6) & (loyalty == 0))
          - 0.5 * (open_rate - 0.3) - 0.3 * loyalty + city_effect[city_idx] + 0.004 * (age - 45) ** 2
          - 0.3 * (channel == "Shop") + 0.7 * (seg == 0) + 0.8 * ((orders == 0) & (tenure > 24))
          - 1.8 * ((recency < 40) & (orders >= 6)) - 1.2 * ((spend > 150) & (spend < 450)))
    lo, hi = -8.0, 4.0
    for _ in range(60):                                  # intercept that gives a prevalence of ~14%
        c = (lo + hi) / 2
        if _sigmoid(c + z0).mean() > 0.14: hi = c
        else: lo = c
    churn = rng.binomial(1, _sigmoid(c + z0))
    n6 = rng.poisson(freq * 0.5 * (1 - 0.8 * churn))
    spend_6m = np.round(n6 * avg_order * rng.gamma(30, 1 / 30, n), 2)
    after = rng.poisson(freq * 0.25 * (1 - 0.92 * churn))
    return pd.DataFrame({
        "customer_id": np.arange(1, n + 1), "age": age, "city": cities[city_idx], "acquisition_channel": channel, "device": device,
        "tenure_months": tenure, "orders_12m": orders, "average_order": np.where(orders > 0, avg_order, np.nan), "spend_12m": spend,
        "recency_days": recency, "returns_12m": returns, "average_satisfaction": sat_obs, "support_tickets_12m": tickets,
        "loyalty_program": loyalty, "promos_received_12m": promos, "promo_share": promo_share, "email_open_rate": open_rate,
        "average_delivery_days": delivery, "preferred_category": category, "area_income": area_income[city_idx],
        "churn_90d": churn, "spend_6m": spend_6m, "true_segment": seg, "orders_after_target": after})


def transactions(n=60000, seed=3002):
    rng = np.random.default_rng(seed)
    fraud = (rng.random(n) < 0.008).astype(int)
    typ = np.where(fraud == 1, rng.choice([1, 2], n, p=[0.55, 0.45]), 0)
    hour_w = np.array([1, 1, 1, 1, 1, 2, 3, 5, 6, 7, 7, 8, 8, 7, 7, 7, 7, 8, 9, 9, 8, 6, 3, 2], float)
    hour_l = rng.choice(24, n, p=hour_w / hour_w.sum())
    hour = np.where((typ == 1) & (rng.random(n) < 0.5), rng.choice([0, 1, 2, 3, 4, 23], n), hour_l)
    amount = np.round(np.exp(np.where(typ == 1, rng.normal(4.5, 0.8, n), np.where(typ == 2, rng.normal(4.0, 0.8, n), rng.normal(3.8, 0.8, n)))), 2)
    known_device = np.where((typ == 2) & (rng.random(n) < 0.65), 0, rng.binomial(1, 0.90, n))
    distance = np.where((typ == 1) & (rng.random(n) < 0.7), rng.gamma(2.5, 60, n), np.where(rng.random(n) < 0.06, rng.gamma(3, 60, n), rng.exponential(12, n))).round(1)
    n24 = np.where(typ == 2, rng.poisson(2.2, n), rng.poisson(0.3, n))
    account_age = np.where((typ == 1) & (rng.random(n) < 0.6), rng.integers(0, 15, n), np.where(typ == 2, rng.gamma(3, 300, n), rng.gamma(1.6, 250, n))).astype(int)
    foreign_ip = np.where(typ == 2, rng.binomial(1, 0.55, n), rng.binomial(1, 0.04, n))
    payment = np.array(["card", "transfer", "e-wallet"])[rng.choice(3, n, p=[0.70, 0.12, 0.18])]
    gap = np.where((typ == 2) & (rng.random(n) < 0.6), rng.exponential(1.5, n), rng.exponential(150, n)).round(1)
    items = 1 + rng.poisson(np.where(typ == 1, 3.0, 1.0))
    return pd.DataFrame({"order_id": np.arange(1, n + 1), "amount": amount, "hour": hour, "weekday": rng.integers(0, 7, n),
                         "channel": np.array(["Website", "Social"])[rng.choice(2, n, p=[0.7, 0.3])], "known_device": known_device,
                         "billing_shipping_distance_km": distance, "orders_24h": n24, "account_age_days": account_age,
                         "foreign_ip": foreign_ip, "payment_method": payment, "hours_since_last_order": gap, "items": items,
                         "fraud": fraud, "fraud_type": typ})


def interactions(n_users=3000, n_items=150, k=6, seed=3003):
    rng = np.random.default_rng(seed)
    cat = rng.choice(4, n_items, p=[0.3, 0.3, 0.2, 0.2])
    centers = rng.normal(0, 1.0, (4, k))
    V = centers[cat] + rng.normal(0, 0.5, (n_items, k))
    U = rng.normal(0, 1, (n_users, k))
    pop = rng.normal(0, 0.8, n_items)
    price = np.round(np.exp(rng.normal(3.3, 0.6, n_items)), 2)
    p = _sigmoid(-3.6 + pop[None, :] + 0.55 * U @ V.T)
    bought = rng.random((n_users, n_items)) < p
    ui, ii = np.where(bought)
    n = 1 + rng.poisson(0.4, len(ui))
    aff = (U @ V.T)[ui, ii]
    rating = np.clip(np.round(3.2 + 0.5 * aff + rng.normal(0, 0.8, len(ui))), 1, 5)
    rating = np.where(rng.random(len(ui)) < 0.25, rating, np.nan)
    inter = pd.DataFrame({"customer_id": ui + 1, "product_id": ii + 1, "purchases": n, "rating": rating})
    prod = pd.DataFrame({"product_id": np.arange(1, n_items + 1), "category": np.array(list("ABCD"))[cat], "price": price,
                         "is_new": (rng.random(n_items) < 0.12).astype(int)})
    return inter, prod


def generate(folder=None):
    folder = folder or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    os.makedirs(folder, exist_ok=True)
    c = customers_ml(); c.to_csv(os.path.join(folder, "customers_ml.csv"), index=False)
    t = transactions(); t.to_csv(os.path.join(folder, "transactions.csv"), index=False)
    inter, prod = interactions()
    inter.to_csv(os.path.join(folder, "interactions.csv"), index=False); prod.to_csv(os.path.join(folder, "products_ml.csv"), index=False)
    return c, t, inter, prod


if __name__ == "__main__":
    c, t, inter, prod = generate()
    print(c.shape, "churn", c.churn_90d.mean().round(3), "| transactions", t.shape, "fraud", t.fraud.mean().round(4),
          "| interactions", inter.shape, "density", round(len(inter) / (3000 * 150), 3))
