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
