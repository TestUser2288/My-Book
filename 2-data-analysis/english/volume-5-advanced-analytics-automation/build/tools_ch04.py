"""Tools for Chapter 4 (Series 2, Volume V): risk and insurance analytics. Everything is SIMULATED (see `risk_data_a5.py` for the built-in truth).

The book shows little code: the calculations (triangle, chain ladder, cohorts, transition matrix, alerts, reports) live here, and each section calls
a few functions. The figures are produced by the `fig_*` functions (shared style in `style.py`).

Also writes two small reconciliation files (`write_data`): `ch04-premium-ledger.csv` and `ch04-adjustments.csv` (the insurer's fictional "general ledger").
"""
import os
import sys
import warnings

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S  # noqa: E402

warnings.filterwarnings("ignore")
EXPENSES = 0.28         # the insurer's expense ratio (fictional, constant: see the docstring of risk_data_a5.py)
BUCKETS = ["0", "1-29", "30-59", "60-89", "90+"]
PROVISION_RATES = {"0": 0.005, "1-29": 0.02, "30-59": 0.10, "60-89": 0.30, "90+": 0.55}   # FICTIONAL provision rates, by delinquency bucket


def fmt(x, nd=1, sign=False):
    """number in English format: comma for thousands, decimal point"""
    return f"{x:+,.{nd}f}" if sign else f"{x:,.{nd}f}"


def pct(x, nd=1, sign=False):
    return fmt(100 * x, nd, sign) + "%"


def thousands(x):
    """amount in thousands of dollars: $8,847 thousand, -$40 thousand"""
    return ("-" if x < 0 else "") + f"${abs(x) / 1e3:,.0f} thousand"


# ----------------------------------------------------------------------------------------------- data
def load(D):
    """The chapter's eight datasets, with a few derived columns."""
    read = lambda f, **k: pd.read_csv(os.path.join(D, f), **k)
    policies, ex = read("policies.csv"), read("exposures.csv")
    claims = read("claims.csv", parse_dates=["accident_date", "report_date"])
    pay = read("payments.csv", parse_dates=["payment_date"])
    truth = read("truth_claims.csv")
    claims["acc_year"] = claims["accident_date"].dt.year
    claims["incurred"] = claims["paid_amount"] + claims["case_reserve"]            # paid + case reserve
    claims = claims.merge(truth[["claim_id", "ultimate_cost"]], on="claim_id").merge(policies[["policy_id", "age_class", "zone", "power", "use", "bonus_malus"]], on="policy_id")
    ex = ex.merge(policies[["policy_id", "age_class", "zone"]], on="policy_id")
    loans = read("loans.csv", parse_dates=["origination_date"])
    tracking = read("monthly_tracking.csv", parse_dates=["month"])
    truth_loans = read("truth_loans.csv")
    return dict(policies=policies, ex=ex, claims=claims, pay=pay, truth=truth, loans=loans, tracking=tracking, truth_loans=truth_loans)


# ----------------------------------------------------------------------------------------------- insurance: claims
def annual_summary(d):
    """One row per accident year: exposure, earned premium, count, frequency, average cost, incurred cost (paid + reserves), reported loss ratio."""
    ex, s = d["ex"], d["claims"]
    g = ex.groupby("year").agg(exposure=("exposure", "sum"), premiums=("earned_premium", "sum"))
    g["count"] = s.groupby("acc_year").size()
    g["frequency"] = g["count"] / g["exposure"]
    g["incurred"] = s.groupby("acc_year")["incurred"].sum()
    g["avg_cost"] = g["incurred"] / g["count"]
    g["reported_lr"] = g["incurred"] / g["premiums"]
    return g


def triangle(d):
    """ANNUAL development triangle of the payments: rows = accident year, columns = delay (payment year - accident year).
    Returns (incremental, cumulative), with NaN in the future part (after 2025-12-31)."""
    p = d["pay"].merge(d["claims"][["claim_id", "acc_year"]], on="claim_id")
    p["delay"] = p["payment_date"].dt.year - p["acc_year"]
    inc = p.pivot_table(index="acc_year", columns="delay", values="amount", aggfunc="sum", fill_value=0.0)
    for a in inc.index:
        for k in inc.columns:
            if a + k > 2025:
                inc.loc[a, k] = np.nan
    return inc, inc.cumsum(axis=1).where(inc.notna())


def chain_ladder(cum):
    """Chain ladder "by hand": development factors (sum of the cumulative payments at delay k+1 / sum of those at delay k, over the years where k+1 is known),
    then ultimate = last observed cumulative payment x product of the remaining factors. Returns (factors, table by year)."""
    n = cum.shape[1]
    f = []
    for k in range(n - 1):
        m = cum[k + 1].notna()
        f.append(cum.loc[m, k + 1].sum() / cum.loc[m, k].sum())
    f = np.array(f)
    rest = np.array([np.prod(f[k:]) for k in range(n)])                       # factor to the ultimate, from delay k
    last = cum.apply(lambda r: r.dropna().iloc[-1], axis=1)
    k_obs = cum.apply(lambda r: r.notna().sum() - 1, axis=1)
    t = pd.DataFrame({"paid": last, "delay": k_obs, "factor": rest[k_obs.to_numpy()]})
    t["ultimate"] = t["paid"] * t["factor"]
    t["to_pay"] = t["ultimate"] - t["paid"]
    return f, t


def true_ultimate(d):
    """TRUE ultimate cost by accident year (unknown in practice): reported claims + the 114 unreported ones, which occurred at the end of 2025 (assigned to 2025)."""
    s, v = d["claims"], d["truth"]
    u = s.groupby("acc_year")["ultimate_cost"].sum()
    u.loc[2025] += v.loc[~v["reported_by_2025_12_31"], "ultimate_cost"].sum()
    return u


def compare_reserves(d):
    """For each year: paid, case-by-case incurred cost (paid + reserves), chain ladder ultimate, true ultimate."""
    inc, cum = triangle(d)
    f, t = chain_ladder(cum)
    b = annual_summary(d)
    r = pd.DataFrame({"paid": t["paid"], "case_incurred": b["incurred"], "cl_ultimate": t["ultimate"], "true_ultimate": true_ultimate(d)})
    r["cl_gap"] = r["cl_ultimate"] / r["true_ultimate"] - 1
    r["case_gap"] = r["case_incurred"] / r["true_ultimate"] - 1
    return f, r


def loss_ratio_by_segment(d, col, cap=None, until=2024):
    """Loss ratio (true ultimate cost / earned premium) by segment, over the accident years <= until; `cap` limits the cost of each claim."""
    s = d["claims"][d["claims"]["acc_year"] <= until].copy()
    c = s["ultimate_cost"] if cap is None else s["ultimate_cost"].clip(upper=cap)
    pr = d["ex"][d["ex"]["year"] <= until].groupby(col)["earned_premium"].sum()
    return c.groupby(s[col]).sum() / pr


def loss_ratio_ci(d, col, cap=None, until=2024, B=1000, seed=44):
    """90% interval of each segment's loss ratio by bootstrap: the segment's claims are redrawn at random (with replacement), the premiums stay fixed."""
    rng = np.random.default_rng(seed)
    s = d["claims"][d["claims"]["acc_year"] <= until]
    pr = d["ex"][d["ex"]["year"] <= until].groupby(col)["earned_premium"].sum()
    out = {}
    for seg, g in s.groupby(col):
        c = (g["ultimate_cost"] if cap is None else g["ultimate_cost"].clip(upper=cap)).to_numpy()
        draws = rng.choice(c, size=(B, len(c)), replace=True).sum(axis=1) / pr[seg]
        out[seg] = (np.quantile(draws, 0.05), np.quantile(draws, 0.95))
    return pd.DataFrame(out, index=["low", "high"]).T


def loss_ratio_table(d, col, until=2024):
    """Table by segment: exposure, premiums, frequency, average cost, loss ratio, combined ratio (loss ratio + expenses)."""
    s = d["claims"][d["claims"]["acc_year"] <= until]
    e = d["ex"][d["ex"]["year"] <= until]
    t = e.groupby(col).agg(exposure=("exposure", "sum"), premiums=("earned_premium", "sum"))
    t["count"] = s.groupby(col).size()
    t["frequency"] = t["count"] / t["exposure"]
    t["avg_cost"] = s.groupby(col)["ultimate_cost"].sum() / t["count"]
    t["loss_ratio"] = s.groupby(col)["ultimate_cost"].sum() / t["premiums"]
    t["combined"] = t["loss_ratio"] + EXPENSES
    return t


# ----------------------------------------------------------------------------------------------- insurance: GLM
def policy_years(d, until=2024):
    """Policy-year table with the number of claims (for the frequency GLM)."""
    s, e, policies = d["claims"], d["ex"], d["policies"]
    n = s.groupby(["policy_id", "acc_year"]).size().rename("n_claims").reset_index().rename(columns={"acc_year": "year"})
    t = e.merge(policies[["policy_id", "driver_age", "power", "use", "bonus_malus"]], on="policy_id").merge(n, on=["policy_id", "year"], how="left").fillna({"n_claims": 0})
    t["n_claims"] = t["n_claims"].astype(int)
    return t[t["year"] <= until].reset_index(drop=True)


def frequency_glm(d):
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    t = policy_years(d)
    f = "n_claims ~ C(age_class, Treatment('40-59')) + C(zone, Treatment('A')) + C(power) + C(use, Treatment('Personal')) + np.log(bonus_malus)"
    return smf.glm(f, data=t, family=sm.families.Poisson(), offset=np.log(t["exposure"])).fit(), t


def severity_glm(d):
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    s = d["claims"]
    s = s[(s["acc_year"] <= 2024) & (s["type"] == "Property damage")].copy()
    s["rel_year"] = s["acc_year"] - 2021
    return smf.glm("incurred ~ C(zone, Treatment('A')) + C(age_class, Treatment('40-59')) + rel_year", data=s, family=sm.families.Gamma(sm.families.links.Log())).fit()


def relativities(mod, prefix, ref_label):
    """Multiplicative ratios (exp of the coefficients) and 95% interval for the levels of a factor."""
    ci = np.exp(mod.conf_int())
    out = {}
    for k in mod.params.index:
        if prefix in k:
            name = k.split("T.")[1].rstrip("]")
            out[name] = (np.exp(mod.params[k]), ci.loc[k, 0], ci.loc[k, 1])
    out[ref_label] = (1.0, 1.0, 1.0)
    return pd.DataFrame(out, index=["ratio", "low", "high"]).T


# ----------------------------------------------------------------------------------------------- credit
def _vintage(dates):
    return dates.dt.year.astype(str) + " H" + ((dates.dt.month - 1) // 6 + 1).astype(str)


def enriched_tracking(d):
    s = d["tracking"].merge(d["loans"][["loan_id", "segment", "sector", "region", "origination_date", "term_months", "amount", "origination_score"]], on="loan_id")
    s["bucket"] = pd.cut(s["days_past_due"], [-1, 0, 29, 59, 89, 10 ** 6], labels=BUCKETS)
    s["sector"] = s["sector"].fillna("Individuals")
    s["vintage"] = _vintage(s["origination_date"])
    return s.sort_values(["loan_id", "month"]).reset_index(drop=True)


def raw_defaults_by_vintage(d):
    """Share of the loans that have defaulted, by half-year of origination, IGNORING age (misleading: the recent ones have had less time)."""
    s = enriched_tracking(d)
    dd = s.groupby("loan_id")["days_past_due"].max().ge(90)
    p = d["loans"].set_index("loan_id")
    p["vintage"] = _vintage(p["origination_date"])
    return dd.groupby(p["vintage"]).mean()


def cohort_curves(d, max_age=24, min_at_risk=300, by="vintage"):
    """CUMULATIVE default rate by age for each half-year of origination: at each age, risk = defaults / loans observed at that age; cumulative = 1 - product(1 - risk).
    The curve stops when fewer than `min_at_risk` loans are still observed (right censoring)."""
    s = enriched_tracking(d)
    s["default"] = (s["days_past_due"] >= 90).astype(int)
    g = s.groupby([by, "age_months"]).agg(obs=("default", "size"), dfl=("default", "sum")).reset_index()
    g["h"] = g["dfl"] / g["obs"]
    g = g[(g["age_months"] <= max_age) & (g["obs"] >= min_at_risk)]
    g["cumulative"] = g.groupby(by)["h"].transform(lambda h: 1 - (1 - h).cumprod())
    return g.pivot(index="age_months", columns=by, values="cumulative")


def transition_matrix(d, col=None, val=None):
    """Monthly transition matrix between delinquency buckets (counts and row percentages), with an "Exit" column (repaid or matured).
    The last observation of each loan is left out when it is censored (December 2025)."""
    s = enriched_tracking(d)
    s["next"] = s.groupby("loan_id")["bucket"].shift(-1).astype("object")
    last = s.groupby("loan_id").tail(1).index
    left = s.loc[last, "days_past_due"].lt(90) & s.loc[last, "month"].lt(pd.Timestamp("2025-12-01"))
    s.loc[left[left].index, "next"] = "Exit"
    t = s.dropna(subset=["next"])
    if col is not None:
        t = t[t[col] == val]
    n = pd.crosstab(t["bucket"], t["next"])
    n = n[[c for c in BUCKETS + ["Exit"] if c in n.columns]]
    return n, n.div(n.sum(axis=1), axis=0)


def monthly_stock(d, default_months=12):
    """Performing balance by month (loans still tracked) and nonperforming loans (balance of the loans that defaulted in the last `default_months` months: a SIMPLIFYING
    ASSUMPTION, because tracking stops at default). Also returns fictional provisions and the coverage ratio."""
    s = enriched_tracking(d)
    s["prov"] = s["balance"] * s["bucket"].map(PROVISION_RATES).astype(float)
    performing = s[s["days_past_due"] < 90].groupby("month").agg(balance=("balance", "sum"), prov=("prov", "sum"), count=("balance", "size"))
    dfl = s[s["days_past_due"] >= 90].groupby("month")["balance"].sum().reindex(performing.index, fill_value=0)
    t = performing.copy()
    t["npl"] = dfl.rolling(default_months, min_periods=1).sum()
    t["prov_npl"] = t["npl"] * PROVISION_RATES["90+"]
    t["npl_ratio"] = t["npl"] / (t["balance"] + t["npl"])
    t["coverage"] = (t["prov"] + t["prov_npl"]) / t["npl"]
    return t


def hhi(shares):
    """Herfindahl-Hirschman index: sum of the squared shares (between 1/n and 1)."""
    p = np.asarray(shares, dtype=float)
    p = p / p.sum()
    return float((p ** 2).sum())


def concentration(d, month="2025-12-01", col="sector"):
    s = enriched_tracking(d)
    x = s[(s["month"] == pd.Timestamp(month)) & (s["days_past_due"] < 90)]
    e = x.groupby(col)["balance"].sum().sort_values(ascending=False)
    return e / e.sum()


def sector_risk(d, start="2024-01-01", split="2025-01-01"):
    """Annualized monthly default rate by sector, before and after `split` (number of defaults / number of loan-months x 12) and approximate Poisson interval."""
    s = enriched_tracking(d)
    s = s[(s["month"] >= pd.Timestamp(start)) & (s["age_months"] >= 1)]
    s["period"] = np.where(s["month"] < pd.Timestamp(split), "before", "after")
    g = s.groupby(["sector", "period"]).agg(loan_months=("balance", "size"), defaults=("days_past_due", lambda x: int((x >= 90).sum()))).reset_index()
    g["rate"] = 12 * g["defaults"] / g["loan_months"]
    g["se"] = 12 * np.sqrt(g["defaults"].clip(lower=1)) / g["loan_months"]
    return g


# ----------------------------------------------------------------------------------------------- early warnings
FEATURES = ["days_past_due", "incidents_3m", "overdraft_avg3", "overdraft_delta", "origination_score"]


def snapshots(d, horizon=6):
    """One row per loan and per month (loan not yet in default) with signals that can be COMPUTED AT TIME t (delays, incidents, overdraft) and the target
    "default within the next `horizon` months"; only the months whose horizon is fully observed (<= 2025-06) are kept."""
    s = d["tracking"].merge(d["truth_loans"], on="loan_id").merge(d["loans"][["loan_id", "origination_score"]], on="loan_id").sort_values(["loan_id", "month"]).reset_index(drop=True)
    g = s.groupby("loan_id")
    s["delay_max3"] = g["days_past_due"].transform(lambda x: x.rolling(3, min_periods=1).max())
    s["overdraft_avg3"] = g["overdraft_use"].transform(lambda x: x.rolling(3, min_periods=1).mean())
    s["overdraft_delta"] = s["overdraft_use"] - g["overdraft_use"].shift(3).fillna(s["overdraft_use"])
    left = s["default_age"] - s["age_months"]
    s["y"] = ((left >= 1) & (left <= horizon)).astype(int)
    s["months_left"] = left
    base = s[(s["days_past_due"] < 90) & (s["month"] <= pd.Timestamp("2025-06-01"))]
    return base.reset_index(drop=True)


def alert_model(d, horizon=6):
    """Training on 2023, test on 2024-01 to 2025-06 (split in TIME); score = logistic regression on standardized variables."""
    from sklearn.linear_model import LogisticRegression
    b = snapshots(d, horizon)
    tr = b[b["month"].between("2023-01-01", "2023-12-01")]
    te = b[b["month"].between("2024-01-01", "2025-06-01")].copy()
    mu, sd = tr[FEATURES].mean(), tr[FEATURES].std()
    m = LogisticRegression(max_iter=1000).fit((tr[FEATURES] - mu) / sd, tr["y"])
    te["score"] = m.predict_proba((te[FEATURES] - mu) / sd)[:, 1]
    return m, tr, te, pd.Series(m.coef_[0], index=FEATURES)


def evaluate_topk(te, ks=(25, 50, 100, 200, 400), score="score"):
    """Each month, the committee reviews the k loans with the highest scores: precision (share of true future defaults) and recall (share of the future defaults caught)."""
    out = []
    for k in ks:
        pr, rc = [], []
        for _, m in te.groupby("month"):
            top = m.nlargest(k, score)
            pr.append(top["y"].mean())
            rc.append(top["y"].sum() / max(m["y"].sum(), 1))
        out.append((k, np.mean(pr), np.mean(rc)))
    return pd.DataFrame(out, columns=["k", "precision", "recall"]).set_index("k")


def lead_time(te, k=100):
    """For the loans that default and were flagged within the horizon: number of months between the FIRST alert (loan in the month's top k) and the default."""
    te = te.copy()
    te["alert"] = te.groupby("month")["score"].rank(ascending=False, method="first") <= k
    a = te[te["alert"] & (te["y"] == 1)].groupby("loan_id")["months_left"].max()
    return a


# ----------------------------------------------------------------------------------------------- reporting
def insurer_kpis(d, year=2024):
    """The insurer's management indicators for one accident year (loss ratio on the ultimate cost estimated by chain ladder)."""
    f, r = compare_reserves(d)
    b = annual_summary(d).loc[year]
    ult = r.loc[year, "cl_ultimate"]
    return {"exposure": b["exposure"], "premiums": b["premiums"], "count": int(b["count"]), "frequency": b["frequency"], "avg_cost": ult / b["count"], "loss_ratio": ult / b["premiums"],
            "expenses": EXPENSES, "combined": ult / b["premiums"] + EXPENSES}


def bank_kpis(d, month="2025-06-01"):
    st = monthly_stock(d).loc[pd.Timestamp(month)]
    return {"balance": st["balance"], "count": int(st["count"]), "npl": st["npl"], "npl_ratio": st["npl_ratio"], "provisions": st["prov"] + st["prov_npl"], "coverage": st["coverage"]}


def write_data(D):
    """The insurer's FICTIONAL general ledger: booked premium by year (= earned premium of the management system, except in 2024, where a booking difference
    of 0.9% is explained by six adjustments dated January 2025), to learn reconciliation."""
    ex = pd.read_csv(os.path.join(D, "exposures.csv"))
    p = ex.groupby("year")["earned_premium"].sum().round(0)
    rng = np.random.default_rng(4401)
    gap = round(float(p.loc[2024]) * 0.009, 0)
    cuts = rng.dirichlet(np.ones(6)) * gap
    cuts = np.round(cuts, 0)
    cuts[-1] = gap - cuts[:-1].sum()
    adj = pd.DataFrame({"reference": [f"ADJ-{i + 1:03d}" for i in range(6)], "management_year": 2024, "accounting_date": "2025-01-" + pd.Series(rng.integers(2, 29, 6)).map("{:02d}".format),
                        "reason": ["premium adjustment", "late endorsement", "premium adjustment", "late endorsement", "premium adjustment", "late cancellation"], "amount": cuts})
    c = p.copy()
    c.loc[2024] = p.loc[2024] - gap
    pd.DataFrame({"year": c.index, "booked_premium": c.to_numpy()}).to_csv(os.path.join(D, "ch04-premium-ledger.csv"), index=False)
    adj.to_csv(os.path.join(D, "ch04-adjustments.csv"), index=False)


def reconcile(d, ledger, tolerance=0.001):
    """Compares the earned premium of the management system with the booked premium, by year; relative gap and verdict given the tolerance."""
    g = d["ex"].groupby("year")["earned_premium"].sum().round(0)
    t = pd.DataFrame({"management": g, "ledger": ledger.set_index("year")["booked_premium"]})
    t["gap"] = t["management"] - t["ledger"]
    t["rel_gap"] = t["gap"] / t["ledger"]
    t["verdict"] = np.where(t["rel_gap"].abs() <= tolerance, "within tolerance", "to explain")
    return t


# ----------------------------------------------------------------------------------------------- extras (transitions, signals, reports, checks)
def default_probability(n, horizons=(1, 3, 6, 12)):
    """Probability of being in default (90+) in `h` months, from each bucket: the transition matrix is raised to the power h, with "90+" and "Exit" made
    absorbing (a loan that has defaulted or left no longer moves)."""
    p = n.div(n.sum(axis=1), axis=0).reindex(columns=BUCKETS + ["Exit"]).fillna(0.0)
    # rows: 0, 1-29, 30-59, 60-89, 90+ (absorbing), Exit (absorbing)
    P = np.vstack([p.loc[["0", "1-29", "30-59", "60-89"]].to_numpy(), np.eye(6)[4], np.eye(6)[5]])
    out = {h: np.linalg.matrix_power(P, h)[:4, 4] for h in horizons}
    return pd.DataFrame(out, index=["0", "1-29", "30-59", "60-89"])


def signals_before_default(d, until=8):
    """Average value of the three signals, by number of months left before the default (0 = the month of the default), compared with the loans that never default."""
    s = d["tracking"].merge(d["truth_loans"], on="loan_id")
    s["months_left"] = s["default_age"] - s["age_months"]
    cols = ["days_past_due", "incidents_3m", "overdraft_use"]
    t = s[s["months_left"].between(0, until)].groupby("months_left")[cols].mean()
    t.loc["never"] = s.loc[s["default_age"].isna(), cols].mean()
    return t


def precision_by_quarter(te, k=100):
    """Top-k precision (average of the months), by test quarter: is the model trained in 2023 aging?"""
    out = {}
    for month, m in te.groupby("month"):
        out[month] = m.nlargest(k, "score")["y"].mean()
    s = pd.Series(out)
    return s.groupby(s.index.to_period("Q")).mean()


def insurer_report(d, year=2024):
    """The insurer's management report (generic mock-up, lines A01-A06)."""
    k = insurer_kpis(d, year)
    prem, cost = k["premiums"], k["loss_ratio"] * k["premiums"]
    expenses = EXPENSES * prem
    return pd.DataFrame({"line": ["A01", "A02", "A03", "A04", "A05", "A06"],
                         "label": ["Earned premium", "Estimated ultimate cost of claims", "Expenses", "Underwriting result", "Loss ratio", "Combined ratio"],
                         "value": [prem, cost, expenses, prem - cost - expenses, cost / prem, (cost + expenses) / prem]}).set_index("line")


def bank_report(d, month="2025-06-01"):
    """The bank's management report (generic mock-up, lines B01-B07)."""
    st = monthly_stock(d).loc[pd.Timestamp(month)]
    conc = hhi(concentration(d, month))
    return pd.DataFrame({"line": ["B01", "B02", "B03", "B04", "B05", "B06", "B07"],
                         "label": ["Performing balance", "Nonperforming loans", "Nonperforming loan ratio", "Provisions (fictional rates)", "Coverage ratio", "Concentration index (HHI)", "Number of performing loans"],
                         "value": [st["balance"], st["npl"], st["npl"] / (st["balance"] + st["npl"]), st["prov"] + st["prov_npl"],
                                   (st["prov"] + st["prov_npl"]) / st["npl"], conc, st["count"]]}).set_index("line")


def report_checks(ra, rb, tol=1e-6):
    """Arithmetic checks inside the reports: each row gives the name of the check and a boolean."""
    a, b = ra["value"], rb["value"]
    c = {
        "A04 = A01 - A02 - A03": abs(a["A04"] - (a["A01"] - a["A02"] - a["A03"])) < 1,
        "A05 = A02 / A01": abs(a["A05"] - a["A02"] / a["A01"]) < tol,
        "A06 = A05 + A03 / A01": abs(a["A06"] - (a["A05"] + a["A03"] / a["A01"])) < tol,
        "B03 = B02 / (B01 + B02)": abs(b["B03"] - b["B02"] / (b["B01"] + b["B02"])) < tol,
        "B05 = B04 / B02": abs(b["B05"] - b["B04"] / b["B02"]) < tol,
        "0 < HHI <= 1": 0 < b["B06"] <= 1,
    }
    return pd.Series(c, name="passed")


def show_report(e):
    """Formats a report (amounts in thousands of dollars, ratios in %, index with 3 decimals, whole count)."""
    pc, k3, whole = {"A05", "A06", "B03", "B05"}, {"B06"}, {"B07"}
    def f(c, v):
        if c in pc:
            return pct(v, 1)
        if c in k3:
            return fmt(v, 3)
        if c in whole:
            return fmt(v, 0)
        return thousands(v)
    return pd.DataFrame({"label": e["label"], "value": [f(c, v) for c, v in zip(e.index, e["value"])]})


# ----------------------------------------------------------------------------------------------- figures
def _pl():
    import matplotlib.pyplot as plt
    S.setup()
    plt.rcParams["axes.axisbelow"] = True
    return plt


def fig_triangle(d, name="ch04-triangle.png"):
    plt = _pl()
    _, cum = triangle(d)
    f, t = chain_ladder(cum)
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    v = cum.to_numpy() / 1e6
    im = ax.imshow(np.ma.masked_invalid(v), cmap=S.SEQ, aspect="auto")
    for i in range(v.shape[0]):
        for j in range(v.shape[1]):
            if np.isnan(v[i, j]):
                ax.text(j, i, "future", ha="center", va="center", color=S.MUTED, fontsize=8)
            else:
                ax.text(j, i, fmt(v[i, j], 2), ha="center", va="center", color="white" if v[i, j] > 2.2 else S.INK, fontsize=9)
    ax.set_xticks(range(cum.shape[1]), [f"delay {k}" for k in cum.columns])
    ax.set_yticks(range(cum.shape[0]), [str(a) for a in cum.index])
    ax.set_xlabel("years elapsed since the accident year")
    ax.set_ylabel("accident year")
    ax.grid(False)
    for s_ in ax.spines.values():
        s_.set_visible(False)
    ax.set_title("Cumulative payments ($ million): the lower right part is the future", loc="left")
    S.save(fig, name)


def fig_lr_year_class(d, name="ch04-loss-ratio-year-age.png"):
    plt = _pl()
    f, r = compare_reserves(d)
    pr = d["ex"].groupby("year")["earned_premium"].sum()
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.9), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axes[0]
    x = np.arange(len(r))
    ax.plot(x, 100 * r["case_incurred"] / pr, "o-", color=S.MUTED, label="case files (paid + reserves)")
    ax.plot(x, 100 * r["cl_ultimate"] / pr, "o-", color=S.BLUE, label="chain ladder")
    ax.plot(x, 100 * r["true_ultimate"] / pr, "s--", color=S.ORANGE, label="truth (unknown in practice)")
    ax.set_xticks(x, [str(a) for a in r.index])
    ax.set_ylabel("claims / earned premium (%)")
    ax.set_title("The loss ratio rises from 2021 to 2025", loc="left")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_ylim(50, 95)
    ax = axes[1]
    t = loss_ratio_table(d, "age_class").loc[["< 25", "25-39", "40-59", "60+"]]
    cols = [S.RED if v > 1 else S.BLUE for v in t["loss_ratio"]]
    ax.bar(range(4), 100 * t["loss_ratio"], color=cols, width=0.6)
    ax.axhline(100 - 100 * EXPENSES, color=S.INK2, lw=0.9, ls="--")
    ax.text(3.45, 100 - 100 * EXPENSES + 2, "underwriting break-even (loss ratio = 72%)", ha="right", fontsize=8, color=S.INK2)
    for i, v in enumerate(t["loss_ratio"]):
        ax.text(i, 100 * v + 2, pct(v, 0), ha="center", fontsize=9, color=S.INK)
    ax.set_xticks(range(4), ["under 25", "25-39", "40-59", "60+"])
    ax.set_xlabel("driver's age")
    ax.set_title("Drivers under 25 lose money", loc="left")
    ax.set_ylim(0, 120)
    S.save(fig, name)


def fig_zone_large(d, name="ch04-zone-large-claims.png"):
    plt = _pl()
    a, b = loss_ratio_by_segment(d, "zone"), loss_ratio_by_segment(d, "zone", cap=50000)
    ia, ib = loss_ratio_ci(d, "zone"), loss_ratio_ci(d, "zone", cap=50000)
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    x = np.arange(4)
    for off, v, ic, col, lab in [(-0.19, a, ia, S.ORANGE, "raw cost"), (0.19, b, ib, S.BLUE, "each claim capped at $50,000")]:
        ax.bar(x + off, 100 * v, 0.36, color=col, label=lab)
        ax.errorbar(x + off, 100 * v, yerr=[100 * (v - ic["low"]), 100 * (ic["high"] - v)], fmt="none", ecolor=S.INK2, lw=1, capsize=3)
        for i in range(4):
            ax.text(i + off + 0.05, 100 * ic["high"].iloc[i] + 1.5, f"{100 * v.iloc[i]:.0f}", ha="left", fontsize=8.5)
    ax.set_xticks(x, [f"zone {z}" for z in a.index])
    ax.set_ylabel("2021-2024 loss ratio (%), 90% interval")
    ax.set_ylim(0, 120)
    ax.legend(loc="upper right", fontsize=8.5)
    ax.set_title("A few large claims are enough to make a zone \"the worst\"", loc="left")
    S.save(fig, name)


def fig_glm(d, name="ch04-glm-age.png"):
    plt = _pl()
    mod, _ = frequency_glm(d)
    r = relativities(mod, "age_class", "40-59").loc[["40-59", "60+", "25-39", "< 25"]]
    rated = pd.Series({"40-59": 1.0, "60+": 0.95 / 0.8, "25-39": 1.0 / 0.8, "< 25": 1.6 / 0.8})
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    y = np.arange(len(r))
    ax.errorbar(r["ratio"], y + 0.12, xerr=[r["ratio"] - r["low"], r["high"] - r["ratio"]], fmt="o", color=S.BLUE, capsize=3, label="estimated frequency (GLM, 95% CI)")
    ax.plot(rated.loc[r.index], y - 0.12, "D", color=S.ORANGE, label="price difference in the rating plan")
    ax.set_yticks(y, ["40-59", "60+", "25-39", "under 25"])
    ax.axvline(1, color=S.AXIS, lw=0.8)
    ax.set_xlabel("ratio to the 40-59 age band (all else being equal)")
    ax.legend(loc="lower right", fontsize=8.5)
    ax.set_title("Drivers under 25: nearly 3 times the risk of the 40-59 band, but only 2 times the price", loc="left", fontsize=9.5)
    S.save(fig, name)


def fig_cohorts(d, name="ch04-cohorts.png"):
    plt = _pl()
    raw = raw_defaults_by_vintage(d)
    c = cohort_curves(d)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.9), gridspec_kw={"width_ratios": [0.8, 1.2]})
    ax = axes[0]
    ax.bar(range(len(raw)), 100 * raw, color=S.MUTED)
    ax.set_xticks(range(len(raw)), [m.replace(" ", "\n") for m in raw.index], fontsize=8)
    ax.set_ylabel("loans that have defaulted (%)")
    ax.set_title("Raw rate: the recent ones look healthy", loc="left")
    ax = axes[1]
    pal = {"2022 H1": "#cde2fb", "2022 H2": "#86b6ef", "2023 H1": "#3987e5", "2023 H2": "#256abf", "2024 H1": S.RED, "2024 H2": S.ORANGE, "2025 H1": S.AQUA}
    for m in c.columns:
        s_ = c[m].dropna()
        ax.plot(s_.index, 100 * s_, color=pal.get(m, S.MUTED), lw=2.6 if m == "2024 H1" else 1.6, label=m)
    ax.set_xlabel("age of the loan (months)")
    ax.set_ylabel("cumulative default (%)")
    ax.set_title("At equal age: the 2024 H1 vintage stands out", loc="left")
    ax.legend(ncol=2, fontsize=8, loc="upper left")
    S.save(fig, name)


def fig_transitions(d, name="ch04-transitions.png"):
    plt = _pl()
    n, p = transition_matrix(d)
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    ax.imshow(p.to_numpy(), cmap=S.SEQ, vmin=0, vmax=1, aspect="auto")
    for i in range(p.shape[0]):
        for j in range(p.shape[1]):
            v = p.iloc[i, j]
            ax.text(j, i, "" if v == 0 else f"{100 * v:.1f}%", ha="center", va="center", color="white" if v > 0.5 else S.INK, fontsize=8.5)
    ax.set_xticks(range(p.shape[1]), p.columns)
    ax.set_yticks(range(p.shape[0]), [f"{b}\n(n = {fmt(n.loc[b].sum(), 0)})" for b in p.index], fontsize=8)
    ax.set_xlabel("delinquency bucket next month (days past due)")
    ax.set_ylabel("bucket this month")
    ax.grid(False)
    for s_ in ax.spines.values():
        s_.set_visible(False)
    ax.set_title("Loans 30 to 59 days past due roll to 60-89 days 2 times out of 5", loc="left", fontsize=9.5)
    S.save(fig, name)


def fig_sectors(d, name="ch04-sectors.png"):
    plt = _pl()
    g = sector_risk(d)
    sect = ["Commerce", "Restaurants", "Building", "Services", "Industry", "Individuals"]
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.9), gridspec_kw={"width_ratios": [1.3, 1], "wspace": 0.32})
    ax = axes[0]
    y = np.arange(len(sect))
    for off, per, col, lab in [(0.18, "before", S.MUTED, "2024"), (-0.18, "after", S.RED, "2025")]:
        x = g[g["period"] == per].set_index("sector").loc[sect]
        ax.barh(y + off, 100 * x["rate"], 0.34, xerr=196 * x["se"], color=col, label=lab, error_kw=dict(lw=1, capsize=2, ecolor=S.INK2))
    ax.set_yticks(y, sect)
    ax.invert_yaxis()
    ax.set_xlabel("defaults per year per 100 loans (95% CI)")
    ax.legend(loc="lower right", fontsize=8.5)
    ax.set_title("Commerce and Restaurants deteriorate in 2025", loc="left")
    ax = axes[1]
    c = concentration(d, "2025-06-01")
    ax.barh(range(len(c)), 100 * c, color=S.BLUE)
    for i, v in enumerate(c):
        ax.text(100 * v + 1, i, pct(v, 0), va="center", fontsize=8.5)
    ax.set_yticks(range(len(c)), c.index)
    ax.invert_yaxis()
    ax.set_xlabel("share of the performing balance on June 30, 2025 (%)")
    ax.set_xlim(0, 70)
    ax.set_title(f"Concentration (HHI = {hhi(c):.2f})", loc="left")
    S.save(fig, name)


def fig_alerts(d, name="ch04-alerts.png"):
    plt = _pl()
    m, tr, te, coef = alert_model(d)
    ks = (10, 25, 50, 100, 150, 200, 300, 400)
    ev = evaluate_topk(te, ks)
    r = te[te["days_past_due"] >= 30]
    prec_r, rec_r = r["y"].mean(), r["y"].sum() / te["y"].sum()
    n_months = te["month"].nunique()
    a = lead_time(te, 100)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.9))
    ax = axes[0]
    ax.plot(ev.index, 100 * ev["precision"], "o-", color=S.BLUE, label="precision (among the k reviewed)")
    ax.plot(ev.index, 100 * ev["recall"], "s-", color=S.ORANGE, label="recall (among the future defaults)")
    ax.plot([len(r) / n_months], [100 * prec_r], "D", color=S.RED, label=f"30-day rule: precision {100 * prec_r:.0f}%")
    ax.plot([len(r) / n_months], [100 * rec_r], "D", color=S.RED, mfc="white", label=f"30-day rule: recall {100 * rec_r:.0f}%")
    ax.axhline(100 * (1 - 0.288), color=S.MUTED, lw=0.8, ls=":")
    ax.text(398, 100 * (1 - 0.288) + 1.5, "recall ceiling:\n29% of defaults are sudden", ha="right", fontsize=7.5, color=S.MUTED)
    ax.set_xlabel("number of loans reviewed each month (k)")
    ax.set_ylabel("%")
    ax.set_ylim(0, 105)
    ax.legend(loc="lower right", fontsize=7.5)
    ax.set_title("Precision and recall by committee workload", loc="left")
    ax = axes[1]
    ax.hist(a, bins=np.arange(0.5, 7.5, 1), color=S.BLUE, rwidth=0.85)
    ax.set_xlabel("months between the first alert and the default")
    ax.set_ylabel("loans")
    ax.set_title(f"Lead time (median {int(a.median())} months)", loc="left")
    S.save(fig, name)


def _box(ax, x, y, w, h, text, fc="#eef4fc", ec=S.BLUE, fs=9):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=S.INK)


def fig_flow(name="ch04-reporting-flow.png"):
    plt = _pl()
    fig, ax = plt.subplots(figsize=(10.2, 3.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.grid(False)
    bl = [(0.1, "Source systems\n(management,\naccounting)"), (2.0, "Extraction\nand input\nchecks"), (3.9, "Versioned\ncalculations\n(definitions)"), (5.8, "Reconciliation\nwith accounting\n+ four-eyes review"), (7.7, "Publication\n(report,\ndashboard)")]
    for x, t in bl:
        _box(ax, x, 1.5, 1.7, 1.3, t)
    for i in range(4):
        ax.annotate("", (bl[i + 1][0], 2.15), (bl[i][0] + 1.7, 2.15), arrowprops=dict(arrowstyle="->", color=S.INK2, lw=1.3))
    _box(ax, 2.0, 0.1, 5.6, 0.8, "Run log: code version, date of the data,\nresults of the checks, who approved", fc="#fdf0ea", ec=S.ORANGE, fs=8.5)
    for x in (2.85, 4.75, 6.65):
        ax.annotate("", (x, 0.92), (x, 1.5), arrowprops=dict(arrowstyle="->", color=S.ORANGE, lw=1))
    ax.text(0.1, 3.15, "Management or regulatory reporting: the chain is the same, only the definitions and the deadlines change", fontsize=9.5, color=S.INK)
    S.save(fig, name)


def fig_report(d, name="ch04-report-mockup.png"):
    plt = _pl()
    k = insurer_kpis(d, 2024)
    p = k["premiums"]
    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    ax.axis("off")
    ax.grid(False)
    usd = lambda v: thousands(v).replace("$", r"\$")
    rows = [["A01", "Earned premium", usd(p)], ["A02", "Estimated ultimate cost of claims", usd(k["loss_ratio"] * p)],
            ["A03", "Expenses (28% of premium)", usd(EXPENSES * p)], ["A04", "Underwriting result (A01 - A02 - A03)", usd((1 - k["loss_ratio"] - EXPENSES) * p)],
            ["A05", "Loss ratio (A02 / A01)", pct(k["loss_ratio"], 1)], ["A06", "Combined ratio ((A02 + A03) / A01)", pct(k["combined"], 1)]]
    t = ax.table(cellText=rows, colLabels=["Line", "Label (fictional mock-up)", "Amount"], colWidths=[0.12, 0.6, 0.22], loc="center", cellLoc="left")
    t.auto_set_font_size(False)
    t.set_fontsize(9.5)
    t.scale(1, 1.75)
    for (i, j), c in t.get_celld().items():
        c.set_edgecolor(S.AXIS)
        if i == 0:
            c.set_facecolor("#e8eef8")
            c.set_text_props(weight="bold")
        elif j == 2:
            c._loc = "right"
    ax.set_title("Management report (generic mock-up, year 2024): each line has a number, a definition, and a check", loc="left", fontsize=9.5)
    S.save(fig, name)


if __name__ == "__main__":
    D = os.environ.get("DATA") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    write_data(D)
    print("written: ch04-premium-ledger.csv, ch04-adjustments.csv")
