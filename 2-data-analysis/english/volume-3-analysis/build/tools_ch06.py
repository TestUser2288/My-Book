"""Tools for chapter 6 (KPIs), Series 2, Volume III: loading, computing the shop's indicators, control limits, figures.
Everything is deterministic (fixed seeds). The KPIs are computed by ONE function (`kpis`), so that no number is ever computed in two ways."""
import os
import numpy as np
import pandas as pd

SALES_TAX = 0.20


def load(D=None):
    D = D or os.environ["DATA"]
    r = lambda f, **k: pd.read_csv(os.path.join(D, f), **k)
    d = dict(orders=r("orders.csv"), lines=r("order_lines.csv"), prod=r("products.csv"), ret=r("returns.csv"), days=r("daily_activity.csv"),
             deliv=r("deliveries.csv"), sess=r("web_sessions.csv"), stock=r("daily_stock.csv"), bench=r("industry_benchmark.csv"), budget=r("budget_actual_2025.csv"),
             cust=r("customers.csv"), inc=r("monthly_income_statement.csv"), bal=r("annual_balance_sheet.csv"), camp=r("campaigns.csv"))
    x = d["lines"].merge(d["orders"][["order_id", "order_date", "channel", "customer_id", "promo_code"]], on="order_id").merge(d["prod"][["product_id", "category", "purchase_cost"]], on="product_id")
    x["year"] = x["order_date"].str[:4].astype(int)
    x["month"] = x["order_date"].str[:7]
    x["margin_bt"] = x["amount"] / (1 + SALES_TAX) - x["quantity"] * x["purchase_cost"]     # margin before tax
    x["returned"] = x["line_id"].isin(d["ret"]["line_id"])
    d["x"] = x
    return d


def kpis(d, year=2025):
    """The shop's indicators for one year (all computed here, once)."""
    x = d["x"][d["x"]["year"] == year]
    revenue = x["amount"].sum(); n = x["order_id"].nunique()
    out = {"Revenue with tax ($)": revenue, "Orders": n, "Average order value ($)": revenue / n,
           "Gross margin rate (before tax, %)": x["margin_bt"].sum() / (revenue / (1 + SALES_TAX)) * 100,
           "Return rate (lines, %)": x["returned"].mean() * 100,
           "Website share of revenue (%)": x.loc[x["channel"] == "Website", "amount"].sum() / revenue * 100}
    if year == 2025:
        s = d["sess"]
        out["Website conversion rate (%)"] = s["ordered"].mean() * 100
        l = d["deliv"][d["deliv"]["order_date"].str[:4] == "2025"]
        out["On-time deliveries (%)"] = (1 - l["late"].mean()) * 100
        out["Stockout rate (%)"] = d["stock"]["stockout"].mean() * 100
        out["Customers active over 12 months (%)"] = x["customer_id"].nunique() / len(d["cust"]) * 100
        first = d["orders"].groupby("customer_id")["order_date"].min()
        new = int((first.str[:4] == "2025").sum())
        out["Customer acquisition cost ($)"] = d["inc"][d["inc"]["month"].str[:4] == "2025"]["marketing"].sum() / new
        inc = d["inc"][d["inc"]["month"].str[:4] == "2025"]
        out["Staff costs / revenue before tax (%)"] = inc["staff_costs"].sum() / inc["revenue_before_tax"].sum() * 100
        b = d["bal"][d["bal"]["year"] == 2025].iloc[0]
        out["Inventory turnover (per year)"] = inc["purchases"].sum() / b["inventory"]
    return out


def p_limits(p_mean, n, k=3.0):
    """limits of a control chart for a proportion: p ± k sqrt(p(1-p)/n)"""
    s = np.sqrt(p_mean * (1 - p_mean) / np.asarray(n, float))
    return np.clip(p_mean - k * s, 0, 1), np.clip(p_mean + k * s, 0, 1)


def weekly(df, date_col, value, agg="mean"):
    s = pd.to_datetime(df[date_col]).dt.to_period("W-SUN")
    g = df.groupby(s)[value].agg(["mean", "size", "sum"])
    g.index = g.index.start_time
    return g


# ---------------------------------------------------------------------------------------------------- monthly series and position in the industry
DIRECTION = {"Gross margin rate (before tax, %)": 1, "Return rate (lines, %)": -1, "Average order value ($)": 1, "Website conversion rate (%)": 1, "Website share of revenue (%)": 1,
             "Inventory turnover (per year)": 1, "Stockout rate (%)": -1, "On-time deliveries (%)": 1, "Customer acquisition cost ($)": -1,
             "Customers active over 12 months (%)": 1, "Staff costs / revenue before tax (%)": 0}
MATCH = {"Gross margin rate (before tax, %)": "Gross margin rate (before tax)", "Return rate (lines, %)": "Return rate (lines)", "Average order value ($)": "Average order value",
         "Website conversion rate (%)": "Website conversion rate", "Website share of revenue (%)": "Website share of revenue", "Inventory turnover (per year)": "Inventory turnover (per year)",
         "Stockout rate (%)": "Stockout rate", "On-time deliveries (%)": "On-time deliveries", "Customer acquisition cost ($)": "Customer acquisition cost",
         "Customers active over 12 months (%)": "Customers active at 12 months", "Staff costs / revenue before tax (%)": "Staff costs as a share of revenue"}


def industry_position(d, year=2025):
    """for each comparable KPI: value, median, quartiles of the (fictional) industry, and position (better / within the norm / worse / to be interpreted)"""
    k = kpis(d, year)
    b = d["bench"].set_index("indicator")
    rows = []
    for name, ref in MATCH.items():
        v = k[name]; q1, med, q3 = b.loc[ref, "quartile_1"], b.loc[ref, "industry_median"], b.loc[ref, "quartile_3"]
        s = DIRECTION[name]
        if s == 0:
            pos = "to be interpreted"
        else:
            good, bad = (q3, q1) if s > 0 else (q1, q3)
            pos = "better" if (v - good) * s > 0 else ("worse" if (v - bad) * s < 0 else "within the norm")
        rows.append((name, round(v, 2), q1, med, q3, pos))
    return pd.DataFrame(rows, columns=["indicator", "shop", "quartile_1", "median", "quartile_3", "position"])


def monthly(d):
    x = d["x"][d["x"]["year"] == 2025]
    g = x.groupby("month").agg(revenue=("amount", "sum"), orders=("order_id", "nunique"), margin=("margin_bt", "sum"), returns=("returned", "mean")).reset_index()
    g["order_value"] = g["revenue"] / g["orders"]
    g["margin_rate"] = g["margin"] / (g["revenue"] / (1 + SALES_TAX)) * 100
    g["returns"] *= 100
    s = d["sess"].assign(month=d["sess"]["date"].str[:7]).groupby("month")["ordered"].mean() * 100
    l = d["deliv"][d["deliv"]["order_date"].str[:4] == "2025"].assign(month=lambda t: t["order_date"].str[:7]).groupby("month")["late"].mean()
    st = d["stock"].assign(month=d["stock"]["date"].str[:7]).groupby("month")["stockout"].mean() * 100
    g = g.merge(s.rename("conversion").reset_index(), on="month").merge((100 * (1 - l)).rename("on_time").reset_index(), on="month").merge(st.rename("stockout").reset_index(), on="month")
    return g


# ---------------------------------------------------------------------------------------------------- figures
def _style():
    from style import setup
    setup()


def fig_tree(d, name="ch06-revenue-tree.png"):
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    from style import BLUE, ORANGE, AQUA, VIOLET, MUTED, INK, save
    _style()
    x = d["x"][(d["x"]["year"] == 2025) & (d["x"]["channel"] == "Website")]
    s = d["sess"]; N = len(s); n = x["order_id"].nunique(); revenue = x["amount"].sum()
    fig, ax = plt.subplots(figsize=(8.4, 4.4)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    def box(cx, cy, w, h, title, val, color):
        ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.04,rounding_size=0.12", fc="white", ec=color, lw=2))
        ax.text(cx, cy + 0.17, val, ha="center", va="center", fontsize=11.5, color=INK, weight="bold")
        ax.text(cx, cy - 0.27, title, ha="center", va="center", fontsize=8.5, color=MUTED)
    box(5, 5.2, 3.2, 1.0, "website revenue, 2025", f"${revenue:,.0f}", BLUE)
    xs = [1.7, 5.0, 8.3]
    for cx, (t, v, c) in zip(xs, [("sessions", f"{N:,}", ORANGE), ("conversion rate", f"{n / N * 100:.2f}%", AQUA), ("average order value", f"${revenue / n:.2f}", VIOLET)]):
        ax.plot([5, cx], [4.65, 3.55], color=MUTED, lw=1); box(cx, 3.0, 2.8, 1.0, t, v, c)
    ax.text(3.35, 3.0, "×", fontsize=18, ha="center", va="center", color=MUTED); ax.text(6.65, 3.0, "×", fontsize=18, ha="center", va="center", color=MUTED)
    by_source = s.groupby("source").size().sort_values(ascending=False)
    ax.text(1.7, 1.75, "traffic by source (sum)", ha="center", fontsize=8.5, color=MUTED)
    for i, (src, k) in enumerate(by_source.items()):
        ax.text(0.35 + (i % 3) * 1.35, 1.25 - (i // 3) * 0.55, f"{src}\n{k / N * 100:.0f}%", fontsize=7.8, ha="left", va="center", color=INK)
    ax.text(5.0, 1.75, "orders ÷ sessions", ha="center", fontsize=8.5, color=MUTED); ax.text(8.3, 1.75, "revenue ÷ orders", ha="center", fontsize=8.5, color=MUTED)
    save(fig, name)


def goodhart_indices(d):
    """three "wins" of a KPI and what they cost, as indices (starting situation = 100)"""
    x = d["x"]; j = d["days"].set_index("date")
    dm = x.groupby("order_date").agg(margin=("margin_bt", "sum"), n=("order_id", "nunique"))
    g = j.join(dm).groupby("promo_active")[["n", "margin"]].mean()
    x25 = x[x["year"] == 2025]; op = x25.groupby("order_id")["amount"].sum(); k = op[op >= 40]
    s = d["sess"]; C = s["ordered"].sum(); N = len(s); cr = s.loc[s["source"] == "social", "ordered"].mean(); extra = 20000
    return {"promo": (g.loc[1, "n"] / g.loc[0, "n"] * 100, g.loc[1, "margin"] / g.loc[0, "margin"] * 100),
            "minimum": (k.mean() / op.mean() * 100, k.sum() / op.sum() * 100),
            "traffic": ((C + extra * cr) / C * 100, (C + extra * cr) / (N + extra) / (C / N) * 100)}


def fig_goodhart(d, name="ch06-goodhart.png"):
    import matplotlib.pyplot as plt
    from style import BLUE, ORANGE, RED, MUTED, save
    _style()
    ind = goodhart_indices(d)
    cases = [("Promotion: promotion days\nagainst other days", "promo", ("orders\nper day", "margin before\ntax per day")),
             ("$40 minimum order:\norders kept against all orders", "minimum", ("average\norder value", "revenue")),
             ("+20,000 \"social\" sessions:\nafter against before", "traffic", ("orders", "conversion\nrate"))]
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.5), sharey=True)
    for ax, (title, key, (l1, l2)) in zip(axes, cases):
        a, b = ind[key]
        ax.bar([0, 1], [a, b], color=[BLUE, ORANGE], width=0.6); ax.axhline(100, color=MUTED, lw=1, ls="--")
        for i, v in enumerate([a, b]):
            ax.text(i, 50, f"{v:.0f}", ha="center", fontsize=10, color="white", weight="bold")
        ax.set_xticks([0, 1]); ax.set_xticklabels([l1, l2], fontsize=8.5); ax.set_title(title, loc="left", fontsize=9); ax.grid(False)
    axes[0].set_ylim(0, 138); axes[0].set_ylabel("index (100 = baseline)", fontsize=8.5)
    save(fig, name)


def fig_pcharts(d, name="ch06-control-charts.png"):
    import matplotlib.pyplot as plt
    from style import BLUE, RED, MUTED, save
    _style()
    x = d["x"][d["x"]["year"] == 2025]
    w = weekly(x, "order_date", "returned"); w = w[w["size"] >= 300]
    pb = w["sum"].sum() / w["size"].sum(); lo, hi = p_limits(pb, w["size"])
    l = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"].assign(ok=lambda t: 1 - t["late"])
    wl = weekly(l, "order_date", "ok"); wl = wl[wl["size"] >= 100]
    base = wl[wl.index < "2025-11-24"]; pl = base["sum"].sum() / base["size"].sum(); lo2, hi2 = p_limits(pl, wl["size"])
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.3))
    for ax, ww, p, a, b, title in [(axes[0], w, pb, lo, hi, "Weekly return rate (lines, %)"), (axes[1], wl, pl, lo2, hi2, "On-time deliveries, by week (%)")]:
        v = ww["mean"].values * 100; out = (ww["mean"].values < a) | (ww["mean"].values > b)
        ax.fill_between(ww.index, a * 100, b * 100, color=BLUE, alpha=0.10, lw=0); ax.axhline(p * 100, color=MUTED, lw=1, ls="--")
        ax.plot(ww.index, v, color=BLUE, lw=1.4); ax.scatter(ww.index[out], v[out], color=RED, zorder=3, s=26)
        ax.set_title(title, loc="left", fontsize=9.5); ax.tick_params(axis="x", labelsize=8); ax.tick_params(axis="y", labelsize=8)
    axes[0].set_ylim(3, 10); axes[1].axvline(pd.Timestamp("2025-11-24"), color=MUTED, lw=0.8)
    axes[1].text(pd.Timestamp("2025-11-20"), 52, "limits computed\nbefore Nov. 24", ha="right", fontsize=8, color=MUTED)
    save(fig, name)


def fig_noise(name="ch06-noise.png"):
    import matplotlib.pyplot as plt
    from scipy.stats import binom
    from style import BLUE, ORANGE, MUTED, save
    _style()
    n, p = 530, 0.059
    k = np.arange(int(n * p) - 22, int(n * p) + 23)
    gap = (k / n - p) * 100; prob = binom.pmf(k, n, p)
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    ax.bar(gap, prob, width=0.17, color=[ORANGE if abs(e) >= 1 else BLUE for e in gap])
    ax.set_xlabel("gap between the weekly rate and its true value (percentage points)"); ax.set_yticks([])
    ax.text(2.4, prob.max() * 0.55, f"gaps ≥ 1 point:\n{prob[np.abs(gap) >= 1].sum() * 100:.0f}% of weeks", ha="center", color=ORANGE, fontsize=9)
    ax.grid(False); save(fig, name)


def fig_benchmark(d, name="ch06-benchmark.png"):
    import matplotlib.pyplot as plt
    from style import BLUE, ORANGE, AQUA, RED, MUTED, INK, save
    _style()
    t = industry_position(d)
    fig, ax = plt.subplots(figsize=(8.0, 4.4))
    y = np.arange(len(t))[::-1]
    for yy, r in zip(y, t.itertuples()):
        ax.barh(yy, 1, left=0, height=0.55, color="#dbe7f7")
        z = (r.shop - r.quartile_1) / (r.quartile_3 - r.quartile_1)
        far = ">" if z > 1.6 else ("<" if z < -0.6 else "o")     # triangle: value brought back to the edge of the chart
        z = np.clip(z, -0.6, 1.6)
        c = {"better": AQUA, "within the norm": BLUE, "worse": RED, "to be interpreted": MUTED}[r.position]
        ax.scatter([z], [yy], color=c, s=55, zorder=3, marker=far)
        ax.text(1.75, yy, r.position, va="center", fontsize=8.3, color=c)
    ax.set_yticks(y); ax.set_yticklabels([s.replace(" (before tax, %)", "").replace(" (lines, %)", "").replace(" (%)", "").replace(" ($)", "").replace(" (per year)", "") for s in t["indicator"]], fontsize=8.3)
    ax.set_xticks([0, 0.5, 1]); ax.set_xticklabels(["1st quartile", "median", "3rd quartile"], fontsize=8); ax.set_xlim(-0.7, 2.25); ax.grid(False)
    ax.set_title("The shop (dot) against the middle half of the industry (blue band; fictional values)", loc="left", fontsize=9.3)
    save(fig, name)


def fig_dashboard(d, name="ch06-dashboard.png"):
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    from style import BLUE, AQUA, RED, ORANGE, MUTED, INK, save
    _style()
    m = monthly(d); k = kpis(d, 2025); k24 = kpis(d, 2024)
    pos = industry_position(d).set_index("indicator")["position"]
    tiles = [("Revenue", "revenue", "Revenue with tax ($)", lambda v: f"${v:,.0f}", None, k24["Revenue with tax ($)"]),
             ("Average order value", "order_value", "Average order value ($)", lambda v: f"${v:.2f}", "Average order value ($)", k24["Average order value ($)"]),
             ("Gross margin rate", "margin_rate", "Gross margin rate (before tax, %)", lambda v: f"{v:.1f}%", "Gross margin rate (before tax, %)", k24["Gross margin rate (before tax, %)"]),
             ("Return rate", "returns", "Return rate (lines, %)", lambda v: f"{v:.1f}%", "Return rate (lines, %)", k24["Return rate (lines, %)"]),
             ("Website conversion", "conversion", "Website conversion rate (%)", lambda v: f"{v:.2f}%", "Website conversion rate (%)", None),
             ("On-time deliveries", "on_time", "On-time deliveries (%)", lambda v: f"{v:.0f}%", "On-time deliveries (%)", None),
             ("Stockouts", "stockout", "Stockout rate (%)", lambda v: f"{v:.1f}%", "Stockout rate (%)", None),
             ("Orders", "orders", "Orders", lambda v: f"{v:,.0f}", None, k24["Orders"])]
    color = {"better": AQUA, "within the norm": BLUE, "worse": RED, "to be interpreted": MUTED}
    fig, axes = plt.subplots(2, 4, figsize=(9.8, 4.6))
    for ax, (title, col, key, fmt, ref, v24) in zip(axes.ravel(), tiles):
        ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        c = color[pos[ref]] if ref else MUTED
        ax.add_patch(FancyBboxPatch((0.02, 0.02), 0.96, 0.96, boxstyle="round,pad=0.0,rounding_size=0.06", fc="white", ec=c, lw=2.2, transform=ax.transAxes))
        ax.text(0.08, 0.86, title, fontsize=8.8, color=MUTED, va="center")
        ax.text(0.08, 0.66, fmt(k[key]), fontsize=15, color=INK, weight="bold", va="center")
        if v24 is not None:
            delta = (k[key] / v24 - 1) * 100 if "%" not in key else k[key] - v24
            unit = " pt" if "%" in key else "%"
            ax.text(0.08, 0.50, f"{delta:+.1f}{unit} vs. 2024", fontsize=8, color=MUTED, va="center")
        elif ref:
            ax.text(0.08, 0.50, pos[ref] + " (industry)", fontsize=8, color=c, va="center")
        sp = ax.inset_axes([0.08, 0.08, 0.84, 0.30]); sp.plot(range(len(m)), m[col], color=c, lw=1.4); sp.axis("off")
        sp.scatter([len(m) - 1], [m[col].iloc[-1]], color=c, s=10)
    fig.suptitle("The shop's dashboard, 2025: annual value, change, and monthly trend", x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); save(fig, name)


def weekly_thresholds(d):
    """alert thresholds (orange at 2 standard deviations, red at 3) on the unfavorable side, for four weekly indicators, from sampling variability (p chart)"""
    x = d["x"][d["x"]["year"] == 2025]
    deliv = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"].assign(ok=lambda t: 1 - t["late"])
    stock = d["stock"].assign(date=pd.to_datetime(d["stock"]["date"]).dt.strftime("%Y-%m-%d"))
    series = {"Return rate (lines)": (weekly(x, "order_date", "returned"), -1, 300, None),
              "On-time deliveries": (weekly(deliv, "order_date", "ok"), 1, 100, "2025-11-24"),
              "Website conversion": (weekly(d["sess"], "date", "ordered"), 1, 500, None),
              "Stockouts": (weekly(stock, "date", "stockout"), -1, 100, None)}
    out = {}
    for name, (w, direction, nmin, base_end) in series.items():
        w = w[w["size"] >= nmin]
        base = w if base_end is None else w[w.index < base_end]
        p = base["sum"].sum() / base["size"].sum(); n = base["size"].mean(); sd = np.sqrt(p * (1 - p) / n)
        out[name] = dict(p=p * 100, n=n, orange=(p - direction * 2 * sd) * 100, red=(p - direction * 3 * sd) * 100, direction=direction)
    return out
