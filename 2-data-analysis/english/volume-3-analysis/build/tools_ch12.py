"""Tools for chapter 12 (HR): loading the employee-year panel, Poisson intervals, durations for Kaplan-Meier."""
import os
import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.environ.get("DATA") or os.path.join(ROOT, "data")


def load():
    ey = pd.read_csv(os.path.join(D, "employee_years.csv"))
    dep = pd.read_csv(os.path.join(D, "departures.csv"), parse_dates=["departure_date"])
    emp = pd.read_csv(os.path.join(D, "employees.csv"))
    med = ey.groupby(["job", "year"])["monthly_gross_salary"].transform("median")
    ey["compa_ratio"] = ey["monthly_gross_salary"] / med
    ey = ey.sort_values(["employee_id", "year"]).reset_index(drop=True)
    ey["promo_3y"] = ey.groupby("employee_id")["promotion"].transform(lambda s: s.rolling(3, min_periods=1).max()).astype(int)
    return ey, dep, emp


def poisson_ci(k, exposure, alpha=0.05):
    """rate per unit of exposure (k events) and exact interval (Garwood)"""
    low = stats.chi2.ppf(alpha / 2, 2 * k) / 2 if k > 0 else 0.0
    high = stats.chi2.ppf(1 - alpha / 2, 2 * (k + 1)) / 2
    return k / exposure, low / exposure, high / exposure


def durations(ey, dep):
    """one row per employee: tenure on entering the observation, tenure on leaving it, event (departure)"""
    g = ey.groupby("employee_id")
    entry = g["tenure"].first()
    last = g["tenure"].last()
    last_year = g["year"].last()
    ev = g["left_during_year"].last()
    d = dep.set_index("employee_id")["departure_date"]
    end = last + 1.0
    for i in ev[ev == 1].index:
        year_start = pd.Timestamp(f"{int(last_year[i])}-01-01")
        end[i] = last[i] + (d[i] - year_start).days / 365.25
    return pd.DataFrame({"entry": entry, "end": end, "left": ev})
