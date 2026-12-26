## 4.1 Stationarity, autocorrelation, decomposition

> 💡 **Intuition.** A statistician looking at a time series asks three questions, in this order. **(1)** "Does this series follow rules that are stable over time?" (**stationarity**). **(2)** "How much memory does it have? Does today look like yesterday, or like a year ago?" (**autocorrelation**). **(3)** "How much of what I see is a trend, a season, or noise?" (**decomposition**). The models of the next sections are nothing more than numerical answers to these three questions.

### 4.1.1 Why order matters: the shuffle test

Take 100 orders drawn at random: you can shuffle them, and the histogram stays the same, and so does the mean. Now take the 96 monthly revenue figures from 2016 to 2023: if you shuffle them, **you destroy information**. A December no longer sits next to a January, the trend is gone, and so is the memory. This is the fundamental difference between a sample and a **time series**: the order is part of the data.

One rule of hygiene before we go any further. At the end of the chapter, we want to judge forecasts honestly. We must therefore **set aside, right now,** the last 24 months (2024 and 2025) and not look at them again until we have chosen our models. Everything we do in sections 4.1 and 4.2 (plots, tests, choice of a model) will use **only the first 96 months**. An analyst who chooses a model after seeing the future is not forecasting anything: they are describing the past.

```python hide
import warnings
warnings.filterwarnings("ignore")        # hides library warnings, to keep the outputs readable
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.api as sm
from statsmodels.tsa.stattools import acf, pacf, adfuller, kpss
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.seasonal import seasonal_decompose, STL

sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"]).set_index("month")
sales.index.freq = "MS"                  # "month start" frequency: essential for the models
y = np.log(sales["revenue"])             # we work on the logarithm (see 4.1.2)
train = y[:"2023-12"]                    # 96 months to build the models
test = y["2024-01":]                     # 24 months set aside: we do not touch them again until 4.3
print("training :", train.index[0].strftime("%Y-%m"), "to", train.index[-1].strftime("%Y-%m"), "-", len(train), "months")
print("set aside:", test.index[0].strftime("%Y-%m"), "to", test.index[-1].strftime("%Y-%m"), "-", len(test), "months")
print(sales.loc[:"2016-06", ["revenue", "orders", "promo", "covid"]])
```
<!--output-->
```text
training : 2016-01 to 2023-12 - 96 months
set aside: 2024-01 to 2025-12 - 24 months
            revenue  orders  promo  covid
month                                    
2016-01-01    620.0      14      0      0
2016-02-01    757.5      11      0      0
2016-03-01   1007.0      13      0      0
2016-04-01   1018.5      17      0      0
2016-05-01   1067.8      13      0      0
2016-06-01   1155.4      11      0      0
```

The split takes two lines (the series has been turned into logarithms, see 4.1.2):

```python
y = np.log(sales["revenue"])
train, test = y[:"2023-12"], y["2024-01":]     # 96 months to learn from, 24 set aside
```

Each row of the file `monthly_sales.csv` is a month: for example, the `revenue` of January 2016 is \$620. The columns `promo` and `covid` are **explanatory** variables that we will use in 4.2.

To measure how much the order matters, we computed the **correlation between one month and the next** (we will define it properly in 4.1.4) on the series, then on 1,000 random shuffles of the same series.

```python hide
def manual_acf(x, k):
    """Autocorrelation at lag k: correlation between the series and itself shifted by k steps."""
    d = np.asarray(x, float) - np.mean(x)
    return (d[:len(d) - k] * d[k:]).sum() / (d ** 2).sum()

rng = np.random.default_rng(1)
r_real = manual_acf(train.values, 1)
r_shuffled = [manual_acf(rng.permutation(train.values), 1) for _ in range(1000)]
print("month/next-month correlation, real series:", round(r_real, 3))
print("after random shuffling (1000 trials)     : mean", round(np.mean(r_shuffled), 3),
      "| standard deviation", round(np.std(r_shuffled), 3))
print("for comparison, 1/sqrt(96) =", round(1 / np.sqrt(96), 3))
```
<!--output-->
```text
month/next-month correlation, real series: 0.479
after random shuffling (1000 trials)     : mean -0.011 | standard deviation 0.104
for comparison, 1/sqrt(96) = 0.102
```

The real series has a correlation of about 0.48 between one month and the next; after shuffling, it falls to zero on average, with a spread of about 0.10, that is $1/\sqrt{96}$. This value is no accident: we will meet it again in 4.1.4 as the **confidence band** of the autocorrelation plot.

### 4.1.2 First reading: trend, season, noise, and why we take the logarithm

Here is the training series, first in dollars, then in logarithms:

```python hide
BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
plt.rcParams.update({"figure.dpi": 100, "savefig.dpi": 200, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e1e0d9", "grid.linewidth": 0.6, "axes.titlesize": 11,
                     "axes.titleweight": "regular", "legend.frameon": False, "font.size": 10})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.8))
revenue_train = sales["revenue"][:"2023-12"]
ax1.plot(revenue_train.index, revenue_train, color=BLUE, lw=1.6)
ax1.set_title("Monthly revenue ($)")
ax2.plot(train.index, train, color=BLUE, lw=1.6)
ax2.set_title("Logarithm of revenue")
for ax in (ax1, ax2):
    ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-30"), color=ORANGE, alpha=0.18, lw=0)
ax1.text(pd.Timestamp("2020-03-10"), 3150, "COVID", color=ORANGE, fontsize=9)
ax2.text(pd.Timestamp("2020-03-10"), 8.05, "COVID", color=ORANGE, fontsize=9)
plt.tight_layout()
plt.savefig("figures/ch04-series.png", bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Monthly revenue of the shop from 2016 to 2023: in dollars (left), the seasonal swings grow with the level; in logarithms (right), they stay roughly constant. The orange band marks March to June 2020.](figures/ch04-series.png)

We can read four things:

1. A **trend**: the series rises overall, from a little over \$1,000 per month in 2016 to nearly \$2,000 in 2023.
2. A **seasonality**: every year looks alike (a dip in January, a high plateau in summer, a peak in December).
3. An **accident**: the hole from March to June 2020.
4. Some **noise**: irregular deviations around the trend and the season.

Look at the left panel again: the higher the series climbs, the **wider** the seasonal swings (the gap between the highest and the lowest month of the year is about \$1,160 in 2017 and about \$1,970 in 2023). This is a **multiplicative** pattern: the season *multiplies* the level instead of being *added* to it. The right panel shows the remedy: in **logarithms**, a product becomes a sum ($\log(T\times S\times R)=\log T+\log S+\log R$), and the swings have a roughly constant amplitude. The numbers confirm it (amplitude within the year, in raw dollars and then in logarithms):

```python hide
g = pd.DataFrame({"year": revenue_train.index.year, "raw": revenue_train.values, "log": train.values})
amplitude = g.groupby("year").agg(mean_level=("raw", "mean"),
                                  raw_amplitude=("raw", lambda s: s.max() - s.min()),
                                  log_amplitude=("log", lambda s: s.max() - s.min())).round(2)
print(amplitude)
```
<!--output-->
```text
      mean_level  raw_amplitude  log_amplitude
year                                          
2016     1054.87         1415.4           1.19
2017     1153.82         1162.9           1.00
2018     1273.32         1264.3           1.03
2019     1402.31         1503.8           1.03
2020     1306.68         1571.7           1.02
2021     1737.24         1626.7           1.02
2022     1911.13         1739.5           0.91
2023     1906.96         1968.6           1.00
```

The raw amplitude goes from about \$1,160 (2017) to about \$1,970 (2023), following the growth of the mean level; the amplitude in logarithms, on the other hand, stays between 0.9 and 1.2 in every year. From now on, **we model the logarithm of revenue**.

> 💡 **Reading a change in logarithms.** If $\log y$ increases by $0.05$, then $y$ is multiplied by $e^{0.05}\approx1.051$: a rise of about 5%. For small changes, *difference of logarithms ≈ relative change*. That is why the coefficients of log models read like percentages.

### 4.1.3 Stationarity

To estimate anything from **a single trajectory** (the shop has only one history, and we cannot replay 2016), the process must follow rules that do not change over time. That is the meaning of stationarity.

> 📐 **Definition (weak stationarity).** A series $(Y_t)$ is **weakly (second-order) stationary** if
> 1. $\mathbb E[Y_t]=\mu$ does not depend on $t$;
> 2. $\operatorname{Var}(Y_t)=\sigma^2<\infty$ does not depend on $t$;
> 3. $\operatorname{Cov}(Y_t,Y_{t+k})=\gamma(k)$ depends only on the **lag** $k$, not on $t$.
>
> We call $\gamma(k)$ the **autocovariance** and $\rho(k)=\gamma(k)/\gamma(0)$ the **autocorrelation** at lag $k$. A *strictly* stationary series has all its joint distributions unchanged by a shift in time; if its variance is finite, it is weakly stationary. The converse is false in general (it is true for Gaussian series). We will use only the weak version.

Four simulated examples show what this looks like. Each has 200 points, and we compare the mean and variance of the **first half** with those of the **second** (figure below):

```python hide
rng = np.random.default_rng(4)
n = 200
white_noise = rng.normal(size=n)                          # Y_t = e_t
walk = np.cumsum(rng.normal(size=n))                      # Y_t = Y_{t-1} + e_t
ar1 = np.zeros(n)
for t in range(1, n):
    ar1[t] = 0.8 * ar1[t - 1] + rng.normal()              # Y_t = 0.8 Y_{t-1} + e_t
trend = 0.05 * np.arange(n) + rng.normal(size=n)          # Y_t = 0.05 t + e_t

examples = {"white noise": white_noise, "random walk": walk, "AR(1), phi = 0.8": ar1, "trend + noise": trend}
rows = []
for name, s in examples.items():
    rows.append({"series": name, "mean 1st half": s[:100].mean(), "mean 2nd half": s[100:].mean(),
                 "variance 1st half": s[:100].var(), "variance 2nd half": s[100:].var()})
print(pd.DataFrame(rows).round(2).to_string(index=False))

fig, axes = plt.subplots(2, 2, figsize=(11, 5.6), sharex=True)
colors = [BLUE, RED, AQUA, VIOLET]
for ax, (name, s), c in zip(axes.ravel(), examples.items(), colors):
    ax.plot(s, color=c, lw=1.3)
    ax.set_title(name)
plt.tight_layout()
plt.savefig("figures/ch04-stationarity.png", bbox_inches="tight")
```
<!--output-->
```text
          series  mean 1st half  mean 2nd half  variance 1st half  variance 2nd half
     white noise          -0.06           0.16               1.02               0.94
     random walk           7.73          16.69              52.92              26.63
AR(1), phi = 0.8          -0.58           0.20               3.19               2.34
   trend + noise           2.46           7.45               3.03               3.16
```

![Four simulated series: the white noise and the AR(1) fluctuate around a fixed level (stationary); the random walk wanders without coming back; the "trend + noise" series climbs (its mean changes over time).](figures/ch04-stationarity.png)

- The **white noise** (independent shocks) and the **AR(1)** (we will study it in 4.2) keep comparable means and variances from one half to the other: they are stationary.
- The **series with a trend** has a stable variance but a changing mean (about 2.5, then 7.5): it violates condition 1.
- The **random walk** has very different means and variances from one half to the other. Yet its expected value is constant (0 at every date): it is its variance that grows over time. It violates condition 2.

The random walk is the fundamental example of non-stationarity. Let us show rigorously that its variance explodes:

> 📐 **Proof: the variance of a random walk grows linearly.** Let $Y_t=Y_{t-1}+\varepsilon_t$ with $Y_0=0$ and independent $\varepsilon_t$ of variance $\sigma^2$. Substituting repeatedly, $Y_t=\varepsilon_1+\varepsilon_2+\dots+\varepsilon_t$: a sum of $t$ independent shocks. So $\operatorname{Var}(Y_t)=t\,\sigma^2$, which depends on $t$ and tends to infinity. The series never comes back to "settle down": every shock has a **permanent** effect. $\blacksquare$

A simulation of 5,000 random walks of 200 steps confirms it: the variance **across trajectories** is about 50 at time 50, 96 at time 100 and 194 at time 200, against theoretical values of 50, 100 and 200.

```python hide
trajectories = np.cumsum(np.random.default_rng(5).normal(size=(5000, 200)), axis=1)
for t in (50, 100, 200):
    print(f"t = {t:3d}: observed variance = {trajectories[:, t - 1].var():6.1f}   (theory: t x sigma^2 = {t})")
```
<!--output-->
```text
t =  50: observed variance =   50.3   (theory: t x sigma^2 = 50)
t = 100: observed variance =   96.4   (theory: t x sigma^2 = 100)
t = 200: observed variance =  194.0   (theory: t x sigma^2 = 200)
```

> ⚠️ **Two ways of being non-stationary, two treatments.** A series can have a **deterministic trend** (such as $Y_t=a+bt+u_t$ with $u_t$ stationary: we say "trend-stationary"), or a **stochastic trend** (such as the random walk: the shocks accumulate). The first case is treated by **removing the trend with a regression**; the second by **differencing** ($Z_t=Y_t-Y_{t-1}$). Applying the wrong remedy damages the series: we will show this in 4.1.6.

And what about our revenue series? It has a trend, a strong season and an accident: it is obviously **not stationary as it stands**. The question is *which kind* of non-stationarity it has, because that determines the treatment.

### 4.1.4 Autocorrelation: measuring memory

Back to the definition: $\rho(k)=\operatorname{Corr}(Y_t,Y_{t+k})$, the correlation between the series and itself shifted by $k$ steps. We estimate it from a sample $y_1,\dots,y_n$ by

$$r_k=\frac{\sum_{t=k+1}^{n}(y_t-\bar y)(y_{t-k}-\bar y)}{\sum_{t=1}^{n}(y_t-\bar y)^2}.$$

> 💡 **Worked by hand.** Six numbers: $10,\ 12,\ 11,\ 14,\ 13,\ 15$. Their mean is $\bar y=12.5$; the deviations are $-2.5,\ -0.5,\ -1.5,\ 1.5,\ 0.5,\ 2.5$. The denominator is $\sum(y_t-\bar y)^2=6.25+0.25+2.25+2.25+0.25+6.25=17.5$.
> **Lag 1**: multiply each deviation by the previous one: $(-0.5)(-2.5)=1.25$; $(-1.5)(-0.5)=0.75$; $(1.5)(-1.5)=-2.25$; $(0.5)(1.5)=0.75$; $(2.5)(0.5)=1.25$. The sum is $1.75$, so $r_1=1.75/17.5=0.10$.
> **Lag 2**: $(-1.5)(-2.5)=3.75$; $(1.5)(-0.5)=-0.75$; $(0.5)(-1.5)=-0.75$; $(2.5)(1.5)=3.75$. The sum is $6$, so $r_2=6/17.5\approx0.343$.

```python hide
x = np.array([10, 12, 11, 14, 13, 15])
print("r1 =", round(manual_acf(x, 1), 4), "  r2 =", round(manual_acf(x, 2), 4))
```
<!--output-->
```text
r1 = 0.1   r2 = 0.3429
```

A program gives exactly the values found by hand (0.1 and 0.3429). Note that the denominator is always the sum of the **$n$ terms** (even for large $k$), which guarantees that the estimated autocorrelations always form a "possible" sequence (positive semi-definite). On the training series, the `acf` function of `statsmodels` gives the following values (computing the formula above directly gives exactly the same numbers):

```python
from statsmodels.tsa.stattools import acf
print(acf(train, nlags=6).round(3))          # r_0 (always 1), r_1, ..., r_6
```
<!--output-->
```text
[1.    0.479 0.224 0.305 0.344 0.283 0.191]
```

```python hide
r_own = np.array([manual_acf(train.values, k) for k in range(7)])
r_sm = acf(train, nlags=6, fft=False)
print("by hand    :", r_own.round(3))
print("statsmodels:", r_sm.round(3))
print("identical  :", np.allclose(r_own, r_sm))
```
<!--output-->
```text
by hand    : [1.    0.479 0.224 0.305 0.344 0.283 0.191]
statsmodels: [1.    0.479 0.224 0.305 0.344 0.283 0.191]
identical  : True
```

#### Partial autocorrelation

The autocorrelation at lag 2 mixes two effects: the direct influence of $y_{t-2}$ on $y_t$, and the **indirect** influence passing through $y_{t-1}$ (which itself depends on $y_{t-2}$). The **partial autocorrelation** at lag $k$, written $\varphi_{kk}$, isolates the direct effect: it is the **coefficient of $y_{t-k}$ in the regression of $y_t$ on $y_{t-1},\dots,y_{t-k}$**. We can therefore compute it with the least squares of chapter 1: that is what we did, and we get exactly the values of `statsmodels` (0.507, 0.004 and 0.281 at lags 1, 2 and 3).

```python hide
def manual_pacf(x, k):
    x = np.asarray(x, float)
    n = len(x)
    target = x[k:]
    predictors = np.column_stack([np.ones(n - k)] + [x[k - j:n - j] for j in range(1, k + 1)])
    coef = np.linalg.lstsq(predictors, target, rcond=None)[0]
    return coef[-1]                                   # coefficient of y_{t-k}

p_sm = pacf(train, nlags=3, method="ols")
print("pacf by hand    :", np.round([manual_pacf(train.values, k) for k in (1, 2, 3)], 4))
print("pacf statsmodels:", p_sm[1:].round(4))
```
<!--output-->
```text
pacf by hand    : [0.5074 0.0042 0.2814]
pacf statsmodels: [0.5074 0.0042 0.2814]
```

So the partial autocorrelation is nothing but a regression, which paves the way for the autoregressive models of section 4.2.

#### Confidence bands

On an autocorrelation plot, we draw a band around zero. Where does it come from? For a **white noise** (no memory), the $r_k$ are approximately Gaussian, centered, with variance $1/n$ (this is the central limit theorem of volume I, section 2.4, applied to a sum of products). Hence the 95% band $\pm1.96/\sqrt n$. A simulation of 2,000 white noises of 96 points confirms that the false alarm rate is indeed about 5% (4.6% observed, for a band of $\pm0.20$).

```python hide
rng = np.random.default_rng(2)
n = 96
alarms = np.mean([abs(manual_acf(rng.normal(size=n), 1)) > 1.96 / np.sqrt(n) for _ in range(2000)])
print("band:", round(1.96 / np.sqrt(n), 3), "| share of white noises with |r1| outside the band:", round(alarms, 3))
```
<!--output-->
```text
band: 0.2 | share of white noises with |r1| outside the band: 0.046
```

> ⚠️ **One bar sticking out is not a disaster.** At the 95% level, over 20 lags, **one** bar on average leaves the band even for pure noise. What matters is bars **well** outside the band, or a repeated structure (every 12 months, for example).

Here are the autocorrelation and partial autocorrelation of our training series (in logarithms), over 24 lags:

```python hide
def plot_acf(ax, values, n, title, color=BLUE):
    k = np.arange(len(values))
    ax.vlines(k, 0, values, color=color, lw=2)
    ax.plot(k, values, "o", color=color, ms=3.5)
    ax.axhline(0, color="#898781", lw=0.8)
    b = 1.96 / np.sqrt(n)
    ax.axhspan(-b, b, color=color, alpha=0.10, lw=0)
    ax.set_title(title)
    ax.set_xlabel("lag (months)")
    ax.set_ylim(-1, 1)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.6))
plot_acf(ax1, acf(train, nlags=24, fft=False), len(train), "Autocorrelation of log(revenue)")
plot_acf(ax2, pacf(train, nlags=24, method="ols"), len(train), "Partial autocorrelation of log(revenue)", ORANGE)
plt.tight_layout()
plt.savefig("figures/ch04-acf-series.png", bbox_inches="tight")
```

![Autocorrelation (left) and partial autocorrelation (right) of the logarithm of revenue over the 96 training months; the shaded area is the 95% confidence band of a white noise.](figures/ch04-acf-series.png)

The autocorrelation remains significant at many lags (the series has a long memory, due to the trend and the season), with bumps at multiples of 12: the signature of yearly seasonality.

### 4.1.5 White noise and the Ljung-Box test

A **white noise** is a sequence of independent, centered variables with the same variance: the most boring series possible, **with no memory**. It plays a central role, because it is what should be **left over** once a model has explained everything: if the residuals of a model do not look like white noise, there is still information to exploit.

To test this globally (rather than lag by lag), we use the **Ljung-Box** statistic:

$$Q(h)=n(n+2)\sum_{k=1}^{h}\frac{r_k^2}{n-k}.$$

Under the "white noise" hypothesis, $Q(h)$ approximately follows a chi-squared distribution with $h$ degrees of freedom (volume I, section 3.4.6). A large value of $Q$ means that at least one autocorrelation is too strong to be due to chance. Let us apply it to a real simulated white noise and to our series (`statsmodels` finds exactly the value of our own calculation).

```python hide
def ljung_box(x, h):
    x = np.asarray(x, float)
    n = len(x)
    r = np.array([manual_acf(x, k) for k in range(1, h + 1)])
    Q = n * (n + 2) * np.sum(r ** 2 / (n - np.arange(1, h + 1)))
    return Q, 1 - stats.chi2.cdf(Q, h)

w = np.random.default_rng(6).normal(size=96)
for name, s in [("simulated white noise", w), ("log(revenue), training", train.values)]:
    Q, p = ljung_box(s, 10)
    print(f"{name:26s} Q(10) = {Q:7.2f}   p-value = {p:.2e}")
sm_lb = acorr_ljungbox(train, lags=[10])
print("statsmodels (log revenue)  Q(10) =", round(float(sm_lb['lb_stat'].iloc[0]), 2))
```
<!--output-->
```text
simulated white noise      Q(10) =    9.52   p-value = 4.84e-01
log(revenue), training     Q(10) =   84.00   p-value = 8.20e-14
statsmodels (log revenue)  Q(10) = 84.0
```

For the training series, `statsmodels` gives:

```python
from statsmodels.stats.diagnostic import acorr_ljungbox
print(acorr_ljungbox(train, lags=[10]))      # statistic Q(10) and p-value
```
<!--output-->
```text
      lb_stat     lb_pvalue
10  84.003207  8.205675e-14
```

For the simulated white noise ($Q(10)=9.52$, p-value $0.48$), the p-value is large: we do not reject the "no memory" hypothesis. For our series ($Q(10)=84.0$), it is practically zero: the series has memory, as the eye could already see.

> ⚠️ **When testing the residuals of a model.** If we apply Ljung-Box to the residuals of a model that has estimated $m$ parameters of AR or MA type, we must reduce the degrees of freedom to $h-m$. We will do this in 4.2.

### 4.1.6 Making a series stationary: differencing, and testing

Let us return to the distinction made in 4.1.3. For a **random walk**, we take **differences**: $\nabla Y_t=Y_t-Y_{t-1}=\varepsilon_t$ is a white noise. For a series with a **season** of period $s=12$, we can use the **seasonal difference** $\nabla_{12}Y_t=Y_t-Y_{t-12}$ (compare each month with the same month last year). For our series in logarithms, this has a nice interpretation:

- $\nabla\log y_t=\log y_t-\log y_{t-1}\approx$ the **monthly growth rate**;
- $\nabla_{12}\log y_t\approx$ the **year-on-year growth rate**, the "+x% compared with the same month last year" of company reports.

How do we decide whether a series needs differencing? We use **unit root tests**. The most famous is the **Dickey-Fuller test**. Its idea: in the model $Y_t=\rho Y_{t-1}+\varepsilon_t$, the series is a random walk if $\rho=1$ (a unit root) and stationary if $|\rho|<1$. Subtracting $Y_{t-1}$ from both sides, and adding a constant $\alpha$ (the mean of the series need not be zero), we get the regression

$$\nabla Y_t=\alpha+\gamma\,Y_{t-1}+e_t,\qquad \gamma=\rho-1,$$

and we test $H_0:\gamma=0$ (unit root) against $\gamma<0$ (stationary), with the usual t statistic of $\hat\gamma$.

> ⚠️ **The pitfall: this statistic does NOT follow Student's t distribution.** Under $H_0$, the series is not stationary, and the theorems of volume I (on which Student and the normal distribution rest) no longer apply. The distribution of the statistic is **different**, and can be simulated. Let us do it: 5,000 random walks of 100 steps, the Dickey-Fuller statistic of each, and its quantiles.

```python hide
def df_stat(s):
    """t statistic of gamma in: diff(Y_t) = alpha + gamma * Y_{t-1} + e_t."""
    s = np.asarray(s, float)
    d = np.diff(s)
    X = np.column_stack([np.ones(len(d)), s[:-1]])
    b = np.linalg.lstsq(X, d, rcond=None)[0]
    e = d - X @ b
    s2 = e @ e / (len(d) - 2)
    cov = s2 * np.linalg.inv(X.T @ X)
    return b[1] / np.sqrt(cov[1, 1])

rng = np.random.default_rng(7)
stats_sim = np.array([df_stat(np.cumsum(rng.normal(size=100))) for _ in range(5000)])
q = [1, 5, 10]
print("1%, 5%, 10% quantiles of the simulated Dickey-Fuller distribution:", np.percentile(stats_sim, q).round(2))
print("quantiles of the normal distribution                             :", stats.norm.ppf([0.01, 0.05, 0.10]).round(2))
print("share of random walks 'rejected' with the normal threshold -1.645:", round(np.mean(stats_sim < -1.645), 3))

fig, ax = plt.subplots(figsize=(7, 3.4))
ax.hist(stats_sim, bins=60, density=True, color=BLUE, alpha=0.75, label="Dickey-Fuller statistic (simulated)")
xs = np.linspace(-5, 3, 300)
ax.plot(xs, stats.norm.pdf(xs), color=ORANGE, lw=2, label="normal distribution")
ax.axvline(np.percentile(stats_sim, 5), color=RED, ls="--", lw=1.2)
ax.text(np.percentile(stats_sim, 5) - 0.1, 0.40, "5% threshold", color=RED, ha="right", fontsize=9)
ax.set_xlabel("value of the statistic")
ax.legend(loc="upper right")
plt.tight_layout()
plt.savefig("figures/ch04-dickey-fuller.png", bbox_inches="tight")
```
<!--output-->
```text
1%, 5%, 10% quantiles of the simulated Dickey-Fuller distribution: [-3.52 -2.92 -2.56]
quantiles of the normal distribution                             : [-2.33 -1.64 -1.28]
share of random walks 'rejected' with the normal threshold -1.645: 0.468
```

![Simulated distribution of the Dickey-Fuller statistic under the unit root hypothesis (blue histogram), shifted to the left of the normal distribution (orange). The 5% threshold lies near −2.9, not −1.64.](figures/ch04-dickey-fuller.png)

The 1%, 5% and 10% thresholds are about $-3.5$, $-2.9$ and $-2.6$ (against $-2.33$, $-1.64$ and $-1.28$ for the normal distribution). The 5% threshold is therefore about $-2.9$ (not $-1.645$). Using the normal threshold by mistake would "reject" the unit root for nearly one random walk in two: a worthless test. Software uses the correct tables, obtained by simulation as we did here (Dickey and Fuller, 1979).

The **augmented** Dickey-Fuller test (ADF) adds lagged differences $\nabla Y_{t-1},\nabla Y_{t-2},\dots$ to the regression to absorb the autocorrelation. The **KPSS** test reverses the roles: its null hypothesis is that the series is **stationary** (around a level or a trend). The two tests complement each other:

| ADF | KPSS | Reading |
|---|---|---|
| rejects the unit root | does not reject stationarity | **stationary** (around the trend, if any) |
| does not reject | rejects | **unit root**: take differences |
| both reject / neither rejects | | **ambiguous verdict**: the data do not settle it |

Let us apply both to our training series, with and without a deterministic trend:

```python hide-code
def run_tests(s, regression, name):
    a = adfuller(s, regression=regression, autolag="AIC")
    k = kpss(s, regression=regression, nlags="auto")
    return {"series": name, "ADF stat": a[0], "ADF p": a[1], "lags": a[2], "5% threshold": a[4]["5%"],
            "KPSS stat": k[0], "KPSS p": k[1]}

rows = [run_tests(train, "ct", "log(revenue), with trend"),
        run_tests(train, "c", "log(revenue), level only"),
        run_tests(train.diff().dropna(), "c", "first difference"),
        run_tests(train.diff(12).dropna(), "c", "seasonal difference (12)"),
        run_tests(train.diff().diff(12).dropna(), "c", "differences 1 and 12")]
tab = pd.DataFrame(rows).set_index("series")
print(tab.round(3).to_string())
```
<!--output-->
```text
                          ADF stat  ADF p  lags  5% threshold  KPSS stat  KPSS p
series                                                                          
log(revenue), with trend    -3.228  0.079    12        -3.465      0.042    0.10
log(revenue), level only    -1.064  0.729    12        -2.897      1.561    0.01
first difference            -3.617  0.005    12        -2.897      0.185    0.10
seasonal difference (12)    -2.418  0.137    12        -2.903      0.057    0.10
differences 1 and 12        -4.436  0.000    11        -2.903      0.023    0.10
```

> ⚠️ **An honest reading of this table.** The KPSS p-value is truncated at 0.10 (the edge of the table) or at 0.01, hence the "round" values.
> - **With a trend**: ADF gets a p-value of about 0.08, **above 5%**, so it does not reject the unit root; but KPSS, for its part, **does not reject** stationarity around a trend **either**. This is the ambiguous case in the third row of the reading table. With only 96 observations, a COVID episode in the middle and a strong season (ADF needed 12 lags to absorb it), the test has **little power**: it cannot decide.
> - **Without a trend**: both tests agree that the series is not stationary around a constant level (which is obvious: it climbs).
> - **After differencing**: with the first difference, or with both differences (1 and 12), the two tests agree on stationarity. The seasonal difference alone, however, leaves an ambiguous verdict (ADF has a p-value of about 0.14: it does not reject the unit root).
>
> **Conclusion**: the data are compatible with **two** descriptions, "stochastic trend" (we must take differences) and "deterministic trend" (we must model the trend and the season). Rather than forcing a verdict, we will keep **both** candidates in 4.2 and settle the matter in 4.3 with what really counts: the quality of the forecasts.

#### The danger of over-differencing

What happens if we difference a series that did not need it? Take a pure white noise, already stationary, and difference it: $\nabla\varepsilon_t=\varepsilon_t-\varepsilon_{t-1}$.

> 📐 **Calculation.** $\operatorname{Var}(\nabla\varepsilon_t)=2\sigma^2$ and $\operatorname{Cov}(\nabla\varepsilon_t,\nabla\varepsilon_{t-1})=\operatorname{Cov}(\varepsilon_t-\varepsilon_{t-1},\varepsilon_{t-1}-\varepsilon_{t-2})=-\sigma^2$. So the lag-1 autocorrelation of the differenced series is $-\sigma^2/(2\sigma^2)=-0.5$: we have **manufactured** an artificial memory (an "MA(1) with $\theta=-1$", which we will study in 4.2).

```python hide
w = np.random.default_rng(9).normal(size=2000)
print("lag-1 autocorrelation of diff(white noise):", round(manual_acf(np.diff(w), 1), 3), "   theory: -0.5")
print("autocorrelations of the first difference of log(revenue) (lags 1 to 13):")
print(acf(train.diff().dropna(), nlags=13)[1:].round(2))
```
<!--output-->
```text
lag-1 autocorrelation of diff(white noise): -0.522    theory: -0.5
autocorrelations of the first difference of log(revenue) (lags 1 to 13):
[-0.24 -0.31  0.02  0.1   0.04 -0.18  0.04  0.11  0.07 -0.29 -0.25  0.75
 -0.19]
```

A simulation of 2,000 points confirms it (observed autocorrelation of $-0.52$ against a theoretical $-0.5$), and the first difference of our log series also shows negative autocorrelation at the first lags ($-0.24$, then $-0.31$). So the signs of over-differencing are a **strongly negative** lag-1 autocorrelation (around $-0.5$) and a model whose MA coefficient is close to $-1$. Let us keep this in mind.

### 4.1.7 Decomposing: trend, season, remainder

**Decomposition** separates the series into three components. On the logarithm (hence **multiplicative** on the original series):

$$\log y_t=T_t+S_t+R_t \quad\Longleftrightarrow\quad y_t=e^{T_t}\times e^{S_t}\times e^{R_t}.$$

The **classical** method works in three steps:
1. **Trend** $T_t$: a **centered** 12-month moving average, which "erases" the season since it contains one copy of each month. For an even period, we use the $2\times12$ moving average (weights $1/24$ at the two ends, $1/12$ for the 11 months in the middle) in order to stay centered on a month.
2. **Season** $S_t$: remove the trend, then **average by calendar month** (all the Januaries, all the Februaries…), and recenter so that the sum over the year is zero.
3. **Remainder** $R_t=\log y_t-T_t-S_t$.

```python hide
def manual_decomposition(s, m=12):
    weights = np.r_[0.5, np.ones(m - 1), 0.5] / m                    # 2 x 12 moving average
    trend = pd.Series(np.convolve(s.values, weights, mode="valid"), index=s.index[m // 2: -(m // 2)])
    detrended = s - trend
    season = detrended.groupby(detrended.index.month).mean()
    season = season - season.mean()
    return trend, season

trend_m, season_m = manual_decomposition(train)
dec = seasonal_decompose(train, model="additive", period=12)
print("trend identical to statsmodels :", np.allclose(dec.trend.dropna(), trend_m.reindex(dec.trend.dropna().index)))
season_sm = dec.seasonal.groupby(dec.seasonal.index.month).first()
print("season identical to statsmodels:", np.allclose(season_sm.values, season_m.values))
```
<!--output-->
```text
trend identical to statsmodels : True
season identical to statsmodels: True
```

(Coding these three steps by hand gives exactly the result of the `seasonal_decompose` function of `statsmodels`.) The classical method has two flaws: it loses 6 months at each end (the centered moving average is not defined there), and it is **sensitive to accidents**: the COVID episode of 2020 contaminates both the trend and, through the monthly averages, the season. The **STL** method (*Seasonal-Trend decomposition using LOESS*) fixes both: it estimates trend and season with local regressions, and its option `robust=True` **reduces the weight of outliers** so that the accident does not damage the components.

```python
from statsmodels.tsa.seasonal import STL
stl = STL(train, period=12, robust=True).fit()      # components: stl.trend, stl.seasonal, stl.resid
```

```python hide
stl = STL(train, period=12, robust=True).fit()
fig, axes = plt.subplots(4, 1, figsize=(10, 7.6), sharex=True)
for ax, (name, comp, c) in zip(axes, [("log(revenue)", train, BLUE), ("trend", stl.trend, VIOLET),
                                        ("season", stl.seasonal, AQUA), ("remainder", stl.resid, ORANGE)]):
    ax.plot(comp.index, comp, color=c, lw=1.5)
    ax.set_ylabel(name)
axes[3].axhline(0, color="#898781", lw=0.8)
axes[3].axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-30"), color=ORANGE, alpha=0.18, lw=0)
plt.tight_layout()
plt.savefig("figures/ch04-decomposition.png", bbox_inches="tight")

indices = (np.exp(stl.seasonal[:12]) * 100).round(0)
indices.index = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
print("seasonal indices (100 = average month):")
print(indices.astype(int).to_string())
print()
print("the 5 largest negative residuals:")
print(stl.resid.nsmallest(5).round(2).to_string())
print("standard deviation of the remainder: all months =", round(stl.resid.std(), 3),
      "| excluding March-June 2020 =", round(stl.resid.drop(stl.resid["2020-03":"2020-06"].index).std(), 3))
```
<!--output-->
```text
seasonal indices (100 = average month):
Jan     65
Feb     80
Mar    104
Apr    106
May    109
Jun    119
Jul    119
Aug    113
Sep     84
Oct     77
Nov    100
Dec    160

the 5 largest negative residuals:
month
2020-06-01   -0.71
2020-05-01   -0.68
2020-04-01   -0.59
2020-03-01   -0.48
2023-05-01   -0.29
standard deviation of the remainder: all months = 0.146 | excluding March-June 2020 = 0.077
```

![Robust STL decomposition of the logarithm of revenue (96 months): series, trend, season, remainder. The remainder is small everywhere, except during COVID (orange band).](figures/ch04-decomposition.png)

The decomposition tells the story of the shop: the **trend** climbs steadily, then seems to slow down from 2021 onward (STL is a smoother: the end of its trend is less reliable, and we will see in 4.3 whether this slowdown is real); the **season** has a stable profile from one year to the next; the **residuals** are small, except for the four months from March to June 2020, which stand out as the four largest negative residuals. The **seasonal indices** read directly: December is about 60% above the average month, January and February about 20 to 35% below.

> 💡 **What is decomposition good for?** (1) To **understand**: "how much of the rise is real growth, and how much is the season?". (2) To produce **seasonally adjusted** figures: divide by the seasonal index to compare February with December. (3) To **spot accidents**, here COVID, which we will have to handle explicitly in the models.

> 📒 **Practice.** Workbook, chapter 4: exercises 4.1, 4.2, 4.5 and 4.9.

> ✅ **Key takeaways.**
> - The observations of a time series are **dependent**; the order is part of the data. Set aside the end of the series **before** choosing a model.
> - **Weak stationarity**: constant mean and variance, and an autocovariance that depends only on the lag. The random walk is not stationary ($\operatorname{Var}=t\sigma^2$).
> - The **autocorrelation** measures memory; the **partial autocorrelation** is a regression coefficient that isolates the direct effect. Confidence band: $\pm1.96/\sqrt n$.
> - **Ljung-Box** tests the absence of autocorrelation globally; a good model leaves "white noise" residuals.
> - **Differencing** removes a stochastic trend; **over-differencing** creates an artificial autocorrelation of $-0.5$. The Dickey-Fuller statistic is **not** normally distributed: its 5% threshold is about $-2.9$.
> - Unit root tests (ADF, KPSS) have **little power** on short series: when they do not settle the question, keep both working hypotheses and let the forecasts decide.
> - We **decompose** (robust STL) into trend, season and remainder; the logarithm turns a multiplicative pattern into an additive one.
