## 5.1 Trends and seasonality

The owner's first question asks us to **separate** what rises from what comes back. This section gives the tools to do it: a decomposition into components, an honest comparison with the previous year, seasonal indices that you can compute by hand, a way to account for the calendar, and good habits for dealing with breaks and incidents. Everything is done on the shop's revenue with tax.

### 5.1.1 Three components

A time series $y_t$ (the revenue of month $t$) can be read as the combination of three ingredients.

- The **trend** $T_t$: the underlying level, which changes slowly (the customer base grows, prices rise). This is what the owner calls "really growing".
- The **season** $S_t$: a pattern that **repeats at a fixed interval**, here every year (strong December, weak February) and every week (strong Saturday, weak Sunday).
- The **residual** $R_t$: everything else, that is, chance (the number of customers who walk through the door on a given Tuesday) and one-off events.

There are two ways to put them together. In the **additive model**, $y_t=T_t+S_t+R_t$: the season adds or removes a constant number **of dollars** ("December adds \$60,000"). In the **multiplicative model**, $y_t=T_t\times S_t\times R_t$: the season multiplies the level by a **coefficient** ("December is worth 1.58 times an average month"). The choice depends on the shape of the series: if the size of the swings **grows with the level**, the multiplicative model is the right one (we check this in 5.1.5).

> 💡 **Intuition.** Think of a kitchen thermometer in an oven whose temperature you are raising: the trend is the set temperature, the season is the rise and fall of each heating cycle, the residual is the trembling of the needle. You do not judge the setting by looking at the needle at one instant.

To **see** the trend, we replace each month with the average of the twelve months around it: over a full year, the season cancels out (each calendar month appears once), and what remains is the underlying level. This is the **centered moving average**, which we study in detail in 5.2.1.

![Monthly revenue (blue) and its trend (orange), computed with a moving average centered over twelve months. The gap between the two curves is the season and the residual.](figures/ch05-components.png)

```python hide
FG.components(m)
```
<!--output-->
```text
figure: ch05-components.png
```

The trend is smooth and rising: from July 2023 to June 2025, it goes from \$95,281 to \$109,291 a month. The centered moving average cannot be computed at either end (it needs six months before and after), which is a first pitfall that we will meet again (5.1.9).

### 5.1.2 Choosing the time step: day, week, or month

The same series exists at several **time steps**: 1,096 points by day, about 157 by week, 36 by month. The choice is not neutral.

- **By day**, the series is dominated by the **calendar** (Saturday sells more than Monday) and by chance: we mostly see noise and a jagged weekly pattern.
- **By week**, the jagged pattern disappears (each week contains each weekday once); what remains is the yearly season and the noise.
- **By month**, the series is readable, but it has only 36 points, and its months have **unequal lengths** (28 to 31 days) and unequal compositions (four or five Saturdays).

```python hide
FG.time_steps(j)
jm = j["revenue"].resample("MS").agg(["sum", "size"])
NUM("jan25", fmt(jm.loc["2025-01-01", "sum"], 0)); NUM("feb25", fmt(jm.loc["2025-02-01", "sum"], 0))
NUM("jan25_d", fmt(jm.loc["2025-01-01", "sum"] / 31, 0)); NUM("feb25_d", fmt(jm.loc["2025-02-01", "sum"] / 28, 0))
NUM("gap_month", fmt((jm.loc["2025-02-01", "sum"] / jm.loc["2025-01-01", "sum"] - 1) * 100))
NUM("gap_day", fmt((jm.loc["2025-02-01", "sum"] / 28 / (jm.loc["2025-01-01", "sum"] / 31) - 1) * 100))
```
<!--output-->
```text
figure: ch05-time-steps.png
NUM jan25 89,179
NUM feb25 72,642
NUM jan25_d 2,877
NUM feb25_d 2,594
NUM gap_month -18.5
NUM gap_day -9.8
```

![The same revenue from September to December 2025, by day, by week, and by month.](figures/ch05-time-steps.png)

One example is enough to make us wary of raw months. February 2025 sold \$72,642 and January \$89,179: February is **18.5%** lower. But January has 31 days and February 28: **per day**, February sells \$2,594 against \$2,877 in January, which is only **9.8%** less. Nearly half of the apparent gap comes simply from the length of the month.

> 🧭 **In practice.** Choose the time step according to **the decision**. Weekly replenishment is managed by the week; an annual budget by the month. Always keep the series at the finest step: you can always aggregate, you can never disaggregate. And do not aggregate percentages (5.1.9): **add up** the amounts, then compute the percentage.

### 5.1.3 Comparing with the same period last year

The season makes it pointless to compare a month with the one before: December always beats November. The honest comparison sets a month against **the same month of the previous year**, when the season is the same: this is the **year-over-year change**.

$$\text{year-over-year change}_t=\frac{y_t}{y_{t-12}}-1.$$

It removes the season, but it stays **noisy** when it is computed month by month. We can see it in 2025: the monthly changes range from -1.2% to 18.5%, with a standard deviation of 6.2 percentage points, while the year as a whole grows by 11.4%. One isolated month that is "down 1%" does not disprove a growth of 11%.

```python hide
yoy25 = (m["2025"].values / m["2024"].values - 1) * 100
NUM("yoy_min", fmt(yoy25.min())); NUM("yoy_max", fmt(yoy25.max())); NUM("yoy_sd", fmt(yoy25.std()))
r12 = m.rolling(12).sum(); g12 = (r12 / r12.shift(12) - 1) * 100
for d, key in (("2024-12-01", "g_dec24"), ("2025-03-01", "g_mar25"), ("2025-06-01", "g_jun25"), ("2025-09-01", "g_sep25"), ("2025-12-01", "g_dec25")):
    NUM(key, fmt(g12[d]))
h1, h2 = [(m[f"2025-{a}":f"2025-{b}"].sum() / m[f"2024-{a}":f"2024-{b}"].sum() - 1) * 100 for a, b in (("01", "06"), ("07", "12"))]
NUM("g_half1", fmt(h1)); NUM("g_half2", fmt(h2))
NUM("jan_dec", fmt((m["2025-01-01"] / m["2024-12-01"] - 1) * 100))
```
<!--output-->
```text
NUM yoy_min -1.2
NUM yoy_max 18.5
NUM yoy_sd 6.2
NUM g_dec24 4.4
NUM g_mar25 5.1
NUM g_jun25 5.0
NUM g_sep25 7.4
NUM g_dec25 11.4
NUM g_half1 7.7
NUM g_half2 14.3
NUM jan_dec -43.3
```

To smooth out the noise without losing the comparison with last year, we use the **rolling twelve-month growth**: we add up the **last twelve months** and compare them with the sum of the twelve months one year earlier. This measure always covers a full year, and therefore the whole season. Its values tell the story of an acceleration: 4.4% at the end of 2024, 5.1% at the end of March 2025, 5.0% at the end of June, 7.4% at the end of September, and 11.4% at the end of 2025. Growth is therefore not spread evenly: compared with the same half of 2024, the first half of 2025 gains 7.7% and the second 14.3%. Keep in mind, however, that this measure **lags**: a rise that happened in January enters it only month after month, and counts in full only after a year.

> ⚠️ **Pitfall: comparing consecutive months.** From December 2024 to January 2025, revenue "collapses" by **43.3%**. Nobody will conclude that it is a disaster: January always comes right after December. Comparing two neighboring months of a seasonal series measures the season, not the trend. When you really must compare a month with the previous one, do it on the **deseasonalized** series (5.1.4 and 5.1.5).

### 5.1.4 Seasonal indices, computed by hand

A **seasonal index** tells how far a month departs from an average month **because of the season alone**. The classical method has three steps, which we first go through on **quarters** (twelve numbers, easy to handle by hand), then apply to months.

1. **Isolate the trend**: a moving average centered over a full cycle. With quarters, a cycle has four periods; for the average to be centered on one precise quarter, we take 0.5 times the oldest quarter, the three middle ones in full, and 0.5 times the most recent, all divided by 4.
2. **Ratio to the trend**: we divide the observed value by this average; a ratio of 1.3 means "30% above the underlying level".
3. **Average by position**: we average the ratios of the same quarter over the years, then **normalize** so that the mean of the indices is 1.

```python hide
q = m.resample("QS").sum()
ma = (0.5 * q.shift(2) + q.shift(1) + q + q.shift(-1) + 0.5 * q.shift(-2)) / 4
tq = pd.DataFrame({"quarter": [f"Q{d.quarter} {d.year}" for d in q.index], "revenue ($ thousand)": (q / 1000).round(1).values, "trend ($ thousand)": (ma / 1000).round(1).values, "ratio": (q / ma).round(3).values}).dropna()
ratios = (q / ma).dropna(); by_q = ratios.groupby(ratios.index.quarter).mean(); iq = by_q / by_q.mean()
for i in range(1, 5):
    NUM(f"iq{i}", fmt(iq[i], 3)); NUM(f"rq{i}_mean", fmt(by_q[i], 3))
NUM("sum_rq", fmt(by_q.sum(), 3))
assert abs(iq.mean() - 1) < 1e-9
tq_show = tq.copy()
for c, nd in (("revenue ($ thousand)", 1), ("trend ($ thousand)", 1), ("ratio", 3)):
    tq_show[c] = tq_show[c].map(lambda v: fmt(v, nd))
```
<!--output-->
```text
NUM iq1 0.790
NUM rq1_mean 0.787
NUM iq2 0.983
NUM rq2_mean 0.980
NUM iq3 0.928
NUM rq3_mean 0.925
NUM iq4 1.299
NUM rq4_mean 1.295
NUM sum_rq 3.988
```

Here are steps 1 and 2, on the eight quarters for which the centered average exists (the first two and the last two quarters of the series have none).

```python hide-code
print(tq_show.to_string(index=False))
```
<!--output-->
```text
quarter revenue ($ thousand) trend ($ thousand) ratio
Q3 2023                267.0              286.9 0.930
Q4 2023                381.7              290.9 1.312
Q1 2024                226.0              293.9 0.769
Q2 2024                296.4              296.2 1.001
Q3 2024                276.4              300.6 0.920
Q4 2024                390.7              305.6 1.279
Q1 2025                251.6              312.1 0.806
Q2 2025                310.8              324.1 0.959
```

The ratios of the same quarter look alike from one year to the next: the fourth quarter is around 1.3 (1.295 on average), the first around 0.8 (0.787). We average by quarter, then we **normalize**: the four averages add up to 3.988, when they should add up to 4; so we divide each average by 3.988 / 4. The quarterly indices are:

| Quarter | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| Seasonal index | 0.790 | 0.983 | 0.928 | 1.299 |

The fourth quarter therefore sells about **30% more** than an average quarter, the first about **21% less**. For **months**, the method is the same, with an average centered over twelve months (in fact two twelve-month averages shifted by one month, so that the center falls on one precise month): we obtain twelve indices whose mean is 1.

```python
idx = O.seasonal_indices(m)      # ratio to the centered moving average, averaged by month, normalized
print(idx.round(3).to_dict())
```
<!--output-->
```text
{1: 0.821, 2: 0.677, 3: 0.87, 4: 0.906, 5: 1.032, 6: 1.014, 7: 0.945, 8: 0.819, 9: 1.015, 10: 1.036, 11: 1.281, 12: 1.583}
```

```python hide
NUM("idx_dec", fmt(idx[12], 3)); NUM("idx_feb", fmt(idx[2], 3)); NUM("idx_nov", fmt(idx[11], 3)); NUM("idx_jan", fmt(idx[1], 3)); NUM("idx_aug", fmt(idx[8], 3))
NUM("idx_sum", fmt(idx.sum(), 3))
FG.indices(idx)
```
<!--output-->
```text
NUM idx_dec 1.583
NUM idx_feb 0.677
NUM idx_nov 1.281
NUM idx_jan 0.821
NUM idx_aug 0.819
NUM idx_sum 12.000
figure: ch05-indices.png
```

![Monthly seasonal indices of revenue: average month = 1.](figures/ch05-indices.png)

December is worth 1.583 times an average month, November 1.281, February only 0.677; the twelve indices add up to 12.000. To **deseasonalize** a series is to divide each month by its index: we obtain what the month "would have sold" had it been an average month, and the months can at last be compared with one another.

> 📐 **Why normalize?** A seasonal index only has a meaning in **relative** terms: if all the indices were multiplied by 2, the season would not change, but the deseasonalized series would be divided by 2 and its trend would be off by an arbitrary factor. Normalizing (mean 1) sets the scale: the deseasonalized series keeps **roughly the same average level** as the original series.

### 5.1.5 Decomposing: additive or multiplicative, `seasonal_decompose` and STL

Two tools of `statsmodels` do this calculation, and much more, in one line: `seasonal_decompose` (the hand method of the previous section) and **STL** (*Seasonal-Trend decomposition using Loess*), which is more flexible.

```python
from statsmodels.tsa.seasonal import seasonal_decompose, STL
dm = seasonal_decompose(m, model="multiplicative", period=12)   # observed = trend × season × residual
st = STL(np.log(m), period=12, robust=True).fit()               # same idea on the logarithm (sum = product)
stl_jan = np.exp(st.seasonal[st.seasonal.index.month == 1]).round(3).values
print("January, classical index:", round(dm.seasonal.iloc[0], 3), "| STL indices of the three Januaries:", stl_jan)
```
<!--output-->
```text
January, classical index: 0.821 | STL indices of the three Januaries: [0.735 0.8   0.871]
```

```python hide
dm = seasonal_decompose(m, model="multiplicative", period=12)
res = dm.resid.dropna()
NUM("dm_jan", fmt(dm.seasonal.iloc[0], 3)); sj = np.exp(st.seasonal[st.seasonal.index.month == 1]).values; NUM("stl_j1", fmt(sj[0], 3)); NUM("stl_j2", fmt(sj[1], 3)); NUM("stl_j3", fmt(sj[2], 3)); NUM("res_sd", fmt(res.std() * 100)); NUM("res_min", fmt(res.min(), 3)); NUM("res_max", fmt(res.max(), 3))
NUM("res_worst_month", f"{res.idxmin().year}-{res.idxmin().month:02d}")
trend = dm.trend.dropna(); NUM("trend_start", fmt(trend.iloc[0], 0)); NUM("trend_end", fmt(trend.iloc[-1], 0))
FG.decomposition(m)
dec = {yr: (m[f"{yr}-12-01"] / m[f"{yr}-02-01"], m[f"{yr}-12-01"] - m[f"{yr}-02-01"]) for yr in (2023, 2024, 2025)}
for yr in dec:
    NUM(f"ratio{yr}", fmt(dec[yr][0], 2)); NUM(f"diff{yr}", fmt(dec[yr][1], 0))
```
<!--output-->
```text
NUM dm_jan 0.821
NUM stl_j1 0.735
NUM stl_j2 0.800
NUM stl_j3 0.871
NUM res_sd 3.0
NUM res_min 0.941
NUM res_max 1.052
NUM res_worst_month 2024-01
NUM trend_start 95,281
NUM trend_end 109,291
figure: ch05-decomposition.png
NUM ratio2023 2.50
NUM diff2023 94,306
NUM ratio2024 2.46
NUM diff2024 93,366
NUM ratio2025 2.53
NUM diff2025 111,202
```

The two tools tell of the same season, with an instructive nuance. `seasonal_decompose` imposes a **single profile** on the whole period: January is worth 0.821, exactly the index found in 5.1.4. STL, more flexible, lets the profile **change slowly**: its January index is 0.735 in 2023, 0.800 in 2024, and 0.871 in 2025. A single profile cannot show a January that gains weight from one year to the next; but with only three years, the data do not say whether the season is really changing or whether this is noise (here, the built-in truth has a fixed profile: it is noise). With `robust=True`, STL is also little disturbed by an exceptional month.

![Multiplicative decomposition of monthly revenue: observed, trend, season, and residual.](figures/ch05-decomposition.png)

**Additive or multiplicative?** Let us look at the gap between December and February, each year. The December/February **ratio** is almost constant: 2.50 in 2023, 2.46 in 2024, 2.53 in 2025. The **difference** in dollars is not: \$94,306 in 2023, \$93,366 in 2024, \$111,202 in 2025, which is 18% more in two years, much like annual revenue (+16%). The season behaves like a **coefficient** applied to a rising level: this is the sign of a **multiplicative** model (a clue rather than a proof, with three years). In practice, when in doubt, take the logarithm of the series: a multiplicative model becomes additive, and all the additive tools can be used again.

The **residual** of the decomposition is an index around 1: it ranges from 0.941 to 1.052, with a standard deviation of 3.0% (the lowest value is that of January 2024, the month when the series strays furthest from "trend × season"). A residual that still had some structure (a run of consecutive months all on the same side of 1, for example) would tell us that the decomposition has missed something, such as a **break**.

### 5.1.6 Is the trend really rising?

The trend extracted by the decomposition is a series; we can ask it a question in numbers: **by how much does it grow per year, and can we tell this growth apart from chance?** We deseasonalize the series, then fit a straight line to the **logarithm**: the slope of a line fitted to a logarithm is a **growth rate** (a slope of 0.06 means about +6% a year).

```python
deseas = m / idx.reindex(m.index.month).values               # deseasonalized series
t = np.arange(len(m)) / 12                                   # time in years
reg = sm.OLS(np.log(deseas.values), sm.add_constant(t)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
growth, interval = (np.exp(reg.params[1]) - 1) * 100, (np.exp(reg.conf_int()[1]) - 1) * 100
print("annual growth:", round(growth, 1), "%; 95% interval:", np.round(interval, 1))
```
<!--output-->
```text
annual growth: 8.2 %; 95% interval: [ 6.4 10. ]
```

```python hide
NUM("growth", fmt((np.exp(reg.params[1]) - 1) * 100)); lo, hi = (np.exp(reg.conf_int()[1]) - 1) * 100
NUM("growth_lo", fmt(lo)); NUM("growth_hi", fmt(hi)); assert reg.pvalues[1] < 0.001
after = (m.index >= "2025-01-01").astype(float)
reg2 = sm.OLS(np.log(deseas.values), sm.add_constant(np.column_stack([t, after]))).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
NUM("trend2", fmt((np.exp(reg2.params[1]) - 1) * 100)); l2, h2 = (np.exp(reg2.conf_int()[1]) - 1) * 100; NUM("trend2_lo", fmt(l2)); NUM("trend2_hi", fmt(h2))
NUM("jump", fmt((np.exp(reg2.params[2]) - 1) * 100)); ls, hs = (np.exp(reg2.conf_int()[2]) - 1) * 100; NUM("jump_lo", fmt(ls)); NUM("jump_hi", fmt(hs))
```
<!--output-->
```text
NUM growth 8.2
NUM growth_lo 6.4
NUM growth_hi 10.0
NUM trend2 6.5
NUM trend2_lo 3.6
NUM trend2_hi 9.6
NUM jump 3.5
NUM jump_lo -0.8
NUM jump_hi 8.0
```

The estimated growth is **8.2% a year**, with a 95% interval of 6.4% to 10.0%. Zero is far from the interval (if the trend were zero, a slope this far from zero would appear less than once in a thousand times): **yes, sales are really growing, beyond the season**.

Two points of method call for caution. First, the errors of a time series are **correlated** from one month to the next; an ordinary regression, which assumes independent errors, would generally announce an interval that is **too narrow**. The option `cov_type="HAC"` (errors robust to autocorrelation) takes this into account, approximately with only 36 points. Second, the straight line assumes **steady** growth. Yet we know that 2025 is different (prices, see 5.1.8). Let us add to the regression a **jump** in level in January 2025: the trend is then **6.5% a year** (interval 3.6% to 9.6%) and the jump **3.5%** (interval -0.8% to 8.0%). The intervals are wide, because three years provide only 36 points, and that of the jump contains zero: these data alone are not enough to establish it, and it is the catalog (5.1.8) that proves it. Still, both estimates are close to what the **built-in truth** says: demand growing by **6% a year** and catalog prices raised by **3%** on January 1, 2025.

> 🧪 **Remark.** The +8.2% trend of the first regression is a **mixture**: underlying growth (6%) and a one-off price rise (3%) spread over the whole series. It describes the past well, and predicts the future badly: if prices stop rising, growth will be closer to 6% than to 8.2%. An estimated trend is never a law; it is a **summary of the past** whose ingredients you must know.

### 5.1.7 The calendar: weekdays, unequal months

By day, the calendar dominates everything. We measure it with a **weekday index**, obtained in the same spirit as the monthly indices: the average revenue of each weekday, divided by the overall average.

```python
dow = j["revenue"].groupby(j.index.dayofweek).mean()
print((dow / dow.mean()).round(3).to_dict())          # 0 = Monday ... 6 = Sunday
```
<!--output-->
```text
{0: 0.972, 1: 0.882, 2: 0.93, 3: 0.994, 4: 1.174, 5: 1.39, 6: 0.657}
```

```python hide
di = dow / dow.mean()
for i, n in enumerate(["mon", "tue", "wed", "thu", "fri", "sat", "sun"]):
    NUM(f"dow_{n}", fmt(di[i], 3))
NUM("sat_sun", fmt(di[5] / di[6], 1))
cal = pd.Series(di.reindex(j.index.dayofweek).values, index=j.index).resample("MS").mean()
NUM("cal_min", fmt(cal.min(), 3)); NUM("cal_max", fmt(cal.max(), 3)); NUM("cal_gap", fmt((cal.max() / cal.min() - 1) * 100))
FG.weekdays(di)
```
<!--output-->
```text
NUM dow_mon 0.972
NUM dow_tue 0.882
NUM dow_wed 0.930
NUM dow_thu 0.994
NUM dow_fri 1.174
NUM dow_sat 1.390
NUM dow_sun 0.657
NUM sat_sun 2.1
NUM cal_min 0.984
NUM cal_max 1.019
NUM cal_gap 3.5
figure: ch05-weekdays.png
```

![Weekday index of daily revenue: Saturday is the strong day, Sunday the weak one.](figures/ch05-weekdays.png)

Saturday sells 1.390 times an average day, Sunday 0.657: Saturday sells **2.1 times as much** as Sunday. This weekly pattern is almost as marked as the yearly season (December sells 2.3 times as much as February), and it comes back every week: this is why we never compare "yesterday" with "the day before yesterday".

By month, the calendar acts more discreetly: a month with five Saturdays instead of four is mechanically a little stronger. By weighting each day by its index, we obtain a **monthly calendar factor** (an average per day: it describes the composition of the month, not its length). Over our 36 months, it varies from 0.984 to 1.019, a gap of **3.5%** between the best-endowed and the worst-endowed month. The effect is modest, but it is enough to produce changes of a few percent from one month to the next. For a fine analysis, we **correct** the month by dividing it by this factor; for a rough one, it is enough to know that it exists and to compare **full months** with full months.

> 🧭 **In practice.** For shops open every day, "working days" do not matter; for a company that closes on weekends, we would compare **months with the same number of working days**. Moving holidays (Easter) and school vacations are other calendar effects of the same type: we handle them with indicator variables (5.3.1).

### 5.1.8 Breaks and incidents

A real series is not a pretty curve: it contains **breaks** (a lasting change of level) and **incidents** (an exceptional day). Both distort a decomposition; we deal with them **first**.

#### A break: the 2025 catalog prices

If sales move from one level to another on January 1, we look for **what changed on that day**. Here, it is the price: let us compare the catalog price of each product in 2025 and in 2024.

```python hide
lines = O.read("order_lines.csv"); orders = O.read("orders.csv")
x = lines.merge(orders[["order_id", "order_date"]], on="order_id"); x["year"] = x["order_date"].str[:4]
pp = x.groupby(["product_id", "year"])["unit_price"].mean().unstack()
price_ratio = (pp["2025"] / pp["2024"]).dropna()
NUM("price_ratio_med", fmt(price_ratio.median(), 3)); NUM("price_ratio_min", fmt(price_ratio.min(), 3)); NUM("price_ratio_max", fmt(price_ratio.max(), 3)); NUM("n_products", len(price_ratio))
p24, p25 = x[x.year == "2024"]["unit_price"].mean(), x[x.year == "2025"]["unit_price"].mean()
NUM("avg_price24", fmt(p24, 2)); NUM("avg_price25", fmt(p25, 2)); NUM("price_change", fmt((p25 / p24 - 1) * 100))
```
<!--output-->
```text
NUM price_ratio_med 1.030
NUM price_ratio_min 1.030
NUM price_ratio_max 1.031
NUM n_products 120
NUM avg_price24 36.51
NUM avg_price25 37.85
NUM price_change 3.7
```

For the 120 products sold in both years, the ratio of the 2025 price to the 2024 price is **1.030** at the median (minimum 1.030, maximum 1.031): a **uniform rise of 3%**. The average price per line shows +3.7% (from \$36.51 to \$37.85) because the mix of products sold changes too; comparing product by product isolates the price effect. The consequence for the analysis: part of the 2025 growth is **not** demand. We separate it by **modeling the break** (as in 5.1.6) or by expressing the series in volumes (quantities) rather than in dollars.

#### Incidents: finding what stands out from the noise

The variant `daily_incidents.csv` contains abnormal days, without the file saying so. We look for them in two stages. First, the **exact checks**: a day that is present twice is found with a simple duplicate test on the date.

```python
ji = O.days(incidents=True)
print("duplicated dates:", ji.index[ji.index.duplicated()].strftime("%Y-%m-%d").tolist())
```
<!--output-->
```text
duplicated dates: ['2025-10-20']
```

Next, the **statistical** incidents: we fit a simple model of the day's revenue (weekday, month, promotion, trend), robust to extreme values, and we flag the days whose **residual** is very large. To compare gaps, we convert them to a **robust z-score**: the gap divided by its usual spread, measured with the **MAD** (median absolute deviation), which is not inflated by the incidents themselves.

```python
z = O.robust_residuals(ji)      # robust z-score of each day (model: weekday, month, promotion, trend)
flagged = z[z.abs() > 3.5]
print(len(flagged), "days flagged:")
print(flagged.round(1).to_string(header=False))
```
<!--output-->
```text
8 days flagged:
2023-02-12     3.8
2023-06-26    -3.6
2024-08-19    -4.2
2025-02-02    -3.5
2025-03-13    -6.2
2025-03-14    -3.7
2025-04-28    -4.0
2025-09-09    10.4
```

```python hide
v = O.read("truth_incidents.csv", parse_dates=["date"]); real = set(v["date"]); n_real = len(v)
stat = real - {pd.Timestamp("2025-10-20")}
for s in (3.5, 3.0):
    f = z[z.abs() > s]; fs = set(f.index)
    NUM(f"flag_{str(s).replace('.', '')}", len(fs)); NUM(f"true_{str(s).replace('.', '')}", len(fs & stat)); NUM(f"false_{str(s).replace('.', '')}", len(fs - stat))
NUM("n_real", n_real); NUM("n_stat", len(stat)); NUM("mad_pct", fmt((np.exp(z.attrs["mad"]) - 1) * 100, 0))
FG.incidents(z, sorted(real))
j_ok = O.days()["revenue"]; ji1 = ji[~ji.index.duplicated()]["revenue"]
NUM("sep_err", fmt(ji1["2025-09"].sum(), 0)); NUM("sep_ok", fmt(j_ok["2025-09"].sum(), 0)); NUM("sep_ratio", fmt(ji1["2025-09"].sum() / j_ok["2025-09"].sum(), 2))
```
<!--output-->
```text
NUM flag_35 8
NUM true_35 4
NUM false_35 4
NUM flag_30 18
NUM true_30 7
NUM false_30 11
NUM n_real 8
NUM n_stat 7
NUM mad_pct 24
figure: ch05-incidents.png
NUM sep_err 141,337
NUM sep_ok 113,453
NUM sep_ratio 1.25
```

![Robust z-score of each day. The orange points are flagged at the threshold of 3.5; the red circles are the incidents that were really injected.](figures/ch05-incidents.png)

At the threshold of 3.5, 8 days are flagged, of which 4 are real statistical incidents and 4 are false alarms; if we lower the threshold to 3, 18 days are flagged, of which 7 are real incidents and 11 are false alarms. **Let us open the built-in truth**: it contains 8 incident days (a three-day website outage, a large \$4,200 order from a business, an entry error that multiplies one day's revenue by ten, two days of exceptional shop closure, and the duplicated day). The duplicate is found by the exact check; of the 7 statistical incidents, the rule finds **4** at the threshold of 3.5 and **7** at the threshold of 3, at the price of false alarms.

The lesson is the one of every detector: **you can only detect what stands out from the noise**. A day's revenue fluctuates by about ±24% without any incident (this is the model's reference spread, derived from the MAD); an outage that removes 55% of a day's sales does not always rise above this level. Very marked incidents (the ×10 error) are found by every threshold; modest ones can be told apart from chance only at the price of false alarms. The threshold is chosen according to the **cost** of a mistake: letting an incident through, or checking a normal day for nothing.

What should you do with an incident, once it is found? There are three treatments, from the most to the least cautious.

- **Flag it** and keep the value (a real incident is part of the story: a real outage did cost sales).
- **Correct it** when it is an **entry error**: replace the value with its expected value, or with the right value found at the source. The September error takes the month from \$113,453 to \$141,337, that is, **1.25 times** the right value: left as it is, it would distort the trend and the forecast for the end of the year.
- **Exclude it** from the fitting of a model while keeping it in the data, when it is not representative of the future (an exceptional order).

> ⚠️ **Pitfall.** Silently deleting the days that "get in the way" is the best way to obtain forecasts that are too good to be true. Every treatment is **documented** (chapter 4 of Volume II): which date, which rule, what effect on the total.

### 5.1.9 Five classic pitfalls

1. **Comparing consecutive months of a seasonal series** (5.1.3): this measures the season, not the trend.
2. **Averaging percentages.** Revenue growth from 2024 to 2025 is **11.4%** overall; by channel, it is 0.5% for the Shop, 13.4% for Social, and 22.9% for the Website. The simple average of these three percentages is 12.3%, which is **not** the overall rate: the channels have different weights. Add up the amounts, then compute the percentage.
3. **Forgetting the edges of the series.** A moving average centered over twelve months loses six months at the start and six at the end: out of 36 months, the trend covers only 24. A decomposition that "invents" the trend at the ends goes wrong exactly where we want to forecast.
4. **Concluding from too few cycles.** Three years give only three values per calendar month, and only two ratios to the trend (the edges are lost), to estimate each seasonal index: one exceptional month weighs a lot. You must say so through the intervals (5.1.6), and not overinterpret.
5. **Smoothing before testing or forecasting.** A moving average creates a **false regularity**: its neighboring values share data, so they are highly correlated. Computing a standard deviation or a correlation on a smoothed series gives an illusory precision. We smooth to **look**, not to estimate.

```python hide
lg2 = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id"); lg2["year"] = lg2["order_date"].str[:4]
rev_c = lg2.pivot_table(index="channel", columns="year", values="amount", aggfunc="sum")
gc = (rev_c["2025"] / rev_c["2024"] - 1) * 100
NUM("g_shop", fmt(gc["Shop"])); NUM("g_social", fmt(gc["Social"])); NUM("g_website", fmt(gc["Website"])); NUM("g_mean", fmt(gc.mean()))
NUM("g_tot", fmt((rev_c["2025"].sum() / rev_c["2024"].sum() - 1) * 100))
```
<!--output-->
```text
NUM g_shop 0.5
NUM g_social 13.4
NUM g_website 22.9
NUM g_mean 12.3
NUM g_tot 11.4
```

> ✅ **Key takeaways.**
> - A time series can be decomposed into **trend, season, and residual**; the model is **multiplicative** when the size of the season grows with the level.
> - We compare with the **same period last year** (year-over-year change) or, to smooth out the noise, with the **rolling twelve-month growth**; never two consecutive months of a seasonal series.
> - A **seasonal index** is the average ratio to the trend, normalized to equal 1 on average; to **deseasonalize** is to divide by it.
> - The trend is measured by the slope of a straight line fitted to the **logarithm** of the deseasonalized series, with errors **robust to autocorrelation**, and it is read with its interval.
> - The **calendar** (weekdays, length of the months) is a strong short-term effect; **breaks** and **incidents** are dealt with before decomposing, and the treatment is documented.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.4 and exercises 5.1 to 5.6.
