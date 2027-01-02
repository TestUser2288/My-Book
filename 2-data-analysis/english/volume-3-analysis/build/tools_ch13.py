"""Tools of chapter 13: a small model of the shop's annual operating income, its calibration on 2025, sensitivity, Monte Carlo, scenarios.

The model is small on purpose (about fifteen parameters); each parameter is a **relative** change (+0.05 = +5%) from the situation of 2025,
except `returns_pts` (percentage points of revenue with tax) and `elasticity` (a positive number: a 1% price increase removes `elasticity`% of orders).
"""
import os
import numpy as np
import pandas as pd

D = os.environ.get("DATA") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
SALES_TAX = 0.20
SHARE_BACK_IN_STOCK = 0.85      # assumption: share of the returned items that can be sold again (their purchase cost is then recovered)


def load():
    r = lambda f, **k: pd.read_csv(os.path.join(D, f), **k)
    return dict(accounts=r("monthly_income_statement.csv"), orders=r("orders.csv"), lines=r("order_lines.csv"), returns=r("returns.csv"), prod=r("products.csv"),
                sessions=r("web_sessions.csv"), camp=r("campaigns.csv"), deliv=r("deliveries.csv"), days=r("daily_activity.csv"))


def calibrate(T):
    """Returns the dictionary of baseline parameters (2025), estimated from the data."""
    acc, orders, lines, ret, ses, camp = (T[k] for k in ["accounts", "orders", "lines", "returns", "sessions", "camp"])
    x = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id")
    x = x[x["order_date"] >= "2025-01-01"]
    b = {}
    rev = x["amount"].sum()
    b["revenue_with_tax"] = rev
    for c, k in (("Website", "web"), ("Shop", "shop"), ("Social", "soc")):
        xs = x[x["channel"] == c]
        b[f"n_{k}"] = xs["order_id"].nunique()
        b[f"order_{k}"] = xs["amount"].sum() / b[f"n_{k}"]
    b["units"] = x["quantity"].sum()
    b["items_per_order"] = b["units"] / (b["n_web"] + b["n_shop"] + b["n_soc"])
    acc25 = acc[acc["month"].str.startswith("2025")]
    b["accounts_revenue"] = acc25["revenue_before_tax"].sum()
    b["purchases"] = acc25["purchases"].sum()
    b["unit_cost"] = b["purchases"] / b["units"]
    # sessions by group: paid (paid search + social media) and other
    paid = ses["source"].isin(["paid", "social"])
    b["sessions_paid"], b["sessions_other"] = int(paid.sum()), int((~paid).sum())
    b["conv_paid"] = ses.loc[paid, "ordered"].sum() / b["sessions_paid"]
    b["conv_other"] = ses.loc[~paid, "ordered"].sum() / b["sessions_other"]
    spend = camp.groupby("source")["spend"].sum()
    b["spend_paid"] = spend["paid"] + spend["social"]
    b["spend_email"] = spend["email"]
    b["cost_per_paid_session"] = b["spend_paid"] / b["sessions_paid"]
    # costs: rates estimated by regression on the 36 months (staff) or by a ratio
    m = acc.copy()
    nb = orders.assign(month=orders["order_date"].str[:7])
    remote = nb[nb["channel"] != "Shop"].groupby("month").size()
    m["parcels"] = m["month"].map(remote)
    A = np.column_stack([np.ones(len(m)), m["revenue_before_tax"], (m["month"].str[:4] == "2025").astype(float)])
    coef, *_ = np.linalg.lstsq(A, m["staff_costs"], rcond=None)
    b["staff_fixed_month"], b["staff_var"], b["staff_jump_2025"] = coef
    b["staff_fixed"] = 12 * (coef[0] + coef[2])
    b["cost_per_parcel"] = (m["delivery"] * m["parcels"]).sum() / (m["parcels"] ** 2).sum()
    b["bank_rate"] = (acc25["bank_fees"].sum()) / rev
    b["rent"], b["depreciation"], b["other"] = acc25["rent_utilities"].sum(), acc25["depreciation"].sum(), acc25["other_costs"].sum()
    b["accounts_income"] = acc25["operating_income"].sum()
    r25 = ret.merge(x[["line_id"]], on="line_id")
    b["refund_share"] = r25["refund_amount"].sum() / rev
    b["returned_lines"], b["lines"] = len(r25), len(x)
    return b


def income(b, price=0.0, elasticity=1.2, traffic=0.0, ad_budget=0.0, ad_cost=0.0, conv=0.0, order_size=0.0, footfall=0.0, volume=0.0, purchase_cost=0.0,
           returns_pts=0.0, delivery=0.0, fixed=0.0, detail=False):
    """Annual operating income AFTER the cost of returns, in $ (before sales tax)."""
    V = (1 + price) ** (-elasticity) * (1 + volume)
    s_paid = b["sessions_paid"] * (1 + ad_budget) / (1 + ad_cost) * (1 + traffic)
    s_other = b["sessions_other"] * (1 + traffic)
    n_web = (s_paid * b["conv_paid"] + s_other * b["conv_other"]) * (1 + conv) * V
    n_shop = b["n_shop"] * (1 + footfall) * V
    n_soc = b["n_soc"] * V
    f = (1 + order_size) * (1 + price)
    rev_tax = (n_web * b["order_web"] + n_shop * b["order_shop"] + n_soc * b["order_soc"]) * f
    rev = rev_tax / (1 + SALES_TAX)
    units = (n_web + n_shop + n_soc) * b["items_per_order"] * (1 + order_size)
    purchases = units * b["unit_cost"] * (1 + purchase_cost)
    staff = b["staff_fixed"] * (1 + fixed) + b["staff_var"] * rev
    deliv = b["cost_per_parcel"] * (n_web + n_soc) * (1 + delivery)
    bank = b["bank_rate"] * rev_tax
    marketing = b["spend_paid"] * (1 + ad_budget) + b["spend_email"]
    other_fixed = (b["rent"] + b["depreciation"] + b["other"]) * (1 + fixed)
    before = rev - purchases - staff - deliv - bank - marketing - other_fixed
    refunds = (b["refund_share"] + returns_pts / 100) * rev_tax / (1 + SALES_TAX)
    cost_ratio = purchases / rev
    returns_cost = refunds * (1 - SHARE_BACK_IN_STOCK * cost_ratio)
    res = before - returns_cost
    if detail:
        return dict(web_orders=n_web, orders=n_web + n_shop + n_soc, revenue_with_tax=rev_tax, revenue_before_tax=rev, purchases=purchases, staff=staff, delivery=deliv, bank_fees=bank,
                    marketing=marketing, fixed_costs=other_fixed, income_before_returns=before, returns_cost=returns_cost, income=res)
    return res


# ---- Monte Carlo ---------------------------------------------------------------------------------------------------------------------------------
PARAMS_MC = {  # (mean, standard deviation) of the relative change (or of the points for returns_pts); justified in the book
    "traffic": (0.0, 0.06), "conv": (0.0, 0.044), "order_size": (0.0, 0.021), "footfall": (0.0, 0.04), "purchase_cost": (0.02, 0.03),
    "ad_cost": (0.05, 0.10), "returns_pts": (0.0, 0.4), "delivery": (0.0, 0.05), "fixed": (0.03, 0.01)}


def draws(n, seed, rho=0.0, params=None, elasticity=(0.6, 1.8)):
    """n draws of the uncertain parameters; `rho` = correlation between traffic and conversion (Gaussian copula)."""
    rng = np.random.default_rng(seed)
    p = dict(PARAMS_MC if params is None else params)
    z = rng.standard_normal((n, len(p)))
    names = list(p)
    i, j = names.index("traffic"), names.index("conv")
    z[:, j] = rho * z[:, i] + np.sqrt(1 - rho ** 2) * z[:, j]
    out = {k: p[k][0] + p[k][1] * z[:, c] for c, k in enumerate(names)}
    out["elasticity"] = rng.uniform(*elasticity, n)
    return out


def income_vec(b, sims, **fixed_values):
    """Evaluates `income` on all the draws, one by one; `fixed_values` imposes values (e.g. price=-0.05)."""
    n = len(next(iter(sims.values())))
    res = np.empty(n)
    for k in range(n):
        args = {c: float(v[k]) for c, v in sims.items()}
        args.update(fixed_values)
        res[k] = income(b, **args)
    return res


def income_fast(b, sims, **fixed_values):
    """Same calculation, vectorized (numpy): the formulas of `income` apply as they are to arrays."""
    args = dict(sims)
    args.update(fixed_values)
    return income(b, **args)


def quantiles(r, qs=(0.1, 0.5, 0.9)):
    return {f"p{int(q * 100)}": float(np.quantile(r, q)) for q in qs}


# ---- what-ifs drawn from the data ----------------------------------------------------------------------------------------------------------------
def longer_promo(T, start="2025-02-17", extra_days=7):
    """Extends a promotion by `extra_days` days from `start` (a slow period, with no promotion in 2025)."""
    import statsmodels.formula.api as smf
    j = T["days"].copy()
    j["month"] = j["date"].str[5:7]
    mod = smf.ols("np.log(order_count) ~ promo_active + C(month) + C(weekday) + C(year)", data=j.assign(year=j["date"].str[:4])).fit()
    uplift = float(np.exp(mod.params["promo_active"]) - 1)
    ci = np.exp(mod.conf_int().loc["promo_active"].values) - 1
    orders, lines, prod = T["orders"], T["lines"], T["prod"]
    x = lines.merge(orders[["order_id", "order_date", "promo_code"]], on="order_id").merge(prod[["product_id", "purchase_cost"]], on="product_id")
    x["margin"] = x["amount"] / (1 + SALES_TAX) - x["quantity"] * x["purchase_cost"]
    o = x.groupby("order_id").agg(margin=("margin", "sum"), code=("promo_code", "first"), date=("order_date", "first")).reset_index()
    o["code"] = o["code"].fillna("")
    promo_days = set(j.loc[j["promo_active"] == 1, "date"])
    on_promo = o[o["date"].isin(promo_days)]
    s = (on_promo["code"] == "SALE").mean()
    m_sale = o.loc[o["code"] == "SALE", "margin"].mean()
    m_norm = o.loc[o["code"] == "", "margin"].mean()
    end = (pd.Timestamp(start) + pd.Timedelta(days=extra_days - 1)).strftime("%Y-%m-%d")
    base = j[(j["date"] >= start) & (j["date"] <= end)]["order_count"].sum()
    promo_margin = s * m_sale + (1 - s) * m_norm
    delta = base * (1 + uplift) * promo_margin - base * m_norm
    u_star = (m_norm - promo_margin) / promo_margin
    return dict(uplift=uplift, uplift_low=float(ci[0]), uplift_high=float(ci[1]), base_orders=int(base), sale_share=float(s), normal_margin=float(m_norm), sale_margin=float(m_sale),
                promo_margin=float(promo_margin), delta=float(delta), uplift_threshold=float(u_star))


def carriers(T):
    l = T["deliv"]
    l = l[l["order_date"] >= "2025-01-01"]
    return l.groupby("carrier").agg(parcels=("order_id", "size"), damaged=("damaged", "mean"), late=("late", "mean"))


# ---- sensitivity ---------------------------------------------------------------------------------------------------------------------------------
LABELS = {"traffic": "Website traffic (sessions)", "conv": "Website conversion rate", "order_size": "Items per order", "price": "Selling price", "footfall": "Footfall in the physical shop",
          "purchase_cost": "Purchase cost of products", "ad_cost": "Cost of a paid session", "returns_pts": "Return rate (points)", "delivery": "Delivery cost per parcel",
          "fixed": "Fixed costs (rent, base staff...)"}
UNIFORM_RANGES = {"traffic": 0.10, "conv": 0.10, "order_size": 0.05, "price": 0.05, "footfall": 0.10, "purchase_cost": 0.05, "ad_cost": 0.20, "returns_pts": 2.0, "delivery": 0.20, "fixed": 0.05}
REALISTIC_RANGES = {"traffic": 0.06, "conv": 0.044, "order_size": 0.021, "price": 0.05, "footfall": 0.04, "purchase_cost": 0.03, "ad_cost": 0.10, "returns_pts": 0.4, "delivery": 0.05, "fixed": 0.01}


def tornado(b, ranges, **around):
    """For each parameter: effect on operating income (in $, relative to the baseline) when it goes to -range, then to +range."""
    ref = income(b, **around)
    rows = []
    for k, w in ranges.items():
        low = income(b, **{**around, k: around.get(k, 0.0) - w}) - ref
        high = income(b, **{**around, k: around.get(k, 0.0) + w}) - ref
        rows.append((k, LABELS[k], w, low, high, max(abs(low), abs(high))))
    d = pd.DataFrame(rows, columns=["parameter", "label", "range", "low_effect", "high_effect", "amplitude"])
    return d.sort_values("amplitude", ascending=False).reset_index(drop=True), ref


def threshold(f, a, c):
    from scipy.optimize import brentq
    return brentq(f, a, c)


# ---- scenarios -------------------------------------------------------------------------------------------------------------------------------------
SCENARIOS = {
    "central": dict(price=0.03, traffic=0.04, order_size=0.01, footfall=0.02, purchase_cost=0.02, ad_cost=0.05, fixed=0.03),
    "pessimistic": dict(price=0.03, traffic=-0.08, conv=-0.06, order_size=-0.02, footfall=-0.08, purchase_cost=0.05, ad_cost=0.20, returns_pts=1.5, fixed=0.04),
    "optimistic": dict(price=0.03, traffic=0.12, conv=0.04, order_size=0.03, footfall=0.05, purchase_cost=0.0, ad_cost=0.0, returns_pts=-0.5, fixed=0.02),
}
OPTIONS = {"Price unchanged": dict(price=0.0), "3% indexation": dict(price=0.03), "5% increase": dict(price=0.05), "5% cut": dict(price=-0.05), "3% indexation and +20% advertising": dict(price=0.03, ad_budget=0.2)}
PARAMS_NEXT_YEAR = {**PARAMS_MC, "traffic": (0.04, 0.06), "order_size": (0.01, 0.021), "footfall": (0.02, 0.04)}
