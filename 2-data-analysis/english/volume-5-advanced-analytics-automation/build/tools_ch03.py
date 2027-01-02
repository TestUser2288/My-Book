"""Tools for Chapter 3, "Introduction to Predictive Analytics" (Series 2, Volume V).

Everything is computed here so that the book shows only the essentials:
  load(D)                    -> dictionary of tables (enriched orders, customers, returns per customer, days, monthly series)
  calendar(dates)            -> variables KNOWN IN ADVANCE (month, day of the week, promotion from the yearly calendar)
  forecast_*                 -> the forecasts of case A (monthly orders): naive, seasonal, seasonal with growth, Holt-Winters, Poisson regression
  rolling_origins(d)         -> evaluation by rolling origin (2025) at 1 and 3 months
  snapshot(d, cutoff)        -> one row per customer active at the cutoff date: features computed BEFORE the cutoff + target "repurchase within 90 days"
  VARS / log_model / ...     -> the features and the models of case B
  manual_auc / gain / calibration -> metrics written by hand (checked against scikit-learn)
The book's code calls these functions; the figures are drawn by the fig_* functions of build/figs_ch03.py (shared style build/style.py).
"""
import os
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

# ------------------------------------------------------------------ loading
SALES_PERIODS = [((1, 8), (1, 28)), ((6, 24), (7, 14)), ((11, 22), (11, 30))]     # the shop's yearly promotion calendar (winter sales, summer sales, Black Friday)


def load(D):
    orders = pd.read_csv(f"{D}/orders.csv", parse_dates=["order_date"])
    lines = pd.read_csv(f"{D}/order_lines.csv")
    prod = pd.read_csv(f"{D}/products.csv")
    ret = pd.read_csv(f"{D}/returns.csv", parse_dates=["return_date"])
    cust = pd.read_csv(f"{D}/customers.csv", parse_dates=["signup_date"])
    j = pd.read_csv(f"{D}/daily_activity.csv", parse_dates=["date"])
    x = lines.merge(prod[["product_id", "category", "purchase_cost"]], on="product_id")
    x["margin"] = x["amount"] / 1.2 - x["quantity"] * x["purchase_cost"]                  # gross margin before tax (example sales tax of 20%, included in the prices)
    per = x.groupby("order_id").agg(amount=("amount", "sum"), margin=("margin", "sum"), cats=("category", lambda s: frozenset(s)))
    orders = orders.merge(per, on="order_id")
    rl = ret.merge(lines[["line_id", "order_id"]], on="line_id").merge(orders[["order_id", "customer_id"]], on="order_id")
    j["month"], j["dow"] = j["date"].dt.month, j["date"].dt.dayofweek
    j["t"] = np.arange(len(j)) / 365.25
    j["per"] = j["date"].dt.to_period("M")
    M = j.groupby("per")["order_count"].sum()
    return {"orders": orders, "cust": cust, "rl": rl, "j": j, "M": M, "first": orders.groupby("customer_id")["order_date"].min()}


def calendar(dates):
    d = pd.DatetimeIndex(dates)
    promo = np.zeros(len(d), int)
    md = np.asarray(d.month) * 100 + np.asarray(d.day)
    for (m1, j1), (m2, j2) in SALES_PERIODS:
        promo |= ((md >= m1 * 100 + j1) & (md <= m2 * 100 + j2)).astype(int)
    return pd.DataFrame({"date": d, "month": d.month, "dow": d.dayofweek, "promo_active": promo})


# ------------------------------------------------------------------ case A: monthly forecast
def _glm(j_train):
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    return smf.glm("order_count ~ C(month) + C(dow) + promo_active + t", j_train, family=sm.families.Poisson()).fit()


def forecast_naive(M, o, h=1):
    return float(M.iloc[o - 1])


def forecast_seasonal(M, o, h=1):
    return float(M.iloc[o + h - 1 - 12])


def forecast_seasonal_growth(M, o, h=1):
    g = M.iloc[o - 12:o].sum() / M.iloc[o - 24:o - 12].sum()
    return float(M.iloc[o + h - 1 - 12] * g)


def forecast_hw(M, o, h=1):
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    m = ExponentialSmoothing(M.iloc[:o].astype(float).values, trend="add", seasonal="mul", seasonal_periods=12, damped_trend=True).fit()
    return float(m.forecast(h)[-1])


def forecast_poisson(M, o, h, j):
    m = _glm(j[j["per"] < M.index[o]])
    return float(m.predict(j[j["per"] == M.index[o + h - 1]]).sum())


MODELS = {"naive (previous month)": forecast_naive, "seasonal (same month last year)": forecast_seasonal, "seasonal × growth": forecast_seasonal_growth,
          "Holt-Winters": forecast_hw}


def rolling_origins(d, horizons=(1, 3), start=24):
    """Rolling origin: at the end of month `o` (24 .. 35 months of history), forecasts month o+h. Returns a long table."""
    M, j = d["M"], d["j"]
    rows = []
    for h in horizons:
        for o in range(start, len(M) + 1 - h + 0):
            if o + h - 1 >= len(M):
                continue
            r = {"h": h, "origin": str(M.index[o - 1]), "target": str(M.index[o + h - 1]), "actual": float(M.iloc[o + h - 1])}
            for name, f in MODELS.items():
                r[name] = f(M, o, h)
            r["Poisson regression"] = forecast_poisson(M, o, h, j)
            rows.append(r)
    return pd.DataFrame(rows)


def metrics(R, names=None):
    names = names or [c for c in R.columns if c not in ("h", "origin", "target", "actual")]
    out = {}
    for name in names:
        e = R[name] - R["actual"]
        out[name] = {"MAE": e.abs().mean(), "MAPE (%)": (e.abs() / R["actual"]).mean() * 100, "bias": e.mean(), "n": len(e)}
    return pd.DataFrame(out).T


def forecast_month(d, month="2026-01", promo_scenario=True):
    """Poisson forecast for a future month (the calendar is known; t continues the trend)."""
    j = d["j"]
    m = _glm(j)
    days = pd.date_range(f"{month}-01", pd.Period(month).end_time.normalize(), freq="D")
    f = calendar(days)
    f["t"] = (f["date"] - j["date"].iloc[0]).dt.days / 365.25
    if not promo_scenario:
        f["promo_active"] = 0
    return float(m.predict(f).sum()), m


# ------------------------------------------------------------------ case B: repurchase within 90 days
VARS = ["l_recency", "l_orders_12m", "l_orders_3m", "l_amount_12m", "avg_order", "website_share", "n_categories", "return_rate", "loyalty_card", "order_rate"]      # 10 features "stable over time"
VARS_CUMULATIVE = ["l_orders_total", "tenure"]                    # features that age: they can only grow with the cutoff date
VARS_RAW = ["recency", "orders_12m", "orders_3m", "amount_12m", "avg_order", "website_share", "n_categories", "return_rate", "loyalty_card", "order_rate"]    # same features, without logarithms


def snapshot(d, cutoff, horizon=90, leak=None):
    """One row per customer who ordered at least once up to `cutoff` (included). Features: the past only. Target `y`: an order in the next `horizon` days.
    leak='extraction' deliberately adds the TOTAL number of orders in the database (future included)."""
    orders, cust, rl, first = d["orders"], d["cust"], d["rl"], d["first"]
    cut = pd.Timestamp(cutoff)
    av = orders[orders["order_date"] <= cut]
    g = av.groupby("customer_id")
    f = pd.DataFrame({"recency": (cut - g["order_date"].max()).dt.days, "orders_total": g.size(), "amount_total": g["amount"].sum()})
    a12 = av[av["order_date"] > cut - pd.Timedelta(days=365)].groupby("customer_id")
    f["orders_12m"], f["amount_12m"] = a12.size(), a12["amount"].sum()
    f["orders_3m"] = av[av["order_date"] > cut - pd.Timedelta(days=90)].groupby("customer_id").size()
    f[["orders_12m", "amount_12m", "orders_3m"]] = f[["orders_12m", "amount_12m", "orders_3m"]].fillna(0)
    f["avg_order"] = f["amount_total"] / f["orders_total"]
    f["website_share"] = av.assign(s=(av["channel"] == "Website").astype(float)).groupby("customer_id")["s"].mean()
    f["n_categories"] = g["cats"].agg(lambda s: len(frozenset().union(*s)))
    r = rl[rl["return_date"] <= cut].groupby("customer_id").size()
    f["returns"] = r
    f["returns"] = f["returns"].fillna(0)
    f["return_rate"] = f["returns"] / f["orders_total"]
    c = cust.set_index("customer_id")
    f["loyalty_card"], f["consent"] = c["loyalty_card"], c["marketing_consent"]
    f["tenure"] = (cut - c["signup_date"]).dt.days / 30.4
    f["age"] = cut.year - c["birth_year"] if "birth_year" in c else np.nan
    months = ((cut - first.reindex(f.index)).dt.days / 30.4).clip(lower=1)
    f["order_rate"] = f["orders_total"] / months
    for k in ("orders_total", "orders_12m", "orders_3m", "amount_12m", "recency"):
        f["l_" + k] = np.log1p(f[k])
    ap = orders[(orders["order_date"] > cut) & (orders["order_date"] <= cut + pd.Timedelta(days=horizon))]["customer_id"].unique()
    f["y"] = f.index.isin(ap).astype(int)
    if leak == "extraction":
        f["orders_in_db"] = orders.groupby("customer_id").size().reindex(f.index)
    f["quarter"] = (cut.month - 1) // 3 + 1
    return f.reset_index().rename(columns={"index": "customer_id"}) if f.index.name is None else f.reset_index()


def log_model(C=1.0):
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=1000))


def tree_model(depth=3, leaf=100):
    from sklearn.tree import DecisionTreeClassifier
    return DecisionTreeClassifier(max_depth=depth, min_samples_leaf=leaf, random_state=0)


def boost_model(**kw):
    import lightgbm as lgb
    p = dict(n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=40, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=0, verbose=-1, n_jobs=1)
    p.update(kw)
    return lgb.LGBMClassifier(**p)


# ------------------------------------------------------------------ metrics written by hand
def manual_auc(y, s):
    """AUC = probability that a buyer drawn at random has a higher score than a non-buyer (ties count for half)."""
    y, s = np.asarray(y), np.asarray(s)
    pos, neg = s[y == 1], s[y == 0]
    comp = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return comp / (len(pos) * len(neg))


def gain(y, s, shares=(0.1, 0.2, 0.3, 0.5)):
    """Share of the buyers reached by contacting the top `p`% of scores; and the lift (share / p)."""
    y, s = np.asarray(y), np.asarray(s)
    o = np.argsort(-s, kind="stable")
    cum = np.cumsum(y[o]) / y.sum()
    out = []
    for p in shares:
        k = int(round(p * len(y)))
        out.append((p, cum[k - 1], cum[k - 1] / p))
    return pd.DataFrame(out, columns=["contacted", "buyers reached", "lift"])


def calibration(y, p, k=10):
    y, p = np.asarray(y), np.asarray(p)
    q = pd.qcut(p, k, duplicates="drop")
    return pd.DataFrame({"predicted": pd.Series(p).groupby(q, observed=True).mean().values, "observed": pd.Series(y).groupby(q, observed=True).mean().values,
                         "n": pd.Series(y).groupby(q, observed=True).size().values})


def fmt(x, n=1, sign=False):
    return f"{x:+,.{n}f}" if sign else f"{x:,.{n}f}"


# ------------------------------------------------------------------ several cutoffs (panel), season, mini-AutoML
CUTOFFS = ["2023-12-31", "2024-03-31", "2024-06-30", "2024-09-30", "2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30"]


def panel(d, cutoffs=CUTOFFS):
    return {c: snapshot(d, c).assign(cutoff=c) for c in cutoffs}


def with_season(s, features=None):
    """Features of the model + dummies for the quarter of the cutoff (known in advance)."""
    features = features or VARS
    t = pd.get_dummies(s["quarter"], prefix="Q").reindex(columns=["Q_1", "Q_2", "Q_3", "Q_4"], fill_value=0).astype(float)
    return pd.concat([s[features].reset_index(drop=True), t.reset_index(drop=True)], axis=1)


def configurations(n=60, seed=7):
    rng = np.random.default_rng(seed)
    cfgs, seen = [], set()
    while len(cfgs) < n:
        k = len(cfgs)
        fam = rng.choice(["logistic", "tree", "boosting", "forest"], p=[0.25, 0.25, 0.3, 0.2])
        if fam == "logistic":
            p = {"C": float(10 ** rng.uniform(-3, 2))}
        elif fam == "tree":
            p = {"depth": int(rng.integers(2, 9)), "leaf": int(rng.choice([20, 50, 100, 200]))}
        elif fam == "boosting":
            p = {"learning_rate": float(10 ** rng.uniform(-2.3, -0.7)), "max_depth": int(rng.integers(2, 6)), "max_iter": int(rng.choice([50, 100, 200, 400])),
                 "l2_regularization": float(rng.choice([0, 1, 10]))}
        else:
            p = {"n_estimators": int(rng.choice([50, 100, 200])), "max_depth": int(rng.integers(3, 10)), "min_samples_leaf": int(rng.choice([5, 20, 50]))}
        key = (str(fam), tuple(sorted(p.items())))
        if key in seen:                       # never the same configuration twice
            continue
        seen.add(key)
        cfgs.append({"id": k + 1, "family": str(fam), **p})
    return cfgs


def build_model(c):
    if c["family"] == "logistic":
        return log_model(c["C"])
    if c["family"] == "tree":
        return tree_model(c["depth"], c["leaf"])
    if c["family"] == "boosting":
        from sklearn.ensemble import HistGradientBoostingClassifier
        return HistGradientBoostingClassifier(learning_rate=c["learning_rate"], max_depth=c["max_depth"], max_iter=c["max_iter"], l2_regularization=c["l2_regularization"], random_state=0)
    from sklearn.ensemble import RandomForestClassifier
    return RandomForestClassifier(n_estimators=c["n_estimators"], max_depth=c["max_depth"], min_samples_leaf=c["min_samples_leaf"], random_state=0, n_jobs=1)


def search(S, cfgs, training=CUTOFFS[:6], test="2025-06-30", folds=(3, 4, 5)):
    """Mini-AutoML: for each configuration, AUC in TEMPORAL validation (train on the cutoffs up to k, validate on the next one), then AUC on the test cutoff (never seen)."""
    from sklearn.metrics import roc_auc_score
    rows = []
    for c in cfgs:
        aucs = []
        for k in folds:
            tr = pd.concat([S[x] for x in training[:k]])
            va = S[training[k]]
            m = build_model(c).fit(with_season(tr), tr["y"].values)
            aucs.append(roc_auc_score(va["y"], m.predict_proba(with_season(va))[:, 1]))
        tr = pd.concat([S[x] for x in training])
        m = build_model(c).fit(with_season(tr), tr["y"].values)
        rows.append({**c, "cv": float(np.mean(aucs)), "cv_sd": float(np.std(aucs, ddof=1)), "test": roc_auc_score(S[test]["y"], m.predict_proba(with_season(S[test]))[:, 1])})
    return pd.DataFrame(rows)


def fast_auc(y, P):
    """AUC of several sets of scores at once (rows of P) from the rank statistic."""
    from scipy.stats import rankdata
    y = np.asarray(y)
    P = np.atleast_2d(P)
    r = rankdata(P, axis=1)
    n1 = y.sum()
    n0 = len(y) - n1
    return (r[:, y == 1].sum(1) - n1 * (n1 + 1) / 2) / (n1 * n0)


def logistic_variants(S, n=200, seed=11, training=CUTOFFS[:6], test="2025-06-30"):
    """n logistic regressions that differ in their subset of features and their regularization; returns their scores on the test cutoff."""
    rng = np.random.default_rng(seed)
    tr = pd.concat([S[c] for c in training])
    Xtr, Xte = with_season(tr), with_season(S[test])
    P = []
    for _ in range(n):
        cols = list(rng.choice(VARS, int(rng.integers(3, 9)), replace=False)) + ["Q_1", "Q_2", "Q_3", "Q_4"]
        m = log_model(float(10 ** rng.uniform(-3, 1))).fit(Xtr[cols], tr["y"].values)
        P.append(m.predict_proba(Xte[cols])[:, 1])
    return np.array(P), S[test]["y"].values


def optimism(P, y, sizes=(500, 4000), ns=(1, 5, 20, 60, 200), B=200, seed=5):
    """Average gap between the AUC of the winner on a validation set of `m` customers and its AUC on all the others, by the number n of candidates
    (same draws for every n; B random draws of the validation set per size)."""
    rng = np.random.default_rng(seed)
    acc = {(m, n): [] for m in sizes for n in ns}
    for m in sizes:
        for _ in range(B):
            idx = rng.permutation(len(y))
            v, p = idx[:m], idx[m:]
            av = fast_auc(y[v], P[:, v])
            for n in ns:
                i = int(np.argmax(av[:n]))
                acc[(m, n)].append(av[i] - fast_auc(y[p], P[[i]][:, p])[0])
    return pd.DataFrame([{"validation": m, "candidates": n, "gap": float(np.mean(v))} for (m, n), v in acc.items()])
