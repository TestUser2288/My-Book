"""Tools for chapter 1 (credit risk and scoring), shared by the book (hidden blocks) and the workbook.

Contents: loading and splitting `consumer_loans.csv`, bins (edges chosen by hand), WOE/IV tables, points-based scorecard,
performance measures (AUC, Gini, KS), PSI, cohort transition matrices. No dependency on other chapters.
"""
import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

DATA = os.environ.get("DATA", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"))

# ------------------------------------------------------------------------------------------- data
def load_loans():
    """Returns (development, test): stratified 70/30 split, fixed seed."""
    df = pd.read_csv(os.path.join(DATA, "consumer_loans.csv"))
    return train_test_split(df, test_size=0.3, random_state=7, stratify=df["default_12m"])


# ------------------------------------------------------------------------------------------- bins
INF = np.inf
EDGES = {   # lower edges included: [b0, b1), [b1, b2), ...
    "age": [-INF, 25, 30, 40, 55, 65, INF],
    "debt_ratio": [-INF, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, INF],
    "job_tenure": [-INF, 1, 3, 6, 10, INF],
    "annual_income": [-INF, 20000, 26000, 32000, 40000, 50000, INF],
    "amount": [-INF, 4000, 7000, 12000, 20000, INF],
    "term_months": [-INF, 24, 36, 48, 60, INF],
    "incidents_12m": [-INF, 1, 2, INF],
    "relationship_years": [-INF, 1, 3, 6, 12, INF],
}
LABELS = {"incidents_12m": ["1: 0", "2: 1", "3: 2+"]}      # bins of an integer feature: explicit labels
CATEGORICAL = ["housing", "purpose"]
FEATURES = list(EDGES) + CATEGORICAL


def assign_bins(x, name):
    """Bin label of each value; "missing" kept apart. The labels sort in the order of the edges."""
    if name in CATEGORICAL:
        return x.astype(str)
    b = EDGES[name]
    lab = []
    for i in range(len(b) - 1):
        if name in LABELS:
            lab.append(LABELS[name][i]); continue
        lo, hi = b[i], b[i + 1]
        lab.append(f"{i + 1}: <{hi:g}" if lo == -INF else (f"{i + 1}: {lo:g}+" if hi == INF else f"{i + 1}: {lo:g}-{hi:g}"))
    c = pd.cut(x, b, right=False, labels=lab).astype(object)
    return pd.Series(np.where(x.isna(), "missing", c), index=x.index)


def woe_table(x, y, name, smoothing=0.5):
    """WOE/IV table of a feature: WOE = ln(%goods / %bads) (high = safe), smoothed by `smoothing` observation per bin."""
    d = pd.DataFrame({"bin": assign_bins(x, name), "bads": y.values})
    t = d.groupby("bin").bads.agg(count="count", bads="sum")
    t["goods"] = t["count"] - t["bads"]
    pg = (t["goods"] + smoothing) / (t["goods"].sum() + smoothing * len(t))
    pb = (t["bads"] + smoothing) / (t["bads"].sum() + smoothing * len(t))
    t["default_rate"] = t["bads"] / t["count"]
    t["woe"] = np.log(pg / pb)
    t["iv"] = (pg - pb) * t["woe"]
    return t


def partition_iv(n, m, smoothing=0.5):
    """IV of a partition given by the counts n (total) and m (bads) of each bin."""
    n = np.asarray(n, float); m = np.asarray(m, float); g = n - m
    pg = (g + smoothing) / (g.sum() + smoothing * len(n)); pb = (m + smoothing) / (m.sum() + smoothing * len(n))
    return float(((pg - pb) * np.log(pg / pb)).sum())


def monotonic_merge(x, y, k=10, direction=-1):
    """Starts from k equal-count bins (quantiles of x, missing values excluded) and merges neighboring bins until the default rate
    is monotonic (direction = -1: decreasing when x increases; +1: increasing). At each step, merges the offending pair that loses the least IV.
    Returns (lower edges of the bins, counts, bads)."""
    ok = x.notna().values
    xv = x.values[ok]; yv = np.asarray(y)[ok]
    q = np.unique(np.quantile(xv, np.linspace(0, 1, k + 1)[1:-1]))
    edges = np.r_[-np.inf, q]
    idx = np.searchsorted(q, xv, side="right")
    n = np.bincount(idx, minlength=len(edges)).astype(float)
    m = np.bincount(idx, weights=yv, minlength=len(edges)).astype(float)
    while True:
        rate = m / n
        offending = [i for i in range(len(n) - 1) if direction * (rate[i + 1] - rate[i]) < 0]
        if not offending:
            break
        iv0 = partition_iv(n, m)
        losses = []
        for i in offending:
            n2 = np.r_[n[:i], n[i] + n[i + 1], n[i + 2:]]; m2 = np.r_[m[:i], m[i] + m[i + 1], m[i + 2:]]
            losses.append(iv0 - partition_iv(n2, m2))
        i = offending[int(np.argmin(losses))]
        n = np.r_[n[:i], n[i] + n[i + 1], n[i + 2:]]; m = np.r_[m[:i], m[i] + m[i + 1], m[i + 2:]]
        edges = np.r_[edges[:i + 1], edges[i + 2:]]
    return edges, n, m


def woe_tables(tr, features=None):
    return {v: woe_table(tr[v], tr["default_12m"], v) for v in (features or FEATURES)}


def to_woe(df, tables, features=None):
    """Replaces each feature with the WOE of its bin (unknown bin -> 0)."""
    out = {}
    for v in (features or list(tables)):
        out[v] = assign_bins(df[v], v).map(tables[v]["woe"]).fillna(0.0)
    return pd.DataFrame(out, index=df.index)


class Scorecard:
    """Scorecard: logistic regression of "good" on the WOEs, then scaling to points.

    points of bin j of feature k: (beta_k*WOE_jk + alpha/p)*factor + offset/p  (convention: high score = safe)
    """

    def __init__(self, tr, features=None, base=600, base_odds=50, pdo=20, C=1.0):
        self.features = features or FEATURES
        self.tables = woe_tables(tr, self.features)
        W = to_woe(tr, self.tables, self.features)
        y_good = 1 - tr["default_12m"].values
        self.lr = LogisticRegression(C=C, max_iter=2000).fit(W, y_good)     # ln(goods/bads) = alpha + sum beta_k WOE_k
        self.factor = pdo / np.log(2)
        self.offset = base - self.factor * np.log(base_odds)
        self.alpha = float(self.lr.intercept_[0])
        self.beta = dict(zip(self.features, self.lr.coef_[0]))
        self.p = len(self.features)

    def points_table(self):
        rows = []
        for v in self.features:
            for b, r in self.tables[v].iterrows():
                pts = (self.beta[v] * r["woe"] + self.alpha / self.p) * self.factor + self.offset / self.p
                rows.append((v, b, int(r["count"]), round(float(r["default_rate"]), 4), round(float(r["woe"]), 3), round(float(pts), 1)))
        return pd.DataFrame(rows, columns=["feature", "bin", "count", "default_rate", "woe", "points"])

    def log_odds(self, df):
        return self.alpha + to_woe(df, self.tables, self.features).values @ np.array([self.beta[v] for v in self.features])

    def score(self, df):
        return self.offset + self.factor * self.log_odds(df)

    def predicted_pd(self, df):
        return 1 / (1 + np.exp(self.log_odds(df)))


# ------------------------------------------------------------------------------------------- measures
def auc(y, s):
    """AUC for a score where a HIGH value signals a high RISK (y = 1: default)."""
    return roc_auc_score(y, s)


def gini(y, s):
    return 2 * roc_auc_score(y, s) - 1


def ks(y, s):
    """Largest gap between the cumulative distribution functions of the risk scores of the bads and the goods."""
    y = np.asarray(y); s = np.asarray(s)
    o = np.argsort(s)
    y = y[o]
    cb = np.cumsum(y) / y.sum()
    cg = np.cumsum(1 - y) / (1 - y).sum()
    return float(np.max(np.abs(cb - cg)))


def bootstrap_auc(y, s, n=500, seed=0):
    """95% interval of the AUC by resampling the rows."""
    rng = np.random.default_rng(seed)
    y = np.asarray(y); s = np.asarray(s)
    vals = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        vals.append(roc_auc_score(y[i], s[i]))
    return np.percentile(vals, [2.5, 97.5])


def bootstrap_auc_diff(y, s1, s2, n=500, seed=0):
    """Difference in AUC (s1 - s2) on PAIRED resamples (same rows): mean and 95% interval."""
    rng = np.random.default_rng(seed)
    y = np.asarray(y); s1 = np.asarray(s1); s2 = np.asarray(s2)
    d = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        d.append(roc_auc_score(y[i], s1[i]) - roc_auc_score(y[i], s2[i]))
    return float(np.mean(d)), np.percentile(d, [2.5, 97.5])


def psi(expected, observed, bins):
    """Population stability index between two series, on given bins (quantiles of `expected`)."""
    b = np.unique(np.quantile(expected, np.linspace(0, 1, bins + 1)))
    b[0], b[-1] = -np.inf, np.inf
    pe = np.histogram(expected, b)[0] / len(expected)
    po = np.histogram(observed, b)[0] / len(observed)
    pe, po = np.clip(pe, 1e-4, None), np.clip(po, 1e-4, None)
    return float(((po - pe) * np.log(po / pe)).sum())


# ------------------------------------------------------------------------------------------- migration
def count_transitions(panel, years=None):
    """7x9 matrix of transition counts (column 0 = withdrawn from the portfolio, removed later) from `ratings_panel.csv`."""
    p = panel if years is None else panel[panel["year"].isin(years)]
    N = np.zeros((7, 9), dtype=int)
    for i, f in zip(p["start_rating"].values, p["end_rating"].values):
        N[i - 1, f] += 1
    return N          # columns: 0 = withdrawn, 1..8 = end ratings (8 = default)


def cohort_matrix(N):
    """Cohort estimate: withdrawals are removed from the denominator (assumption: uninformative withdrawal)."""
    M = N[:, 1:].astype(float)
    return M / M.sum(axis=1, keepdims=True)


# ------------------------------------------------------------------------------------------- IFRS 9 (example rules, ILLUSTRATIVE)
def ifrs9_stage(df, ratio_threshold=2.5, past_due_2=30, past_due_3=90):
    """Stage 3: past due >= 90 days (default); stage 2: significant increase in risk (past due >= 30 days, current PD > 2.5 x origination PD, or restructured); otherwise stage 1."""
    ratio = df["current_pd"] / df["origination_pd"]
    st2 = (df["days_past_due"] >= past_due_2) | (ratio > ratio_threshold) | (df["restructured"] == 1)
    return np.where(df["days_past_due"] >= past_due_3, 3, np.where(st2, 2, 1))


def ifrs9_ecl(df, stages, mult=1.0, max_years=8):
    """Expected credit loss per loan. Stage 1: 12-month PD x LGD x EAD, discounted at mid-year at the effective rate.
    Stage 2: sum over the lifetime (constant yearly risk, linearly amortizing EAD, mid-year discounting). Stage 3: LGD x EAD."""
    h = np.clip(df["current_pd"].values * mult, 0, 0.999); lgd = df["estimated_lgd"].values; ead = df["ead"].values
    r = df["effective_rate"].values; T = df["residual_maturity"].values
    one_year = h * lgd * ead / (1 + r) ** 0.5
    life = np.zeros(len(df))
    for t in range(1, max_years + 1):
        frac = np.clip(T - (t - 1), 0, 1)
        marg = (1 - h) ** (t - 1) * h * frac
        e_t = ead * np.clip(1 - (t - 0.5) / np.maximum(T, 0.5), 0, 1)
        life += marg * lgd * e_t / (1 + r) ** (t - 0.5)
    return np.where(stages == 1, one_year, np.where(stages == 2, life, lgd * ead))
