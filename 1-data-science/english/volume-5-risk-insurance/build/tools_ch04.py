"""Tools for chapter 4 (regulatory frameworks): IRB formulas, SCR aggregation, sharing of the Takaful surplus, AML features.

Shared by the hidden blocks of the book (sections/04-*.md) and by the workbook (workbook/04-exercises.md).
Everything is deliberately short and readable: these are **teaching illustrations** of the formulas, not regulatory engines.
"""
import os

import numpy as np
import pandas as pd
from scipy.stats import norm

DATA = os.environ.get("DATA", "data")
CASH_THRESHOLD = 10000.0          # example threshold (illustrative) for cash deposits


def load(name):
    return pd.read_csv(os.path.join(DATA, name))


# ----------------------------------------------------------------------------------- Basel: IRB formula
def rho_other_retail(pd_):
    """Asset correlation for "other retail exposures" (textbook formula: 3% to 16% depending on the PD)."""
    w = (1 - np.exp(-35 * pd_)) / (1 - np.exp(-35))
    return 0.03 * w + 0.16 * (1 - w)


def rho_corporate(pd_):
    """Asset correlation for "corporates" (12% to 24% depending on the PD)."""
    w = (1 - np.exp(-50 * pd_)) / (1 - np.exp(-50))
    return 0.12 * w + 0.24 * (1 - w)


def k_vasicek(pd_, lgd, rho, q=0.999):
    """Capital per unit of exposure: loss at quantile q (one-factor model) minus expected loss."""
    pd_ = np.asarray(pd_, float)
    cond_pd = norm.cdf((norm.ppf(pd_) + np.sqrt(rho) * norm.ppf(q)) / np.sqrt(1 - rho))
    return lgd * (cond_pd - pd_)


def k_retail(pd_, lgd, pd_floor=0.0003):
    """Retail, "other exposures": the correlation depends on the PD, no maturity adjustment."""
    p = np.maximum(np.asarray(pd_, float), pd_floor)
    return k_vasicek(p, lgd, rho_other_retail(p))


def k_corporate(pd_, lgd, maturity=2.5, pd_floor=0.0003):
    """Corporates: same structure + maturity adjustment (b depends on the PD)."""
    p = np.maximum(np.asarray(pd_, float), pd_floor)
    b = (0.11852 - 0.05478 * np.log(p)) ** 2
    return k_vasicek(p, lgd, rho_corporate(p)) * (1 + (maturity - 2.5) * b) / (1 - 1.5 * b)


def vasicek_portfolio_loss(pd_, rho, n_loans, n_scenarios, seed=0):
    """Loss rate (LGD=1) of a homogeneous portfolio: one systematic factor Z, conditionally binomial defaults."""
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(n_scenarios)
    cond_pd = norm.cdf((norm.ppf(pd_) - np.sqrt(rho) * z) / np.sqrt(1 - rho))
    return rng.binomial(n_loans, cond_pd) / n_loans


# ----------------------------------------------------------------------------------- Solvency: aggregation
def aggregate(charges, corr):
    """Basic SCR = square root of the quadratic form c' R c (diversification between modules)."""
    c = np.asarray(charges, float)
    return float(np.sqrt(c @ np.asarray(corr, float) @ c))


# ----------------------------------------------------------------------------------- Takaful: sharing the surplus
def takaful_year(f, model, debt=0.0, wakala=0.20, mudaraba_share=0.30, participants_share=0.70):
    """One year of the participants' fund (contributions, claims, investment return, opening reserve, actual management fees).

    model: 'wakala' (the operator receives a % of the contributions and bears its own expenses),
           'mudaraba' (it receives a share of the investment profit, nothing else),
           'hybrid' (agency fee + share of the investment profit).
    A deficit is covered by an interest-free loan from the operator (qard hasan), repaid out of later surpluses;
    a share of the remaining surplus is distributed to the participants, the rest goes to the reserve.
    """
    contrib, claims, ret, res = f["contributions"], f["claims"], f["investment_return"], f["opening_reserve"]
    investment = max(res, 0.0) * ret
    fee = wakala * contrib if model in ("wakala", "hybrid") else 0.0
    op_share = mudaraba_share * investment if model in ("mudaraba", "hybrid") else 0.0
    surplus = contrib - claims - fee + investment - op_share
    before = res + surplus
    new_qard = max(-before, 0.0)                       # the reserve cannot be negative: the operator lends the difference
    repaid = min(max(surplus, 0.0), debt)              # a surplus first repays the loan
    distributable = max(surplus, 0.0) - repaid
    distributed = participants_share * distributable
    closing_reserve = max(before, 0.0) - repaid - distributed
    return {"agency_fee": fee, "investment_income": investment, "operator_investment_share": op_share, "surplus": surplus,
            "new_qard": new_qard, "repayment": repaid, "distributed": distributed, "closing_reserve": closing_reserve,
            "closing_debt": debt + new_qard - repaid,
            "operator_result": fee + op_share - f["management_fees"]}


def simulate_fund(df, model, **kw):
    """Run the years of a fund in order: the opening reserve and debt come from the previous year."""
    res, debt, rows = 0.0, 0.0, []
    for _, f in df.sort_values("year").iterrows():
        g = f.copy()
        g["opening_reserve"] = res
        r = takaful_year(g, model, debt=debt, **kw)
        res, debt = r["closing_reserve"], r["closing_debt"]
        rows.append({"year": int(f["year"]), **r})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------- AML: features per account
def account_features(tx, accounts):
    """One row per account: volumes, cash deposits just under the threshold, bursts of incoming transfers, flows to risk countries."""
    t = tx.copy()
    t["date"] = pd.to_datetime(t["date"])
    t["day"] = (t["date"] - t["date"].min()).dt.days
    t["credit"] = (t["direction"] == "credit")
    g = t.groupby("account_id")
    F = pd.DataFrame({"n_tx": g.size(), "total_amount": g["amount"].sum()})
    cash_c = t[(t["type"] == "cash") & t["credit"]]
    below = cash_c[(cash_c["amount"] >= 0.9 * CASH_THRESHOLD) & (cash_c["amount"] < CASH_THRESHOLD)]
    F["n_deposits_below"] = below.groupby("account_id").size()
    # largest number of deposits below the threshold in a sliding 14-day window
    F["max_deposits_below_14d"] = below.groupby("account_id")["day"].apply(lambda s: max_window(np.sort(s.values), 14))
    tin = t[(t["type"] == "transfer") & t["credit"]]
    F["max_transfers_in_3d"] = tin.groupby("account_id")["day"].apply(lambda s: max_window(np.sort(s.values), 3))
    risk = t[t["counterparty_country"].isin(["Country P11", "Country P12"]) & (t["direction"] == "debit")]
    F["n_out_risk_country"] = risk.groupby("account_id").size()
    F["amount_risk_country"] = risk.groupby("account_id")["amount"].sum()
    F = F.fillna(0.0)
    incoming = t[t["credit"]].groupby("account_id")["amount"].sum().reindex(F.index).fillna(0.0)
    F["risk_outflow_share"] = np.where(incoming > 0, F["amount_risk_country"] / incoming.replace(0, np.nan), 0.0)
    F["risk_outflow_share"] = F["risk_outflow_share"].fillna(0.0).clip(0, 5)
    F = F.reset_index().merge(accounts[["account_id", "profile"]], on="account_id", how="right").fillna(0.0)
    return F


def max_window(days, width):
    """largest number of (sorted) dates that fit in a window of `width` days"""
    if len(days) == 0:
        return 0
    j, best = 0, 0
    for i in range(len(days)):
        while days[i] - days[j] > width:
            j += 1
        best = max(best, i - j + 1)
    return best
