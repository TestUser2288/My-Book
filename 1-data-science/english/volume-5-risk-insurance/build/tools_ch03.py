"""Tools for chapter 3 (risk measures, stress tests), called from hidden blocks of the book and the workbook.

Contents: loading the returns, VaR/ES (normal, historical, Monte Carlo, EWMA, filtered GARCH), the Kupiec and Christoffersen tests,
the binomial traffic light, pricing bonds on a yield curve, the aggregate loss of a frequency-severity model.
Everything is deterministic (seeds are passed as arguments).
"""
import os

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")
ASSETS = ["equities_A", "equities_B", "bonds", "real_estate", "commodities"]
WEIGHTS = np.array([0.35, 0.15, 0.30, 0.10, 0.10])     # example portfolio (sums to 1)
VALUE = 100.0                                          # millions of dollars


def num(key, value, fmt=".2f"):
    """prints "NUM key value": a trace of the numbers quoted in the prose (hidden blocks only)."""
    print(f"NUM {key} {format(value, fmt)}")


def load_market():
    """(returns, regimes); returns indexed by date, regimes aligned."""
    r = pd.read_csv(os.path.join(DATA, "market_returns.csv"), parse_dates=["date"]).set_index("date")
    v = pd.read_csv(os.path.join(DATA, "market_truth.csv"), parse_dates=["date"]).set_index("date")
    return r, v["regime"]


def portfolio_losses(r, weights=WEIGHTS, value=VALUE):
    """daily loss ($ million, positive = loss) of a portfolio with constant weights."""
    return -(r[ASSETS].values @ weights) * value


# ----------------------------------------------------------------------------- VaR and ES of a sample of losses
def hist_var(losses, alpha=0.99):
    """empirical quantile of the loss at level alpha (definition: smallest x such that F(x) >= alpha)."""
    p = np.sort(np.asarray(losses))
    k = int(np.ceil(alpha * len(p))) - 1
    return float(p[k])


def hist_es(losses, alpha=0.99):
    """mean of the losses beyond the VaR (in the broad sense: losses >= VaR)."""
    p = np.asarray(losses)
    v = hist_var(p, alpha)
    return float(p[p >= v].mean())


def normal_var(mu, sigma, alpha=0.99):
    """loss ~ N(mu, sigma^2): VaR = mu + sigma z_alpha."""
    return float(mu + sigma * stats.norm.ppf(alpha))


def normal_es(mu, sigma, alpha=0.99):
    """ES of a normal distribution: mu + sigma phi(z_alpha)/(1-alpha)."""
    z = stats.norm.ppf(alpha)
    return float(mu + sigma * stats.norm.pdf(z) / (1 - alpha))


def student_var(mu, sigma, nu, alpha=0.99):
    """loss with a Student distribution (rescaled so that its standard deviation is sigma): VaR."""
    t = stats.t.ppf(alpha, nu) * np.sqrt((nu - 2) / nu)
    return float(mu + sigma * t)


def student_es(mu, sigma, nu, alpha=0.99):
    """ES of a Student distribution standardized to variance 1: closed-form formula."""
    q = stats.t.ppf(alpha, nu)
    es = stats.t.pdf(q, nu) / (1 - alpha) * (nu + q * q) / (nu - 1)
    return float(mu + sigma * es * np.sqrt((nu - 2) / nu))


def ewma_vol(losses, alpha=0.99, lam=0.94):
    """one-day volatility by EWMA of the variance (mean assumed to be zero); returns the series sigma_t forecast for t+1."""
    p = np.asarray(losses)
    s2 = np.empty(len(p) + 1)
    s2[0] = p[:50].var()
    for t in range(len(p)):
        s2[t + 1] = lam * s2[t] + (1 - lam) * p[t] ** 2
    return np.sqrt(s2[1:])


def filtered_garch(training_losses, test_losses):
    """Fits a GARCH(1,1) with Student innovations on the training period, then FILTERS the volatility on the test period (frozen parameters).

    Returns (forecast_sigma, nu, params); forecast_sigma[i] is the volatility forecast for day i of the test, known at the end of day i-1.
    """
    from arch import arch_model

    a = np.asarray(training_losses) * 1.0
    am = arch_model(a, mean="Zero", vol="GARCH", p=1, q=1, dist="t", rescale=False)
    res = am.fit(disp="off")
    om, al, be = res.params["omega"], res.params["alpha[1]"], res.params["beta[1]"]
    nu = float(res.params["nu"])
    h = float(res.conditional_volatility[-1] ** 2)
    x_prev = a[-1]
    h = om + al * x_prev ** 2 + be * h
    t_ = np.asarray(test_losses)
    out = np.empty(len(t_))
    for i in range(len(t_)):
        out[i] = np.sqrt(h)
        h = om + al * t_[i] ** 2 + be * h
    return out, nu, (om, al, be)


# ----------------------------------------------------------------------------- backtests
def kupiec(n_exc, n, p):
    """Kupiec's likelihood ratio test (proportion of failures): (statistic, p-value)."""
    x = n_exc
    if x == 0:
        lr = -2 * n * np.log(1 - p)
    elif x == n:
        lr = -2 * n * np.log(p)
    else:
        pi = x / n
        lr = -2 * ((n - x) * np.log(1 - p) + x * np.log(p) - (n - x) * np.log(1 - pi) - x * np.log(pi))
    return float(lr), float(1 - stats.chi2.cdf(lr, 1))


def christoffersen_ind(exc):
    """Christoffersen's independence test on a 0/1 series of exceptions: (statistic, p-value)."""
    e = np.asarray(exc).astype(int)
    a, b = e[:-1], e[1:]
    n00 = int(((a == 0) & (b == 0)).sum()); n01 = int(((a == 0) & (b == 1)).sum())
    n10 = int(((a == 1) & (b == 0)).sum()); n11 = int(((a == 1) & (b == 1)).sum())
    pi01 = n01 / max(n00 + n01, 1); pi11 = n11 / max(n10 + n11, 1); pi = (n01 + n11) / max(n00 + n01 + n10 + n11, 1)

    def ll(pr, k1, k0):
        out = 0.0
        if k1 > 0:
            out += k1 * np.log(pr)
        if k0 > 0:
            out += k0 * np.log(1 - pr)
        return out
    l0 = ll(pi, n01 + n11, n00 + n10)
    l1 = ll(pi01, n01, n00) + ll(pi11, n11, n10)
    lr = -2 * (l0 - l1)
    return float(lr), float(1 - stats.chi2.cdf(lr, 1))


def traffic_light_zones(n=250, p=0.01):
    """binomial B(n, p): cumulative probability and zone (threshold convention: green if below 95%, yellow if below 99.99%, red otherwise)."""
    k = np.arange(0, 16)
    cum = stats.binom.cdf(k, n, p)
    zone = np.where(cum < 0.95, "green", np.where(cum < 0.9999, "yellow", "red"))
    return pd.DataFrame({"exceptions": k, "cumulative_prob": cum, "zone": zone})


# ----------------------------------------------------------------------------- bonds and yield curve
MATS = np.array([0.25, 1, 2, 3, 5, 7, 10, 20, 30])


def curve_at(month, curve=None):
    """zero-coupon rates (treated as annual rates), interpolated linearly between the maturities of the file, for a given month."""
    if curve is None:
        curve = pd.read_csv(os.path.join(DATA, "yield_curve.csv"))
    row = curve[curve["month"] == month].iloc[0, 1:].values.astype(float)
    return lambda t: np.interp(t, MATS, row)


def bond_price(coupon, maturity, rate_fn, face=100.0, shock=lambda t: 0.0):
    """price of a bond with annual coupons, discounted on the (annual) zero curve + shock(t)."""
    t = np.arange(1, maturity + 1, dtype=float)
    flows = np.full(len(t), coupon * face)
    flows[-1] += face
    d = (1 + np.array([rate_fn(x) + shock(x) for x in t])) ** (-t)
    return float((flows * d).sum())


# ----------------------------------------------------------------------------- aggregate loss (frequency-severity)
def aggregate_loss_mc(lam, draw_severity, n_sim=2000, seed=0):
    """simulates n_sim years: N ~ Poisson(lam), sum of N severities drawn by `draw_severity(rng, n)` (grouped draws, fast)."""
    rng = np.random.default_rng(seed)
    nn = rng.poisson(lam, n_sim)
    sev = draw_severity(rng, int(nn.sum()))
    idx = np.repeat(np.arange(n_sim), nn)
    return np.bincount(idx, weights=sev, minlength=n_sim)


# ----------------------------------------------------------------------------- operational loss distribution (LDA)
def fit_lda(x, threshold=100000.0):
    """body: lognormal truncated at the threshold (parameters of ln x on the body); tail: generalized Pareto on the excesses.
    Returns (mu, sigma, xi, scale, tail_prob)."""
    x = np.asarray(x, float)
    body = x[x <= threshold]
    excess = x[x > threshold] - threshold
    xi, _, sc = stats.genpareto.fit(excess, floc=0)
    return float(np.log(body).mean()), float(np.log(body).std()), float(xi), float(sc), len(excess) / len(x)


def draw_lda(rng, k, par, threshold=100000.0, cap=None):
    """draws k losses from the fitted model; `cap` limits each loss (assumption of a maximum plausible loss)."""
    mu, sg, xi, sc, pq = par
    tail = rng.random(k) < pq
    top = stats.norm.cdf((np.log(threshold) - mu) / sg)
    body = np.exp(mu + sg * stats.norm.ppf(rng.random(k) * top))        # lognormal truncated at the threshold (inversion)
    g = threshold + sc / xi * ((1 - rng.random(k)) ** (-xi) - 1)
    out = np.where(tail, g, body)
    return np.minimum(out, cap) if cap else out


def euler_contributions(asset_returns, weights=WEIGHTS):
    """contribution of each asset to the standard deviation of the portfolio (as a share of the total, sums to 1)."""
    S = np.cov(np.asarray(asset_returns).T)
    sp = np.sqrt(weights @ S @ weights)
    return weights * (S @ weights) / sp ** 2


# ----------------------------------------------------------------------------- rolling backtest of four methods
def rolling_vars(L, start=1000, alpha=0.99, window=500, garch_step=250, garch_window=1000):
    """one-day VaR forecast for days start..end-1 by four methods; returns a dict name -> (var, es)."""
    L = np.asarray(L)
    n = len(L) - start
    z = stats.norm.ppf(alpha)
    out = {}
    h = np.array([hist_var(L[t - window:t], alpha) for t in range(start, len(L))])
    eh = np.array([hist_es(L[t - window:t], alpha) for t in range(start, len(L))])
    out["historical"] = (h, eh)
    mu_sd = [(L[t - window:t].mean(), L[t - window:t].std()) for t in range(start, len(L))]
    out["normal"] = (np.array([normal_var(m, s, alpha) for m, s in mu_sd]), np.array([normal_es(m, s, alpha) for m, s in mu_sd]))
    ew = ewma_vol(L)
    sig = np.array([ew[t - 1] for t in range(start, len(L))])
    out["EWMA"] = (z * sig, sig * stats.norm.pdf(z) / (1 - alpha))
    gv, ge = np.empty(n), np.empty(n)
    for s in range(0, n, garch_step):
        a = L[start + s - garch_window:start + s]
        b = L[start + s:start + min(s + garch_step, n)]
        sg, nu, _ = filtered_garch(a, b)
        gv[s:s + len(b)] = [student_var(0, x, nu, alpha) for x in sg]
        ge[s:s + len(b)] = [student_es(0, x, nu, alpha) for x in sg]
    out["GARCH-Student"] = (gv, ge)
    return out


def pinball_loss(L, v, alpha=0.99):
    """mean pinball (quantile) loss of a quantile forecast: the smaller, the better."""
    u = np.asarray(L) - np.asarray(v)
    return float(np.mean(u * (alpha - (u < 0))))
