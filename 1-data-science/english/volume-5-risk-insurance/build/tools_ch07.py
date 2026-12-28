"""Tools for chapter 7 (asset-liability management and portfolio theory): shared by the book (hidden blocks) and the workbook.

Everything is written by hand (numpy / pandas / scipy): life table, cash flows of a life insurance liability, interpolated yield curve,
present value, duration, convexity, full revaluation, efficient frontier, risk contributions.
The data are SIMULATED (see build/risk_data5.py)."""
import os
import numpy as np
import pandas as pd
from scipy.optimize import minimize

DATA = os.environ.get("DATA", "data")
H = 45                                   # longest horizon of the liability cash flows (years)
CURVE_MATS = np.array([0.25, 1, 2, 3, 5, 7, 10, 20, 30])


def load():
    """(curve, returns, regimes, life portfolio, population mortality)"""
    c = pd.read_csv(os.path.join(DATA, "yield_curve.csv"))
    r = pd.read_csv(os.path.join(DATA, "market_returns.csv"), parse_dates=["date"]).set_index("date")
    v = pd.read_csv(os.path.join(DATA, "market_truth.csv"), parse_dates=["date"]).set_index("date")["regime"]
    lp = pd.read_csv(os.path.join(DATA, "life_portfolio.csv"))
    mo = pd.read_csv(os.path.join(DATA, "population_mortality.csv"))
    return c, r, v, lp, mo


# ------------------------------------------------------------------------------------------------ rates and present values
def annual_rates(curve_row, h=H):
    """zero-coupon rates at maturities 1..h (linear interpolation, flat beyond 30 years); `curve_row`: 9 rates."""
    t = np.arange(1, h + 1)
    return np.interp(t, CURVE_MATS, np.asarray(curve_row, float))


def discount_factors(rates):
    """discount factors (1+y_t)^-t for t = 1..len(rates)"""
    t = np.arange(1, len(rates) + 1)
    return (1.0 + rates) ** (-t)


def present_value(flows, rates):
    return float((np.asarray(flows) * discount_factors(rates)).sum())


def macaulay_duration(flows, rates):
    t = np.arange(1, len(flows) + 1)
    pv = np.asarray(flows) * discount_factors(rates)
    return float((t * pv).sum() / pv.sum())


def modified_duration(flows, rates):
    """sensitivity to a parallel shift of the rates (annual compounding): -dP/dy / P. The formula is derived by hand
    for a single rate y; here the whole curve shifts by the same dy, hence the general formula below"""
    t = np.arange(1, len(flows) + 1)
    pv = np.asarray(flows) * discount_factors(rates)
    return float((t * pv / (1.0 + rates)).sum() / pv.sum())


def convexity(flows, rates):
    t = np.arange(1, len(flows) + 1)
    pv = np.asarray(flows) * discount_factors(rates)
    return float((t * (t + 1) * pv / (1.0 + rates) ** 2).sum() / pv.sum())


def parallel_shock(rates, dy):
    return np.asarray(rates) + dy


def slope_shock(rates, dy_short, dy_long, pivot=10.0):
    """shift that is linear in the maturity: dy_short at 1 year, dy_long at `pivot` years and beyond"""
    t = np.arange(1, len(rates) + 1)
    w = np.clip((t - 1) / (pivot - 1), 0, 1)
    return np.asarray(rates) + dy_short + (dy_long - dy_short) * w


# ------------------------------------------------------------------------------------------------ life table and life liability
def life_table(mo, years=range(2015, 2020)):
    """q_x by sex, calculated over the given years (total deaths / total exposures): m = deaths / exposure (central rate),
    q = 1 - exp(-m). Columns F, M; index = age."""
    d = mo[mo["year"].isin(list(years))].groupby(["sex", "age"])[["deaths", "exposure"]].sum()
    out = {}
    for s in ("F", "M"):
        e = d.loc[s]
        m = (e["deaths"] / e["exposure"]).clip(upper=0.9)
        out[s] = 1.0 - np.exp(-m)
    return pd.DataFrame(out)


def ae_ratio(lp, qtab):
    """ratio of actual to expected deaths of the portfolio: mortality of the table applied at the age reached in the middle of the
    window (2017), weighted by the 2015-2019 exposure (an approximation; chapter 5 gives a finer version)."""
    age_mid = np.clip(lp["issue_age"] + (2017 - lp["issue_year"]).clip(lower=0), 0, 99)
    q = np.array([qtab.loc[a, s] for a, s in zip(age_mid, lp["sex"])])
    return float(lp["deaths"].sum() / (q * lp["exposure_2015_2019"]).sum())


def liability_flows(lp, qtab, ratio, valuation=2020, h=H):
    """expected death benefits (paid at the end of the year) of the contracts in force on January 1, 2020
    (no death in 2015-2019, not expired). Mortality = ratio × table (qx, no future improvement: a simple prudent assumption).
    Returns (flows[1..h] in $, number of contracts kept)."""
    alive = lp[lp["deaths"] == 0]
    term = alive["contract"].map({"term_10": 10, "term_20": 20, "whole_life": 200})
    remaining = term - (valuation - alive["issue_year"])
    alive = alive[remaining > 0]
    remaining = remaining[remaining > 0]
    age0 = np.clip(alive["issue_age"] + (valuation - alive["issue_year"]), 0, 99).to_numpy()
    sex = alive["sex"].to_numpy()
    sums = alive["sum_insured"].to_numpy()
    rem = remaining.to_numpy()
    flows = np.zeros(h)
    surv = np.ones(len(alive))
    for t in range(1, h + 1):
        age = np.clip(age0 + t - 1, 0, 99).astype(int)
        q = np.where(sex == "F", qtab["F"].to_numpy()[age], qtab["M"].to_numpy()[age])
        q = np.minimum(ratio * q, 1.0)
        active = rem >= t
        flows[t - 1] = float((sums * surv * q * active).sum())
        surv = surv * (1 - q)
    return flows, len(alive)


# ------------------------------------------------------------------------------------------------ zero-coupon bonds, assets
def pv_zero(m, y):
    return (1.0 + y) ** (-m)


def duration_zero(m, y):
    """modified duration of a zero-coupon bond of maturity m at the rate y"""
    return m / (1.0 + y)


# ------------------------------------------------------------------------------------------------ portfolio (Markowitz)
def annual_stats(R, days=252):
    """annualized mean return and covariance (simple daily returns)"""
    return R.mean().to_numpy() * days, R.cov().to_numpy() * days


def portfolio_vol(w, S):
    return float(np.sqrt(w @ S @ w))


def min_variance(S, long_only=True):
    n = len(S)
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1}]
    res = minimize(lambda w: w @ S @ w, np.full(n, 1 / n), constraints=cons,
                   bounds=[(0, 1)] * n if long_only else None, method="SLSQP", options={"ftol": 1e-14, "maxiter": 500})
    return res.x


def frontier(mu, S, targets, long_only=True):
    """minimum-variance weights for each target return"""
    n = len(mu)
    W = []
    w0 = np.full(n, 1 / n)
    for c in targets:
        cons = [{"type": "eq", "fun": lambda w: w.sum() - 1}, {"type": "eq", "fun": lambda w, c=c: w @ mu - c}]
        res = minimize(lambda w: w @ S @ w, w0, constraints=cons, bounds=[(0, 1)] * n if long_only else None,
                       method="SLSQP", options={"ftol": 1e-14, "maxiter": 500})
        W.append(res.x)
        w0 = res.x
    return np.array(W)


def tangency(mu, S, rf, long_only=True):
    n = len(mu)
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1}]
    res = minimize(lambda w: -(w @ mu - rf) / np.sqrt(w @ S @ w), np.full(n, 1 / n), constraints=cons,
                   bounds=[(0, 1)] * n if long_only else None, method="SLSQP", options={"ftol": 1e-14, "maxiter": 500})
    return res.x


def risk_contributions(w, S):
    """Euler contribution of each asset to the standard deviation: w_i (Σw)_i / σ; they add up to σ"""
    sig = np.sqrt(w @ S @ w)
    return w * (S @ w) / sig


# ------------------------------------------------------------------------------------------------ toy balance sheet and simulations
class BalanceSheet:
    """Toy balance sheet of a life insurer on January 1, 2020: liability = expected flows of the contracts in force (present value L0 on the
    curve of the last month), asset = (1 + surplus) × L0. Also holds the monthly changes of the curve and the market returns."""

    def __init__(self, surplus=0.10):
        c, r, regimes, lp, mo = load()
        self.qtab = life_table(mo)
        self.ae = ae_ratio(lp, self.qtab)
        self.flows, self.n_contracts = liability_flows(lp, self.qtab, self.ae)
        self.curve = c.iloc[:, 1:].to_numpy()                        # 120 × 9
        self.c0 = self.curve[-1].copy()                               # curve of the last month
        self.y0 = annual_rates(self.c0)
        self.dC = np.diff(self.curve, axis=0)                         # 119 monthly changes
        self.L0 = present_value(self.flows, self.y0)
        self.A0 = (1 + surplus) * self.L0
        self.DL = modified_duration(self.flows, self.y0)
        self.R = r.to_numpy()
        self.cum = np.vstack([np.zeros(5), np.cumsum(np.log1p(self.R), axis=0)])
        self.T = len(self.R)

    def matched_duration(self):
        """modified duration the asset must have for the $ sensitivities to be equal: D_A = D_L · L / A"""
        return self.DL * self.L0 / self.A0

    def zero_weights(self, mats=(10, 20), target_duration=None):
        """weights of two zero-coupon bonds (maturities `mats`) that give the target modified duration"""
        d = self.matched_duration() if target_duration is None else target_duration
        d1, d2 = duration_zero(mats[0], self.y0[mats[0] - 1]), duration_zero(mats[1], self.y0[mats[1] - 1])
        w2 = (d - d1) / (d2 - d1)
        return {mats[0]: 1 - w2, mats[1]: w2}


def zero_return(m, y_before, y_after):
    """one-year return of a constant-maturity zero-coupon bond: bought at maturity m, revalued one year later at maturity m-1
    (an 'unchanged' curve means that every spot rate is unchanged: the roll down the curve is included)"""
    return (1 + y_after[m - 2]) ** (-(m - 1)) / (1 + y_before[m - 1]) ** (-m) - 1


def asset_return(w, y_before, y_after, r_equity, r_property):
    """w: dict {maturity: weight, 'eq': weight, 're': weight}"""
    out = 0.0
    for k, wk in w.items():
        if k == "eq":
            out += wk * r_equity
        elif k == "re":
            out += wk * r_property
        else:
            out += wk * zero_return(k, y_before, y_after)
    return out


def annual_draws(b, N, seed):
    """N annual scenarios: change of the curve (sum of 12 monthly changes drawn at random with replacement) and annual
    returns of the assets (window of 252 consecutive days drawn at random in the history)."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(b.dC), (N, 12))
    dY = b.dC[idx].sum(axis=1)
    st = rng.integers(0, b.T - 252, N)
    ann = np.exp(b.cum[st + 252] - b.cum[st]) - 1
    return dY, ann


def surplus_change_1y(b, w, dY, ann):
    """change of the surplus (A − L) over one year, FULL revaluation: asset revalued, benefit of the year paid, remaining liability
    discounted on the shifted curve"""
    n = len(dY)
    out = np.zeros(n)
    S0 = b.A0 - b.L0
    for i in range(n):
        y1 = annual_rates(np.maximum(b.c0 + dY[i], 0.0))
        rb = asset_return(w, b.y0, y1, ann[i, :2].mean(), ann[i, 3])
        A1 = b.A0 * (1 + rb) - b.flows[0]
        L1 = present_value(b.flows[1:], y1[: len(b.flows) - 1])
        out[i] = (A1 - L1) - S0
    return out


def simulate_alm(b, w, N=1000, years=10, seed=11):
    """funding ratio A_k / L_k at the end of each year k = 0..years, for N paths (curve: random walk by bootstrap of the
    monthly changes; assets: annual windows of the history; deterministic benefits)"""
    rng = np.random.default_rng(seed)
    FR = np.zeros((N, years + 1))
    FR[:, 0] = b.A0 / b.L0
    for i in range(N):
        Ck = b.c0.copy()
        yk = b.y0.copy()
        A = b.A0
        for k in range(1, years + 1):
            Cn = np.maximum(Ck + b.dC[rng.integers(0, len(b.dC), 12)].sum(axis=0), 0.0)
            yn = annual_rates(Cn)
            s = rng.integers(0, b.T - 252)
            a = np.exp(b.cum[s + 252] - b.cum[s]) - 1
            rb = asset_return(w, yk, yn, a[:2].mean(), a[3])
            A = A * (1 + rb) - b.flows[k - 1]
            Lk = present_value(b.flows[k:], yn[: len(b.flows) - k])
            FR[i, k] = A / Lk
            Ck, yk = Cn, yn
    return FR


# ------------------------------------------------------------------------------------------------ simulated universe for shrinkage
def factor_universe(n, seed=0, k=3):
    """TRUE covariance of a universe of n assets with k factors (annualized): Σ = B Bᵀ + D"""
    rng = np.random.default_rng(seed)
    B = rng.normal(0.0, 0.10, (n, k)) + 0.10 * (np.arange(k) == 0)
    D = np.diag(rng.uniform(0.01, 0.04, n) ** 2 * 4)
    return B @ B.T + D


def shrinkage_experiment(n=60, T=120, reps=100, seed=1):
    """TRUE volatility (calculated with the true covariance) of the unconstrained minimum-variance portfolios built with the sample
    covariance and the shrunk covariance (Ledoit–Wolf), and of equal weights; average over `reps` samples of T observations."""
    from sklearn.covariance import LedoitWolf
    Sig = factor_universe(n, seed=seed)
    rng = np.random.default_rng(seed + 100)
    L = np.linalg.cholesky(Sig / 252)
    ones = np.ones(n)
    def mv(S):
        x = np.linalg.solve(S, ones)
        return x / x.sum()
    res = []
    for _ in range(reps):
        X = rng.normal(size=(T, n)) @ L.T
        w_emp = mv(np.cov(X.T))
        w_lw = mv(LedoitWolf().fit(X).covariance_)
        res.append([np.sqrt(w @ Sig @ w) for w in (w_emp, w_lw, ones / n, mv(Sig))])
    return np.array(res).mean(axis=0)            # sample, Ledoit–Wolf, equal weights, true optimum


# ------------------------------------------------------------------------------------------------ surplus: instruments and optimization
INSTR = [5, 10, 20, 30, "eq", "re"]
INSTR_NAMES = ["5-year zero", "10-year zero", "20-year zero", "30-year zero", "equities", "real estate"]


def instrument_pnl(b, dY, ann):
    """one-year gains in $ of each instrument for one unit of weight (that is, A0 × return), an N × 6 matrix, and the net change of the
    liability (L1 − L0 + benefit of the year), a vector of length N. The change of the surplus of an allocation w is X @ w − dliab."""
    n = len(dY)
    X = np.zeros((n, len(INSTR)))
    dl = np.zeros(n)
    for i in range(n):
        y1 = annual_rates(np.maximum(b.c0 + dY[i], 0.0))
        for j, k in enumerate(INSTR):
            if k == "eq":
                X[i, j] = b.A0 * ann[i, :2].mean()
            elif k == "re":
                X[i, j] = b.A0 * ann[i, 3]
            else:
                X[i, j] = b.A0 * zero_return(k, b.y0, y1)
        dl[i] = present_value(b.flows[1:], y1[: len(b.flows) - 1]) - b.L0 + b.flows[0]
    return X, dl


def weight_vector(w):
    """dict {5: .., 'eq': ..} -> vector in the order of INSTR"""
    return np.array([w.get(k, 0.0) for k in INSTR], float)


def surplus_min_variance(X, dl, long_only=True):
    """allocation with the smallest variance of the SURPLUS (weights add up to 1)"""
    Z = (X - X.mean(axis=0)) / 1e6                     # calculations in $ million (conditioning of the optimizer)
    Zl = (dl - dl.mean()) / 1e6
    n = X.shape[1]
    def f(w):
        r = Z @ w - Zl
        return float(r @ r) / len(r)
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1}]
    res = minimize(f, np.full(n, 1 / n), constraints=cons, bounds=[(0, 1)] * n if long_only else None, method="SLSQP",
                   options={"ftol": 1e-16, "maxiter": 500})
    return res.x


def surplus_frontier(X, dl, budgets):
    """for each budget of surplus standard deviation ($), the allocation with the largest mean gain (weights add up to 1, no short sales)"""
    Z = (X - X.mean(axis=0)) / 1e6
    Zl = (dl - dl.mean()) / 1e6
    mX = X.mean(axis=0) / 1e6
    n = X.shape[1]
    out = []
    w0 = surplus_min_variance(X, dl)
    for sb in budgets:
        cons = [{"type": "eq", "fun": lambda w: w.sum() - 1},
                {"type": "ineq", "fun": lambda w, sb=sb: (sb / 1e6) ** 2 - float(((Z @ w - Zl) ** 2).mean())}]
        res = minimize(lambda w: -(mX @ w), w0, constraints=cons, bounds=[(0, 1)] * n, method="SLSQP",
                       options={"ftol": 1e-12, "maxiter": 500})
        out.append(res.x)
        w0 = res.x
    return np.array(out)


def var_es(dS, var_level=0.995, es_level=0.99):
    """VaR and ES (positive = losses) of the change of the surplus"""
    var = -np.quantile(dS, 1 - var_level)
    threshold = np.quantile(dS, 1 - es_level)
    es = -dS[dS <= threshold].mean()
    return float(var), float(es)
