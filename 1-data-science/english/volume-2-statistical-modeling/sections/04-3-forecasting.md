## 4.3 Forecasting and evaluating forecasts

> 💡 **Intuition.** Forecasting is not guessing a number: it is announcing **a number and its uncertainty**. "December sales will be \$3,300, with a 95% chance of falling between \$2,800 and \$3,900" is a useful forecast; "\$3,300" on its own is not. And a model is judged not by the beauty of its past fit, but by the quality of the forecasts it makes on data it **has not seen**.

In this section, we do three things: understand how an ARIMA model forecasts and where its intervals come from (4.3.1 and 4.3.2); set up an **honest evaluation** (4.3.3 to 4.3.6); then forecast 2026 for the owner (4.3.7) and **lift the veil** on how the data were made (4.3.8).

### 4.3.1 How a model forecasts: the example of the AR(1)

The best point forecast of $Y_{T+h}$ from what is known at date $T$ is the **conditional expectation** $\hat y_{T+h}=\mathbb E[Y_{T+h}\mid Y_T,Y_{T-1},\dots]$: it is the one that minimizes the mean squared error (chapter 1, section 1.1, with the past as explanatory variables). For an AR(1) with mean $\mu$, everything can be computed.

> 📐 **Forecasting an AR(1).** Let $Y_t-\mu=\varphi(Y_{t-1}-\mu)+\varepsilon_t$ with $|\varphi|<1$. Substituting repeatedly, $Y_{T+h}-\mu=\varphi^{h}(Y_T-\mu)+\sum_{j=0}^{h-1}\varphi^{j}\varepsilon_{T+h-j}$. The future shocks $\varepsilon_{T+1},\dots,\varepsilon_{T+h}$ have zero expected value and are independent of the past, so
> $$\hat y_{T+h}=\mu+\varphi^{h}(Y_T-\mu),\qquad \operatorname{Var}(Y_{T+h}-\hat y_{T+h})=\sigma^2\sum_{j=0}^{h-1}\varphi^{2j}=\sigma^2\,\frac{1-\varphi^{2h}}{1-\varphi^2}.$$
> The forecast **returns to the mean** at a geometric rate, and the uncertainty **grows** from $\sigma^2$ (one step ahead) toward the variance of the series itself, $\sigma^2/(1-\varphi^2)$. $\blacksquare$

> 💡 **Worked by hand** (`statsmodels`, applied to these values, gives exactly these numbers). With $\varphi=0.6$, $\mu=0$, $\sigma=1$ and $Y_T=2$: $\hat y_{T+1}=0.6\times2=1.2$; $\hat y_{T+2}=0.6\times1.2=0.72$; $\hat y_{T+3}=0.432$. The half-widths of the 95% intervals are $1.96\sqrt{1}=1.96$; $1.96\sqrt{1+0.36}\approx2.286$; $1.96\sqrt{1+0.36+0.1296}\approx2.392$, and they tend to $1.96/\sqrt{1-0.36}=2.45$. The distant future is no more predictable than "the mean value, with the usual spread".

```python hide
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.api as sm
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.statespace.sarimax import SARIMAX

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
phi, yT = 0.6, 2.0
# an AR(1) whose parameters are FIXED (phi = 0.6, sigma^2 = 1), so that statsmodels applies exactly the formula
fixed = ARIMA(np.r_[np.zeros(50), yT], order=(1, 0, 0), trend="n").filter([phi, 1.0])
fc = fixed.get_forecast(3)
print("statsmodels forecasts    :", fc.predicted_mean.round(3))
print("half-widths (statsmodels):", ((fc.conf_int()[:, 1] - fc.conf_int()[:, 0]) / 2).round(3))
print("forecasts (formula)      :", np.round([phi ** h * yT for h in (1, 2, 3)], 3))
print("half-widths (formula)    :", np.round([1.96 * np.sqrt(sum(phi ** (2 * j) for j in range(h))) for h in (1, 2, 3)], 3))
print("limit 1.96 / sqrt(1 - phi^2):", round(1.96 / np.sqrt(1 - phi ** 2), 3))
```
<!--output-->
```text
statsmodels forecasts    : [1.2   0.72  0.432]
half-widths (statsmodels): [1.96  2.286 2.392]
forecasts (formula)      : [1.2   0.72  0.432]
half-widths (formula)    : [1.96  2.286 2.392]
limit 1.96 / sqrt(1 - phi^2): 2.45
```

For an MA(1), the one-step forecast uses the last shock, and **beyond one step the forecast is the mean** (the shock no longer has any effect). And for a **differenced** series ($d=1$), the forecast does not return to a mean: for a random walk, it is the last value (plus a drift, if there is one), and the uncertainty **never** levels off. Here is the half-width of a 95% interval for a random walk ($\sigma=1$) and for the AR(1) above, by horizon:

```python hide-code
print(" horizon   random walk   AR(1), phi = 0.6")
for h in (1, 3, 12, 60):
    print(f"{h:8d}   {1.96 * np.sqrt(h):11.2f}   {1.96 * np.sqrt((1 - phi ** (2 * h)) / (1 - phi ** 2)):16.2f}")
```
<!--output-->
```text
 horizon   random walk   AR(1), phi = 0.6
       1          1.96               1.96
       3          3.39               2.39
      12          6.79               2.45
      60         15.18               2.45
```

> ⚠️ **Practical consequence.** A model with a difference (first or seasonal) has forecast intervals that **widen without limit** as the horizon grows; a model that is stationary around a **deterministic** trend and season has intervals that level off. Of our three models of 4.2, A (two differences) and B (one seasonal difference) are of the first type, and C (no difference) of the second. Choosing between the two means choosing what you believe about the distant future: shocks that leave a **permanent** mark, or shocks that fade away.

### 4.3.2 Forecasting in logarithms, reporting in dollars

Our models forecast $\log(\text{revenue})$. To report dollars, we go back through the exponential. Two precautions:

- **Intervals** transform without difficulty: if $[L,U]$ is a 95% interval for $\log y$, then $[e^L,e^U]$ is one for $y$ (the exponential is increasing).
- **The point forecast** $e^{\hat y}$ is the **median** of the distribution of $Y$, not its mean: if $\log Y\sim\mathcal N(m,s^2)$, then $\mathbb E[Y]=e^{m+s^2/2}$. For errors of about 0.07 on the log scale, the factor $e^{s^2/2}$ is about 1.0025: negligible here. It would not be for a more volatile series.

Let us see what our three models (A, B, C of 4.2) give on the 24 months set aside: they are fitted **on the 96 training months only**, then asked to forecast the next 24 months. With `statsmodels`, it takes one call:

```python noexec
fc = model.get_forecast(24, exog=X_test)             # forecast of the 24 test months
fc.predicted_mean, fc.conf_int(alpha=0.05)            # central value (log scale) and 95% interval
```

The results, counting how many of the 24 actual months fall inside the 95% interval:

```python hide-code
sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"]).set_index("month")
sales.index.freq = "MS"
y = np.log(sales["revenue"])
train, test = y[:"2023-12"], y["2024-01":]
X = sales[["promo", "covid"]].astype(float)
Xte = X["2024-01":]                                   # the promotions of 2024-2025 are assumed to be known in advance
month_dummies = pd.get_dummies(pd.Series(sales.index.month, index=sales.index).astype(str).str.zfill(2), prefix="m", drop_first=True, dtype=float)
XX = pd.concat([pd.Series(1.0, index=sales.index, name="const"),
                pd.Series(np.arange(len(sales), dtype=float), index=sales.index, name="t"), month_dummies, X], axis=1)

fc_A = mod_A.get_forecast(24, exog=Xte)
fc_B = mod_B.get_forecast(24, exog=Xte)
fc_C = mod_C.get_forecast(24, exog=XX["2024-01":])
forecasts = {"A: SARIMAX(1,1,1)(0,1,1)": fc_A, "B: (1,0,0)(0,1,1) + trend": fc_B, "C: regression + AR(1)": fc_C}

print("mean/median correction factor exp(s^2/2) for C, 1st and 24th months:",
      np.round(np.exp(0.5 * fc_C.se_mean.values[[0, 23]] ** 2), 4))
coverage = {}
for name, p in forecasts.items():
    ci = np.asarray(p.conf_int(alpha=0.05))
    inside = (test.values >= ci[:, 0]) & (test.values <= ci[:, 1])
    coverage[name] = inside.sum()
    print(f"{name:26s}: {inside.sum():2d} months out of 24 inside the 95% interval   (mean ratio upper bound / lower bound: x{np.exp(ci[:, 1] - ci[:, 0]).mean():.2f})")
```
<!--output-->
```text
mean/median correction factor exp(s^2/2) for C, 1st and 24th months: [1.0018 1.0026]
A: SARIMAX(1,1,1)(0,1,1)  : 22 months out of 24 inside the 95% interval   (mean ratio upper bound / lower bound: x1.41)
B: (1,0,0)(0,1,1) + trend : 24 months out of 24 inside the 95% interval   (mean ratio upper bound / lower bound: x1.43)
C: regression + AR(1)     : 21 months out of 24 inside the 95% interval   (mean ratio upper bound / lower bound: x1.32)
```

> 📐 **Coverage.** A **well-calibrated** 95% interval should contain the true value 95% of the time. Over 24 months, we expect 22 to 23 months inside. Observing 21, 22 or 24 is not evidence of poor calibration: with 24 points **correlated** with one another, the uncertainty about the coverage is very large. Notice too that the intervals of the models that difference (A and B, mean ratios of 1.41 and 1.43) are wider than that of C (1.32): a consequence of the remark in 4.3.1. The lesson: check coverage over **long** periods or over **many** series.

### 4.3.3 Splitting by time: never mix the past and the future

In ordinary regression (chapter 1), we can draw 20% of the observations at random, hold them out and evaluate the model on them: the observations are independent. With a time series, **this is a mistake**: a "held-out" month has its neighbors in the training sample, and the model can interpolate it. We then estimate the model's ability to **fill a gap**, not to **forecast**.

Let us see this on a case where the trap is spectacular. We fit regressions whose trend is a **polynomial** of degree $1$, $3$, $6$ or $10$ (plus season and COVID) on our 96 training months, and we evaluate them in two ways: **(a)** holding out 24 months drawn at random (average over 50 draws); **(b)** training on the first 72 months and forecasting the next 24 (so still *inside* the training period: we do not touch the test data). Root mean squared errors (RMSE, on the log scale):

```python hide-code
tt = np.arange(96) / 95                                        # time rescaled to [0, 1]
M = month_dummies.values[:96]
covid96 = X["covid"].values[:96]

def design(idx, deg):
    return np.column_stack([tt[idx] ** d for d in range(deg + 1)] + [M[idx], covid96[idx]])

def rmse_of(a, b):
    return np.sqrt(np.mean((np.asarray(a) - np.asarray(b)) ** 2))

rng = np.random.default_rng(0)
rows = []
for deg in (1, 3, 6, 10):
    at_random = []
    for _ in range(50):
        test_i = rng.choice(96, 24, replace=False)
        train_i = np.setdiff1d(np.arange(96), test_i)
        b = np.linalg.lstsq(design(train_i, deg), train.values[train_i], rcond=None)[0]
        at_random.append(rmse_of(train.values[test_i], design(test_i, deg) @ b))
    train_i, test_i = np.arange(72), np.arange(72, 96)
    b = np.linalg.lstsq(design(train_i, deg), train.values[train_i], rcond=None)[0]
    rows.append({"polynomial degree": deg, "RMSE (log), 24 random months": np.mean(at_random),
                 "RMSE (log), last 24 months": rmse_of(train.values[test_i], design(test_i, deg) @ b)})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
 polynomial degree  RMSE (log), 24 random months  RMSE (log), last 24 months
                 1                         0.093                       0.102
                 3                         0.098                       0.123
                 6                         0.097                       4.442
                10                         0.103                     157.857
```

With the random evaluation, all the polynomials look equally good (an error of about 0.1, unrelated to the degree): the evaluation detects nothing. With the chronological evaluation, the truth comes out: the polynomial of degree 6 **explodes** outside the training zone (an error of 4.4 on the log scale, that is forecasts wrong by a factor of about $e^{4.4}\approx80$), and the one of degree 10 is absurd (an error of nearly 158). A flexible model fits the past perfectly and **extrapolates wildly**.

> ⚠️ **The golden rule.** With time series, the evaluation data must always come **after** the training data. The same rule applies to cross-validation (4.3.6: we do it with a rolling origin, never at random) and to all preprocessing (a mean or a normalization must be computed on the training data alone).

### 4.3.4 Simple benchmarks first, then error measures

Before judging a sophisticated model, we compare it with a **simple benchmark**. A model that does not beat the benchmark does not deserve its complexity. For a seasonal series, two natural benchmarks:

- the **seasonal naive**: forecast for each month the value of the **same month last year**;
- the **seasonal naive with drift**: the same, plus the mean yearly growth observed over the whole training set (in logarithms: the mean of $y_t-y_{t-12}$).

To measure the error, there are four common indicators, where $e_t=y_t-\hat y_t$ is the forecast error over $n$ points:

| Measure | Definition | Remark |
|---|---|---|
| **MAE** | $\frac1n\sum\lvert e_t\rvert$ | in the unit of the series; robust |
| **RMSE** | $\sqrt{\frac1n\sum e_t^2}$ | penalizes large errors heavily |
| **MAPE** | $\frac{100}{n}\sum\lvert e_t\rvert/\lvert y_t\rvert$ | in %, but **undefined** if $y_t=0$, and asymmetric (for a positive series, an underestimate costs at most 100%, while an overestimate has no limit) |
| **MASE** | MAE / (*in-sample* MAE of the seasonal naive) | **unit-free**: $<1$ means "better than the seasonal naive"; can be used to compare series |

> 💡 **Worked by hand.** Actual values $100,\ 120,\ 90,\ 110$; forecasts $110,\ 115,\ 100,\ 105$. Errors: $-10,\,5,\,-10,\,5$. MAE $=(10+5+10+5)/4=7.5$. RMSE $=\sqrt{(100+25+100+25)/4}=\sqrt{62.5}\approx7.91$. MAPE $=\frac{100}{4}\left(\frac{10}{100}+\frac5{120}+\frac{10}{90}+\frac5{110}\right)\approx7.46\,\%$. If the seasonal naive had an MAE of $5$ on the training data, the MASE would be $7.5/5=1.5$: **worse** than the benchmark.

```python hide
def measures(actual, predicted, train_ref=None):
    e = np.asarray(actual, float) - np.asarray(predicted, float)
    out = {"MAE": np.mean(np.abs(e)), "RMSE": np.sqrt(np.mean(e ** 2)), "MAPE": 100 * np.mean(np.abs(e) / np.abs(actual))}
    if train_ref is not None:
        out["MASE"] = out["MAE"] / train_ref
    return out

print({k: round(float(x), 3) for k, x in measures([100, 120, 90, 110], [110, 115, 100, 105], 5).items()})
```
<!--output-->
```text
{'MAE': 7.5, 'RMSE': 7.906, 'MAPE': 7.456, 'MASE': 1.5}
```

Let us apply them to our five forecasts of the 24 test months, **in dollars** (we come back from the log scale through the exponential). The table is sorted by RMSE; the first line recalls the mean yearly growth observed in training, used by the naive with drift:

```python hide-code
revenue_train = np.exp(train)
scale = np.mean(np.abs(revenue_train.values[12:] - revenue_train.values[:-12]))     # in-sample MAE of the seasonal naive
g = (train - train.shift(12)).mean()                                                # mean yearly growth (log scale)
print("mean yearly growth in training:", round(g, 3), "i.e.", round(100 * (np.exp(g) - 1), 1), "% per year")

naive = pd.Series(train.iloc[-12:].tolist() * 2, index=test.index)          # same month last year (then the year before)
naive_drift = pd.Series([train.iloc[-12 + (h % 12)] + g * (1 + h // 12) for h in range(24)], index=test.index)
log_forecasts = {"seasonal naive": naive, "seasonal naive + drift": naive_drift}
for name, p in forecasts.items():
    log_forecasts[name] = pd.Series(p.predicted_mean.values, index=test.index)

rows = []
for name, f in log_forecasts.items():
    m = measures(np.exp(test), np.exp(f), scale)
    m["bias (log)"] = float(np.mean(test - f))
    m["RMSE (log)"] = float(np.sqrt(np.mean((test - f) ** 2)))
    rows.append(pd.Series(m, name=name))
tab_test = pd.DataFrame(rows).sort_values("RMSE")
print(tab_test.round(3).to_string())
```
<!--output-->
```text
mean yearly growth in training: 0.086 i.e. 9.0 % per year
                               MAE     RMSE    MAPE   MASE  bias (log)  RMSE (log)
B: (1,0,0)(0,1,1) + trend  136.571  169.051   6.132  0.641      -0.004       0.074
seasonal naive + drift     156.641  209.579   6.700  0.735       0.013       0.085
A: SARIMAX(1,1,1)(0,1,1)   173.243  225.707   8.229  0.813      -0.069       0.100
C: regression + AR(1)      175.374  227.290   8.366  0.823      -0.070       0.101
seasonal naive             309.604  386.582  13.487  1.452       0.141       0.169
```

Let us read this table (`bias (log)` is the mean of $y-\hat y$ on the log scale, so a **positive** bias means that the model **underestimates**).

- The **plain seasonal naive** is the worst, with a MASE of 1.45 (worse than itself on the training data) and a bias of $+0.14$: it repeats the past year without accounting for growth, and so underestimates by about 14%.
- The **seasonal naive with drift**, an elementary rule, already does very respectably: a MASE of 0.74, a MAPE of 6.7%. It **beats two of our three models** (A and C) on this window, in dollars as in MAPE. This is why we never neglect simple benchmarks.
- Model **B** is the only one to do clearly better than the benchmark (a MASE of 0.64, a MAPE of 6.1%). Models **A** and **C** have a negative bias of about $-0.07$: they **overestimate** by 7% on average. We will see why in 4.3.8.

> ⚠️ **Forecast in dollars or in logarithms?** We optimized the models on the log scale (relative errors), but we judge them in dollars (what matters to the owner): an error of \$300 in December and one of \$300 in February do not weigh the same on the log scale, but they do in dollars. When the business goal is in the units of the series, evaluate in those units.

### 4.3.5 Are twenty-four months enough to conclude?

The table above gives a ranking. But it rests on **a single** split, on 24 errors that are **correlated with one another** (an error in March often announces an error in April), and on a single draw of chance. Two safeguards.

**(1) The noise floor.** Even the *best possible model* cannot forecast better than the noise that remains. Model C estimates the errors of an AR(1) around the trend and the season; their standard deviation is $\sigma/\sqrt{1-\varphi^2}$, that is $0.0715$ here (against $0.0603$ for the shocks from one month to the next).

```python hide
sigma2, phi_C = mod_C.params["sigma2"], mod_C.params["ar.L1"]
print("standard deviation of the deviation from trend and season (model C):", round(np.sqrt(sigma2 / (1 - phi_C ** 2)), 4))
print("standard deviation of the shocks from one month to the next        :", round(np.sqrt(sigma2), 4))
```
<!--output-->
```text
standard deviation of the deviation from trend and season (model C): 0.0715
standard deviation of the shocks from one month to the next        : 0.0603
```

For long-range forecasts (beyond a few months), no model can stay for long below an error of about 0.07 on the log scale (about 7%): that is the physical limit. A gap of 0.01 between two models is not a difference that 24 points can establish.

**(2) A block bootstrap.** To quantify the uncertainty about the performance gap between two models, we resample the **differences in squared errors** in **blocks** of 6 consecutive months (to preserve the correlation): if the 95% interval of the mean difference **contains 0**, the advantage of one model is not established. Here are the results for four pairs of models (95% interval of the mean squared error of the first minus that of the second):

```python hide-code
def block_bootstrap(e1, e2, L=6, B=4000, seed=0):
    """95% interval of the mean difference in squared errors (model 1 - model 2), by blocks of L months."""
    rng = np.random.default_rng(seed)
    d = np.asarray(e1) ** 2 - np.asarray(e2) ** 2
    n = len(d)
    means = []
    for _ in range(B):
        starts = rng.integers(0, n - L + 1, int(np.ceil(n / L)))
        idx = np.concatenate([np.arange(s, s + L) for s in starts])[:n]
        means.append(d[idx].mean())
    return np.percentile(means, [2.5, 97.5]), np.mean(np.array(means) < 0)

errors = {k: (test - f).values for k, f in log_forecasts.items()}
pairs = [("B: (1,0,0)(0,1,1) + trend", "A: SARIMAX(1,1,1)(0,1,1)"),
         ("B: (1,0,0)(0,1,1) + trend", "C: regression + AR(1)"),
         ("A: SARIMAX(1,1,1)(0,1,1)", "C: regression + AR(1)"),
         ("A: SARIMAX(1,1,1)(0,1,1)", "seasonal naive + drift")]
for a, b in pairs:
    (lo, hi), share = block_bootstrap(errors[a], errors[b])
    print(f"{a:25s} vs {b:24s}: 95% CI = [{lo:+.4f}, {hi:+.4f}]  | share where the 1st is better: {share:.2f}")
```
<!--output-->
```text
B: (1,0,0)(0,1,1) + trend vs A: SARIMAX(1,1,1)(0,1,1): 95% CI = [-0.0092, -0.0011]  | share where the 1st is better: 0.99
B: (1,0,0)(0,1,1) + trend vs C: regression + AR(1)   : 95% CI = [-0.0097, -0.0010]  | share where the 1st is better: 0.99
A: SARIMAX(1,1,1)(0,1,1)  vs C: regression + AR(1)   : 95% CI = [-0.0007, +0.0004]  | share where the 1st is better: 0.76
A: SARIMAX(1,1,1)(0,1,1)  vs seasonal naive + drift  : 95% CI = [-0.0028, +0.0083]  | share where the 1st is better: 0.17
```

How to read this: an **entirely negative** interval means that the first model is robustly better *on this window*; an interval containing 0, that we cannot conclude. Here, **B beats A and C** (negative intervals, but close to 0: the advantage is real on this window, and modest), while **A and C cannot be told apart**, and **A cannot be distinguished from the simple benchmark** (an interval that contains 0). These results are about **this** 24-month window, and we will see in 4.3.8 that it is not an ordinary one.

> ⚠️ **The Diebold-Mariano test.** You will often meet this test for comparing two forecasts. It assumes errors at **one and the same horizon** (a time sequence of loss differences); applied to forecasts 1 to 24 months ahead from **a single** origin, it mixes horizons whose variances differ. The block bootstrap above is simpler and does the same job; the Diebold-Mariano test finds its place when you have errors at a fixed horizon for many origins (4.3.6).

### 4.3.6 Rolling-origin validation

A single split gives only one example of error. To get several, we **start over several times**, moving the origin forward: at each step we fit the model on the data up to date $T$, forecast the next $H=12$ months, measure the error, then move $T$ forward by one month (an **expanding** window). For each horizon $h$ from 1 to 12, we get about a dozen errors. This is **rolling-origin validation** (also called *time-series cross-validation*).

> ⚠️ **Honesty.** These origins (December 2023 to December 2024) are those of our test set: we are reusing the **same period**, for another purpose. The structures of the models (A, B, C) were chosen in 4.2 on the training data alone; what is re-estimated at each origin is the parameters. So there is no leakage, but there are no new data either: the 24-month test set is "spent" here and will not be used for anything else.

We add a sixth forecast, a **combination**: the average of the forecasts of the three models A, B, C (combining forecasts is known to be robust: the errors of different models cancel out only in part, but they do cancel out). Result: RMSE on the log scale, 13 origins × 12 horizons.

```python hide-code
H = 12
origins = list(range(96, 109))                        # 13 origins: end of December 2023, ..., end of December 2024

def fc_naive(i):
    return y.iloc[i - 12:i - 12 + H].values

def fc_drift(i):
    tr = y.iloc[:i]
    gi = (tr - tr.shift(12)).mean()
    return np.array([tr.iloc[-12 + (h % 12)] + gi * (1 + h // 12) for h in range(H)])

def fc_model_A(i):
    m = SARIMAX(y.iloc[:i], exog=X.iloc[:i], order=(1, 1, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=False)
    return m.forecast(H, exog=X.iloc[i:i + H]).values

def fc_model_B(i):
    m = SARIMAX(y.iloc[:i], exog=X.iloc[:i], order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="ct").fit(disp=False, maxiter=300)
    return m.forecast(H, exog=X.iloc[i:i + H]).values

def fc_model_C(i):
    m = ARIMA(y.iloc[:i], exog=XX.iloc[:i], order=(1, 0, 0), trend="n").fit()
    return m.forecast(H, exog=XX.iloc[i:i + H]).values

functions = {"seasonal naive": fc_naive, "seasonal naive + drift": fc_drift,
             "A: SARIMAX(1,1,1)(0,1,1)": fc_model_A, "B: (1,0,0)(0,1,1) + trend": fc_model_B,
             "C: regression + AR(1)": fc_model_C}
P = {name: np.array([f(i) for i in origins]) for name, f in functions.items()}      # shape (13 origins, 12 horizons)
P["combination A+B+C"] = (P["A: SARIMAX(1,1,1)(0,1,1)"] + P["B: (1,0,0)(0,1,1) + trend"] + P["C: regression + AR(1)"]) / 3
actual = np.array([y.iloc[i:i + H].values for i in origins])

rows = []
for name, f in P.items():
    e = actual - f
    rows.append({"model": name, "overall RMSE": np.sqrt((e ** 2).mean()), "h = 1": np.sqrt((e[:, 0] ** 2).mean()),
                 "h = 6": np.sqrt((e[:, 5] ** 2).mean()), "h = 12": np.sqrt((e[:, 11] ** 2).mean()), "bias": e.mean()})
tab_rolling = pd.DataFrame(rows).set_index("model").sort_values("overall RMSE")
print("RMSE on the log scale, 13 origins x 12 horizons:")
print(tab_rolling.round(4).to_string())

fig, ax = plt.subplots(figsize=(8, 4))
colors = {"seasonal naive": "#898781", "seasonal naive + drift": VIOLET, "A: SARIMAX(1,1,1)(0,1,1)": ORANGE,
          "B: (1,0,0)(0,1,1) + trend": BLUE, "C: regression + AR(1)": RED, "combination A+B+C": AQUA}
for name, f in P.items():
    ax.plot(range(1, H + 1), np.sqrt(((actual - f) ** 2).mean(axis=0)), "o-", ms=3.5, lw=1.6, color=colors[name], label=name)
ax.set_xlabel("forecast horizon (months)")
ax.set_ylabel("RMSE (log scale)")
ax.set_xticks(range(1, H + 1))
ax.legend(fontsize=8, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.17))
ax.grid(True, color="#e1e0d9", lw=0.6)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("figures/ch04-rolling-origin.png", bbox_inches="tight")
```
<!--output-->
```text
RMSE on the log scale, 13 origins x 12 horizons:
                           overall RMSE   h = 1   h = 6  h = 12    bias
model                                                                  
B: (1,0,0)(0,1,1) + trend        0.0670  0.0712  0.0581  0.0889  0.0037
combination A+B+C                0.0687  0.0708  0.0521  0.0808 -0.0295
A: SARIMAX(1,1,1)(0,1,1)         0.0763  0.0737  0.0572  0.0890 -0.0416
C: regression + AR(1)            0.0807  0.0742  0.0637  0.0903 -0.0506
seasonal naive + drift           0.0839  0.0753  0.0801  0.1052 -0.0175
seasonal naive                   0.1081  0.1213  0.1100  0.1264  0.0707
```

![Forecast error (RMSE on the log scale) by horizon, for six methods evaluated at 13 rolling origins. The seasonal naive is clearly behind at most horizons; the ARIMA models and their combination are close to one another.](figures/ch04-rolling-origin.png)

Three lessons, confirmed by the numbers in the table:

1. **The plain seasonal naive is clearly the worst**: it does not know that the series is growing. The naive **with drift** (an RMSE of 0.084), an elementary rule, already does much better, and is almost level with model C (0.081): **always try the simple benchmarks**.
2. **The ARIMA/regression models are close to one another**, with an advantage for model B (an overall RMSE of 0.067), which combines a seasonal difference (it adapts to last year's level) with a deterministic trend. The **combination** A+B+C (0.069) is almost as good, **with no need to choose**, and it is the best at horizons 1, 6 and 12 of the table.
3. The error **does not grow steadily with the horizon** (the plot is irregular, with only 13 origins): it lies between 0.05 and 0.10 for all the ARIMA models, that is around the floor of 0.07 mentioned in 4.3.5. The gaps between the curves are small compared with this band of noise.

### 4.3.7 From the monthly forecast to the yearly forecast: the sales of 2026

The owner is preparing a budget. We now forecast 2026 with the selected model (B), fitted on all **120** months, assuming one promotion in December 2026 (planned by the owner) and no COVID. Besides the month-by-month forecast, we provide a **forecast for the whole year** with its uncertainty, obtained by **simulation**: we draw 2,000 plausible future trajectories from the model (respecting the correlation between months) and add up the 12 months of each.

Revenue in 2025 was \$27,630. For 2026, the model forecasts a median of **\$29,169** (that is +5.6%), with an 80% interval from \$27,823 to \$30,597 and a 95% interval from \$27,073 to \$31,397. Month by month, the forecast goes from \$1,414 in January to \$4,195 in December (95% interval from \$3,541 to \$4,970), as the figure shows.

> 📒 **Practice.** Workbook, chapter 4: application 4.1 (building this forecast step by step).

```python hide
X_2026 = pd.DataFrame({"promo": [0.0] * 11 + [1.0], "covid": [0.0] * 12},
                      index=pd.date_range("2026-01-01", periods=12, freq="MS"))
final = SARIMAX(y, exog=X, order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="ct").fit(disp=False, maxiter=300)
pf = final.get_forecast(12, exog=X_2026)
ci = np.asarray(pf.conf_int(alpha=0.05))
summary = pd.DataFrame({"forecast ($)": np.exp(pf.predicted_mean.values), "95% CI low": np.exp(ci[:, 0]), "95% CI high": np.exp(ci[:, 1])},
                       index=X_2026.index.strftime("%Y-%m")).round(0).astype(int)
print(summary.to_string())

a_end = final.predicted_state[:, -1]                       # distribution of the hidden state just after the last observation:
P_end = final.predicted_state_cov[:, :, -1]                # mean and covariance
sigma = np.sqrt(final.params["sigma2"])

def one_trajectory(seed):
    rng = np.random.default_rng(seed)                      # we draw the initial state and the shocks ourselves: reproducible result
    state0 = rng.multivariate_normal(a_end, P_end, method="eigh")
    shocks = rng.normal(0, sigma, size=(12, 1))
    return final.simulate(12, measurement_shocks=np.zeros((12, 1)), state_shocks=shocks, initial_state=state0,
                          anchor="end", exog=X_2026).values

simulated = np.array([one_trajectory(k) for k in range(2000)]).T       # shape (12 months, 2000 trajectories)
totals = np.exp(simulated).sum(axis=0)
total_2025 = sales["revenue"]["2025-01":"2025-12"].sum()
p10, p50, p90 = np.percentile(totals, [10, 50, 90])
p025, p975 = np.percentile(totals, [2.5, 97.5])
print(f"\nobserved 2025 total : ${total_2025:,.0f}")
print(f"forecast 2026 total : median ${p50:,.0f} | 80% interval [{p10:,.0f}, {p90:,.0f}] | 95% interval [{p025:,.0f}, {p975:,.0f}]")
print(f"forecast growth over 2025: {100 * (p50 / total_2025 - 1):+.1f}%")

fig, ax = plt.subplots(figsize=(10, 3.8))
hist = sales["revenue"]["2023-01":]
ax.plot(hist.index, hist, color=BLUE, lw=1.6, label="observed")
ax.plot(X_2026.index, np.exp(pf.predicted_mean), color=ORANGE, lw=1.8, label="2026 forecast")
ax.fill_between(X_2026.index, np.exp(ci[:, 0]), np.exp(ci[:, 1]), color=ORANGE, alpha=0.2, label="95% interval")
ax.set_ylabel("monthly revenue ($)")
ax.legend(loc="upper left")
ax.grid(True, color="#e1e0d9", lw=0.6)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("figures/ch04-forecast-2026.png", bbox_inches="tight")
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

observed 2025 total : $27,630
forecast 2026 total : median $29,169 | 80% interval [27,823, 30,597] | 95% interval [27,073, 31,397]
forecast growth over 2025: +5.6%
```

![Monthly revenue since 2023 and forecast for 2026 (orange curve) with its 95% forecast interval.](figures/ch04-forecast-2026.png)

The owner can take away three messages: (1) **the profile of the year**: the January dip, the summer plateau, the December peak; (2) a **range** for yearly revenue rather than a point (the 80% range is a good budgeting tool); (3) an expected growth of **5 to 6%** over 2025, with an uncertainty that the range makes visible. This growth is below the long-term trend of the series (about 9% per year, see 4.3.4) because model B starts again from the **recent level**, which has stayed below the trend: we will see in 4.3.8 that this choice is a bet on the persistence of those deviations.

> ⚠️ **What this forecast assumes.** That the structure observed from 2016 to 2025 **continues** (same growth, same seasonality), that the December promotion takes place, and that no COVID-like shock occurs (such a shock is unpredictable by nature: the forecast intervals do not include it). A forecast is not a promise: it is the result of a model and of assumptions, which must always be stated next to the number.

### 4.3.8 Revelation: how the data were made

The shop's sales are **simulated**. It is time to lift the veil. Here is the full recipe (the script `build/shop_data2.py` reproduces it exactly):

$$\log y_t=\log 1000+0.0075\,t+\log s_{\text{month}(t)}+\eta_t+0.10\,\text{promo}_t-0.55\,\text{covid}_t,\qquad \eta_t=0.5\,\eta_{t-1}+\varepsilon_t,\ \ \varepsilon_t\sim\mathcal N(0,0.07^2),$$

that is, an exponential trend (+0.75% per month), a **deterministic** seasonality (a multiplicative factor $s$ per month, from 0.62 in January to 1.55 in December), an **AR(1)** noise (coefficient 0.5, shocks of 0.07), a promotion effect (+0.10 on the log scale) and a COVID shock (−0.55 on the log scale, March to June 2020).

```python hide
def simulate_sales(seed):
    """The exact recipe of the file monthly_sales.csv (seed 2018)."""
    rng = np.random.default_rng(seed)
    month = pd.date_range("2016-01-01", "2025-12-01", freq="MS")
    t = np.arange(120)
    season = np.array([0.62, 0.72, 0.95, 1.00, 1.12, 1.18, 1.22, 1.15, 0.90, 0.78, 1.05, 1.55])   # multiplicative factor per month
    noise = np.zeros(120)
    for i in range(1, 120):
        noise[i] = 0.5 * noise[i - 1] + rng.normal(0, 0.07)                                      # AR(1): phi = 0.5, sigma = 0.07
    promo = (rng.random(120) < 0.15).astype(int)
    covid = ((month >= "2020-03-01") & (month <= "2020-06-01")).astype(int)
    log_revenue = np.log(1000) + 0.0075 * t + np.log(season[month.month - 1]) + noise + 0.10 * promo - 0.55 * covid
    d = pd.DataFrame({"revenue": np.round(np.exp(log_revenue), 1), "promo": promo, "covid": covid}, index=month)
    return d, pd.Series(noise, index=month)

recipe, noise = simulate_sales(2018)
print("the recipe reproduces the file exactly:", np.allclose(recipe["revenue"].values, sales["revenue"].values)
      and (recipe["promo"].values == sales["promo"].values).all() and (recipe["covid"].values == sales["covid"].values).all())
```
<!--output-->
```text
the recipe reproduces the file exactly: True
```

Let us compare what the models **estimated** with what was **programmed** (parameters first, then the seasonal profile):

```python hide-code
true_season = np.log(np.array([0.62, 0.72, 0.95, 1.00, 1.12, 1.18, 1.22, 1.15, 0.90, 0.78, 1.05, 1.55]))
estimated_season = np.r_[0.0, mod_C.params[[f"m_{k:02d}" for k in range(2, 13)]].values]          # relative to January
tab_truth = pd.DataFrame({"programmed": [0.0075, 0.10, -0.55, 0.5, 0.07],
                          "model A": [np.nan, mod_A.params["promo"], mod_A.params["covid"], np.nan, np.nan],
                          "model B": [np.nan, mod_B.params["promo"], mod_B.params["covid"], np.nan, np.nan],
                          "model C": [mod_C.params["t"], mod_C.params["promo"], mod_C.params["covid"], mod_C.params["ar.L1"], np.sqrt(mod_C.params["sigma2"])]},
                         index=["slope of the trend (per month)", "promo effect (log)", "COVID effect (log)", "AR(1): phi", "shocks: sigma"])
print(tab_truth.round(4).to_string())
```
<!--output-->
```text
                                programmed  model A  model B  model C
slope of the trend (per month)      0.0075      NaN      NaN   0.0077
promo effect (log)                  0.1000   0.1061   0.0995   0.1063
COVID effect (log)                 -0.5500  -0.5371  -0.5055  -0.5408
AR(1): phi                          0.5000      NaN      NaN   0.5388
shocks: sigma                       0.0700      NaN      NaN   0.0603
```

```python hide-code
season_cmp = pd.DataFrame({"programmed": true_season - true_season[0], "estimated (model C)": estimated_season},
                          index=["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
print("seasonal profile, on the log scale and relative to January:")
print(season_cmp.round(2).T.to_string())
```
<!--output-->
```text
seasonal profile, on the log scale and relative to January:
                     Jan   Feb   Mar   Apr   May   Jun   Jul   Aug   Sep   Oct   Nov   Dec
programmed           0.0  0.15  0.43  0.48  0.59  0.64  0.68  0.62  0.37  0.23  0.53  0.92
estimated (model C)  0.0  0.18  0.46  0.51  0.59  0.66  0.70  0.61  0.37  0.20  0.48  0.94
```

The models **found** the recipe: the slope of the trend (0.0077 estimated for 0.0075), the promotion effect (0.106 for 0.10), the COVID effect (from $-0.51$ to $-0.54$ for $-0.55$), the season month by month (gaps of a few hundredths on the log scale), the AR coefficient (0.54 for 0.5); only the size of the shocks is a little underestimated (0.060 for 0.07). And our suspicions were well founded: the trend and the season were indeed **deterministic**, as the ambiguous tests of 4.1.6 and the MA coefficients close to $-1$ of 4.2.4 hinted. Model C has the **exact structure** of the truth.

**And yet C did not win the contest of 4.3.4.** Why does a correctly specified model lose? The answer lies in the noise. The **programmed noise** averaged $-0.014$ during training and $-0.0695$ over the 24 test months (standard deviation $0.066$); the mean bias of model C's forecasts on the test set is $-0.0696$.

```python hide
print("programmed AR(1) noise, mean: training =", round(noise[:"2023-12"].mean(), 4), "| test =", round(noise["2024-01":].mean(), 4))
print("standard deviation of the noise on the test set:", round(noise["2024-01":].std(), 4), "| RMSE of the 'perfect model' (which would know all the parameters):", round(np.sqrt((noise["2024-01":] ** 2).mean()), 4))
print("mean bias of model C's forecasts on the test set:", round(float(np.mean(test - log_forecasts["C: regression + AR(1)"])), 4))
```
<!--output-->
```text
programmed AR(1) noise, mean: training = -0.014 | test = -0.0695
standard deviation of the noise on the test set: 0.0657 | RMSE of the 'perfect model' (which would know all the parameters): 0.0947
mean bias of model C's forecasts on the test set: -0.0696
```

The programmed noise over the 24 test months is **shifted downward** on average: $-0.0695$ on the log scale, that is sales about 7% below the trend and season (against $-0.014$ during training). Model C, which believes only in the trend and the season, forecasts "the trend": its mean error ($y-\hat y$ is $-0.0696$ on average, against $-0.0695$ for the noise) is **almost exactly this noise**. The "bias" of C is not a flaw of the model: it is the path that chance took. Even a "perfect model" knowing the exact trend, season and effects would have an RMSE of 0.095 over these 24 months, **more** than model B (0.074, on the log scale). That is the bad luck of this test sample: the series stayed below its trend for two years, and model B, which **adjusts to the recent level** thanks to its seasonal difference, benefited from this persistence. (In this situation, it *bet* on the persistence of the deviations, and it won. This bet is good when deviations persist and bad when they are transitory.)

A test on **one** trajectory cannot tell a "good model" from a "lucky model". The only way to know is to **replay chance**: we drew 30 complete histories with the same recipe (different seeds), fitted B and C on the first 96 months of each, forecast the next 24 and compared the errors. Mean RMSE on the log scale: $0.129$ for the naive with drift, $0.111$ for B and $0.088$ for C; C beats B in 25 histories out of 30, and the naive with drift in 30 out of 30.

```python hide
calendar_months = lambda idx: pd.get_dummies(pd.Series(idx.month, index=idx).astype(str).str.zfill(2), prefix="m", drop_first=True, dtype=float)

def one_trial(seed):
    d, _ = simulate_sales(seed)
    d.index.freq = "MS"
    yy = np.log(d["revenue"])
    XXe = pd.concat([pd.Series(1.0, index=d.index, name="const"), pd.Series(np.arange(120.0), index=d.index, name="t"),
                     calendar_months(d.index), d[["promo", "covid"]].astype(float)], axis=1)
    Xe = d[["promo", "covid"]].astype(float)
    tr, te = yy[:96], yy[96:]
    gg = (tr - tr.shift(12)).mean()
    fcs = {"seasonal naive + drift": np.array([tr.iloc[-12 + (h % 12)] + gg * (1 + h // 12) for h in range(24)]),
           "B": SARIMAX(tr, exog=Xe[:96], order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="ct").fit(disp=False, maxiter=300).forecast(24, exog=Xe[96:]).values,
           "C": ARIMA(tr, exog=XXe[:96], order=(1, 0, 0), trend="n").fit().forecast(24, exog=XXe[96:]).values}
    return {k: np.sqrt(np.mean((te.values - f) ** 2)) for k, f in fcs.items()}

trials = pd.DataFrame([one_trial(5000 + k) for k in range(30)])
print("RMSE (log) over 24 test months, mean of 30 simulated histories:")
print(trials.mean().round(4).to_string())
print("\nC beats B in", int((trials["C"] < trials["B"]).sum()), "histories out of 30;",
      "C beats the naive with drift in", int((trials["C"] < trials["seasonal naive + drift"]).sum()), "out of 30")
```
<!--output-->
```text
RMSE (log) over 24 test months, mean of 30 simulated histories:
seasonal naive + drift    0.1289
B                         0.1108
C                         0.0878

C beats B in 25 histories out of 30; C beats the naive with drift in 30 out of 30
```

Over 30 histories, it is the **model with the exact structure (C)** that performs best on average, but it **does not win every time**: the result of a single split depends heavily on the path of the noise. This is exactly what we expect from statistics: a conclusion is judged on **repetition**, not on one draw.

> 📒 **Practice.** Workbook, chapter 4: application 4.4 (rolling-origin validation), exercises 4.6, 4.7 and 4.13.

> ✅ **Key takeaways.**
> - A forecast is a **pair** (value, uncertainty). For an AR(1): $\hat y_{T+h}=\mu+\varphi^h(Y_T-\mu)$, and the variance of the error grows from $\sigma^2$ toward $\sigma^2/(1-\varphi^2)$; with a first difference, it grows **without limit**.
> - On the log scale, $e^{\hat y}$ is the **median**; intervals transform through the exponential.
> - **Splitting by time is mandatory**: never shuffle at random. A flexible model can get an excellent "random" evaluation and extrapolate wildly.
> - Always compare with **simple benchmarks** (seasonal naive, with drift). Measures: MAE, RMSE, MAPE (beware of zeros), **MASE** (unit-free, $<1$ = beats the naive).
> - A single 24-month split is **noisy**, and even a perfect model cannot, on average, get below the noise of the series; we use a block bootstrap, and above all **rolling-origin validation**. Forecast **combinations** are robust.
> - Models from different families are not compared by AIC, but by **out-of-sample forecasting**, repeated.
> - A forecast is published with its **assumptions** (known promotions, no COVID-like shock).
