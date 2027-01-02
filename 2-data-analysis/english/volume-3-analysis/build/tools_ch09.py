"""Tools for chapter 9 (financial analysis): loading, annual accounts, ratios, fixed/variable costs, break-even point, profitability by channel.
Everything is SIMULATED (see the docstring of analysis_data_a3.py): example sales tax of 20%, net income approximated at 70% of operating income."""
import os
import numpy as np
import pandas as pd
import statsmodels.api as sm

SALES_TAX = 0.20
D = os.environ.get("DATA") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
EXPENSES = ["staff_costs", "rent_utilities", "marketing", "delivery", "bank_fees", "depreciation", "other_costs"]
CURRENT_LOAN_PART = 15000          # assumed yearly repayment: part of the loan due within one year (assumption of the chapter)


def load():
    read = lambda name, **kw: pd.read_csv(os.path.join(D, name), **kw)
    inc = read("monthly_income_statement.csv")
    inc["year"] = inc["month"].str[:4].astype(int)
    return inc, read("annual_balance_sheet.csv"), read("orders.csv"), read("order_lines.csv"), read("products.csv"), read("campaigns.csv"), read("industry_benchmark.csv")


def annual(inc):
    """annual income statement (sum of the 12 months)"""
    cols = ["revenue_before_tax", "purchases", "stock_change", "gross_margin"] + EXPENSES + ["operating_income"]
    a = inc.groupby("year")[cols].sum()
    a["total_expenses"] = a[EXPENSES].sum(axis=1)
    return a


def monthly_sales(orders, lines):
    """revenue before tax by month, rebuilt from the order lines of the database (amount with tax / 1.2)"""
    x = lines.merge(orders[["order_id", "order_date"]], on="order_id")
    x["month"] = x["order_date"].str[:7]
    return (x.groupby("month")["amount"].sum() / (1 + SALES_TAX)).rename("db_revenue_before_tax")


def ratios(a, b, bm=None):
    """annual ratios. a: annual income statement; b: annual balance sheet (indexed by year)"""
    r = pd.DataFrame(index=a.index)
    r["gross_margin_rate"] = a["gross_margin"] / a["revenue_before_tax"]
    r["operating_margin_rate"] = a["operating_income"] / a["revenue_before_tax"]
    r["approx_net_income"] = 0.7 * a["operating_income"]
    eq = b["equity"]
    r["return_on_equity"] = r["approx_net_income"] / eq
    r["inventory_turnover"] = a["purchases"] / b["inventory"]
    r["inventory_days"] = 365 / r["inventory_turnover"]
    r["receivable_days"] = b["receivables"] / a["revenue_before_tax"] * 365
    r["payable_days"] = b["payables"] / a["purchases"] * 365
    r["wcr"] = b["inventory"] + b["receivables"] - b["payables"]
    r["wcr_days_of_revenue"] = r["wcr"] / a["revenue_before_tax"] * 365
    current = b["payables"] + b["other_liabilities"] + CURRENT_LOAN_PART
    r["current_ratio"] = (b["inventory"] + b["receivables"] + b["cash"]) / current
    r["cash_ratio"] = b["cash"] / current
    r["loan_to_equity"] = b["loan"] / eq
    r["equity_ratio"] = eq / (eq + b["loan"] + b["payables"] + b["other_liabilities"])
    r["staff_share"] = a["staff_costs"] / a["revenue_before_tax"]
    return r


def cost_regression(inc):
    """for each cost line: monthly cost ~ a + b x revenue before tax of the month; returns slope (variable part), constant, R²"""
    X = sm.add_constant(inc["revenue_before_tax"])
    out = {}
    for c in ["purchases", "staff_costs", "rent_utilities", "marketing", "delivery", "bank_fees", "depreciation", "other_costs"]:
        m = sm.OLS(inc[c], X).fit()
        ci = m.conf_int().loc["revenue_before_tax"]
        out[c] = {"slope": m.params["revenue_before_tax"], "constant": m.params["const"], "r2": m.rsquared, "ci_low": ci[0], "ci_high": ci[1]}
    return pd.DataFrame(out).T


def break_even(revenue, vc, fc):
    """break-even point: revenue* = FC / contribution margin rate"""
    rate = 1 - vc / revenue
    return {"cm_rate": rate, "break_even": fc / rate, "margin_of_safety": (revenue - fc / rate) / revenue, "leverage": (revenue - vc) / (revenue - vc - fc)}


def channel_profitability(orders, lines, prod, inc, camp, year=2025):
    """income by channel for the year, with two allocation keys for the shared costs"""
    x = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id").merge(prod[["product_id", "purchase_cost"]], on="product_id")
    x = x[x["order_date"].str[:4] == str(year)]
    x["revenue_before_tax"] = x["amount"] / (1 + SALES_TAX)
    x["purchases"] = x["quantity"] * x["purchase_cost"]
    g = x.groupby("channel").agg(revenue_before_tax=("revenue_before_tax", "sum"), purchases=("purchases", "sum"), lines=("line_id", "size"), with_tax=("amount", "sum"))
    oc = orders[orders["order_date"].str[:4] == str(year)].groupby("channel").size().rename("orders")
    g = g.join(oc)
    g["gross_margin"] = g["revenue_before_tax"] - g["purchases"]
    c = inc[inc["year"] == year]
    tot = {k: c[k].sum() for k in ["delivery", "marketing", "bank_fees", "staff_costs", "rent_utilities", "depreciation", "other_costs"]}
    g["bank_fees"] = g["with_tax"] / g["with_tax"].sum() * tot["bank_fees"]
    # delivery: only the delivered orders (Website, Social), in proportion to the number of orders
    deliv = g["orders"].where(g.index != "Shop", 0.0)
    g["delivery"] = deliv / deliv.sum() * tot["delivery"]
    m = camp[camp["month"].str[:4] == str(year)].groupby("source")["spend"].sum()
    g["direct_marketing"] = 0.0
    g.loc["Website", "direct_marketing"] = m["paid"] + m["email"]
    g.loc["Social", "direct_marketing"] = m["social"]
    shared = tot["staff_costs"] + tot["rent_utilities"] + tot["depreciation"] + tot["other_costs"]
    g["shared_by_revenue"] = g["revenue_before_tax"] / g["revenue_before_tax"].sum() * shared
    g["shared_by_orders"] = g["orders"] / g["orders"].sum() * shared
    g["contribution"] = g["gross_margin"] - g["bank_fees"] - g["delivery"] - g["direct_marketing"]
    g["income_revenue_key"] = g["contribution"] - g["shared_by_revenue"]
    g["income_orders_key"] = g["contribution"] - g["shared_by_orders"]
    return g, tot


# ----------------------------------------------------------------------------------------------- figures
def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from style import setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK2
    setup()
    return plt, dict(BLUE=BLUE, ORANGE=ORANGE, AQUA=AQUA, VIOLET=VIOLET, RED=RED, MUTED=MUTED, INK2=INK2)


def fig_waterfall(x, path):
    """waterfall of one year's income statement: from revenue to operating income ($ thousand)"""
    plt, C = _plt()
    steps = [("Revenue", x["revenue_before_tax"], "total"), ("Cost of\ngoods", -(x["purchases"] - x["stock_change"]), "cost"), ("Gross\nmargin", x["gross_margin"], "total"),
             ("Staff", -x["staff_costs"], "cost"), ("Rent", -x["rent_utilities"], "cost"), ("Marketing", -x["marketing"], "cost"), ("Delivery", -x["delivery"], "cost"),
             ("Bank", -x["bank_fees"], "cost"), ("Deprec.", -x["depreciation"], "cost"), ("Other", -x["other_costs"], "cost"), ("Operating\nincome", x["operating_income"], "res")]
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    level = 0.0
    for i, (name, v, t) in enumerate(steps):
        v = v / 1000
        if t == "cost":
            bottom, h, col = level + v, -v, C["RED"]
            level += v
        else:
            bottom, h = 0, v
            col = C["BLUE"] if t == "total" else C["AQUA"]
            level = v
        ax.bar(i, h, bottom=bottom, color=col, width=0.7)
        ax.text(i, bottom + h + 12, f"{v:,.0f}".replace("-", "−"), ha="center", fontsize=8, color=C["INK2"])
    ax.set_xticks(range(len(steps))); ax.set_xticklabels([e[0] for e in steps], fontsize=8)
    ax.set_ylabel("$ thousand"); ax.set_ylim(0, 1240); ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_title("From revenue to operating income, 2025 ($ thousand, before tax)", loc="left")
    fig.savefig(path, dpi=200, bbox_inches="tight"); plt.close(fig)


def fig_break_even(revenue, vc, fc, be, path):
    """revenue and total cost lines against revenue; break-even point and current position ($ thousand)"""
    plt, C = _plt()
    xs = np.linspace(0, revenue * 1.15, 50) / 1000
    v = vc / revenue
    fig, ax = plt.subplots(figsize=(7.0, 3.9))
    ax.plot(xs, xs, color=C["BLUE"], lw=2); ax.plot(xs, fc / 1000 + v * xs, color=C["RED"], lw=2); ax.axhline(fc / 1000, color=C["MUTED"], lw=1, ls="--")
    s = be["break_even"] / 1000
    ax.plot([s], [s], "o", color=C["VIOLET"], ms=7)
    ax.annotate(f"break-even point\n${s:,.0f} thousand", (s, s), xytext=(s - 400, s + 160), fontsize=8, arrowprops=dict(arrowstyle="-", color=C["MUTED"]))
    ax.plot([revenue / 1000], [revenue / 1000], "o", color=C["AQUA"], ms=7)
    ax.annotate("2025", (revenue / 1000, revenue / 1000), xytext=(revenue / 1000 + 25, revenue / 1000 - 150), fontsize=8)
    ax.text(660, 660 - 150, "revenue", color=C["BLUE"], ha="center", fontsize=8, rotation=33)
    ax.text(420, fc / 1000 + v * 420 + 55, "total costs", color=C["RED"], ha="center", fontsize=8, rotation=24)
    ax.text(1090, fc / 1000 + 20, "fixed costs", color=C["MUTED"], fontsize=8)
    ax.xaxis.set_major_formatter("{x:,.0f}"); ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_xlabel("Annual revenue ($ thousand)"); ax.set_ylabel("$ thousand"); ax.set_title("Break-even point: where revenue catches up with costs", loc="left")
    fig.savefig(path, dpi=200, bbox_inches="tight"); plt.close(fig)


def fig_channels(g, path):
    """contribution and income by channel, according to the allocation key for shared costs ($ thousand)"""
    plt, C = _plt()
    channels = list(g.index)
    x = np.arange(len(channels)); w = 0.27
    fig, ax = plt.subplots(figsize=(7.0, 3.7))
    ax.bar(x - w, g["contribution"] / 1000, w, color=C["BLUE"], label="contribution (before shared costs)")
    ax.bar(x, g["income_revenue_key"] / 1000, w, color=C["ORANGE"], label="income, shared costs allocated by revenue")
    ax.bar(x + w, g["income_orders_key"] / 1000, w, color=C["VIOLET"], label="income, shared costs allocated by orders")
    ax.axhline(0, color=C["INK2"], lw=0.8)
    for i in range(len(channels)):
        for dx, col in ((-w, "contribution"), (0, "income_revenue_key"), (w, "income_orders_key")):
            v = g[col].iloc[i] / 1000
            ax.text(i + dx, v + (4 if v >= 0 else -14), f"{v:,.0f}".replace("-", "−"), ha="center", fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels(channels); ax.set_ylabel("$ thousand"); ax.set_ylim(-45, 205)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right")
    ax.set_title("What each channel contributes, and what is left after allocation", loc="left")
    fig.savefig(path, dpi=200, bbox_inches="tight"); plt.close(fig)
