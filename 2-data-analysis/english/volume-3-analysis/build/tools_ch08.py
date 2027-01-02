"""Tools for chapter 8 (Pareto, ABC, benchmarking): cumulative ranking, ABC classes, Pareto curve, the shop's indicators, shared by the book and the workbook."""
import numpy as np
import pandas as pd


def pareto(values):
    """Sorts a series of positive values in decreasing order and adds rank, share of items, and cumulative share (in %); the index of the series is kept."""
    s = values.sort_values(ascending=False)
    d = pd.DataFrame({"value": s})
    d["rank"] = np.arange(1, len(d) + 1)
    d["cum_share"] = s.cumsum() / s.sum() * 100
    d["item_share"] = d["rank"] / len(d) * 100
    return d


def abc_classes(values, thresholds=(80, 95)):
    """Class A as long as the cumulative share BEFORE the item is below the first threshold, B up to the second, C after that. Returns the series of classes."""
    d = pareto(values)
    before = d["cum_share"] - d["value"] / values.sum() * 100
    cl = np.where(before < thresholds[0], "A", np.where(before < thresholds[1], "B", "C"))
    return pd.Series(cl, index=d.index)


def pareto_curve(name, series, title, labels):
    """Overlaid Pareto curves: `series` = list of DataFrames returned by `pareto`."""
    import matplotlib.pyplot as plt
    from style import setup, save, BLUE, ORANGE, AQUA, MUTED
    setup()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for d, c, e in zip(series, (BLUE, ORANGE, AQUA), labels):
        ax.plot(np.r_[0, d["item_share"]], np.r_[0, d["cum_share"]], color=c, label=e)
    ax.plot([0, 100], [0, 100], color=MUTED, lw=1, ls="--")
    ax.axhline(80, color=MUTED, lw=0.8); ax.axvline(20, color=MUTED, lw=0.8)
    ax.set_xlabel("Share of items, ranked from largest to smallest (%)"); ax.set_ylabel("Cumulative share of the value (%)")
    ax.set_title(title, loc="left"); ax.legend(loc="lower right")
    save(fig, name)


def load(D):
    """Loads the files and prepares the enriched table of order lines (year, channel, customer, category, cost, margin before tax, example sales tax of 20%)."""
    import os
    read = lambda name, **kw: pd.read_csv(os.path.join(D, name), **kw)
    orders = read("orders.csv", parse_dates=["order_date"])
    orders["year"] = orders["order_date"].dt.year
    orders["month"] = orders["order_date"].dt.month
    lines, prod, ret, cust = read("order_lines.csv"), read("products.csv"), read("returns.csv"), read("customers.csv")
    lg = lines.merge(orders[["order_id", "year", "month", "channel", "customer_id"]], on="order_id").merge(prod[["product_id", "product_name", "category", "purchase_cost", "launch_date"]], on="product_id")
    lg["margin"] = lg["amount"] / 1.2 - lg["quantity"] * lg["purchase_cost"]
    lg["returned"] = lg["line_id"].isin(ret["line_id"])
    return orders, lg, prod, ret, cust


def shop_indicators(D, year=2025):
    """The shop's indicators, named as in `industry_benchmark.csv`. Returns a DataFrame (indicator, value, direction);
    `direction` is +1 if a higher value is better, −1 if a lower one is better, 0 if it depends on the strategy. Email unsubscribes cannot be measured with these data."""
    import os
    read = lambda name, **kw: pd.read_csv(os.path.join(D, name), **kw)
    orders, lg, prod, ret, cust = load(D)
    a = lg[lg["year"] == year]
    revenue = a["amount"].sum()
    sess, inc, bal, dlv, stk = read("web_sessions.csv"), read("monthly_income_statement.csv"), read("annual_balance_sheet.csv"), read("deliveries.csv"), read("daily_stock.csv")
    inc = inc[inc["month"].str[:4] == str(year)]
    new = int((pd.to_datetime(cust["signup_date"]).dt.year == year).sum())
    o_year = orders[orders["year"] == year]
    registered = int((pd.to_datetime(cust["signup_date"]).dt.year <= year).sum())          # customers signed up by the end of the year studied
    deliv = dlv[dlv["order_date"].str[:4] == str(year)]
    v = [("Gross margin rate (before tax)", a["margin"].sum() / (revenue / 1.2) * 100, 1),
         ("Return rate (lines)", a["returned"].mean() * 100, -1),
         ("Average order value", revenue / len(o_year), 1),
         ("Website conversion rate", sess["ordered"].mean() * 100 if year == 2025 else np.nan, 1),
         ("Website share of revenue", a.loc[a["channel"] == "Website", "amount"].sum() / revenue * 100, 0),
         ("Inventory turnover (per year)", inc["purchases"].sum() / bal.loc[bal["year"] == year, "inventory"].iloc[0], 1),
         ("Stockout rate", stk["stockout"].mean() * 100 if year == 2025 else np.nan, -1),
         ("On-time deliveries", (1 - deliv["late"].mean()) * 100, 1),
         ("Customer acquisition cost", inc["marketing"].sum() / new, -1),
         ("Customers active at 12 months", o_year["customer_id"].nunique() / registered * 100, 1),
         ("Staff costs as a share of revenue", inc["staff_costs"].sum() / inc["revenue_before_tax"].sum() * 100, -1)]
    return pd.DataFrame(v, columns=["indicator", "value", "direction"])


def position(ind, industry):
    """Compares each of the shop's indicators with the industry median and quartiles: position, robust standardized gap (gap to the median
    divided by the interquartile range / 1.349), and a verdict that takes the direction into account (favorable, unfavorable, neutral)."""
    d = ind.merge(industry, on="indicator")
    d["std_gap"] = (d["value"] - d["industry_median"]) / ((d["quartile_3"] - d["quartile_1"]) / 1.349)
    d["position"] = np.where(d["value"] < d["quartile_1"], "below the 1st quartile", np.where(d["value"] > d["quartile_3"], "above the 3rd quartile", "within the interquartile range"))
    ok = (np.sign(d["std_gap"]) * d["direction"]).where(d["direction"] != 0, 0)
    d["verdict"] = np.where(d["direction"] == 0, "neutral", np.where(d["std_gap"].abs() < 0.25, "close to the median", np.where(ok > 0, "favorable", "unfavorable")))
    return d


def positioning_figure(name, d):
    """Positioning: for each indicator, the industry's interquartile band rescaled to [0, 1] and the shop's value (dot)."""
    import matplotlib.pyplot as plt
    from style import setup, save, BLUE, ORANGE, AQUA, MUTED, RED
    setup()
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    n = len(d)
    for i, r in enumerate(d.itertuples()):
        y = n - i
        spread = r.quartile_3 - r.quartile_1
        x = (r.value - r.quartile_1) / spread
        ax.barh(y, 1, left=0, height=0.5, color="#dde7f5", zorder=1)
        ax.plot([(r.industry_median - r.quartile_1) / spread] * 2, [y - 0.25, y + 0.25], color=MUTED, lw=1.4, zorder=2)
        color = {"favorable": AQUA, "unfavorable": RED}.get(r.verdict, ORANGE if r.verdict == "neutral" else BLUE)
        ax.scatter([max(min(x, 2.6), -1.6)], [y], color=color, s=42, zorder=3)
    ax.set_yticks(range(n, 0, -1)); ax.set_yticklabels(d["indicator"], fontsize=8)
    ax.set_xlim(-1.8, 2.8); ax.set_xticks([0, 1]); ax.set_xticklabels(["1st quartile\nof the industry", "3rd quartile\nof the industry"], fontsize=8)
    ax.grid(False); ax.axvline(0, color=MUTED, lw=0.5); ax.axvline(1, color=MUTED, lw=0.5)
    ax.set_title("The shop compared with the industry (fictitious data)", loc="left")
    save(fig, name)


def gini(values):
    """Gini coefficient (0 = equal distribution, close to 1 = everything in a single item) of a series of positive values."""
    x = np.sort(np.asarray(values, float))
    n = len(x)
    return float(2 * np.sum(np.arange(1, n + 1) * x) / (n * x.sum()) - (n + 1) / n)
