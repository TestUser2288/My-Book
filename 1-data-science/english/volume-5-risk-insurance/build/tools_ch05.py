"""Chapter 5 tools (life insurance): life tables, Gompertz–Makeham, actuarial values, Lee–Carter.
Shared by the book (hidden blocks or short calls) and the workbook. Written in numpy/scipy: no actuarial library is installed."""
import os
import numpy as np
import pandas as pd
from scipy.optimize import minimize

DATA = os.environ.get("DATA", "data")
AGES = np.arange(100)
YEARS = np.arange(1980, 2020)


def load():
    """population (m, exposures, deaths by age × year and sex)"""
    d = pd.read_csv(os.path.join(DATA, "population_mortality.csv"))
    d["m"] = d["deaths"] / d["exposure"]
    return d


def surface(d, sex, col="m"):
    """matrix of ages (rows) × years (columns)"""
    return d[d["sex"] == sex].pivot(index="age", columns="year", values=col)


def truth():
    v = pd.read_csv(os.path.join(DATA, "mortality_truth.csv"))
    kt = pd.read_csv(os.path.join(DATA, "mortality_true_kt.csv")).set_index("year")
    ax = {s: v[v["sex"] == s].set_index("age")["ax"].to_numpy() for s in "FM"}
    bx = v[v["sex"] == "F"].set_index("age")["bx"].to_numpy()
    return ax, bx, kt


def true_m(sex, year):
    """true central rates of the year (programmed truth)"""
    ax, bx, kt = truth()
    return np.exp(ax[sex] + bx * kt.loc[year, "kt_" + sex])


def q_from_m(m):
    """probability of dying within the year, with a constant force of mortality over the year: q = 1 − exp(−m)"""
    return 1.0 - np.exp(-np.asarray(m, float))


def life_table(q, radix=100000.0):
    """table built from the q_x (ages 0..ω−1, q_ω−1 = 1 recommended): l_x, d_x, L_x (years lived in [x, x+1)) and e_x"""
    q = np.asarray(q, float)
    l = np.concatenate([[radix], radix * np.cumprod(1 - q)])
    dx = l[:-1] - l[1:]
    L = (l[:-1] + l[1:]) / 2
    e = np.cumsum(L[::-1])[::-1] / l[:-1]
    return pd.DataFrame({"age": np.arange(len(q)), "q": q, "l": l[:-1], "d": dx, "L": L, "e": e})


# ---------------------------------------------------------------- Gompertz–Makeham: μ(x) = A + B exp(c·x)
def gm_mu(x, p):
    A, B, c = np.exp(p[0]), np.exp(p[1]), np.exp(p[2])      # positive parameters: we optimize their logarithms
    return A + B * np.exp(c * np.asarray(x, float))


def gm_fit(ages, deaths, expo, p0=(-8.0, -10.0, -2.3)):
    """Poisson maximum likelihood: D_x ~ Poisson(E_x · m_x), m_x = integral of μ over [x, x+1) ≈ μ(x+½)"""
    ages = np.asarray(ages, float)

    def nll(p):
        m = gm_mu(ages + 0.5, p)
        return float(np.sum(expo * m - deaths * np.log(m)))
    r = minimize(nll, np.asarray(p0), method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 4000})
    return r.x


def extend(q, p_gm, omega=120, start=95):
    """extends a table of q_x beyond age 99 with Gompertz–Makeham (fitted on adult ages); q_{ω−1} = 1"""
    q = list(np.asarray(q, float)[:start + 5])
    for x in range(len(q), omega):
        q.append(float(q_from_m(gm_mu(x + 0.5, p_gm))))
    q = np.minimum(np.array(q), 1.0)
    q[-1] = 1.0
    return q


# ---------------------------------------------------------------- portfolio: one row per contract-year
def policy_year_rows(pf):
    """Rebuilds, for each contract, the years of the 2015–2019 window in which it is in force.
    exposure_2015_2019 = number of complete years before death + 0.5 for the year of death: the rank of the year of death follows from it."""
    rows = []
    for r in pf.itertuples(index=False):
        start = max(r.issue_year, 2015)
        n = max(0, min(5, 2019 - start + 1))
        if r.deaths == 1:
            n = int(round(r.exposure_2015_2019 - 0.5)) + 1
        for j in range(n):
            yr = start + j
            last = (r.deaths == 1 and j == n - 1)
            rows.append((r.contract_id, r.sex, r.contract, r.sum_insured, yr, r.issue_age + (yr - r.issue_year),
                         0.5 if last else 1.0, 1 if last else 0))
    return pd.DataFrame(rows, columns=["contract_id", "sex", "contract", "sum_insured", "year", "age", "expo", "deaths"])


def ae_ci(deaths, expected, level=0.95):
    """actual-to-expected ratio and exact Poisson interval (Garwood) for the number of deaths, `expected` assumed known"""
    from scipy.stats import chi2
    a = (1 - level) / 2
    low = chi2.ppf(a, 2 * deaths) / 2 if deaths > 0 else 0.0
    high = chi2.ppf(1 - a, 2 * (deaths + 1)) / 2
    return deaths / expected, low / expected, high / expected


# ---------------------------------------------------------------- actuarial mathematics
def actuarial_values(q, i, start=0):
    """backward recursions: A_x (benefit of 1 paid at the end of the year of death), ä_x (annuity of 1 paid in advance while the insured is alive).
    q: vector of q_x from age 0 to ω−1 (last q = 1). Returns (A, a)."""
    q = np.asarray(q, float)
    v = 1.0 / (1.0 + i)
    n = len(q)
    A = np.zeros(n + 1)
    a = np.zeros(n + 1)
    for x in range(n - 1, -1, -1):
        A[x] = v * q[x] + v * (1 - q[x]) * A[x + 1]
        a[x] = 1.0 + v * (1 - q[x]) * a[x + 1]
    return A[:-1], a[:-1]


def term_values(q, i, x, n):
    """A^1_{x:n} (benefit of 1 if death occurs before x+n) and ä_{x:n} (temporary annuity in advance), by recursion over n years"""
    v = 1.0 / (1.0 + i)
    A, a = 0.0, 0.0
    for k in range(n - 1, -1, -1):
        A = v * q[x + k] + v * (1 - q[x + k]) * A
        a = 1.0 + v * (1 - q[x + k]) * a
    return A, a


def prospective_reserve(q, i, x, n, benefit, premium, t):
    """policy reserve of an n-year term insurance at time t (just before the premium due at t):  tV = benefit·A^1_{x+t:n−t} − premium·ä_{x+t:n−t}"""
    A, a = term_values(q, i, x + t, n - t)
    return benefit * A - premium * a


# ---------------------------------------------------------------- Lee–Carter
def lc_fit(M):
    """M: matrix of central rates (ages × years). ln m = a_x + b_x k_t; constraints Σ b_x = 1, Σ k_t = 0. Fitted by SVD."""
    L = np.log(M.to_numpy())
    ax = L.mean(axis=1)
    U, S, Vt = np.linalg.svd(L - ax[:, None], full_matrices=False)
    b, k = U[:, 0], S[0] * Vt[0]
    s = b.sum()
    b, k = b / s, k * s
    return ax, b, k, S


def lc_refit(ax, bx, kt, deaths, expo):
    """Lee–Carter step 2: k_t is re-estimated so that predicted deaths equal observed deaths (year by year)"""
    from scipy.optimize import brentq
    kt2 = kt.copy()
    for t in range(len(kt)):
        f = lambda k: np.sum(expo[:, t] * np.exp(ax + bx * k)) - deaths[:, t].sum()
        kt2[t] = brentq(f, kt[t] - 20, kt[t] + 20)
    return kt2


def drift_sigma(kt):
    """random walk with drift: k_{t+1} = k_t + δ + σ ε; δ = (k_T − k_1)/(T−1), σ = standard deviation of the increments"""
    dk = np.diff(kt)
    return (kt[-1] - kt[0]) / (len(kt) - 1), dk.std(ddof=1)


def lc_project(ax, bx, kt, horizon, n_sim, delta, sigma, rng):
    """simulates n_sim paths of k_t over `horizon` years; returns the future k values (n_sim × horizon)"""
    eps = rng.normal(0, sigma, (n_sim, horizon))
    return kt[-1] + np.cumsum(delta + eps, axis=1)
