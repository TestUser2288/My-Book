## 3.3 Window functions

`GROUP BY` flattens the rows: one row per group, and the detail is lost. Yet many analysis questions ask for **both at once**: keep each row **and** place it relative to its group (its share of the customer's total, its rank in its category, the gap with the previous month, the running total since January). **Window functions** answer exactly this need. They are the most powerful tool you will learn in this chapter: once mastered, they replace dozens of lines of spreadsheet formulas or code.

### 3.3.1 Aggregating without losing the detail

Here is a simple example. For a given customer (number 2), we want to display each of their purchase lines of 2025 **and** the share it represents in their purchases of the year:

```sql
SELECT o.order_id, o.customer_id, ROUND(l.amount, 2) AS amount,
       ROUND(SUM(l.amount) OVER (PARTITION BY o.customer_id), 2) AS customer_total,
       ROUND(100 * l.amount / SUM(l.amount) OVER (PARTITION BY o.customer_id), 1) AS share_pct
FROM orders o
JOIN order_lines l USING (order_id)
WHERE o.customer_id = 2 AND o.order_date >= '2025-01-01'
ORDER BY o.order_id
LIMIT 5
```
<!--output-->
```text
 order_id  customer_id  amount  customer_total  share_pct
    29212            2   24.62          211.18       11.7
    30003            2   24.52          211.18       11.6
    30003            2   28.74          211.18       13.6
    30003            2   22.56          211.18       10.7
    35090            2   21.43          211.18       10.1
```

Each purchase line is kept, and two new columns appear: the **customer's total** (\$211.18, repeated on every row) and the line's **share** of this total (from 10.1% to 13.6% here). The expression `SUM(l.amount) OVER (PARTITION BY o.customer_id)` reads: "*the sum of `amount`, computed over the window formed by all the rows of the same customer*". The sum is **not** a `GROUP BY`: no row was collapsed. With a `GROUP BY customer_id`, the result would have had a single row per customer, and the share of each line would have been impossible to compute.

> 💡 **Intuition.** A window function does two things. For **each row**, it looks at a set of related rows (the **window**) and computes a result over that set, then it **attaches** this result to the row. The window is defined by the `OVER (…)` clause.

### 3.3.2 Anatomy of a window function

A window function always has the same form: `function(…) OVER (PARTITION BY … ORDER BY … frame)`. Each element inside the parentheses is optional.

| Element | Role | Example |
|---|---|---|
| `PARTITION BY` | splits the rows into independent **groups**, like `GROUP BY` but without collapsing them | `PARTITION BY customer_id` |
| `ORDER BY` | **orders** the rows within the group (essential for a ranking or a running total) | `ORDER BY order_date` |
| **frame** | specifies **which rows** around the current row enter the calculation | `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` |

Three families of functions are used before `OVER`: the **aggregate** functions seen in 3.1 (`SUM`, `AVG`, `COUNT`, `MIN`, `MAX`), the **ranking** functions (`ROW_NUMBER`, `RANK`, `DENSE_RANK`, `NTILE`) and the **offset** functions (`LAG`, `LEAD`, `FIRST_VALUE`, `LAST_VALUE`).

One technical point decides whether your queries are correct: **window functions are computed after `WHERE`, `GROUP BY` and `HAVING`**, at the `SELECT` step (the figure in section 3.1.7). Consequence: a `WHERE` **removes rows before** the window sees them. Take the monthly change in revenue, computed with `LAG`, which returns the value of the previous row. If we filter on 2025 at the same query level as the `LAG`, the month of December 2024 no longer exists and January has no "previous month":

```sql
WITH monthly AS (
  SELECT strftime('%Y-%m', o.order_date) AS month, ROUND(SUM(l.amount), 0) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  GROUP BY month)
SELECT month, revenue, LAG(revenue) OVER (ORDER BY month) AS previous_revenue
FROM monthly
WHERE month >= '2025-01'
ORDER BY month
LIMIT 3
```
<!--output-->
```text
  month  revenue  previous_revenue
2025-01  89179.0               NaN
2025-02  72642.0           89179.0
2025-03  89787.0           72642.0
```

The revenue of January 2025 (\$89,179) has no previous month (`NaN`, a missing value), even though December 2024 does exist. **The filter was applied before the window.** The remedy is to compute the window in one step, then filter in the next (here, two levels with `WITH`):

```sql
WITH monthly AS (
  SELECT strftime('%Y-%m', o.order_date) AS month, ROUND(SUM(l.amount), 0) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  GROUP BY month),
changes AS (SELECT month, revenue, LAG(revenue) OVER (ORDER BY month) AS previous_revenue FROM monthly)
SELECT month, revenue, previous_revenue,
       ROUND(100.0 * (revenue - previous_revenue) / previous_revenue, 1) AS change_pct
FROM changes
WHERE month >= '2025-07'
ORDER BY month
```
<!--output-->
```text
  month  revenue  previous_revenue  change_pct
2025-07 111221.0          106930.0         4.0
2025-08  89898.0          111221.0       -19.2
2025-09 113453.0           89898.0        26.2
2025-10 120064.0          113453.0         5.8
2025-11 143892.0          120064.0        19.8
2025-12 183845.0          143892.0        27.8
```

(`WITH name AS (query)` sets a query aside under a name; we cover it in 3.4.) The table is precious for an analyst: August loses **19.2%** (the summer dip), September regains 26.2%, and the end of the year accelerates (+19.8% in November, **+27.8% in December**). The question "does revenue fall in August?" is settled by an offset, without copying a single cell.

### 3.3.3 Ranking: ROW_NUMBER, RANK, DENSE_RANK

The three ranking functions number the rows in a given order. They differ **on ties**:

| Function | Ties | Example of numbering (values 506, 506, 493, 467) |
|---|---|---|
| `ROW_NUMBER()` | numbers **all different** (one of the tied rows goes before the other, arbitrarily) | 1, 2, 3, 4 |
| `RANK()` | **same rank**, then a "gap" | 1, 1, 3, 4 |
| `DENSE_RANK()` | same rank, **no gap** | 1, 1, 2, 3 |

Let us see it on the five best-selling stationery products of 2025 (in quantity), where two items are tied:

```sql
WITH sales AS (
  SELECT p.product_name, SUM(l.quantity) AS qty
  FROM order_lines l JOIN orders o USING (order_id) JOIN products p USING (product_id)
  WHERE o.order_date >= '2025-01-01' AND p.category = 'Stationery'
  GROUP BY p.product_id)
SELECT product_name, qty,
       ROW_NUMBER() OVER (ORDER BY qty DESC) AS rn,
       RANK() OVER (ORDER BY qty DESC) AS rnk,
       DENSE_RANK() OVER (ORDER BY qty DESC) AS dense_rnk
FROM sales ORDER BY qty DESC LIMIT 5
```
<!--output-->
```text
   product_name  qty  rn  rnk  dense_rnk
Notebook nordic  506   1    1          1
     Pen modern  506   2    1          1
  Notepad matte  493   3    3          2
Planner compact  467   4    4          3
  Binder rustic  402   5    5          4
```

"Notebook nordic" and "Pen modern" sold **506** units each: `ROW_NUMBER` separates them arbitrarily (1 then 2), `RANK` gives both of them rank 1 then jumps to rank 3, `DENSE_RANK` moves on to rank 2 without a gap. The choice depends on the question: to **keep exactly the first n**, use `ROW_NUMBER` (and an explicit tie-breaker); to **keep all the winners**, `RANK`.

(We group by `product_id`, the real key, and display the name, which is unique for each identifier: here the golden rule of 3.1.6 is bent safely. SQL Server and Oracle would insist on `GROUP BY p.product_id, p.product_name`, which gives the same result; this is the version to write if your query has to travel.)

The most frequent use is the **top N per group**: "*the best-selling product of each category*". `PARTITION BY` restarts the ranking for each category. Since we cannot filter directly on the result of a window function (it is computed after the `WHERE`), we filter in an outer query:

```sql
SELECT category, product_name, qty FROM (
  SELECT p.category, p.product_name, SUM(l.quantity) AS qty,
         RANK() OVER (PARTITION BY p.category ORDER BY SUM(l.quantity) DESC) AS rnk
  FROM order_lines l JOIN orders o USING (order_id) JOIN products p USING (product_id)
  WHERE o.order_date >= '2025-01-01'
  GROUP BY p.product_id)
WHERE rnk = 1
ORDER BY category
```
<!--output-->
```text
  category        product_name  qty
      Bath         Soap nordic  447
  Cookware     Saucepan nordic  596
     Décor          Vase matte  698
    Garden Watering can nordic  675
      Home        Throw nordic  659
Stationery     Notebook nordic  506
Stationery          Pen modern  506
```

"Saucepan nordic" leads cookware (596 units), "Vase matte" leads décor (698), "Watering can nordic" leads garden (675). In stationery, **two** products come out, since `RANK` keeps ties: the result has seven rows for six categories. Note also that a window function can be applied **to an aggregate** (`SUM(l.quantity)` inside `RANK() OVER`): the `GROUP BY` runs first, then the window ranks the groups.

### 3.3.4 Comparing with the previous row: LAG and LEAD

`LAG(column)` returns the value of the **previous** row in the order of the window, `LEAD(column)` that of the **next** row; a second argument sets the number of rows (`LAG(x, 2)`). They are used to compute **gaps**, **changes** (as above) and **durations between events**. How much time goes by between two successive orders from the same customer?

```sql
SELECT customer_id, order_date,
       LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS previous_order,
       CAST(julianday(order_date) - julianday(LAG(order_date)
            OVER (PARTITION BY customer_id ORDER BY order_date, order_id)) AS INTEGER) AS gap_days
FROM orders
WHERE customer_id = 2
ORDER BY order_date
```
<!--output-->
```text
 customer_id order_date previous_order  gap_days
           2 2023-01-18            NaN       NaN
           2 2023-04-11     2023-01-18      83.0
           2 2023-09-27     2023-04-11     169.0
           2 2024-08-05     2023-09-27     313.0
           2 2024-10-05     2024-08-05      61.0
           2 2025-07-05     2024-10-05     273.0
           2 2025-08-01     2025-07-05      27.0
           2 2025-12-09     2025-08-01     130.0
           2 2025-12-16     2025-12-09       7.0
```

For customer 2, the successive gaps are 83, 169, 313, 61, 273, 27, 130 and 7 days: a very irregular rhythm. (`julianday` is a SQLite function that turns a date into a number of days, so that two dates can be subtracted.) The first order has no previous one (missing value). Notice `PARTITION BY customer_id`: without it, `LAG` would compare a customer's order with that of **another customer**. Let us now extend the calculation to **all** the customers, to summarize these gaps:

```sql
WITH gaps AS (
  SELECT julianday(order_date) - julianday(LAG(order_date)
         OVER (PARTITION BY customer_id ORDER BY order_date, order_id)) AS days
  FROM orders)
SELECT COUNT(days) AS gap_count, ROUND(AVG(days), 1) AS mean, MIN(days) AS minimum, MAX(days) AS maximum
FROM gaps
```
<!--output-->
```text
 gap_count  mean  minimum  maximum
     31589  86.4      0.0   1014.0
```

We have **31,589 gaps**, with a mean of **86.4 days** (about three months between two orders), a minimum of 0 (two orders on the same day, which we spotted in 3.2.5) and a maximum of more than a thousand days. `COUNT(days)` ignores missing values (each customer's first order), which is exactly what we want. One caution: this is a mean **over gaps**, not over customers; those who order often supply most of the gaps, and pull the mean down.

### 3.3.5 Running totals, moving averages and frames

When we add an `ORDER BY` to a windowed aggregate function, it becomes **cumulative**: `SUM(revenue) OVER (ORDER BY month)` adds up the current month and all the previous ones, that is, the **running total since the beginning**. For a **moving average**, we specify the **frame**: `AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` averages the current row and the two before it, so three rolling months. Finally `SUM(revenue) OVER ()`, with nothing in the parentheses, is the grand total, useful for computing shares.

Here are these indicators for the second half of 2025. The windows are computed over **the whole year**; the filter on the half-year only comes in on the outside (the trap of section 3.3.2):

```sql
WITH monthly AS (
  SELECT strftime('%Y-%m', o.order_date) AS month, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY month),
calc AS (
  SELECT month, revenue, SUM(revenue) OVER (ORDER BY month) AS running_total,
         AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS avg3,
         100.0 * revenue / SUM(revenue) OVER () AS share
  FROM monthly)
SELECT month, ROUND(revenue) AS revenue, ROUND(running_total) AS running_total,
       ROUND(avg3) AS moving_avg_3_months, ROUND(share, 1) AS share_of_year_pct
FROM calc WHERE month >= '2025-07'
ORDER BY month
```
<!--output-->
```text
  month  revenue  running_total  moving_avg_3_months  share_of_year_pct
2025-07 111221.0       673612.0             107808.0                8.4
2025-08  89898.0       763511.0             102683.0                6.8
2025-09 113453.0       876963.0             104857.0                8.6
2025-10 120064.0       997027.0             107805.0                9.1
2025-11 143892.0      1140919.0             125803.0               10.9
2025-12 183845.0      1324764.0             149267.0               13.9
```

December's running total (**\$1,324,764**) is the revenue of the year 2025: exactly the total of section 3.2.2. The moving average smooths out the bumps: in August, revenue falls to \$89,898, but the average of the last three months only goes down from \$107,808 to \$102,683. Finally, December alone accounts for **13.9%** of the year. The figure shows these results over the whole year.

```python hide
import itertools
m_ = pd.read_sql_query("""SELECT strftime('%Y-%m', o.order_date) AS month, SUM(l.amount) AS revenue FROM orders o
                          JOIN order_lines l USING (order_id) WHERE o.order_date >= '2025-01-01' GROUP BY month ORDER BY month""", con)
rev_ = list(m_["revenue"]); cum_ = list(itertools.accumulate(rev_))
avg_ = [sum(rev_[max(0, i - 2):i + 1]) / len(rev_[max(0, i - 2):i + 1]) for i in range(len(rev_))]
F3.windows(list(m_["month"]), rev_, cum_, avg_)
```
<!--output-->
```text
figure: ch03-windows.png
```

![Monthly revenue of 2025 with its three-month moving average (left) and running total since January (right): the moving average softens the August dip; the running total ends at 1.32 million dollars.](figures/ch03-windows.png)

> ⚠️ **Pitfall: the first rows of a moving average.** For January, there are no two previous months: the three-month moving average rests on **one** value (then two in February). The first points are not comparable with the following ones; in practice, we remove or flag the incomplete months.

> 🧪 **Note: `ROWS` or `RANGE`?** The `ROWS` frame counts **rows**; the `RANGE` frame reasons on **values** (all the rows whose sort value equals that of the current row, its *peers*, enter or leave the frame together). When `ORDER BY` is present and no frame is specified, the default frame is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`: ties are added up **together**, which is surprising. For a running total, specify `ROWS` as soon as your order may contain ties.

### 3.3.6 Cutting into slices and measuring concentration: NTILE

`NTILE(n)` splits the ordered rows into **n slices of nearly equal size**: `NTILE(10)` gives deciles, `NTILE(4)` quartiles. Combined with a `GROUP BY`, it measures the **concentration** of revenue, a classic of customer analysis: *what share of revenue do the best customers represent?* We answer it here by customer decile (from the biggest spenders to the smallest):

```sql
WITH customer_revenue AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY o.customer_id),
deciles AS (SELECT customer_id, revenue, NTILE(10) OVER (ORDER BY revenue DESC) AS decile FROM customer_revenue)
SELECT decile, COUNT(*) AS customer_count, ROUND(SUM(revenue)) AS revenue,
       ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1) AS revenue_share
FROM deciles GROUP BY decile ORDER BY decile
```
<!--output-->
```text
 decile  customer_count  revenue  revenue_share
      1             388 435870.0           32.9
      2             388 251185.0           19.0
      3             388 181434.0           13.7
      4             388 134516.0           10.2
      5             388 103459.0            7.8
      6             387  79489.0            6.0
      7             387  60268.0            4.5
      8             387  42040.0            3.2
      9             387  26058.0            2.0
     10             387  10446.0            0.8
```

The 3,875 customers active in 2025 are split into ten slices of 387 or 388 customers (3,875 is not divisible by ten: the first slices get one extra customer). The 10% of customers who spend the most bring in **32.9%** of revenue, the top 20% **51.9%** (32.9 + 19.0); the lower-spending half (deciles 6 to 10) contributes only **16.5%**. So the customer base is **concentrated, but not dramatically so**: we are far from the "80/20" rule that people often quote. Notice the expression `SUM(SUM(revenue)) OVER ()`: the inner `SUM(revenue)` is the aggregate of the group, the outer `SUM(…) OVER ()` adds up these aggregates to get the total.

```python hide
dc_ = pd.read_sql_query("""WITH customer_revenue AS (SELECT o.customer_id, SUM(l.amount) AS revenue FROM orders o JOIN order_lines l USING (order_id)
   WHERE o.order_date >= '2025-01-01' GROUP BY o.customer_id), d AS (SELECT revenue, NTILE(10) OVER (ORDER BY revenue DESC) AS decile FROM customer_revenue)
   SELECT decile, 100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER () AS share FROM d GROUP BY decile ORDER BY decile""", con)
F3.deciles(list(dc_["share"]))
```
<!--output-->
```text
figure: ch03-deciles.png
```

![Share of 2025 revenue brought in by each customer decile: the 10% of customers who spend the most bring in a third of revenue, the lower-spending half less than a fifth.](figures/ch03-deciles.png)

### 3.3.7 The customers who no longer come back

One last example brings several ideas together. The owner wants to know how many customers **placed their last order before 2025** (and have therefore been inactive for a year or more at the end of 2025). Each customer's **last** order is the one with rank 1 when their orders are ranked from the most recent to the oldest:

```sql
WITH latest AS (
  SELECT customer_id, order_date,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC, order_id DESC) AS rn
  FROM orders)
SELECT COUNT(*) AS customers_inactive_since_2025
FROM latest
WHERE rn = 1 AND order_date < '2025-01-01'
```
<!--output-->
```text
 customers_inactive_since_2025
                           931
```

**931 customers** have not ordered since the end of 2024. This number is not new: in 3.2.7, the `EXCEPT` query for the "lost customers" (customers from before 2025 absent in 2025) also returned **931**. **Two very different methods, the same result**: a set operation on one side, a window function on the other. This is the best of checks: when two independent ways of writing a query agree, it is unlikely that both are wrong in the same way. Make a habit of it for the numbers you deliver.

> ✅ **Key takeaways.**
> - A window function computes a result **over a group of rows** but **keeps each row**; `PARTITION BY` defines the groups, `ORDER BY` the order, the **frame** the neighboring rows that count.
> - They are computed **after** `WHERE`, `GROUP BY` and `HAVING`: to filter on their result, or to keep a `WHERE` from depriving the window of its neighbors, we go through two levels (`WITH` or a subquery).
> - `ROW_NUMBER` numbers without ties, `RANK` leaves gaps, `DENSE_RANK` leaves none; `LAG` and `LEAD` compare with the previous or next row; `SUM … OVER (ORDER BY …)` gives a running total; `NTILE` cuts into slices.
> - Always check a window result against a known total or with a second method.

> 📒 **Practice.** Workbook, chapter 3: application 3.6 (monthly change, running total and comparison with last year), application 3.8 (an RFM segmentation in SQL), exercises 3.9 to 3.11.
