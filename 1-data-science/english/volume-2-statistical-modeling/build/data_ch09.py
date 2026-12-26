"""Simulated data for chapter 9 (spatial statistics), for a fictional region: a grid of zones and delivery addresses.
The code of the generators is repeated in the workbook.
    python3 build/data_ch09.py  -> writes data/ch09-zones.csv and data/ch09-deliveries.csv

Ground truth
  zones       : 12 x 12 grid, sales_per_capita = 50 + 8*z with (I - 0.9*W) z = e, W = row-standardized queen contiguity, e ~ N(0,1);
                sales_noise: independent N(50, 8^2) (no spatial structure).
  deliveries  : 200 addresses in a 100 km x 100 km square; stationary Gaussian field with exponential covariance
                C(h) = 1.0 * exp(-h/12) (practical range 36 km), mean 4 days, measurement noise (nugget) with variance 0.4.
"""
import os

import numpy as np
import pandas as pd


def queen_contiguity(n_rows, n_cols):
    """Binary neighborhood matrix (n x n) of the n_rows x n_cols grid, queen neighbors (8 directions)."""
    n = n_rows * n_cols
    W = np.zeros((n, n))
    for i in range(n_rows):
        for j in range(n_cols):
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if (di, dj) != (0, 0) and 0 <= i + di < n_rows and 0 <= j + dj < n_cols:
                        W[i * n_cols + j, (i + di) * n_cols + (j + dj)] = 1
    return W


def zone_grid(seed=9, n_rows=12, n_cols=12, rho=0.9):
    rng = np.random.default_rng(seed)
    W = queen_contiguity(n_rows, n_cols)
    W = W / W.sum(axis=1, keepdims=True)                      # row standardization
    n = n_rows * n_cols
    e = rng.normal(size=n)
    z = np.linalg.solve(np.eye(n) - rho * W, e)               # z = (I - rho W)^-1 e
    pop = np.round(rng.lognormal(8.5, 0.5, n)).astype(int)
    row, col = np.divmod(np.arange(n), n_cols)
    return pd.DataFrame({"id": np.arange(n), "row": row, "col": col, "x": col * 5.0 + 2.5, "y": row * 5.0 + 2.5,
                         "population": pop, "sales_per_capita": np.round(50 + 8 * z, 2),
                         "sales_noise": np.round(rng.normal(50, 8, n), 2)})


def deliveries(seed=27, n=200, side=100.0, sill=1.0, a=12.0, nugget=0.4, mean=4.0):
    rng = np.random.default_rng(seed)
    g = np.linspace(2, side - 2, 25)                          # 25 x 25 prediction grid
    gx, gy = np.meshgrid(g, g)
    grid = np.column_stack([gx.ravel(), gy.ravel()])
    obs = rng.uniform(0, side, size=(n, 2))
    pts = np.vstack([obs, grid])
    D = np.sqrt(((pts[:, None, :] - pts[None, :, :]) ** 2).sum(axis=2))
    C = sill * np.exp(-D / a)
    field = mean + np.linalg.cholesky(C + 1e-8 * np.eye(len(pts))) @ rng.normal(size=len(pts))
    z = field[:n] + rng.normal(0, np.sqrt(nugget), n)
    df = pd.DataFrame({"x": np.round(obs[:, 0], 2), "y": np.round(obs[:, 1], 2), "delivery_days": np.round(z, 3)})
    df["fold"] = rng.permutation(np.arange(n) % 5)            # 5 folds for cross-validation
    truth = pd.DataFrame({"x": grid[:, 0], "y": grid[:, 1], "field": field[n:]})
    return df, truth


def generate(folder=None):
    folder = folder or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    os.makedirs(folder, exist_ok=True)
    zone_grid().to_csv(os.path.join(folder, "ch09-zones.csv"), index=False)
    deliv, _ = deliveries()
    deliv.to_csv(os.path.join(folder, "ch09-deliveries.csv"), index=False)


if __name__ == "__main__":
    generate()
