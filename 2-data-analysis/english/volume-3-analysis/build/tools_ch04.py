"""Tools for chapter 4 (Volume III): segmentation, cohorts, RFM, retention, funnel. Shared by the book (hidden blocks) and the workbook.

Convention: the observation date is 2025-12-31; the shop only has orders from 2023 to 2025 (the 4,000 customers who signed up before 2023 are
"already there": their first order is not known). The figures follow the style of `build/style.py`.
"""
import os
import numpy as np
import pandas as pd

END = pd.Timestamp("2025-12-31")
DATA = os.environ.get("DATA", "data")


def load(d=None):
    """returns a dictionary of tables: customers, orders (with `revenue` and `promo`), lines (with `returned`), products, sessions"""
    d = d or DATA
    customers = pd.read_csv(os.path.join(d, "customers.csv"), parse_dates=["signup_date"])
    orders = pd.read_csv(os.path.join(d, "orders.csv"), parse_dates=["order_date"])
    lines = pd.read_csv(os.path.join(d, "order_lines.csv"))
    products = pd.read_csv(os.path.join(d, "products.csv"))
    returns = pd.read_csv(os.path.join(d, "returns.csv"))
    sessions = pd.read_csv(os.path.join(d, "web_sessions.csv"))
    orders["revenue"] = orders["order_id"].map(lines.groupby("order_id")["amount"].sum())
    orders["promo"] = orders["promo_code"].notna()
    lines["returned"] = lines["line_id"].isin(returns["line_id"])
    return dict(customers=customers, orders=orders, lines=lines, products=products, sessions=sessions)


def customer_table(orders, lines, end=END):
    """one row per customer with at least one order up to `end`: frequency, revenue, average order value, recency, share of Website orders, share of orders with a promo code, return rate"""
    c = orders[orders["order_date"] <= end]
    g = c.groupby("customer_id").agg(n=("order_id", "size"), revenue=("revenue", "sum"), last=("order_date", "max"), first=("order_date", "min"),
                                     website=("channel", lambda s: (s == "Website").mean()), promo=("promo", "mean"))
    g["order_value"] = g["revenue"] / g["n"]
    g["recency"] = (end - g["last"]).dt.days
    li = lines.merge(c[["order_id", "customer_id"]], on="order_id")
    g["return_rate"] = li.groupby("customer_id")["returned"].mean()
    return g


def kmeans_variables(g):
    """the five variables of the segmentation, after a log transformation of the very skewed ones"""
    return pd.DataFrame({"ln_orders": np.log(g["n"]), "ln_order_value": np.log(g["order_value"]), "ln_recency": np.log1p(g["recency"]),
                         "website_share": g["website"], "promo_share": g["promo"]}, index=g.index)


def cohort_matrix(customers, orders, freq="Q", start="2023-01-01"):
    """acquisition cohorts (sign-up period) of the customers who signed up since `start`; returns (sizes, activity rates, revenue per customer):
    rows = cohorts, columns = age in periods since sign-up (0 = sign-up period); NaN = not observed yet (right censoring)"""
    new = customers[customers["signup_date"] >= start].set_index("customer_id")
    coh = new["signup_date"].dt.to_period(freq)
    c = orders[orders["customer_id"].isin(new.index)].copy()
    c["cohort"] = c["customer_id"].map(coh)
    c["period"] = c["order_date"].dt.to_period(freq)
    c["age"] = (c["period"] - c["cohort"]).apply(lambda x: x.n)
    sizes = coh.value_counts().sort_index()
    active = c.groupby(["cohort", "age"])["customer_id"].nunique().unstack()
    rev = c.groupby(["cohort", "age"])["revenue"].sum().unstack()
    last = pd.Period(END, freq)
    for k in sizes.index:
        max_age = (last - k).n
        for a in active.columns:
            if a > max_age:
                active.loc[k, a] = np.nan
                rev.loc[k, a] = np.nan
    rates = active.div(sizes, axis=0)
    revenue_per_customer = rev.div(sizes, axis=0)
    return sizes, rates, revenue_per_customer


def rfm(g, end=END):
    """R, F, M scores from 1 (low) to 5 (high) by quintiles; frequency is cut by rank (many ties)"""
    s = pd.DataFrame(index=g.index)
    s["R"] = pd.qcut(g["recency"].rank(method="first", ascending=False), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    s["F"] = pd.qcut(g["n"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    s["M"] = pd.qcut(g["revenue"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    return s


def rfm_segment_name(r, f):
    """named segments from the recency and frequency scores (classic grid)"""
    if r >= 4 and f >= 4:
        return "Champions"
    if r >= 3 and f >= 3:
        return "Loyal"
    if r >= 4 and f <= 2:
        return "New or recent"
    if r <= 2 and f >= 4:
        return "At risk (big customers)"
    if r <= 2 and f <= 2:
        return "Lost"
    return "To watch"


def repurchase(orders, t0, horizon_days=184):
    """on date t0: for each existing customer, recency (days since the last order) and indicator of an order within the next `horizon_days`"""
    t0 = pd.Timestamp(t0)
    before = orders[orders["order_date"] <= t0].groupby("customer_id")["order_date"].max()
    after = orders[(orders["order_date"] > t0) & (orders["order_date"] <= t0 + pd.Timedelta(days=horizon_days))].groupby("customer_id").size()
    df = pd.DataFrame({"recency": (t0 - before).dt.days})
    df["reordered"] = df.index.map(lambda i: i in after.index).astype(int)
    return df


def funnel(sessions, by=None):
    """counts and step rates of the funnel (sessions, add to cart, checkout started, order), optionally by group"""
    cols = ["add_to_cart", "checkout_started", "ordered"]
    if by is None:
        t = sessions[cols].sum().to_frame().T
        t.insert(0, "sessions", len(sessions))
    else:
        t = sessions.groupby(by)[cols].sum()
        t.insert(0, "sessions", sessions.groupby(by).size())
    t["cart_rate"] = t["add_to_cart"] / t["sessions"]
    t["checkout_rate"] = t["checkout_started"] / t["add_to_cart"]
    t["order_rate"] = t["ordered"] / t["checkout_started"]
    t["conversion"] = t["ordered"] / t["sessions"]
    return t


def proportion_ci(k, n, z=1.96):
    """Wilson interval of a proportion"""
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def name_segments(g, lab):
    """gives each k-means segment a name from its average profile (4 segments expected); returns a Series aligned with g"""
    prof = g.assign(s=lab).groupby("s")[["n", "promo", "website"]].mean()
    names = {prof["n"].idxmax(): "Steady buyers"}
    r = prof.drop(index=prof["n"].idxmax())
    names[r["promo"].idxmax()] = "Deal hunters"
    r = r.drop(index=r["promo"].idxmax())
    names[r["website"].idxmax()] = "Dormant (Website)"
    names[r["website"].idxmin()] = "Dormant (Shop)"
    return pd.Series(lab, index=g.index).map(names)


# ------------------------------------------------------------------------------------------------------------------ figures
def _style():
    import style
    style.setup()
    return style


def fig_elbow(inertias, silhouettes, ks, name="ch04-elbow-silhouette.png"):
    import matplotlib.pyplot as plt
    st = _style()
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.2, 3.2))
    a.plot(ks, inertias, "o-", color=st.BLUE)
    a.set_xlabel("number of segments k"); a.set_ylabel("inertia (within-segment squares)"); a.set_title("The elbow: no clear break")
    b.plot(ks, silhouettes, "o-", color=st.ORANGE)
    k_best = ks[int(np.argmax(silhouettes))]
    b.axvline(k_best, color=st.MUTED, ls=":")
    b.annotate(f"maximum: k = {k_best}", (k_best, max(silhouettes)), xytext=(k_best + 0.4, max(silhouettes) - 0.012), color=st.INK2)
    b.set_xlabel("number of segments k"); b.set_ylabel("average silhouette"); b.set_title("The silhouette: a weak structure")
    fig.tight_layout()
    st.save(fig, name)


def fig_profiles(profile_z, sizes, name="ch04-segment-profiles.png"):
    """heat map of the standardized means by segment (rows = segments, columns = variables)"""
    import matplotlib.pyplot as plt
    st = _style()
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    v = np.abs(profile_z.values).max()
    im = ax.imshow(profile_z.values, cmap=st.DIV, vmin=-v, vmax=v, aspect="auto")
    ax.set_xticks(range(profile_z.shape[1])); ax.set_xticklabels(profile_z.columns, rotation=0)
    ax.set_yticks(range(profile_z.shape[0])); ax.set_yticklabels([f"{i}: {sizes[i]:,} customers" for i in profile_z.index])
    for i in range(profile_z.shape[0]):
        for j in range(profile_z.shape[1]):
            ax.text(j, i, f"{profile_z.values[i, j]:+.1f}" if round(profile_z.values[i, j], 1) != 0 else "0.0", ha="center", va="center", color="white" if abs(profile_z.values[i, j]) > 0.9 * v else st.INK, fontsize=9)
    ax.grid(False)
    ax.set_title("Gap from the overall mean, in standard deviations")
    fig.colorbar(im, ax=ax, fraction=0.03)
    st.save(fig, name)


def fig_cohorts(rates, sizes, name="ch04-cohort-retention.png", title="Share of the cohort's customers who ordered, by quarter since sign-up"):
    import matplotlib.pyplot as plt
    st = _style()
    fig, ax = plt.subplots(figsize=(8.0, 4.4))
    M = rates.values * 100
    im = ax.imshow(M, cmap=st.SEQ, vmin=10, vmax=50, aspect="auto")
    ax.set_xticks(range(M.shape[1])); ax.set_xticklabels(rates.columns)
    ax.set_yticks(range(M.shape[0])); ax.set_yticklabels([f"{c} (n = {sizes[c]})" for c in rates.index], fontsize=8.5)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            if not np.isnan(M[i, j]):
                ax.text(j, i, f"{M[i, j]:.0f}", ha="center", va="center", color="white" if M[i, j] > 30 else st.INK, fontsize=8)
    ax.grid(False)
    ax.set_xlabel("quarters since sign-up (0 = sign-up quarter)"); ax.set_title(title, fontsize=10)
    fig.colorbar(im, ax=ax, fraction=0.03, label="%")
    st.save(fig, name)


def fig_repurchase(tb, name="ch04-repurchase.png"):
    import matplotlib.pyplot as plt
    st = _style()
    fig, ax = plt.subplots(figsize=(6.6, 3.3))
    ax.bar(range(len(tb)), tb["p"], color=[st.BLUE, st.BLUE, st.BLUE, st.ORANGE, st.RED])
    ax.set_xticks(range(len(tb))); ax.set_xticklabels([f"{i}\n(n = {n:,})" for i, n in zip(tb.index, tb["n"])], fontsize=8.5)
    for i, p in enumerate(tb["p"]):
        ax.text(i, p + 1.5, f"{p:.0f}%", ha="center", color=st.INK2)
    ax.set_ylim(0, 95); ax.set_ylabel("order again within 6 months (%)"); ax.set_xlabel("days since the last order, as of June 30, 2025")
    ax.set_title("A silent customer is not a lost customer")
    st.save(fig, name)


def fig_funnel(tab, name="ch04-funnel.png"):
    import matplotlib.pyplot as plt
    st = _style()
    fig, ax = plt.subplots(figsize=(7.4, 3.5))
    tab = tab.sort_values("conversion")
    y = np.arange(len(tab))
    w = 0.26
    ax.barh(y + w, tab["cart_rate"] * 100, w, color=st.MUTED, label="session → cart")
    ax.barh(y, tab["checkout_rate"] * 100, w, color=st.AQUA, label="cart → checkout")
    ax.barh(y - w, tab["order_rate"] * 100, w, color=st.BLUE, label="checkout → order")
    ax.set_yticks(y); ax.set_yticklabels([f"{i}  (conversion {c * 100:.1f}%)" for i, c in zip(tab.index, tab["conversion"])])
    ax.set_xlabel("rate of passage to the next step (%)"); ax.legend(loc="lower right", fontsize=8.5)
    ax.set_title("Where visitors are lost, by source")
    st.save(fig, name)


def fig_validation(val, name="ch04-segment-validation.png"):
    import matplotlib.pyplot as plt
    st = _style()
    fig, ax = plt.subplots(figsize=(6.6, 3.2))
    cols = [st.BLUE, st.ORANGE, st.AQUA, st.VIOLET]
    ax.bar(range(len(val)), val["bought"], color=cols[:len(val)])
    ax.axhline(val.attrs["overall"], color=st.MUTED, ls="--")
    ax.text(len(val) - 0.5, val.attrs["overall"] + 1.5, f"overall: {val.attrs['overall']:.0f}%", ha="right", color=st.INK2)
    ax.set_xticks(range(len(val))); ax.set_xticklabels([f"{i}\n(n = {n:,})" for i, n in zip(val.index, val["size"])], fontsize=8.5)
    for i, p in enumerate(val["bought"]):
        ax.text(i, p + 1.5, f"{p:.0f}%", ha="center", color=st.INK2)
    ax.set_ylim(0, 100); ax.set_ylabel("ordered in the second half of 2025 (%)")
    ax.set_title("Segments built on June 30 predict the following half-year")
    st.save(fig, name)


def fig_rfm(table, name="ch04-rfm.png"):
    """recency × frequency grid: number of customers in each cell"""
    import matplotlib.pyplot as plt
    st = _style()
    fig, ax = plt.subplots(figsize=(5.2, 4.0))
    ax.imshow(table.values, cmap=st.SEQ, aspect="equal")
    for i in range(table.shape[0]):
        for j in range(table.shape[1]):
            ax.text(j, i, str(table.values[i, j]), ha="center", va="center", color="white" if table.values[i, j] > 0.45 * table.values.max() else st.INK, fontsize=9)
    ax.set_xticks(range(table.shape[1])); ax.set_xticklabels(table.columns); ax.set_yticks(range(table.shape[0])); ax.set_yticklabels(table.index)
    ax.invert_yaxis(); ax.grid(False)
    ax.set_xlabel("frequency score F (5 = very frequent)"); ax.set_ylabel("recency score R (5 = very recent)")
    ax.set_title("Number of customers by (R, F) pair")
    st.save(fig, name)


def fig_periods(by_age, by_period, name="ch04-age-period.png"):
    """average activity rate by age (columns of the matrix) and by calendar quarter (diagonals)"""
    import matplotlib.pyplot as plt
    st = _style()
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.4, 3.2), sharey=True)
    a.plot(by_age.index, by_age.values, "o-", color=st.BLUE)
    a.set_title("By age: flat after the first quarter"); a.set_xlabel("quarters since sign-up"); a.set_ylabel("active customers (%)")
    b.plot(range(len(by_period)), by_period.values, "o-", color=st.ORANGE)
    b.set_xticks(range(len(by_period))); b.set_xticklabels([str(p) for p in by_period.index], rotation=60, fontsize=8)
    b.set_title("By calendar quarter: a peak every Q4"); b.set_xlabel("calendar quarter")
    a.set_ylim(20, 50)
    fig.tight_layout()
    st.save(fig, name)


def activity_by_period(customers, orders, start="2023-01-01"):
    """activity rate of the customers who signed up since `start`, by calendar quarter (customers who signed up before the quarter): the PERIOD effect, read on the diagonals of the matrix"""
    new = customers[customers["signup_date"] >= start].set_index("customer_id")
    coh = new["signup_date"].dt.to_period("Q")
    c = orders[orders["customer_id"].isin(new.index)].copy()
    c["period"] = c["order_date"].dt.to_period("Q")
    c["age"] = (c["period"] - c["customer_id"].map(coh)).apply(lambda x: x.n)
    active = c[c["age"] >= 1].groupby("period")["customer_id"].nunique()
    exposed = pd.Series({p: int((coh < p).sum()) for p in active.index})
    return active / exposed


def fig_cohorts_presentable(rates, sizes, name="ch04-cohorts-presentable.png"):
    """version to show others: only the rectangle observed for all the cohorts kept (8 cohorts, 5 quarters), with a row of averages and the sizes"""
    import matplotlib.pyplot as plt
    st = _style()
    sub = rates.iloc[:8, :5] * 100
    avg = sub.mean()
    M = np.vstack([sub.values, avg.values])
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ax.imshow(M, cmap=st.SEQ, vmin=10, vmax=50, aspect="auto")
    ax.set_xticks(range(5)); ax.set_xticklabels(["Q" + str(i) for i in range(5)])
    ax.set_yticks(range(9)); ax.set_yticklabels([f"{c}  ({sizes[c]})" for c in sub.index] + ["Average"])
    for i in range(9):
        for j in range(5):
            ax.text(j, i, f"{M[i, j]:.0f}", ha="center", va="center", color="white" if M[i, j] > 30 else st.INK, fontsize=8.5, fontweight="bold" if i == 8 else "normal")
    ax.axhline(7.5, color="white", lw=3)
    ax.grid(False)
    ax.set_xlabel("quarters since sign-up (Q0: partial quarter)")
    ax.set_title("Customers who ordered, in % of the cohort (size in parentheses)", fontsize=10)
    st.save(fig, name)
