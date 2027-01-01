"""Tools of chapter 1 (statistics): loading the shop's data, summaries, confidence intervals. Shared by the book (hidden blocks) and the workbook."""
import os
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_xl as X

DATA = os.environ.get("DATA") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def load(root=None):
    """Returns a namespace: orders (with `order_value` and dates), lines, products, customers, returns, days."""
    r = root or DATA
    read = lambda name: pd.read_csv(os.path.join(r, name))
    orders, lines, products, customers, returns, days = (read(n) for n in (
        "orders.csv", "order_lines.csv", "products.csv", "customers.csv", "returns.csv", "daily_activity.csv"))
    order_value = lines.groupby("order_id")["amount"].sum().rename("order_value")
    orders = orders.merge(order_value, on="order_id")
    orders["order_date"] = pd.to_datetime(orders["order_date"])
    orders["year"] = orders["order_date"].dt.year
    orders["month"] = orders["order_date"].dt.month
    days["date"] = pd.to_datetime(days["date"])
    days["year"] = days["date"].dt.year
    days["month"] = days["date"].dt.month
    days["day_of_week"] = days["date"].dt.dayofweek
    lines = lines.merge(products[["product_id", "category", "purchase_cost"]], on="product_id").merge(
        orders[["order_id", "channel", "year", "order_date"]], on="order_id")
    lines["returned"] = lines["line_id"].isin(returns["line_id"]).astype(int)
    return SimpleNamespace(orders=orders, lines=lines, products=products, customers=customers, returns=returns, days=days)


def mean_ci(x, level=0.95):
    """confidence interval (Student) of the mean: (lower bound, upper bound)"""
    from scipy import stats
    x = np.asarray(x, float)
    m, se = x.mean(), x.std(ddof=1) / np.sqrt(len(x))
    t = stats.t.ppf(0.5 + level / 2, len(x) - 1)
    return m - t * se, m + t * se


def proportion_ci(k, n, level=0.95, method="wald"):
    """confidence interval of a proportion (Wald or Wilson)"""
    from scipy import stats
    z = stats.norm.ppf(0.5 + level / 2)
    p = k / n
    if method == "wald":
        h = z * np.sqrt(p * (1 - p) / n)
        return p - h, p + h
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def fmt(x, nd=2):
    """number with a thousands comma and a decimal point"""
    return f"{x:,.{nd}f}"
