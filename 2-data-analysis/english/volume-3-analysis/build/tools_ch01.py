"""Tools for chapter 1 (exploratory data analysis): loading, incident detection, automatic exploration report, figures.

The book and the workbook import this module (the code of the figures is here: it does not clutter the text)."""
import os
import functools
import numpy as np
import pandas as pd
from scipy import stats

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from style import setup, save, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK2, GRID

D = os.environ.get("DATA") or "data"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


@functools.lru_cache(maxsize=1)
def load():
    """the shop's data, ready to explore"""
    lines = pd.read_csv(f"{D}/order_lines.csv")
    orders = pd.read_csv(f"{D}/orders.csv")
    orders = orders.merge(lines.groupby("order_id")["amount"].sum().rename("order_value"), on="order_id")
    orders["order_date"] = pd.to_datetime(orders["order_date"])
    orders["promo_code"] = orders["promo_code"].fillna("")
    products = pd.read_csv(f"{D}/products.csv")
    returns = pd.read_csv(f"{D}/returns.csv")
    days = pd.read_csv(f"{D}/daily_activity.csv", parse_dates=["date"])
    customers = pd.read_csv(f"{D}/customers.csv")
    deliveries = pd.read_csv(f"{D}/deliveries.csv")
    deliveries["delivery_days"] = (pd.to_datetime(deliveries["delivery_date"]) - pd.to_datetime(deliveries["order_date"])).dt.days
    days_inc = pd.read_csv(f"{D}/daily_incidents.csv", parse_dates=["date"])
    truth = pd.read_csv(f"{D}/truth_incidents.csv", parse_dates=["date"])
    return dict(orders=orders, lines=lines, products=products, returns=returns, days=days, customers=customers,
                deliveries=deliveries, days_inc=days_inc, truth=truth)


# ------------------------------------------------------------------ incident detection
def local_reference(series, weekday, k=4):
    """reference of a day = median of the k similar days (same weekday) before and after, the day itself excluded"""
    ref = pd.Series(index=series.index, dtype=float)
    for wd in range(7):
        idx = series.index[weekday == wd]
        v = series.loc[idx].values
        for i, ix in enumerate(idx):
            lo, hi = max(0, i - k), min(len(v), i + k + 1)
            ref[ix] = np.median(np.r_[v[lo:i], v[i + 1:hi]])
    return ref


def robust_z(series, ref):
    """relative gap to the reference (in logs), centered and scaled by the MAD (median absolute deviation): a z-score that extremes barely affect"""
    r = np.log(series / ref)
    mad = 1.4826 * np.median(np.abs(r - np.median(r)))
    return (r - np.median(r)) / mad, mad


def incident_days(days_inc):
    """daily activity without duplicates, with robust z-scores (revenue, orders, the day's average order value); also returns the duplicated dates"""
    duplicates = set(days_inc.loc[days_inc["date"].duplicated(keep=False), "date"])
    d = days_inc.drop_duplicates("date").sort_values("date").reset_index(drop=True)
    wd = d["date"].dt.dayofweek.values
    d["day_order_value"] = d["revenue"] / d["order_count"]
    d["z_revenue"], _ = robust_z(d["revenue"], local_reference(d["revenue"], wd, 4))
    d["z_orders"], _ = robust_z(d["order_count"].astype(float), local_reference(d["order_count"].astype(float), wd, 2))
    d["z_order_value"], _ = robust_z(d["day_order_value"], local_reference(d["day_order_value"], wd, 4))
    return d, duplicates


def flag(d, duplicates, threshold):
    """flagged dates: few orders (z < -threshold), unusual order value for the day (|z| > threshold), or duplicated date"""
    f = (d["z_orders"] < -threshold) | (d["z_order_value"].abs() > threshold)
    return set(d.loc[f, "date"]) | set(duplicates)


def precision_recall(flagged, true_dates):
    tp = len(flagged & true_dates)
    return (tp / len(flagged) if flagged else float("nan")), tp / len(true_dates)


# ------------------------------------------------------------------ automatic exploration report
def eda_report(df, key=None, missing_threshold=0.05, corr_threshold=0.8, rare_threshold=0.01, dominant_threshold=0.8):
    """first round of exploration of a table: types, missing values, distributions, strong correlations, and alerts (a list of texts).
    `key`: column(s) that should identify a row (duplicated keys are then reported)."""
    alerts, n = [], len(df)
    types = pd.DataFrame({"type": df.dtypes.astype(str), "missing_pct": (df.isna().mean() * 100).round(1), "distinct": df.nunique()})
    num = df.select_dtypes("number")
    binary = [c for c in num.columns if num[c].nunique() <= 2]
    skew = {c: (float(stats.skew(num[c].dropna())) if num[c].nunique() > 2 else float("nan")) for c in num.columns}
    numeric = pd.DataFrame({"min": num.min(), "median": num.median(), "mean": num.mean(), "max": num.max(), "skewness": pd.Series(skew)}).round(2)
    cat = df.select_dtypes(exclude="number")
    top = {}
    for c in cat.columns:
        if cat[c].nunique() <= 30:
            vc = cat[c].value_counts(normalize=True)
            top[c] = dict(category=vc.index[0] if vc.index[0] != "" else "(empty)", share=round(float(vc.iloc[0]) * 100, 1), rare=int((vc < rare_threshold).sum()))
    corr = num.corr().abs().where(np.triu(np.ones((num.shape[1],) * 2), 1).astype(bool)).stack()
    strong = corr[corr > corr_threshold].sort_values(ascending=False).round(2)
    for c, r in types.iterrows():
        if r["missing_pct"] > missing_threshold * 100:
            alerts.append(f"{c}: {r['missing_pct']}% missing values")
        if r["distinct"] == 1:
            alerts.append(f"{c}: a single value (useless column)")
        if r["distinct"] == n and n > 1:
            alerts.append(f"{c}: a different value on every row (an identifier?)")
        if r["type"] == "str" and df[c].astype(str).str.fullmatch(r"\d{4}-\d{2}-\d{2}").mean() > 0.9:
            alerts.append(f"{c}: dates stored as text (convert them)")
    for c, v in skew.items():
        if c not in binary and abs(v) > 2:
            alerts.append(f"{c}: very skewed ({v:.2f}): look at the median and the log scale")
    for c, t in top.items():
        if t["rare"] > 0:
            alerts.append(f"{c}: {t['rare']} rare category(ies) (under {rare_threshold * 100:.0f}%)")
        if t["share"] > dominant_threshold * 100:
            alerts.append(f"{c}: the category \"{t['category']}\" makes up {t['share']}% of the rows")
    for (a, b2), r in strong.items():
        alerts.append(f"{a} and {b2}: strong correlation ({r})")
    if key is not None:
        d = int(df.duplicated(subset=key).sum())
        if d:
            alerts.append(f"{d} row(s) with a {key} key already seen")
    return dict(rows=n, columns=df.shape[1], types=types, numeric=numeric, categorical=pd.DataFrame(top).T, correlations=strong, alerts=alerts)


# ------------------------------------------------------------------ figures
def _fmt_k(ax, axis="y"):
    f = matplotlib.ticker.FuncFormatter(lambda v, p: f"{v:,.0f}")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(f)


def fig_order_value():
    setup(); c = load()["orders"]; x = c["order_value"]
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.2), gridspec_kw={"width_ratios": [1.2, 1.2, 0.9]})
    ax[0].hist(x, bins=40, color=BLUE, alpha=0.85)
    ax[0].axvline(x.mean(), color=ORANGE, lw=1.6, label=f"mean ${x.mean():.0f}")
    ax[0].axvline(x.median(), color=VIOLET, lw=1.6, ls="--", label=f"median ${x.median():.0f}")
    ax[0].legend(fontsize=8, loc="upper right")
    ax[0].set_title("Order value (ordinary scale)"); ax[0].set_xlabel("$"); ax[0].set_ylabel("orders"); _fmt_k(ax[0])
    ax[1].hist(x, bins=np.logspace(np.log10(x.min()), np.log10(x.max()), 40), color=AQUA, alpha=0.85); ax[1].set_xscale("log")
    ax[1].set_title("Same order values, log scale"); ax[1].set_xlabel("$ (log scale)"); ax[1].grid(True, which="major"); _fmt_k(ax[1])
    ax[1].set_xticks([5, 10, 20, 50, 100, 200, 500]); ax[1].set_xticklabels(["5", "10", "20", "50", "100", "200", "500"], fontsize=8)
    ax[2].boxplot(x, vert=True, widths=0.5, showfliers=False, patch_artist=True, boxprops=dict(facecolor="#cde2fb", edgecolor=BLUE), medianprops=dict(color=ORANGE), whiskerprops=dict(color=BLUE), capprops=dict(color=BLUE))
    ax[2].set_title("Box plot"); ax[2].set_xticks([]); ax[2].set_ylabel("$")
    fig.subplots_adjust(wspace=0.3)
    save(fig, "ch01-order-value.png")


def fig_bins():
    setup(); x = load()["orders"]["order_value"]
    fig, ax = plt.subplots(1, 3, figsize=(11, 2.9), sharey=False)
    for a, (b, t) in zip(ax, [(5, "5 bins: too coarse"), (17, "17 bins (Sturges' rule)"), (177, "177 bins: too fine")]):
        a.hist(x, bins=b, color=BLUE, alpha=0.85); a.set_title(t); a.set_xlabel("$"); _fmt_k(a)
    ax[0].set_ylabel("orders"); fig.subplots_adjust(wspace=0.32)
    save(fig, "ch01-bins.png")


def fig_bars():
    setup(); c = load(); orders, ret = c["orders"], c["returns"]
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.1))
    p = orders["promo_code"].replace("", "none").value_counts(normalize=True) * 100
    p = p.sort_values(); ax[0].barh(p.index, p.values, color=BLUE); ax[0].set_title("Promo code of orders (%)")
    for i, v in enumerate(p.values): ax[0].text(v + 1, i, f"{v:.1f}%", va="center", fontsize=8)
    m = ret["reason"].value_counts(normalize=True).sort_values() * 100; ax[1].barh(m.index, m.values, color=ORANGE); ax[1].set_title("Reason for returns (%)")
    for i, v in enumerate(m.values): ax[1].text(v + 1, i, f"{v:.1f}%", va="center", fontsize=8)
    l = c["lines"].merge(c["products"][["product_id", "category"]], on="product_id")["category"].value_counts(normalize=True).sort_values() * 100
    ax[2].barh(l.index, l.values, color=AQUA); ax[2].set_title("Category of lines sold (%)")
    for i, v in enumerate(l.values): ax[2].text(v + 0.5, i, f"{v:.1f}%", va="center", fontsize=8)
    for a in ax: a.set_xlim(0, a.get_xlim()[1] * 1.3); a.grid(False); a.grid(True, axis="x")
    fig.subplots_adjust(wspace=0.75)
    save(fig, "ch01-bars.png")


def fig_monthly_series():
    setup(); c = load(); m = c["orders"].merge(c["lines"].groupby("order_id")["amount"].sum().rename("m2"), on="order_id")
    s = m.groupby(m["order_date"].dt.to_period("M"))["order_value"].sum() / 1000
    fig, ax = plt.subplots(figsize=(9, 3.1))
    ax.plot(range(36), s.values, color=BLUE, marker="o", ms=3)
    for a in range(3): ax.axvspan(a * 12 - 0.5, a * 12 + 11.5, color=GRID if a % 2 == 0 else "white", alpha=0.35, lw=0)
    ax.set_xticks(range(0, 36, 6)); ax.set_xticklabels([f"{MONTHS[i % 12]}\n{2023 + i // 12}" for i in range(0, 36, 6)], fontsize=8)
    ax.set_ylabel("revenue, tax included\n($ thousand)"); ax.set_title("Monthly revenue: the February low, the December peak, the rise from year to year")
    save(fig, "ch01-monthly-series.png")


def fig_delivery_times():
    setup(); d = load()["deliveries"]["delivery_days"]
    fig, ax = plt.subplots(figsize=(6.2, 3.0))
    v = d.value_counts().sort_index(); ax.bar(v.index, v.values, color=BLUE)
    ax.axvline(d.median(), color=ORANGE, ls="--"); ax.text(d.median() - 0.15, v.max() * 1.06, f"median {d.median():.0f} days", color=ORANGE, fontsize=8, ha="right"); ax.set_ylim(0, v.max() * 1.15)
    p90 = d.quantile(0.9); ax.axvline(p90, color=VIOLET, ls=":"); ax.text(p90 + 0.15, v.max() * 0.8, f"90% delivered in {p90:.0f} days or less", color=VIOLET, fontsize=8)
    ax.set_xlabel("delivery time (days)"); ax.set_ylabel("orders"); ax.set_title("Delivery times: a discrete variable, a tail on the right"); _fmt_k(ax)
    save(fig, "ch01-delivery-times.png")


def fig_truncated_axis():
    setup(); c = load()["orders"]; m = c.groupby(c["order_date"].dt.year)["order_value"].mean()
    fig, ax = plt.subplots(1, 2, figsize=(8, 2.9))
    for a, (y0, t) in zip(ax, [(97, "Axis cut at $97: a surge?"), (0, "Axis from zero: a modest rise")]):
        a.bar([str(i) for i in m.index], m.values, color=[MUTED, MUTED, BLUE]); a.set_ylim(y0, 106 if y0 else 115); a.set_title(t)
        for i, v in enumerate(m.values): a.text(i, v + (0.3 if y0 else 1.5), f"${v:.1f}", ha="center", fontsize=8)
        a.grid(False); a.set_yticks([])
    save(fig, "ch01-truncated-axis.png")


def fig_scatter():
    setup(); j = load()["days"]
    from statsmodels.nonparametric.smoothers_lowess import lowess
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
    for a, (col, xl) in zip(ax, [("ad_spend", "advertising spend of the day ($)"), ("avg_temp", "average temperature (°C)")]):
        a.scatter(j[col], j["order_count"], s=7, color=BLUE, alpha=0.35)
        l = lowess(j["order_count"], j[col], frac=0.4); a.plot(l[:, 0], l[:, 1], color=ORANGE, lw=2)
        a.set_xlabel(xl); a.set_ylabel("orders of the day"); a.set_title(f"r = {j[col].corr(j['order_count']):.2f}")
    save(fig, "ch01-scatter.png")


def fig_groups():
    setup(); c = load(); orders, dlv = c["orders"], c["deliveries"]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.2))
    g = [orders.loc[orders["channel"] == k, "order_value"] for k in ["Shop", "Website", "Social"]]
    b = ax[0].boxplot(g, tick_labels=["Shop", "Website", "Social"], showfliers=False, patch_artist=True, medianprops=dict(color=ORANGE))
    for p in b["boxes"]: p.set(facecolor="#cde2fb", edgecolor=BLUE)
    ax[0].set_title("Order value by channel: three near-identical boxes"); ax[0].set_ylabel("$")
    t = [dlv.loc[dlv["carrier"] == k, "delivery_days"] for k in ["Carrier A", "Carrier B", "Carrier C"]]
    b = ax[1].boxplot(t, tick_labels=["A", "B", "C"], showfliers=False, patch_artist=True, medianprops=dict(color=ORANGE))
    for p, col in zip(b["boxes"], ["#cde2fb", "#cde2fb", "#f7c9b8"]): p.set(facecolor=col, edgecolor=BLUE)
    ax[1].set_title("Delivery time by carrier: C is slower"); ax[1].set_ylabel("days"); ax[1].set_xlabel("carrier")
    save(fig, "ch01-groups.png")


def fig_profiles():
    setup(); orders = load()["orders"]
    t = pd.crosstab(orders["channel"], orders["delivery_mode"], normalize="index") * 100
    fig, ax = plt.subplots(figsize=(7, 2.6)); left = np.zeros(len(t))
    for col, color in zip(t.columns, [BLUE, ORANGE, AQUA]):
        ax.barh(t.index, t[col], left=left, color=color, label=col)
        for i, v in enumerate(t[col]):
            if v > 6: ax.text(left[i] + v / 2, i, f"{v:.0f}%", ha="center", va="center", color="white", fontsize=8)
        left += t[col].values
    ax.set_xlim(0, 100); ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.02), fontsize=8); ax.set_xlabel("share of the channel's orders (%)"); ax.grid(False)
    save(fig, "ch01-profiles.png")


def fig_correlations():
    setup(); j = load()["days"]
    cols = ["order_count", "revenue", "avg_temp", "rain_mm", "promo_active", "ad_spend"]
    lab = ["orders", "revenue", "temperature", "rain", "promotion", "advertising"]
    r = j[cols].corr().values
    fig, ax = plt.subplots(figsize=(4.8, 4.2)); im = ax.imshow(r, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(6)); ax.set_xticklabels(lab, rotation=40, ha="right", fontsize=8); ax.set_yticks(range(6)); ax.set_yticklabels(lab, fontsize=8); ax.grid(False)
    for i in range(6):
        for k in range(6): ax.text(k, i, f"{r[i, k]:.2f}", ha="center", va="center", fontsize=7, color="white" if abs(r[i, k]) > 0.6 else "black")
    fig.colorbar(im, shrink=0.8); ax.set_title("Correlations between daily indicators")
    save(fig, "ch01-correlations.png")


def fig_simpson():
    setup(); j = load()["days"]; j = j.assign(month=j["date"].dt.month)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.2), gridspec_kw={"width_ratios": [0.6, 1.4]})
    g = j.groupby("promo_active")["revenue"].mean()
    ax[0].bar(["without", "with"], g.values, color=[MUTED, ORANGE]); ax[0].set_xlabel("promotion"); ax[0].set_ylim(0, 4200); ax[0].set_title("All days together")
    for i, v in enumerate(g.values): ax[0].text(i, v + 60, f"${v:,.0f}", ha="center", fontsize=8)
    ax[0].set_ylabel("average revenue per day ($)"); ax[0].grid(False); _fmt_k(ax[0])
    m = j[j["month"].isin([1, 6, 7, 11])].groupby(["month", "promo_active"])["revenue"].mean().unstack()
    x = np.arange(4); ax[1].bar(x - 0.18, m[0], 0.36, color=MUTED, label="without promotion"); ax[1].bar(x + 0.18, m[1], 0.36, color=ORANGE, label="with promotion")
    ax[1].set_xticks(x); ax[1].set_xticklabels(["January", "June", "July", "November"]); ax[1].set_title("Within the same month: promotion days win in all four months"); ax[1].legend(fontsize=8); ax[1].grid(False); _fmt_k(ax[1])
    save(fig, "ch01-simpson.png")


def fig_seasonality():
    setup(); j = load()["days"]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.0))
    s = j.groupby(j["date"].dt.dayofweek)["order_count"].mean(); ax[0].bar(WEEKDAYS, s.values, color=BLUE); ax[0].set_title("Orders by day of the week"); ax[0].set_ylabel("average per day")
    s = j.groupby(j["date"].dt.month)["order_count"].mean(); ax[1].bar(MONTHS, s.values, color=AQUA); ax[1].set_title("Orders by month of the year"); ax[1].tick_params(axis="x", labelsize=8)
    save(fig, "ch01-seasonality.png")


def fig_price_break():
    setup(); c = load(); orders = c["orders"]; m = orders.groupby(orders["order_date"].dt.to_period("M"))["order_value"].mean()
    l = c["lines"].merge(orders[["order_id", "order_date"]], on="order_id").merge(c["products"][["product_id", "selling_price"]], on="product_id")
    idx = (l["unit_price"] / l["selling_price"]).groupby(l["order_date"].dt.to_period("M")).mean()
    fig, ax = plt.subplots(1, 2, figsize=(10, 2.9))
    lab = [f"{MONTHS[i % 12]}\n{2023 + i // 12}" for i in range(0, 36, 6)]
    ax[0].plot(range(36), m.values, color=BLUE, marker="o", ms=3); ax[0].axvline(23.5, color=ORANGE, ls="--")
    ax[0].set_xticks(range(0, 36, 6)); ax[0].set_xticklabels(lab, fontsize=8); ax[0].set_ylabel("average order value ($)"); ax[0].set_title("Average order value: the season hides the rise")
    ax[1].plot(range(36), idx.values, color=AQUA, marker="o", ms=3); ax[1].axvline(23.5, color=ORANGE, ls="--")
    ax[1].set_xticks(range(0, 36, 6)); ax[1].set_xticklabels(lab, fontsize=8); ax[1].set_ylabel("price paid /\n2023-2024 catalog price"); ax[1].set_title("Prices for the same products: a 3% step")
    fig.subplots_adjust(wspace=0.32)
    save(fig, "ch01-price-break.png")


def fig_incidents():
    setup(); c = load(); j, dup = incident_days(c["days_inc"]); true = set(c["truth"]["date"]); sig = flag(j, dup, 4)
    j25 = j[j["date"].dt.year == 2025]
    fig, ax = plt.subplots(figsize=(10, 3.3)); ax.plot(j25["date"], j25["revenue"], color=MUTED, lw=0.9)
    v = j25[j25["date"].isin(true)]; ax.scatter(v["date"], v["revenue"], s=60, facecolors="none", edgecolors=ORANGE, lw=1.6, label="real incident (truth)", zorder=3)
    s = j25[j25["date"].isin(sig)]; ax.scatter(s["date"], s["revenue"], s=14, color=BLUE, label="flagged day (threshold 4)", zorder=4)
    ax.set_yscale("log"); ax.set_ylabel("revenue of the day ($, log scale)"); ax.legend(fontsize=8, loc="upper left"); ax.set_title("2025: days flagged by the method and incidents actually injected")
    save(fig, "ch01-incidents.png")


def fig_thresholds():
    setup(); c = load(); j, dup = incident_days(c["days_inc"]); true = set(c["truth"]["date"])
    thresholds = np.arange(2.5, 6.01, 0.25); pr = []; re = []
    for s in thresholds:
        p, r = precision_recall(flag(j, dup, s), true); pr.append(p); re.append(r)
    fig, ax = plt.subplots(figsize=(6, 3.0)); ax.plot(thresholds, np.array(pr) * 100, color=BLUE, label="precision"); ax.plot(thresholds, np.array(re) * 100, color=ORANGE, label="recall")
    ax.set_xlabel("z-score threshold"); ax.set_ylabel("%"); ax.set_ylim(0, 105); ax.legend(); ax.set_title("The higher the threshold, the more incidents are missed")
    save(fig, "ch01-thresholds.png")


def all_figures():
    for f in (fig_order_value, fig_bins, fig_bars, fig_monthly_series, fig_delivery_times, fig_truncated_axis, fig_scatter, fig_groups, fig_profiles, fig_correlations, fig_simpson,
              fig_seasonality, fig_price_break, fig_incidents, fig_thresholds):
        f()


if __name__ == "__main__":
    all_figures()
