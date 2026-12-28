"""Tools for chapter 2 (actuarial modeling), shared by the book (hidden blocks) and the workbook.

Everything is written by hand (numpy / pandas / statsmodels): chain ladder, Mack, Bornhuetter-Ferguson, ODP bootstrap,
Bühlmann-Straub credibility, ordered Lorenz curve and pricing Gini index.
"""
import numpy as np
import pandas as pd

ZONES = ["Zone A", "Zone B", "Zone C", "Zone D", "Zone E", "Zone F"]


# ----------------------------------------------------------------------------------------------- data
def load_policies(folder="data"):
    p = pd.read_csv(f"{folder}/auto_policies.csv")
    s = pd.read_csv(f"{folder}/auto_claims.csv")
    p["age_class"] = pd.cut(p["driver_age"], [17, 24, 29, 39, 49, 59, 69, 120],
                            labels=["18-24", "25-29", "30-39", "40-49", "50-59", "60-69", "70+"]).astype(str)
    p["bm_class"] = pd.cut(p["bonus_malus"], [0, 60, 80, 100, 120, 200], labels=["<=60", "61-80", "81-100", "101-120", ">120"]).astype(str)
    return p, s


def cost_by_policy(p, s, cap=None):
    """Adds to `p` the total cost of each policy (each claim capped at `cap` if one is given)."""
    m = s["amount"].clip(upper=cap) if cap else s["amount"]
    tot = m.groupby(s["policy_id"]).sum()
    q = p.copy()
    q["cost"] = q["policy_id"].map(tot).fillna(0.0)
    return q


# ----------------------------------------------------------------------------------------------- judging a tariff
def lorenz_gini(premium, cost, expo, seed=0):
    """Ordered Lorenz curve (Frees): contracts are sorted from the least to the most risky by predicted premium per unit
    of exposure (ties broken at random, fixed seed); returns (cumulative share of exposure, cumulative share of cost,
    Gini index = 2 x area between the diagonal and the curve)."""
    r = np.asarray(premium, float) / np.asarray(expo, float)
    premium, cost, expo = np.asarray(premium, float), np.asarray(cost, float), np.asarray(expo, float)
    perm = np.random.default_rng(seed).permutation(len(r))
    premium, cost, expo, r = premium[perm], cost[perm], expo[perm], r[perm]
    o = np.argsort(r, kind="stable")
    e = np.cumsum(expo[o]) / expo.sum()
    c = np.cumsum(cost[o]) / cost.sum()
    x = np.concatenate([[0], e]); y = np.concatenate([[0], c])
    area = np.sum((x[1:] - x[:-1]) * (y[1:] + y[:-1]) / 2)
    return x, y, float(1 - 2 * area)


def decile_lift(premium, cost, expo, k=10):
    """By classes of equal exposure (sorted by predicted premium per unit of exposure): predicted and observed per unit of exposure."""
    r = premium / expo
    o = np.argsort(r, kind="stable")
    e = np.cumsum(expo[o]) / expo.sum()
    cl = np.minimum((e * k - 1e-12).astype(int), k - 1)
    d = pd.DataFrame({"cl": cl, "premium": premium[o], "cost": cost[o], "expo": expo[o]}).groupby("cl").sum()
    return pd.DataFrame({"predicted": d["premium"] / d["expo"], "observed": d["cost"] / d["expo"], "expo": d["expo"]})


def poisson_deviance(y, mu, w=None):
    """Poisson deviance (sum): 2 Σ [y ln(y/μ) − (y − μ)]."""
    y = np.asarray(y, float); mu = np.asarray(mu, float)
    t = np.where(y > 0, y * np.log(np.where(y > 0, y, 1) / mu), 0.0) - (y - mu)
    return float(2 * np.sum(t if w is None else w * t))


# ----------------------------------------------------------------------------------------------- triangles
def cumulative_triangle(df, col="cumulative_payment"):
    """Long DataFrame -> matrix (years x delays) with NaN in the unknown part."""
    return df.pivot(index="accident_year", columns="delay", values=col)


def chain_ladder_factors(C, exclude_diagonal=None):
    """Development factors f_j = Σ_i C_{i,j+1} / Σ_i C_{i,j} (volume-weighted), over the years where C_{i,j+1} is known.
    `exclude_diagonal`: calendar index (i + j + 1) to leave out of the calculation (cells of a doubtful diagonal)."""
    C = np.asarray(C, float)
    n, m = C.shape
    f = np.ones(m - 1)
    for j in range(m - 1):
        idx = [i for i in range(n) if not np.isnan(C[i, j + 1])]
        if exclude_diagonal is not None:
            idx = [i for i in idx if i + j + 1 != exclude_diagonal]
        f[j] = C[idx, j + 1].sum() / C[idx, j].sum()
    return f


def project(C, f, f_tail=1.0):
    """Completes the triangle by chain ladder; returns (projected square, ultimate per year). The tail multiplies the last cumulative amount."""
    C = np.asarray(C, float).copy()
    n, m = C.shape
    for i in range(n):
        last = int(np.max(np.where(~np.isnan(C[i]))[0]))
        for j in range(last, m - 1):
            C[i, j + 1] = C[i, j] * f[j]
    ult = C[:, -1] * f_tail
    return C, ult


def tail_factor(f, start=4, horizon=60):
    """Tail factor by extrapolation: we fit log(f_j − 1) = a + b·j on the delays j ≥ `start`, then extend the geometric
    decay beyond the last observed delay. Returns (tail factor, decay rate e^b)."""
    f = np.asarray(f, float)
    j = np.arange(len(f))
    sel = j >= start
    b, a = np.polyfit(j[sel], np.log(f[sel] - 1), 1)
    fut = np.arange(len(f), len(f) + horizon)
    return float(np.prod(1 + np.exp(a + b * fut))), float(np.exp(b))


def latest_cumulative(C):
    C = np.asarray(C, float)
    return np.array([C[i, np.max(np.where(~np.isnan(C[i]))[0])] for i in range(C.shape[0])])


def mack(C, f=None):
    """Mack's (1993) mean squared error of prediction for the reserves, per year and in total (tail = 1).
    Returns a DataFrame (reserve, std_error), the total standard error and the variances sigma²_k."""
    C = np.asarray(C, float)
    n, m = C.shape
    if f is None:
        f = chain_ladder_factors(C)
    sig2 = np.zeros(m - 1)
    for j in range(m - 1):
        idx = [i for i in range(n) if not np.isnan(C[i, j + 1])]
        r = C[idx, j + 1] / C[idx, j] - f[j]
        if len(idx) > 1:
            sig2[j] = np.sum(C[idx, j] * r ** 2) / (len(idx) - 1)
    # last factor: Mack's extrapolation
    if m >= 3 and sig2[m - 2] == 0:
        sig2[m - 2] = min(sig2[m - 3] ** 2 / sig2[m - 4], sig2[m - 4], sig2[m - 3]) if sig2[m - 4] > 0 else sig2[m - 3]
    Cp, ult = project(C, f)
    dc = latest_cumulative(C)
    res = ult - dc
    mse = np.zeros(n)
    for i in range(n):
        last = int(np.max(np.where(~np.isnan(C[i]))[0]))
        s = 0.0
        for k in range(last, m - 1):
            s += sig2[k] / f[k] ** 2 * (1 / Cp[i, k] + 1 / np.nansum(C[: n - k - 1, k]))
        mse[i] = ult[i] ** 2 * s
    # covariance between years (Mack's formula)
    tot = mse.sum()
    for i in range(n):
        di = int(np.max(np.where(~np.isnan(C[i]))[0]))
        for l in range(i + 1, n):
            s = 0.0
            for k in range(di, m - 1):
                s += sig2[k] / f[k] ** 2 / np.nansum(C[: n - k - 1, k])
            tot += 2 * ult[i] * ult[l] * s
    out = pd.DataFrame({"reserve": res, "std_error": np.sqrt(mse)})
    return out, float(np.sqrt(tot)), sig2


def bornhuetter_ferguson(C, f, premium, lr_prior, f_tail=1.0):
    """BF ultimate = paid + prior ultimate × (1 − expected share paid), share paid = 1/(product of the remaining factors)."""
    C = np.asarray(C, float)
    n, m = C.shape
    dc = latest_cumulative(C)
    ult = np.zeros(n)
    for i in range(n):
        last = int(np.max(np.where(~np.isnan(C[i]))[0]))
        remaining = np.prod(f[last:]) * f_tail
        share_paid = 1.0 / remaining
        ult[i] = dc[i] + premium[i] * lr_prior * (1 - share_paid)
    return ult


def odp_bootstrap(inc, n_boot=1000, seed=0, phi_corr=True):
    """England-Verrall bootstrap: Poisson GLM (rows + columns) on the incremental payments, resampled Pearson residuals.
    `inc`: matrix (years x delays) of incremental payments with NaN in the unknown part. Returns the vector of simulated total
    reserves (process + parameters), the central reserve and the dispersion phi."""
    import statsmodels.api as sm
    rng = np.random.default_rng(seed)
    inc = np.asarray(inc, float)
    n, m = inc.shape
    ii, jj = np.indices((n, m))
    obs = ~np.isnan(inc)
    row, col = ii[obs], jj[obs]
    X = np.zeros((obs.sum(), n + m - 1))
    X[np.arange(obs.sum()), row] = 1
    mask_col = col > 0
    X[np.arange(obs.sum())[mask_col], n + col[mask_col] - 1] = 1

    def fit(y):
        return sm.GLM(y, X, family=sm.families.Poisson()).fit()

    y = inc[obs]
    mod = fit(y)
    mu = mod.fittedvalues
    r = (y - mu) / np.sqrt(mu)
    p = len(mod.params)
    ndata = len(y)
    adj = np.sqrt(ndata / max(ndata - p, 1)) if phi_corr else 1.0
    r = r * adj
    phi = float(np.sum(((y - mu) / np.sqrt(mu)) ** 2) / max(ndata - p, 1))
    # full matrix of the future means
    Xfull = np.zeros((n * m, n + m - 1))
    idx = np.arange(n * m)
    li, co = ii.ravel(), jj.ravel()
    Xfull[idx, li] = 1
    mc = co > 0
    Xfull[idx[mc], n + co[mc] - 1] = 1
    future = (ii + jj > n - 1).ravel()
    central_reserve = float(np.exp(Xfull[future] @ mod.params).sum())
    sims = np.empty(n_boot)
    for b in range(n_boot):
        rs = rng.choice(r, size=len(y), replace=True)
        ystar = np.maximum(mu + rs * np.sqrt(mu), 0)
        try:
            mb = fit(ystar)
        except Exception:
            sims[b] = np.nan
            continue
        mf = np.exp(Xfull[future] @ mb.params)
        sims[b] = np.sum(phi * rng.poisson(np.maximum(mf, 1e-9) / phi))
    return sims[~np.isnan(sims)], central_reserve, phi


# ----------------------------------------------------------------------------------------------- credibility
def buhlmann_straub(freq, weights):
    """Bühlmann-Straub credibility. `freq`: (groups x periods) observed frequencies (NaN allowed), `weights`: exposures.
    Returns a dict (mu, s2 = E[process variance], a = variance of the group means, k = s2/a, Z per group)."""
    F = np.asarray(freq, float); W = np.asarray(weights, float)
    W = np.where(np.isnan(F), 0, W); F = np.where(np.isnan(F), 0, F)
    wi = W.sum(axis=1); w = wi.sum()
    xi = (W * F).sum(axis=1) / np.maximum(wi, 1e-12)
    mu = (wi * xi).sum() / w
    r, T = F.shape
    n_obs = (W > 0).sum(axis=1)
    s2 = np.sum(W * (F - xi[:, None]) ** 2) / np.sum(np.maximum(n_obs - 1, 0))
    c = w - np.sum(wi ** 2) / w
    a = max((np.sum(wi * (xi - mu) ** 2) - (r - 1) * s2) / c, 1e-12)
    k = s2 / a
    Z = wi / (wi + k)
    return {"mu": float(mu), "s2": float(s2), "a": float(a), "k": float(k), "Z": Z, "xi": xi, "wi": wi}
