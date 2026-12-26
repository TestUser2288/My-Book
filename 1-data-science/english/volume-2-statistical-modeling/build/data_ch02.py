"""Dataset for chapter 2 (section 2.5, GAMs): browsing sessions on the shop's website.

    python3 build/data_ch02.py   -> writes data/ch02-sessions.csv

1,500 sessions: `duration_min` (length of the session, minutes) and `purchase` (0/1).
Ground truth: logit P(purchase) = -1.8 + 3.0*exp(-((duration-10)/5)^2) - 0.04*duration
(a "hump" around 10 minutes: too short = did not look enough, too long = a lost visitor).
"""
import os

import numpy as np
import pandas as pd


def sessions(n=1500, seed=252):
    rng = np.random.default_rng(seed)
    d = np.round(rng.gamma(4.0, 2.8, n).clip(0.5, 35), 1)
    eta = -1.8 + 3.0 * np.exp(-((d - 10) / 5) ** 2) - 0.04 * d
    purchase = rng.binomial(1, 1 / (1 + np.exp(-eta)))
    return pd.DataFrame({"duration_min": d, "purchase": purchase})


if __name__ == "__main__":
    folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    sessions().to_csv(os.path.join(folder, "ch02-sessions.csv"), index=False)
    print(sessions().describe().round(2))
