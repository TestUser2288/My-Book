"""Tools for chapter 11 (operations and supply chain): loading, intervals, reconstructed lead times, replay of the inventory policy."""
import os
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.environ.get("DATA") or os.path.join(ROOT, "data")


def load():
    deliv = pd.read_csv(os.path.join(D, "deliveries.csv"), parse_dates=["order_date", "ship_date", "delivery_date"])
    deliv = deliv[deliv["delivery_mode"] != "Store pickup"].copy()
    deliv["preparation"] = (deliv["ship_date"] - deliv["order_date"]).dt.days
    deliv["transit"] = (deliv["delivery_date"] - deliv["ship_date"]).dt.days
    deliv["total"] = (deliv["delivery_date"] - deliv["order_date"]).dt.days
    deliv["month"] = deliv["order_date"].dt.month
    deliv["year"] = deliv["order_date"].dt.year
    purch = pd.read_csv(os.path.join(D, "purchase_orders.csv"), parse_dates=["order_date"])
    purch["gap_days"] = purch["actual_days"] - purch["promised_days"]
    purch["is_late"] = (purch["gap_days"] > 0).astype(int)
    purch["fill_rate"] = purch["received_quantity"] / purch["ordered_quantity"]
    stk = pd.read_csv(os.path.join(D, "daily_stock.csv"), parse_dates=["date"])
    prod = pd.read_csv(os.path.join(D, "products.csv"))
    return deliv, purch, stk, prod


def wilson(k, n, z=1.96):
    """Wilson interval of a proportion k/n"""
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, c - h, c + h


def reconstructed_lead_times(stk):
    """restocking lead time: days between crossing the reorder point and the arrival (a sudden rise in stock)"""
    L = []
    for _, g in stk.groupby("product_id"):
        s, rp = g["closing_stock"].values, g["reorder_point"].iloc[0]
        arr = np.where(np.diff(s) > 5)[0] + 1
        prev = 0
        for a in arr:
            seg = np.where(s[prev:a] <= rp)[0]
            if len(seg):
                L.append(a - (prev + seg[0]))
            prev = a
    return np.array(L)


def replay(stk, rop_by_product, qty_by_product, lead_times, seed=7, n_rep=20):
    """replays each product's demand under a policy (reorder point, quantity); lead times are drawn from `lead_times`.
    Returns (share of days with a stockout, average stock in days of demand, number of orders per year)."""
    rng = np.random.default_rng(seed)
    out = days = stock_sum = demand_sum = n_orders = 0
    for rep in range(n_rep):
        for p, g in stk.groupby("product_id"):
            v = g["demand"].values
            rop, q = rop_by_product[p], qty_by_product[p]
            stock = int(v.mean() * 25)
            arr = {}
            on_the_way = False
            for i in range(len(v)):
                if i in arr:
                    stock += arr.pop(i); on_the_way = False
                sold = min(int(v[i]), stock)
                stock -= sold
                out += int(v[i] > sold); days += 1; stock_sum += stock; demand_sum += v[i]
                if stock <= rop and not on_the_way:
                    arr[i + int(rng.choice(lead_times))] = q; on_the_way = True; n_orders += 1
    return out / days, stock_sum / demand_sum, n_orders / (n_rep * stk["product_id"].nunique())
