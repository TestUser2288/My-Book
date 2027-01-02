## 3.2 Simple predictive models

This section builds **two complete models** on the shop's data, with the same discipline: ask the question precisely, separate **by time** what is used to build from what is used to judge, compare with a naive baseline, and put a number on the uncertainty. **Case A** (this part) answers "how many orders in January?"; **case B** (sections 3.2.6 to 3.2.13) answers "which customers will buy again within 90 days?".

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch03 as O
import figs_ch03 as F
import statsmodels.api as sm
import statsmodels.formula.api as smf
```

### 3.2.1 Case A: how many orders in January?

The series to forecast is the shop's **monthly series of orders**: thirty-six values, from January 2023 to December 2025. Here are the three Januaries.

```python
m = d["M"]
print({str(k): int(v) for k, v in m[m.index.month == 1].items()})
g24, g25 = m["2024-01"] / m["2023-01"] - 1, m["2025-01"] / m["2024-01"] - 1
print(f"growth: {g24:.1%}, then {g25:.1%}")
```
<!--output-->
```text
{'2023-01': 785, '2024-01': 882, '2025-01': 963}
growth: 12.4%, then 9.2%
```

```python hide
assert [int(v) for v in m[m.index.month == 1].values] == [785, 882, 963]
```

January is a slow month (the figure in section 3.2.5 shows the December peak, then the fall), and it grows from one year to the next. The model we build must therefore know **at least three things**: the season, the trend, and the winter sales (which take up a good part of January, from the 8th to the 28th, every year).

It remains to decide **how we will judge** the model. We cannot, as in an ordinary analysis, fit it on the thirty-six months and then measure its error on those same thirty-six months: it would have "seen" the answers. We proceed by **rolling origin**. At the end of each month of a test period (here, December 2024 to November 2025), we act **as if** it were that day: we use only the data already known, we forecast the next month (and, separately, the third month ahead), then we compare with what actually happened. This gives twelve forecasts at one month and ten at three months, each made **without knowing the answer**.

> 💡 **Intuition.** The rolling origin replays the past like a movie: at each frame, the model sees only what came before. It is the only honest way to judge a forecast, because it is exactly the situation in which it will be used.

### 3.2.2 Four baselines, from the crudest to the finest

Never start with the complicated model. First line up simple methods, each finer than the one before, and see what each refinement brings.

1. **Naive**: next month will be like this month. (No season.)
2. **Seasonal**: next month will be like the same month last year. (The season, not the growth.)
3. **Seasonal × growth**: the same month last year, multiplied by the growth of the last twelve months over the twelve before. (The season and the trend.)
4. **Holt-Winters** (exponential smoothing): three quantities updated month after month, a **level**, a **trend**, and a **seasonal index**, each smoothed by giving more weight to recent observations. It is the "all in one" method of time series forecasting; it takes one line of statsmodels.

Let us work out the third by hand for **January 2025**, as of December 31, 2024: the growth of 2024 over 2023, then January 2024 multiplied by that growth.

```python
total23, total24 = m["2023"].sum(), m["2024"].sum()
g = total24 / total23
print(f"growth of 2024 over 2023: {g - 1:.1%}")
print("January 2025 forecast:", round(m["2024-01"] * g), "| actual:", int(m["2025-01"]))
```
<!--output-->
```text
growth of 2024 over 2023: 5.4%
January 2025 forecast: 929 | actual: 963
```

```python hide
assert round((g - 1) * 100, 1) == 5.4 and round(m["2024-01"] * g) == 929
```

The "seasonal × growth" forecast is 929 orders, the reality 963: a gap of 34, or 3.5%. The season already does almost all the work; growth brought the forecast closer to the truth (the plain "same month last year" gave 882, which is 81 too few).

### 3.2.3 A count model that knows the calendar

The four methods above know only **one number per month**. But we know much more: how many Saturdays (a strong day) and Sundays (a weak day) the month has, how many days of sales it contains, and what those days are worth. A **count model** at the level of the **day** uses all of this; we then add up the days of the month.

The number of orders in a day is a **count**: a whole number, zero or more, whose effects are **multiplicative** (the sales add a percentage, not a fixed number; Volume III, section 3.1.5). **Poisson** regression with a log link is made for this:

$$\log E[\text{orders of the day}] = \text{month effect} + \text{weekday effect} + b \times \text{promotion} + c \times \text{trend}.$$

The coefficient $b$ reads as a percentage (section 3.1.2); the forecast for a month is the **sum** of the expected values of its days. Only variables **known in advance** appear: the month, the day of the week, the sales calendar (set for the same dates every year), and the trend. Neither rain nor advertising is included: the first is not known in advance, the second depends on a budget that has not been set for January.

Here is the forecast of January 2025 made on December 31, 2024: we fit on the **earlier** days, predict the 31 days to come, and add them up.

```python
j = d["j"]
jan25 = pd.Period("2025-01")
past, future = j[j["per"] < jan25], j[j["per"] == jan25]     # known on 2024-12-31, then to forecast
mod = smf.glm("order_count ~ C(month) + C(dow) + promo_active + t", past,
              family=sm.families.Poisson()).fit()
print("January 2025 forecast:", round(mod.predict(future).sum()), "| actual:", int(m["2025-01"]))
```
<!--output-->
```text
January 2025 forecast: 911 | actual: 963
```

```python hide
assert round(mod.predict(future).sum()) == 911
```

Forecast 911, actual 963: 52 too few, or 5.4%. **This time, the finer method is further off than the previous one** (929). One month proves nothing: that is precisely why we judge on twelve origins, not on one.

> ⚠️ **Pitfall.** Choosing a model because it forecast **one** month well is choosing at random. Even a very good model is off by 5% in some months; even a bad one has a month where it is spot on. Judge on all the origins together, with an average measure of error.

### 3.2.4 Judging by rolling origin

Three measures sum up the errors of a series of forecasts $\hat y_i$ against the actual values $y_i$:

> 📐 **The three measures.**
> - **MAE** (mean absolute error): $\frac1n\sum|\hat y_i-y_i|$, in the unit of the series (here, orders).
> - **MAPE** (mean absolute percentage error): $\frac1n\sum\frac{|\hat y_i-y_i|}{y_i}\times100$: comparable between series of different sizes, but unstable if the series gets close to zero.
> - **Bias**: $\frac1n\sum(\hat y_i-y_i)$: the average error **with its sign**. A negative bias means that we forecast too low on average.
>
> Two models with the same MAE can have opposite biases, and bias is the easiest thing to correct: so always look at it.

Let us compute them for the five methods, first at a one-month horizon, then at three months. The function `rolling_origins` replays the twelve (then ten) origins; its code is hidden because it only repeats, for each origin, what we have just done by hand once.

```python hide
R = O.rolling_origins(d)
t1, t3 = O.metrics(R[R["h"] == 1]), O.metrics(R[R["h"] == 3])
assert len(R[R["h"] == 1]) == 12 and len(R[R["h"] == 3]) == 10
assert [round(v, 1) for v in t1["MAE"]] == [210.7, 80.8, 46.9, 40.3, 34.7]
assert [round(v, 1) for v in t3["MAPE (%)"]] == [27.3, 7.5, 5.3, 5.3, 3.4]
```

```python
print("One-month horizon (12 forecasts)")
print(O.metrics(R[R["h"] == 1]).drop(columns="n").round(1))
```
<!--output-->
```text
One-month horizon (12 forecasts)
                                   MAE  MAPE (%)  bias
naive (previous month)           210.7      19.9 -13.5
seasonal (same month last year)   80.8       7.3 -76.2
seasonal × growth                 46.9       4.5 -25.5
Holt-Winters                      40.3       4.1 -32.0
Poisson regression                34.7       3.4 -14.0
```

```python
print("Three-month horizon (10 forecasts)")
print(O.metrics(R[R["h"] == 3]).drop(columns="n").round(1))
```
<!--output-->
```text
Three-month horizon (10 forecasts)
                                   MAE  MAPE (%)   bias
naive (previous month)           320.1      27.3 -111.7
seasonal (same month last year)   86.0       7.5  -80.6
seasonal × growth                 57.7       5.3  -32.7
Holt-Winters                      58.2       5.3  -50.9
Poisson regression                35.3       3.4  -12.7
```

![The twelve one-month forecasts for 2025. The naive forecast copies the previous month and misses every turn; the regression that knows the calendar follows the actual curve closely.](figures/ch03-baselines.png)

```python hide
F.fig_baselines(R, d["M"])
```
<!--output-->
```text
figure: ch03-baselines.png
```

Several things can be read in these tables.

- **Each refinement brings something, and less each time.** Moving from naive (MAE 211) to seasonal (81) cuts the error by more than half; adding growth (47) reduces it by about another 40%; the Poisson regression (35) saves one more quarter. The regression has an average error of 3.4%, against 19.9% for the naive method and 7.3% for the seasonal one.
- **The horizon penalizes the methods that extend the latest value and spares those that know the calendar.** At three months, the naive method goes up to a 27% error and Holt-Winters from 4.1% to 5.3%; the regression stays at 3.4%, because its information (the calendar) does not age.
- **The bias is negative everywhere** (from −14 to −76 orders a month at a one-month horizon): all the methods forecast too low, because the shop is **growing** and a method that looks backward does not follow quite fast enough. The regression's bias is small (−14 orders a month, a little over 1%).

But be careful: twelve origins is not many. Let us count the months in which the regression beats Holt-Winters:

```python
one = R[R["h"] == 1]
a = (one["Poisson regression"] - one["actual"]).abs()
b = (one["Holt-Winters"] - one["actual"]).abs()
print("the regression beats Holt-Winters in", int((a < b).sum()), "months out of", len(a))
```
<!--output-->
```text
the regression beats Holt-Winters in 7 months out of 12
```

```python hide
assert int((a < b).sum()) == 7
```

Seven months out of twelve: barely better than a coin toss, and far from **proving** that the two methods differ (seven out of twelve, or better, would happen more than one time in three if they were equivalent). To decide between two models this close, you would need more origins, or another reason: simplicity, ease of explanation, the ability to set up a scenario ("without the sales"). Here the regression has one, and it is decisive: it knows what a promotion is, and Holt-Winters does not.

> 🧪 **What the built-in truth said.** The recipe behind the data is indeed: monthly season × day of the week × a trend of 6% a year × a promotion of +18% × weather. The Poisson regression therefore has **the right form**, an advantage you do not always have in real life: on real data, the gap with a seasonal baseline is often smaller. The right reflex does not change: **compare with the baseline and keep only what wins**.

### 3.2.5 One forecast, one range, two scenarios

We can now answer the owner. The model is fitted on the thirty-six months, the calendar of January 2026 is known (the sales are planned from January 8 to 28, as in the three previous years), and we add up the thirty-one days. We also compute the **scenario without the sales**, since the decision to keep them belongs to the owner.

```python
f_with, final_model = O.forecast_month(d, "2026-01")
f_without, _ = O.forecast_month(d, "2026-01", promo_scenario=False)
err = R["actual"] / R["Poisson regression"] - 1           # past relative errors (22 forecasts)
low, high = f_with * (1 + err.quantile(0.10)), f_with * (1 + err.quantile(0.90))
print(f"with the sales: {f_with:,.0f} (range {low:,.0f} to {high:,.0f})"
      f" | without the sales: {f_without:,.0f}")
```
<!--output-->
```text
with the sales: 1,014 (range 979 to 1,059) | without the sales: 901
```

```python hide
assert (round(f_with), round(low), round(high), round(f_without)) == (1014, 979, 1059, 901)
F.fig_january(d, f_with, f_without, low, high)
```
<!--output-->
```text
figure: ch03-january-2026.png
```

The **range** comes from the past errors of the same model: we apply to the forecast the 10th and 90th percentiles of the relative errors observed over the 22 forecasts of the rolling origin (12 at one month, 10 at three months). If the future behaves like the past, it therefore contains about eight outcomes out of ten. It is an **honest but modest** range: it rests on only 22 errors, and it ignores any event that did not occur during the period (a website outage lasting several days, for example; Volume III, chapter 1).

![Forecast for January 2026: about a thousand orders with the winter sales, about a hundred fewer without. The vertical bar is the range estimated from past errors.](figures/ch03-january-2026.png)

The note that goes to the owner is a few lines long, numbers and conditions included:

> *January 2026: about 1,010 orders, probably between 980 and 1,060, **if** the winter sales run from January 8 to 28 as they do every year. Without the sales: about 900. For the teams, plan capacity for about 1,045 orders (the forecast plus 3%, because a shortage costs more than a surplus). We will know in early February whether the forecast was right; I will write to you with the gap.*

This note contains **everything a forecast should contain**: a number, a range, the assumptions it depends on, a decision rule, and the date when the error will be measured. The last line matters: it turns a statement into a **commitment that can be checked**, and that is what builds trust over time.

> ✅ **Key takeaways from case A.** Judge a forecast by **rolling origin** (MAE, MAPE, and bias, at several horizons), against finer and finer **baselines**. A model that knows the **calendar** (days, months, planned promotions) wins clearly here over the seasonal baselines; state it with **a range drawn from its past errors** and the **assumptions** it depends on. One month does not judge a model, and neither do twelve origins when the gap is small.

> 📒 **Practice.** Workbook, chapter 3: applications 3.2 and 3.3, exercises 3.4 and 3.5.
