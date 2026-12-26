"""Hierarchical dataset for chapter 1 (section 1.7): the shop's pickup points.
The same code appears in the book (1.7.1). Usage: python3 build/data_ch01.py  -> data/ch01-pickup-points.csv

30 pickup points (urban or not); for each order collected at a pickup point: delivery time (days) and satisfaction
rating out of 20. Ground truth: rating = 12 + 1.2*urban + u0_j + (-0.7 + u1_j)*(delivery_days - 5) + noise(1.8),
with u0_j ~ N(0, 1.6²) (intercept specific to each pickup point) and u1_j ~ N(0, 0.3²) (slope specific to each pickup point).
"""
import os

import numpy as np
import pandas as pd


def pickup_points(seed=41):
    """Return the table of orders and the true random effects (u0, u1), the size and the type of each pickup point."""
    rng = np.random.default_rng(seed)
    J = 30
    sizes = np.clip(np.round(rng.lognormal(np.log(12), 0.8, J)), 3, 60).astype(int)    # orders per pickup point (very uneven)
    urban = (rng.random(J) < 0.5).astype(int)
    u0 = rng.normal(0, 1.6, J)
    u1 = rng.normal(0, 0.3, J)
    rows = []
    for j in range(J):
        days = rng.integers(1, 11, sizes[j])
        rating = 12 + 1.2 * urban[j] + u0[j] + (-0.7 + u1[j]) * (days - 5) + rng.normal(0, 1.8, sizes[j])
        for d, y in zip(days, rating):
            rows.append((f"P{j + 1:02d}", urban[j], int(d), round(float(y), 2)))
    return pd.DataFrame(rows, columns=["pickup_point", "urban", "delivery_days", "rating"]), u0, u1, sizes, urban


if __name__ == "__main__":
    folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    df = pickup_points()[0]
    df.to_csv(os.path.join(folder, "ch01-pickup-points.csv"), index=False)
    print(df.shape, "| pickup points:", df["pickup_point"].nunique())
