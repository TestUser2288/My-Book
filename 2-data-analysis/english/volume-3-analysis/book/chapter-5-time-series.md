# Chapter 5: Time Series and Trend Analysis

> "A rising curve is good news only if you know how much it would have risen without the season."

The owner comes in with two questions that look alike and have nothing in common. The first: "**Are my sales really growing, beyond the season?**" Every year, December is the best month and February the worst, so comparing the current month with the previous one teaches almost nothing. The second: "**How much are we going to sell next December?**" The owner has to order products, plan staff, and negotiate storage space: for all that, a number is needed, and above all an idea of **how far off that number can be**.

Both questions belong to the analysis of **time series**, that is, measurements repeated at regular intervals: the revenue of each day, each week, each month. What makes them special is that **order matters**: we cannot shuffle the rows as we would with customers, because neighboring values look alike (a Monday looks like the previous Monday, a December like the December before) and because the future resembles the past only in certain ways.

## The path through this chapter

- **5.1 Trends and seasonality**: we learn to **decompose** a series into a trend (where are we going?), a season (what repeats), and a residual (what is left), to compare honestly with the same period last year, to compute seasonal indices by hand, to take the calendar into account, and to spot breaks and incidents before they distort the analysis.
- **5.2 Moving averages and simple forecasts**: we smooth a series, build baseline forecasts (naive, seasonal, exponential smoothing), and above all learn to **evaluate them honestly**, on data the model has not seen, with error measures whose flaws we know.
- **5.3 ➕ Seasonality and forecasting for planning**: regression with indicator variables, the seasonal ARIMA model (in one page), forecasting by channel and for the total, the effect of the horizon, "with or without a promotion" scenarios, and turning a forecast into decisions about stock and staff.
- **Chapter summary**: what we answer the owner, with the numbers.

> 🧭 **Core path.** Sections 5.1 and 5.2 are enough to answer the first question and to produce a forecast you can defend. Section 5.3 (optional) deals with planning.

## The chapter's data

> 📦 **The data.** The chapter's series is `daily_activity.csv`: **1,096 days** (from January 1, 2023 to December 31, 2025) with the number of orders and the shop's **revenue with tax** (prices include sales tax, as everywhere in this series; the Shop, Website, and Social channels are added together), the temperature, the rain, a promotion indicator, and the day's advertising spend. A variant, `daily_incidents.csv`, contains the same days with **injected incidents** (a website outage, an entry error, a duplicated day…): we use it in 5.1.8. The data are **simulated** and the **built-in truth** is known: demand grows by 6% a year, the season follows a fixed monthly profile, Saturday sells more than Sunday, a promotion increases orders by 18%, and prices went up by 3% on January 1, 2025. We will reveal it as the chapter goes along, to measure what the analysis recovers and what it misses.


Before any calculation, **let us look at the series**. The three years of monthly revenue, overlaid, already tell most of the story.

![Monthly revenue of the three years, overlaid: the season repeats from one year to the next, and each year stands, overall, higher than the one before.](figures/ch05-years.png)

Annual revenue goes from \$1,138,932 in 2023 to \$1,189,461 in 2024 (**+4.4%**), then to \$1,324,764 in 2025 (**+11.4%**). But the year is made of twelve very unequal months, and the growth visible to the eye in the figure mixes three things: an underlying **trend**, a **season** that comes back every year, and **noise**. Untangling these three components is the whole purpose of the next section.

> ⚠️ **A pitfall to start with.** Two numbers look like an answer: "+11.4% in 2025" and "December: +19.4% compared with November" (in 2024). The first compares periods **of the same kind** (two full years); the second compares two months that the season alone is enough to set apart. Knowing which one is information and which one is an artifact of the calendar is the central skill of this chapter.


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


The trend is smooth and rising: from July 2023 to June 2025, it goes from \$95,281 to \$109,291 a month. The centered moving average cannot be computed at either end (it needs six months before and after), which is a first pitfall that we will meet again (5.1.9).

### 5.1.2 Choosing the time step: day, week, or month

The same series exists at several **time steps**: 1,096 points by day, about 157 by week, 36 by month. The choice is not neutral.

- **By day**, the series is dominated by the **calendar** (Saturday sells more than Monday) and by chance: we mostly see noise and a jagged weekly pattern.
- **By week**, the jagged pattern disappears (each week contains each weekday once); what remains is the yearly season and the noise.
- **By month**, the series is readable, but it has only 36 points, and its months have **unequal lengths** (28 to 31 days) and unequal compositions (four or five Saturdays).


![The same revenue from September to December 2025, by day, by week, and by month.](figures/ch05-time-steps.png)

One example is enough to make us wary of raw months. February 2025 sold \$72,642 and January \$89,179: February is **18.5%** lower. But January has 31 days and February 28: **per day**, February sells \$2,594 against \$2,877 in January, which is only **9.8%** less. Nearly half of the apparent gap comes simply from the length of the month.

> 🧭 **In practice.** Choose the time step according to **the decision**. Weekly replenishment is managed by the week; an annual budget by the month. Always keep the series at the finest step: you can always aggregate, you can never disaggregate. And do not aggregate percentages (5.1.9): **add up** the amounts, then compute the percentage.

### 5.1.3 Comparing with the same period last year

The season makes it pointless to compare a month with the one before: December always beats November. The honest comparison sets a month against **the same month of the previous year**, when the season is the same: this is the **year-over-year change**.

$$\text{year-over-year change}_t=\frac{y_t}{y_{t-12}}-1.$$

It removes the season, but it stays **noisy** when it is computed month by month. We can see it in 2025: the monthly changes range from -1.2% to 18.5%, with a standard deviation of 6.2 percentage points, while the year as a whole grows by 11.4%. One isolated month that is "down 1%" does not disprove a growth of 11%.


To smooth out the noise without losing the comparison with last year, we use the **rolling twelve-month growth**: we add up the **last twelve months** and compare them with the sum of the twelve months one year earlier. This measure always covers a full year, and therefore the whole season. Its values tell the story of an acceleration: 4.4% at the end of 2024, 5.1% at the end of March 2025, 5.0% at the end of June, 7.4% at the end of September, and 11.4% at the end of 2025. Growth is therefore not spread evenly: compared with the same half of 2024, the first half of 2025 gains 7.7% and the second 14.3%. Keep in mind, however, that this measure **lags**: a rise that happened in January enters it only month after month, and counts in full only after a year.

> ⚠️ **Pitfall: comparing consecutive months.** From December 2024 to January 2025, revenue "collapses" by **43.3%**. Nobody will conclude that it is a disaster: January always comes right after December. Comparing two neighboring months of a seasonal series measures the season, not the trend. When you really must compare a month with the previous one, do it on the **deseasonalized** series (5.1.4 and 5.1.5).

### 5.1.4 Seasonal indices, computed by hand

A **seasonal index** tells how far a month departs from an average month **because of the season alone**. The classical method has three steps, which we first go through on **quarters** (twelve numbers, easy to handle by hand), then apply to months.

1. **Isolate the trend**: a moving average centered over a full cycle. With quarters, a cycle has four periods; for the average to be centered on one precise quarter, we take 0.5 times the oldest quarter, the three middle ones in full, and 0.5 times the most recent, all divided by 4.
2. **Ratio to the trend**: we divide the observed value by this average; a ratio of 1.3 means "30% above the underlying level".
3. **Average by position**: we average the ratios of the same quarter over the years, then **normalize** so that the mean of the indices is 1.


Here are steps 1 and 2, on the eight quarters for which the centered average exists (the first two and the last two quarters of the series have none).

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


![Weekday index of daily revenue: Saturday is the strong day, Sunday the weak one.](figures/ch05-weekdays.png)

Saturday sells 1.390 times an average day, Sunday 0.657: Saturday sells **2.1 times as much** as Sunday. This weekly pattern is almost as marked as the yearly season (December sells 2.3 times as much as February), and it comes back every week: this is why we never compare "yesterday" with "the day before yesterday".

By month, the calendar acts more discreetly: a month with five Saturdays instead of four is mechanically a little stronger. By weighting each day by its index, we obtain a **monthly calendar factor** (an average per day: it describes the composition of the month, not its length). Over our 36 months, it varies from 0.984 to 1.019, a gap of **3.5%** between the best-endowed and the worst-endowed month. The effect is modest, but it is enough to produce changes of a few percent from one month to the next. For a fine analysis, we **correct** the month by dividing it by this factor; for a rough one, it is enough to know that it exists and to compare **full months** with full months.

> 🧭 **In practice.** For shops open every day, "working days" do not matter; for a company that closes on weekends, we would compare **months with the same number of working days**. Moving holidays (Easter) and school vacations are other calendar effects of the same type: we handle them with indicator variables (5.3.1).

### 5.1.8 Breaks and incidents

A real series is not a pretty curve: it contains **breaks** (a lasting change of level) and **incidents** (an exceptional day). Both distort a decomposition; we deal with them **first**.

#### A break: the 2025 catalog prices

If sales move from one level to another on January 1, we look for **what changed on that day**. Here, it is the price: let us compare the catalog price of each product in 2025 and in 2024.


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


> ✅ **Key takeaways.**
> - A time series can be decomposed into **trend, season, and residual**; the model is **multiplicative** when the size of the season grows with the level.
> - We compare with the **same period last year** (year-over-year change) or, to smooth out the noise, with the **rolling twelve-month growth**; never two consecutive months of a seasonal series.
> - A **seasonal index** is the average ratio to the trend, normalized to equal 1 on average; to **deseasonalize** is to divide by it.
> - The trend is measured by the slope of a straight line fitted to the **logarithm** of the deseasonalized series, with errors **robust to autocorrelation**, and it is read with its interval.
> - The **calendar** (weekdays, length of the months) is a strong short-term effect; **breaks** and **incidents** are dealt with before decomposing, and the treatment is documented.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.4 and exercises 5.1 to 5.6.


## 5.2 Moving averages and simple forecasts

The owner's second question, "how much are we going to sell next December?", asks us to **forecast**. We start with the basic tool of all smoothing, the moving average, then build deliberately **simple** forecasts, and spend most of the section on what separates an analyst from a fortune-teller: **evaluating** a forecast honestly, on data the method has not seen, and saying how far off it can be.

### 5.2.1 Moving averages: smoothing in order to look

A **moving average** replaces each value with the average of its neighbors. Three versions are enough.

- The **simple moving average** ("trailing window") averages the last $w$ days, today included. It uses only the past: it is the version for **real-time monitoring**.
- The **centered moving average** averages the values around the day (for example three days before and three after). It follows the curve better, but it uses the future: it is the version for **looking back** (the one that extracts the trend in 5.1).
- The **exponential moving average** gives a weight that **decreases** with age: yesterday's value counts more than last month's. It is written recursively, $s_t=\alpha\,y_t+(1-\alpha)\,s_{t-1}$, with a parameter $\alpha$ between 0 and 1: the larger $\alpha$ is, the faster the curve reacts.

An example by hand, with $\alpha=0.5$ and three values 100, 110, and 90: we set $s_1=100$; then $s_2=0.5\times110+0.5\times100=105$; then $s_3=0.5\times90+0.5\times105=97.5$. The last smoothed value (97.5) takes all three points into account, with weights 0.5, 0.25, and 0.25 going back in time.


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


The error falls from 7.0% to 6.0%: the leakage improves the result **artificially** by letting the method see the seasons of 2025. In production, this gain would vanish.

**Rule 2: measure the error with the right ruler.** Here are four common measures, illustrated on three months with actual values $y=(100,\,120,\,80)$ and forecasts $f=(110,\,100,\,90)$: the errors (forecast minus actual) are $(+10,\,-20,\,+10)$, that is, 10, 20, and 10 in absolute value.

| Measure | Formula | Example | What it says |
|--------------------------|------------------------------|----------|------------------------------|
| **MAE** (mean absolute error) | mean of $\lvert y-f\rvert$ | 13.3 | the typical error, **in the unit** of the series (here dollars) |
| **RMSE** (root mean squared error) | $\sqrt{\text{mean of }(y-f)^2}$ | 14.1 | like the MAE, but it **punishes large errors**; always ≥ MAE |
| **MAPE** (mean absolute percentage error) | mean of $\lvert y-f\rvert/\lvert y\rvert$ | 13.1% | a **percentage**, comparable between series |
| **MASE** (mean absolute scaled error) | MAE divided by the error of a seasonal naive forecast on the training data | — | below 1: a smaller error than the baseline's on the training data |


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


On the total of the 28 days, here are the mean absolute error, the bias (the mean error), and the standard deviation of the error.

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


A day of known level fluctuates by **22%** around its expected value, which means a mean absolute error that **cannot be reduced** of about **\$630** a day, for an average revenue of \$3,627. Our best daily method (Holt-Winters, \$718 on average over the origins) is **very close to this floor** (less than a hundred dollars away): there is almost nothing to gain from refining it. At the scale of the month (1,000 orders in June 2025), the spread falls to 4.1%, and the floor of the mean absolute error to about **3.2%**. Our monthly forecasts are between 7.0% and 7.2%: the gap to the floor (around 4 percentage points) comes mostly from the **change of regime** of 2025 (higher prices, orders growing faster), which the 24 months of history could not anticipate.

> ✅ **Key takeaways.**
> - A **moving average** smooths in order to look; it lags by $(w-1)/2$ periods and is not suited to statistical estimation.
> - A good forecast starts with **simple baselines** (seasonal naive, seasonal naive × growth); a sophisticated method must **clearly beat** them.
> - We evaluate on data that come **after** the training data, without leakage, with a suitable measure (MAE first; MAPE with caution), and at **several origins** when possible.
> - A forecast is given with an **interval**, checked on origins that were not used to calibrate it.
> - Chance sets a **floor on the error**: by day, about 22%; by month, a few percent. A method that comes close to it is good enough.

> 📒 **Practice.** Workbook, chapter 5: applications 5.5 to 5.7 and exercises 5.7 to 5.10.


## 5.3 ➕ Going further: seasonality and forecasting for planning

> 🧭 **Supplementary section.** It extends 5.1 and 5.2 toward the use the owner makes of a forecast: planning. It presents regression with indicator variables (which can take promotions and calendars into account), the seasonal ARIMA model (in one page), forecasting by channel, the effect of the horizon, scenarios, and the translation of a forecast into stock and staff. Nothing that follows is needed for the rest of the volume.

The methods of 5.2 extend the past without understanding **why** sales vary. Yet the owner knows things about the future: the promotion calendar, the planned weeks of advertising, the public holidays. A forecast made for **planning** must use them, and put an order of magnitude on them.

### 5.3.1 Regression with indicator variables

The idea is that of chapter 3 (linear regression), applied to time: we explain each day's level of sales by a **calendar** (the month, the weekday), by **decisions** (promotion, advertising spend), and by a **trend**. The categorical variables (month, weekday) become **indicator variables**: for each category, a column equal to 1 if the day belongs to it, 0 otherwise. We take the **logarithm** of the explained variable, so that the coefficients can be read as **percentage** effects (a coefficient of 0.17 corresponds to a rise of about 19%: $e^{0.17}-1$).

We explain the **number of orders** rather than revenue: the number of orders is not affected by discounts and price rises, which would blur the effects we want to isolate. For advertising, we use the spend of the **last seven days** (in thousands of dollars), because the effect of one day of advertising spreads over the following days.

```python
dj = j.reset_index()
dj["month"], dj["dow"] = dj["date"].dt.month, dj["date"].dt.dayofweek
dj["t"] = (dj["date"] - dj["date"].min()).dt.days / 365.25
dj["ads7"] = dj["ad_spend"].rolling(7, min_periods=1).sum() / 1000     # spend of the last 7 days, $ thousand
tr5, te5 = dj[dj["date"] < "2025-01-01"], dj[dj["date"] >= "2025-01-01"]
formula = "np.log(order_count) ~ C(month) + C(dow) + promo_active + ads7 + t"
mod = smf.ols(formula, tr5).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
pct = lambda c: (np.exp(mod.params[c]) - 1) * 100
print({c: round(float(pct(c)), 1) for c in ("promo_active", "ads7", "t")})
```
<!--output-->
```text
{'promo_active': 21.7, 'ads7': -0.8, 't': 4.7}
```


![Effects estimated by the regression (blue points, with their 95% interval) and built-in values (red diamonds).](figures/ch05-regression-effects.png)

A **promotion day** increases orders by **21.7%** (interval 14.8% to 29.0%). The **built-in truth** is +18%: it falls inside the interval, and the analysis has recovered the order of magnitude. The **trend** is estimated at 4.7% a year (interval 2.2% to 7.3%) for a built-in 6%: same finding. For **advertising**, the estimate is -0.8% per thousand dollars spent over seven days, with an interval of -6.4% to 5.2%: **zero is well inside the interval**. The built-in truth is an effect of +1.5%, which does exist; the analysis cannot tell it apart from chance with two years of daily data, because an effect of 1.5% is drowned in the variations of the number of orders from one day to the next (about ±21%). This is not proof that advertising is ineffective: it is a lack of **power** (section 2.5), and only a deliberate experiment (testing advertising in some weeks only) could settle the matter.

The regression can also be used to **forecast**, provided the variables are known in advance: the calendar is known, the promotion program is decided, the advertising is planned. Let us forecast the orders of 2025 with the model fitted on 2023-2024, then convert them into revenue with the **average order value** of the training period.

```python
pred = np.exp(mod.predict(te5)) * np.exp(mod.mse_resid / 2)      # correction for undoing the logarithm
actual = te5.set_index("date")["order_count"]
by_month = pd.DataFrame({"actual": actual, "forecast": pred.values}).resample("MS").sum()
bias = (by_month["forecast"].sum() / by_month["actual"].sum() - 1) * 100
print("monthly MAPE on orders:", round(O.mape(by_month["actual"], by_month["forecast"]), 1), "% | bias:", round(bias, 1), "%")
```
<!--output-->
```text
monthly MAPE on orders: 4.4 % | bias: -2.9 %
```


On **orders**, the monthly error is 4.4% (bias of -2.9%), better than that of all the simple methods of 5.2 on revenue. The two are not quite comparable: here the regression benefits from **knowing the promotion calendar and the advertising spend of 2025**, and it is not affected by the price effect. If we convert to dollars with the average order value of 2023-2024 (\$99.3, while it is \$102.3 in 2025), the error on revenue is 6.6% (bias of -5.8%): the price rise of 2025, which the model has not seen, brings the error back to the level of the simple methods of 5.2 (7.0% for the best).

> 💡 **Intuition.** The regression does not predict better **because it is smarter**, but because it knows one more thing: the calendar. Its advantage disappears when what we think we know in advance is wrong or incomplete, as it is here for prices.

### 5.3.2 The seasonal ARIMA model, in one page

**ARIMA** models are the classical family of statistical forecasting. Their name describes their ingredients: an **autoregressive** part (AR: today's value depends on those of yesterday and the day before), an **integration** part (I: we work on the **changes** rather than on the levels, to remove the trend), and a **moving average** part (MA: we correct with the help of recent errors). The **seasonal** version applies the same ideas to the pattern that repeats (here, every 7 days). We write $(p,d,q)\times(P,D,Q)_s$ for the orders of each part and the period $s$; the model $(1,1,1)\times(0,1,1)_7$ is a classic for daily series.

In practice, `statsmodels` takes care of it: we supply the series (in logarithms, so that the season is multiplicative) and the orders, and we get forecasts with their intervals.

```python
import statsmodels.api as sm
recent = np.log(y[:"2025-09-30"].iloc[-180:])                     # the last 180 days known
fitted = sm.tsa.SARIMAX(recent, order=(1, 1, 1), seasonal_order=(0, 1, 1, 7)).fit(disp=False, maxiter=50)
fc = np.exp(fitted.forecast(28))                                  # the 28 days after September 30, 2025
print("October 1 to 28, 2025: forecast", round(fc.sum()), "dollars; actual", round(y["2025-10-01":"2025-10-28"].sum()), "dollars")
```
<!--output-->
```text
October 1 to 28, 2025: forecast 107991 dollars; actual 108802 dollars
```


For October 2025 (28 days), this model forecasts \$107,991 against \$108,802 achieved. One isolated fit proves nothing. So let us compare this model with Holt-Winters, as in 5.2.4, at 24 origins (one every two weeks in 2025), with a horizon of 28 days: the daily MAE is \$718 for the seasonal ARIMA model and \$690 for Holt-Winters; the error on the 28-day total is 12.4% against 10.0%. (Holt-Winters scored \$718 in 5.2.4: there it was fitted on 120 days instead of 180, and judged on 48 origins.) **The more learned model does no better**: at this time step and on this series, it finds the weekly structure that Holt-Winters already captures.

> ⚠️ **Caution with ARIMA.** These models require you to **choose orders** and to check that the series is stationary after differencing, and their parameters can become unstable when data are scarce: when we added explanatory variables to them on a series of 24 months, we obtained autoregressive coefficients stuck at 1 and very biased forecasts. ARIMA is worth its price when you have **many series to forecast** and the time to watch over them. For a shop, exponential smoothing and regression with a calendar are almost always enough.

### 5.3.3 Forecasting the total or forecasting by channel?

The owner wants one number for the whole, but the channels do not move alike: from 2024 to 2025, the Shop grows by 0.5%, Social by 13.4%, and the Website by 22.9%. Two strategies: forecast **the total directly**, or forecast **each channel** and add up (the "bottom-up" approach). A third one splits the forecast of the total according to the observed **shares** of each channel ("top-down").

```python
cc = O.revenue_by_channel()                                           # monthly revenue by channel
bu = sum(O.trend_index_forecast(cc[c], "2024-12-01") for c in cc)     # bottom-up: sum of the channel forecasts
direct = O.trend_index_forecast(cc.sum(axis=1), "2024-12-01")         # direct forecast of the total
actual = cc.sum(axis=1)["2025-01-01":]
print("MAPE of the total: direct", round(O.mape(actual, direct), 1), "% | bottom-up", round(O.mape(actual, bu), 1), "%")
```
<!--output-->
```text
MAPE of the total: direct 7.0 % | bottom-up 6.9 %
```


For the **total**, the two approaches are equivalent (6.99% for the direct forecast, 6.92% for the sum of the channels). The point of forecasting by channel lies elsewhere: it gives a forecast **for each channel**, useful for planning the website's stock and the shop's staff. And for that, starting from the total can be **bad**: splitting the total according to the shares of 2023-2024 gives an error of 19.5% for the Website, against 10.5% when the channel is forecast directly, because the Website's share is growing (and a fixed split does not know it). For the Shop, the two approaches are comparable (10.2% and 9.3%). For Social, the small channel, it is the other way around: splitting the total does a little better (12.2% against 14.4%), because its share hardly moves and its own series is very noisy.

> 🧭 **In practice.** Forecast at the level where you **decide**: the total for the budget, the channel for logistics, the category for purchasing. The further down you go, the more chance weighs (5.2.6): below a certain level of detail, an individual forecast is less reliable than a split of the total.

### 5.3.4 The effect of the horizon

Does a longer horizon give a worse forecast? For **levels**, yes; for **sums**, not necessarily. Let us compare two methods on the total of $h$ days, for $h$ from 7 to 84, at all the weekly origins from January to early October 2025: the first extends the **recent level** (the mean of the last 28 days), the second takes the **same day last year**, adjusted by the recent level. (Here that level is measured over the last 56 days instead of the 28 of 5.2.4, and there are fewer origins: the error at 28 days is therefore not exactly the same.)

```python
tab_h = O.error_by_horizon(y)                  # relative error (%) on the total of h days
print(tab_h.round(1).to_string())
```
<!--output-->
```text
    recent level (flat)  last year × recent level
7                  12.9                      12.5
14                 11.2                       8.8
28                 10.5                       6.5
56                 11.9                       4.6
84                 12.9                       4.5
```


![Relative error on the total of the next h days, by horizon, for a flat forecast and for a seasonal forecast.](figures/ch05-horizon.png)

The **seasonal** method improves with the horizon: the error goes from 12.5% for one week to 6.5% for 28 days and 4.5% for 84 days, because day-to-day chance **evens out** when we add up, while the season is known. The **flat** forecast does not benefit from this effect: it does not improve (12.9% at one week, 12.9% at 84 days) because it ignores the fact that the season **changes** the level. Two practical consequences: forecast **sums** rather than isolated days, and give a long-term forecast its season.

> ⚠️ **Pitfall.** A **relative** error that falls with the horizon does not mean that the long term is easy. It falls because we add up; but the **bias in level** (the change of regime of 2025) does not fade away, and it weighs more on horizons that cannot be corrected along the way.

### 5.3.5 Scenarios rather than one number

The owner asks "how much next December?". An honest answer is a **central number** accompanied by **scenarios** that say what would make it vary. December 2025 brought in \$183,845. For December 2026, the question is **growth**, and we have known since 5.2 that it is the main unknown. Three scenarios:

- **cautious**: the growth of 2024 (+4.4%), that is, without any price effect;
- **central**: the **underlying trend** estimated in 5.1.6 (+6.5% a year), without a new price rise;
- **with a price rise**: the underlying trend, plus a price increase of 3% as in 2025.

```python
dec25 = m["2025-12-01"]
scen = {"cautious": dec25 * (1 + 0.044), "central": dec25 * (1 + 0.065), "price rise": dec25 * 1.065 * 1.03}
print({k: round(v) for k, v in scen.items()})
```
<!--output-->
```text
{'cautious': 191934, 'central': 195795, 'price rise': 201669}
```


![Monthly revenue of the last three years and three scenarios for December 2026.](figures/ch05-scenarios.png)

The three scenarios give \$191,934, \$195,795, and \$201,669 for December 2026. By comparison, the "trend × indices" method fitted on all 36 months forecasts \$190,904, **just below the cautious scenario**: the straight line fitted on three years is a little more cautious than the central scenario, but it tells the same story. The gap between the cautious scenario and the one with a price rise is about **5%**, and it comes from our **assumptions** (growth, and above all the price), not from the model. It is not the whole uncertainty: even if one of the assumptions turned out to be exactly right, the chance of the month (5.2.6) would add a few percent one way or the other.

Scenarios also help to **weigh a decision**. For November, the regression of 5.3.1 gives the effect of a promotion: +21.7% orders on promotion days. "Black Friday" covers nine days of November; without it, the month's orders would fall by about **6.1%**, once the effect of the nine days is removed (assuming that these are genuinely extra purchases, not purchases brought forward or delayed by a few days).


> 🧭 **In practice.** Present three numbers and one sentence: "Between X and Z, with Y as the central number; the gap comes mostly from the pricing policy". This is better than one falsely precise number, and it tells the owner **what they can act on**.

### 5.3.6 From the forecast to decisions: stock and staff

A forecast is worth only the decisions it informs. Here are two worked examples for December 2026.

**Staff.** The central scenario forecasts \$195,795 of revenue in December. With an average order value of about \$100, this makes about 1,958 orders, or 63 a day on average. Days are not equal: Saturday weighs 1.390 times an average day (5.1.7), which makes about 88 orders on a December Saturday. If one employee prepares about **20 orders a day** (an illustrative assumption: checking, packing, shipping; to keep things simple, we count all orders, including those of the physical shop), 5 people are needed on peak Saturdays, against 4 on an average day: sizing the team on the average would leave it overwhelmed every Saturday. To cover the uncertainty, we check the result with 3% more orders (about 90 on a Saturday): the number of people does not change. Be careful: the "price rise" scenario does not bring these extra orders; it raises the amount of each order, not their number.

**Stock.** For a popular product, safety stock protects against the gap between forecast demand and actual demand during the replenishment lead time. A classic formula is

$$\text{safety stock}=z\times\sigma_d\times\sqrt{L},$$

where $\sigma_d$ is the standard deviation of **daily** demand, $L$ the lead time in days, and $z$ a coefficient tied to the target service level ($z=1.65$ for 95%, that is, 95 chances in 100 of not running out during this lead time, if demand roughly follows a normal distribution).


For the best-selling product of November and December 2025, demand is 3.69 units a day on average, with a standard deviation of 2.61. For a replenishment lead time of 14 days and a service level of 95%, the safety stock is about **16 units**; the stock needed at the moment of ordering is 52 units to cover the expected demand during the lead time, plus this safety stock, that is, **68 units**. A more demanding service level (99%; $z=2.33$) increases the safety stock by about 40%: **every point of service has a cost**, and the choice belongs to the owner.

### 5.3.7 When a simple model is enough

Let us sum up this chapter on the question that matters: **which tool for which situation?**

| Situation | Recommended tool | Why |
|------------------------------|------------------------------|------------------------------|
| Little history (less than three years), decision to within ±10% | Seasonal naive × growth | No further off than the others, explained in one sentence |
| Promotion or advertising calendar known in advance | Regression with indicator variables | Uses what we know of the future, gives effects in numbers |
| Short-term daily forecast | Holt-Winters (7-day season) | Almost reaches the floor set by chance |
| Forecast by channel or category | A simple method applied to each series, then a comparison with the total | Shares change; a fixed split can go badly wrong |
| Many series to follow, long data | Seasonal ARIMA or automatic methods | Only if you have the time to watch over them |
| Likely change of regime (price, new channel) | Scenarios | No model knows about it: we say what we assume |

> ✅ **Key takeaways.**
> - **Regression with indicator variables** (month, weekday, promotion, advertising, trend) forecasts well when the **known** part of the future is used; it gives effects in %, with their interval: the promotion is detected, an advertising effect of +1.5% stays in the noise.
> - An **ARIMA** model is not better by nature: on this series, it does no better than exponential smoothing, while asking for more care.
> - Forecast **at the level where you decide**; sums are easier to forecast than isolated days; the season helps all the more as the horizon is long.
> - A forecast made for planning is presented as **scenarios**, and translated into decisions (peak staff, safety stock) with a **chosen** service level.

> 📒 **Practice.** Workbook, chapter 5: applications 5.8 and 5.9 and exercises 5.11 and 5.12.


## Chapter 5 summary

You can now:

- **decompose** a series into **trend, season, and residual**, additive or multiplicative, and recognize that the season is multiplicative when its size grows with the level (the December/February ratio stays close to 2.5 while the difference in dollars increases);
- **compare honestly**: with the same period last year, or over a rolling twelve months, never consecutive months of a seasonal series; **add up** the amounts before computing a percentage;
- **compute seasonal indices** by hand (ratio to the centered moving average, averaged by position, normalized), **deseasonalize**, and use `seasonal_decompose` and STL;
- **measure a trend** by the slope of the logarithm of the deseasonalized series, with errors robust to autocorrelation, and read it with its interval; separate underlying growth from a **break** (the price rise of 2025);
- **take the calendar into account** (weekday, length and composition of the months) and **deal with incidents**: find them (exact checks, robust z-score), choose a threshold according to the cost of mistakes, correct or flag, and document it;
- **smooth** (simple, centered, exponential moving average) while knowing the lag and the false regularity;
- **forecast** with simple baselines, **evaluate** without temporal leakage, with a suitable measure and at several origins, **give an interval** and check it, and know the **floor** set by chance;
- (optionally) **regress** on calendar and decision indicators, **compare** with a seasonal ARIMA model, **forecast by channel**, measure the effect of the **horizon**, build **scenarios**, and derive decisions about staff and stock.

The chapter's numbers, which answer the owner:

| Question | What we measured |
|--------------------|----------------------------------------|
| Are sales really growing? | yes: 8.2% a year on average (interval 6.4% to 10.0%); with the 2025 price rise set apart, 6.5% of underlying growth (3.6% to 9.6%) and a 3.5% jump in level (-0.8% to 8.0%) |
| Comparison with last year | +4.4% in 2024, +11.4% in 2025; rolling twelve-month growth from 4.4% at the end of 2024 to 11.4% at the end of 2025 |
| Season | December 1.583 times an average month, February 0.677; Saturday 1.390 times an average day, Sunday 0.657 |
| Incidents | at the threshold of 3.5, 4 statistical incidents out of 7 found (and 4 false alarms); at the threshold of 3, 7 out of 7 (and 11 false alarms) |
| Forecasting 2025 from 2023-2024 | seasonal naive: MAPE 10.2%; with growth: 7.2%; trend × indices: 7.0%; Holt-Winters: 7.1%; these last three underestimate the year by about 6% (change of regime) |
| Forecasting 28 days, day by day | MAE of \$718 a day for Holt-Winters, floor set by chance of about \$630; on the 28-day total, the error is 7.2% for the best method |
| Next December | \$191,934 (cautious), \$195,795 (central), \$201,669 (with a price rise of 3%); model: \$190,904 |

**The thread running through the chapter fits in one sentence: a time series is read by separating what comes back from what changes, and a forecast is judged by its ability to beat a simple number, with the uncertainty written next to it.** The most costly errors are not errors of modeling; they are **changes of regime** (a price rise, a new competitor) that nobody could see in the history, and that we must name rather than let a model absorb them.

> 🧭 **In practice: checklist for a time series analysis.**
> 1. Is the time step that of the decision (day, week, month)? Are the months comparable (length, calendar)?
> 2. Have we looked for incidents and breaks before decomposing, and recorded what we did about them?
> 3. Is the comparison made with the same period last year (or over a rolling twelve months)?
> 4. Has a seasonal naive baseline been computed, and does the chosen method clearly beat it?
> 5. Is the evaluation done in time (without leakage), with a stated measure and, if possible, several origins?
> 6. Does every forecast come with an interval or scenarios, and with what would change them?

Chapter 6 deals with a subject that touches everything so far: how to **choose** the numbers we follow, that is, design **key performance indicators** (KPIs), connect them in a **tree**, and set **targets** and **thresholds** that keep us from reacting to noise.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.9 (components and comparisons, seasonal indices and decomposition, calendar, incidents, moving averages, forecasting 2025, several origins, regression with indicator variables, next December and planning) and exercises 5.1 to 5.12.
