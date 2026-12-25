# Volume project and self-assessment — exercises and applications

> 🧭 This workbook chapter closes Volume I: an **end-to-end project** that brings together everything the book has taught, then **thirty questions** to check what you have learned. It uses the database `data/shop.db` (supplied with the book).

## Volume project

> "A data science project is not a model. It is a **question**, some data, an honest answer… and a message that somebody will be able to read."

Six chapters: mathematics, probability, statistics, Python, SQL, tools. You have seen each building block separately, on small examples. This project **puts them together** in a single study from start to finish, the way it happens in a real job: you receive a vague request, you go and get the data, you check them, you explore them, you answer rigorously, and you write a report that a non-specialist can read.

> 🧭 **How to read this project.** It introduces **no new concept**: each step points to the section of the book that explains it. If you get stuck on a step, that is the signal to reread that section, not to start everything over. The best way to use it: read the brief first (P.1), **close the book**, try to answer the owner by your own means, then compare.

### P.1 The brief

Late December 2025. The owner of a shop sends you this message:

> *"Hello! The year is over and my head is spinning a little: orders everywhere, three sales channels, and no idea what really works. Four questions keep running through my mind over the holidays:*
>
> *1. How did my 2025 go? (revenue, rhythm, channels)*
>
> *2. Social media takes up a lot of my time. Do the customers who come from there really spend less than those in the shop, or is it just an impression?*
>
> *3. I suspect that late deliveries lower satisfaction. Is it true, and by how much?*
>
> *4. Who should I get back in touch with in January?*
>
> *I need neither formulas nor jargon: just reliable figures and your advice. Thank you!"*

Turning this message into work takes a **method**. Ours has six steps, which we will follow in order:

| Step | The question we ask ourselves | Tools from the book |
|---|---|---|
| **1. Load and check** | "Are the data reliable?" | SQL (ch. 5), assertions (4.1.10, 4.6) |
| **2. Take a snapshot** | "Broadly, what happened?" | SQL aggregates and windows (5.2, 5.3), figures (4.5) |
| **3. Compare** | "Is this difference real, or due to chance?" | tests, intervals, multiple testing (3.3 to 3.5) |
| **4. Relate** | "Do two variables move together?" | correlation, least squares (1.3, 2.3, 3.1) |
| **5. Segment** | "Which customers should we keep an eye on?" | CTEs (5.3), `NTILE` (workbook, application 5.6) |
| **6. Report** | "What should we say, and with what limits?" | pandas, reproducibility (4.4, ch. 6) |

> 💡 **Intuition.** A good analyst spends **more time on steps 1 and 6** than on the "sophisticated" step. Poorly checked data ruin any analysis; a correct analysis that is poorly explained changes no decision.

### P.2 Step 1: load and check the data

The shop's database was introduced in chapter 5 (section 5.1); it comes with the book in `data/shop.db`. Let us start by opening the connection and looking at what it contains.

```python
import sqlite3
import numpy as np
import pandas as pd

con = sqlite3.connect("data/shop.db")
for table in ["categories", "products", "customers", "orders", "order_lines"]:
    n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table:16s} {n:4d} rows")
```
<!--output-->
```text
categories          4 rows
products           16 rows
customers          80 rows
orders            400 rows
order_lines       693 rows
```

Before any analysis at all, we **test** the data. These checks are questions whose expected answer we already know: if the answer differs, there is a problem to understand before going any further.

```python
def single_number(sql):
    return con.execute(sql).fetchone()[0]

checks = {
    "no order without a known customer":
        single_number("SELECT COUNT(*) FROM orders o LEFT JOIN customers k USING(customer_id) WHERE k.customer_id IS NULL") == 0,
    "order identifiers are unique":
        single_number("SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM orders") == 0,
    "all dates fall in 2025":
        single_number("SELECT COUNT(*) FROM orders WHERE order_date NOT BETWEEN '2025-01-01' AND '2025-12-31'") == 0,
    "satisfaction always between 1 and 5":
        single_number("SELECT COUNT(*) FROM orders WHERE satisfaction NOT BETWEEN 1 AND 5") == 0,
    "amounts strictly positive":
        single_number("SELECT COUNT(*) FROM orders WHERE amount <= 0") == 0,
    "picked up in the shop = zero delivery time":
        single_number("SELECT COUNT(*) FROM orders WHERE (channel = 'Shop') <> (delivery_days = 0)") == 0,
    "the lines of an order add up to its amount":
        single_number("""SELECT COUNT(*) FROM orders o
                         JOIN (SELECT order_id, ROUND(SUM(quantity * unit_price), 2) AS total
                               FROM order_lines GROUP BY order_id) l USING(order_id)
                         WHERE ABS(o.amount - l.total) > 0.005""") == 0,
}
for name, ok in checks.items():
    print("OK  " if ok else "FAIL", name)
assert all(checks.values()), "at least one check failed: we stop here"
```
<!--output-->
```text
OK   no order without a known customer
OK   order identifiers are unique
OK   all dates fall in 2025
OK   satisfaction always between 1 and 5
OK   amounts strictly positive
OK   picked up in the shop = zero delivery time
OK   the lines of an order add up to its amount
```

> ⚠️ **Why `assert`?** If a check fails, the program **stops** with a message: a noisy crash is better than a report that is elegant and wrong. This is a direct application of the idea in 4.6: an automatic test is worth more than "I had a look, it seemed fine".

The check on shop pickups deserves a word: it verifies a fact that **we** know about the business (nothing is delivered when people come and collect their order). Data are checked with knowledge of the business, not only with technical rules.

One last preparation: loading, in a single query, a pandas table with "one row per order" and the customer's city, which we will work on from here.

```python
df = pd.read_sql_query("""
    SELECT o.order_id, o.customer_id, o.order_date, o.channel, o.amount,
           o.delivery_days, o.satisfaction, k.city
    FROM orders o JOIN customers k USING(customer_id)
    ORDER BY o.order_date, o.order_id
""", con, parse_dates=["order_date"])
df["month"] = df["order_date"].dt.month
print(df.shape)
print(df.dtypes.to_string())
```
<!--output-->
```text
(400, 9)
order_id                  int64
customer_id               int64
order_date       datetime64[us]
channel                     str
amount                  float64
delivery_days             int64
satisfaction              int64
city                        str
month                     int32
```

### P.3 Step 2: a snapshot of the year (question 1)

We start with the basic figures, **computed in SQL** (the database is what aggregates efficiently):

```python
total = pd.read_sql_query("""
    SELECT COUNT(*) AS orders, COUNT(DISTINCT customer_id) AS active_customers,
           ROUND(SUM(amount), 2) AS revenue, ROUND(AVG(amount), 2) AS average_order
    FROM orders""", con)
print(total.to_string(index=False))
```
<!--output-->
```text
 orders  active_customers  revenue  average_order
    400                66  24098.3          60.25
```

Then the rhythm of the year, with the month-to-month change computed by a **window function** (`LAG`, section 5.3):

```python
monthly = pd.read_sql_query("""
    WITH m AS (
        SELECT CAST(strftime('%m', order_date) AS INTEGER) AS month,
               COUNT(*) AS orders, ROUND(SUM(amount), 2) AS revenue
        FROM orders GROUP BY month
    )
    SELECT month, orders, revenue,
           ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) / LAG(revenue) OVER (ORDER BY month), 1) AS change_pct
    FROM m ORDER BY month
""", con)
print(monthly.to_string(index=False))
```
<!--output-->
```text
 month  orders  revenue  change_pct
     1      16    996.4         NaN
     2      20   1167.6        17.2
     3      25   1687.1        44.5
     4      36   1843.0         9.2
     5      36   2314.1        25.6
     6      33   2490.7         7.6
     7      42   2570.9         3.2
     8      44   2434.9        -5.3
     9      31   1713.0       -29.6
    10      20   1271.7       -25.8
    11      40   2284.0        79.6
    12      57   3324.9        45.6
```

And the breakdown by channel and by product category (a three-table join: order lines → products → categories):

```python
channels = pd.read_sql_query("""
    SELECT channel, COUNT(*) AS orders, ROUND(SUM(amount), 2) AS revenue,
           ROUND(100.0 * SUM(amount) / (SELECT SUM(amount) FROM orders), 1) AS revenue_share_pct,
           ROUND(AVG(amount), 2) AS average_order
    FROM orders GROUP BY channel ORDER BY revenue DESC""", con)
print(channels.to_string(index=False))
print()
categories = pd.read_sql_query("""
    SELECT g.name AS category, SUM(l.quantity) AS items,
           ROUND(SUM(l.quantity * l.unit_price), 2) AS revenue
    FROM order_lines l
    JOIN products p USING(product_id) JOIN categories g USING(category_id)
    GROUP BY g.name ORDER BY revenue DESC""", con)
print(categories.to_string(index=False))
```
<!--output-->
```text
channel  orders  revenue  revenue_share_pct  average_order
Website     148   8806.5               36.5          59.50
   Shop     114   8528.3               35.4          74.81
 Social     138   6763.5               28.1          49.01

 category  items  revenue
  Jewelry    200  7006.20
 Textiles    184  6994.13
  Pottery    180  6950.23
Cosmetics    196  3147.74
```

> 🛠️ **Application: a single glance.** A twelve-row table is hard to read; a chart is read in two seconds. Here is the monthly revenue **stacked by channel** (left) and, to prepare question 3, the average satisfaction by delivery time (right, with its 95% confidence interval).

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
color = {"Shop": AQUA, "Website": BLUE, "Social": ORANGE}
month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.25, 1]})

# Left panel: monthly revenue stacked by channel
revenue = df.pivot_table(index="month", columns="channel", values="amount", aggfunc="sum").reindex(range(1, 13)).fillna(0)
base = np.zeros(12)
for channel in ["Shop", "Website", "Social"]:
    ax1.bar(range(1, 13), revenue[channel], bottom=base, color=color[channel], width=0.75, label=channel)
    base += revenue[channel].to_numpy()
ax1.set_xticks(range(1, 13))
ax1.set_xticklabels(month_labels, fontsize=8)
ax1.set_ylabel("revenue ($)")
ax1.set_title("Monthly revenue, by channel")
ax1.legend(frameon=False, ncol=3, loc="upper left", fontsize=8)
ax1.grid(axis="x", visible=False)
```

Then the right panel: the average satisfaction for each bracket of delivery time, with its 95% confidence interval (Student's distribution, section 3.3), and the code that saves the figure.

```python
# Right panel: average satisfaction by delivery time (delivered orders)
delivered = df[df["channel"] != "Shop"]
brackets = [(1, 2), (3, 4), (5, 6), (7, 8), (9, 20)]
labels = ["1-2", "3-4", "5-6", "7-8", "9+"]
means, half_ci = [], []
for a, b in brackets:
    s = delivered.loc[delivered["delivery_days"].between(a, b), "satisfaction"]
    h = stats.t.ppf(0.975, len(s) - 1) * s.std(ddof=1) / np.sqrt(len(s))
    means.append(s.mean()); half_ci.append(h)
ax2.errorbar(range(len(brackets)), means, yerr=half_ci, fmt="o-", color=ORANGE, capsize=4, lw=1.8)
ax2.set_xticks(range(len(brackets)))
ax2.set_xticklabels(labels)
ax2.set_xlabel("delivery time (days)")
ax2.set_ylabel("average satisfaction (1 to 5)")
ax2.set_title("The longer the wait, the lower the rating")
y_top = max(m + h for m, h in zip(means, half_ci)); y_bottom = min(m - h for m, h in zip(means, half_ci))
ax2.set_ylim(y_bottom - 0.15, y_top + 0.15)      # margin so that no error bar is cut off
plt.tight_layout()
plt.savefig("figures/ch07-project-overview.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Left: the shop's monthly revenue in 2025, stacked by channel. Right: average satisfaction of delivered orders by delivery time, with a 95% confidence interval.](figures/ch07-project-overview.png)

**What these figures show for question 1.** (The numbers below are read from the outputs above.)

- Revenue for the year is **\$24,098.30** for 400 orders (average order value **\$60.25**), which readers of chapter 3 will recognize.
- Business is **highly seasonal**: the low point is in January (\$996) and the peak in December (\$3,325), **a factor of 3.3** between the two. May to August forms a high plateau, followed by a drop in September and October, then a rebound as the holidays approach.
- **No channel dominates.** The Shop and Website channels each bring in roughly a third of revenue; the Social channel (social media), with a comparable number of orders (138, against 148 for the website and 114 in the shop), weighs less (28%): its orders are smaller. That is precisely the point of question 2.

A remark on the right-hand chart: the last bracket (9 days and more) has a **very wide** confidence interval, because it contains only a few orders. An isolated point proves nothing; it is the **overall trend** of the five brackets that is convincing. We will put a number on it in step 4.

### P.4 Step 3: do social media customers spend less? (question 2)

Let us rephrase the question so that it can be tested. The owner sees that the orders of customers coming from social media *seem* smaller. What she wants to know is this: **does the difference observed in our 400 orders reflect a real difference between the groups of customers, or could it be due to the luck of the sample?** This is exactly the setting of chapter 3: a test comparing two means (Welch, section 3.4), together with a **confidence interval** (3.3) and a measure of **effect size**, because "significant" does not mean "important" (3.5).

We have **three comparisons** to make (Shop–Social, Shop–Website, Website–Social). According to section 3.5, testing three times increases the risk of a false alarm: we will correct the p-values with **Holm's** method.

```python
from scipy import stats

amounts = {c: g["amount"].to_numpy() for c, g in df.groupby("channel")}
pairs = [("Shop", "Social"), ("Shop", "Website"), ("Website", "Social")]

rows = []
for a, b in pairs:
    x, y = amounts[a], amounts[b]
    res = stats.ttest_ind(x, y, equal_var=False)              # Welch's test
    ci = res.confidence_interval(0.95)                         # 95% CI for the difference in means
    s_pooled = np.sqrt(((len(x) - 1) * x.var(ddof=1) + (len(y) - 1) * y.var(ddof=1)) / (len(x) + len(y) - 2))
    rows.append({"comparison": f"{a} - {b}", "diff_usd": x.mean() - y.mean(),
                 "ci95_low": ci.low, "ci95_high": ci.high, "p_raw": res.pvalue,
                 "cohen_d": (x.mean() - y.mean()) / s_pooled})
tab = pd.DataFrame(rows)
```

Then Holm's correction, written by hand: we sort the p-values, multiply the smallest by 3, the next by 2 and the last by 1, force the sequence to be increasing, and cap it at 1.

```python
# Holm's correction: sort the p-values, multiply the k-th smallest by (m - k + 1),
# force the sequence to be increasing, and cap it at 1.
m = len(tab)
order = tab["p_raw"].argsort().to_numpy()
corrected = np.empty(m)
current = 0.0
for rank, i in enumerate(order):
    current = max(current, min(1.0, (m - rank) * tab.loc[i, "p_raw"]))
    corrected[i] = current
tab["p_holm"] = corrected

with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 140):
    print(tab.to_string(index=False))
```
<!--output-->
```text
      comparison  diff_usd  ci95_low  ci95_high     p_raw  cohen_d    p_holm
   Shop - Social      25.8     16.66      34.94 8.016e-08   0.7222 2.405e-07
  Shop - Website     15.31     5.571      25.04  0.002188   0.3889  0.004377
Website - Social     10.49     2.393      18.59    0.0113   0.2996    0.0113
```

> 📐 **Reading the table.** `diff_usd` is the difference in average order value; `ci95_low` and `ci95_high` bracket the **true** difference with 95% confidence (in the sense of 3.3: the *method* brackets the truth in 95% of cases). **Cohen's d** expresses the difference as a number of standard deviations: about 0.2 is "small", 0.5 "medium", 0.8 "large". Finally, `p_holm` is the p-value **after** correction for multiple comparisons: this is the one to compare with 0.05.

All three differences are significant, even after correction. But p-values do not tell us how much these differences matter: the table shows that they are **of very different sizes**. The gap between Shop and Social is about \$26 per order (a Cohen's d above 0.7: a clearly visible difference), whereas the Website–Social gap is around \$10 (a d of about 0.3, rather small).

The amounts are **skewed** (3.1.3: the mean is pulled up by a few large orders). Let us check that the conclusion does not depend on this choice by comparing the **medians** too, with a **bootstrap** (3.3.5):

```python
rng = np.random.default_rng(42)
B = 5000
x, y = amounts["Shop"], amounts["Social"]
diffs = np.empty(B)
for k in range(B):
    diffs[k] = np.median(rng.choice(x, len(x))) - np.median(rng.choice(y, len(y)))
low, high = np.percentile(diffs, [2.5, 97.5])
print(f"Shop median: ${np.median(x):.2f}   Social median: ${np.median(y):.2f}")
print(f"difference in medians: ${np.median(x) - np.median(y):.2f}   bootstrap 95% CI: [{low:.1f}, {high:.1f}]")
```
<!--output-->
```text
Shop median: $64.85   Social median: $41.50
difference in medians: $23.35   bootstrap 95% CI: [14.6, 31.6]
```

The difference in medians is of the same order as the difference in means, and its interval clearly excludes zero: the conclusion is **robust**.

> ⚠️ **What these tests do not say.** They establish that orders in the Social channel are smaller; they do **not explain why** (cheaper products? younger customers? impulse purchases?). Above all, a smaller order does not mean a less profitable channel: we have neither the costs, nor the time spent, nor the margin. Saying "Social customers spend less per order" is a fact; saying "Social is not worth the effort" would be a conclusion that these data **do not allow** us to draw.

### P.5 Step 4: do delays lower satisfaction? (question 3)

Here we are no longer comparing groups but **relating two variables**: delivery time (in days) and satisfaction (from 1 to 5). One essential detail: the Shop channel has a delivery time of zero by construction (customers leave with their order). If we included it, we would mix two effects: "did the customer have to wait?" and "did the customer come to the shop?". To isolate the effect of the **delivery time**, we restrict ourselves to the **delivered** orders (Website and Social).

```python
delivered = df[df["channel"] != "Shop"].copy()
print(len(delivered), "delivered orders")
print(delivered.groupby("channel")["delivery_days"].agg(["count", "mean", "median", "max"]).round(2))
print()
r_pearson = delivered["delivery_days"].corr(delivered["satisfaction"])
r_spearman = stats.spearmanr(delivered["delivery_days"], delivered["satisfaction"])
print(f"Pearson correlation  : {r_pearson:.3f}")
print(f"Spearman correlation : {r_spearman.statistic:.3f}  (p = {r_spearman.pvalue:.1e})")
```
<!--output-->
```text
286 delivered orders
         count  mean  median  max
channel                          
Social     138  4.49     4.0    9
Website    148  4.70     4.0   13

Pearson correlation  : -0.407
Spearman correlation : -0.365  (p = 1.9e-10)
```

We computed **two** correlations. Pearson measures the *linear* relationship; Spearman works on ranks and does not assume linearity (3.1.7), which suits a rating from 1 to 5 better (an **ordinal** variable, 3.1.1). Both say the same thing: a moderate negative correlation. (In 3.1.7, we found about −0.53 on **all** the orders; the value is weaker here because we removed the Shop channel, whose zero delivery times and high ratings artificially strengthened the link. It is a good example of how a decision about **scope** changes a figure.)

Now let us quantify **the average effect of one extra day**. It is the slope of the least squares line (1.3: we choose the line that minimizes the sum of squared errors; the formula below is the solution):

$$\hat b=\frac{\sum_i (d_i-\bar d)(s_i-\bar s)}{\sum_i (d_i-\bar d)^2}$$

where $d_i$ is the delivery time of order $i$ and $s_i$ its satisfaction rating.

```python
d = delivered["delivery_days"].to_numpy(dtype=float)
s = delivered["satisfaction"].to_numpy(dtype=float)
slope = np.sum((d - d.mean()) * (s - s.mean())) / np.sum((d - d.mean()) ** 2)
intercept = s.mean() - slope * d.mean()
print(f"least squares line: satisfaction = {intercept:.2f} + ({slope:.3f}) x days")

# Bootstrap confidence interval (we resample whole ORDERS)
rng = np.random.default_rng(7)
slopes = np.empty(5000)
for k in range(5000):
    idx = rng.integers(0, len(d), len(d))
    dk, sk = d[idx], s[idx]
    slopes[k] = np.sum((dk - dk.mean()) * (sk - sk.mean())) / np.sum((dk - dk.mean()) ** 2)
slope_low, slope_high = np.percentile(slopes, [2.5, 97.5])
print(f"bootstrap 95% CI for the slope: [{slope_low:.3f}, {slope_high:.3f}]")
```
<!--output-->
```text
least squares line: satisfaction = 4.58 + (-0.180) x days
bootstrap 95% CI for the slope: [-0.228, -0.129]
```

Each additional day of delivery is associated with a drop in satisfaction of about **0.18 points** (on a 5-point scale), and the confidence interval, which does not contain zero, rules out a zero effect. To put it in concrete terms, let us compare **groups of delivery times** (then the same slope, channel by channel, to check that the effect is not a mere artifact of mixing Website and Social):

```python
delivered["group"] = pd.cut(delivered["delivery_days"], bins=[0, 3, 6, 100], labels=["1-3 days", "4-6 days", "7+ days"])
print(delivered.groupby("group", observed=True)["satisfaction"].agg(orders="count", mean="mean").round(2))
print()
for channel, g in delivered.groupby("channel"):
    res = stats.linregress(g["delivery_days"], g["satisfaction"])
    print(f"{channel:10s} slope = {res.slope:.3f} points/day   (r = {res.rvalue:.2f}, {len(g)} orders)")
```
<!--output-->
```text
          orders  mean
group                 
1-3 days      88  4.03
4-6 days     156  3.76
7+ days       42  3.17

Social     slope = -0.182 points/day   (r = -0.38, 138 orders)
Website    slope = -0.181 points/day   (r = -0.44, 148 orders)
```

The three groups are clearly ordered: the longer the delivery time, the lower the average satisfaction, with a gap of **about 0.9 points** between fast deliveries (1 to 3 days) and slow ones (7 days and more). And the slope is about the same in both channels: the phenomenon is not a mixing effect.

One last, natural question from the owner: "*if I brought all my delivery times above 5 days down to 5 days, what would I gain?*" The calculation is easy with the line, and the answer must be worded with **caution**:

```python
slow = delivered[delivered["delivery_days"] > 5]
gain_per_order = (slope * (5 - slow["delivery_days"])).mean()   # slope < 0 and (5 - days) < 0: gain > 0
share = len(slow) / len(delivered)
print(f"{len(slow)} delivered orders out of {len(delivered)} ({100 * share:.0f}%) take more than 5 days")
print(f"expected gain in satisfaction on these orders : +{gain_per_order:.2f} points")
print(f"gain over all deliveries                      : +{share * gain_per_order:.3f} points")
```
<!--output-->
```text
74 delivered orders out of 286 (26%) take more than 5 days
expected gain in satisfaction on these orders : +0.36 points
gain over all deliveries                      : +0.094 points
```

> ⚠️ **Association is not causation.** The slope describes how the two variables **vary together** in our data. It does not prove that shortening delivery times *will* raise the ratings: a hidden factor could act on both at once (perhaps large orders are both slower to prepare and placed by more demanding customers). Here the data are simulated and the relationship was built to be real, but in a real study the honest sentence would be: "*orders delivered more slowly are associated with lower ratings, by about 0.18 points per day*". Telling correlation from causation is one of the great themes of Volume II (chapter 7, optional).

### P.6 Step 5: who to contact in January? (question 4)

This question is not a test: it is **segmentation**. We want a clear list of customers to contact, and a reason to contact them. We build it in SQL with CTEs (5.3) and `NTILE` (workbook, application 5.6). Two criteria:

- **Value**: the customer's total revenue in 2025;
- **Recency**: the number of days since their last order, as of the reference date of December 31, 2025.

First, the principle of **concentration**: what share of revenue comes from the 25% of customers who buy the most? (This is the Pareto principle, often called "80/20".)

```python
concentration = pd.read_sql_query("""
    WITH per_customer AS (
        SELECT customer_id, SUM(amount) AS revenue FROM orders GROUP BY customer_id
    ), classes AS (
        SELECT customer_id, revenue, NTILE(4) OVER (ORDER BY revenue DESC) AS quartile FROM per_customer
    )
    SELECT quartile, COUNT(*) AS customers, ROUND(SUM(revenue), 2) AS revenue,
           ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM per_customer), 1) AS revenue_share_pct
    FROM classes GROUP BY quartile ORDER BY quartile
""", con)
print(concentration.to_string(index=False))
```
<!--output-->
```text
 quartile  customers  revenue  revenue_share_pct
        1         17  14063.4               58.4
        2         17   5678.4               23.6
        3         16   3086.4               12.8
        4         16   1270.1                5.3
```

The first quartile (the best customers) accounts for a little more than half of revenue: a **concentrated** customer base. Losing one of these customers costs far more than losing a small one.

Now let us look for the **valuable customers who have gone quiet**: those whose value is in the top two quartiles but who have not ordered anything for more than 90 days.

```python
to_contact = pd.read_sql_query("""
    WITH per_customer AS (
        SELECT k.customer_id, k.first_name, k.last_name, k.city,
               COUNT(o.order_id) AS orders,
               COALESCE(SUM(o.amount), 0) AS revenue,
               MAX(o.order_date) AS last_date
        FROM customers k LEFT JOIN orders o USING(customer_id)
        GROUP BY k.customer_id
    ), classes AS (
        SELECT *, julianday('2025-12-31') - julianday(last_date) AS days_since,
               NTILE(4) OVER (ORDER BY revenue DESC) AS value_quartile
        FROM per_customer WHERE orders > 0
    )
    SELECT first_name || ' ' || last_name AS customer, city, orders, ROUND(revenue, 2) AS revenue_2025,
           last_date AS last_order, CAST(days_since AS INTEGER) AS days_since
    FROM classes
    WHERE days_since > 90 AND value_quartile <= 2
    ORDER BY revenue DESC
""", con)
print(len(to_contact), "valuable customers to contact:")
print(to_contact.to_string(index=False))
never = single_number("SELECT COUNT(*) FROM customers k WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = k.customer_id)")
print(f"\n(in addition, {never} registered customers have never ordered: a different campaign, for a first order)")
```
<!--output-->
```text
5 valuable customers to contact:
   customer   city  orders  revenue_2025 last_order  days_since
 Alex Kelly City E       5         393.0 2025-07-26         158
 Lina Evans City B       4         297.8 2025-08-17         136
 Hugo Kelly City C       6         294.9 2025-09-24          98
Theo Miller City C       6         284.0 2025-08-30         123
 Noah Kelly City G       7         270.3 2025-09-26          96

(in addition, 14 registered customers have never ordered: a different campaign, for a first order)
```

> 💡 **Two lists, two messages.** Customers who **bought a lot and then disappeared** should get a personal message ("it has been a while, here is what's new"). Customers who **signed up but never ordered** call for a first-order offer instead. Mixing them blurs the message.

### P.7 Step 6: write the report

All the work so far is worth something only if it turns into a **clear message**. A report for the owner fits on one page, contains no jargon, gives the key figures, makes recommendations and **states its limits**.

A good practice, inherited from chapter 6 (reproducible research): **never copy a figure by hand** into a report. We generate the text from the results already computed. If the data change tomorrow, the report updates itself.

A small formatting function (comma for thousands, fixed number of decimals), then the values to quote:

```python
month_names = ["January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]


def fmt(x, decimals=2):
    """Readable format: 24098.3 -> '24,098.30'."""
    return f"{x:,.{decimals}f}"

total_revenue = total.loc[0, "revenue"]
peak_month = monthly.loc[monthly["revenue"].idxmax()]
low_month = monthly.loc[monthly["revenue"].idxmin()]
t_ss = tab.iloc[0]       # Shop - Social
groups = delivered.groupby("group", observed=True)["satisfaction"].mean()
top_quartile_share = concentration.loc[0, "revenue_share_pct"]
```

Then the text of the report itself: a template in two pieces, in which each number is replaced by the computed value.

```python
report1 = f"""2025 REPORT: THE SHOP
{"=" * 60}

1. The year in brief
   - Revenue: ${fmt(total_revenue)} for {int(total.loc[0, 'orders'])} orders
     (average order value: ${fmt(total.loc[0, 'average_order'])}).
   - A highly seasonal rhythm: low point in {month_names[int(low_month['month']) - 1]} (${fmt(low_month['revenue'], 0)}),
     peak in {month_names[int(peak_month['month']) - 1]} (${fmt(peak_month['revenue'], 0)}).

2. Do social media customers spend less?
   - Yes: an order from social media is ${fmt(t_ss['diff_usd'])} smaller than an order in the shop
     (95% confidence interval: ${fmt(t_ss['ci95_low'])} to ${fmt(t_ss['ci95_high'])}).
   - This gap is not due to chance (corrected p < 0.001) and it is a clear one (Cohen's d = {fmt(t_ss['cohen_d'])}).
   - Caution: we know neither the margins nor the time spent. A smaller order
     does not mean a less profitable channel.

"""
```

Then the rest of the template (delays, customers to contact, limits) and the printing of the full report:

```python
report2 = f"""3. Delays weigh on satisfaction
   - Each extra day of delivery is associated with {fmt(abs(slope), 2)} points less satisfaction
     (95% interval: {fmt(abs(slope_high), 2)} to {fmt(abs(slope_low), 2)}).
   - Delivery in 1 to 3 days: {fmt(groups.iloc[0])} / 5; in 7 days or more: {fmt(groups.iloc[2])} / 5.
   - {len(slow)} deliveries out of {len(delivered)} take more than 5 days: that is where there is something to gain.

4. Customers to contact in January
   - {len(to_contact)} valuable customers have been silent for more than 90 days; the {int(concentration.loc[0, 'customers'])} best customers
     bring in {fmt(top_quartile_share, 1)}% of revenue.
   - {never} registered customers have never ordered: plan a first-order offer.

Limits: a single year of data; no costs; association is not causation.
"""
print(report1 + report2)
```
<!--output-->
```text
2025 REPORT: THE SHOP
============================================================

1. The year in brief
   - Revenue: $24,098.30 for 400 orders
     (average order value: $60.25).
   - A highly seasonal rhythm: low point in January ($996),
     peak in December ($3,325).

2. Do social media customers spend less?
   - Yes: an order from social media is $25.80 smaller than an order in the shop
     (95% confidence interval: $16.66 to $34.94).
   - This gap is not due to chance (corrected p < 0.001) and it is a clear one (Cohen's d = 0.72).
   - Caution: we know neither the margins nor the time spent. A smaller order
     does not mean a less profitable channel.

3. Delays weigh on satisfaction
   - Each extra day of delivery is associated with 0.18 points less satisfaction
     (95% interval: 0.13 to 0.23).
   - Delivery in 1 to 3 days: 4.03 / 5; in 7 days or more: 3.17 / 5.
   - 74 deliveries out of 286 take more than 5 days: that is where there is something to gain.

4. Customers to contact in January
   - 5 valuable customers have been silent for more than 90 days; the 17 best customers
     bring in 58.4% of revenue.
   - 14 registered customers have never ordered: plan a first-order offer.

Limits: a single year of data; no costs; association is not causation.
```

> 🛠️ **Reread this report as if you were the owner.** Is there a word she would not understand ("Cohen's d", "bootstrap")? In the final report, we keep the **figure** and hide the **method**: the technical appendix is the rest of this project, stored in the repository. In the version above, "Cohen's d" is deliberately kept so that you can see where each figure comes from; in the document handed to the owner, we would simply write "a clear difference".

### P.8 Make the project reproducible

A project is finished only when **somebody else can redo it**. Here is the checklist from chapter 6, applied to this project:

| Action | Why | Where to learn it |
|---|---|---|
| A clean folder: `data/`, `sql/`, `analysis/`, `figures/`, `report/` | everything can be found | 6.3 |
| Version control with **Git**, one commit per logical step | you can go back and explain the changes | 6.1 |
| Fix the **seeds** (`default_rng(42)`, `default_rng(7)`) | same results at every run | 3.7, 6.5 |
| List the library versions (`requirements.txt`) | the environment can be recreated | 6.3 |
| Keep the checks from step 1 in the script | doubtful data are caught | 4.6 |
| One **notebook or script** that goes from the raw data to the report | a single action redoes everything | 6.2, 6.5 |

Here is one possible folder structure. It is given as an example (not run): adapt it to your needs.

```text
shop-study-2025/
├── README.md              <- the question, how to rerun, the versions
├── requirements.txt
├── data/
│   └── shop.db
├── sql/                   <- each query in its own file: 01_monthly_revenue.sql, ...
├── analysis/
│   ├── 01_checks.py
│   ├── 02_comparisons.py
│   └── 03_report.py
├── figures/
└── report/
    └── report-2025.md
```

### P.9 What this study does not say, and what comes next

An honest study ends with its **limits**:

- **A single year**: impossible to tell true seasonality from something specific to 2025.
- **No costs**: we have talked about revenue, never about **profit**. The social media channel could be very profitable if selling there costs little.
- **No causation**: the relationships we found are **associations**; to know whether shortening delivery times *would improve* the ratings, we would need an experiment (Volume II, optional chapter 7 on causal inference, and chapter 8 on the design of experiments).
- **Simple variables**: we did not take into account, for example, the delivery city, the type of product or the customers themselves (a very demanding customer always gives low ratings). The models of Volume II (multiple regression, mixed models) make it possible to **account for several factors at once**.

> ✅ **Key takeaways.** What you have just done, from the owner's question to the report, is the **basic cycle of data science**: *ask the question → check the data → describe → compare or relate rigorously → conclude with caution → make it reproducible*. The next volumes will add tools (regression, machine learning, time series…), but this cycle will not change.

## Self-assessment

**How to use it.** Answer **out loud or in writing** before looking at the solution, in one or two sentences. If you do not know, note the section given and go and reread it: this is not a failure, it is the purpose of the exercise. Twenty-five correct answers out of thirty are the sign of a volume well learned.

### Mathematics (chapter 1)

1. What does the equality $A\mathbf v=\lambda\mathbf v$ mean?
2. In which direction should you move to make a function **decrease** as fast as possible?
3. Why is `0.1 + 0.2 == 0.3` equal to `False` in Python, and how do you compare two decimal numbers properly?
4. The owner wants to display 3 products chosen from 8 in a window, regardless of order. How many window displays are possible?

### Probability (chapter 2)

5. A disease affects 1% of the population. A test detects it in 90% of cases, but gives a false positive for 5% of healthy people. You test positive: what is the probability that you are ill?
6. What is the difference between the law of large numbers and the central limit theorem?
7. Order amounts have a standard deviation of \$38. What is the standard deviation of the **mean** of 400 orders?
8. Which distribution for (a) the number of orders received in one hour; (b) whether or not an order is returned?

### Statistics (chapter 3)

9. Why do we divide by $n-1$ and not by $n$ to estimate a variance?
10. What does "95% confidence interval" mean? What does it **not** mean?
11. What is a p-value? Give one common misinterpretation.
12. You run 20 independent tests at the 5% level when **no** effect exists. How many false positives do you expect, and what is the probability of getting **at least one**?
13. When should you prefer the median to the mean?
14. A test gives $p = 10^{-9}$ for a difference of \$0.30 between two average order values. Is this good news?

### Programming (chapter 4)

15. Why is testing whether an element is present so much faster in a `set` or a `dict` than in a large `list`?
16. Why is `df["amount"].sum()` better than a `for` loop over the rows?
17. What does `df.groupby("channel")["amount"].mean()` return: what type, and what index?
18. Give two ways of making a chart misleading.
19. At most how many comparisons does binary search make on a sorted list of one million elements?
20. What is a unit test for, and why is it worth more than "I had a look, it seemed fine"?

### SQL (chapter 5)

21. What is the difference between a primary key and a foreign key?
22. What is the difference between `WHERE` and `HAVING`?
23. You want the list of **all** customers with their number of orders, including those who have never ordered. Which join?
24. Why does `WHERE phone = NULL` never return anything, and what should you write instead?
25. How does a window function (`OVER`) differ from a `GROUP BY`?
26. Why normalize a database (up to 3NF)?

### Tools (chapter 6)

27. What is the difference between `git add` and `git commit`?
28. Why can a notebook give different results depending on who runs it, and how do you guard against that?
29. What is a `requirements.txt` file for?
30. Which command quickly counts the lines of a CSV file, and why must you subtract one?

### Checking the numerical answers

For the numerical questions, rather than trusting our memory, **let us compute**. The code below checks the answers to questions 3, 4, 5, 7, 12 and 19.

```python
import math

# Q3: floating-point arithmetic
print("Q3  0.1 + 0.2 == 0.3:", 0.1 + 0.2 == 0.3, "| with a tolerance:", math.isclose(0.1 + 0.2, 0.3))

# Q4: combinations
print("Q4  C(8,3) =", math.comb(8, 3))

# Q5: Bayes' formula
prevalence, sensitivity, false_positives = 0.01, 0.90, 0.05
p_positive = sensitivity * prevalence + false_positives * (1 - prevalence)
print(f"Q5  P(ill | positive test) = {sensitivity * prevalence / p_positive:.4f}")

# Q7: standard deviation of a mean
print(f"Q7  38 / sqrt(400) = ${38 / math.sqrt(400):.2f}")

# Q12: multiple testing
print(f"Q12 expected false positives: {20 * 0.05:.0f}; P(at least one) = {1 - 0.95 ** 20:.4f}")

# Q19: binary search
print("Q19 max comparisons for 1,000,000 elements:", math.ceil(math.log2(1_000_000 + 1)))
```
<!--output-->
```text
Q3  0.1 + 0.2 == 0.3: False | with a tolerance: True
Q4  C(8,3) = 56
Q5  P(ill | positive test) = 0.1538
Q7  38 / sqrt(400) = $1.90
Q12 expected false positives: 1; P(at least one) = 0.6415
Q19 max comparisons for 1,000,000 elements: 20
```

## Solutions to the questions

**1.** $\mathbf v$ is an **eigenvector** of $A$: the matrix does not change its direction, it stretches (or shrinks) it by a factor $\lambda$, the **eigenvalue**. (1.1.3)

**2.** In the direction **opposite to the gradient**, which points toward the steepest ascent. This is the principle of gradient descent. (1.2 and 1.3)

**3.** Decimal numbers are stored in binary, and $0.1$ has no finite binary representation: only an **approximation** is stored. We compare with a tolerance (`math.isclose`, `np.isclose`), never with `==`. (1.5)

**4.** $\binom{8}{3}=\dfrac{8!}{3!\,5!}=56$ window displays. Since order does not matter, we divide the $8\times7\times6=336$ arrangements by the $3!=6$ ways of ordering them. (1.6)

**5.** About **15.4%**, far from the 90% most people guess. Out of 1,000 people, 10 are ill (9 detected) and 990 are healthy (about 49.5 false positives): only $9$ positives out of about $58.5$ are really ill. That is what happens when the disease is rare. (2.1)

**6.** The law of large numbers says that the **sample mean converges** to the expected value as $n$ grows; the central limit theorem describes **how it fluctuates** around it: approximately according to a normal distribution with standard deviation $\sigma/\sqrt n$, whatever the original distribution. (2.4)

**7.** $38/\sqrt{400}=38/20=1.9$, that is \$1.90: the mean is much more stable than each individual order. That is the reason we average. (2.4)

**8.** (a) A **Poisson** distribution (rare, independent events in an interval of time); (b) a **Bernoulli** distribution (two outcomes), or binomial if we count the number of returns out of $n$ orders. (2.2)

**9.** Because we measure deviations from the mean **of the sample**, which is itself fitted to the data: the deviations are slightly too small. Dividing by $n-1$ corrects this bias and makes the estimator **unbiased**. (3.2)

**10.** The **method** produces an interval that contains the true value in 95% of possible samples. It does **not** mean "a 95% chance that the true value is in this particular interval": once computed, the interval either contains the true value or does not. (3.3.2)

**11.** The probability of observing a result **at least as extreme** as ours, *if the null hypothesis were true*. Common misinterpretation: "it is the probability that the null hypothesis is true". (3.5.1 and 3.5.2)

**12.** We expect $20\times0.05=1$ false positive, and the probability of at least one is $1-0.95^{20}\approx64\%$: hence the need to correct for multiple testing. (3.5.5)

**13.** When the distribution is **skewed** or contains **extreme values** (amounts, incomes, durations): the median is robust, while the mean is pulled by the tail. (3.1.3)

**14.** Not really: with enough data, even a tiny difference becomes "significant". \$0.30 on a \$60 order has **no practical importance**. Always look at the **effect size** and the confidence interval, not only at the p-value. (3.5.3)

**15.** A `set` or a `dict` uses a **hash table**: it computes directly where the element is (almost constant cost). A list has to be **scanned** element by element (cost proportional to its size). (4.3.2 and 4.8)

**16.** The vectorized sum runs in **compiled code** on a contiguous array, without the overhead of the Python interpreter on every row: it is usually much faster (at least several times, often far more depending on the size of the array), and shorter to write. (4.4 and 4.8)

**17.** A pandas **Series** whose index is the channel (Shop, Social, Website) and whose values are the average amounts. (4.4)

**18.** For example: **truncating the vertical axis** (a real gap of 2% can look like a ratio of 5 to 1), using a **3D pie chart** (perspective distorts the areas) or a **double vertical axis** (any correlation can be made "visible" by choosing the scales). A bar must always start from zero. (4.5.6)

**19.** **20** comparisons at most ($2^{20}=1{,}048{,}576>10^6$): each comparison halves the search interval. Searching an unsorted list would take up to a million. (4.3.5)

**20.** A unit test **checks automatically** that a function returns the expected result on known cases. Rerun at every change, it catches a regression immediately; a quick look forgets the edge cases and cannot be replayed. (4.6)

**21.** The **primary key** uniquely identifies each row of a table. A **foreign key** is a column that references the primary key of another table: it is what creates the link between the tables. (5.1)

**22.** `WHERE` filters the **rows** before grouping; `HAVING` filters the **groups** after aggregation (for example "customers with more than 5 orders"). (5.2.4)

**23.** A **`LEFT JOIN`** from `customers` to `orders`: it keeps all the customers, with `NULL` (or 0 after a `COUNT` on the right-hand column) for those who have no order. An `INNER JOIN` would make them disappear. (5.2.5)

**24.** Because `NULL` means "unknown": comparing anything with `NULL` gives "unknown", never "true". You must write `WHERE phone IS NULL`. (5.2.7)

**25.** `GROUP BY` **reduces** several rows to a single one per group; a window function **keeps all the rows** and adds a column computed over a "window" of neighboring rows (ranking, running total, previous row). (5.3.1)

**26.** To **avoid redundancy** (the same information written in several places) and therefore update, insertion and deletion **anomalies**: each fact is stored **only once**. (5.4)

**27.** `git add` **prepares** the changes (staging area); `git commit` **records** what has been prepared in the history, with a message. This lets you put together coherent commits. (6.1.3)

**28.** Because cells can be run **out of order**, and the kernel keeps in memory variables that no longer exist in the file: this is the **hidden state**. Protection: *Restart & Run All* before sharing the notebook or taking a result from it. (6.2.3)

**29.** It **lists the libraries and their versions** that are needed, so that anyone can recreate the same environment (`pip install -r requirements.txt`). (6.3.6)

**30.** `wc -l file.csv`. You must subtract **1**: the first line is the header (the column names), not an observation. (6.3)

### Your self-assessment grid

For each line, tick mentally: **I can explain it** / **I can do it** / **to review**. The sections to reread are given.

| Skill | Where to work on it again |
|---|---|
| Handle vectors and matrices, interpret eigenvalues and the SVD | 1.1 |
| Differentiate, compute a gradient, run a gradient descent | 1.2, 1.3 |
| Compute with conditional probabilities and apply Bayes | 2.1 |
| Choose a distribution and compute its expected value and variance | 2.2, 2.3 |
| Explain the law of large numbers and the central limit theorem | 2.4 |
| Describe a dataset (center, spread, shape) and plot it | 3.1 |
| Estimate a parameter, build and interpret a confidence interval | 3.2, 3.3 |
| Carry out a test, read a p-value, correct for multiple testing | 3.4, 3.5 |
| Write a Python program with functions, loops, dictionaries | 4.1, 4.3 |
| Handle a table with pandas (filter, group, join) | 4.4 |
| Produce an honest, readable chart | 4.5 |
| Write SQL queries with joins and aggregations | 5.2 |
| Use window functions and CTEs | 5.3 |
| Design a normalized schema | 5.1, 5.4 |
| Version a project with Git | 6.1 |
| Use notebooks, the command line and virtual environments | 6.2, 6.3 |
| Carry out a small project from start to finish | Volume project |
