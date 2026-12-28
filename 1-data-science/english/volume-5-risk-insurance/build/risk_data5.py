#!/usr/bin/env python3
"""SIMULATED data for Volume V, "Risk and Insurance" (fixed seeds; everything is fictional).

Universe: a fictional **lender** and a fictional **mutual insurer** (no name, no country); amounts in $,
zones "Zone A ... Zone F", countries "Country P1 ... P12". No real data, except `credit_default.csv` (UCI, CC0), copied from Volume III.

Usage: python build/risk_data5.py   -> writes the CSV files into data/ (about 10 s). The functions return DataFrames (default seed).

PROGRAMMED TRUTH (to be revealed in the chapters when it is instructive)
========================================================================
consumer_loans.csv  (40,000 loans at origination, 12-month default rate about 6%)
    logit(PD) = c + 1.3*[0.0012*(age-47)^2 - 0.12*min(job_tenure,10) + 1.5*dti + 3*max(0,dti-0.5) + 0.55*incidents
                + 0.35*[lease] + 0.5*[free] + 0.25*[purpose=personal] - 0.10*[purpose=renovation] + 0.012*term
                - 0.5*(ln income - ln 32,000) - 0.04*min(relationship_years,15)]        (c calibrated for 6%)
    NONLINEAR effects (U-shaped age, kinked dti): a binned scorecard recovers them, a linear logistic regression does not.
    INFORMATIVE missing values: `job_tenure` is missing more often when the risk is high (about 8%); `annual_income` about 5%.
recoveries.csv  (6,000 defaulted loans; realized LGD): LGD ~ Beta(mu*k,(1-mu)*k), k=2.2, mu = sigmoid(-0.2+1.0*[no security]-0.7*[personal guarantee]-0.2*[pledge]
    +0.25*[purpose=personal]); with probability 0.12 the loss is zero (full recovery). Mean about 0.46.
revolving_defaults.csv (8,000 defaulted revolving credit lines): true CCF ~ Beta(2,3) shifted according to utilization (mean about 0.4, higher when
    the line was little used); EAD = drawn_12m_before + CCF*(limit - drawn_12m_before).
ifrs9_portfolio.csv (20,000 loans): lognormal origination_pd (median 2%), current_pd = origination_pd*exp(N(0.15; 0.6)); days past due (0 for 91%, 1-29: 3%,
    30-89: 3.6%, >= 90: 2.4%); estimated LGD 20-60%; effective interest rate 3-8%. The IFRS 9 "stages" are for the reader to compute.
ratings_panel.csv (5,000 borrowers, 10 years, 7 ratings + default=8, 0 = left the portfolio): annual transition matrix `true_matrix()` (7x8) distorted
    each year by a macro factor z_t: downgrades are multiplied by exp(0.6*z_t) (recession in years 5 and 6). Withdrawals: 4% a year.
macro_default_rates.csv (80 quarters): default rate = sigmoid(-3.6 - 0.30*growth_z + 0.20*unemployment_z - 0.12*housing_z + noise); recession in quarters 49-55.
auto_policies.csv (100,000 policy-year rows 2022-2024): mean annual frequency about 6.5%; log lambda = c + 0.55*[age<25] + 0.15*[age>70] + 0.04*power + zone effect
    (A -0.20, B -0.10, C 0, D 0.08, E 0.18, F 0.30) + 0.006*(bonus_malus-100) + 0.10*[professional use] - 0.15*[hybrid/electric] - 0.02*min(vehicle_age,10);
    unobserved heterogeneity: Gamma factor with variance 0.4 (hence overdispersion, negative binomial); number of claims ~ Poisson(exposure*lambda*factor).
auto_claims.csv: property (90%) ~ Gamma(shape 2.5) with mean 1,900*exp(0.05*power + zone effect/2); bodily (10%) ~ lognormal(9.0; 1.6),
    of which 8% are replaced by a Pareto tail (alpha 1.8) above $100,000; inflation of 4% a year (accident year).
triangle_liability.csv / triangle_property.csv / triangle_shock.csv (10 accident years 2015-2024, valued at the end of 2024): incremental payments = overdispersed
    Poisson (phi = $20,000; mean = premium*loss ratio*payment pattern); long-tailed liability (pattern over 13 delays), short-tailed property (6 delays);
    claims inflation of 2% a year in liability; `triangle_shock.csv` adds a +12% shock on the whole 2022 diagonal (it breaks the chain ladder assumption).
    The `triangle_*_truth.csv` files give the actual FUTURE payments (full square): reserves can be judged afterwards.
health_members.csv (about 40,000 member-year rows 2022-2024): costs by item; a chronic condition multiplies consultations by 2.5 and hospital stays by 5;
    level of cover: adverse selection (the sickest take "premium") and moral hazard (+15% / +35% consumption).
market_returns.csv (4,000 business days from 2010-01-04, 5 assets): GARCH(1,1) with t(5) innovations; two Markov regimes (calm/stress): under stress, volatility x2
    and correlations between equities and real estate of about 0.85 (about 0.45 in calm); `market_truth.csv` gives the true regime.
yield_curve.csv (120 months, 9 maturities): Nelson-Siegel whose level, slope and curvature follow AR(1) processes; rate-hike cycle in months 60-90.
operational_losses.csv (10 years, about 1,800 events): Poisson frequency (150 a year, +4% a year); severity = lognormal(7.8; 1.3) + generalized Pareto tail (xi=0.7) for 3% of events.
large_claims.csv (15 years, about 2,900 fire claims): lognormal(10.2; 1.5) + GPD tail (xi=0.55) above $500,000 for 4%; `annual_cat.csv` (40 years): 55% of years
    without an event, otherwise Pareto (xi=0.9, minimum $2M).
population_mortality.csv (sex x age 0-99 x years 1980-2019): exact Lee-Carter: ln m(x,t) = a_x + b_x*k_t, b_x proportional to exp(-((x-35)/40)^2)+0.2 (sum 1), k_t random walk with drift -1.2
    (standard deviation 1.0), shock of +4 in 2018; truth in `mortality_truth.csv`. life_portfolio.csv (20,000 contracts, window 2015-2019): insured mortality = 0.75 x population.
aml_transactions.csv (about 110,000 transactions, 3,000 accounts, 2024): 2% suspicious accounts: structuring (cash deposits of $9,000 to $9,900 around the $10,000 threshold),
    transit (>= 10 small incoming transfers, then about 95% sent on to Country P11/P12 within 48 h), circular transfers among 4 accounts, flows to high-risk countries;
    + legitimate businesses with large cash deposits (hard false positives). Labels: `aml_truth.csv`.
takaful_funds.csv (3 funds x 15 years): contributions, claims (ratio 72 / 80 / 76%, 8% noise), fees, investment return (1-7%), opening reserve.
"""
import os
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")


def _sig(x):
    return 1.0 / (1.0 + np.exp(-x))


def _calibrate(f, target, lo=-12.0, hi=6.0):
    """finds c such that mean(f(c)) = target (bisection)"""
    for _ in range(60):
        mid = (lo + hi) / 2
        if f(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ----------------------------------------------------------------------------------------------- credit
def consumer_loans(n=40000, seed=5101):
    rng = np.random.default_rng(seed)
    age = np.clip(rng.normal(42, 12, n), 21, 75).round().astype(int)
    income = np.exp(rng.normal(np.log(32000), 0.45, n)).round(-1)
    job = np.minimum(rng.gamma(2.0, 4.0, n), age - 18).round(1)
    housing = rng.choice(["lease", "own", "free"], n, p=[0.42, 0.38, 0.20])
    purpose = rng.choice(["auto", "renovation", "personal"], n, p=[0.40, 0.25, 0.35])
    amount = np.clip(np.exp(rng.normal(9.0, 0.6, n)), 1000, 50000).round(-2)
    term = rng.choice([12, 24, 36, 48, 60, 72], n, p=[0.08, 0.2, 0.3, 0.2, 0.14, 0.08])
    term = np.where(amount > 20000, np.maximum(term, 36), term)
    mens_ratio = (amount / term) / (income / 12)
    dti = np.clip(rng.beta(2, 6, n) * 0.7 + mens_ratio, 0.02, 1.2).round(3)
    incidents = rng.poisson(0.25 * (1 + (dti > 0.45)))
    relationship = np.clip(rng.exponential(4.0, n), 0, 30).round(1)
    lin = (0.0012 * (age - 47) ** 2 - 0.12 * np.minimum(job, 10) + 1.5 * dti + 3 * np.maximum(0, dti - 0.5)
           + 0.55 * incidents + 0.35 * (housing == "lease") + 0.5 * (housing == "free")
           + 0.25 * (purpose == "personal") - 0.10 * (purpose == "renovation") + 0.012 * term
           - 0.5 * (np.log(income) - np.log(32000)) - 0.04 * np.minimum(relationship, 15))
    lin = 1.3 * lin                                             # slightly clearer signal (expected AUC about 0.75)
    c = _calibrate(lambda c: _sig(c + lin).mean(), 0.06)
    true_pd = _sig(c + lin)
    default = (rng.random(n) < true_pd).astype(int)
    df = pd.DataFrame({"loan_id": np.arange(1, n + 1), "age": age, "annual_income": income, "job_tenure": job,
                       "housing": housing, "purpose": purpose, "amount": amount, "term_months": term,
                       "debt_ratio": dti, "incidents_12m": incidents, "relationship_years": relationship})
    # informative missing values
    p_emp = np.clip(0.04 + 0.5 * true_pd, 0, 0.5)
    df.loc[rng.random(n) < p_emp, "job_tenure"] = np.nan
    df.loc[rng.random(n) < 0.05, "annual_income"] = np.nan
    df["default_12m"] = default
    return df


def recoveries(n=6000, seed=5102):
    rng = np.random.default_rng(seed)
    security = rng.choice(["none", "personal_guarantee", "pledge"], n, p=[0.50, 0.30, 0.20])
    purpose = rng.choice(["auto", "renovation", "personal"], n, p=[0.40, 0.25, 0.35])
    ead = np.clip(np.exp(rng.normal(8.9, 0.6, n)), 800, 45000).round(-1)
    month = rng.integers(6, 60, n)
    mu = _sig(-0.2 + 1.0 * (security == "none") - 0.7 * (security == "personal_guarantee") - 0.2 * (security == "pledge")
              + 0.25 * (purpose == "personal"))
    k = 2.2
    lgd = rng.beta(mu * k, (1 - mu) * k)
    lgd = np.where(rng.random(n) < 0.12, 0.0, lgd).round(4)
    delay = np.clip(rng.gamma(3.0, 6.0, n) + 6 * (security == "pledge"), 1, 60).round().astype(int)
    return pd.DataFrame({"loan_id": np.arange(1, n + 1), "security": security, "purpose": purpose, "ead": ead,
                         "months_since_origination": month, "recovery_months": delay, "realized_lgd": lgd})


def revolving_defaults(n=8000, seed=5103):
    rng = np.random.default_rng(seed)
    limit = np.clip(np.exp(rng.normal(8.3, 0.5, n)), 500, 20000).round(-2)
    util = rng.beta(2, 3, n)
    drawn = (util * limit).round(0)
    ccf = np.clip(rng.beta(2, 3, n) + 0.35 * (0.4 - util), 0, 1)
    ead = drawn + ccf * (limit - drawn)
    ccf_obs = np.where(limit - drawn > 1, (ead - drawn) / np.maximum(limit - drawn, 1), np.nan)
    return pd.DataFrame({"line_id": np.arange(1, n + 1), "limit": limit, "drawn_12m_before": drawn,
                         "ead": ead.round(0), "observed_ccf": ccf_obs.round(4)})


def ifrs9_portfolio(n=20000, seed=5104):
    rng = np.random.default_rng(seed)
    ead = np.clip(np.exp(rng.normal(9.3, 0.8, n)), 1000, 200000).round(-1)
    pd0 = np.clip(np.exp(rng.normal(np.log(0.02), 0.7, n)), 0.002, 0.35)
    pd1 = np.clip(pd0 * np.exp(rng.normal(0.15, 0.6, n)), 0.002, 0.95)
    u = rng.random(n)
    past_due = np.zeros(n, dtype=int)
    m1 = (u > 0.91) & (u <= 0.94)
    m2 = (u > 0.94) & (u <= 0.976)
    m3 = u > 0.976
    past_due[m1] = rng.integers(1, 30, m1.sum())
    past_due[m2] = rng.integers(30, 90, m2.sum())
    past_due[m3] = rng.integers(90, 400, m3.sum())
    maturity = np.round(rng.uniform(0.5, 7.0, n), 1)
    lgd = np.round(rng.uniform(0.2, 0.6, n), 3)
    rate = np.round(rng.uniform(0.03, 0.08, n), 4)
    forborne = (rng.random(n) < 0.02 + 0.05 * (past_due > 0)).astype(int)
    return pd.DataFrame({"loan_id": np.arange(1, n + 1), "ead": ead, "origination_pd": pd0.round(5), "current_pd": pd1.round(5),
                         "days_past_due": past_due, "residual_maturity": maturity, "estimated_lgd": lgd, "effective_rate": rate,
                         "restructured": forborne})


def true_matrix():
    """True annual transition matrix (7 ratings + default); row = starting rating (1 = best), column 8 = default. Rows sum to 1."""
    P = np.array([
        [0.915, 0.070, 0.010, 0.003, 0.001, 0.000, 0.000, 0.001],
        [0.040, 0.880, 0.060, 0.012, 0.004, 0.002, 0.001, 0.001],
        [0.005, 0.060, 0.860, 0.055, 0.012, 0.004, 0.002, 0.002],
        [0.002, 0.010, 0.070, 0.830, 0.062, 0.015, 0.006, 0.005],
        [0.001, 0.003, 0.012, 0.075, 0.800, 0.070, 0.022, 0.017],
        [0.000, 0.002, 0.004, 0.015, 0.080, 0.760, 0.080, 0.059],
        [0.000, 0.000, 0.002, 0.005, 0.020, 0.090, 0.600, 0.283]])
    return P / P.sum(axis=1, keepdims=True)


def ratings_panel(n=5000, years=10, seed=5105):
    rng = np.random.default_rng(seed)
    P = true_matrix()
    z = np.array([-0.3, -0.5, -0.3, 0.0, 0.4, 1.4, 1.3, 0.2, -0.4, -0.5])[:years]
    init = np.array([0.05, 0.15, 0.28, 0.30, 0.14, 0.06, 0.02])
    rating = rng.choice(np.arange(1, 8), n, p=init)
    active = np.ones(n, bool)
    frames = []
    for t in range(years):
        end = np.zeros(n, int)
        idx = np.where(active)[0]
        for i_rating in range(1, 8):
            m = idx[rating[idx] == i_rating]
            if len(m) == 0:
                continue
            p = P[i_rating - 1].copy()
            # downgrades (columns > i_rating) are amplified by the macro factor
            for j in range(i_rating, 8):
                p[j] *= np.exp(0.6 * z[t])
            for j in range(0, i_rating - 1):
                p[j] *= np.exp(-0.3 * z[t])
            p = p / p.sum()
            end[m] = rng.choice(np.arange(1, 9), len(m), p=p)
        left = active & (end < 8) & (rng.random(n) < 0.04)
        end_obs = np.where(left, 0, end)
        frames.append(pd.DataFrame({"borrower_id": idx + 1, "year": t, "start_rating": rating[idx],
                                    "end_rating": end_obs[idx]}))
        active = active & (end_obs != 0) & (end != 8)
        rating = np.where(end > 0, end, rating)
        rating = np.where(rating > 7, 7, rating)
    return pd.concat(frames, ignore_index=True)


def macro_default_rates(seed=5106, T=80):
    rng = np.random.default_rng(seed)
    g = np.zeros(T)
    for t in range(1, T):
        g[t] = 0.6 * g[t - 1] + rng.normal(0, 0.5)
    g[48:55] += np.array([-0.6, -1.5, -2.1, -1.8, -1.2, -0.6, -0.1])
    unemp = np.zeros(T)
    for t in range(1, T):
        unemp[t] = 0.85 * unemp[t - 1] - 0.25 * g[t] + rng.normal(0, 0.15)
    housing = np.zeros(T)
    for t in range(1, T):
        housing[t] = 0.7 * housing[t - 1] + 0.3 * g[t - 1] + rng.normal(0, 0.5)
    housing[50:58] -= np.array([0.5, 1.5, 2.5, 3.0, 2.5, 1.5, 1.0, 0.5])
    z = lambda x: (x - x.mean()) / x.std()
    eta = -3.6 - 0.30 * z(g) + 0.20 * z(unemp) - 0.12 * z(housing) + rng.normal(0, 0.06, T)
    rate = _sig(eta)
    year = 2005 + np.arange(T) // 4
    quarter = np.arange(T) % 4 + 1
    return pd.DataFrame({"quarter": np.arange(1, T + 1), "year": year, "t": quarter,
                         "gdp_growth": (1.5 + 0.8 * g).round(2), "unemployment": (8.0 + 1.2 * unemp).round(2),
                         "housing_change": (1.0 + 1.5 * housing).round(2), "default_rate": rate.round(5)})


# ----------------------------------------------------------------------------------------------- non-life insurance
ZONES = ["Zone A", "Zone B", "Zone C", "Zone D", "Zone E", "Zone F"]
ZONE_EFFECT = {"Zone A": -0.20, "Zone B": -0.10, "Zone C": 0.0, "Zone D": 0.08, "Zone E": 0.18, "Zone F": 0.30}


def auto_policies(n=100000, seed=5201):
    rng = np.random.default_rng(seed)
    year = rng.choice([2022, 2023, 2024], n, p=[0.30, 0.33, 0.37])
    age = np.clip(rng.normal(46, 15, n), 18, 90).round().astype(int)
    av = np.clip(rng.gamma(2.2, 3.2, n), 0, 25).round(1)
    power = np.clip(rng.normal(5, 1.8, n), 1, 9).round().astype(int)
    zone = rng.choice(ZONES, n, p=[0.12, 0.20, 0.25, 0.20, 0.14, 0.09])
    bm = np.clip(np.where(age < 28, rng.normal(100, 12, n), rng.normal(78, 14, n)), 50, 150).round().astype(int)
    use = rng.choice(["private", "professional"], n, p=[0.86, 0.14])
    fuel = rng.choice(["gasoline", "diesel", "hybrid_electric"], n, p=[0.48, 0.38, 0.14])
    expo = np.where(rng.random(n) < 0.72, 1.0, rng.uniform(0.05, 1.0, n)).round(3)
    licence = np.clip(age - 18 - rng.exponential(1.5, n), 0, None).round().astype(int)
    lin = (0.55 * (age < 25) + 0.15 * (age > 70) + 0.04 * power + np.array([ZONE_EFFECT[z] for z in zone])
           + 0.006 * (bm - 100) + 0.10 * (use == "professional") - 0.15 * (fuel == "hybrid_electric")
           - 0.02 * np.minimum(av, 10))
    c = _calibrate(lambda c: (expo * np.exp(c + lin)).sum() / expo.sum(), 0.065)
    frail = rng.gamma(1 / 0.4, 0.4, n)                      # mean 1, variance 0.4
    lam = expo * np.exp(c + lin) * frail
    n_claims = rng.poisson(lam)
    df = pd.DataFrame({"policy_id": np.arange(1, n + 1), "year": year, "exposure": expo, "driver_age": age,
                       "license_years": licence, "vehicle_age": av, "power": power, "zone": zone,
                       "bonus_malus": bm, "use": use, "fuel": fuel, "n_claims": n_claims})
    return df


def auto_claims(policies, seed=5202):
    rng = np.random.default_rng(seed)
    p = policies[policies["n_claims"] > 0]
    rep = np.repeat(p.index.values, p["n_claims"].values)
    q = policies.loc[rep].reset_index(drop=True)
    m = len(q)
    bodily = rng.random(m) < 0.10
    ze = np.array([ZONE_EFFECT[z] for z in q["zone"]])
    mean_prop = 1900 * np.exp(0.05 * q["power"].values + ze / 2)
    prop = rng.gamma(2.5, mean_prop / 2.5)
    bod = np.exp(rng.normal(9.0, 1.6, m))
    tail = rng.random(m) < 0.08
    pareto = 100000 * (1 - rng.random(m)) ** (-1 / 1.8)
    bod = np.where(tail, pareto, bod)
    infl = 1.04 ** (q["year"].values - 2022)
    amount = np.where(bodily, bod, prop) * infl
    return pd.DataFrame({"claim_id": np.arange(1, m + 1), "policy_id": q["policy_id"].values, "year": q["year"].values,
                         "type": np.where(bodily, "bodily", "property"), "amount": amount.round(0)})


PATTERN_LIABILITY = np.array([0.12, 0.30, 0.48, 0.62, 0.74, 0.83, 0.90, 0.94, 0.97, 0.985, 0.993, 0.997, 1.0])
PATTERN_PROPERTY = np.array([0.55, 0.88, 0.96, 0.99, 0.998, 1.0])


def _triangle(pattern, lr, infl, shock, seed, n_ay=10, phi=20000.0, premium0=60e6, growth=0.04):
    rng = np.random.default_rng(seed)
    nd = len(pattern)
    inc = np.diff(np.concatenate([[0], pattern]))
    ay = 2015 + np.arange(n_ay)
    premium = premium0 * (1 + growth) ** np.arange(n_ay)
    lr_ay = lr * np.exp(rng.normal(0, 0.05, n_ay))
    square = np.zeros((n_ay, nd))
    for i in range(n_ay):
        for j in range(nd):
            cal = i + j
            mean = premium[i] * lr_ay[i] * inc[j] * (1 + infl) ** cal
            if shock and cal == 7:          # 2022 diagonal
                mean *= 1 + shock
            square[i, j] = phi * rng.poisson(mean / phi)
    return ay, premium, square


def triangles(seed=5203):
    out = {}
    for name, pattern, lr, infl, shock, s in [("liability", PATTERN_LIABILITY, 0.78, 0.02, 0.0, seed), ("property", PATTERN_PROPERTY, 0.62, 0.0, 0.0, seed + 1),
                                           ("shock", PATTERN_LIABILITY, 0.78, 0.02, 0.12, seed + 2)]:
        ay, premium, square = _triangle(pattern, lr, infl, shock, s)
        n_ay, nd = square.shape
        obs, truth = [], []
        for i in range(n_ay):
            for j in range(nd):
                truth.append((int(ay[i]), j, square[i, j], premium[i]))
                if i + j <= n_ay - 1:
                    obs.append((int(ay[i]), j, square[i, j], premium[i]))
        cols = ["accident_year", "delay", "incremental_payment", "earned_premium"]
        o = pd.DataFrame(obs, columns=cols)
        o["cumulative_payment"] = o.groupby("accident_year")["incremental_payment"].cumsum()
        v = pd.DataFrame(truth, columns=cols)
        v["cumulative_payment"] = v.groupby("accident_year")["incremental_payment"].cumsum()
        out[name] = (o.round(0), v.round(0))
    return out


def health_members(n_members=16000, seed=5204):
    rng = np.random.default_rng(seed)
    age0 = np.clip(rng.gamma(6, 7.5, n_members), 0, 95)
    age0 = np.clip(age0, 0, 90).astype(int)
    sex = rng.choice(["F", "M"], n_members, p=[0.52, 0.48])
    chronic = rng.random(n_members) < np.clip(0.02 + 0.0035 * age0, 0, 0.35)
    p_niv = np.column_stack([np.where(chronic, 0.25, 0.50), np.full(n_members, 0.35), np.where(chronic, 0.40, 0.15)])
    p_niv = p_niv / p_niv.sum(axis=1, keepdims=True)
    cum = p_niv.cumsum(axis=1)
    u = rng.random(n_members)[:, None]
    lvl = (u > cum).sum(axis=1)
    level = np.array(["basic", "comfort", "premium"])[lvl]
    zone = rng.choice(ZONES, n_members)
    frames = []
    for a in (2022, 2023, 2024):
        present = rng.random(n_members) < (0.85 if a == 2022 else 0.8)
        idx = np.where(present)[0]
        k = len(idx)
        expo = np.where(rng.random(k) < 0.8, 1.0, rng.uniform(0.15, 1.0, k)).round(2)
        age = age0[idx] + (a - 2022)
        al = chronic[idx].astype(float)
        mh = np.array([1.0, 1.15, 1.35])[lvl[idx]]
        lam_c = expo * (2.2 + 0.07 * age + 7.0 * al) * mh
        nc = rng.poisson(lam_c)
        cost_c = rng.gamma(4.0, 40 * 1.03 ** (a - 2022) / 4.0, k) * nc
        lam_h = expo * (0.03 + 0.0014 * age + 0.30 * al) * mh * 1.0
        nh = rng.poisson(lam_h)
        cost_h = np.array([np.exp(rng.normal(8.1, 0.9, c)).sum() if c > 0 else 0.0 for c in nh]) * 1.03 ** (a - 2022)
        cost_ph = rng.gamma(0.8, 80 * (1 + 0.025 * age + 2.2 * al) * expo, k)
        dent = (rng.random(k) < 0.35 * np.array([0.6, 1.0, 1.5])[lvl[idx]]) * rng.gamma(3.0, 90.0 * mh, k)
        tot = cost_c + cost_h + cost_ph + dent
        frames.append(pd.DataFrame({"member_id": idx + 1, "year": a, "age": age, "sex": sex[idx], "level": level[idx],
                                    "chronic": chronic[idx].astype(int), "zone": zone[idx], "exposure": expo,
                                    "n_consultations": nc, "n_hospital_stays": nh, "consultation_cost": cost_c.round(2),
                                    "hospital_cost": cost_h.round(2), "pharmacy_cost": cost_ph.round(2),
                                    "dental_cost": dent.round(2), "total_cost": tot.round(2)}))
    return pd.concat(frames, ignore_index=True)


# ----------------------------------------------------------------------------------------------- markets
ASSETS = ["equities_A", "equities_B", "bonds", "real_estate", "commodities"]


def market_returns(T=4000, seed=5301):
    rng = np.random.default_rng(seed)
    sig_inc = np.array([0.011, 0.013, 0.0025, 0.007, 0.015])
    corr_calm = np.array([[1, .60, -.15, .45, .25], [.60, 1, -.15, .45, .25], [-.15, -.15, 1, -.05, -.05],
                           [.45, .45, -.05, 1, .20], [.25, .25, -.05, .20, 1]])
    corr_stress = np.array([[1, .90, .00, .85, .50], [.90, 1, .00, .85, .50], [.00, .00, 1, .00, .00],
                            [.85, .85, .00, 1, .45], [.50, .50, .00, .45, 1]])
    Lc, Ls = np.linalg.cholesky(corr_calm), np.linalg.cholesky(corr_stress)
    alpha, beta = 0.08, 0.90
    omega = 1 - alpha - beta                                   # mean relative variance = 1
    regime = np.zeros(T, int)
    for t in range(1, T):
        leave = 0.03 if regime[t - 1] == 1 else 0.004         # stress: mean duration about 33 days
        regime[t] = 1 - regime[t - 1] if rng.random() < leave else regime[t - 1]
    h = np.ones(5)
    z_prev = np.zeros(5)
    nu = 5
    R = np.zeros((T, 5))
    for t in range(T):
        h = omega + alpha * h * z_prev ** 2 + beta * h
        z = rng.standard_t(nu, 5) / np.sqrt(nu / (nu - 2))
        zc = (Ls if regime[t] else Lc) @ z
        z_prev = zc
        vol_mult = 2.0 if regime[t] else 1.0
        R[t] = sig_inc * vol_mult * np.sqrt(h) * zc + np.array([0.0004, 0.0004, 0.0001, 0.0002, 0.0001])
    dates = pd.bdate_range("2010-01-04", periods=T)
    df = pd.DataFrame(R.round(6), columns=ASSETS)
    df.insert(0, "date", dates.strftime("%Y-%m-%d"))
    truth = pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "regime": np.where(regime == 1, "stress", "calm")})
    return df, truth


def yield_curve(T=120, seed=5302):
    rng = np.random.default_rng(seed)
    mats = np.array([0.25, 1, 2, 3, 5, 7, 10, 20, 30])
    lvl = np.zeros(T); slope = np.zeros(T); curv = np.zeros(T)
    lvl[0], slope[0], curv[0] = 0.025, -0.012, 0.005
    for t in range(1, T):
        target = 0.025 + (0.025 if 60 <= t < 90 else 0.0)
        lvl[t] = lvl[t - 1] + 0.05 * (target - lvl[t - 1]) + rng.normal(0, 0.0012)
        slope[t] = 0.92 * slope[t - 1] + rng.normal(0, 0.0015) + (-0.0006 if 60 <= t < 90 else 0.0)
        curv[t] = 0.9 * curv[t - 1] + rng.normal(0, 0.002)
    lam = 0.45
    f1 = (1 - np.exp(-lam * mats)) / (lam * mats)
    f2 = f1 - np.exp(-lam * mats)
    Y = lvl[:, None] + slope[:, None] * f1[None, :] + curv[:, None] * f2[None, :]
    cols = [f"rate_{str(m).replace('.', '_')}y" for m in mats]
    df = pd.DataFrame(Y.round(5), columns=cols)
    df.insert(0, "month", np.arange(1, T + 1))
    return df


def operational_losses(seed=5303):
    rng = np.random.default_rng(seed)
    frames = []
    cats = ["internal_fraud", "external_fraud", "execution_error", "it_failure", "sales_practices"]
    pc = np.array([0.04, 0.22, 0.46, 0.18, 0.10])
    mu = {"internal_fraud": 8.6, "external_fraud": 7.9, "execution_error": 7.4, "it_failure": 7.9, "sales_practices": 8.4}
    lm = ["retail_banking", "insurance", "asset_management", "payments"]
    for a in range(2015, 2025):
        lam = 150 * 1.04 ** (a - 2015)
        n = rng.poisson(lam)
        cat = rng.choice(cats, n, p=pc)
        body = np.exp(rng.normal([mu[c] for c in cat], 1.3))
        xi, sc = 0.7, 80000.0
        tail = rng.random(n) < 0.03
        gpd = 100000 + sc / xi * ((1 - rng.random(n)) ** (-xi) - 1)
        loss = np.where(tail, gpd, body)
        recov = np.where(rng.random(n) < 0.25, loss * rng.uniform(0.1, 0.6, n), 0.0)
        days = rng.integers(0, 365, n)
        date = pd.to_datetime(f"{a}-01-01") + pd.to_timedelta(days, unit="D")
        frames.append(pd.DataFrame({"event_date": date.strftime("%Y-%m-%d"), "category": cat,
                                    "business_line": rng.choice(lm, n), "gross_loss": loss.round(0),
                                    "recovery": recov.round(0), "net_loss": (loss - recov).round(0)}))
    return pd.concat(frames, ignore_index=True).sort_values("event_date").reset_index(drop=True)


def large_claims(seed=5304):
    rng = np.random.default_rng(seed)
    frames = []
    for a in range(2010, 2025):
        n = rng.poisson(160 * 1.03 ** (a - 2010))
        body = np.exp(rng.normal(10.2, 1.5, n))
        xi, sc = 0.55, 300000.0
        tail = rng.random(n) < 0.04
        gpd = 500000 + sc / xi * ((1 - rng.random(n)) ** (-xi) - 1)
        frames.append(pd.DataFrame({"accident_year": a, "amount": np.where(tail, gpd, body).round(0)}))
    return pd.concat(frames, ignore_index=True)


def annual_cat(seed=5305, n=40):
    rng = np.random.default_rng(seed)
    ev = rng.random(n) >= 0.55
    m = 2e6 * (1 - rng.random(n)) ** (-0.9)
    return pd.DataFrame({"year": 1985 + np.arange(n), "cat_loss": np.where(ev, m, 0.0).round(0)})


# ----------------------------------------------------------------------------------------------- life
def _ax_bx_kt(seed=5401):
    rng = np.random.default_rng(seed)
    ages = np.arange(100)
    years = np.arange(1980, 2020)
    ax = {}
    for s, k in (("F", 1.0), ("M", 1.35)):
        m = k * (0.0035 * np.exp(-1.2 * ages) + 0.0003 + 0.00004 * np.exp(0.1 * ages))
        m = np.minimum(m, 0.6)
        ax[s] = np.log(m)
    bx = np.exp(-(((ages - 35) / 40.0) ** 2)) + 0.2
    bx = bx / bx.sum()
    kt = np.zeros(len(years))
    for t in range(1, len(years)):
        kt[t] = kt[t - 1] - 1.2 + rng.normal(0, 1.0)
    kt[years == 2018] += 4.0
    kt = kt - kt.mean()
    return ages, years, ax, bx, kt


def mortality():
    ages, years, ax, bx, kt = _ax_bx_kt()
    rng = np.random.default_rng(5402)
    frames = []
    truth = []
    for s in ("F", "M"):
        k = kt * (1.0 if s == "F" else 1.1)
        for ti, a in enumerate(years):
            m = np.exp(ax[s] + bx * k[ti])
            m = np.minimum(m, 0.9)
            expo = 100000 * np.exp(-0.022 * ages) * (1 + 0.1 * np.sin(ages / 10.0)) * (0.5 + 0.5 * (a - 1980) / 40)
            expo = np.where(ages > 90, expo * 0.6, expo)
            d = rng.poisson(expo * m)
            frames.append(pd.DataFrame({"year": a, "age": ages, "sex": s, "exposure": expo.round(1), "deaths": d}))
        truth.append(pd.DataFrame({"sex": s, "age": ages, "ax": ax[s].round(5), "bx": bx.round(6)}))
    kt_df = pd.DataFrame({"year": years, "kt_F": kt.round(4), "kt_M": (kt * 1.1).round(4)})
    return pd.concat(frames, ignore_index=True), pd.concat(truth, ignore_index=True), kt_df


def life_portfolio(n=20000, seed=5403):
    ages, years, ax, bx, kt = _ax_bx_kt()
    rng = np.random.default_rng(seed)
    sex = rng.choice(["F", "M"], n, p=[0.45, 0.55])
    issue_age = rng.integers(25, 66, n)
    issue_year = rng.integers(2005, 2020, n)
    contract = rng.choice(["term_10", "term_20", "whole_life"], n, p=[0.30, 0.35, 0.35])
    sum_insured = (np.round(np.exp(rng.normal(11.3, 0.6, n)), -3)).clip(20000, 400000)
    alive = np.ones(n, bool)
    expo = np.zeros(n)
    deaths = np.zeros(n, int)
    for yi, a in enumerate(range(2015, 2020)):
        tk = np.where(years == a)[0][0]
        in_force = alive & (issue_year <= a)
        age = np.clip(issue_age + (a - issue_year), 0, 99)
        m = np.empty(n)
        for s, k in (("F", 1.0), ("M", 1.1)):
            mm = np.exp(ax[s] + bx * kt[tk] * k)
            m[sex == s] = mm[age[sex == s]]
        q = 1 - np.exp(-0.75 * m)
        d = in_force & (rng.random(n) < q)
        expo += np.where(in_force, np.where(d, 0.5, 1.0), 0.0)
        deaths += d.astype(int)
        alive = alive & ~d
    df = pd.DataFrame({"contract_id": np.arange(1, n + 1), "sex": sex, "issue_age": issue_age, "issue_year": issue_year,
                       "contract": contract, "sum_insured": sum_insured, "exposure_2015_2019": expo, "deaths": deaths})
    return df[df["exposure_2015_2019"] > 0].reset_index(drop=True)


# ----------------------------------------------------------------------------------------------- AML
def aml(n_accounts=3000, seed=5501):
    rng = np.random.default_rng(seed)
    countries = [f"Country P{i}" for i in range(1, 13)]
    country_risk = {p: (p in ("Country P11", "Country P12")) for p in countries}
    profile = rng.choice(["individual", "business", "association"], n_accounts, p=[0.80, 0.17, 0.03])
    accounts = pd.DataFrame({"account_id": np.arange(1, n_accounts + 1), "profile": profile,
                            "tenure_years": np.round(rng.exponential(5.0, n_accounts), 1),
                            "country_of_residence": rng.choice(countries[:10], n_accounts, p=np.r_[[0.7], np.full(9, 0.3 / 9)])})
    rows = []
    day0 = pd.Timestamp("2024-01-01")
    tid = 0

    def add(account, day, direction, kind, amount, counter, country_c):
        rows.append((account, day, direction, kind, round(float(amount), 2), counter, country_c))

    for c in range(1, n_accounts + 1):
        p = profile[c - 1]
        k = rng.poisson({"individual": 24, "business": 90, "association": 40}[p])
        days = rng.integers(0, 366, k)
        for j in days:
            kind = rng.choice(["transfer", "cash", "card"], p=[0.30, 0.10, 0.60] if p != "business" else [0.25, 0.30, 0.45])
            direction = "debit" if rng.random() < (0.7 if p == "individual" else 0.45) else "credit"
            mu = {"individual": 4.6, "business": 6.0, "association": 5.3}[p]
            m = float(np.clip(np.exp(rng.normal(mu, 0.9)), 3, 9000 if kind != "cash" or p == "business" else 3000))
            counter = int(rng.integers(1, n_accounts + 1)) if kind == "transfer" else -1
            add(c, int(j), direction, kind, m, counter, "Country P1" if rng.random() < 0.9 else rng.choice(countries[:10]))
    # businesses with large cash deposits (hard false positives)
    biz = np.where(profile == "business")[0] + 1
    for c in rng.choice(biz, 40, replace=False):
        for j in rng.integers(0, 366, 60):
            add(c, j, "credit", "cash", rng.uniform(5000, 9990), -1, "Country P1")
    # suspicious schemes
    n_susp = int(0.02 * n_accounts)
    susp = rng.choice(np.setdiff1d(np.arange(1, n_accounts + 1), biz[:0]), n_susp, replace=False)
    scheme = {}
    groups = np.array_split(susp, 4)
    for c in groups[0]:                      # structuring
        scheme[c] = "structuring"
        j0 = int(rng.integers(0, 340))
        for _ in range(rng.integers(8, 16)):
            add(c, j0 + int(rng.integers(0, 14)), "credit", "cash", rng.uniform(9000, 9900), -1, "Country P1")
    for c in groups[1]:                      # transit
        scheme[c] = "transit"
        j0 = int(rng.integers(0, 340))
        tot = 0.0
        for _ in range(rng.integers(10, 20)):
            m = rng.uniform(300, 1500)
            tot += m
            add(c, j0 + int(rng.integers(0, 3)), "credit", "transfer", m, int(rng.integers(1, n_accounts + 1)), "Country P1")
        add(c, j0 + 3, "debit", "transfer", 0.95 * tot, -2, str(rng.choice(["Country P11", "Country P12"])))
    ring = groups[2]
    for i0 in range(0, len(ring) - len(ring) % 4, 4):  # circular transfers
        g = ring[i0:i0 + 4]
        for c in g:
            scheme[c] = "circular"
        m0 = rng.uniform(4000, 8000)
        j0 = int(rng.integers(0, 330))
        for r in range(rng.integers(3, 6)):
            for a, b in zip(g, np.roll(g, -1)):
                m = m0 * rng.uniform(0.97, 1.0)
                add(a, j0 + r * 2, "debit", "transfer", m, int(b), "Country P1")
                add(b, j0 + r * 2, "credit", "transfer", m, int(a), "Country P1")
    for c in groups[3]:                      # high-risk countries
        scheme[c] = "to_risk_country"
        for _ in range(rng.integers(6, 14)):
            add(c, int(rng.integers(0, 366)), "debit", "transfer", rng.uniform(2000, 9000), -2,
                   str(rng.choice(["Country P11", "Country P12"])))
    tx = pd.DataFrame(rows, columns=["account_id", "day", "direction", "type", "amount", "counterparty", "counterparty_country"])
    tx["date"] = (day0 + pd.to_timedelta(tx["day"], unit="D")).dt.strftime("%Y-%m-%d")
    tx = tx.sort_values(["date", "account_id"]).reset_index(drop=True)
    tx.insert(0, "transaction_id", np.arange(1, len(tx) + 1))
    tx = tx[["transaction_id", "date", "account_id", "direction", "type", "amount", "counterparty", "counterparty_country"]]
    truth = pd.DataFrame({"account_id": accounts["account_id"],
                           "scheme": [scheme.get(c, "none") for c in accounts["account_id"]]})
    truth["suspicious"] = (truth["scheme"] != "none").astype(int)
    return accounts, tx, truth


def takaful_funds(seed=5601):
    rng = np.random.default_rng(seed)
    frames = []
    for fund, premium0, lr in (("family", 20e6, 0.72), ("auto", 35e6, 0.80), ("health", 28e6, 0.76)):
        reserve = 0.0
        for a in range(2010, 2025):
            contrib = premium0 * 1.05 ** (a - 2010)
            claims = contrib * lr * np.exp(rng.normal(0, 0.08))
            fees = contrib * 0.10
            ret = rng.uniform(0.01, 0.07)
            frames.append((fund, a, round(contrib), round(claims), round(fees), round(ret, 4), round(reserve)))
            reserve += (contrib - claims - fees) + reserve * ret      # before any surplus distribution
    return pd.DataFrame(frames, columns=["fund", "year", "contributions", "claims", "management_fees", "investment_return", "opening_reserve"])


# ----------------------------------------------------------------------------------------------- writing
def generate(folder=DATA):
    os.makedirs(folder, exist_ok=True)

    def write(df, name):
        df.to_csv(os.path.join(folder, name), index=False)
        print(f"{name:34s} {len(df):>8d} rows")

    write(consumer_loans(), "consumer_loans.csv")
    write(recoveries(), "recoveries.csv")
    write(revolving_defaults(), "revolving_defaults.csv")
    write(ifrs9_portfolio(), "ifrs9_portfolio.csv")
    write(ratings_panel(), "ratings_panel.csv")
    write(macro_default_rates(), "macro_default_rates.csv")
    pol = auto_policies()
    write(pol, "auto_policies.csv")
    write(auto_claims(pol), "auto_claims.csv")
    for name, (o, v) in triangles().items():
        write(o, f"triangle_{name}.csv")
        write(v, f"triangle_{name}_truth.csv")
    write(health_members(), "health_members.csv")
    r, truth = market_returns()
    write(r, "market_returns.csv")
    write(truth, "market_truth.csv")
    write(yield_curve(), "yield_curve.csv")
    write(operational_losses(), "operational_losses.csv")
    write(large_claims(), "large_claims.csv")
    write(annual_cat(), "annual_cat.csv")
    mort, truth_m, kt = mortality()
    write(mort, "population_mortality.csv")
    write(truth_m, "mortality_truth.csv")
    write(kt, "mortality_true_kt.csv")
    write(life_portfolio(), "life_portfolio.csv")
    c, t, v = aml()
    write(c, "aml_accounts.csv")
    write(t, "aml_transactions.csv")
    write(v, "aml_truth.csv")
    write(takaful_funds(), "takaful_funds.csv")


if __name__ == "__main__":
    generate()
