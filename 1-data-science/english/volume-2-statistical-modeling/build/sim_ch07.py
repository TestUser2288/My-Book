"""Simulations for chapter 7 (causal inference). The code is identical to the code used in the book.

    python3 build/sim_ch07.py   -> writes data/ch07-observational.csv, ch07-observational-truth.csv,
                                          ch07-city-panel.csv, ch07-iv.csv
"""
import os

import numpy as np
import pandas as pd


def observational(n=4000, seed=7001):
    """Targeted (non-random) welcome offer: the owner sends it mostly to engaged, young customers from social media."""
    rng = np.random.default_rng(seed)
    age = np.clip(np.round(rng.normal(36, 11, n)), 18, 75).astype(int)
    channel = rng.choice(["Social", "Website", "Shop"], n, p=[0.40, 0.35, 0.25])
    social = (channel == "Social").astype(float)
    z_eng = rng.normal(0, 1, n) + 0.3 * social - 0.01 * (age - 36)
    engagement = np.clip(np.round(50 + 15 * z_eng), 0, 100)
    ze = (engagement - 50) / 15
    p = 1 / (1 + np.exp(-(-0.5 + 0.9 * ze - 0.03 * (age - 36) + 0.6 * social)))
    offer = rng.binomial(1, p)
    channel_effect = pd.Series(channel).map({"Shop": 25.0, "Website": 0.0, "Social": -10.0}).to_numpy()
    y0 = 220 + 40 * ze - 1.2 * (age - 36) + channel_effect + rng.normal(0, 55, n)
    tau = 10 + 14 * social                       # individual effect: stronger on Social
    y1 = y0 + tau
    spend = np.where(offer == 1, y1, y0)
    obs = pd.DataFrame({"customer_id": np.arange(1, n + 1), "age": age, "channel": channel, "engagement": engagement.astype(int),
                        "offer": offer, "spend": np.round(spend, 2)})
    truth = pd.DataFrame({"customer_id": np.arange(1, n + 1), "y0": np.round(y0, 2), "y1": np.round(y1, 2)})
    return obs, truth


def city_panel(seed=7002, trend_diff=0.0):
    """20 cities x 24 months (2024-2025). Social media advertising campaign launched in July 2025 in 8 large cities."""
    rng = np.random.default_rng(seed)
    cities = [f"City {i}" for i in range(1, 21)]
    treated_cities = {"City 1", "City 2", "City 3", "City 5", "City 6", "City 8", "City 9", "City 11"}   # the 8 large cities
    months = pd.date_range("2024-01-01", "2025-12-01", freq="MS")
    season = np.log(np.array([0.70, 0.78, 0.95, 1.00, 1.10, 1.15, 1.20, 1.12, 0.90, 0.80, 1.05, 1.50]))
    common_effect = season[months.month - 1] + 0.004 * np.arange(len(months))
    rows = []
    for c in cities:
        T = c in treated_cities
        level = rng.normal(3.3, 0.25) + (0.55 if T else 0.0)
        for t, m in enumerate(months):
            D = int(T and m >= pd.Timestamp("2025-07-01"))
            log_mu = level + common_effect[t] + 0.15 * D + (trend_diff * t if T else 0.0)
            rows.append({"city": c, "month": m.strftime("%Y-%m-%d"), "t": t, "treated_group": int(T), "campaign": D,
                         "orders": int(rng.poisson(np.exp(log_mu)))})
    return pd.DataFrame(rows)


def iv(n=5000, seed=7003, strength=2.0):
    """Following the shop's social media account (a free choice, influenced by unobserved passion); instrument: random e-mail reminder."""
    rng = np.random.default_rng(seed)
    age = np.clip(np.round(rng.normal(36, 11, n)), 18, 75).astype(int)
    passion = rng.normal(0, 1, n)                    # UNOBSERVED
    reminder = rng.integers(0, 2, n)                 # instrument: drawn at random
    eta = -0.3 + strength * reminder + 0.8 * passion + 0.01 * (age - 36)
    follows = rng.binomial(1, 1 / (1 + np.exp(-eta)))
    spend = 80 + 25 * follows + 30 * passion - 0.8 * (age - 36) + rng.normal(0, 40, n)
    return pd.DataFrame({"customer_id": np.arange(1, n + 1), "age": age, "reminder": reminder, "follows_account": follows,
                         "spend": np.round(spend, 2)})


def generate(folder=None):
    folder = folder or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    os.makedirs(folder, exist_ok=True)
    obs, truth = observational()
    obs.to_csv(os.path.join(folder, "ch07-observational.csv"), index=False)
    truth.to_csv(os.path.join(folder, "ch07-observational-truth.csv"), index=False)
    city_panel().to_csv(os.path.join(folder, "ch07-city-panel.csv"), index=False)
    iv().to_csv(os.path.join(folder, "ch07-iv.csv"), index=False)


if __name__ == "__main__":
    generate()
