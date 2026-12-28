## 5.3 The Lee–Carter model

Section 5.1 showed that the table of one year is not that of the insured's lifetime: mortality **falls**, and it must be projected. The **Lee–Carter** model (1992) is the historical reference for doing so: it fits in one equation, is estimated by a singular value decomposition, and sums up the evolution of mortality at all ages in **a single time index**, which we extend like a time series. This section fits it to our data, compares it with the **programmed truth**, projects it, tests it out of time, then puts a number on the **longevity risk** of an annuity portfolio.

```python hide
AXe, BXe, KTs, SV = lc_fit(M["F"])                                    # step 1: SVD
KTe = lc_refit(AXe, BXe, KTs, D["F"].to_numpy(), E["F"].to_numpy())   # step 2: k_t readjusted to the deaths
KTv = KT["kt_F"].to_numpy()
AXv, BXv = AX["F"], BX
share = SV ** 2 / (SV ** 2).sum()
NUM("share1", round(100 * share[0], 1)); NUM("sumb", round(BXe.sum(), 3)); NUM("sumk", f"{KTs.sum():.0e}")
NUM("max_ax", round(np.abs(AXe - AXv).max(), 2)); NUM("corr_bx", round(np.corrcoef(BXe, BXv)[0, 1], 3))
NUM("rmse_svd", round(np.sqrt(np.mean((KTs - KTv) ** 2)), 2)); NUM("rmse_refit", round(np.sqrt(np.mean((KTe - KTv) ** 2)), 2))
NUM("bx20", round(BXv[20], 4)); NUM("bx35", round(BXv[35], 4)); NUM("bx60", round(BXv[60], 4)); NUM("bx90", round(BXv[90], 4))
NUM("bx60_pct_abs", round(100 * (1 - np.exp(-1.2 * BXv[60])), 1)); NUM("bx20_pct_abs", round(100 * (1 - np.exp(-1.2 * BXv[20])), 1))
rel_b = np.abs(BXe / BXv - 1)[20:91]
NUM("relb_med", round(100 * np.median(rel_b))); NUM("relb_max", round(100 * rel_b.max()))
NUM("corr_err_k", round(np.corrcoef(KTe - KTv, KTv)[0, 1], 2))
NUM("kt1980", round(KTv[0], 1)); NUM("kt2019", round(KTv[-1], 1))
```
<!--output-->
```text
NUM share1 64.1
NUM sumb 1.0
NUM sumk 2e-13
NUM max_ax 0.09
NUM corr_bx 0.931
NUM rmse_svd 1.36
NUM rmse_refit 0.89
NUM bx20 0.0129
NUM bx35 0.0145
NUM bx60 0.0106
NUM bx90 0.0042
NUM bx60_pct_abs 1.3
NUM bx20_pct_abs 1.5
NUM relb_med 6
NUM relb_max 44
NUM corr_err_k 0.61
NUM kt1980 21.9
NUM kt2019 -25.6
```

### 5.3.1 The model

The Lee–Carter model describes the logarithm of the death rate at age $x$ in year $t$ by

$$
\ln m_{x,t} = a_x + b_x\,k_t + \varepsilon_{x,t}.
$$

Each term has a precise role:

- $a_x$ is the **average profile**: the logarithm of the rate at age $x$, averaged over the period (the J-shaped curve of the rates in section 5.1.1).
- $k_t$ is the **time index**: one number per year, which sums up the general level of mortality. When $k_t$ falls, mortality falls at every age.
- $b_x$ is the **sensitivity of age $x$** to this index. If $k$ changes by $\Delta k$, the rate at age $x$ is multiplied by $e^{b_x\Delta k}$.

A few figures help to read $b_x$: in this population, $b_{20}=0.0129$, $b_{35}=0.0145$, $b_{60}=0.0106$ and $b_{90}=0.0042$ (true values). With a drift of $-1.2$ per year for $k_t$, mortality falls each year by about 1.3% at age 60 and 1.5% at age 20. The improvement is therefore **uneven** across ages, and this is precisely what the term $b_x$ can represent (with the same $b_x$ at every age, the decline would instead be the same everywhere).

> 📐 **Identification: why two constraints.** The model is not identifiable as it stands: if $(a_x, b_x, k_t)$ fits, then $(a_x + c\,b_x,\; b_x,\; k_t - c)$ gives exactly the same rates (we move a constant from $k$ to $a$), and so does $(a_x,\; \lambda b_x,\; k_t/\lambda)$ (we trade a scale between $b$ and $k$). We therefore fix these two degrees of freedom with
> $$\sum_t k_t = 0, \qquad \sum_x b_x = 1 .$$
> The first makes $a_x$ equal to the average over time of $\ln m_{x,t}$ (this is what we compute first); the second gives $k_t$ the unit of a change in the "average rate" and makes the $b_x$ comparable to shares. **This convention is arbitrary**: changing the normalization changes the value of $k_t$ without changing the fitted rates. When we compare estimates with the truth, we must therefore use the same conventions: that is the case here, since the programmed truth satisfies $\sum_t k_t = 0$ and $\sum_x b_x = 1$.

> 📒 **Practice.** Workbook, chapter 5: exercise 5.9.

### 5.3.2 Fitting by singular value decomposition

Once $a_x$ is estimated by the row mean of the matrix of $\ln m_{x,t}$ (ages in rows, years in columns), the centered matrix $Z_{x,t} = \ln m_{x,t} - \hat a_x$ should factor as $b_x k_t$: this is a **rank-1** approximation. The Eckart–Young theorem says that the best rank-1 approximation in the least squares sense is given by the first term of the **singular value decomposition** (SVD): $Z \approx s_1\,u_1 v_1^{\top}$. We then set $b_x \propto u_{1,x}$ and $k_t \propto s_1\,v_{1,t}$, normalized by the two constraints.

```python
ax_hat, bx_hat, kt_hat, sv = lc_fit(M["F"])           # SVD of ln m − a_x, normalized (Σb = 1, Σk = 0)
share = sv ** 2 / (sv ** 2).sum()                      # share of variation of each component
print(f"first component: {100 * share[0]:.1f}%;  Σ b = {bx_hat.sum():.3f};  Σ k = {kt_hat.sum():.0e}")
```
<!--output-->
```text
first component: 64.1%;  Σ b = 1.000;  Σ k = 2e-13
```

The first component explains 64.1% of the variation of $Z$. It is not more because the rest is **noise**, not structure: each cell has Poisson deaths, whose relative noise is large at the ages where deaths are rare. This 64.1% therefore does not measure the quality of the model (which is exactly true here), but the share of noise in the data. In the literature, on far larger national populations, the first component usually explains a markedly higher share of the variation (of the order of 90% or more, a value to be checked for each dataset).

**Second step: readjusting $k_t$.** The SVD minimizes errors on the *logarithms* of the rates, and gives ages with few deaths as much weight as ages with many. Lee and Carter therefore add a step: for each year, we **re-estimate $k_t$** so that the predicted number of deaths equals the observed number, that is, we solve for $k$ the equation $\sum_x E_{x,t}\,e^{\hat a_x+\hat b_x k}=\sum_x D_{x,t}$. The readjustment reduces the error: the root mean square gap between the estimated and the true $k_t$ goes from 1.36 (SVD alone) to 0.89 (readjusted).

The figure compares the three components with the programmed truth. The $a_x$ are recovered (maximum gap of 0.09 on the logarithm of the rate), the $b_x$ have the right shape (correlation of 0.931 with the true $b_x$) and the readjusted $k_t$ follows the truth, including the **2018 spike**, which we discuss in 5.3.3.

```python hide
fig, ax = plt.subplots(1, 3, figsize=(11.6, 3.5))
xs = np.arange(100)
ax[0].plot(xs, AXv, color=MUTED, lw=2.6); ax[0].plot(xs, AXe, color=BLUE, lw=1.2)
ax[0].set_xlabel("age"); ax[0].set_ylabel("$a_x$ (log of the average rate)"); ax[0].text(3, -1.5, "true: gray\nestimated: blue", fontsize=8.5, color=INK2)
ax[1].plot(xs, BXv, color=MUTED, lw=2.6); ax[1].plot(xs, BXe, color=BLUE, lw=1.2)
ax[1].set_xlabel("age"); ax[1].set_ylabel("$b_x$")
ax[2].plot(YEARS, KTv, color=MUTED, lw=2.6); ax[2].plot(YEARS, KTe, color=BLUE, lw=1.2); ax[2].plot(YEARS, KTs, color=ORANGE, lw=1.0, ls="--")
ax[2].set_xlabel("year"); ax[2].set_ylabel("$k_t$"); ax[2].annotate("2018 spike", (2018, KTv[list(YEARS).index(2018)]), (1999, KTv[list(YEARS).index(2018)] + 2), fontsize=8.5, color=INK2, arrowprops=dict(arrowstyle="-", color=MUTED))
ax[2].text(1981, -18, "SVD alone (orange)\nreadjusted (blue)", fontsize=8.5, color=INK2)
fig.tight_layout(); fig.savefig("figures/ch05-lee-carter.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Lee–Carter model fitted to women: estimated $a_x$, $b_x$ and $k_t$ (blue) against the programmed truth (thick gray); in orange, $k_t$ from the SVD alone, before readjustment. Simulated data.](figures/ch05-lee-carter.png)

> 🧪 **An advantage of simulated data: honesty.** With real data, we cannot check whether $\hat b_x$ is "the true $b_x$": there is no such thing. Here we see that the estimate is **good but not exact**: the relative error on $b_x$ has a median of 6% between ages 20 and 90 (maximum 44%), and it carries over to $k_t$: the error of $k_t$ has a correlation of 0.61 with $k_t$ itself, the sign of a scale error. This estimation error will play a role in the projection.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercises 5.9 and 5.10.

### 5.3.3 Projecting the index $k_t$

The merit of the model is that it turns a problem of dimension 100 (one series per age) into a problem of **dimension 1**: the series $k_t$. Lee and Carter model it as a **random walk with drift**:

$$
k_{t+1} = k_t + \delta + \sigma\,\eta_{t+1}, \qquad \eta_t \sim \mathcal N(0,1) \text{ independent}.
$$

The natural estimator of the drift is the average slope, $\hat\delta = (k_T - k_1)/(T-1)$ (the intermediate increments cancel out), and that of $\sigma$ is the standard deviation of the increments $\Delta k_t = k_{t}-k_{t-1}$. The forecast $h$ years ahead is $k_T + h\,\hat\delta$, with a standard deviation $\sigma\sqrt{h}$ that **grows** with the horizon.

```python
delta, sigma = drift_sigma(KTe)                            # drift and standard deviation of the increments of k_t
print(f"estimated drift δ = {delta:.3f}   standard deviation σ = {sigma:.3f}")
```
<!--output-->
```text
estimated drift δ = -1.286   standard deviation σ = 1.895
```

The estimated drift is -1.286 per year, **very close to the programmed truth** ($-1.2$): the slope estimator, which depends only on the two endpoints, withstands the noise well. The estimated standard deviation is 1.90, **markedly higher** than the programmed truth ($\sigma=1$). Two causes combine, and each is instructive.

**First cause: the 2018 shock.** The dataset contains a transitory mortality spike in 2018 (an episode of excess mortality lasting a single year, of $+4$ on $k$). It adds about $+4$ to the increment of the shock year, then about $-4$ to that of the following year. The drift, which depends only on the endpoints, ignores it, but the standard deviation is strongly inflated by it. If we replace the 2018 value with the interpolation of its neighbors, we get 1.57. The right treatment depends on the nature of the shock: if it is **transitory** (epidemic, heat wave), we leave it out of the estimation of $\sigma$; if it is **permanent** (a structural break in the trend), we keep it and question the drift.

**Second cause: the estimation error of $k_t$.** The $\hat k_t$ are not the true $k_t$: each is estimated with an error of standard deviation $\tau\approx0.64$ according to the Fisher information of the Poisson model ($\tau_t^2 = 1/\sum_x D_{x,t}\,\hat b_x^2$). The estimated increments therefore have a variance of $\sigma^2 + 2\tau^2$ (two errors, each counted once, and independent from one year to the next), which gives a corrected $\sigma$ of $\sqrt{\hat\sigma^2 - 2\tau^2}\approx1.28$, closer to the truth (the variability actually realized by the true $k_t$ is 1.00 outside the shock). **Ignoring this correction makes the projection intervals too wide**: a caution that is sometimes intended, but better chosen than accidental.

Let us now project $k_t$ over 30 years (to 2049) by simulating 2,000 paths, with the estimated drift and the standard deviation after interpolation. Life expectancy at age 65 follows from $k$ through the table built with $a_x+b_x k$: we compute it for each level of $k$. The figure shows the fan of paths of $k_t$ and the corresponding life expectancy at age 65.

```python hide
i18 = list(YEARS).index(2018)
KTi = KTe.copy(); KTi[i18] = (KTi[i18 - 1] + KTi[i18 + 1]) / 2
delta_i, sigma_i = drift_sigma(KTi)
tau = np.array([1 / np.sqrt((D["F"][t].to_numpy() * BXe ** 2).sum()) for t in YEARS])
sigma_c = np.sqrt(max(sigma_i ** 2 - 2 * np.mean(tau ** 2), 0))
dv, sv_ = drift_sigma(KTv); dkv = np.delete(np.diff(KTv), [i18 - 1, i18]); sig_true = dkv.std(ddof=1)
d_hat, s_hat = drift_sigma(KTe)
NUM("delta_hat", round(d_hat, 3)); NUM("sigma_hat", round(s_hat, 2)); NUM("sigma_i", round(sigma_i, 2)); NUM("tau", round(float(np.mean(tau)), 2))
NUM("sigma_c", round(float(sigma_c), 2)); NUM("sigma_true", round(float(sig_true), 2)); NUM("sd_delta", round(sigma_i / np.sqrt(len(KTe) - 1), 2)); NUM("sd_delta_pct", round(100 * sigma_i / np.sqrt(len(KTe) - 1) / abs(d_hat)))
assert abs(d_hat + 1.2) < 0.2 and s_hat > 1.3 and sigma_c < sigma_i
H30 = 30
rng = np.random.default_rng(2024)
sim30 = lc_project(AXe, BXe, KTe, H30, 2000, delta_i, sigma_i, rng)
def qfull(k):
    return extend(q_from_m(np.exp(AXe + BXe * k)), P_GM)
grid_k = np.linspace(min(sim30.min(), KTe.min()) - 1, KTe.max() + 1, 40)
e65_g = np.array([life_table(qfull(k)).e[65] for k in grid_k])
e65_of = lambda k: np.interp(k, grid_k, e65_g)
e65_hist = np.array([e65_of(k) for k in KTe])
qs = np.percentile(sim30, [5, 25, 50, 75, 95], axis=0)
e65_qs = e65_of(qs)
NUM("e65_2019", round(float(e65_hist[-1]), 2)); NUM("e65_2049", round(float(e65_qs[2, -1]), 2))
NUM("e65_2049_lo", round(float(e65_qs[4, -1]), 2)); NUM("e65_2049_hi", round(float(e65_qs[0, -1]), 2))
NUM("e65_1980", round(float(e65_hist[0]), 2)); NUM("gain_e65", round(float(e65_qs[2, -1] - e65_hist[-1]), 1))
fig, ax = plt.subplots(1, 2, figsize=(10.4, 3.9))
fut = np.arange(2020, 2020 + H30)
ax[0].plot(YEARS, KTe, color=BLUE, lw=1.6)
ax[0].fill_between(fut, qs[0], qs[4], color=BLUE, alpha=0.15, lw=0); ax[0].fill_between(fut, qs[1], qs[3], color=BLUE, alpha=0.25, lw=0)
ax[0].plot(fut, qs[2], color=BLUE, lw=1.6, ls="--")
ax[0].set_xlabel("year"); ax[0].set_ylabel("index $k_t$"); ax[0].text(1982, -62, "shaded: 50% and 90% of the paths", fontsize=8.5, color=INK2)
ax[1].plot(YEARS, e65_hist, color=BLUE, lw=1.6)
ax[1].fill_between(fut, e65_qs[4], e65_qs[0], color=BLUE, alpha=0.15, lw=0); ax[1].fill_between(fut, e65_qs[3], e65_qs[1], color=BLUE, alpha=0.25, lw=0)
ax[1].plot(fut, e65_qs[2], color=BLUE, lw=1.6, ls="--")
ax[1].set_xlabel("year"); ax[1].set_ylabel("life expectancy at age 65 (years)")
fig.tight_layout(); fig.savefig("figures/ch05-projection.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM delta_hat -1.286
NUM sigma_hat 1.9
NUM sigma_i 1.57
NUM tau 0.64
NUM sigma_c 1.28
NUM sigma_true 1.0
NUM sd_delta 0.25
NUM sd_delta_pct 19
NUM e65_2019 14.47
NUM e65_2049 16.17
NUM e65_2049_lo 15.52
NUM e65_2049_hi 16.78
NUM e65_1980 12.21
NUM gain_e65 1.7
```

![Lee–Carter projection for women: index $k_t$ (left) and corresponding life expectancy at age 65 (right). The solid line is the estimated history, the dashed line the projected median, the dark and light areas the 50% and 90% intervals (2,000 paths). Simulated data.](figures/ch05-projection.png)

Life expectancy at age 65 goes from 14.47 years in 2019 (value smoothed by the model) to a median of 16.17 years in 2049 (90% interval: from 15.52 to 16.78 years), a median gain of 1.7 years over thirty years. The model **keeps adding time at the same pace as before**: if the past pace has stopped, the projection does not know it.

**Parameter uncertainty.** The interval above contains only the uncertainty of the **path** (the noise $\sigma\eta$). It ignores the fact that the drift itself is estimated: its standard deviation is about $\sigma/\sqrt{T-1}$, that is, 0.25 for a drift of -1.286, a relative imprecision of about 19%. We can take it into account by drawing the drift of each path from its estimation distribution (5.3.4).

> ⚠️ **A projection interval is just one more model.** The fan in the figure rests on the assumption of a random walk with **constant** drift, the same $b_x$ forever, and independent Gaussian errors. Nothing guarantees that the regularity of the past will continue: **model** uncertainty lies outside the interval.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercise 5.11.

### 5.3.4 Testing the model out of time, then putting a number on longevity risk

**A forecast is judged on data it has not seen.** Let us repeat the exercise showing the model only the years 1980 to 2009, project ten years ahead, and compare with what actually happened up to 2019.

```python hide
Mb = M["F"].loc[:, 1980:2009]
axb, bxb, ktb, _ = lc_fit(Mb)
ktb = lc_refit(axb, bxb, ktb, D["F"].loc[:, 1980:2009].to_numpy(), E["F"].loc[:, 1980:2009].to_numpy())
ib = list(range(1980, 2010)).index(2009)
db, sb = drift_sigma(ktb)
rng = np.random.default_rng(7)
simb = lc_project(axb, bxb, ktb, 10, 4000, db, sb, rng)
k19 = simb[:, -1]
lo, med, hi = np.percentile(k19, [5, 50, 95])
qb = lambda a_, b_, k: extend(q_from_m(np.exp(a_ + b_ * k)), P_GM)
k19_obs = lc_refit(axb, bxb, np.array([med]), D["F"][[2019]].to_numpy(), E["F"][[2019]].to_numpy())[0]   # 2019 index in the 1980–2009 normalization
e65_pred = life_table(qb(axb, bxb, med)).e[65]
e65_frozen = life_table(qb(axb, bxb, ktb[-1])).e[65]
e65_actual = TF19.e[65]                                 # life expectancy observed in 2019 (table of section 5.1.2)
NUM("kbt_med", round(med, 1)); NUM("kbt_lo", round(lo, 1)); NUM("kbt_hi", round(hi, 1)); NUM("k19_actual", round(k19_obs, 1))
NUM("e65_pred", round(e65_pred, 2)); NUM("e65_frozen", round(e65_frozen, 2)); NUM("e65_actual", round(e65_actual, 2))
NUM("err_pred", round(abs(e65_pred - e65_actual), 2)); NUM("err_frozen", round(abs(e65_frozen - e65_actual), 2)); NUM("ratio_err", round(abs(e65_frozen - e65_actual) / abs(e65_pred - e65_actual)))
assert lo < k19_obs < hi and abs(e65_pred - e65_actual) < abs(e65_frozen - e65_actual)
```
<!--output-->
```text
NUM kbt_med -30.3
NUM kbt_lo -39.3
NUM kbt_hi -21.7
NUM k19_actual -32.6
NUM e65_pred 14.34
NUM e65_frozen 13.79
NUM e65_actual 14.45
NUM err_pred 0.11
NUM err_frozen 0.66
NUM ratio_err 6
```

The model fitted on 1980–2009 predicts a median index of -30.3 for 2019 (90% interval: from -39.3 to -21.7); the value given by the deaths actually observed in 2019, computed with the same $a_x$ and $b_x$ and the same normalization, is -32.6, **inside the interval**. For life expectancy at age 65 in 2019, the forecast is 14.34 years against 14.45 in reality, an error of 0.11 year; the **naive** method (keeping the 2009 table as it is) would have given 13.79 years, an error of 0.66 year: **6 times more**. The projection does better than standing still, which is what we expected.

> ⚠️ **A flattering validation.** The data were simulated with exactly the Lee–Carter model: the fit can only be good. On real data, we expect a less well specified model (cohort effects, breaks) and larger forecast errors. The **protocol** (fit on the past, project, compare) is what to remember, not the score.

**The longevity risk of an annuity portfolio.** An insurer pays life annuities to people who are 65 in 2019. The cost of an annuity of one dollar per year paid in advance, discounted at 2%, can be computed in three ways:

1. **2019 period table**: we assume that the mortality of 2019 no longer changes;
2. **projected cohort table**: we follow the cohort, the mortality of each future year being the one the model projects (average value of the simulations);
3. **full distribution**: for each simulated path of $k_t$, we recompute the cost of the annuity, which gives a **distribution** of the cost.

The simulated paths each include a drift drawn from the estimation distribution (parameter uncertainty). The **99.5% quantile** of this distribution, compared with the mean, gives the **trend risk capital**: the amount to add to the reserves to cover a longevity scenario as unfavorable as one case in 200 (the 99.5% threshold is that of Solvency II, section 4.2; this is a teaching order of magnitude, not a regulatory calculation).

```python hide
Hh = 55
rng = np.random.default_rng(11)
N_S = 2000
dsim = rng.normal(delta_i, sigma_i / np.sqrt(len(KTe) - 1), N_S)
paths = KTe[-1] + np.cumsum(dsim[:, None] + rng.normal(0, sigma_i, (N_S, Hh)), axis=1)
kk = np.column_stack([np.full(N_S, KTe[-1]), paths[:, :Hh - 1]])
v_ = 1 / 1.02
pv = np.zeros(N_S); surv = np.ones(N_S)
for j in range(Hh):
    age = 65 + j
    pv += v_ ** j * surv
    m = np.exp(AXe[age] + BXe[age] * kk[:, j]) if age < 100 else gm_mu(age + 0.5, P_GM)
    surv = surv * np.exp(-m)
a_per = actuarial_values(qF19, 0.02)[1][65]
q995 = np.quantile(pv, 0.995)
NUM("a_per", round(a_per, 2)); NUM("a_coh", round(pv.mean(), 2)); NUM("a_q995", round(q995, 2))
NUM("cohort_extra", round(100 * (pv.mean() / a_per - 1), 1)); NUM("trend_cap", round(100 * (q995 / pv.mean() - 1), 1))
NUM("cv_trend", round(100 * pv.std() / pv.mean(), 1))
a_shock = actuarial_values(np.minimum(0.8 * qF19, 1.0), 0.02)[1][65]
NUM("shock20", round(100 * (a_shock / a_per - 1), 1))
# individual risk: lifetimes simulated under the average scenario
kavg = np.concatenate([[KTe[-1]], KTe[-1] + delta_i * np.arange(1, Hh)])
qsc = np.array([1 - np.exp(-(np.exp(AXe[65 + j] + BXe[65 + j] * kavg[j]) if 65 + j < 100 else gm_mu(65 + j + 0.5, P_GM))) for j in range(Hh)]); qsc[-1] = 1.0
rng = np.random.default_rng(5); n_i = 50000; alive = np.ones(n_i, bool); pvi = np.zeros(n_i)
for j in range(Hh):
    pvi += v_ ** j * alive; alive &= rng.random(n_i) >= qsc[j]
cv1 = pvi.std() / pvi.mean()
NUM("cv_indiv", round(100 * cv1)); NUM("cv_100", round(100 * cv1 / np.sqrt(100), 1)); NUM("cv_1000", round(100 * cv1 / np.sqrt(1000), 1)); NUM("cv_10000", round(100 * cv1 / np.sqrt(10000), 2))
n_cross = (cv1 / (pv.std() / pv.mean())) ** 2
NUM("n_cross", round(n_cross, -2))
fig, ax = plt.subplots(1, 2, figsize=(10.4, 3.9))
ax[0].hist(pv, bins=40, color=BLUE, alpha=0.8)
for val, col in [(a_per, VIOLET), (pv.mean(), INK2), (q995, RED)]:
    ax[0].axvline(val, color=col, lw=1.4)
ymax = ax[0].get_ylim()[1]; ax[0].set_ylim(0, ymax * 1.22)
ax[0].text(a_per + 0.01, ymax * 1.12, "2019 period", color=VIOLET, fontsize=8.5, ha="left")
ax[0].text(pv.mean() + 0.01, ymax * 1.12, "mean", color=INK2, fontsize=8.5, ha="left")
ax[0].text(q995 - 0.01, ymax * 1.12, "99.5% quantile", color=RED, fontsize=8.5, ha="right")
ax[0].set_xlabel("cost of an annuity of $1 per year at age 65"); ax[0].set_ylabel("number of paths")
Ns = np.logspace(1, 5, 40)
ax[1].plot(Ns, 100 * cv1 / np.sqrt(Ns), color=BLUE, lw=1.8)
ax[1].axhline(100 * pv.std() / pv.mean(), color=RED, lw=1.6, ls="--")
ax[1].set_xscale("log"); ax[1].set_yscale("log")
ax[1].set_xlabel("number of annuitants $N$"); ax[1].set_ylabel("relative sd of the average cost per annuitant (%)")
ax[1].text(12, 100 * pv.std() / pv.mean() * 1.2, "trend risk (not diversifiable)", color=RED, fontsize=8.5)
ax[1].text(1.3e3, 100 * cv1 / np.sqrt(1.3e3) * 1.6, "individual risk", color=BLUE, fontsize=8.5)
fig.tight_layout(); fig.savefig("figures/ch05-longevity.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM a_per 12.65
NUM a_coh 13.03
NUM a_q995 13.4
NUM cohort_extra 3.0
NUM trend_cap 2.8
NUM cv_trend 1.0
NUM shock20 9.1
NUM cv_indiv 45
NUM cv_100 4.5
NUM cv_1000 1.4
NUM cv_10000 0.45
NUM n_cross 1900.0
```

The results: the annuity costs \$12.65 per dollar of annuity with the 2019 period table, **\$13.03** with the projected cohort table (3.0% more: the price of ignoring future improvement), and the 99.5% quantile of the distribution is \$13.40, that is, 2.8% above the mean. The coefficient of variation of the cost due to the trend is 1.0%.

This figure of 2.8% is **small**, and we should be wary of it for two reasons. First, it depends on the assumption of a random walk with constant drift, which leaves no room for a break in the trend. Second, it is far below the jolt we would get by simply assuming that death rates are **20% lower** than expected forever: that would raise the cost of the annuity by 9.1%. Prudential frameworks use flat shocks of this order (a parameter to be checked in the texts in force) precisely because the **true** model uncertainty is greater than that of a model fitted on a recent past: this is the meaning of regulatory prudence, which does not measure the same risk as the statistical interval of the figure.

![Longevity risk of an annuity portfolio at age 65 (women, 2019, i = 2%). Left: cost of an annuity of \$1 per year over 2,000 paths of the trend, with the period table (violet), the mean (gray) and the 99.5% quantile (red). Right: relative standard deviation of the average cost per annuitant by number of annuitants, individual risk (blue) and trend risk (red). Simulated data.](figures/ch05-longevity.png)

The right-hand figure shows how different in nature the two risks are. **Individual risk** (an annuitant lives more or less long) has a coefficient of variation of 45% for a single annuitant; it **is diluted** as the number grows: 4.5% for 100 annuitants, 1.4% for 1,000, 0.45% for 10,000. **Trend risk** (the whole cohort lives longer than expected) hits the entire portfolio at the same time: it **cannot be pooled away**, and the remaining risk does not go below about 1.0%, whatever the number of annuitants. Beyond about 1,900 annuitants, it is the one that dominates.

> 💡 **Intuition.** The law of large numbers makes **chance** disappear (who dies this year), not **model or trend errors** (how mortality evolves for everyone). It is the same principle as in chapter 3 for market risk: diversification protects against idiosyncratic noise, not against a common factor. Reinsurance and longevity risk transfer (chapter 6) target precisely this common factor.

> 📒 **Practice.** Workbook, chapter 5: applications 5.7 and 5.8, exercise 5.12.

### 5.3.5 Limits of the model

The Lee–Carter model is a **reference**, not a truth. Here are its limits, to keep in mind when reading a projection:

- **A single factor.** A single $k_t$ forces all ages to move in a perfectly correlated way, at the pace $b_x$. Models with several factors, or models that separate age, period and **cohort** effects (for example Cairns–Blake–Dowd, Renshaw–Haberman, age-period-cohort), correct this flaw by adding parameters.
- **Noise that is poorly accounted for.** Fitting by SVD assumes errors of equal variance on the logarithms, which is false (Poisson noise is much stronger at ages with few deaths). The formulation of **Brouhns, Denuit and Vermunt** fits the Poisson likelihood directly and corrects this flaw; the readjustment of the second step is an approximation of it.
- **A constant drift.** Nothing in the data proves that the pace of improvement will stay that of the past. Several countries have experienced slowdowns, and accelerations in waves (depending on the cause of death), which neither the constant drift nor the fan in the figure contains.
- **Shocks of different kinds.** A transitory spike (2018 here) is not a break, but we had to identify it **by hand**. Epidemics and heat waves are handled with separate event terms.
- **The truth is not known.** On real data, we cannot compare the estimates with the truth: out-of-time validation (5.3.4) is the best safeguard, and it is never final.

> ✅ **Key takeaways (5.3).**
> - $\ln m_{x,t}=a_x+b_xk_t$: average profile, sensitivity by age, time index; constraints $\sum k_t=0$ and $\sum b_x=1$. Fitted by SVD (best rank-1 approximation), then $k_t$ is readjusted to the deaths.
> - We project $k_t$ with a random walk with drift: the drift is well estimated by the endpoints, but $\sigma$ is **inflated** by the estimation error of $k_t$ and by transitory shocks.
> - **Validate out of time**: on these data, the projection does much better than freezing the table.
> - **Longevity risk** has two components: an individual risk, which can be pooled, and a trend risk, which cannot. The latter caps the precision of an annuity portfolio.
> - Capital figures are **conditional** on the model: flat regulatory shocks are wider than the statistical interval because they also cover model uncertainty.

> 📒 **Practice.** Workbook, chapter 5: applications 5.6 to 5.8, exercises 5.9 to 5.12.
