## 4.6 ➕ Going further: Prophet and modern forecasting libraries

> 🧭 **Optional section.** It answers a question many readers ask: "What about the fashionable libraries that do everything in three lines?". The answer comes in three parts: understand what they **really** do (4.6.1 and 4.6.2), **evaluate them honestly** like the others (4.6.3), and know where to look next (4.6.4).

### 4.6.1 Prophet: the idea

**Prophet** is a forecasting library published by engineers at Facebook (Taylor and Letham, 2018), designed for business series with marked seasons, holidays and trend breaks. Its model is **additive**:

$$y(t)=g(t)+s(t)+h(t)+\varepsilon_t,$$

with **$g(t)$** a **piecewise linear** trend (the slope can change at a few candidate dates, the *changepoints*, with a penalty that prevents all the breaks from being used), **$s(t)$** a seasonality described by a **Fourier series** (a sum of sines and cosines with a period of 1 year: $\sum_k a_k\sin(2\pi kt/P)+b_k\cos(2\pi kt/P)$), and **$h(t)$** the effect of events (holidays, promotions) or explanatory variables. The fit is Bayesian (the coefficients have prior distributions; the estimation is done with the Stan software), and the forecast intervals are obtained by simulation.

So there is no magic: it is a **linear regression** on well-built variables (the piecewise trend, the Fourier terms, the events), with a penalty, exactly in the spirit of chapter 1 (section 1.5: regularization). Here is the typical code, as found in the library's documentation:

```python noexec
from prophet import Prophet

df = sales.reset_index().rename(columns={"month": "ds"})    # Prophet expects the columns "ds" (date) and "y"
df["y"] = np.log(df["revenue"])
m = Prophet(yearly_seasonality=6, weekly_seasonality=False, daily_seasonality=False,
            changepoint_prior_scale=0.05)                   # number of Fourier terms; flexibility of the trend
m.add_regressor("promo")
m.add_regressor("covid")
m.fit(df[df["ds"] < "2024-01-01"])
future = m.make_future_dataframe(periods=24, freq="MS")
future = future.merge(df[["ds", "promo", "covid"]], on="ds")
forecast = m.predict(future)                                # columns yhat, yhat_lower, yhat_upper, trend, yearly...
```

> ⚠️ **This block is not run.** The Prophet library is not installed in the environment that produced this book (it relies on the Stan engine): the code above is given **as an illustration**, based on the documentation; argument names may differ from one version to another, and you will need to check it on your own machine. The numerical results of this section do **not** come from Prophet, but from the equivalent model written by hand below.

### 4.6.2 The same model, written by hand

To understand, the surest way is to **build** the model. We fit, on $\log(\text{revenue})$:

- a **piecewise linear trend**: $g(t)=k+a\,t+\sum_j\delta_j\max(0,\,t-s_j)$, where the $s_j$ are 20 candidate changepoints and each $\delta_j$ is the change of slope at $s_j$. The $\delta_j$ are **penalized** (ridge regression, chapter 1, section 1.5), so that the slope changes only if the data demand it;
- a **Fourier seasonality** with $K$ harmonics: $s(t)=\sum_{k=1}^{K}[a_k\sin(2\pi k\,m/12)+b_k\cos(2\pi k\,m/12)]$, where $m$ is the month number;
- the explanatory variables `promo` and `covid`.

This is a penalized linear regression: least squares with a term $\lambda\sum\delta_j^2$. There are two settings to choose: the number $K$ of harmonics and the penalty $\lambda$. Rather than fixing them at random, we **validate** them: we train on the first 72 months of the training set and evaluate on the next 24 (still inside the training period: the 2024-2025 test stays untouched). The grid crosses 6 values of $K$ and 5 values of $\lambda$; it selects $K=6$ and $\lambda=0.1$, with a validation error (RMSE on the log scale) of $0.090$.

> 📒 **Practice.** Workbook, chapter 4: application 4.3 (writing this model step by step).

```python hide
import warnings
warnings.filterwarnings("ignore")
import itertools
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.tsa.statespace.structural import UnobservedComponents

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"]).set_index("month")
sales.index.freq = "MS"
y = np.log(sales["revenue"])
train, test = y[:"2023-12"], y["2024-01":]
X = sales[["promo", "covid"]].astype(float)
time = np.arange(120.0)                                        # 0 = January 2016
month_num = sales.index.month.values.astype(float)
Xv = X.values

def design_columns(i_t, i_month, K, changepoints, promo, covid):
    t = i_t / 120.0
    fourier = []
    for k in range(1, K + 1):
        for f in (np.sin, np.cos):
            c = f(2 * np.pi * k * i_month / 12)
            if np.abs(c).max() > 1e-9:                         # for k = 6, sin(pi m) is identically zero: drop it
                fourier.append(c)
    base = [np.ones_like(t), t] + fourier + [promo, covid]
    hinges = [np.maximum(0.0, t - s / 120.0) for s in changepoints]
    return np.column_stack(base + hinges), len(base)          # (matrix, number of UNpenalized columns)

def fit_predict(y_tr, i_tr, i_fc, m_tr, m_fc, X_tr, X_fc, K, lam, n_cp=20):
    changepoints = np.linspace(6, 0.85 * len(i_tr), n_cp)     # candidate changepoints in the first 85% of the training period
    A, nb = design_columns(i_tr, m_tr, K, changepoints, X_tr[:, 0], X_tr[:, 1])
    B, _ = design_columns(i_fc, m_fc, K, changepoints, X_fc[:, 0], X_fc[:, 1])
    pen = np.zeros(A.shape[1])
    pen[nb:] = 1.0                                             # only the changes of slope are penalized
    # penalized least squares, solved in a stable way: stack sqrt(lambda) * penalty under the design matrix
    A_aug = np.vstack([A, np.sqrt(lam) * np.diag(pen)])
    y_aug = np.r_[y_tr, np.zeros(A.shape[1])]
    beta = np.linalg.lstsq(A_aug, y_aug, rcond=None)[0]
    return B @ beta, A @ beta

rows = []
for K, lam in itertools.product((1, 2, 3, 4, 5, 6), (0.001, 0.01, 0.1, 1, 10)):
    f, _ = fit_predict(train.values[:72], time[:72], time[72:96], month_num[:72], month_num[72:96], Xv[:72], Xv[72:96], K, lam)
    rows.append({"K": K, "lambda": lam, "RMSE": np.sqrt(np.mean((train.values[72:96] - f) ** 2))})
grid = pd.DataFrame(rows)
print("validation RMSE (log), on the last 24 months of the training set:")
print(grid.pivot(index="K", columns="lambda", values="RMSE").round(3).to_string())
best = grid.sort_values("RMSE").iloc[0]
K_opt, lam_opt = int(best["K"]), float(best["lambda"])
print(f"\nselected setting: K = {K_opt} harmonics, lambda = {lam_opt}  (validation RMSE: {best['RMSE']:.3f})")
```
<!--output-->
```text
validation RMSE (log), on the last 24 months of the training set:
lambda  0.001   0.010   0.100   1.000   10.000
K                                             
1        0.386   0.347   0.323   0.307   0.293
2        0.294   0.284   0.277   0.271   0.260
3        0.183   0.190   0.197   0.199   0.192
4        0.133   0.125   0.133   0.145   0.141
5        0.139   0.096   0.099   0.112   0.110
6        0.153   0.094   0.090   0.104   0.103

selected setting: K = 6 harmonics, lambda = 0.1  (validation RMSE: 0.090)
```

Reading the grid. With **few harmonics** ($K=1$ to $3$), the season is too smooth: a few sinusoidal waves cannot reproduce the **narrow December peak** and the January dip, and the validation error is large (from 0.18 to 0.39). More are needed: the error drops at $K=4$, then reaches its minimum at $K=6$. Now, $K=6$ harmonics on monthly data amount to **one free effect per month** (12 parameters in all, counting the constant), like the 11 dummies of 4.2.7: this is as far as the system goes. On daily data, 10 harmonics are enough to describe a detailed yearly profile; with only 12 points per year, there is nothing left to *smooth*.

Let us refit on the 96 months and forecast the 24 test months: the error (RMSE on the log scale) is $0.0801$, with a bias of $+0.017$, for a fitting error of $0.0679$ on the training data.

```python hide
f_test, fitted_train = fit_predict(train.values, time[:96], time[96:], month_num[:96], month_num[96:], Xv[:96], Xv[96:], K_opt, lam_opt)
print("RMSE (log) over the 24 test months:", round(np.sqrt(np.mean((test.values - f_test) ** 2)), 4),
      "| bias (y - forecast):", round(float(np.mean(test.values - f_test)), 4))
print("for comparison (4.3): model B 0.0738; naive with drift 0.0849; model A 0.0997; model C 0.1008")
print("fitting RMSE on the training data:", round(np.sqrt(np.mean((train.values - fitted_train) ** 2)), 4))

fig, ax = plt.subplots(figsize=(10, 3.6))
ax.plot(train.index, train, color="#c3c2b7", lw=1.3, label="observed log(revenue) (training)")
ax.plot(train.index, fitted_train, color=VIOLET, lw=1.6, label="fit (piecewise trend + Fourier)")
ax.plot(test.index, test, color=BLUE, lw=1.6, label="observed log(revenue) (test)")
ax.plot(test.index, f_test, color=ORANGE, lw=1.8, label="forecast")
ax.legend(fontsize=8, loc="upper left")
ax.grid(True, color="#e1e0d9", lw=0.6)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("figures/ch04-fourier.png", bbox_inches="tight")
```
<!--output-->
```text
RMSE (log) over the 24 test months: 0.0801 | bias (y - forecast): 0.0173
for comparison (4.3): model B 0.0738; naive with drift 0.0849; model A 0.0997; model C 0.1008
fitting RMSE on the training data: 0.0679
```

![A Prophet-type model written by hand: fit on the training data (violet) and forecast of the 24 test months (orange), compared with the observations (gray, then blue).](figures/ch04-fourier.png)

The model does almost as well as the best model of 4.3 on the test window (an RMSE of 0.080 against 0.074 for B, and better than A, C and the naive with drift on the log scale). What Prophet does, in the end, is not magic: it is this, with Bayesian priors, simulated intervals, and an interface that saves you from writing the design matrix.

### 4.6.3 An honest evaluation: everyone in the same contest

A newcomer must sit **the same exam** as the others, with no favors. So we add two new competitors to the rolling-origin validation of 4.3.6: the **Prophet-type model** we have just built (with the settings $K$ and $\lambda$ selected *on the training data*), and the **structural model** of 4.5.5. Same protocol as in 4.3.6 (13 origins, 12 horizons): we simply add two sets of forecasts to those of 4.3. Results, RMSE on the log scale:

```python hide-code
def fc_fourier(i):
    f, _ = fit_predict(y.values[:i], time[:i], time[i:i + H], month_num[:i], month_num[i:i + H], Xv[:i], Xv[i:i + H], K_opt, lam_opt)
    return f

def fc_structural(i):
    m = UnobservedComponents(y.iloc[:i], exog=X.iloc[:i], level="rwdrift", seasonal=12, stochastic_seasonal=False).fit(disp=False, maxiter=300)
    return m.forecast(H, exog=X.iloc[i:i + H]).values

P["Prophet type (Fourier + piecewise trend)"] = np.array([fc_fourier(i) for i in origins])
P["structural model (drifting level + season)"] = np.array([fc_structural(i) for i in origins])

rows = []
for name, f in P.items():
    e = actual - f
    rows.append({"model": name, "overall RMSE": np.sqrt((e ** 2).mean()), "h = 1": np.sqrt((e[:, 0] ** 2).mean()),
                 "h = 12": np.sqrt((e[:, 11] ** 2).mean()), "bias": e.mean()})
final_table = pd.DataFrame(rows).set_index("model").sort_values("overall RMSE")
print("rolling-origin validation (13 origins, 12 horizons), RMSE on the log scale:")
print(final_table.round(4).to_string())

fig, ax = plt.subplots(figsize=(9, 3.8))
order = final_table.index[::-1]
colors = [AQUA if "Prophet" in n else (ORANGE if n.startswith(("A", "B", "C", "comb")) else "#898781") for n in order]
ax.barh(range(len(order)), final_table.loc[order, "overall RMSE"], color=colors)
ax.set_yticks(range(len(order)))
ax.set_yticklabels(order, fontsize=8)
ax.set_xlabel("overall RMSE (log scale): smaller = better")
ax.axvline(0.0715, color=RED, ls="--", lw=1.1)
ax.text(0.0722, len(order) - 1, "long-run standard deviation of the noise (0.0715)", color=RED, fontsize=8, va="center")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(True, axis="x", color="#e1e0d9", lw=0.6)
plt.tight_layout()
plt.savefig("figures/ch04-contest.png", bbox_inches="tight")
```
<!--output-->
```text
rolling-origin validation (13 origins, 12 horizons), RMSE on the log scale:
                                            overall RMSE   h = 1  h = 12    bias
model                                                                           
Prophet type (Fourier + piecewise trend)          0.0665  0.0777  0.0673  0.0125
B: (1,0,0)(0,1,1) + trend                         0.0670  0.0712  0.0889  0.0037
combination A+B+C                                 0.0687  0.0708  0.0808 -0.0295
A: SARIMAX(1,1,1)(0,1,1)                          0.0763  0.0737  0.0890 -0.0416
C: regression + AR(1)                             0.0807  0.0742  0.0903 -0.0506
seasonal naive + drift                            0.0839  0.0753  0.1052 -0.0175
structural model (drifting level + season)        0.0996  0.0786  0.1022 -0.0066
seasonal naive                                    0.1081  0.1213  0.1264  0.0707
```

![Final rolling-origin contest: RMSE (log scale) of eight methods, with the standard deviation of the noise in the series estimated in 4.3.5 as a dashed line. The best three, including the Prophet-type model, are close to one another and at the level of this noise.](figures/ch04-contest.png)

An honest reading of the table:

1. The Prophet-type model, as we wrote it, comes **first** in the ranking (an RMSE of 0.0665), just ahead of model B (0.0670): a gap far smaller than what 13 origins can distinguish (4.3.5). It is **in the leading group**, not above it.
2. It is there because, for monthly data with a clear season, it boils down to **"piecewise linear trend + free month effects + regressors"**, a structure very close to the truth (model C of 4.2.7 is its direct cousin, without changes of slope).
3. The **structural model**, very good at reconstructing gaps (4.5.6), does **worse here than the simple benchmark with drift** (0.0996 against 0.0839): its random-walk level "follows the noise" and anchors the forecasts to deviations that fade away. A good tool for one task (interpolating) is not necessarily the best for another (forecasting).
4. The best models have an error of 0.067: between the standard deviation of the monthly shocks (0.060, the minimum for a one-month forecast) and that of the deviation from the trend (0.0715, the long-run value). They do **about as well as the noise allows**: **more sophistication does not buy precision** when you are already close to what the data allow.

> ⚠️ **A warning about this ranking.** It rests on **one** series, **one** test period, and settings chosen by us. We saw in 4.3.8 that the ranking on a two-year test set can be reversed by another draw of chance. Do not generalize: an honest benchmark (many series, many origins, the same data for everyone) is a piece of work in its own right.

### 4.6.4 The other libraries, and how to choose

Here is an overview, **without running anything** (apart from `statsmodels` and the R package `forecast`, these libraries are not installed in the book's environment); check the documentation of the version you use.

| Library | Idea | When to use it |
|---|---|---|
| `statsmodels` (used here) | ARIMA, SARIMAX, state space, ETS, VAR | understanding, diagnosing, a small number of series |
| `statsforecast` | very fast versions of AutoARIMA, ETS, naive models | **thousands of series** to forecast at once |
| `sktime`, `darts` | unified interface (same syntax for dozens of models), built-in rolling-origin validation | comparing several families of models cleanly |
| `Prophet`, `NeuralProphet` | additive decomposition, events, intervals | business series with several seasons and holidays |
| foundation models (for example Chronos, TimesFM) | large networks pre-trained on many series, usable without retraining | quick "ready-to-use" forecasts, to be evaluated on **your** data |
| R: `forecast`, `fable` | `auto.arima`, `ets`, a very complete ecosystem | if your team works in R |

A few principles for choosing, drawn from this chapter:

- **Start with the simple benchmarks** (seasonal naive with drift): they are the bar to clear.
- **Compare with a rolling origin**, never on a single split, with **the same protocol for everyone**.
- A library that "does everything in three lines" **hides** the choices (number of harmonics, flexibility of the trend, priors): know what it does (that is the point of 4.6.2).
- With comparable accuracy, **prefer the model you can explain**: the one for which you can say why it forecasts what it forecasts.

> ✅ **Key takeaways.**
> - **Prophet** is an additive model: piecewise linear trend + Fourier seasonality + events, fitted by a penalized regression with Bayesian priors. You can write it by hand with a ridge regression.
> - On **monthly** data, with only 12 points per year, a sharp season needs many harmonics ($K=6$ amounts to one free effect per month).
> - A new model is judged in **the same contest** as the others (rolling origin, same data). On our series, the Prophet-type model, the ARIMA models and their combination are **all close to what the noise allows**: sophistication cannot add what the data do not contain.
> - Choose in stages: simple benchmarks, understandable statistical models, then modern libraries; and always demand an honest evaluation.
