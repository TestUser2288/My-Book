## 1.3 Spotting patterns and anomalies

> **The owner's question.** "There were some strange days last year: I remember a website outage, but I no longer know when. Can you find them, and tell me whether it's serious?"

A sales series is made of **regular patterns** (the season, the day of the week, the trend) and of **departures from the road** (an outage, an error, an event). Telling them apart is the heart of exploring a series: **you can only spot what is abnormal once you know what is normal**. This section therefore starts with the patterns, then looks for the anomalies, and ends with the question that decides what to do about an anomaly: what is it?

### 1.3.1 Regular patterns: the week and the year

Two rhythms overlap in sales: the **week** (a Saturday is not a Tuesday) and the **year** (December is not February). We measure them with a **profile**: the average by day of the week, or by month, divided by the overall average.

```python
jx = days.assign(wd=days["date"].dt.dayofweek, month=days["date"].dt.month)
avg = jx["order_count"].mean()
week = (jx.groupby("wd")["order_count"].mean() / avg).round(2)
year = (jx.groupby("month")["order_count"].mean() / avg).round(2)
print("daily average:", round(avg, 1), "orders")
print("index by day of the week (Mon to Sun):", week.tolist())
print("index by month (Jan to Dec):", year.tolist())
```
<!--output-->
```text
daily average: 33.2 orders
index by day of the week (Mon to Sun): [0.95, 0.9, 0.94, 0.99, 1.15, 1.39, 0.67]
index by month (Jan to Dec): [0.85, 0.74, 0.84, 0.91, 0.98, 0.93, 0.87, 0.71, 1.03, 1.03, 1.42, 1.68]
```

```python hide
O.fig_seasonality()
```
<!--output-->
```text
figure: ch01-seasonality.png
```

![Average orders by day of the week (left) and by month (right).](figures/ch01-seasonality.png)

The average is 33.2 orders a day, but there is **no such thing as a typical day**: a Saturday is worth 1.39 times the average, a Sunday 0.67 times; December is worth 1.68 times the average, February 0.74. These two rhythms have an immediate practical consequence for detecting anomalies: **comparing a Sunday in February with the overall average makes no sense**. The reference for a day must be a **similar** day.

### 1.3.2 A change of level

Another pattern is the **change of level**: from some date on, the series starts to run around another value. It can come from a decision (a price change), an event (a new channel opening), or an error (a change of unit, Volume II).

Has the monthly average order value changed level? Let us look at it bluntly first, then for the same products.

```python
cc = orders.assign(year=orders["order_date"].dt.year, month=orders["order_date"].dt.month)
pm = cc.groupby(["year", "month"])["order_value"].mean().unstack(0)
print("average order value 2025 / 2024, month by month:", (pm[2025] / pm[2024]).round(2).tolist())
l2 = lines.merge(orders[["order_id", "order_date"]], on="order_id")
l2 = l2.merge(products[["product_id", "selling_price"]], on="product_id")
index = (l2["unit_price"] / l2["selling_price"]).groupby(l2["order_date"].dt.year).mean()
print("price paid / catalog price, by year:", index.round(3).to_dict())
```
<!--output-->
```text
average order value 2025 / 2024, month by month: [1.08, 1.09, 1.05, 1.02, 1.01, 0.96, 1.08, 1.01, 1.01, 1.04, 1.02, 1.07]
price paid / catalog price, by year: {2023: 1.0, 2024: 1.0, 2025: 1.03}
```

```python hide
O.fig_price_break()
```
<!--output-->
```text
figure: ch01-price-break.png
```

![Monthly average order value (left), where the season hides everything, and price paid relative to the 2023-2024 catalog price (right), where a 3% step appears.](figures/ch01-price-break.png)

The **month-by-month** average order value swings between \$85 and \$117: the season (the mix of products changes through the year) completely hides a 3% price change. The ratio of 2025 to 2024, month by month, does not show it clearly either (from 0.96 to 1.09 depending on the month: the 3% rise blends into natural variation). But **for the same products** (the price paid divided by the catalog price, line by line), the step is perfectly clear: the index is 1.000 in 2023 and 2024, then 1.030 in 2025. This is the built-in truth: a 3% price increase on January 1, 2025.

> 💡 **Detecting a change of level.** An aggregate measure (the average order value) mixes **composition effects** (which products, which months) and **level effects** (the price). To isolate a change of level, compare **at constant composition**: same product, same month, same channel. It is the same logic as "within the same month" in 1.2.

### 1.3.3 Extreme values: a first method, and its limits

A classic way to spot extreme values is the **1.5 interquartile range** rule: flag any value above Q3 + 1.5 × IQR or below Q1 − 1.5 × IQR. Let us try it on **daily** revenue, in the series that contains injected incidents (`daily_incidents.csv`).

```python
ji1 = days_inc.drop_duplicates("date")
q1, q3 = ji1["revenue"].quantile([0.25, 0.75])
upper = q3 + 1.5 * (q3 - q1)
high = ji1[ji1["revenue"] > upper]
print("days of activity:", len(ji1), "| upper bound: $", round(upper), "| days flagged:", len(high))
month = high["date"].dt.month
print("share of these days in December:", round((month == 12).mean() * 100),
      "% | in November or December:", round(month.isin([11, 12]).mean() * 100), "%")
```
<!--output-->
```text
days of activity: 1096 | upper bound: $ 6535 | days flagged: 29
share of these days in December: 69 % | in November or December: 90 %
```

The rule flags 29 days, of which 69% fall in December and 90% in November or December: these are not anomalies, they are **the season**. The rule compares each day with **all** the days of three years, whereas the right reference is "similar days" (same day of the week, same time of year). It also misses anomalies on the **low** side: the lower bound, Q1 − 1.5 × IQR, is negative here (−\$68), and no day, not even one of total outage, can fall below it.

### 1.3.4 Detecting incidents: a simple and robust method

Here is a method that respects the season and the week, in three steps.

1. **Local reference.** For each day, we take the **median** of the days of the same kind (the same day of the week) in the weeks before and after, **excluding the day itself**: four weeks on each side for the day's average order value, only two for the number of orders, whose level changes quickly with the season.
2. **Relative gap.** We compare the day with its reference **in logarithms** (a gap of −50% and one of +100% are then symmetric).
3. **Robust z-score.** We subtract the median gap, then divide by a **robust standard deviation** computed with the *MAD* (the median absolute deviation: the median of the distances to the median, multiplied by 1.4826 to be comparable to a standard deviation). A day is flagged if its score goes beyond a **threshold**.

The advantage of the MAD over the standard deviation is that **the anomalies we are looking for do not inflate it**: one day multiplied by 10 barely changes the median.

We apply this method to **two signals**: the **number of orders** (an outage or a closure makes it drop) and the **day's average order value**, that is, revenue divided by the number of orders (a giant order or an entry error makes it jump). We add a **uniqueness** rule for duplicated dates.

```python
jz, duplicates = O.incident_days(days_inc)
print("duplicated dates:", sorted(d.strftime("%Y-%m-%d") for d in duplicates))
wd = jz["date"].dt.dayofweek.values
nb = jz["order_count"].astype(float)
_, mad = O.robust_z(nb, O.local_reference(nb, wd, 2))
print("orders: typical gap between a day and its reference (MAD, in logs):", round(mad, 2))
signals = O.flag(jz, duplicates, 4)
print("days flagged at threshold 4:", len(signals))
```
<!--output-->
```text
duplicated dates: ['2025-10-20']
orders: typical gap between a day and its reference (MAD, in logs): 0.22
days flagged at threshold 4: 11
```

We now evaluate the method against the truth (the file of injected incidents). We open it only now, like an answer key.

```python
true_dates = set(truth["date"])
print(truth[["date", "type"]].assign(date=truth["date"].dt.strftime("%Y-%m-%d")).to_string(index=False))
rows = []
for threshold in (3, 3.5, 4, 5):
    s = O.flag(jz, duplicates, threshold)
    p, r = O.precision_recall(s, true_dates)
    rows.append((threshold, len(s), len(s & true_dates), round(p * 100), round(r * 100)))
cols = ["threshold", "flagged", "real ones", "precision %", "recall %"]
print(pd.DataFrame(rows, columns=cols).to_string(index=False))
```
<!--output-->
```text
      date          type
2025-03-12   site_outage
2025-03-13   site_outage
2025-03-14   site_outage
2025-06-18     b2b_order
2025-09-09   entry_error
2025-04-28  shop_closure
2025-04-29  shop_closure
2025-10-20 duplicate_day
 threshold  flagged  real ones  precision %  recall %
       3.0       25          6           24        75
       3.5       13          6           46        75
       4.0       11          6           55        75
       5.0        4          3           75        38
```

```python hide
O.fig_incidents()
O.fig_thresholds()
```
<!--output-->
```text
figure: ch01-incidents.png
figure: ch01-thresholds.png
```

![Daily revenue in 2025 (log scale): days flagged at threshold 4 and incidents actually injected.](figures/ch01-incidents.png)

Two measures, already met in Volume II (sections 1.2 and 2.5): **precision** is the share of flagged days that are real incidents ("when the alarm rings, is it right?"); **recall** is the share of real incidents that were flagged ("are all the incidents caught?"). No threshold gives 100% on both.

![Precision and recall of the method by z-score threshold.](figures/ch01-thresholds.png)

Let us read the results. **The entry error** (revenue × 10, on September 9) is spotted at every threshold: its average order value is ten times the usual one, and the score reaches 15. **The B2B order** (+\$4,200, on June 18) is flagged too, thanks to the day's average order value, up to a threshold of about 4.7 (its score is 4.75). **The outage days** (March 12 to 14) and **the closure days** (April 28 and 29), which cost about 55% and 45% of sales, are **harder**: the number of orders of an ordinary day already strays from its reference by 20 to 25% as a matter of course (the typical gap of 0.22 printed above), largely through the plain chance of a few dozen orders. A 45% drop is then only $\ln(0.55)/0.22\approx-2.7$: on average, such a day stays under the threshold. At threshold 4, we catch three of the five; at threshold 5, only one. **The duplicate** (October 20) is caught by the uniqueness rule, whatever the threshold.

The threshold is a **trade-off**: at 2.5, the method catches all eight incidents, but it flags 48 days, 40 of them ordinary; a high threshold flags almost nothing but real incidents, yet misses the more modest ones. The right setting depends on the **cost** of each mistake: a false alarm costs a few minutes of investigation; a missed incident can distort a budget. Read these percentages with caution, too: with only eight incidents, each one weighs 12.5 points of recall. And in real life there is no truth file: you form an opinion by checking a sample of the flagged days by hand.

### 1.3.5 Anomaly, error, event: three different things

The method flags **unusual days**; it does not say **why** they are unusual. Let us look at the flagged days that are not injected incidents.

```python
s4 = O.flag(jz, duplicates, 4)
false_alarms = sorted(d for d in s4 if d not in true_dates)
print("days flagged at threshold 4 that are not injected incidents:")
print([d.strftime("%Y-%m-%d") for d in false_alarms])
```
<!--output-->
```text
days flagged at threshold 4 that are not injected incidents:
['2023-01-29', '2024-01-01', '2024-01-02', '2024-01-05', '2024-01-07']
```

That does not make these days errors. **Four out of five** fall in the first week of **January 2024**, when the series plunges from the December peak to the January low. The local reference (the two weeks before and after) mixes two regimes there, which makes the day look "abnormally low" next to it. These are **real** days of low activity, with nothing to correct: a **regularity of the calendar** that the method did not know about. The fifth, January 29, 2023, is a quiet Sunday (15 orders) whose average order value is unusually **high** (\$152): with so few orders, a few large ones are enough. That is simply **chance**.

So we must **tell three things apart**, because we do not do the same thing with each:

| Nature | Example | What do we do? |
|---|---|---|
| **Data error** | revenue × 10 (typing), duplicated day | we **correct** or **exclude** it, and we document it (Volume II) |
| **Exceptional real event** | B2B order, website outage, closure | we **keep** the value, **annotate** it, and decide whether it should enter averages and forecasts |
| **Poorly known regularity** | low at the start of January, public holidays | we **improve the reference** (calendar of known events), we do not correct the data |

> ⚠️ **Pitfall: deleting an anomaly "because it gets in the way".** Removing a website outage from a series because it distorts the average amounts to saying that the shop never has outages. The decision (exclude, annotate, keep) depends on the **question asked**: to estimate "normal" demand, you can exclude the outage; to estimate **actual** revenue, you keep it.

The best long-term remedy is not a better algorithm but an up-to-date **calendar of events** (sales, closures, outages, campaigns, public holidays). With it, a flagged anomaly is checked at once against a known explanation; without it, you investigate all over again every time.

> ✅ **Key takeaways.** To spot an anomaly, **compare with a local reference** (a similar day, a nearby period), not with the overall average; measure the relative gap; scale it with a **robust score** (MAD); **set the threshold according to the cost of mistakes**; evaluate precision and recall when you have a truth. A flagged day is a **question**, not an answer: error, event, or poorly known regularity, each calls for a different response.

> 📒 **Practice.** Workbook, chapter 1: applications 1.5 and 1.6, exercises 1.9 to 1.12.
