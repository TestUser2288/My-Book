## 5.2 Moving averages and simple forecasts

The owner's second question, "how much are we going to sell next December?", asks us to **forecast**. We start with the basic tool of all smoothing, the moving average, then build deliberately **simple** forecasts, and spend most of the section on what separates an analyst from a fortune-teller: **evaluating** a forecast honestly, on data the method has not seen, and saying how far off it can be.

### 5.2.1 Moving averages: smoothing in order to look

A **moving average** replaces each value with the average of its neighbors. Three versions are enough.

- The **simple moving average** ("trailing window") averages the last $w$ days, today included. It uses only the past: it is the version for **real-time monitoring**.
- The **centered moving average** averages the values around the day (for example three days before and three after). It follows the curve better, but it uses the future: it is the version for **looking back** (the one that extracts the trend in 5.1).
- The **exponential moving average** gives a weight that **decreases** with age: yesterday's value counts more than last month's. It is written recursively, $s_t=\alpha\,y_t+(1-\alpha)\,s_{t-1}$, with a parameter $\alpha$ between 0 and 1: the larger $\alpha$ is, the faster the curve reacts.

An example by hand, with $\alpha=0.5$ and three values 100, 110, and 90: we set $s_1=100$; then $s_2=0.5\times110+0.5\times100=105$; then $s_3=0.5\times90+0.5\times105=97.5$. The last smoothed value (97.5) takes all three points into account, with weights 0.5, 0.25, and 0.25 going back in time.

```python hide
s1 = 100.0; s2 = 0.5 * 110 + 0.5 * s1; s3 = 0.5 * 90 + 0.5 * s2
assert (s2, s3) == (105.0, 97.5)
assert abs(pd.Series([100, 110, 90]).ewm(alpha=0.5, adjust=False).mean().iloc[-1] - 97.5) < 1e-12
d = j.loc["2025-09-01":"2025-12-31", "revenue"]
FG.averages(j)
ma7 = d.rolling(7).mean()
NUM("sd_day", fmt(d.std(), 0)); NUM("sd_ma7", fmt(ma7.std(), 0))
NUM("ac_day", fmt(d.autocorr(1), 2)); NUM("ac_ma7", fmt(ma7.dropna().autocorr(1), 2))
```
<!--output-->
```text
figure: ch05-moving-averages.png
NUM sd_day 1,570
NUM sd_ma7 978
NUM ac_day 0.32
NUM ac_ma7 0.98
```

In pandas, each one takes a single line. (By default, `ewm` corrects the weights of the very first values; the option `adjust=False` applies exactly the formula above. After a few weeks, the two are indistinguishable.)

```python
d = j.loc["2025-09-01":"2025-12-31", "revenue"]      # daily revenue, September to December 2025
ma7 = d.rolling(7).mean()                            # simple 7-day moving average (trailing)
ma7c = d.rolling(7, center=True).mean()              # the same, centered
ewm = d.ewm(alpha=0.15).mean()                       # exponential average
```

![Daily revenue (gray) and three ways of smoothing it. The 7-day window erases the weekly pattern; the 28-day one is smoother but lags; the exponential average reacts quickly without forgetting the past.](figures/ch05-moving-averages.png)

The choice of window is a **compromise** between smoothness and lag. A window of $w$ days lags by $(w-1)/2$ days on average: 3 days for 7 days, about 14 days for 28 days (the figure shows it: the violet curve has not yet risen when December revenue is already strong). A window of **seven days** is the natural choice for daily revenue: it contains each weekday exactly once, so the weekly pattern disappears. For the exponential average, the "average age" of the data used is $(1-\alpha)/\alpha$: about 5.7 days for $\alpha=0.15$.

> ⚠️ **Pitfall: a smoothed series is no longer a series of observations.** Each value of a 7-day moving average shares six days with its neighbor: the standard deviation falls from \$1,570 (day) to \$978 (7-day average), and the correlation between two consecutive values goes from 0.32 to 0.98. This regularity is **manufactured by the smoothing**: computing a standard deviation, a correlation, or a test on a smoothed series gives an illusory precision. We smooth to **look**, and estimate on the raw data.

### 5.2.2 Baseline forecasts

To forecast is to choose a **model of the past** and extend it. Before using anything sophisticated, we build methods so simple that they can be explained in one sentence, and we make their error the **bar to clear**. A more complex method is justified only if it clearly beats the simplest of these baselines.

The protocol is that of a real forecast: we look **only at 2023 and 2024** (24 months), we forecast the twelve months of 2025, then we compare with what really happened. Six methods:

1. **Naive**: every month to come equals the last known month (December 2024). It ignores the season.
2. **Seasonal naive**: each month to come equals the same month of last year.
3. **Seasonal naive × growth**: the same month of last year, multiplied by the growth of the latest year (the ratio of the last twelve months to the twelve before).
4. **Mean of the last twelve months**: a flat value, the average of 2024.
5. **Linear trend × seasonal indices**: we deseasonalize the training series with the indices of 5.1.4 (computed on the training months only), fit a straight line, extend it, and multiply by the indices again.
6. **Holt-Winters exponential smoothing**: a model that updates a level, a slope, and seasonal coefficients every month, with weights that decrease with age (multiplicative version, with `statsmodels`).

```python
F, train, test = O.monthly_forecasts(m)         # training: 2023-2024; test: 2025; six methods
tab = O.error_table(F, train, test)             # MAE, RMSE, MAPE, MASE, and bias of each method
print(tab.round(1).to_string())
```
<!--output-->
```text
                                MAE     RMSE  MAPE %  MASE  bias %
method                                                            
naive (last month)          51330.5  54712.6    52.8  11.2    42.5
seasonal naive              11487.8  13381.1    10.2   2.5   -10.2
seasonal naive × growth      8148.3   9662.2     7.2   1.8    -6.2
mean of the last 12 months  20528.8  30337.0    16.7   4.5   -10.2
linear trend × indices       7792.3   8990.7     7.0   1.7    -6.2
Holt-Winters                 8019.8   9184.9     7.1   1.7    -6.3
```

```python hide
F, train, test = O.monthly_forecasts(m); tab = O.error_table(F, train, test)
for key, name in (("nv", "naive (last month)"), ("sn", "seasonal naive"), ("sg", "seasonal naive × growth"), ("mm", "mean of the last 12 months"), ("tl", "linear trend × indices"), ("hw", "Holt-Winters")):
    NUM(f"mae_{key}", fmt(tab.loc[name, "MAE"], 0)); NUM(f"mape_{key}", fmt(tab.loc[name, "MAPE %"])); NUM(f"bias_{key}", fmt(tab.loc[name, "bias %"])); NUM(f"mase_{key}", fmt(tab.loc[name, "MASE"], 1))
NUM("total25", fmt(test.sum(), 0)); NUM("fc_tl", fmt(F["linear trend × indices"].sum(), 0))
nc = j["order_count"].groupby(j.index.year).sum(); NUM("g_orders24", fmt((nc[2024] / nc[2023] - 1) * 100)); NUM("g_orders25", fmt((nc[2025] / nc[2024] - 1) * 100))
NUM("g_train", fmt((train.iloc[-12:].sum() / train.iloc[-24:-12].sum() - 1) * 100))
FG.forecasts(train, test, F, ["seasonal naive", "linear trend × indices", "Holt-Winters"])
```
<!--output-->
```text
NUM mae_nv 51,331
NUM mape_nv 52.8
NUM bias_nv 42.5
NUM mase_nv 11.2
NUM mae_sn 11,488
NUM mape_sn 10.2
NUM bias_sn -10.2
NUM mase_sn 2.5
NUM mae_sg 8,148
NUM mape_sg 7.2
NUM bias_sg -6.2
NUM mase_sg 1.8
NUM mae_mm 20,529
NUM mape_mm 16.7
NUM bias_mm -10.2
NUM mase_mm 4.5
NUM mae_tl 7,792
NUM mape_tl 7.0
NUM bias_tl -6.2
NUM mase_tl 1.7
NUM mae_hw 8,020
NUM mape_hw 7.1
NUM bias_hw -6.3
NUM mase_hw 1.7
NUM total25 1,324,764
NUM fc_tl 1,242,249
NUM g_orders24 5.4
NUM g_orders25 7.6
NUM g_train 4.4
figure: ch05-forecasts-2025.png
```

(The measures MAE, RMSE, MAPE, and MASE are defined in 5.2.3; for now, read the MAPE column, the average error in percent, and the bias, the error on the year's total.)

![The forecasts for 2025 (dashed) against the actual values (thick dark gray line), for three methods.](figures/ch05-forecasts-2025.png)

The lessons can be read in the table and in the figure.

- The **naive** forecast is unusable (MAPE of 52.8%): it takes December, the best month, for the level of the whole following year. Yet it is the forecast of anyone who looks at "the latest number".
- The **mean of the last twelve months** (16.7%) does not know the season. As soon as a series is seasonal, a flat method is almost always beaten.
- The **seasonal naive** forecast (10.2%) is already a good starting point: it knows the season and costs nothing. **It is off** because it assumes that 2025 will be equal to 2024.
- The three methods that add some **growth** do better: 7.2% for the seasonal naive forecast multiplied by past growth (+4.4%), 7.0% for the linear trend with indices, 7.1% for Holt-Winters. These three numbers are **close**: with 24 months of history, sophistication buys almost nothing.

Let us also look at the **bias**: the three methods with growth all underestimate 2025, by about 6% (the linear trend forecasts \$1,242,249 for the year against \$1,324,764 actually achieved). The bias is **systematic**, not random: 2025 grew by 11.4%, far more than the +4.4% observed over the last training year, because prices rose by 3% and because the number of orders grew faster than in 2024 (+7.6% against +5.4%). **No model could know this** having seen only 2023 and 2024; this is what separates an error of method from a change of regime. It is also why every MASE in the table exceeds 1: 2025 moved further away from 2024 than 2024 had from 2023. Here, we therefore compare the MASE values **with one another**.

> 💡 **Intuition.** A simple forecast is a **continuity hypothesis**: "the future will look like the past, apart from the season and the trend". When continuity breaks (a price, a competitor, an outage), all the simple methods go wrong **together**, on the same side. The analyst's role is then to say so, not to keep changing models until the error shrinks.

### 5.2.3 Evaluating a forecast honestly

A table of errors is only worth as much as the protocol that produced it. Three rules.

**Rule 1: split in time, never at random.** For independent customers, a test set can be drawn at random (Volume I, section 1.3). For a time series, shuffling the months amounts to predicting February 2025 while knowing January and March 2025: this is **temporal data leakage**. The training data must come before the test data, and **nothing** that is used to build the forecast (indices, trend, parameters) may have seen the test data.

To measure the leakage, let us recompute the "trend × indices" forecast using all 36 months for the seasonal indices (so with 2025 mixed in) instead of the 24 training months alone.

```python
idx_all = O.seasonal_indices(m)                  # indices computed with 2025 included: CHEATING
idx_train = O.seasonal_indices(train).reindex(train.index.month).values
b = np.polyfit(np.arange(24), (train / idx_train).values, 1)
f_cheat = np.polyval(b, np.arange(24, 36)) * idx_all.reindex(test.index.month).values
honest = tab.loc["linear trend × indices", "MAPE %"]
print("honest MAPE:", round(honest, 1), "% | with leakage:", round(O.mape(test, f_cheat), 1), "%")
```
<!--output-->
```text
honest MAPE: 7.0 % | with leakage: 6.0 %
```

```python hide
NUM("mape_honest", fmt(tab.loc["linear trend × indices", "MAPE %"])); NUM("mape_leak", fmt(O.mape(test, f_cheat)))
```
<!--output-->
```text
NUM mape_honest 7.0
NUM mape_leak 6.0
```

The error falls from 7.0% to 6.0%: the leakage improves the result **artificially** by letting the method see the seasons of 2025. In production, this gain would vanish.

**Rule 2: measure the error with the right ruler.** Here are four common measures, illustrated on three months with actual values $y=(100,\,120,\,80)$ and forecasts $f=(110,\,100,\,90)$: the errors (forecast minus actual) are $(+10,\,-20,\,+10)$, that is, 10, 20, and 10 in absolute value.

| Measure | Formula | Example | What it says |
|--------------------------|------------------------------|----------|------------------------------|
| **MAE** (mean absolute error) | mean of $\lvert y-f\rvert$ | 13.3 | the typical error, **in the unit** of the series (here dollars) |
| **RMSE** (root mean squared error) | $\sqrt{\text{mean of }(y-f)^2}$ | 14.1 | like the MAE, but it **punishes large errors**; always ≥ MAE |
| **MAPE** (mean absolute percentage error) | mean of $\lvert y-f\rvert/\lvert y\rvert$ | 13.1% | a **percentage**, comparable between series |
| **MASE** (mean absolute scaled error) | MAE divided by the error of a seasonal naive forecast on the training data | — | below 1: a smaller error than the baseline's on the training data |

```python hide
y3 = np.array([100, 120, 80.0]); f3 = np.array([110, 100, 90.0])
assert abs(O.mae(y3, f3) - 40 / 3) < 1e-9 and abs(O.rmse(y3, f3) - np.sqrt(200)) < 1e-9 and abs(O.mape(y3, f3) - (10 / 100 + 20 / 120 + 10 / 80) / 3 * 100) < 1e-9
NUM("ex_mae", fmt(O.mae(y3, f3))); NUM("ex_rmse", fmt(O.rmse(y3, f3))); NUM("ex_mape", fmt(O.mape(y3, f3)))
a_, b_ = np.array([100.0]), np.array([150.0]); c_, d_ = np.array([150.0]), np.array([100.0])
NUM("asym_over", fmt(O.mape(a_, b_), 0)); NUM("asym_under", fmt(O.mape(c_, d_), 0))
```
<!--output-->
```text
NUM ex_mae 13.3
NUM ex_rmse 14.1
NUM ex_mape 13.1
NUM asym_over 50
NUM asym_under 33
```

The MAPE is the most widespread measure **and the most misleading**. It explodes when the actual value is small (dividing by a day of low revenue), and it is **asymmetric**: forecasting 150 when the actual value is 100 costs 50%, but forecasting 100 when the actual value is 150 costs only 33% (we divide by the actual value). A method that underestimates is therefore favored. For a daily series, prefer the **MAE**; to compare series of different orders of magnitude, the **MASE** is safer. And whatever the measure, **state it**: "a MAPE of 7%" means nothing without the time step (day? month?) and the horizon.

**Rule 3: compare with the seasonal naive baseline.** An error of 7% looks good or bad depending on what we would have obtained with no effort. Here, the seasonal naive forecast gives 10.2%: any model that does not do clearly better has no reason to exist.

### 5.2.4 Several origins: do not judge on a single test

A single split (the whole of 2025) is a **single draw**: a method can win it by luck. We judge on firmer ground by repeating the exercise at **several origin dates**: we "stand" at a date, forecast the next 28 days with what was known on that day, compare, then move forward by one week. Over 2025, this gives 48 origins.

This time, we forecast the **daily** series at a horizon of 28 days with five methods: the 7-day seasonal naive forecast (last week repeats itself), the mean of the last four same weekdays, the same day last year, the latter multiplied by the ratio of the recent level (last 28 days) to that of the previous year, and Holt-Winters with a weekly season.

```python
y = j["revenue"]
mae_o, tot_o = O.origins(y)                    # 48 weekly origins in 2025, horizon 28 days
print(mae_o.mean().round(0).to_string())       # average daily MAE, in dollars
```
<!--output-->
```text
seasonal naive (7 days)         891.0
mean of last 4 same weekdays    802.0
same day last year              872.0
last year × recent level        897.0
Holt-Winters (7 days)           718.0
```

```python hide
NUM("n_orig", len(mae_o)); NUM("mean_day", fmt(y["2025"].mean(), 0))
keys = {"seasonal naive (7 days)": "n7", "mean of last 4 same weekdays": "m4", "same day last year": "ly", "last year × recent level": "lyr", "Holt-Winters (7 days)": "hw7"}
for name, c in keys.items():
    NUM(f"maed_{c}", fmt(mae_o[name].mean(), 0)); NUM(f"abs28_{c}", fmt(tot_o[name].abs().mean())); NUM(f"bias28_{c}", fmt(tot_o[name].mean())); NUM(f"sd28_{c}", fmt(tot_o[name].std()))
FG.origins(tot_o)
res_o = pd.DataFrame({"MAE per day ($)": mae_o.mean().round(0), "abs. error, 28 days (%)": tot_o.abs().mean().round(1), "bias, 28 days (%)": tot_o.mean().round(1), "std of error (points)": tot_o.std().round(1)})
```
<!--output-->
```text
NUM n_orig 48
NUM mean_day 3,629
NUM maed_n7 891
NUM abs28_n7 10.4
NUM bias28_n7 -3.4
NUM sd28_n7 12.8
NUM maed_m4 802
NUM abs28_m4 11.7
NUM bias28_m4 -2.7
NUM sd28_m4 16.0
NUM maed_ly 872
NUM abs28_ly 9.8
NUM bias28_ly -9.6
NUM sd28_ly 5.4
NUM maed_lyr 897
NUM abs28_lyr 7.2
NUM bias28_lyr 0.2
NUM sd28_lyr 9.0
NUM maed_hw7 718
NUM abs28_hw7 10.9
NUM bias28_hw7 -4.4
NUM sd28_hw7 12.7
figure: ch05-origins.png
```

On the total of the 28 days, here are the mean absolute error, the bias (the mean error), and the standard deviation of the error.

```python hide-code
print(res_o.to_string())
```
<!--output-->
```text
                              MAE per day ($)  abs. error, 28 days (%)  bias, 28 days (%)  std of error (points)
seasonal naive (7 days)                 891.0                     10.4               -3.4                   12.8
mean of last 4 same weekdays            802.0                     11.7               -2.7                   16.0
same day last year                      872.0                      9.8               -9.6                    5.4
last year × recent level                897.0                      7.2                0.2                    9.0
Holt-Winters (7 days)                   718.0                     10.9               -4.4                   12.7
```

![Error on the total of the next 28 days, for each of the 48 origins (the box contains half of the origins; the red line is the median).](figures/ch05-origins.png)

The verdict depends on **what we forecast**. At the scale of the day, the best method is Holt-Winters with an MAE of \$718 a day (against \$891 for the 7-day naive forecast), for an average revenue of \$3,629: the daily error remains at about 20%, which is **huge**, and which no method will reduce by much (5.2.6 shows it). At the scale of the **28-day total**, the best method is "last year × recent level", which is off by 7.2% on average (against 10.9% for Holt-Winters), because **the yearly season matters more than the weekly structure** when we add up a month.

The figure also teaches a second lesson: two methods with the **same average error** do not have the same **spread**. A forecast whose error varies from −20% to +15% depending on the origin is riskier than a forecast that is always off by 8%, even if both have the same average gap.

> ⚠️ **A word of caution.** The 48 origins are not independent: two neighboring origins (seven days apart) share 21 of the 28 days of the forecast period. The effective sample is closer to twelve origins than to 48; a difference of a few tenths of a percentage point between two methods is therefore not established.

### 5.2.5 A forecast interval, not just a number

A forecast without an interval is a promise that nobody can keep. The simplest idea, and often the best, is to use the method's **past errors**: we look at the distribution of the ratio "actual over forecast" at earlier origins, and derive an interval from it.

We apply it to the "last year × recent level" method on the 28-day total. We **calibrate** the interval on the first half of the origins (the first 24 weeks of 2025), then **check** on the second half how often the actual value falls inside. (To be strict, we should leave four weeks between the two halves, because the forecast periods overlap at the boundary.)

```python
r = 1 / (1 + tot_o["last year × recent level"] / 100)        # actual / forecast at each origin
calib, test_o = r.iloc[:24], r.iloc[24:]
low, high = calib.quantile([0.10, 0.90])                     # "80%" interval
print("interval:", round(low, 2), "to", round(high, 2), "× the forecast")
print("coverage on the second half:", round(test_o.between(low, high).mean() * 100), "%")
```
<!--output-->
```text
interval: 0.89 to 1.1 × the forecast
coverage on the second half: 79 %
```

```python hide
NUM("iv_low", fmt(low, 2)); NUM("iv_high", fmt(high, 2)); NUM("cover", fmt(test_o.between(low, high).mean() * 100, 0)); NUM("n_calib", len(calib)); NUM("n_test_o", len(test_o))
NUM("bias_calib", fmt((calib.mean() - 1) * 100)); NUM("bias_test", fmt((test_o.mean() - 1) * 100))
```
<!--output-->
```text
NUM iv_low 0.89
NUM iv_high 1.10
NUM cover 79
NUM n_calib 24
NUM n_test_o 24
NUM bias_calib -0.8
NUM bias_test 1.9
```

The "80%" interval is 0.89 to 1.10 times the forecast. The **actual coverage** on the next 24 origins is 79%, **close to the 80% we aimed for**: here, the interval holds. But let us not conclude too quickly: the actual value was on average 0.8% below the forecast over the first half, and is 1.9% above it over the second (growth was stronger toward the end of the year), and 24 origins, even independent ones, would estimate a coverage only to within some fifteen percentage points; ours overlap, so it is worse. The rule is therefore twofold: we **check** the coverage in this way, and we **widen** the interval if it is not sufficient, because the future holds regimes that the past has not known.

Exponential smoothing methods and ARIMA models also provide "theoretical" intervals, computed by formula or by simulation and based on the assumption of independent, symmetric errors. They are useful, and the same check is needed.

### 5.2.6 What no method can do: the floor set by chance

Before looking for a better method, let us ask: **what is the best possible error?** Even if we knew the expected revenue of each day perfectly, **chance** (who walks in that day, what they buy) would leave a gap that cannot be reduced. We can measure this floor: we simulate days whose average level we **know** exactly (35.5 orders on average, their number drawn from a Poisson distribution), and for each order we draw an order value at random among the real ones of 2025.

```python
o25 = orders.loc[orders["order_date"] >= "2025-01-01", "order_id"]
lines25 = lines[lines["order_id"].isin(o25)]
order_values = lines25.groupby("order_id")["amount"].sum().values       # one amount per 2025 order
rng = np.random.default_rng(0)
sim = np.array([rng.choice(order_values, rng.poisson(35.5)).sum() for _ in range(5000)])
print("spread of revenue on a day of known level:", round(sim.std() / sim.mean() * 100), "%")
print("floor MAE:", round(np.mean(np.abs(sim - sim.mean()))), "dollars")
```
<!--output-->
```text
spread of revenue on a day of known level: 22 %
floor MAE: 630 dollars
```

```python hide
cv_d = sim.std() / sim.mean() * 100; mae_d = np.mean(np.abs(sim - sim.mean()))
NUM("cv_day", fmt(cv_d, 0)); NUM("mae_floor_day", fmt(mae_d, 0)); NUM("level_sim", fmt(sim.mean(), 0))
n_month = orders[orders.order_date.str[:7] == "2025-06"].shape[0]
sm_ = np.array([rng.choice(order_values, rng.poisson(n_month)).sum() for _ in range(3000)])
NUM("n_month_jun", n_month); NUM("cv_month", fmt(sm_.std() / sm_.mean() * 100)); NUM("mape_floor_month", fmt(np.mean(np.abs(sm_ - sm_.mean()) / sm_) * 100))
```
<!--output-->
```text
NUM cv_day 22
NUM mae_floor_day 630
NUM level_sim 3,627
NUM n_month_jun 1000
NUM cv_month 4.1
NUM mape_floor_month 3.2
```

A day of known level fluctuates by **22%** around its expected value, which means a mean absolute error that **cannot be reduced** of about **\$630** a day, for an average revenue of \$3,627. Our best daily method (Holt-Winters, \$718 on average over the origins) is **very close to this floor** (less than a hundred dollars away): there is almost nothing to gain from refining it. At the scale of the month (1,000 orders in June 2025), the spread falls to 4.1%, and the floor of the mean absolute error to about **3.2%**. Our monthly forecasts are between 7.0% and 7.2%: the gap to the floor (around 4 percentage points) comes mostly from the **change of regime** of 2025 (higher prices, orders growing faster), which the 24 months of history could not anticipate.

> ✅ **Key takeaways.**
> - A **moving average** smooths in order to look; it lags by $(w-1)/2$ periods and is not suited to statistical estimation.
> - A good forecast starts with **simple baselines** (seasonal naive, seasonal naive × growth); a sophisticated method must **clearly beat** them.
> - We evaluate on data that come **after** the training data, without leakage, with a suitable measure (MAE first; MAPE with caution), and at **several origins** when possible.
> - A forecast is given with an **interval**, checked on origins that were not used to calibrate it.
> - Chance sets a **floor on the error**: by day, about 22%; by month, a few percent. A method that comes close to it is good enough.

> 📒 **Practice.** Workbook, chapter 5: applications 5.5 to 5.7 and exercises 5.7 to 5.10.
