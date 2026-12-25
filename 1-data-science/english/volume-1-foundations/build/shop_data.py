"""The shop's dataset from chapter 3 (identical to the code in the book)."""
import numpy as np
import pandas as pd


def orders():
    rng = np.random.default_rng(100)
    n = 400
    channel = rng.choice(["Social", "Website", "Shop"], size=n, p=[0.4, 0.35, 0.25])
    base = {"Social": 3.7, "Website": 3.9, "Shop": 4.1}
    amount = np.round(np.exp(rng.normal([base[c] for c in channel], 0.55)), 1)
    delivery = np.where(channel == "Shop", 0, np.round(rng.gamma(4, 0.9, size=n)) + 1).astype(int)
    satisfaction = np.clip(np.round(4.6 - 0.18 * delivery + rng.normal(0, 0.7, size=n)), 1, 5).astype(int)
    return pd.DataFrame({"channel": channel, "amount": amount, "delivery_days": delivery, "satisfaction": satisfaction})
