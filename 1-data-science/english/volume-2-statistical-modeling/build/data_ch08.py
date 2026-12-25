"""Simulated datasets of chapter 8 (design of experiments), fixed seeds.

    python3 build/data_ch08.py     -> writes data/ch08-*.csv

Ground truth (to be revealed only AFTER each analysis in the book)
------------------------------------------------------------------
ch08-displays.csv        (4 window display layouts × 12 days, order of the days drawn at random; sales in $)
    true means: Classic 200, Color 215, Theme 240, Top product 205; residual standard deviation 30.
ch08-displays-blocks.csv (8 weeks = blocks × 4 layouts, each once a week, random order within the week)
    sales = 200 + week effect (standard deviation 45) + layout effect {Classic 0, Color +15, Theme +40, Top product +5} + noise (standard deviation 14).
    (seed 811: seeds 802 and 803 gave atypical samples, one with an abnormally low residual mean square (63 instead
    of ~196), the other with nearly identical weeks. We kept the first seed that gave a representative sample on these three points
    (residual, variability between weeks, estimated effects). The generator is correct: mean residual mean square of 195 over 400 seeds.)
ch08-packaging-channel.csv (3 packagings × 2 channels × 10 orders; order value in $, standard deviation 9)
    order_value = 50 + {Kraft 0, Textile +3, Gift box +10 (Website) or +22 (Social)} + {Website 0, Social -4}; so there is an INTERACTION.
ch08-factorial-2p3.csv   (2^3 design replicated twice: 16 runs, random order; response = orders in the week)
    A = gift packaging (-1 standard, +1 gift), B = price (-1 regular, +1 10% promotion), C = reminder (-1 email, +1 social media post)
    model in coded units: 60 + 4A + 6B + 2C - 2.5AB + 1.5BC; noise: standard deviation 3.5  (effects = 2 x coefficients).
ch08-factorial-2p4.csv   (UNreplicated 2^4 design: 16 runs; response = orders in the week)
    factors A, B, C as above + D = personalized message (-1 no, +1 yes)
    coded model: 60 + 4A + 6B - 3AB + 2.5D; noise: standard deviation 1.5.
ch08-ccd-firing.csv      (central composite design with 2 factors, 13 runs; response = % of defect-free pieces)
    x1 = (temperature - 1000)/40 in °C; x2 = (duration - 6) in hours; α = sqrt(2); 5 runs at the center
    y = 84 + 3 x1 + 1 x2 - 4 x1^2 - 6 x2^2 + 2.5 x1 x2 + noise (standard deviation 0.9);  true optimum at (x1, x2) = (0.429, 0.173).
"""
import itertools
import os

import numpy as np
import pandas as pd

FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
LAYOUTS = ["Classic", "Color", "Theme", "Top product"]


def displays(seed=801):
    rng = np.random.default_rng(seed)
    true_means = {"Classic": 200, "Color": 215, "Theme": 240, "Top product": 205}
    labels = np.repeat(LAYOUTS, 12)
    labels = rng.permutation(labels)                   # random assignment of the 48 days
    sales = np.array([true_means[a] for a in labels]) + rng.normal(0, 30, 48)
    return pd.DataFrame({"day": np.arange(1, 49), "layout": labels, "sales": np.round(sales, 1)})


def displays_blocks(seed=811):
    rng = np.random.default_rng(seed)
    eff = {"Classic": 0, "Color": 15, "Theme": 40, "Top product": 5}
    week = rng.normal(0, 45, 8)
    rows = []
    for w in range(8):
        for a in rng.permutation(LAYOUTS):            # random order within the block
            rows.append((w + 1, a, round(200 + week[w] + eff[a] + rng.normal(0, 14), 1)))
    return pd.DataFrame(rows, columns=["week", "layout", "sales"])


def packaging_channel(seed=803):
    rng = np.random.default_rng(seed)
    rows = []
    for pack, chan in itertools.product(["Kraft", "Textile", "Gift box"], ["Website", "Social"]):
        mu = 50 + {"Kraft": 0, "Textile": 3, "Gift box": 10 if chan == "Website" else 22}[pack] + (0 if chan == "Website" else -4)
        for _ in range(10):
            rows.append((pack, chan, round(mu + rng.normal(0, 9), 1)))
    df = pd.DataFrame(rows, columns=["packaging", "channel", "order_value"])
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)


def design_2k(k):
    """Full 2^k factorial design in standard order (A varies fastest), coded units -1/+1."""
    return np.array([[(1 if (i >> j) & 1 else -1) for j in range(k)] for i in range(2**k)])


def factorial_2p3(seed=804):
    rng = np.random.default_rng(seed)
    X = np.vstack([design_2k(3)] * 2)
    A, B, C = X.T
    y = 60 + 4 * A + 6 * B + 2 * C - 2.5 * A * B + 1.5 * B * C + rng.normal(0, 3.5, len(X))
    df = pd.DataFrame({"A": A, "B": B, "C": C, "orders": np.round(y, 1), "replicate": np.repeat([1, 2], 8)})
    df.insert(0, "run_order", rng.permutation(len(df)) + 1)  # run order drawn at random
    return df.sort_values("run_order").reset_index(drop=True)


def factorial_2p4(seed=805):
    rng = np.random.default_rng(seed)
    X = design_2k(4)
    A, B, C, D = X.T
    y = 60 + 4 * A + 6 * B - 3 * A * B + 2.5 * D + rng.normal(0, 1.5, len(X))
    df = pd.DataFrame({"A": A, "B": B, "C": C, "D": D, "orders": np.round(y, 1)})
    df.insert(0, "run_order", rng.permutation(len(df)) + 1)
    return df.sort_values("run_order").reset_index(drop=True)


def ccd_firing(seed=806):
    rng = np.random.default_rng(seed)
    a = np.sqrt(2)
    pts = [(-1, -1), (1, -1), (-1, 1), (1, 1), (-a, 0), (a, 0), (0, -a), (0, a)] + [(0, 0)] * 5
    x1, x2 = np.array(pts).T
    y = 84 + 3 * x1 + 1 * x2 - 4 * x1**2 - 6 * x2**2 + 2.5 * x1 * x2 + rng.normal(0, 0.9, len(x1))
    df = pd.DataFrame({"x1": np.round(x1, 4), "x2": np.round(x2, 4),
                       "temperature_C": np.round(1000 + 40 * x1, 1), "duration_h": np.round(6 + x2, 2),
                       "success": np.round(y, 1)})
    df.insert(0, "run_order", rng.permutation(len(df)) + 1)
    return df.sort_values("run_order").reset_index(drop=True)


def generate():
    os.makedirs(FOLDER, exist_ok=True)
    for name, f in [("displays", displays), ("displays-blocks", displays_blocks), ("packaging-channel", packaging_channel),
                    ("factorial-2p3", factorial_2p3), ("factorial-2p4", factorial_2p4), ("ccd-firing", ccd_firing)]:
        f().to_csv(os.path.join(FOLDER, f"ch08-{name}.csv"), index=False)


if __name__ == "__main__":
    generate()
    for f in sorted(os.listdir(FOLDER)):
        if f.startswith("ch08-"):
            print(f, pd.read_csv(os.path.join(FOLDER, f)).shape)
