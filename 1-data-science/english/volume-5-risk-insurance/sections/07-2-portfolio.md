## 7.2 Portfolio theory

The previous section took the **liability** as given. This one deals with the **asset** alone: we have capital and a few asset classes with uncertain returns; how should we split it? In 1952 Harry Markowitz proposed an answer that rests on one idea: **the risk of a portfolio is not the average of the risks of its components**, because the components do not all move together.

```python hide
c_, rets, regimes, lp_, mo_ = T.load()
ASSETS = list(rets.columns)
mu, S = T.annual_stats(rets)
sd = np.sqrt(np.diag(S))
Corr = S / np.outer(sd, sd)
RF = 0.015
NUM("n_days", len(rets)); NUM("n_years", len(rets) / 252)
```
<!--output-->
```text
NUM n_days 4000
NUM n_years 15.873015873015873
```

### 7.2.1 Return and risk of a portfolio

Take $n$ assets with random returns $r_1,\dots,r_n$, expected returns $\mu=(\mu_1,\dots,\mu_n)$ and covariance matrix $\Sigma$ (with general term $\sigma_{ij}=\rho_{ij}\sigma_i\sigma_j$). A portfolio is a vector of weights $w=(w_1,\dots,w_n)$ that add up to 1. Its return has mean and variance
$$\mu_p=w^\top\mu,\qquad \sigma_p^2=w^\top\Sigma\,w=\sum_{i,j}w_iw_j\sigma_{ij}.$$
The mean is the average of the means: nothing surprising. The variance, however, contains the **covariances**: this is the key to diversification.

**Two assets, by hand.** A risky asset ("equities": $\mu_1=6\%$, $\sigma_1=20\%$) and a safe asset ("bonds": $\mu_2=3\%$, $\sigma_2=5\%$), with correlation $\rho$. For a half-and-half portfolio, the expected return is 4.5% whatever $\rho$ is, and the variance is
$$\sigma_p^2=0.25\times0.04+0.25\times0.0025+2\times0.25\times\rho\times0.20\times0.05=0.010625+0.005\,\rho .$$

| Correlation $\rho$ | Variance | Standard deviation of the 50/50 portfolio |
|---|---|---|
| −0.5 | 0.008125 | 9.01% |
| 0.2 | 0.011625 | 10.78% |
| 1 | 0.015625 | 12.50% |

At $\rho=1$, the standard deviation is the average of the standard deviations (12.5% = 0.5 × 20% + 0.5 × 5%): no diversification at all. At $\rho<1$, it is **strictly lower**: we get the same expected return with less risk. This is the only "free lunch" in finance.

```python hide
for rho, var, sig in ((-0.5, 0.008125, 0.0901), (0.2, 0.011625, 0.1078), (1.0, 0.015625, 0.125)):
    v = 0.25 * 0.04 + 0.25 * 0.0025 + 2 * 0.25 * rho * 0.20 * 0.05
    assert abs(v - var) < 1e-12 and abs(np.sqrt(v) - sig) < 5e-5
```

### 7.2.2 The efficient frontier with two assets

Let the weight $w$ of the risky asset vary between 0 and 1. The pairs $(\sigma_p,\mu_p)$ draw a curve: the **frontier**, which goes from the 100% safe portfolio ($w=0$) to the 100% risky portfolio ($w=1$). Its shape depends on $\rho$: a straight line if $\rho=1$, a curve that bends further and further as $\rho$ decreases.

> 📐 **The minimum-variance portfolio with two assets.** With weights $w$ and $1-w$,
> $$\sigma_p^2=w^2\sigma_1^2+(1-w)^2\sigma_2^2+2w(1-w)\rho\,\sigma_1\sigma_2 .$$
> We differentiate with respect to $w$ and set the result to zero:
> $$w^\star=\frac{\sigma_2^2-\rho\,\sigma_1\sigma_2}{\sigma_1^2+\sigma_2^2-2\rho\,\sigma_1\sigma_2}.$$
> The denominator is positive (it is the variance of $r_1-r_2$). The numerator is **negative** if $\rho>\sigma_2/\sigma_1$, in which case $w^\star<0$: without short sales, the smallest variance is then reached with 0% of the risky asset.

With our numbers, $\sigma_2/\sigma_1=0.25$. For $\rho=0.2$, $w^\star=0.0005/0.0385\approx0.013$: we hold almost nothing but the safe asset, with a few equities that **reduce** the risk (the smallest standard deviation, 4.99%, is below 5%). For $\rho=0.5$, the numerator is negative, and the minimum-variance portfolio is 100% bonds (5.0%).

```python hide
s1, s2, m1, m2 = 0.20, 0.05, 0.06, 0.03
def wstar(rho): return (s2**2 - rho * s1 * s2) / (s1**2 + s2**2 - 2 * rho * s1 * s2)
def vol2(w, rho): return np.sqrt(w**2 * s1**2 + (1 - w)**2 * s2**2 + 2 * w * (1 - w) * rho * s1 * s2)
NUM("w_star_02", wstar(0.2)); NUM("sig_min_02", 100 * vol2(wstar(0.2), 0.2)); NUM("sig_min_05", 100 * s2)
ws = np.linspace(0, 1, 101)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for rho, col in ((-0.5, AQUA), (0.2, BLUE), (1.0, ORANGE)):
    ax.plot(100 * np.array([vol2(w, rho) for w in ws]), 100 * (ws * m1 + (1 - ws) * m2), color=col, label=f"ρ = {rho}")
ax.scatter([100 * s1, 100 * s2], [100 * m1, 100 * m2], color=INK2, zorder=3)
ax.annotate("equities", (100 * s1, 100 * m1), xytext=(-22, 8), textcoords="offset points")
ax.annotate("bonds", (100 * s2, 100 * m2), xytext=(9, -7), textcoords="offset points")
ax.set_xlabel("annual standard deviation (%)"); ax.set_ylabel("expected return (%)"); ax.set_ylim(2.75, 6.35); ax.legend(loc="lower right")
style.save(fig, "ch07-frontier-2assets.png")
```
<!--output-->
```text
NUM w_star_02 0.012987012987012984
NUM sig_min_02 4.993502271458874
NUM sig_min_05 5.0
figure: ch07-frontier-2assets.png
```

![Frontier of two assets (equities: expected return 6%, standard deviation 20%; bonds: 3% and 5%) for three correlations. The lower the correlation, the more the curve bends to the left: for the same return, we take less risk.](figures/ch07-frontier-2assets.png)

### 7.2.3 Five assets: the frontier on our data

Let us move on to the five asset classes in `market_returns.csv`. The parameters $\mu$ and $\Sigma$ are **estimated** on the 4,000 days of history (mean daily returns × 252, covariances × 252): this is a first convention, and section 7.2.6 will show what it hides. The frontier is calculated by numerical optimization: for each target return, we look for the minimum-variance weights, adding up to 1, with **no short sales** (weights that are never negative).

```python
mu, S = T.annual_stats(rets)               # mean returns and covariance, annualized
w_min = T.min_variance(S)                  # minimum-variance portfolio
w_tan = T.tangency(mu, S, rf=0.015)        # portfolio with the highest Sharpe ratio (risk-free rate 1.5%)
```

The **Sharpe ratio** of a portfolio is $(\mu_p-r_f)/\sigma_p$: the return in excess of the risk-free rate, per unit of risk. The **tangency portfolio** is the one that maximizes it; we find it by drawing, from the point $(0,r_f)$, the steepest line that touches the frontier.

```python hide-code
tab = pd.DataFrame({"return (%)": 100 * mu, "volatility (%)": 100 * sd,
                    "min. variance weights (%)": 100 * w_min, "tangency weights (%)": 100 * w_tan}, index=ASSETS).round(1)
print(tab.to_string())
print()
print("minimum-variance portfolio:", round(100 * T.portfolio_vol(w_min, S), 2), "% volatility,", round(100 * (w_min @ mu), 2), "% return")
print("tangency portfolio        :", round(100 * T.portfolio_vol(w_tan, S), 2), "% volatility,", round(100 * (w_tan @ mu), 2), "% return")
```
<!--output-->
```text
             return (%)  volatility (%)  min. variance weights (%)  tangency weights (%)
equities_A          5.6            18.7                        1.9                   3.8
equities_B          4.3            22.8                        1.2                   0.0
bonds               4.0             4.4                       88.8                  84.0
real_estate         5.7            13.2                        6.2                  12.2
commodities        -2.9            22.0                        1.9                   0.0

minimum-variance portfolio: 4.09 % volatility, 4.03 % return
tangency portfolio        : 4.19 % volatility, 4.29 % return
```

```python hide
NUM("vol_min", 100 * T.portfolio_vol(w_min, S)); NUM("mu_min", 100 * (w_min @ mu))
NUM("vol_tan", 100 * T.portfolio_vol(w_tan, S)); NUM("mu_tan", 100 * (w_tan @ mu))
NUM("w_bonds_min", 100 * w_min[2]); NUM("w_bonds_tan", 100 * w_tan[2]); NUM("w_re_tan", 100 * w_tan[3])
NUM("sharpe_tan", (w_tan @ mu - RF) / T.portfolio_vol(w_tan, S))
we = np.full(5, 0.2)
NUM("vol_eq", 100 * T.portfolio_vol(we, S)); NUM("mu_eq", 100 * (we @ mu)); NUM("sharpe_eq", (we @ mu - RF) / T.portfolio_vol(we, S))
NUM("sharpe_bonds", (mu[2] - RF) / sd[2]); NUM("sharpe_eqA", (mu[0] - RF) / sd[0])
```
<!--output-->
```text
NUM vol_min 4.089868238090334
NUM mu_min 4.026407480941068
NUM vol_tan 4.188319863573829
NUM mu_tan 4.287995591581401
NUM w_bonds_min 88.84166102309152
NUM w_bonds_tan 83.98434443296364
NUM w_re_tan 12.172675863313193
NUM sharpe_tan 0.6656596636347749
NUM vol_eq 11.65583286155107
NUM mu_eq 3.3624536400000022
NUM sharpe_eq 0.1597872637779194
NUM sharpe_bonds 0.5772969912342076
NUM sharpe_eqA 0.22116114746699628
```

Three observations. **(1)** The minimum-variance portfolio is almost entirely in bonds (89%): they are by far the least volatile asset. **(2)** So is the tangency portfolio (84% bonds, 12% real estate): on this history, the Sharpe ratio of bonds (0.58) crushes that of equities (0.22 for index A). **(3)** The equally weighted portfolio (20% in each class) has a volatility of 11.7% for a return of 3.4%, a Sharpe ratio of 0.16: optimization gains a lot, **on the history**. Section 7.2.6 asks whether this gain survives in the future.

```python hide
rng_f = np.random.default_rng(3)
Wrand = rng_f.dirichlet(np.ones(5), 3000)
mus_r = Wrand @ mu; vols_r = np.sqrt(np.einsum("ij,jk,ik->i", Wrand, S, Wrand))
targets = np.linspace(w_min @ mu, mu.max(), 40)
Wf = T.frontier(mu, S, targets)
vols_f = np.sqrt(np.einsum("ij,jk,ik->i", Wf, S, Wf))
fig, ax = plt.subplots(figsize=(6.8, 4.0))
ax.scatter(100 * vols_r, 100 * mus_r, s=4, color=MUTED, alpha=0.35, label="random portfolios")
ax.plot(100 * vols_f, 100 * targets, color=BLUE, label="efficient frontier")
for i, name in enumerate(ASSETS):
    ax.scatter(100 * sd[i], 100 * mu[i], color=INK2, zorder=3)
    off = (8, -14) if name == "bonds" else (5, 3)
    ax.annotate(name.replace("_", " "), (100 * sd[i], 100 * mu[i]), xytext=off, textcoords="offset points", fontsize=8)
ax.scatter(100 * T.portfolio_vol(w_min, S), 100 * (w_min @ mu), color=AQUA, marker="s", zorder=4, label="minimum variance")
ax.scatter(100 * T.portfolio_vol(w_tan, S), 100 * (w_tan @ mu), color=ORANGE, marker="D", zorder=4, label="tangency")
x_cml = np.linspace(0, 100 * 0.12, 20)
ax.plot(x_cml, 100 * RF + x_cml * (w_tan @ mu - RF) / T.portfolio_vol(w_tan, S), color=ORANGE, lw=1.0, ls="--")
ax.set_xlim(0, 25); ax.set_ylim(-4, 12)
ax.set_xlabel("annual standard deviation (%)"); ax.set_ylabel("mean annual return (%)"); ax.legend(loc="upper left", fontsize=8)
style.save(fig, "ch07-frontier-5assets.png")
```
<!--output-->
```text
figure: ch07-frontier-5assets.png
```

![Five asset classes from `market_returns.csv`: the assets taken alone (dots), 3,000 random portfolios (gray cloud), the efficient frontier without short sales (blue curve), the minimum-variance portfolio and the tangency portfolio, with the line that starts from the risk-free rate (1.5%). Commodities, with a negative mean return on this history, are dominated.](figures/ch07-frontier-5assets.png)

### 7.2.4 Risk contributions

Knowing that a portfolio has a volatility of 10% does not tell us **who** produces it. Since $\sigma_p(w)$ is **homogeneous of degree 1** (multiplying all the weights by $\lambda$ multiplies $\sigma_p$ by $\lambda$), Euler's theorem gives
$$\sigma_p=\sum_i w_i\frac{\partial\sigma_p}{\partial w_i},\qquad \frac{\partial\sigma_p}{\partial w_i}=\frac{(\Sigma w)_i}{\sigma_p}.$$
The **risk contribution** of asset $i$ is therefore $\mathrm{RC}_i=w_i(\Sigma w)_i/\sigma_p$, and the contributions **add up** exactly to the volatility of the portfolio. An asset can be 20% of the capital and 70% of the risk.

**Risk parity** looks for the weights that make the contributions equal: $\mathrm{RC}_i=\sigma_p/n$ for every $i$. There is no closed formula in general; we solve it numerically.

```python hide-code
def rp_obj(w): 
    rc = T.risk_contributions(np.abs(w) / np.abs(w).sum(), S)
    return float(((rc - rc.mean()) ** 2).sum())
from scipy.optimize import minimize
res_rp = minimize(rp_obj, np.full(5, 0.2), method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-16, "maxiter": 20000})
w_rp = np.abs(res_rp.x) / np.abs(res_rp.x).sum()
tab = {}
for name, w in (("equal weights", we), ("min. variance", w_min), ("risk parity", w_rp)):
    rc = T.risk_contributions(w, S); tab[name] = list((100 * rc / rc.sum()).round(0).astype(int)) + [round(100 * T.portfolio_vol(w, S), 1)]
print("share of each asset in the risk (%), then volatility of the portfolio (%)")
print(pd.DataFrame(tab, index=ASSETS + ["volatility"]).to_string(float_format=lambda x: f"{x:g}"))
```
<!--output-->
```text
share of each asset in the risk (%), then volatility of the portfolio (%)
             equal weights  min. variance  risk parity
equities_A              26              2           20
equities_B              33              1           20
bonds                    0             89           20
real_estate             16              6           20
commodities             25              2           20
volatility            11.7            4.1          5.8
```

```python hide
rc_eq = T.risk_contributions(we, S) / T.portfolio_vol(we, S)
NUM("rc_eq_equities", 100 * (rc_eq[0] + rc_eq[1])); NUM("rc_eq_bonds", 100 * rc_eq[2])
NUM("vol_rp", 100 * T.portfolio_vol(w_rp, S)); NUM("w_rp_bonds", 100 * w_rp[2]); NUM("mu_rp", 100 * (w_rp @ mu))
assert abs(T.risk_contributions(we, S).sum() - T.portfolio_vol(we, S)) < 1e-12
```
<!--output-->
```text
NUM rc_eq_equities 58.894695480984524
NUM rc_eq_bonds 0.13104321161395846
NUM vol_rp 5.780075085270962
NUM w_rp_bonds 62.29466897961221
NUM mu_rp 3.783987101618801
```

In the equally weighted portfolio, the two equity indices, which are 40% of the capital, produce 59% of the risk; bonds, 20% of the capital, produce 0.1% of it. To reach risk parity we have to put 62% of the capital in bonds, which gives a volatility of 5.8% and a return of 3.8% on the history.

> 💡 **Intuition.** Splitting **capital** equally is not splitting **risk** equally. The risk contribution is the right accounting for saying "where the next bad news will come from".

### 7.2.5 The idea of the CAPM

If **all** investors reasoned like Markowitz with the same expectations, they would all hold the same risky portfolio (the tangency portfolio), and this portfolio would be the **market** itself. The **capital asset pricing model** (CAPM, Sharpe 1964) draws a consequence: the expected return of an asset depends only on its **beta**, its sensitivity to the market,
$$\mu_i-r_f=\beta_i\,(\mu_m-r_f),\qquad \beta_i=\frac{\operatorname{cov}(r_i,r_m)}{\operatorname{var}(r_m)}.$$
The **specific** risk of an asset (the part that is not linked to the market) can be diversified away and earns no reward.

To see beta at work, let us take as the "market" the average of the two equity indices:

```python hide-code
rm = rets[["equities_A", "equities_B"]].mean(axis=1)
beta = {a: float(np.cov(rets[a], rm)[0, 1] / rm.var()) for a in ASSETS}
mum = rm.mean() * 252
tab = pd.DataFrame({"beta": beta, "observed return (%)": 100 * pd.Series(mu, index=ASSETS),
                    "CAPM return (%)": {a: 100 * (RF + beta[a] * (mum - RF)) for a in ASSETS}}).round(2)
print(tab.to_string())
```
<!--output-->
```text
             beta  observed return (%)  CAPM return (%)
equities_A   0.88                 5.63             4.57
equities_B   1.12                 4.34             5.40
bonds       -0.02                 4.02             1.44
real_estate  0.40                 5.71             2.91
commodities  0.41                -2.89             2.92
```

```python hide
NUM("beta_bonds", beta["bonds"]); NUM("beta_re", beta["real_estate"]); NUM("beta_com", beta["commodities"])
NUM("capm_re", 100 * (RF + beta["real_estate"] * (mum - RF))); NUM("obs_re", 100 * mu[3])
```
<!--output-->
```text
NUM beta_bonds -0.017996729993034907
NUM beta_re 0.40409575779034085
NUM beta_com 0.4083400104677518
NUM capm_re 2.9081799252739544
NUM obs_re 5.7071637000000015
```

The beta of bonds is −0.02 (almost independent of equities), that of real estate 0.40, that of commodities 0.41. For real estate, the CAPM predicts a return of 2.9%; the history gives 5.7%. **The gap is not an error of the model: it is a property of the data**, whose expected returns were programmed without any reference to the CAPM. In reality, gaps are observed (the "alphas") and we never know whether they are estimation noise or information: see the next section.

> ⚠️ **Limits.** The CAPM assumes identical investors, an observable market (the "true" market portfolio contains every asset, including unlisted ones), a single horizon and returns described by their mean and variance. It remains useful as a **language** (beta, systematic risk, specific risk) far more than as a forecast.

### 7.2.6 Estimation, the weak link

Markowitz optimization is an **error amplifier**: it overweights the assets whose estimated parameters happen to be flattering, and underweights those whose estimates happen to be unfavorable. And we estimate $\mu$ and $\Sigma$ with little data.

**Expected returns are very poorly known.** The standard deviation of the mean of an annual return observed over $T$ years is $\sigma/\sqrt T$. With $T=15.9$ years, for equity index A (volatility 19%), this gives ±4.7 points: the observed mean (5.6%) is compatible, within two standard errors, with expected returns ranging from −4% to 15%. The table compares the observed means with the **programmed truth** (expected daily returns of 4, 4, 1, 2, and 1 per ten thousand, that is, about 10.1%, 10.1%, 2.5%, 5.0%, and 2.5% a year):

```python hide-code
true_mu = np.array([4, 4, 1, 2, 1]) * 1e-4 * 252
se = sd / np.sqrt(len(rets) / 252)
tab = pd.DataFrame({"observed (%)": 100 * mu, "true (%)": 100 * true_mu, "standard error (pts)": 100 * se,
                    "gap in standard errors": (mu - true_mu) / se}, index=ASSETS).round(1)
print(tab.to_string())
```
<!--output-->
```text
             observed (%)  true (%)  standard error (pts)  gap in standard errors
equities_A            5.6      10.1                   4.7                    -0.9
equities_B            4.3      10.1                   5.7                    -1.0
bonds                 4.0       2.5                   1.1                     1.4
real_estate           5.7       5.0                   3.3                     0.2
commodities          -2.9       2.5                   5.5                    -1.0
```

```python hide
NUM("sd_A", 100 * sd[0]); NUM("se_A", 100 * se[0]); NUM("mu_A", 100 * mu[0])
NUM("ci_lo", 100 * (mu[0] - 2 * se[0])); NUM("ci_hi", 100 * (mu[0] + 2 * se[0])); NUM("mu_com", 100 * mu[4]); NUM("true_com", 100 * true_mu[4])
NUM("max_gap", np.abs((mu - true_mu) / se).max())
```
<!--output-->
```text
NUM sd_A 18.687930711775554
NUM se_A 4.6906333815543295
NUM mu_A 5.633044200000001
NUM ci_lo -3.748222563108657
NUM ci_hi 15.01431096310866
NUM mu_com -2.885185799999999
NUM true_com 2.52
NUM max_gap 1.36932999812444
```

No gap is "abnormal" (the largest is 1.4 standard errors), and yet the estimate puts commodities at −2.9% when their true expected return is 2.5%, and ranks real estate (5.7%) ahead of equity index B when the true expected return of real estate (5.0%) is half that of equities (10.1%). **The optimizer is therefore leaning on noise.**

**Optimal weights jump from one window to the next.** We cut the history into one-year windows (250 days), calculate the minimum-variance portfolio and the tangency portfolio on each, then look at how stable the weights are:

```python hide
from sklearn.covariance import LedoitWolf
windows = [(s0, s0 + 250) for s0 in range(0, len(rets) - 500, 250)]
Wmin_f, Wtan_f, Wlw_f = [], [], []
oos = {"sample": [], "shrunk (Ledoit–Wolf)": [], "equal weights": []}
for s0, s1 in windows:
    est = rets.iloc[s0:s1]; ev = rets.iloc[s1:s1 + 250]
    mu_e, S_e = T.annual_stats(est)
    S_lw = LedoitWolf().fit(est).covariance_ * 252
    wm_, wt_, wl_ = T.min_variance(S_e), T.tangency(mu_e, S_e, RF), T.min_variance(S_lw)
    Wmin_f.append(wm_); Wtan_f.append(wt_); Wlw_f.append(wl_)
    for name, w in (("sample", wm_), ("shrunk (Ledoit–Wolf)", wl_), ("equal weights", we)):
        oos[name].append(ev.to_numpy() @ w)
Wmin_f, Wtan_f = np.array(Wmin_f), np.array(Wtan_f)
NUM("n_windows", len(windows))
NUM("lw_bonds", 100 * np.mean(np.array(Wlw_f)[:, 2])); NUM("emp_bonds", 100 * Wmin_f[:, 2].mean())
NUM("tan_bonds_min", 100 * Wtan_f[:, 2].min()); NUM("tan_bonds_max", 100 * Wtan_f[:, 2].max())
NUM("tan_eq_max", 100 * Wtan_f[:, :2].sum(axis=1).max())
NUM("min_bonds_min", 100 * Wmin_f[:, 2].min()); NUM("min_bonds_max", 100 * Wmin_f[:, 2].max())
NUM("turn_tan", float(np.mean(np.abs(np.diff(Wtan_f, axis=0)).sum(axis=1))))
NUM("turn_min", float(np.mean(np.abs(np.diff(Wmin_f, axis=0)).sum(axis=1))))
fig, axs = plt.subplots(1, 2, figsize=(9.4, 3.5), sharey=True)
for ax, Wf_, title in ((axs[0], Wmin_f, "minimum variance"), (axs[1], Wtan_f, "tangency portfolio")):
    for j, name in enumerate(ASSETS):
        ax.scatter(np.full(len(Wf_), j) + np.random.default_rng(j).uniform(-0.12, 0.12, len(Wf_)), 100 * Wf_[:, j], s=16, color=[BLUE, VIOLET, AQUA, ORANGE, RED][j])
    ax.set_xticks(range(5)); ax.set_xticklabels([n.replace("_", "\n") for n in ASSETS], fontsize=8); ax.set_title(title, fontsize=10)
axs[0].set_ylabel("weight (%) in each one-year window")
style.save(fig, "ch07-instability.png")
```
<!--output-->
```text
NUM n_windows 14
NUM lw_bonds 77.32210657238386
NUM emp_bonds 85.63968932845609
NUM tan_bonds_min 0.0
NUM tan_bonds_max 100.0
NUM tan_eq_max 59.34394929984344
NUM min_bonds_min 69.75535004844967
NUM min_bonds_max 93.55093142954121
NUM turn_tan 1.073164501616729
NUM turn_min 0.18992087147983866
figure: ch07-instability.png
```

![Weights of the five assets in the minimum-variance portfolio (left) and the tangency portfolio (right), recalculated on each of the successive one-year windows (one dot per window). Minimum variance, which uses only the covariances, is stable; the tangency portfolio, which also uses the mean returns, changes face from one year to the next.](figures/ch07-instability.png)

Over 14 windows, the weight of bonds in the minimum-variance portfolio stays between 70% and 94%; in the tangency portfolio it ranges from 0% to 100%, with up to 59% in equities in some years. Turnover (the sum of the absolute changes in the weights from one window to the next, 2 at most) averages 0.19 for minimum variance and 1.07 for the tangency portfolio. **Minimum variance depends only on $\Sigma$, which is well estimated; the tangency portfolio depends on $\mu$, which is not.**

**Shrinking the covariance.** When the number of assets $n$ gets close to the number of observations $T$, the sample covariance becomes unstable (it has $n(n+1)/2$ parameters). The classic remedy of **Ledoit and Wolf** is to **shrink** it toward a simple target (a multiple of the identity matrix):
$$\Sigma^\star=(1-\delta)\,S+\delta\,m\,I,$$
where $S$ is the sample covariance, $m$ the average variance, and $\delta\in[0,1]$ is chosen by a formula that minimizes a quadratic risk. Let us test it twice, judging the minimum-variance portfolios on data they have not seen:

```python hide-code
res60 = T.shrinkage_experiment(n=60, T=120, reps=100, seed=1)
print("the chapter's 5 assets, estimated on 250 days, tested on the next 250 (annual volatility, %)")
print(pd.Series({k: round(float(np.mean([np.std(r_) * np.sqrt(252) for r_ in v])) * 100, 2) for k, v in oos.items()}).to_string())
print()
print("60 simulated assets, estimated on 120 days, TRUE volatility (%)")
print(pd.Series(dict(zip(["sample", "shrunk (Ledoit–Wolf)", "equal weights", "true optimum"], (100 * res60).round(2)))).to_string())
```
<!--output-->
```text
the chapter's 5 assets, estimated on 250 days, tested on the next 250 (annual volatility, %)
sample                   4.03
shrunk (Ledoit–Wolf)     4.33
equal weights           11.07

60 simulated assets, estimated on 120 days, TRUE volatility (%)
sample                   1.03
shrunk (Ledoit–Wolf)     0.90
equal weights           10.28
true optimum             0.73
```

```python hide
for name in oos:
    NUM("oos_" + name[:3], float(np.mean([np.std(r_) * np.sqrt(252) for r_ in oos[name]])) * 100)
NUM("lw60_emp", 100 * res60[0]); NUM("lw60_lw", 100 * res60[1]); NUM("lw60_eq", 100 * res60[2]); NUM("lw60_opt", 100 * res60[3])
```
<!--output-->
```text
NUM oos_sam 4.030384294524111
NUM oos_shr 4.334113286267227
NUM oos_equ 11.072743921763355
NUM lw60_emp 1.0305149087762866
NUM lw60_lw 0.8989668954229215
NUM lw60_eq 10.275877674205237
NUM lw60_opt 0.73359987781327
```

With **the chapter's 5 assets and 250 days**, shrinkage **does not help**: the sample covariance is already well estimated, and shrinking toward a multiple of the identity raises the estimated variance of the least volatile assets. The average weight of bonds goes from 86% to 77%, which makes the portfolio riskier. With **60 simulated assets and 120 days**, it helps clearly: the true volatility of the portfolio built on the shrunk covariance is 0.90%, against 1.03% with the sample covariance; the smallest possible, with the true covariance, is 0.73%. As for equal weights (10.3%), they are ten times riskier: optimizing nothing is not a solution either.

> ✅ **Key takeaways.** (1) A minimum-variance portfolio depends only on $\Sigma$; a tangency portfolio depends on $\mu$, which is very poorly known. (2) The "optimal" weights of a history are a **result with uncertainty**, not a truth. (3) Shrinking the covariance is useful when $n$ gets close to $T$, useless (or even harmful) when $n$ is small. (4) We **constrain** the weights (bounds, no short sales) and **diversify the methods**, so that the portfolio does not depend on one fragile estimate.

### 7.2.7 Diversification in times of stress

Diversification depends on **correlations**, and these are not constant. In `market_truth.csv`, each day is labeled "calm" or "stress"; **in reality nobody knows this label**, but it lets us measure what we would have seen if we had known it.

```python hide-code
reg = regimes.reindex(rets.index)
out = {}
cov_reg = {}
for g in ("calm", "stress"):
    Rg = rets[reg == g]; mug, Sg = T.annual_stats(Rg); sdg = np.sqrt(np.diag(Sg)); cov_reg[g] = (Sg, sdg)
    out[g] = [len(Rg), round(100 * sdg[0]), round(Sg[0, 1] / sdg[0] / sdg[1], 2), round(Sg[0, 3] / sdg[0] / sdg[3], 2),
              round(100 * T.portfolio_vol(we, Sg), 1), round(100 * T.portfolio_vol(w_min, Sg), 1)]
print(pd.DataFrame(out, index=["days", "volatility of equities A (%)", "correlation A–B", "correlation A–real estate",
                               "volatility, equal weights (%)", "volatility, min. variance (%)"]).to_string(float_format=lambda x: f"{x:g}"))
```
<!--output-->
```text
                               calm  stress
days                           3718     282
volatility of equities A (%)     16      38
correlation A–B                0.57    0.89
correlation A–real estate      0.43    0.87
volatility, equal weights (%)   9.5    27.1
volatility, min. variance (%)   3.6     7.9
```

```python hide
NUM("share_stress", 100 * (reg == "stress").mean()); NUM("n_stress", int((reg == "stress").sum()))
NUM("volA_calm", 100 * cov_reg["calm"][1][0]); NUM("volA_stress", 100 * cov_reg["stress"][1][0])
NUM("vol_min_calm", 100 * T.portfolio_vol(w_min, cov_reg["calm"][0])); NUM("vol_min_stress", 100 * T.portfolio_vol(w_min, cov_reg["stress"][0]))
NUM("vol_eq_calm", 100 * T.portfolio_vol(we, cov_reg["calm"][0])); NUM("vol_eq_stress", 100 * T.portfolio_vol(we, cov_reg["stress"][0]))
NUM("corrAB_stress", cov_reg["stress"][0][0, 1] / cov_reg["stress"][1][0] / cov_reg["stress"][1][1])
NUM("corrAB_calm", cov_reg["calm"][0][0, 1] / cov_reg["calm"][1][0] / cov_reg["calm"][1][1])
```
<!--output-->
```text
NUM share_stress 7.049999999999999
NUM n_stress 282
NUM volA_calm 16.288569897557117
NUM volA_stress 38.181025579624006
NUM vol_min_calm 3.642538879463517
NUM vol_min_stress 7.905887846449958
NUM vol_eq_calm 9.511104049729584
NUM vol_eq_stress 27.10878517551788
NUM corrAB_stress 0.885792994364173
NUM corrAB_calm 0.5731072398636516
```

On stress days (7% of the days), volatility more than doubles (index A: 16% in calm times, 38% under stress), and the correlations among equities and real estate **soar** (A–B from 0.57 to 0.89). Assets that diversified one another yesterday fall together today. The minimum-variance portfolio, whose "average" volatility is 4.1%, has a volatility of 3.6% in calm times and 7.9% under stress; the equally weighted portfolio goes from 9.5% to 27.1%.

```python hide
fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.6))
for ax, g in zip(axs, ("calm", "stress")):
    Sg, sdg = cov_reg[g]; Cg = Sg / np.outer(sdg, sdg)
    im = ax.imshow(Cg, cmap=style.DIV, vmin=-1, vmax=1)
    ax.set_xticks(range(5)); ax.set_yticks(range(5))
    ax.set_xticklabels([n.replace("_", "\n") for n in ASSETS], fontsize=7); ax.set_yticklabels([n.replace("_", " ") for n in ASSETS], fontsize=8)
    for i in range(5):
        for j in range(5):
            ax.text(j, i, f"{Cg[i, j]:.2f}", ha="center", va="center", fontsize=7, color="black")
    ax.set_title(f"{g} regime", fontsize=10); ax.grid(False)
style.save(fig, "ch07-correlations-regimes.png")
```
<!--output-->
```text
figure: ch07-correlations-regimes.png
```

![Correlation matrices of the five assets on "calm" days (left) and on "stress" days (right). Under stress, the correlations between the two equity indices and real estate approach 0.9; bonds remain independent.](figures/ch07-correlations-regimes.png)

Another way to see the same thing is the **tails** of the returns. The daily return of a portfolio is not Gaussian. The excess kurtosis (0 for a normal distribution) of index A is 19, that of the minimum-variance portfolio 7: extremes are much more frequent than the normal distribution says. For the minimum-variance portfolio, the daily loss exceeded one day in a hundred is 0.71% on the history, but 0.58% if we assume Gaussian returns with the same mean and variance: the normal distribution **underestimates** the loss by about 18%. Risk measures (VaR and expected shortfall, section 3.1) depend on this choice.

```python hide
from scipy import stats
rp = rets.to_numpy() @ w_min
NUM("kurt_A", float(stats.kurtosis(rets["equities_A"]))); NUM("kurt_min", float(stats.kurtosis(rp)))
NUM("var_emp", -100 * np.quantile(rp, 0.01)); NUM("var_norm", -100 * (rp.mean() - 2.326 * rp.std()))
NUM("underest", 100 * (1 - (rp.mean() - 2.326 * rp.std()) / np.quantile(rp, 0.01)))
```
<!--output-->
```text
NUM kurt_A 19.185304610154223
NUM kurt_min 7.028402913227358
NUM var_emp 0.7076717524196441
NUM var_norm 0.5832120633865758
NUM underest 17.587206018541856
```

> ⚠️ **Pitfall: the average correlation lies.** A correlation matrix estimated on the whole history mixes calm days and stress days: it predicts a risk (4.1%) that belongs to neither of the two regimes, and that **underestimates** the risk just when we need it most. The remedies (regime models, stress correlations, **scenarios**) are the subject of chapter 3 (section 3.2, stress tests).

> ✅ **Key takeaways.** (1) The risk of a portfolio depends on covariances, not only on volatilities. (2) The efficient frontier is a **tool for thinking**, whose inputs ($\mu$, $\Sigma$) are estimated with error. (3) Correlations rise under stress: diversification is at its most fragile when it is most useful. (4) A portfolio is also judged on its tails.

> 📒 **Practice.** Workbook, chapter 7: applications 7.5 to 7.7 and exercises 7.6 to 7.10.
