## 5.3 Window functions and CTEs

> 💡 **Intuition.** With `GROUP BY` (5.2.4), you **collapse** the rows: a hundred orders become a single "total" row. But often you want to keep each order **and**, next to it, compare it with the rest: "is this order above the average for its channel?", "what is its rank?", "how many days since the same customer's previous order?". A **window function** computes a result over a *group of neighboring rows*, **without reducing the number of rows**. It is the tool that separates the beginner analyst from the experienced one.

### 5.3.1 The principle: `function(...) OVER (...)`

Back to the orders. We would like to see, for each order, **the average order value of its channel** and the gap between the two. With `GROUP BY`, we would get 3 rows (one per channel) and lose the orders. With a window:

```sql
SELECT order_id, channel, amount,
       ROUND(AVG(amount) OVER (PARTITION BY channel), 2)          AS channel_mean,
       ROUND(amount - AVG(amount) OVER (PARTITION BY channel), 2) AS gap
FROM orders
ORDER BY order_id
LIMIT 6;
```
<!--output-->
```text
 order_id channel  amount  channel_mean    gap
        1    Shop    44.8         74.81 -30.01
        2 Website    34.5         59.50 -25.00
        3  Social    88.2         49.01  39.19
        4  Social    30.1         49.01 -18.91
        5    Shop   110.1         74.81  35.29
        6 Website    39.8         59.50 -19.70
```

Every order is still there, and two columns have been added. For example, order no. 1 (shop, \$44.80) is \$30.01 **below** the shop's average order value (\$74.81), while order no. 3 (Social, \$88.20) is \$39.19 **above** that of the Social channel (\$49.01). An \$88 order is "large" on the Social channel but "average" in the shop: the gap from its own channel says more than the raw amount.

The syntax is always: **`function(...) OVER ( PARTITION BY ... ORDER BY ... frame )`**.

| Part | Role | Analogy |
|---|---|---|
| `function(...)` | the calculation (`AVG`, `SUM`, `RANK`, `LAG`...) | what we measure |
| `PARTITION BY` | splits into **independent groups** (optional; without it, a single partition = the whole table) | "within each channel" |
| `ORDER BY` | **orders** the rows in each partition | "from oldest to most recent" |
| frame (`ROWS BETWEEN ...`) | which neighboring rows are taken into account for the current row | "the last 3 rows" |

> 📐 **Precise definition.** For **each row** $r$, the database determines its **partition** $P(r)$ (the rows with the same value of `PARTITION BY`), sorts them by `ORDER BY`, then takes a **frame** $F(r)\subseteq P(r)$ (for example "from the first row of the partition up to $r$"). The result for row $r$ is $f\bigl(F(r)\bigr)$: the function applied to that subset. `GROUP BY` is the degenerate case where all the rows of a partition receive **the same** result, which is then reduced to a single row. The number of rows in a window's result, on the other hand, is **the same** as in the input.

### 5.3.2 Rankings: `ROW_NUMBER`, `RANK`, `DENSE_RANK`

Three functions number the rows of a partition in the requested order. They differ **only** in how they treat **ties**. A minimal example, ranking five customers by their satisfaction score (two scores of 5, two of 3), built directly with `VALUES`:

```sql
WITH scores(customer, score) AS (
    VALUES ('Leah', 5), ('Noah', 5), ('Mia', 4), ('Hugo', 3), ('Zoe', 3)
)
SELECT customer, score,
       ROW_NUMBER() OVER (ORDER BY score DESC) AS row_number,
       RANK()       OVER (ORDER BY score DESC) AS rank,
       DENSE_RANK() OVER (ORDER BY score DESC) AS dense_rank
FROM scores;
```
<!--output-->
```text
customer  score  row_number  rank  dense_rank
    Leah      5           1     1           1
    Noah      5           2     1           1
     Mia      4           3     3           2
    Hugo      3           4     4           3
     Zoe      3           5     4           3
```

Read it column by column:

- `ROW_NUMBER`: 1, 2, 3, 4, 5. No tie is recognized: the choice between Leah and Noah is **arbitrary** (if you want a reproducible result, add a second sorting criterion).
- `RANK`: 1, 1, 3, 4, 4. Ties share the same rank, and **the next rank is skipped** (as at the Olympic Games: two gold medals, no silver, then the bronze).
- `DENSE_RANK`: 1, 1, 2, 3, 3. The ranks are **consecutive**, with no gaps.

(By the way: `WITH scores(...) AS (...)` is a **CTE**, which we study in 5.3.5.) Here is a real case: ranking the **three largest orders of each channel**. The most natural thing would be to write `WHERE ROW_NUMBER() OVER (...) <= 3`, but that is **forbidden**: the `WHERE` runs *before* the windows are computed (see the execution order in 5.2.1). So we compute the rank in an inner query, and filter in the outer query:

```sql
SELECT channel, position, order_id, order_date, amount
FROM (
    SELECT channel, order_id, order_date, amount,
           ROW_NUMBER() OVER (PARTITION BY channel ORDER BY amount DESC) AS position
    FROM orders
)
WHERE position <= 3
ORDER BY channel, position;
```
<!--output-->
```text
channel  position  order_id order_date  amount
   Shop         1       243 2025-08-26   212.4
   Shop         2       362 2025-12-16   208.8
   Shop         3       115 2025-05-15   189.2
 Social         1       140 2025-06-10   166.1
 Social         2        59 2025-03-27   159.9
 Social         3       125 2025-05-23   127.3
Website         1       157 2025-06-23   255.7
Website         2        61 2025-03-28   243.8
Website         3       208 2025-07-31   217.1
```

This pattern (**"top N per group"**) is one of the most frequent, in job interviews as well as at work: "the 3 best salespeople per region", "each customer's latest purchase" (`ROW_NUMBER() ... ORDER BY date DESC`, then `position = 1`).

### 5.3.3 Running totals and moving averages: the window frame

Let us add `ORDER BY` to the window of a sum: we get a **running total**. Here is how monthly revenue evolves: the total month by month, the **running total since January**, and a **three-month moving average** (the current month and the two before it), which smooths out the fluctuations to show the trend more clearly.

```sql
WITH monthly AS (
    SELECT strftime('%Y-%m', order_date) AS month,
           ROUND(SUM(amount))            AS revenue
    FROM orders
    GROUP BY month
)
SELECT month, revenue,
       SUM(revenue) OVER (ORDER BY month)                                  AS running_total,
       ROUND(AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS moving_average_3_months
FROM monthly
ORDER BY month;
```
<!--output-->
```text
  month  revenue  running_total  moving_average_3_months
2025-01    996.0          996.0                    996.0
2025-02   1168.0         2164.0                   1082.0
2025-03   1687.0         3851.0                   1284.0
2025-04   1843.0         5694.0                   1566.0
2025-05   2314.0         8008.0                   1948.0
2025-06   2491.0        10499.0                   2216.0
2025-07   2571.0        13070.0                   2459.0
2025-08   2435.0        15505.0                   2499.0
2025-09   1713.0        17218.0                   2240.0
2025-10   1272.0        18490.0                   1807.0
2025-11   2284.0        20774.0                   1756.0
2025-12   3325.0        24099.0                   2294.0
```

The clause **`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`** defines the frame: "the two previous rows plus the current row". In January there is no previous row: the "three-month average" uses only one value (996), then two in February. In a serious report, you would hide these first two values.

![Left: the shop's monthly revenue in 2025 (bars) and its three-month moving average (orange curve). Right: cumulative revenue since January. The data are those of the previous query.](figures/ch05-monthly-revenue.png)

The chart brings out what the numbers hide: the moving average (orange curve) smooths away the October dip and the December rebound, but clearly shows the **trend**: a climb until summer, a decline in the fall, then a rebound at the end of the year. The running total reaches \$24,099 in December (up to rounding: each month was rounded to the dollar before being added up; the true total is \$24,098.30, as the chart on the right shows).

> ⚠️ **The tie trap with `ORDER BY`.** When you write `SUM(...) OVER (ORDER BY ...)` **without** specifying a frame, the default frame is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, and `RANGE` groups together all the rows that are **tied** on the sorting column: they receive the **same** running total. An illustration on the first six orders, two of which (no. 2 and no. 3) are from the same day:

```sql
SELECT order_id, order_date, amount,
       SUM(amount) OVER (ORDER BY order_date)                                      AS total_range,
       SUM(amount) OVER (ORDER BY order_date, order_id ROWS UNBOUNDED PRECEDING)   AS total_row_by_row
FROM orders
WHERE order_id <= 6
ORDER BY order_date, order_id;
```
<!--output-->
```text
 order_id order_date  amount  total_range  total_row_by_row
        1 2025-01-03    44.8         44.8              44.8
        2 2025-01-04    34.5        167.5              79.3
        3 2025-01-04    88.2        167.5             167.5
        4 2025-01-05    30.1        197.6             197.6
        5 2025-01-08   110.1        307.7             307.7
        6 2025-01-09    39.8        347.5             347.5
```

Orders 2 and 3 (same day) show the **same** `total_range`: the sum of both at once, which is not a "row-by-row running total". For a row-by-row running total, always specify **`ROWS`** and a complete order (one that breaks ties, here with `order_id`). This is one of the rare occasions when a window without an explicit frame gives an unexpected result.

### 5.3.4 Comparing with the previous row: `LAG` and `LEAD`

`LAG(column)` returns the value from the **previous** row (in the window's order); `LEAD(column)`, from the **next** row. It is the tool for changes over time: "compared with last month", "since the last order". Let us start with **monthly revenue growth**, in percent:

```sql
WITH monthly AS (
    SELECT strftime('%Y-%m', order_date) AS month,
           ROUND(SUM(amount))            AS revenue
    FROM orders
    GROUP BY month
)
SELECT month, revenue,
       LAG(revenue) OVER (ORDER BY month)                                        AS previous_month,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) / LAG(revenue) OVER (ORDER BY month), 1) AS change_pct
FROM monthly
ORDER BY month;
```
<!--output-->
```text
  month  revenue  previous_month  change_pct
2025-01    996.0             NaN         NaN
2025-02   1168.0           996.0        17.3
2025-03   1687.0          1168.0        44.4
2025-04   1843.0          1687.0         9.2
2025-05   2314.0          1843.0        25.6
2025-06   2491.0          2314.0         7.6
2025-07   2571.0          2491.0         3.2
2025-08   2435.0          2571.0        -5.3
2025-09   1713.0          2435.0       -29.7
2025-10   1272.0          1713.0       -25.7
2025-11   2284.0          1272.0        79.6
2025-12   3325.0          2284.0        45.6
```

The first row has no predecessor: `LAG` returns `NULL` (which pandas displays as `NaN`). The strongest increases are in November (+79.6%), December (+45.6%) and March (+44.4%), the sharpest drop in September (−29.7%).

A second, richer use: **the time between two successive orders by the same customer**. `LAG(order_date)` computed *within the customer's partition* gives the date of their previous order (dates are ISO text; `julianday` converts them into numbers of days). On average, how many days separate two successive purchases by the same customer? We first compute the intervals, then summarize them:

```sql
WITH purchases AS (
    SELECT customer_id, order_date,
           LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS previous_date
    FROM orders
)
SELECT COUNT(*)                                                      AS intervals,
       ROUND(AVG(julianday(order_date) - julianday(previous_date)), 1) AS mean_gap_days,
       MIN(julianday(order_date) - julianday(previous_date))         AS minimum,
       MAX(julianday(order_date) - julianday(previous_date))         AS maximum
FROM purchases
WHERE previous_date IS NOT NULL;
```
<!--output-->
```text
 intervals  mean_gap_days  minimum  maximum
       334           40.2      0.0    320.0
```

334 intervals: 400 orders minus 66 "first orders" (one per active customer, with no previous order). On average, **40 days** separate two purchases by the same customer, with extremes ranging from 0 (two orders on the same day) to 320 days. This is exactly the ingredient of a classic retail indicator: the **repurchase cycle**. It helps you choose, for example, the ideal date for a reminder email: after 40 days without a purchase, a customer is already "late" compared with the norm.

### 5.3.5 CTEs: giving a step a name

You have already met them in this chapter. A **CTE** (*Common Table Expression*) is a **named** query, declared at the top with `WITH name AS ( ... )`, which you then use as if it were a table. It changes **nothing** in the result compared with a nested subquery (5.2.6): it changes the **readability**. Compare, for the same question, nesting:

```text
SELECT ... FROM (SELECT ... FROM (SELECT ... FROM orders GROUP BY ...) GROUP BY ...) WHERE ...
```

and splitting into named steps:

```text
WITH step1 AS (SELECT ... FROM orders GROUP BY ...),
     step2 AS (SELECT ... FROM step1 ...)
SELECT ... FROM step2 WHERE ...
```

The second form reads **from top to bottom**, like a script: you can check each step on its own, which is invaluable for debugging. You can chain several CTEs (separated by commas); each can use the ones before it.

Two practical remarks. **(1)** A CTE is visible only **within the query** that declares it: it is not saved in the database (for that, there are views, 5.4.4). **(2)** Nothing forces you to split: a simple query does not need a CTE. The rule is readability: as soon as you nest two levels of subqueries, or need the same intermediate result in two places, give the step a name.

### 5.3.6 Recursive CTEs: queries that call themselves

A CTE can **refer to itself**: it is then a **recursive** CTE (`WITH RECURSIVE`). It always has two parts linked by `UNION ALL`: a **base case** (the starting point) and a **recursive step** (how to go from the previous row to the next), with a stopping condition. As in Python, you need a base case *and* a stopping condition, otherwise the query runs forever.

The simplest example: generating the squares of the integers from 1 to 5.

```sql
WITH RECURSIVE n(i) AS (
    SELECT 1                                  -- base case: start from 1
    UNION ALL
    SELECT i + 1 FROM n WHERE i < 5           -- step: add 1, as long as i < 5
)
SELECT i, i * i AS square FROM n;
```
<!--output-->
```text
 i  square
 1       1
 2       4
 3       9
 4      16
 5      25
```

The database proceeds like this: it writes the row `1`; for each newly produced row, it applies the step (`1` gives `2`, `2` gives `3`...) until `WHERE i < 5` stops the production.

**First use, building a calendar:** you generate *all* the days of the year, then join them to the orders with a `LEFT JOIN` so as not to forget the days without sales (without it, daily averages would be overestimated); this is application 5.7 in the workbook.

**Second use: walking through a hierarchy.** The `customers` table contains the referrals: a customer may have been referred by another, who was also referred... It is a **tree**. How deep? How many referrals (direct or not) does each ambassador have? A join can only go through a fixed number of levels; a recursive CTE goes through them all. Base case: the customers **with no referrer** (the "roots"). Step: add the people they referred, then the people those people referred...

```sql
WITH RECURSIVE network(customer_id, root, depth) AS (
    SELECT customer_id, customer_id, 0 FROM customers WHERE referrer_id IS NULL
    UNION ALL
    SELECT c.customer_id, n.root, n.depth + 1
    FROM customers AS c JOIN network AS n ON c.referrer_id = n.customer_id
)
SELECT n.root, c.first_name || ' ' || c.last_name AS ambassador,
       COUNT(*) - 1 AS referrals, MAX(n.depth) AS generations
FROM network AS n JOIN customers AS c ON c.customer_id = n.root
GROUP BY n.root ORDER BY referrals DESC LIMIT 4;
```
<!--output-->
```text
 root  ambassador  referrals  generations
   10  Lou Miller          5            4
    7 Paul Martin          4            3
    1  Wes Harris          4            3
    5 Anna Miller          3            3
```

The first network is that of customer no. 10: **5 referrals over 4 generations**. (`COUNT(*) - 1`: we do not count the root itself.) Application 5.8 in the workbook displays each member's full referral chain (a "path" glued together along the tree) and turns to the revenue generated by a network, the basis for a referral bonus.

> ⚠️ **Recursion and safety.** If the referrals contained a **cycle** (A refers B who refers A), the recursion would run forever. Here that is impossible, since a referrer always has a smaller number, hence an earlier signup, than the person they referred (we guaranteed this when building the database, 5.1.3); but on real data, always add a **stopping condition** (a maximum depth, for example `WHERE depth < 10`). It is the equivalent of the `while` loop that never ends.

> 📒 **Practice.** Workbook, chapter 5: applications 5.6 (RFM segmentation with `NTILE`), 5.7 (a complete calendar) and 5.8 (referral network), exercises 5.8 to 5.10.

> ✅ **Key takeaways**
>
> - A **window** function (`... OVER (PARTITION BY ... ORDER BY ...)`) computes over a group of rows **without reducing** their number; `GROUP BY` reduces them.
> - **Rankings**: `ROW_NUMBER` (never any ties), `RANK` (ties and gaps), `DENSE_RANK` (ties without gaps). The **top N per group** goes through an inner query or a CTE.
> - **Running totals, moving averages**: `SUM/AVG(...) OVER (ORDER BY ... ROWS BETWEEN ...)`. Specify `ROWS` to avoid the tie trap.
> - **`LAG` / `LEAD`** give the value of the previous / next row: changes and time between events.
> - A **CTE** (`WITH name AS (...)`) names a step and makes the query readable from top to bottom. A **recursive** CTE (`WITH RECURSIVE`) generates sequences (calendars) and walks through hierarchies (referrals, organization charts).
