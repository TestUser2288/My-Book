"""Tools for chapter 3 (regression): loading the data, and small functions shared by the book and the workbook."""
import numpy as np
import pandas as pd

FORMULA = "np.log(order_count) ~ promo_active + weekly_ads + rainy_day + C(weekday) + C(month) + t"


def load_days(folder="data"):
    """one day per row, with the ad spend of the last seven days (in thousands of dollars), rain as 0/1, the month, and time in years"""
    d = pd.read_csv(f"{folder}/daily_activity.csv", parse_dates=["date"])
    d["weekly_ads"] = d["ad_spend"].rolling(7, min_periods=7).sum() / 1000
    d["month"] = d["date"].dt.month
    d["year"] = d["date"].dt.year
    d["t"] = (d["date"] - d["date"].min()).dt.days / 365.25
    d["rainy_day"] = (d["rain_mm"] > 1).astype(int)
    return d.dropna(subset=["weekly_ads"]).reset_index(drop=True)


def load_lines(folder="data"):
    """one order line per row, with the channel, the category, and a return indicator"""
    o = pd.read_csv(f"{folder}/orders.csv", usecols=["order_id", "channel"])
    l = pd.read_csv(f"{folder}/order_lines.csv")
    r = pd.read_csv(f"{folder}/returns.csv", usecols=["line_id"])
    p = pd.read_csv(f"{folder}/products.csv", usecols=["product_id", "category"])
    x = l.merge(o, on="order_id").merge(p, on="product_id")
    x["returned"] = x["line_id"].isin(r["line_id"]).astype(int)
    x["promo"] = (x["discount_pct"] > 0).astype(int)
    return x


def pct(beta):
    """percentage effect of a coefficient from a model on the logarithm"""
    return (np.exp(beta) - 1) * 100
