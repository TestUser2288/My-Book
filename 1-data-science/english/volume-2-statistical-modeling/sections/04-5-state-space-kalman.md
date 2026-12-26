## 4.5 ➕ Going further: state space models and the Kalman filter

> 🧭 **Optional section.** It needs no new prerequisite (only chapter 1 of this volume and section 4.2), but it is more abstract than the rest of the chapter. It is worth the detour: the ARIMA models of 4.2 are **a special case** of this framework, and the **Kalman filter** you are about to build is the algorithm that computed, behind the scenes, all the likelihoods of `SARIMAX`.

### 4.5.1 The idea: a hidden state, noisy observations

The owner would like to know the **true level** of the shop's sales, that is, what revenue would be without the accidents of the month (one big order, one rainy day). All that can be observed is the month's revenue, which is **the true level plus noise**. The true level itself evolves slowly. This is a problem with **two layers**:

- an **observation equation**: what we measure, $y_t=\mu_t+\varepsilon_t$, with $\varepsilon_t\sim\mathcal N(0,\sigma_\varepsilon^2)$;
- a **state equation**: how the hidden state evolves, $\mu_{t+1}=\mu_t+\eta_t$, with $\eta_t\sim\mathcal N(0,\sigma_\eta^2)$.

This is the **local level model**. The level $\mu_t$ is a random walk (it drifts without returning), which we observe only through the noise $\varepsilon_t$. The whole problem is to **reconstruct** $\mu_t$ from the $y_t$: that is the job of the **Kalman filter**. The idea extends to a state with several components (level, slope, season, regression), and to missing observations; we will see both.

### 4.5.2 The Kalman filter, by hand

At each date, the filter holds a **belief** about the state: a normal distribution $\mathcal N(a,P)$ where $a$ is the best estimate and $P$ the uncertainty. It alternates two moves.

1. **Prediction.** Between two dates, the level drifts: the estimate does not move ($a_{t+1|t}=a_{t|t}$) but the uncertainty grows: $P_{t+1|t}=P_{t|t}+\sigma_\eta^2$.
2. **Update.** We observe $y_t$. The **innovation** $v_t=y_t-a_{t|t-1}$ is the surprise (what we had not predicted). We correct the estimate by a fraction $K_t$ of this surprise:
$$a_{t|t}=a_{t|t-1}+K_t\,v_t,\qquad K_t=\frac{P_{t|t-1}}{P_{t|t-1}+\sigma_\varepsilon^2},\qquad P_{t|t}=(1-K_t)\,P_{t|t-1}.$$

The coefficient $K_t$ is called the **Kalman gain**. It lies between 0 and 1 and arbitrates between two sources of information: the old belief (if it is uncertain, $P$ is large and $K$ close to 1: we trust the measurement) and the measurement (if it is noisy, $\sigma_\varepsilon^2$ is large and $K$ close to 0: we trust the old belief).

> 📐 **Where does the formula come from?** It is the simplest Bayesian calculation: a normal prior $\mathcal N(a,P)$ on $\mu$, and a measurement $y=\mu+\varepsilon$ with $\varepsilon\sim\mathcal N(0,\sigma^2)$. The *posterior* distribution of $\mu$ is normal, with a precision (inverse of the variance) **equal to the sum of the precisions**: $\dfrac1{P_{\text{post}}}=\dfrac1P+\dfrac1{\sigma^2}$, hence $P_{\text{post}}=\dfrac{P\sigma^2}{P+\sigma^2}=(1-K)P$; and with a mean equal to the **average of the two pieces of information weighted by their precision**: $a_{\text{post}}=\dfrac{a/P+y/\sigma^2}{1/P+1/\sigma^2}=a+K(y-a)$. The Kalman filter is therefore a repeated Bayesian update, with an "aging" step in between (we will meet this principle again in chapter 6).

> 💡 **Worked by hand.** Take $\sigma_\varepsilon^2=4$, $\sigma_\eta^2=1$, and an initial belief $\mathcal N(100,\,5)$ about the level before the first measurement. We observe $y_1=103$, $y_2=101$, $y_3=106$.
>
> **Date 1.** $a_{1|0}=100$, $P_{1|0}=5$. Variance of the innovation: $F_1=P+\sigma_\varepsilon^2=9$. Gain $K_1=5/9=0.5556$. Surprise $v_1=103-100=3$. So $a_{1|1}=100+0.5556\times3=101.667$ and $P_{1|1}=5\times(1-0.5556)=2.222$.
> **Date 2.** Prediction: $a_{2|1}=101.667$, $P_{2|1}=2.222+1=3.222$. $F_2=7.222$, $K_2=3.222/7.222=0.4462$. Surprise $v_2=101-101.667=-0.667$. So $a_{2|2}=101.667+0.4462\times(-0.667)=101.369$ and $P_{2|2}=3.222\times(1-0.4462)=1.785$.
> **Date 3.** $P_{3|2}=2.785$, $F_3=6.785$, $K_3=0.4104$, $v_3=106-101.369=4.631$, $a_{3|3}=101.369+0.4104\times4.631=103.270$, $P_{3|3}=1.642$.
>
> Notice two things: the gain **decreases** (0.56, then 0.45, then 0.41) as we learn more, and the uncertainty $P_{t|t}$ decreases too.

### 4.5.3 The Kalman filter in numpy, compared with statsmodels

The complete filter for the local level takes about twenty lines (we program it step by step in application 4.2 of the workbook). It also handles **missing observations** (a `NaN` value): in that case we do **only the prediction**, without an update, and the uncertainty grows. At each step, it accumulates the Gaussian **log-likelihood** of the innovations (this is what software optimizes to estimate the variances).

> 📒 **Practice.** Workbook, chapter 4: application 4.2 (the Kalman filter in numpy).

```python hide
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.tsa.statespace.structural import UnobservedComponents

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"

def kalman_local_level(y, s2_eps, s2_eta, a0, P0):
    """Kalman filter of the local level. (a0, P0) = belief about the level BEFORE the first observation."""
    n = len(y)
    out = {k: np.zeros(n) for k in ["a_pred", "P_pred", "F", "K", "v", "a_filt", "P_filt"]}
    a, P, loglik = a0, P0, 0.0
    for t in range(n):
        out["a_pred"][t], out["P_pred"][t] = a, P
        if np.isnan(y[t]):                                    # missing observation: no update
            out["F"][t] = out["K"][t] = out["v"][t] = np.nan
            a_f, P_f = a, P
        else:
            F = P + s2_eps                                    # variance of the innovation
            v = y[t] - a                                      # innovation (surprise)
            K = P / F                                         # Kalman gain
            a_f, P_f = a + K * v, P * (1 - K)
            loglik += -0.5 * (np.log(2 * np.pi * F) + v ** 2 / F)
            out["F"][t], out["K"][t], out["v"][t] = F, K, v
        out["a_filt"][t], out["P_filt"][t] = a_f, P_f
        a, P = a_f, P_f + s2_eta                              # prediction for the next date
    out["loglik"] = loglik
    return out

obs = np.array([103.0, 101.0, 106.0])
r = kalman_local_level(obs, s2_eps=4.0, s2_eta=1.0, a0=100.0, P0=5.0)
print(pd.DataFrame({k: r[k] for k in ["a_pred", "P_pred", "F", "K", "v", "a_filt", "P_filt"]}, index=[1, 2, 3]).round(4).to_string())

# the same thing with statsmodels, with the same known initial belief
mod = UnobservedComponents(obs, level="llevel")
mod.ssm.initialize_known(np.array([100.0]), np.array([[5.0]]))
mod.ssm.loglikelihood_burn = 0                               # by default, statsmodels ignores the 1st term of the likelihood
res_sm = mod.smooth([4.0, 1.0])                              # variances: irregular (4), level (1)
print("\nstatsmodels filtered state:", res_sm.filtered_state[0].round(4), "| filtered variances:", res_sm.filtered_state_cov[0, 0].round(4))
print("log-likelihood: numpy =", round(r["loglik"], 4), "| statsmodels =", round(res_sm.llf, 4))
```
<!--output-->
```text
     a_pred  P_pred       F       K       v    a_filt  P_filt
1  100.0000  5.0000  9.0000  0.5556  3.0000  101.6667  2.2222
2  101.6667  3.2222  7.2222  0.4462 -0.6667  101.3692  1.7846
3  101.3692  2.7846  6.7846  0.4104  4.6308  103.2698  1.6417

statsmodels filtered state: [101.6667 101.3692 103.2698] | filtered variances: [2.2222 1.7846 1.6417]
log-likelihood: numpy = -7.9124 | statsmodels = -7.9124
```

The filter written in numpy gives the values computed by hand (101.667, 101.369, 103.270) and those of `statsmodels`, **to four decimal places**, including the log-likelihood.

#### Estimating the variances

In practice, we know neither $\sigma_\varepsilon^2$ nor $\sigma_\eta^2$: we **estimate them by maximum likelihood**. On a **simulated** local level of 200 points (programmed variances: 4 for the observation noise and 1 for the level), maximum likelihood gives $3.05$ (standard error $0.45$) and $1.45$ (standard error $0.38$).

```python hide
rng = np.random.default_rng(5)
n = 200
level = 100 + np.cumsum(rng.normal(0, 1.0, n))                # sigma_eta = 1
y_sim = level + rng.normal(0, 2.0, n)                         # sigma_eps = 2

mod = UnobservedComponents(y_sim, level="llevel")
fitted = mod.fit(disp=False)
print(pd.DataFrame({"programmed": [4.0, 1.0], "estimated": fitted.params, "std error": fitted.bse},
                   index=["variance of the observation noise", "variance of the level"]).round(3).to_string())

```
<!--output-->
```text
                                   programmed  estimated  std error
variance of the observation noise         4.0      3.051      0.445
variance of the level                     1.0      1.453      0.382
```

> ⚠️ **Estimating two variances is hard.** The estimates are in the right region (3.05 for 4 and 1.45 for 1) but with **large standard errors** (the observation variance is underestimated by about two standard errors): from the series alone, the share of "measurement noise" and that of the "true drift" of the level are hard to separate, like $\varphi$ and $\theta$ in 4.2.3. Only the **ratio** $q=\sigma_\eta^2/\sigma_\varepsilon^2$ governs the behavior of the filter (we see this below), which limits the effect of this uncertainty on the forecasts.

### 4.5.4 Steady state and exponential smoothing

Once the filter has run long enough, the gain $K_t$ **settles** at a value $K_\infty$. Let us compute it for $\sigma_\varepsilon^2=4$ and $\sigma_\eta^2=1$: in the steady state, the predicted variance $p=P_{t+1|t}$ satisfies $p=\dfrac{p\,\sigma_\varepsilon^2}{p+\sigma_\varepsilon^2}+\sigma_\eta^2$. Multiplying by $p+4$: $p(p+4)=4p+(p+4)$, that is $p^2-p-4=0$, hence $p=\dfrac{1+\sqrt{17}}2\approx2.562$ and $K_\infty=\dfrac p{p+4}\approx0.390$.

Now, once $K$ is constant, the update becomes $a_{t|t}=a_{t-1|t-1}+K\,(y_t-a_{t-1|t-1})=K\,y_t+(1-K)\,a_{t-1|t-1}$: exactly **simple exponential smoothing** with parameter $\alpha=K_\infty$ (the exponential moving average that forecasters know well). Exponential smoothing is therefore the Kalman filter of a local level in its steady state. A numerical check on the simulated series confirms it.

```python hide
r = kalman_local_level(y_sim, 4.0, 1.0, a0=100.0, P0=25.0)
p = (1 + np.sqrt(17)) / 2
print("final gain of the filter:", round(r["K"][-1], 5), "| theory p/(p+4):", round(p / (p + 4), 5))

alpha = p / (p + 4)
smoothed = np.zeros(n)
smoothed[0] = r["a_filt"][0]
for t in range(1, n):
    smoothed[t] = alpha * y_sim[t] + (1 - alpha) * smoothed[t - 1]
print("largest gap between exponential smoothing and Kalman filter, after 30 steps:", f"{np.abs(smoothed[30:] - r['a_filt'][30:]).max():.1e}")
```
<!--output-->
```text
final gain of the filter: 0.39039 | theory p/(p+4): 0.39039
largest gap between exponential smoothing and Kalman filter, after 30 steps: 2.2e-07
```

The gain converges to its theoretical value, and exponential smoothing with $\alpha=0.39$ **is** the Kalman filter once the steady state is reached (a gap of the order of $10^{-7}$). The faster the level moves relative to the noise (large $q$), the larger $K_\infty$: the filter quickly "forgets" the past.

### 4.5.5 A structural model for the shop's sales

The appeal of state space models is that they **put together** components we understand: a level, a slope, a season, explanatory variables. This is called a **structural model**. For our sales (in logarithms, 96 training months), let us take a level, a slope, a season of period 12 and the variables `promo` and `covid`. To begin with, let the slope evolve randomly (the classic *local linear trend*):

```python hide
sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"]).set_index("month")
sales.index.freq = "MS"
y = np.log(sales["revenue"])
train, test = y[:"2023-12"], y["2024-01":]
X = sales[["promo", "covid"]].astype(float)
Xtr, Xte = X[:"2023-12"], X["2024-01":]

mod_lt = UnobservedComponents(train, exog=Xtr, level="lltrend", seasonal=12, stochastic_seasonal=False)
fit_lt = mod_lt.fit(disp=False, maxiter=300)
print(pd.Series(fit_lt.params, index=mod_lt.param_names).round(5).to_string())
```
<!--output-->
```text
sigma2.irregular    0.00141
sigma2.level        0.00276
sigma2.trend        0.00000
beta.promo          0.11356
beta.covid         -0.54473
```

The estimation gives a **slope variance equal to zero** (`sigma2.trend` $=0.0000$; the other variances are $0.0014$ for the irregular noise and $0.0028$ for the level): the data say that the slope is **constant**. The level then drifts at a constant speed, with random shocks. Let us keep an even simpler model, a random walk with drift (in statsmodels language, `level="rwdrift"`): it drops the irregular noise too, so that all the randomness goes into the level. The season stays **deterministic** (a fixed profile):

```python
mod_ss = UnobservedComponents(train, exog=Xtr, level="rwdrift", seasonal=12, stochastic_seasonal=False)
fit_ss = mod_ss.fit(disp=False, maxiter=300)
print(pd.Series(fit_ss.params, index=mod_ss.param_names).round(4).to_string())
```
<!--output-->
```text
sigma2.level    0.0054
beta.promo      0.1090
beta.covid     -0.5263
```

```python hide
fc_ss = fit_ss.get_forecast(24, exog=Xte).predicted_mean
print("\nRMSE (log) over the 24 test months:", round(np.sqrt(np.mean((test - fc_ss) ** 2)), 4),
      "| bias (y - forecast):", round(float(np.mean(test - fc_ss)), 4))
```
<!--output-->
```text

RMSE (log) over the 24 test months: 0.0819 | bias (y - forecast): -0.0364
```

The estimated variance and effects are shown above; over the 24 test months, the structural model has an error (RMSE on the log scale) of $0.082$ and a bias of $-0.036$: this error lies between that of model B (0.074) and those of models A and C (about 0.10). It estimates the promotion effect at about $+0.11$ and the COVID effect at about $-0.53$, values close to those of 4.2. Let us look at the components that we can **read** in this model: the level (the series without its season, promotions and COVID) and the seasonal profile.

```python hide
names = mod_ss.state_names                                                        # names of the components of the hidden state
smoothed_level = pd.Series(fit_ss.smoothed_state[names.index("level")], index=train.index)       # level component
smoothed_season = pd.Series(fit_ss.smoothed_state[names.index("seasonal")], index=train.index)   # seasonal component at date t
print("components of the state:", names[:4], "...")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.6), gridspec_kw={"width_ratios": [1.5, 1]})
ax1.plot(train.index, train, color="#c3c2b7", lw=1.2, label="observed log(revenue)")
ax1.plot(smoothed_level.index, smoothed_level, color=VIOLET, lw=2.2, label="estimated level (Kalman filter)")
ax1.set_title("The level, without season, promotions or COVID", fontsize=10)
ax1.legend(fontsize=8, loc="upper left")
profile = smoothed_season["2023-01":"2023-12"]
ax2.bar(range(1, 13), 100 * (np.exp(profile.values) - 1), color=AQUA)
ax2.set_xticks(range(1, 13))
ax2.set_xticklabels(["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"])
ax2.set_title("Seasonal profile (deviation from the level, in %)", fontsize=10)
ax2.axhline(0, color="#898781", lw=0.8)
for ax in (ax1, ax2):
    ax.grid(True, color="#e1e0d9", lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("figures/ch04-structural.png", bbox_inches="tight")
print("deviation of December from the level:", round(100 * (np.exp(profile.iloc[-1]) - 1)), "%; of January:", round(100 * (np.exp(profile.iloc[0]) - 1)), "%")
```
<!--output-->
```text
components of the state: ['level', 'trend', 'seasonal', 'seasonal.L1'] ...
deviation of December from the level: 59 %; of January: -38 %
```

![Left: the logarithm of revenue (gray) and the level estimated by the Kalman filter (violet), without the season, the promotions or COVID. Right: the estimated seasonal profile, with the December peak and the January dip.](figures/ch04-structural.png)

The estimated seasonal profile gives $+59\%$ in December and $-38\%$ in January relative to the level. Notice that the level still moves from month to month: without an irregular term, this model puts all the noise into the level instead of removing it.

### 4.5.6 Filling a gap: missing data

A decisive strength of the Kalman filter is that it handles **missing observations** with no tinkering: at a date without a measurement, it only predicts (the uncertainty grows), and **smoothing** (which also uses the future) reconstructs the missing value with its uncertainty interval. A realistic case: the owner's books have lost the sales from **March to August 2022**. We erase these six months from the training series (we know the true values, so we can check), fit the model on what is left, then **reconstruct** the missing months. Here are the results (logarithm of revenue), with the Kalman uncertainty interval and, for comparison, two model-free methods (linear interpolation, and "same month last year" corrected for yearly growth):

```python hide-code
gap = train["2022-03":"2022-08"].index
true_values = train[gap].copy()
train_gap = train.copy()
train_gap[gap] = np.nan

mod_na = UnobservedComponents(train_gap, exog=Xtr, level="rwdrift", seasonal=12, stochastic_seasonal=False)
fit_na = mod_na.fit(disp=False, maxiter=300)
smoothing = fit_na.smoother_results
estim = pd.Series(smoothing.smoothed_forecasts[0], index=train.index)[gap]
se = pd.Series(np.sqrt(smoothing.smoothed_forecasts_error_cov[0, 0]), index=train.index)[gap]

# two model-free methods, for comparison: linear interpolation, and "same month last year" corrected for yearly growth
linear = pd.Series(np.interp(np.arange(6), [-1, 6], [train["2022-02"].iloc[0], train["2022-09"].iloc[0]]), index=gap)
growth = (train - train.shift(12))[:"2022-02"].mean()
last_year = pd.Series(train.shift(12)[gap].values + growth, index=gap)

tab = pd.DataFrame({"true (log)": true_values, "Kalman": estim, "± 1.96 se": 1.96 * se, "linear interp.": linear, "last year + growth": last_year})
print(tab.round(3).to_string())
rmse = lambda a, b: np.sqrt(np.mean((a - b) ** 2))
print("\nreconstruction RMSE (log): Kalman =", round(rmse(true_values, estim), 3), "| linear interpolation =", round(rmse(true_values, linear), 3),
      "| last year corrected =", round(rmse(true_values, last_year), 3))
print("actual months inside the 95% Kalman interval:", int(((true_values >= estim - 1.96 * se) & (true_values <= estim + 1.96 * se)).sum()), "out of 6")
```
<!--output-->
```text
            true (log)  Kalman  ± 1.96 se  linear interp.  last year + growth
month                                                                        
2022-03-01       7.400   7.371      0.142           7.127               7.491
2022-04-01       7.553   7.442      0.183           7.182               7.553
2022-05-01       7.711   7.550      0.201           7.238               7.706
2022-06-01       7.667   7.661      0.201           7.293               7.881
2022-07-01       7.803   7.722      0.183           7.349               7.909
2022-08-01       7.717   7.674      0.142           7.404               7.701

reconstruction RMSE (log): Kalman = 0.089 | linear interpolation = 0.383 | last year corrected = 0.104
actual months inside the 95% Kalman interval: 6 out of 6
```

The filter reconstructs the six months with a root mean squared error of 0.09 on the log scale (that is 9%), and the six true values fall inside its 95% interval, which is wider in the middle of the gap (where we are farthest from the measurements). This is much better than **linear interpolation** (0.38), which ignores the season and flattens a bump that really exists. The comparison with "last year corrected for growth" (0.10) is closer: that method already uses the season, but not the information in the months around the gap. The filter's errors are not zero: the largest, in May, is about 0.16.

> 📒 **Practice.** Workbook, chapter 4: exercise 4.10.

> ✅ **Key takeaways.**
> - A **state space model** separates a **hidden state** (level, slope, season…) that evolves from **noisy observations**. ARIMA models are a special case.
> - The **Kalman filter** alternates **prediction** (the uncertainty grows) and **update**: $a\leftarrow a+K(y-a)$, with the **gain** $K=P/(P+\sigma_\varepsilon^2)$ arbitrating between old belief and measurement. It is a repeated Bayesian update.
> - It also provides the **log-likelihood** of the data: this is what is used to estimate the parameters (variances), in `SARIMAX` as in `UnobservedComponents`.
> - In the steady state, the filter of a local level **is** exponential smoothing with parameter $\alpha=K_\infty$.
> - **Structural models** assemble level, slope, season and explanatory variables into readable components; here, a slope variance estimated at zero simplified the model.
> - **Missing observations** are handled naturally (predict without updating, then smooth), with an honest uncertainty.
