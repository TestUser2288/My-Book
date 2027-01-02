# Chapter 5: Time Series and Trend Analysis — exercises and applications

> 🧭 **This workbook chapter** extends chapter 5 of the book. The **applications** are small guided studies of the shop's revenue (the daily series from 2023 to 2025, its incidents, its channels); you redo them step by step, then answer the "Your turn" questions. The **exercises** are marked ⭐ (direct), ⭐⭐ (requires some thought), ⭐⭐⭐ (a longer study). The **solutions** give the calculation by hand when there is one, then the code. The data are **simulated** and their truth is built in (see the book).

A first cell loads the libraries and the data; the following cells reuse the names defined there.

```python
import os, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import statsmodels.api as sm, statsmodels.formula.api as smf
import tools_ch05 as O

j, m = O.load()                          # j: daily revenue with tax (and orders); m: monthly revenue
y = j["revenue"]
lines, orders = O.read("order_lines.csv"), O.read("orders.csv")
print(len(j), "days,", len(m), "months | 2025 revenue:", round(y["2025"].sum()), "dollars")
```
<!--output-->
```text
1096 days, 36 months | 2025 revenue: 1324764 dollars
```

```python hide
def fmt(x, nd=1):
    return f"{x:,.{nd}f}"

def NUM(key, value):
    print("NUM", key, value)
```

## Applications

### Application 5.1 — Components and comparison with last year (sections 5.1.1 to 5.1.3)

**Goal.** Compare 2025 revenue with that of 2024 in three ways, and see why two of them mislead.

**Step 1: month over month and year over year.** For each month of 2025, we compute the change from the previous month and from the same month of 2024.

```python
mom = (m.pct_change() * 100)["2025"]                      # month over month
yoy = (m["2025"].values / m["2024"].values - 1) * 100     # same month, last year
print("month over month: from", round(mom.min(), 1), "to", round(mom.max(), 1), "%")
print("year over year: from", round(yoy.min(), 1), "to", round(yoy.max(), 1), "%")
```
<!--output-->
```text
month over month: from -43.3 to 27.8 %
year over year: from -1.2 to 18.5 %
```

**Step 2: the rolling twelve-month growth.** We add up the last twelve months and compare them with the sum of the twelve months before.

```python
r12 = m.rolling(12).sum()
rolling = ((r12 / r12.shift(12) - 1) * 100).dropna()
print(rolling.iloc[[0, 6, 11]].round(1).to_string())
```
<!--output-->
```text
date
2024-12-01    4.4
2025-06-01    5.0
2025-11-01    9.2
```

```python hide
NUM("a1_mom_min", fmt(mom.min())); NUM("a1_mom_max", fmt(mom.max())); NUM("a1_yoy_min", fmt(yoy.min())); NUM("a1_yoy_max", fmt(yoy.max()))
NUM("a1_g0", fmt(rolling.iloc[0])); NUM("a1_g6", fmt(rolling.iloc[6])); NUM("a1_g11", fmt(rolling.iloc[11])); NUM("a1_dates", f"{rolling.index[0]:%Y-%m}, {rolling.index[6]:%Y-%m}, and {rolling.index[11]:%Y-%m}")
```
<!--output-->
```text
NUM a1_mom_min -43.3
NUM a1_mom_max 27.8
NUM a1_yoy_min -1.2
NUM a1_yoy_max 18.5
NUM a1_g0 4.4
NUM a1_g6 5.0
NUM a1_g11 9.2
NUM a1_dates 2024-12, 2025-06, and 2025-11
```

**Reading the result.** The month-over-month change ranges from -43.3% to 27.8%: it mostly measures the season. The year-over-year change ranges from -1.2% to 18.5%: the season is set aside, but the monthly noise remains. The rolling twelve-month growth is readable and shows the acceleration: 4.4%, 5.0%, then 9.2% in December 2024, June 2025, and November 2025.

**Your turn.** Redo step 2 for the Website channel alone (the function `O.revenue_by_channel()` returns the monthly revenue, one column per channel). Is the rolling growth of the Website at the end of 2025 above or below that of the whole? By how much?

### Application 5.2 — Seasonal indices and decomposition (sections 5.1.4 and 5.1.5)

**Goal.** Compute the quarterly seasonal indices by hand, then compare them with those of `seasonal_decompose`.

**Step 1: the moving average centered over four quarters.** For quarters, the centered average takes 0.5 times the two end quarters and 1 times the three middle ones, all divided by 4.

```python
q = m.resample("QS").sum()
ma = (0.5 * q.shift(2) + q.shift(1) + q + q.shift(-1) + 0.5 * q.shift(-2)) / 4
ratios = (q / ma).dropna()
print(ratios.round(3).to_string())
```
<!--output-->
```text
date
2023-07-01    0.930
2023-10-01    1.312
2024-01-01    0.769
2024-04-01    1.001
2024-07-01    0.920
2024-10-01    1.279
2025-01-01    0.806
2025-04-01    0.959
Freq: QS-JAN
```

**Step 2: average by quarter and normalize.**

```python
by_q = ratios.groupby(ratios.index.quarter).mean()
iq = by_q / by_q.mean()
print(iq.round(3).to_dict(), "| mean:", round(iq.mean(), 3))
```
<!--output-->
```text
{1: 0.79, 2: 0.983, 3: 0.928, 4: 1.299} | mean: 1.0
```

**Step 3: compare with `seasonal_decompose` on the months.** We then group the monthly indices by quarter.

```python
from statsmodels.tsa.seasonal import seasonal_decompose
dm = seasonal_decompose(m, model="multiplicative", period=12)
idx_m = dm.seasonal.iloc[:12]; idx_m.index = range(1, 13)
print({t: round(float(idx_m[[3 * t - 2, 3 * t - 1, 3 * t]].mean()), 3) for t in range(1, 5)})
```
<!--output-->
```text
{1: 0.789, 2: 0.984, 3: 0.926, 4: 1.3}
```

```python hide
for i in range(1, 5):
    NUM(f"a2_iq{i}", fmt(iq[i], 3))
NUM("a2_n_ratios", len(ratios))
mt = {t: idx_m[[3 * t - 2, 3 * t - 1, 3 * t]].mean() for t in range(1, 5)}
for t in range(1, 5):
    NUM(f"a2_mt{t}", fmt(mt[t], 3))
```
<!--output-->
```text
NUM a2_iq1 0.790
NUM a2_iq2 0.983
NUM a2_iq3 0.928
NUM a2_iq4 1.299
NUM a2_n_ratios 8
NUM a2_mt1 0.789
NUM a2_mt2 0.984
NUM a2_mt3 0.926
NUM a2_mt4 1.300
```

**Reading the result.** The eight ratios give the quarterly indices 0.790, 0.983, 0.928, and 1.299; grouping the monthly indices of `seasonal_decompose` by quarter, we find 0.789, 0.984, 0.926, and 1.300: the two calculations tell of the same season, except that the months of one quarter have different indices (grouping the months loses detail).

**Your turn.** Add the December index to step 3. Which quarter "loses" the most detail when the months are grouped?

### Application 5.3 — Calendar and trend (sections 5.1.6 and 5.1.7)

**Goal.** Measure the weekday effect, then the trend of deseasonalized revenue with its interval.

**Step 1: the weekday index.**

```python
dow = y.groupby(y.index.dayofweek).mean()
di = dow / dow.mean()
print(di.round(2).to_dict())                     # 0 = Monday ... 6 = Sunday
```
<!--output-->
```text
{0: 0.97, 1: 0.88, 2: 0.93, 3: 0.99, 4: 1.17, 5: 1.39, 6: 0.66}
```

**Step 2: the trend with robust errors.** We deseasonalize with the monthly indices, then fit a straight line to the logarithm.

```python
idx = O.seasonal_indices(m)
deseas = m / idx.reindex(m.index.month).values
t = np.arange(len(m)) / 12
reg = sm.OLS(np.log(deseas.values), sm.add_constant(t)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
growth, interval = (np.exp(reg.params[1]) - 1) * 100, (np.exp(reg.conf_int()[1]) - 1) * 100
print(round(growth, 1), "% a year; interval:", np.round(interval, 1))
```
<!--output-->
```text
8.2 % a year; interval: [ 6.4 10. ]
```

**Step 3: the same regression, without the correction for autocorrelation.** We compare the widths of the intervals.

```python
reg0 = sm.OLS(np.log(deseas.values), sm.add_constant(t)).fit()
width = lambda r: round(float(np.diff(r.conf_int()[1])[0]) * 100, 1)
print("width of the interval: ordinary", width(reg0), "| robust", width(reg), "(log points × 100)")
```
<!--output-->
```text
width of the interval: ordinary 3.1 | robust 3.3 (log points × 100)
```

```python hide
NUM("a3_sat", fmt(di[5], 2)); NUM("a3_sun", fmt(di[6], 2)); NUM("a3_fri", fmt(di[4], 2))
NUM("a3_trend", fmt((np.exp(reg.params[1]) - 1) * 100)); lo, hi = (np.exp(reg.conf_int()[1]) - 1) * 100; NUM("a3_lo", fmt(lo)); NUM("a3_hi", fmt(hi))
NUM("a3_width_ols", fmt(float(np.diff(reg0.conf_int()[1])[0]) * 100)); NUM("a3_width_hac", fmt(float(np.diff(reg.conf_int()[1])[0]) * 100))
```
<!--output-->
```text
NUM a3_sat 1.39
NUM a3_sun 0.66
NUM a3_fri 1.17
NUM a3_trend 8.2
NUM a3_lo 6.4
NUM a3_hi 10.0
NUM a3_width_ols 3.1
NUM a3_width_hac 3.3
```

**Reading the result.** Saturday weighs 1.39, Friday 1.17, and Sunday 0.66 times an average day. The trend is 8.2% a year (6.4% to 10.0%). The interval of the ordinary regression is 3.1 log points wide, that of the robust regression 3.3: the correction for autocorrelation widens the interval, which is honest.

**Your turn.** Redo step 2 on the monthly number of orders rather than on revenue. Is the growth closer to the built-in truth (6% a year)? Why?

### Application 5.4 — Finding the incidents (section 5.1.8)

**Goal.** Detect abnormal days, then judge the detection with the built-in truth.

**Step 1: the exact duplicates.**

```python
ji = O.days(incidents=True)
print("duplicated dates:", ji.index[ji.index.duplicated()].strftime("%Y-%m-%d").tolist())
```
<!--output-->
```text
duplicated dates: ['2025-10-20']
```

**Step 2: the robust z-score, at several thresholds.** We compare the flagged days with the real incidents (the truth is opened only here).

```python
z = O.robust_residuals(ji)
v = O.read("truth_incidents.csv", parse_dates=["date"])
stat = set(v["date"]) - {pd.Timestamp("2025-10-20")}                 # the duplicate is found in step 1
for s in (3, 3.5, 4):
    f = set(z[z.abs() > s].index)
    print(f"threshold {s}: {len(f)} flagged | real {len(f & stat)} | false alarms {len(f - stat)}")
```
<!--output-->
```text
threshold 3: 18 flagged | real 7 | false alarms 11
threshold 3.5: 8 flagged | real 4 | false alarms 4
threshold 4: 3 flagged | real 2 | false alarms 1
```

**Step 3: correct the entry error.** We replace the most extreme day with its expected value (the median of the neighboring same weekdays) and look at the effect on the month.

```python
day = z.abs().idxmax(); month = day.strftime("%Y-%m")
yi = ji[~ji.index.duplicated()]["revenue"].asfreq("D")
neighbors = yi[[day + pd.Timedelta(days=7 * k) for k in (-4, -3, -2, -1, 1, 2, 3, 4)]]
yc = yi.copy(); yc[day] = neighbors.median()
print(day.date(), "| entered value:", round(yi[day]), "dollars | corrected value:", round(yc[day]), "dollars")
print("revenue of the month: before", round(yi[month].sum()), "after", round(yc[month].sum()))
```
<!--output-->
```text
2025-09-09 | entered value: 30983 dollars | corrected value: 2773 dollars
revenue of the month: before 141337 after 113127
```

```python hide
for s, c in ((3, "30"), (3.5, "35"), (4, "40")):
    f = set(z[z.abs() > s].index); NUM(f"a4_flag{c}", len(f)); NUM(f"a4_true{c}", len(f & stat)); NUM(f"a4_false{c}", len(f - stat))
NUM("a4_day", f"{day:%Y-%m-%d}"); NUM("a4_entered", fmt(yi[day], 0)); NUM("a4_corr", fmt(yc[day], 0))
NUM("a4_month_before", fmt(yi[month].sum(), 0)); NUM("a4_month_after", fmt(yc[month].sum(), 0)); NUM("a4_nstat", len(stat))
```
<!--output-->
```text
NUM a4_flag30 18
NUM a4_true30 7
NUM a4_false30 11
NUM a4_flag35 8
NUM a4_true35 4
NUM a4_false35 4
NUM a4_flag40 3
NUM a4_true40 2
NUM a4_false40 1
NUM a4_day 2025-09-09
NUM a4_entered 30,983
NUM a4_corr 2,773
NUM a4_month_before 141,337
NUM a4_month_after 113,127
NUM a4_nstat 7
```

**Reading the result.** At the thresholds of 3, 3.5, and 4, we flag 18, 8, and 3 days, of which 7, 4, and 2 are real incidents (out of 7): a lower threshold finds more incidents but raises 11 false alarms instead of 1. The most extreme day is September 9, 2025 (entered as \$30,983, corrected to \$2,773): the correction brings the month from \$141,337 down to \$113,127.

**Your turn.** Which threshold would you choose if a false alarm costs 10 minutes of checking and a missed incident 2 hours? Justify your answer with the table above.

### Application 5.5 — Moving averages and lag (section 5.2.1)

**Goal.** Check with numbers that a trailing moving average lags by $(w-1)/2$ days, and measure the effect of smoothing.

**Step 1: the trailing average and the centered average.**

```python
d = y["2025-09-01":]
trailing = d.rolling(7).mean()
centered = d.rolling(7, center=True).mean()
shifted = trailing.shift(-3).dropna()
print("trailing average = centered average shifted by 3 days:", np.allclose(shifted, centered.loc[shifted.index]))
```
<!--output-->
```text
trailing average = centered average shifted by 3 days: True
```

**Step 2: the window and the variability.** We compare the standard deviation of smoothed revenue for several windows.

```python
print({w: round(d.rolling(w).mean().std()) for w in (1, 7, 14, 28)})
```
<!--output-->
```text
{1: 1570, 7: 978, 14: 924, 28: 844}
```

**Step 3: the exponential average.** We look at the average age of the data for several values of α.

```python
for a in (0.05, 0.15, 0.5):
    sd = d.ewm(alpha=a).mean().std()
    print("α =", a, "| average age:", round((1 - a) / a, 1), "days | standard deviation:", round(sd))
```
<!--output-->
```text
α = 0.05 | average age: 19.0 days | standard deviation: 719
α = 0.15 | average age: 5.7 days | standard deviation: 930
α = 0.5 | average age: 1.0 days | standard deviation: 1144
```

```python hide
ok = np.allclose(shifted, centered.loc[shifted.index])
NUM("a5_equal", "yes" if ok else "no")
sds = {w: d.rolling(w).mean().std() for w in (1, 7, 14, 28)}
for w in sds:
    NUM(f"a5_sd{w}", fmt(sds[w], 0))
```
<!--output-->
```text
NUM a5_equal yes
NUM a5_sd1 1,570
NUM a5_sd7 978
NUM a5_sd14 924
NUM a5_sd28 844
```

**Reading the result.** The equality holds (`True`): today's trailing average is the centered average of **three days ago**. The longer the window, the lower the standard deviation: \$1,570 by day, \$978 over 7 days, \$924 over 14 days, \$844 over 28 days; the price to pay is the lag.

**Your turn.** Which window would you choose to monitor, in real time, the revenue of a shop open every day? And to detect the start of a promotion in less than three days?

### Application 5.6 — Forecasting 2025 from 2023-2024 (sections 5.2.2 and 5.2.3)

**Goal.** Compare six methods on the twelve months of 2025 and measure the effect of data leakage.

**Step 1: the six methods and their errors.**

```python
F, train, test = O.monthly_forecasts(m)
tab = O.error_table(F, train, test)
print(tab[["MAE", "MAPE %", "bias %"]].round(1).to_string())
```
<!--output-->
```text
                                MAE  MAPE %  bias %
method                                             
naive (last month)          51330.5    52.8    42.5
seasonal naive              11487.8    10.2   -10.2
seasonal naive × growth      8148.3     7.2    -6.2
mean of the last 12 months  20528.8    16.7   -10.2
linear trend × indices       7792.3     7.0    -6.2
Holt-Winters                 8019.8     7.1    -6.3
```

**Step 2: the same method, with leakage.** We compute the seasonal indices on all 36 months instead of 24.

```python
idx_all = O.seasonal_indices(m)
idx_train = O.seasonal_indices(train).reindex(train.index.month).values
b = np.polyfit(np.arange(24), (train / idx_train).values, 1)
f_cheat = np.polyval(b, np.arange(24, 36)) * idx_all.reindex(test.index.month).values
honest = tab.loc["linear trend × indices", "MAPE %"]
print("honest MAPE:", round(honest, 1), "| with leakage:", round(O.mape(test, f_cheat), 1))
```
<!--output-->
```text
honest MAPE: 7.0 | with leakage: 6.0
```

**Step 3: toward a forecast interval.** We take the actual/forecast ratio of the twelve months for the "trend × indices" method and look at its spread.

```python
r = (test.values / F["linear trend × indices"])
print("actual/forecast ratio: from", round(r.min(), 2), "to", round(r.max(), 2), "| mean", round(r.mean(), 2))
```
<!--output-->
```text
actual/forecast ratio: from 0.95 to 1.14 | mean 1.07
```

```python hide
for key, name in (("sn", "seasonal naive"), ("sg", "seasonal naive × growth"), ("tl", "linear trend × indices"), ("hw", "Holt-Winters")):
    NUM(f"a6_{key}", fmt(tab.loc[name, "MAPE %"]))
NUM("a6_bias", fmt(tab.loc["linear trend × indices", "bias %"])); NUM("a6_leak", fmt(O.mape(test, f_cheat)))
NUM("a6_above1", int((r > 1).sum())); NUM("a6_rmin", fmt(r.min(), 2)); NUM("a6_rmax", fmt(r.max(), 2)); NUM("a6_rmean", fmt(r.mean(), 2))
```
<!--output-->
```text
NUM a6_sn 10.2
NUM a6_sg 7.2
NUM a6_tl 7.0
NUM a6_hw 7.1
NUM a6_bias -6.2
NUM a6_leak 6.0
NUM a6_above1 10
NUM a6_rmin 0.95
NUM a6_rmax 1.14
NUM a6_rmean 1.07
```

**Reading the result.** The monthly errors (MAPE) are 10.2% for the seasonal naive forecast, 7.2% with growth, 7.0% for trend × indices, and 7.1% for Holt-Winters; the last three underestimate the year by about 6%. The leakage brings the error of trend × indices down to 6.0%. The actual/forecast ratio ranges from 0.95 to 1.14 (mean 1.07): an interval derived from it would be **off center** (the actual value exceeds the forecast in 10 months out of 12), the sign of a bias.

**Your turn.** Add to the list a method "mean of the last two years, month by month" and compare its MAPE with the others.

### Application 5.7 — Several origins and an interval (sections 5.2.4 and 5.2.5)

**Goal.** Compare two daily methods at 48 origins, then calibrate and check an interval.

**Step 1: the 48 origins.**

```python
mae_o, tot_o = O.origins(y)
res = pd.DataFrame({"MAE per day": mae_o.mean(), "abs. error, 28 days (%)": tot_o.abs().mean()})
print(res.round(1).to_string())
```
<!--output-->
```text
                              MAE per day  abs. error, 28 days (%)
seasonal naive (7 days)             891.5                     10.4
mean of last 4 same weekdays        802.3                     11.7
same day last year                  872.0                      9.8
last year × recent level            897.1                      7.2
Holt-Winters (7 days)               717.6                     10.9
```

**Step 2: a paired difference with its uncertainty.** To compare "last year × recent level" with Holt-Winters, we take the difference of the **absolute** errors at each origin, then estimate the uncertainty with a **block** bootstrap of 4 consecutive origins (neighboring origins overlap).

```python
dif = (tot_o["Holt-Winters (7 days)"].abs() - tot_o["last year × recent level"].abs()).values
rng = np.random.default_rng(0)
blocks = [dif[i:i + 4] for i in range(0, len(dif), 4)]
draw = lambda: np.concatenate([blocks[k] for k in rng.integers(0, len(blocks), len(blocks))]).mean()
boot = [draw() for _ in range(3000)]
print("mean difference:", round(dif.mean(), 1), "points; 95% interval:", np.round(np.percentile(boot, [2.5, 97.5]), 1))
```
<!--output-->
```text
mean difference: 3.7 points; 95% interval: [0.9 6.7]
```

**Step 3: the coverage of an 80% interval.**

```python
r = 1 / (1 + tot_o["last year × recent level"] / 100)
low, high = r.iloc[:24].quantile([0.10, 0.90])
print("interval", round(low, 2), "to", round(high, 2))
print("coverage on the second half:", round(r.iloc[24:].between(low, high).mean() * 100), "%")
```
<!--output-->
```text
interval 0.89 to 1.1
coverage on the second half: 79 %
```

```python hide
NUM("a7_dif", fmt(dif.mean())); lo, hi = np.percentile(boot, [2.5, 97.5]); NUM("a7_lo", fmt(lo)); NUM("a7_hi", fmt(hi))
NUM("a7_low", fmt(low, 2)); NUM("a7_high", fmt(high, 2)); NUM("a7_cover", fmt(r.iloc[24:].between(low, high).mean() * 100, 0))
NUM("a7_mae_lyr", fmt(mae_o["last year × recent level"].mean(), 0)); NUM("a7_mae_hw", fmt(mae_o["Holt-Winters (7 days)"].mean(), 0))
NUM("a7_abs_lyr", fmt(tot_o["last year × recent level"].abs().mean())); NUM("a7_abs_hw", fmt(tot_o["Holt-Winters (7 days)"].abs().mean()))
```
<!--output-->
```text
NUM a7_dif 3.7
NUM a7_lo 0.9
NUM a7_hi 6.7
NUM a7_low 0.89
NUM a7_high 1.10
NUM a7_cover 79
NUM a7_mae_lyr 897
NUM a7_mae_hw 718
NUM a7_abs_lyr 7.2
NUM a7_abs_hw 10.9
```

**Reading the result.** "Last year × recent level" has a daily MAE of \$897 and Holt-Winters of \$718; on the 28-day totals, it is the other way around (7.2% against 10.9%). The mean difference in error (Holt-Winters minus the other) is 3.7 percentage points, with an interval of 0.9 to 6.7: **zero is not in the interval**, so the advantage of the seasonal method on the totals of 2025 exceeds what the choice of origins alone explains. (With only twelve blocks, and a single year, the interval remains approximate.) The 80% interval (0.89 to 1.10 times the forecast) has a coverage of 79% on the second half.

**Your turn.** Redo step 2, comparing the 7-day seasonal naive forecast with the "mean of last 4 same weekdays". Is the difference significant?

### Application 5.8 — Regression with indicator variables (section 5.3.1)

**Goal.** Estimate the effect of the promotion, of advertising, and of the trend on orders, then compare with the built-in truth.

**Step 1: prepare the variables.**

```python
dj = j.reset_index()
dj["month"], dj["dow"] = dj["date"].dt.month, dj["date"].dt.dayofweek
dj["t"] = (dj["date"] - dj["date"].min()).dt.days / 365.25
dj["ads7"] = dj["ad_spend"].rolling(7, min_periods=1).sum() / 1000
tr5, te5 = dj[dj["date"] < "2025-01-01"], dj[dj["date"] >= "2025-01-01"]
```

**Step 2: fit and read the effects.**

```python
formula = "np.log(order_count) ~ C(month) + C(dow) + promo_active + ads7 + t"
mod = smf.ols(formula, tr5).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
ci = (np.exp(mod.conf_int()) - 1) * 100
for c in ("promo_active", "ads7", "t"):
    print(c, round((np.exp(mod.params[c]) - 1) * 100, 1), "%; interval", np.round(ci.loc[c].values, 1))
```
<!--output-->
```text
promo_active 21.7 %; interval [14.8 29. ]
ads7 -0.8 %; interval [-6.4  5.2]
t 4.7 %; interval [2.2 7.3]
```

**Step 3: forecast 2025 and measure the error.**

```python
pred = np.exp(mod.predict(te5)) * np.exp(mod.mse_resid / 2)
actual = te5.set_index("date")["order_count"]
by_month = pd.DataFrame({"actual": actual, "forecast": pred.values}).resample("MS").sum()
print("monthly MAPE:", round(O.mape(by_month["actual"], by_month["forecast"]), 1), "%")
print("MAE per day:", round(O.mae(te5["order_count"], pred), 1), "orders")
```
<!--output-->
```text
monthly MAPE: 4.4 %
MAE per day: 4.3 orders
```

```python hide
NUM("a8_promo", fmt((np.exp(mod.params["promo_active"]) - 1) * 100)); NUM("a8_promo_lo", fmt(ci.loc["promo_active", 0])); NUM("a8_promo_hi", fmt(ci.loc["promo_active", 1]))
NUM("a8_ads", fmt((np.exp(mod.params["ads7"]) - 1) * 100)); NUM("a8_ads_lo", fmt(ci.loc["ads7", 0])); NUM("a8_ads_hi", fmt(ci.loc["ads7", 1]))
NUM("a8_t", fmt((np.exp(mod.params["t"]) - 1) * 100)); NUM("a8_mape", fmt(O.mape(by_month["actual"], by_month["forecast"]))); NUM("a8_mae", fmt(O.mae(te5["order_count"], pred), 1))
```
<!--output-->
```text
NUM a8_promo 21.7
NUM a8_promo_lo 14.8
NUM a8_promo_hi 29.0
NUM a8_ads -0.8
NUM a8_ads_lo -6.4
NUM a8_ads_hi 5.2
NUM a8_t 4.7
NUM a8_mape 4.4
NUM a8_mae 4.3
```

**Reading the result.** The promotion increases orders by 21.7% (14.8% to 29.0%), the truth being +18%: recovered. Advertising gives -0.8% (-6.4% to 5.2%) per thousand dollars over 7 days: indistinguishable from zero, although the built-in effect is +1.5%. The trend is 4.7% a year for a built-in 6%. The forecast error for 2025 is 4.4% by month and 4.3 orders by day.

**Your turn.** Add the temperature as an explanatory variable. Is its effect significant? Do we find again the idea that temperature acts on the **mix** of products, not on the number of orders?

### Application 5.9 — Next December and planning (sections 5.3.5 and 5.3.6)

**Goal.** Build three scenarios for December 2026, then derive a need for staff and for stock.

**Step 1: three growth scenarios.**

```python
dec25 = m["2025-12-01"]
scen = {"cautious": dec25 * 1.044, "central": dec25 * 1.065, "price rise": dec25 * 1.065 * 1.03}
print({k: round(v) for k, v in scen.items()})
```
<!--output-->
```text
{'cautious': 191934, 'central': 195795, 'price rise': 201669}
```

**Step 2: from revenue to orders and staff.** With an average order value of \$100 and 20 orders prepared per person per day (an illustrative assumption), we size the peak day.

```python
dow = y.groupby(y.index.dayofweek).mean(); di = dow / dow.mean()
for k, v in scen.items():
    per_day = v / 100 / 31; saturday = per_day * di[5]
    print(f"{k:11s} orders/day: {per_day:5.1f} | Saturday: {saturday:5.1f} | people on Saturday: {int(np.ceil(saturday / 20))}")
```
<!--output-->
```text
cautious    orders/day:  61.9 | Saturday:  86.0 | people on Saturday: 5
central     orders/day:  63.2 | Saturday:  87.8 | people on Saturday: 5
price rise  orders/day:  65.1 | Saturday:  90.4 | people on Saturday: 5
```

**Step 3: the safety stock of a product.** For the **second** best-selling product of November and December 2025, with a lead time of 14 days and a service level of 95% ($z=1.65$):

```python
x = lines.merge(orders[["order_id", "order_date"]], on="order_id"); x = x[x["order_date"] >= "2025-11-01"]
p2 = x.groupby("product_id")["quantity"].sum().sort_values(ascending=False).index[1]
all_days = pd.date_range("2025-11-01", "2025-12-31").strftime("%Y-%m-%d")
dem = x[x["product_id"] == p2].groupby("order_date")["quantity"].sum().reindex(all_days, fill_value=0)
ss = 1.65 * dem.std() * np.sqrt(14)
print("product", p2, "| average demand:", round(dem.mean(), 2), "a day | safety stock:", round(ss))
print("stock at the moment of ordering:", round(dem.mean() * 14 + ss))
```
<!--output-->
```text
product 42 | average demand: 3.57 a day | safety stock: 16
stock at the moment of ordering: 66
```

```python hide
for k, c in (("cautious", "low"), ("central", "mid"), ("price rise", "high")):
    NUM(f"a9_{c}", fmt(scen[k], 0)); cj = scen[k] / 100 / 31; NUM(f"a9_staff_{c}", int(np.ceil(cj * di[5] / 20))); NUM(f"a9_sat_{c}", fmt(cj * di[5], 0))
NUM("a9_prod", int(p2)); NUM("a9_mu", fmt(dem.mean(), 2)); NUM("a9_ss", fmt(ss, 0)); NUM("a9_order", fmt(dem.mean() * 14 + ss, 0))
```
<!--output-->
```text
NUM a9_low 191,934
NUM a9_staff_low 5
NUM a9_sat_low 86
NUM a9_mid 195,795
NUM a9_staff_mid 5
NUM a9_sat_mid 88
NUM a9_high 201,669
NUM a9_staff_high 5
NUM a9_sat_high 90
NUM a9_prod 42
NUM a9_mu 3.57
NUM a9_ss 16
NUM a9_order 66
```

**Reading the result.** The three scenarios give \$191,934, \$195,795, and \$201,669 for December 2026. A peak Saturday has about 86, 88, or 90 orders, that is, 5 people in all three cases. The calculation keeps an order value of \$100 everywhere: with the price rise, it is the order value that would go up, not the number of orders, so the 90 orders are a cautious upper bound. For product 42 (average demand of 3.57 a day), the safety stock is 16 units and the stock at the moment of ordering 66.

**Your turn.** Which scenario would you use for hiring temporary staff? And for ordering stock? One forecast does not necessarily serve two decisions in the same way: why?

## Exercises

### Exercise 5.1 ⭐ — The short month (section 5.1.2)

A 28-day month brought in \$70,000; the previous month, with 31 days, brought in \$77,000. By how much did revenue **per day** change? What can be said about the fall in monthly revenue?

### Exercise 5.2 ⭐ — Month over month or year over year? (section 5.1.3)

The monthly revenues of two years are, in thousands of dollars: year 1: 60, 70, 100; year 2: 66, 77, 108 (January, February, March). Compute the year-over-year change of each month, then the year-over-year change of the quarter, and the mean of the three monthly changes. Which of the last two is the right one, and why?

### Exercise 5.3 ⭐⭐ — Seasonal indices by hand (section 5.1.4)

Here are twelve quarters of sales (in thousands of dollars), over three years: year 1: 80, 100, 90, 130; year 2: 88, 108, 99, 143; year 3: 97, 119, 109, 157. Compute by hand (then check with code) the moving average centered over four quarters for the quarters where it exists, the ratios, the normalized quarterly indices, and the deseasonalized series of year 3.

### Exercise 5.4 ⭐⭐ — Additive or multiplicative? (section 5.1.5)

For the **Social** channel, compute the ratio and the difference between December and February, for 2023, 2024, and 2025. Is the season of this channel rather additive or multiplicative? Compare with the book's conclusion for the whole.

### Exercise 5.5 ⭐⭐ — The growth of orders (section 5.1.6)

Estimate the annual growth of the monthly **number of orders** (deseasonalized series, logarithm, robust errors) and give its 95% interval. Does it contain the built-in truth of 6%? Why is the estimate closer to 6% than that of revenue?

### Exercise 5.6 ⭐⭐ — Choosing a threshold by cost (section 5.1.8)

A false alarm costs 1 unit (a needless check) and a missed incident costs 5. Among the thresholds 3, 3.5, and 4 of the robust z-score, which one minimizes the total cost on the seven statistical incidents of `daily_incidents.csv`? And if a missed incident costs only 2 units?

### Exercise 5.7 ⭐ — Exponential smoothing by hand (section 5.2.1)

With $\alpha=0.3$ and the values 100, 120, 90, 110, compute by hand the four smoothed values (with $s_1=y_1$), then check with pandas. What is the average age of the data?

### Exercise 5.8 ⭐⭐ — MAE, RMSE, MAPE (section 5.2.3)

The actual values are $(200,\,150,\,100,\,50)$ and the forecasts $(180,\,160,\,120,\,40)$. Compute the MAE, the RMSE, and the MAPE by hand. Why is the MAPE most sensitive to the value 50? What does each measure become if 40 is replaced with 5?

### Exercise 5.9 ⭐⭐ — Forecasting the Website channel (section 5.2.2)

For the **Website** channel, forecast 2025 from 2023-2024 with the seasonal naive forecast, the seasonal naive forecast × growth, and "trend × indices", and compare the MAPE values. Which method is furthest off, and why (think of the growth of the channel)?

### Exercise 5.10 ⭐⭐⭐ — Comparing two methods with their uncertainty (sections 5.2.4 and 5.2.5)

At 24 origins (one every two weeks in 2025), compare the 7-day seasonal naive forecast with the "mean of last 4 same weekdays" on the 28-day total. Give the mean difference in absolute error and its block bootstrap interval. Can we say which one is better?

### Exercise 5.11 ⭐⭐ — The effect of rain (section 5.3.1)

Add rain (`rain_mm > 1`, an indicator variable) to the regression of 5.3.1, which explains the **total** number of orders. Is its effect significant? The built-in truth is −8% for the Shop and +5% for the Website: what should you expect on the total, and why does the analysis struggle to see it?

### Exercise 5.12 ⭐⭐⭐ — Forecasting by channel and planning (sections 5.3.3 to 5.3.6)

Forecast December 2026 for each channel by "trend × indices" fitted on all 36 months, add up, and compare with the direct forecast of the total and with the three scenarios of application 5.9. Which channel weighs the most in the forecast growth? Comment in three sentences on what you would tell the owner.

## Solutions

### Solution 5.1

Per day: $70{,}000/28=2{,}500$ dollars against $77{,}000/31\approx2{,}484$ dollars: revenue **per day** is almost stable (+0.6%), while monthly revenue falls by $1-70/77\approx9.1\%$. The "fall" comes entirely from the length of the month.

```python
print(round(70000 / 28), round(77000 / 31), round((70000 / 28) / (77000 / 31) * 100 - 100, 1), round((70 / 77 - 1) * 100, 1))
```
<!--output-->
```text
2500 2484 0.6 -9.1
```

### Solution 5.2

Monthly changes: $66/60-1=10\%$, $77/70-1=10\%$, $108/100-1=8\%$. Quarter: $(66+77+108)/(60+70+100)-1=251/230-1\approx9.1\%$. The mean of the three changes is $9.33\%$. The **right** answer is the change of the quarter (9.1%): we add up the amounts before computing the percentage; the mean of the percentages gives a small month and a large month the same weight.

```python
a1, a2 = np.array([60, 70, 100.]), np.array([66, 77, 108.])
print((a2 / a1 - 1).round(3), round(a2.sum() / a1.sum() - 1, 4), round((a2 / a1 - 1).mean(), 4))
```
<!--output-->
```text
[0.1  0.1  0.08] 0.0913 0.0933
```

### Solution 5.3

Centered averages (0.5·y(t−2) + y(t−1) + y(t) + y(t+1) + 0.5·y(t+2), divided by 4) for quarters 3 to 10. For example, for quarter 3:

$$\frac{0.5\times80+100+90+130+0.5\times88}{4}=\frac{40+100+90+130+44}{4}=101.0,$$

and the ratio is $90/101=0.891$. We do the same for the others and average by position.

```python
quarters = pd.period_range("2001Q1", periods=12, freq="Q")
s = pd.Series([80, 100, 90, 130, 88, 108, 99, 143, 97, 119, 109, 157.], index=quarters)
ma = (0.5 * s.shift(2) + s.shift(1) + s + s.shift(-1) + 0.5 * s.shift(-2)) / 4
ratios = (s / ma).dropna(); by_q = ratios.groupby(ratios.index.quarter).mean(); ind = by_q / by_q.mean()
print(ma.dropna().round(1).tolist()); print(ratios.round(3).tolist()); print(ind.round(3).to_dict())
print("year 3, deseasonalized:", (s.iloc[8:].values / ind.reindex([1, 2, 3, 4]).values).round(1))
```
<!--output-->
```text
[101.0, 103.0, 105.1, 107.9, 110.6, 113.1, 115.8, 118.8]
[0.891, 1.262, 0.837, 1.001, 0.895, 1.264, 0.838, 1.002]
{1: 0.839, 2: 1.003, 3: 0.894, 4: 1.265}
year 3, deseasonalized: [115.7 118.7 121.9 124.2]
```

```python hide
NUM("c3_ma3", fmt(ma.dropna().iloc[0], 1)); NUM("c3_r3", fmt(ratios.iloc[0], 3))
for q in range(1, 5):
    NUM(f"c3_i{q}", fmt(ind[q], 3))
des3 = s.iloc[8:].values / ind.reindex([1, 2, 3, 4]).values
NUM("c3_d", "; ".join(fmt(v, 1) for v in des3))
```
<!--output-->
```text
NUM c3_ma3 101.0
NUM c3_r3 0.891
NUM c3_i1 0.839
NUM c3_i2 1.003
NUM c3_i3 0.894
NUM c3_i4 1.265
NUM c3_d 115.7; 118.7; 121.9; 124.2
```

The first ratio is 0.891 (centered average 101.0). The quarterly indices are 0.839, 1.003, 0.894, and 1.265; the deseasonalized series of year 3 is 115.7, 118.7, 121.9, and 124.2 thousand dollars. The series then shows steady growth, without the sawtooth profile of the season.

### Solution 5.4

```python
cc = O.revenue_by_channel()["Social"]
for yr in (2023, 2024, 2025):
    dec, feb = cc[f"{yr}-12-01"], cc[f"{yr}-02-01"]
    print(yr, "Dec/Feb ratio:", round(dec / feb, 2), "| difference:", round(dec - feb))
```
<!--output-->
```text
2023 Dec/Feb ratio: 2.48 | difference: 10284
2024 Dec/Feb ratio: 2.18 | difference: 9075
2025 Dec/Feb ratio: 3.73 | difference: 14932
```

```python hide
for yr in (2023, 2024, 2025):
    NUM(f"c4_r{yr}", fmt(cc[f"{yr}-12-01"] / cc[f"{yr}-02-01"], 2)); NUM(f"c4_d{yr}", fmt(cc[f"{yr}-12-01"] - cc[f"{yr}-02-01"], 0))
```
<!--output-->
```text
NUM c4_r2023 2.48
NUM c4_d2023 10,284
NUM c4_r2024 2.18
NUM c4_d2024 9,075
NUM c4_r2025 3.73
NUM c4_d2025 14,932
```

Ratios: 2.48, 2.18, 3.73; differences: \$10,284, \$9,075, \$14,932. On a small channel, the monthly noise is large, and neither the ratio nor the difference is as stable as for the whole: the conclusion is **less clear**. We keep the multiplicative model out of caution (the season applies to a growing level), but we say so: with a single month of each kind per year, we cannot settle the question on a channel of this size.

### Solution 5.5

```python
om = j["order_count"].resample("MS").sum()
ind_o = O.seasonal_indices(om); dc = om / ind_o.reindex(om.index.month).values
time = sm.add_constant(np.arange(36) / 12)
r_ = sm.OLS(np.log(dc.values), time).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
print(round((np.exp(r_.params[1]) - 1) * 100, 1), np.round((np.exp(r_.conf_int()[1]) - 1) * 100, 1))
```
<!--output-->
```text
6.9 [5.6 8.2]
```

```python hide
l5, h5 = (np.exp(r_.conf_int()[1]) - 1) * 100
NUM("c5_g", fmt((np.exp(r_.params[1]) - 1) * 100)); NUM("c5_lo", fmt(l5)); NUM("c5_hi", fmt(h5))
```
<!--output-->
```text
NUM c5_g 6.9
NUM c5_lo 5.6
NUM c5_hi 8.2
```

Orders grow by 6.9% a year (5.6% to 8.2%): the interval does contain 6%. The estimate is closer to the truth than that of revenue (8.2%, which also contains the price rise of 2025 and the discounts) because the number of orders **is not affected** by prices.

### Solution 5.6

```python
cost = {}
for s in (3, 3.5, 4):
    f = set(z[z.abs() > s].index); missed = len(stat - f); false = len(f - stat)
    cost[s] = (false * 1 + missed * 5, false * 1 + missed * 2, false, missed)
print(cost)                # threshold: (cost if a miss costs 5, cost if it costs 2, false alarms, missed)
```
<!--output-->
```text
{3: (11, 11, 11, 0), 3.5: (19, 10, 4, 3), 4: (26, 11, 1, 5)}
```

```python hide
for s, c in ((3, "30"), (3.5, "35"), (4, "40")):
    NUM(f"c6_cost5_{c}", cost[s][0]); NUM(f"c6_cost2_{c}", cost[s][1]); NUM(f"c6_false_{c}", cost[s][2]); NUM(f"c6_missed_{c}", cost[s][3])
NUM("c6_best5", min(cost, key=lambda k: cost[k][0])); NUM("c6_best2", min(cost, key=lambda k: cost[k][1]))
```
<!--output-->
```text
NUM c6_cost5_30 11
NUM c6_cost2_30 11
NUM c6_false_30 11
NUM c6_missed_30 0
NUM c6_cost5_35 19
NUM c6_cost2_35 10
NUM c6_false_35 4
NUM c6_missed_35 3
NUM c6_cost5_40 26
NUM c6_cost2_40 11
NUM c6_false_40 1
NUM c6_missed_40 5
NUM c6_best5 3
NUM c6_best2 3.5
```

With a cost of 5 per missed incident, the total costs are 11 (threshold 3), 19 (3.5), and 26 (4): the best threshold is **3**. With a cost of 2, they are 11, 10, and 11: the best threshold is **3.5**, by a narrow margin. The more a missed incident costs compared with a false alarm, the lower the threshold should be.

### Solution 5.7

$s_1=100$; $s_2=0.3\times120+0.7\times100=106$; $s_3=0.3\times90+0.7\times106=101.2$; $s_4=0.3\times110+0.7\times101.2=103.84$. Average age: $(1-\alpha)/\alpha=0.7/0.3\approx2.3$ periods.

```python
s = pd.Series([100, 120, 90, 110]).ewm(alpha=0.3, adjust=False).mean()
print(s.round(2).tolist(), round(0.7 / 0.3, 1))
```
<!--output-->
```text
[100.0, 106.0, 101.2, 103.84] 2.3
```

### Solution 5.8

Absolute errors: 20, 10, 20, 10 → MAE $=60/4=15$. Squares: 400, 100, 400, 100 → sum 1,000 → RMSE $=\sqrt{250}\approx15.8$. Relative errors: $20/200=10\%$, $10/150\approx6.7\%$, $20/100=20\%$, $10/50=20\%$ → MAPE $\approx14.2\%$. The value 50 is the smallest: an error of 10 weighs 20% there, as much as an error of 20 on the value 100. If 40 is replaced with 5, the error of this point becomes 45 (90%).

```python
def measures(actual, fc):
    a, f = np.array(actual, float), np.array(fc, float)
    return round(O.mae(a, f), 1), round(O.rmse(a, f), 1), round(O.mape(a, f), 1)
print(measures([200, 150, 100, 50], [180, 160, 120, 40]), measures([200, 150, 100, 50], [180, 160, 120, 5]))
```
<!--output-->
```text
(15.0, 15.8, 14.2) (23.8, 27.0, 31.7)
```

```python hide
a8, b8 = measures([200, 150, 100, 50], [180, 160, 120, 40]), measures([200, 150, 100, 50], [180, 160, 120, 5])
NUM("c8_mae", fmt(a8[0])); NUM("c8_rmse", fmt(a8[1])); NUM("c8_mape", fmt(a8[2])); NUM("c8_mae2", fmt(b8[0])); NUM("c8_rmse2", fmt(b8[1])); NUM("c8_mape2", fmt(b8[2]))
```
<!--output-->
```text
NUM c8_mae 15.0
NUM c8_rmse 15.8
NUM c8_mape 14.2
NUM c8_mae2 23.8
NUM c8_rmse2 27.0
NUM c8_mape2 31.7
```

With 40, we find MAE 15.0, RMSE 15.8, MAPE 14.2%; with 5, MAE 23.8, RMSE 27.0, and MAPE 31.7%: the RMSE reacts more than the MAE to the large error (+71% against +58%), and the MAPE even more (+124%), because this error falls on the smallest value.

### Solution 5.9

```python
cs = O.revenue_by_channel()["Website"]
tr_s, te_s = cs[:"2024-12-01"], cs["2025-01-01":]
sn = O.seasonal_naive_forecast(tr_s, 12)
g = tr_s.iloc[-12:].sum() / tr_s.iloc[-24:-12].sum()
ti = O.trend_index_forecast(cs, "2024-12-01").values
for name, fc in (("seasonal naive", sn), ("× growth", sn * g), ("trend × indices", ti)):
    print(f"{name:16s} MAPE {O.mape(te_s, fc):.1f}%")
print("past growth:", round((g - 1) * 100, 1), "%")
```
<!--output-->
```text
seasonal naive   MAPE 19.0%
× growth         MAPE 8.1%
trend × indices  MAPE 10.5%
past growth: 19.0 %
```

```python hide
NUM("c9_sn", fmt(O.mape(te_s, sn))); NUM("c9_sg", fmt(O.mape(te_s, sn * g))); NUM("c9_ti", fmt(O.mape(te_s, ti))); NUM("c9_g", fmt((g - 1) * 100))
NUM("c9_act", fmt((te_s.sum() / cs["2024"].sum() - 1) * 100))
```
<!--output-->
```text
NUM c9_sn 19.0
NUM c9_sg 8.1
NUM c9_ti 10.5
NUM c9_g 19.0
NUM c9_act 22.9
```

Errors: 19.0% (seasonal naive), 8.1% (with growth), and 10.5% (trend × indices). The past growth of the Website (+19.0%) is lower than that of 2025 (+22.9%, price rise included): all the methods underestimate, and the seasonal naive forecast without growth, which assumes a channel that stands still, is the furthest off. Here, the simplest method that adds past growth (8.1%) does even better than the fitted line (10.5%), because this line underestimates a growth that was already strong. The faster a channel changes, the further off a simple forecast is.

### Solution 5.10

```python
H = 28; dates = pd.date_range("2025-01-07", "2025-12-02", freq="14D")
dif = []
for o in dates:
    fut = y[o + pd.Timedelta(days=1): o + pd.Timedelta(days=H)]
    if len(fut) < H:
        continue
    f, _ = O.forecasts_28d(y, o, H)
    err = lambda name: abs(f[name].sum() / fut.sum() - 1)
    dif.append(err("seasonal naive (7 days)") - err("mean of last 4 same weekdays"))
dif = np.array(dif) * 100
rng = np.random.default_rng(1)
bl = [dif[i:i + 3] for i in range(0, len(dif), 3)]
boot = [np.concatenate([bl[k] for k in rng.integers(0, len(bl), len(bl))]).mean() for _ in range(3000)]
print(len(dif), round(dif.mean(), 2), np.round(np.percentile(boot, [2.5, 97.5]), 2))
```
<!--output-->
```text
24 -3.11 [-10.77   2.61]
```

```python hide
lo10, hi10 = np.percentile(boot, [2.5, 97.5])
NUM("c10_n", len(dif)); NUM("c10_dif", fmt(dif.mean(), 2)); NUM("c10_lo", fmt(lo10, 2)); NUM("c10_hi", fmt(hi10, 2))
```
<!--output-->
```text
NUM c10_n 24
NUM c10_dif -3.11
NUM c10_lo -10.77
NUM c10_hi 2.61
```

Over 24 origins, the mean difference in absolute error (7-day naive minus mean of the last 4 same weekdays) is -3.11 percentage points, with an interval of -10.77 to 2.61: **zero is in the interval**. The 7-day naive forecast does a little better on average, but with so few origins and overlapping windows, we cannot separate these two methods; we keep the simpler one.

### Solution 5.11

```python
dj["rain"] = (dj["rain_mm"] > 1).astype(int)
tr5, te5 = dj[dj["date"] < "2025-01-01"], dj[dj["date"] >= "2025-01-01"]
mp = smf.ols(formula + " + rain", tr5).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
ci_r = (np.exp(mp.conf_int().loc["rain"]) - 1) * 100
effect = (np.exp(mp.params["rain"]) - 1) * 100
print(round(effect, 1), "%; interval", np.round(ci_r.values, 1), "| p =", round(mp.pvalues["rain"], 3))
```
<!--output-->
```text
-1.6 %; interval [-4.3  1.2] | p = 0.257
```

```python hide
NUM("c11_eff", fmt(effect)); NUM("c11_lo", fmt(ci_r.iloc[0])); NUM("c11_hi", fmt(ci_r.iloc[1])); NUM("c11_p", fmt(mp.pvalues["rain"], 2))
```
<!--output-->
```text
NUM c11_eff -1.6
NUM c11_lo -4.3
NUM c11_hi 1.2
NUM c11_p 0.26
```

The estimated effect of rain on the total is -1.6% (interval -4.3% to 1.2%, p = 0.26): not significant. This was to be expected: the Shop makes about half of the orders and loses 8%, the Website, about 40%, gains 5%: the net effect is around −2% (≈ 0.5×(−8) + 0.4×(+5)), **too small** to emerge from the daily noise (about ±21%). To see the effect, we must separate the channels: the effects have opposite signs depending on the channel, and they partly cancel out.

### Solution 5.12

```python
cc = O.revenue_by_channel()
f26 = {c: O.trend_index_forecast(cc[c], "2025-12-01")["2026-12-01"] for c in cc}
direct = O.trend_index_forecast(cc.sum(axis=1), "2025-12-01")["2026-12-01"]
change = {c: round(float((f26[c] / cc[c]["2025-12-01"] - 1) * 100), 1) for c in cc}
print({c: round(v) for c, v in f26.items()}, "| sum:", round(sum(f26.values())), "| direct:", round(direct))
print("forecast growth vs. Dec. 2025 by channel (%):", change)
```
<!--output-->
```text
{'Shop': 72118, 'Social': 20939, 'Website': 96932} | sum: 189990 | direct: 190904
forecast growth vs. Dec. 2025 by channel (%): {'Shop': -1.7, 'Social': 2.6, 'Website': 7.6}
```

```python hide
for c in cc:
    NUM(f"c12_{c}", fmt(f26[c], 0)); NUM(f"c12_g_{c}", fmt((f26[c] / cc[c]["2025-12-01"] - 1) * 100))
NUM("c12_sum", fmt(sum(f26.values()), 0)); NUM("c12_dir", fmt(direct, 0))
```
<!--output-->
```text
NUM c12_Shop 72,118
NUM c12_g_Shop -1.7
NUM c12_Social 20,939
NUM c12_g_Social 2.6
NUM c12_Website 96,932
NUM c12_g_Website 7.6
NUM c12_sum 189,990
NUM c12_dir 190,904
```

The forecasts for December 2026 are \$72,118 (Shop), \$20,939 (Social), and \$96,932 (Website), a total of \$189,990, against \$190,904 for the direct forecast of the total and \$191,934 to \$201,669 for the scenarios (application 5.9). Growth by channel compared with December 2025 is -1.7% (Shop), 2.6% (Social), and 7.6% (Website): the **Website** carries the growth, and the Shop slips back slightly. To the owner: "December 2026 revenue should fall between \$190,000 and \$202,000 depending on our assumptions, above all the pricing policy, with a few percent of chance on top in either direction; the Website is the channel that grows, while the Shop stagnates or slips back a little; plan stock and teams accordingly, rather than splitting the total in proportion to last year."
