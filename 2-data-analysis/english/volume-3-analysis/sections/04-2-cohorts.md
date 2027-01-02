## 4.2 Cohort analysis

Segmentation takes a photograph of the customers; cohort analysis **follows** them. You take customers who came in at the same time, and you look at what they do, period after period. It is the tool for the question "do my new customers come back?", and it is also a risky one: it is easy to confuse the effect of a customer's **age**, of the **period** in which you observe them, and of the **cohort** they belong to. This section teaches you to build the matrix, to read it, and not to make it say what it does not say.

```python hide
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_ch04 as O
T = O.load()
customers, orders, lines, sessions = T["customers"], T["orders"], T["lines"], T["sessions"]
sizes, rates, revenue_per_customer = O.cohort_matrix(customers, orders, freq="Q")
```

### 4.2.1 A cohort: who, and starting when?

A **cohort** is a group of customers who share an **entry event** that took place during the same period. Choosing this event is an analyst's decision, and it changes the question:

- **sign-up** (or the creation of the account) answers "what becomes of the customers we *recruit*?";
- the **first order** answers "what becomes of the customers who *buy*?": more relevant for revenue, but it ignores registered customers who never buy;
- a **first order of a certain kind** (with a welcome code, through a given channel) isolates the customers brought in by a campaign.

The period is chosen according to volume: the **month** gives a detailed curve but tiny groups, the **quarter** is a compromise, the **year** a rough outline. For the shop, we choose **sign-up** and the **quarter**.

It remains to decide **who** is allowed into a cohort. Of the 6,000 customers, 4,000 were already registered in January 2023, the first day of our data. We do not know what they did before then: their first *observed* order is not their first order, and placing them in a 2023 cohort would be a **left truncation** error. Only the **2,000 customers who signed up since 2023** form honest cohorts, and the whole section is about them.

### 4.2.2 An example by hand

Five customers sign up in the first quarter of 2024. For each of them, the table gives the quarters (0 = the sign-up quarter) in which they placed at least one order.

| Customer | Quarters with an order |
|---|---|
| 1 | 0, 1, 3 |
| 2 | 1 |
| 3 | none |
| 4 | 0, 2 |
| 5 | 1, 2, 3 |

**Retention** at age *k* is the share of the cohort's customers who are **active** at age *k*: here 2/5 = 40% at age 0 (customers 1 and 4), 3/5 = 60% at age 1 (customers 1, 2, and 5), 2/5 = 40% at age 2 (customers 4 and 5), and 2/5 = 40% at age 3 (customers 1 and 5). These percentages go into **one row** of the matrix; each cohort takes up a row, each age a column. Two remarks on vocabulary: "active" means "ordered during the period", not "is still a customer" (customer 2 is active at age 1 and absent at age 2, but could come back); and the matrix measures a **share of the initial size** of the cohort, never a share of the survivors.

### 4.2.3 The shop's retention matrix

The following call builds the matrix for the 12 quarterly cohorts from 2023 to 2025: the sizes, the activity rate by age, and the revenue per customer (we will come back to it). The first five rows, over the first six ages, set the tone.

```python
sizes, rates, revenue_per_customer = O.cohort_matrix(customers, orders, freq="Q")
t5 = (rates.iloc[:5, :6] * 100).round(0).astype(int)
t5.insert(0, "customers", sizes.iloc[:5].values)
print(t5)
```
<!--output-->
```text
age     customers   0   1   2   3   4   5
cohort                                   
2023Q1        167  22  40  40  50  31  31
2023Q2        180  26  36  42  38  41  36
2023Q3        168  24  36  32  29  34  38
2023Q4        185  39  30  33  32  41  31
2024Q1        177  24  37  33  44  35  36
```

The heat map below shows the whole matrix. The empty cells at the bottom right are not zeros: they are ages that the recent cohorts **have not lived through yet**.

```python hide
O.fig_cohorts(rates, sizes)
assert [int(x) for x in sizes.values] == [167, 180, 168, 185, 177, 188, 152, 149, 164, 147, 162, 161]
assert round(rates.loc[rates.index[0], 3] * 100) == 50 and int(sizes.sum()) == 2000
```
<!--output-->
```text
figure: ch04-cohort-retention.png
```

![Quarterly retention matrix: share of each cohort's customers (row) who ordered in the quarter of the given age (column). The empty cells are ages not observed yet.](figures/ch04-cohort-retention.png)

### 4.2.4 Reading the matrix: columns, rows, diagonals

A cohort matrix can be read in three directions, which answer three questions.

- **A row** follows **one cohort** over time: how do its customers evolve?
- **A column** compares **cohorts at the same age**: do the customers recruited in 2024 behave like those of 2023?
- **A diagonal** compares cells from the **same calendar quarter**: did a shared event (the holidays, an outage, a campaign) affect everyone at the same moment?

What do we see here? First, **the first column is low** (27.5% on average): the sign-up quarter is a **partial** quarter (the customer signs up partway through), so there is less time to order. This is not weak engagement, it is geometry. Second, **from the very next quarter, the activity rate settles around 36% and stays there**: 36% at age 1, 36% at age 2, 38% at age 3, 37% at age 4, 35% at age 5… There is **no visible erosion**: a customer recruited two years ago orders as much as a customer recruited last quarter. This is an unusual result (in many businesses, the curve goes down), and it deserves to be checked before it is announced. Third, **the cells fluctuate**: from 26 to 50 depending on the cell (first column aside), with no obvious pattern at first glance. We need to know whether these are real variations or sampling noise, which is what comes next.

### 4.2.5 Age, period, cohort: three effects, a single matrix

In a cohort matrix, each cell is the meeting point of **three** notions: the customer's **age** (the column), the **calendar quarter** of observation (the diagonal), and their **cohort** (the row). We would like to attribute a variation to one of them, but the three are tied together (age = calendar quarter − cohort): they cannot be separated without an additional assumption. So we proceed by **targeted comparisons**.

- To isolate the **age** effect, look at the columns **on average**: the mean activity rate at each age.
- To isolate the **period**, look at the activity rate by **calendar quarter** (the diagonals), among customers who signed up before that quarter.
- To isolate the **cohort**, compare the rows at the **same ages**.

```python hide
by_age = (rates * 100).mean()
by_period = O.activity_by_period(customers, orders) * 100
O.fig_periods(by_age, by_period)
assert round(by_age[1], 1) == 35.9 and round(by_age[0], 1) == 27.5 and round(by_age[11], 1) == 43.7
assert [round(v, 1) for v in by_period.values] == [39.5, 38.0, 42.7, 32.7, 34.0, 32.5, 41.8, 31.8, 34.4, 33.9, 40.7]
```
<!--output-->
```text
figure: ch04-age-period.png
```

![Left, average activity rate by age; right, activity rate by calendar quarter, for the customers who signed up in an earlier quarter.](figures/ch04-age-period.png)

The chart on the left confirms that **age** has no effect after the first quarter. The chart on the right shows a strong **period** effect: every **fourth quarter** (the holidays) lifts the activity rate to 41–43%, against 32–34% in the other quarters of 2024 and 2025. This is the season, not a cohort's behavior.

Here is the trap: **the last point of the left-hand curve (44% at age 11) is an illusion**. Only **one cohort** is observed at that age (that of the first quarter of 2023, observed in the fourth quarter of 2025): it is a **fourth-quarter** cell, which benefits from the seasonal effect, and not an age effect. Anyone who read "retention climbs back to 44% after eleven quarters" would be wrong. Rule of thumb: never interpret the right-hand columns of a matrix, where only one or two cohorts are left.

That leaves the **cohort** effect. At the same age 1, the eleven cohorts observed give rates from 30% to 41%; with cohorts of 150 to 190 customers, this gap is of the same order as the noise (next section). Nothing forces us to see a difference in quality between cohorts.

> 🧪 **The built-in truth.** In the shop's data, each customer keeps a constant propensity to order (no disengagement is built in): the absence of an age effect is therefore **exact**, and the matrix recovers it. The total demand of a month (season, trend, promotions) is shared among the customers **registered on that date**: the fourth-quarter effect is therefore recovered too, but **each new registration dilutes the others**, which lowers the rates of the later periods a little (the activity rate in the quarters of 2023 is higher than in the same quarters of 2025). Exercise 4.6 of the workbook shows it on the older customers.

### 4.2.6 Two pitfalls: small counts and cut-off observation

**Small counts.** A cell of the matrix is a **proportion** computed on the size of the cohort. With 150 to 190 customers per quarterly cohort, the uncertainty is already noticeable; with **monthly cohorts**, it becomes overwhelming. The 36 monthly cohorts have between 42 and 66 customers, 57 at the median. For an activity rate of 16% (the typical value for a month) on 55 customers, the 95% confidence interval of the proportion goes from **9% to 28%**: a cohort "at 12%" and another "at 20%" **cannot be told apart**. Reading trends in a monthly matrix of 36 rows is reading tea leaves.

```python hide
sizes_m, rates_m, _ = O.cohort_matrix(customers, orders, freq="M")
lo, hi = O.proportion_ci(0.16 * 55, 55)
assert (int(sizes_m.min()), int(sizes_m.max()), int(sizes_m.median())) == (42, 66, 57) and (round(lo * 100), round(hi * 100)) == (9, 28)
```

The remedy is to **group**: use quarterly or yearly cohorts; to **average** comparable cohorts; to give each number with its confidence interval (Volume I, section 1.3); and to keep only the **gaps that exceed the noise**.

**Cut-off observation** (statisticians speak of **right censoring**). A recent cohort has not had time to live through every period: the cohort of the last quarter of 2025 has only one cell, that of the first quarter of 2023 has twelve. Two consequences: the right-hand columns rest on **few cohorts** (we have just seen it), and any "overall" statistic that mixes cohorts of different ages is misleading. For example, the share of customers who have **never** placed a second order is mechanically larger for recent cohorts (they have not had the time): comparing this rate between cohorts without setting **the same observation time** for all of them is a classic mistake. We will do it properly in section 4.2.8.

### 4.2.7 Retention in revenue, and cumulative retention

The activity rate counts customers; **revenue per customer** counts what they bring in. Same matrix, another value: at each age, the revenue of the cohort divided by its **initial size**. This mixes how often customers order with how much they spend per order, which is often what you want.

```python hide-code
rev = revenue_per_customer.iloc[:8, :4]
cumul4 = rev.sum(axis=1)
print("average revenue per customer, by age ($):", {int(a): round(v, 1) for a, v in revenue_per_customer.mean().items() if a <= 5})
print("cumulative revenue per customer over the first 4 quarters, cohorts 2023Q1 to 2024Q4 ($):", cumul4.round(0).astype(int).tolist(), "| average:", round(cumul4.mean(), 1))
assert round(cumul4.mean(), 1) == 218.9
```
<!--output-->
```text
average revenue per customer, by age ($): {0: 37.9, 1: 62.2, 2: 60.6, 3: 64.7, 4: 57.2, 5: 60.0}
cumulative revenue per customer over the first 4 quarters, cohorts 2023Q1 to 2024Q4 ($): [263, 231, 209, 196, 206, 226, 185, 236] | average: 218.9
```

A registered customer brings in **\$38** in the sign-up quarter (a partial quarter), then **about \$60** per quarter: \$62 in the next quarter, then \$61, \$65, \$57, and \$60. Over the first four quarters, **a registered customer brings in \$219 of revenue on average**, with cohorts ranging from \$185 to \$263. This **cumulative curve** (the sum of the columns) is the raw material of customer lifetime value, in section 4.3. Mind the same precaution as above: you only add up over **cohorts observed** at all the ages concerned, here the eight cohorts of 2023 and 2024.

Two words on reading it. Cumulative revenue per customer **can only go up** (you are adding positive revenues), and the curve of a customer who does not come back is flat: it is the slope that informs you, not the level. And a high revenue per customer in a cohort can come from **a few big customers**: the shop has customers with 88 orders. Always look at the median next to the mean.

### 4.2.8 "Do my new customers come back?"

This is the owner's question, and it is often better asked **without** a matrix: among the new customers, what share places a **second order** within a given time? The precaution not to forget concerns the cut-off observation: to compare customers, we keep only those whose first order is **at least 180 days** older than the observation date, so that each of them has had the **same time** to come back.

```python
new_ids = customers.loc[customers["signup_date"] >= "2023-01-01", "customer_id"]
n = orders[orders["customer_id"].isin(new_ids)].sort_values("order_date")
two = n.groupby("customer_id")["order_date"].apply(lambda s: list(s.iloc[:2]))
first = two.map(lambda l: l[0]); second = two.map(lambda l: l[1] if len(l) > 1 else pd.NaT)
obs = pd.DataFrame({"first": first, "gap": (pd.to_datetime(second) - first).dt.days})
obs = obs.query("first <= '2025-07-04'")
print("new customers who ordered:", len(two), "of 2000 | observable for 180 days:", len(obs))
print("second order within 90 days:", round((obs["gap"] <= 90).mean() * 100, 1),
      "% | within 180 days:", round((obs["gap"] <= 180).mean() * 100, 1),
      "% | never:", round(obs["gap"].isna().mean() * 100, 1), "%")
obs_year = obs.assign(year=obs["first"].dt.year, r=obs["gap"] <= 180)
by_year = obs_year.groupby("year")["r"].agg(["size", "mean"])
print(by_year.assign(mean=(by_year["mean"] * 100).round(1)))
```
<!--output-->
```text
new customers who ordered: 1418 of 2000 | observable for 180 days: 1126
second order within 90 days: 46.0 % | within 180 days: 63.4 % | never: 14.3 %
      size  mean
year            
2023   375  70.4
2024   499  61.7
2025   252  56.3
```

Here is the answer, with its nuances. Of the 2,000 customers who signed up since 2023, **1,418 have ordered** (71%). Among the 1,126 whose first order is old enough, **46% place a second order in under 90 days and 63% in under 180 days**; 14% had still not placed a second order at the end of 2025.

The last table is the most instructive: **the share of customers who come back within 180 days falls with the year of the first order**, from 70% (2023) to 62% (2024), then 56% (2025). All three groups have had 180 days to come back: the cut-off does not explain the gap. With 252 to 499 customers per row, the difference between 70% and 56% is well above the noise (the interval of 56% on 252 customers goes from about 50% to 62%). It is tempting to conclude: "the new customers of 2025 are less loyal".

But the three rows are **not made up in the same way**. Our new customers sign up from 2023 on: so those who order for the first time in 2023 all signed up in that same year, whereas, among those of 2025, 54% had signed up in 2023 or 2024 and waited, often a long time, before buying. They are slow buyers, who are also slower to come back. Let us keep only the customers whose first order falls **in the year they signed up**:

```python hide-code
signup_year = customers.set_index("customer_id")["signup_date"].reindex(obs.index).dt.year
o = obs.assign(year=obs["first"].dt.year, r=obs["gap"] <= 180, same=signup_year == obs["first"].dt.year)
m = o[o["same"]].groupby("year")["r"].agg(["size", "mean"])
print("first order in the sign-up year, back within 180 days:")
print(m.assign(mean=(m["mean"] * 100).round(1)))
assert m["size"].tolist() == [375, 355, 117] and (m["mean"] * 100).round(1).tolist() == [70.4, 69.3, 68.4]
assert round((1 - o.loc[o["year"] == 2025, "same"].mean()) * 100) == 54
```
<!--output-->
```text
first order in the sign-up year, back within 180 days:
      size  mean
year            
2023   375  70.4
2024   355  69.3
2025   117  68.4
```

The fall **disappears**: 70%, 69%, 68%, a gap that noise easily explains. It came from the makeup of the groups (a **mix effect**, as in Simpson's paradox), not from the customers. This agrees with the built-in truth, in which a customer's propensity to order does not depend on their sign-up date. So we can answer the owner: yes, they come back, and no less than before; about seven in ten of the new customers who buy in the year they sign up order again within 180 days. Remember the method: a comparison **with equal observation time** is necessary, but not sufficient; you also need groups **made up in the same way**.

```python hide
assert (len(two), len(obs)) == (1418, 1126)
assert (round((obs["gap"] <= 90).mean() * 100, 1), round((obs["gap"] <= 180).mean() * 100, 1), round(obs["gap"].isna().mean() * 100, 1)) == (46.0, 63.4, 14.3)
lo, hi = O.proportion_ci(0.563 * 252, 252)
assert (round(lo * 100), round(hi * 100)) == (50, 62)
```

> ✅ **Key takeaways.** A cohort gathers customers who came in **at the same time**; you can honestly build cohorts only from those whose **entry you know**. Read the matrix in all three directions (row, column, diagonal) and **separate age, period, and cohort** with targeted comparisons. Beware of **small** (monthly) cohorts and of the right-hand columns (few cohorts, cut-off observation); always compare **with equal observation time**, between groups made up in the same way. Retention is measured as a share of the **initial size**, in number of customers or in revenue.

> 📒 **Practice.** Workbook, chapter 4: applications 4.4 and 4.5, exercises 4.5 to 4.8.
