# Chapter 4: Time Series — exercises and applications

> 🧭 This workbook chapter goes with chapter 4 of the book. It contains **four guided applications** (forecasting 2026, programming the Kalman filter, writing a Prophet-style model, rolling-origin validation) and **thirteen solved exercises**. The data are those of the book: `data/monthly_sales.csv` (120 months of revenue and number of orders, with the indicators `promo` and `covid`). Try by hand or on paper first, then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis.

The chapter is **self-contained**: the block below prepares the data and the imports shared by everything that follows.

```python
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.statespace.sarimax import SARIMAX

sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"]).set_index("month")
sales.index.freq = "MS"
y = np.log(sales["revenue"])                         # we model the logarithm of revenue
X = sales[["promo", "covid"]].astype(float)          # known explanatory variables
train, test = y[:"2023-12"], y["2024-01":]           # 96 months to learn from, 24 test months
```

## Applications

### Application 4.1 — The sales of 2026

**Context.** The owner is preparing the budget for 2026, and wants the forecast **month by month**, with a range, and the **total for the year** with its uncertainty. We take up the model selected in section 4.3 of the book, the SARIMAX$(1,0,0)(0,1,1)_{12}$ with a linear trend and the variables `promo` and `covid`, fitted this time on all **120** available months.

**Step 1: forecast 2026 month by month.** A model with explanatory variables requires their future values: we assume no crisis (`covid` at zero) and one promotion in December (decided by the owner).

```python
X_2026 = pd.DataFrame({"promo": [0.0] * 11 + [1.0], "covid": [0.0] * 12},
                      index=pd.date_range("2026-01-01", periods=12, freq="MS"))
final = SARIMAX(y, exog=X, order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="ct").fit(disp=False, maxiter=300)
pf = final.get_forecast(12, exog=X_2026)
ci = np.asarray(pf.conf_int(alpha=0.05))                 # 95% interval, on the log scale
summary = pd.DataFrame({"forecast ($)": np.exp(pf.predicted_mean.values), "95% CI low": np.exp(ci[:, 0]), "95% CI high": np.exp(ci[:, 1])},
                       index=X_2026.index.strftime("%Y-%m")).round(0).astype(int)
print(summary.to_string())
```
<!--output-->
```text
         forecast ($)  95% CI low  95% CI high
2026-01          1414        1214         1648
2026-02          1694        1434         2001
2026-03          2130        1799         2522
2026-04          2207        1863         2614
2026-05          2495        2106         2956
2026-06          2881        2431         3413
2026-07          2864        2418         3393
2026-08          2637        2226         3124
2026-09          2067        1745         2449
2026-10          1873        1581         2219
2026-11          2602        2197         3083
2026-12          4195        3541         4970
```

We return to dollars through the exponential (section 4.3.2 of the book: this gives the **median**, and the bounds transform without difficulty). The January dip, the summer plateau and the December peak stand out clearly.

**Step 2: the total for the year, by simulation.** The errors of the twelve months are **correlated**, but not perfectly: we can neither add up the monthly bounds nor treat the months as independent. So we draw 2,000 plausible future trajectories from the model (drawing the initial state and the shocks ourselves, so that the result is reproducible) and add up the 12 months of each.

```python
a_end = final.predicted_state[:, -1]                      # distribution of the hidden state just after the last observation
P_end = final.predicted_state_cov[:, :, -1]
sigma = np.sqrt(final.params["sigma2"])

def one_trajectory(seed):
    rng = np.random.default_rng(seed)
    state0 = rng.multivariate_normal(a_end, P_end, method="eigh")
    shocks = rng.normal(0, sigma, size=(12, 1))
    return final.simulate(12, measurement_shocks=np.zeros((12, 1)), state_shocks=shocks, initial_state=state0,
                          anchor="end", exog=X_2026).values

totals = np.exp(np.array([one_trajectory(k) for k in range(2000)]).T).sum(axis=0)
total_2025 = sales["revenue"]["2025-01":"2025-12"].sum()
p10, p50, p90 = np.percentile(totals, [10, 50, 90])
p025, p975 = np.percentile(totals, [2.5, 97.5])
print(f"observed 2025 total: ${total_2025:,.0f}")
print(f"forecast 2026 total: median ${p50:,.0f} | 80% interval [{p10:,.0f}, {p90:,.0f}] | 95% interval [{p025:,.0f}, {p975:,.0f}]")
print(f"forecast growth over 2025: {100 * (p50 / total_2025 - 1):+.1f}%")
```
<!--output-->
```text
observed 2025 total: $27,630
forecast 2026 total: median $29,169 | 80% interval [27,823, 30,597] | 95% interval [27,073, 31,397]
forecast growth over 2025: +5.6%
```

The 80% range is a good budgeting tool: "in eight cases out of ten, the year will fall between these two amounts". It assumes that the structure observed from 2016 to 2025 continues.

**Step 3: a scenario.** What happens to December if the owner gives up the promotion? We only need to change the future explanatory variable.

```python
X_without = X_2026.copy()
X_without.loc["2026-12-01", "promo"] = 0.0
without = final.get_forecast(12, exog=X_without).predicted_mean
with_promo = pf.predicted_mean
print(f"December 2026: ${np.exp(with_promo.iloc[-1]):,.0f} with the promotion, ${np.exp(without.iloc[-1]):,.0f} without")
print(f"ratio without / with: {np.exp(without.iloc[-1] - with_promo.iloc[-1]):.3f}")
```
<!--output-->
```text
December 2026: $4,195 with the promotion, $3,896 without
ratio without / with: 0.929
```

> **Your turn.** (1) Redo step 1 assuming **two** promotions (June and December). (2) Is a new COVID-like shock lasting three months in 2026 inside the intervals? What would you have to change to handle it? (3) Compare the yearly median with the one given by the seasonal naive with drift (section 4.3.4 of the book).

### Application 4.2 — The Kalman filter in numpy

**Context.** The book (section 4.5) describes the Kalman filter of a local level: a belief $\mathcal N(a,P)$ about the level, which alternates **prediction** (the uncertainty grows) and **update** (we correct by a fraction $K$ of the surprise). You will program it, compare it with `statsmodels`, estimate variances, and find exponential smoothing again.

**Step 1: the function.** It also handles missing observations (`NaN`): in that case, we predict without updating. It accumulates the Gaussian log-likelihood of the innovations.

```python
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
            v_t = y[t] - a                                    # innovation (surprise)
            K = P / F                                         # Kalman gain
            a_f, P_f = a + K * v_t, P * (1 - K)
            loglik += -0.5 * (np.log(2 * np.pi * F) + v_t ** 2 / F)
            out["F"][t], out["K"][t], out["v"][t] = F, K, v_t
        out["a_filt"][t], out["P_filt"][t] = a_f, P_f
        a, P = a_f, P_f + s2_eta                              # prediction for the next date
    out["loglik"] = loglik
    return out
```

**Step 2: check it.** First on the book's example worked by hand ($\sigma_\varepsilon^2=4$, $\sigma_\eta^2=1$, initial belief $\mathcal N(100,5)$, observations 103, 101, 106), then against `statsmodels`.

```python
from statsmodels.tsa.statespace.structural import UnobservedComponents

obs = np.array([103.0, 101.0, 106.0])
r = kalman_local_level(obs, s2_eps=4.0, s2_eta=1.0, a0=100.0, P0=5.0)
print(pd.DataFrame({k: r[k] for k in ["a_pred", "P_pred", "F", "K", "v", "a_filt", "P_filt"]}, index=[1, 2, 3]).round(4).to_string())

mod = UnobservedComponents(obs, level="llevel")
mod.ssm.initialize_known(np.array([100.0]), np.array([[5.0]]))
mod.ssm.loglikelihood_burn = 0                    # by default, statsmodels ignores the first term of the likelihood
res_sm = mod.smooth([4.0, 1.0])                   # variances: irregular (4), level (1)
print("\nstatsmodels filtered state:", res_sm.filtered_state[0].round(4))
print("log-likelihood: numpy =", round(r["loglik"], 4), "| statsmodels =", round(res_sm.llf, 4))
```
<!--output-->
```text
     a_pred  P_pred       F       K       v    a_filt  P_filt
1  100.0000  5.0000  9.0000  0.5556  3.0000  101.6667  2.2222
2  101.6667  3.2222  7.2222  0.4462 -0.6667  101.3692  1.7846
3  101.3692  2.7846  6.7846  0.4104  4.6308  103.2698  1.6417

statsmodels filtered state: [101.6667 101.3692 103.2698]
log-likelihood: numpy = -7.9124 | statsmodels = -7.9124
```

**Step 3: estimate the variances.** On a simulated local level of 200 points (programmed variances: 4 for the observation noise, 1 for the level), we estimate them by maximum likelihood.

```python
rng = np.random.default_rng(5)
n = 200
level = 100 + np.cumsum(rng.normal(0, 1.0, n))                # sigma_eta = 1
y_sim = level + rng.normal(0, 2.0, n)                         # sigma_eps = 2
fitted = UnobservedComponents(y_sim, level="llevel").fit(disp=False)
print(pd.DataFrame({"programmed": [4.0, 1.0], "estimated": fitted.params, "std error": fitted.bse},
                   index=["variance of the observation noise", "variance of the level"]).round(3).to_string())
```
<!--output-->
```text
                                   programmed  estimated  std error
variance of the observation noise         4.0      3.051      0.445
variance of the level                     1.0      1.453      0.382
```

**Step 4: the steady state and exponential smoothing.** The gain $K_t$ settles; once it is constant, the filter is exponential smoothing with parameter $\alpha=K_\infty$. For $\sigma_\varepsilon^2=4$ and $\sigma_\eta^2=1$, the steady-state predicted variance is $p=(1+\sqrt{17})/2$ and $K_\infty=p/(p+4)$.

```python
r = kalman_local_level(y_sim, 4.0, 1.0, a0=100.0, P0=25.0)
p = (1 + np.sqrt(17)) / 2
alpha = p / (p + 4)
print("final gain of the filter:", round(r["K"][-1], 5), "| theory p/(p+4):", round(alpha, 5))

smoothed = np.zeros(n)
smoothed[0] = r["a_filt"][0]
for t in range(1, n):
    smoothed[t] = alpha * y_sim[t] + (1 - alpha) * smoothed[t - 1]
print("largest gap between exponential smoothing and filter, after 30 steps:", f"{np.abs(smoothed[30:] - r['a_filt'][30:]).max():.1e}")
```
<!--output-->
```text
final gain of the filter: 0.39039 | theory p/(p+4): 0.39039
largest gap between exponential smoothing and filter, after 30 steps: 2.2e-07
```

> **Your turn.** (1) Erase 20 consecutive observations of `y_sim` (replace them with `np.nan`) and look at how the uncertainty `P_filt` evolves in the gap. (2) Vary the ratio $q=\sigma_\eta^2/\sigma_\varepsilon^2$ and plot $K_\infty$ as a function of $q$.

### Application 4.3 — A Prophet-style model written by hand

**Context.** Prophet (section 4.6 of the book) is an additive model: piecewise linear trend, Fourier seasonality, regressors. It is not installed here, but the same model can be written as a **penalized regression**: least squares with a term $\lambda\sum\delta_j^2$ on the changes of slope. You will build it and choose its two settings (the number $K$ of harmonics and the penalty $\lambda$) **on the training data alone**.

**Step 1: the design matrix.** Unpenalized columns: constant, time, Fourier harmonics, `promo`, `covid`; penalized columns: one change of slope at each of the 20 candidate changepoints.

```python
time = np.arange(120.0)                                        # 0 = January 2016
month_num = sales.index.month.values.astype(float)
Xv = X.values

def design_columns(i_t, i_month, K, changepoints, promo, covid):
    t = i_t / 120.0
    fourier = []
    for k in range(1, K + 1):
        for f in (np.sin, np.cos):
            c = f(2 * np.pi * k * i_month / 12)
            if np.abs(c).max() > 1e-9:                         # for k = 6, sin(pi m) is zero: drop it
                fourier.append(c)
    base = [np.ones_like(t), t] + fourier + [promo, covid]
    hinges = [np.maximum(0.0, t - s / 120.0) for s in changepoints]
    return np.column_stack(base + hinges), len(base)          # (matrix, number of UNpenalized columns)
```

**Step 2: the penalized fit and the forecast.** We stack $\sqrt{\lambda}$ times the penalty under the design matrix: ordinary least squares on the stacked matrix is penalized least squares (a stable method, with no matrix to invert).

```python
def fit_predict(y_tr, i_tr, i_fc, m_tr, m_fc, X_tr, X_fc, K, lam, n_cp=20):
    changepoints = np.linspace(6, 0.85 * len(i_tr), n_cp)     # candidate changepoints
    A, nb = design_columns(i_tr, m_tr, K, changepoints, X_tr[:, 0], X_tr[:, 1])
    B, _ = design_columns(i_fc, m_fc, K, changepoints, X_fc[:, 0], X_fc[:, 1])
    pen = np.zeros(A.shape[1])
    pen[nb:] = 1.0                                             # only the changes of slope are penalized
    A_aug = np.vstack([A, np.sqrt(lam) * np.diag(pen)])
    y_aug = np.r_[y_tr, np.zeros(A.shape[1])]
    beta = np.linalg.lstsq(A_aug, y_aug, rcond=None)[0]
    return B @ beta, A @ beta
```

**Step 3: choose $K$ and $\lambda$ by validation.** We train on the first 72 months and evaluate on the next 24 (the 2024-2025 test stays untouched).

```python
import itertools
rows = []
for K, lam in itertools.product((1, 2, 3, 4, 5, 6), (0.001, 0.01, 0.1, 1, 10)):
    f, _ = fit_predict(train.values[:72], time[:72], time[72:96], month_num[:72], month_num[72:96], Xv[:72], Xv[72:96], K, lam)
    rows.append({"K": K, "lambda": lam, "RMSE": np.sqrt(np.mean((train.values[72:96] - f) ** 2))})
grid = pd.DataFrame(rows)
print(grid.pivot(index="K", columns="lambda", values="RMSE").round(3).to_string())
best = grid.sort_values("RMSE").iloc[0]
K_opt, lam_opt = int(best["K"]), float(best["lambda"])
print(f"\nselected setting: K = {K_opt}, lambda = {lam_opt} (validation RMSE: {best['RMSE']:.3f})")
```
<!--output-->
```text
lambda  0.001   0.010   0.100   1.000   10.000
K                                             
1        0.386   0.347   0.323   0.307   0.293
2        0.294   0.284   0.277   0.271   0.260
3        0.183   0.190   0.197   0.199   0.192
4        0.133   0.125   0.133   0.145   0.141
5        0.139   0.096   0.099   0.112   0.110
6        0.153   0.094   0.090   0.104   0.103

selected setting: K = 6, lambda = 0.1 (validation RMSE: 0.090)
```

**Step 4: fit on the 96 months and forecast the test set.**

```python
f_test, fitted_train = fit_predict(train.values, time[:96], time[96:], month_num[:96], month_num[96:], Xv[:96], Xv[96:], K_opt, lam_opt)
print("RMSE (log) over the 24 test months:", round(np.sqrt(np.mean((test.values - f_test) ** 2)), 4),
      "| bias (y - forecast):", round(float(np.mean(test.values - f_test)), 4))
print("fitting RMSE on the training data:", round(np.sqrt(np.mean((train.values - fitted_train) ** 2)), 4))
```
<!--output-->
```text
RMSE (log) over the 24 test months: 0.0801 | bias (y - forecast): 0.0173
fitting RMSE on the training data: 0.0679
```

> **Your turn.** (1) Why does $K=6$ leave "nothing to smooth" on monthly data? (How many seasonal parameters does that make?) (2) Remove the penalty (`lam=0`): what happens to the forecast? (3) Replace the penalty with $\lambda\sum|\delta_j|$ (like the Lasso in section 1.5 of the book), with the help of `sklearn.linear_model.Lasso`.

### Application 4.4 — Rolling-origin validation

**Context.** A single 24-month split gives a noisy ranking. **Rolling-origin validation** (section 4.3.6 of the book) starts over several times, moving the origin forward: at each date $T$, we fit on the data up to $T$, forecast the next 12 months and measure the error. You will compare the seasonal naive, the naive with drift and two models of section 4.2.

**Step 1: the forecasters.** Each function takes the origin `i` (number of known months) and returns the forecast for the next 12 months, on the log scale.

```python
H = 12
origins = list(range(96, 109))                          # 13 origins: end of December 2023, ..., end of December 2024

def fc_naive(i):                                        # same month last year
    return y.iloc[i - 12:i - 12 + H].values

def fc_drift(i):                                        # the same, plus the mean yearly growth
    tr = y.iloc[:i]
    gi = (tr - tr.shift(12)).mean()
    return np.array([tr.iloc[-12 + (h % 12)] + gi * (1 + h // 12) for h in range(H)])

def fc_model_A(i):
    m = SARIMAX(y.iloc[:i], exog=X.iloc[:i], order=(1, 1, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=False)
    return m.forecast(H, exog=X.iloc[i:i + H]).values

def fc_model_B(i):
    m = SARIMAX(y.iloc[:i], exog=X.iloc[:i], order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="ct").fit(disp=False, maxiter=300)
    return m.forecast(H, exog=X.iloc[i:i + H]).values
```

**Step 2: the contest.** We compute the forecasts at each origin, then the error (RMSE on the log scale), overall and at horizons 1 and 12.

```python
functions = {"seasonal naive": fc_naive, "seasonal naive + drift": fc_drift,
             "A: SARIMAX(1,1,1)(0,1,1)": fc_model_A, "B: (1,0,0)(0,1,1) + trend": fc_model_B}
P = {name: np.array([f(i) for i in origins]) for name, f in functions.items()}      # shape (13 origins, 12 horizons)
actual = np.array([y.iloc[i:i + H].values for i in origins])

rows = []
for name, f in P.items():
    e = actual - f
    rows.append({"model": name, "overall RMSE": np.sqrt((e ** 2).mean()), "h = 1": np.sqrt((e[:, 0] ** 2).mean()),
                 "h = 12": np.sqrt((e[:, 11] ** 2).mean()), "bias": e.mean()})
print(pd.DataFrame(rows).set_index("model").sort_values("overall RMSE").round(4).to_string())
```
<!--output-->
```text
                           overall RMSE   h = 1  h = 12    bias
model                                                          
B: (1,0,0)(0,1,1) + trend        0.0670  0.0712  0.0889  0.0037
A: SARIMAX(1,1,1)(0,1,1)         0.0763  0.0737  0.0890 -0.0416
seasonal naive + drift           0.0839  0.0753  0.1052 -0.0175
seasonal naive                   0.1081  0.1213  0.1264  0.0707
```

**Step 3: a combination.** Is the average of the forecasts of A and B better than each of them?

```python
comb = (P["A: SARIMAX(1,1,1)(0,1,1)"] + P["B: (1,0,0)(0,1,1) + trend"]) / 2
print("RMSE of the combination A+B:", round(np.sqrt(((actual - comb) ** 2).mean()), 4))
```
<!--output-->
```text
RMSE of the combination A+B: 0.0662
```

> **Your turn.** (1) Add model C of section 4.2.7 of the book (regression on trend, months and explanatory variables, AR(1) errors). (2) The chosen origins are those of the test period: what precaution does the book recommend? (3) Plot the RMSE by horizon for each method.


## Exercises

### Exercise 4.1 ⭐ — Autocorrelation by hand (section 4.1.4)

Six weekly revenue figures (in hundreds of \$): $8,\ 6,\ 9,\ 5,\ 7,\ 4$. Compute by hand the autocorrelations $r_1$ and $r_2$. What sign did you expect for $r_1$ from looking at the series, and why?

### Exercise 4.2 ⭐ — Stationary or not? (section 4.1.3)

For each process ($\varepsilon_t$ is a white noise), say whether it is stationary and, if not, which remedy to apply: (a) $Y_t=5+\varepsilon_t$; (b) $Y_t=Y_{t-1}+\varepsilon_t$; (c) $Y_t=0.9\,Y_{t-1}+\varepsilon_t$; (d) $Y_t=2t+\varepsilon_t$; (e) $Y_t=1.1\,Y_{t-1}+\varepsilon_t$.

### Exercise 4.3 ⭐ — Forecasting with an AR(1) (sections 4.2.2 and 4.3.1)

A process follows $Y_t-10=0.8\,(Y_{t-1}-10)+\varepsilon_t$ with $\sigma=2$. (a) What are its variance and the autocorrelations $\rho(1),\rho(2),\rho(3)$? (b) We observe $Y_T=14$: give the forecasts 1, 2 and 3 steps ahead, with the half-widths of the 95% intervals.

### Exercise 4.4 ⭐⭐ — MA(1) and invertibility (section 4.2.2)

(a) Compute $\rho(1)$ for $\theta=0.8$, then for $\theta=1.25$. What do you notice? (b) Show that an MA(1) can never have $|\rho(1)|>0.5$. If you observe $r_1=0.6$ on a long series, what do you conclude?

### Exercise 4.5 ⭐⭐ — Ljung-Box by hand (section 4.1.5)

On $n=50$ residuals, we find $r_1=0.30$ and $r_2=0.20$. Compute $Q(2)$ and its p-value (hint: for 2 degrees of freedom, $P(\chi^2_2>x)=e^{-x/2}$). What do you conclude?

### Exercise 4.6 ⭐⭐ — From logarithms to dollars (section 4.3.2)

A model forecasts $\log(\text{revenue})=7.60$ for December, with a forecast standard error of $0.08$. Give the **median** forecast in dollars, the forecast of the **mean**, and the 95% forecast interval.

### Exercise 4.7 ⭐⭐ — MASE and MAPE (section 4.3.4)

On the training data, the seasonal naive has an MAE of \$150. Model A has an MAE of \$120 on the test set, and model B of \$160. (a) Compute the MASEs. (b) Why is the MAPE dangerous when an actual value is zero? (c) Why does it favor forecasts that are too low?

### Exercise 4.8 ⭐⭐ — Identifying a model (sections 4.2.1 and 4.2.4)

Three series of 300 points, $X$, $Y$ and $Z$, were simulated with different ARMA models. Here are their autocorrelations and partial autocorrelations. For each one, **identify** the most likely model (type and order), then check with the information criteria. (To play fair, do not read the line `mystery = ...` of the code: it contains the answer.)

```python
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.tsa.arima_process import ArmaProcess
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import acf, pacf

mystery = {"X": ([1, -0.75], [1]), "Y": ([1], [1, 0.7, 0.5]), "Z": ([1, -0.5, -0.3], [1])}
series = {name: ArmaProcess(ar, ma).generate_sample(300, distrvs=np.random.default_rng(100 + j).standard_normal)
          for j, (name, (ar, ma)) in enumerate(mystery.items())}
band = 1.96 / np.sqrt(300)
print("confidence band: +/-", round(band, 3))
for name, s in series.items():
    print(f"series {name}: ACF  lags 1-6:", acf(s, nlags=6, fft=False)[1:].round(2))
    print(f"          PACF lags 1-6:", pacf(s, nlags=6, method="ols")[1:].round(2))
```
<!--output-->
```text
confidence band: +/- 0.113
series X: ACF  lags 1-6: [0.73 0.58 0.43 0.28 0.2  0.12]
          PACF lags 1-6: [ 0.74  0.1  -0.05 -0.1   0.03 -0.03]
series Y: ACF  lags 1-6: [ 0.6   0.17 -0.19 -0.25 -0.23 -0.17]
          PACF lags 1-6: [ 0.6  -0.28 -0.27  0.1  -0.12 -0.12]
series Z: ACF  lags 1-6: [0.69 0.57 0.48 0.36 0.29 0.28]
          PACF lags 1-6: [ 0.69  0.19  0.08 -0.07 -0.    0.09]
```

### Exercise 4.9 ⭐⭐⭐ — Over-differencing, in theory (section 4.1.6)

Let $Y_t$ be a stationary AR(1) with coefficient $\varphi$, and $W_t=Y_t-Y_{t-1}$. (a) Compute $\operatorname{Var}(W_t)$ and $\operatorname{Cov}(W_t,W_{t-1})$ in terms of $\gamma(0)$ and $\varphi$, then show that $\rho_W(1)=-\dfrac{1-\varphi}{2}$. (b) What does this give for $\varphi=0$? for $\varphi\to1$? Interpret. (c) Check by simulation for $\varphi=0.5$ and $\varphi=0.9$.

### Exercise 4.10 ⭐⭐⭐ — The Kalman filter by hand (section 4.5.2)

A local level has variances $\sigma_\varepsilon^2=9$ (observation) and $\sigma_\eta^2=3$ (level), with an initial belief $\mathcal N(50,\,12)$ before the first measurement. We observe $y_1=56$, then $y_2=52$. (a) Compute by hand the gains $K_1,K_2$, the filtered levels $a_{1|1},a_{2|2}$ and their variances. (b) What is the steady-state gain? (c) Which exponential smoothing parameter does this correspond to?

### Exercise 4.11 ⭐⭐⭐ — Spurious regression and its remedy (section 4.4.2)

Two independent random walks of 200 points are regressed on each other. (a) What share of regressions "significant" at 5% do you expect, in levels? (b) Show by simulation that the regression **of the differences** $\Delta a_t$ on $\Delta b_t$ gives back the correct 5% rate. (c) Why does this remedy work, and what information do we lose?

### Exercise 4.12 ⭐⭐ — GARCH by hand (section 4.4.3)

A GARCH(1,1) has parameters $\omega=0.1$, $\alpha=0.2$, $\beta=0.7$. (a) What is the long-run variance? (b) Yesterday, $\varepsilon_{t-1}=2$ and $\sigma_{t-1}^2=1.5$: what is $\sigma_t^2$? (c) What is the forecast of $\sigma_{t+1}^2$? (d) In how many steps is the excess variance (above the long-run variance) halved?

### Exercise 4.13 ⭐⭐⭐ — The full contest on another series (section 4.3)

Apply the approach of 4.3 to the series `orders` (number of orders per month): work on the log scale, train on 2016-2023, forecast 2024-2025 with (i) the seasonal naive with drift and (ii) a SARIMAX$(1,0,0)(0,1,1)_{12}$ with trend and the variables `promo` and `covid`. Compute the MASE (in number of orders) of each. Does the model beat the benchmark? What do you think of the accuracy that can be reached on this series, which is noisier than revenue?

## Solutions

### Solution 4.1

Mean $=39/6=6.5$; deviations: $1.5,\ -0.5,\ 2.5,\ -1.5,\ 0.5,\ -2.5$; sum of squares: $2.25+0.25+6.25+2.25+0.25+6.25=17.5$. **Lag 1**: products $(-0.5)(1.5)=-0.75$; $(2.5)(-0.5)=-1.25$; $(-1.5)(2.5)=-3.75$; $(0.5)(-1.5)=-0.75$; $(-2.5)(0.5)=-1.25$; sum $-7.75$, so $r_1=-7.75/17.5\approx-0.443$. **Lag 2**: $(2.5)(1.5)=3.75$; $(-1.5)(-0.5)=0.75$; $(0.5)(2.5)=1.25$; $(-2.5)(-1.5)=3.75$; sum $9.5$, so $r_2\approx0.543$. We expected a **negative** $r_1$: the series zigzags (high, low, high, low) around its mean, and a zigzag means a negative correlation between two consecutive weeks and a positive one two weeks apart. With only six points, these values are very uncertain (a band of $\pm0.8$).

```python
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

def manual_acf(x, k):
    d = np.asarray(x, float) - np.mean(x)
    return (d[:len(d) - k] * d[k:]).sum() / (d ** 2).sum()

x = [8, 6, 9, 5, 7, 4]
print("r1 =", round(manual_acf(x, 1), 4), "| r2 =", round(manual_acf(x, 2), 4), "| band 1.96/sqrt(6) =", round(1.96 / np.sqrt(6), 2))
```
<!--output-->
```text
r1 = -0.4429 | r2 = 0.5429 | band 1.96/sqrt(6) = 0.8
```

### Solution 4.2

(a) **Stationary**: mean 5, variance $\sigma^2$, no memory. (b) **Random walk**: not stationary ($\operatorname{Var}=t\sigma^2$); remedy: **take differences**. (c) **Stationary** ($|\varphi|=0.9<1$), but very persistent: the memory decays slowly ($\rho(k)=0.9^k$), and on a short sample it is easily mistaken for a unit root (this is the low power of 4.1.6). (d) **Not stationary**: the mean $2t$ changes; remedy: **remove the trend** (regression on $t$), because the trend is deterministic, not stochastic (differencing would work too, but would over-difference). (e) **Explosive** ($|\varphi|>1$): not stationary, and no simple transformation "repairs" it; this is rare in practice.

```python
rng = np.random.default_rng(3)
n = 400
e = rng.normal(size=n)
def generate(phi, trend=0.0, start=0.0):
    y = np.zeros(n); y[0] = start
    for t in range(1, n):
        y[t] = phi * y[t - 1] + e[t] + trend * t
    return y
cases = {"(a) 5 + noise": 5 + e, "(b) random walk": generate(1.0), "(c) AR(1), phi = 0.9": generate(0.9),
         "(d) 2t + noise": 2 * np.arange(n) + e}
rows = [{"process": k, "mean 1st half": s[:n // 2].mean(), "mean 2nd half": s[n // 2:].mean(),
         "std 1st half": s[:n // 2].std(), "std 2nd half": s[n // 2:].std()} for k, s in cases.items()]
print(pd.DataFrame(rows).round(1).to_string(index=False))
```
<!--output-->
```text
             process  mean 1st half  mean 2nd half  std 1st half  std 2nd half
       (a) 5 + noise            5.0            5.0           1.0           1.0
     (b) random walk           -2.8            7.4           4.3           4.1
(c) AR(1), phi = 0.9            0.3            0.2           2.2           2.3
      (d) 2t + noise          199.0          599.0         115.6         115.5
```

The simulation shows that the means differ clearly from one half to the other for (b) and (d), whereas (a) and (c) look alike. (For the random walk (b), it is the variance **across trajectories** that grows with $t$ (4.1.3); on a single trajectory, comparing the standard deviations of two halves proves nothing, and indeed the table does not show it. It is the shift of the sample mean that betrays the non-stationarity.)

### Solution 4.3

(a) $\gamma(0)=\dfrac{\sigma^2}{1-\varphi^2}=\dfrac4{1-0.64}=11.11$ (standard deviation $3.33$); $\rho(1)=0.8$, $\rho(2)=0.64$, $\rho(3)=0.512$. (b) $\hat y_{T+h}=10+0.8^h\times(14-10)$: $13.2$; $12.56$; $12.048$. Half-widths: $1.96\,\sigma\sqrt{\sum_{j<h}\varphi^{2j}}$: $h=1$: $1.96\times2=3.92$; $h=2$: $3.92\times\sqrt{1.64}=5.02$; $h=3$: $3.92\times\sqrt{1.64+0.4096}=5.61$. Limit: $1.96\times3.33=6.53$.

```python
from statsmodels.tsa.arima.model import ARIMA
phi, mu, sigma, yT = 0.8, 10.0, 2.0, 14.0
print("variance:", round(sigma ** 2 / (1 - phi ** 2), 2), "| rho(1..3):", [round(phi ** k, 3) for k in (1, 2, 3)])
print("forecasts:", [round(mu + phi ** h * (yT - mu), 3) for h in (1, 2, 3)])
print("half-widths:", np.round([1.96 * sigma * np.sqrt(sum(phi ** (2 * j) for j in range(h))) for h in (1, 2, 3)], 2),
      "| limit:", round(1.96 * sigma / np.sqrt(1 - phi ** 2), 2))
# check with statsmodels (fixed parameters: constant, phi, sigma2)
fixed = ARIMA(np.r_[np.full(50, mu), yT], order=(1, 0, 0), trend="c").filter([mu, phi, sigma ** 2])
p = fixed.get_forecast(3)
print("statsmodels:", p.predicted_mean.round(3), ((p.conf_int()[:, 1] - p.conf_int()[:, 0]) / 2).round(2))
```
<!--output-->
```text
variance: 11.11 | rho(1..3): [0.8, 0.64, 0.512]
forecasts: [13.2, 12.56, 12.048]
half-widths: [3.92 5.02 5.61] | limit: 6.53
statsmodels: [13.2   12.56  12.048] [3.92 5.02 5.61]
```

### Solution 4.4

(a) $\rho(1)=\dfrac{0.8}{1+0.64}=0.488$ and $\rho(1)=\dfrac{1.25}{1+1.5625}=0.488$: **the two values give the same autocorrelation** ($\theta$ and $1/\theta$). We keep the **invertible** value $\theta=0.8$. (b) $1+\theta^2\ge2|\theta|$ (because $(1-|\theta|)^2\ge0$), so $|\rho(1)|=\dfrac{|\theta|}{1+\theta^2}\le\dfrac12$, with equality for $\theta=\pm1$. If we observe $r_1=0.6$ on a long series (long enough for $0.6$ not to be sampling noise), **it is not an MA(1)**: we need an AR (whose memory can produce a lag-1 autocorrelation close to 1), or an ARMA.

```python
from statsmodels.tsa.arima_process import arma_acf
for th in (0.8, 1.25):
    print(f"theta = {th}: rho(1) = {arma_acf([1], [1, th], 2)[1]:.4f}")
thetas = np.linspace(-5, 5, 100001)
rho1 = thetas / (1 + thetas ** 2)
print("maximum of |rho(1)| over theta in [-5, 5]:", round(np.abs(rho1).max(), 4), "reached at |theta| =", round(abs(thetas[np.abs(rho1).argmax()]), 3))
```
<!--output-->
```text
theta = 0.8: rho(1) = 0.4878
theta = 1.25: rho(1) = 0.4878
maximum of |rho(1)| over theta in [-5, 5]: 0.5 reached at |theta| = 1.0
```

### Solution 4.5

$Q(2)=n(n+2)\left[\dfrac{r_1^2}{n-1}+\dfrac{r_2^2}{n-2}\right]=50\times52\times\left[\dfrac{0.09}{49}+\dfrac{0.04}{48}\right]=2600\times(0.001837+0.000833)=6.94$. For 2 degrees of freedom, $p=e^{-6.94/2}=e^{-3.47}\approx0.031$. **p < 0.05**: we reject the "white noise" hypothesis; the model has not explained everything. (If the residuals came from a model with two estimated AR/MA parameters, we would have to compare with a chi-squared with $2-2=0$ degrees of freedom: the test would be unusable at 2 lags, and we would use more lags.)

```python
from scipy import stats
n, r = 50, np.array([0.30, 0.20])
Q = n * (n + 2) * np.sum(r ** 2 / (n - np.arange(1, 3)))
print("Q(2) =", round(Q, 3), "| p-value =", round(np.exp(-Q / 2), 4), "| via scipy:", round(1 - stats.chi2.cdf(Q, 2), 4))
```
<!--output-->
```text
Q(2) = 6.942 | p-value = 0.0311 | via scipy: 0.0311
```

### Solution 4.6

The **median** is $e^{7.60}$, about \$1,998. The **mean** is $e^{7.60+0.08^2/2}=e^{7.6032}$, about \$2,005 (a factor $e^{0.0032}\approx1.003$: negligible). The 95% interval is $\exp(7.60\pm1.96\times0.08)=\exp(7.60\pm0.1568)$, that is from \$1,708 to \$2,337: about $\pm16\%$ around the median, and **asymmetric** in dollars (the interval extends a little further upward: \$339 above the median against \$290 below).

```python
m, s = 7.60, 0.08
print("median:", round(np.exp(m), 1), "| mean:", round(np.exp(m + s ** 2 / 2), 1))
print("95% CI:", round(np.exp(m - 1.96 * s), 1), "to", round(np.exp(m + 1.96 * s), 1),
      "| distances from the median:", round(np.exp(m - 1.96 * s) - np.exp(m), 1), "and +", round(np.exp(m + 1.96 * s) - np.exp(m), 1))
```
<!--output-->
```text
median: 1998.2 | mean: 2004.6
95% CI: 1708.2 to 2337.4 | distances from the median: -290.0 and + 339.2
```

### Solution 4.7

(a) $\text{MASE}_A=120/150=0.80$ (the model does **20% better** than the seasonal naive on the training data); $\text{MASE}_B=160/150\approx1.07$ (**worse** than the naive). (b) The MAPE divides by $|y_t|$: if $y_t=0$ (a month without sales), the term is undefined (division by zero), and for very small actual values it explodes. (c) An underforecast cannot exceed **100%** error (forecasting 0 for a value of 100 gives 100%), whereas an overestimate is **unlimited** (forecasting 300 for 100 gives 200%). By minimizing the MAPE, a model is therefore encouraged to forecast **too low**.

```python
actual_value = 100
for predicted in (0, 50, 150, 300):
    print(f"actual = {actual_value}, forecast = {predicted:3d} -> error in % of the actual = {100 * abs(actual_value - predicted) / actual_value:.0f}%")
print("MASE A =", 120 / 150, "| MASE B =", round(160 / 150, 3))
```
<!--output-->
```text
actual = 100, forecast =   0 -> error in % of the actual = 100%
actual = 100, forecast =  50 -> error in % of the actual = 50%
actual = 100, forecast = 150 -> error in % of the actual = 50%
actual = 100, forecast = 300 -> error in % of the actual = 200%
MASE A = 0.8 | MASE B = 1.067
```

### Solution 4.8

**Rule** (4.2.1): AR($p$) $\Rightarrow$ PACF that stops after $p$, ACF that decays; MA($q$) $\Rightarrow$ ACF that stops after $q$, PACF that decays. Reading the outputs of the exercise (band of $\pm0.113$):

- **$X$**: an ACF that decays slowly (0.73, 0.58, 0.43, 0.28…), a PACF with **a single** clear spike, at lag 1 (0.74), then values inside the band: an **AR(1)**, with a coefficient near 0.74.
- **$Z$**: an ACF that decays, a PACF of 0.69 then 0.19 (above the band), then inside the band: an **AR(2)** is plausible (an AR(1) is possible: the second spike is weak).
- **$Y$**: a PACF that decays while changing sign ($0.60$, $-0.28$, $-0.27$, then values at the edge of the band): a signature of an **MA**; but the ACF ($0.60$, $0.17$, then $-0.19$, $-0.25$, $-0.23$, beyond the band) does **not** stop cleanly after lag 2. This series is **ambiguous** to the eye: an MA(2), but perhaps a longer MA or an ARMA.

This is what identification is really like: with 300 points, the estimated autocorrelations fluctuate by about $\pm0.11$, and the theoretical signatures of the figure in 4.2.1 get blurred. Hence the role of the information criteria, which compare the candidate models **with one another**:

```python
candidates = {"AR(1)": (1, 0, 0), "AR(2)": (2, 0, 0), "MA(1)": (0, 0, 1), "MA(2)": (0, 0, 2), "ARMA(1,1)": (1, 0, 1)}
fits = {name: {c: ARIMA(s, order=o, trend="n").fit() for c, o in candidates.items()} for name, s in series.items()}
aic = pd.DataFrame({name: {c: m.aic for c, m in d.items()} for name, d in fits.items()})
bic = pd.DataFrame({name: {c: m.bic for c, m in d.items()} for name, d in fits.items()})
print("AIC by model (one column per series):")
print(aic.round(1).to_string())
print("\nBIC by model:")
print(bic.round(1).to_string())
print("\nbest model by AIC:", aic.idxmin().to_dict())
print("best model by BIC:", bic.idxmin().to_dict())
print("truth: X = AR(1), phi = 0.75 | Y = MA(2), theta = (0.7, 0.5) | Z = AR(2), phi = (0.5, 0.3)")
```
<!--output-->
```text
AIC by model (one column per series):
               X      Y      Z
AR(1)      850.5  906.2  882.7
AR(2)      849.5  883.7  873.3
MA(1)      944.1  929.2  964.5
MA(2)      897.8  864.3  930.8
ARMA(1,1)  850.0  896.0  871.9

BIC by model:
               X      Y      Z
AR(1)      858.0  913.6  890.2
AR(2)      860.6  894.8  884.4
MA(1)      951.5  936.6  971.9
MA(2)      908.9  875.4  941.9
ARMA(1,1)  861.1  907.1  883.0

best model by AIC: {'X': 'AR(2)', 'Y': 'MA(2)', 'Z': 'ARMA(1,1)'}
best model by BIC: {'X': 'AR(1)', 'Y': 'MA(2)', 'Z': 'ARMA(1,1)'}
truth: X = AR(1), phi = 0.75 | Y = MA(2), theta = (0.7, 0.5) | Z = AR(2), phi = (0.5, 0.3)
```

**Reading the criteria.** For **$Y$**, the MA(2) wins clearly, by AIC as by BIC: the criterion settles the ambiguity that the eye could not. For **$X$** and **$Z$**, **neighboring** models compete for first place, one or two points apart: an AR(2) whose second coefficient is small looks like an AR(1), and an ARMA(1,1) imitates an AR(2). **An AIC gap of about 1 to 2 cannot decide** (the rule of thumb is that it takes a gap of more than 2 to 4 points to prefer one model). The BIC, which is harsher on complexity, finds the truth for $X$ (AR(1)) and for $Y$ (MA(2)), but still prefers the ARMA(1,1) to the AR(2) for $Z$, by 1.4 points (883.0 against 884.4): for these two neighboring models, the data do not contain enough to decide. In practice, we then keep the **simplest** of the tied models, and validate with the residuals and with forecasts.

### Solution 4.9

(a) Let $\gamma(k)=\varphi^k\gamma(0)$. $\operatorname{Var}(W_t)=2\gamma(0)-2\gamma(1)=2\gamma(0)(1-\varphi)$. $\operatorname{Cov}(W_t,W_{t-1})=\operatorname{Cov}(Y_t-Y_{t-1},Y_{t-1}-Y_{t-2})=\gamma(1)-\gamma(2)-\gamma(0)+\gamma(1)=\gamma(0)(2\varphi-\varphi^2-1)=-\gamma(0)(1-\varphi)^2$. So $\rho_W(1)=\dfrac{-\gamma(0)(1-\varphi)^2}{2\gamma(0)(1-\varphi)}=-\dfrac{1-\varphi}2$. (b) For $\varphi=0$ ($Y$ is a white noise), we get back $-0.5$ (section 4.1.6 of the book). For $\varphi\to1$ (almost a random walk), $\rho_W(1)\to0$: the difference of a random walk is a white noise, so **differencing is then the right remedy**. In between, the "farther" the series is from a unit root, the more differencing manufactures an artificial negative autocorrelation. (c) Simulation:

```python
from statsmodels.tsa.arima_process import ArmaProcess
for phi in (0.0, 0.5, 0.9):
    x = ArmaProcess([1, -phi], [1]).generate_sample(300000, distrvs=np.random.default_rng(7).standard_normal)
    print(f"phi = {phi}: simulated rho_W(1) = {manual_acf(np.diff(x), 1):+.3f}   | theory -(1-phi)/2 = {-(1 - phi) / 2:+.3f}")
```
<!--output-->
```text
phi = 0.0: simulated rho_W(1) = -0.502   | theory -(1-phi)/2 = -0.500
phi = 0.5: simulated rho_W(1) = -0.252   | theory -(1-phi)/2 = -0.250
phi = 0.9: simulated rho_W(1) = -0.052   | theory -(1-phi)/2 = -0.050
```

### Solution 4.10

(a) **Date 1.** $P_{1|0}=12$, $F_1=12+9=21$, $K_1=12/21=0.5714$, $v_1=56-50=6$, $a_{1|1}=50+0.5714\times6=53.43$, $P_{1|1}=12\times\dfrac{9}{21}=5.143$. **Date 2.** $P_{2|1}=5.143+3=8.143$, $F_2=17.143$, $K_2=8.143/17.143=0.475$, $v_2=52-53.43=-1.43$, $a_{2|2}=53.43+0.475\times(-1.43)=52.75$, $P_{2|2}=8.143\times\dfrac{9}{17.143}=4.275$. (b) In the steady state, the predicted variance $p$ satisfies $p=\dfrac{p\sigma_\varepsilon^2}{p+\sigma_\varepsilon^2}+\sigma_\eta^2$, that is $p^2=\sigma_\eta^2\,p+\sigma_\eta^2\sigma_\varepsilon^2$, so $p=\dfrac{3+\sqrt{9+4\times27}}2=\dfrac{3+\sqrt{117}}2\approx6.908$ and $K_\infty=\dfrac{p}{p+9}\approx0.434$. (c) Simple exponential smoothing with parameter $\alpha=K_\infty\approx0.43$.

```python
r = kalman_local_level(np.array([56.0, 52.0]), s2_eps=9.0, s2_eta=3.0, a0=50.0, P0=12.0)     # function of application 4.2
print(pd.DataFrame({k: r[k] for k in ["P_pred", "F", "K", "v", "a_filt", "P_filt"]}, index=[1, 2]).round(4).to_string())
p_inf = (3 + np.sqrt(9 + 4 * 27)) / 2
print("steady state: p =", round(p_inf, 4), "| K_inf =", round(p_inf / (p_inf + 9), 4))
long_run = kalman_local_level(np.random.default_rng(1).normal(100, 3, 300), 9.0, 3.0, 100.0, 12.0)
print("gain after 300 observations:", round(long_run["K"][-1], 4))
```
<!--output-->
```text
    P_pred        F       K       v   a_filt  P_filt
1  12.0000  21.0000  0.5714  6.0000  53.4286  5.1429
2   8.1429  17.1429  0.4750 -1.4286  52.7500  4.2750
steady state: p = 6.9083 | K_inf = 0.4343
gain after 300 observations: 0.4343
```

### Solution 4.11

(a) In levels, the slope is "significant" in **more than three quarters** of cases (77% with 100 points in 4.4.2; even more with 200 points, see the output: the longer the series, the more frequent the illusion), not 5%. (b) On the differences (which are independent white noises), the rate falls back to around 5% (the output gives a value close to it, up to simulation uncertainty). (c) Differencing makes the series **stationary**: the assumptions of chapter 1 apply again, so the p-values are right. We **lose the long-run information**: if the series are cointegrated (4.4.2), a regression on the differences ignores the equilibrium relationship; we then need the error correction model.

```python
import statsmodels.api as sm
rng = np.random.default_rng(55)
in_levels, in_differences = [], []
for _ in range(2000):
    a = np.cumsum(rng.normal(size=200))
    b = np.cumsum(rng.normal(size=200))
    in_levels.append(abs(sm.OLS(a, sm.add_constant(b)).fit().tvalues[1]) > 1.96)
    in_differences.append(abs(sm.OLS(np.diff(a), sm.add_constant(np.diff(b))).fit().tvalues[1]) > 1.96)
print("share of slopes 'significant' at 5%: in levels =", np.mean(in_levels).round(3), "| on the differences =", np.mean(in_differences).round(3))
```
<!--output-->
```text
share of slopes 'significant' at 5%: in levels = 0.824 | on the differences = 0.052
```

### Solution 4.12

(a) $\sigma^2=\dfrac{0.1}{1-0.2-0.7}=1$. (b) $\sigma_t^2=0.1+0.2\times2^2+0.7\times1.5=0.1+0.8+1.05=1.95$. (c) $\mathbb E[\sigma_{t+1}^2]=\omega+(\alpha+\beta)\sigma_t^2=0.1+0.9\times1.95=1.855$ (because $\mathbb E[\varepsilon_t^2\mid\text{past}]=\sigma_t^2$). (d) The excess $\sigma^2_{t+h}-1$ is multiplied by $\alpha+\beta=0.9$ at each step: it is halved when $0.9^h=0.5$, that is $h=\ln0.5/\ln0.9\approx6.6$: **about 7 days**.

```python
omega, alpha, beta = 0.1, 0.2, 0.7
var_lr = omega / (1 - alpha - beta)
sig2_t = omega + alpha * 2 ** 2 + beta * 1.5
fc = [omega + (alpha + beta) * sig2_t]
for _ in range(19):
    fc.append(omega + (alpha + beta) * fc[-1])
print("long-run variance:", round(var_lr, 4), "| sigma_t^2 =", round(sig2_t, 3), "| forecast of sigma_{t+1}^2 =", round(fc[0], 3))
print("excess over the long-run variance at steps 1, 5, 10, 20:", np.round(np.array(fc)[[0, 4, 9, 19]] - var_lr, 3))
print("half-life of the excess:", round(np.log(0.5) / np.log(alpha + beta), 2), "steps")
```
<!--output-->
```text
long-run variance: 1.0 | sigma_t^2 = 1.95 | forecast of sigma_{t+1}^2 = 1.855
excess over the long-run variance at steps 1, 5, 10, 20: [0.855 0.561 0.331 0.115]
half-life of the excess: 6.58 steps
```

### Solution 4.13

We apply the approach of 4.3 to $\log(\text{orders})$: same split, a seasonal naive with drift, a SARIMAX, and the MASE in **number of orders** (scale: MAE of the seasonal naive on the training data).

```python
from statsmodels.tsa.statespace.sarimax import SARIMAX
sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"]).set_index("month")
sales.index.freq = "MS"
z = np.log(sales["orders"])
train_z, test_z = z[:"2023-12"], z["2024-01":]
Xe = sales[["promo", "covid"]].astype(float)

g = (train_z - train_z.shift(12)).mean()
naive_drift = pd.Series([train_z.iloc[-12 + (h % 12)] + g * (1 + h // 12) for h in range(24)], index=test_z.index)
model = SARIMAX(train_z, exog=Xe[:"2023-12"], order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="ct").fit(disp=False, maxiter=300)
predicted = pd.Series(model.get_forecast(24, exog=Xe["2024-01":]).predicted_mean.values, index=test_z.index)

orders_train = np.exp(train_z)
scale = np.mean(np.abs(orders_train.values[12:] - orders_train.values[:-12]))
rows = {}
for name, f in [("seasonal naive + drift", naive_drift), ("SARIMAX(1,0,0)(0,1,1)12 + trend", predicted)]:
    mae = np.mean(np.abs(np.exp(test_z) - np.exp(f)))
    rows[name] = {"MAE (orders)": mae, "MASE": mae / scale, "RMSE (log)": np.sqrt(np.mean((test_z - f) ** 2)), "bias (log)": float(np.mean(test_z - f))}
print("MAE of the seasonal naive on the training data:", round(scale, 2), "orders")
print(pd.DataFrame(rows).T.round(3).to_string())
print("standard deviation of the SARIMAX residuals (log):", round(float(np.sqrt(model.params['sigma2'])), 3), "| compare with that of revenue (4.2): about 0.06 to 0.07")
```
<!--output-->
```text
MAE of the seasonal naive on the training data: 7.92 orders
                                 MAE (orders)   MASE  RMSE (log)  bias (log)
seasonal naive + drift                  7.786  0.983       0.273      -0.139
SARIMAX(1,0,0)(0,1,1)12 + trend         6.146  0.776       0.216       0.023
standard deviation of the SARIMAX residuals (log): 0.262 | compare with that of revenue (4.2): about 0.06 to 0.07
```

The result reads in three steps. (1) The **noise** of this series is clearly larger than that of revenue: a number of orders is a **count** (from a Poisson distribution, whose variance equals its mean), so its relative error, of the order of $1/\sqrt{\text{mean}}$ (about 19% for 28 orders per month), cannot be reduced. The standard deviation of the SARIMAX residuals is about 0.26 on the log scale, nearly four times that of revenue. (2) The SARIMAX does **better than the simple benchmark** (a MASE of 0.78 against 0.98, that is about 20% less error; its MAE is 6.1 orders per month), but the benchmark itself is **barely better than the seasonal naive on the training data** (a MASE close to 1): at this level of noise, a good model trims some tens of percent off an error that stays high in any case; it does not bring precision. (3) So the right conclusion is less "which model?" than "what accuracy can we hope for?": a forecast of monthly orders must come with a **wide range**.
