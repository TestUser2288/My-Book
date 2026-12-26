# Chapter 4: Time Series

> "Yesterday explains a little of today.
> Time series are the art of measuring *how much*."

So far, we have almost always assumed that our observations were **independent**: 400 orders drawn at random, 2,000 customers who never talk to each other. That assumption gave volume I all its power (the law of large numbers, the central limit theorem, confidence intervals), and the regressions of chapters 1 and 2 theirs.

It collapses as soon as we observe **the same thing over time**. The shop's revenue in March depends on February's: a good year pulls every month up, December is always the holiday month, and a shock like the one in 2020 lasts for months. The observations are **dependent**, and that dependence is both the **trap** (the formulas of volume I become wrong) and the **resource** (the past lets us forecast the future).

This chapter teaches you to read, model and forecast a time series, with a single series as its guiding thread: **ten years of the shop's monthly revenue** (January 2016 to December 2025).

## The path through this chapter

- **4.1 Stationarity, autocorrelation, decomposition**: what does it mean to "have a structure that is stable over time"? How do we measure the memory of a series (the autocorrelation function)? How do we separate trend, seasonality and noise?
- **4.2 ARIMA and seasonal models**: the AR and MA building blocks, the Box-Jenkins method, adding explanatory variables (promotions, COVID), checking the residuals.
- **4.3 Forecasting and evaluation**: forecasting, quantifying uncertainty, comparing models honestly (time-based splits, error measures, rolling-origin validation), and a first revelation about how the data were made.
- ➕ **Going further**: multivariate VAR models, cointegration and GARCH (4.4); state space models and the Kalman filter (4.5); Prophet and modern forecasting libraries (4.6).
- **Chapter summary**. The four guided applications and thirteen solved exercises of this chapter are in the **workbook** (look for the 📒 box at the end of a section).

> 💡 **How to work with this chapter.** The guiding thread is a **forecasting contest**: several models forecast the last 24 months of the series, which we will have set aside **from the very start**, before even looking at the data. You will see that the model that looks best on paper is not always the one that wins, and why. The book shows code only when it helps understanding (a few `statsmodels` calls); the simulations and figures are produced by hidden code, but every number quoted is reproducible, and the full applications are in the workbook, where you can type the code yourself, change the parameters and see what breaks.

> 📦 **The data.** The file `data/monthly_sales.csv` contains 120 months: `month`, `revenue` (in \$), `orders` (the number of orders), `promo` (1 if there was a promotion during the month) and `covid` (1 from March to June 2020, four months of partial closure). As in the previous chapter, these data are **simulated** with fixed seeds: we therefore know the truth, and we will reveal it at the end of section 4.3, to see whether the methods found it. Sections 4.4 and 4.5 also use separately simulated series, announced each time.

> 🧭 **Prerequisites.** Volume I (section 2.4 on the law of large numbers, section 3.3 on confidence intervals, section 3.5 on p-values, section 1.1 on eigenvalues) and chapter 1 of this volume (linear regression and its diagnostics, section 1.3). Deep down, ARIMA models are regressions whose explanatory variables are the past of the series itself.


## 4.1 Stationarity, autocorrelation, decomposition

> 💡 **Intuition.** A statistician looking at a time series asks three questions, in this order. **(1)** "Does this series follow rules that are stable over time?" (**stationarity**). **(2)** "How much memory does it have? Does today look like yesterday, or like a year ago?" (**autocorrelation**). **(3)** "How much of what I see is a trend, a season, or noise?" (**decomposition**). The models of the next sections are nothing more than numerical answers to these three questions.

### 4.1.1 Why order matters: the shuffle test

Take 100 orders drawn at random: you can shuffle them, and the histogram stays the same, and so does the mean. Now take the 96 monthly revenue figures from 2016 to 2023: if you shuffle them, **you destroy information**. A December no longer sits next to a January, the trend is gone, and so is the memory. This is the fundamental difference between a sample and a **time series**: the order is part of the data.

One rule of hygiene before we go any further. At the end of the chapter, we want to judge forecasts honestly. We must therefore **set aside, right now,** the last 24 months (2024 and 2025) and not look at them again until we have chosen our models. Everything we do in sections 4.1 and 4.2 (plots, tests, choice of a model) will use **only the first 96 months**. An analyst who chooses a model after seeing the future is not forecasting anything: they are describing the past.


The split takes two lines (the series has been turned into logarithms, see 4.1.2):

```python
y = np.log(sales["revenue"])
train, test = y[:"2023-12"], y["2024-01":]     # 96 months to learn from, 24 set aside
```

Each row of the file `monthly_sales.csv` is a month: for example, the `revenue` of January 2016 is \$620. The columns `promo` and `covid` are **explanatory** variables that we will use in 4.2.

To measure how much the order matters, we computed the **correlation between one month and the next** (we will define it properly in 4.1.4) on the series, then on 1,000 random shuffles of the same series.


The real series has a correlation of about 0.48 between one month and the next; after shuffling, it falls to zero on average, with a spread of about 0.10, that is $1/\sqrt{96}$. This value is no accident: we will meet it again in 4.1.4 as the **confidence band** of the autocorrelation plot.

### 4.1.2 First reading: trend, season, noise, and why we take the logarithm

Here is the training series, first in dollars, then in logarithms:


![Monthly revenue of the shop from 2016 to 2023: in dollars (left), the seasonal swings grow with the level; in logarithms (right), they stay roughly constant. The orange band marks March to June 2020.](figures/ch04-series.png)

We can read four things:

1. A **trend**: the series rises overall, from a little over \$1,000 per month in 2016 to nearly \$2,000 in 2023.
2. A **seasonality**: every year looks alike (a dip in January, a high plateau in summer, a peak in December).
3. An **accident**: the hole from March to June 2020.
4. Some **noise**: irregular deviations around the trend and the season.

Look at the left panel again: the higher the series climbs, the **wider** the seasonal swings (the gap between the highest and the lowest month of the year is about \$1,160 in 2017 and about \$1,970 in 2023). This is a **multiplicative** pattern: the season *multiplies* the level instead of being *added* to it. The right panel shows the remedy: in **logarithms**, a product becomes a sum ($\log(T\times S\times R)=\log T+\log S+\log R$), and the swings have a roughly constant amplitude. The numbers confirm it (amplitude within the year, in raw dollars and then in logarithms):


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


![Four simulated series: the white noise and the AR(1) fluctuate around a fixed level (stationary); the random walk wanders without coming back; the "trend + noise" series climbs (its mean changes over time).](figures/ch04-stationarity.png)

- The **white noise** (independent shocks) and the **AR(1)** (we will study it in 4.2) keep comparable means and variances from one half to the other: they are stationary.
- The **series with a trend** has a stable variance but a changing mean (about 2.5, then 7.5): it violates condition 1.
- The **random walk** has very different means and variances from one half to the other. Yet its expected value is constant (0 at every date): it is its variance that grows over time. It violates condition 2.

The random walk is the fundamental example of non-stationarity. Let us show rigorously that its variance explodes:

> 📐 **Proof: the variance of a random walk grows linearly.** Let $Y_t=Y_{t-1}+\varepsilon_t$ with $Y_0=0$ and independent $\varepsilon_t$ of variance $\sigma^2$. Substituting repeatedly, $Y_t=\varepsilon_1+\varepsilon_2+\dots+\varepsilon_t$: a sum of $t$ independent shocks. So $\operatorname{Var}(Y_t)=t\,\sigma^2$, which depends on $t$ and tends to infinity. The series never comes back to "settle down": every shock has a **permanent** effect. $\blacksquare$

A simulation of 5,000 random walks of 200 steps confirms it: the variance **across trajectories** is about 50 at time 50, 96 at time 100 and 194 at time 200, against theoretical values of 50, 100 and 200.


> ⚠️ **Two ways of being non-stationary, two treatments.** A series can have a **deterministic trend** (such as $Y_t=a+bt+u_t$ with $u_t$ stationary: we say "trend-stationary"), or a **stochastic trend** (such as the random walk: the shocks accumulate). The first case is treated by **removing the trend with a regression**; the second by **differencing** ($Z_t=Y_t-Y_{t-1}$). Applying the wrong remedy damages the series: we will show this in 4.1.6.

And what about our revenue series? It has a trend, a strong season and an accident: it is obviously **not stationary as it stands**. The question is *which kind* of non-stationarity it has, because that determines the treatment.

### 4.1.4 Autocorrelation: measuring memory

Back to the definition: $\rho(k)=\operatorname{Corr}(Y_t,Y_{t+k})$, the correlation between the series and itself shifted by $k$ steps. We estimate it from a sample $y_1,\dots,y_n$ by

$$r_k=\frac{\sum_{t=k+1}^{n}(y_t-\bar y)(y_{t-k}-\bar y)}{\sum_{t=1}^{n}(y_t-\bar y)^2}.$$

> 💡 **Worked by hand.** Six numbers: $10,\ 12,\ 11,\ 14,\ 13,\ 15$. Their mean is $\bar y=12.5$; the deviations are $-2.5,\ -0.5,\ -1.5,\ 1.5,\ 0.5,\ 2.5$. The denominator is $\sum(y_t-\bar y)^2=6.25+0.25+2.25+2.25+0.25+6.25=17.5$.
> **Lag 1**: multiply each deviation by the previous one: $(-0.5)(-2.5)=1.25$; $(-1.5)(-0.5)=0.75$; $(1.5)(-1.5)=-2.25$; $(0.5)(1.5)=0.75$; $(2.5)(0.5)=1.25$. The sum is $1.75$, so $r_1=1.75/17.5=0.10$.
> **Lag 2**: $(-1.5)(-2.5)=3.75$; $(1.5)(-0.5)=-0.75$; $(0.5)(-1.5)=-0.75$; $(2.5)(1.5)=3.75$. The sum is $6$, so $r_2=6/17.5\approx0.343$.


A program gives exactly the values found by hand (0.1 and 0.3429). Note that the denominator is always the sum of the **$n$ terms** (even for large $k$), which guarantees that the estimated autocorrelations always form a "possible" sequence (positive semi-definite). On the training series, the `acf` function of `statsmodels` gives the following values (computing the formula above directly gives exactly the same numbers):

```python
from statsmodels.tsa.stattools import acf
print(acf(train, nlags=6).round(3))          # r_0 (always 1), r_1, ..., r_6
```
<!--output-->
```text
[1.    0.479 0.224 0.305 0.344 0.283 0.191]
```


#### Partial autocorrelation

The autocorrelation at lag 2 mixes two effects: the direct influence of $y_{t-2}$ on $y_t$, and the **indirect** influence passing through $y_{t-1}$ (which itself depends on $y_{t-2}$). The **partial autocorrelation** at lag $k$, written $\varphi_{kk}$, isolates the direct effect: it is the **coefficient of $y_{t-k}$ in the regression of $y_t$ on $y_{t-1},\dots,y_{t-k}$**. We can therefore compute it with the least squares of chapter 1: that is what we did, and we get exactly the values of `statsmodels` (0.507, 0.004 and 0.281 at lags 1, 2 and 3).


So the partial autocorrelation is nothing but a regression, which paves the way for the autoregressive models of section 4.2.

#### Confidence bands

On an autocorrelation plot, we draw a band around zero. Where does it come from? For a **white noise** (no memory), the $r_k$ are approximately Gaussian, centered, with variance $1/n$ (this is the central limit theorem of volume I, section 2.4, applied to a sum of products). Hence the 95% band $\pm1.96/\sqrt n$. A simulation of 2,000 white noises of 96 points confirms that the false alarm rate is indeed about 5% (4.6% observed, for a band of $\pm0.20$).


> ⚠️ **One bar sticking out is not a disaster.** At the 95% level, over 20 lags, **one** bar on average leaves the band even for pure noise. What matters is bars **well** outside the band, or a repeated structure (every 12 months, for example).

Here are the autocorrelation and partial autocorrelation of our training series (in logarithms), over 24 lags:


![Autocorrelation (left) and partial autocorrelation (right) of the logarithm of revenue over the 96 training months; the shaded area is the 95% confidence band of a white noise.](figures/ch04-acf-series.png)

The autocorrelation remains significant at many lags (the series has a long memory, due to the trend and the season), with bumps at multiples of 12: the signature of yearly seasonality.

### 4.1.5 White noise and the Ljung-Box test

A **white noise** is a sequence of independent, centered variables with the same variance: the most boring series possible, **with no memory**. It plays a central role, because it is what should be **left over** once a model has explained everything: if the residuals of a model do not look like white noise, there is still information to exploit.

To test this globally (rather than lag by lag), we use the **Ljung-Box** statistic:

$$Q(h)=n(n+2)\sum_{k=1}^{h}\frac{r_k^2}{n-k}.$$

Under the "white noise" hypothesis, $Q(h)$ approximately follows a chi-squared distribution with $h$ degrees of freedom (volume I, section 3.4.6). A large value of $Q$ means that at least one autocorrelation is too strong to be due to chance. Let us apply it to a real simulated white noise and to our series (`statsmodels` finds exactly the value of our own calculation).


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


![Simulated distribution of the Dickey-Fuller statistic under the unit root hypothesis (blue histogram), shifted to the left of the normal distribution (orange). The 5% threshold lies near −2.9, not −1.64.](figures/ch04-dickey-fuller.png)

The 1%, 5% and 10% thresholds are about $-3.5$, $-2.9$ and $-2.6$ (against $-2.33$, $-1.64$ and $-1.28$ for the normal distribution). The 5% threshold is therefore about $-2.9$ (not $-1.645$). Using the normal threshold by mistake would "reject" the unit root for nearly one random walk in two: a worthless test. Software uses the correct tables, obtained by simulation as we did here (Dickey and Fuller, 1979).

The **augmented** Dickey-Fuller test (ADF) adds lagged differences $\nabla Y_{t-1},\nabla Y_{t-2},\dots$ to the regression to absorb the autocorrelation. The **KPSS** test reverses the roles: its null hypothesis is that the series is **stationary** (around a level or a trend). The two tests complement each other:

| ADF | KPSS | Reading |
|---|---|---|
| rejects the unit root | does not reject stationarity | **stationary** (around the trend, if any) |
| does not reject | rejects | **unit root**: take differences |
| both reject / neither rejects | | **ambiguous verdict**: the data do not settle it |

Let us apply both to our training series, with and without a deterministic trend:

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


A simulation of 2,000 points confirms it (observed autocorrelation of $-0.52$ against a theoretical $-0.5$), and the first difference of our log series also shows negative autocorrelation at the first lags ($-0.24$, then $-0.31$). So the signs of over-differencing are a **strongly negative** lag-1 autocorrelation (around $-0.5$) and a model whose MA coefficient is close to $-1$. Let us keep this in mind.

### 4.1.7 Decomposing: trend, season, remainder

**Decomposition** separates the series into three components. On the logarithm (hence **multiplicative** on the original series):

$$\log y_t=T_t+S_t+R_t \quad\Longleftrightarrow\quad y_t=e^{T_t}\times e^{S_t}\times e^{R_t}.$$

The **classical** method works in three steps:
1. **Trend** $T_t$: a **centered** 12-month moving average, which "erases" the season since it contains one copy of each month. For an even period, we use the $2\times12$ moving average (weights $1/24$ at the two ends, $1/12$ for the 11 months in the middle) in order to stay centered on a month.
2. **Season** $S_t$: remove the trend, then **average by calendar month** (all the Januaries, all the Februaries…), and recenter so that the sum over the year is zero.
3. **Remainder** $R_t=\log y_t-T_t-S_t$.


(Coding these three steps by hand gives exactly the result of the `seasonal_decompose` function of `statsmodels`.) The classical method has two flaws: it loses 6 months at each end (the centered moving average is not defined there), and it is **sensitive to accidents**: the COVID episode of 2020 contaminates both the trend and, through the monthly averages, the season. The **STL** method (*Seasonal-Trend decomposition using LOESS*) fixes both: it estimates trend and season with local regressions, and its option `robust=True` **reduces the weight of outliers** so that the accident does not damage the components.

```python
from statsmodels.tsa.seasonal import STL
stl = STL(train, period=12, robust=True).fit()      # components: stl.trend, stl.seasonal, stl.resid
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


## 4.2 ARIMA and seasonal models

> 💡 **Intuition.** A time series is a chain: what happens today depends a little on what happened yesterday, and a little on recent **surprises**. ARIMA models turn these two ideas into two building blocks. The **AR** block (*autoregressive*) says: "today's value is an echo of yesterday's". The **MA** block (*moving average*) says: "today's value keeps a trace of yesterday's shocks". We assemble them, add differencing (the **I**, for *integrated*) and a seasonal version, and we get the most widely used family in statistical forecasting.

We start with the blocks on **simulated** series, where the truth is known, to understand what each model produces and how to recognize it. Then we apply them to the shop's sales.

### 4.2.1 The two building blocks: AR and MA

From here on, $\varepsilon_t$ denotes a **white noise** (4.1.5), the "surprises" of the month: independent, centered shocks with variance $\sigma^2$.

- **AR(1)**: $\;Y_t=\varphi\,Y_{t-1}+\varepsilon_t$. Today's value is a fraction $\varphi$ of yesterday's, plus a surprise. If $\varphi=0.7$, 70% of yesterday's level "survives" today.
- **AR($p$)**: $\;Y_t=\varphi_1Y_{t-1}+\dots+\varphi_pY_{t-p}+\varepsilon_t$ (a regression on its own $p$ past values).
- **MA(1)**: $\;Y_t=\varepsilon_t+\theta\,\varepsilon_{t-1}$. Today's value is today's surprise plus a fraction $\theta$ of yesterday's. The effect of a shock therefore lasts **exactly one more step**, then disappears.
- **MA($q$)**: $\;Y_t=\varepsilon_t+\theta_1\varepsilon_{t-1}+\dots+\theta_q\varepsilon_{t-q}$.

> 💡 **Two different memories.** In an AR, a shock **propagates forever** while fading (the day before yesterday influenced yesterday, which influences today, and so on). In an MA($q$), a shock has an effect **limited** to $q$ steps. Think of an AR as a bell that keeps ringing, and of an MA as a rubber stamp that leaves a mark for a fixed time.

How do we recognize one or the other in data? By their **signatures** in the autocorrelation (ACF) and partial autocorrelation (PACF) of 4.1.4:

| Model | ACF | PACF |
|---|---|---|
| AR($p$) | decays gradually (geometrically) | **cuts off after lag $p$** |
| MA($q$) | **cuts off after lag $q$** | decays gradually |
| ARMA($p,q$) | decays gradually | decays gradually |

Here are these signatures for three models: AR(1) with $\varphi=0.7$, AR(2) with $\varphi_1=0.5$ and $\varphi_2=0.3$, MA(1) with $\theta=0.7$. The bars are the **theoretical** autocorrelations of the model; the red dots are those of a simulated trajectory of 500 points.


![Theoretical (bars) and empirical (red dots, 500 simulated observations) signatures: the AR(1) has an ACF that decays and a PACF that stops at lag 1; the AR(2) has a PACF that stops at lag 2; the MA(1) has an ACF that stops at lag 1 and a PACF that decays.](figures/ch04-signatures.png)

The signatures of the table show up clearly: the PACF of the AR(1) has a single bar, that of the AR(2) has two, and the ACF of the MA(1) has only one. Remember this figure: **it is the tool for identifying models** that we will use in 4.2.4.

### 4.2.2 The AR(1) and the MA(1) in depth

#### The AR(1): stationarity, variance, autocorrelations

> 📐 **Proposition.** Let $Y_t=\varphi Y_{t-1}+\varepsilon_t$ with $|\varphi|<1$. Then the series has the representation $Y_t=\sum_{j=0}^{\infty}\varphi^j\varepsilon_{t-j}$, it is stationary, with mean $0$ and variance $\gamma(0)=\dfrac{\sigma^2}{1-\varphi^2}$, and its autocorrelation is $\rho(k)=\varphi^{k}$.
>
> **Proof.** Replacing $Y_{t-1}$ by $\varphi Y_{t-2}+\varepsilon_{t-1}$, then $Y_{t-2}$, and so on, we get $Y_t=\varepsilon_t+\varphi\varepsilon_{t-1}+\varphi^2\varepsilon_{t-2}+\dots$. The series $\sum\varphi^{2j}$ converges if and only if $|\varphi|<1$, to $1/(1-\varphi^2)$. Since the $\varepsilon$ are uncorrelated, $\operatorname{Var}(Y_t)=\sigma^2\sum_j\varphi^{2j}=\sigma^2/(1-\varphi^2)$, which does not depend on $t$; the mean is zero. For the autocovariance, multiply the equation by $Y_{t-k}$ ($k\ge1$) and take the expected value: $\gamma(k)=\varphi\,\gamma(k-1)$ (because $\varepsilon_t$ is uncorrelated with $Y_{t-k}$). So $\gamma(k)=\varphi^k\gamma(0)$ and $\rho(k)=\varphi^k$. $\blacksquare$
>
> If $|\varphi|\ge1$, the sum diverges: the series is **not stationary** (for $\varphi=1$, it is the random walk of 4.1.3; for $|\varphi|>1$, it explodes).

> 💡 **Worked by hand.** With $\varphi=0.5$ and $\sigma=1$: $\gamma(0)=1/(1-0.25)=1.333$; $\rho(1)=0.5$, $\rho(2)=0.25$, $\rho(3)=0.125$. The memory is halved at each step, and a shock from three months ago has only 12.5% of its influence left.


A simulation of 200,000 points confirms it: a variance of 1.328 (theory: 1.333) and autocorrelations of 0.498, 0.248 and 0.125 at lags 1 to 3.

What does the condition $|\varphi|<1$ become for an AR($p$)? We write the equation with the **lag operator** $B$ (defined by $BY_t=Y_{t-1}$): $\varphi(B)Y_t=\varepsilon_t$ with $\varphi(z)=1-\varphi_1z-\dots-\varphi_pz^p$. The series is stationary if and only if **all the roots of the polynomial $\varphi(z)$ lie outside the unit circle** ($|z|>1$). For the AR(1), the only root is $z=1/\varphi$, and $|1/\varphi|>1\iff|\varphi|<1$: we recover the condition. Let us check two AR(2) models: for $\varphi=(0.5,\,0.3)$, the roots have moduli 2.84 and 1.17 (both greater than 1: stationary); for $\varphi=(0.5,\,0.6)$, they have moduli 1.77 and 0.94 (**not stationary**).


The second model has a root of modulus $0.94<1$: its trajectory diverges, even though each coefficient "looks reasonable".

#### The MA(1): autocorrelation and invertibility

> 📐 **Proposition.** For $Y_t=\varepsilon_t+\theta\varepsilon_{t-1}$: $\gamma(0)=\sigma^2(1+\theta^2)$, $\gamma(1)=\theta\sigma^2$, $\gamma(k)=0$ for $k\ge2$. So $\rho(1)=\dfrac{\theta}{1+\theta^2}$ and $\rho(k)=0$ beyond. An MA is always stationary.
>
> **Proof.** $\operatorname{Var}(Y_t)=\sigma^2+\theta^2\sigma^2$. And $\operatorname{Cov}(Y_t,Y_{t-1})=\operatorname{Cov}(\varepsilon_t+\theta\varepsilon_{t-1},\varepsilon_{t-1}+\theta\varepsilon_{t-2})=\theta\sigma^2$ (only the term $\theta\varepsilon_{t-1}\cdot\varepsilon_{t-1}$ survives). $\blacksquare$

A surprising subtlety: **two values of $\theta$ give exactly the same autocorrelation**, because $\theta/(1+\theta^2)$ is unchanged when we replace $\theta$ by $1/\theta$. For $\theta=0.5$ as for $\theta=2$, we have $\rho(1)=0.4$ (a program confirms it).


The data therefore cannot tell the two apart. By convention, we keep the one that is **invertible**: $|\theta|<1$. Why? An invertible MA(1) can be rewritten as $\varepsilon_t=\sum_{j\ge0}(-\theta)^jY_{t-j}$: we can **reconstruct past shocks from the observations**, which is essential for estimating and forecasting. If $|\theta|>1$, this sum diverges. The condition is the same as for the AR, on the MA side: the roots of $\theta(z)=1+\theta_1z+\dots$ must lie outside the unit circle.

### 4.2.3 ARMA, ARIMA and SARIMA

Let us assemble the blocks. With the lag operator $B$:

- **ARMA($p,q$)**: $\varphi(B)\,Y_t=\theta(B)\,\varepsilon_t$.
- **ARIMA($p,d,q$)**: first apply $d$ differences: $\varphi(B)(1-B)^d\,Y_t=\theta(B)\,\varepsilon_t$. The "I" means that we must *integrate* $d$ times to get back from the differenced series to $Y$.
- **SARIMA($p,d,q)(P,D,Q)_s$**: add **seasonal** blocks and differences, of period $s$ ($s=12$ for monthly data):
$$\varphi(B)\,\Phi(B^s)\,(1-B)^d(1-B^s)^D\,Y_t=\theta(B)\,\Theta(B^s)\,\varepsilon_t.$$

> 📐 **The "airline model".** The SARIMA$(0,1,1)(0,1,1)_{12}$, made popular by Box and Jenkins on airline passenger data, is written $(1-B)(1-B^{12})Y_t=(1+\theta B)(1+\Theta B^{12})\varepsilon_t$. Expanding, $Y_t-Y_{t-1}-Y_{t-12}+Y_{t-13}=\varepsilon_t+\theta\varepsilon_{t-1}+\Theta\varepsilon_{t-12}+\theta\Theta\varepsilon_{t-13}$. The left-hand side compares the current month with the previous month, **and** compares that change with the change observed one year earlier. With only two parameters, this model describes a trend, a slowly evolving season, and noise: it is the natural starting point for monthly series.

#### How do we estimate these models?

For an AR(1), it is a regression. Estimating $\varphi$ amounts to regressing $y_t$ on $y_{t-1}$ by least squares (the *conditional least squares* method), which gives $\hat\varphi=\sum y_ty_{t-1}/\sum y_{t-1}^2$ for a centered series. For models with an MA part, the shocks $\varepsilon_t$ are not observed, and we maximize the **Gaussian likelihood**: at each date, we compute the one-step forecast, and we assume that the forecast error follows a normal distribution; the likelihood is the product of these densities. The recursive calculation uses the **Kalman filter**, which we will see in 4.5. On a simulated AR(1) of 300 points (true $\varphi=0.7$), least squares gives $0.712$ and maximum likelihood $0.710$.


The two estimates are very close to each other (a gap of about 0.002) and to the true value. What about their **precision**? A classic result (Kendall, 1954) says that the least squares estimator of an AR(1) is **biased toward zero**: $\mathbb E[\hat\varphi]\approx\varphi-\dfrac{1+3\varphi}{n}$. A simulation of 4,000 series of 100 points with $\varphi=0.6$ gives a mean estimate of $0.571$ (the formula predicts $0.572$), with a standard deviation of $0.084$.


The bias is small (about $-0.03$ for $n=100$) but real: with little data, an estimated AR looks **less persistent** than it is. Now let us study an ARMA(1,1) ($\varphi=0.6$, $\theta=0.4$): on a series of 500 points, the estimation gives $\hat\varphi=0.58$ (standard error $0.04$) and $\hat\theta=0.45$ (standard error $0.05$); over 200 series of 200 points, the mean estimates are $0.59$ and $0.41$, with a standard deviation of $0.08$ for each.


On the series of 500 points, the estimates are close to the true values (0.6 and 0.4), within their margins of error. Over 200 series of 200 points, the mean is close to the truth, but the **spread** is large (about 0.08 for each parameter): estimating the two parameters of an ARMA is clearly more uncertain than estimating an AR alone, because $\varphi$ and $\theta$ play similar roles.

> ⚠️ **A classic pitfall: redundancy.** An ARMA(1,1) with $\theta=-\varphi$ (the MA is the "opposite" of the AR) simplifies: $(1-\varphi B)Y_t=(1-\varphi B)\varepsilon_t$ gives $Y_t=\varepsilon_t$. When the two roots are almost equal, the parameters are no longer identifiable. If your model estimates $\varphi\approx0.9$ and $\theta\approx-0.9$, it is probably too big: **simplify**.

### 4.2.4 The Box-Jenkins method applied to the shop's sales

Box and Jenkins proposed a four-step cycle: **(1) identify** the structure from the ACF and the PACF, **(2) estimate** the parameters, **(3) diagnose** the residuals and, if all is well, **(4) forecast**. Let us apply it to our training series (96 months, in logarithms).

**Step 1: make the series stationary.** According to 4.1.6, the series has a trend and a season. The two differences ($d=1$ and $D=1$, $s=12$) remove a **stochastic** trend and season. Let us look at what is left:


![ACF and PACF of the differenced series (first difference and seasonal difference): a clear negative bar at lag 12 in both plots; the other bars stay within the band or barely touch it.](figures/ch04-acf-diff.png)

**Reading.** The differenced series no longer has any long-term memory. Only **one clear structure** remains: a strong negative bar at lag 12 in the ACF (about $-0.43$) and in the PACF (about $-0.50$). According to the table in 4.2.1, an ACF that stops at lag 12 (a single seasonal spike) suggests a **seasonal MA of order 1** ($Q=1$). At short lags (1 to 3), nothing leaves the band; lag 4 barely crosses it (one bar out of fourteen: do not over-interpret it). The non-seasonal part is therefore modest, perhaps nonexistent. So we start from the airline model, SARIMA$(0,1,1)(0,1,1)_{12}$, and its neighbors.

**Step 2: estimate, with explanatory variables.** We know that there was an accident (COVID) and that there were promotions. We add them as **explanatory variables** (*exogenous*): the model becomes a regression whose errors follow a SARIMA. (We detail this idea in 4.2.5.) Let us fit a small grid of models with $d=1$, $D=1$, $p,q\in\{0,1,2\}$ and $Q\in\{0,1\}$, and compare them by **AIC** and **BIC** (chapter 1, section 1.4: these criteria measure the fit while penalizing complexity; smaller = better).

```text
the 8 best models by AIC (d = 1, D = 1, s = 12):
   p  q  Q    AIC    BIC  converged
0  1  1  1 -176.7 -162.2       True
1  2  1  1 -175.5 -158.6       True
2  1  2  1 -175.5 -158.6       True
3  0  2  1 -173.3 -158.8       True
4  2  2  1 -172.9 -153.5       True
5  2  0  1 -166.4 -151.9       True
6  0  1  1 -165.9 -153.8       True
7  0  0  1 -164.7 -155.1       True

all converged: True | best by BIC: (p, q, Q) = (1, 1, 1)
```

The model SARIMAX$(1,1,1)(0,1,1)_{12}$ comes first by both AIC and BIC. Here is its fit (`Xtr` contains the columns `promo` and `covid` for the training period) and its coefficients:

```python
mod_A = SARIMAX(train, exog=Xtr, order=(1, 1, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=False)
print(mod_A.summary().tables[1])
```
<!--output-->
```text
==============================================================================
                 coef    std err          z      P>|z|      [0.025      0.975]
------------------------------------------------------------------------------
promo          0.1061      0.022      4.887      0.000       0.064       0.149
covid         -0.5371      0.037    -14.464      0.000      -0.610      -0.464
ar.L1          0.5583      0.115      4.870      0.000       0.334       0.783
ma.L1         -0.9919      0.331     -3.001      0.003      -1.640      -0.344
ma.S.L12      -0.8889      0.262     -3.389      0.001      -1.403      -0.375
sigma2         0.0047      0.002      2.383      0.017       0.001       0.009
==============================================================================
```

> ⚠️ **Both MA coefficients are close to $-1$: a warning sign.** `ma.L1` is about $-0.99$ and `ma.S.L12` about $-0.89$, with very large uncertainties (standard errors of about $0.3$). Remember the over-differencing of 4.1.6: differencing a series that did not need it creates an MA whose coefficient is $-1$. A non-seasonal MA close to $-1$ suggests that the **first difference** is one too many (the trend would be **deterministic**, a straight line, and not an accumulation of shocks); a **seasonal** MA close to $-1$ suggests that the **seasonal difference** is too (the season would be **deterministic**: the same profile every year, fixed once and for all, and not a profile that evolves). The model has found the best fit *among differenced models*, but its own coefficients tell us that it is compensating for excessive differencing. We will put this hypothesis to the test in 4.2.7.

### 4.2.5 Explanatory variables: regression with ARMA errors

The model that `SARIMAX` has just fitted is a **regression with ARIMA errors**:

$$\log y_t=\beta_1\,\text{promo}_t+\beta_2\,\text{covid}_t+\eta_t,\qquad \eta_t\sim\text{SARIMA}(1,1,1)(0,1,1)_{12}.$$

The explanatory variables enter **in levels** (not differenced), and the ARIMA describes what is left. This is the right way to combine a regression (chapter 1) with memory over time: if we ignored the memory of the errors, the standard errors of the regression would be wrong (volume I, section 2.4, assumes independence).

The coefficients read as percentages, since the dependent variable is a logarithm: a coefficient $\beta$ corresponds to a factor $e^\beta$, that is a change of $100\,(e^\beta-1)\,\%$. Here, the promotion corresponds to $+11.2\%$ (95% interval: from $+6.6$ to $+16.0\%$) and COVID to $-41.6\%$ (from $-45.7$ to $-37.1\%$).


A promotion is associated with sales about 11% higher in the month when it takes place, and the four COVID months with sales about 42% lower, all else being equal. Without these two variables, the model would have had to "explain" COVID as noise, which would have degraded all the parameters: the AIC goes from $-98.1$ without explanatory variables to $-176.7$ with them, and the estimated standard deviation of the shocks from $0.107$ to $0.068$.


> 💡 **Explanatory variables must be known in order to forecast.** To forecast 2026, we will have to supply the future value of `promo` (promotions are decided by the owner: we can assume they are known, or reason in scenarios) and of `covid` (zero). An explanatory variable whose future is unknown cannot be used as it stands: we would have to forecast it too.

### 4.2.6 Residual diagnostics

A model is not finished once it is fitted: we must check that it has **explained everything**, meaning that its residuals look like Gaussian white noise. We look at four things: the residuals over time (no structure, stable variance), the ACF of the residuals (no bar outside the band), normality (histogram and QQ plot) and the Ljung-Box test. The first residuals of a SARIMA with differences (here 13) are meaningless (they serve to initialize the calculation): we ignore them.


![Residual diagnostics of the SARIMAX(1,1,1)(0,1,1)12: standardized residuals without structure, histogram close to the normal distribution, QQ plot close to the line, ACF with no bar outside the band.](figures/ch04-diagnostics.png)

The residuals show no structure: the ACF stays within the band, the Ljung-Box p-values are large ($0.44$ and $0.38$ at lags 12 and 24: we do not reject "white noise"), and normality is not rejected (Shapiro-Wilk: $p=0.33$). The model has therefore **captured most of the linear dynamics** of the training series.

> ⚠️ **Good diagnostics do not prove a good model.** White residuals show that no **exploitable autocorrelation** remains, not that the model **will forecast well**: an overly flexible model can have perfect residuals on the training data and forecast badly (overfitting). Only out-of-sample forecasting (4.3) will tell.

### 4.2.7 Two views of the world: stochastic or deterministic season?

We have suspected several times that the trend and the season are **deterministic** (4.1.6: ambiguous tests; 4.2.4: two MA coefficients close to $-1$). Let us build two alternative models that **difference less**:

- **Model B**: SARIMAX$(1,0,0)(0,1,1)_{12}$ with a linear trend (`trend="ct"`): we keep the seasonal difference but model the trend with a straight line.
- **Model C**: regression on **a linear trend + 11 month dummies + promo + COVID**, with **AR(1) errors**. Here, the season is a fixed profile (11 coefficients) and no differencing is applied.

```text
                                 promo  covid
model A: SARIMAX(1,1,1)(0,1,1)   0.106 -0.537
model B: (1,0,0)(0,1,1) + trend  0.100 -0.506
model C: regression + AR(1)      0.106 -0.541

model C: slope of the trend = 0.0077 per month, i.e. 9.7 % per year; AR(1): phi = 0.539 | sigma = 0.06
AIC: A = -176.7 | B = -174.3 | C = -232.5
```

The three models agree on the effects of the promotion (a coefficient of about 0.10 to 0.11, that is +10 to +11%) and of COVID (a coefficient of about −0.51 to −0.54, that is −40 to −42%). They differ on the **dynamics**. Model C describes steady growth of 0.0077 per month (9.7% per year) and a moderate AR(1) ($\varphi=0.54$), and it gets by far the lowest AIC ($-232.5$, against $-176.7$ and $-174.3$). Careful, though: **this comparison of AICs is meaningless**.

> ⚠️ **Never compare the AICs of models with different differencing.** The AIC is computed from the likelihood of the **data being modeled**. Model A models a series differenced twice, model B a series differenced once, model C the undifferenced series: the likelihoods are about different objects, and their values are not comparable (even if the software displays them without protest). The AIC can only separate models with the **same $d$ and the same $D$** (as in the grid of 4.2.4). To compare A, B and C, there is **only one** legitimate judge: their **forecasts** on data they have not seen. That is the subject of 4.3.

### 4.2.8 The same work in R: `auto.arima`

Statisticians also use R, where the `forecast` package offers `auto.arima`, which automates the grid of 4.2.4 (and even chooses the differences: with a unit root test for $d$, and a measure of seasonal strength for $D$). Here is what the function gives on the same training series, with the same explanatory variables:

```r
suppressPackageStartupMessages(library(forecast))
d <- read.csv("data/monthly_sales.csv")
d <- d[1:96, ]                                       # the 96 training months
y <- ts(log(d$revenue), start = c(2016, 1), frequency = 12)
xreg <- as.matrix(d[, c("promo", "covid")])
model <- auto.arima(y, xreg = xreg, seasonal = TRUE, ic = "aicc")
print(model)
```
<!--output-->
```text
Series: y 
Regression with ARIMA(0,0,1)(0,1,1)[12] errors 

Coefficients:
         ma1     sma1   drift   promo    covid
      0.4942  -0.8836  0.0078  0.0976  -0.5425
s.e.  0.0798   0.2637  0.0004  0.0210   0.0459

sigma^2 = 0.005107:  log likelihood = 96.73
AIC=-181.47   AICc=-180.38   BIC=-166.88
```

R selected an **ARIMA$(0,0,1)(0,1,1)_{12}$ with drift** (a linear trend, `drift`): no first difference, one seasonal difference, an MA(1) with a coefficient of about 0.49 and a seasonal MA of about $-0.88$. The estimated effects are close to ours (promo: $0.098$; COVID: $-0.54$). This automatic choice, in which a unit root test sets $d$, **points in the same direction as our suspicions**: the trend is well modeled by a deterministic drift, without a first difference. It differs from the grid of 4.2.4, where we had *imposed* $d=1$; `auto.arima` also uses the AICc (a version of the AIC corrected for small samples). This is not a contradiction but a reminder: **automatic selection is not the truth**, only a starting point to be confronted with diagnostics and forecasts.

> 📒 **Practice.** Workbook, chapter 4: exercises 4.3, 4.4 and 4.8.

> ✅ **Key takeaways.**
> - **AR**: today's value is an echo of its own past values; **MA**: it keeps a trace of recent shocks. Signatures: an AR($p$) has a PACF that stops at $p$, an MA($q$) an ACF that stops at $q$.
> - **AR(1) stationary $\iff|\varphi|<1$**, with $\gamma(0)=\sigma^2/(1-\varphi^2)$ and $\rho(k)=\varphi^k$. **MA(1) invertible $\iff|\theta|<1$**; the two values $\theta$ and $1/\theta$ have the same ACF. For an AR($p$) or MA($q$), the roots of the polynomial must lie outside the unit circle.
> - **SARIMA$(p,d,q)(P,D,Q)_s$**: $\varphi(B)\Phi(B^s)(1-B)^d(1-B^s)^DY_t=\theta(B)\Theta(B^s)\varepsilon_t$. Estimation is by maximum likelihood; the estimator of an AR(1) is biased toward zero by about $(1+3\varphi)/n$.
> - **Box-Jenkins**: make the series stationary, identify with the ACF/PACF, estimate several candidates, compare by AIC/BIC (**only with the same $d$ and $D$**), diagnose the residuals (Ljung-Box with degrees of freedom reduced by the number of AR and MA parameters).
> - A **regression with ARIMA errors** (`SARIMAX` with explanatory variables) combines the effects of known variables and the memory of the errors; coefficients on the log scale read as percentages.
> - An MA coefficient close to $-1$ often signals **over-differencing**: here, a trend and a season that could be deterministic.
> - White residuals do not guarantee good forecasts. **The final judge is out-of-sample forecasting** (4.3).


## 4.3 Forecasting and evaluating forecasts

> 💡 **Intuition.** Forecasting is not guessing a number: it is announcing **a number and its uncertainty**. "December sales will be \$3,300, with a 95% chance of falling between \$2,800 and \$3,900" is a useful forecast; "\$3,300" on its own is not. And a model is judged not by the beauty of its past fit, but by the quality of the forecasts it makes on data it **has not seen**.

In this section, we do three things: understand how an ARIMA model forecasts and where its intervals come from (4.3.1 and 4.3.2); set up an **honest evaluation** (4.3.3 to 4.3.6); then forecast 2026 for the owner (4.3.7) and **lift the veil** on how the data were made (4.3.8).

### 4.3.1 How a model forecasts: the example of the AR(1)

The best point forecast of $Y_{T+h}$ from what is known at date $T$ is the **conditional expectation** $\hat y_{T+h}=\mathbb E[Y_{T+h}\mid Y_T,Y_{T-1},\dots]$: it is the one that minimizes the mean squared error (chapter 1, section 1.1, with the past as explanatory variables). For an AR(1) with mean $\mu$, everything can be computed.

> 📐 **Forecasting an AR(1).** Let $Y_t-\mu=\varphi(Y_{t-1}-\mu)+\varepsilon_t$ with $|\varphi|<1$. Substituting repeatedly, $Y_{T+h}-\mu=\varphi^{h}(Y_T-\mu)+\sum_{j=0}^{h-1}\varphi^{j}\varepsilon_{T+h-j}$. The future shocks $\varepsilon_{T+1},\dots,\varepsilon_{T+h}$ have zero expected value and are independent of the past, so
> $$\hat y_{T+h}=\mu+\varphi^{h}(Y_T-\mu),\qquad \operatorname{Var}(Y_{T+h}-\hat y_{T+h})=\sigma^2\sum_{j=0}^{h-1}\varphi^{2j}=\sigma^2\,\frac{1-\varphi^{2h}}{1-\varphi^2}.$$
> The forecast **returns to the mean** at a geometric rate, and the uncertainty **grows** from $\sigma^2$ (one step ahead) toward the variance of the series itself, $\sigma^2/(1-\varphi^2)$. $\blacksquare$

> 💡 **Worked by hand** (`statsmodels`, applied to these values, gives exactly these numbers). With $\varphi=0.6$, $\mu=0$, $\sigma=1$ and $Y_T=2$: $\hat y_{T+1}=0.6\times2=1.2$; $\hat y_{T+2}=0.6\times1.2=0.72$; $\hat y_{T+3}=0.432$. The half-widths of the 95% intervals are $1.96\sqrt{1}=1.96$; $1.96\sqrt{1+0.36}\approx2.286$; $1.96\sqrt{1+0.36+0.1296}\approx2.392$, and they tend to $1.96/\sqrt{1-0.36}=2.45$. The distant future is no more predictable than "the mean value, with the usual spread".


For an MA(1), the one-step forecast uses the last shock, and **beyond one step the forecast is the mean** (the shock no longer has any effect). And for a **differenced** series ($d=1$), the forecast does not return to a mean: for a random walk, it is the last value (plus a drift, if there is one), and the uncertainty **never** levels off. Here is the half-width of a 95% interval for a random walk ($\sigma=1$) and for the AR(1) above, by horizon:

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

```python
fc = model.get_forecast(24, exog=X_test)             # forecast of the 24 test months
fc.predicted_mean, fc.conf_int(alpha=0.05)            # central value (log scale) and 95% interval
```

The results, counting how many of the 24 actual months fall inside the 95% interval:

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


Let us apply them to our five forecasts of the 24 test months, **in dollars** (we come back from the log scale through the exponential). The table is sorted by RMSE; the first line recalls the mean yearly growth observed in training, used by the naive with drift:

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


For long-range forecasts (beyond a few months), no model can stay for long below an error of about 0.07 on the log scale (about 7%): that is the physical limit. A gap of 0.01 between two models is not a difference that 24 points can establish.

**(2) A block bootstrap.** To quantify the uncertainty about the performance gap between two models, we resample the **differences in squared errors** in **blocks** of 6 consecutive months (to preserve the correlation): if the 95% interval of the mean difference **contains 0**, the advantage of one model is not established. Here are the results for four pairs of models (95% interval of the mean squared error of the first minus that of the second):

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


![Monthly revenue since 2023 and forecast for 2026 (orange curve) with its 95% forecast interval.](figures/ch04-forecast-2026.png)

The owner can take away three messages: (1) **the profile of the year**: the January dip, the summer plateau, the December peak; (2) a **range** for yearly revenue rather than a point (the 80% range is a good budgeting tool); (3) an expected growth of **5 to 6%** over 2025, with an uncertainty that the range makes visible. This growth is below the long-term trend of the series (about 9% per year, see 4.3.4) because model B starts again from the **recent level**, which has stayed below the trend: we will see in 4.3.8 that this choice is a bet on the persistence of those deviations.

> ⚠️ **What this forecast assumes.** That the structure observed from 2016 to 2025 **continues** (same growth, same seasonality), that the December promotion takes place, and that no COVID-like shock occurs (such a shock is unpredictable by nature: the forecast intervals do not include it). A forecast is not a promise: it is the result of a model and of assumptions, which must always be stated next to the number.

### 4.3.8 Revelation: how the data were made

The shop's sales are **simulated**. It is time to lift the veil. Here is the full recipe (the script `build/shop_data2.py` reproduces it exactly):

$$\log y_t=\log 1000+0.0075\,t+\log s_{\text{month}(t)}+\eta_t+0.10\,\text{promo}_t-0.55\,\text{covid}_t,$$

$$\eta_t=0.5\,\eta_{t-1}+\varepsilon_t,\ \ \varepsilon_t\sim\mathcal N(0,0.07^2),$$

that is, an exponential trend (+0.75% per month), a **deterministic** seasonality (a multiplicative factor $s$ per month, from 0.62 in January to 1.55 in December), an **AR(1)** noise (coefficient 0.5, shocks of 0.07), a promotion effect (+0.10 on the log scale) and a COVID shock (−0.55 on the log scale, March to June 2020).


Let us compare what the models **estimated** with what was **programmed** (parameters first, then the seasonal profile):

```text
                                programmed  model A  model B  model C
slope of the trend (per month)      0.0075      NaN      NaN   0.0077
promo effect (log)                  0.1000   0.1061   0.0995   0.1063
COVID effect (log)                 -0.5500  -0.5371  -0.5055  -0.5408
AR(1): phi                          0.5000      NaN      NaN   0.5388
shocks: sigma                       0.0700      NaN      NaN   0.0603
```

```text
seasonal profile, on the log scale and relative to January:
                     Jan   Feb   Mar   Apr   May   Jun   Jul   Aug   Sep   Oct   Nov   Dec
programmed           0.0  0.15  0.43  0.48  0.59  0.64  0.68  0.62  0.37  0.23  0.53  0.92
estimated (model C)  0.0  0.18  0.46  0.51  0.59  0.66  0.70  0.61  0.37  0.20  0.48  0.94
```

The models **found** the recipe: the slope of the trend (0.0077 estimated for 0.0075), the promotion effect (0.106 for 0.10), the COVID effect (from $-0.51$ to $-0.54$ for $-0.55$), the season month by month (gaps of a few hundredths on the log scale), the AR coefficient (0.54 for 0.5); only the size of the shocks is a little underestimated (0.060 for 0.07). And our suspicions were well founded: the trend and the season were indeed **deterministic**, as the ambiguous tests of 4.1.6 and the MA coefficients close to $-1$ of 4.2.4 hinted. Model C has the **exact structure** of the truth.

**And yet C did not win the contest of 4.3.4.** Why does a correctly specified model lose? The answer lies in the noise. The **programmed noise** averaged $-0.014$ during training and $-0.0695$ over the 24 test months (standard deviation $0.066$); the mean bias of model C's forecasts on the test set is $-0.0696$.


The programmed noise over the 24 test months is **shifted downward** on average: $-0.0695$ on the log scale, that is sales about 7% below the trend and season (against $-0.014$ during training). Model C, which believes only in the trend and the season, forecasts "the trend": its mean error ($y-\hat y$ is $-0.0696$ on average, against $-0.0695$ for the noise) is **almost exactly this noise**. The "bias" of C is not a flaw of the model: it is the path that chance took. Even a "perfect model" knowing the exact trend, season and effects would have an RMSE of 0.095 over these 24 months, **more** than model B (0.074, on the log scale). That is the bad luck of this test sample: the series stayed below its trend for two years, and model B, which **adjusts to the recent level** thanks to its seasonal difference, benefited from this persistence. (In this situation, it *bet* on the persistence of the deviations, and it won. This bet is good when deviations persist and bad when they are transitory.)

A test on **one** trajectory cannot tell a "good model" from a "lucky model". The only way to know is to **replay chance**: we drew 30 complete histories with the same recipe (different seeds), fitted B and C on the first 96 months of each, forecast the next 24 and compared the errors. Mean RMSE on the log scale: $0.129$ for the naive with drift, $0.111$ for B and $0.088$ for C; C beats B in 25 histories out of 30, and the naive with drift in 30 out of 30.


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


## 4.4 ➕ Going further: multivariate series, cointegration and GARCH

> 🧭 **Optional section.** Sections 4.1 to 4.3 deal with **one** series at a time and are self-contained. Here, we widen the frame in three directions: **several series that influence one another** (VAR), **series that drift but stay linked** (cointegration), and **variability that changes over time** (GARCH). If you only want the essentials, skip to section 4.5 or to the exercises.

### 4.4.1 Several series at once: the VAR model

Revenue and the **number of orders** are two linked series. A **VAR** model (*vector autoregression*) describes each one as a combination of the past of *all* the series. For two series $y_{1,t}$ and $y_{2,t}$, gathered in the vector $\mathbf y_t$, the VAR(1) is written

$$\mathbf y_t=\mathbf c+A\,\mathbf y_{t-1}+\boldsymbol\varepsilon_t,\qquad A=\begin{pmatrix}a_{11}&a_{12}\\a_{21}&a_{22}\end{pmatrix}.$$

It is an AR(1) in which the coefficient $\varphi$ becomes a **matrix**. Each row is an ordinary linear regression (chapter 1) of $y_{i,t}$ on the two lagged series: the coefficient $a_{12}$ says how much the past of series 2 helps to forecast series 1, **beyond** the past of series 1 itself.

> 📐 **Stationarity of a VAR(1).** As for the AR(1) ($|\varphi|<1$), the condition is that **all the eigenvalues of $A$ have modulus strictly less than 1** (volume I, section 1.1.3: an eigenvalue measures how much the matrix stretches a direction; $A^k\to0$ if and only if all these factors are below 1). For a VAR($p$), the same condition applies to the "companion matrix" of the system.

> 💡 **Worked by hand.** Let $A=\begin{pmatrix}0.5&0.2\\0.1&0.4\end{pmatrix}$. Its trace is $0.9$ and its determinant $0.5\times0.4-0.2\times0.1=0.18$. The eigenvalues are the solutions of $\lambda^2-0.9\lambda+0.18=0$, that is $\lambda=\frac{0.9\pm\sqrt{0.81-0.72}}2=\frac{0.9\pm0.3}2$, so $0.6$ and $0.3$: the system is stationary. If a shock of 1 hits series 1 at date 0, the response at step $k$ is the first column of $A^k$: $(1,\,0)$, then $(0.5,\,0.1)$, then $A^2\binom10=(0.27,\,0.09)$… This is the **impulse response function**: a shock to one series spreads to the other.


#### An example: revenue and orders

The VAR assumes **stationary** series. To make ours stationary, we use the idea of 4.2.7: from each series (in logarithms), we remove its **trend, season, promotion and COVID** effects by regression, and keep the **deviation**: what is left once everything we can explain has been removed. These deviations are stationary (we check it), and they are what carries the joint dynamics. We use the 96 training months.


Both deviations are stationary (ADF tests: p-values of the order of $10^{-7}$). The criteria (AIC, BIC) choose **a single lag**. Here is the estimation of the VAR(1) (a single call; `deviations` contains the two deviations, `d_rev` for revenue and `d_ord` for orders):

```python
from statsmodels.tsa.api import VAR
var1 = VAR(deviations).fit(maxlags=1)      # each deviation is regressed on the lags of both deviations
print(var1.params.round(3))
```
<!--output-->
```text
          d_rev  d_ord
const    -0.001 -0.005
L1.d_rev  0.520  0.675
L1.d_ord  0.026 -0.003
```

Reading the coefficients: the revenue deviation of one month influences that of the next month (a coefficient of about $0.52$, like the AR(1) of model C), and it **also predicts** the deviation of the number of orders ($\approx0.68$, p-value $\approx0.04$). The reverse effect (orders $\to$ revenue) is close to zero.

> 📐 **Granger causality.** We say that $x$ **Granger-causes** $y$ if the past of $x$ improves the forecast of $y$ beyond its own past; we test it with an F test on the coefficients of the lags of $x$ in the equation for $y$ (null hypothesis: they are all zero). Here, revenue "precedes" the number of orders ($F=4.41$, $p=0.037$), but not the reverse ($F=0.81$, $p=0.37$); the figure below shows the impulse responses.


![Impulse response functions of the VAR(1): a shock of 1 to the revenue deviation (left) passes on to the orders deviation with a larger effect, then fades; a shock to orders (right) has very little effect on revenue.](figures/ch04-var-irf.png)

> ⚠️ **"Granger-causes" does not mean "causes".** The test says only that the past of revenue **helps to forecast** the number of orders. Here, the reason is known, since we made the data: the number of orders is drawn from a Poisson distribution whose mean is the month's revenue divided by 58 (the average order value). The number of orders is therefore a **noisy measurement** of the revenue *of the same month*; since revenue is itself autocorrelated, its past helps to forecast this measurement, and a past number of orders says nothing more about future revenue than past revenue itself does. No "influence" passes from orders to revenue or back from one month to the next: this is **information**, not causality. To talk about causality, you need a study design, not a precedence test (chapter 7).

### 4.4.2 Cointegration: series that drift together

Let us move on to another, more dangerous trap. Two series that both climb **seem** linked, even if they have nothing to do with each other. Take two **independent** random walks (4.1.3), regress one on the other, and look at what the regression of chapter 1 says. We repeated the experiment 1,000 times (figure below):


![Left, two independent random walks: each one drifts for long stretches, as if it had a trend. Right, the t statistics of the slope in 1,000 regressions of this kind: they are far more spread out than Student's t distribution, and a majority cross the ±1.96 thresholds.](figures/ch04-spurious-regression.png)

The result: nearly **four regressions out of five** (76.9%) declare "significant" a link that does not exist (instead of 5%), with a mean $R^2$ of 0.244 and a mean Durbin-Watson statistic of 0.17, which is very low (the residuals are highly autocorrelated). This is **spurious regression** (Granger and Newbold, 1974): when the series are not stationary, the p-values of the regression are **wrong** (the assumptions of chapter 1 no longer hold). A rule of caution: if $R^2$ is larger than the Durbin-Watson statistic, be suspicious.

How do we tell a real relationship from an illusion? With **cointegration**. Two non-stationary series (integrated of order 1) are **cointegrated** if there is a linear combination $y_t-\beta x_t$ that is itself **stationary**: the two series drift, but **they drift together**, like two walkers tied by an elastic rope. A plausible example for the shop: an index of raw material costs ($x_t$, a random walk) and the average selling price ($y_t$), which follows the cost with a temporary gap. We **simulate** them: $x_t$ is a random walk, $y_t=2+1.5\,x_t+u_t$ with $u_t$ an AR(1) with coefficient $0.6$.

The **Engle-Granger method** has two steps: (1) regress $y$ on $x$; (2) test for a **unit root in the residuals** (the ADF test of 4.1.6, with adapted thresholds because the residuals are estimated). If they are stationary, there is cointegration.


With `statsmodels`, the test takes one line:

```python
from statsmodels.tsa.stattools import coint
stat, p, _ = coint(y_coint, x, trend="c")          # Engle-Granger test; y_coint and x: the two simulated series
print(round(stat, 2), round(p, 3))
```
<!--output-->
```text
-4.54 0.001
```

On our two cointegrated series, the statistic is $-4.54$ ($p=0.001$); for a series independent of $x$, $-2.55$ ($p=0.26$). The regression of $y$ on $x$ gives a constant of $2.118$ and a slope of $1.494$ (programmed: 2 and 1.5).

For the cointegrated series, the test rejects "no cointegration" (p-value close to 0.001) and the estimated slope is very close to 1.5 (cointegration estimators are *super-consistent*: they converge at rate $n$ instead of $\sqrt n$). For the independent series, the test does not reject.

> 📐 **The error correction model.** If $y_t-\beta x_t-c=u_t$ with $u_t=\varphi u_{t-1}+e_t$ stationary ($|\varphi|<1$), then differencing $y_t=\beta x_t+c+u_t$ gives $\Delta y_t=\beta\,\Delta x_t+\Delta u_t=\beta\,\Delta x_t+(\varphi-1)\,u_{t-1}+e_t$. Replacing $u_{t-1}$ by the **deviation from equilibrium** $y_{t-1}-\beta x_{t-1}-c$, we get
> $$\Delta y_t=\gamma\,\Delta x_t+\alpha\,(y_{t-1}-\beta x_{t-1}-c)+e_t,\qquad \gamma=\beta,\quad\alpha=\varphi-1<0.$$
> The coefficient $\alpha$ is the **speed of adjustment**: a fraction $|\alpha|=1-\varphi$ of the deviation from equilibrium is absorbed in each period. Here, we expect $\alpha=-0.4$ and $\gamma=1.5$.


The estimates are close to the theory ($\hat\alpha\approx-0.42$ for $-0.4$; $\hat\gamma\approx1.52$ for $1.5$): about 40% of the gap between the selling price and its equilibrium is absorbed each period, and a rise in cost is passed on to the price at once and in full (one more unit of cost, about 1.5 more units of price).

### 4.4.3 When variability changes: the GARCH model

The models so far assume that the shocks $\varepsilon_t$ have a **constant variance**. Some series violate this assumption blatantly: in finance, calm returns alternate with turbulent periods (**volatility clusters**). This is the case, for example, of an exchange rate that worries the owner when paying a foreign supplier: the daily change in the rate is hard to forecast **on average**, but its *absolute* changes come in clusters.

> 🧭 **The data in this subsection are simulated**: a set of 1,500 "daily returns" (in %) drawn from a GARCH(1,1) model with known parameters (seed 41). We have no real exchange rate series available offline; this is therefore **not** a real history.

The **GARCH(1,1)** model (Bollerslev, 1986) writes the return as $r_t=\mu+\varepsilon_t$, with $\varepsilon_t=\sigma_tz_t$ ($z_t$ distributed as $\mathcal N(0,1)$) and a variance that **evolves**:

$$\sigma_t^2=\omega+\alpha\,\varepsilon_{t-1}^2+\beta\,\sigma_{t-1}^2.$$

A big shock yesterday (large $\varepsilon_{t-1}^2$) increases today's variance (the $\alpha$ term), and the variance is persistent (the $\beta$ term).

> 📐 **Unconditional variance.** If $\alpha+\beta<1$, the long-run mean variance exists: taking the expected value of the equation (with $\mathbb E[\varepsilon_{t-1}^2]=\mathbb E[\sigma_{t-1}^2]=\sigma^2$), we get $\sigma^2=\omega+(\alpha+\beta)\sigma^2$, hence $\sigma^2=\dfrac{\omega}{1-\alpha-\beta}$. The quantity $\alpha+\beta$ measures the **persistence** of volatility.

> 💡 **Worked by hand.** With $\omega=0.05$, $\alpha=0.10$, $\beta=0.85$: the long-run variance is $0.05/(1-0.95)=1$. If yesterday's return deviated from its mean by $\varepsilon_{t-1}=3$ (a shock of 3 standard deviations) while the variance was 1, today's variance will be $0.05+0.10\times9+0.85\times1=1.8$: almost double, in one go.


The returns themselves have, by construction, **no** memory in their mean; their **squares** (the variance) have a lot: the Ljung-Box test applied to the squares, and the ARCH-LM test (which regresses $\varepsilon_t^2$ on its lags), massively reject the constant variance hypothesis (p-values of the order of $10^{-22}$ and $10^{-8}$); the excess kurtosis of the returns is modest (0.25). Notice that the Ljung-Box test applied to the raw returns *also* rejects (p-value of about 0.002), although there is no memory in the mean: this test assumes a constant variance, and it is itself disturbed when the variance is not constant. One more reason to test the squares. Let us fit the GARCH(1,1) with the `arch` library:

```python
from arch import arch_model
fit = arch_model(r, mean="Constant", vol="GARCH", p=1, q=1).fit(disp="off")      # r: the 1,500 returns
```

```text
       programmed  estimated  std error
mu           0.02      0.010      0.024
omega        0.05      0.041      0.013
alpha        0.10      0.070      0.014
beta         0.85      0.891      0.020
```


The estimates come close to the true values, with gaps of up to about two standard errors ($\alpha$ is underestimated by about two standard errors, $\beta$ overestimated by as much: they play similar roles, like $\varphi$ and $\theta$ in 4.2.3, and their errors offset each other). It is the **persistence** $\alpha+\beta$ (0.961 for 0.95) that is well estimated. After the fit, the squared standardized residuals no longer have any memory: the model has absorbed the volatility clustering. The variance forecast **climbs slowly back to its long-run value** (from about 0.74 at one day to 0.90 at twenty days, for a target of 1.05): like the forecast of an AR(1) (4.3.1), it returns to its mean, but slowly, because the persistence is close to 1.


![Simulated returns (top), with calm and turbulent periods, and conditional volatility (bottom): the programmed volatility (gray) and the one estimated by the GARCH (orange) almost coincide.](figures/ch04-garch.png)

> ⚠️ **What GARCH models, and what it does not.** It forecasts the **variance** (hence uncertainty, forecast intervals, risk), not the level. It is fundamental in financial risk management (volume V will come back to it). Its validity rests on the distribution assumed for the $z_t$ (here normal); on real data, the tails are often heavier, and we use a Student distribution.

> 📒 **Practice.** Workbook, chapter 4: exercises 4.11 and 4.12.

> ✅ **Key takeaways.**
> - A **VAR($p$)** regresses each series on the lags of **all** the series; it is stationary if the eigenvalues of the (companion) matrix have modulus $<1$; **impulse responses** follow the spread of a shock.
> - **Granger causality** is predictive precedence, **not** causality.
> - **Regression between non-stationary series is misleading**: about four times out of five, two independent random walks look "significantly" linked. Be suspicious when $R^2>$ Durbin-Watson.
> - **Cointegration**: two integrated series with a stationary combination; Engle-Granger test; the **error correction model** has adjustment coefficient $\alpha=\varphi-1$.
> - **GARCH(1,1)**: $\sigma_t^2=\omega+\alpha\varepsilon_{t-1}^2+\beta\sigma_{t-1}^2$; long-run variance $\omega/(1-\alpha-\beta)$; it models clustered volatility. Returns have little memory, their **squares** a lot.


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


The filter written in numpy gives the values computed by hand (101.667, 101.369, 103.270) and those of `statsmodels`, **to four decimal places**, including the log-likelihood.

#### Estimating the variances

In practice, we know neither $\sigma_\varepsilon^2$ nor $\sigma_\eta^2$: we **estimate them by maximum likelihood**. On a **simulated** local level of 200 points (programmed variances: 4 for the observation noise and 1 for the level), maximum likelihood gives $3.05$ (standard error $0.45$) and $1.45$ (standard error $0.38$).


> ⚠️ **Estimating two variances is hard.** The estimates are in the right region (3.05 for 4 and 1.45 for 1) but with **large standard errors** (the observation variance is underestimated by about two standard errors): from the series alone, the share of "measurement noise" and that of the "true drift" of the level are hard to separate, like $\varphi$ and $\theta$ in 4.2.3. Only the **ratio** $q=\sigma_\eta^2/\sigma_\varepsilon^2$ governs the behavior of the filter (we see this below), which limits the effect of this uncertainty on the forecasts.

### 4.5.4 Steady state and exponential smoothing

Once the filter has run long enough, the gain $K_t$ **settles** at a value $K_\infty$. Let us compute it for $\sigma_\varepsilon^2=4$ and $\sigma_\eta^2=1$: in the steady state, the predicted variance $p=P_{t+1|t}$ satisfies $p=\dfrac{p\,\sigma_\varepsilon^2}{p+\sigma_\varepsilon^2}+\sigma_\eta^2$. Multiplying by $p+4$: $p(p+4)=4p+(p+4)$, that is $p^2-p-4=0$, hence $p=\dfrac{1+\sqrt{17}}2\approx2.562$ and $K_\infty=\dfrac p{p+4}\approx0.390$.

Now, once $K$ is constant, the update becomes $a_{t|t}=a_{t-1|t-1}+K\,(y_t-a_{t-1|t-1})=K\,y_t+(1-K)\,a_{t-1|t-1}$: exactly **simple exponential smoothing** with parameter $\alpha=K_\infty$ (the exponential moving average that forecasters know well). Exponential smoothing is therefore the Kalman filter of a local level in its steady state. A numerical check on the simulated series confirms it.


The gain converges to its theoretical value, and exponential smoothing with $\alpha=0.39$ **is** the Kalman filter once the steady state is reached (a gap of the order of $10^{-7}$). The faster the level moves relative to the noise (large $q$), the larger $K_\infty$: the filter quickly "forgets" the past.

### 4.5.5 A structural model for the shop's sales

The appeal of state space models is that they **put together** components we understand: a level, a slope, a season, explanatory variables. This is called a **structural model**. For our sales (in logarithms, 96 training months), let us take a level, a slope, a season of period 12 and the variables `promo` and `covid`. To begin with, let the slope evolve randomly (the classic *local linear trend*):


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


The estimated variance and effects are shown above; over the 24 test months, the structural model has an error (RMSE on the log scale) of $0.082$ and a bias of $-0.036$: this error lies between that of model B (0.074) and those of models A and C (about 0.10). It estimates the promotion effect at about $+0.11$ and the COVID effect at about $-0.53$, values close to those of 4.2. Let us look at the components that we can **read** in this model: the level (the series without its season, promotions and COVID) and the seasonal profile.


![Left: the logarithm of revenue (gray) and the level estimated by the Kalman filter (violet), without the season, the promotions or COVID. Right: the estimated seasonal profile, with the December peak and the January dip.](figures/ch04-structural.png)

The estimated seasonal profile gives $+59\%$ in December and $-38\%$ in January relative to the level. Notice that the level still moves from month to month: without an irregular term, this model puts all the noise into the level instead of removing it.

### 4.5.6 Filling a gap: missing data

A decisive strength of the Kalman filter is that it handles **missing observations** with no tinkering: at a date without a measurement, it only predicts (the uncertainty grows), and **smoothing** (which also uses the future) reconstructs the missing value with its uncertainty interval. A realistic case: the owner's books have lost the sales from **March to August 2022**. We erase these six months from the training series (we know the true values, so we can check), fit the model on what is left, then **reconstruct** the missing months. Here are the results (logarithm of revenue), with the Kalman uncertainty interval and, for comparison, two model-free methods (linear interpolation, and "same month last year" corrected for yearly growth):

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


## 4.6 ➕ Going further: Prophet and modern forecasting libraries

> 🧭 **Optional section.** It answers a question many readers ask: "What about the fashionable libraries that do everything in three lines?". The answer comes in three parts: understand what they **really** do (4.6.1 and 4.6.2), **evaluate them honestly** like the others (4.6.3), and know where to look next (4.6.4).

### 4.6.1 Prophet: the idea

**Prophet** is a forecasting library published by engineers at Facebook (Taylor and Letham, 2018), designed for business series with marked seasons, holidays and trend breaks. Its model is **additive**:

$$y(t)=g(t)+s(t)+h(t)+\varepsilon_t,$$

with **$g(t)$** a **piecewise linear** trend (the slope can change at a few candidate dates, the *changepoints*, with a penalty that prevents all the breaks from being used), **$s(t)$** a seasonality described by a **Fourier series** (a sum of sines and cosines with a period of 1 year: $\sum_k a_k\sin(2\pi kt/P)+b_k\cos(2\pi kt/P)$), and **$h(t)$** the effect of events (holidays, promotions) or explanatory variables. The fit is Bayesian (the coefficients have prior distributions; the estimation is done with the Stan software), and the forecast intervals are obtained by simulation.

So there is no magic: it is a **linear regression** on well-built variables (the piecewise trend, the Fourier terms, the events), with a penalty, exactly in the spirit of chapter 1 (section 1.5: regularization). Here is the typical code, as found in the library's documentation:

```python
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


Reading the grid. With **few harmonics** ($K=1$ to $3$), the season is too smooth: a few sinusoidal waves cannot reproduce the **narrow December peak** and the January dip, and the validation error is large (from 0.18 to 0.39). More are needed: the error drops at $K=4$, then reaches its minimum at $K=6$. Now, $K=6$ harmonics on monthly data amount to **one free effect per month** (12 parameters in all, counting the constant), like the 11 dummies of 4.2.7: this is as far as the system goes. On daily data, 10 harmonics are enough to describe a detailed yearly profile; with only 12 points per year, there is nothing left to *smooth*.

Let us refit on the 96 months and forecast the 24 test months: the error (RMSE on the log scale) is $0.0801$, with a bias of $+0.017$, for a fitting error of $0.0679$ on the training data.


![A Prophet-type model written by hand: fit on the training data (violet) and forecast of the 24 test months (orange), compared with the observations (gray, then blue).](figures/ch04-fourier.png)

The model does almost as well as the best model of 4.3 on the test window (an RMSE of 0.080 against 0.074 for B, and better than A, C and the naive with drift on the log scale). What Prophet does, in the end, is not magic: it is this, with Bayesian priors, simulated intervals, and an interface that saves you from writing the design matrix.

### 4.6.3 An honest evaluation: everyone in the same contest

A newcomer must sit **the same exam** as the others, with no favors. So we add two new competitors to the rolling-origin validation of 4.3.6: the **Prophet-type model** we have just built (with the settings $K$ and $\lambda$ selected *on the training data*), and the **structural model** of 4.5.5. Same protocol as in 4.3.6 (13 origins, 12 horizons): we simply add two sets of forecasts to those of 4.3. Results, RMSE on the log scale:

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


## Chapter 4 summary

You can now:

- **describe** a time series (trend, season, noise, accident) and **decompose** it (classical method, robust STL), working on the **logarithm** when the season is proportional to the level;
- define **stationarity**, measure memory with the **autocorrelation** and the **partial autocorrelation**, and test for white noise (**Ljung-Box**) and for a unit root (**ADF**, **KPSS**) while knowing the limits of these tests (low power, a Dickey-Fuller distribution that is not normal);
- tell a **deterministic trend** from a **stochastic trend**, and avoid **over-differencing**;
- build **AR, MA, ARMA, ARIMA, SARIMA** and **SARIMAX** models, know their stationarity and invertibility conditions, follow the **Box-Jenkins** method (identification, estimation, diagnosis, forecasting) and read residual diagnostics;
- **forecast** with intervals, go from logarithms back to dollars, and **evaluate honestly**: time-based splits, simple benchmarks, MAE, RMSE, MAPE, **MASE**, block bootstrap, **rolling-origin validation**, forecast combination;
- understand that a single test set is **noisy**: the model that is best on average does not always win (4.3.8);
- (optionally) model **several series** (VAR, Granger causality, **cointegration**, spurious regression), **volatility** (GARCH), **state space models** and the **Kalman filter** (exponential smoothing, missing data), and put **Prophet** and the modern libraries in context.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.4 and exercises 4.1 to 4.13.

Chapter 5 moves to another world: no longer a series that evolves **in calendar time**, but an event whose **waiting time** we measure, with the special challenge of **censoring**: how long does a customer stay loyal, when some of them are still customers today?
