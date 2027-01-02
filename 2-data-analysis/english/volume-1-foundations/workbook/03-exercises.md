# Chapter 3: SQL — exercises and applications

> 🧭 This workbook chapter goes with chapter 3 of the book. The **applications** are small guided studies on the `shop.db` database, to be redone step by step; the **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ longer) ask you to write your own queries; the **solutions** follow. One golden rule: **before** reading a solution, write your query, run it, and check at least **one total** by another route. The workbook stands on its own: the next cell opens a **throwaway copy** of the database (you can create indexes and views in it without damaging anything).

```python
import os, shutil, sqlite3, tempfile
import pandas as pd

TMP3W = tempfile.mkdtemp(prefix="sql3w_", dir=os.environ.get("TMPDIR"))
shutil.copy(os.path.join(os.environ["DATA"], "shop.db"), os.path.join(TMP3W, "shop.db"))
con = sqlite3.connect(os.path.join(TMP3W, "shop.db"))
```

## Applications

### Application 3.1 — Getting to know the database (section 3.1)

**Goal.** Before any analysis, we **inspect** the database: what does it contain, over what period, with what values, and are the data sound? This application is the opening ritual of any study.

**Step 1: the tables and their columns.** A small Python loop queries the database's catalog:

```python
for t in ("customers", "products", "orders", "order_lines", "returns", "daily_activity"):
    n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    cols = [r[1] for r in con.execute(f"PRAGMA table_info({t})")]
    print(f"{t:15s} {n:>6d} rows, {len(cols)} columns: {', '.join(cols[:4])}…")
```
<!--output-->
```text
customers         6000 rows, 8 columns: customer_id, signup_date, birth_year, city…
products           120 rows, 7 columns: product_id, product_name, category, selling_price…
orders           36395 rows, 7 columns: order_id, order_date, order_time, customer_id…
order_lines      83905 rows, 7 columns: line_id, order_id, product_id, quantity…
returns           5002 rows, 5 columns: return_id, line_id, return_date, reason…
daily_activity    1096 rows, 8 columns: date, weekday, order_count, revenue…
```

**Step 2: the period covered.** The dates to know: first and last order, first and last signup.

```sql
SELECT (SELECT MIN(order_date) FROM orders) AS first_order,
       (SELECT MAX(order_date) FROM orders) AS last_order,
       (SELECT MIN(signup_date) FROM customers) AS first_signup,
       (SELECT MAX(signup_date) FROM customers) AS last_signup
```
<!--output-->
```text
first_order last_order first_signup last_signup
 2023-01-01 2025-12-31   2018-01-01  2025-12-30
```

**Step 3: the levels of the qualitative variables.** `GROUP BY` + `COUNT(*)` gives the distribution of each text column; we look at whether the labels are consistent (case, typos, unexpected values):

```sql
SELECT 'channel' AS variable, channel AS level, COUNT(*) AS n FROM orders GROUP BY channel
UNION ALL SELECT 'promo_code', CASE WHEN promo_code = '' THEN '(none)' ELSE promo_code END, COUNT(*) FROM orders GROUP BY promo_code
UNION ALL SELECT 'return reason', reason, COUNT(*) FROM returns GROUP BY reason
ORDER BY variable, n DESC
```
<!--output-->
```text
     variable          level     n
      channel           Shop 16975
      channel        Website 15463
      channel         Social  3957
   promo_code         (none) 30652
   promo_code           SALE  3006
   promo_code        LOYALTY  2423
   promo_code          HELLO   314
return reason     Wrong item  1571
return reason   Changed mind  1518
return reason         Defect   908
return reason  Late delivery   605
return reason Another reason   400
```

**Step 4: the health checks.** Three checks that should find nothing: a duplicate key, a quantity or an amount that is not strictly positive, a return **earlier** than the order.

```sql
SELECT 'duplicate order keys' AS check_, COUNT(*) - COUNT(DISTINCT order_id) AS anomalies FROM orders
UNION ALL SELECT 'lines with quantity or amount <= 0', COUNT(*) FROM order_lines WHERE quantity <= 0 OR amount <= 0
UNION ALL SELECT 'returns before the order', COUNT(*)
          FROM returns r JOIN order_lines l USING (line_id) JOIN orders o USING (order_id)
          WHERE r.return_date < o.order_date
```
<!--output-->
```text
                            check_  anomalies
              duplicate order keys          0
lines with quantity or amount <= 0          0
          returns before the order          0
```

> **Reading the result.** The database covers the orders from **January 1, 2023 to December 31, 2025**, and the signups from 2018 to 2025 (4,000 customers had already signed up before 2023). There are indeed three channels, with no spelling variants; **84% of the orders have no promo code** (recorded as an empty text: see 3.1.8). The three checks return 0: we can work. On a real database, a nonzero check is not a failure but a **discovery** to document.
>
> **Your turn.** Add two checks of your choice (an order date later than today's date, a selling price lower than the purchase cost).

### Application 3.2 — Sales by channel and by year (sections 3.1 and 3.2)

**Goal.** Build the table the owner has been asking for for months: the revenue of each channel, year by year, and the website's share.

**Step 1: a cross-tabulation in SQL.** To put the channels in **columns**, we use one `SUM(CASE WHEN …)` per channel:

```sql
SELECT strftime('%Y', o.order_date) AS year,
       ROUND(SUM(CASE WHEN o.channel = 'Shop' THEN l.amount END)) AS shop,
       ROUND(SUM(CASE WHEN o.channel = 'Website' THEN l.amount END)) AS website,
       ROUND(SUM(CASE WHEN o.channel = 'Social' THEN l.amount END)) AS social,
       ROUND(SUM(l.amount)) AS total
FROM orders o JOIN order_lines l USING (order_id)
GROUP BY year
ORDER BY year
```
<!--output-->
```text
year     shop  website   social     total
2023 593612.0 422440.0 122880.0 1138932.0
2024 558143.0 502531.0 128787.0 1189461.0
2025 560974.0 617715.0 146074.0 1324764.0
```

**Step 2: the website's share and growth.** The same calculation, expressed in percentages:

```sql
WITH t AS (
  SELECT strftime('%Y', o.order_date) AS year,
         SUM(CASE WHEN o.channel = 'Website' THEN l.amount END) AS website, SUM(l.amount) AS total
  FROM orders o JOIN order_lines l USING (order_id) GROUP BY year)
SELECT year, ROUND(100.0 * website / total, 1) AS website_share_pct,
       ROUND(100.0 * (total / LAG(total) OVER (ORDER BY year) - 1), 1) AS total_growth_pct
FROM t ORDER BY year
```
<!--output-->
```text
year  website_share_pct  total_growth_pct
2023               37.1               NaN
2024               42.2               4.4
2025               46.6              11.4
```

> **Reading the result.** Revenue goes from 1.14 million dollars in 2023 to **1.32 million in 2025**. The **shop** declines slightly (\$593,612, then \$558,143 and \$560,974) while the **website** grows very strongly (\$422,440, then \$502,531 and \$617,715): its share goes from 37.1% to 46.6%, and it overtakes the shop in 2025. The website is not (only) "eating" the shop: total growth is positive every year (+4.4%, then +11.4%). This is part of the answer to the owner's question; it does not settle it (are the website's customers the same people?). To find out, you would have to follow the same customers from one channel to another.
>
> **Your turn.** Add a "social media share" column and reproduce the table by **product category** instead of channel (you will need to join `products`).

### Application 3.3 — The best customers (sections 3.2 and 3.4)

**Goal.** Go further than the book's "top ten": who are the best customers, where do they come from, and are they the same from one year to the next?

**Step 1: revenue per customer and per city.** We start from a CTE of 2025 revenue per customer, then join the customers to get their city:

```sql
WITH rev AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY o.customer_id)
SELECT c.city, COUNT(*) AS customers, ROUND(SUM(rev.revenue)) AS revenue, ROUND(AVG(rev.revenue), 1) AS average_revenue
FROM rev JOIN customers c USING (customer_id)
GROUP BY c.city ORDER BY revenue DESC LIMIT 5
```
<!--output-->
```text
  city  customers  revenue  average_revenue
City A        532 184324.0            346.5
City B        471 164880.0            350.1
City C        401 121696.0            303.5
City D        364 116870.0            321.1
City E        330 102757.0            311.4
```

**Step 2: how persistent is the top 100?** How many of the hundred best customers of 2025 were already among the hundred best of 2024? `INTERSECT` answers:

```sql
WITH rev25 AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY o.customer_id ORDER BY revenue DESC LIMIT 100),
rev24 AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2024-01-01' AND o.order_date < '2025-01-01' GROUP BY o.customer_id ORDER BY revenue DESC LIMIT 100)
SELECT COUNT(*) AS in_both_top100 FROM (SELECT customer_id FROM rev25 INTERSECT SELECT customer_id FROM rev24)
```
<!--output-->
```text
 in_both_top100
             28
```

> **Reading the result.** Cities A and B together account for a quarter of 2025 revenue (\$184,324 and \$164,880), with average revenue per customer close to \$350; the next three are between \$303 and \$321. And only **28 customers** out of 100 are in the top 100 of both years. That is far more than chance alone would give (about 3), so there are lasting good customers; but one year's "best customer" is most often **not** the next year's. A top list of customers is therefore a snapshot, not a caste: **72 customers out of 100 change** from one year to the next, and building a loyalty program on the list of a single year would be costly and not very effective (this is what is called **regression to the mean**: a customer who is exceptional one year is less so the next).
>
> **Your turn.** Compute each city's share of **total** revenue with a window function (`SUM(revenue) OVER ()`).

### Application 3.4 — Average order value and double counting (section 3.2.6)

**Goal.** Put the **three-count test** into practice and measure precisely the damage done by a misunderstood grain.

**Step 1: how many orders?** Three ways of "counting the orders" do not all give the same result:

```sql
SELECT (SELECT COUNT(*) FROM orders) AS in_orders,
       (SELECT COUNT(*) FROM orders o JOIN order_lines l USING (order_id)) AS after_join,
       (SELECT COUNT(DISTINCT o.order_id) FROM orders o JOIN order_lines l USING (order_id)) AS after_join_distinct
```
<!--output-->
```text
 in_orders  after_join  after_join_distinct
     36395       83905                36395
```

**Step 2: average order value, by channel and by year.** We first build the grain "one row per order" in a CTE, then average:

```sql
WITH per_order AS (
  SELECT o.order_id, o.channel, strftime('%Y', o.order_date) AS year, SUM(l.amount) AS order_value
  FROM orders o JOIN order_lines l USING (order_id) GROUP BY o.order_id)
SELECT year, channel, COUNT(*) AS order_count, ROUND(AVG(order_value), 2) AS average_order
FROM per_order GROUP BY year, channel ORDER BY year, channel
```
<!--output-->
```text
year channel  order_count  average_order
2023    Shop         5916         100.34
2023  Social         1230          99.90
2023 Website         4272          98.89
2024    Shop         5617          99.37
2024  Social         1301          98.99
2024 Website         5113          98.28
2025    Shop         5442         103.08
2025  Social         1426         102.44
2025 Website         6078         101.63
```

**Step 3: the same calculation, wrong.** Averaging the lines directly gives a completely different number:

```sql
SELECT ROUND(AVG(l.amount), 2) AS average_amount_per_line,
       ROUND(SUM(l.amount) / COUNT(DISTINCT o.order_id), 2) AS average_order
FROM orders o JOIN order_lines l USING (order_id)
```
<!--output-->
```text
 average_amount_per_line  average_order
                   43.54         100.38
```

> **Reading the result.** The three counts are **36,395** (orders), **83,905** (after the join: lines) and **36,395** (after the join, counting distinct orders): the join multiplies the number of rows by 2.3, and only the `DISTINCT` gives the right result. The average order value is remarkably **stable**: between \$98 and \$103 in the nine year × channel combinations. The only visible jump is that of 2025 (about +3%, from \$99 to \$102 on average), which matches the **3% price increase of January 1, 2025** (a truth built into the data): apart from the price increase, revenue growth comes from the **number of orders**, not from their value. Step 3 contrasts the **average amount per line** (\$43.54) with the average order value (\$100.38): the first average answers "how much does one line of a receipt bring in?", the second "how much does a customer spend each time?". Both are right, provided you know which one you are quoting.
>
> **Your turn.** Why is the average amount per line (\$43.54) higher than the average catalog price (\$35.88)? (Hint: look at `quantity` and `unit_price`, then at `discount_pct`, which pulls the other way.)

### Application 3.5 — Returns: how many, from where, why (sections 3.2 and 3.4)

**Goal.** Quantify the returns for the owner: which reasons, which channels, which categories?

**Step 1: the reasons for returns by channel** (the first six):

```sql
SELECT r.reason, o.channel, COUNT(*) AS n
FROM returns r JOIN order_lines l USING (line_id) JOIN orders o USING (order_id)
GROUP BY r.reason, o.channel ORDER BY n DESC LIMIT 6
```
<!--output-->
```text
       reason channel    n
   Wrong item Website 1000
 Changed mind Website  970
       Defect Website  572
   Wrong item    Shop  382
Late delivery Website  377
 Changed mind    Shop  373
```

**Step 2: the return rate by channel, then by category**, over the three years (the left join keeps the lines without a return):

```sql
SELECT 'channel' AS axis, o.channel AS level, COUNT(*) AS lines, COUNT(r.return_id) AS returns,
       ROUND(100.0 * COUNT(r.return_id) / COUNT(*), 1) AS rate_pct
FROM order_lines l JOIN orders o USING (order_id) LEFT JOIN returns r ON r.line_id = l.line_id
GROUP BY o.channel
UNION ALL
SELECT 'category', p.category, COUNT(*), COUNT(r.return_id), ROUND(100.0 * COUNT(r.return_id) / COUNT(*), 1)
FROM order_lines l JOIN products p USING (product_id) LEFT JOIN returns r ON r.line_id = l.line_id
GROUP BY p.category
```
<!--output-->
```text
    axis      level  lines  returns  rate_pct
 channel       Shop  39362     1211       3.1
 channel     Social   9071      605       6.7
 channel    Website  35472     3186       9.0
category       Bath  10347      629       6.1
category   Cookware  14750      907       6.1
category      Décor  16575     1001       6.0
category     Garden  14977      922       6.2
category       Home  14596      855       5.9
category Stationery  12660      688       5.4
```

> **Reading the result.** The top three combinations are all on the **website**: "wrong item" (1,000 returns), "changed mind" (970) and "defect" (572). The return rate **varies very little from one category to another** (from 5.4% for stationery to 6.2% for garden) but **a lot from one channel to another** (3.1% for the shop, 6.7% for social media, **9.0% for the website**, over the three years). So the problem of returns is a **channel** problem (distance selling, no way to see the item first), not a product one. The table shows it with numbers, which avoids blaming the suppliers too quickly.
>
> **Your turn.** Compute the amount refunded by category and its ratio to the category's revenue.

### Application 3.6 — Monthly change, running total and comparison with last year (section 3.3)

**Goal.** Produce the monthly dashboard that the owner will read at the start of each month: the month's revenue, the same month one year earlier, and the change.

**Step 1: compare with last year using `LAG(…, 12)`.** Since the months are consecutive, the same month of the previous year is 12 rows back:

```sql
WITH m AS (
  SELECT strftime('%Y-%m', o.order_date) AS month, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id) GROUP BY month)
SELECT month, ROUND(revenue) AS revenue, ROUND(LAG(revenue, 12) OVER (ORDER BY month)) AS last_year,
       ROUND(100.0 * (revenue / LAG(revenue, 12) OVER (ORDER BY month) - 1), 1) AS yearly_change_pct
FROM m ORDER BY month DESC LIMIT 6
```
<!--output-->
```text
  month  revenue  last_year  yearly_change_pct
2025-12 183845.0   157304.0               16.9
2025-11 143892.0   131726.0                9.2
2025-10 120064.0   101693.0               18.1
2025-09 113453.0   101340.0               12.0
2025-08  89898.0    81188.0               10.7
2025-07 111221.0    93847.0               18.5
```

**Step 2: the running total since January, restarted every year.** `PARTITION BY` on the year restarts the running total. It is computed over **all** the months in a first step, and the filter on June and December only comes in afterwards (the trap of section 3.3.2: a `WHERE` placed at the same level as the window would deprive the running total of its months):

```sql
WITH m AS (
  SELECT strftime('%Y', o.order_date) AS year, strftime('%m', o.order_date) AS month, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id) GROUP BY year, month),
running AS (SELECT *, SUM(revenue) OVER (PARTITION BY year ORDER BY month) AS running_total FROM m)
SELECT year, month, ROUND(revenue) AS revenue, ROUND(running_total) AS running_total
FROM running WHERE month IN ('06', '12') ORDER BY month, year
```
<!--output-->
```text
year month  revenue  running_total
2023    06  91604.0       490269.0
2024    06 103445.0       522363.0
2025    06 106930.0       562391.0
2023    12 157052.0      1138932.0
2024    12 157304.0      1189461.0
2025    12 183845.0      1324764.0
```

> **Reading the result.** Over the last six months of 2025, revenue is **9.2% to 18.5% higher than in the previous year**, depending on the month (+16.9% in December). The running totals at the end of June and at the end of December of each year (December's is the annual total: \$1,138,932, \$1,189,461, then \$1,324,764) show that the **second half of the year weighs more than the first** (in 2025, \$562,391 by the end of June against \$762,373 for the following six months), because of seasonality. Comparing months with last year (and not with the previous month) is the right way to **neutralize seasonality**.
>
> **Your turn.** Add a "rank of the month in the year" column with `RANK()` and find the best month of each year.

### Application 3.7 — Loyalty and cohorts (sections 3.3 and 3.4)

**Goal.** A **cohort** groups customers by the year of their **first order**; we then follow how many customers of each cohort remain active. It is the basic tool of loyalty analysis.

```sql
WITH first_order AS (SELECT customer_id, MIN(order_date) AS d1 FROM orders GROUP BY customer_id),
active AS (SELECT DISTINCT customer_id, strftime('%Y', order_date) AS yr FROM orders)
SELECT strftime('%Y', f.d1) AS cohort, COUNT(DISTINCT f.customer_id) AS customers,
       SUM(a.yr = '2023') AS active_2023, SUM(a.yr = '2024') AS active_2024, SUM(a.yr = '2025') AS active_2025
FROM first_order f JOIN active a USING (customer_id)
GROUP BY cohort ORDER BY cohort
```
<!--output-->
```text
cohort  customers  active_2023  active_2024  active_2025
  2023       3112         3112         2527         2502
  2024        952            0          952          631
  2025        742            0            0          742
```

> **Reading the result.** The "2023" cohort (3,112 customers whose first order falls in 2023) has **2,527 customers active in 2024** and **2,502 in 2025**: retention of about **81% and 80%**, remarkably stable from one year to the next. The 2024 cohort (952 customers) keeps 631 of them in 2025, or **66%**. Two cautions: (1) the "2023" cohort also contains customers who **signed up before 2023**, whose real first order may predate the database: this is called **left truncation**, and their loyalty is probably overestimated; (2) the 2025 cohort has not yet had time to come back. These limits are the rule in cohort analysis: **always ask yourself since when you have been observing**.
>
> **Your turn.** Express the retention rates as percentages of the cohort's size, and add the acquisition channel as a second axis.

### Application 3.8 — An RFM segmentation in SQL (sections 3.3 and 3.4)

**Goal.** **RFM** segmentation scores each customer on **R**ecency (days since the last order), **F**requency (number of orders) and **M**onetary value (total revenue), then groups the customers into meaningful segments. We compute it over the whole period, as of December 31, 2025.

**Step 1: the three measures per customer**, in a view:

```sql
CREATE VIEW v_rfm AS
SELECT o.customer_id,
       CAST(julianday('2025-12-31') - julianday(MAX(o.order_date)) AS INTEGER) AS recency_days,
       COUNT(DISTINCT o.order_id) AS frequency,
       ROUND(SUM(l.amount), 2) AS monetary
FROM orders o JOIN order_lines l USING (order_id)
GROUP BY o.customer_id
```

**Step 2: segments defined by readable thresholds.** The thresholds (90 and 365 days, 8 orders) are **business choices**, which we write out plainly:

```sql
SELECT CASE WHEN recency_days <= 90 AND frequency >= 8 THEN '1 champions'
            WHEN recency_days <= 90 THEN '2 active'
            WHEN recency_days <= 365 THEN '3 to win back'
            ELSE '4 dormant' END AS segment,
       COUNT(*) AS customers, ROUND(AVG(frequency), 1) AS avg_frequency, ROUND(SUM(monetary)) AS total_revenue
FROM v_rfm GROUP BY segment ORDER BY segment
```
<!--output-->
```text
      segment  customers  avg_frequency  total_revenue
  1 champions       1326           16.8      2240226.0
     2 active       1148            3.9       445610.0
3 to win back       1407            5.3       751237.0
    4 dormant        925            2.3       216084.0
```

```sql hide
DROP VIEW v_rfm
```

> **Reading the result.** The **1,326 "champions"** (28% of the customers) bring in **2.24 million dollars**, or **61%** of the total revenue of the three years; the **925 "dormant"** ones (no order for more than a year) account for only 6%. The **check** is very simple here: the four segments add up to **4,806 customers** (all those in the view) and **\$3,653,157**, that is, exactly the revenue of the database: no customer is lost or counted twice. The thresholds are choices: another way of cutting (for example, quantiles with `NTILE`) would give other segments. A segmentation is a **decision tool**, not a truth.
>
> **Your turn.** Replace the thresholds with `NTILE(3)` on each measure, and observe why `NTILE` applied to frequency (very few distinct values) puts **identical** customers into different slices.

### Application 3.9 — Indexes and execution plans (section 3.5)

**Goal.** See an index change an execution plan, then find out that it is useless when the condition is badly written.

```python
def plan(query):
    return [row[3] for row in con.execute("EXPLAIN QUERY PLAN " + query)]

q_city = "SELECT COUNT(*) FROM customers WHERE city = 'City C'"
print("before:", plan(q_city))
con.execute("CREATE INDEX idx_customers_city ON customers(city)")
print("after:", plan(q_city))
print("with a function:", plan("SELECT COUNT(*) FROM customers WHERE UPPER(city) = 'CITY C'"))
print("prefix search:", plan("SELECT COUNT(*) FROM customers WHERE city LIKE 'City C%'"))
```
<!--output-->
```text
before: ['SCAN customers']
after: ['SEARCH customers USING COVERING INDEX idx_customers_city (city=?)']
with a function: ['SCAN customers USING COVERING INDEX idx_customers_city']
prefix search: ['SCAN customers USING COVERING INDEX idx_customers_city']
```

> **Reading the result.** Before the index, the database reads the whole `customers` table (`SCAN`). After, it does a **lookup through the index** (`SEARCH … USING COVERING INDEX`). On the other hand, applying `UPPER()` to the indexed column **keeps** the index from doing its job: we are back to a full scan (of the index, here), even though the index exists. For `LIKE 'City C%'`, SQLite does not do a direct lookup in the index either: its `LIKE` ignores case while the index respects it, which rules out using it for a prefix search. **Always read the plan**, do not assume it.
>
> **Your turn.** Create an index on `orders(channel, order_date)` and compare the plan of the query "website orders in December 2025" before and after.

## Exercises

### Exercise 3.1 ⭐ — High-margin products (section 3.1.2)

List the products in the "Home" category whose **margin rate** (margin divided by the selling price, as in the book) exceeds 55%, sorted by decreasing rate, with their price, their cost and their rate rounded to one decimal place. How many are there?

### Exercise 3.2 ⭐ — A compound condition (section 3.1.3)

How many orders on the "Social" channel used the `LOYALTY` code in December 2025? Write the date condition **without** `BETWEEN`.

### Exercise 3.3 ⭐⭐ — Peak hours (section 3.1.5)

Sort the orders into four time slots (morning before 12:00, midday from 12:00 to 14:00, afternoon from 14:00 to 18:00, evening from 18:00 on) with `CASE`, and count them. Which slot has the most orders? (The time is a text `HH:MM`: `substr(order_time, 1, 2)` gives the first two characters.)

### Exercise 3.4 ⭐⭐ — Why 0? (section 3.1.9)

To compute the share of orders with a promo code, a colleague writes `SELECT SUM(CASE WHEN promo_code <> '' THEN 1 ELSE 0 END) / COUNT(*) FROM orders` and gets 0. Explain, correct, and give the share as a percentage.

### Exercise 3.5 ⭐ — Revenue by city (section 3.2.2)

Compute the **2025** revenue of the five cities that bring in the most (you will have to join `customers`, `orders` and `order_lines`). Check that the revenues of **all** the cities add up to the 2025 total.

### Exercise 3.6 ⭐⭐ — Signed up but never ordered (section 3.2.3)

How many customers who signed up in **2024** have **never** placed an order? Give the answer with an anti-join, then with `NOT EXISTS`, and check that the two counts agree.

### Exercise 3.7 ⭐⭐ — Revenue that is too good to be true (section 3.2.6)

An intern matches the daily revenue of the `daily_activity` table with the orders: `SELECT SUM(d.revenue) FROM daily_activity d JOIN orders o ON o.order_date = d.date`. What does this query really compute? Compare it with the real revenue (`SELECT SUM(revenue) FROM daily_activity`), explain the gap, then correct the query to make the intended reconciliation: compare, **day by day**, the revenue in `daily_activity` with the revenue recomputed from the order lines. What is the largest gap?

### Exercise 3.8 ⭐⭐⭐ — Lost customers, by acquisition channel (section 3.2.7)

Among the customers active in 2024, how many did not order in 2025, by **acquisition channel**? Express this number as a percentage of each acquisition channel's customers active in 2024. Which channel keeps its customers best?

### Exercise 3.9 ⭐⭐ — The top three products per category (section 3.3.3)

For each category, give the **three products with the highest revenue in 2025** using `RANK()`. Why can there be more than three rows for a category? What would the result become with `ROW_NUMBER()`?

### Exercise 3.10 ⭐⭐ — The time to the second order (section 3.3.4)

For the customers who have placed at least two orders, compute the average time **between the first and the second order**, by acquisition channel. Do customers acquired through the shop reorder faster?

### Exercise 3.11 ⭐⭐⭐ — The best week (section 3.3.5)

With the `daily_activity` data, compute the **number of orders over seven rolling days** and find the three busiest rolling weeks. What time of year do they correspond to?

### Exercise 3.12 ⭐⭐ — An organization chart (section 3.4.5)

Consider a team of six people: the owner (no manager), two managers (shop and website, who report to the owner), two sales assistants (who report to the shop manager) and an order picker (who reports to the website manager). With a recursive CTE, display for each person their **level** in the hierarchy and their full **path**, for example "Owner > Shop manager > Sales assistant A".

### Exercise 3.13 ⭐⭐ — Changing dialects (section 3.6)

Translate into SQL Server, then into Oracle, the query "the five most expensive products" and the query "order date + 7 days" (the `order_date` column is a `DATE`). Then check the first one in DuckDB, which can be run here, by reading the file `products.csv`.

### Exercise 3.14 ⭐⭐⭐ — Subquery or window? (sections 3.5.1 and 3.5.2)

For each category, list the most expensive product with a **correlated subquery**, then with a **window function**. Check that both versions give the same result, and compare their execution plans (`EXPLAIN QUERY PLAN`). Which one do you prefer, and why?

## Solutions

### Solution 3.1

```sql
SELECT product_name, selling_price, purchase_cost,
       ROUND(100.0 * (selling_price - purchase_cost) / selling_price, 1) AS margin_rate
FROM products
WHERE category = 'Home' AND 100.0 * (selling_price - purchase_cost) / selling_price > 55
ORDER BY margin_rate DESC
```
<!--output-->
```text
   product_name  selling_price  purchase_cost  margin_rate
 Curtain modern           31.9          12.84         59.7
     Box rustic           50.9          21.14         58.5
    Lamp modern          126.9          53.39         57.9
  Cushion matte           50.9          21.55         57.7
Étagère compact           33.9          15.21         55.1
```

Five home products exceed a 55% margin rate. Since SQLite tolerates the alias in the `WHERE`, we could have written `margin_rate > 55`, but this is **not portable** (section 3.1.7): we repeat the expression. Multiplying by `100.0` (and not `100`) is not necessary here, because `selling_price` is a decimal; it is a reflex of caution.

### Solution 3.2

```sql
SELECT COUNT(*) AS order_count
FROM orders
WHERE channel = 'Social' AND promo_code = 'LOYALTY'
  AND order_date >= '2025-12-01' AND order_date < '2026-01-01'
```
<!--output-->
```text
 order_count
          13
```

Thirteen orders. The **strict** upper bound (`< '2026-01-01'`) is better than a `BETWEEN … AND '2025-12-31'`: it stays correct if the column contains a time one day (trap 3 of section 3.1.9).

### Solution 3.3

```sql
SELECT CASE WHEN CAST(substr(order_time, 1, 2) AS INTEGER) < 12 THEN '1 morning'
            WHEN CAST(substr(order_time, 1, 2) AS INTEGER) < 14 THEN '2 midday'
            WHEN CAST(substr(order_time, 1, 2) AS INTEGER) < 18 THEN '3 afternoon'
            ELSE '4 evening' END AS slot, COUNT(*) AS n
FROM orders GROUP BY slot ORDER BY slot
```
<!--output-->
```text
       slot     n
  1 morning  3830
   2 midday  5819
3 afternoon 17012
  4 evening  9734
```

The **afternoon** has the most orders (17,012 out of 36,395, or 47%), ahead of the evening (9,734); the morning is the quietest slot (3,830). We numbered the slots ("1 morning", "2 midday"...) so that the alphabetical `ORDER BY` follows the order of the day. Careful: the slots do not have the same length (four hours in the afternoon, two at midday), so the raw comparison favors the long slots. Per hour, the afternoon is still first (about 4,250 orders for each hour of the day), but midday (about 2,900) moves ahead of the evening (about 2,400 per hour from 18:00 to 22:00).

### Solution 3.4

The sum `SUM(CASE … THEN 1 ELSE 0 END)` is an **integer**, and so is `COUNT(*)`: SQLite does an **integer division** (5,743 / 36,395 = 0.157..., truncated to 0). The correction forces a decimal division:

```sql
SELECT ROUND(100.0 * SUM(CASE WHEN promo_code <> '' THEN 1 ELSE 0 END) / COUNT(*), 1) AS share_with_code_pct
FROM orders
```
<!--output-->
```text
 share_with_code_pct
                15.8
```

The share of orders with a promo code is **15.8%**. Notice that this is the same number as for the discounted **lines** seen in 3.1.9: this is no surprise, since the discount applies to the whole order.

### Solution 3.5

```sql
WITH rev AS (
  SELECT c.city, SUM(l.amount) AS revenue
  FROM customers c JOIN orders o USING (customer_id) JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY c.city)
SELECT city, ROUND(revenue) AS revenue_2025, (SELECT ROUND(SUM(revenue)) FROM rev) AS total_all_cities
FROM rev ORDER BY revenue DESC LIMIT 5
```
<!--output-->
```text
  city  revenue_2025  total_all_cities
City A      184324.0         1324764.0
City B      164880.0         1324764.0
City C      121696.0         1324764.0
City D      116870.0         1324764.0
City E      102757.0         1324764.0
```

The five cities are A, B, C, D and E (\$184,324, \$164,880, \$121,696, \$116,870 and \$102,757), and the total of all the cities is **\$1,324,764**, that is, exactly the 2025 revenue of the other sections: the join neither lost nor duplicated any rows.

### Solution 3.6

```sql
SELECT COUNT(*) AS with_anti_join
FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE strftime('%Y', c.signup_date) = '2024' AND o.order_id IS NULL;

SELECT COUNT(*) AS with_not_exists
FROM customers c
WHERE strftime('%Y', c.signup_date) = '2024'
  AND NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)
```
<!--output-->
```text
 with_anti_join
            154

 with_not_exists
             154
```

Both queries return **154 customers**: out of the **666 customers who signed up in 2024**, 154 (23%, nearly one in four) have never ordered. Here the filter on the signup date is on the **left** table, so it can stay in the `WHERE` without any trap (it is a filter on the final rows, not on the matches).

### Solution 3.7

The intern's query **joins** `daily_activity` (one day = one row) with `orders` (several rows per day): each day's revenue is copied as many times as the day has orders. To compare:

```sql
SELECT (SELECT ROUND(SUM(revenue)) FROM daily_activity) AS real_revenue,
       (SELECT ROUND(SUM(d.revenue)) FROM daily_activity d JOIN orders o ON o.order_date = d.date) AS revenue_after_join
```
<!--output-->
```text
 real_revenue  revenue_after_join
    3653157.0         138730005.0
```

The real revenue is \$3,653,157; the join announces **\$138,730,005**, or **38 times** too much, since each day has more than thirty orders on average (and the days with high revenue have even more). To reconcile the two sources correctly, we **aggregate before joining**, at the grain of the day:

```sql
WITH computed AS (
  SELECT o.order_date AS day, SUM(l.amount) AS revenue_lines
  FROM orders o JOIN order_lines l USING (order_id) GROUP BY o.order_date)
SELECT COUNT(*) AS days, ROUND(MAX(ABS(d.revenue - computed.revenue_lines)), 2) AS max_gap
FROM daily_activity d JOIN computed ON computed.day = d.date
```
<!--output-->
```text
 days  max_gap
 1096      0.0
```

The largest gap is **zero** (\$0.00) over the 1,096 days: the summary table `daily_activity` is perfectly consistent with the detail of the lines. This is exactly the reconciliation check we make between a dashboard and its sources.

### Solution 3.8

```sql
WITH active24 AS (SELECT DISTINCT customer_id FROM orders WHERE order_date >= '2024-01-01' AND order_date < '2025-01-01'),
lost AS (SELECT customer_id FROM active24 EXCEPT SELECT customer_id FROM orders WHERE order_date >= '2025-01-01')
SELECT c.acquisition_channel, COUNT(*) AS active_2024,
       SUM(x.customer_id IS NOT NULL) AS lost,
       ROUND(100.0 * SUM(x.customer_id IS NOT NULL) / COUNT(*), 1) AS loss_rate_pct
FROM active24 a JOIN customers c USING (customer_id) LEFT JOIN lost x USING (customer_id)
GROUP BY c.acquisition_channel ORDER BY loss_rate_pct
```
<!--output-->
```text
acquisition_channel  active_2024  lost  loss_rate_pct
             Social          412    66           16.0
               Shop         1720   328           19.1
            Website         1347   257           19.1
```

In this sample, the customers acquired through **social media** are the best kept: **16.0%** of them (66 out of 412) did not order again in 2025, against **19.1%** for the shop (328 out of 1,720) and for the website (257 out of 1,347). The gap is three points; yet on 412 customers, the statistical uncertainty of a rate of about 17% is around **± 3.6 points** (at 95%): the difference is therefore **not demonstrated**. A cautious conclusion: the acquisition channel hardly predicts loyalty (the statistical tests of Volume III of this series give the means to decide). Notice the trick `SUM(x.customer_id IS NOT NULL)`: after a left join, a `customer_id` that is not null means "lost customer".

### Solution 3.9

```sql
WITH rev AS (
  SELECT p.category, p.product_name, SUM(l.amount) AS revenue
  FROM order_lines l JOIN orders o USING (order_id) JOIN products p USING (product_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY p.product_id),
r AS (SELECT *, RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rnk FROM rev)
SELECT category, product_name, ROUND(revenue) AS revenue, rnk FROM r WHERE rnk <= 3 ORDER BY category, rnk
```
<!--output-->
```text
  category        product_name  revenue  rnk
      Bath   Herbal tea nordic  12433.0    1
      Bath     Incense compact  11279.0    2
      Bath     Bathrobe modern  10527.0    3
  Cookware     Saucepan nordic  25842.0    1
  Cookware         Bowl modern  21628.0    2
  Cookware       Teapot rustic  20885.0    3
     Décor     Figurine rustic  31316.0    1
     Décor Taper holder rustic  24527.0    2
     Décor          Vase matte  20436.0    3
    Garden   Deck chair nordic  66012.0    1
    Garden       Lantern matte  47447.0    2
    Garden     Flowerpot matte  46421.0    3
      Home        Basket matte  43955.0    1
      Home       Cushion matte  29856.0    2
      Home         Lamp modern  28665.0    3
Stationery       Binder rustic   7274.0    1
Stationery     Calendar modern   5968.0    2
Stationery     Notebook nordic   5595.0    3
```

The result has as many rows as there are products in the first three ranks: **more than three** if two products have **exactly** the same revenue (that is the nature of `RANK`, which keeps ties). Here, revenues in dollars are decimal numbers that are almost always different, and we get **three rows per category**, 18 in all (the situation of section 3.3.3, where ties appeared for **whole-number quantities**, does not occur). With `ROW_NUMBER()`, we would **always** have three rows per category, with any ties broken arbitrarily: good for "exactly three", bad for "all the winners". Rankings in dollars and in quantities do not always agree: the best product in quantity is not necessarily the one that brings in the most (an expensive item often sells less).

### Solution 3.10

```sql
WITH ranked AS (
  SELECT c.acquisition_channel, o.customer_id, o.order_date,
         ROW_NUMBER() OVER (PARTITION BY o.customer_id ORDER BY o.order_date, o.order_id) AS n
  FROM orders o JOIN customers c USING (customer_id)),
pairs AS (
  SELECT a.acquisition_channel, julianday(b.order_date) - julianday(a.order_date) AS delay
  FROM ranked a JOIN ranked b ON a.customer_id = b.customer_id AND a.n = 1 AND b.n = 2)
SELECT acquisition_channel, COUNT(*) AS customers, ROUND(AVG(delay), 1) AS average_delay_days
FROM pairs GROUP BY acquisition_channel
```
<!--output-->
```text
acquisition_channel  customers  average_delay_days
               Shop       1958               146.2
             Social        460               145.6
            Website       1555               151.1
```

Customers acquired through the shop reorder after **146 days** on average, those from social media after 146 days, those from the website after **151 days**: the gap is small (five days out of nearly five months), so no, customers from the shop do not reorder noticeably faster. We numbered each customer's orders with `ROW_NUMBER`, then **self-joined** rank 1 with rank 2. This time is computed only on the customers who **reordered** (3,973 customers out of 4,806): the others, who have not reordered (yet), are left out (**survivorship bias**: the true average time is longer).

### Solution 3.11

```sql
WITH d AS (
  SELECT date, SUM(order_count) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS over_7_days,
         ROW_NUMBER() OVER (ORDER BY date) AS rn
  FROM daily_activity)
SELECT date AS end_of_window, over_7_days FROM d WHERE rn >= 7 ORDER BY over_7_days DESC LIMIT 3
```
<!--output-->
```text
end_of_window  over_7_days
   2025-12-04          451
   2025-12-02          450
   2025-12-26          446
```

The three busiest seven-day windows end **on December 4, December 2 and December 26, 2025** (451, 450 and 446 orders). The first two overlap: they describe one and the same peak, from Black Friday (November 28) to the beginning of December. The third is Christmas week. All are therefore at the **end of the year**, the season of promotions and holidays. The filter `rn >= 7` removes the first six days, for which the window is incomplete (the trap of section 3.3.5).

### Solution 3.12

```sql
WITH RECURSIVE team(id, name, manager) AS (VALUES
       (1, 'Owner', NULL), (2, 'Shop manager', 1), (3, 'Sales assistant A', 2),
       (4, 'Sales assistant B', 2), (5, 'Website manager', 1), (6, 'Order picker', 5)),
chain(id, name, level, path) AS (
  SELECT id, name, 0, name FROM team WHERE manager IS NULL
  UNION ALL
  SELECT t.id, t.name, c.level + 1, c.path || ' > ' || t.name FROM team t JOIN chain c ON t.manager = c.id)
SELECT level, path FROM chain ORDER BY path
```
<!--output-->
```text
 level                                     path
     0                                    Owner
     1                     Owner > Shop manager
     2 Owner > Shop manager > Sales assistant A
     2 Owner > Shop manager > Sales assistant B
     1                  Owner > Website manager
     2   Owner > Website manager > Order picker
```

The initial part selects the root (the owner, at level 0); at each round, the recursive part adds the people whose manager has just been found, increasing the level and extending the path by concatenation (`||`). We sort by `path` to get the reading order of the chart. The recursion stops by itself, when nobody is left whose manager has just been found.

### Solution 3.13

```sql noexec
-- SQL Server: not run
SELECT TOP 5 product_name, selling_price FROM products ORDER BY selling_price DESC;
SELECT DATEADD(day, 7, order_date) AS date_plus_7 FROM orders;

-- Oracle: not run
SELECT product_name, selling_price FROM products ORDER BY selling_price DESC FETCH FIRST 5 ROWS ONLY;
SELECT order_date + 7 AS date_plus_7 FROM orders;
```

And the check of the first one in DuckDB, from the original file:

```python
import duckdb
res = duckdb.sql(f"SELECT product_name, selling_price FROM read_csv('{os.environ['DATA']}/products.csv') ORDER BY selling_price DESC LIMIT 5").df()
print(res.to_string(index=False))
```
<!--output-->
```text
     product_name  selling_price
Deck chair nordic          152.9
      Lamp modern          126.9
    Lantern matte          117.9
  Étagère compact          105.9
     Basket matte          104.9
```

DuckDB returns the same five products as the SQLite query of section 3.1.4 (the deck chair at \$152.90 first). The SQL Server and Oracle versions are **not run**: they follow the vendors' documentation; test them on your version.

### Solution 3.14

```sql
SELECT p.category, p.product_name, p.selling_price FROM products p
WHERE p.selling_price = (SELECT MAX(q.selling_price) FROM products q WHERE q.category = p.category)
ORDER BY p.category;

SELECT category, product_name, selling_price FROM (
  SELECT category, product_name, selling_price, RANK() OVER (PARTITION BY category ORDER BY selling_price DESC) AS rnk
  FROM products) WHERE rnk = 1 ORDER BY category
```
<!--output-->
```text
  category      product_name  selling_price
      Bath Herbal tea nordic           68.9
  Cookware   Saucepan nordic           57.9
     Décor      Clock nordic           96.9
    Garden Deck chair nordic          152.9
      Home       Lamp modern          126.9
Stationery Pencil case matte           21.9

  category      product_name  selling_price
      Bath Herbal tea nordic           68.9
  Cookware   Saucepan nordic           57.9
     Décor      Clock nordic           96.9
    Garden Deck chair nordic          152.9
      Home       Lamp modern          126.9
Stationery Pencil case matte           21.9
```

Both queries return the same six rows (you can check this by comparing them with `EXCEPT` in both directions: no difference). Here are the plans:

```python
corr = "SELECT p.category FROM products p WHERE p.selling_price = (SELECT MAX(q.selling_price) FROM products q WHERE q.category = p.category)"
win = "SELECT category FROM (SELECT category, RANK() OVER (PARTITION BY category ORDER BY selling_price DESC) AS rnk FROM products) WHERE rnk = 1"
for name, q in (("correlated", corr), ("window", win)):
    print(name, plan(q))
```
<!--output-->
```text
correlated ['SCAN p', 'CORRELATED SCALAR SUBQUERY 1', 'SEARCH q']
window ['CO-ROUTINE (subquery-1)', 'CO-ROUTINE (subquery-3)', 'SCAN products', 'USE TEMP B-TREE FOR ORDER BY', 'SCAN (subquery-3)', 'SCAN (subquery-1)']
```

The correlated version **goes back to** the `products` table for each product (the plan shows a `CORRELATED SCALAR SUBQUERY`); the window version makes **a single pass** with a sort. On 120 products the difference is invisible; on millions of rows, it can be considerable. I prefer the window: it is more **readable** (the logic "rank within the category, keep rank 1" can be read directly), usually **faster** at scale, and more **flexible** (keep the top three, compare with the median, and so on).

```python hide
con.close()
shutil.rmtree(TMP3W, ignore_errors=True)
```
