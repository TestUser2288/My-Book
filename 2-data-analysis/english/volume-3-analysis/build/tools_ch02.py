"""Tools for chapter 2 (Volume III, Series 2): data loading and small test functions, shared by the book (hidden blocks) and the workbook.

    import tools_ch02 as O
    d = O.load()          # ab_email, ab_site, days, orders (with the order value), lines, returns, products
"""
import os
import types
import numpy as np
import pandas as pd
from scipy import stats

DATA = os.environ.get("DATA") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def read(name, **kw):
    return pd.read_csv(os.path.join(DATA, name), **kw)


def load():
    """Returns a namespace with the chapter's tables."""
    d = types.SimpleNamespace()
    d.email = read("ab_email.csv")
    d.site = read("ab_site.csv")
    d.days = read("daily_activity.csv", parse_dates=["date"])
    d.days["month"] = d.days["date"].dt.strftime("%Y-%m")
    d.orders = read("orders.csv")
    d.lines = read("order_lines.csv")
    d.returns = read("returns.csv")
    d.products = read("products.csv")
    d.orders["order_value"] = d.orders["order_id"].map(d.lines.groupby("order_id")["amount"].sum())
    return d


def two_proportions(x_a, n_a, x_b, n_b):
    """Compares two proportions (B against A): gap, 95% confidence interval (Wald), z and p-value (pooled z, two-sided)."""
    pa, pb = x_a / n_a, x_b / n_b
    p = (x_a + x_b) / (n_a + n_b)
    se0 = np.sqrt(p * (1 - p) * (1 / n_a + 1 / n_b))
    z = (pb - pa) / se0
    se = np.sqrt(pa * (1 - pa) / n_a + pb * (1 - pb) / n_b)
    return {"pa": pa, "pb": pb, "gap": pb - pa, "ci_low": pb - pa - 1.96 * se, "ci_high": pb - pa + 1.96 * se, "z": z, "p": 2 * (1 - stats.norm.cdf(abs(z)))}


def holm(pvals):
    """Holm's correction: adjusted p-values, in the order of the input."""
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    current = 0.0
    for rank, i in enumerate(order):
        current = max(current, (m - rank) * p[i])
        adj[i] = min(1.0, current)
    return adj


def p_aa(rng, n_days=21, per_day=900, rate=0.035):
    """An A/A test (no effect) followed day after day: returns the (two-sided) p-value of each day, computed on the cumulative data."""
    a = np.cumsum(rng.binomial(per_day, rate, n_days))
    b = np.cumsum(rng.binomial(per_day, rate, n_days))
    n = np.arange(1, n_days + 1) * per_day
    p = (a + b) / (2 * n)
    se = np.sqrt(p * (1 - p) * 2 / n)
    z = (b - a) / n / se
    return 2 * (1 - stats.norm.cdf(np.abs(z)))


def simulated_power(rng, p_a, p_b, n, trials=4000, alpha=0.05):
    """Share of the simulated experiments that detect the gap (two-sided z-test)."""
    xa = rng.binomial(n, p_a, trials)
    xb = rng.binomial(n, p_b, trials)
    p = (xa + xb) / (2 * n)
    z = (xb - xa) / n / np.sqrt(p * (1 - p) * 2 / n)
    return float((2 * (1 - stats.norm.cdf(np.abs(z))) < alpha).mean())


def size_two_proportions(p_a, p_b, alpha=0.05, power=0.8):
    """Sample size per group to detect p_a against p_b (classic formula, two-sided test)."""
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return (za + zb) ** 2 * (p_a * (1 - p_a) + p_b * (1 - p_b)) / (p_b - p_a) ** 2


def size_two_means(gap, sigma, alpha=0.05, power=0.8):
    """Sample size per group to detect a gap between means (same standard deviation sigma in both groups)."""
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return 2 * (za + zb) ** 2 * sigma ** 2 / gap ** 2
