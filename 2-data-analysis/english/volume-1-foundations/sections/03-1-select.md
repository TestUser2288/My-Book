## 3.1 SELECT, filtering, sorting, aggregation

This first section lays the foundations: read a table, keep only the useful rows, put them in order, compute new columns, then **summarize** (count, add up, average) by group. Almost every analysis query, even the longest, is a variation on these moves. We apply them straight away to the shop's data, keeping the owner's question in mind: *who are our best customers, and do they weigh heavily in our revenue?*

### 3.1.1 A database, tables, keys

A relational database is a set of **tables**. A table looks like a spreadsheet, with two essential differences: **each column has a type** (integer, decimal, text, date...), and **each row describes one thing of the same kind**. This last idea is the most important one in the chapter: the **grain** of a table is what **one row** stands for.

| Table | One row = | Key of the table |
|---|---|---|
| `customers` | a customer | `customer_id` |
| `products` | an item in the catalog | `product_id` |
| `orders` | an order (a visit to the cash register, a cart on the website) | `order_id` |
| `order_lines` | a product in an order | `line_id` |
| `returns` | a returned order line | `return_id` |
| `daily_activity` | one day of the shop's activity | `date` |

A **primary key** identifies each row uniquely. A **foreign key** is a column that contains the primary key of another table: `orders.customer_id` points to a customer, `order_lines.order_id` points to the order that the line belongs to. These links are what makes the database "relational"; the next figure draws them.

```python hide
import tools_ch03 as F3
F3.schema()
```
<!--output-->
```text
figure: ch03-schema.png
```

![The six tables of the shop.db database and their links: a customer places several orders, an order has several lines, a line refers to one product and may lead to a return.](figures/ch03-schema.png)

Let us ask the database what it contains. The query below counts the rows of each table; it is also a chance to meet `UNION ALL`, which stacks results of the same shape.

```sql
SELECT 'customers' AS table_, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_lines', COUNT(*) FROM order_lines
UNION ALL SELECT 'returns', COUNT(*) FROM returns
UNION ALL SELECT 'daily_activity', COUNT(*) FROM daily_activity
```
<!--output-->
```text
        table_  row_count
     customers       6000
      products        120
        orders      36395
   order_lines      83905
       returns       5002
daily_activity       1096
```

So the shop has **6,000 customers**, **36,395 orders** and **83,905 order lines** over three years, a little more than two lines per order, and **1,096 days** of activity (three years, one of them a leap year). Two things stand out. First, the relationship between the tables: there are more lines than orders, **because one order contains several lines**; we will come back to this in 3.2.6, because it is the source of most revenue errors. Second, the type of the columns. Let us query the database's catalog for the `orders` table:

```sql
SELECT name AS column_, type AS type FROM pragma_table_info('orders')
```
<!--output-->
```text
      column_    type
     order_id INTEGER
   order_date    TEXT
   order_time    TEXT
  customer_id INTEGER
      channel    TEXT
delivery_mode    TEXT
   promo_code    TEXT
```

The dates are stored as **text**, in the ISO format `YYYY-MM-DD`. This is not a detail: the format has the pleasant property that **alphabetical order is chronological order**, which lets us compare and sort dates as text. In other databases (PostgreSQL, SQL Server...) dates have a real `DATE` type, but the queries of this chapter are written in almost the same way.

> ⚠️ **Pitfall: the shop's database does not declare its keys.** The six tables were created from files, without constraints: in this database, nothing prevents anyone from inserting an order for a customer who does not exist. In a well-designed database, the keys are **declared** so that the database itself refuses inconsistencies. Here is a minimal example, with two demonstration tables:

```sql
CREATE TABLE demo_customers (customer_id INTEGER PRIMARY KEY, city TEXT NOT NULL);
CREATE TABLE demo_orders (
  order_id    INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES demo_customers(customer_id),
  amount      REAL CHECK (amount >= 0));
PRAGMA foreign_keys = ON;
INSERT INTO demo_customers VALUES (1, 'City A'), (2, 'City B');
INSERT INTO demo_orders VALUES (10, 1, 25.0);
```

The `REFERENCES` clause declares the foreign key, `CHECK` enforces a rule on the value, `NOT NULL` forbids a missing one. (`PRAGMA foreign_keys = ON` is specific to SQLite, which checks foreign keys only if you ask it to.) Let us now try to insert two inconsistent rows:

```python
for query in ("INSERT INTO demo_orders VALUES (11, 99, 10.0)", "INSERT INTO demo_orders VALUES (12, 1, -5.0)"):
    try:
        con.execute(query)
    except sqlite3.IntegrityError as error:
        print("refused:", error)
```
<!--output-->
```text
refused: FOREIGN KEY constraint failed
refused: CHECK constraint failed: amount >= 0
```

The database refuses both, naming the rule that was broken. This is the point of a declared model: **data entry errors are stopped at the door**, not discovered six months later in a report. We remove our demonstration tables before going on.

```sql hide
DROP TABLE demo_orders;
DROP TABLE demo_customers
```

### 3.1.2 SELECT and FROM: choosing columns

All reading starts with `SELECT` (which columns?) and `FROM` (in which table?). The simplest form displays the first rows of a table:

```sql
SELECT order_id, order_date, channel
FROM orders
LIMIT 5
```
<!--output-->
```text
 order_id order_date channel
        1 2023-01-01 Website
        2 2023-01-01    Shop
        3 2023-01-01    Shop
        4 2023-01-01    Shop
        5 2023-01-01    Shop
```

`LIMIT 5` caps the number of rows returned: it is the right reflex for **looking at** a table without displaying tens of thousands of rows. You can write `SELECT *` to get all the columns; this is handy when exploring, but should be avoided in a query you keep: if the table gains a column tomorrow, the result changes without your knowing, and the database carries data around for nothing.

A query can do more than **copy** columns: it can **compute** them. We then name the result with `AS` (an **alias**). A product's margin is the difference between its selling price and its purchase cost; the margin rate divides it by the price:

```sql
SELECT product_name, selling_price, purchase_cost,
       ROUND(selling_price - purchase_cost, 2) AS margin,
       ROUND(100 * (selling_price - purchase_cost) / selling_price, 1) AS margin_rate
FROM products
ORDER BY margin_rate DESC
LIMIT 5
```
<!--output-->
```text
     product_name  selling_price  purchase_cost  margin  margin_rate
   Folder compact            7.9           3.16    4.74         60.0
Deck chair nordic           11.9           4.76    7.14         60.0
    Apron compact           29.9          12.01   17.89         59.8
   Curtain modern           31.9          12.84   19.06         59.7
  Garland compact           54.9          22.17   32.73         59.6
```

We added `ORDER BY` (section 3.1.4) to display the five products with the highest margin rate: they are all around **60%**, which is consistent with the way the shop's purchase costs were set (between 40 and 65% of the price). This is a simplified calculation, on the price with tax; the real margin rate, before tax (section 1.5), is lower. **Every calculation in a `SELECT` is done row by row**: each product's margin is computed independently of the others. We will see in 3.1.6 how to compute at the level of **groups** of rows.

### 3.1.3 WHERE: keeping only the useful rows

`WHERE` filters rows **before** any group calculation. Its condition combines comparisons with `AND`, `OR` and `NOT`. Here are the operators an analyst uses every day:

| Need | How to write it | Example |
|---|---|---|
| equal, different | `=`, `<>` (or `!=`) | `channel = 'Website'` |
| comparison | `<`, `<=`, `>`, `>=` | `selling_price >= 50` |
| interval (bounds **included**) | `BETWEEN a AND b` | `order_date BETWEEN '2025-11-24' AND '2025-11-30'` |
| member of a list | `IN (…)` | `category IN ('Garden', 'Cookware')` |
| text pattern | `LIKE` (`%` = any sequence, `_` = one character) | `product_name LIKE 'Candle%'` |
| missing value | `IS NULL`, `IS NOT NULL` | `return_date IS NULL` |

Text is written between **single quotes** (`'Website'`); double quotes are for the names of columns or tables. To isolate the orders placed on the website with a promo code during Black Friday week of 2025:

```sql
SELECT order_id, order_date, order_time, channel, promo_code
FROM orders
WHERE channel = 'Website'
  AND promo_code <> ''
  AND order_date BETWEEN '2025-11-24' AND '2025-11-30'
ORDER BY order_date, order_time
LIMIT 6
```
<!--output-->
```text
 order_id order_date order_time channel promo_code
    34177 2025-11-24      12:02 Website       SALE
    34176 2025-11-24      12:28 Website       SALE
    34138 2025-11-24      12:42 Website       SALE
    34141 2025-11-24      12:57 Website       SALE
    34167 2025-11-24      13:32 Website       SALE
    34147 2025-11-24      13:52 Website       SALE
```

We see the first six of these orders, all with the `SALE` code. Notice `promo_code <> ''`: in this database, the absence of a promo code is recorded as an **empty text** `''`, not as a missing value (`NULL`); we will return to this difference in 3.1.8.

For text patterns and lists, here are the candles in the "Décor" and "Bath" categories:

```sql
SELECT product_id, product_name, category, selling_price
FROM products
WHERE product_name LIKE 'Candle%' AND category IN ('Décor', 'Bath')
ORDER BY selling_price
```
<!--output-->
```text
 product_id           product_name category  selling_price
         51          Candle nordic    Décor           16.9
        109 Candle scented compact     Bath           27.9
         41          Candle nordic    Décor           28.9
        119 Candle scented compact     Bath           56.9
```

The result has four rows, and one detail should catch your eye: **"Candle nordic" appears twice** (and so does "Candle scented compact"), with two identifiers and two different prices. In this database, **a product's name is not a key**; `product_id` is. Grouping by name in an analysis would wrongly merge two distinct items. An analyst is always wary of columns that "look like" a key. (Another caution: in SQLite, `LIKE` ignores the case of unaccented letters, so `'candle%'` would find the same rows; in PostgreSQL or DuckDB it would find nothing: see 3.6.)

> ⚠️ **Pitfall: `AND` comes before `OR`.** Just as multiplication comes before addition in arithmetic, `AND` is evaluated **before** `OR`. The condition `channel = 'Website' OR channel = 'Social' AND promo_code = 'SALE'` means "all the website orders, **plus** the social media ones with a `SALE` code". Always write **parentheses** to say what you mean: `(channel = 'Website' OR channel = 'Social') AND promo_code = 'SALE'`. On the shop's data, the first reading returns 15,810 orders, the second 1,593: the same text, written without parentheses, changes the result by a factor of ten.

The two numbers in the box come from the following two queries, which we run so that you can check them:

```sql
SELECT COUNT(*) AS without_parentheses FROM orders
WHERE channel = 'Website' OR channel = 'Social' AND promo_code = 'SALE';

SELECT COUNT(*) AS with_parentheses FROM orders
WHERE (channel = 'Website' OR channel = 'Social') AND promo_code = 'SALE'
```
<!--output-->
```text
 without_parentheses
               15810

 with_parentheses
             1593
```

### 3.1.4 ORDER BY, LIMIT, DISTINCT

`ORDER BY` sorts the result, in ascending (`ASC`, the default) or descending (`DESC`) order, on one or more columns; the second column breaks the ties of the first. `LIMIT n` keeps only the first `n` rows **of the sorted result**: it is the combination `ORDER BY … DESC LIMIT n` that answers "the top n..." questions. The five most expensive items in the catalog:

```sql
SELECT product_name, category, selling_price
FROM products
ORDER BY selling_price DESC
LIMIT 5
```
<!--output-->
```text
     product_name category  selling_price
Deck chair nordic   Garden          152.9
      Lamp modern     Home          126.9
    Lantern matte   Garden          117.9
  Étagère compact     Home          105.9
     Basket matte     Home          104.9
```

> ⚠️ **Pitfall: `LIMIT` without `ORDER BY`.** Without a sort, "the first five rows" means nothing: the order in which a database returns its rows **is not guaranteed**, and it can change from one day to the next (after an index is created, for example). Any `LIMIT` that matters must come with an `ORDER BY`, and with a tie-breaker if ties are possible.

`DISTINCT` removes duplicates from the result. Which sales channels appear in the orders?

```sql
SELECT DISTINCT channel FROM orders
```
<!--output-->
```text
channel
Website
   Shop
 Social
```

The result lists the **three channels** `Shop`, `Website` and `Social`. `DISTINCT` is an excellent way to **explore** a qualitative column; we will also meet it inside a count, `COUNT(DISTINCT …)`, to count **different** elements.

### 3.1.5 Computing columns: expressions, CASE and dates

A computed column can combine columns, constants, functions (`ROUND`, `LENGTH`, `UPPER`, `SUBSTR`...) and conditions. The `CASE` expression is SQL's "if... then... else": it puts each row into a category. Let us sort the products into three price ranges and count them:

```sql
SELECT CASE WHEN selling_price < 20 THEN 'low price'
            WHEN selling_price < 60 THEN 'mid-range'
            ELSE 'high-end' END AS price_range,
       COUNT(*) AS product_count
FROM products
GROUP BY price_range
ORDER BY MIN(selling_price)
```
<!--output-->
```text
price_range  product_count
  low price             43
  mid-range             56
   high-end             21
```

The catalog has 43 "low price" products, 56 "mid-range" and 21 "high-end": the conditions of the `CASE` are evaluated **in order**, the first one that is true wins, and the `ELSE` picks up everything left. (We used `GROUP BY` before introducing it: the principle is explained in 3.1.6.)

**Dates** deserve special attention, because a sales analysis is almost always an analysis **over time**. In SQLite, the function `strftime(format, date)` extracts part of a date: `'%Y'` the year, `'%m'` the month, `'%Y-%m'` the full month, `'%w'` the day of the week (0 for Sunday). Let us count the orders per month over the end of 2025:

```sql
SELECT strftime('%Y-%m', order_date) AS month, COUNT(*) AS order_count
FROM orders
WHERE order_date >= '2025-07-01'
GROUP BY month
ORDER BY month
```
<!--output-->
```text
  month  order_count
2025-07          963
2025-08          788
2025-09         1097
2025-10         1150
2025-11         1509
2025-12         1853
```

The volume goes from 963 orders in July to 788 in August (the summer dip), then climbs to **1,853 in December**, nearly twice July's level: the year-end seasonality is strong. The same mechanism gives the profile of the week:

```sql
SELECT strftime('%w', order_date) AS weekday, COUNT(*) AS order_count
FROM orders
GROUP BY weekday
ORDER BY weekday
```
<!--output-->
```text
weekday  order_count
      0         3496
      1         4976
      2         4706
      3         4893
      4         5122
      5         5979
      6         7223
```

With `0` for Sunday and `6` for Saturday, we read that **Saturday is the busiest day** (7,223 orders over three years) and Sunday the quietest (3,496). An answer like this translates directly into a decision: the owner will know when to strengthen the team.

> 🧭 **In practice: store dates as dates.** In databases that have a real `DATE` type, we write `order_date >= DATE '2025-07-01'` and have extraction functions at hand (`EXTRACT(YEAR FROM …)`, `DATE_TRUNC('month', …)`). The principle is the same; only the function names change (see 3.6).

### 3.1.6 Aggregating: COUNT, SUM, AVG, MIN, MAX and GROUP BY

Until now, each row of the result matched one row of the table. **Aggregation** changes the grain: it **summarizes** several rows into one. The basic aggregate functions are:

| Function | Role |
|---|---|
| `COUNT(*)` | number of rows |
| `COUNT(column)` | number of rows where the column **is not missing** |
| `COUNT(DISTINCT column)` | number of **different** values (missing ones not counted) |
| `SUM(column)`, `AVG(column)` | sum, mean |
| `MIN(column)`, `MAX(column)` | smallest, largest value |

Without `GROUP BY`, the aggregate covers **the whole table** and the query returns a single row. Here are the overall figures for the order lines:

```sql
SELECT COUNT(*) AS line_count,
       ROUND(SUM(amount), 2) AS revenue,
       ROUND(AVG(amount), 2) AS average_amount_per_line,
       COUNT(DISTINCT order_id) AS order_count,
       ROUND(SUM(amount) / COUNT(DISTINCT order_id), 2) AS average_order
FROM order_lines
```
<!--output-->
```text
 line_count    revenue  average_amount_per_line  order_count  average_order
      83905 3653157.28                    43.54        36395         100.38
```

Total revenue over the three years is **\$3,653,157.28**. Notice the difference between two averages that are often confused: the **average amount per line** (\$43.54) and the **average order value** (\$100.38), that is, the average amount **per order**. The average order value is computed by dividing the sum by the number of **distinct orders**; `AVG(amount)` averages **lines**. Both are correct, they answer different questions, and it is up to you to choose the one the owner is asking.

With `GROUP BY`, the table is first split into **groups** (one per value of the grouping column), then each aggregate is computed **group by group**. The result has one row per group. The catalog statistics by category:

```sql
SELECT category, COUNT(*) AS product_count,
       ROUND(AVG(selling_price), 2) AS average_price,
       MIN(selling_price) AS min_price, MAX(selling_price) AS max_price
FROM products
GROUP BY category
```
<!--output-->
```text
  category  product_count  average_price  min_price  max_price
      Bath             20          27.50        9.9       68.9
  Cookware             20          34.75        9.9       57.9
     Décor             20          38.05       11.9       96.9
    Garden             20          51.75        7.9      152.9
      Home             20          51.85       12.9      126.9
Stationery             20          11.35        2.9       21.9
```

Each category has 20 products; stationery has the lowest average price (\$11.35), home (\$51.85) and garden (\$51.75) the highest. We can group by **several** columns: one group per combination. Orders by year and by channel:

```sql
SELECT strftime('%Y', order_date) AS year, channel, COUNT(*) AS order_count
FROM orders
GROUP BY year, channel
ORDER BY year, channel
```
<!--output-->
```text
year channel  order_count
2023    Shop         5916
2023  Social         1230
2023 Website         4272
2024    Shop         5617
2024  Social         1301
2024 Website         5113
2025    Shop         5442
2025  Social         1426
2025 Website         6078
```

Two trends can be read at the same time: the **Website** grows every year (4,272, 5,113, then 6,078 orders) while the **Shop** declines (5,916, 5,617, then 5,442). This feeds a question the owner has long been asking: *is the website taking customers away from the shop?* The table proves nothing (are the website's customers the same people?), but it points the analysis in a direction, and that is what we expect from a first look.

> 💡 **The golden rule of `GROUP BY`.** In a `SELECT` that groups, each column is either **in the `GROUP BY`** or **inside an aggregate function**. There is no reasonable third option: if you displayed another column, the database would not know which row of the group to pick. (SQLite tolerates the lapse and picks an arbitrary row; most other databases refuse the query. Never rely on it.)

### 3.1.7 HAVING and the logical order of execution

`WHERE` filters **rows** before grouping. To filter on the **result of an aggregate** ("the customers who placed at least fifteen orders"), we need a condition **after** the grouping: that is the role of `HAVING`.

```sql
SELECT customer_id, COUNT(*) AS order_count
FROM orders
WHERE order_date >= '2025-01-01'
GROUP BY customer_id
HAVING COUNT(*) >= 15
ORDER BY order_count DESC, customer_id
LIMIT 5
```
<!--output-->
```text
 customer_id  order_count
        1360           25
        2987           23
        2997           21
        4782           20
          90           19
```

Customer number 1360 placed 25 orders in 2025, number 2987 placed 23. (Customer 3737 also has 19 orders, like customer 90: the second sort criterion, `customer_id`, decides which one is displayed.) The two conditions are not interchangeable: `WHERE order_date >= …` acts on each order **before** they are counted; `HAVING COUNT(*) >= 15` acts on the count **once the groups are formed**. To get this right, you need to know the order in which the engine **runs** a query, which is **not** the order in which we write it:

```python hide
F3.execution_order()
```
<!--output-->
```text
figure: ch03-execution-order.png
```

![The order in which a SQL query is written (top) is not the order in which it is run (bottom): the engine starts with FROM and the joins, filters, groups, filters the groups, and only then computes the columns of the SELECT, sorts and limits.](figures/ch03-execution-order.png)

This order explains many error messages and surprising behaviors:

- You cannot use the result of an aggregate in the `WHERE`, since the groups do not exist yet at step 2: that is the job of `HAVING`.
- The aliases defined in the `SELECT` (step 5) do not exist yet when the `WHERE` runs (step 2). Many databases therefore refuse `WHERE margin > 10` if `margin` is an alias; **SQLite accepts it out of tolerance**, PostgreSQL refuses it. To stay portable, we repeat the expression or go through an intermediate step (3.4).
- `ORDER BY`, on the other hand, runs after the `SELECT`: we can sort on an alias.

A last example combines an aggregate, a subquery and a percentage. The share of each channel in all the orders:

```sql
SELECT channel, COUNT(*) AS order_count,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders), 1) AS share_pct
FROM orders
GROUP BY channel
ORDER BY order_count DESC
```
<!--output-->
```text
channel  order_count  share_pct
   Shop        16975       46.6
Website        15463       42.5
 Social         3957       10.9
```

The physical shop takes 46.6% of the orders, the website 42.5%, social media 10.9%. The subquery `(SELECT COUNT(*) FROM orders)` returns a single number, used as the denominator; we will see these subqueries again in 3.5.

### 3.1.8 NULL: the missing value

In SQL, a cell can contain a **missing** value: `NULL`. It is neither zero nor an empty text: it means "we don't know" (a return date for an item that was never returned, an age not filled in). This idea has consequences, because **any operation with an unknown value gives an unknown result**. A few pure experiments:

```sql
SELECT NULL = NULL AS equal, NULL IS NULL AS is_null,
       1 + NULL AS sum_, COALESCE(NULL, 0) AS with_default
```
<!--output-->
```text
equal  is_null sum_  with_default
 None        1 None             0
```

(pandas, which displays the tables of this chapter, writes a `NULL` as `None` or `NaN`, depending on the column, and a true condition as `1`.) The result speaks for itself: `NULL = NULL` is **not true** (we cannot claim that two unknowns are equal: the result is itself unknown), so we must write `IS NULL`; `1 + NULL` gives `NULL`; and `COALESCE(x, y)` returns the first value that is not missing, which lets us **replace** an absence with a default value. SQL is said to have **three-valued logic**: true, false, unknown. A `WHERE` condition keeps only the rows that are **true**: rows whose condition is "unknown" are eliminated just like the false ones.

Aggregate functions **ignore** missing values, which causes silent errors if we are not careful. Take a small table with three rows, `1`, `NULL` and `3`:

```sql
WITH t(x) AS (VALUES (1), (NULL), (3))
SELECT COUNT(*) AS row_count, COUNT(x) AS value_count, SUM(x) AS sum_, AVG(x) AS mean
FROM t
```
<!--output-->
```text
 row_count  value_count  sum_  mean
         3            2     4   2.0
```

`COUNT(*)` counts the **3 rows**, `COUNT(x)` only the **2 values present**, and the mean is 2 (= 4/2), not 1.33 (= 4/3): an absence is not counted as a zero. (`WITH t(x) AS (VALUES …)` is a way to set up a mini-table without creating it; we cover it in 3.4.) Likewise, `WHERE x <> 1` **eliminates** the `NULL` row: it is neither equal to 1 nor different from 1, it is unknown.

That leaves the shop's case, where the absence of a promo code is an **empty text**. Let us compare three ways of counting:

```sql
SELECT COUNT(*) AS all_orders,
       COUNT(promo_code) AS not_null,
       COUNT(NULLIF(promo_code, '')) AS with_code
FROM orders
```
<!--output-->
```text
 all_orders  not_null  with_code
      36395     36395       5743
```

`COUNT(promo_code)` returns 36,395, that is, **all** the orders: no value is `NULL`, since the absence is coded as `''`. The function `NULLIF(x, '')` turns the empty text into `NULL`, and the count drops to **5,743 orders with a real promo code**. Remember this: **values that "look empty" (`NULL`, `''`, `0`, `'N/A'`) are not the same kind of absence**, and every database has its conventions. It is the analyst's job to discover them before computing.

### 3.1.9 Four classic traps

We have already come across several traps; here are four more that every analyst meets one day.

**1. Integer division.** In several databases (SQLite, PostgreSQL, SQL Server), dividing an integer by an integer returns an **integer**: `7 / 2` gives 3. To compute a share, we force a decimal division by multiplying by `100.0` or dividing by `2.0`. Here is the share of lines sold with a discount, computed naively and then correctly:

```sql
SELECT SUM(CASE WHEN discount_pct > 0 THEN 1 ELSE 0 END) / COUNT(*) AS naive_share,
       ROUND(100.0 * SUM(CASE WHEN discount_pct > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS share_pct
FROM order_lines
```
<!--output-->
```text
 naive_share  share_pct
           0       15.8
```

The naive version gives **0**; the right one, 15.8%. This trap is vicious because **no error is displayed**: we would read "0% discounts" without raising an eyebrow.

**2. The average of averages.** The average of two averages is the overall average only if the groups have **the same size**. Take two fictional channels: A, with 2 orders and an average order value of \$100, and B, with 8 orders and an average order value of \$50:

```sql
WITH channels(channel, order_count, average_order) AS (VALUES ('A', 2, 100.0), ('B', 8, 50.0))
SELECT ROUND(AVG(average_order), 1) AS average_of_averages,
       ROUND(SUM(order_count * average_order) / SUM(order_count), 1) AS weighted_average
FROM channels
```
<!--output-->
```text
 average_of_averages  weighted_average
                75.0              60.0
```

The naive average gives \$75, the right one (weighted by the number of orders) **\$60**. On the shop's three real channels the gap is tiny (we will see it in 3.4), because their order values are very similar; but the rule does not change: **always aggregate from the detail**, never from summaries.

**3. `BETWEEN` and times.** `BETWEEN '2025-11-01' AND '2025-11-30'` includes November 30 **if the column contains only dates**. If it also contains the time, `'2025-11-30 14:20'` is greater than `'2025-11-30'` and the last day disappears. Let us rebuild a timestamp by gluing the date and the time together:

```sql
SELECT COUNT(*) AS with_between_on_timestamp
FROM orders
WHERE order_date || ' ' || order_time BETWEEN '2025-11-01' AND '2025-11-30'
```
<!--output-->
```text
 with_between_on_timestamp
                      1461
```

We get **1,461** orders instead of the 1,509 of November seen above: **48 orders have disappeared**, all those of the 30th. The remedy is to set the **upper bound with a strict inequality**: `>= '2025-11-01' AND < '2025-12-01'`, which works whether there is a time or not.

**4. `NULL` in a comparison.** We saw it in 3.1.8: `WHERE channel <> 'Website'` does **not** include the rows where `channel` is `NULL`. When a column can be missing, **always ask yourself what happens to the missing row**.

> ✅ **Key takeaways.**
> - A table has a **grain**: always know what one row stands for.
> - `WHERE` filters **rows**, `HAVING` filters **groups**; the order of execution is `FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT`.
> - In a `SELECT` that groups, each column is in the `GROUP BY` or inside an aggregate.
> - `NULL` is not zero: `= NULL` does not work, aggregates ignore missing values, `COALESCE` and `NULLIF` are your tools.
> - Beware of integer divisions, averages of averages, date bounds, and `LIMIT` without `ORDER BY`.

> 📒 **Practice.** Workbook, chapter 3: application 3.1 (getting to know the database), application 3.2 (sales by channel and by year), exercises 3.1 to 3.4.
