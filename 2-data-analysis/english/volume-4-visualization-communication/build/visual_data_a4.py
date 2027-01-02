#!/usr/bin/env python3
"""SIMULATED data for Series 2 (Data Analyst), Volume IV "Visualization and Communication": fixed seeds, everything is fictional.

The shop's data from Volume III are reused (`analysis_data_a3.py`, copied unchanged: customers, orders, lines, returns, days, web sessions, campaigns, budget,
deliveries, accounts, and so on; see its docstring for the built-in truth), and one file is added:
cities.csv: the 20 fictional cities ("City A ... City T") with coordinates on a FICTIONAL MAP (x, y in km, no real geography), a fictional region ("Region 1 ... 4") and a fictional
    population; used for the maps (no real geographic data are used or downloaded).
Usage: python build/visual_data_a4.py -> writes data/ (a few seconds).
"""
import os
import numpy as np
import pandas as pd

import analysis_data_a3 as A3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")


def cities(seed=9001):
    rng = np.random.default_rng(seed)
    n = 20
    # an irregular 5 x 4 grid on a 120 x 90 km map, with noise
    gx, gy = np.meshgrid(np.linspace(10, 110, 5), np.linspace(10, 80, 4))
    xy = np.column_stack([gx.ravel(), gy.ravel()]) + rng.normal(0, 4.5, (n, 2))
    pop = np.round(np.exp(-np.arange(n) / 7.0) * 180000 * rng.uniform(0.8, 1.2, n), -2).astype(int)
    rng.shuffle(pop)
    reg = np.where(xy[:, 0] < 45, np.where(xy[:, 1] < 45, "Region 1", "Region 2"), np.where(xy[:, 1] < 45, "Region 3", "Region 4"))
    return pd.DataFrame({"city": [f"City {chr(65 + i)}" for i in range(n)], "x_km": xy[:, 0].round(1), "y_km": xy[:, 1].round(1), "region": reg, "population": pop})


def generate(folder=DATA):
    A3.generate(folder)
    v = cities()
    v.to_csv(os.path.join(folder, "cities.csv"), index=False)
    print(f"{'cities.csv':34s} {len(v):>8d} rows")


if __name__ == "__main__":
    generate()
