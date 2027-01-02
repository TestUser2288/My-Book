#!/usr/bin/env python3
"""SIMULATED data for Series 2 (Data Analyst), Volume V "Advanced Analytics and Automation": fixed seeds, everything is fictional.

The shop's data from Volume III are reused (`analysis_data_a3.py`, copied unchanged; see its docstring), and two portfolios of FICTIONAL institutions are added for Chapter 4
("Risk and Insurance Analytics"): "the insurer" and "the bank" (no real name, country or law):

AUTO INSURANCE: a small insurer, 2021-2025, valued on 2025-12-31
  policies.csv       : one row per policy (policy_id, start_year, driver_age, age_class, zone A-D, power 1-3, use, bonus_malus, channel).
  exposures.csv      : one row per policy-year (exposure in policy-years, annual_premium, earned_premium = annual premium x exposure).
  claims.csv         : one row per claim (accident date, report date, type, status, amount paid to date, case reserve).
  payments.csv       : the payments (claim_id, date, amount); used to build a development triangle.
  truth_claims.csv   : true ultimate cost of each claim (unknown in practice: used to judge the reserves afterward).
  Built-in truth:
    annual frequency = 0.062 x f_age x f_zone x f_power x f_use x bonus_malus^1.5 x f_year x frailty (Gamma, variance 0.3)
      f_age: under 25 2.3; 25-39 1.0; 40-59 0.8; 60+ 0.95; f_zone: A 0.75, B 0.95, C 1.15, D 1.45; f_power 1.0/1.1/1.3; f_use professional 1.2.
      RECENT DRIFT: in 2025 the frequency of zone C rises by 25% (an early warning signal to spot; no change elsewhere).
    severity: property damage (92%) lognormal with a mean of about $2,200; bodily injury (8%) lognormal (median about $10,000), 4% of it in a Pareto tail (> $50,000, capped at $300,000);
      inflation of 4% a year (accident year); zones C and D +5%.
    rating: premium = 428 x (age factors charged: only 1.6 under 25; the others as in the truth) x f_zone x f_power x f_use x bonus_malus^1.5, raised by 2% a year
      -> young drivers are UNDERPRICED, and the inflation gap (4% against 2%) worsens the loss ratio year after year.
    reporting: delay ~ exponential (mean 20 days) -> not all the claims of the last weeks of 2025 have been reported yet (IBNR);
      property damage paid in 1-2 payments within 6 months; bodily injury in 2-5 payments over 1-4 years; some files stay open with a reserve (= what is left to pay x noise).
    expenses: 28% of the earned premium (overhead and acquisition costs), assumed constant.

CONSUMER AND PROFESSIONAL LOANS: a small bank, loans granted from 2022-01 to 2025-06, tracked every month until 2025-12
  loans.csv            : loan_id, origination_date, amount, term_months, rate, segment (Individual/Professional), sector (for professionals), region (Region 1-4), origination_score.
  monthly_tracking.csv : loan_id x month: age_months, balance, days_past_due, incidents_3m (payment incidents over 3 months), overdraft_use (0-1).
  truth_loans.csv      : true month of default (age), "sudden" default (no earlier signal) or default preceded by a signal.
  Built-in truth:
    monthly risk of default = h0 x exp(-0.012 x (score-620)) x f_sector x f_vintage x age curve (peak between 8 and 18 months) x f_macro; about 6-7% of defaults at maturity.
      f_sector: Commerce 1.3; Restaurants 1.2; Building 1.1; Services 0.9; Industry 0.8; individuals 1.0.
      WEAK VINTAGE: loans granted in the first half of 2024 have a risk x1.5 (looser criteria); 2025 DRIFT: Commerce x1.6 and Restaurants x1.4.
    default defined at 90 days past due. Most defaults are preceded by a signal (at 6 months: incidents and overdraft rising; 5 months to 1 month: 0, 10, 15, 40, 70 days past due);
      the others are "sudden" (22% of the draws among individuals, 42% among professionals). Passing delays without default: 3.5% of the months (1-29 days), 0.4% (30-59 days).
    end of tracking: at default, at maturity, or at early repayment (1% a month).

Usage: python build/risk_data_a5.py -> writes data/ (about 1 min).
"""
import os
import numpy as np
import pandas as pd

import analysis_data_a3 as A3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")
END = pd.Timestamp("2025-12-31")

# ----------------------------------------------------------------------------------------------- insurance
F_AGE = {"< 25": 2.3, "25-39": 1.0, "40-59": 0.8, "60+": 0.95}
F_AGE_RATED = {"< 25": 1.6, "25-39": 1.0, "40-59": 0.8, "60+": 0.95}
F_ZONE = {"A": 0.75, "B": 0.95, "C": 1.15, "D": 1.45}
F_POWER = {1: 1.0, 2: 1.1, 3: 1.3}


def _age_class(a):
    return np.select([a < 25, a < 40, a < 60], ["< 25", "25-39", "40-59"], "60+")


def insurance(seed=5001):
    rng = np.random.default_rng(seed)
    n = 30000
    start = rng.choice([2021, 2022, 2023, 2024, 2025], n, p=[0.30, 0.20, 0.18, 0.17, 0.15])
    age = np.clip(rng.normal(46, 15, n), 18, 85).round().astype(int)
    cls = _age_class(age)
    zone = rng.choice(list("ABCD"), n, p=[0.30, 0.30, 0.25, 0.15])
    power = rng.choice([1, 2, 3], n, p=[0.40, 0.40, 0.20])
    use = rng.choice(["Personal", "Professional"], n, p=[0.88, 0.12])
    bonus = np.clip(np.exp(rng.normal(0, 0.18, n)) * np.where(age < 25, 1.25, 1.0) * np.where(age >= 40, 0.9, 1.0), 0.5, 1.5).round(2)
    channel = rng.choice(["Agency", "Broker", "Web"], n, p=[0.45, 0.30, 0.25])
    policies = pd.DataFrame({"policy_id": [f"P{i + 1:05d}" for i in range(n)], "start_year": start, "driver_age": age, "age_class": cls, "zone": zone,
                        "power": power, "use": use, "bonus_malus": bonus, "channel": channel})
    frailty = rng.gamma(1 / 0.3, 0.3, n)
    policies["_frailty"] = frailty

    # policy-years
    rows = []
    for i in range(n):
        a0 = int(start[i])
        for yr in range(a0, 2026):
            exposure = 1.0
            ended = False
            if yr == a0:
                exposure = rng.uniform(0.2, 1.0)
            if rng.random() < 0.11 and yr < 2025:
                exposure = rng.uniform(0.3, 1.0) if yr != a0 else exposure
                ended = True
            rows.append((i, yr, exposure))
            if ended:
                break
    ex = pd.DataFrame(rows, columns=["i", "year", "exposure"])
    p = policies.iloc[ex["i"]].reset_index(drop=True)
    f_policy = (p["age_class"].map(F_AGE) * p["zone"].map(F_ZONE) * p["power"].map(F_POWER) * np.where(p["use"] == "Professional", 1.2, 1.0) * p["bonus_malus"] ** 1.5).to_numpy()
    f_year = np.where(ex["year"].to_numpy() == 2021, 0.95, 1.0) * np.where((ex["year"].to_numpy() == 2025) & (p["zone"].to_numpy() == "C"), 1.25, 1.0)
    lam = 0.062 * f_policy * f_year * p["_frailty"].to_numpy()
    count = rng.poisson(lam * ex["exposure"].to_numpy())
    # rating
    f_rated = (p["age_class"].map(F_AGE_RATED) * p["zone"].map(F_ZONE) * p["power"].map(F_POWER) * np.where(p["use"] == "Professional", 1.2, 1.0) * p["bonus_malus"] ** 1.5).to_numpy()
    premium = (428 * f_rated * 1.02 ** (ex["year"].to_numpy() - 2021)).round(2)
    expo_df = pd.DataFrame({"policy_id": p["policy_id"], "year": ex["year"], "exposure": ex["exposure"].round(3), "annual_premium": premium,
                            "earned_premium": (premium * ex["exposure"].to_numpy()).round(2)})

    # claims
    idx = np.repeat(np.arange(len(ex)), count)
    m = len(idx)
    yr = ex["year"].to_numpy()[idx]
    expo_i = ex["exposure"].to_numpy()[idx]
    # accident date: uniform over the exposure period (start of the year + entry shift)
    day = np.floor(rng.uniform(0, 365 * np.minimum(expo_i + 0.0, 1.0))).astype(int)
    year_start = pd.to_datetime(yr.astype(str) + "-01-01")
    # in the first year the exposure starts later: the window is shifted to the end of the year
    first_year = (yr == start[ex["i"].to_numpy()[idx]])
    shift = np.where(first_year, np.floor(365 * (1 - expo_i)).astype(int), 0)
    accident = year_start + pd.to_timedelta(np.minimum(day + shift, 364), unit="D")
    delay = np.round(rng.exponential(20, m)).astype(int)
    report = accident + pd.to_timedelta(delay, unit="D")
    bodily = rng.random(m) < 0.08
    infl = 1.04 ** (yr - 2021)
    zone_i = p["zone"].to_numpy()[idx]
    fz = np.where(np.isin(zone_i, ["C", "D"]), 1.05, 1.0)
    prop = rng.lognormal(np.log(2200) - 0.32, 0.8, m)
    bod = rng.lognormal(np.log(10000), 1.3, m)
    tail = bodily & (rng.random(m) < 0.04)
    bod = np.where(tail, np.minimum(50000 * (1 - rng.random(m)) ** (-1 / 1.6), 300000), bod)
    ultimate = (np.where(bodily, bod, prop) * infl * fz).round(2)

    # payments
    paid_rows = []
    status = np.empty(m, dtype=object)
    paid = np.zeros(m)
    reserve = np.zeros(m)
    for k in range(m):
        n_pay = rng.integers(2, 6) if bodily[k] else rng.integers(1, 3)
        days = rng.integers(365, 365 * 4) if bodily[k] else rng.integers(30, 180)
        parts = rng.dirichlet(np.ones(n_pay) * 2) if n_pay > 1 else np.array([1.0])
        t0 = report[k] + pd.Timedelta(days=int(rng.integers(5, 40)))
        dates = [t0 + pd.Timedelta(days=int(days * (j + 1) / n_pay)) for j in range(n_pay)]
        total = 0.0
        for d, w in zip(dates, parts):
            if d <= END and report[k] <= END:
                paid_rows.append((k, d, round(float(ultimate[k] * w), 2)))
                total += round(float(ultimate[k] * w), 2)
        paid[k] = total
        if report[k] > END:
            status[k] = "Not reported"
        elif dates[-1] <= END:
            status[k] = "Closed"
        else:
            status[k] = "Open"
            reserve[k] = round(max(ultimate[k] - total, 0) * rng.lognormal(0, 0.25), 2)
    ids = np.array([f"C{k + 1:06d}" for k in range(m)])
    all_claims = pd.DataFrame({"claim_id": ids, "policy_id": p["policy_id"].to_numpy()[idx], "accident_date": accident.strftime("%Y-%m-%d"),
                            "report_date": report.strftime("%Y-%m-%d"), "type": np.where(bodily, "Bodily injury", "Property damage"), "status": status,
                            "paid_amount": paid.round(2), "case_reserve": reserve})
    truth = pd.DataFrame({"claim_id": ids, "ultimate_cost": ultimate, "reported_by_2025_12_31": report <= END})
    visible = all_claims["status"] != "Not reported"
    claims = all_claims[visible].reset_index(drop=True)
    pay = pd.DataFrame(paid_rows, columns=["k", "payment_date", "amount"])
    pay["claim_id"] = ids[pay["k"].to_numpy()]
    pay["payment_date"] = pay["payment_date"].dt.strftime("%Y-%m-%d")
    pay = pay[["claim_id", "payment_date", "amount"]]
    policies = policies.drop(columns="_frailty")
    return policies, expo_df, claims, pay, truth


# ----------------------------------------------------------------------------------------------- credit
F_SECTOR = {"Commerce": 1.3, "Restaurants": 1.2, "Building": 1.1, "Services": 0.9, "Industry": 0.8, "": 1.0}


def credit(seed=5002):
    rng = np.random.default_rng(seed)
    n = 12000
    orig_months = pd.period_range("2022-01", "2025-06", freq="M")
    weights = np.linspace(0.8, 1.4, len(orig_months))
    weights = weights / weights.sum()
    m0 = rng.choice(len(orig_months), n, p=weights)
    origination = orig_months[m0].to_timestamp() + pd.to_timedelta(rng.integers(0, 28, n), unit="D")
    segment = rng.choice(["Individual", "Professional"], n, p=[0.75, 0.25])
    sector = np.where(segment == "Professional", rng.choice(["Commerce", "Services", "Building", "Restaurants", "Industry"], n, p=[0.30, 0.25, 0.20, 0.15, 0.10]), "")
    amount = np.round(np.where(segment == "Professional", rng.lognormal(np.log(25000), 0.7, n), rng.lognormal(np.log(8000), 0.6, n)), -2)
    term = rng.choice([24, 36, 48, 60], n, p=[0.2, 0.35, 0.3, 0.15])
    score = np.clip(rng.normal(620, 70, n), 350, 850).round().astype(int)
    rate = np.clip(0.035 + (700 - score) * 0.00018 + rng.normal(0, 0.004, n), 0.025, 0.12).round(4)
    region = rng.choice(["Region 1", "Region 2", "Region 3", "Region 4"], n, p=[0.3, 0.3, 0.2, 0.2])
    loans = pd.DataFrame({"loan_id": [f"L{i + 1:05d}" for i in range(n)], "origination_date": origination.strftime("%Y-%m-%d"), "amount": amount.astype(int), "term_months": term,
                          "rate": rate, "segment": segment, "sector": sector, "region": region, "origination_score": score})
    f_sector = pd.Series(sector).map(F_SECTOR).to_numpy()
    vintage = np.where((origination >= "2024-01-01") & (origination < "2024-07-01"), 1.5, 1.0)
    f_sc = np.exp(-0.012 * (score - 620))
    base = 0.0007
    sudden = rng.random(n) < np.where(segment == "Professional", 0.42, 0.22)
    default_age = np.full(n, np.nan)
    exit_age = np.zeros(n, dtype=int)
    idx0 = (origination.year * 12 + origination.month - 1).to_numpy()   # whole month index (year x 12 + month - 1)
    tmax = 2025 * 12 + 11 - idx0
    for k in range(n):
        h = 0
        tm = min(term[k], tmax[k])
        if tm < 1:
            exit_age[k] = max(tm, 0)
            continue
        ag = np.arange(1, tm + 1)
        curve = 0.4 + 1.6 * np.exp(-0.5 * ((ag - 12) / 6.0) ** 2)
        didx = idx0[k] + ag
        macro = np.ones(len(ag))
        if sector[k] == "Commerce":
            macro = np.where(didx >= 2025 * 12, 1.6, 1.0)
        elif sector[k] == "Restaurants":
            macro = np.where(didx >= 2025 * 12, 1.4, 1.0)
        haz = np.clip(base * f_sc[k] * f_sector[k] * vintage[k] * curve * macro * 3.0, 0, 0.5)
        draw = rng.random(len(ag))
        prepaid = rng.random(len(ag)) < 0.01
        d = np.where(draw < haz)[0]
        r = np.where(prepaid)[0]
        d0 = d[0] + 1 if len(d) else None
        r0 = r[0] + 1 if len(r) else None
        if d0 is not None and (r0 is None or d0 <= r0):
            default_age[k] = d0
            exit_age[k] = d0
        elif r0 is not None:
            exit_age[k] = r0
        else:
            exit_age[k] = tm
    # monthly rows
    rep = np.repeat(np.arange(n), exit_age)
    age = np.concatenate([np.arange(1, s + 1) for s in exit_age]) if exit_age.sum() else np.array([], dtype=int)
    midx = idx0[rep] + age
    month = pd.to_datetime(pd.DataFrame({"year": midx // 12, "month": midx % 12 + 1, "day": 1}))
    to_default = np.where(np.isnan(default_age[rep]), 99, default_age[rep] - age)  # months left before the default
    signal = (~sudden[rep]) & (to_default <= 5)
    jr = np.zeros(len(rep))
    steps = {5: 0, 4: 10, 3: 15, 2: 40, 1: 70}
    for j, v in steps.items():
        jr = np.where(signal & (to_default == j), v + rng.integers(0, 6, len(rep)) * (v > 0), jr)
    jr = np.where(to_default == 0, 90 + rng.integers(0, 20, len(rep)), jr)
    noise = (jr == 0) & (to_default > 5)
    u = rng.random(len(rep))
    jr = np.where(noise & (u < 0.035), rng.integers(1, 30, len(rep)), jr)
    jr = np.where(noise & (u > 0.996), rng.integers(30, 60, len(rep)), jr)
    near = (~sudden[rep]) & (to_default <= 6) & (to_default >= 1)
    close = np.clip(6 - to_default, 0, 6)
    incidents = np.where(near, rng.poisson(0.9 + 0.2 * close, len(rep)), rng.poisson(0.10, len(rep)))
    overdraft = np.clip(np.where(near, rng.beta(2.5, 3.5, len(rep)) * (1 + 0.1 * close), rng.beta(1.2, 8, len(rep))), 0, 1)
    balance = amount[rep] * np.clip(1 - age / term[rep], 0, 1)
    tracking = pd.DataFrame({"loan_id": loans["loan_id"].to_numpy()[rep], "month": month.dt.strftime("%Y-%m-%d"), "age_months": age, "balance": balance.round(0).astype(int),
                          "days_past_due": jr.astype(int), "incidents_3m": incidents, "overdraft_use": overdraft.round(3)})
    truth = pd.DataFrame({"loan_id": loans["loan_id"], "default_age": default_age, "sudden_default": sudden & ~np.isnan(default_age)})
    return loans, tracking, truth


def generate(folder=DATA):
    A3.generate(folder)
    policies, ex, claims, pay, truth = insurance()
    for name, df in [("policies", policies), ("exposures", ex), ("claims", claims), ("payments", pay), ("truth_claims", truth)]:
        df.to_csv(os.path.join(folder, f"{name}.csv"), index=False)
        print(f"{name + '.csv':34s} {len(df):>8d} rows")
    pr, su, vr = credit()
    for name, df in [("loans", pr), ("monthly_tracking", su), ("truth_loans", vr)]:
        df.to_csv(os.path.join(folder, f"{name}.csv"), index=False)
        print(f"{name + '.csv':34s} {len(df):>8d} rows")


if __name__ == "__main__":
    generate()
