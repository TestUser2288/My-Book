# How to use this workbook

> "You only measure well what you defined before looking."

This workbook is the **companion to the book** of Volume III (*Analysis*). The book explains the methods; the workbook puts them to work. It contains, chapter by chapter, **guided applications**, **exercises**, and their **solutions**, then the **volume project** (answer a real business question from end to end) and the self-assessment.

## How to work with it

1. **Read the section of the book first.** Every section that continues here ends with a line like this one:
   > 📒 **Practice.** Workbook, chapter 2: application 2.1, exercises 2.1 to 2.4.
2. **State the question before you calculate.** Before any code, write in one sentence: which decision does this analysis inform, and what **type** of question is it (describe, compare, explain, forecast, decide)? This is the central habit of the volume.
3. **Write down your hypothesis, then look at the data.** A hypothesis written in advance protects you from the temptation to "find whatever comes out".
4. **Try before you look at the solution.** The questions are grouped in the *Exercises* part, the solutions in the *Solutions* part of the same chapter.
5. **Always give the uncertainty.** A result is delivered in the form *estimate, interval, what it allows you to conclude, what it does not allow you to conclude*.
6. **Cross-check.** A number obtained with pandas is cross-checked with SQL, with R, or by hand; a discrepancy is a signal.
7. **Do not open the truth files to decide.** They are answer keys: you look at them after your analysis.

## Numbering and levels

Each chapter of the workbook matches the chapter of the book with the same number.

| Item | Numbering | Example |
|---|---|---|
| Application | `Application N.k` | Application 2.1: first application of chapter 2 |
| Exercise | `Exercise N.k` | Exercise 2.3: third exercise of chapter 2 |
| Solution | `Solution N.k` | Solution 2.3: solution to exercise 2.3 |

Stars show how difficult an exercise is:

| Level | Meaning |
|---|---|
| ⭐ | direct application of an idea or a technique seen in the section |
| ⭐⭐ | asks you to combine two ideas, or to reason a little |
| ⭐⭐⭐ | calls for some thought, a choice of method, or a small experiment |

An exercise names the section of the book it practices, for example "(section 2.2)".

## Data and environment

The data are those of the book, in the `data/` folder. They are all **simulated**, with fixed seeds (script `build/analysis_data_a3.py`): your results will be identical to the book's. The full catalog is in the section "The Volume's Map, Data, and Environment" of the book; here are the essentials.

| File | Contents | Chapters of the book |
|------------------------------|------------------------------|------------|
| `customers.csv`, `products.csv`, `orders.csv`, `order_lines.csv`, `returns.csv` | the shop's database (Volumes I and II) | 1 to 11, 13 |
| `daily_activity.csv`, `daily_incidents.csv` | one row per day (and the same series with injected incidents) | 1, 2, 3, 5, 6, 7, 13 |
| `ab_email.csv`, `ab_site.csv` | two A/B tests | 2 |
| `web_sessions.csv`, `campaigns.csv` | website traffic and advertising spend | 2, 4, 6, 8, 9, 10, 13 |
| `budget_actual_2025.csv`, `industry_benchmark.csv` | budget versus actual; indicators of a fictional industry | 6, 7, 8, 9 |
| `monthly_income_statement.csv`, `annual_balance_sheet.csv` | the shop's accounts | 6, 8, 9, 13 |
| `deliveries.csv`, `purchase_orders.csv`, `daily_stock.csv` | logistics | 1, 6, 7, 8, 11, 13 |
| `employees.csv`, `employee_years.csv`, `departures.csv` | human resources (small samples) | 12 |
| `truth_incidents.csv` | **answer key** for the injected incidents | at the end |

> ⚠️ **The numbers are fictional.** The shop, its customers, and its results are invented. Do not draw any conclusion about the real world from these data: they are there to teach a method.

Each chapter of the workbook is **self-contained**: it starts with its imports and reloads its data. The applications are sized to run in **a few seconds to a few tens of seconds** on an ordinary computer, without a network connection.

## Running the code

Work from the volume's folder (the one that contains `data/`), because the paths are relative (`data/orders.csv`). You can work in a Jupyter notebook, in an editor with the `python` command, in RStudio for R, or in a database tool for SQL.

> ⚠️ **Paths.** If Python answers `FileNotFoundError`, you are almost always in the wrong folder: check with `import os; print(os.getcwd())`.

> ⚠️ **Randomness.** The exercises that draw at random (simulations, resampling) set a **seed** (`np.random.default_rng(0)`): if you change it, your numbers will change a little, and that is normal; what you should find again is the order of magnitude and the conclusion.

> 🧭 **What about spreadsheets?** No exercise in this volume requires one. Many calculations can still be redone in Excel or in LibreOffice Calc (free), which read the same files: it is a good cross-check.

## Checking your installation

Four short blocks check that the libraries are installed and that the data load, in Python, in SQL, then in R. The version numbers may differ from ours, as long as everything runs.

**1. The Python libraries** (the volume uses those of the previous volumes):

```python
import sys
from importlib import import_module
from importlib.metadata import version
print("python", sys.version.split()[0])
for p in ["numpy", "pandas", "scipy", "statsmodels", "sklearn", "matplotlib"]:
    import_module(p)                              # fails if the library is missing
    print(f"{p:12s}", version("scikit-learn" if p == "sklearn" else p))
```
<!--output-->
```text
python 3.13.3
numpy        2.5.3
pandas       3.0.6
scipy        1.18.1
statsmodels  0.15.0
sklearn      1.9.1
matplotlib   3.11.2
```

**2. The data.** We load the orders and the daily activity:

```python
import pandas as pd

orders = pd.read_csv("data/orders.csv")
days = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
print("orders:", len(orders), "| days of activity:", len(days),
      "from", days["date"].min().date(), "to", days["date"].max().date())
```
<!--output-->
```text
orders: 36395 | days of activity: 1096 from 2023-01-01 to 2025-12-31
```

**3. A SQL query.** We copy the orders into an in-memory SQLite database, then query it:

```python
import sqlite3
con = sqlite3.connect(":memory:")
orders.to_sql("orders", con, index=False)
```

```sql
SELECT channel, COUNT(*) AS order_count
FROM orders
GROUP BY channel
ORDER BY order_count DESC;
```
<!--output-->
```text
channel  order_count
   Shop        16975
Website        15463
 Social         3957
```

**4. The same count in R**, to check that R and the tidyverse are there:

```r
suppressPackageStartupMessages({library(readr); library(dplyr)})
orders <- read_csv(file.path(Sys.getenv("DATA", "data"), "orders.csv"), show_col_types = FALSE)
print(count(orders, channel, sort = TRUE))
```
<!--output-->
```text
# A tibble: 3 × 2
  channel     n
  <chr>   <int>
1 Shop    16975
2 Website 15463
3 Social   3957
```

You should see a version for each library, **36,395 orders** and **1,096 days** of activity, and **the same table** by channel in SQL and in R. If everything agrees, you are ready.

## Starting mini-diagnostic

Eight questions to check that the basic reflexes of analysis are in place. Answer in writing, then compare with the solutions below; each solution names the chapter to reread if the answer escaped you.

1. For each of these questions from the owner, say which **type** it belongs to (describe, compare, explain, forecast, decide): (a) "How many orders did we have in November?" (b) "Does the new carrier deliver faster than the old one?" (c) "What drives customers to leave?" (d) "How much will we sell in December?" (e) "Should we run the promotion again in July?"
2. An A/B test of an email subject line gives a purchase rate of 2.92% for A and 3.38% for B, with 6,000 contacts per group. Is the difference "significant"? What can you conclude?
3. Daily advertising spend and daily revenue are correlated (coefficient of 0.42). Can you conclude that advertising drives sales? What should you look at?
4. The sales of seven consecutive days are 20, 22, 19, 25, 40, 21, and 23. Calculate the **three-day moving average** (where it is defined) and say what becomes of the 40.
5. Is the website's "conversion rate" a good metric? How would you define it without ambiguity, and what is its value on our sessions?
6. The average order value is \$100.40, but the median is lower. What does this tell you, and which one should you report?
7. In a regression of `log(number of orders)` on the promotion, the coefficient of the promotion is 0.177. What does it mean in percent?
8. In the same test as in question 2, a real effect of +0.4 points on a purchase rate of 3% does exist (the data are simulated, so we know it), but the test does not detect it with 6,000 contacts per group. Why, and what should you do?

The **solutions** rely on calculations: the code is below.

```python
import numpy as np
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize, proportions_ztest

ab = pd.read_csv("data/ab_email.csv")
n = ab.groupby("group").size(); s = ab.groupby("group")["purchase_7d"].sum()
stat, p = proportions_ztest([s["B"], s["A"]], [n["B"], n["A"]])
rate = s / n
gap = rate["B"] - rate["A"]
se = np.sqrt((rate * (1 - rate) / n).sum())
print("Q2 purchases:", s.to_dict(), "| gap:", round(gap * 100, 2), "points | p =", round(p, 3),
      "| 95% CI:", round((gap - 1.96 * se) * 100, 2), "to", round((gap + 1.96 * se) * 100, 2), "points")
power = NormalIndPower().power(effect_size=proportion_effectsize(0.034, 0.030), nobs1=6000, alpha=0.05)
n_needed = NormalIndPower().solve_power(effect_size=proportion_effectsize(0.034, 0.030),
                                        power=0.8, alpha=0.05)
print("Q8 power for +0.4 points (3.0% -> 3.4%) with 6,000 per group:", round(power, 2),
      "| contacts per group for 80% power:", round(n_needed))
```
<!--output-->
```text
Q2 purchases: {'A': 175, 'B': 203} | gap: 0.47 points | p = 0.143 | 95% CI: -0.16 to 1.09 points
Q8 power for +0.4 points (3.0% -> 3.4%) with 6,000 per group: 0.24 | contacts per group for 80% power: 30362
```

```python
ads = days["ad_spend"].corr(days["revenue"])
days["month"] = days["date"].dt.to_period("M")
ads_dev = days["ad_spend"] - days.groupby("month")["ad_spend"].transform("mean")
revenue_dev = days["revenue"] - days.groupby("month")["revenue"].transform("mean")
print("Q3 raw correlation:", round(ads, 2),
      "| within the same month (deviations from the month's mean):", round(ads_dev.corr(revenue_dev), 2))
sales = pd.Series([20, 22, 19, 25, 40, 21, 23])
print("Q4 3-day moving average:", sales.rolling(3).mean().dropna().round(2).tolist(),
      "| mean:", round(sales.mean(), 2))
ses = pd.read_csv("data/web_sessions.csv")
print("Q5 conversion:", int(ses["ordered"].sum()), "orders /", len(ses),
      "sessions =", f"{round(ses['ordered'].mean() * 100, 2)}%")
lines = pd.read_csv("data/order_lines.csv")
order_values = lines.groupby("order_id")["amount"].sum()
print("Q6 average order value:", round(order_values.mean(), 1),
      "| median:", round(order_values.median(), 1))
print("Q7 exp(0.177) - 1 =", round(np.exp(0.177) - 1, 3))
```
<!--output-->
```text
Q3 raw correlation: 0.42 | within the same month (deviations from the month's mean): 0.05
Q4 3-day moving average: [20.33, 22.0, 28.0, 28.67, 28.0] | mean: 24.29
Q5 conversion: 6078 orders / 127022 sessions = 4.78%
Q6 average order value: 100.4 | median: 79.8
Q7 exp(0.177) - 1 = 0.194
```

**1.** (a) **Describe**; (b) **compare**; (c) **explain**; (d) **forecast**; (e) **decide**. The chapters that go with them: 1 and 6 to describe, 2 to compare, 3 and 4 to explain, 5 to forecast, 6 and the supplementary chapters to decide (introduction).

**2.** The observed gap is **+0.47 points** (203 purchases out of 6,000 against 175, that is 3.38% against 2.92%), but the test gives **p = 0.14**, and the 95% confidence interval of the gap runs from **−0.16 to +1.09 points**: it contains zero. You **cannot conclude** that B is better, nor that it is not: the test does not have enough data. A p-value above 0.05 means "the data are compatible with no effect", not "there is no effect" (chapter 2, sections 2.1 and 2.2).

**3.** No, not from this correlation alone. Advertising spend is **much higher in November and December**, the months when sales are also at their highest: the **season** (a confounding variable) explains a large part of the link. Within the same month (comparing each day with the average of its month), the correlation drops to almost nothing. You need a comparison at equal season, a regression or, better still, an experiment (chapters 1, 2, and 3).

**4.** The three-day moving average is 20.33, 22.0, 28.0, 28.67, and 28.0 (five values, centered on days 2 to 6). The 40 is "spread out" over three values, which all rise to about 28 (the mean of the series is 24.29): the moving average **smooths** the peak, at the price of some loss of sharpness, and of a delay if you place each average on the last of its three days (chapter 5, section 5.2).

**5.** Yes, **provided its definition is unambiguous**: the number of orders divided by the number of sessions, over the same period and the same scope (here, the website). On our sessions, 6,078 orders for 127,022 sessions give **4.78%**. A good metric is defined, measurable, comparable over time, and connected to an action (chapter 6, section 6.1).

**6.** The average order value (\$100.40) is pulled up by a few large orders (the median is \$79.80): the distribution is **skewed**. The **median**, \$79.80, describes the "typical" order better (half of the orders are below it); report both, with their definitions, or the median alone when you talk about an ordinary order (chapter 1, section 1.1; Volume I, section 1.1).

**7.** A coefficient $b$ on the logarithm of the number of orders is read as a **relative** change: $e^{0.177}-1\approx+19.4\%$. On promotion days there are about 19% more orders, **all else being equal** (chapter 3, section 3.2).

**8.** Because a small effect calls for **large samples**: with 6,000 contacts per group, the power of the test to detect a move from 3.0% to 3.4% is about **24%** (code above), far from the 80% you aim for. It would take about **30,000 contacts per group**, five times the size of the list. You can enlarge the sample, extend the duration, pool several tests, or accept that an effect of this size is not worth the cost of measuring it (chapter 2, section 2.5).

> 🧭 **Where you stand.** Six correct answers out of eight mean that you can start the volume right away. If questions 2, 3, and 8 gave you trouble, read chapter 2 (tests and A/B tests) before chapters 3 to 6.


---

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


---

# Chapter 2: Hypothesis Tests, A/B Tests, and Correlation — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 2 of the book. It contains **eight guided applications** (small studies that you redo on the shop's data) and **fourteen exercises** of increasing difficulty (⭐ calculation by hand, ⭐⭐ calculation and interpretation, ⭐⭐⭐ complete study), all with solutions at the end. Each exercise points to the section of the book that it extends.

A single cell loads the libraries and the data. All the applications rely on it: if you work in a notebook, run it once.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from scipy import stats
import tools_ch02 as O

d = O.load()
email, site, days, orders, lines, returns, products = (
    d.email, d.site, d.days, d.orders, d.lines, d.returns, d.products)
print(len(email), "contacts;", len(site), "sessions;", len(days), "days;", len(orders), "orders")
```
<!--output-->
```text
12000 contacts; 38622 sessions; 1096 days; 36395 orders
```


## Applications

### Application 2.1 — Building a p-value by shuffling (section 2.1)

**Goal.** Recover the p-value of a test **without a formula**, by shuffling the labels, on the **click** of the email (and not on the purchase).

**Step 1: the observed gap.**

```python
click = email["clicked"].values
is_b = (email["group"] == "B").values
gap = click[is_b].mean() - click[~is_b].mean()
print("click rate A:", round(click[~is_b].mean(), 4), "| B:", round(click[is_b].mean(), 4), "| gap:", round(gap, 4))
```
<!--output-->
```text
click rate A: 0.0388 | B: 0.0488 | gap: 0.01
```

**Step 2: the shuffling.** We shuffle the 12,000 results and recompute the gap, 5,000 times.

```python
rng = np.random.default_rng(11)
gaps = np.empty(5000)
for k in range(5000):
    m = rng.permutation(click)
    gaps[k] = m[:6000].mean() - m[6000:].mean()
print("share of shuffles whose absolute gap reaches the observed gap:", np.mean(np.abs(gaps) >= abs(gap)))
```
<!--output-->
```text
share of shuffles whose absolute gap reaches the observed gap: 0.0094
```

**Step 3: compare with the formula.**

```python
x = email.groupby("group")["clicked"].sum()
res = O.two_proportions(x["A"], 6000, x["B"], 6000)
print({k: round(float(v), 4) for k, v in res.items() if k in ("gap", "z", "p")})
```
<!--output-->
```text
{'gap': 0.01, 'z': 2.6754, 'p': 0.0075}
```

**Your turn.** Are the two p-values close? Why is the p-value of the click much smaller than that of the purchase (0.143)? *(Hint below: look at the gap in number of clicks, and at the counts.)*

> 💡 **Hint.** There are 60 more clicks in B; the relative gap is large (+26%), whereas for the purchase, 28 more buyers represent +16%: for the same sample size, a larger relative gap, on a more frequent event, is harder to put down to chance.

### Application 2.2 — Reading an email test from start to finish (section 2.2)

**Goal.** Write a small function that produces the result line of a test (rates, gap, interval, p-value, minimum detectable effect), and apply it to three populations.

```python
from scipy.optimize import brentq

def reading(df, col):
    t = df.groupby("group")[col].agg(["sum", "size"])
    r = O.two_proportions(t.loc["A", "sum"], t.loc["A", "size"], t.loc["B", "sum"], t.loc["B", "size"])
    n = t["size"].mean()
    mde = brentq(lambda p2: O.size_two_proportions(r["pa"], p2) - n, r["pa"] + 1e-6, 0.9) - r["pa"]
    return [f"{r['pa']:.2%}", f"{r['pb']:.2%}", f"{r['gap']*100:+.2f}",
            f"[{r['ci_low']*100:+.2f}, {r['ci_high']*100:+.2f}]", round(r["p"], 3), f"{mde*100:.2f}"]

populations = [("all contacts", email), ("customers only", email[email["is_customer"] == 1]),
               ("other contacts", email[email["is_customer"] == 0])]
rows = [[name] + reading(subset, "purchase_7d") for name, subset in populations]
columns = ["population", "A", "B", "gap (pts)", "95% CI", "p", "MDE (pts)"]
print(pd.DataFrame(rows, columns=columns).to_string(index=False))
```
<!--output-->
```text
    population     A     B gap (pts)         95% CI     p MDE (pts)
  all contacts 2.92% 3.38%     +0.47 [-0.16, +1.09] 0.143      0.92
customers only 3.00% 3.63%     +0.63 [-0.27, +1.54] 0.172      1.36
other contacts 2.83% 3.13%     +0.30 [-0.56, +1.16] 0.492      1.33
```

**Your turn.** In which population is the gap largest? Is it any more **demonstrated** there? Compare the MDE (the minimum detectable effect at 80% power) with the observed gap, and say why this table does not allow you to conclude that there is a difference **between** the populations.

### Application 2.3 — Sample ratio mismatch, devices, and subgroups (section 2.2)

**Goal.** Apply the reading sequence of an A/B test to the checkout page.

```python
n = site["group"].value_counts().sort_index()
print("split:", n.to_dict(), "| chi-square 50/50, p =", f"{stats.chisquare(n.values).pvalue:.1e}")
rows, pv = [], []
for dev in ["mobile", "desktop", "tablet"]:
    t = site[site["device"] == dev].groupby("group")["ordered"].agg(["sum", "size"])
    r = O.two_proportions(t.loc["A", "sum"], t.loc["A", "size"], t.loc["B", "sum"], t.loc["B", "size"])
    rows.append([dev, round(r["gap"] * 100, 2), round(r["p"], 3)]); pv.append(r["p"])
res = pd.DataFrame(rows, columns=["device", "gap (pts)", "raw p"]).assign(holm=np.round(O.holm(pv), 3))
print(res.to_string(index=False))
```
<!--output-->
```text
split: {'A': 20048, 'B': 18574} | chi-square 50/50, p = 6.4e-14
 device  gap (pts)  raw p  holm
 mobile       0.57  0.025 0.075
desktop      -0.51  0.090 0.179
 tablet      -0.91  0.267 0.267
```

**Your turn.** Redo the split **by visitor** (`new_visitor`: 0 or 1): which gaps, which p-values, and which correction do you apply? Conclude in one sentence for the owner.

### Application 2.4 — Peeking, on your own (section 2.2)

**Goal.** Measure the risk of a false positive according to the number of looks, and test two remedies.

```python
rng = np.random.default_rng(5)
P = np.array([O.p_aa(rng, n_days=21, per_day=900) for _ in range(3000)])
weekly = [6, 13, 20]
print("false positives, a single look (day 21):", round((P[:, -1] < 0.05).mean(), 3))
print("three looks (days 7, 14, 21):", round((P[:, weekly] < 0.05).any(axis=1).mean(), 3))
print("every day:", round((P < 0.05).any(axis=1).mean(), 3))
print("three looks, Bonferroni level (0.05 / 3):", round((P[:, weekly] < 0.05 / 3).any(axis=1).mean(), 3))
```
<!--output-->
```text
false positives, a single look (day 21): 0.047
three looks (days 7, 14, 21): 0.099
every day: 0.252
three looks, Bonferroni level (0.05 / 3): 0.036
```

**Your turn.** What significance level would the **daily** check (21 looks) need to keep an overall risk of 5% at most with the Bonferroni correction? What is the price in power? *(Compute the level, then the sample size required at that level with `O.size_two_proportions`, which accepts the argument `alpha`.)*

### Application 2.5 — Correlation within the same season (section 2.3)

**Goal.** Compare the raw correlation with the correlation "within the same month", and measure their uncertainty.

```python
def within_month(v):
    return v - v.groupby(days["month"]).transform("mean")

x, y = days["rain_mm"], days["order_count"]
for name, (u, w) in {"raw": (x, y), "within the same month": (within_month(x), within_month(y))}.items():
    r, p = stats.pearsonr(u, w)
    z, se = np.arctanh(r), 1 / np.sqrt(len(u) - 3)
    print(f"rain × orders, {name}: r = {r:.3f} (CI {np.tanh(z - 1.96 * se):.3f} to {np.tanh(z + 1.96 * se):.3f}), "
          f"Spearman = {stats.spearmanr(u, w)[0]:.3f}")
```
<!--output-->
```text
rain × orders, raw: r = -0.034 (CI -0.093 to 0.025), Spearman = -0.046
rain × orders, within the same month: r = -0.015 (CI -0.074 to 0.045), Spearman = -0.029
```

**Your turn.** Does rain reduce orders? The built-in truth says: −8% for the Shop channel, +5% for the Website channel. What becomes of the overall effect when the two channels offset each other? Redo the calculation **by channel** (number of orders of the shop, then of the website, per day) from `orders`.

### Application 2.6 — Series with a trend: spurious correlation (section 2.3)

**Goal.** Measure how often false correlations appear on independent series of different lengths.

```python
def correlated_share(length, trials=2000):
    walks = [np.random.default_rng(g).normal(size=(2, length)).cumsum(axis=1) for g in range(trials)]
    r = np.array([np.corrcoef(w)[0, 1] for w in walks])
    v = np.array([np.corrcoef(np.diff(w))[0, 1] for w in walks])
    return (np.abs(r) > 0.5).mean(), (np.abs(v) > 0.5).mean()

for length in (12, 36, 120):
    a, b = correlated_share(length)
    print(f"{length:4d} points: |r| > 0.5 on the levels {a:.2f} | on the changes {b:.3f}")
```
<!--output-->
```text
  12 points: |r| > 0.5 on the levels 0.40 | on the changes 0.106
  36 points: |r| > 0.5 on the levels 0.41 | on the changes 0.001
 120 points: |r| > 0.5 on the levels 0.38 | on the changes 0.000
```

**Your turn.** How does the frequency of false correlations change as the series gets longer? Why does a longer series **not help** for levels (whereas it does help for independent observations)?

### Application 2.7 — Choosing the test for five questions (section 2.4)

**Goal.** Answer five questions from the owner with the right test, justifying each choice.

```python
o25 = orders[orders["order_date"] >= "2025-01-01"]
l25 = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id")
l25 = (l25[l25["order_date"] >= "2025-01-01"]
       .assign(returned=lambda t: t["line_id"].isin(returns["line_id"]).astype(int)))
value = {c: g["order_value"] for c, g in o25.groupby("channel")}
per_day = o25.groupby(["order_date", "channel"]).size().unstack(fill_value=0)
promo = days["promo_active"] == 1
# returns by channel: chi-square
q1 = stats.chi2_contingency(pd.crosstab(l25["channel"], l25["returned"]))[1]
# order value, website against shop: Welch
q2 = stats.ttest_ind(value["Website"], value["Shop"], equal_var=False).pvalue
# promotion: Mann-Whitney
q3 = stats.mannwhitneyu(days.loc[promo, "order_count"], days.loc[~promo, "order_count"]).pvalue
# website against shop, per day: paired
q4 = stats.ttest_rel(per_day["Website"], per_day["Shop"]).pvalue
# order value across the three channels: ANOVA
q5 = stats.f_oneway(*value.values()).pvalue
names = ["returns × channel", "order value Website vs Shop", "orders promo",
         "Website vs Shop per day", "order value × 3 channels"]
print({k: float(f"{p:.3g}") for k, p in zip(names, [q1, q2, q3, q4, q5])})
```
<!--output-->
```text
{'returns × channel': 4.31e-75, 'order value Website vs Shop': 0.345, 'orders promo': 0.029, 'Website vs Shop per day': 3.79e-09, 'order value × 3 channels': 0.639}
```

**Your turn.** For each question, say what additional information (size of the effect, interval) you would give the owner besides the p-value.

### Application 2.8 — Size and duration of a test (section 2.5)

**Goal.** Plan a test of the checkout page: sample size, duration, minimum effect.

```python
sessions_per_day = len(site) / site["date"].nunique()
base = site.loc[site["group"] == "A", "ordered"].mean()
rows = []
for rel in (0.10, 0.15, 0.25):
    n = O.size_two_proportions(base, base * (1 + rel))
    rows.append([f"+{rel:.0%}", round(n), round(2 * n / sessions_per_day, 1)])
print("baseline conversion:", round(base * 100, 2), "% | sessions per day during the test:", round(sessions_per_day))
print(pd.DataFrame(rows, columns=["relative improvement", "sessions per group", "days needed"]).to_string(index=False))
```
<!--output-->
```text
baseline conversion: 3.53 % | sessions per day during the test: 1839
relative improvement  sessions per group  days needed
                +10%               44938         48.9
                +15%               20427         22.2
                +25%                7679          8.4
```

**Your turn.** The actual test lasted 21 days. What relative improvement could it have detected with 80% power? And if we consider only the **mobile** sessions (60% of the traffic)?

## Exercises

### Exercise 2.1 ⭐ — Reading a p-value (section 2.1)
A test gives $p=0.03$ for the gap in conversion rates between two pages. For each sentence, say whether it is correct: (a) "there is a 3% chance that the pages are equivalent"; (b) "if the pages were equivalent, a gap at least this large would be observed in 3% of draws"; (c) "the effect is large"; (d) "the result proves that the new page is better"; (e) "with $p=0.08$ we would have concluded that there is no effect".

### Exercise 2.2 ⭐ — The $z$-test by hand (section 2.1)
Group A: 180 buyers out of 6,000; group B: 204 out of 6,000. Compute the two rates, the overall proportion, the standard error under $H_0$, the $z$ statistic, and the approximate p-value (read from the normal distribution: $P(|Z|>1.25)\approx0.21$).

### Exercise 2.3 ⭐ — Confidence interval of the gap (section 2.1)
For the data of exercise 2.2, compute the 95% confidence interval of the gap $p_B-p_A$ (with the standard error **without** the null hypothesis). Does it contain zero? What do you recommend?

### Exercise 2.4 ⭐ — Two errors (section 2.1)
Classify: (a) you roll out a new page that brings nothing; (b) you drop a new page that would have brought +0.5 points; (c) you announce a "significant" effect found by testing 20 subgroups. For each case: type I or type II error? What makes this error more frequent (the significance level, the sample size, the number of tests)?

### Exercise 2.5 ⭐⭐ — Sample ratio mismatch by hand (section 2.2)
A test planned at 50/50 gives 10,300 sessions in A and 9,700 in B. Compute the chi-square of the split (expected value: 10,000 each), then the p-value ($P(\chi^2_1>18)\approx2\times10^{-5}$). What do you do before reading the conversions?

### Exercise 2.6 ⭐⭐ — Holm's correction by hand (section 2.2)
Four subgroups give the p-values 0.010, 0.020, 0.030, and 0.200. Apply the **Bonferroni** correction (multiply by 4), then **Holm's** (multiply the smallest by 4, the next by 3, and so on, keeping the adjusted p-values nondecreasing). Which subgroups remain significant at 5% in each case?

### Exercise 2.7 ⭐⭐ — Comparing two means (section 2.1)
Average order value of group A: \$100 (standard deviation 80, 400 orders); group B: \$108 (standard deviation 85, 400 orders). Compute the standard error of the difference, Welch's $t$ statistic, and the approximate p-value ($P(|T|>1.37)\approx0.17$). What can you say about the \$8 gap?

### Exercise 2.8 ⭐⭐ — Sample size with the formula (section 2.5)
The current conversion rate is 4.0%. How many sessions per group does it take to detect an improvement to 4.6% (+15% in relative terms) with 80% power and a significance level of 5%? At 20,000 sessions per day in total, how many days?

### Exercise 2.9 ⭐⭐ — Pearson by hand (section 2.3)
Six days: spend (\$100, 150, 200, 250, 300, 350) and orders (22, 30, 29, 41, 38, 52). Compute Pearson's correlation coefficient from the deviations from the mean.

### Exercise 2.10 ⭐⭐ — Spearman and an outlier (section 2.3)
With the data of exercise 2.9, compute Spearman's coefficient from the ranks. Then replace 52 with 150: what happens to Pearson and Spearman?

### Exercise 2.11 ⭐⭐⭐ — The promotion test and the season (section 2.3)
Compute the correlation between `promo_active` and `order_count` (raw, then within the same month), then the estimated effect of the promotion by a regression of `log(order_count)` on the promotion, the month, and the day of the week. Compare with the built-in effect of +18%. What do you conclude about reading a raw correlation?

### Exercise 2.12 ⭐⭐ — Choosing and running a test (section 2.4)
Is the return rate different between the website and social media in 2025? State the variable, the groups, and the test; run it; report the gap, its interval, and the p-value; compute Cramér's V or the effect size.

### Exercise 2.13 ⭐⭐⭐ — Simulating a power curve (section 2.5)
For a baseline rate of 3.0% and an improvement of 0.4 points, estimate by simulation the power for 5,000, 10,000, 20,000, and 40,000 contacts per group; compare with the formula. From what size does it exceed 80%?

### Exercise 2.14 ⭐⭐⭐ — Writing the report of a test (section 2.2)
Go back to the checkout page on **mobile only**: split, conversion of A and B, gap, interval, p-value, minimum detectable effect. Write the report in six lines (goal, design, checks, results, interpretation, decision), and say what would have to be done to conclude.

## Hints for the "Your turn" questions

- **2.1.** The two p-values are close (0.0094 by shuffling, 0.0075 with the formula): the click is "significant" whereas the purchase is not, because the relative gap is larger (+26%) on a more frequent event (233 and 293 clicks, against 175 and 203 purchases).
- **2.2.** The gap is largest among customers (+0.63 points, against +0.47 for everyone and +0.30 for the other contacts), but none of them is demonstrated (p = 0.17 and 0.49 for the two subgroups), and the intervals **overlap widely**: we cannot conclude that there is a difference **between** populations. The direct calculation confirms it: the difference between the two gaps is 0.33 points, with an interval of about −0.9 to +1.6 points. In each subgroup, the minimum detectable effect (1.36 and 1.33 points) is larger than the observed gap: the half-samples are too small.
- **2.3.** Two subgroups, hence two tests: we apply Holm (or Bonferroni) to these two p-values; the gap is +0.21 points for returning visitors (p = 0.48) and +0.13 points for new ones (p = 0.59), and both adjusted p-values are 0.95: nothing is demonstrated. The sentence for the owner: "the test has a sample ratio mismatch; nothing is demonstrated overall; the possible effect on mobile needs to be confirmed by a new test."
- **2.4.** With 21 looks, the Bonferroni level is 0.05/21 ≈ 0.0024; the price in power is measured in sample size: for the same power, we need about 1.9 times as many sessions (the factor $(z_{0.0012}+z_\beta)^2/(z_{0.025}+z_\beta)^2\approx15.0/7.85$).
- **2.5.** The correlation between rain and total orders is almost zero (−0.034 raw, −0.015 within the same month): the opposite effects by channel (−8% Shop, +5% Website) partly offset each other in the total. If we separate the channels, within the same month, the expected signs appear (−0.06 for the shop, +0.03 for the website), but neither is significant (p = 0.06 and 0.31): effects this small are hard to see in the daily noise.
- **2.6.** The share of pairs of independent series with $|r|>0.5$ stays close to 40% **whatever the length** (0.40, 0.41, and 0.38): a longer series does not make the random walks look any more independent; on the changes, the share falls to almost nothing from 36 points on.
- **2.7.** Returns × channel: a very clear gap (p of the order of $10^{-75}$): give the rates by channel (3.3%, 6.9%, 8.8%); order value, website against shop: a gap of −\$1.45 and its interval (−\$4.5 to +\$1.6); promotion: the gap between means (+2.6 orders per day) and its limit (season); website against shop, per day: an average gap of 1.74 orders per day (interval from 1.2 to 2.3); order value across the three channels: pairwise gaps (Tukey).
- **2.8.** The test lasted 21 days at 1,839 sessions per day (38,622 sessions, 19,300 per group): it could detect about +0.55 points (+16% in relative terms); on mobile alone (11,700 per group), the minimum detectable effect rises to +0.72 points.

## Solutions

### Solution 2.1
(a) **False**: the p-value assumes equivalence, it does not give its probability. (b) **Correct**: this is the definition. (c) **False**: the p-value measures surprise, not size. (d) **False**: a well-designed experiment allows us to talk about a cause, but "proves" is too strong; the gap remains subject to uncertainty. (e) **False**: $p>0.05$ means "we cannot settle the question", not "no effect".

### Solution 2.2
Rates: $p_A=180/6{,}000=0.030$, $p_B=204/6{,}000=0.034$; gap $=0.004$. Overall proportion: $\hat p=384/12{,}000=0.032$. Standard error under $H_0$: $\sqrt{0.032\times0.968\times(1/6000+1/6000)}=\sqrt{1.0325\times10^{-5}}\approx0.00321$. So $z=0.004/0.00321\approx1.25$ and $p\approx0.21$. Check:

```python
r = O.two_proportions(180, 6000, 204, 6000)
print("z =", round(r["z"], 3), "| p =", round(r["p"], 3))
```
<!--output-->
```text
z = 1.245 | p = 0.213
```

### Solution 2.3
Standard error without $H_0$: $\sqrt{0.03\times0.97/6000+0.034\times0.966/6000}=\sqrt{4.85\times10^{-6}+5.47\times10^{-6}}\approx0.00321$. Interval: $0.004\pm1.96\times0.00321=0.004\pm0.0063$, that is, from **−0.23 to +1.03 points**. It contains zero: the gap is not demonstrated. But the interval also contains values that would matter (+1 point): the test does not say "no effect", it says "uncertain"; a larger sample is needed.

```python
print(round(r["ci_low"] * 100, 2), "to", round(r["ci_high"] * 100, 2), "points")
```
<!--output-->
```text
-0.23 to 1.03 points
```

### Solution 2.4
(a) False positive: **type I**; it becomes more frequent with a lax significance level or many tests. (b) False negative: **type II**; it becomes more frequent when the sample is small (low power). (c) Probable false positive: **type I**, inflated by **multiple comparisons** (out of 20 tests with no effect, we expect one at 5%). Remedy: correct (Holm, Bonferroni) or announce the subgroups in advance.

### Solution 2.5
$\chi^2=(10{,}300-10{,}000)^2/10{,}000+(9{,}700-10{,}000)^2/10{,}000=9+9=18$; $p\approx2\times10^{-5}$: chance does not explain such a gap, the mismatch is almost certain. Before reading the conversions: **look for the cause** (by device, by day, by source), and conclude only once the split has been explained or corrected.

```python
print(stats.chisquare([10300, 9700]))
```
<!--output-->
```text
Power_divergenceResult(statistic=np.float64(18.0), pvalue=np.float64(2.2090496998585475e-05))
```

### Solution 2.6
Bonferroni: 0.040, 0.080, 0.120, 0.800. Holm: $0.010\times4=0.040$; $0.020\times3=0.060$; $0.030\times2=0.060$ (we keep the maximum of what comes before); $0.200\times1=0.200$. At 5%, **only one** subgroup remains significant in both cases (the first). Holm is less conservative than Bonferroni: its adjusted p-values are smaller or equal (0.06 against 0.08 and 0.12).

```python
print(O.holm([0.010, 0.020, 0.030, 0.200]).round(3), (np.array([0.010, 0.020, 0.030, 0.200]) * 4).clip(max=1))
```
<!--output-->
```text
[0.04 0.06 0.06 0.2 ] [0.04 0.08 0.12 0.8 ]
```

### Solution 2.7
Standard error: $\sqrt{80^2/400+85^2/400}=\sqrt{16+18.06}\approx5.84$; $t=8/5.84\approx1.37$; $p\approx0.17$. The \$8 gap is not demonstrated: the 95% interval runs from about −\$3.4 to +\$19.4. It contains zero as well as large gaps: more data would be needed.

```python
t = stats.ttest_ind_from_stats(108, 85, 400, 100, 80, 400, equal_var=False)
print(t, "| CI:", round(8 - 1.96 * 5.836, 1), "to", round(8 + 1.96 * 5.836, 1))
```
<!--output-->
```text
Ttest_indResult(statistic=np.float64(1.370729398009982), pvalue=np.float64(0.17084614867447198)) | CI: -3.4 to 19.4
```

### Solution 2.8
$(1.96+0.84)^2\approx7.85$; $p_1(1-p_1)+p_2(1-p_2)=0.04\times0.96+0.046\times0.954=0.0384+0.0439=0.0823$; $(p_2-p_1)^2=0.006^2=3.6\times10^{-5}$; so $n\approx7.85\times0.0823/3.6\times10^{-5}\approx17{,}900$ per group, or **35,900 sessions** in total, hence **about 1.8 days** of traffic at 20,000 sessions per day (round up to **one whole week** to cover the cycle).

```python
n = O.size_two_proportions(0.04, 0.046)
print(round(n), "per group |", round(2 * n / 20000, 2), "days")
```
<!--output-->
```text
17940 per group | 1.79 days
```

### Solution 2.9
Means: $\bar x=225$, $\bar y=35.33$. Deviations of $x$: −125, −75, −25, 25, 75, 125; deviations of $y$: −13.33, −5.33, −6.33, 5.67, 2.67, 16.67. Sum of the products $=1{,}666.7+400+158.3+141.7+200+2{,}083.3=4{,}650$; $\sum(x-\bar x)^2=43{,}750$; $\sum(y-\bar y)^2=563.3$; $r=4{,}650/\sqrt{43{,}750\times563.3}\approx0.937$.

```python
x = np.array([100, 150, 200, 250, 300, 350]); y = np.array([22, 30, 29, 41, 38, 52])
print(round(np.corrcoef(x, y)[0, 1], 3))
```
<!--output-->
```text
0.937
```

### Solution 2.10
Ranks of $x$: 1, 2, 3, 4, 5, 6; ranks of $y$: 1, 3, 2, 5, 4, 6; squared differences: 0, 1, 1, 1, 1, 0, which makes 4; $\rho=1-6\times4/(6\times35)=0.886$. When we replace 52 with 150, the **rank** of the last point does not change (it is still the largest): Spearman stays at **0.886**, whereas Pearson falls to **0.743** (the extreme point pulls the line). That is the point of Spearman: **robustness**.

```python
y2 = y.copy(); y2[-1] = 150
print(round(stats.spearmanr(x, y)[0], 3), round(np.corrcoef(x, y2)[0, 1], 3), round(stats.spearmanr(x, y2)[0], 3))
```
<!--output-->
```text
0.886 0.743 0.886
```

### Solution 2.11
The raw correlation between promotion and orders is weak; within the same month it rises, because promotions fall mostly in slack periods; the regression that controls for the month and the day of the week recovers an effect close to +18%.

```python
import statsmodels.formula.api as smf
dm = days["promo_active"] - days.groupby("month")["promo_active"].transform("mean")
dy = days["order_count"] - days.groupby("month")["order_count"].transform("mean")
m = smf.ols("np.log(order_count) ~ promo_active + C(month) + C(weekday)", data=days).fit()
print("raw:", round(days[["promo_active", "order_count"]].corr().iloc[0, 1], 3),
      "| within the same month:", round(np.corrcoef(dm, dy)[0, 1], 3),
      "| estimated effect:", f"{np.exp(m.params['promo_active']) - 1:+.1%}")
```
<!--output-->
```text
raw: 0.068 | within the same month: 0.185 | estimated effect: +19.4%
```

The lesson: a raw correlation close to zero is not evidence of no effect when a confounder (the season) acts in the opposite direction.

### Solution 2.12
Binary variable (return of the line), two independent groups: **$z$-test of two proportions** (or chi-square). We report the gap, the interval, and the p-value; the effect size is given by the gap itself (in points) or by Cramér's V.

```python
t = l25[l25["channel"].isin(["Website", "Social"])].groupby("channel")["returned"].agg(["sum", "size"])
r = O.two_proportions(t.loc["Social", "sum"], t.loc["Social", "size"], t.loc["Website", "sum"], t.loc["Website", "size"])
print(t.assign(rate=(t["sum"] / t["size"]).round(4)).to_string())
print("Website − Social:", round(r["gap"] * 100, 2), "points, CI [", round(r["ci_low"] * 100, 2), ",",
      round(r["ci_high"] * 100, 2), "], p =", round(r["p"], 4))
```
<!--output-->
```text
          sum   size    rate
channel                     
Social    228   3288  0.0693
Website  1229  13928  0.0882
Website − Social: 1.89 points, CI [ 0.9 , 2.88 ], p = 0.0005
```

The website has a higher return rate than social media; the gap is significant, and of a size that matters (almost 2 points on 7%).

### Solution 2.13
See the table below: power grows with the sample size; it exceeds 80% at around 30,000 contacts per group (the formula gives 30,400).

```python
rng = np.random.default_rng(3)
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
rows = []
for n in (5000, 10000, 20000, 40000):
    sim = O.simulated_power(rng, 0.030, 0.034, n)
    theo = NormalIndPower().power(proportion_effectsize(0.034, 0.030), nobs1=n, alpha=0.05)
    rows.append([n, round(sim, 3), round(theo, 3)])
print(pd.DataFrame(rows, columns=["per group", "simulated", "formula"]).to_string(index=False))
print("sample size for 80%:", round(O.size_two_proportions(0.030, 0.034)))
```
<!--output-->
```text
 per group  simulated  formula
      5000      0.205    0.206
     10000      0.359    0.363
     20000      0.620    0.623
     40000      0.895    0.895
sample size for 80%: 30387
```

### Solution 2.14
The calculation:

```python
m = site[site["device"] == "mobile"]
n = m["group"].value_counts().sort_index()
t = m.groupby("group")["ordered"].agg(["sum", "size"])
r = O.two_proportions(t.loc["A", "sum"], t.loc["A", "size"], t.loc["B", "sum"], t.loc["B", "size"])
n_mean = t["size"].mean()
mde = brentq(lambda p2: O.size_two_proportions(r["pa"], p2) - n_mean, r["pa"] + 1e-6, 0.9) - r["pa"]
print("split:", n.to_dict(), "| p (50/50) =", round(stats.chisquare(n.values).pvalue, 3))
print(f"A {r['pa']:.2%} | B {r['pb']:.2%} | gap {r['gap']*100:+.2f} pts, "
      f"CI [{r['ci_low']*100:+.2f}, {r['ci_high']*100:+.2f}], p = {r['p']:.3f} | MDE {mde*100:.2f} pts")
print("sample size per group to detect +0.6 points:", round(O.size_two_proportions(r["pa"], r["pa"] + 0.006)))
```
<!--output-->
```text
split: {'A': 11688, 'B': 11625} | p (50/50) = 0.68
A 3.64% | B 4.21% | gap +0.57 pts, CI [+0.07, +1.07], p = 0.025 | MDE 0.72 pts
sample size per group to detect +0.6 points: 16484
```

Report: (1) **Goal**: does the new page increase conversion on mobile? (2) **Design**: random draw by session, metric = order, three weeks; this subgroup was chosen **after** seeing the data (a weak point). (3) **Checks**: on mobile, the split is balanced (11,688 against 11,625); the sample ratio mismatch of the overall test comes from desktop. (4) **Results**: +0.57 points (CI +0.07 to +1.07), p = 0.025. (5) **Interpretation**: significant at 5%, but the subgroup was chosen after the fact (Holm's adjustment gives 0.075); the minimum detectable effect is larger than the observed gap. (6) **Decision**: do not roll out on the strength of this test alone; **run a new test on mobile only**, with the subgroup announced in advance and the sample size computed for +0.6 points (about 16,500 mobile sessions per group, according to the calculation above).


---

# Chapter 3: Regression for Business Questions — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 3 of the book. It contains **seven guided applications** (small studies that you redo on the shop's data) and **fourteen exercises** (from ⭐ to ⭐⭐⭐) with their solutions. The calculations by hand are there to help you understand; the code is there to check and to scale up. Always try **before** reading the solution.

A single cell loads the libraries and the data. All the applications rely on it: if you work in a notebook, run it once.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import tools_ch03 as O

# one day per row: spend of the last 7 days in $ thousand (weekly_ads), rain 0/1, month, time t
days = O.load_days()
# one order line per row, with channel, category, and return indicator
lg = O.load_lines()
f = O.FORMULA
print(len(days), "days;", len(lg), "order lines")
```
<!--output-->
```text
1090 days; 83905 order lines
```


## Applications

### Application 3.1 — The line by hand, then by machine (sections 3.1.1 and 3.1.2)

**Goal.** Redo the least squares calculation on six days, compare it with `statsmodels`, then read a results table.

**Step 1: six days, direct calculation.** We take the six days from June 2 to June 7, 2025: the day's ad spend and number of orders.

```python
six = days[(days["date"] >= "2025-06-02") & (days["date"] <= "2025-06-07")]
x, y = six["ad_spend"].values, six["order_count"].values.astype(float)
b = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
a = y.mean() - b * x.mean()
e = y - (a + b * x)
print("slope:", round(b, 4), "| intercept:", round(a, 2), "| sum of residuals:", round(e.sum(), 6))
print("R2:", round(1 - (e ** 2).sum() / ((y - y.mean()) ** 2).sum(), 3))
```
<!--output-->
```text
slope: 0.1318 | intercept: 21.63 | sum of residuals: 0.0
R2: 0.198
```

**Step 2: the same thing with `statsmodels`.** Check that you get the same slope, intercept, and $R^2$.

```python
m6 = smf.ols("order_count ~ ad_spend", data=six).fit()
print(m6.params.round(4).to_dict(), "| R2 =", round(m6.rsquared, 3))
print("interval of the slope:", m6.conf_int().loc["ad_spend"].round(4).tolist())
```
<!--output-->
```text
{'Intercept': 21.6251, 'ad_spend': 0.1318} | R2 = 0.198
interval of the slope: [-0.2363, 0.4999]
```

**Step 3: on all the days.** Regress the number of orders on the average temperature, and read each column of the table.

```python
mt = smf.ols("order_count ~ avg_temp", data=days).fit()
print(mt.summary2().tables[1].round(3))
print("R2 =", round(mt.rsquared, 3))
```
<!--output-->
```text
            Coef.  Std.Err.       t  P>|t|  [0.025  0.975]
Intercept  38.722     0.838  46.223    0.0  37.078  40.365
avg_temp   -0.415     0.057  -7.328    0.0  -0.526  -0.304
R2 = 0.047
```

**Your turn.** (1) With six days, is the confidence interval of the slope narrow? What do you conclude? (2) The slope of temperature is negative: does heat reduce orders? Which hidden variable (the month) could explain it? (3) Is $R^2$ high? Does a low $R^2$ mean that the coefficient is badly estimated?

### Application 3.2 — Promotion and advertising: from the naive model to the controlled model (section 3.1.3)

**Goal.** Reproduce the "one step at a time" construction, and watch the advertising coefficient collapse once the season is controlled for.

```python
stages = {"A. promo + ads": "np.log(order_count) ~ promo_active + weekly_ads",
          "B. + day of the week": "np.log(order_count) ~ promo_active + weekly_ads + C(weekday)",
          "C. + month": "np.log(order_count) ~ promo_active + weekly_ads + C(weekday) + C(month)",
          "D. full model": f}
rows = []
for name, fm in stages.items():
    m = smf.ols(fm, data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
    ci = m.conf_int().loc["weekly_ads"]
    rows.append((name, O.pct(m.params["promo_active"]), O.pct(m.params["weekly_ads"]), O.pct(ci[0]),
                 O.pct(ci[1])))
print(pd.DataFrame(rows, columns=["model", "promo %", "ads %", "ads low",
                                  "ads high"]).round(1).to_string(index=False))
```
<!--output-->
```text
               model  promo %  ads %  ads low  ads high
      A. promo + ads      2.4   31.4     25.7      37.4
B. + day of the week      2.0   31.5     25.9      37.4
          C. + month     18.8   -0.2     -6.5       6.6
       D. full model     19.2    0.1     -5.1       5.7
```

**Your turn.** (1) At which stage does the effect of advertising disappear? What do advertising and the month have in common? (2) Replace `weekly_ads` with the spend **of the day** (`ad_spend`): does the result change? (3) Add the temperature to the full model: what happens to the rain coefficient, and why is temperature alone a poor substitute for the month as a control?

### Application 3.3 — Dummy variables, logarithms, and interactions (sections 3.1.4 to 3.1.6)

**Goal.** Change the reference category, check that the model does not change, estimate an elasticity, test an interaction.

```python
mod = smf.ols(f, data=days).fit()
f2 = f.replace("C(weekday)", "C(weekday, Treatment(7))")           # Sunday becomes the reference
mod2 = smf.ols(f2, data=days).fit()
print("same predicted values:", np.allclose(mod.fittedvalues, mod2.fittedvalues))
print("Saturday versus Sunday:", f'{O.pct(mod2.params["C(weekday, Treatment(7))[T.6]"]):.1f}%')
```
<!--output-->
```text
same predicted values: True
Saturday versus Sunday: 109.9%
```

```python
from statsmodels.stats.anova import anova_lm
days["weekend"] = days["weekday"].isin([6, 7]).astype(int)
f_int = f + " + promo_active:weekend"                     # the days of the week stay in the model
m_int = smf.ols(f_int, data=days).fit()
print("effect of the promotion on weekdays:", f'{O.pct(m_int.params["promo_active"]):.1f}%')
print("gap for the weekend (interaction coefficient):",
      round(m_int.params["promo_active:weekend"], 3),
      "| p-value:", round(m_int.pvalues["promo_active:weekend"], 3))
```
<!--output-->
```text
effect of the promotion on weekdays: 16.3%
gap for the weekend (interaction coefficient): 0.085 | p-value: 0.012
```

**Your turn.** (1) Why are the predicted values identical despite the change of reference? (2) Is the promotion × weekend interaction significant? The book's overall test (section 3.1.6) gives 0.15, and the data were built **without** any interaction: what do you think of an isolated test, chosen after the fact? (3) Test the interaction promotion × winter months (January and February): what do you notice about the number of days involved?

### Application 3.4 — Diagnostics: residuals, robust errors, collinearity, influential points (section 3.1.7)

**Goal.** Apply the book's four checks to the full model.

```python
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.outliers_influence import variance_inflation_factor as vif
ols = smf.ols(f, data=days).fit()
hac = smf.ols(f, data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
print("Breusch-Pagan p =", round(het_breuschpagan(ols.resid, ols.model.exog)[1], 4),
      "| Durbin-Watson =", round(durbin_watson(ols.resid), 2))
key = ["promo_active", "weekly_ads", "rainy_day", "t"]
print(pd.DataFrame({"classical": ols.bse, "HAC": hac.bse}).loc[key].round(4))
```
<!--output-->
```text
Breusch-Pagan p = 0.0001 | Durbin-Watson = 1.99
              classical     HAC
promo_active     0.0215  0.0248
weekly_ads       0.0234  0.0274
rainy_day        0.0123  0.0112
t                0.0066  0.0061
```

```python
names = ols.model.exog_names
print({n: round(float(vif(ols.model.exog, names.index(n))), 1) for n in key})
cook = ols.get_influence().cooks_distance[0]
print(days.assign(cook=cook).nlargest(5, "cook")[["date", "order_count", "promo_active",
                                                  "cook"]].round(3).to_string(index=False))
```
<!--output-->
```text
{'promo_active': 1.9, 'weekly_ads': 8.7, 'rainy_day': 1.0, 't': 1.1}
      date  order_count  promo_active  cook
2024-01-01           14             0 0.034
2024-01-02           15             0 0.015
2025-02-09            9             0 0.012
2024-01-07           10             0 0.010
2024-04-10           16             0 0.009
```

**Your turn.** (1) Are the robust standard errors larger or smaller than the classical ones? Do the coefficients change? (2) Which variable has the highest VIF, and why? (3) Remove the five most influential days and refit: does the conclusion about the promotion change?

### Application 3.5 — Explain or predict: 2025 set aside (section 3.1.8)

**Goal.** Judge a forecast on days the model has not seen, and compare it with baselines.

```python
train, test = days[days["year"] <= 2024], days[days["year"] == 2025]
m_train = smf.ols(f, data=train).fit()
predicted = np.exp(m_train.predict(test))
mae = (test["order_count"] - predicted).abs().mean()
mape = ((test["order_count"] - predicted).abs() / test["order_count"]).mean() * 100
print("full model: MAE =", round(mae, 2), f"| MAPE = {mape:.1f}%",
      "| R2 on the fitting data =", round(m_train.rsquared, 3))
```
<!--output-->
```text
full model: MAE = 4.44 | MAPE = 12.9% | R2 on the fitting data = 0.757
```

```python
ref = days.set_index("date")["order_count"].shift(364).reindex(test["date"]).values   # same weekday
mae_ref = np.nanmean(np.abs(test["order_count"].values - ref))
print("same day 364 days before: MAE =", round(mae_ref, 2))
for name, fm in {"without the months": f.replace(" + C(month)", ""),
                 "without the day of the week": f.replace(" + C(weekday)", "")}.items():
    m = smf.ols(fm, data=train).fit()
    print(f"{name}: MAE =", round((test["order_count"] - np.exp(m.predict(test))).abs().mean(), 2))
```
<!--output-->
```text
same day 364 days before: MAE = 6.66
without the months: MAE = 6.24
without the day of the week: MAE = 7.35
```

**Your turn.** (1) Which variable costs the forecast the most when it is removed? (2) Does the model do better than the baseline "same day, one year earlier"? (3) Estimate the error on promotion days only: is the model better or worse there?

### Application 3.6 — Presenting to the owner (sections 3.2.1 to 3.2.6)

**Goal.** Automatically produce accurate sentences of interpretation, with effect, uncertainty, and conditions.

```python
mod = smf.ols(f, data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
ci = mod.conf_int()

def sentence(name, label, unit):
    e, lo, hi = (O.pct(v) for v in (mod.params[name], ci.loc[name, 0], ci.loc[name, 1]))
    if lo < 0 < hi:
        return f"{label}: no effect detected ({e:+.1f}%, interval from {lo:+.1f}% to {hi:+.1f}%)."
    return f"{label}: {e:+.1f}% orders {unit}, interval from {lo:+.1f}% to {hi:+.1f}%."

print(sentence("promo_active", "Promotion day", "relative to a comparable day without a promotion"))
print(sentence("weekly_ads", "$1,000 more in weekly advertising", "all else being equal"))
print(sentence("rainy_day", "Rainy day", "all else being equal"))
```
<!--output-->
```text
Promotion day: +19.2% orders relative to a comparable day without a promotion, interval from +13.5% to +25.1%.
$1,000 more in weekly advertising: no effect detected (+0.1%, interval from -5.1% to +5.7%).
Rainy day: no effect detected (-1.7%, interval from -3.8% to +0.5%).
```

**Your turn.** (1) Add the sentence for Saturday versus Monday. (2) Convert the effect of the promotion into orders per day for an average promotion day (see the book, 3.2.1). (3) Write the five lines for the owner.

### Application 3.7 — Returns: logistic regression and threshold (section 3.3)

**Goal.** Estimate odds ratios, judge the model, and choose a threshold with a cost calculation.

```python
fl = "returned ~ C(channel, Treatment('Shop')) + C(category) + np.log(unit_price) + promo + quantity"
mlog = smf.logit(fl, data=lg).fit(disp=0)
ratios = np.exp(pd.concat([mlog.params, mlog.conf_int()], axis=1))
ratios.columns = ["odds ratio", "low", "high"]
print(ratios.drop("Intercept").round(2).head(6))
```
<!--output-->
```text
                                          odds ratio   low  high
C(channel, Treatment('Shop'))[T.Social]         2.25  2.04  2.49
C(channel, Treatment('Shop'))[T.Website]        3.11  2.91  3.33
C(category)[T.Cookware]                         1.01  0.90  1.12
C(category)[T.Décor]                            0.99  0.89  1.10
C(category)[T.Garden]                           1.01  0.91  1.13
C(category)[T.Home]                             0.95  0.85  1.06
```

```python
from sklearn.metrics import roc_auc_score
lg["p"] = mlog.predict(lg)
print("AUC:", round(roc_auc_score(lg["returned"], lg["p"]), 3),
      f"| return rate: {lg['returned'].mean():.1%}")
return_cost, action_cost, success = 18.0, 0.5, 0.4
b = lg.groupby("channel").agg(lines=("returned", "size"), returns=("returned", "sum"))
b["net gain ($)"] = (b["returns"] * success * return_cost - b["lines"] * action_cost).round(0)
print(b)
```
<!--output-->
```text
AUC: 0.636 | return rate: 6.0%
         lines  returns  net gain ($)
channel                              
Shop     39362     1211      -10962.0
Social    9071      605        -180.0
Website  35472     3186        5203.0
```

**Your turn.** (1) What is the profitable probability threshold? Which channels exceed it? (2) If the action prevents the return in only 25% of cases, what becomes of the decision? (3) Add the month of the order to the model (the date is in `orders.csv`, to be joined on `order_id`): does the season play a role in returns?

## Exercises

### Exercise 3.1 ⭐ — A slope by hand (section 3.1.1)

Four days: ad spend $x$ (in hundreds of dollars) 1, 2, 3, 4 and orders $y$: 20, 26, 29, 37. Calculate the slope and the intercept of the least squares line, then the prediction for a spend of 5.

### Exercise 3.2 ⭐ — An $R^2$ by hand (section 3.1.1)

With the data of exercise 3.1, calculate the residuals, their sum, and the sum of their squares, then $R^2$. What does this value mean?

### Exercise 3.3 ⭐⭐ — Reading a results table (section 3.1.2)

A table gives, for the slope of the day's advertising: coefficient 0.061, standard error 0.003. (1) Calculate $t$ and an approximate 95% confidence interval. (2) A colleague says "the p-value is zero, so advertising is very effective". What do you answer?

### Exercise 3.4 ⭐ — All else being equal (section 3.1.3)

A regression model on daily orders gives: promotion $+0.175$ (in logarithm), Saturday $+0.375$ relative to Monday. A promotion day falls on a Saturday. What does the model predict for that day relative to a Monday without a promotion, in percent?

### Exercise 3.5 ⭐⭐ — From the value of the coefficient to the percentage effect (section 3.1.5)

(1) Convert the following logarithm coefficients to percentages: $0.05$, $0.175$, $-0.017$, $0.754$. (2) From what size does the approximation "the coefficient is the percentage" become misleading? (3) What elasticity is needed for a 10% rise in ad spend to raise orders by 1%?

### Exercise 3.6 ⭐⭐ — Dummy variables (section 3.1.4)

We regress the number of orders per customer on the acquisition channel (Shop, Website, Social), with the Shop as the reference. (1) How many dummy variables are created? (2) What is the Website coefficient if the means of the three groups are 4.0, 5.5, and 3.5 (in the order Shop, Website, Social)? (3) What do the coefficients become if the Website is the reference?

### Exercise 3.7 ⭐⭐ — Collinearity by hand (section 3.1.7)

Two explanatory variables have a correlation of 0.9. With only these two variables, the VIF of each is $1/(1-r^2)$. (1) Calculate it. (2) By how much is the standard error of a coefficient multiplied compared with the independent case? (3) Advertising has a VIF of 8.7 in the book's model: what does that mean?

### Exercise 3.8 ⭐⭐ — Detecting a flaw (section 3.1.7)

For a series of 8 consecutive residuals $+2, +1, +2, -1, -2, -1, +1, +2$, calculate the Durbin-Watson statistic $\sum_{t\ge2}(e_t-e_{t-1})^2/\sum e_t^2$. What does it indicate? And what would a result close to 2 indicate?

### Exercise 3.9 ⭐⭐ — Measuring a forecast (section 3.1.8)

Four days: observed orders 30, 40, 50, 60; predicted 33, 36, 55, 57. Calculate the mean absolute error and the mean relative error (MAPE). Does a model that always predicts 45 do better?

### Exercise 3.10 ⭐⭐⭐ — An experiment to settle the advertising question (section 3.1.9)

The confidence interval of the advertising effect runs from −5% to +6% per thousand dollars. We want to tell an effect of +1.5% from zero. (1) If you could assign the weekly spend **at random** between two levels, how many weeks would it take, assuming that the standard deviation of the logarithm of weekly orders is 0.06 once the season is taken into account? (2) Why does a randomized experiment solve the problem of the season?

### Exercise 3.11 ⭐ — Rewriting sentences (section 3.2.5)

Correct: (a) "Rain does not matter, its coefficient is −1.7%". (b) "Every dollar of advertising brings in 0.06 orders". (c) "p < 0.05, so the promotion is very important".

### Exercise 3.12 ⭐⭐ — Relative or absolute (section 3.2.2)

The promotion increases orders by 19% and revenue by 8%. (1) For a day with 20 orders without a promotion, how many more orders is that? And for a day with 50? (2) How can the effect on revenue be smaller than the effect on orders? (3) Which metric should be added to answer "does it pay off?"

### Exercise 3.13 ⭐ — An odds ratio by hand (section 3.3.1)

Out of 1,000 Website lines, 90 are returned; out of 1,000 Shop lines, 30. Calculate the two probabilities, the two odds, the odds ratio, and the ratio of probabilities.

### Exercise 3.14 ⭐⭐ — A threshold from the costs (section 3.3.5)

A return costs \$25; a check costs \$1 per line and prevents the return in 50% of cases. (1) What is the profitable probability threshold? (2) A line has a 6% probability of being returned: should it be checked? (3) What does the threshold become if the check costs \$2?

## Solutions

### Solution 3.1

$\bar x=2.5$, $\bar y=28$; $S_{xy}=(-1.5)(-8)+(-0.5)(-2)+(0.5)(1)+(1.5)(9)=12+1+0.5+13.5=27$; $S_{xx}=2.25+0.25+0.25+2.25=5$. Slope $b=27/5=5.4$ orders per hundred dollars; intercept $a=28-5.4\times2.5=14.5$. Prediction for $x=5$: $14.5+5.4\times5=41.5$ orders.


### Solution 3.2

Predicted values: 19.9; 25.3; 30.7; 36.1. Residuals: 0.1; 0.7; −1.7; 0.9 (they sum to zero). Sum of squares: $0.01+0.49+2.89+0.81=4.2$. Total variability: $\sum(y-\bar y)^2=(-8)^2+(-2)^2+1^2+9^2=150$, so $R^2=1-4.2/150=0.972$. The line explains 97% of the variability of these four days (a very high $R^2$ on four points does not prove much).

### Solution 3.3

(1) $t=0.061/0.003\approx20.3$; approximate interval $0.061\pm1.96\times0.003$, that is, from 0.055 to 0.067. (2) A p-value of zero only says that the slope **can be told apart from zero** in this model; it says neither that the effect is large (0.061 orders per dollar) nor that it is **causal**: without controlling for the season, advertising captures the effect of the busy months (book, 3.1.3).

### Solution 3.4

In a model on the logarithm, effects **multiply**: $e^{0.175+0.375}=e^{0.55}\approx1.73$, that is, about **+73%** relative to a Monday without a promotion. Careful: adding the percentages ($+19.1\%+45.5\%=64.6\%$) is wrong, because $1.191\times1.455\approx1.733$.


### Solution 3.5

(1) $e^{0.05}-1=5.1\%$; $e^{0.175}-1=19.1\%$; $e^{-0.017}-1=-1.7\%$; $e^{0.754}-1=112.5\%$. (2) For a coefficient below 0.05 in absolute value, the approximation is good (a gap of less than 0.2 points); beyond 0.2, it clearly understates increases (0.754 gives 75% instead of 112%) and overstates decreases ($-0.366$ gives $-37\%$ instead of $-31\%$). (3) An elasticity of 0.1: $10\%\times0.1=1\%$ (an approximation valid for small changes).


### Solution 3.6

(1) **Two** dummy variables (Website and Social); the Shop is the reference. (2) Website coefficient: $5.5-4.0=+1.5$ orders on average; Social: $3.5-4.0=-0.5$. (3) With the Website as the reference: Shop $4.0-5.5=-1.5$ and Social $3.5-5.5=-2.0$; the model (the predicted means) is unchanged.

### Solution 3.7

(1) $\text{VIF}=1/(1-0.81)=1/0.19\approx5.26$. (2) The standard error is multiplied by $\sqrt{\text{VIF}}\approx2.3$. (3) A VIF of 8.7 multiplies the standard error by $\sqrt{8.7}\approx2.9$: the advertising coefficient is nearly **three times more uncertain** than it would be if advertising did not depend on the month; this is one of the reasons why its interval is so wide.

### Solution 3.8

Successive differences: $-1, +1, -3, -1, +1, +2, +1$; squares: $1+1+9+1+1+4+1=18$. Sum of squared residuals: $4+1+4+1+4+1+1+4=20$. $DW=18/20=0.9$. A value clearly **below 2** indicates **positive autocorrelation** (one day's residuals resemble those of the day before): the classical standard errors are too small, hence the robust errors. A result close to 2 indicates the absence of autocorrelation.


### Solution 3.9

Absolute errors: $3, 4, 5, 3$; MAE $=15/4=3.75$. Relative errors: $3/30=0.10$; $4/40=0.10$; $5/50=0.10$; $3/60=0.05$; MAPE $=8.75\%$. The "always 45" model has absolute errors $15, 5, 5, 15$: MAE $=10$: much worse.


### Solution 3.10

(1) We compare two levels of spend that differ by \$1,000 a week, with $n$ weeks per level; the standard error of the difference between mean logarithms is $0.06\sqrt{2/n}$; we want the effect of 0.015 (about 1.5% in logarithm) to be 2.8 standard errors away (80% power at the 5% level): $0.015\ge2.8\times0.06\sqrt{2/n}$, that is, $n\ge2\times(2.8\times0.06/0.015)^2\approx2\times125.4=250.9$, so **251 weeks per group**. This is unrealistic: it would take nearly **ten years**; you increase the power by experimenting by **geographic area** or **by day** rather than by week (provided that the effect of an ad does not spill over into the following days), or by aiming for a larger effect. (2) Random assignment makes the spend **independent** of the season (on average, each level falls in December as often as in January): the comparison no longer needs to "control for" the season in order to be right. We still keep the calendar in the analysis, for precision: without it, the standard deviation would be much larger than 0.06, and even more weeks would be needed.


### Solution 3.11

(a) "No net effect of rain detected (−1.7%, interval from −3.8% to +0.5%); if there is one, it is small." (b) "Without controlling for the season, advertising seemed to bring in 0.06 orders per dollar; after controlling for it, no effect is detected." (c) "On comparable days, promotion days have about 19% more orders (interval from 13.5% to 25.1%); the p-value only says that such a gap would be very unlikely if the effect were zero."

### Solution 3.12

(1) For 20 orders without a promotion: $0.19\times20=3.8$ more orders; for 50: $9.5$. The **absolute** effect depends on the base. (2) On promotion days, about 55% of the orders get a 20% discount: on average, an order yields less, so revenue increases less than the number of orders ($1.19\times(1-r)\approx1.08$ with an average discount $r$ of about 9%; in the data it is 11%, consistent given the uncertainty of the +8%). (3) The **margin** (revenue before tax minus the cost of the products): see chapter 9.


### Solution 3.13

Probabilities: Website $90/1{,}000=9\%$, Shop $3\%$. Odds: Website $90/910\approx0.0989$, Shop $30/970\approx0.0309$. Odds ratio: $0.0989/0.0309\approx3.20$. Ratio of probabilities: $9/3=3.0$. The odds ratio is a little higher than the relative risk, because the event is not infinitely rare.


### Solution 3.14

(1) $p^{*}=c/(q\,s)=1/(0.5\times25)=0.08$, that is, 8%. (2) A line at 6% is **below the threshold**: the check would cost \$1 for an expected gain of $0.06\times0.5\times25=0.75$ dollars: not profitable. (3) With a cost of \$2: $p^{*}=2/12.5=0.16$, that is, 16%: none of the shop's lines exceeds this threshold (the highest predicted probability is about 10%).



---

# Chapter 4: Segmentation and Cohort Analysis — exercises and applications

> 🧭 This workbook chapter goes with chapter 4 of the book. The **applications** are small guided studies on the shop's customers: each one states a goal, moves forward in short steps (at most twenty-five lines per block), and ends with a reading and an invitation to go further. The **exercises** go from ⭐ (direct application) to ⭐⭐⭐ (to think about); each one points to the section of the book that sheds light on it. The **solutions** show a calculation by hand when it is short, then the code. The data are **simulated**.

A single cell loads the libraries and the tables; the other cells depend on it.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_ch04 as O          # the book's functions, gathered (see build/tools_ch04.py)
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, adjusted_rand_score
T = O.load()
customers, orders, lines = T["customers"], T["orders"], T["lines"]
products, sessions = T["products"], T["sessions"]
g = O.customer_table(orders, lines)     # one row per customer who has ordered (4,806), as of 2025-12-31
print(len(customers), "customers |", len(g), "have ordered |",
      len(orders), "orders |", len(sessions), "sessions")
```
<!--output-->
```text
6000 customers | 4806 have ordered | 36395 orders | 127022 sessions
```

## Applications

### Application 4.1 — Segments by channel and loyalty card (section 4.1)

**Goal.** Build rule-based segments from the main channel and the loyalty card, then compare their revenue per customer, without concluding too fast.

**Step 1: the main channel.** A customer is "Website" if at least 70% of their orders go through the website, "Shop" if at most 30% do, and "Split" otherwise.

```python
g["main_channel"] = np.select([g["website"] >= 0.7, g["website"] <= 0.3], ["Website", "Shop"], "Split")
g["loyalty_card"] = g.index.map(customers.set_index("customer_id")["loyalty_card"])
print(g["main_channel"].value_counts().to_dict())
```
<!--output-->
```text
{'Split': 2603, 'Shop': 1499, 'Website': 704}
```

**Step 2: compare.** The average revenue per customer and the number of customers, by main channel and card.

```python
t = g.groupby(["main_channel", "loyalty_card"]).agg(
    customers=("n", "size"), orders=("n", "mean"), revenue=("revenue", "mean"))
print(t.round(1))
```
<!--output-->
```text
                           customers  orders  revenue
main_channel loyalty_card                            
Shop         0                   969     5.0    510.9
             1                   530     4.9    487.7
Split        0                  1676    10.3   1029.6
             1                   927    10.5   1050.3
Website      0                   462     2.9    280.8
             1                   242     3.0    292.0
```

**Your turn.** Does the loyalty card go along with more orders? Can you say that the card **makes** customers order? (Hint: the card is offered to customers who are not chosen at random.)

### Application 4.2 — Choosing k, one step further (section 4.1)

**Goal.** Compare several numbers of segments not only on the silhouette, but also on the **size of the smallest segment** and the **agreement** between neighboring solutions.

```python
X = O.kmeans_variables(g)
Z = StandardScaler().fit_transform(X)
sol = {k: KMeans(k, n_init=10, random_state=0).fit(Z) for k in range(3, 7)}
for k, m in sol.items():
    print(k, "| silhouette", round(silhouette_score(Z, m.labels_, sample_size=3000, random_state=0), 3),
          "| smallest segment:", int(np.bincount(m.labels_).min()))
```
<!--output-->
```text
3 | silhouette 0.264 | smallest segment: 1189
4 | silhouette 0.276 | smallest segment: 392
5 | silhouette 0.213 | smallest segment: 343
6 | silhouette 0.224 | smallest segment: 318
```

```python
print("agreement k=4 / k=5:", round(adjusted_rand_score(sol[4].labels_, sol[5].labels_), 2),
      "| k=4 / k=3:", round(adjusted_rand_score(sol[4].labels_, sol[3].labels_), 2))
```
<!--output-->
```text
agreement k=4 / k=5: 0.5 | k=4 / k=3: 0.82
```

**Your turn.** Which k would you choose if the owner can carry out only three distinct actions? What do you gain, and what do you lose, with k = 3?

### Application 4.3 — Rules versus k-means: which predicts better? (section 4.1)

**Goal.** Go back to June 30, 2025 and compare the **predictive power** of the rule-based segments (regular, occasional, inactive) and of the k-means segments for orders in the second half of the year.

**Step 1: the two segmentations on June 30.**

```python
t0 = pd.Timestamp("2025-06-30")
c0 = orders[orders["order_date"] <= t0]
g0 = O.customer_table(c0, lines[lines["order_id"].isin(c0["order_id"])], t0)
Z0 = StandardScaler().fit_transform(O.kmeans_variables(g0))
g0["k4"] = O.name_segments(g0, KMeans(4, n_init=10, random_state=0).fit(Z0).labels_)
n12 = c0[c0["order_date"] > t0 - pd.Timedelta(days=365)].groupby("customer_id").size()
g0["n12"] = n12.reindex(g0.index).fillna(0)
g0["rule"] = np.select([g0["n12"] >= 3, g0["n12"] >= 1], ["Regular", "Occasional"], "Inactive")
```

**Step 2: orders in the following half-year.**

```python
h2 = set(orders.loc[orders["order_date"] > t0, "customer_id"])
g0["bought_h2"] = g0.index.isin(h2).astype(int)
for col in ["rule", "k4"]:
    print(g0.groupby(col)["bought_h2"].agg(["size", "mean"]).round(3), "\n")
```
<!--output-->
```text
            size   mean
rule                   
Inactive     763  0.362
Occasional  1897  0.521
Regular     1749  0.854 

                   size   mean
k4                            
Deal hunters        431  0.492
Dormant (Shop)     1064  0.435
Dormant (Website)   896  0.450
Steady buyers      2018  0.833 
```

**Your turn.** Which segmentation best separates the customers who order again from those who do not? Measure this by the **difference between the best and the worst segment**.

### Application 4.4 — Monthly versus quarterly cohorts (section 4.2)

**Goal.** See the noise of a monthly matrix, and reduce it by grouping.

```python
sizes_m, rates_m, _ = O.cohort_matrix(customers, orders, freq="M")
sizes_q, rates_q, _ = O.cohort_matrix(customers, orders, freq="Q")
print("size of the monthly cohorts:", int(sizes_m.min()), "to", int(sizes_m.max()),
      "| quarterly:", int(sizes_q.min()), "to", int(sizes_q.max()))
```
<!--output-->
```text
size of the monthly cohorts: 42 to 66 | quarterly: 147 to 188
```

```python
age1m = rates_m[1].dropna() * 100
age1q = rates_q[1].dropna() * 100
print("activity rate at age 1: monthly, from", round(age1m.min()), "% to", round(age1m.max()),
      "% | quarterly, from", round(age1q.min()), "% to", round(age1q.max()), "%")
print("standard deviation between cohorts: monthly", round(age1m.std(), 1),
      "| quarterly", round(age1q.std(), 1))
```
<!--output-->
```text
activity rate at age 1: monthly, from 5 % to 33 % | quarterly, from 30 % to 41 %
standard deviation between cohorts: monthly 7.2 | quarterly 3.6
```

**Your turn.** The monthly cohorts vary much more than the quarterly ones: is it a real difference in behavior? Compute the standard deviation expected **from pure chance** for a proportion: that of a monthly cohort at age 1 (about 16%, 57 customers), then that of a quarterly cohort (about 36%, 170 customers). Do the variations observed exceed this noise?

### Application 4.5 — Revenue per customer and concentration (section 4.2)

**Goal.** Measure the revenue per customer of the yearly cohorts, and look at the **median** next to the mean.

```python
new = customers[customers["signup_date"] >= "2023-01-01"].set_index("customer_id")
c = orders[orders["customer_id"].isin(new.index)].copy()
c["age_d"] = (c["order_date"] - c["customer_id"].map(new["signup_date"])).dt.days
rev12 = c[c["age_d"] < 365].groupby("customer_id")["revenue"].sum()
base = new[new["signup_date"] <= "2024-12-31"].copy()           # observed for at least 12 months
base["rev12"] = rev12.reindex(base.index).fillna(0.0)
base["year"] = base["signup_date"].dt.year
print(base.groupby("year")["rev12"].agg(["size", "mean", "median"]).round(1))
```
<!--output-->
```text
      size   mean  median
year                     
2023   700  252.0   129.9
2024   666  240.2   125.9
```

```python
srt = base["rev12"].sort_values(ascending=False)
print("revenue share of the top 10%:", round(srt.head(int(0.1 * len(srt))).sum() / srt.sum() * 100, 1),
      "% | customers at zero:", round((base["rev12"] == 0).mean() * 100, 1), "%")
```
<!--output-->
```text
revenue share of the top 10%: 40.3 % | customers at zero: 31.3 %
```

**Your turn.** Is the 12-month average a good summary of the "typical" customer? What would you say to the owner if she wanted to set an acquisition budget from this average?

### Application 4.6 — RFM: the trap of ties (section 4.3)

**Goal.** See why frequency is sorted by **rank**, and look at the customers at risk.

```python
print("customers who ordered only once:", round((g["n"] == 1).mean() * 100, 1), "%")
raw = pd.qcut(g["n"], 5, duplicates="drop")
print("quintiles on the raw values:", raw.value_counts().sort_index().tolist())
rank = pd.qcut(g["n"].rank(method="first"), 5, labels=False)
print("quintiles on the ranks     :", pd.Series(rank).value_counts().sort_index().tolist())
```
<!--output-->
```text
customers who ordered only once: 17.3 %
quintiles on the raw values: [1410, 881, 596, 1035, 884]
quintiles on the ranks     : [962, 961, 961, 961, 961]
```

```python
s = O.rfm(g)
at_risk = g[(s["R"] <= 2) & (s["F"] >= 4)]
print("customers at risk (R ≤ 2, F ≥ 4):", len(at_risk), 
      "| their total revenue:", round(at_risk["revenue"].sum()),
      "dollars, or", round(at_risk["revenue"].sum() / g["revenue"].sum() * 100, 1), "% of the total")
top = at_risk.sort_values("revenue", ascending=False).head(5)
print(top[["n", "revenue", "recency"]].round(0).astype(int))
```
<!--output-->
```text
customers at risk (R ≤ 2, F ≥ 4): 257 | their total revenue: 268151 dollars, or 7.3 % of the total
              n  revenue  recency
customer_id                      
4154         35     4162      181
12           32     3131      156
798          22     2690      164
3900         24     2519      147
2377         14     2494      418
```

**Your turn.** Which of the customers at risk would you call first? What information is missing to decide?

### Application 4.7 — Customer lifetime value by segment (section 4.3)

**Goal.** Apply the customer lifetime value formula to the k-means segments, with a made-up discount rate of 8%. A trap to avoid: the segments must be built **before** the period over which you measure retention. Segmented with the data of 2025, the "steady buyers" would have a 2024-2025 retention close to 100% by construction (they are steady buyers *because* their last order is recent): the reasoning would be circular.

**Step 1: segments on December 31, 2024.**

```python
t1 = pd.Timestamp("2024-12-31")
c1 = orders[orders["order_date"] <= t1]
g1 = O.customer_table(c1, lines[lines["order_id"].isin(c1["order_id"])], t1)
Z1 = StandardScaler().fit_transform(O.kmeans_variables(g1))
g1["segment"] = O.name_segments(g1, KMeans(4, n_init=10, random_state=0).fit(Z1).labels_)
x = (lines.merge(orders[["order_id", "order_date", "customer_id"]], on="order_id")
     .merge(products[["product_id", "purchase_cost"]], on="product_id"))
x["margin"] = x["amount"] / 1.2 - x["quantity"] * x["purchase_cost"]
x["year"] = x["order_date"].dt.year
m25 = x[x["year"] == 2025].groupby("customer_id")["margin"].sum()
a24 = set(x.loc[x["year"] == 2024, "customer_id"]); a25 = set(x.loc[x["year"] == 2025, "customer_id"])
print(g1["segment"].value_counts().to_dict())
```
<!--output-->
```text
{'Steady buyers': 1813, 'Dormant (Shop)': 981, 'Dormant (Website)': 832, 'Deal hunters': 438}
```

**Step 2: retention, margin per active customer, and lifetime value, by segment.**

```python
rows = []
for seg, d in g1.groupby("segment"):
    act24 = a24 & set(d.index)
    rho = len(act24 & a25) / len(act24)
    m = m25.reindex(list(act24 & a25)).mean()
    rows.append((seg, len(act24), round(rho, 3), round(m, 1), round(m / (1 - rho / 1.08))))
cols = ["segment", "active_2024", "retention", "margin_per_active", "CLV_8pct"]
print(pd.DataFrame(rows, columns=cols).to_string(index=False))
```
<!--output-->
```text
          segment  active_2024  retention  margin_per_active  CLV_8pct
     Deal hunters          345      0.713               80.0       235
   Dormant (Shop)          692      0.675               75.0       200
Dormant (Website)          630      0.678               73.9       198
    Steady buyers         1812      0.932              156.9      1142
```

**Your turn.** Which segment has the highest lifetime value, and how sensitive is the value of a segment whose retention is close to 100% to a small error in that retention? (Hint: compute the lifetime value with a retention of 0.92 and of 0.95.)

### Application 4.8 — The funnel, source by device (section 4.4)

**Goal.** Cross source and device, then count, by source, the **abandonments** at the two steps where the intention to buy has been shown.

```python
fun = O.funnel(sessions, ["source", "device"])
print((fun["conversion"] * 100).round(1).unstack())
```
<!--output-->
```text
device    desktop  mobile  tablet
source                           
direct        6.7     7.1     7.0
email         8.8     8.7     7.3
organic       4.1     4.0     3.9
paid          2.7     3.0     4.3
referral      4.0     3.7     3.2
social        2.2     2.1     2.3
```

```python
src = O.funnel(sessions, "source")
src["carts_lost"] = src["add_to_cart"] - src["checkout_started"]
src["checkouts_lost"] = src["checkout_started"] - src["ordered"]
shown = src[["sessions", "ordered", "carts_lost", "checkouts_lost"]]
print(shown.sort_values("checkouts_lost", ascending=False))
```
<!--output-->
```text
          sessions  ordered  carts_lost  checkouts_lost
source                                                 
organic      43187     1736        2611            1455
direct       35566     2467        2205            1213
paid         17783      535        1121             579
social       15243      329         971             508
email         8892      772         498             315
referral      6351      239         352             210
```

**Your turn.** For which source does cart abandonment cost the most in number? In proportion? Are the two rankings the same?

## Exercises

### Exercise 4.1 ⭐ — One more threshold (section 4.1.2)

Take the rule-based segments of section 4.1.2 again, but call "regular" the customers with **at least two** orders in twelve months (here we do not take out the newly registered customers, so the counts differ a little from those of the book). What share of customers, and of the revenue of the last twelve months, do they represent? Compare with the "at least three" rule.

### Exercise 4.2 ⭐⭐ — One iteration by hand, other customers (section 4.1.3)

Six customers: orders 1, 3, 4, 10, 12, 15; average order value 50, 70, 55, 90, 120, 105. Standardize, take customers **B** and **E** as starting centers, compute the distances, the assignments, and the new centers. Has the algorithm converged after one iteration? Check with `KMeans`.

### Exercise 4.3 ⭐⭐ — To standardize or not (section 4.1.4)

With only two variables, the recency (in days) and the number of orders, compare the segments for k = 3 with and without standardization. What is the adjusted Rand index between the two solutions? Which variable dominates without standardization?

### Exercise 4.4 ⭐⭐⭐ — An outside criterion for the "deal hunters" (section 4.1.7)

On June 30, 2025, rebuild the k-means segments. Are the "deal hunters" really more sensitive to promotions **after** that date? Measure, for each segment, the share of orders in the second half of the year placed with a promo code. What do you conclude, and with what reservation?

### Exercise 4.5 ⭐ — Retention by hand (section 4.2.2)

A cohort of six customers: the quarters with an order are (1) 0, 1; (2) 1, 2, 3; (3) none; (4) 0, 3; (5) 2; (6) 0, 1, 2, 3. Compute the retention at ages 0 to 3, then the share of customers who never ordered. Check with Python.

### Exercise 4.6 ⭐⭐ — The older customers and the period (section 4.2.5)

Compute the activity rate **by calendar quarter** of the 4,000 customers who signed up **before 2023** (the customers we leave out of the cohorts) and compare it with that of the customers who signed up since 2023. What does the comparison say about the effect of the season?

### Exercise 4.7 ⭐⭐ — Which cells are significant? (section 4.2.6)

For the quarterly cohort of 2023Q1 (167 customers), compute the 95% confidence interval (Wilson) of the cell at age 3 (50%) and of the cell at age 8 (26%). Do the two intervals overlap? What do you deduce about reading isolated cells?

### Exercise 4.8 ⭐⭐⭐ — Does a code on the first order retain customers? (section 4.2.8)

Among the 2,000 customers who signed up since 2023, take those observable for 180 days, and compare the share who order again within 180 days depending on whether their **first order** used a promo code or not. What is the difference, with its interval? Can you say that the code makes customers come back?

### Exercise 4.9 ⭐⭐ — The big customers at risk (section 4.3.1)

On December 31, 2025, list the 10 customers of the RFM segment "At risk (big customers)" with the highest revenue, along with their recency. How many dollars of average annual revenue (over the three years) do they represent together? What would you do with them?

### Exercise 4.10 ⭐⭐⭐ — A threshold for win-back messages (section 4.3.3)

A win-back message costs \$3, and a customer who comes back brings in \$30 of margin on average. (1) By how many **percentage points** must the message raise the probability of coming back to be profitable? (2) From the table "recency on June 30 → probability of ordering again" of section 4.3.3, what is the **maximum possible gain** (1 − p) for each recency group? (3) Can you say, from these data alone, which groups to contact? What would you add in order to decide?

### Exercise 4.11 ⭐⭐ — Where is the most money lost? (section 4.4.2)

For each source, estimate the value of the abandoned carts as the average order value of that source multiplied by the number of carts that do not become an order. Rank the sources by this **lost value**. Is the ranking the same as that of the abandonment rates?

### Exercise 4.12 ⭐ — Three sentences under the table (section 4.4.4)

Compute the share of customers active in the quarter after sign-up (age 1) for each sign-up year (2023, 2024, 2025, for the cohorts observed at that age). Write the **three sentences** (the fact, the reading, the limit) that would go with this small table.

## Solutions

### Solution 4.1

We rebuild the table of the last twelve months, with two thresholds.

```python
start = O.END - pd.Timedelta(days=365)
last12 = (orders[orders["order_date"] > start].groupby("customer_id")
          .agg(n12=("order_id", "size"), rev12=("revenue", "sum")))
for threshold in (2, 3):
    r = last12[last12["n12"] >= threshold]
    print(f"at least {threshold} orders:", len(r), "customers",
          round(len(r) / len(customers) * 100, 1), "% of the 6,000 |",
          round(r["rev12"].sum() / last12["rev12"].sum() * 100, 1), "% of the 12-month revenue")
```
<!--output-->
```text
at least 2 orders: 2654 customers 44.2 % of the 6,000 | 90.9 % of the 12-month revenue
at least 3 orders: 1848 customers 30.8 % of the 6,000 | 78.6 % of the 12-month revenue
```

**Reading the result.** With "at least two orders", the group has 2,654 customers (44.2% of the 6,000) and brings in 90.9% of the twelve-month revenue; with "at least three", 1,848 customers (30.8%) and 78.6%. Lowering the threshold adds 800 customers for 12 percentage points of revenue: the threshold is a **decision** (who gets the "regular customer" treatment?), not a truth. The counts differ from those of the book (1,726 regular customers) because the newly registered customers are not taken out here.

### Solution 4.2

Means 7.5 and 81.67; standard deviations 5.12 and 25.60. After standardization, the distances to centers B and E give the assignments; we check with the code (the calculations by hand are written as in section 4.1.3).

```python
P = pd.DataFrame({"orders": [1, 3, 4, 10, 12, 15], "order_value": [50, 70, 55, 90, 120, 105]},
                 index=list("ABCDEF"))
Zp = ((P - P.mean()) / P.std(ddof=0)).values
cen = Zp[[1, 4]]
print("distances to B and to E:", np.linalg.norm(Zp[:, None, :] - cen[None], axis=2).round(2).tolist())
for it in range(3):
    lab = np.linalg.norm(Zp[:, None, :] - cen[None], axis=2).argmin(1)
    cen_new = np.array([Zp[lab == k].mean(0) for k in range(2)])
    print("iteration", it + 1, "| assignments", lab.tolist(), "| centers", cen_new.round(2).tolist())
    if np.allclose(cen, cen_new):
        break
    cen = cen_new
print("KMeans:", KMeans(2, n_init=10, random_state=0).fit(Zp).labels_.tolist())
```
<!--output-->
```text
distances to B and to E: [[0.87, 3.48], [0.0, 2.63], [0.62, 2.98], [1.57, 1.24], [2.63, 0.0], [2.71, 0.83]]
iteration 1 | assignments [0, 0, 0, 1, 1, 1] | centers [[-0.94, -0.91], [0.94, 0.91]]
iteration 2 | assignments [0, 0, 0, 1, 1, 1] | centers [[-0.94, -0.91], [0.94, 0.91]]
KMeans: [1, 1, 1, 0, 0, 0]
```

**Reading the result.** From the first iteration, the assignments are {A, B, C} and {D, E, F}; the second iteration gives the same centers again, $(-0.94, -0.91)$ and $(0.94, 0.91)$: the algorithm has **converged after one iteration**. `KMeans` finds the same groups (the numbers are swapped, which does not matter).

### Solution 4.3

```python
d = pd.DataFrame({"recency": g["recency"], "n": g["n"]})
Zs = StandardScaler().fit_transform(d)
a = KMeans(3, n_init=10, random_state=0).fit(Zs).labels_
b = KMeans(3, n_init=10, random_state=0).fit(d.values).labels_
print("agreement (adjusted Rand index):", round(adjusted_rand_score(a, b), 2))
print("standard deviations without standardization:", d.std().round(1).to_dict())
print("mean recency and number of orders by segment, without standardization:")
print(d.assign(s=b).groupby("s").mean().round(1))
```
<!--output-->
```text
agreement (adjusted Rand index): 0.35
standard deviations without standardization: {'recency': 238.1, 'n': 7.9}
mean recency and number of orders by segment, without standardization:
   recency    n
s              
0    780.8  1.6
1     57.5  9.7
2    342.7  3.6
```

**Reading the result.** The agreement is only 0.35. Without standardization, **recency dominates**: its standard deviation is 238 days against 7.9 for the number of orders; the three groups are therefore slices of recency (781, 58, and 343 days on average), and the number of orders merely follows (1.6, 9.7, 3.6).

### Solution 4.4

```python
t0 = pd.Timestamp("2025-06-30")
c0 = orders[orders["order_date"] <= t0]
g0 = O.customer_table(c0, lines[lines["order_id"].isin(c0["order_id"])], t0)
Z0 = StandardScaler().fit_transform(O.kmeans_variables(g0))
g0["seg"] = O.name_segments(g0, KMeans(4, n_init=10, random_state=0).fit(Z0).labels_)
h2 = orders[orders["order_date"] > t0]
sh = h2.groupby("customer_id").agg(n=("order_id", "size"), promo=("promo", "sum"))
j = g0[["seg"]].join(sh).dropna()
tot = j.groupby("seg")[["promo", "n"]].sum()
print((tot["promo"] / tot["n"] * 100).round(1).sort_values(ascending=False))
```
<!--output-->
```text
seg
Deal hunters         15.9
Steady buyers        14.1
Dormant (Website)    13.3
Dormant (Shop)       12.5
dtype: float64
```

**Reading the result.** June's "deal hunters" place **15.9%** of their orders in the second half of the year with a code, against 14.1% for the steady buyers, and 13.3% and 12.5% for the dormant customers: the gap is 2 to 3 percentage points, very far from the 74% (on average per customer) that had earned them their name in June. It cannot even be told apart from chance: with 62 codes out of 389 orders, the 95% interval goes from 13% to 20%. The label holds up badly: it rested on two or three orders per customer, and among thousands of small customers, a few hundred are bound to have a high share of codes by chance (one or two orders during the **sales** are enough). Reservation: the share of orders with a code also depends on the **calendar** (the sales) and on the loyalty card (reserved code), not only on the customer's taste for discounts.

### Solution 4.5

At age 0, three customers out of six order (1, 4, 6): 50%; at age 1, three (1, 2, 6): 50%; at age 2, three (2, 5, 6): 50%; at age 3, three (2, 4, 6): 50%. Customer 3 has never ordered: 1/6, or 17%.

```python
quarters = {1: [0, 1], 2: [1, 2, 3], 3: [], 4: [0, 3], 5: [2], 6: [0, 1, 2, 3]}
ret = [sum(a in v for v in quarters.values()) / len(quarters) for a in range(4)]
never = sum(len(v) == 0 for v in quarters.values()) / len(quarters)
print("retention at ages 0 to 3:", [round(x * 100) for x in ret],
      "| never ordered:", round(never * 100), "%")
```
<!--output-->
```text
retention at ages 0 to 3: [50, 50, 50, 50] | never ordered: 17 %
```

**Reading the result.** Each age has three active customers out of six, or 50%; customer 3 has never ordered (1 out of 6, or 17%). Note that retention is constant at 50% although the customers are **different** from one age to the next: the matrix gives a share, not people who stay.

### Solution 4.6

```python
old = customers[customers["signup_date"] < "2023-01-01"]["customer_id"]
oq = orders.assign(period=orders["order_date"].dt.to_period("Q"))
active_old = oq[oq["customer_id"].isin(set(old))].groupby("period")["customer_id"].nunique()
res = {"older (before 2023)": active_old / len(old)}
print((pd.DataFrame(res) * 100).round(1).T.to_string())
print("new, age ≥ 1:", (O.activity_by_period(customers, orders) * 100).round(1).values.tolist())
```
<!--output-->
```text
period               2023Q1  2023Q2  2023Q3  2023Q4  2024Q1  2024Q2  2024Q3  2024Q4  2025Q1  2025Q2  2025Q3  2025Q4
older (before 2023)    34.4    37.1    35.0    44.7    32.6    34.5    32.6    42.2    30.6    33.8    30.9    41.8
new, age ≥ 1: [39.5, 38.0, 42.7, 32.7, 34.0, 32.5, 41.8, 31.8, 34.4, 33.9, 40.7]
```

**Reading the result.** The older customers show the **same seasonality**: 42 to 45% active every fourth quarter against 31 to 37% in the other quarters, like the new ones. The period effect is therefore not specific to new customers: it is the season. Note also that the levels are higher in 2023 than in 2025 (for example 37.1% in the second quarter of 2023 against 33.8% in 2025): this is the dilution described in section 4.2.5.

### Solution 4.7

```python
sizes, rates, _ = O.cohort_matrix(customers, orders, freq="Q")
n = int(sizes.iloc[0])
for age in (3, 8):
    p = rates.iloc[0][age]
    lo, hi = O.proportion_ci(p * n, n)
    print(f"age {age}: {p * 100:.0f}%, 95% interval from {lo * 100:.0f}% to {hi * 100:.0f}%")
```
<!--output-->
```text
age 3: 50%, 95% interval from 42% to 57%
age 8: 26%, 95% interval from 20% to 34%
```

**Reading the result.** The two intervals (42 to 57% and 20 to 34%) do not overlap: the difference is probably real. But age 3 of this cohort falls in the fourth quarter of 2023 (the high season) and age 8 in the first quarter of 2025 (the low season): this is a **period** effect, not an age effect. An isolated cell is never read alone, even when it is "significant".

### Solution 4.8

```python
new = customers[customers["signup_date"] >= "2023-01-01"]
n = orders[orders["customer_id"].isin(new["customer_id"])].sort_values("order_date")
f = n.groupby("customer_id").nth(0).set_index("customer_id")
s = n.groupby("customer_id").nth(1).set_index("customer_id")
d = pd.DataFrame({"first": f["order_date"], "promo1": f["promo"], "second": s["order_date"]})
d = d.query("first <= '2025-07-04'").copy()
d["back"] = ((d["second"] - d["first"]).dt.days <= 180).fillna(False)
t = d.groupby("promo1")["back"].agg(["size", "sum", "mean"])
print(t.round(3))
p1, p0 = t.loc[True, "mean"], t.loc[False, "mean"]
se = np.sqrt(p1 * (1 - p1) / t.loc[True, "size"] + p0 * (1 - p0) / t.loc[False, "size"])
print("gap:", round((p1 - p0) * 100, 1), "points, 95% interval from",
      round((p1 - p0 - 1.96 * se) * 100, 1), "to", round((p1 - p0 + 1.96 * se) * 100, 1))
```
<!--output-->
```text
        size  sum   mean
promo1                  
False    794  484  0.610
True     332  230  0.693
gap: 8.3 points, 95% interval from 2.3 to 14.3
```

**Reading the result.** 69.3% of the new customers whose first order used a code come back within 180 days, against 61.0% of the others: a gap of 8.3 percentage points, with an interval from 2.3 to 14.3 (it excludes zero). But you cannot say that the code makes customers come back: codes are not handed out at random (sales, welcome, loyalty), and the customers who use one are not like the others: the welcome code, for example, is given only in the 30 days after sign-up, and therefore to customers in a hurry to buy. You would need an A/B test: give the code at random to half of the new customers.

### Solution 4.9

```python
s = O.rfm(g)
s["seg"] = [O.rfm_segment_name(r, f) for r, f in zip(s["R"], s["F"])]
r = g.join(s).query("seg == 'At risk (big customers)'")
r = r.sort_values("revenue", ascending=False).head(10)
print(r[["n", "revenue", "recency"]].round(0).astype(int))
print("average annual revenue of these 10 customers (over 3 years):", round(r["revenue"].sum() / 3), "dollars")
```
<!--output-->
```text
              n  revenue  recency
customer_id                      
4154         35     4162      181
12           32     3131      156
798          22     2690      164
3900         24     2519      147
2377         14     2494      418
2882         24     2484      187
1735         20     2334      156
3113         15     2254      404
1900         20     2151      161
3393         17     2067      266
average annual revenue of these 10 customers (over 3 years): 8762 dollars
```

**Reading the result.** These ten customers have placed 14 to 35 orders, for revenue of \$2,067 to \$4,162 each, and their last order is 147 to 418 days old: together, \$8,762 a year. At this level, a personal call is justified, above all to understand their silence: according to section 4.3.1, most customers in this segment come back on their own (78% in six months), so a discount would often be unnecessary. Before calling, look at each customer's **usual rhythm** (customer 2377 has been silent for 418 days, whereas customer 4154 has been silent for 181 days after 35 orders) and check their **consent** to be contacted.

### Solution 4.10

(1) The message is profitable when $\Delta p\times30-3>0$, that is, $\Delta p>3/30=10$ percentage points, **whatever** the group. (2) A message cannot gain more than $1-p$: 22 points for the recent customers, 64 points for the most silent ones. (3) No: these data say **how many** customers come back, not **how many come back because of the message**. Recent customers already come back in 78% of cases: the possible gain is small, and the threshold of 10 points is hard to reach; the silent ones have more room, but nothing guarantees that a message brings them back. You need an **A/B test** (chapter 2, section 2.2): contact a random sample in each group, compare with the customers not contacted, and measure the gain in points with its interval.

```python
rr = O.repurchase(orders, "2025-06-30")
rr["group"] = pd.cut(rr["recency"], [-1, 30, 90, 180, 365, 2000],
                     labels=["0-30 d", "31-90 d", "91-180 d", "181-365 d", "over 365 d"])
p = rr.groupby("group")["reordered"].mean()
print("break-even threshold:", 3 / 30 * 100, "points")
print(pd.DataFrame({"p_no_message_%": (p * 100).round(1),
                    "maximum_gain_points": ((1 - p) * 100).round(1)}))
```
<!--output-->
```text
break-even threshold: 10.0 points
            p_no_message_%  maximum_gain_points
group                                          
0-30 d                77.6                 22.4
31-90 d               74.3                 25.7
91-180 d              67.1                 32.9
181-365 d             53.6                 46.4
over 365 d            36.2                 63.8
```

### Solution 4.11

```python
src = O.funnel(sessions, "source")
site = orders[orders["channel"] == "Website"]
source_of = sessions.loc[sessions["ordered"] == 1].set_index("order_id")["source"]
src["avg_order"] = site.groupby(source_of.reindex(site["order_id"]).values)["revenue"].mean()
src["lost"] = (src["add_to_cart"] - src["ordered"]) * src["avg_order"]
src["abandonment"] = 1 - src["ordered"] / src["add_to_cart"]
shown = src[["add_to_cart", "avg_order", "abandonment", "lost"]].round(2)
print(shown.sort_values("lost", ascending=False))
```
<!--output-->
```text
          add_to_cart  avg_order  abandonment       lost
source                                                  
organic          5802     106.03         0.70  431126.44
direct           5885     100.74         0.58  344332.55
paid             2235      98.38         0.76  167239.45
social           1808     105.46         0.82  155971.61
email            1585      96.21         0.51   78221.42
referral          801      98.38         0.70   55288.64
```

**Reading the result.** The highest lost value is that of the **organic** source (4,066 carts not converted, \$431,126 of carts), ahead of direct and paid advertising; the highest abandonment rate is that of **social media** (82%), the lowest that of email (51%). The two rankings are not the same: volume weighs as much as the rate. A precaution: these amounts are **carts**, not missed sales (many carts would never have become orders).

### Solution 4.12

```python
sizes, rates, _ = O.cohort_matrix(customers, orders, freq="Q")
t1 = rates[1].dropna() * 100
year = pd.Series([str(c)[:4] for c in t1.index], index=t1.index)
by_year = pd.DataFrame({"cohort": t1.round(0), "year": year}).groupby("year")["cohort"]
print(by_year.agg(["size", "mean"]).round(1))
```
<!--output-->
```text
      size  mean
year            
2023     4  35.5
2024     4  35.2
2025     3  37.3
```

**Reading the result.** The three sentences could be: *For the cohorts of 2023 (4 cohorts), 2024 (4), and 2025 (3 observed), 35.5%, 35.2%, and 37.3% of customers order in the quarter after they sign up.* *The level is stable from one year to the next; the gaps are of the same order as the noise expected for cohorts of 150 to 190 customers.* *This table says nothing about later behavior or about the season: the cohorts of 2025 are observed in different calendar quarters from those of 2023 (they lack a first quarter, the low season).*


## Hints for the applications

The "Your turn" questions of the applications have no detailed solution: here is a hint for each one, with the orders of magnitude to find.

- **Application 4.1.** The loyalty card does not go along with more orders: 5.0 against 4.9 (Shop customers), 10.3 against 10.5 (split), 2.9 against 3.0 (Website). And even if it did, you could not conclude that the card **makes** customers order: it is not handed out at random. Note also that the "Split" category (10 orders) is mechanically that of the big buyers: a customer who has placed only one order cannot be split.
- **Application 4.2.** With three actions, k = 3 is suitable: silhouette 0.264 (against 0.276 for k = 4), smallest segment of 1,189 customers, agreement of 0.82 with k = 4. You lose the separation of a small group (392 customers) whose label, as we saw, is fragile. k = 5 is not as good (0.213) and agrees little with k = 4 (0.50).
- **Application 4.3.** The rules separate customers **better** than k-means: 85.4% of the regular customers order again against 36.2% of the inactive ones (49 points), compared with 83.3% and 43.5% for k-means (40 points). The rules directly use frequency and recency, which drive repurchase; k-means adds the channel and promotions, which predict almost nothing. A more sophisticated method does not predict better: it is there to **discover** profiles.
- **Application 4.4.** The monthly cohorts go from 5 to 33% at age 1 (standard deviation 7.2 points), the quarterly ones from 30 to 41% (3.6). Chance alone would give 4.9 points for a proportion of 16% on 57 customers and 3.7 points for 36% on 170: the quarterly cohorts vary as chance predicts, the monthly ones more, because their age 1 falls in very different calendar months (December versus the summer).
- **Application 4.5.** The mean (\$252 for the customers who signed up in 2023, \$240 for those of 2024) is twice the median (\$130 and \$126): 31% of registered customers bring in **nothing** in twelve months, and the top 10% bring in 40% of the total. A "typical" customer therefore brings in much less than the average (64% of customers bring in less than \$250). For a total acquisition budget, the mean is still the right basis, but in **margin**, not in revenue: about 32% of \$250, or \$80 in the first year, and bearing in mind that this amount depends on a few big customers.
- **Application 4.6.** Quintiles on the raw values give groups of 1,410, 881, 596, 1,035, and 884 customers; on the ranks, equal groups (961 or 962). Among the 257 customers at risk (7.3% of revenue), you call the biggest first (35 orders, \$4,162), but you are missing their **usual rhythm**, the reason for the silence (a failed delivery?), and their **consent** to be contacted.
- **Application 4.7.** The steady buyers have the highest lifetime value (retention of 93%, margin of \$157 per active customer, value of \$1,142) against \$198 to \$235 for the other three segments. It is **very sensitive** to retention: with 0.92 the value falls to \$1,059, with 0.95 it rises to \$1,303. The retention rates of the small segments rest on only 345 to 692 customers.
- **Application 4.8.** By device, the conversions of each source vary little, except in small cells (for example paid advertising on tablet, 4.3%, rests on 43 orders; out of eighteen cells, it is normal for one or two to stand out). In number, the organic source loses the most carts and checkouts (2,611 and 1,455); in proportion, it is social media. The two rankings differ.


---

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


The forecasts for December 2026 are \$72,118 (Shop), \$20,939 (Social), and \$96,932 (Website), a total of \$189,990, against \$190,904 for the direct forecast of the total and \$191,934 to \$201,669 for the scenarios (application 5.9). Growth by channel compared with December 2025 is -1.7% (Shop), 2.6% (Social), and 7.6% (Website): the **Website** carries the growth, and the Shop slips back slightly. To the owner: "December 2026 revenue should fall between \$190,000 and \$202,000 depending on our assumptions, above all the pricing policy, with a few percent of chance on top in either direction; the Website is the channel that grows, while the Shop stagnates or slips back a little; plan stock and teams accordingly, rather than splitting the total in proportion to last year."


---

# Chapter 6: KPI Design and Metric Frameworks — exercises and applications

> 🧭 This workbook chapter extends chapter 6: you **write** KPI sheets, you **compute** the definition traps, you **break** numbers down into trees, you **measure** the precision of a budget, and you draw **control charts**. The workbook stands alone: each of its chapters reloads its data. The data are **simulated** and the industry figures **fictional**.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch06 as O
d = O.load(os.environ["DATA"])
x = d["x"]; x24, x25 = x[x["year"] == 2024], x[x["year"] == 2025]
print("lines:", len(x), "| sessions:", len(d["sess"]), "| deliveries:", len(d["deliv"]))
```
<!--output-->
```text
lines: 83905 | sessions: 127022 | deliveries: 19420
```

## Applications

### Application 6.1 — One sheet and one calculation (section 6.1)

**Goal.** Write the sheet of an indicator, then check that three tools give the same number.

**Step 1: the sheet.** We store it in a dictionary: it is already the beginning of a KPI dictionary.

```python
sheet = {"name": "Average order value", "formula": "revenue with tax / distinct orders",
         "scope": "all channels, orders of the period", "period": "month of the order",
         "source": "order_lines, orders", "owner": "the shop's owner", "frequency": "monthly",
         "favorable_direction": "up", "counter_metric": "revenue",
         "limits": "sensitive to promotions and to the channel mix"}
print(pd.Series(sheet).to_string())
```
<!--output-->
```text
name                                              Average order value
formula                            revenue with tax / distinct orders
scope                              all channels, orders of the period
period                                             month of the order
source                                            order_lines, orders
owner                                                the shop's owner
frequency                                                     monthly
favorable_direction                                                up
counter_metric                                                revenue
limits                 sensitive to promotions and to the channel mix
```

**Step 2: three calculations.** pandas, DuckDB (SQL), and the chapter's `kpis` function.

```python
import duckdb
D = os.environ["DATA"]
pd_ = x25["amount"].sum() / x25["order_id"].nunique()
sql = duckdb.sql(f"""select sum(l.amount) / count(distinct c.order_id)
                     from read_csv_auto('{D}/order_lines.csv') l
                     join read_csv_auto('{D}/orders.csv') c using (order_id)
                     where c.order_date >= '2025-01-01'""").fetchone()[0]
print("pandas:", round(pd_, 2), "| SQL:", round(sql, 2), "| the chapter's function:",
      round(O.kpis(d, 2025)["Average order value ($)"], 2))
```
<!--output-->
```text
pandas: 102.33 | SQL: 102.33 | the chapter's function: 102.33
```

**Your turn.** Write the sheet of the **website conversion rate**: what is the denominator? Does a session that adds an item to the cart without ordering count? Compute it with pandas and with DuckDB.

### Application 6.2 — The definition traps (section 6.1)

**Goal.** See that one word covers several numbers.

**Step 1: the return rate, three definitions, by channel.**

```python
def three_rates(g):
    by_order = g.groupby("order_id")["returned"].max()
    return pd.Series({"lines (%)": g["returned"].mean() * 100, "orders (%)": by_order.mean() * 100,
                      "dollars (%)": g.loc[g["returned"], "amount"].sum() / g["amount"].sum() * 100})
print(x25.groupby("channel").apply(three_rates).round(2).to_string())
```
<!--output-->
```text
         lines (%)  orders (%)  dollars (%)
channel                                    
Shop          3.32        7.44         3.29
Social        6.93       15.01         6.46
Website       8.82       18.87         9.16
```

**Step 2: the average of averages.** Compare the simple average of the three "lines" rates with the overall rate.

```python
rc = x25.groupby("channel")["returned"].agg(["mean", "size"])
print("simple average:", round(rc["mean"].mean() * 100, 2),
      "| weighted by lines:", round((rc["mean"] * rc["size"]).sum() / rc["size"].sum() * 100, 2))
```
<!--output-->
```text
simple average: 6.36 | weighted by lines: 6.29
```

**Your turn.** Is the return rate higher on the website than in the shop **in every category**? Compute it by channel and category: is a mix effect possible?

### Application 6.3 — A tree for the margin (section 6.2)

**Goal.** Split the change in margin between two years and see the effect of a convention.

**Step 1: the factors.**

```python
def factors(g):
    n = g["order_id"].nunique(); revenue = g["amount"].sum()
    return n, revenue / 1.2 / n, g["margin_bt"].sum() / (revenue / 1.2)
(n0, h0, t0), (n1, h1, t1) = factors(x24), factors(x25)
print("2024:", n0, round(h0, 2), round(t0 * 100, 2), "| 2025:", n1, round(h1, 2), round(t1 * 100, 2))
```
<!--output-->
```text
2024: 12031 82.39 36.17 | 2025: 12946 85.27 37.96
```

**Step 2: two conventions.** Value the effects in order (orders, order value, rate) or in reverse order.

```python
order1 = ((n1 - n0) * h0 * t0, n1 * (h1 - h0) * t0, n1 * h1 * (t1 - t0))
order2 = ((n1 - n0) * h1 * t1, n0 * (h1 - h0) * t1, n0 * h0 * (t1 - t0))
print("order 1:", [round(v) for v in order1], "| sum", round(sum(order1)))
print("order 2:", [round(v) for v in order2], "| sum", round(sum(order2)))
```
<!--output-->
```text
order 1: [27270, 13517, 19662] | sum 60450
order 2: [29615, 13180, 17654] | sum 60450
```

**Your turn.** The two conventions give the **same sum** but **different shares**. Why? Which convention seems more natural to you for a non-specialist reader, and how would you write it in a note?

### Application 6.4 — Funnel and AARRR framework (section 6.2)

**Goal.** Locate the step of the journey where you lose the most, by device and by type of visitor.

```python
s = d["sess"]
for col in ["device", "new_visitor"]:
    f = s.groupby(col)[["add_to_cart", "checkout_started", "ordered"]].mean().mul(100).round(1)
    f["checkout → order (%)"] = (f["ordered"] / f["checkout_started"] * 100).round(0)
    print(f.to_string(), "\n")
```
<!--output-->
```text
         add_to_cart  checkout_started  ordered  checkout → order (%)
device                                                               
desktop         14.1               8.1      4.7                  58.0
mobile          14.3               8.2      4.8                  59.0
tablet          14.4               8.0      4.8                  60.0 

             add_to_cart  checkout_started  ordered  checkout → order (%)
new_visitor                                                              
0                   14.6               8.5      5.0                  59.0
1                   14.0               7.9      4.5                  57.0 
```

**Your turn.** Is there a device or a type of visitor to deal with first? What do you tell the owner if the gaps between groups are about the size of the noise (compare them with what chance produces on counts like these)?

### Application 6.5 — Baselines and budget (section 6.3)

**Goal.** Measure the precision of the budget by category and derive a tolerance from it.

```python
b = d["budget"]
cat = b.groupby("category")[["revenue_budget", "revenue_actual"]].sum()
cat["variance (%)"] = (cat["revenue_actual"] / cat["revenue_budget"] - 1) * 100
month_cat = b.groupby(["month", "category"])[["revenue_budget", "revenue_actual"]].sum()
gap = (month_cat["revenue_actual"] / month_cat["revenue_budget"] - 1) * 100
cat["monthly std. dev. (pts)"] = gap.groupby("category").std()
print(cat[["variance (%)", "monthly std. dev. (pts)"]].round(1).to_string())
print("suggested tolerance (2 standard deviations, all categories):", round(2 * gap.std(), 1), "%")
```
<!--output-->
```text
            variance (%)  monthly std. dev. (pts)
category                                         
Bath                 6.5                     11.2
Cookware             3.7                      7.1
Décor               -3.9                     10.5
Garden               8.4                      9.8
Home                 3.7                     12.7
Stationery           4.9                     10.8
suggested tolerance (2 standard deviations, all categories): 21.3 %
```

**Your turn.** How many times, out of 72 cells (12 months × 6 categories), would an alert "variance from budget above 5%" go off for one category and one month? Which tolerance would you choose for an alert that goes off about one time in twenty?

### Application 6.6 — Control charts and dashboard (section 6.3)

**Goal.** Apply the control chart to another indicator and sum up the status of the weekly indicators.

```python
th = O.weekly_thresholds(d)
print(pd.DataFrame(th).T[["p", "orange", "red", "n"]].round(1).to_string())
```
<!--output-->
```text
                        p  orange   red       n
Return rate (lines)   6.3     8.3   9.3   568.2
On-time deliveries   78.2    71.1  67.5   134.0
Website conversion    4.8     3.9   3.5  2396.6
Stockouts             7.2    11.6  13.8   139.2
```

Status of the **last complete week** for each indicator (z computed with the week's count):

```python
def last_status(w, p, direction, k=(2, 3)):
    row = w.iloc[-1]; z = (row["mean"] - p) / np.sqrt(p * (1 - p) / row["size"]) * direction
    color = "green" if z > -k[0] else ("orange" if z > -k[1] else "red")
    return round(float(row["mean"]) * 100, 1), round(float(z), 1), color
deliv = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"].assign(ok=lambda t: 1 - t["late"])
wl = O.weekly(deliv, "order_date", "ok"); wl = wl[wl["size"] >= 100]
print("on-time deliveries, last week kept:", wl.index[-1].date(),
      last_status(wl, th["On-time deliveries"]["p"] / 100, 1))
```
<!--output-->
```text
on-time deliveries, last week kept: 2025-12-22 (44.7, -13.2, 'red')
```

**Your turn.** Do the same for **website conversion** and **stockouts** (they are in `th`). Which week ranks worst on each of them?

## Exercises

### Exercise 6.1 ⭐ — Which number should you keep? (section 6.1.1)

For each of the following numbers, say whether it is a **steering** indicator, an **outcome** indicator, a **context** number, or a number **to remove**, and justify in one sentence: (a) the number of website page views; (b) the month's revenue; (c) the week's on-time delivery rate; (d) the number of customers signed up for the newsletter; (e) the quarter's gross margin; (f) the week's average shipping time.

### Exercise 6.2 ⭐ — A sheet for the stockout rate (section 6.1.2)

Write the sheet of the **stockout rate** (name, decision tied to it, formula, scope, period, source, owner, frequency, favorable direction, limit). The table `daily_stock.csv` follows 20 products: what is the natural **denominator**? Compute the rate for 2025 with your definition.

### Exercise 6.3 ⭐ — The average of averages (section 6.1.5)

Two channels: the first has 200 orders and 5% of returns, the second 800 orders and 1% of returns. (a) What is the simple average of the two rates? (b) What is the overall rate? (c) Find it again with `numpy.average` and weights.

### Exercise 6.4 ⭐⭐ — Targeting an indicator without breaking it (section 6.1.6)

The owner wants "90% of deliveries on time". A carrier suggests extending the **promised delivery time** from 6 to 8 days. With the order and delivery dates in `deliveries.csv` (2025), compute the on-time delivery rate for promised times of 6, 7, 8, 9, and 10 days. What is the 90% objective worth in these conditions? Which counter-metric do you suggest?

### Exercise 6.5 ⭐⭐ — The "active customer" (section 6.1.5)

For the 6,000 customers, compute the share of "active customers" under three definitions: at least one order in the 12 months of 2025, at least one order in the last 6 months of 2025, at least two orders during the year. What do you conclude about the need for a single definition?

### Exercise 6.6 ⭐⭐ — Breaking down the average order value (section 6.2.2)

The average order value is the product of the average number of **lines per order** and the **average amount of a line**. Check the equality for 2024 and 2025, then split the rise in the average order value between these two factors.

### Exercise 6.7 ⭐⭐ — Price, volume, and mix by category (section 6.2.3)

For each category, compute the change in revenue between 2024 and 2025 and separate a **quantity effect** from an **average price effect** (average price = revenue ÷ quantities). Which category raised its average prices the most? What part of that rise comes from a change of **mix** within the category, rather than from an increase in catalog prices (which is 3% on January 1, 2025 for every product)?

### Exercise 6.8 ⭐⭐⭐ — An OKR on stockouts (sections 6.2.4 and 6.3.1)

Write one objective and two key results to reduce stockouts. With `daily_stock.csv`, compute the stockout rate by product: how many products account for half of the stockout days? If the five worst products had the median rate of the others, what would the overall rate be? Can this target be reached with that lever alone?

### Exercise 6.9 ⭐ — Reading a benchmark (section 6.3.2)

Starting from `O.industry_position(d)`, list the indicators that are "better", "within the norm", and "worse". For two of them, give one reason why the comparison could be **misleading** (definition, scope, season).

### Exercise 6.10 ⭐⭐ — The precision of the budget by channel (section 6.3.3)

Compute the monthly variance from budget by channel (Shop, Website, Social) and its standard deviation. Which channel is the hardest to forecast? Which monthly tolerance do you suggest for each channel?

### Exercise 6.11 ⭐⭐ — The noise in a stockout rate (section 6.3.4)

For a weekly stockout rate of 7.2% on 140 product-days, what is the standard deviation of the noise? Simulate 100,000 weeks at a constant rate: what share is off by more than 2 points? Compare with the observed standard deviation of the weekly rates of 2025.

### Exercise 6.12 ⭐⭐⭐ — A control chart for conversion (section 6.3.5)

Draw (or compute) the control chart of the website's **weekly conversion** in 2025, with limits at ±3 standard deviations based on the first 40 weeks. How many weeks fall outside the limits? If some do, suggest an explanation to check (season, traffic source) and say whether the signal would be **actionable**.

## Solutions

### Solution 6.1

(a) **To remove**, or to relegate to context: no decision depends on a number of page views alone. (b) **Outcome**: to be followed every month; it arrives late. (c) **Steering**: a drop triggers a call to the carrier. (d) **To remove**, or **to replace** with active customers: a cumulative number of sign-ups almost never goes down and says nothing about their activity. (e) **Outcome**. (f) **Steering**: a shipping time that lengthens announces late deliveries.

### Solution 6.2

```python
st = d["stock"]
print("product-days:", len(st), "| stockout days:", int(st["stockout"].sum()), "| rate:",
      round(st["stockout"].mean() * 100, 2), "%")
```
<!--output-->
```text
product-days: 7300 | stockout days: 537 | rate: 7.36 %
```

The sheet: **name**: stockout rate; **decision**: order earlier, change supplier; **formula**: product-days when demand exceeds stock ÷ product-days; **scope**: 20 main products; **period**: week; **source**: `daily_stock`; **owner**: purchasing manager; **frequency**: weekly; **favorable direction**: down; **limit**: it does not measure **lost demand** (the quantity missing), nor the products outside the main 20. The natural denominator is the number of **product-days** (20 × 365 = 7,300).

### Solution 6.3

```python
print("simple average:", (5 + 1) / 2, "% | overall rate:", round((200 * 0.05 + 800 * 0.01) / 1000 * 100, 2),
      "% | numpy:", round(float(np.average([5, 1], weights=[200, 800])), 2))
```
<!--output-->
```text
simple average: 3.0 % | overall rate: 1.8 % | numpy: 1.8
```

The simple average (3%) **overestimates** the overall rate (1.8%): the channel that counts most has the lowest rate. Weight by the denominators.

### Solution 6.4

```python
l = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"].copy()
duration = (pd.to_datetime(l["delivery_date"]) - pd.to_datetime(l["order_date"])).dt.days
print({j: round(float((duration <= j).mean()) * 100, 1) for j in (6, 7, 8, 9, 10)})
```
<!--output-->
```text
{6: 73.5, 7: 89.1, 8: 96.3, 9: 98.9, 10: 99.7}
```

With 6 days promised, 73.5% of parcels arrive on time; with 7 days, 89.1%; with 8 days, 96.3%. The 90% objective is therefore "met" as soon as you promise **eight days** (seven days fall one point short), without a single parcel arriving any earlier. The rate climbs mechanically with the promised time: a longer promise "wins" the indicator **while nothing changes for the customer**, who waits just as long. This is Goodhart's law. A good counter-metric: the **actual average delivery time**, or the rate of "late delivery" returns.

### Solution 6.5

```python
c = d["orders"]; c25 = c[c["order_date"] >= "2025-01-01"]
active12 = c25["customer_id"].nunique()
active6 = c25[c25["order_date"] >= "2025-07-01"]["customer_id"].nunique()
two = int((c25.groupby("customer_id").size() >= 2).sum())
print("12 months:", active12, round(active12 / 6000 * 100, 1), "% | 6 months:", active6,
      round(active6 / 6000 * 100, 1), "% | at least two orders:", two, round(two / 6000 * 100, 1), "%")
```
<!--output-->
```text
12 months: 3875 64.6 % | 6 months: 3156 52.6 % | at least two orders: 2654 44.2 %
```

Three definitions, three very different numbers (64.6%, 52.6%, and 44.2%): the definition must be **written once** in the glossary and used everywhere.

### Solution 6.6

```python
def lpo(g):
    n = g["order_id"].nunique(); return len(g) / n, g["amount"].sum() / len(g), g["amount"].sum() / n
(l0, m0, p0), (l1, m1, p1) = lpo(x24), lpo(x25)
print("2024:", round(l0, 3), "x", round(m0, 2), "=", round(l0 * m0, 2), "| 2025:", round(l1, 3), "x",
      round(m1, 2), "=", round(l1 * m1, 2))
print("rise in order value: $", round(p1 - p0, 2), "= lines", round((l1 - l0) * m0, 2),
      "+ amount per line", round(l1 * (m1 - m0), 2))
```
<!--output-->
```text
2024: 2.3 x 42.98 = 98.87 | 2025: 2.304 x 44.41 = 102.33
rise in order value: $ 3.46 = lines 0.16 + amount per line 3.3
```

The two factors are 2.300 lines per order and \$42.98 per line in 2024, 2.304 and \$44.41 in 2025: their product gives back \$98.87 and \$102.33. Of the \$3.46 rise in the average order value, **only \$0.16** comes from a larger number of lines per order; **\$3.30 comes from the amount per line**. Customers are not buying more items (the quantity per line stays at 1.20), they are buying more expensive ones (catalog prices up 3% on January 1, 2025, and mix).

### Solution 6.7

```python
a = x24.groupby("category").agg(rev0=("amount", "sum"), q0=("quantity", "sum"))
b = x25.groupby("category").agg(rev1=("amount", "sum"), q1=("quantity", "sum"))
t = a.join(b); t["p0"], t["p1"] = t["rev0"] / t["q0"], t["rev1"] / t["q1"]
t["quantity effect"] = (t["q1"] - t["q0"]) * t["p0"]
t["average price effect"] = t["q1"] * (t["p1"] - t["p0"])
t["average price rise (%)"] = (t["p1"] / t["p0"] - 1) * 100
print(t[["quantity effect", "average price effect", "average price rise (%)"]].round(1).to_string())
```
<!--output-->
```text
            quantity effect  average price effect  average price rise (%)
category                                                                 
Bath                 6668.7                3524.8                     3.1
Cookware             9130.7                6996.7                     3.1
Décor               17268.1                6400.9                     2.5
Garden              30096.1               14148.6                     4.2
Home                27192.3                8822.2                     3.0
Stationery           3417.8                1635.8                     3.0
```

**Garden** has the largest rise in average price (+4.2%): since catalog prices went up by 3%, about **1.2 points** come from the **mix** (more expensive products within the category) or from smaller discounts. Conversely, **Décor** (+2.5%) is below the 3% of the catalog: its mix shifted toward cheaper products, or its discounts grew. The other categories (between +3.0% and +3.1%) follow the catalog: their rise is mostly a **price** effect.

### Solution 6.8

```python
st = d["stock"]; r = st.groupby("product_id")["stockout"].sum().sort_values(ascending=False)
half = int((r.cumsum() / r.sum() < 0.5).sum() + 1)
worst = r.index[:5]
med = st[~st["product_id"].isin(worst)].groupby("product_id")["stockout"].mean().median()
others = st[~st["product_id"].isin(worst)]["stockout"].sum()
new = (others + med * st["product_id"].isin(worst).sum()) / len(st)
print("products accounting for half of the stockouts:", half, "| current rate:",
      round(st["stockout"].mean() * 100, 2), "% | with the 5 worst at the median:", round(new * 100, 2), "%")
```
<!--output-->
```text
products accounting for half of the stockouts: 9 | current rate: 7.36 % | with the 5 worst at the median: 6.86 %
```

An example of an OKR: **objective** "Never run out of our flagship products again"; **KR1** stockout rate from 7.4% to 4% (the industry median); **KR2** no product with a stockout rate above 10%. Nine products out of twenty account for half of the stockout days, but bringing the five worst back to the median of the others only takes the overall rate from **7.4% to 6.9%**: this lever **is not enough** to reach 4%. You need a second one: supplier lead times, the reorder point (chapter 11).

### Solution 6.9

```python
pos = O.industry_position(d)
for name, g in pos.groupby("position", sort=False):
    print(f"{name}:\n  " + "\n  ".join(g["indicator"]))
```
<!--output-->
```text
within the norm:
  Gross margin rate (before tax, %)
  Return rate (lines, %)
  Average order value ($)
  Website share of revenue (%)
  Inventory turnover (per year)
better:
  Website conversion rate (%)
  Customers active over 12 months (%)
worse:
  Stockout rate (%)
  On-time deliveries (%)
  Customer acquisition cost ($)
to be interpreted:
  Staff costs / revenue before tax (%)
```

Some reasons for caution: **conversion** depends on the definition of a session and on the quality of the traffic; the **acquisition cost** depends on what you count as spend and on what a "new" customer is; the **website's** share of revenue depends on the activity of the other channels. What is more, the industry values are **made up**.

### Solution 6.10

```python
bc = d["budget"].groupby(["month", "channel"])[["revenue_budget", "revenue_actual"]].sum()
ec = ((bc["revenue_actual"] / bc["revenue_budget"] - 1) * 100).groupby("channel")
print(pd.DataFrame({"mean (%)": ec.mean(), "std. dev. (pts)": ec.std(),
                    "tolerance, 2 std. dev. (%)": 2 * ec.std()}).round(1).to_string())
```
<!--output-->
```text
         mean (%)  std. dev. (pts)  tolerance, 2 std. dev. (%)
channel                                                       
Shop         -6.2              8.9                        17.9
Social        4.3             19.3                        38.6
Website      16.0             12.8                        25.6
```

The **Social** channel is the hardest to forecast (a standard deviation of 19.3 points, hence a tolerance of ±39%), ahead of Website (12.8 points, ±26%) and Shop (8.9 points, ±18%). Notice the **means** too: on average, actual revenue **exceeds the budget by 16% on the website** and **falls 6% short of it in the shop**; in other words, the budget did not anticipate the shift of sales toward the website. A symmetric tolerance around a biased budget produces false alerts on one side and hides real ones on the other: first, **correct the bias**.

### Solution 6.11

```python
rng = np.random.default_rng(11); n, p = 140, 0.072
sim = (rng.binomial(n, p, 100000) / n - p) * 100
print("standard deviation of the noise:", round(float(np.sqrt(p * (1 - p) / n) * 100), 2),
      "pts | share off by more than 2 points:", round((abs(sim) > 2).mean() * 100, 1), "%")
sw = O.weekly(d["stock"].assign(date=d["stock"]["date"]), "date", "stockout"); sw = sw[sw["size"] >= 100]
print("observed standard deviation:", round(sw["mean"].std() * 100, 2), "pts over", len(sw), "weeks")
```
<!--output-->
```text
standard deviation of the noise: 2.18 pts | share off by more than 2 points: 41.2 %
observed standard deviation: 7.18 pts over 52 weeks
```

The noise of a week of 140 product-days is 2.2 points: **a light set at ±2 points would come on about two weeks in five (41%)** with no cause at all. The **observed** standard deviation of the weekly rates of 2025 is **7.2 points**, more than three times that of the noise: stockouts are therefore not stable, they rise sharply at the end of the year; here, the observed variability goes far beyond chance, and there is a **signal** to investigate. (One qualification: a stockout often lasts several days, so the product-days are not independent and the true noise is above 2.2 points; before November, the observed standard deviation is already 4.2 points.)

### Solution 6.12

```python
cw = O.weekly(d["sess"], "date", "ordered"); cw = cw[cw["size"] >= 500]
base = cw.iloc[:40]; pb = base["sum"].sum() / base["size"].sum()
lo, hi = O.p_limits(pb, cw["size"])
out = cw[(cw["mean"] < lo) | (cw["mean"] > hi)]
print("center:", round(pb * 100, 2), "% | weeks:", len(cw), "| outside the limits:", len(out))
print([str(i.date()) for i in out.index])
```
<!--output-->
```text
center: 4.49 % | weeks: 53 | outside the limits: 6
['2025-09-29', '2025-11-24', '2025-12-01', '2025-12-08', '2025-12-15', '2025-12-22']
```

The center is at 4.5%; **6 weeks out of 53** leave the limits: the week of September 29 and the **last five full weeks of the year** (November 24 to December 22). All of them leave **at the top**. The first is isolated and belongs to the base period: look for a cause, without concluding. At the end of the year, conversion rises **in every traffic source**, while the weight of each source barely moves: this is not a mix effect. The most plausible explanation is a **seasonal effect** (gifts, Black Friday), but a single year is not enough to prove it. A control chart on a seasonal indicator must be **computed by season**, or on the comparison with last year; a signal is actionable only once it has been **cross-checked** (by traffic source, by promotion period) before any decision.


## Hints for the applications

Here are some hints for the "Your turn" parts of the applications.

**Application 6.1 (conversion).** The denominator is the number of **sessions**; a session that adds an item without ordering counts in the denominator, not in the numerator.

```python
sess = d["sess"]
q = f"select 100.0 * sum(ordered) / count(*) from read_csv_auto('{D}/web_sessions.csv')"
sql = duckdb.sql(q).fetchone()[0]
print("pandas:", round(sess["ordered"].mean() * 100, 3), "% | SQL:", round(sql, 3), "%")
```
<!--output-->
```text
pandas: 4.785 % | SQL: 4.785 %
```

**Application 6.2 (returns by channel and category).** We are looking for a mix effect: if the website sells more from high-return categories, its overall rate is pulled up.

```python
t = x25.groupby(["category", "channel"])["returned"].mean().unstack().mul(100).round(1)
t["Website - Shop (pts)"] = (t["Website"] - t["Shop"]).round(1)
print(t.to_string())
```
<!--output-->
```text
channel     Shop  Social  Website  Website - Shop (pts)
category                                               
Bath         3.4     9.1      8.2                   4.8
Cookware     3.7     5.4      8.6                   4.9
Décor        3.4     6.7      8.8                   5.4
Garden       3.2     5.9     10.0                   6.8
Home         3.2     7.4      8.9                   5.7
Stationery   3.0     7.8      8.3                   5.3
```

The website is above the shop **in every category**: the overall gap therefore does not come from a mix effect but from something specific to the channel (probably because you cannot handle a product before ordering it online).

**Application 6.3 (conventions).** The two orders give the same sum because the breakdown is **exhaustive** (each convention splits the total change exactly), but the "cross term" (the simultaneous effect of volume and price) is attributed differently: to volume or to price, depending on the order. The most readable convention: value the **volume at the starting price**, then the price at the final volume, and say so in one sentence in the note.

**Application 6.4 (device and type of visitor).** Compare the gap in conversion with its standard error, $\sqrt{p_1(1-p_1)/n_1+p_2(1-p_2)/n_2}$.

```python
for col, a, b in [("device", "mobile", "desktop"), ("new_visitor", 0, 1)]:
    g = sess.groupby(col)["ordered"].agg(["mean", "size"])
    gap_ = g.loc[a, "mean"] - g.loc[b, "mean"]
    se = np.sqrt((g["mean"] * (1 - g["mean"]) / g["size"]).loc[[a, b]].sum())
    print(col, "| gap:", round(gap_ * 100, 2), "pt | standard error:", round(se * 100, 2), "pt")
```
<!--output-->
```text
device | gap: 0.09 pt | standard error: 0.13 pt
new_visitor | gap: 0.49 pt | standard error: 0.12 pt
```

Between mobile and desktop, the gap is smaller than its standard error: it is noise, and no device comes first. Between returning and new visitors, it is about four standard errors: it is real, but small (half a point). The gaps between **sources** (from 2.2% to 8.7%, section 6.2.4) are much larger: that is where to start.

**Application 6.5 (alerts at 5%).**

```python
mc = d["budget"].groupby(["month", "category"])[["revenue_budget", "revenue_actual"]].sum()
e = (mc["revenue_actual"] / mc["revenue_budget"] - 1) * 100
print("cells outside ±5%:", int((e.abs() > 5).sum()), "of", len(e),
      "| 95th percentile of the absolute variance:", round(float(e.abs().quantile(0.95)), 1), "%")
```
<!--output-->
```text
cells outside ±5%: 46 of 72 | 95th percentile of the absolute variance: 20.1 %
```

An alert at ±5% goes off on **46 cells out of 72 (64%)**: in other words, all the time. For it to go off only **one time in twenty**, you need a tolerance around the 95th percentile of the absolute variances, that is, **20.1%**: at this level of detail (month × category), the budget is not an instrument for fine steering.

**Application 6.6 (conversion and stockouts).**

```python
st = d["stock"]; wr = O.weekly(st, "date", "stockout"); wr = wr[wr["size"] >= 100]
wc = O.weekly(d["sess"], "date", "ordered"); wc = wc[wc["size"] >= 500]
for name, w, direction in [("stockouts", wr, -1), ("conversion", wc, 1)]:
    for base, w0 in [("whole year", w), ("before November", w[w.index < "2025-11-01"])]:
        p = w0["sum"].sum() / w0["size"].sum()
        z = (w["mean"] - p) / np.sqrt(p * (1 - p) / w["size"]) * direction
        print(name, f"| center, {base}:", round(p * 100, 1), "% | worst week:", w.index[z.argmin()].date(),
              "| z =", round(float(z.min()), 1), "| red (z < -3):", int((z < -3).sum()), "of", len(w))
```
<!--output-->
```text
stockouts | center, whole year: 7.2 % | worst week: 2025-12-22 | z = -12.7 | red (z < -3): 6 of 52
stockouts | center, before November: 5.1 % | worst week: 2025-12-22 | z = -16.2 | red (z < -3): 12 of 52
conversion | center, whole year: 4.8 % | worst week: 2025-08-25 | z = -3.4 | red (z < -3): 2 of 53
conversion | center, before November: 4.6 % | worst week: 2025-08-25 | z = -2.9 | red (z < -3): 0 of 53
```

Computing the center value **over the whole year** is a **mistake of method** (6.3.5) when the indicator changes level at the end of the year: the limits are shifted. With only the weeks before November, conversion has **no red week left**: its two alerts came from a center pulled up by the end of the year. Stockouts, on the other hand, have **twelve** instead of six, five of them before November: because a stockout lasts several days, the formula underestimates the noise and the chart raises too many alerts.


---

# Chapter 7: ➕ Variance and Root-Cause Analysis — exercises and applications

> 🧭 This workbook chapter extends chapter 7 of the book (a supplementary chapter). The **applications** are small guided studies on the budget and the actual figures of 2025; the **exercises** are numbered, with their level (⭐ basic, ⭐⭐ intermediate, ⭐⭐⭐ trickier); the **solutions** are at the end. All the code is run: try before you look.

A first cell loads the libraries and the files; the others reuse the names defined there.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch07 as O

D = os.environ["DATA"]
read = lambda name, **kw: pd.read_csv(os.path.join(D, name), **kw)
bud = read("budget_actual_2025.csv")
orders = read("orders.csv", parse_dates=["order_date"])
lines, prod = read("order_lines.csv"), read("products.csv")
days = read("daily_activity.csv", parse_dates=["date"])
orders["year"] = orders["order_date"].dt.year
SALES_TAX = 0.20
print(len(bud), "budget lines |", len(orders), "orders |", len(lines), "order lines")
```
<!--output-->
```text
216 budget lines | 36395 orders | 83905 order lines
```

## Applications

### Application 7.1 — Reading a variance and setting a threshold (section 7.1)

**Goal.** Build the variance table by category and decide which variances to explain.

**Step 1: the table by category.**

```python
cat = bud.groupby("category")[["revenue_budget", "revenue_actual", "margin_budget",
                               "margin_actual"]].sum()
cat["revenue var."] = cat["revenue_actual"] - cat["revenue_budget"]
cat["revenue var. %"] = (cat["revenue var."] / cat["revenue_budget"] * 100).round(1)
cat["margin var. %"] = ((cat["margin_actual"] / cat["margin_budget"] - 1) * 100).round(1)
print(cat[["revenue var.", "revenue var. %", "margin var. %"]].round(1).to_string())
```
<!--output-->
```text
            revenue var.  revenue var. %  margin var. %
category                                               
Bath              7157.5             6.5           12.1
Cookware          8267.8             3.7            9.1
Décor           -10410.1            -3.9           -0.3
Garden           27469.2             8.4           15.0
Home             10912.2             3.7            8.0
Stationery        2667.0             4.9           10.8
```

**Step 2: a threshold.** Which categories exceed a 5% revenue variance?

```python
print("categories with a variance above 5%:", list(cat[cat["revenue var. %"].abs() > 5].index))
print("category behind budget:", list(cat[cat["revenue var."] < 0].index))
```
<!--output-->
```text
categories with a variance above 5%: ['Bath', 'Garden']
category behind budget: ['Décor']
```

**Your turn.** Redo the table by **channel** and by **month** (the month furthest ahead, the month furthest behind) and comment on it.

### Application 7.2 — The breakdown by hand (section 7.2)

**Goal.** Redo the price-volume-mix calculation on two products, then compare it with the function.

**Step 1.** Budget: product X, 80 units at \$10; product Y, 20 units at \$40. Actual: X, 70 units at \$10; Y, 40 units at \$42.

```python
x = pd.DataFrame({"p": ["X", "Y"], "quantity_budget": [80, 20], "quantity_actual": [70, 40],
                  "revenue_budget": [800, 800], "revenue_actual": [700, 1680]})
r = O.pvm_revenue(x, ["p"])
print({k: round(v, 2) for k, v in r.items()})
```
<!--output-->
```text
{'volume': 160.0, 'mix': 540.0, 'price': 80.0, 'total': 780.0, 'variance': 780.0}
```

**Step 2: the calculation by hand.** Average budget price: $1{,}600/100=16$ dollars; volume: $(110-100)\times16=160$; mix: $(70-110\times0.8)\times10+(40-110\times0.2)\times40=-180+720=540$; price: $40\times2=80$; total $160+540+80=780=2{,}380-1{,}600$.

```python
volume = (110 - 100) * 16
mix = (70 - 110 * 0.8) * 10 + (40 - 110 * 0.2) * 40
price = 40 * (42 - 40)
print("volume", volume, "| mix", mix, "| price", price, "| total", volume + mix + price)
```
<!--output-->
```text
volume 160 | mix 540.0 | price 80 | total 780.0
```

**Your turn.** What happens if you reverse the order of the calculation (valuing volume at the **actual** price)? Does the total change?

### Application 7.3 — Breaking down the margin by channel (section 7.2)

**Goal.** Apply the margin breakdown to each channel and compare.

**Step 1.** The breakdown, channel by channel.

```python
rows = {channel: O.pvm_margin(d, ["category"]) for channel, d in bud.groupby("channel")}
print(pd.DataFrame(rows).T.round(0).to_string())
```
<!--output-->
```text
          volume    mix  unit_margin    total  variance
Shop    -12514.0  494.0       7936.0  -4084.0   -4084.0
Social    1547.0  232.0       3127.0   4906.0    4906.0
Website  23025.0 -780.0       9995.0  32239.0   32239.0
```

**Step 2.** Is the sum of each channel's three effects equal to its margin variance?

```python
t = pd.DataFrame(rows).T
print("sum of the effects = variance, for each channel:",
      bool(np.allclose(t["volume"] + t["mix"] + t["unit_margin"], t["variance"])))
```
<!--output-->
```text
sum of the effects = variance, for each channel: True
```

**Your turn.** Which channel owes the most of its margin variance to volume? To the unit margin?

### Application 7.4 — The price and the cost behind the unit margin (section 7.2)

**Goal.** For each channel, separate the price effect from the cost effect inside the "unit margin" effect.

```python
res = {}
for channel, d in bud.groupby("channel"):
    rv, mg = O.pvm_revenue(d, ["category"]), O.pvm_margin(d, ["category"])
    price = rv["price"] / (1 + SALES_TAX)
    res[channel] = {"unit margin": mg["unit_margin"], "of which price (before tax)": price,
                    "of which cost": mg["unit_margin"] - price}
print(pd.DataFrame(res).T.round(0).to_string())
```
<!--output-->
```text
         unit margin  of which price (before tax)  of which cost
Shop          7936.0                        541.0         7396.0
Social        3127.0                       1238.0         1888.0
Website       9995.0                       2004.0         7991.0
```

**Your turn.** In which channel is the "cost" effect the largest relative to the units sold?

### Application 7.5 — Testing a hypothesis (section 7.3)

**Goal.** Test "the Website has taken customers from the Shop" by a method other than the share of orders: compare the **average number of Shop orders per customer** in 2024 and in 2025, for the customers active in both years.

**Step 1: the two averages.**

```python
x = orders[orders["year"].isin([2024, 2025])]
both = x.groupby("customer_id")["year"].nunique()
ids = both[both == 2].index
shop = x[x["customer_id"].isin(ids) & (x["channel"] == "Shop")]
nb = shop.groupby(["customer_id", "year"]).size().unstack(fill_value=0).reindex(ids, fill_value=0)
print("Shop orders per customer: 2024", round(nb[2024].mean(), 2), "| 2025", round(nb[2025].mean(), 2),
      "| customers:", len(ids))
```
<!--output-->
```text
Shop orders per customer: 2024 1.81 | 2025 1.62 | customers: 2828
```

**Step 2: a test.** Is the difference between the averages convincing? We compute an interval by resampling.

```python
diff = nb[2025] - nb[2024]
seeds = np.random.default_rng(1).integers(0, 10**6, 400)
boot = np.array([diff.sample(len(diff), replace=True, random_state=int(s)).mean() for s in seeds])
print("average change:", round(diff.mean(), 3), "| 95% CI:",
      np.round(np.percentile(boot, [2.5, 97.5]), 3))
```
<!--output-->
```text
average change: -0.191 | 95% CI: [-0.256 -0.127]
```

**Your turn.** What honest conclusion do you draw (rejected, likely, established, unproven)? What more would it take to establish a cause?

### Application 7.6 — Writing the table of hypotheses (section 7.3)

**Goal.** Write the conclusion of a variance analysis: a table of hypotheses with their status, built from computed results.

```python
q_budget = bud["quantity_budget"].sum()
budget_cost = (bud["revenue_budget"].sum() / q_budget / (1 + SALES_TAX)
               - bud["margin_budget"].sum() / q_budget)
ln = lines.merge(orders[["order_id", "year"]],
                 on="order_id").merge(prod[["product_id", "purchase_cost"]], on="product_id")
cu = ln.assign(c=ln["quantity"] * ln["purchase_cost"]).groupby("year").agg(c=("c", "sum"),
                                                                           q=("quantity", "sum"))
cu["u"] = cu["c"] / cu["q"]
days["year"] = days["date"].dt.year
rain = days[days["rain_mm"] > 1].groupby("year").size()
tab = pd.DataFrame([
    ["Rain held the Shop back", f"rainy days: {rain[2024]} (2024) then {rain[2025]} (2025)",
     "rejected" if rain[2025] < rain[2024] else "to be examined"],
    ["The budget expected too high a purchase cost",
     f"assumed ${budget_cost:.2f}, actual ${cu.loc[2025, 'u']:.2f}",
     "established" if budget_cost > cu.loc[2025, "u"] * 1.02 else "to be examined"],
], columns=["hypothesis", "result", "status"])
print(tab.to_string(index=False))
```
<!--output-->
```text
                                  hypothesis                                result      status
                     Rain held the Shop back rainy days: 111 (2024) then 92 (2025)    rejected
The budget expected too high a purchase cost         assumed $19.58, actual $19.13 established
```

**Your turn.** Add a line for "the January price increase", based on the ratio of list prices from one year to the next.

## Exercises

**Exercise 7.1 ⭐ (section 7.1).** A channel's revenue budget is \$80,000 and the actual is \$72,000. Compute the absolute variance and the relative variance, and say whether it is favorable. Same question for **costs** budgeted at \$30,000 with an actual of \$33,000.

**Exercise 7.2 ⭐⭐ (section 7.1).** Three budget lines have variances of +\$9,000, −\$8,500, and −\$400. The total is +\$100. What do you conclude about reading a total variance? What complementary measure do you suggest (for example, the sum of the absolute variances)?

**Exercise 7.3 ⭐⭐ (section 7.1).** In our data, count the monthly lines (out of 216) whose relative variance exceeds 15% and whose absolute variance exceeds \$1,500. Compare with a threshold of 10% and \$800: what do you conclude about the choice of threshold?

**Exercise 7.4 ⭐ (section 7.2).** Budget: A, 50 units at \$20; B, 50 units at \$40. Actual: A, 60 units at \$20; B, 40 units at \$40. Compute the three effects by hand, then check with `O.pvm_revenue`. What does the fact that prices do not move reveal?

**Exercise 7.5 ⭐⭐ (section 7.2).** Same budget as in exercise 7.4; actual: A, 50 units at \$22; B, 50 units at \$40. What is the price effect? Is there a volume or a mix effect?

**Exercise 7.6 ⭐⭐ (section 7.2).** Prove that the sum volume + mix + price equals the total variance, whatever the number of products (use the book's formula and the relation $\sum_i s_{b,i}P_{b,i}=P_b^{\text{avg}}$).

**Exercise 7.7 ⭐⭐⭐ (section 7.2).** Break down the revenue variance of the **Garden category** alone, with the channels as lines. Which effect dominates? What do you learn by comparing it with the breakdown of the Décor category?

**Exercise 7.8 ⭐⭐ (section 7.3).** Write a refutable hypothesis for each of the following causes of the Shop's variance: (a) the weather; (b) stockouts; (c) a shift to the Website. For each one, give the test and the result that would refute it.

**Exercise 7.9 ⭐⭐ (section 7.3).** Carry out the "five whys" on the company's **favorable** margin variance (+8.6%), relying on the figures of sections 7.2 and 7.3.

**Exercise 7.10 ⭐⭐⭐ (section 7.3).** A colleague claims: "the Website made the Shop lose sales because online advertising increased". What are the reasoning risks in this sentence? What data would you ask for to test it?

## Solutions

**Solution 7.1.** Absolute variance $72{,}000-80{,}000=-8{,}000$ dollars, relative variance $-10\%$: **unfavorable** for revenue. Costs: $+3{,}000$ dollars, or $+10\%$: **unfavorable** too (costs above budget). The two variances have opposite signs, and yet both are unfavorable: the sign alone is not enough, you need to know what is being measured.

```python
print("revenue:", 72000 - 80000, round((72000 / 80000 - 1) * 100, 1), "% | costs:",
      33000 - 30000, round((33000 / 30000 - 1) * 100, 1), "%")
```
<!--output-->
```text
revenue: -8000 -10.0 % | costs: 3000 10.0 %
```

**Solution 7.2.** The total of +\$100 hides two large variances that almost cancel out. The complementary measure: the sum of the **absolute variances** ($9{,}000+8{,}500+400=17{,}900$ dollars), which gives the size of the variances regardless of sign. A total variance close to zero does not prove that the budget was good: it may be two large variances of opposite signs.

```python
e = np.array([9000, -8500, -400])
print("total:", e.sum(), "| sum of the absolute variances:", np.abs(e).sum())
```
<!--output-->
```text
total: 100 | sum of the absolute variances: 17900
```

**Solution 7.3.** We count the lines that exceed both limits at once.

```python
bud["e"] = bud["revenue_actual"] - bud["revenue_budget"]
bud["p"] = bud["e"] / bud["revenue_budget"] * 100
for pc, dollars in ((15, 1500), (10, 800)):
    print(f"more than {pc}% and ${dollars:,}:",
          int(((bud["p"].abs() > pc) & (bud["e"].abs() > dollars)).sum()),
          "lines out of", len(bud))
```
<!--output-->
```text
more than 15% and $1,500: 34 lines out of 216
more than 10% and $800: 79 lines out of 216
```

The number of lines to explain **more than doubles** when the thresholds are lowered: the threshold is a choice that sets the workload, and it must be written down and justified (and preferably applied to an aggregated grain, where there is less noise).

**Solution 7.4.** Average budget price: \$30. Volume: $(100-100)\times30=0$. Mix: $(60-50)\times20+(40-50)\times40=200-400=-200$. Price: 0. Total $-200$; check: actual $1{,}200+1{,}600=2{,}800$ against a budget of $1{,}000+2{,}000=3{,}000$, or $-200$. Neither the prices nor the total number of units move, so the **whole** variance is a mix effect: more of the cheap product was sold, and less of the expensive one.

```python
ex = pd.DataFrame({"p": ["A", "B"], "quantity_budget": [50, 50], "quantity_actual": [60, 40],
                   "revenue_budget": [1000, 2000], "revenue_actual": [1200, 1600]})
print({k: round(v, 1) for k, v in O.pvm_revenue(ex, ["p"]).items()})
```
<!--output-->
```text
{'volume': 0.0, 'mix': -200.0, 'price': 0.0, 'total': -200.0, 'variance': -200.0}
```

**Solution 7.5.** Only the price of A changes ($+2$ dollars on 50 units): price effect $=50\times2=+100$ dollars. The quantities are unchanged: no volume effect and no mix effect.

```python
ex2 = pd.DataFrame({"p": ["A", "B"], "quantity_budget": [50, 50], "quantity_actual": [50, 50],
                    "revenue_budget": [1000, 2000], "revenue_actual": [1100, 2000]})
print({k: round(v, 1) for k, v in O.pvm_revenue(ex2, ["p"]).items()})
```
<!--output-->
```text
{'volume': 0.0, 'mix': 0.0, 'price': 100.0, 'total': 100.0, 'variance': 100.0}
```

**Solution 7.6.** We start from volume + mix:

$$(Q_a-Q_b)P_b^{\text{avg}}+\sum_i(Q_{a,i}-Q_as_{b,i})P_{b,i}.$$

Since $\sum_i Q_as_{b,i}P_{b,i}=Q_aP_b^{\text{avg}}$, the mix equals $\sum_iQ_{a,i}P_{b,i}-Q_aP_b^{\text{avg}}$. The sum is therefore

$$\sum_iQ_{a,i}P_{b,i}-Q_bP_b^{\text{avg}}=\sum_iQ_{a,i}P_{b,i}-\sum_iQ_{b,i}P_{b,i},$$

because $Q_bP_b^{\text{avg}}=\sum_iQ_{b,i}P_{b,i}$. Adding the price effect $\sum_iQ_{a,i}(P_{a,i}-P_{b,i})$, we get $\sum_iQ_{a,i}P_{a,i}-\sum_iQ_{b,i}P_{b,i}$: the total variance. $\square$ A numerical check on 1,000 random draws of three products:

```python
rng = np.random.default_rng(3)
ok = True
for _ in range(1000):
    d = pd.DataFrame({"p": [0, 1, 2], "quantity_budget": rng.integers(10, 100, 3),
                      "quantity_actual": rng.integers(10, 100, 3)})
    d["revenue_budget"] = d["quantity_budget"] * rng.uniform(5, 50, 3)
    d["revenue_actual"] = d["quantity_actual"] * rng.uniform(5, 50, 3)
    r = O.pvm_revenue(d, ["p"])
    ok &= abs(r["total"] - r["variance"]) < 1e-6
print("identity verified on 1,000 draws:", bool(ok))
```
<!--output-->
```text
identity verified on 1,000 draws: True
```

**Solution 7.7.** We apply the function to each category, channel by channel.

```python
for c in ("Garden", "Décor"):
    r = O.pvm_revenue(bud[bud["category"] == c], ["channel"])
    print(f"{c:7s}", {k: round(v) for k, v in r.items()})
```
<!--output-->
```text
Garden  {'volume': 23042, 'mix': 217, 'price': 4211, 'total': 27469, 'variance': 27469}
Décor   {'volume': -9576, 'mix': -87, 'price': -747, 'total': -10410, 'variance': -10410}
```

For **Garden**, the variance is positive and mostly a volume effect; for **Décor**, it is negative and the volume effect is again the largest, with a very small price effect. The conclusion is that Décor's variance is a matter of **quantities** (customers buy less of it than planned, especially in the Shop: −10.3% in section 7.1), not of price.

**Solution 7.8.** (a) *Weather*: "there were more rainy days in 2025 than in 2024"; test: compare the number of rainy days; refuted if 2025 has fewer (which is the case). (b) *Stockouts*: "product-days out of stock are more frequent in 2025 than in 2024"; test: compare the rates; refuted if the rate did not go up; impossible here for lack of 2024 data. (c) *Shift*: "among customers active in both years, the share of orders placed in the Shop has fallen"; test: compare the shares, with an interval; refuted if the share has not fallen (an interval above zero, or tight around zero). Here the interval lies entirely below zero: the hypothesis holds. Careful: a **wide** interval containing zero would not have refuted anything; it would have left the question open.

**Solution 7.9.** (1) Why does margin exceed the budget by 8.6%? Because volume is higher and the margin per unit is larger. (2) Why is the margin per unit larger? Because of the price (\$3,783 before tax) and above all the cost (\$17,275). (3) Why is the cost lower than planned? Because the budget assumed +3.1% and the cost rose by only 0.8%. (4) Why that assumption? The budget raised the margin of 2024 by the same percentage as revenue, which amounts to assuming a rising cost; nothing says whether that was intended (unproven). (5) Why did nobody notice? To be asked, and documented. The first three levels rest on figures; the last two do not.

**Solution 7.10.** Risks: (1) **after this, therefore because of this**: advertising increased *and* the Shop declined, with no proven link; (2) a possible **common cause** (season, changing habits); (3) the claim is **causal** whereas the data are observational; (4) only one mechanism is put forward. Data to ask for: the **advertising spend** by month compared with the Website's **share**, the **behavior of the same customers** before and after a campaign, and ideally an **experiment** (a campaign tested in one region or period and not in the other). The test would be: does the share of orders placed in the Shop by exposed customers fall more than the share for unexposed customers?


---

# Chapter 8: ➕ Pareto, ABC Analysis, and Benchmarking — exercises and applications

> 🧭 This workbook chapter extends chapter 8 of the book (a supplementary chapter). The **applications** are small guided studies on the shop's products, customers, and indicators; the **exercises** are numbered, with their level (⭐ basic, ⭐⭐ intermediate, ⭐⭐⭐ trickier); the **solutions** are at the end. All the code is run: try before you look.

A first cell loads the libraries and the files; the others reuse the names defined there.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch08 as O

D = os.environ["DATA"]
orders, lg, prod, ret, cust = O.load(D)
industry = pd.read_csv(os.path.join(D, "industry_benchmark.csv"))
l25 = lg[lg["year"] == 2025]
product_rev = l25.groupby("product_id")["amount"].sum()
print(len(lg), "order lines |", len(prod), "products |", len(cust), "customers |", len(industry),
      "industry indicators (fictitious)")
```
<!--output-->
```text
83905 order lines | 120 products | 6000 customers | 12 industry indicators (fictitious)
```

## Applications

### Application 8.1 — Pareto from one year to the next (section 8.1)

**Goal.** Compare the concentration of revenue by product in 2023, 2024, and 2025.

```python
for yr in (2023, 2024, 2025):
    d = O.pareto(lg[lg["year"] == yr].groupby("product_id")["amount"].sum())
    top20 = d.loc[d["item_share"] <= 20, "cum_share"].max()
    print(f"{yr} | the top 20% make {top20:.1f}% | Gini {O.gini(d['value']):.3f}")
```
<!--output-->
```text
2023 | the top 20% make 50.5% | Gini 0.479
2024 | the top 20% make 50.3% | Gini 0.476
2025 | the top 20% make 51.0% | Gini 0.479
```

**Reading the result.** The share of the top 20% of products is stable (50.5%, 50.3%, 51.0%), and so is the Gini coefficient (0.479, 0.476, 0.479): over three years, concentration does not move. With 120 products, a difference of half a point is not a signal anyway.

**Your turn.** Is concentration rising or falling? Is that significant, given the number of products?

### Application 8.2 — ABC by category (section 8.1)

**Goal.** Run an ABC analysis **within** each category rather than on the whole catalog, and compare.

```python
global_abc = O.abc_classes(product_rev)
cat_of = prod.set_index("product_id")["category"]
by_cat = product_rev.groupby(cat_of.reindex(product_rev.index))
local = pd.concat([O.abc_classes(s) for _, s in by_cat]).reindex(product_rev.index)
print(pd.crosstab(global_abc.rename("global class"),
                  local.rename("class within the category")).to_string())
```
<!--output-->
```text
class within the category   A   B   C
global class                         
A                          48   8   0
B                          13  15   4
C                           5   8  19
```

**Step 2.** Which category has **no** product in the global class A?

```python
print(pd.crosstab(cat_of.reindex(global_abc.index), global_abc.rename("class")).to_string())
```
<!--output-->
```text
class        A  B   C
category             
Bath         4  9   7
Cookware    12  4   4
Décor       14  4   2
Garden      12  4   4
Home        14  5   1
Stationery   0  6  14
```

**Reading the result.** Stationery has **no** product in class A (14 C products out of 20): its products are inexpensive (between \$3 and \$22). Ranked within their category, 48 of the 56 global A products stay A, but 13 global B products become A in their category: this is useful for judging the place of each product **among its peers**, for example for Stationery.

**Your turn.** When is it better to rank within a category?

### Application 8.3 — Refunds by class (section 8.1)

**Goal.** Cross the ABC classes (revenue) with the share of refunds.

```python
rb = l25[l25["returned"]].merge(ret[["line_id", "refund_amount"]],
                                on="line_id").groupby("product_id")["refund_amount"].sum()
t = pd.DataFrame({"refunds": rb.groupby(global_abc.reindex(rb.index)).sum(),
                  "revenue": product_rev.groupby(global_abc).sum()})
t["refunded / revenue %"] = (t["refunds"] / t["revenue"] * 100).round(2)
t["share of refunds %"] = (t["refunds"] / t["refunds"].sum() * 100).round(1)
print(t.round(1).to_string())
```
<!--output-->
```text
   refunds    revenue  refunded / revenue %  share of refunds %
A  67931.8  1068313.7                   6.4                80.4
B  12250.1   192883.9                   6.4                14.5
C   4287.0    63566.2                   6.7                 5.1
```

**Reading the result.** The refund rate relative to revenue is almost the same in the three classes (6.4%, 6.4%, and 6.7%): A products concentrate the refunds (80.4%) **in proportion** to their revenue, no more than that. The Pareto of returns therefore reproduces that of sales: returns are a **volume** risk, not the risk of one product in particular.

**Your turn.** Do A products concentrate the refunds in proportion to their revenue?

### Application 8.4 — Irregular products (section 8.1)

**Goal.** Spot the class A products with irregular demand, and estimate the safety stock they need.

```python
mon = l25.groupby(["product_id", "month"])["quantity"].sum().unstack(fill_value=0)
cv = mon.std(axis=1) / mon.mean(axis=1)
irregular = cv[(global_abc == "A") & (cv >= 0.60)].sort_values(ascending=False)
print(len(irregular), "A products with irregular demand (coefficient of variation of at least 0.60)")
top = irregular.iloc[:5]
names = prod.set_index("product_id").loc[top.index, "product_name"].values
print(pd.DataFrame({"product": names, "cv": top.round(2).values}).to_string(index=False))
```
<!--output-->
```text
12 A products with irregular demand (coefficient of variation of at least 0.60)
          product   cv
  Garland compact 0.88
       Vase matte 0.76
    Gloves modern 0.74
  Figurine rustic 0.70
Deck chair nordic 0.69
```

**Step 2.** A simple safety stock is $z\,\sigma\sqrt{L}$ with $z=1.65$ (95%), $\sigma$ the standard deviation of **monthly** demand, and $L$ the replenishment lead time expressed in **months** (here half a month).

```python
sig = mon.std(axis=1)
ss = (1.65 * sig * np.sqrt(0.5)).round(0)
print("safety stock (units) for the first five:", ss.loc[irregular.index[:5]].astype(int).to_dict())
```
<!--output-->
```text
safety stock (units) for the first five: {54: 17, 52: 19, 98: 9, 55: 15, 86: 29}
```

**Reading the result.** Twelve A products have irregular demand; the most irregular, "Garland compact", has a coefficient of variation of 0.88. For the first five, the safety stock ranges from 9 to 29 units, while their average monthly demand ranges from 10 to 36 units. This is a high estimate: the monthly standard deviation mixes chance and season (the garland sells mostly in December), whereas the season can be planned for.

**Your turn.** Why is the safety stock higher for an irregular product than for a regular product with the same volume?

### Application 8.5 — Positioning the shop (section 8.2)

**Goal.** Position the shop relative to the industry (fictitious data), then test how sensitive the verdict is.

```python
pos = O.position(O.shop_indicators(D, 2025), industry)
print(pos[["indicator", "value", "industry_median", "std_gap",
           "verdict"]].round(2).to_string(index=False))
```
<!--output-->
```text
                        indicator  value  industry_median  std_gap             verdict
   Gross margin rate (before tax)  37.96             38.0    -0.01 close to the median
              Return rate (lines)   6.29              5.5     0.21 close to the median
              Average order value 102.33             92.0     0.29           favorable
          Website conversion rate   4.78              2.6     1.47           favorable
         Website share of revenue  46.63             35.0     0.52             neutral
    Inventory turnover (per year)   4.23              4.2     0.01 close to the median
                    Stockout rate   7.36              4.0     0.91         unfavorable
               On-time deliveries  73.47             92.0    -2.50         unfavorable
        Customer acquisition cost 115.37             18.0     8.21         unfavorable
    Customers active at 12 months  64.58             42.0     1.22           favorable
Staff costs as a share of revenue  12.78             24.0    -1.51           favorable
```

**Step 2.** What happens to the verdicts if a gap of less than **0.5** standard deviations counts as "close to the median" (instead of 0.25)?

```python
pos["verdict_05"] = np.where(pos["direction"] == 0, "neutral",
                             np.where(pos["std_gap"].abs() < 0.5, "close to the median",
                                      pos["verdict"]))
print(pos.loc[pos["verdict"] != pos["verdict_05"],
              ["indicator", "std_gap", "verdict", "verdict_05"]].round(2).to_string(index=False))
```
<!--output-->
```text
          indicator  std_gap   verdict          verdict_05
Average order value     0.29 favorable close to the median
```

**Reading the result.** A single verdict changes with the threshold of 0.5 standard deviations: the **average order value** (gap of 0.29), which goes from "favorable" to "close to the median". The other verdicts (stockouts, deliveries, acquisition cost, conversion, active customers, staff costs) are **robust**: their gaps exceed 0.9 standard deviations.

**Your turn.** Which indicator has the verdict that is most **robust** to the choice of threshold?

## Exercises

**Exercise 8.1 ⭐ (section 8.1).** Five products have sales of \$50, \$30, \$10, \$6, and \$4. Calculate the shares, the cumulative shares, and the ABC classes (80% and 95%).

**Exercise 8.2 ⭐⭐ (section 8.1).** Calculate by hand the Gini coefficient of four products with sales of 1, 1, 2, and 6, with the formula $G=\dfrac{2\sum_i i\,x_{(i)}}{n\sum_i x_i}-\dfrac{n+1}{n}$, where $x_{(i)}$ are the values sorted in **increasing** order. Check with `O.gini`.

**Exercise 8.3 ⭐⭐ (section 8.1).** How many products does it take to reach 50%, 70%, and 90% of 2025 revenue? What do you conclude about concentration?

**Exercise 8.4 ⭐⭐ (section 8.1).** Calculate the share of the A products of 2023 that are still A in 2025. Compare with the book's 2024–2025 number.

**Exercise 8.5 ⭐⭐ (section 8.1).** Redo the ABC analysis on 2025 **margin** and compare the products that are A in revenue and A in margin: how many do they have in common? Does Stationery have any A products in margin?

**Exercise 8.6 ⭐⭐⭐ (section 8.1).** Redo the XYZ classification with **weekly** variability instead of monthly variability (coefficient of variation of sales per week). Do the classes change? Why does a finer time step give higher coefficients?

**Exercise 8.7 ⭐ (section 8.2).** The shop's return rate is 6.3%, the industry median 5.5%, the quartiles 3.5% and 8.5%. Calculate the robust standardized gap by hand, and say whether the gap is favorable.

**Exercise 8.8 ⭐⭐ (section 8.2).** Recalculate the acquisition cost with a narrower definition: only **paid and social media** spending (file `campaigns.csv`) divided by the new customers whose acquisition channel is the **Website** or **Social**. Does this indicator get closer to the industry median?

**Exercise 8.9 ⭐⭐ (section 8.2).** On-time deliveries depend on the **promised** time. Calculate the share of 2025 deliveries made within 6, 8, and 10 days (from the order). What do you conclude about comparability with an industry whose promised time is unknown?

## Solutions

**Solution 8.1.** Shares: 50%, 30%, 10%, 6%, 4%; cumulative: 50, 80, 90, 96, 100%. With the rule "A as long as the cumulative share **before** the item is below 80%": product 1 (cumulative share before: 0) is A, product 2 (50) is A, product 3 (80) is B, product 4 (90) is B, product 5 (96) is C.

```python
v = pd.Series([50, 30, 10, 6, 4], index=list("12345"), dtype=float)
print(O.pareto(v)[["value", "cum_share"]].round(1).assign(abc=O.abc_classes(v)).to_string())
```
<!--output-->
```text
   value  cum_share abc
1   50.0       50.0   A
2   30.0       80.0   A
3   10.0       90.0   B
4    6.0       96.0   B
5    4.0      100.0   C
```

**Solution 8.2.** Sorted values 1, 1, 2, 6 ($n=4$, sum 10). $\sum_i i\,x_{(i)}=1\cdot1+2\cdot1+3\cdot2+4\cdot6=33$. $G=\dfrac{2\times33}{4\times10}-\dfrac{5}{4}=1.65-1.25=0.40$.

```python
print("Gini:", round(O.gini([1, 1, 2, 6]), 2))
```
<!--output-->
```text
Gini: 0.4
```

**Solution 8.3.**

```python
d = O.pareto(product_rev)
for part in (50, 70, 90):
    n = int((d["cum_share"] < part).sum() + 1)
    print(f"{part}% of revenue: {n} products out of {len(d)} ({n / len(d) * 100:.0f}%)")
```
<!--output-->
```text
50% of revenue: 24 products out of 120 (20%)
70% of revenue: 43 products out of 120 (36%)
90% of revenue: 74 products out of 120 (62%)
```

It takes 24 products (20% of the catalog) for half of the revenue, 43 (36%) for 70%, and 74 (62%) for 90%: concentration is **moderate** and the curve rises steadily; there is no handful of products that carries the business.

**Solution 8.4.**

```python
abc23 = O.abc_classes(lg[lg["year"] == 2023].groupby("product_id")["amount"].sum())
a23 = abc23[abc23 == "A"].index
still = global_abc.reindex(a23).eq("A")
print(f"A products in 2023: {len(a23)} | still A in 2025: {int(still.sum())} ({still.mean():.1%})")
```
<!--output-->
```text
A products in 2023: 55 | still A in 2025: 54 (98.2%)
```

Almost all of them: 54 products out of 55, that is, 98.2%, the same proportion as in the book for a gap of a single year (2024–2025). The classes are therefore as stable over two years as over one, because the popularity of the products was built to be constant.

**Solution 8.5.**

```python
abc_margin = O.abc_classes(l25.groupby("product_id")["margin"].sum())
a_rev, a_mar = set(global_abc[global_abc == "A"].index), set(abc_margin[abc_margin == "A"].index)
print("A in revenue:", len(a_rev), "| A in margin:", len(a_mar), "| in common:", len(a_rev & a_mar))
print("A products in margin in Stationery:", int(sum(cat_of[p] == "Stationery" for p in a_mar)))
```
<!--output-->
```text
A in revenue: 56 | A in margin: 54 | in common: 50
A products in margin in Stationery: 0
```

Fifty products are common to the two A classes. Stationery still has no A product in margin: its margin rate is close to that of the other categories (36.9%), but its prices are too low for the margin in dollars to be high.

**Solution 8.6.**

```python
l25b = l25.merge(orders[["order_id", "order_date"]], on="order_id")
l25b["week"] = l25b["order_date"].dt.isocalendar().week
wk = l25b.groupby(["product_id", "week"])["quantity"].sum().unstack(fill_value=0)
cv_w = wk.std(axis=1) / wk.mean(axis=1)
print("median coefficient of variation: monthly", round(cv.median(), 2), "| weekly",
      round(cv_w.median(), 2))
xyz_w = pd.cut(cv_w, [0, 0.45, 0.6, 10], labels=["X", "Y", "Z"], right=False)
print(pd.crosstab(global_abc.rename("ABC"), xyz_w.rename("weekly XYZ")).to_string())
```
<!--output-->
```text
median coefficient of variation: monthly 0.48 | weekly 0.66
weekly XYZ  X   Y   Z
ABC                  
A           1  19  36
B           0  10  22
C           0   3  29
```

With a finer time step, the same average demand is spread over few units per period: **Poisson chance** (an ordinary week has sometimes 3 sales, sometimes 7) then makes the coefficient vary a lot. So the XYZ class depends on the time step; choose it in line with how often you replenish.

**Solution 8.7.** Robust standard deviation $=(8.5-3.5)/1.349\approx3.71$; standardized gap $=(6.3-5.5)/3.71\approx0.22$. A **lower** return rate is favorable: here it is **higher** than the median (slightly unfavorable), but the gap is less than a quarter of a standard deviation: we call it "close to the median".

```python
print("robust standard deviation:", round((8.5 - 3.5) / 1.349, 2), "| standardized gap:",
      round((6.3 - 5.5) / ((8.5 - 3.5) / 1.349), 2))
```
<!--output-->
```text
robust standard deviation: 3.71 | standardized gap: 0.22
```

**Solution 8.8.**

```python
camp = pd.read_csv(os.path.join(D, "campaigns.csv"))
spend = camp.loc[camp["source"].isin(["paid", "social"]), "spend"].sum()
new = cust[(pd.to_datetime(cust["signup_date"]).dt.year == 2025)
           & cust["acquisition_channel"].isin(["Website", "Social"])]
print(f"paid + social spend: ${spend:,.0f} | new Website or Social customers: {len(new)} | "
      f"cost: ${spend / len(new):.1f} | industry median: $18")
```
<!--output-->
```text
paid + social spend: $64,903 | new Website or Social customers: 337 | cost: $192.6 | industry median: $18
```

With this definition, the cost is **\$193**, and therefore **higher** than the \$115 of the broad indicator: we remove the emails (which cost little), but also nearly half of the new customers (the 297, out of 634, who come from the Shop). Neither of these two definitions brings the indicator closer to \$18: **the gap with the industry does not seem to be only a matter of definition**, and the file does not say which new customers really come from advertising. The right conduct: adjust the definition, measure what remains, and conclude that the data needed to settle the question are missing.

**Solution 8.9.**

```python
dlv = pd.read_csv(os.path.join(D, "deliveries.csv"))
dlv = dlv[dlv["order_date"].str[:4] == "2025"]
days_taken = (pd.to_datetime(dlv["delivery_date"]) - pd.to_datetime(dlv["order_date"])).dt.days
for j in (6, 8, 10):
    print(f"delivered within {j} days: {(days_taken <= j).mean() * 100:.1f}%")
```
<!--output-->
```text
delivered within 6 days: 73.5%
delivered within 8 days: 96.3%
delivered within 10 days: 99.7%
```

The share of deliveries "on time" goes from **73.5%** (six days) to **96.3%** (eight days) and **99.7%** (ten days), **without delivering any faster**: without knowing the time promised by the industry, comparing with a median of 92% makes no sense.


---

# Chapter 9: ➕ Financial Analysis — exercises and applications

> 🧭 This workbook chapter extends chapter 9 of the book (supplementary). The **applications** are small guided studies on the shop's simulated accounts (monthly income statement, annual balance sheet); you redo them step by step, then go further in the "Your turn" parts. The **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ longer) each point to a section of the book; their **solutions** are at the end. The accounts are **simulated and simplified** (example sales tax of 20%, net income approximated at 70% of operating income, balance sheet balanced by construction): nothing here is accounting or tax advice.

A first cell loads the libraries and the files; the others reuse the names it defines.

```python
import os, sys, warnings
import numpy as np, pandas as pd, statsmodels.api as sm
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch09 as O          # loading, accounts, ratios, cost regression, break-even point, channels

pd.options.display.width = 150
pd.options.display.max_columns = 20
inc, bal, orders, lines, prod, camp, bm = O.load()
ann = O.annual(inc)
bs = bal.set_index("year")
fmt = lambda x, nd=0: f"{x:,.{nd}f}"
print(len(inc), "months of accounts |", len(bal), "balance sheets |", fmt(len(orders)), "orders |",
      fmt(len(lines)), "order lines")
```
<!--output-->
```text
36 months of accounts | 3 balance sheets | 36,395 orders | 83,905 order lines
```

## Applications

### Application 9.1 — Cross-checking the accounts with the sales (section 9.1)

**Goal.** Make sure that the revenue in the income statement is found again in the database, then that the balance sheet balances.

**Step 1: rebuild revenue before tax** from the order lines (amounts with tax, divided by 1.2).

```python
sales = O.monthly_sales(orders, lines)
gap = inc.set_index("month")["revenue_before_tax"] - sales
print("largest absolute gap: $" + str(round(gap.abs().max(), 2)),
      "| average gap: $" + str(round(gap.mean(), 3)))
```
<!--output-->
```text
largest absolute gap: $0.49 | average gap: $0.007
```

**Step 2: measure the effect of a wrong tax rate.** If we divided by 1.196 instead of 1.2, what relative gap would we get?

```python
wrong_sales = sales * 1.2 / 1.196
rel = (wrong_sales / inc.set_index("month")["revenue_before_tax"] - 1) * 100
print("average relative gap with a sales tax of 19.6%:", round(rel.mean(), 2), "%")
```
<!--output-->
```text
average relative gap with a sales tax of 19.6%: 0.33 %
```

**Step 3: check that the balance sheet balances.**

```python
assets = bs[["net_fixed_assets", "inventory", "receivables", "cash"]].sum(axis=1)
liab_equity = bs[["equity", "loan", "payables", "other_liabilities"]].sum(axis=1)
print((assets - liab_equity).to_dict())
```
<!--output-->
```text
{2023: 0, 2024: 1, 2025: 0}
```

**Your turn.** (1) In which month is the absolute gap largest, and why is it not zero? (2) Do you trust an income statement whose revenue is 0.35% away from the database? What would you do? (3) Is a \$1 gap between assets and liabilities plus equity an error?

### Application 9.2 — Computing the ratios from the accounts (section 9.2)

**Goal.** Redo the ratios of profitability, operating cycle, and strength **without** the book's function, to understand each denominator.

**Step 1: margins.**

```python
margin = pd.DataFrame({"gross_margin_rate": ann["gross_margin"] / ann["revenue_before_tax"],
                       "operating_margin_rate": ann["operating_income"] / ann["revenue_before_tax"]})
print((margin * 100).round(1).T)
```
<!--output-->
```text
year                   2023  2024  2025
gross_margin_rate      36.4  36.4  37.8
operating_margin_rate   1.8   1.8   3.6
```

**Step 2: inventory, payment periods, and WCR.**

```python
turnover = ann["purchases"] / bs["inventory"]
customer_days = bs["receivables"] / ann["revenue_before_tax"] * 365
supplier_days = bs["payables"] / ann["purchases"] * 365
wcr = bs["inventory"] + bs["receivables"] - bs["payables"]
print(pd.DataFrame({"turnover": turnover, "days of inventory": 365 / turnover, "customer period": customer_days,
                    "supplier period": supplier_days, "WCR": wcr}).round(1).T)
```
<!--output-->
```text
year                  2023      2024      2025
turnover               4.4       4.3       4.2
days of inventory     83.0      84.6      86.3
customer period       10.6      10.6      10.6
supplier period       42.6      42.6      42.6
WCR                94583.0  101762.0  114186.0
```

**Step 3: return on equity and its breakdown into three factors** (net margin × asset turnover × financial leverage, known as the DuPont analysis).

```python
net = 0.7 * ann["operating_income"]                     # approximate net income
total_assets = bs[["net_fixed_assets", "inventory", "receivables", "cash"]].sum(axis=1)
roe = net / bs["equity"]
factors = pd.DataFrame({"net margin": net / ann["revenue_before_tax"],
                        "asset turnover": ann["revenue_before_tax"] / total_assets,
                        "leverage": total_assets / bs["equity"]})
factors["product"] = factors.prod(axis=1)
print(pd.concat([factors, roe.rename("ROE")], axis=1).round(3).T)
```
<!--output-->
```text
year             2023   2024   2025
net margin      0.013  0.012  0.025
asset turnover  2.502  2.592  2.704
leverage        2.344  2.196  2.020
product         0.073  0.071  0.138
ROE             0.073  0.071  0.138
```

**Your turn.** (1) Between 2024 and 2025, which of the three factors explains the rise in return on equity? (2) Compute the current ratio assuming that \$30,000 of the loan is due within one year instead of \$15,000: does the conclusion change? (3) Why is the customer payment period of 10.6 days identical in all three years, and what would we say if it increased?

### Application 9.3 — Separating fixed and variable costs (section 9.3)

**Goal.** Estimate, cost line by cost line, the part that follows revenue, then compute the break-even point.

**Step 1: one regression per cost line** (36 months).

```python
X = sm.add_constant(inc["revenue_before_tax"])
cost_lines = ["purchases", "staff_costs", "rent_utilities", "marketing", "delivery", "bank_fees", "other_costs"]
fits = {c: sm.OLS(inc[c], X).fit() for c in cost_lines}
res = {c: (m.params["revenue_before_tax"], m.rsquared) for c, m in fits.items()}
print(pd.DataFrame(res, index=["slope", "R2"]).T.round(3))
```
<!--output-->
```text
                slope     R2
purchases       0.610  0.989
staff_costs     0.046  0.923
rent_utilities  0.002  0.057
marketing       0.043  0.595
delivery        0.033  0.929
bank_fees       0.018  1.000
other_costs     0.003  0.118
```

**Step 2: the 2025 break-even point**, treating marketing as a fixed cost.

```python
x = ann.loc[2025]
b_staff = sm.OLS(inc["staff_costs"], X).fit().params["revenue_before_tax"]
vc = (x["purchases"] - x["stock_change"]) + x["delivery"] + x["bank_fees"] + b_staff * x["revenue_before_tax"]
fc = x["total_expenses"] - x["delivery"] - x["bank_fees"] - b_staff * x["revenue_before_tax"]
be = O.break_even(x["revenue_before_tax"], vc, fc)
print("contribution margin rate:", round(be["cm_rate"] * 100, 1),
      "% | break-even point: $" + fmt(be["break_even"]),
      "| margin of safety:", round(be["margin_of_safety"] * 100, 1), "% | leverage:", round(be["leverage"], 1))
```
<!--output-->
```text
contribution margin rate: 28.5 % | break-even point: $963,968 | margin of safety: 12.7 % | leverage: 7.9
```

**Step 3: treat marketing as variable** (slope of \$0.043 per dollar of revenue) and recompute the break-even point.

```python
b_mkt = sm.OLS(inc["marketing"], X).fit().params["revenue_before_tax"]
vc2, fc2 = vc + b_mkt * x["revenue_before_tax"], fc - b_mkt * x["revenue_before_tax"]
be2 = O.break_even(x["revenue_before_tax"], vc2, fc2)
print("break-even point if marketing is variable: $" + fmt(be2["break_even"]), "| margin of safety:",
      round(be2["margin_of_safety"] * 100, 1), "%")
```
<!--output-->
```text
break-even point if marketing is variable: $939,403 | margin of safety: 14.9 %
```

**Your turn.** (1) By how much does the break-even point change between the two treatments of marketing, and which is the more cautious for a budget? (2) Compute the break-even point as a number of orders, with the 2025 average order value before tax. (3) Why is the slope of rent not exactly zero?

### Application 9.4 — Profitability by channel and allocation keys (section 9.3)

**Goal.** See how the choice of an allocation key changes a channel's income, and why the contribution is more reliable.

**Step 1: contribution and income by channel** with the book's two keys.

```python
g, tot = O.channel_profitability(orders, lines, prod, inc, camp)
print(g[["revenue_before_tax", "gross_margin", "contribution", "income_revenue_key",
         "income_orders_key"]].round(0).astype(int))
```
<!--output-->
```text
         revenue_before_tax  gross_margin  contribution  income_revenue_key  income_orders_key
channel                                                                                       
Shop                 467478        177622        169207               62194              62975
Social               121729         46392         15683              -12183             -12154
Website              514763        195003        109595               -8242              -9052
```

**Step 2: a third key, gross margin.** Let us allocate the shared costs in proportion to gross margin.

```python
shared = tot["staff_costs"] + tot["rent_utilities"] + tot["depreciation"] + tot["other_costs"]
g["income_margin_key"] = g["contribution"] - g["gross_margin"] / g["gross_margin"].sum() * shared
print(g[["contribution", "income_revenue_key", "income_orders_key", "income_margin_key"]].round(0).astype(int))
```
<!--output-->
```text
         contribution  income_revenue_key  income_orders_key  income_margin_key
channel                                                                        
Shop           169207               62194              62975              62080
Social          15683              -12183             -12154             -12297
Website        109595               -8242              -9052              -8014
```

**Step 3: reconciliation with the company's income.**

```python
total = g["income_revenue_key"].sum()
oi, sc = ann.loc[2025, "operating_income"], ann.loc[2025, "stock_change"]
print("in dollars: sum of the incomes by channel", fmt(total), "| operating income", fmt(oi),
      "| stock change", fmt(sc), "| remainder", fmt(total + sc - oi))
```
<!--output-->
```text
in dollars: sum of the incomes by channel 41,769 | operating income 39,879 | stock change -1,888 | remainder 2
```

**Your turn.** (1) Does the conclusion "the website loses money" depend on the key? (2) If closing the `Social` channel made it possible to save 30% of the shared costs charged to it, should we close it? (3) Reassign marketing differently (all of it to the website) and look at the contribution of `Social`.

### Application 9.5 — A price increase or a volume increase? (section 9.3)

**Goal.** Put numbers on the effect of a price increase and of a volume increase, then look for the fall in volume that cancels the gain from a price increase.

**Step 1: the two levers.**

```python
rev = x["revenue_before_tax"]
tied_to_rev = x["bank_fees"] + b_staff * rev            # costs proportional to revenue
price = 0.01 * (rev - tied_to_rev)
volume = 0.01 * (rev - vc)
print("+1% of price: $" + fmt(price), "| +1% of volume: $" + fmt(volume), "| ratio:", round(price / volume, 2))
```
<!--output-->
```text
+1% of price: $10,328 | +1% of volume: $3,145 | ratio: 3.28
```

**Step 2: a 3% price increase: what fall in volume offsets it?** After a price increase of $p$, revenue is multiplied by $(1+p)$ and the cost of the goods does not change; a fall in volume of $q$ removes $q$ from all sales and all variable costs.

```python
p = 0.03
gain = p * (rev - tied_to_rev)
def income(p, q):
    rev_ = rev * (1 + p) * (1 - q)
    goods_delivery = ((x["purchases"] - x["stock_change"]) + x["delivery"]) * (1 - q)
    vc_ = goods_delivery + (x["bank_fees"] + b_staff * rev) * (1 + p) * (1 - q)
    return rev_ - vc_ - fc
q_zero = next(q for q in np.arange(0, 0.2, 0.0005) if income(p, q) <= income(0, 0))
print("gain from a 3% price increase at constant volume: $" + fmt(gain),
      "| fall in volume that cancels it:", round(q_zero * 100, 1), "%")
```
<!--output-->
```text
gain from a 3% price increase at constant volume: $30,985 | fall in volume that cancels it: 9.0 %
```

**Your turn.** (1) What does this threshold become if the price increase is 1%? (2) Comment: "is a 5% fall in volume after a 3% price increase acceptable?" (3) Why is this analysis really a first step toward the sensitivity analysis of chapter 13?

## Exercises

### Exercise 9.1 ⭐ — A waterfall by hand (section 9.1)

A store has revenue before tax of \$240,000, purchases of goods of \$150,000, and a stock change of −\$5,000 (inventory has fallen). Its operating expenses total \$70,000. Compute the gross margin, its rate, and the operating income.

### Exercise 9.2 ⭐ — Margin or markup? (section 9.1)

An item bought for \$60 before tax is sold for \$120 with tax (sales tax of 20%). Compute its selling price before tax, its margin, its markup rate (on the purchase cost), and its margin rate (on the selling price).

### Exercise 9.3 ⭐⭐ — A balance sheet to balance (section 9.1)

A balance sheet shows: net fixed assets \$80,000, inventory \$120,000, receivables \$30,000, equity \$150,000, loan \$50,000, payables \$60,000, other liabilities \$40,000. What cash balances the balance sheet? What is the balance sheet total?

### Exercise 9.4 ⭐ — Turnover and payment periods by hand (section 9.2)

A store has a year-end inventory of \$80,000, annual purchases of \$400,000, receivables of \$20,000 for revenue of \$480,000, and payables of \$50,000. Compute the inventory turnover, the days of inventory, the customer payment period, and the supplier payment period.

### Exercise 9.5 ⭐⭐ — Growth consumes cash (section 9.2)

With the 2025 accounts, suppose that revenue increases by 10% in 2026 and that inventory, receivables, and payables increase in the same proportion. By how much does the WCR increase? What share of the approximate net income of 2025 does this represent?

### Exercise 9.6 ⭐⭐ — Breaking down a return (section 9.2)

A store has revenue of \$800,000, net income of \$24,000, total assets of \$400,000, and equity of \$160,000. Compute its net margin, its asset turnover, its financial leverage, and its return on equity; check that the product of the first three gives the last.

### Exercise 9.7 ⭐ — A break-even point by hand (section 9.3)

A store has fixed costs of \$60,000 a year and a contribution margin rate of 30%. Compute its break-even point. If its revenue is \$250,000, what are its income, its margin of safety, and its operating leverage?

### Exercise 9.8 ⭐⭐⭐ — The cost of a delivery (section 9.3)

Delivery costs concern only the orders of the `Website` and `Social` channels. Estimate by regression the variable cost **per delivered order** from the 36 months of accounts, and compare it with the regression on revenue. Which explanation is the more faithful?

### Exercise 9.9 ⭐⭐ — Close or keep a channel? (section 9.3)

For the `Social` channel in 2025, say what changes in the company's income if we close it, under three assumptions: (a) no shared cost is saved; (b) 30% of the shared costs charged to it ("revenue" key) are really saved; (c) 60% are. From what share of savings does closing become worthwhile?

## Solutions

### Solution 9.1

Gross margin $=240{,}000-150{,}000+(-5{,}000)=85{,}000$ dollars (a falling inventory means that we sold items bought earlier: their cost is added to the cost of the year's purchases). Gross margin rate $=85{,}000/240{,}000=35.4\%$. Operating income $=85{,}000-70{,}000=15{,}000$ dollars, or an operating margin rate of $6.25\%$.

### Solution 9.2

Selling price before tax $=120/1.2=100$ dollars. Margin $=100-60=40$ dollars. Markup rate (on the cost) $=40/60=66.7\%$; margin rate (on the selling price) $=40/100=40\%$. Both say the same thing with different denominators: always state which one.

### Solution 9.3

Assets without cash are $80{,}000+120{,}000+30{,}000=230{,}000$ dollars; liabilities and equity are $150{,}000+50{,}000+60{,}000+40{,}000=300{,}000$ dollars. The cash that balances is therefore $300{,}000-230{,}000=70{,}000$ dollars, and the balance sheet total is \$300,000.

### Solution 9.4

Turnover $=400{,}000/80{,}000=5$; days of inventory $=365/5=73$; customer payment period $=20{,}000/480{,}000\times365=15.2$ days; supplier payment period $=50{,}000/400{,}000\times365=45.6$ days. The store pays its suppliers 45.6 days after delivery and sells its inventory in 73 days: it therefore finances about 27 days of inventory with its own money (not counting the customer payment period).

### Solution 9.5

The 2025 WCR is \$114,186; if its three components increase by 10%, it increases by 10%, or \$11,419, which is 40.9% of the approximate net income of \$27,915. **Growth costs financing**: even a profitable company must find the money to pay for the additional inventory.

```python
wcr25 = bs.loc[2025, "inventory"] + bs.loc[2025, "receivables"] - bs.loc[2025, "payables"]
print(round(wcr25), round(0.10 * wcr25), round(0.10 * wcr25 / (0.7 * ann.loc[2025,
                                                                             "operating_income"]) * 100, 1))
```
<!--output-->
```text
114186 11419 40.9
```

### Solution 9.6

Net margin $=24{,}000/800{,}000=3.0\%$; asset turnover $=800{,}000/400{,}000=2.0$; financial leverage $=400{,}000/160{,}000=2.5$; return on equity $=24{,}000/160{,}000=15\%$. Product: $0.03\times2.0\times2.5=0.15$. We read that the return comes from three distinct sources: what we earn per dollar sold, the speed at which assets produce sales, and the share of debt in the financing.

### Solution 9.7

Break-even point $=60{,}000/0.30=200{,}000$ dollars. For \$250,000 of revenue, the contribution margin is $0.30\times250{,}000=75{,}000$ dollars, hence an income of $75{,}000-60{,}000=15{,}000$ dollars. Margin of safety $=(250{,}000-200{,}000)/250{,}000=20\%$. Operating leverage $=75{,}000/15{,}000=5$: +1% of revenue gives +5% of income.

### Solution 9.8

We regress monthly delivery costs on the number of orders delivered in the month (`Website` and `Social`).

```python
deliv = orders[orders["channel"] != "Shop"].assign(month=lambda d: d["order_date"].str[:7])
deliv = deliv.groupby("month").size().rename("delivered_orders")
d = inc.set_index("month").join(deliv)
m_ord = sm.OLS(d["delivery"], sm.add_constant(d["delivered_orders"])).fit()
m_rev = sm.OLS(d["delivery"], sm.add_constant(d["revenue_before_tax"])).fit()
print("cost per delivered order: $" + f"{m_ord.params['delivered_orders']:.2f}", "| R2:",
      round(m_ord.rsquared, 3), "| R2 on revenue:", round(m_rev.rsquared, 3))
```
<!--output-->
```text
cost per delivered order: $4.20 | R2: 1.0 | R2 on revenue: 0.929
```

The cost per delivered order is \$4.20 with an $R^2$ of 1.00 (the built-in truth is \$4.20 per delivered order), against an $R^2$ of 0.93 for the regression on revenue. Delivery follows the **number of orders delivered**, not revenue: it is a variable cost **per order**, which weighs more heavily on small orders. It is a good example of how a badly chosen *cost driver* (revenue) gives a less faithful explanation than the right one (delivered orders).

### Solution 9.9

The contribution of `Social` is \$15,683; the share of shared costs charged to it ("revenue" key) is \$27,866. If we close the channel: (a) no shared cost saved: the company's income falls by \$15,683; (b) 30% saved (\$8,360): it falls by $15{,}683-8{,}360=7{,}323$ dollars; (c) 60% saved (\$16,719): it rises by $16{,}719-15{,}683=1{,}036$ dollars. Closing becomes worthwhile from a saving of $15{,}683/27{,}866=56.3\%$ of the shared costs charged: that is the question to ask the teams ("which costs really disappear?"), not the allocation key.

```python
g, tot = O.channel_profitability(orders, lines, prod, inc, camp)
contrib, common = g.loc["Social", "contribution"], g.loc["Social", "shared_by_revenue"]
print(round(contrib), round(common), {p: round(p * common - contrib) for p in (0, 0.3, 0.6)},
      round(contrib / common * 100, 1))
```
<!--output-->
```text
15683 27866 {0: -15683, 0.3: -7323, 0.6: 1036} 56.3
```

## Hints for the applications

**Application 9.1.** (1) The month with the largest gap is October 2024, with \$0.49: the accounts are rounded to the dollar, and the sales in the database are divided by 1.2 without rounding. (2) With a tax rate of 19.6% instead of 20%, the average relative gap is 0.33%: it is a **systematic** gap, with the same sign every month, which points to a wrong rate. Look for the cause of a gap of this size (tax rate, sales at a reduced rate, forgotten channel) before analyzing. (3) A one-dollar balance gap comes from rounding; there is no error.

**Application 9.2.** (1) Between 2024 and 2025, the net margin doubles (from 1.2% to 2.5%), asset turnover improves (from 2.59 to 2.70), and leverage falls (from 2.20 to 2.02): the rise in the return comes from the **margin**, despite less debt. (2) With \$30,000 of the loan due within one year, the current ratio falls from 2.04 to 1.87: it stays above 1, and the conclusion is the same. (3) The customer payment period is constant because receivables were made proportional to sales; if it increased, customers would be paying later and the working capital requirement would grow.

**Application 9.3.** (1) The break-even point goes from \$963,968 to \$939,403 (−2.5%) when marketing is treated as variable; treating marketing as fixed is more **cautious** for a budget (higher break-even point, margin of safety of 12.7% instead of 14.9%). (2) 963,968 / 85.27 ≈ 11,304 orders. (3) Rent went up in a single step, in January 2025 (from \$5,100 to \$5,400 a month), the year in which sales grew: the slope (\$0.002) is an artifact, with an $R^2$ of 0.06.

**Application 9.4.** (1) No: the website shows a loss with all three keys (−\$8,242, −\$9,052, and −\$8,014). (2) The saving must exceed 56.3% of the shared costs charged (exercise 9.9): 30% is not enough. (3) If all marketing is assigned to the website, the contribution of the website falls to \$87,066 and that of `Social` rises to \$38,212: the contribution **depends on the direct assignment**, which must therefore be justified.

**Application 9.5.** (1) For a 1% price increase, the fall in volume that cancels the gain is 3.2%; for 3%, 9.0% (a loss of volume equal to about three times the price increase). (2) After +3% of price and −5% of volume, income is **still \$13,712 higher** than at the start: the increase is worthwhile as long as volume does not fall by more than 9%. (3) Because we vary **two uncertain parameters** (price, volume) and look for the tipping point: this is exactly a sensitivity calculation.


---

# Chapter 10: ➕ Marketing and Web Analytics — exercises and applications

> 🧭 This workbook chapter extends chapter 10 of the book. The **applications** are done at the computer, in small steps; the **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ hard) have solutions at the end. The data are **simulated**; the multi-touch journeys, the control group, the tool view, and the duplicate events are **made up** by `build/tools_ch10.py` and flagged as such. Google Analytics is not run.

A first cell loads the libraries and the data; the others reuse the names it defines.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch10 as O

s, camp, orders, lines, prod = O.load()
m = O.order_margins(orders, lines, prod)
w = s[s["order_id"].notna()].merge(m, on="order_id")
print(f"{len(s):,} sessions | {int(s['ordered'].sum()):,} orders | {len(camp)} campaign rows")
```
<!--output-->
```text
127,022 sessions | 6,078 orders | 36 campaign rows
```

## Applications

### Application 10.1 — Conversion by source, with its uncertainty (section 10.1.2)

**Goal.** Compute the conversion rate of each source and say which differences are reliable.

**Step 1: the table.**

```python
g = s.groupby("source").agg(sessions=("ordered", "size"), orders=("ordered", "sum"))
g["conversion_%"] = (g["orders"] / g["sessions"] * 100).round(2)
ci = [O.wilson(k, n) for k, n in zip(g["orders"], g["sessions"])]
g["ci_low_%"], g["ci_high_%"] = [round(a * 100, 2) for a, b in ci], [round(b * 100, 2) for a, b in ci]
print(g.sort_values("conversion_%").to_string())
```
<!--output-->
```text
          sessions  orders  conversion_%  ci_low_%  ci_high_%
source                                                       
social       15243     329          2.16      1.94       2.40
paid         17783     535          3.01      2.77       3.27
referral      6351     239          3.76      3.32       4.26
organic      43187    1736          4.02      3.84       4.21
direct       35566    2467          6.94      6.68       7.21
email         8892     772          8.68      8.11       9.29
```

**Step 2: can two sources be told apart?** Two overlapping intervals do not prove equality, but the absence of any overlap is a clear sign. Compare paid with organic, then referral with organic, using a test of two proportions.

```python
from statsmodels.stats.proportion import proportions_ztest
for a, b in [("paid", "organic"), ("referral", "organic")]:
    ka, na, kb, nb = g.loc[a, "orders"], g.loc[a, "sessions"], g.loc[b, "orders"], g.loc[b, "sessions"]
    z, p = proportions_ztest([ka, kb], [na, nb])
    print(f"{a} against {b}: difference {(ka / na - kb / nb) * 100:+.2f} point | z = {z:.2f} | p = {p:.4f}")
```
<!--output-->
```text
paid against organic: difference -1.01 point | z = -5.99 | p = 0.0000
referral against organic: difference -0.26 point | z = -0.98 | p = 0.3292
```

**Reading the result.** Paid converts 1.01 points less than organic: the difference is **highly significant**. Referral (3.76%) and organic (4.02%) have overlapping intervals, and the test gives a difference of −0.26 point with a p-value of about 0.33: we **cannot** say that they differ.

**Your turn.** Add the comparison of email with direct. What do you conclude, and what size of difference would a test have detected with 6,351 sessions?

### Application 10.2 — The funnel by device (section 10.1.3)

**Goal.** Find the step where we lose the most, according to the device.

```python
f = s.groupby("device")[["add_to_cart", "checkout_started", "ordered"]].sum()
f["sessions"] = s.groupby("device").size()
tab = pd.DataFrame({"cart_%": f["add_to_cart"] / f["sessions"] * 100,
                    "checkout_%": f["checkout_started"] / f["add_to_cart"] * 100,
                    "order_%": f["ordered"] / f["checkout_started"] * 100,
                    "conversion_%": f["ordered"] / f["sessions"] * 100}).round(2)
print(tab.to_string())
```
<!--output-->
```text
         cart_%  checkout_%  order_%  conversion_%
device                                            
desktop   14.11       57.37    58.41          4.73
mobile    14.35       57.17    58.69          4.81
tablet    14.35       56.01    60.23          4.84
```

**Reading the result.** The three devices have similar pass-through rates, and an overall conversion rate from 4.73% to 4.84%: in these data, **no step is specific to a device**. On a real website, a large gap at checkout on mobile would be the first lead to work on.

**Your turn.** Build the same table by `new_visitor`, then by source **and** device (six sources, three devices). How many cells have fewer than 500 sessions, and how does that change the reading?

### Application 10.3 — Profitability of the sources that cost money (sections 10.2.2 and 10.2.3)

**Goal.** Compute the ROAS, the ROI, the cost per order, and the customer acquisition cost.

**Step 1: spend and margin.**

```python
spend = camp.groupby("source")["spend"].sum()
g2 = w.groupby("source").agg(orders=("revenue", "size"), revenue=("revenue", "sum"),
                             margin=("margin", "sum"), new=("first_order", "sum"))
r = pd.DataFrame({"spend": spend}).join(g2)
r["cost_per_order"] = r["spend"] / r["orders"]
r["roas"] = r["revenue"] / r["spend"]                      # revenue before tax
r["roi_%"] = (r["margin"] - r["spend"]) / r["spend"] * 100
r["cac"] = r["spend"] / r["new"]
print(r[["spend", "orders", "cost_per_order", "roas", "roi_%", "new", "cac"]].round(2).to_string())
```
<!--output-->
```text
           spend  orders  cost_per_order  roas   roi_%  new      cac
source                                                              
email    8239.76     772           10.67  7.51  180.23   42   196.18
paid    42374.19     535           79.20  1.04  -60.69   32  1324.19
social  22528.77     329           68.48  1.28  -50.69   23   979.51
```

**Step 2: the value of a customer.** We compare the CAC with the margin that a customer generates over two years: for the customers who signed up between January and September 2023, we add up the margin of their orders in the 730 days after signing up.

```python
cust = pd.read_csv(os.path.join(O.D, "customers.csv"), parse_dates=["signup_date"])
nv = cust[(cust["signup_date"] >= "2023-01-01") & (cust["signup_date"] < "2023-10-01")]
mm = m.merge(nv[["customer_id", "signup_date"]], on="customer_id")
mm = mm[mm["order_date"] < mm["signup_date"] + pd.Timedelta(days=730)]
value = round(mm["margin"].sum() / len(nv), 1)
print(len(nv), "customers | margin over 24 months per customer: $" + str(value),
      "| orders per customer:", round(len(mm) / len(nv), 2))
```
<!--output-->
```text
515 customers | margin over 24 months per customer: $149.1 | orders per customer: 4.9
```

**Reading the result.** A customer who signed up in 2023 brought in on average **\$149.1 of margin** in 730 days, with 4.9 orders. The CAC of email (\$196) is one third higher; that of paid advertising (\$1,324) and of social media (\$980) is **six to nine times** the value of the customer. But only 345 orders are first orders: the CAC charges all the spend to new customers, which inflates it. Neither the CAC nor the cost per order (\$79) says what the advertising **caused**: **only a test** can.

**Your turn.** Recompute the ROI of paid advertising **month by month**. In which months is it least bad? Does this result come from the spend, the season, or chance?

### Application 10.4 — Attribution and control group (sections 10.2.5 and 10.2.6)

**Goal.** See how the attribution model moves the credit around, then measure what is incremental, with its uncertainty.

**Step 1: compare four models** on 4,000 **made-up** journeys.

```python
journeys = O.made_up_journeys(4000)
cred = pd.DataFrame({mo: O.attribution(journeys, mo) for mo in ["last click", "first click", "linear",
                                                                "U-shaped"]}).mul(100).round(1)
print(cred.loc[["direct", "email", "organic", "paid", "social", "referral"]].to_string())
```
<!--output-->
```text
          last click  first click  linear  U-shaped
direct          40.8         16.6    26.5      27.7
email           24.6         11.6    19.0      18.5
organic         17.8         25.5    22.6      22.0
paid             9.6         21.0    14.8      15.1
social           3.8         20.8    12.9      12.6
referral         3.4          4.6     4.3       4.1
```

**Step 2: the incremental effect with its interval.** In the made-up test, the difference between the purchase rates of the exposed and control groups is a difference of proportions; its uncertainty is computed as in chapter 2.

```python
t = O.holdout_test()
exp, ctl = t[t["exposed"] == 1]["purchase"], t[t["exposed"] == 0]["purchase"]
p1, p0 = exp.mean(), ctl.mean()
se = np.sqrt(p1 * (1 - p1) / len(exp) + p0 * (1 - p0) / len(ctl))
lo, hi = p1 - p0 - 1.96 * se, p1 - p0 + 1.96 * se
print(f"difference: {(p1 - p0) * 100:.2f} point | 95% interval: from {lo * 100:.2f} to {hi * 100:.2f} point")
print("estimated incremental purchases:", round((p1 - p0) * len(exp)), "| interval:",
      round(lo * len(exp)), "to", round(hi * len(exp)))
```
<!--output-->
```text
difference: 0.36 point | 95% interval: from 0.02 to 0.70 point
estimated incremental purchases: 174 | interval: 10 to 338
```

**Reading the result.** The 0.36-point difference has an interval from **0.02 to 0.70 point** (from 10 to 338 incremental purchases): it barely excludes zero, and it is **very wide**. Last click attributed 683 of them. Even the upper bound of the interval (338 purchases) remains far below.

**Your turn.** How large would the test have to be to halve the interval? (The standard error decreases as $1/\sqrt n$: to halve it, we need four times as many people **in each group**; enlarging the control group alone is hardly enough.)

### Application 10.5 — Reconciling a web analytics tool (section 10.3)

**Goal.** Measure a tool's coverage, then correct a ROAS with the right adjustment.

```python
view = O.tool_view(s)
db_site = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")]
coverage = view["ordered"].sum() / len(db_site)
print(f"website orders in the database: {len(db_site):,} "
      f"| seen by the tool: {int(view['ordered'].sum()):,} | coverage: {coverage * 100:.1f}%")
by_source = (view.groupby("source")["ordered"].sum() / s.groupby("source")["ordered"].sum() * 100).round(1)
print("coverage by source (%):", by_source.to_dict())
```
<!--output-->
```text
website orders in the database: 6,078 | seen by the tool: 4,821 | coverage: 79.3%
coverage by source (%): {'direct': 84.5, 'email': 95.3, 'organic': 76.1, 'paid': 61.7, 'referral': 66.1, 'social': 58.4}
```

**One overall adjustment, or one per source?** If we divide the orders seen by the **overall** coverage, we correct on average but not by source.

```python
spend = camp.groupby("source")["spend"].sum()
wv = view[view["order_id"].notna()].merge(m, on="order_id")
rev_seen = wv.groupby("source")["revenue"].sum()
actual = w.groupby("source")["revenue"].sum()
tab = pd.DataFrame({"actual_roas": actual / spend, "tool_roas": rev_seen / spend,
                    "roas_overall_adj": rev_seen / coverage / spend}).dropna().round(2)
print(tab.loc[["email", "social", "paid"]].to_string())
```
<!--output-->
```text
        actual_roas  tool_roas  roas_overall_adj
source                                          
email          7.51       7.14              9.01
social         1.28       0.74              0.93
paid           1.04       0.65              0.82
```

**Reading the result.** The overall adjustment gives a ROAS of **0.82** for paid advertising, for a true value of **1.04**, and of **0.93** for social media against **1.28**: we **reduce** the error, but the gap is still 21 to 27%, because coverage is not the same everywhere (about 62% for paid, 58% for social, and 95% for email in this made-up view); email, for its part, is **overestimated** (9.01 against 7.51). To correct source by source, we would need to know the coverage of each: we have it only if we can compare with an independent reference.

**Your turn.** What would the "corrected" ROAS be if we knew the coverage by source? What are the three ROAS values then?

## Exercises

### Exercise 10.1 ⭐ — A conversion rate and its interval, by hand (section 10.1.2)

A source has 2,000 sessions and 90 orders. Compute the conversion rate, the standard error, and the 95% confidence interval (normal approximation).

### Exercise 10.2 ⭐ — Reading a funnel (section 10.1.3)

Out of 10,000 sessions, 1,200 add to the cart, 600 start the checkout, and 400 order. Compute the pass-through rates and the overall conversion rate, and say where the most massive loss and the most actionable loss are.

### Exercise 10.3 ⭐⭐ — Two sources, a real difference? (section 10.1.2)

Source A: 40 orders out of 1,000 sessions. Source B: 50 orders out of 1,000 sessions. Is the 1-point difference significant at the 5% level? Same question with ten times as many sessions (400 against 500 orders). What can we conclude?

### Exercise 10.4 ⭐⭐ — The mix effect (section 10.1.5)

The website has 100,000 sessions and 5,000 orders. We add 10,000 sessions from a source that converts at 2%. Compute the new overall conversion rate and the number of orders added. Is the campaign "bad"?

### Exercise 10.5 ⭐ — ROAS and ROI (section 10.2.2)

We spend \$2,000 and attribute \$5,000 of revenue before tax to it, with a gross margin of 38% of revenue before tax. Compute the ROAS, the margin generated, and the ROI, and say whether the channel is profitable.

### Exercise 10.6 ⭐⭐ — The break-even ROAS (section 10.2.2)

Compute the minimum ROAS (before tax) needed to cover an advertising spend when the gross margin is 30%, 38%, and 45% of revenue before tax. Why can a ROAS of 2.5 be profitable for one product and ruinous for another?

### Exercise 10.7 ⭐⭐ — CAC and payback period (section 10.2.3)

We spend \$4,000 to acquire 25 new customers. A customer generates \$20 of gross margin on the first order and \$50 more on average over the next two years. Compute the CAC and the ratio of customer value to CAC, and say whether the acquisition is profitable with or without the later orders.

### Exercise 10.8 ⭐⭐⭐ — Attribution by hand (section 10.2.5)

Three purchase journeys: (social, organic, direct), (paid, email), (direct). Compute the credit of each source under last click, first click, and the linear model. Which source gains or loses the most depending on the model?

### Exercise 10.9 ⭐⭐ — A tool's coverage (section 10.3.4)

A tool sees 4,821 orders when the database has 6,078 for the website. Compute the coverage. If the tool reports \$90,000 of revenue, what estimate would you give of the actual revenue, and what assumption are you making?

### Exercise 10.10 ⭐⭐⭐ — Duplicate events (section 10.3.5)

A tool receives 6,262 "purchase" events for 6,078 distinct orders, with an average amount of \$100. By how much is the tool's revenue inflated? How can it be corrected, and what happens if the duplicates do not concern the same amounts as the other orders?

## Solutions

### Solution 10.1

Rate $p=90/2{,}000=4.5\%$; standard error $\sqrt{p(1-p)/n}=\sqrt{0.045\times0.955/2{,}000}\approx0.0046$; interval $4.5\%\pm1.96\times0.46\%$, that is, from **3.6% to 5.4%**.

```python
p, n = 90 / 2000, 2000
se = np.sqrt(p * (1 - p) / n)
print(round(p * 100, 2), round(se * 100, 3), round((p - 1.96 * se) * 100, 2), round((p + 1.96 * se) * 100, 2))
```
<!--output-->
```text
4.5 0.464 3.59 5.41
```

### Solution 10.2

Pass-through rates: $1{,}200/10{,}000=12\%$; $600/1{,}200=50\%$; $400/600\approx66.7\%$; overall conversion $400/10{,}000=4\%$. The most **massive** loss is the first one (88% of sessions add nothing); the most **actionable** is often the last: a third of those who start to pay stop.

### Solution 10.3

With 1,000 sessions: $p_A=4\%$, $p_B=5\%$, pooled proportion $4.5\%$. Standard error:

$$\sqrt{0.045\times0.955\times(2/1{,}000)}\approx0.0093.$$

So $z\approx1.08$ in absolute value, $p\approx0.28$: **not significant**. With ten times as many sessions, the standard error is divided by $\sqrt{10}$, $z\approx3.4$, and $p<0.001$: **highly significant**.

```python
from statsmodels.stats.proportion import proportions_ztest
for k, n in [([40, 50], [1000, 1000]), ([400, 500], [10000, 10000])]:
    z, p = proportions_ztest(k, n)
    print(f"z = {z:.2f}, p = {p:.4f}")
```
<!--output-->
```text
z = -1.08, p = 0.2807
z = -3.41, p = 0.0006
```

The same one-point difference is compatible with chance on 1,000 sessions and no longer is on 10,000. "Not significant" does not mean "no difference": **the sample size decides what we can conclude**.

### Solution 10.4

Orders added: $10{,}000\times2\%=200$. New conversion rate: $(5{,}000+200)/110{,}000\approx4.73\%$, against 5.00% before. The overall conversion rate **falls** by 0.27 point while orders **increase** by 200: the campaign is not "bad", it is less good than the average; its profitability is judged on its cost and its margin (section 10.2).

```python
print(round(5200 / 110000 * 100, 2), 10000 * 0.02)
```
<!--output-->
```text
4.73 200.0
```

### Solution 10.5

ROAS $=5{,}000/2{,}000=2.5$. Margin $=0.38\times5{,}000=1{,}900$ dollars. ROI $=(1{,}900-2{,}000)/2{,}000=-5\%$: the channel **loses** \$100. A ROAS of 2.5 looks good but does not cover the spend: the break-even ROAS is $1/0.38\approx2.63$.

### Solution 10.6

Break-even ROAS $=1/\text{margin rate}$: $1/0.30\approx3.33$; $1/0.38\approx2.63$; $1/0.45\approx2.22$. A ROAS of 2.5 is profitable for a product with a 45% margin (above 2.22), not enough for a product at 38% (break-even 2.63), and ruinous for a product at 30% (break-even 3.33).

```python
print([round(1 / x, 2) for x in (0.30, 0.38, 0.45)])
```
<!--output-->
```text
[3.33, 2.63, 2.22]
```

### Solution 10.7

CAC $=4{,}000/25=160$ dollars. Customer value: \$20 on the first order, \$70 in total over two years. Value/CAC ratio: $70/160\approx0.44$, so the acquisition **does not pay for itself**, even with the later orders (the payback period exceeds the two years observed); on the first order alone, the ratio is $20/160=0.125$. We would need a customer who brings in more than \$160 of margin over a lifetime, or a lower acquisition cost.

### Solution 10.8

Last click: direct 2 (journeys 1 and 3), email 1; social, organic, paid 0. First click: social 1, paid 1, direct 1; organic, email 0. Linear: journey 1 gives one third each to social, organic, and direct; journey 2 gives ½ to paid and ½ to email; journey 3 gives 1 to direct; totals: direct $1.33$, social $0.33$, organic $0.33$, paid $0.5$, email $0.5$. **Direct** gains the most with last click (2 out of 3) and the least with first click (1 out of 3); **social** and **paid** go from 0 to 1 depending on whether we look at the end or the beginning.

```python
journeys = [["social", "organic", "direct"], ["paid", "email"], ["direct"]]
for mo in ["last click", "first click", "linear"]:
    print(mo, {k: round(v * 3, 2) for k, v in O.attribution(journeys, mo).items() if v > 0})
```
<!--output-->
```text
last click {'direct': 2.0, 'email': 1.0}
first click {'direct': 1.0, 'paid': 1.0, 'social': 1.0}
linear {'direct': 1.33, 'organic': 0.33, 'paid': 0.5, 'email': 0.5, 'social': 0.33}
```

### Solution 10.9

Coverage $=4{,}821/6{,}078\approx79.3\%$. Estimate of the actual revenue: $90{,}000/0.793\approx113{,}500$ dollars, **assuming** that the orders not seen have the same average amount as the orders seen and that coverage is the same for all sources (an assumption that is false in our made-up view, where it varies from 55% to 95% depending on the source). The number is therefore a **rough estimate**, not an exact adjustment.

```python
print(round(4821 / 6078 * 100, 1), round(90000 / (4821 / 6078)))
```
<!--output-->
```text
79.3 113466
```

### Solution 10.10

The surplus of events is $6{,}262-6{,}078=184$ purchases, or 3.0%. If each event is worth \$100, the tool's revenue is inflated by **\$18,400** (3.0%). We correct it by **removing duplicates** on the order identifier, present in the event. If the duplicates concern orders of a different amount from the average (for example larger orders, because people with large carts reload the confirmation page more often), the inflation of revenue is **not** 3%: it may be higher or lower than the surplus in number. One more reason to remove duplicates by identifier rather than correct with a coefficient.

```python
ev = O.duplicate_events(s)
extra = len(ev) - ev["order_id"].nunique()
print(extra, extra * 100, round((len(ev) / ev["order_id"].nunique() - 1) * 100, 1))
```
<!--output-->
```text
184 18400 3.0
```


---

# Chapter 11: ➕ Operations and Supply Chain Analytics — exercises and applications

> 🧭 This workbook chapter goes with supplementary chapter 11 of the book. The **applications** take up, in small steps, the studies of sections 11.1 to 11.3 on the shop's data; the **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ hard) ask for calculations by hand, then code; the **solutions** are at the end. The data are **simulated** (fixed seeds), and the whole chapter is **self-contained**: the next cell loads what you need.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from scipy import stats
import tools_ch11 as O

deliv, purch, stk, prod = O.load()
print(len(deliv), "deliveries (store pickups excluded) |",
      len(purch), "purchase orders |", len(stk), "stock rows")
```
<!--output-->
```text
18047 deliveries (store pickups excluded) | 1500 purchase orders | 7300 stock rows
```


## Applications

### Application 11.1 — Delivery times, percentiles, and the on-time rate (sections 11.1.1 and 11.1.2)

**Goal.** Measure the service provided each year and see how the choice of promise changes the on-time rate.

**Step 1: times per step and per year.**

```python
by_year = deliv.groupby("year")[["preparation", "transit", "total"]].mean().round(2)
by_year["on_time_%"] = (1 - deliv.groupby("year")["late"].mean()).mul(100).round(1)
print(by_year)
```
<!--output-->
```text
      preparation  transit  total  on_time_%
year                                        
2023         1.61     4.12   5.74       72.6
2024         1.62     4.12   5.74       72.9
2025         1.60     4.14   5.74       73.0
```


The on-time rate is 72.6% in 2023 and 73.0% in 2025; the mean total time is 5.74 days in all three years: the quality of service is **stable** over three years, not deteriorating.

**Step 2: the on-time rate according to the promise.** For a promise of $p$ days, the on-time rate is the share of orders whose total time is at most $p$.

```python
for promise in (5, 6, 7, 8, 10):
    print("promise of", promise, "days:", round((deliv["total"] <= promise).mean() * 100, 1), "% on time")
```
<!--output-->
```text
promise of 5 days: 47.0 % on time
promise of 6 days: 72.8 % on time
promise of 7 days: 88.9 % on time
promise of 8 days: 96.1 % on time
promise of 10 days: 99.7 % on time
```

**Your turn.** What time should you promise so that 95% of orders arrive on time? (Think of the 95th percentile of the total time.) What is the commercial consequence of a longer promise?

*Hint: the 95th percentile of the total time is 8 days, so promising 8 days keeps at least 95% of deliveries on time (96.1% exactly). A longer promise is more reliable but less attractive; a shorter one is appealing but gets broken. It is a commercial choice informed by the distribution, not a calculation.*

### Application 11.2 — Carriers, delivery mode, and December (sections 11.1.3 and 11.1.4)

**Goal.** Compare carriers with intervals, then **standardize** to neutralize December.

**Step 1: late rates and Wilson intervals.**

```python
for name, g in deliv.groupby("carrier"):
    p, lo, hi = O.wilson(g["late"].sum(), len(g))
    print(name, len(g), round(p * 100, 1), round(lo * 100, 1), round(hi * 100, 1))
```
<!--output-->
```text
Carrier A 8107 16.4 15.6 17.2
Carrier B 6444 27.3 26.2 28.4
Carrier C 3496 51.9 50.3 53.6
```

**Step 2: direct standardization.** We compute each carrier's rate in each month, then weight it by the **monthly distribution of all shipments**: this is the rate each carrier would have if they all had the same calendar.

```python
weights = deliv["month"].value_counts(normalize=True).sort_index()
rate = deliv.pivot_table(index="month", columns="carrier", values="late", aggfunc="mean")
standardized = (rate.mul(weights, axis=0)).sum() * 100
raw = deliv.groupby("carrier")["late"].mean() * 100
print(pd.DataFrame({"raw %": raw.round(1), "standardized %": standardized.round(1)}))
```
<!--output-->
```text
           raw %  standardized %
carrier                         
Carrier A   16.4            16.3
Carrier B   27.3            27.5
Carrier C   51.9            51.8
```


The raw rates (16.4%, 27.3%, 51.9%) and the standardized ones (16.3%, 27.5%, 51.8%) differ by at most 0.2 points: the carriers' calendars are almost the same, so standardization changes practically nothing. It becomes decisive when the calendars differ (exercise 11.4).

**Your turn.** Redo the comparison by **delivery mode** (home delivery or pickup point) instead of month. Does the ranking of the carriers hold?

*Hint: `pivot_table` with `index="delivery_mode"`, as in step 2. The rates are, for home delivery, 11.4% (A), 20.2% (B), and 42.0% (C); for pickup points, 23.5%, 38.0%, and 66.9%. The ranking holds in both modes; and since the split between modes is almost the same for all carriers, the overall comparison was not distorted.*

### Application 11.3 — Damaged parcels, returns, and cost (section 11.1.5)

**Goal.** Put a figure on the damage and test whether late deliveries lead to more returns.

**Step 1: damage by carrier.**

```python
dmg = deliv.groupby("carrier")["damaged"].agg(["sum", "count"])
dmg["rate_%"] = (dmg["sum"] / dmg["count"] * 100).round(2)
print(dmg)
```
<!--output-->
```text
           sum  count  rate_%
carrier                      
Carrier A   72   8107    0.89
Carrier B   93   6444    1.44
Carrier C  147   3496    4.20
```

**Step 2: do late deliveries lead to more returns?** We link each delivery to a possible return and test whether the rates are equal with a chi-square test.

```python
ret = pd.read_csv("data/returns.csv"); lines = pd.read_csv("data/order_lines.csv")
returned = ret.merge(lines[["line_id", "order_id"]], on="line_id")["order_id"].unique()
deliv["returned"] = deliv["order_id"].isin(returned).astype(int)
tab = pd.crosstab(deliv["late"], deliv["returned"])
chi2, p, _, _ = stats.chi2_contingency(tab, correction=False)
print(tab.assign(rate=(tab[1] / tab.sum(axis=1) * 100).round(1)))
print("chi-square p-value:", round(p, 3))
```
<!--output-->
```text
returned      0     1  rate
late                       
0         10757  2387  18.2
1          4022   881  18.0
chi-square p-value: 0.766
```


The return rate is 18.2% after an on-time delivery and 18.0% after a late one; the p-value of 0.77 is large: **no detectable difference**. This does not prove that the effect is zero, but with 18,047 deliveries, a large effect would have shown.

**Your turn.** Estimate the annual cost of carrier C's damage if a damaged parcel is assumed to cost \$100. What does the \$100 become if the parcel held a product with an average margin of \$10?

*Hint: about 49 damaged parcels a year for C (147 in three years), or \$4,900 at \$100 per parcel. In terms of margin, the loss is only about \$10 per parcel if the customer is refunded and the product can still be resold; it is much higher if the product is destroyed (its purchase cost is lost too) or has to be replaced. The cost depends on the shop's policy, which must be clarified with the owner.*

### Application 11.4 — Stockouts and reorder point (sections 11.2.2 and 11.2.3)

**Goal.** Compute days of cover, stockouts, and the reorder point for three service levels.

**Step 1: cover and stockouts by product.**

```python
pp = stk.groupby("product_id").agg(d=("demand", "mean"), s=("demand", "std"),
                                   stock=("closing_stock", "mean"), out=("stockout", "mean"))
pp["cover"] = pp["stock"] / pp["d"]
print(pp[["d", "cover", "out"]].describe().loc[["mean", "min", "max"]].round(2))
```
<!--output-->
```text
         d  cover   out
mean  1.54  16.11  0.07
min   1.28  15.14  0.05
max   1.91  17.29  0.10
```

**Step 2: the reconstructed lead time and the reorder point.**

```python
L = O.reconstructed_lead_times(stk)
Lm, Ls = L.mean(), L.std(ddof=1)
results = {}
for level, z in (("90%", 1.2816), ("95%", 1.6449), ("99%", 2.3263)):
    R = np.ceil(pp["d"] * Lm + z * np.sqrt(Lm * pp["s"] ** 2 + pp["d"] ** 2 * Ls ** 2))
    results[level] = float(R.mean().round(1))
current_mean = float(stk.groupby("product_id")["reorder_point"].first().mean())
print(round(Lm, 1), round(Ls, 1), results, "| current:", round(current_mean, 1))
```
<!--output-->
```text
11.1 3.7 {'90%': 27.8, '95%': 30.6, '99%': 36.1} | current: 13.3
```


The mean lead time is 11.1 days (standard deviation 3.7). The average reorder point would be **27.8**, **30.6**, and **36.1** units for 90%, 95%, and 99% service, against **13.3** today: the current rule is **well below even the 90% level**.

**Your turn.** How many units of safety stock per product does going from 95% to 99% add? Is it proportional to the gain in service?

*Hint: about 5.5 more units per product (36.1 against 30.6) for four points of service, or 1.4 units per point; going from 90% to 95% cost only 2.8 units for five points, or about 0.6 per point. Each additional point costs more than the last: that is the effect of the long tail of the normal distribution.*

### Application 11.5 — Replaying the policy and the economic order quantity (sections 11.2.4 and 11.2.5)

**Goal.** Replay two ordering rules and measure how sensitive the economic order quantity is to the cost assumption.

**Step 1: the replay.** We compare the current rule with the 95% reorder point (`O.replay` replays the demand of 2025 with lead times drawn from the observed ones).

```python
current_rop = stk.groupby("product_id")["reorder_point"].first().to_dict()
sigma = np.sqrt(Lm * pp["s"] ** 2 + pp["d"] ** 2 * Ls ** 2)
R95 = np.ceil(pp["d"] * Lm + 1.6449 * sigma).astype(int).to_dict()
Q = {p: int(pp.loc[p, "d"] * 30) + 5 for p in pp.index}
for name, rule in (("current", current_rop), ("95%", R95)):
    r = O.replay(stk, rule, Q, L, n_rep=10)
    print(name, "| stockouts:", round(r[0] * 100, 1), "% | stock:", round(r[1], 1),
          "days | orders/year:", round(r[2], 1))
```
<!--output-->
```text
current | stockouts: 7.1 % | stock: 16.1 days | orders/year: 9.9
95% | stockouts: 1.4 % | stock: 26.1 days | orders/year: 11.0
```


The current rule gives 7.1% of stockouts for 16.1 days of stock; the 95% rule gives 1.4% for 26.1 days. (The book finds 7.0% and 1.3%: it repeats the replay 20 times, not 10.)

**Step 2: sensitivity of the economic order quantity to the ordering cost.**

```python
unit_cost = prod.set_index("product_id")["purchase_cost"].loc[pp.index]
D = pp["d"] * 365
for S in (10, 25, 50):
    qeoq = np.sqrt(2 * D * S / (0.20 * unit_cost))
    cost = (D / qeoq * S + qeoq / 2 * 0.20 * unit_cost).sum()
    print(f"S = ${S} | mean economic quantity: {qeoq.mean():.0f} units | annual cost: ${cost:,.0f}")
```
<!--output-->
```text
S = $10 | mean economic quantity: 75 units | annual cost: $3,574
S = $25 | mean economic quantity: 119 units | annual cost: $5,651
S = $50 | mean economic quantity: 168 units | annual cost: $7,992
```

**Your turn.** When the cost of an order is multiplied by 5 (from \$10 to \$50), by how much is the economic order quantity multiplied? (Think of the square root.)

*Hint: by $\sqrt{5}\approx 2.2$. The economic order quantity varies as the **square root** of the ordering cost, which makes it not very sensitive to an error on $S$.*

### Application 11.6 — The supplier scorecard (section 11.3)

**Goal.** Build the scorecard with **bootstrap** intervals (no formula) and test the stability of the ranking.

**Step 1: bootstrap interval of the mean gap.** We resample each supplier's orders with replacement.

```python
rng = np.random.default_rng(3)
card = {}
for s, g in purch.groupby("supplier"):
    gaps = g["gap_days"].values
    means = [rng.choice(gaps, len(gaps)).mean() for _ in range(2000)]
    card[s[-1]] = (gaps.mean(), np.percentile(means, 2.5), np.percentile(means, 97.5))
print(pd.DataFrame(card, index=["mean", "low", "high"]).T.round(2))
```
<!--output-->
```text
   mean   low  high
A  0.67  0.25  1.16
B  1.06  0.52  1.64
C  1.08  0.64  1.60
D  1.06  0.55  1.60
E  3.89  3.20  4.59
F  1.29  0.73  1.85
G  0.48  0.09  0.95
H  0.92  0.49  1.36
```

**Step 2: how often does each supplier come first?** At each resampling, we rank the suppliers and count how often each one is first (smallest mean gap).

```python
fr = {s[-1]: g["gap_days"].values for s, g in purch.groupby("supplier")}
winners = [min(fr, key=lambda k: rng.choice(fr[k], len(fr[k])).mean()) for _ in range(2000)]
firsts = pd.Series(winners).value_counts(normalize=True)
print(firsts.round(2).to_dict())
```
<!--output-->
```text
{'G': 0.65, 'A': 0.25, 'H': 0.04, 'B': 0.02, 'D': 0.02, 'C': 0.01, 'F': 0.0}
```


Supplier G comes first in 65% of the resamplings, A in 25%, and E in 0%: **nobody is "the best" with certainty**; the only sure thing is that E never is.

**Your turn.** Same question with the fill rate instead of the lead-time gap.

*Hint: with the fill rate, first place is shared among 7 suppliers, the most frequent one being first in only 50% of the resamplings (their fill rates differ by only a few tenths of a point), and E is first in 0% of cases: same conclusion, no certain "best" among the seven ordinary suppliers.*

## Exercises

### Exercise 11.1 ⭐ — The on-time rate according to the promise (section 11.1.2)

On the deliveries file, compute the on-time delivery rate if the shop promised 7 days, then 8 days. Compare with the rate observed for 6 days.

### Exercise 11.2 ⭐⭐ — Mean, median, and 90th percentile (section 11.1.2)

Nine deliveries took 4, 5, 5, 5, 6, 6, 6, 7, and 14 days. Compute by hand the mean, the median, and the 90th percentile (by linear interpolation), then check with NumPy. Which one would you write into a service contract?

### Exercise 11.3 ⭐ — A Wilson interval by hand (section 11.1.3)

A carrier is late on 50 shipments out of 200. Compute by hand the 95% Wilson interval of its late rate, then check with `O.wilson`.

### Exercise 11.4 ⭐⭐ — A Simpson's paradox between carriers (section 11.1.4)

Carrier X handles 100 shipments in December (80 late) and 400 in the other months (100 late). Carrier Y handles 400 shipments in December (300 late) and 100 in the other months (20 late). Compute the rates by stratum and the overall rates. Which carrier is better? Standardize with the common distribution (500 shipments in December, 500 in the other months) to conclude.

### Exercise 11.5 ⭐⭐ — Moving carrier C's shipments (section 11.1.5)

If all of carrier C's shipments were given to carrier A, how many damaged parcels and how many late deliveries would be avoided over three years (assuming A's rates do not change)? What limitation do you see in this calculation?

### Exercise 11.6 ⭐ — Cover and turnover by hand (section 11.2.1)

A product sells 2 units a day and the average stock is 36 units. Compute days of cover and turnover. What do they become if demand doubles while the stock does not change?

### Exercise 11.7 ⭐⭐ — A reorder point by hand (section 11.2.3)

A product has a daily demand with mean 2 and standard deviation 1, and a lead time with mean 9 days and standard deviation 2 days. Compute the reorder point for 90% service ($z=1.28$). What does it become if the standard deviation of the lead time is halved?

### Exercise 11.8 ⭐⭐ — The economic order quantity and an error on the cost (section 11.2.5)

A product sells 1,200 units a year; an order costs \$30, holding costs \$3 per unit per year. Compute the economic order quantity. If the ordering cost is actually \$60, by how much does the optimal quantity change, and by how much does the total cost rise if you keep the quantity computed with \$30?

### Exercise 11.9 ⭐⭐ — Two suppliers: is there a difference? (section 11.3)

Supplier X is late on 30 of its 100 orders, supplier Y on 20 of its 100. Are the two rates significantly different? How many orders per supplier would it take to detect this 10-point gap with a power of 80%?

### Exercise 11.10 ⭐⭐⭐ — A multi-criteria score and its sensitivity (section 11.3)

Build for each supplier a score from 0 to 100 based on the rate of orders 3 days late or more, the fill rate, and the standard deviation of the lead time, with weights of your choice (justify them). Vary the weights by ±20 points: which suppliers change rank? What do you recommend to the owner?

## Solutions

### Solution 11.1

```python
for promise in (6, 7, 8):
    print("promise of", promise, "days:", round((deliv["total"] <= promise).mean() * 100, 1), "% on time")
```
<!--output-->
```text
promise of 6 days: 72.8 % on time
promise of 7 days: 88.9 % on time
promise of 8 days: 96.1 % on time
```


For 6 days, **72.8%**; for 7 days, **88.9%**; for 8 days, **96.1%**. Extending the promise by one day adds 16.0 points of service (computed before rounding), and a second day only 7.2 more: the further we go into the tail of the distribution, the fewer orders there are to win back, and the gain **shrinks**.

### Solution 11.2

By hand: sum $=4+5+5+5+6+6+6+7+14=58$, mean $58/9\approx6.44$; median (5th value in order) $=6$; position of the 90th percentile $=0.9\times(9-1)=7.2$ steps after the first value, that is, between the 8th value (7) and the 9th (14): $7+0.2\times7=8.4$.

```python
d = np.array([4, 5, 5, 5, 6, 6, 6, 7, 14])
print(round(d.mean(), 2), np.median(d), round(np.percentile(d, 90), 1))
```
<!--output-->
```text
6.44 6.0 8.4
```

Write a **percentile** into the contract (for example the 90th: 8.4 days, that is, "nine orders out of ten in 9 days or less"), not the mean, which the 14-day delivery pulls upward. With only nine deliveries, though, this percentile rests on the last two values alone: a real contract needs a much longer history.

### Solution 11.3

By hand, with $p=0.25$, $n=200$, $z=1.96$, the center is

$$\frac{0.25+1.96^2/400}{1+1.96^2/200}=\frac{0.25+0.0096}{1.0192}\approx0.2547,$$

and the half-width is

$$\frac{1.96\sqrt{0.25\times0.75/200+1.96^2/(4\times200^2)}}{1.0192}\approx0.0596.$$

The interval therefore runs from about 19.5% to 31.4%.

```python
p, lo, hi = O.wilson(50, 200)
print(round(p * 100, 1), round(lo * 100, 1), round(hi * 100, 1))
```
<!--output-->
```text
25.0 19.5 31.4
```

### Solution 11.4

```python
x = {"Dec": (100, 80), "other": (400, 100)}           # (shipments, late)
y = {"Dec": (400, 300), "other": (100, 20)}
for name, t in (("X", x), ("Y", y)):
    n = sum(v[0] for v in t.values()); k = sum(v[1] for v in t.values())
    by_stratum = {s: round(v[1] / v[0] * 100) for s, v in t.items()}
    std = 0.5 * t["Dec"][1] / t["Dec"][0] + 0.5 * t["other"][1] / t["other"][0]
    print(name, by_stratum, "overall:", round(k / n * 100), "% | standardized:", round(std * 100, 1), "%")
```
<!--output-->
```text
X {'Dec': 80, 'other': 25} overall: 36 % | standardized: 52.5 %
Y {'Dec': 75, 'other': 20} overall: 64 % | standardized: 47.5 %
```


By stratum, X is **worse** than Y (80% late against 75% in December, 25% against 20% in the other months). Yet overall, X looks **much better** (36% against 64%): this is a Simpson's paradox, because Y mostly handled the shipments of December, a difficult month. Standardized on the same distribution, X is at 52.5% and Y at 47.5%: **Y is the better carrier**, and the overall ranking was misleading.

### Solution 11.5

```python
n_c = int((deliv["carrier"] == "Carrier C").sum())
a = deliv[deliv["carrier"] == "Carrier A"]; c = deliv[deliv["carrier"] == "Carrier C"]
damaged = c["damaged"].sum() - n_c * a["damaged"].mean()
late = c["late"].sum() - n_c * a["late"].mean()
print(n_c, round(damaged), round(late))
```
<!--output-->
```text
3496 116 1243
```


On carrier C's 3,496 shipments, about **116 damaged parcels** and **1,243 late deliveries** would be avoided. Limitations: carrier A **may not have the capacity** to absorb this volume (its performance could drop); its rates are measured on its current shipments, which may differ from C's; and A's price may be higher: the **full cost** (transport, damage, service) would have to be compared.

### Solution 11.6

Cover $=36/2=18$ days; turnover $=365/18\approx20.3$ times a year. If demand doubles while the stock does not change, cover falls to $36/4=9$ days and turnover rises to about 40.6: the stock is "more efficient", but **far more exposed to a stockout**, since it lasts half as long.

### Solution 11.7

By hand: $\sigma_{DL}=\sqrt{9\times1^2+2^2\times2^2}=\sqrt{9+16}=5$; safety stock $=1.28\times5=6.4$; demand during the lead time $=2\times9=18$; $R=18+6.4=24.4$, or 25 units. With $\sigma_L=1$: $\sigma_{DL}=\sqrt{9+4}\approx3.61$, safety stock $\approx4.6$, $R\approx22.6$, or 23 units.

```python
for sL in (2, 1):
    s = np.sqrt(9 * 1 + 2 ** 2 * sL ** 2)
    print(sL, round(s, 2), round(1.28 * s, 1), round(18 + 1.28 * s, 1))
```
<!--output-->
```text
2 5.0 6.4 24.4
1 3.61 4.6 22.6
```

Halving the uncertainty on the **lead time** reduces the safety stock from $6.4$ to $4.6$, or about 28%: a supplier's lack of reliability is paid for in stock.

### Solution 11.8

By hand: $Q^{*}=\sqrt{2\times1200\times30/3}=\sqrt{24{,}000}\approx155$. With $S=60$: $Q^{*}=\sqrt{2\times1200\times60/3}=\sqrt{48{,}000}\approx219$, that is, $\sqrt2$ times more. Keeping $Q=155$ when the optimum is 219 costs

$$\frac{1200}{155}\times60+\frac{155}{2}\times3\approx 464.5+232.5=697\text{ dollars},$$

against $\sqrt{2\times1200\times60\times3}\approx657$ dollars at the optimum: only **6% more**, even though the true ordering cost is twice the one used in the calculation.

```python
f = lambda q, S: 1200 / q * S + q / 2 * 3
q30, q60 = np.sqrt(2 * 1200 * 30 / 3), np.sqrt(2 * 1200 * 60 / 3)
print(round(q30, 1), round(q60, 1), round(f(155, 60)), round(f(q60, 60)))
```
<!--output-->
```text
154.9 219.1 697 657
```

### Solution 11.9

```python
from statsmodels.stats.proportion import proportions_ztest, proportion_confint, proportion_effectsize
from statsmodels.stats.power import NormalIndPower
z, pv = proportions_ztest([30, 20], [100, 100])
size = NormalIndPower().solve_power(proportion_effectsize(0.30, 0.20), power=0.8, alpha=0.05)
print("z =", round(z, 2), "| p-value =", round(pv, 3), "| orders per supplier:", round(size))
for k in (30, 20):
    print(k, "late out of 100:", [round(v, 3) for v in proportion_confint(k, 100, method="wilson")])
```
<!--output-->
```text
z = 1.63 | p-value = 0.102 | orders per supplier: 292
30 late out of 100: [0.219, 0.396]
20 late out of 100: [0.133, 0.289]
```


The statistic is 1.63 and the p-value 0.102: **not significant** at the 5% level. This does not show that the suppliers are equal, only that these data cannot settle the question. It would take about **292 orders per supplier** to detect a 10-point gap with 80% power: three times what we have. The moral: with a hundred orders each, you usually cannot separate two suppliers that differ by ten points.

### Solution 11.10

As an example, we start from 40/40/20 (punctuality and quantity first, because they are what empties the shelves; regularity as a complement), then move the weights.

```python
purch["late_3d"] = (purch["gap_days"] >= 3).astype(int)
by_s = purch.groupby("supplier")
crit = pd.DataFrame({"late": by_s["late_3d"].mean(), "fill": by_s["fill_rate"].mean(),
                     "reg": by_s["actual_days"].std()})
scaled = (crit - crit.min()) / (crit.max() - crit.min())
norm = scaled.assign(late=1 - scaled["late"], reg=1 - scaled["reg"])      # 1 = best, 0 = worst
ranks = {}
for w in ((0.4, 0.4, 0.2), (0.6, 0.2, 0.2), (0.2, 0.6, 0.2), (0.2, 0.2, 0.6)):
    score = (norm @ pd.Series(w, index=norm.columns) * 100).round(0)
    ranks[str(w)] = score.rank(ascending=False).astype(int)               # ties share a rank
print(pd.DataFrame(ranks).T.rename(columns=lambda s: s[-1]))
```
<!--output-->
```text
supplier         A  B  C  D  E  F  G  H
(0.4, 0.4, 0.2)  3  5  4  7  8  5  1  2
(0.6, 0.2, 0.2)  4  4  4  7  8  6  1  2
(0.2, 0.6, 0.2)  3  6  5  7  8  4  1  2
(0.2, 0.2, 0.6)  3  6  4  7  8  4  1  2
```


Supplier E is at rank 8 whatever the weights: it is **always last**. Among the others, the same supplier can move by **2 ranks** depending on the weights (and the standard deviation of the actual lead time also mixes in the promised times: computed on the gap, regularity would give yet other ranks, section 11.3.4). Recommendation: **treat E separately** (an improvement plan or a replacement; in the meantime, an adapted safety stock, section 11.2.3), and do not invent a ranking among the other seven, whose differences are within the noise; if the owner wants a score, give it to her with the weights **she** chooses, and publish the intervals.


---

# Chapter 12: ➕ HR Analytics — exercises and applications

> 🧭 This workbook chapter goes with supplementary chapter 12 of the book. The **applications** take up, in small steps, the studies of sections 12.1 to 12.3 on the shop's data; the **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ hard) ask for calculations by hand, then code; the **solutions** are at the end. The data are **simulated** (fixed seeds) and **small** (245 rows, 20 departures): keep that size in mind. The chapter is **self-contained**.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
import tools_ch12 as O

ey, dep, emp = O.load()
print(len(ey), "employee-years |", ey["employee_id"].nunique(), "employees |",
      int(ey["left_during_year"].sum()), "departures")
```
<!--output-->
```text
245 employee-years | 64 employees | 20 departures
```


## Applications

### Application 12.1 — Turnover, interval, and reasons (sections 12.1.1 to 12.1.3)

**Goal.** Compute the turnover rates by year with their exact interval, then isolate voluntary turnover.

**Step 1: by year.**

```python
rows = []
for year, g in ey.groupby("year"):
    k, E = int(g["left_during_year"].sum()), len(g)
    t, low, high = O.poisson_ci(k, E)
    rows.append((year, E, k, round(t * 100, 1), round(low * 100, 1), round(high * 100, 1)))
cols = ["year", "headcount", "departures", "rate %", "low", "high"]
print(pd.DataFrame(rows, columns=cols).to_string(index=False))
```
<!--output-->
```text
 year  headcount  departures  rate %  low  high
 2021         47           5    10.6  3.5  24.8
 2022         48           5    10.4  3.4  24.3
 2023         50           2     4.0  0.5  14.4
 2024         52           4     7.7  2.1  19.7
 2025         48           4     8.3  2.3  21.3
```

**Step 2: voluntary turnover.** We keep only the resignations.

```python
res = dep[dep["reason"] == "resignation"]
k = len(res); E = len(ey)
t, low, high = O.poisson_ci(k, E)
print(k, "resignations | rate:", round(t * 100, 1),
      "% [", round(low * 100, 1), ";", round(high * 100, 1), "]")
```
<!--output-->
```text
14 resignations | rate: 5.7 % [ 3.1 ; 9.6 ]
```


There are 14 resignations, or a voluntary turnover rate of 5.7% (interval from 3.1% to 9.6%).

**Your turn.** Do the intervals of 2021 and 2023 overlap? What do you conclude about the apparent drop in 2023?

*Hint: yes, the upper bound of 2023 (14.4%) is well above the lower bound of 2021 (3.5%). The drop of 2023 is compatible with chance; it would take more departures to confirm it.*

### Application 12.2 — Comparing teams, and absenteeism (sections 12.1.4 and 12.1.5)

**Goal.** Compute the rates by site, then relate absences to overtime.

**Step 1: by site, with intervals.**

```python
for site, g in ey.groupby("site"):
    t, low, high = O.poisson_ci(int(g["left_during_year"].sum()), len(g))
    print(site, len(g), "person-years |", round(t * 100, 1),
          "% [", round(low * 100, 1), ";", round(high * 100, 1), "]")
```
<!--output-->
```text
Head office 30 person-years | 13.3 % [ 3.6 ; 34.1 ]
Shop 155 person-years | 7.7 % [ 4.0 ; 13.5 ]
Warehouse 60 person-years | 6.7 % [ 1.8 ; 17.1 ]
```

**Step 2: absenteeism and overtime.**

```python
slope, intercept = np.polyfit(ey["monthly_overtime_hours"], ey["absence_days"], 1)
r, p = stats.pearsonr(ey["monthly_overtime_hours"], ey["absence_days"])
print("slope:", round(slope, 2), "days per overtime hour | correlation:", round(r, 2), "| p:", f"{p:.0e}")
```
<!--output-->
```text
slope: 0.47 days per overtime hour | correlation: 0.43 | p: 2e-12
```


Each monthly overtime hour goes with **0.47 more absence days** a year (a correlation of 0.43): ten more hours go with 4.7 more absence days.

**Your turn.** Can we say that overtime *causes* the absences? What information is missing?

*Hint: no, all we have is an observed correlation. We would need to know **who** works overtime and why (understaffing, volunteering), and to follow the same people **before and after** a change in the organization.*

### Application 12.3 — Survival curve (section 12.1.6)

**Goal.** Estimate length of stay and compare two groups.

**Step 1: Kaplan-Meier.**

```python
from lifelines import KaplanMeierFitter
du = O.durations(ey, dep)
km = KaplanMeierFitter().fit(du["end"], du["left"], entry=du["entry"])
print({t: round(float(km.survival_function_at_times([t]).iloc[0]), 2) for t in (1, 3, 5, 8)})
```
<!--output-->
```text
{1: 0.9, 3: 0.73, 5: 0.53, 8: 0.44}
```

**Step 2: two groups, the shop and the other sites.**

```python
du["site"] = emp.set_index("employee_id")["site"].reindex(du.index).values
for name, mask in (("Shop", du["site"] == "Shop"), ("Other sites", du["site"] != "Shop")):
    d_ = du[mask]
    k = KaplanMeierFitter().fit(d_["end"], d_["left"], entry=d_["entry"])
    ci = k.confidence_interval_
    low, high = (ci[ci.index <= 5].iloc[-1] * 100).round()
    s5 = float(k.survival_function_at_times([5]).iloc[0]) * 100
    print(name, len(d_), "| stays 5 years:", round(s5), "% [", int(low), ";", int(high), "]")
```
<!--output-->
```text
Shop 38 | stays 5 years: 56 % [ 32 ; 74 ]
Other sites 26 | stays 5 years: 45 % [ 18 ; 69 ]
```


At five years, 56% of the shop's employees and 45% of those at the other sites are still there; the log-rank test (`lifelines.statistics.logrank_test`), which compares two whole curves, gives a p-value of 0.69. This test ignores left truncation; a Cox model, which takes it into account, gives 0.70: same conclusion.

**Your turn.** Are these two curves different? What would a headcount ten times larger change?

*Hint: with a p-value of 0.69, we cannot claim a difference, and the two intervals overlap widely. A headcount ten times larger would divide the width of the intervals by about three (the square root of ten): a gap of eleven points like this one would only just become detectable, a gap of a few points still would not.*

### Application 12.4 — Raw gap, adjusted gap, compa-ratio (section 12.2)

**Goal.** Measure the pay gap between women and men before and after adjustment, and read the compa-ratios.

**Step 1: raw, over all five years.**

```python
raw = ey.groupby("gender")["monthly_gross_salary"].mean()
print(raw.round(0).to_dict(), "| raw gap:", round((raw["F"] / raw["M"] - 1) * 100, 1), "%")
```
<!--output-->
```text
{'F': 2147.0, 'M': 2235.0} | raw gap: -3.9 %
```

**Step 2: adjusted, with standard errors grouped by employee.**

```python
formula = "np.log(monthly_gross_salary) ~ C(gender, Treatment('M')) + C(job) + tenure + C(year)"
m = smf.ols(formula, data=ey).fit(cov_type="cluster", cov_kwds={"groups": ey["employee_id"]})
key = "C(gender, Treatment('M'))[T.F]"
gap, lo, hi = [(np.exp(v) - 1) * 100 for v in (m.params[key], *m.conf_int().loc[key])]
print("adjusted gap:", round(gap, 1), "% [", round(lo, 1), ";", round(hi, 1), "]")
```
<!--output-->
```text
adjusted gap: -3.8 % [ -4.5 ; -3.0 ]
```

**Step 3: the compa-ratio by job.**

```python
print(ey.groupby("job")["compa_ratio"].agg(["count", "mean", "min", "max"]).round(2))
```
<!--output-->
```text
                count  mean   min   max
job                                    
Administrative      2  1.00  1.00  1.00
Cashier            45  1.00  0.93  1.16
Logistics          60  1.00  0.90  1.12
Manager            14  1.01  0.92  1.11
Service agent      28  1.01  0.95  1.13
Shop assistant     96  1.00  0.89  1.13
```


The raw gap is 3.9% and the adjusted gap 3.8%, both to the disadvantage of women (interval of the adjusted gap: from 3.0% to 4.5%). Without grouping by employee, the interval would here be 1.08 times as wide as the grouped one, hence almost the same: in these simulated data, the random part of a salary is redrawn every year. In real data, a person who is paid a little above the others usually stays so from year to year, and the ungrouped interval would be much too narrow: always group.

**Your turn.** In jobs with fewer than five people, what do you do with the compa-ratio? What would you tell the owner about the adjusted gap?

*Hint: do **not publish** the compa-ratios of jobs with fewer than five people (they identify individuals and measure nothing). Here, "Administrative" (one person) and "Manager" (three people in 2025) would be hidden. To the owner: "for the same job and tenure, a gap of 3.8% to the disadvantage of women remains; it is a signal to examine (hiring, promotion, and negotiation policies), not proof of discrimination; our data contain neither part-time work nor any evaluation of the jobs themselves".*

### Application 12.5 — A departure model and its power (section 12.3)

**Goal.** Fit the model, evaluate its performance, then measure power by simulation.

**Step 1: fit and cross-validated AUC.**

```python
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
cols = ["monthly_overtime_hours", "compa_ratio", "promo_3y", "rating", "tenure"]
X, y = ey[cols], ey["left_during_year"]
model = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=1000))
folds = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=0)
auc = cross_val_score(model, X, y, cv=folds, scoring="roc_auc")
print(round(auc.mean(), 2), np.percentile(auc, [2.5, 97.5]).round(2))
```
<!--output-->
```text
0.53 [0.3  0.73]
```

**Step 2: power, by simulation.** We simulate 40 companies of the same size and count how many times the effect of overtime is detected.

```python
import analysis_data_a3 as G
ot = "monthly_overtime_hours"

def prepare(p):
    p = p.sort_values(["employee_id", "year"])
    median = p.groupby(["job", "year"])["monthly_gross_salary"].transform("median")
    p["compa_ratio"] = p["monthly_gross_salary"] / median
    promo = p.groupby("employee_id")["promotion"]
    p["promo_3y"] = promo.transform(lambda s: s.rolling(3, min_periods=1).max())
    return p

def detects(p):
    r = sm.Logit(p["left_during_year"], sm.add_constant(p[cols])).fit(disp=0)
    return bool(r.params[ot] > 0 and r.pvalues[ot] < 0.05)

print(sum(detects(prepare(G.hr(seed=9000 + i)[1])) for i in range(40)), "detections out of 40")
```
<!--output-->
```text
5 detections out of 40
```


The mean AUC is 0.53 (from 0.30 to 0.73 depending on the split), and the effect of overtime is detected in 5 draws out of 40.

**Your turn.** What do you answer to a management team that wants "a departure risk score for each employee"?

*Hint: with these data, nothing shows that such a score predicts better than chance (AUC close to 0.5); it would take about ten times more departures just to detect the effect of overtime reliably (exercise 12.8). Besides, an individual score raises questions of information, fairness, and use: first propose an **engagement survey** and **interviews**.*

## Exercises

### Exercise 12.1 ⭐ — Turnover by hand (section 12.1.2)

A team has 52 people during the year and records 4 departures, 3 of them resignations. Compute the turnover rate and the voluntary turnover rate.

### Exercise 12.2 ⭐⭐ — An exact Poisson interval (section 12.1.2)

For 4 departures in 52 person-years, compute the 95% Garwood interval of the rate with the chi-square quantiles ($\chi^2_{0.025;\,8}/2$ and $\chi^2_{0.975;\,10}/2$), then check with `O.poisson_ci`.

### Exercise 12.3 ⭐⭐ — Kaplan-Meier by hand (section 12.1.6)

Six employees are observed, with lengths of stay of 0.5 (left), 1 (left), 1 (still there), 2 (left), 3 (still there), and 4 years (left). Compute by hand the survival curve at each departure, then check with `lifelines`.

### Exercise 12.4 ⭐ — Absenteeism and cost (section 12.1.5)

An employee is absent 8.5 days a year on average for 218 scheduled days. Compute the absenteeism rate. If the average monthly gross salary is \$2,100, estimate the annual cost of absences for 50 people (counting only the salary, assuming absences are paid, and leaving out replacements).

### Exercise 12.5 ⭐⭐ — Raw versus adjusted on an example (section 12.2.4)

Two jobs: "A" (salary \$2,000) has 30 men and 10 women; "B" (salary \$3,000) has 10 men and 30 women. In each job, women earn 3% less than men. Compute the overall raw gap, then the gap "for the same job". What does the example show?

### Exercise 12.6 ⭐⭐ — Compa-ratio and small groups (section 12.2.5)

A job has four people with salaries of \$2,000, \$2,100, \$2,200, and \$3,500. Compute the median and the compa-ratios. What do you think of the compa-ratio of the person at \$3,500, and of publishing it?

### Exercise 12.7 ⭐⭐ — How many years of data? (section 12.3.1)

We observe about 8% of departures a year in a team of 50 people. How many years of data would it take to have 10 events per variable with 5 explanatory variables? What do you conclude?

### Exercise 12.8 ⭐⭐⭐ — Power according to size (section 12.3.4)

Simulate the power to detect the effect of overtime for one, three, and ten companies stacked together (same rules, `G.hr`). Plot or tabulate the power against the number of events.

### Exercise 12.9 ⭐⭐⭐ — Auditing a model (section 12.3.5)

Fit the model of section 12.3 and compute the mean predicted risk by gender and by site. Is gender in the model? Does a gap in risk between groups mean anything? Write a five-line recommendation to the owner.

## Solutions

### Solution 12.1

Turnover rate $=4/52\approx7.7\%$; voluntary turnover $=3/52\approx5.8\%$. With so few departures, a single departure more or less changes the rate by almost two points.

```python
print(round(4 / 52 * 100, 1), round(3 / 52 * 100, 1), round(1 / 52 * 100, 1))
```
<!--output-->
```text
7.7 5.8 1.9
```

### Solution 12.2

By hand: lower limit $=\chi^2_{0.025;\,8}/2/52=2.18/2/52\approx0.0210$; upper limit $=\chi^2_{0.975;\,10}/2/52=20.48/2/52\approx0.1969$. The interval therefore runs from about 2.1% to 19.7%.

```python
t, low, high = O.poisson_ci(4, 52)
print(round(stats.chi2.ppf(0.025, 8) / 2, 2), round(stats.chi2.ppf(0.975, 10) / 2, 2), "|",
      round(t * 100, 1), round(low * 100, 1), round(high * 100, 1))
```
<!--output-->
```text
1.09 10.24 | 7.7 2.1 19.7
```


Four departures among 52 people give a rate of 7.7% **with an interval from 2.1% to 19.7%**: the upper bound is 9 times the lower bound.

### Solution 12.3

By hand. At 0.5 years: 6 people at risk, 1 departure, $S=5/6\approx0.833$. At 1 year: 5 at risk, 1 departure (the person "still there" at 1 year leaves the risk set afterward), $S=0.833\times4/5\approx0.667$. At 2 years: 3 at risk (the durations 2, 3, and 4), 1 departure, $S=0.667\times2/3\approx0.444$. At 4 years: 1 at risk, 1 departure, $S=0.444\times0=0$.

Remark: at 1 year, the convention is to count the departures **before** the people who drop out of observation at the same duration; we therefore keep 5 people at risk.

```python
from lifelines import KaplanMeierFitter
kmf = KaplanMeierFitter().fit([0.5, 1, 1, 2, 3, 4], [1, 1, 0, 1, 0, 1])
print(kmf.survival_function_.round(3).T.to_string())
```
<!--output-->
```text
timeline     0.0    0.5    1.0    2.0    3.0  4.0
KM_estimate  1.0  0.833  0.667  0.444  0.444  0.0
```

### Solution 12.4

Absenteeism rate $=8.5/218\approx3.9\%$. One day's salary is about $2{,}100\times12/218\approx115.6$ dollars; the average absence costs $8.5\times115.6\approx983$ dollars per person per year, or about \$49,000 for 50 people. This is a **minimum** cost (it ignores replacements, lost business, and the workload shifted onto others).

```python
day = 2100 * 12 / 218
print(round(8.5 / 218 * 100, 1), round(day, 1), round(8.5 * day), round(8.5 * day * 50))
```
<!--output-->
```text
3.9 115.6 983 49128
```

### Solution 12.5

Men's average salary: job A, \$2,000 (30 men); job B, \$3,000 (10 men); average $=(30\times2000+10\times3000)/40=2250$ dollars. Women's: job A, $0.97\times2000=1940$ dollars (10 women); job B, $0.97\times3000=2910$ dollars (30 women); average $=(10\times1940+30\times2910)/40=2667.5$ dollars. The raw gap is $2667.5/2250-1\approx+18.6\%$: women seem **better paid**, whereas **for the same job** they earn 3% **less**.

```python
m_avg = (30 * 2000 + 10 * 3000) / 40
f_avg = (10 * 0.97 * 2000 + 30 * 0.97 * 3000) / 40
print(round(m_avg), round(f_avg), round((f_avg / m_avg - 1) * 100, 1), "% raw | -3% for the same job")
```
<!--output-->
```text
2250 2668 18.6 % raw | -3% for the same job
```

The example is a Simpson's paradox: the **distribution across jobs** (women are more numerous in the better-paid job) hides the gap for the same job. Hence the value of **looking at both**, raw and adjusted, and of never communicating one without the other.

### Solution 12.6

```python
s = np.array([2000, 2100, 2200, 3500])
print(np.median(s), (s / np.median(s)).round(2))
```
<!--output-->
```text
2150.0 [0.93 0.98 1.02 1.63]
```

The median is $(2100+2200)/2=2{,}150$; the compa-ratios are 0.93, 0.98, 1.02, and **1.63**. The compa-ratio of the person at \$3,500 is high but measures almost nothing: the median of four people is unstable. Above all, **publishing** this compa-ratio in a table by job **identifies** this person (their pay can be deduced from the median and the ratio): groups of fewer than five people are hidden.

### Solution 12.7

We need $10\times5=50$ events. With about $50\times0.08=4$ departures a year, it would take **12 to 13 years** of data (not to mention that headcounts and conditions change over twelve years).

```python
print(10 * 5, 50 * 0.08, round(10 * 5 / (50 * 0.08), 1))
```
<!--output-->
```text
50 4.0 12.5
```

Conclusion: with a small team, we cannot fit a reliable model with five variables; we must either **pool companies or sites**, or **reduce the model** to one or two variables (for example, overtime alone), or settle for **descriptive statistics with intervals**.

### Solution 12.8

We reuse `prepare` and `detects` from application 12.5.

```python
def stack(seed, size):
    panels = [prepare(G.hr(seed=seed + j)[1]) for j in range(size)]
    return pd.concat([p.assign(employee_id=p["employee_id"] + 1000 * j) for j, p in enumerate(panels)])

results = {}
for size in (1, 3, 10):
    samples = [stack(9500 + rep * 20, size) for rep in range(25)]
    events = np.mean([g["left_during_year"].sum() for g in samples])
    results[size] = (round(float(events)), sum(detects(g) for g in samples) / 25 * 100)
print(results)
```
<!--output-->
```text
{1: (19, 12.0), 3: (58, 36.0), 10: (190, 80.0)}
```


With one company (19 departures on average), the power is 12%; with three (58 departures), 36%; with ten (190 departures), **80%**. Power grows with the **number of events**: with so few departures among the rows, it is the departures that limit the analysis. (With only 25 repetitions, each power is known to within fifteen points or so: keep the order of magnitude.)

### Solution 12.9

```python
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
cols = ["monthly_overtime_hours", "compa_ratio", "promo_3y", "rating", "tenure"]
mod = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=1000))
mod.fit(ey[cols], ey["left_during_year"])
ey["risk"] = mod.predict_proba(ey[cols])[:, 1]
for key in ("gender", "site"):
    print((ey.groupby(key)["risk"].mean() * 100).round(1).to_dict())
```
<!--output-->
```text
{'F': 9.2, 'M': 6.9}
{'Head office': 7.9, 'Shop': 8.1, 'Warehouse': 8.4}
```


**Gender is not a variable of the model**. The mean predicted risk is 9.2% for women and 6.9% for men, and from 7.9% to 8.4% depending on the site: these gaps are **small and statistically fragile** (20 departures in all). The gap between women and men comes mostly from the compa-ratio, which is lower for women: the score reproduces the pay gap (section 12.3.5). In any case, a gap in predicted risk would mean nothing without knowing whether it corresponds to a **real** gap in departures.

A typical recommendation to the owner, in five lines: (1) *the data (245 rows, 20 departures) do not allow us to predict individual departures: the AUC is close to chance*; (2) *we therefore do not recommend an individual score*; (3) *we propose an anonymous engagement survey and systematic exit interviews*; (4) *on pay equity, an adjusted gap of about 3% to 4.5% calls for a review of the policies, with the people in charge*; (5) *any table by team of fewer than five people will be hidden*.


---

# Chapter 13: ➕ Sensitivity Analysis, Simulation, and Scenarios — exercises and applications

> 🧭 This workbook chapter extends chapter 13 of the book (supplementary). It contains **six guided applications** (the shop's income model, from its construction to the scenarios), then **ten exercises** ⭐ to ⭐⭐⭐, all with solutions. The data are **simulated** (the 20% sales tax is an example rate). The applications use the functions of `build/tools_ch13.py` (`calibrate`, `income`, `draws`...): read them, they are short.

```python
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from scipy.optimize import brentq
import tools_ch13 as O

T = O.load()                       # monthly accounts, orders, sessions, returns, deliveries...
b = O.calibrate(T)                 # baseline parameters of 2025
# the model: income after returns, in $, for given changes in the parameters
R = lambda **k: O.income(b, **k)
base = R()
print("baseline operating income (2025, after returns):", round(base), "dollars")
```
<!--output-->
```text
baseline operating income (2025, after returns): 8501 dollars
```

## Applications

### Application 13.1 — Building and checking the model (sections 13.1.1 and 13.1.2 of the book)

**Goal.** Redo a simplified version of the model by hand, compare it with the accounts, then add the returns.

**Step 1: the baseline parameters.** We start from the 2025 figures: sessions, conversions, order values, purchase cost, staff.

```python
for k in ["sessions_paid", "sessions_other", "conv_paid", "conv_other", "order_web", "n_shop",
          "order_shop",
          "n_soc", "order_soc", "unit_cost", "staff_fixed", "staff_var", "cost_per_parcel"]:
    print(f"{k:16s}", round(b[k], 4) if b[k] < 10 else round(b[k], 1))
```
<!--output-->
```text
sessions_paid    33026
sessions_other   93996
conv_paid        0.0262
conv_other       0.0555
order_web        101.6
n_shop           5442
order_shop       103.1
n_soc            1426
order_soc        102.4
unit_cost        19.1
staff_fixed      92603.8
staff_var        0.0439
cost_per_parcel  4.2001
```

**Step 2: revenue through the chain.** Website orders = sessions × conversion; revenue with tax = Σ orders × order value. We compare it with the revenue of the 2025 orders.

```python
n_web = b["sessions_paid"] * b["conv_paid"] + b["sessions_other"] * b["conv_other"]
rev_tax = n_web * b["order_web"] + b["n_shop"] * b["order_shop"] + b["n_soc"] * b["order_soc"]
print("website orders:", round(n_web), "(observed:", b["n_web"], ")")
print("revenue with tax, model:", round(rev_tax), "| revenue with tax, measured:",
      round(b["revenue_with_tax"]))
```
<!--output-->
```text
website orders: 6078 (observed: 6078 )
revenue with tax, model: 1324764 | revenue with tax, measured: 1324764
```

**Step 3: from revenue to operating income, without returns.** Complete the formula with the purchases (items × unit cost), staff, delivery, bank fees, marketing, and fixed costs, then compare with the operating income in the accounts.

```python
d = O.income(b, detail=True)
print("income before returns (model):", round(d["income_before_returns"]), "| accounts:",
      round(b["accounts_income"]))
stock = T["accounts"].loc[T["accounts"]["month"].str.startswith("2025"), "stock_change"].sum()
print("gap:", round(d["income_before_returns"] - b["accounts_income"]), "| stock change:", round(stock))
```
<!--output-->
```text
income before returns (model): 41769 | accounts: 39879
gap: 1890 | stock change: -1888
```

**Step 4: adding the returns.** The net cost is the refund before tax minus the purchase cost recovered on the items put back on sale (85%).

```python
print("refunds with tax (share of revenue):", round(b["refund_share"] * 100, 2), "%")
print("net cost of returns:", round(d["returns_cost"]), "| income after returns:", round(d["income"]))
```
<!--output-->
```text
refunds with tax (share of revenue): 6.38 %
net cost of returns: 33268 | income after returns: 8501
```

**Your turn.** Change the share of items put back on sale (`O.SHARE_BACK_IN_STOCK`, 85% by default) to 60%, then to 100%. What is the baseline income in each case? What does this gap teach you about the reliability of a model that depends on an unmeasured assumption?

### Application 13.2 — Tornado and threshold elasticity (sections 13.1.3 and 13.1.4 of the book)

**Goal.** Rank the parameters by their effect, first with uniform ranges, then with realistic ones; find the threshold elasticity.

**Step 1: the tornado.**

```python
tor, _ = O.tornado(b, O.UNIFORM_RANGES)
print(tor[["label", "low_effect", "high_effect"]].round(0).to_string(index=False))
```
<!--output-->
```text
                            label  low_effect  high_effect
                    Selling price    -33176.0      29260.0
        Purchase cost of products     32391.0     -32391.0
                  Items per order    -15868.0      15868.0
    Footfall in the physical shop    -13639.0      13639.0
       Website traffic (sessions)    -12038.0      12038.0
          Website conversion rate    -12038.0      12038.0
             Return rate (points)     10435.0     -10435.0
Fixed costs (rent, base staff...)     10210.0     -10210.0
         Delivery cost per parcel      6304.0      -6304.0
           Cost of a paid session      4278.0      -2852.0
```

**Step 2: the same parameters, with realistic ranges** (drawn from the data, or declared as assumptions).

```python
tor2, _ = O.tornado(b, O.REALISTIC_RANGES)
print(tor2[["label", "range", "amplitude"]].round(3).to_string(index=False))
print("uniform ranking:", list(tor["parameter"][:4]), "| realistic ranking:",
      list(tor2["parameter"][:4]))
```
<!--output-->
```text
                            label  range  amplitude
                    Selling price  0.050  33176.337
        Purchase cost of products  0.030  19434.885
       Website traffic (sessions)  0.060   7222.519
                  Items per order  0.021   6664.568
    Footfall in the physical shop  0.040   5455.562
          Website conversion rate  0.044   5296.514
             Return rate (points)  0.400   2087.042
Fixed costs (rent, base staff...)  0.010   2041.988
           Cost of a paid session  0.100   1901.288
         Delivery cost per parcel  0.050   1575.876
uniform ranking: ['price', 'purchase_cost', 'order_size', 'footfall'] | realistic ranking: ['price', 'purchase_cost', 'traffic', 'order_size']
```

**Step 3: what is 1% worth?** The effect of +1% on each parameter, in dollars.

```python
one = {k: round(R(**{k: 0.01}) - base) for k in ["price", "purchase_cost", "order_size", "traffic",
                                                 "conv",
                                                 "footfall", "fixed", "delivery", "ad_cost"]}
one["returns_pts (1 point)"] = round(R(returns_pts=1.0) - base)
print(one)
```
<!--output-->
```text
{'price': 6145, 'purchase_cost': -6478, 'order_size': 3174, 'traffic': 1204, 'conv': 1204, 'footfall': 1364, 'fixed': -2042, 'delivery': -315, 'ad_cost': -169, 'returns_pts (1 point)': -5218}
```

**Step 4: the threshold elasticity.** From what elasticity does a 5% price cut stop hurting operating income?

```python
threshold = brentq(lambda e: R(price=-0.05, elasticity=e) - base, 0.1, 15)
print("threshold elasticity:", round(threshold, 2))
print({e: round(R(price=-0.05, elasticity=e) - base) for e in (0.6, 1.2, 1.8, 3.0, 4.0)})
```
<!--output-->
```text
threshold elasticity: 3.61
{0.6: -40834, 1.2: -33176, 1.8: -25279, 3.0: -8737, 4.0: 5847}
```

**Your turn.** Change a range of your choice in `REALISTIC_RANGES` (for example `price` at ±2%) and read the ranking again. What does it say about the difference between a **decision** (the price) and an **uncertainty** (the traffic)?

### Application 13.3 — The distributions of the simulation and a first Monte Carlo (sections 13.2.1 to 13.2.3 of the book)

**Goal.** Justify the distributions with the data, then simulate next year.

**Step 1: the monthly variability of conversion and order value.**

```python
x = T["lines"].merge(T["orders"][["order_id", "order_date", "channel"]], on="order_id")
x = x[x["order_date"] >= "2025-01-01"]
w = T["sessions"].assign(m=lambda d: d["date"].str[:7])
cs = x[x["channel"] == "Website"].assign(m=lambda d: d["order_date"].str[:7])
cs = cs.groupby("m").agg(rev=("amount", "sum"), n=("order_id", "nunique"))
cs["conv"] = cs["n"] / w.groupby("m").size(); cs["order_value"] = cs["rev"] / cs["n"]
for name in ["conv", "order_value"]:
    monthly = cs[name].std() / cs[name].mean()
    print(name, "monthly variation:", round(monthly * 100, 1), "% | of the annual average:",
          round(monthly / np.sqrt(12) * 100, 1), "%")
```
<!--output-->
```text
conv monthly variation: 15.4 % | of the annual average: 4.4 %
order_value monthly variation: 7.2 % | of the annual average: 2.1 %
```

**Step 2: 2,000 draws of next year, prices indexed by 3%.**

```python
P = O.PARAMS_NEXT_YEAR
sims = O.draws(2000, seed=7, params=P)
res = O.income_fast(b, sims, price=0.03)
print("median:", round(np.median(res)), "| 10%:", round(np.quantile(res, 0.1)), "| 90%:",
      round(np.quantile(res, 0.9)),
      "| loss:", round((res < 0).mean() * 100, 1), "%")
```
<!--output-->
```text
median: 17480 | 10%: -12044 | 90%: 47433 | loss: 22.2 %
```

**Step 3: which parameters explain the variance?** A regression of the standardized income on the standardized parameters.

```python
names = list(P)
X = np.column_stack([sims[k] for k in names])
Xs = (X - X.mean(0)) / X.std(0)
rs = (res - res.mean()) / res.std()
beta = np.linalg.lstsq(Xs, rs, rcond=None)[0]
print((pd.Series(beta ** 2, index=names).sort_values(ascending=False) * 100).round(1).to_string())
```
<!--output-->
```text
purchase_cost    66.9
traffic          10.3
order_size        8.9
footfall          5.4
conv              5.3
returns_pts       0.9
fixed             0.8
ad_cost           0.5
delivery          0.4
```

**Your turn.** Replace the standard deviation of the purchase cost (3%) with 5%, then with 1%. What happens to the probability of a loss? What do you conclude for the owner: should you discuss the distribution of the purchase cost or that of the traffic?

### Application 13.4 — Stability and dependence (sections 13.2.4 and 13.2.5 of the book)

**Goal.** Measure how many draws are enough, then the effect of a correlation between traffic and conversion.

**Step 1: spread of the median by number of draws (10 seeds).**

```python
for n in (100, 1000, 10000):
    med = [np.median(O.income_fast(b, O.draws(n, seed=s, params=P), price=0.03)) for s in range(10)]
    print(f"{n:,} draws: spread of the median =", round(max(med) - min(med)), "dollars")
```
<!--output-->
```text
100 draws: spread of the median = 7912 dollars
1,000 draws: spread of the median = 3090 dollars
10,000 draws: spread of the median = 1205 dollars
```

**Step 2: correlation between traffic and conversion.**

```python
for rho in (-0.5, 0.0, 0.5):
    r = O.income_fast(b, O.draws(10000, seed=1, rho=rho, params=P), price=0.03)
    print(f"rho = {rho:+.1f}: standard deviation {r.std():8.0f} dollars | loss {100 * (r < 0).mean():.1f}%")
```
<!--output-->
```text
rho = -0.5: standard deviation    23018 dollars | loss 22.1%
rho = +0.0: standard deviation    23926 dollars | loss 22.6%
rho = +0.5: standard deviation    24816 dollars | loss 23.1%
```

**Step 3: a strong dependence, just to see.** We force a correlation of −0.9: what happens to the standard deviation? And with +0.9?

```python
for rho in (-0.9, 0.9):
    r = O.income_fast(b, O.draws(10000, seed=1, rho=rho, params=P), price=0.03)
    print(f"rho = {rho:+.1f}: standard deviation {r.std():8.0f} dollars")
```
<!--output-->
```text
rho = -0.9: standard deviation    22277 dollars
rho = +0.9: standard deviation    25527 dollars
```

**Your turn.** Why is the effect of the correlation so modest in this model? (Hint: look at the purchase cost's share of the variance in application 13.3.)

### Application 13.5 — Scenarios and what-ifs (sections 13.3.1 and 13.3.2 of the book)

**Goal.** Compute three scenarios, place them in the simulated distribution, then put figures on two what-ifs from the data.

**Step 1: three coherent scenarios.**

```python
res_sc = {k: O.income(b, detail=True, **p) for k, p in O.SCENARIOS.items()}
for k, d in res_sc.items():
    print(f"{k:11s} orders {d['orders']:8.0f} | revenue before tax {d['revenue_before_tax']:10.0f} | "
          f"income {d['income']:9.0f} | percentile in the simulation {100 * (res < d['income']).mean():5.1f}")
```
<!--output-->
```text
central     orders    12793 | revenue before tax    1134860 | income     17979 | percentile in the simulation  51.4
pessimistic orders    11161 | revenue before tax     961002 | income    -53287 | percentile in the simulation   0.2
optimistic  orders    13724 | revenue before tax    1241183 | income     64901 | percentile in the simulation  97.9
```

**Step 2: the effect of a longer promotion, drawn from the data.** A regression gives the effect on orders; the margins per order come from the order lines.

```python
promo = O.longer_promo(T)
print({k: round(v, 3) if isinstance(v, float) else v for k, v in promo.items()})
```
<!--output-->
```text
{'uplift': 0.194, 'uplift_low': 0.148, 'uplift_high': 0.242, 'base_orders': 193, 'sale_share': 0.555, 'normal_margin': 32.542, 'sale_margin': 15.737, 'promo_margin': 23.218, 'delta': -929.054, 'uplift_threshold': 0.402}
```

**Step 3: the loss of a carrier.**

```python
t = O.carriers(T)
c = t.loc["Carrier C"]
print(t.round(3).to_string())
print("extra cost of replacement (+8%):", round(c["parcels"] * b["cost_per_parcel"] * 0.08), "dollars")
```
<!--output-->
```text
           parcels  damaged   late
carrier                           
Carrier A     3363    0.010  0.153
Carrier B     2663    0.015  0.264
Carrier C     1478    0.042  0.522
extra cost of replacement (+8%): 497 dollars
```

**Your turn.** In step 1, which scenario falls in the **middle of the simulation**? In which percentile is the pessimistic scenario, and what do you conclude about the difference between a crisis scenario and the worst year in ten?

### Application 13.6 — Options, regret, and thresholds (sections 13.3.3 and 13.3.4 of the book)

**Goal.** Compare options on the same draws, compute the regret, find the tipping points.

**Step 1: five options on the same draws.**

```python
sim = {name: O.income_fast(b, sims, **opt) for name, opt in O.OPTIONS.items()}
ref = sim["3% indexation"]
for name, v in sim.items():
    print(f"{name:36s} mean {v.mean():9.0f} | loss {100 * (v < 0).mean():5.1f}% | "
          f"beats indexation in {100 * ((v - ref) > 0).mean():5.1f}% of the draws")
```
<!--output-->
```text
Price unchanged                      mean     -1308 | loss  52.8% | beats indexation in   0.0% of the draws
3% indexation                        mean     17654 | loss  22.2% | beats indexation in   0.0% of the draws
5% increase                          mean     29552 | loss  10.5% | beats indexation in 100.0% of the draws
5% cut                               mean    -36254 | loss  93.8% | beats indexation in   0.0% of the draws
3% indexation and +20% advertising   mean      8213 | loss  36.1% | beats indexation in   0.0% of the draws
```

**Step 2: the regret table over the three scenarios.**

```python
M = pd.DataFrame({name: {s: O.income(b, **{**O.SCENARIOS[s], **opt}) for s in O.SCENARIOS}
                  for name, opt in O.OPTIONS.items()})
regret = M.rsub(M.max(axis=1), axis=0)
print(regret.max().round(0).to_string())
```
<!--output-->
```text
Price unchanged                       33237.0
3% indexation                         12807.0
5% increase                               0.0
5% cut                                70924.0
3% indexation and +20% advertising    21415.0
```

**Step 3: the tipping points.**

```python
cen = lambda **k: {**O.SCENARIOS["central"], **k}
print("rise in purchase cost that cancels the 2025 income:",
      round(brentq(lambda x: R(purchase_cost=x), -0.05, 0.2) * 100, 2), "%")
gap = lambda e: R(**cen(price=0.05, elasticity=e)) - R(**cen(price=0.03, elasticity=e))
print("elasticity at which +5% stops beating +3%:", round(brentq(gap, 0.5, 10), 2))
```
<!--output-->
```text
rise in purchase cost that cancels the 2025 income: 1.31 %
elasticity at which +5% stops beating +3%: 3.22
```

**Your turn.** Write in three sentences what you would tell the owner about the pricing policy, including a threshold. Read it again: does someone who does not know the model understand each figure?

## Exercises

### Exercise 13.1 ⭐ — A pocket model, by hand (section 13.1.1 of the book)

A website receives 20,000 sessions a month, converted at 4%. The average order value is \$100 with tax (20% sales tax included), the purchase cost is 50% of revenue before tax, delivery costs \$4 per order, and fixed costs are \$15,000 a month. (a) Compute the monthly operating income. (b) What does it become if conversion rises to 4.4% (+10%)?

### Exercise 13.2 ⭐ — A gap to explain (section 13.1.2 of the book)

A model gives an operating income of \$41,769 when the accounts say \$39,879. What is the gap, in dollars and as a percentage? Which component of the accounts could explain it? What would you do if the gap had **no** explanation at all?

### Exercise 13.3 ⭐⭐ — The contribution margin of an order (section 13.1.4 of the book)

Measure the effect of a 1% rise in traffic on operating income, count the extra website orders, and deduce what **one more website order brings in**. Check the order of magnitude by reasoning by hand (price before tax, purchase cost, delivery, bank fees, variable staff costs, net cost of returns).

### Exercise 13.4 ⭐⭐ — What range would put traffic first? (section 13.1.6 of the book)

With the realistic ranges, the purchase cost (±3%) has an amplitude of \$19,435 and traffic (±6%) of \$7,223. By how much would traffic have to vary to have the same amplitude as the purchase cost? Is this range plausible, given what you know about the monthly sessions?

### Exercise 13.5 ⭐ — A normal distribution for a cost (section 13.2.2 of the book)

The purchase cost changes by +2% on average with a standard deviation of 3%, following a normal distribution. What is the probability that the cost **falls**? Does that seem plausible to you? Suggest a distribution that avoids the problem.

### Exercise 13.6 ⭐⭐ — How many draws to be within \$500? (section 13.2.4 of the book)

The standard deviation of the simulated operating income is about \$23,900. How many draws does it take to know the **mean income** to within ±\$500, with 95% confidence? Check by simulation with 40 seeds.

### Exercise 13.7 ⭐⭐⭐ — Passing on cost increases (sections 13.2.5 and 13.3.3 of the book)

The owner suggests a rule: for each point of difference between the purchase cost and the assumption (+2%), upward or downward, prices move by 0.5 point in the same direction, on top of the 3%. Simulate this rule and compare the mean income, the standard deviation, and the probability of a loss with those of a price fixed at +3%. What does this example show about the difference between **a fixed decision** and **a decision rule**?

### Exercise 13.8 ⭐⭐ — Another carrier scenario (section 13.3.2 of the book)

Carrier C is replaced by a carrier whose cost per parcel is **20%** higher and which damages 1.5% of parcels. Compute the extra cost, the saving on damaged parcels (same refund assumption as in the book), and the net gain. From what extra replacement cost does the operation become a loser?

### Exercise 13.9 ⭐⭐ — Regret as a function of the elasticity (section 13.3.3 of the book)

Compute the operating income of four pricing options (unchanged, +3%, +5%, −5%) in the central scenario for elasticities of 0.6, 1.2, 3.0, and 4.0. Which option is best for each elasticity? Which one minimizes the largest regret?

### Exercise 13.10 ⭐⭐⭐ — The note to the owner (sections 13.3.4 and 13.3.5 of the book)

Write the one-page note: answer, evidence (one table), caveats. Require yourself to include three figures: the **probability of a loss** with indexation, the **threshold rise in the purchase cost** that cancels the 2025 operating income, and the **threshold elasticity** of the price cut. Say clearly which assumptions are not measured.

## Solutions

### Solution 13.1

```python
def mini(s=20000, c=0.04, p=100, tax=0.2, cost=0.5, fixed=15000, deliv=4):
    n = s * c
    rev = n * p / (1 + tax)
    return rev - cost * rev - deliv * n - fixed

print("baseline income:", round(mini()), "dollars | with conversion +10%:", round(mini(c=0.044)),
      "dollars | gap:", round(mini(c=0.044) - mini()), "dollars")
```
<!--output-->
```text
baseline income: 15133 dollars | with conversion +10%: 18147 dollars | gap: 3013 dollars
```

(a) 800 orders; revenue with tax \$80,000, or \$66,667 before tax; purchases \$33,333; delivery \$3,200; fixed costs \$15,000: an **operating income of \$15,133**. (b) With a 4.4% conversion, 880 orders: operating income rises to **\$18,147**, or **+\$3,013**. A useful point of view: ten percent more conversion gives 20% more operating income, because the fixed costs do not move (**operating leverage**).

### Solution 13.2

```python
d = O.income(b, detail=True)
gap = d["income_before_returns"] - b["accounts_income"]
stock = T["accounts"].loc[T["accounts"]["month"].str.startswith("2025"), "stock_change"].sum()
print(round(gap), "dollars,", round(gap / b["accounts_income"] * 100, 1),
      "% | stock change in the accounts:", round(stock), "dollars")
```
<!--output-->
```text
1890 dollars, 4.7 % | stock change in the accounts: -1888 dollars
```

The gap is **\$1,890**, or **4.7%**. To within \$2, it matches the **stock change** of the year (−\$1,888), which the model does not represent. If the gap had had **no** explanation, we would have had to **investigate before using the model**: a badly estimated parameter, a forgotten cost item, a misaligned period. A model whose gap cannot be explained must not be used for decisions.

### Solution 13.3

```python
d_orders = (b["sessions_paid"] * b["conv_paid"] + b["sessions_other"] * b["conv_other"]) * 0.01
effect = R(traffic=0.01) - base
print("effect of +1% traffic:", round(effect), "dollars | extra orders:", round(d_orders, 2),
      "| income per extra order:", round(effect / d_orders, 2), "dollars")
```
<!--output-->
```text
effect of +1% traffic: 1204 dollars | extra orders: 60.78 | income per extra order: 19.81 dollars
```

+1% traffic gives **+\$1,204** for **60.8 more orders**: one more website order brings in about **\$19.81**. By hand: an order of \$101.63 with tax is \$84.69 before tax; the purchase cost of its 2.77 items is about \$52.9; delivery costs \$4.20; bank fees and variable staff costs about \$1.5 + \$3.7; the average net cost of returns about \$2.5. What is left is around \$20, which is what the model gives: the **contribution margin** of an order is almost **a quarter of its revenue before tax**.

### Solution 13.4

We need an amplitude of \$19,435 against \$7,223 at ±6%, or **a factor of 2.7**: traffic would have to vary by about **±16%** (\$19,435 divided by \$1,204 per 1%). For the monthly sessions of 2025, the standard deviation is 18% of the mean (but much of it is seasonal): an annual gap of ±16% is **not very plausible** for a year without an exceptional event. The ranking "purchase cost before traffic" is therefore robust for the shop, which would not be true with any range whatsoever.

### Solution 13.5

```python
from scipy.stats import norm, truncnorm
print("P(fall) =", round(norm.cdf(-0.02 / 0.03), 4))
print("mean of the normal truncated at zero:",
      round(truncnorm.mean(-0.02 / 0.03, np.inf, loc=0.02, scale=0.03) * 100, 2), "%")
```
<!--output-->
```text
P(fall) = 0.2525
mean of the normal truncated at zero: 3.28 %
```

$P(X<0)=\Phi\!\left(\frac{0-0.02}{0.03}\right)=\Phi(-0.667)\approx25.25\%$: one chance in four that the purchase cost **falls**, which is hardly plausible when suppliers are announcing increases. The fix is to choose a distribution whose **change** $\Delta$ is never negative: a **triangular** distribution between 0% and a maximum, a log-normal distribution on $\Delta$ itself, or a normal distribution truncated at zero. Two pitfalls: a log-normal distribution on the factor $1+\Delta$ is not enough (it forbids a negative cost, not a fall); and truncating moves the mean, here from 2% to 3.3%, so the parameters must be readjusted. The main thing is to **write down** why.

### Solution 13.6

```python
sigma = 23926
print("n =", round((1.96 * sigma / 500) ** 2))
P = O.PARAMS_NEXT_YEAR
means = [O.income_fast(b, O.draws(8800, seed=s, params=P), price=0.03).mean() for s in range(40)]
print("standard deviation of the mean over 40 seeds:", round(np.std(means)), "dollars | 95% half-width:",
      round(1.96 * np.std(means)), "dollars")
```
<!--output-->
```text
n = 8797
standard deviation of the mean over 40 seeds: 274 dollars | 95% half-width: 537 dollars
```

The standard error of the mean of $n$ draws is $\sigma/\sqrt n$; for it to equal $500/1.96$, we need $n=(1.96\sigma/500)^2\approx$ **8,797 draws**. The simulation with 8,800 draws and 40 seeds gives a standard deviation of the mean of \$274, hence a 95% half-width of about \$537: in line with the precision we wanted (40 seeds give only an estimate of this standard deviation). This precision is that of the **calculation**: it says nothing about the uncertainty of next year's income, which remains measured by the \$23,900.

### Solution 13.7

```python
P = O.PARAMS_NEXT_YEAR
sims = O.draws(10000, seed=1, params=P)
fixed_price = O.income_fast(b, sims, price=0.03)
rule = O.income_fast(b, sims, price=0.03 + 0.5 * (sims["purchase_cost"] - 0.02))
for name, v in (("price fixed at +3%", fixed_price), ("pass-through rule", rule)):
    print(f"{name:20s} mean {v.mean():7.0f} | standard deviation {v.std():7.0f} | loss {100 * (v < 0).mean():.1f}%")
```
<!--output-->
```text
price fixed at +3%   mean   18213 | standard deviation   23926 | loss 22.6%
pass-through rule    mean   18302 | standard deviation   17204 | loss 14.2%
```

The mean income is almost the same (\$18,213 against \$18,302), but the **standard deviation drops from \$23,926 to \$17,204** and the probability of a loss from **22.6% to 14.2%**. A **decision rule** ("I pass on half of the cost changes") **reduces the risk** without lowering the mean, because it moves the price **in the same direction** as the cost: the effect of one offsets part of the effect of the other. It is a deliberate correlation between an uncertain parameter and a decision. A fixed price does not take advantage of this information. (The rule assumes that the actual cost is known when prices are set. The model also assumes that the elasticity stays the same: a price that moves can unsettle customers too, which the model ignores.)

### Solution 13.8

```python
t = O.carriers(T); c = t.loc["Carrier C"]
extra_cost = c["parcels"] * b["cost_per_parcel"] * 0.20
avoided = c["parcels"] * (c["damaged"] - 0.015)
saving = avoided * b["order_web"] / (1 + O.SALES_TAX)
print("extra cost:", round(extra_cost), "| damaged parcels avoided:", round(avoided, 1),
      "| saving:", round(saving), "| net gain:", round(saving - extra_cost))
print("maximum extra replacement cost:",
      round(saving / (c["parcels"] * b["cost_per_parcel"]) * 100, 1), "%")
```
<!--output-->
```text
extra cost: 1242 | damaged parcels avoided: 39.8 | saving: 3373 | net gain: 2132
maximum extra replacement cost: 54.3 %
```

Extra cost of 20%: **\$1,242**; damaged parcels avoided: 1,478 × (4.2% − 1.5%) ≈ **39.8**; saving (refund before tax of an average order): **\$3,373**; **net gain: \$2,132**. The operation stays a winner as long as the extra replacement cost is below about **54%** (\$3,373 divided by \$6,208, the current delivery cost of Carrier C's parcels). This is a **tipping point** that can be presented to the owner, with the reminder that the assumption "each damaged parcel is refunded in full" is debatable.

### Solution 13.9

```python
opts = {"Price unchanged": 0.0, "3% indexation": 0.03, "5% increase": 0.05, "5% cut": -0.05}
tab = pd.DataFrame({e: pd.Series({k: R(**{**O.SCENARIOS["central"], "price": v,
                                          "elasticity": e}) for k, v in opts.items()})
                    for e in (0.6, 1.2, 3.0, 4.0)})
print(tab.round(0).astype(int).to_string())
regret = tab.rsub(tab.max(axis=0), axis=1)
print("best option by elasticity:", tab.idxmax().to_dict())
print("largest regret by option:", regret.max(axis=1).round(0).astype(int).to_dict())
```
<!--output-->
```text
                   0.6    1.2    3.0    4.0
Price unchanged  -1079  -1079  -1079  -1079
3% indexation    23373  17979   2359  -5966
5% increase      39238  29928   3579 -10090
5% cut          -43717 -36224 -12309   1962
best option by elasticity: {0.6: '5% increase', 1.2: '5% increase', 3.0: '5% increase', 4.0: '5% cut'}
largest regret by option: {'Price unchanged': 40317, '3% indexation': 15865, '5% increase': 12052, '5% cut': 82955}
```

The **5% increase** is best for elasticities of 0.6, 1.2, and 3.0; for 4.0 (beyond all the thresholds), it is the **5% cut**. The largest regret is **\$12,052** for the 5% increase, **\$15,865** for the indexation, \$40,317 for the unchanged price, and \$82,955 for the cut: the 5% increase **minimizes the largest regret** even when high elasticities are covered. We also see that the **recommendation changes only beyond an elasticity of 3.2**: as long as you do not believe in such a value, the increase dominates in this model.

### Solution 13.10

Elements of an answer (an acceptable note contains these three figures, each with its sentence).

- **Probability of a loss with 3% indexation: 22.6%** (10,000 draws, median \$17,834, 80% interval from −\$11,755 to \$49,067). "If our assumptions are right, we have a little more than one chance in five of losing money next year."
- **Purchase cost threshold: +1.31%.** "A 1.3% rise that is not passed on cancels the 2025 operating income."
- **Threshold elasticity of the 5% cut: 3.6.** "Cutting prices pays off only if each 1% cut brings in more than 3.6% extra orders."
- **Caveats**: the model assumes a constant elasticity (not measured), six distributions out of nine are assumptions, returns do not appear in the simulated income statement and are added by the model, the figures are orders of magnitude.
- **Recommendation**: index prices, test a larger increase on a few products (A/B test), secure the purchase cost.

A good note puts the **answer at the top**, the **table** in the middle of the page, and the **caveats** at the bottom, and uses no word the owner would not understand (no "draw" or "percentile" without an explanation).


---

# Volume project and self-assessment — exercises and applications

> 🧭 This chapter of the workbook closes Volume III. It contains **the volume project**: answering a real business question **from end to end**, from the owner's question to a recommendation backed by numbers, by way of exploration, a regression, a counterfactual, uncertainty, and a sensitivity analysis; then the **self-assessment** (forty questions). It needs no new ideas: each step relies on a chapter of the book.

## Volume project

### P.1 The question and the brief

The owner writes to you: "*We run promotions three times a year (winter sales, summer sales, and Black Friday week). Sales go up, and people tell me it is a success. I would like to know whether these promotions really **make us money**, and whether I should run them again, exactly as they are, next year.*"

Before any calculation, you **rephrase the question** (book, introduction and 6.1): "making money" is not "selling more". The testable question is:

> **On promotion days, is the gross margin higher than the one we would have made without the promotion?**

It implies a **counterfactual** (what would have happened without the promotion) that nobody will ever see: you will have to **estimate** it, and say with how much uncertainty. The method follows seven steps, each relying on a chapter of the book:

| Step | Question | Chapter of the book |
|---|---|---|
| P.2 Explore | What do promotion days look like? Is the raw comparison fair? | 1 |
| P.3 Effect on orders | How many orders does the promotion add, at equal season? | 3, 5 |
| P.4 Effect on margin | The margin counterfactual: do we gain or lose? | 3, 9 |
| P.5 Uncertainty | Does the result hold if the effect is a little stronger or weaker? | 2, 13 |
| P.6 Tipping point | From what effect on does the promotion become profitable? | 13 |
| P.7 Measure better next time | How would you design a test that settles the question? | 2.5 |
| P.8 The recommendation | What do we write to the owner? | 6 |

> 📦 **The data.** `data/daily_activity.csv` (1,096 days: orders, revenue, weather, promotion, advertising spend) and `data/orders.csv`, `order_lines.csv`, `products.csv`. They are **simulated**, and their truth is built in (Volume I): the promotion increases orders by **18%**; we will compare at the end. The amounts in the data include an example sales tax of 20%; the margins are **before tax**, so we divide the amounts by 1.2.

### P.2 Step 1: explore

We start by looking, with no model: how many promotion days, when, and what the raw comparison says (book, 1.1 and 1.2).

```python
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import warnings; warnings.filterwarnings("ignore")

d = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
d["month"], d["year"], d["t"] = d["date"].dt.month, d["date"].dt.year, np.arange(len(d)) / 365.25
print("promotion days:", int(d["promo_active"].sum()), "out of", len(d),
      "| months concerned:", [int(m) for m in sorted(d.loc[d["promo_active"] == 1, "month"].unique())])
raw = d.groupby("promo_active")[["order_count", "revenue"]].mean().round(1)
print(raw)
gap = (raw.loc[1] / raw.loc[0] - 1) * 100
print(f"raw gap in orders: {gap['order_count']:.1f}% | raw gap in revenue: {gap['revenue']:.1f}%")
```
<!--output-->
```text
promotion days: 153 out of 1096 | months concerned: [1, 6, 7, 11]
              order_count  revenue
promo_active                      
0                    32.8   3338.5
1                    35.4   3300.1
raw gap in orders: 7.9% | raw gap in revenue: -1.2%
```

**Reading the result.** 153 promotion days out of 1,096, in January, June and July, and November. The raw comparison gives 7.9% more orders and even **1.2% less revenue**: on average, a promotion day brings in slightly less than an ordinary day, which already points to the question of the margin.

The raw comparison is **misleading**: most of the promotions fall in January and in the summer, two **slow seasons**; comparing sale days with "normal" days also compares different seasons. We have to control for the month, the day of the week, the trend, the rain, and the advertising.

### P.3 Step 2: the effect on orders

A regression on the logarithm of the number of orders gives the effect in **percent**, "all else being equal" (book, 3.1 and 3.2). The days follow one another: we use **standard errors that are robust** to autocorrelation (book, 3.1).

```python
d["ads7"] = d["ad_spend"].rolling(7, min_periods=1).sum() / 1000
d["rain"] = (d["rain_mm"] > 1).astype(int)
formula = "np.log(order_count) ~ promo_active + C(month) + C(weekday) + t + rain + ads7"
mod = smf.ols(formula, data=d).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
pct = lambda b: (np.exp(b) - 1) * 100
b, ci = mod.params["promo_active"], mod.conf_int().loc["promo_active"]
print("effect of the promotion on orders: %+.1f%% (95%% CI: %+.1f to %+.1f)"
      % (pct(b), pct(ci[0]), pct(ci[1])))
cia = mod.conf_int().loc["ads7"]
print("effect of $1,000 of weekly advertising: %+.2f%% (95%% CI: %+.2f to %+.2f) | R²: %.2f"
      % (pct(mod.params["ads7"]), pct(cia[0]), pct(cia[1]), mod.rsquared))
naive = smf.ols("np.log(order_count) ~ promo_active", data=d).fit()
print("regression with no controls: %+.1f%%" % pct(naive.params["promo_active"]))
```
<!--output-->
```text
effect of the promotion on orders: +19.2% (95% CI: +13.5 to +25.1)
effect of $1,000 of weekly advertising: +0.73% (95% CI: -4.55 to +6.31) | R²: 0.78
regression with no controls: +8.7%
```

**Reading the result.** With the controls, the effect of the promotion on orders is **+19.2%**, with an interval from 13.5% to 25.1%: more than twice the raw gap (7.9%), because most of the promotions fall in a slow season. Without controls, the regression finds only 8.7%. For advertising, the estimate (+0.73% per \$1,000 a week) has an interval from −4.6% to +6.3%, which contains both zero and the built-in effect (+1.5%): the data cannot settle the matter.

### P.4 Step 3: the margin counterfactual

The **gross margin** of a day is the sum, over its order lines, of the amount before tax minus the purchase cost (book, 9.1). During the promotion, two things happen: we sell **more** orders (positive effect), but each order **brings in less** (discounts).

```python
orders = pd.read_csv("data/orders.csv")
lines = pd.read_csv("data/order_lines.csv")
products = pd.read_csv("data/products.csv")
x = (lines.merge(orders[["order_id", "order_date"]], on="order_id")
          .merge(products[["product_id", "purchase_cost"]], on="product_id"))
x["margin"] = x["amount"] / 1.2 - x["quantity"] * x["purchase_cost"]
margin_d = x.groupby("order_date", as_index=False)["margin"].sum().rename(columns={"order_date": "date"})
margin_d["date"] = pd.to_datetime(margin_d["date"])
d = d.merge(margin_d, on="date")
pr, npr = d[d["promo_active"] == 1], d[d["promo_active"] == 0]
mo_np, mo_p = npr["margin"].sum() / npr["order_count"].sum(), pr["margin"].sum() / pr["order_count"].sum()
print(f"margin per order: outside the promotion ${mo_np:.2f} | during the promotion ${mo_p:.2f}")
```
<!--output-->
```text
margin per order: outside the promotion $32.08 | during the promotion $23.62
```

**Reading the result.** An order brings in \$32.08 of margin on average outside the promotion and \$23.62 during it: the discounts (55.5% of the orders placed during a promotion carry the `SALE` code, at −20%; calculation in P.6) wipe out a quarter of the margin per order.

The **counterfactual**: without the promotion, there would have been $N/(1+e)$ orders (where $N$ is the actual number and $e$ the estimated effect), each bringing in the margin of an ordinary order. The **margin increment** is the actual margin minus this counterfactual margin.

```python
def increment(e, order_margin=mo_np):
    orders_without = pr["order_count"].sum() / (1 + e)
    return pr["margin"].sum() - orders_without * order_margin

e_hat, e_low, e_high = np.exp(b) - 1, np.exp(ci[0]) - 1, np.exp(ci[1]) - 1
print(f"actual margin of the promotion days: ${pr['margin'].sum():,.0f}")
for name, e in [("estimated effect", e_hat), ("low end of the CI", e_low), ("high end of the CI", e_high)]:
    without = pr["order_count"].sum() / (1 + e) * mo_np
    print(f"{name:18s} e = {e * 100:5.1f}% | margin without the promotion {without:8,.0f} dollars"
          f" | margin increment {increment(e):8,.0f} dollars")
```
<!--output-->
```text
actual margin of the promotion days: $127,977
estimated effect   e =  19.2% | margin without the promotion  145,861 dollars | margin increment  -17,884 dollars
low end of the CI  e =  13.5% | margin without the promotion  153,101 dollars | margin increment  -25,125 dollars
high end of the CI e =  25.1% | margin without the promotion  138,963 dollars | margin increment  -10,986 dollars
```

The promotion **sells more but earns less**: even at the high end of the confidence interval of the effect, the margin increment is negative. And we have not yet counted the extra advertising on promotion days.

```python
extra_ads = pr["ad_spend"].sum() - len(pr) * npr["ad_spend"].mean()
print(f"extra advertising on promotion days: {extra_ads:,.0f} dollars"
      f" | margin increment after advertising: {increment(e_hat) - extra_ads:,.0f} dollars")
```
<!--output-->
```text
extra advertising on promotion days: 7,132 dollars | margin increment after advertising: -25,016 dollars
```

**Reading the result.** The extra orders do not make up for the margin lost on each order: the margin increment is **−\$17,884** at the estimated effect, −\$10,986 at the high end of the interval, and **−\$25,016** once the extra advertising (\$7,132) is counted. This extra cost is a **raw** comparison with the average of all the other days; within the same month it would be even higher, which would only strengthen the conclusion.

### P.5 Step 4: uncertainty and sensitivity

The estimated effect is uncertain, and the counterfactual assumes that the "normal" margin per order would have been the same. We simulate: the effect is drawn according to the uncertainty of the regression (normal distribution on the coefficient), and the margin per order varies by plus or minus 10% (book, 13.1 and 13.2).

```python
rng = np.random.default_rng(42)
se = (ci[1] - ci[0]) / (2 * 1.96)
sims = np.array([increment(np.exp(rng.normal(b, se)) - 1, mo_np * rng.uniform(0.9, 1.1))
                 for _ in range(5000)])
print(f"simulated margin increment: median {np.median(sims):,.0f} dollars"
      f" | 90% interval: {np.percentile(sims, 5):,.0f} to {np.percentile(sims, 95):,.0f} dollars")
print(f"share of the simulations where the promotion makes money: {(sims > 0).mean():.1%}")
```
<!--output-->
```text
simulated margin increment: median -17,864 dollars | 90% interval: -32,456 to -3,416 dollars
share of the simulations where the promotion makes money: 1.0%
```

**Reading the result.** The simulated margin increment has a median of −\$17,864 (90% of the simulations fall between −\$32,456 and −\$3,416); the promotion makes money in only 1% of the simulations.

The conclusion is **robust** to the two sources of uncertainty we modeled: in almost every simulation, the promotion loses margin. Some uncertainty is **not modeled** (see P.8).

### P.6 Step 5: the tipping point

From what effect on orders would the promotion be neutral for the margin? This is a **tipping point** (book, 13.3): we look for the $e^*$ that makes the increment zero, that is $1+e^*=N\,m_0/M$, where $m_0$ is the margin of an ordinary order and $M$ the actual margin of the promotion days.

```python
e_tip = pr["order_count"].sum() * mo_np / pr["margin"].sum() - 1
print("effect needed to avoid losing margin: %+.1f%% orders (estimated effect: %+.1f%%)"
      % (e_tip * 100, e_hat * 100))
```
<!--output-->
```text
effect needed to avoid losing margin: +35.8% orders (estimated effect: +19.2%)
```

**Reading the result.** It would take **+35.8%** orders to avoid losing margin, against the +19.2% estimated: even the high end of the interval (+25.1%) is far from the tipping point.

```python
flag = d[["date", "promo_active"]].assign(date=lambda t: t["date"].dt.strftime("%Y-%m-%d"))
op = orders.merge(flag, left_on="order_date", right_on="date")
codes = op.loc[op["promo_active"] == 1, "promo_code"].fillna("none").value_counts(normalize=True)
print("promo codes of the orders placed during a promotion (%):", (codes * 100).round(1).to_dict())
```
<!--output-->
```text
promo codes of the orders placed during a promotion (%): {'SALE': 55.5, 'none': 44.5}
```

### P.7 Step 6: measure better next time

We did **not** randomize the promotion: we estimated its effect with a regression, which assumes that the control variables are enough. To settle the question next time, you can test a promotion on **part** of the days or of the customers, and the question becomes: **how many days** do you need (book, 2.5)? We use the standard deviation of the regression's residuals as the measure of the noise.

```python
from statsmodels.stats.power import TTestIndPower
sigma = np.sqrt(mod.scale)
for effect in (0.05, 0.10, 0.20):
    n_days = TTestIndPower().solve_power(effect_size=np.log(1 + effect) / sigma, alpha=0.05, power=0.8)
    print(f"detect +{effect * 100:.0f}% orders: about {np.ceil(n_days):.0f} days per group"
          f" (residual standard deviation of the log: {sigma:.3f})")
```
<!--output-->
```text
detect +5% orders: about 212 days per group (residual standard deviation of the log: 0.179)
detect +10% orders: about 57 days per group (residual standard deviation of the log: 0.179)
detect +20% orders: about 17 days per group (residual standard deviation of the log: 0.179)
```

**Reading the result.** To detect +10% orders with a test on days, you need about 57 days per group; +5% would take 212. A five-week experiment (34 days in all) therefore reliably detects only effects of about 20% and more; it takes almost four months for +10%. These numbers assume that the days are independent once the controls are removed: they are minimums. And to judge **profitability**, compare the effect with the tipping point of P.6, not with zero.

> ✅ **Key takeaways.** When you cannot experiment, you **estimate** a counterfactual; when you can, you **experiment**. In both cases, you report the uncertainty and the tipping point, not just an average.

### P.8 Step 7: the recommendation to the owner

The message fits in five lines, each with a number; we **produce it by calculation**, not by hand.

```python
print(f"1) The {len(pr)} promotion days saw {pct(b):.1f}% more orders than comparable days"
      f" (interval: {pct(ci[0]):.1f}% to {pct(ci[1]):.1f}%).")
print(f"2) The margin per order falls from ${mo_np:.1f} to ${mo_p:.1f} because of the discounts.")
print(f"3) The gross margin of the promotion days is ${-increment(e_hat):,.0f} lower"
      f" than it would have been without the promotion"
      f" (${-increment(e_high):,.0f} to ${-increment(e_low):,.0f}).")
print(f"4) It would have taken {e_tip * 100:.0f}% more orders to avoid losing margin.")
print(f"5) Out of {len(sims):,} simulations, the promotion makes money"
      f" in {(sims > 0).mean():.1%} of the cases.")
```
<!--output-->
```text
1) The 153 promotion days saw 19.2% more orders than comparable days (interval: 13.5% to 25.1%).
2) The margin per order falls from $32.1 to $23.6 because of the discounts.
3) The gross margin of the promotion days is $17,884 lower than it would have been without the promotion ($10,986 to $25,125).
4) It would have taken 36% more orders to avoid losing margin.
5) Out of 5,000 simulations, the promotion makes money in 1.0% of the cases.
```

> **Proposed recommendation.** Do not run the promotion again "exactly as it is": reduce the **depth** of the discounts (the 20% discount is the main lever), **focus** it on high-margin products or on the customers you want to acquire, and **test** the next one on part of the days or of the customers.
>
> **What this analysis does not say:** the **long-term value** of the customers acquired during the sales (perhaps they come back); the effect on the shop's **image** or on **clearing stock**; the effect of the promotion on the **other days** (purchases moved in time); the margin on the sales **lost** if items were out of stock.

### P.9 The limits of the study

- **A counterfactual that is estimated, not observed.** The model assumes that month, day, trend, rain, and advertising control the season properly; a forgotten cause would bias the effect (book, 3.1).
- **An "ordinary" margin per order that is assumed constant**: in reality, the product mix varies with the season. The simulation of P.5 allows for this with ±10%.
- **Shifted purchases and long-term effects not measured**: a promotion can move purchases in time (so we overestimate the effect) or bring in lasting customers (so we underestimate it).
- **Simulated data.** The truth (+18% orders) is known; in real life, no truth is available.

### P.10 The built-in truth

Only afterward do we compare with what was built in. The effect of the promotion on orders is **+18%** in the simulator; the regression with controls finds about **+19%**, with an interval that contains 18%, whereas the raw comparison finds less than half of it. This is what you expect from a good analysis: it recovers the order of magnitude, with its uncertainty, **and** you know why the naive comparison was wrong.

### P.11 Variant: the email subject line

The same approach applies to the A/B test of an email subject line (`data/ab_email.csv`): **measure the gap**, **test it**, **calculate the power** (book, 2.2 and 2.5), then **decide**.

```python
from statsmodels.stats.proportion import proportions_ztest, proportion_confint
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

ab = pd.read_csv("data/ab_email.csv")
t = ab.groupby("group")["purchase_7d"].agg(["sum", "size"])
p = t["sum"] / t["size"]
stat, pval = proportions_ztest(t["sum"].values, t["size"].values)
print(f"purchase rate: A {p['A']:.2%} | B {p['B']:.2%}"
      f" | gap {(p['B'] - p['A']) * 100:.2f} points | p-value: {pval:.3f}")
pw = NormalIndPower().solve_power(effect_size=proportion_effectsize(0.034, 0.030), nobs1=6000, alpha=0.05)
print(f"power to detect a true gap from 3.0% to 3.4% with 6,000 per group: {pw:.1%}")
n_req = NormalIndPower().solve_power(effect_size=proportion_effectsize(0.034, 0.030), alpha=0.05, power=0.8)
print("recipients per group for 80% power:", int(np.ceil(n_req)))
```
<!--output-->
```text
purchase rate: A 2.92% | B 3.38% | gap 0.47 points | p-value: 0.143
power to detect a true gap from 3.0% to 3.4% with 6,000 per group: 23.8%
recipients per group for 80% power: 30362
```

**Reading the result.** The observed gap (0.47 points, p = 0.14) is **not significant**; this does not prove that there is no effect: with 6,000 recipients per group, the power is only 24% for a true gap of 0.4 points, and it would take about 30,000 per group to reach 80%. A reasonable decision: do not conclude, or run the test again with more people.

## Self-assessment

**How to use it.** Answer aloud or in writing **before** you read the solution, in one or two sentences. The solution names the sections to reread. Thirty-five correct answers out of forty are the sign of a volume well absorbed; the questions on the optional sections and chapters (➕ 1.4, 2.4, 2.5, 3.3, 4.3, 4.4, 5.3, and chapters 7 to 13) count if you have read them.

### Exploration (chapter 1)

1. The average order value is \$100.40 and the median is \$79.80; 61% of the orders are below the mean. What does this pair of numbers tell you, and which one do you report?
2. On average, a promotion day brings in **less** revenue than an ordinary day, and yet, month by month, it brings in **more**. How is that possible?
3. Why does the rule of 1.5 interquartile ranges, applied to daily revenue, flag mostly days in November and December? What should you do instead?
4. Distinguish an anomaly, an error, and an event, with an example of each.

### Tests, A/B, and correlation (chapter 2)

5. What does a p-value measure, and what does it not measure? Give two common wrong interpretations.
6. An email test compares 2.92% of purchases (A) with 3.38% (B), with 6,000 recipients per group and a p-value of 0.14. What do you conclude? What do you do next?
7. A page redesign is split 50/50, but you observe 20,048 sessions in A and 18,574 in B. Is it chance? What should you do before you read the conversions?
8. Why is it dangerous to look at the results of an A/B test every day and stop as soon as p < 0.05?
9. How many people per group do you need to detect, with 80% power and a 5% significance level, a move from a rate of 4.0% to 4.6%?
10. The correlation between advertising spend and orders is 0.53 over the whole period, and 0.11 within the same month. What happened?

### Regression (chapter 3)

11. In a regression of $\ln(\text{orders})$ on a promotion indicator and controls, the coefficient of the promotion is 0.176. What does it mean in percent?
12. What does "all else being equal" mean when you interpret a coefficient? Why do simple regression and multiple regression give different effects?
13. Why do we use robust standard errors on daily data?
14. The odds ratio of a return for the Website against the Shop is 3.11; the probability of a return in the Shop is 3%. What is the probability for the Website?
15. A model that explains orders has an R² of 0.78. Can you say that it "explains the cause" of 78% of sales? What is the difference between explaining and predicting?

### Segmentation and cohorts (chapter 4)

16. Why do we standardize the variables before a k-means segmentation?
17. A segmentation into four groups has a silhouette of 0.28. What should you make of it?
18. Why do the most recent cohorts look "less loyal" in a retention matrix?
19. A customer ordered 20 days ago, 12 times during the year, for \$1,200: what does their RFM score say?
20. Annual margin per customer of \$69, annual retention of 80%, discount rate of 10%: what is the customer lifetime value with the simple formula $m\,r/(1+d-r)$?

### Time series (chapter 5)

21. The seasonal index of January is 0.82: what does it mean?
22. Why do we often compare a month with the same month of the previous year rather than with the previous month?
23. Which baseline forecast do you have to beat for a seasonal series, and why is MAPE an imperfect metric?
24. The sales of four months are 100, 110, 90, and 120. Calculate the three-month moving average for the third and fourth months.

### KPIs (chapter 6)

25. What should a KPI's definition sheet contain?
26. Give an example of Goodhart's law with one of the shop's metrics.
27. The website's revenue breaks down into sessions × conversion × order value: check it with 127,022 sessions, a conversion of 4.785%, and an order value of \$101.63.
28. An on-time delivery rate fluctuates around 92% with a weekly standard deviation of 2 points. What are the control limits at ±3 standard deviations? Is a week at 87% a signal?

### Supplementary chapters (7 to 13)

29. Budget: 100 units at \$10; actual: 110 units at \$9.50. Break the revenue variance down into a volume effect and a price effect.
30. What are the "five whys", and why should you test a supposed cause rather than assert it?
31. The 20% best-selling products make 51% of revenue, not 80%: what do you say about the "80/20 rule"? What does an ABC analysis measure?
32. Your customer acquisition cost is \$98.60, against an industry median of \$18. Can you conclude that you spend five times too much?
33. Annual fixed costs of \$400,000 and a contribution margin rate of 38%: what is the break-even point?
34. Operating income of \$39,879 for revenue before tax of \$1,103,969: what is the operating margin, and how does it differ from the gross margin?
35. What is the break-even point of an advertising spend, expressed as a ROAS (revenue before tax divided by spend), if the margin is 38% of that revenue?
36. 127,022 sessions, 6,078 orders: what is the conversion rate? Why does it depend on the traffic source?
37. Average demand of 12 units a day, daily standard deviation of 4, lead time of 10 days, target service level of 95% ($z=1.65$): what are the safety stock and the reorder point?
38. Seven departures for an average headcount of 64: what is the turnover rate? Why should you be careful with this rate?
39. What does a tornado chart bring you? What is its limit?
40. A Monte Carlo simulation gives a median result of \$17,834 and a probability of a loss of 22.6%. How do you present it, and what does it not say?

## Solutions to the questions

For the numerical questions, let us **calculate** rather than trust our memory.

```python
import numpy as np
from scipy.stats import chi2, norm
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

c2 = ((20048 - 19311) ** 2 / 19311) * 2
print("Q7  chi-square of the split:", round(c2, 1), "| p =", f"{chi2.sf(c2, 1):.1e}",
      "| share of B:", f"{18574 / 38622:.1%}")
n9 = NormalIndPower().solve_power(effect_size=proportion_effectsize(0.046, 0.040), alpha=0.05, power=0.8)
print("Q9  n per group:", int(np.ceil(n9)))
print("Q11 effect:", f"{np.exp(0.176) - 1:.1%}")
odds = 0.03 / 0.97 * 3.11
print("Q14 probability for the Website:", f"{odds / (1 + odds):.1%}")
print("Q20 customer lifetime value:", round(69 * 0.8 / (1 + 0.10 - 0.8), 1), "dollars")
v = [100, 110, 90, 120]
print("Q24 3-month moving averages:", [round(float(np.mean(v[i - 2:i + 1])), 1) for i in (2, 3)])
print("Q27 website revenue:", round(127022 * 0.04785 * 101.63))
print("Q28 limits:", 92 - 3 * 2, "to", 92 + 3 * 2, "| z of 87%:", (87 - 92) / 2)
print("Q29 volume:", (110 - 100) * 10, "| price:", round((9.5 - 10) * 110, 2),
      "| total:", 110 * 9.5 - 100 * 10)
print("Q33 break-even:", round(400000 / 0.38))
print("Q34 operating margin:", f"{39879 / 1103969:.1%}")
print("Q35 break-even ROAS:", round(1 / 0.38, 2))
print("Q36 conversion:", f"{round(6078 / 127022 * 100, 2)}%")
ss = 1.65 * 4 * np.sqrt(10)
print("Q37 safety stock:", round(ss, 1), "| reorder point:", round(12 * 10 + ss, 1))
print("Q38 turnover:", f"{7 / 64:.1%}")
```
<!--output-->
```text
Q7  chi-square of the split: 56.3 | p = 6.4e-14 | share of B: 48.1%
Q9  n per group: 17923
Q11 effect: 19.2%
Q14 probability for the Website: 8.8%
Q20 customer lifetime value: 184.0 dollars
Q24 3-month moving averages: [100.0, 106.7]
Q27 website revenue: 617707
Q28 limits: 86 to 98 | z of 87%: -2.5
Q29 volume: 100 | price: -55.0 | total: 45.0
Q33 break-even: 1052632
Q34 operating margin: 3.6%
Q35 break-even ROAS: 2.63
Q36 conversion: 4.78%
Q37 safety stock: 20.9 | reorder point: 140.9
Q38 turnover: 10.9%
```

**1.** The mean is 26% above the median, and 61% of the orders are below the mean: the distribution is **right-skewed** (a few large orders). Report the **median** (\$79.80) with the quartiles; you can quote the mean when you talk about total revenue (1.1.1, 1.1.6).

**2.** This is **Simpson's paradox**: the promotions fall mostly in slow seasons (January, summer), so the overall average compares different months; **within each comparable month**, the promotion brings in more. Compare over the **same period**, never on the overall average (1.2.5).

**3.** Because revenue is **seasonal**: November and December are naturally high, and the global rule takes them for extremes. Compare each day with a **local baseline** (same season, same day of the week) and use a robust measure of spread (1.3.3, 1.3.4).

**4.** An **anomaly** is a departure from what was expected (a day with sales down 55%); an **error** has a technical cause (revenue multiplied by 10 by a typing mistake); an **event** has a real cause (a website outage, a closure, a large business order). They are not handled in the same way: correct, annotate, or keep (1.3.5).

**5.** The p-value is the probability, if the null hypothesis is true, of observing a gap at least as large as the one measured. It is **not** the probability that the null hypothesis is true, nor the probability that the result is due to chance, nor a measure of the **size** or **importance** of the effect (2.1.2, 2.1.3).

**6.** The gap (0.47 points) is **not significant** (p = 0.14); this does not prove that there is no effect: with 6,000 per group, the power for a true gap of 0.4 points is only about 24%. Do not conclude, and run the test again with more people (about 30,000 per group for 80% power) (2.2.2, 2.5).

**7.** No: $\chi^2\approx56$, $p\approx6\times10^{-14}$ (code above); 48.1% of the sessions in B instead of 50%. This is a **sample ratio mismatch** (here, the bot filter was applied only to group B). You first have to understand and fix the split: as long as it is distorted, so is the comparison (2.2.4).

**8.** Each look is **one more test**: the risk of a false positive accumulates. In a simulation with no effect at all, looking every day leads to a wrong conclusion in 27% of the cases, instead of 5%. Set the size and the duration in advance, or use sequential methods (2.2.6).

**9.** About **17,900** people per group (code above): going from 4.0% to 4.6% is a small effect (0.6 points), and it takes a lot of people to see it (2.5.2).

**10.** Advertising and orders rise **together in November and December**: the season is a **confounding variable**. Within the same month, the correlation falls to 0.11, and a model with controls does not allow any conclusion about the effect of advertising (2.3.4).

**11.** $e^{0.176}-1\approx19.2\%$: at equal controls, a promotion day comes with about **19% more orders** (3.1.5, 3.2.2).

**12.** It is the effect of one variable when **the other variables in the model are held constant**. A simple regression credits the promotion with what comes from the season, the day of the week, and so on: multiple regression **separates** these effects, hence the different coefficients (3.1.3).

**13.** The errors of consecutive days can be **correlated** (autocorrelation), and their variance is not always constant: the classical standard errors are then often too small, and the intervals too narrow. Robust standard errors (HAC) take both effects into account (3.1.7).

**14.** Odds in the Shop $=0.03/0.97\approx0.031$; odds for the Website $\approx0.031\times3.11\approx0.096$, which is a probability of about **8.8%** (code above). An odds ratio of 3 does not triple the probability, except when it is small (3.3.1).

**15.** No. A high R² says that the model **reproduces** the observed variations well, not that it identifies their **cause**. **Explaining** calls for a model you can interpret and for causal assumptions; **predicting** calls for good forecasts on new data (a test set), whatever the interpretation of the coefficients (3.1.8).

**16.** Because k-means relies on **distances**: a variable in dollars (thousands) would crush a variable in number of orders (tens). You bring the variables to comparable scales, for example by centering them and dividing by the standard deviation (4.1.4).

**17.** A silhouette of 0.28 points to a **weak structure**: the groups overlap. The segmentation can still be **useful** if it is stable and if the groups behave differently (repurchase), but you should not present it as "natural families" of customers (4.1.5, 4.1.7).

**18.** Because observation is **right-censored**: a recent cohort has not yet lived through as many months as the older ones; its far cells are empty, or rest on few data. Compare cohorts at **equal age**, never at the same date (4.2.6).

**19.** A **high** score on all three axes: recency (very recent), frequency (12 orders), and amount (\$1,200) put them in the top quintiles. The score ranks customers **relative** to the others; it does not say why (4.3.1).

**20.** $69\times0.8/(1+0.10-0.8)=184$ dollars (code above). This formula counts only the years **to come**; the book's formula, which also counts the current year, would give $184+69=253$ dollars. Both assume a constant retention and an infinite horizon: they give an order of magnitude, not a value to guarantee (4.3.2).

**21.** In January, sales are on average **82% of an average month** (18% less): the index is the ratio between the level of January and the reference level of the trend (5.1.4).

**22.** Because the **season** is the same: comparing January with December compares a dip with a peak. The comparison with the same month last year neutralizes seasonality and measures yearly growth (5.1.3).

**23.** The baseline to beat is the **seasonal naive forecast** ("the same as in the same period last year"). MAPE is imperfect: it explodes when the actual value is close to zero, and it penalizes overestimates and underestimates differently (5.2.2, 5.2.3).

**24.** Third month: $(100+110+90)/3=100$; fourth month: $(110+90+120)/3\approx106.7$ (code above) (5.2.1).

**25.** The **name**, the exact **formula**, the **scope** (what is included), the **period**, the **source**, the **owner**, the update **frequency**, the **decision** it informs, and possibly its target and its thresholds (6.1.2).

**26.** If you set a target for the **number of orders** during the promotion, people push the discounts: orders rise, the margin falls. Another example: setting a minimum order for free delivery raises the average order value but can lower revenue. As soon as a metric becomes a target, it stops being a good metric (6.1.6).

**27.** $127{,}022\times0.04785\times101.63\approx617{,}707$ dollars with the rounded values of the question (code above), and exactly \$617,715.45 with the unrounded values: the equality then holds to the cent. The tree is there to **locate** where a change comes from (6.2.1).

**28.** Limits: $92\pm6$, that is **86% to 98%**. A week at 87% stays **within the limits** ($z=-2.5$): it is not a signal on its own, but it falls in the orange zone (between 2 and 3 standard deviations), to be watched; a week below 86%, or a long run of weeks below the average, would be a signal (6.3.4, 6.3.5).

**29.** Volume effect $=(110-100)\times10=+100$ dollars; price effect $=(9.5-10)\times110=-55$ dollars; total $+45$ dollars $=1{,}045-1{,}000$ (code above). The convention used (volume at the budgeted price, price on the actual quantities) makes the two effects **add up** to the variance (7.2).

**30.** The "five whys" consist in asking "why?" again and again to work back from a symptom to a cause. Each supposed cause is a **hypothesis**: you test it with the data (correlation, comparison, experiment); otherwise, all you can write is "likely cause" (7.3).

**31.** The 80/20 rule is an **order of magnitude** that does not always hold: here it takes 56 products out of 120 to reach 80% of revenue. An **ABC analysis** ranks the items in three groups according to their cumulative contribution (for example 80 / 15 / 5%), so that you can manage each class in its own way (8.1).

**32.** No, not before you understand the gap: the **definitions** may differ (which costs are counted, which customers are "new"?), and so may the period and the size of the business. A gap with a benchmark is a **question**, not a conclusion (8.2).

**33.** $400{,}000/0.38\approx1{,}052{,}632$ dollars of revenue (code above): below that, the business loses money (9.3).

**34.** $39{,}879/1{,}103{,}969\approx3.6\%$. The **gross margin** subtracts only the cost of goods sold (purchases corrected for the change in inventory); the **operating margin** also subtracts staff, rent, marketing, delivery, and the other costs (9.2).

**35.** You need a ROAS of at least $1/0.38\approx2.6$: below that, each dollar of advertising brings in less than a dollar of margin (10.2).

**36.** $6{,}078/127{,}022\approx4.78\%$. Conversion depends on the **source** (traffic from an email, sent to people who already know the shop, converts much better than social media traffic): the overall conversion varies with the traffic **mix**, not only with the quality of the website (10.1).

**37.** Safety stock $=1.65\times4\times\sqrt{10}\approx20.9$; reorder point $=12\times10+20.9\approx140.9$, that is about **141 units** (code above), assuming a lead time that is always 10 days (11.2).

**38.** $7/64\approx10.9\%$. With **few events** (7 departures), the confidence interval is very wide: a rate of 11% cannot be told apart from 5% or 20%; compare jobs or sites with caution (12.1).

**39.** A tornado chart ranks the parameters by the **effect on the result** of varying each of them, **one at a time**: it shows where uncertainty matters most. Its limit: it ignores the **dependencies** between parameters and relies on ranges chosen by hand (13.1).

**40.** You present the **median**, an **interval** (for example 80%), and the **probability of a loss**: "in a little more than one simulated case out of five, the year would end in the red". The simulation does not predict anything: it is worth only what the **assumptions** that feed it are worth (distributions, ranges, dependencies) (13.2, 13.3).

## Your self-assessment grid

For each row: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Explore a variable and spot patterns | 1.1, 1.3 |
| Cross variables without falling into Simpson's paradox | 1.2 |
| Choose and read a test, interpret a p-value | 2.1, 2.4 |
| Design and read an A/B test | 2.2 |
| Calculate a sample size, a power | 2.5 |
| Read a correlation and tell it from causation | 2.3 |
| Fit and diagnose a regression | 3.1 |
| Interpret coefficients for non-specialists | 3.2 |
| Model a probability (logistic regression) | 3.3 |
| Segment customers and validate the segmentation | 4.1 |
| Read a cohort matrix without getting it wrong | 4.2, 4.4 |
| Calculate an RFM score, a customer lifetime value, a churn rate | 4.3 |
| Decompose a series, compare with last year | 5.1 |
| Smooth and forecast honestly | 5.2, 5.3 |
| Define a good KPI and a metric tree | 6.1, 6.2 |
| Set targets, baselines, and thresholds | 6.3 |
| Break down a variance and work back to the causes | 7 |
| Do a Pareto analysis, an ABC analysis, a benchmark | 8 |
| Read accounts, ratios, a break-even point | 9 |
| Analyze acquisition and marketing profitability | 10 |
| Analyze deliveries, inventory, and suppliers | 11 |
| Analyze headcount and equity with care | 12 |
| Measure sensitivity, simulate, compare scenarios | 13 |
| Answer a business question from end to end | Volume project |
