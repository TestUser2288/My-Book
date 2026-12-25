"""Simulated datasets for Volume II: the world of "The shop, 2016-2025".

One generator, fixed seeds: every chapter reads the same files from data/.
    python3 build/shop_data2.py        -> writes data/customers.csv, satisfaction_survey.csv, monthly_sales.csv

Tables
------
customers.csv (2000 rows, one customer per row)
    customer_id, age, city, acquisition_channel (Social/Website/Shop), signup_date,
    welcome_offer (0/1, ASSIGNED AT RANDOM: a randomized experiment),
    orders_per_year (integer, overdispersed), average_order ($, 0 if no order),
    annual_spend ($, 0 for customers without an order: skewed, with many zeros),
    repurchase_12m (0/1), tenure_months (observed length of the relationship), churn (1 = departure observed, 0 = censored).
satisfaction_survey.csv (about 1200 respondents: 60% of customers, drawn at random)
    customer_id, q1..q8 (ratings from 1 to 5); q1-q4 measure the quality of the products
    and q5-q8 the quality of service/delivery (two correlated latent factors).
monthly_sales.csv (120 months, January 2016 to December 2025)
    month (YYYY-MM-01), revenue ($), orders, promo (0/1), covid (0/1: March-June 2020).
    Trend + yearly seasonality (peak in December) + autocorrelated noise + the 2020 shock.

Ground truth (useful for checking the models: do NOT reveal it before the end of each study)
    average order: log(average_order) = 4.00 + 0.008*(age-36) + {Shop:+0.22, Website:+0.05, Social:-0.12} + 0.12*F1 + noise(0.35)
    orders_per_year ~ NegBin(mean exp(1.25 + 0.22*F1 + 0.10*F2 + {Website:+0.15, Shop:+0.05} - 0.005*(age-36)), k=2)
    repurchase_12m ~ Bernoulli(logit^-1(-0.35 + 0.45*F1 + 0.35*F2 - 0.015*(age-36) + 0.55*offer + {Shop:+0.3}))
    tenure ~ Weibull(shape 1.35), scale exp(3.6 + 0.30*F2 + 0.35*offer + {Shop:+0.30, Social:-0.15} + 0.008*(age-36))
"""
import os

import numpy as np
import pandas as pd

END = pd.Timestamp("2025-12-31")


def customers(n=2000, seed=2016):
    rng = np.random.default_rng(seed)
    age = np.clip(np.round(rng.normal(36, 11, n)), 18, 75).astype(int)
    city = rng.choice(["City E", "City D", "City C", "City B", "City A", "Another city"], n, p=[0.30, 0.18, 0.15, 0.12, 0.10, 0.15])
    channel = rng.choice(["Social", "Website", "Shop"], n, p=[0.40, 0.35, 0.25])
    days = rng.integers(0, (pd.Timestamp("2025-06-30") - pd.Timestamp("2019-01-01")).days + 1, n)
    signup = pd.Timestamp("2019-01-01") + pd.to_timedelta(days, unit="D")
    offer = rng.integers(0, 2, n)
    # two correlated latent factors: F1 = taste for the products, F2 = sensitivity to service
    corr = 0.3
    z = rng.normal(size=(n, 2))
    F1 = z[:, 0]
    F2 = corr * z[:, 0] + np.sqrt(1 - corr**2) * z[:, 1]
    a = age - 36
    channel_effect = pd.Series(channel).map({"Shop": 0.22, "Website": 0.05, "Social": -0.12}).to_numpy()
    mu = 1.25 + 0.22 * F1 + 0.10 * F2 + pd.Series(channel).map({"Website": 0.15, "Shop": 0.05, "Social": 0.0}).to_numpy() - 0.005 * a
    k = 2.0
    lam = rng.gamma(k, np.exp(mu) / k)
    orders = rng.poisson(lam)
    log_order = 4.0 + 0.008 * a + channel_effect + 0.12 * F1 + rng.normal(0, 0.35, n)
    average_order = np.where(orders > 0, np.round(np.exp(log_order), 2), 0.0)
    spend = np.where(orders > 0, np.round(orders * np.exp(log_order) * rng.gamma(40, 1 / 40, n), 2), 0.0)
    eta = -0.35 + 0.45 * F1 + 0.35 * F2 - 0.015 * a + 0.55 * offer + pd.Series(channel).map({"Shop": 0.3}).fillna(0).to_numpy()
    repurchase = rng.binomial(1, 1 / (1 + np.exp(-eta)))
    # survival: Weibull tenure (months), administrative censoring on 2025-12-31 + a few losses to follow-up
    scale = np.exp(3.6 + 0.30 * F2 + 0.35 * offer + pd.Series(channel).map({"Shop": 0.30, "Social": -0.15, "Website": 0.0}).to_numpy() + 0.008 * a)
    t = scale * rng.weibull(1.35, n)
    max_obs = (END - signup).days / 30.4375
    lost = rng.exponential(120, n)               # losses to follow-up are very rare
    tenure = np.minimum.reduce([t, max_obs, lost])
    churn = (t <= np.minimum(max_obs, lost)).astype(int)
    df = pd.DataFrame({
        "customer_id": np.arange(1, n + 1), "age": age, "city": city, "acquisition_channel": channel,
        "signup_date": signup.strftime("%Y-%m-%d"), "welcome_offer": offer,
        "orders_per_year": orders, "average_order": average_order, "annual_spend": spend,
        "repurchase_12m": repurchase, "tenure_months": np.round(tenure, 2), "churn": churn})
    return df, F1, F2


def survey(F1, F2, seed=2017):
    rng = np.random.default_rng(seed)
    n = len(F1)
    responds = rng.random(n) < 0.60
    loadings = [(0.80, 0), (0.70, 0), (0.75, 0), (0.60, 0), (0.80, 1), (0.70, 1), (0.75, 1), (0.65, 1)]
    cols = {}
    for j, (l, f) in enumerate(loadings, start=1):
        F = F1 if f == 0 else F2
        raw = l * F + np.sqrt(1 - l**2) * rng.normal(size=n)
        cols[f"q{j}"] = np.clip(np.round(3.6 + 0.95 * raw), 1, 5).astype(int)
    q = pd.DataFrame(cols)
    q.insert(0, "customer_id", np.arange(1, n + 1))
    return q[responds].reset_index(drop=True)


def sales(seed=2018):
    rng = np.random.default_rng(seed)
    month = pd.date_range("2016-01-01", "2025-12-01", freq="MS")
    t = np.arange(len(month))
    season = np.array([0.62, 0.72, 0.95, 1.00, 1.12, 1.18, 1.22, 1.15, 0.90, 0.78, 1.05, 1.55])
    s = season[month.month - 1]
    # AR(1) on the log scale
    e = np.zeros(len(month))
    for i in range(1, len(month)):
        e[i] = 0.5 * e[i - 1] + rng.normal(0, 0.07)
    promo = (rng.random(len(month)) < 0.15).astype(int)
    covid = ((month >= "2020-03-01") & (month <= "2020-06-01")).astype(int)
    log_revenue = np.log(1000) + 0.0075 * t + np.log(s) + e + 0.10 * promo - 0.55 * covid
    revenue = np.round(np.exp(log_revenue), 1)
    orders = rng.poisson(revenue / 58.0)
    return pd.DataFrame({"month": month.strftime("%Y-%m-%d"), "revenue": revenue, "orders": orders, "promo": promo, "covid": covid})


def generate(folder=None):
    folder = folder or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    os.makedirs(folder, exist_ok=True)
    c, F1, F2 = customers()
    c.to_csv(os.path.join(folder, "customers.csv"), index=False)
    survey(F1, F2).to_csv(os.path.join(folder, "satisfaction_survey.csv"), index=False)
    sales().to_csv(os.path.join(folder, "monthly_sales.csv"), index=False)
    return c


if __name__ == "__main__":
    c = generate()
    print(c.describe().round(2).T)
