"""Toolbox for chapter 5 (survival analysis): the estimators, written by hand.

The book (sections 5.1 to 5.5) explains each estimator and quotes its results; this module contains their
full code, reused by the workbook (applications and exercises of chapter 5):

    import sys; sys.path.insert(0, "build")
    from tools_ch05 import *

Conventions: y = durations (months), d = 1 if the event (departure) is observed, 0 if the duration is right-censored.
"""
from math import gamma, log

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import minimize, minimize_scalar
from statsmodels.tools.numdiff import approx_hess3

def exp_log_likelihood(lam, y, d):
    return d.sum() * np.log(lam) - lam * y.sum()

def km_table(y, d):
    """Teaching version: one row per departure time, direct calculation."""
    y, d = np.asarray(y, float), np.asarray(d, int)
    rows, S, gw_sum = [], 1.0, 0.0
    for t in np.unique(y[d == 1]):
        n = int(np.sum(y >= t))                      # risk set: still there just before t
        dj = int(np.sum((y == t) & (d == 1)))        # departures at time t
        cj = int(np.sum((y == t) & (d == 0)))        # censored at time t (counted after the departures)
        S *= 1 - dj / n
        gw_sum += dj / (n * (n - dj)) if n > dj else np.inf
        rows.append((t, n, dj, cj, round(dj / n, 4), round(S, 4), round(gw_sum, 4)))
    return pd.DataFrame(rows, columns=["t_j", "n_j (at risk)", "d_j (departures)", "censored at t_j",
                                       "d_j/n_j", "S(t_j)", "Greenwood sum"])

def kaplan_meier(y, d, entry=None):
    """Vectorized Kaplan-Meier. Returns (t_j, n_j, d_j, S, greenwood_sum).
    entry: time of entry into observation (left truncation), 0 by default."""
    y, d = np.asarray(y, float), np.asarray(d, int)
    tj = np.unique(y[d == 1])
    y_sorted = np.sort(y)
    departures = np.sort(y[d == 1])
    left_before = np.searchsorted(y_sorted, tj, side="left")                 # customers out strictly before t_j
    entered_before = len(y) if entry is None else np.searchsorted(np.sort(np.asarray(entry, float)), tj, side="left")
    n = entered_before - left_before                                          # at risk: entered before t_j and not yet out
    dj = np.searchsorted(departures, tj, side="right") - np.searchsorted(departures, tj, side="left")
    S = np.cumprod(1 - dj / n)
    with np.errstate(divide="ignore"):
        gw = np.cumsum(dj / (n * (n - dj)))
    return tj, n, dj, S, gw

def surv_at(t, tj, S, before=1.0):
    """Value of the step function S at time t (before = value before the first departure)."""
    i = np.searchsorted(tj, t, side="right") - 1
    return before if i < 0 else S[i]

def intervals(t, tj, S, gw, z=1.959964):
    s, g = surv_at(t, tj, S), surv_at(t, tj, gw, before=0.0)
    se = s * np.sqrt(g)
    plain = (s - z * se, s + z * se)
    log_ = (s * np.exp(-z * np.sqrt(g)), s * np.exp(z * np.sqrt(g)))
    expo = np.exp(z * np.sqrt(g) / abs(np.log(s)))
    loglog = (s ** expo, s ** (1 / expo))
    return s, plain, log_, loglog

def rmst(tj, S, tau):
    """Area under the step curve from 0 to tau."""
    bounds = np.concatenate([[0.0], tj[tj < tau], [tau]])
    values = np.concatenate([[1.0], S[tj < tau]])
    return float(np.sum(values * np.diff(bounds)))

def logrank(y, d, group):
    """Log-rank test for K groups. Returns (observed, expected, chi2, df, p)."""
    y, d, group = np.asarray(y, float), np.asarray(d, int), np.asarray(group)
    levels = np.unique(group)
    K = len(levels)
    O, E, V = np.zeros(K), np.zeros(K), np.zeros((K, K))
    for t in np.unique(y[d == 1]):
        r = np.array([np.sum((y >= t) & (group == g)) for g in levels], float)
        o = np.array([np.sum((y == t) & (d == 1) & (group == g)) for g in levels], float)
        n_, dj_ = r.sum(), o.sum()
        O += o
        E += dj_ * r / n_
        if n_ > 1:
            V += dj_ * (n_ - dj_) / (n_ - 1) * (np.diag(r) / n_ - np.outer(r, r) / n_**2)
    x = (O - E)[:-1]
    chi2 = float(x @ np.linalg.solve(V[:-1, :-1], x))
    return O, E, chi2, K - 1, stats.chi2.sf(chi2, K - 1)

def score_info(beta, y, d, x):
    """Score U(beta) and information I(beta) for one covariate: loop over the departures."""
    U = I = 0.0
    for i in np.where(d == 1)[0]:
        R = y >= y[i]                                     # risk set
        w = np.exp(beta * x[R])
        m = (w * x[R]).sum() / w.sum()                    # weighted mean of x in R
        v = (w * x[R] ** 2).sum() / w.sum() - m**2        # weighted variance
        U += x[i] - m
        I += v
    return U, I

def cox_ph(y, d, X):
    """Cox model by maximum partial likelihood (ties: Breslow).
    y: durations, d: 1 = departure, X: n x p matrix.  Returns a dictionary."""
    y, d, X = np.asarray(y, float), np.asarray(d, int), np.asarray(X, float)
    order = np.argsort(-y, kind="stable")
    ys, Xs = y[order], X[order]                                   # customers sorted by DECREASING duration
    tj = np.unique(y[d == 1])                                     # distinct departure times
    rank = np.searchsorted(-ys, -tj, side="right")                # number of customers with y >= t_j: their risk set
    dj = np.array([np.sum((y == t) & (d == 1)) for t in tj])      # departures at each time
    sx = np.array([X[(y == t) & (d == 1)].sum(axis=0) for t in tj])

    def sums(beta):
        w = np.exp(Xs @ beta)
        s0 = np.cumsum(w)[rank - 1]                                                # sum of the relative hazards in R_j
        s1 = np.cumsum(w[:, None] * Xs, axis=0)[rank - 1]                          # sum of w x
        s2 = np.cumsum(w[:, None, None] * Xs[:, :, None] * Xs[:, None, :], axis=0)[rank - 1]
        return s0, s1, s2

    def neg_ll(beta):
        s0, _, _ = sums(beta)
        return -((sx @ beta).sum() - (dj * np.log(s0)).sum())

    def neg_score(beta):
        s0, s1, _ = sums(beta)
        return -(sx.sum(axis=0) - (dj[:, None] * s1 / s0[:, None]).sum(axis=0))

    res = minimize(neg_ll, np.zeros(X.shape[1]), jac=neg_score, method="BFGS")
    beta = res.x
    s0, s1, s2 = sums(beta)
    info = (dj[:, None, None] * (s2 / s0[:, None, None] - s1[:, :, None] * s1[:, None, :] / s0[:, None, None] ** 2)).sum(axis=0)
    return {"beta": beta, "cov": np.linalg.inv(info), "info": info, "ll": -res.fun,
            "ll0": -neg_ll(np.zeros(X.shape[1])), "tj": tj, "dj": dj, "s0": s0}

def test_ph(y, d, X, fit):
    """Score test of proportional hazards (Grambsch-Therneau), g(t) = rank of the duration."""
    y, d, X, beta, V = np.asarray(y, float), np.asarray(d, int), np.asarray(X, float), fit["beta"], fit["cov"]
    ev = np.where(d == 1)[0]
    g = stats.rankdata(y)[ev]
    g = g - g.mean()
    w = np.exp(X @ beta)
    order = np.argsort(-y, kind="stable")
    ys, Xs, ws = y[order], X[order], w[order]
    pos = np.searchsorted(-ys, -y[ev], side="right") - 1                  # end of the risk set of each departure
    s0 = np.cumsum(ws)[pos]
    m1 = np.cumsum(ws[:, None] * Xs, axis=0)[pos] / s0[:, None]
    cov = np.cumsum(ws[:, None, None] * Xs[:, :, None] * Xs[:, None, :], axis=0)[pos] / s0[:, None, None] - m1[:, :, None] * m1[:, None, :]
    R = X[ev] - m1                                                          # Schoenfeld residuals (unscaled)
    U = (g[:, None] * R).sum(axis=0)                                        # score of the time-dependent coefficients
    Ibt = (g[:, None, None] * cov).sum(axis=0)
    Itt = (g[:, None, None] ** 2 * cov).sum(axis=0)
    Schur = Itt - Ibt.T @ V @ Ibt                                           # "net" information (beta is re-estimated)
    chi2_j = np.array([U[j] ** 2 / Schur[j, j] for j in range(X.shape[1])])
    chi2_glob = float(U @ np.linalg.solve(Schur, U))
    return chi2_j, chi2_glob

def concordance_index(y, d, eta):
    """Harrell's C: share of comparable pairs in the right order (tied scores count for 1/2)."""
    y, d, eta = np.asarray(y), np.asarray(d), np.asarray(eta)
    concordant = ties = total = 0
    for i in np.where(d == 1)[0]:
        longer = y > y[i]                                      # customers observed longer than i
        total += longer.sum()
        concordant += (eta[longer] < eta[i]).sum()              # i has a higher risk score: right order
        ties += (eta[longer] == eta[i]).sum()
    return (concordant + 0.5 * ties) / total

def aft_log_likelihood(theta, y, d, X, dist):
    """theta = (gamma_0..gamma_p, ln sigma). Returns the log-likelihood (with right censoring)."""
    gam, sigma = theta[:-1], np.exp(theta[-1])
    z = (np.log(y) - X @ gam) / sigma
    if dist == "weibull":
        lf, ls = z - np.exp(z), -np.exp(z)
    elif dist == "lognormal":
        lf, ls = stats.norm.logpdf(z), stats.norm.logsf(z)
    elif dist == "loglogistic":
        lf, ls = z - 2 * np.log1p(np.exp(z)), -np.log1p(np.exp(z))
    return np.sum(d * (lf - np.log(sigma) - np.log(y)) + (1 - d) * ls)

def fit_aft(dist, y, d, X, fixed_sigma=None):
    """Maximum likelihood. fixed_sigma=1 gives the exponential (Weibull with sigma = 1)."""
    p = X.shape[1]
    if fixed_sigma is None:
        f = lambda t: -aft_log_likelihood(t, y, d, X, dist)
        t0 = np.concatenate([[np.log(y.mean())], np.zeros(p - 1), [0.0]])
    else:
        f = lambda t: -aft_log_likelihood(np.concatenate([t, [np.log(fixed_sigma)]]), y, d, X, dist)
        t0 = np.concatenate([[np.log(y.mean())], np.zeros(p - 1)])
    r = minimize(f, t0, method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-11, "maxiter": 20000, "maxfev": 20000})
    r = minimize(f, r.x, method="BFGS")                                   # refinement
    H = approx_hess3(r.x, f)
    return {"theta": r.x, "cov": np.linalg.inv(H), "ll": -r.fun, "k": len(r.x)}

def aft_survival(t, mu, sigma, dist):
    z = (np.log(t) - mu) / sigma
    return {"weibull": lambda: np.exp(-np.exp(z)), "lognormal": lambda: stats.norm.sf(z), "loglogistic": lambda: 1 / (1 + np.exp(z))}[dist]()

def marginal_survival(t_grid, theta, dist, Xmat):
    mu, sg = Xmat @ theta[:-1], np.exp(theta[-1])
    return np.array([aft_survival(t, mu, sg, dist).mean() for t in t_grid])

def km_simple(t, dd):
    tj = np.unique(t[dd == 1])
    ys, ev = np.sort(t), np.sort(t[dd == 1])
    n_ = len(t) - np.searchsorted(ys, tj, side="left")
    dj_ = np.searchsorted(ev, tj, side="right") - np.searchsorted(ev, tj, side="left")
    return tj, np.cumprod(1 - dj_ / n_)

def cumulative_incidence(t, cause):
    """Aalen-Johansen. t: durations, cause: 0 = censored, 1, 2, ... Returns (times, overall survival, [CIF of each cause])."""
    t, cause = np.asarray(t, float), np.asarray(cause, int)
    tj = np.unique(t[cause > 0])
    ys = np.sort(t)
    n_ = len(t) - np.searchsorted(ys, tj, side="left")                          # risk set
    causes = sorted(set(cause[cause > 0]))
    dk = [np.array([np.sum((t == u) & (cause == k)) for u in tj]) for k in causes]
    S = np.cumprod(1 - sum(dk) / n_)                                            # overall survival (all-cause Kaplan-Meier)
    S_before = np.concatenate([[1.0], S[:-1]])                                  # S(t_j^-)
    return tj, S, [np.cumsum(S_before * d_ / n_) for d_ in dk]
