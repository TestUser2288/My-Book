## 3.2 Joins

A company's data are **spread** over several tables: customers on one side, orders on the other, products elsewhere. This organization avoids repeating a customer's address a hundred times, once in each of their orders; in return, almost every useful question ("how much does each category bring in?", "which customers have never ordered?") forces us to **put the pieces back together**. That is the role of **joins**. They are also the main source of wrong numbers in the trade: this section teaches you to write them, and above all to **check** them.

### 3.2.1 Why join

Let us go back to order 34177, placed on the website during Black Friday week. In the `order_lines` table, it appears as numbers: `product_id`, `quantity`, `amount`. To know **which product** it is, we have to fetch the name from `products`. We write the match in an `ON` clause:

```sql
SELECT o.order_id, o.channel, p.product_name, l.quantity,
       l.unit_price, l.discount_pct, l.amount
FROM orders o
JOIN order_lines l ON l.order_id = o.order_id
JOIN products p ON p.product_id = l.product_id
WHERE o.order_id = 34177
```
<!--output-->
```text
 order_id channel  product_name  quantity  unit_price  discount_pct  amount
    34177 Website Lantern matte         2      121.44            20  194.30
    34177 Website Lantern matte         1      121.44            20   97.15
```

The order contains two lines of the same item, a lantern sold at \$121.44 apiece with a 20% discount: \$194.30 for two, \$97.15 for one. Three tables, two joins, a single `SELECT`. A few reading conventions:

- `orders o` gives the table a **short alias** (`o`) so that we do not have to write its full name; `o.order_id` reads "the `order_id` column of `o`".
- **Prefixing each column with its alias** avoids ambiguity (two tables have an `order_id` column) and makes the query readable: we see where each piece of information comes from.
- `JOIN … ON a = b` says how to match: the rows whose two values are equal. When both columns have the same name, `USING (order_id)` is a shortcut.

### 3.2.2 INNER JOIN: keeping only the matches

`JOIN` alone is short for **`INNER JOIN`**: we keep only the rows that have a match **on both sides**. To see what this implies, let us use tiny made-up tables, three customers (Ana, Bao, Chloe) and four orders:

```sql
WITH mini_customers(id, name) AS (VALUES (1, 'Ana'), (2, 'Bao'), (3, 'Chloe')),
     mini_orders(order_id, customer_id, amount) AS
       (VALUES (10, 1, 30.0), (11, 1, 20.0), (12, 3, 50.0), (13, 4, 10.0))
SELECT c.name, m.order_id, m.amount
FROM mini_customers c
JOIN mini_orders m ON m.customer_id = c.id
```
<!--output-->
```text
 name  order_id  amount
  Ana        10    30.0
  Ana        11    20.0
Chloe        12    50.0
```

The result has three rows: Ana with two orders, Chloe with one. **Bao has disappeared** (no order was placed under that name) and **so has order 13** (its customer, number 4, does not exist in the customer table). That is the effect of an inner join: any row without a partner is dropped, silently. The figure below sums up the four main joins on two tables of three rows.

```python hide
F3.joins()
```
<!--output-->
```text
figure: ch03-joins.png
```

![Two tables of three rows joined on their key: the inner join keeps the matches, the left join keeps all the rows of the first table, the right join all those of the second, the full join both; rows without a match are filled in with missing values.](figures/ch03-joins.png)

Let us move on to the real data. How much revenue did each product category bring in during 2025? We have to put **three tables** together: the lines (which carry the amount), the orders (which carry the date) and the products (which carry the category).

```sql
SELECT p.category, COUNT(*) AS line_count, ROUND(SUM(l.amount), 0) AS revenue
FROM order_lines l
JOIN orders o ON o.order_id = l.order_id
JOIN products p ON p.product_id = l.product_id
WHERE o.order_date >= '2025-01-01'
GROUP BY p.category
ORDER BY revenue DESC
```
<!--output-->
```text
  category  line_count  revenue
    Garden        5393 353955.0
      Home        5300 304614.0
     Décor        5897 258742.0
  Cookware        5141 233313.0
      Bath        3675 117511.0
Stationery        4421  56629.0
```

**Garden** comes first (\$353,955), ahead of home (\$304,614) and décor (\$258,742); stationery comes last (\$56,629). To check the result, add up the six revenues: you get **\$1,324,764**, the total revenue of 2025 that we will obtain independently in 3.4. When a join neither loses nor duplicates rows, **the subtotals add up to the total**. Making this check is an analyst's reflex.

### 3.2.3 LEFT JOIN: keeping everyone

The left join (`LEFT JOIN`) keeps **all the rows of the left table**, whether or not they have a match on the right; the columns of the right table are then filled with `NULL`. It is the tool for questions such as "which ones do not have...?". How many registered customers have **never** ordered, and where do they come from?

```sql
SELECT c.acquisition_channel, COUNT(*) AS customers_without_order
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
GROUP BY c.acquisition_channel
```
<!--output-->
```text
acquisition_channel  customers_without_order
               Shop                      580
             Social                      157
            Website                      457
```

The pattern is always the same: we join on the left, then keep the rows where a column **of the right table** (ideally its key) is `NULL`. This is called an **anti-join**. The result shows 580 customers from the shop, 457 from the website and 157 from social media, or **1,194 customers** (one in five) who have not bought anything yet: a natural audience for a first-order campaign. There is another way to write it, often more readable, with `NOT EXISTS`:

```sql
SELECT COUNT(*) AS customers_without_order
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)
```
<!--output-->
```text
 customers_without_order
                    1194
```

It does return the same 1,194 customers. The two versions are equivalent; choose the one that reads best (we cover `EXISTS` in 3.5).

> ⚠️ **Pitfall: the filter on the right table, in the `WHERE`.** How many customers did **not** order in 2025? The natural way to write it seems to be: `LEFT JOIN orders o ON … WHERE o.order_date >= '2025-01-01' AND o.order_id IS NULL`. Let us run it:

```sql
SELECT COUNT(*) AS customers_without_order_2025_wrong
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_date >= '2025-01-01' AND o.order_id IS NULL
```
<!--output-->
```text
 customers_without_order_2025_wrong
                                  0
```

It counts **0 customers**, which is absurd: the condition `o.order_date >= …` is unknown, and therefore not true, when `o` is missing (`NULL`), so the `WHERE` **eliminates** precisely the rows that the `LEFT JOIN` was meant to keep, and the left join behaves like an inner join. The right way puts the filter **in the `ON`**:

```sql
SELECT COUNT(*) AS customers_without_order_2025
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id AND o.order_date >= '2025-01-01'
WHERE o.order_id IS NULL
```
<!--output-->
```text
 customers_without_order_2025
                         2125
```

We get **2,125 customers** with no order in 2025 (6,000 customers in total, of whom 3,875 were active in 2025, as we will see in 3.2.7: 6,000 − 3,875 = 2,125). The rule: **a condition that describes *which right-hand rows can match* goes in the `ON`; a condition that describes *which final rows we keep* goes in the `WHERE`.**

Anti-joins are also used to **check the integrity** of a database whose keys are not declared, like ours. How many order lines refer to a product that does not exist, how many orders have no line, how many orders have an unknown customer?

```sql
SELECT 'lines without product' AS check_, COUNT(*) AS n
FROM order_lines l LEFT JOIN products p ON p.product_id = l.product_id WHERE p.product_id IS NULL
UNION ALL
SELECT 'orders without line', COUNT(*)
FROM orders o LEFT JOIN order_lines l ON l.order_id = o.order_id WHERE l.line_id IS NULL
UNION ALL
SELECT 'orders from unknown customer', COUNT(*)
FROM orders o LEFT JOIN customers c ON c.customer_id = o.customer_id WHERE c.customer_id IS NULL
```
<!--output-->
```text
                      check_  n
       lines without product  0
         orders without line  0
orders from unknown customer  0
```

All three checks return **0**: the database is consistent. On a real system, this kind of query is run every time data are loaded; a nonzero result is a message for the team that supplies the data.

### 3.2.4 RIGHT JOIN and FULL JOIN

The right join (`RIGHT JOIN`) is the mirror image of the left join: it keeps all the rows of the right table. In practice, **we avoid it**: swapping the tables and using `LEFT JOIN` says the same thing and reads better. The full join (`FULL JOIN`) keeps **both** sides: it is used to **compare two sources** and to spot at once what is missing on either side.

```sql
WITH a(k, v) AS (VALUES ('A', 'a1'), ('B', 'b1'), ('C', 'c1')),
     b(k, w) AS (VALUES ('B', 'b2'), ('C', 'c2'), ('D', 'd2'))
SELECT a.k AS k_a, b.k AS k_b, v, w
FROM a FULL JOIN b ON a.k = b.k
```
<!--output-->
```text
k_a k_b   v   w
  A NaN  a1 NaN
  B   B  b1  b2
  C   C  c1  c2
NaN   D NaN  d2
```

Keys `B` and `C` are shared; `A` exists only in the first table (the columns of `b` are missing), `D` only in the second. Recent versions of SQLite (from 3.39 on), PostgreSQL, SQL Server and Oracle can do a `FULL JOIN`. **MySQL does not have it**: we then emulate it by stacking two left joins, the second limited to the rows that have no partner:

```sql noexec
SELECT a.k AS k_a, b.k AS k_b, v, w FROM a LEFT JOIN b ON a.k = b.k
UNION ALL
SELECT a.k, b.k, v, w FROM b LEFT JOIN a ON a.k = b.k WHERE a.k IS NULL
```

We do not run it here (the tables `a` and `b` exist only for the duration of the previous query, and SQLite can do the `FULL JOIN`); it is a pattern to remember for engines that lack it.

### 3.2.5 CROSS JOIN and self-join

The **`CROSS JOIN`** pairs **each row** of the first table with **each row** of the second, without looking at any key: three rows by three rows give nine rows. It is a valuable tool for building a **complete grid** of combinations, including those that do not exist in the data. Which channel × delivery mode combinations does the shop see?

```sql
WITH channels(channel) AS (VALUES ('Shop'), ('Website'), ('Social')),
     modes(delivery_mode) AS (VALUES ('Home delivery'), ('Pickup point'), ('Store pickup'))
SELECT k.channel, m.delivery_mode, COUNT(o.order_id) AS order_count
FROM channels k CROSS JOIN modes m
LEFT JOIN orders o ON o.channel = k.channel AND o.delivery_mode = m.delivery_mode
GROUP BY k.channel, m.delivery_mode
ORDER BY k.channel, m.delivery_mode
```
<!--output-->
```text
channel delivery_mode  order_count
   Shop Home delivery            0
   Shop  Pickup point            0
   Shop  Store pickup        16975
 Social Home delivery         2164
 Social  Pickup point         1519
 Social  Store pickup          274
Website Home delivery         8573
Website  Pickup point         5791
Website  Store pickup         1099
```

Without the grid, a simple `GROUP BY channel, delivery_mode` would have returned only seven rows and **would never have shown** that no shop order used home delivery or a pickup point (two rows at 0). With it, the missing combinations appear explicitly. Notice the `COUNT(o.order_id)`, not `COUNT(*)`: it counts the orders **really present** (zero for the filled-in rows), whereas `COUNT(*)` would count the row of the grid itself and give 1.

A **self-join** joins a table **with itself**, under two different aliases. It is used to compare rows with one another. Did a customer place two orders on the same day (a duplicate entry, or something forgotten and added later)?

```sql
SELECT a.customer_id, a.order_date, a.order_id AS order_1, b.order_id AS order_2
FROM orders a
JOIN orders b ON a.customer_id = b.customer_id
             AND a.order_date = b.order_date
             AND a.order_id < b.order_id
WHERE a.order_date >= '2025-12-01'
ORDER BY a.order_date, a.order_id
LIMIT 5
```
<!--output-->
```text
 customer_id order_date  order_1  order_2
        3330 2025-12-03    34699    34701
         487 2025-12-08    34988    35000
        3737 2025-12-09    35071    35085
        3937 2025-12-11    35192    35209
        2723 2025-12-16    35464    35483
```

The condition `a.order_id < b.order_id` is the standard trick: it keeps each **pair** only once (without it, the pair (1, 2) would also appear as (2, 1), and each order would be compared with itself). The same query, without the December filter or the limit, gives the total over the three years:

```sql hide-code
SELECT COUNT(*) AS pairs_over_three_years
FROM orders a
JOIN orders b ON a.customer_id = b.customer_id AND a.order_date = b.order_date AND a.order_id < b.order_id
```
<!--output-->
```text
 pairs_over_three_years
                    321
```

There are **321 pairs** of this kind: to be studied before concluding that they are errors, because a customer may well place two orders in a day.

### 3.2.6 The trap of row multiplication

This is **the** source of wrong numbers in the trade. Recall the rule: a "one-to-many" join **copies** each row of the "one" side as many times as it has matches on the "many" side (this is also called *fan-out*). The columns of the "one" side end up **multiplied**, and any sum over those columns is wrong.

A concrete example with the advertising budget. The `daily_activity` table contains the advertising spend of each **day**; the `orders` table contains several orders per day. If we join the two on the date, a day's spend is copied **once per order** of that day:

```python hide
F3.multiplication()
```
<!--output-->
```text
figure: ch03-multiplication.png
```

![One day of \$150 advertising spend joined with that day's three orders: the spend appears three times in the result, and the sum goes from \$150 to \$450.](figures/ch03-multiplication.png)

Let us see the effect on the real data. The advertising spend of 2025, summed directly, then after the join:

```sql
SELECT ROUND(SUM(ad_spend), 0) AS ad_spend_2025
FROM daily_activity WHERE date >= '2025-01-01';

SELECT ROUND(SUM(d.ad_spend), 0) AS ad_spend_after_join
FROM daily_activity d
JOIN orders o ON o.order_date = d.date
WHERE d.date >= '2025-01-01'
```
<!--output-->
```text
 ad_spend_2025
       75995.0

 ad_spend_after_join
           2991731.0
```

The real budget is **\$75,995**. The join displays **\$2,991,731**, nearly **forty times too much**: each day was counted as many times as it had orders (about 35 on average in 2025, and more on the days with high spend). This kind of error happens **without any error message**, and nothing in the result points to the culprit: a marketing director who read three million dollars of advertising, more than twice the revenue, would first doubt the data, not the query.

The same phenomenon, more discreet, with a simple count. How many orders are there after a join with their lines?

```sql
SELECT COUNT(*) AS joined_rows, COUNT(DISTINCT o.order_id) AS order_count
FROM orders o
JOIN order_lines l ON l.order_id = o.order_id
```
<!--output-->
```text
 joined_rows  order_count
       83905        36395
```

`COUNT(*)` returns **83,905** (the number of order lines), whereas the database has **36,395 orders**; only `COUNT(DISTINCT order_id)` gives the right answer. So the rule is to **always know the grain of a join's result**: after joining orders and lines, one row is an **order line**, not an order.

Three remedies, in order of preference:

1. **Aggregate before joining.** Bring the "many" side to the grain of the "one" side (for example, a number of orders **per day**), then join. The join becomes "one-to-one" and nothing is copied any more:

```sql
SELECT ROUND(SUM(d.ad_spend), 0) AS ad_spend_2025
FROM daily_activity d
LEFT JOIN (SELECT order_date, COUNT(*) AS n FROM orders GROUP BY order_date) o
       ON o.order_date = d.date
WHERE d.date >= '2025-01-01'
```
<!--output-->
```text
 ad_spend_2025
       75995.0
```

We are back to **\$75,995**: a join with a single partner per day multiplies nothing.

2. **Count distinct elements** (`COUNT(DISTINCT …)`) when the join cannot be avoided.
3. **Check**, before and after each join, **the number of rows** and **a known sum**. If `SUM(amount)` changes, or if the number of rows exceeds that of the "one" table, a multiplication has taken place.

> 🧭 **In practice: the three-count test.** Before delivering a number that comes from a join, compare: (1) the number of rows of the starting table, (2) the number of rows after the join, (3) a reference total computed without a join. You will catch 90% of join errors this way in less than a minute.

### 3.2.7 Stacking and comparing sets

A join makes a table **wider**; set operations **stack** or **compare** results of the same shape (same number of columns, compatible types).

| Operator | Result |
|---|---|
| `UNION ALL` | all the rows of both results, duplicates included |
| `UNION` | all the rows, **without duplicates** (more costly: the database has to look for the duplicates) |
| `INTERSECT` | the rows present **in both** |
| `EXCEPT` | the rows of the first result **absent from the second** |

`INTERSECT` and `EXCEPT` give elegant answers to questions about **customer retention**. Among the active customers, how many are loyal (already customers before 2025), how many are new, and how many have we lost?

```sql
SELECT 'loyal (before and in 2025)' AS group_, COUNT(*) AS customer_count FROM (
  SELECT customer_id FROM orders WHERE order_date >= '2025-01-01'
  INTERSECT SELECT customer_id FROM orders WHERE order_date < '2025-01-01')
UNION ALL SELECT 'new in 2025', COUNT(*) FROM (
  SELECT customer_id FROM orders WHERE order_date >= '2025-01-01'
  EXCEPT SELECT customer_id FROM orders WHERE order_date < '2025-01-01')
UNION ALL SELECT 'lost (before, not in 2025)', COUNT(*) FROM (
  SELECT customer_id FROM orders WHERE order_date < '2025-01-01'
  EXCEPT SELECT customer_id FROM orders WHERE order_date >= '2025-01-01')
```
<!--output-->
```text
                    group_  customer_count
loyal (before and in 2025)            3133
               new in 2025             742
lost (before, not in 2025)             931
```

There are **3,133 loyal customers**, **742 new ones** and **931 lost ones**. The first two make **3,875** customers active in 2025, the number used in section 3.2.3: the groups add up, the query is consistent. Note, finally, that `INTERSECT` and `EXCEPT` **remove duplicates** by themselves, so there is no need to write `DISTINCT`: a customer is counted once, whether they placed one order or twenty.

> ⚠️ **Pitfall: `UNION` or `UNION ALL`?** `UNION` removes duplicates, which can **erase legitimate rows** (two identical sales on the same day). If you are stacking two periods that do not overlap, use `UNION ALL`: it is faster and loses nothing.

### 3.2.8 Joining on several columns

Sometimes a table's key is **composite**: a row of targets is identified by a pair (year, channel). We then join on **all** the columns of the key, linked by `AND`. Let us compare management's revenue targets (made-up values) with reality:

```sql
WITH targets(year, channel, target) AS (VALUES
       ('2024', 'Shop', 600000), ('2024', 'Website', 500000),
       ('2025', 'Shop', 580000), ('2025', 'Website', 650000)),
     actual AS (SELECT strftime('%Y', o.order_date) AS year, o.channel, SUM(l.amount) AS revenue
                FROM orders o JOIN order_lines l USING (order_id) GROUP BY 1, 2)
SELECT t.year, t.channel, t.target, ROUND(a.revenue, 0) AS actual,
       ROUND(100.0 * a.revenue / t.target, 1) AS achieved_pct
FROM targets t JOIN actual a ON a.year = t.year AND a.channel = t.channel
ORDER BY 1, 2
```
<!--output-->
```text
year channel  target   actual  achieved_pct
2024    Shop  600000 558143.0          93.0
2024 Website  500000 502531.0         100.5
2025    Shop  580000 560974.0          96.7
2025 Website  650000 617715.0          95.0
```

(`GROUP BY 1, 2` and `ORDER BY 1, 2` refer to the first and second columns of the `SELECT`, by their position.) The website just beats its 2024 target (100.5%) but misses the 2025 one by five points (95.0%); the shop stays below its targets (93.0% in 2024, 96.7% in 2025). Forgetting **one** of the two columns of the key (joining only on `channel`) would have matched each target with the figures of **every** year, and multiplied the rows (back to the previous trap). So a join on a composite key is also checked by the **number of rows**: here, four rows in, four rows out.

> ✅ **Key takeaways.**
> - A join puts tables back together on a **key**; `INNER` keeps the matches, `LEFT` keeps the whole left side, `FULL` keeps both, `CROSS` makes all the combinations.
> - An anti-join (`LEFT JOIN … WHERE right.key IS NULL`, or `NOT EXISTS`) answers "who does not have..." questions. The filter that defines the possible matches goes in the `ON`.
> - **The grain of the result is that of the "many" table**: after a one-to-many join, any sum over a column of the "one" side is multiplied. Aggregate before joining, or count distinct elements.
> - Always check the **number of rows** and **a known total** before and after a join.
> - `UNION ALL` stacks, `INTERSECT` and `EXCEPT` compare sets.

> 📒 **Practice.** Workbook, chapter 3: application 3.3 (the best customers), application 3.4 (average order value and double counting), exercises 3.5 to 3.8.
