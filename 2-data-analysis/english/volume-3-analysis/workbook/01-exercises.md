# Chapter 1: Exploratory Data Analysis — exercises and applications

> 🧭 This workbook chapter goes with chapter 1 of the book. The **applications** are small guided studies on the shop's data, to redo step by step; the **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ hard) have solutions at the end. Each item points to the section of the book that prepares it. All the code runs from the volume's folder.

```python
import os, sys, warnings
sys.path.insert(0, "build")
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats
import tools_ch01 as O

data = O.load()
orders, lines, products = (data[k] for k in ["orders", "lines", "products"])
returns, days, customers = (data[k] for k in ["returns", "days", "customers"])
deliveries, days_inc, truth = (data[k] for k in ["deliveries", "days_inc", "truth"])
print(len(orders), "orders |", len(days), "days |", len(deliveries), "deliveries")
```
<!--output-->
```text
36395 orders | 1096 days | 19420 deliveries
```

## Applications

### Application 1.1 — Summarizing order value, honestly (section 1.1.1)

**Goal.** Produce in a few lines the summary of order value that you would hand to the owner: numbers that do not lie.

**Step 1: the summaries that matter.** Mean, median, 5% trimmed mean, quartiles, 95th and 99th percentiles.

```python
x = orders["order_value"]
res = {"mean": x.mean(), "median": x.median(), "5% trimmed mean": stats.trim_mean(x, 0.05),
       "Q1": x.quantile(0.25), "Q3": x.quantile(0.75),
       "95th percentile": x.quantile(0.95), "99th percentile": x.quantile(0.99)}
print({k: round(float(v), 1) for k, v in res.items()})
```
<!--output-->
```text
{'mean': 100.4, 'median': 79.8, '5% trimmed mean': 92.4, 'Q1': 42.9, 'Q3': 135.4, '95th percentile': 254.5, '99th percentile': 383.7}
```

**Step 2: how many orders are "above the mean"?** And what share of revenue do the largest 10% of orders bring in?

```python
print("share of orders above the mean:", round((x > x.mean()).mean() * 100, 1), "%")
ranked = x.sort_values(ascending=False)
top10 = ranked.head(int(0.1 * len(ranked))).sum() / x.sum()
print("share of revenue from the largest 10% of orders:", round(top10 * 100, 1), "%")
```
<!--output-->
```text
share of orders above the mean: 39.2 %
share of revenue from the largest 10% of orders: 27.9 %
```

**Reading the result.** Only four orders out of ten exceed the mean, and the top tenth of orders weighs more than a quarter of revenue: a portrait based on the mean alone would be misleading.

**Your turn.** Redo step 1 for **each channel** and say whether the sentence "the typical order is worth \$80" applies to all three.

### Application 1.2 — Choosing your bins and reading delivery times (sections 1.1.2 and 1.1.3)

**Goal.** Compare rules for choosing the number of bins, then summarize a discrete variable (delivery times) by its percentiles.

**Step 1: how many bins does each rule give?** For very different sample sizes.

```python
def bins(e, rule):
    return len(np.histogram_bin_edges(e, bins=rule)) - 1
for n in (100, 1000, len(orders)):
    e = x.sample(n, random_state=1) if n < len(orders) else x
    print(f"n = {n:6d} | Sturges: {bins(e, 'sturges'):3d} bins",
          f"| Freedman-Diaconis: {bins(e, 'fd'):3d} bins")
```
<!--output-->
```text
n =    100 | Sturges:   8 bins | Freedman-Diaconis:  14 bins
n =   1000 | Sturges:  11 bins | Freedman-Diaconis:  28 bins
n =  36395 | Sturges:  17 bins | Freedman-Diaconis: 177 bins
```

**Step 2: delivery times by carrier.** Median, 90th percentile, share of deliveries that take more than 8 days.

```python
t = deliveries.groupby("carrier")["delivery_days"].agg(
    median="median", percentile_90=lambda s: s.quantile(0.9),
    over_8_days_pct=lambda s: (s > 8).mean() * 100)
print(t.round(1).to_string())
```
<!--output-->
```text
           median  percentile_90  over_8_days_pct
carrier                                          
Carrier A     5.0            7.0              1.7
Carrier B     6.0            8.0              3.5
Carrier C     7.0            8.0              9.1
```

**Reading the result.** The two rules already differ with 100 observations (8 against 14 bins), and the gap widens with the sample (17 against 177 for the 36,395 orders), because the number of Freedman-Diaconis bins grows like the cube root of $n$ (and depends on the spread), while Sturges' grows only like its logarithm. For delivery times, the percentiles reveal what the mean hides: Carrier C has a median two days longer than Carrier A, and exceeds 8 days **about five times as often**.

**Your turn.** What sentence would you write to promise a delivery time to customers, for each carrier?

### Application 1.3 — Scatter plots, season, and correlation "within the same season" (section 1.2.1)

**Goal.** Measure what is left of a correlation once the season is removed.

**Step 1: the raw correlation.**

```python
cols = ["ad_spend", "avg_temp", "rain_mm", "promo_active"]
print({c: round(float(days[c].corr(days["order_count"])), 2) for c in cols})
```
<!--output-->
```text
{'ad_spend': 0.53, 'avg_temp': -0.21, 'rain_mm': -0.03, 'promo_active': 0.07}
```

**Step 2: the correlation within the same month.** From each variable, we subtract the average of its month.

```python
jm = days.assign(month=days["date"].dt.month)
def within_month(a, b):
    ra = jm[a] - jm.groupby("month")[a].transform("mean")
    rb = jm[b] - jm.groupby("month")[b].transform("mean")
    return round(float(ra.corr(rb)), 2)
print({c: within_month(c, "order_count") for c in cols})
```
<!--output-->
```text
{'ad_spend': 0.1, 'avg_temp': -0.04, 'rain_mm': -0.02, 'promo_active': 0.18}
```

**Reading the result.** The correlation of advertising goes from 0.53 to 0.10, and that of temperature from −0.21 to −0.04: the season carried most of the link. Rain, which had no raw link, does not gain one. The promotion, whose raw link is weak (0.07), gets stronger **within the same month**: the sign of a confounder that was **hiding** the effect.

**Your turn.** Redo step 2, subtracting the average by **month and day of the week**. What correlation do you get for advertising?

### Application 1.4 — Comparing groups and crossing variables (sections 1.2.2 and 1.2.3)

**Goal.** Decide, with confidence intervals, which groups differ.

**Step 1: intervals of the mean by group.**

```python
def mean_interval(df, group, value):
    g = df.groupby(group)[value].agg(["mean", "std", "count"])
    g["low"] = g["mean"] - 1.96 * g["std"] / np.sqrt(g["count"])
    g["high"] = g["mean"] + 1.96 * g["std"] / np.sqrt(g["count"])
    return g[["mean", "low", "high"]].round(2)
print(mean_interval(orders, "channel", "order_value").to_string())
print(mean_interval(deliveries, "carrier", "delivery_days").to_string())
```
<!--output-->
```text
           mean    low    high
channel                       
Shop     100.90  99.68  102.11
Social   100.52  97.98  103.05
Website   99.77  98.50  101.03
           mean   low  high
carrier                    
Carrier A  5.21  5.18  5.24
Carrier B  5.82  5.79  5.85
Carrier C  6.68  6.64  6.72
```

**Step 2: a cross-tabulation and its strength.** The return rate by channel and Cramér's V.

```python
lc = lines.merge(orders[["order_id", "channel"]], on="order_id")
lc["returned"] = lc["line_id"].isin(returns["line_id"])
tab = pd.crosstab(lc["channel"], lc["returned"])
chi2 = stats.chi2_contingency(tab)[0]
print((tab[True] / tab.sum(axis=1) * 100).round(1).to_dict(),
      "| Cramér's V:", round((chi2 / tab.values.sum()) ** 0.5, 3))
```
<!--output-->
```text
{'Shop': 3.1, 'Social': 6.7, 'Website': 9.0} | Cramér's V: 0.118
```

**Reading the result.** The intervals of order value overlap almost entirely between channels; those of delivery time do not overlap at all between carriers. The channel is related to returns with a V of 0.118: modest in absolute terms, but clear-cut on more than 80,000 lines.

**Your turn.** Cross the **delivery mode** with **lateness** (columns of `deliveries`) and compute Cramér's V. Are pickup-point deliveries late more often?

### Application 1.5 — Weekly profiles and price index (sections 1.3.1 and 1.3.2)

**Goal.** Measure a rhythm, then isolate a change of level at constant composition.

**Step 1: the index by day of the week, by year.** Is the shape stable? (0 is Monday, 6 is Sunday.)

```python
jj = days.assign(year=days["date"].dt.year, wd=days["date"].dt.dayofweek)
idx = jj.groupby(["year", "wd"])["order_count"].mean().unstack(0)
print((idx / idx.mean()).round(2).T.to_string())
```
<!--output-->
```text
wd       0     1     2     3     4     5     6
year                                          
2023  0.93  0.89  0.95  1.02  1.17  1.35  0.69
2024  0.97  0.90  0.91  0.97  1.17  1.42  0.67
2025  0.96  0.92  0.95  0.98  1.13  1.41  0.66
```

**Step 2: the price index by category.** The price paid relative to the catalog price, by year and category.

```python
l2 = lines.merge(orders[["order_id", "order_date"]], on="order_id")
l2 = l2.merge(products[["product_id", "selling_price", "category"]], on="product_id")
l2["index"] = l2["unit_price"] / l2["selling_price"]
by = [l2["order_date"].dt.year, "category"]
print(l2.groupby(by)["index"].mean().unstack(0).round(3).to_string())
```
<!--output-->
```text
order_date  2023  2024  2025
category                    
Bath         1.0   1.0  1.03
Cookware     1.0   1.0  1.03
Décor        1.0   1.0  1.03
Garden       1.0   1.0  1.03
Home         1.0   1.0  1.03
Stationery   1.0   1.0  1.03
```

**Reading the result.** The weekly profile is stable from one year to the next (strong Saturday, weak Sunday). The 3% price increase shows up in **every** category: it is general, not specific to one product.

**Your turn.** Compute the average amount of a **line** in 2025 and in 2024 **within the same category and channel**, and compare the change with the raw rise in average order value (3.5%).

### Application 1.6 — Detecting incidents step by step (section 1.3.4)

**Goal.** Redo the book's detection, detailing each step.

**Step 1: local reference and score.**

```python
jz, duplicates = O.incident_days(days_inc)
cols = ["date", "order_count", "revenue", "z_orders", "z_order_value"]
print(jz.loc[jz["date"].isin(truth["date"]), cols].round(2).to_string(index=False))
```
<!--output-->
```text
      date  order_count  revenue  z_orders  z_order_value
2025-03-12           11  1293.02     -4.35           1.29
2025-03-13            8   742.37     -5.64          -0.14
2025-03-14           16  1512.58     -2.72          -0.35
2025-04-28           14  1298.36     -4.12          -0.65
2025-04-29           15  1359.77     -2.93          -1.30
2025-06-18           31  6752.36     -0.29           4.75
2025-09-09           29 30982.80     -0.15          15.26
2025-10-20           38  3684.52      0.58          -0.09
```

**Step 2: choosing a threshold.** Precision and recall for several thresholds.

```python
true_dates = set(truth["date"])
for threshold in (3, 4, 5):
    s = O.flag(jz, duplicates, threshold)
    p, r = O.precision_recall(s, true_dates)
    print(f"threshold {threshold}: {len(s):2d} days flagged,",
          f"precision {p * 100:.0f}%, recall {r * 100:.0f}%")
```
<!--output-->
```text
threshold 3: 25 days flagged, precision 24%, recall 75%
threshold 4: 11 days flagged, precision 55%, recall 75%
threshold 5:  4 days flagged, precision 75%, recall 38%
```

**Reading the result.** The order scores are negative for outages and closures but modest (from −2.7 to −5.6), while the score of the day's average order value is very high for the B2B order and the entry error. As the threshold rises, precision rises and recall holds steady (from 3 to 4), then plunges.

**Your turn.** Add a third signal: the score of **revenue** (`z_revenue`). Does it improve recall at threshold 4?

### Application 1.7 — The automatic exploration report (section 1.4)

**Goal.** Apply the report to three files and decide what to do next.

**Step 1: three files, three sets of alerts.**

```python
dlv = deliveries[["order_id", "carrier", "delivery_days", "damaged", "promised_days"]]
for name, t, key in [("products", products, "product_id"), ("deliveries", dlv, "order_id"),
                     ("returns", returns, "return_id")]:
    r = O.eda_report(t, key=key)
    print(f"== {name} ({r['rows']} rows)")
    print(*(r["alerts"] or ["no alert"]), sep="\n")
```
<!--output-->
```text
== products (120 rows)
product_id: a different value on every row (an identifier?)
launch_date: dates stored as text (convert them)
selling_price and purchase_cost: strong correlation (0.97)
== deliveries (19420 rows)
order_id: a different value on every row (an identifier?)
promised_days: a single value (useless column)
== returns (5002 rows)
return_id: a different value on every row (an identifier?)
line_id: a different value on every row (an identifier?)
return_date: dates stored as text (convert them)
refund_amount: very skewed (2.54): look at the median and the log scale
return_id and line_id: strong correlation (1.0)
```

**Step 2: product names.** The report does not say everything: let us count the distinct names.

```python
print("products:", len(products), "| distinct names:", products["product_name"].nunique(),
      "| distinct identifiers:", products["product_id"].nunique())
```
<!--output-->
```text
products: 120 | distinct names: 60 | distinct identifiers: 120
```

**Reading the result.** Two alerts call for some distance: `promised_days` does not vary, but it is needed to compute late deliveries; the correlation of 1.0 between `return_id` and `line_id` has no business meaning, as both are serial numbers. The report flags what can be measured on a column; it did not see that **120 products share 60 names**: a join on the name would double the rows (Volume II, chapter 2). The missing alert is a reminder: an automatic exploration does not replace your eyes.

**Your turn.** Add to the function an alert "the name is not unique" for the text columns that are supposed to identify a row, and run it again on `products`.

## Exercises

### Exercise 1.1 ⭐ — Mean and median by hand (section 1.1.1)

Seven order values (in \$): 20, 25, 30, 35, 40, 45, 1,500. Compute the mean and the median by hand, then check with Python. Which one would you report? What do they become if 1,500 is replaced with 150?

### Exercise 1.2 ⭐ — Geometric mean (section 1.1.1)

The **geometric** mean of a positive variable is the exponential of the mean of its logarithms. Compute it for order value and compare it with the mean and the median. Which of the three is closest to the "typical amount"?

### Exercise 1.3 ⭐⭐ — Bins according to Sturges (section 1.1.2)

Sturges' rule suggests $1+\log_2 n$ bins. Compute by hand the number of bins for $n=100$, $n=1{,}000$, and $n=36{,}395$, and compare with `np.histogram_bin_edges`. Why does this rule underestimate the useful number of bins when $n$ is very large?

### Exercise 1.4 ⭐⭐ — A rise "by eye" (section 1.1.6)

For the average order values of 2024 (\$98.9) and 2025 (\$102.3), compute the ratio of the **bar heights** for an axis that starts at zero, then at \$97, then at \$90. From what starting point does the visual gap exceed a factor of two? What do you conclude?

### Exercise 1.5 ⭐ — Pearson and Spearman (section 1.2.1)

For the pairs $(1,\,1)$, $(2,\,4)$, $(3,\,9)$, $(4,\,16)$, $(5,\,25)$, compute Pearson's and Spearman's coefficients. Why do they differ? Add the point $(6,\,300)$: what do they become?

### Exercise 1.6 ⭐⭐ — Rain, within the same month (section 1.2.1)

Compute the correlation between rain (`rain_mm`) and the number of orders per day in the Shop channel (to be rebuilt from `orders`), raw, then within the same month. Does rain have a detectable effect on the shop? (Hint: the built-in truth is −8% on rainy days for the shop.)

### Exercise 1.7 ⭐⭐ — Cramér's V by hand (section 1.2.3)

In a 2 × 2 table whose rows are the Shop and Website channels and whose columns are "returned" and "not returned", the counts are 120 and 3,880 for the Shop, 360 and 3,640 for the Website. Compute by hand the chi-square and Cramér's V, then check with `scipy`.

### Exercise 1.8 ⭐⭐⭐ — Building a Simpson's paradox (section 1.2.5)

Build a table of two treatments A and B applied to two groups of patients (mild and severe) where **B succeeds more often than A in each group**, but **A succeeds more often than B overall**. Give counts and rates; check by computation. Which confounder have you created?

### Exercise 1.9 ⭐ — A weekly index by hand (section 1.3.1)

Here are the orders of two consecutive weeks: Monday 30, 28; Tuesday 29, 27; Wednesday 31, 29; Thursday 32, 33; Friday 38, 40; Saturday 46, 44; Sunday 22, 24. Compute the index of each day of the week (the day's average over the overall average) and say what the Saturday index means.

### Exercise 1.10 ⭐⭐ — A local reference by hand (section 1.3.4)

The orders of six consecutive Saturdays are 44, 47, 45, 12, 46, 48. With a local reference of two Saturdays before and two after (the Saturday itself excluded), compute the reference of the fourth Saturday, its relative gap in logarithms, and say whether it is "abnormal" if the typical robust standard deviation of the gaps is 0.15.

### Exercise 1.11 ⭐⭐ — Choosing a threshold by cost (section 1.3.4)

A false alarm costs 1 unit (ten minutes of investigation), a missed incident 20 units. Using the results for thresholds 2.5, 3, 3.5, 4, 5, and 6 (to be recomputed), which threshold minimizes the total cost over the three years? What would change if a missed incident cost 5 units?

### Exercise 1.12 ⭐⭐⭐ — A calendar of events (section 1.3.5)

From the flagged days, remove those that fall between January 1 and January 7, which we declare a "known event" (the winter sales and the days around New Year). Recompute precision and recall at threshold 4 against `truth_incidents`. What do we gain, and what do we risk with this rule?

### Exercise 1.13 ⭐ — The checklist on the products (section 1.4)

Apply `eda_report` to `products.csv` with `key="product_id"`, then complete by hand the checks of the list (the six steps), in two lines per step.

### Exercise 1.14 ⭐⭐ — Writing the report (section 1.4)

From `deliveries.csv`, write the one-page report of the exploration (outline of section 1.4.4): one sentence per step, with at least four numbers computed by code.

## Solutions

### Solution 1.1

```python
v = np.array([20, 25, 30, 35, 40, 45, 1500])
print("mean:", round(v.mean(), 1), "| median:", np.median(v))
w = v.copy(); w[-1] = 150
print("with 150 instead of 1,500: mean", round(w.mean(), 1), "| median", np.median(w))
```
<!--output-->
```text
mean: 242.1 | median: 35.0
with 150 instead of 1,500: mean 49.3 | median 35.0
```

The sum is 1,695, hence a mean of \$242.1; the median (the fourth value) is \$35. The extreme value **changes everything** for the mean and **nothing** for the median. We report the median (\$35) and mention the \$1,500 order separately. With 150 instead, the mean falls to \$49.3.

### Solution 1.2

```python
g = np.exp(np.log(x).mean())
print("mean:", round(x.mean(), 1), "| median:", round(x.median(), 1), "| geometric mean:", round(g, 1))
```
<!--output-->
```text
mean: 100.4 | median: 79.8 | geometric mean: 71.9
```

The geometric mean (\$71.9) is the **multiplicative center**: it is less sensitive to large orders than the arithmetic mean (\$100.4), which reads as "total divided by the number of orders". It even falls **below the median** (\$79.8), because the logarithm of order value is itself skewed, to the left (−0.71). To **forecast total revenue**, it is the arithmetic mean that counts, because it preserves the sum; to describe a typical order, the median is the easiest to explain.

### Solution 1.3

```python
for n in (100, 1000, 36395):
    print(n, "| Sturges by hand:", round(1 + np.log2(n), 1),
          "| numpy:", len(np.histogram_bin_edges(np.arange(n), bins="sturges")) - 1)
```
<!--output-->
```text
100 | Sturges by hand: 7.6 | numpy: 8
1000 | Sturges by hand: 11.0 | numpy: 11
36395 | Sturges by hand: 16.2 | numpy: 17
```

$1+\log_2 100\approx7.6$, $1+\log_2 1{,}000\approx11.0$, and $1+\log_2 36{,}395\approx16.2$: numpy rounds up to the next whole number (8, 11, 17). The rule depends only on $n$ and grows very slowly: with 36,395 observations it suggests 17 bins, whereas the data could support many more; it also assumes a **roughly symmetric** distribution.

### Solution 1.4

```python
for start in (0, 97, 90):
    h24, h25 = 98.9 - start, 102.3 - start
    print(f"start ${start:2d}: height 2024 = {h24:5.1f}, height 2025 = {h25:5.1f}, ratio = {h25 / h24:.2f}")
```
<!--output-->
```text
start $ 0: height 2024 =  98.9, height 2025 = 102.3, ratio = 1.03
start $97: height 2024 =   1.9, height 2025 =   5.3, ratio = 2.79
start $90: height 2024 =   8.9, height 2025 =  12.3, ratio = 1.38
```

From zero, the ratio is 1.03: the eye sees the real rise. From \$97, it is 2.8; from \$90, 1.4. The ratio exceeds 2 as soon as the axis starts above \$95.5 (we solve $102.3-s=2\,(98.9-s)$ for the starting point $s$). A bar that does not start at zero **lies about proportions**: keep truncated axes for line charts, and say so explicitly.

### Solution 1.5

```python
a = np.array([1, 2, 3, 4, 5]); b = a ** 2
print("without the extreme: Pearson", round(stats.pearsonr(a, b)[0], 3),
      "| Spearman", round(stats.spearmanr(a, b)[0], 3))
a2 = np.r_[a, 6]; b2 = np.r_[b, 300]
print("with (6, 300): Pearson", round(stats.pearsonr(a2, b2)[0], 3),
      "| Spearman", round(stats.spearmanr(a2, b2)[0], 3))
```
<!--output-->
```text
without the extreme: Pearson 0.981 | Spearman 1.0
with (6, 300): Pearson 0.707 | Spearman 1.0
```

The relationship $y=x^2$ is **monotonic but not straight**: Spearman is exactly 1, Pearson a little less (0.98). With the extreme point (6, 300), Pearson falls to 0.71: a single point dominates the line; Spearman, which looks only at ranks, stays at 1. Spearman is more robust to extremes, but it does not say whether the relationship is a straight line.

### Solution 1.6

```python
cb = orders[orders["channel"] == "Shop"].groupby("order_date").size().rename("shop")
jb = days.set_index("date").join(cb).fillna({"shop": 0}).reset_index()
jb["month"] = jb["date"].dt.month
raw = jb["rain_mm"].corr(jb["shop"])
ra = jb["rain_mm"] - jb.groupby("month")["rain_mm"].transform("mean")
rb = jb["shop"] - jb.groupby("month")["shop"].transform("mean")
print("raw correlation:", round(raw, 3), "| within the same month:", round(ra.corr(rb), 3))
jb["rainy"] = jb["rain_mm"] > 1
print("Shop orders per day: without rain", round(jb.loc[~jb["rainy"], "shop"].mean(), 1),
      "| with rain", round(jb.loc[jb["rainy"], "shop"].mean(), 1))
```
<!--output-->
```text
raw correlation: -0.062 | within the same month: -0.057
Shop orders per day: without rain 15.9 | with rain 14.4
```

The correlation is weak in both cases (−0.06), because **daily chance (Poisson) and the season drown** an effect of −8%. The comparison of means (15.9 orders without rain against 14.4 with rain, that is, −9%) is compatible with the built-in truth, but it does not account for the season: rainy days are not necessarily spread at random over the year. A real effect of this size cannot be seen by eye on a scatter plot; it takes a model that controls for the season and the day of the week (chapter 3) or a test on a large number of days (chapter 2).

### Solution 1.7

```python
t = np.array([[120, 3880], [360, 3640]])
expected = np.outer(t.sum(1), t.sum(0)) / t.sum()
chi2 = ((t - expected) ** 2 / expected).sum()
print("expected counts:", expected.round(0).tolist(), "| chi-square:", round(chi2, 1),
      "| V:", round((chi2 / t.sum()) ** 0.5, 3))
print("scipy (without correction):", round(stats.chi2_contingency(t, correction=False)[0], 1))
```
<!--output-->
```text
expected counts: [[240.0, 3760.0], [240.0, 3760.0]] | chi-square: 127.7 | V: 0.126
scipy (without correction): 127.7
```

The expected counts are 240 returned and 3,760 not returned in each row; the chi-square is the sum of the $(\text{observed}-\text{expected})^2/\text{expected}$; Cramér's V is $\sqrt{\chi^2/(n\,(k-1))}$, where $k$ is the smaller of the number of rows and the number of columns (here $k=2$). The result (V close to 0.13) is of the same order as that of the real data (0.118): the relationship is modest but beyond dispute on 8,000 lines.

### Solution 1.8

```python
# group: (successes A, total A, successes B, total B)
t = {"mild": (234, 270, 81, 87), "severe": (55, 80, 192, 263)}
for g, (sa, na, sb, nb) in t.items():
    print(f"{g:7s} A: {sa / na * 100:.0f}% ({sa}/{na}) | B: {sb / nb * 100:.0f}% ({sb}/{nb})")
SA, NA = sum(v[0] for v in t.values()), sum(v[1] for v in t.values())
SB, NB = sum(v[2] for v in t.values()), sum(v[3] for v in t.values())
print(f"overall A: {SA / NA * 100:.0f}% ({SA}/{NA}) | B: {SB / NB * 100:.0f}% ({SB}/{NB})")
```
<!--output-->
```text
mild    A: 87% (234/270) | B: 93% (81/87)
severe  A: 69% (55/80) | B: 73% (192/263)
overall A: 83% (289/350) | B: 78% (273/350)
```

In **each** group, B succeeds more often than A (93% against 87% for mild cases, 73% against 69% for severe cases); **overall**, A succeeds more often (83% against 78%). The explanation lies in the **composition**: A is applied mostly to mild cases (270 out of 350), B mostly to severe cases (263 out of 350). The confounder is **severity**, which determines both the treatment received and the success. Other counts work too, provided that the group proportions are very different from one treatment to the other.

### Solution 1.9

```python
wk = pd.DataFrame({"day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                   "w1": [30, 29, 31, 32, 38, 46, 22], "w2": [28, 27, 29, 33, 40, 44, 24]})
wk["day_average"] = wk[["w1", "w2"]].mean(axis=1)
wk["index"] = (wk["day_average"] / wk["day_average"].mean()).round(2)
print(wk[["day", "day_average", "index"]].to_string(index=False))
```
<!--output-->
```text
day  day_average  index
Mon         29.0   0.90
Tue         28.0   0.87
Wed         30.0   0.93
Thu         32.5   1.00
Fri         39.0   1.21
Sat         45.0   1.39
Sun         23.0   0.71
```

The overall average is about 32.4 orders a day; the Saturday index (45 over 32.4) means that Saturday has about **39% more orders** than the average day, and that of Sunday (23 over 32.4) about 29% fewer.

### Solution 1.10

```python
s = np.array([44, 47, 45, 12, 46, 48], dtype=float)
ref = np.median(np.r_[s[1:3], s[4:6]])
gap = np.log(12 / ref)
print("reference of the 4th Saturday:", ref,
      "| relative gap (log):", round(gap, 2), "| z-score:", round(gap / 0.15, 1))
```
<!--output-->
```text
reference of the 4th Saturday: 46.5 | relative gap (log): -1.35 | z-score: -9.0
```

The reference is the median of 47, 45, 46, and 48, that is, 46.5. The relative gap is $\ln(12/46.5)\approx-1.35$, hence a score of −9.0 for a robust standard deviation of 0.15: this Saturday is **very** abnormal (and rightly so: sales were divided by almost four).

### Solution 1.11

```python
true_dates = set(truth["date"])
for threshold in (2.5, 3, 3.5, 4, 5, 6):
    s = O.flag(jz, duplicates, threshold)
    fa, missed = len(s - true_dates), len(true_dates - s)
    costs = " | ".join(f"(1, {c}) = {fa + c * missed:3d}" for c in (20, 5, 1))
    print(f"threshold {threshold:3}: {fa:2d} false alarms, {missed} missed incidents | cost {costs}")
```
<!--output-->
```text
threshold 2.5: 40 false alarms, 0 missed incidents | cost (1, 20) =  40 | (1, 5) =  40 | (1, 1) =  40
threshold   3: 19 false alarms, 2 missed incidents | cost (1, 20) =  59 | (1, 5) =  29 | (1, 1) =  21
threshold 3.5:  7 false alarms, 2 missed incidents | cost (1, 20) =  47 | (1, 5) =  17 | (1, 1) =   9
threshold   4:  5 false alarms, 2 missed incidents | cost (1, 20) =  45 | (1, 5) =  15 | (1, 1) =   7
threshold   5:  1 false alarms, 5 missed incidents | cost (1, 20) = 101 | (1, 5) =  26 | (1, 1) =   6
threshold   6:  0 false alarms, 6 missed incidents | cost (1, 20) = 120 | (1, 5) =  30 | (1, 1) =   6
```

With a missed incident that costs 20 times a false alarm, the total cost is lowest at **threshold 2.5** (40 units): 40 investigations for nothing still cost less than the two missed incidents and the five false alarms of threshold 4 (45). With a factor of 5, the best becomes **threshold 4** (15). If both mistakes cost the same (1 against 1), thresholds 5 and 6 (cost 6) would beat threshold 4 (cost 7): the cheaper a missed incident, the higher the optimal threshold. A threshold is not a property of the dataset: it is a **decision** that encodes a cost.

### Solution 1.12

```python
known = {d for d in jz["date"] if d.month == 1 and d.day <= 7}
s4 = O.flag(jz, duplicates, 4)
s4b = s4 - known
for name, s in [("without calendar", s4), ("with calendar", s4b)]:
    p, r = O.precision_recall(s, true_dates)
    print(f"{name}: {len(s)} days flagged, precision {p * 100:.0f}%, recall {r * 100:.0f}%")
```
<!--output-->
```text
without calendar: 11 days flagged, precision 55%, recall 75%
with calendar: 7 days flagged, precision 86%, recall 75%
```

Setting aside the first days of January removes the false positives that fall in that period: **precision** rises, **recall** does not change (no injected incident falls there). The risk is to **hide a real incident** that happens on a January 3: the calendar must be **precise** (for example, January 1 only) and reviewed every year. Besides, we wrote this rule **after** seeing the false alarms, and we judge it on the same data: the gain in precision is probably a little optimistic.

### Solution 1.13

```python
r = O.eda_report(products, key="product_id")
print(r["types"].to_string()); print(*(r["alerts"] or ["no alert"]), sep="\n")
print("distinct names:", products["product_name"].nunique(), "out of", len(products), "products")
```
<!--output-->
```text
                  type  missing_pct  distinct
product_id       int64          0.0       120
product_name       str          0.0        60
category           str          0.0         6
selling_price  float64          0.0        64
purchase_cost  float64          0.0       117
supplier           str          0.0         8
launch_date        str          0.0       118
product_id: a different value on every row (an identifier?)
launch_date: dates stored as text (convert them)
selling_price and purchase_cost: strong correlation (0.97)
distinct names: 60 out of 120 products
```

The six steps: **table** (120 rows, one per product, `product_id` unique); **types** (`launch_date` is text: to be converted); **missing values** (none); **variables** (six categories of 20 products each, eight suppliers); **relationships** (selling price and purchase cost have a correlation of 0.97: one nearly gives the other); **time and anomalies** (the launch date lets you study the age of the catalog; the duplicated names, 60 for 120 products, are an anomaly that the report does not see).

### Solution 1.14

```python
d, late = deliveries["delivery_days"], deliveries["late"]
by_carrier = deliveries.groupby("carrier")["delivery_days"].mean().round(2)
dec = pd.to_datetime(deliveries["order_date"]).dt.month == 12
print("1. grain:", len(deliveries), "deliveries, one per order; period",
      deliveries["order_date"].min(), "to", deliveries["order_date"].max())
print("2. missing values:", int(deliveries.isna().sum().sum()), "| types: dates as text")
print("3. delivery time: median", d.median(), "days, 90th percentile:", d.quantile(0.9),
      "days, more than 8 days:", round((d > 8).mean() * 100, 1), "%")
print("4. Carrier C: average delivery time", by_carrier["Carrier C"],
      "days against", by_carrier["Carrier A"], "for A")
print("5. damaged parcels:", round(deliveries["damaged"].mean() * 100, 1),
      "% | later than promised:", round(late.mean() * 100, 1), "%")
print("6. late in December:", round(late[dec].mean() * 100, 1),
      "% | in the other months:", round(late[~dec].mean() * 100, 1), "%")
```
<!--output-->
```text
1. grain: 19420 deliveries, one per order; period 2023-01-01 to 2025-12-31
2. missing values: 0 | types: dates as text
3. delivery time: median 6.0 days, 90th percentile: 8.0 days, more than 8 days: 3.8 %
4. Carrier C: average delivery time 6.68 days against 5.21 for A
5. damaged parcels: 1.7 % | later than promised: 26.6 %
6. late in December: 55.5 % | in the other months: 21.6 %
```

A one-page report turns these six lines into sentences: *grain and period*; *quality* (nothing is missing, dates to be converted); *service level* (median of 6 days, more than 9 orders out of 10 delivered in 8 days or less); *notable relationship* (Carrier C is slower, to be confirmed by a test and a regression); *anomalies* (late deliveries are far more frequent in December, to be explored in chapter 11); *open question* (does lateness lead to returns?).
