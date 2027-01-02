# Chapter 3: SQL

> "One well-asked question to a database is worth more than ten tables copied by hand."


The owner of the shop stops you in the hallway: "I'm preparing my review of the year. **Who are our ten best customers of 2025, and how much of our revenue do they bring in?**" The question fits in one sentence. The answer, however, is hidden in two tables of tens of thousands of rows: the list of orders, and the details of each one. You could open a workbook, copy, sort and add things up by hand; it would take you the whole morning, and tomorrow nobody would know how you got your number.

This chapter teaches you to put the question **to the database itself**, in the language made for it: **SQL** (*Structured Query Language*, pronounced "ess-cue-ell" or "sequel"). By the end of the chapter, you will answer the owner's question with a query of a few lines, **you will check the answer with another tool**, and you will be able to run it again next year by changing one date.

## Why an analyst needs SQL

Much of a company's data does not live in files but in **relational databases**: the cash register, the website, accounting and logistics write to them all day long. To read them, we do not copy the tables into a spreadsheet: we **query** the database. Three reasons make this skill central for an analyst.

- **Scale.** A spreadsheet starts to crawl at a few hundred thousand rows; a database answers questions about millions of rows in moments, because it can **filter, join and aggregate close to the data**, without moving them.
- **A single source.** When everyone queries the same database, everyone is talking about the same revenue. A copied workbook quickly becomes one more number.
- **Reproducibility.** A query is a text: you can reread it, have it reviewed, run it again next month, put it under version control. A click in a spreadsheet leaves no trace.

> 💡 **Intuition.** A SQL query does not say **how** to compute (which loops, in what order), but **what you want**: which columns, from which tables, under which conditions, grouped how. The database engine chooses the method. We call this a **declarative** language. It is what makes SQL both short and demanding: you must be able to **describe the result you expect precisely**, including what one row of the final table stands for: "an order", "a customer" or "a month".

## The path through this chapter

The core path follows the four ideas that make up 90% of an analyst's daily work.

- **3.1 SELECT, filtering, sorting, aggregation**: read a table, keep the rows that matter, sort them, group them and summarize them; understand the order in which the engine runs a query, and the missing value (`NULL`).
- **3.2 Joins**: put tables back together (customers, orders, products), keep or drop the rows without a match, and avoid the most expensive trap of the trade: **the silent multiplication of rows**.
- **3.3 Window functions**: compute a ranking, a running total, a moving average or a month-over-month change **without losing the detail** of the rows.
- **3.4 CTEs and structuring complex queries**: cut a long query into named steps, build it methodically, and **check** it with a second tool.

Two optional sections extend this path: **➕ 3.5 Advanced SQL** (subqueries, indexes, views, transactions, triggers, security) and **➕ 3.6 Differences between PostgreSQL, MySQL, SQL Server and Oracle** (the dialects you will meet at work).

## The data of the chapter

> 📦 **The `shop.db` database.** The whole chapter works on a small **SQLite** database (a single file, no server to install) that describes **three years of the shop's activity** (2023 to 2025): the customers, the products, the orders and their lines, the returns, and a daily activity table. **The data are simulated**, with fixed seeds: no real customer, no real product. Section 3.1.1 draws the schema.

The queries in this chapter are **really run**: the tables you will see under each block are the results produced by SQLite (version 3.46) when the book was built, not imagined ones. Two things to keep in mind as you read:

- the chapter works on a **throwaway copy** of the database, which lets us create indexes or views without damaging anything;
- SQL is a standardized language, but **every product has its own dialect**. What you will read here is everyday SQL, most of which works as is on most databases; what is specific to SQLite is pointed out, and section 3.6 lists the differences.

> 🧭 **In practice: read results with an analyst's eye.** After each query, always ask yourself three questions: *how many rows was I expecting? what does one row of the result mean? is this number plausible?* The chapter trains you to do so by systematically comparing the results with known orders of magnitude (36,395 orders, annual revenue of around one million dollars...) and, where possible, with a second tool.

The guided applications and the exercises of this chapter are in the workbook: you will find there a ready-to-use database and some thirty queries to write, with solutions.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 and exercises 3.1 to 3.14 (each one points to the section of the book that it puts into practice).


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

```sql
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

```text
 pairs_over_three_years
                    321
```

There are **321 pairs** of this kind: to be studied before concluding that they are errors, because a customer may well place two orders in a day.

### 3.2.6 The trap of row multiplication

This is **the** source of wrong numbers in the trade. Recall the rule: a "one-to-many" join **copies** each row of the "one" side as many times as it has matches on the "many" side (this is also called *fan-out*). The columns of the "one" side end up **multiplied**, and any sum over those columns is wrong.

A concrete example with the advertising budget. The `daily_activity` table contains the advertising spend of each **day**; the `orders` table contains several orders per day. If we join the two on the date, a day's spend is copied **once per order** of that day:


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


## 3.4 CTEs and structuring complex queries

A real analysis query almost never fits in a single `SELECT`: we must first compute each customer's revenue, then rank the customers, then compare the top ten with the total. These steps can be stacked as nested subqueries, but the result reads like a Russian doll, from the inside out. **Common Table Expressions** (**CTEs**) offer a far more readable alternative: we **name** each step, and chain them from top to bottom like a recipe. This is also the section where we finally answer the owner's question.

### 3.4.1 Naming your steps with WITH

A CTE is declared with `WITH name AS (query)`, **before** the main query. It then behaves like a temporary table that we can query as many times as we like, **only for the duration of the query** (nothing is stored). Several can be declared, separated by commas; each one can use those that come before it.


![The query that answers the owner, seen as a chain of steps: the source tables, each customer's revenue in 2025, the top ten, then the final calculation of their share of the total.](figures/ch03-cte.png)

Here is the query that answers the question asked in the introduction: *who are our ten best customers of 2025, and how much of our revenue do they bring in?* It follows the figure exactly: a CTE `customer_revenue` (one row per customer, with their 2025 revenue), a CTE `top10` (the first ten), then the final calculation.

```sql
WITH customer_revenue AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01'
  GROUP BY o.customer_id),
top10 AS (SELECT customer_id, revenue FROM customer_revenue ORDER BY revenue DESC LIMIT 10)
SELECT (SELECT COUNT(*) FROM customer_revenue) AS customer_count,
       ROUND((SELECT SUM(revenue) FROM top10), 0) AS top10_revenue,
       ROUND((SELECT SUM(revenue) FROM customer_revenue), 0) AS total_revenue,
       ROUND(100.0 * (SELECT SUM(revenue) FROM top10) / (SELECT SUM(revenue) FROM customer_revenue), 2) AS share_pct
```
<!--output-->
```text
 customer_count  top10_revenue  total_revenue  share_pct
           3875        24886.0      1324764.0       1.88
```

**The answer:** among **3,875 active customers** in 2025, the top ten spent **\$24,886** out of total revenue of **\$1,324,764**, or **1.88%**. So the shop's ten best customers do not even account for 2% of its business. This is useful information for the owner: the shop **does not depend on a few big customers** (losing ten of them would be painless), but on a broad customer base. This result is consistent with what we saw in 3.3.6: ten customers are 0.26% of the customer base, far from the first decile, which accounts for 32.9%. Let us now look at the ten customers themselves, reusing the same CTE:

```sql
WITH customer_revenue AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01'
  GROUP BY o.customer_id)
SELECT customer_id, ROUND(revenue, 2) AS revenue_2025,
       ROUND(100.0 * revenue / (SELECT SUM(revenue) FROM customer_revenue), 2) AS share_pct
FROM customer_revenue
ORDER BY revenue DESC
LIMIT 10
```
<!--output-->
```text
 customer_id  revenue_2025  share_pct
        1360       3382.33       0.26
        2987       2898.79       0.22
        1395       2675.71       0.20
        3126       2531.71       0.19
        3802       2402.11       0.18
        3737       2332.84       0.18
          68       2230.69       0.17
        4409       2226.18       0.17
        2953       2140.43       0.16
        5095       2065.63       0.16
```

The best customer (number 1360) spent \$3,382 in 2025, or 0.26% of revenue; the tenth, \$2,066. The gap between the first and the tenth is modest: there is **no "super-customer"** in this customer base. Note a property of the CTE: in the first query, `customer_revenue` is used **four times** (in `top10`, then in three subqueries of the final `SELECT`), yet we wrote it only once. With nested subqueries, we would have had to copy the same text again and again (five times here, since `top10` itself is used twice).

> 💡 **Intuition.** In principle, a CTE is neither faster nor slower than a subquery: it is **the same query, better written**. Its role is to make the reading linear, step after step, and to **give a name to each idea** (`customer_revenue`, `top10`). A query you understand is a query you can check.

### 3.4.2 Checking with another tool

A number is truly settled only when **a second, independent tool confirms it**. Let us recompute the answer with pandas, Python's analysis library (which you will discover in chapter 4): we load the two raw tables, join them, add up by customer, and compare.

```python
ord_ = pd.read_sql_query("SELECT order_id, customer_id FROM orders WHERE order_date >= '2025-01-01'", con)
lin = pd.read_sql_query("SELECT order_id, amount FROM order_lines", con)
rev = ord_.merge(lin, on="order_id").groupby("customer_id")["amount"].sum().sort_values(ascending=False)
print(len(rev), round(rev.head(10).sum()), round(rev.sum()), round(100 * rev.head(10).sum() / rev.sum(), 2))
```
<!--output-->
```text
3875 24886 1324764 1.88
```

pandas returns **3,875 customers, \$24,886, \$1,324,764 and 1.88%**: exactly the same numbers. So the result comes from two independent implementations (a SQL engine, a Python library), and the join neither lost nor duplicated any rows. In chapter 2, you obtained the same revenue with a pivot table; the idea is the same: **an important number is computed at least twice, by two routes**.

### 3.4.3 Chaining several steps: the return rate

Let us take a richer question: *are returns expensive, and where do they come from?* The return rate (the number of lines returned divided by the number of lines sold) and the amount refunded are computed by channel. This takes three steps: isolate the lines sold in 2025, summarize the returns **per line**, then put the two together with a left join (a line sold does not necessarily have a return).

```sql
WITH lines25 AS (
  SELECT l.line_id, o.channel, l.amount
  FROM order_lines l JOIN orders o USING (order_id)
  WHERE o.order_date >= '2025-01-01'),
returned AS (
  SELECT line_id, SUM(refund_amount) AS refunded FROM returns GROUP BY line_id)
SELECT l.channel, COUNT(*) AS line_count, COUNT(r.line_id) AS return_count,
       ROUND(100.0 * COUNT(r.line_id) / COUNT(*), 1) AS return_rate_pct,
       ROUND(COALESCE(SUM(r.refunded), 0), 0) AS refunded
FROM lines25 l LEFT JOIN returned r ON r.line_id = l.line_id
GROUP BY l.channel
ORDER BY return_rate_pct DESC
```
<!--output-->
```text
channel  line_count  return_count  return_rate_pct  refunded
Website       13928          1229              8.8   56583.0
 Social        3288           228              6.9    9429.0
   Shop       12611           419              3.3   18456.0
```

Returns are concentrated on the **website**: 8.8% of its lines are returned, against 6.9% for social media and only **3.3% in the shop**, and the website refunds nearly **\$56,600** against \$18,500 in the shop. Several design choices deserve attention, because they illustrate ideas from the chapter:

- The CTE `returned` **aggregates before joining**: we bring the returns table to the grain "one row per line sold" (`GROUP BY line_id`). Otherwise, if a line had been returned in two parts, the join would have duplicated the line sold, and the amounts with it (the trap of section 3.2.6).
- The join is a **left** join: without it, the lines without a return would disappear and the rate would be 100%.
- `COUNT(r.line_id)` counts the **real** returns (missing values do not count), whereas `COUNT(*)` counts all the lines sold: the ratio of the two is the return rate.
- `COALESCE(SUM(r.refunded), 0)` replaces with zero the sum of a group with no return at all.

This table starts a real management discussion: the website sells more, but **its return rate is nearly three times that of the shop**. Should the product pages, the dimensions given, the delivery times be reviewed? The reasons for returns (the `returns` table) will let us go further; they are the subject of an application in the workbook.

### 3.4.4 A method for building a complex query

Faced with a complicated question, the temptation is to write a fifty-line query in one go, then to look for why it does not work. A simple method avoids most errors. It has six steps, applied **in order**.

1. **Rephrase the question** in one precise sentence, with the period and the measure ("revenue with tax, net of discounts, 2025").
2. **Set the grain of the result**: what will one row of the final table stand for? A customer? A month? A channel × category pair? This is the most important decision: it determines the `GROUP BY`.
3. **Find the source tables** and the column that carries the measure (the amount is in `order_lines`, the date in `orders`, the category in `products`).
4. **Write the joins one by one**, checking the number of rows each time (the three-count test of section 3.2.6).
5. **Add the filters, then the aggregates**, naming them in CTEs if there are many.
6. **Check**: a known total, an order of magnitude, a second tool. If the result is too good or too bad, doubt it first.

Let us apply it to a question whose answer may seem obvious: *what is the average order value, channel by channel, and what is the average of these three averages?* We saw in 3.1.9, on a made-up example, that the average of averages differs from the true average when the groups are not the same size. Let us see what reality gives:

```sql
WITH per_order AS (
  SELECT o.order_id, o.channel, SUM(l.amount) AS order_value
  FROM orders o JOIN order_lines l USING (order_id)
  GROUP BY o.order_id, o.channel),
per_channel AS (
  SELECT channel, COUNT(*) AS n, AVG(order_value) AS average_order FROM per_order GROUP BY channel)
SELECT ROUND((SELECT AVG(order_value) FROM per_order), 2) AS overall_average_order,
       ROUND(AVG(average_order), 2) AS average_of_averages
FROM per_channel
```
<!--output-->
```text
 overall_average_order  average_of_averages
                100.38               100.39
```

The **overall average order value** is \$100.38; the **average of the three channel averages** is \$100.39. The gap is tiny because the three channels have almost identical order values (around \$100); it would be considerable if a small group had a very different one. The rule does not change for all that: **always aggregate from the detail**, never from summaries. Notice also the grain of `per_order`: **one row per order**, which makes the average order value a true average **per order** and not per line (the confusion of 3.1.6).

### 3.4.5 Recursive CTEs: building a calendar

A CTE can **call itself**: we declare it with `WITH RECURSIVE`, give a starting row, then a rule that produces the next row from the previous one, until a stopping condition. The most common use for an analyst is to **build a calendar**, that is, a list of all the days of a period, including those when nothing happened:

```sql
WITH RECURSIVE days(d) AS (
  SELECT '2025-01-01'
  UNION ALL
  SELECT date(d, '+1 day') FROM days WHERE d < '2025-01-10'),
social AS (
  SELECT order_date AS d, COUNT(*) AS n FROM orders WHERE channel = 'Social' GROUP BY order_date)
SELECT days.d, COALESCE(social.n, 0) AS social_orders
FROM days LEFT JOIN social ON social.d = days.d
ORDER BY days.d
```
<!--output-->
```text
         d  social_orders
2025-01-01              3
2025-01-02              1
2025-01-03              3
2025-01-04              8
2025-01-05              3
2025-01-06              3
2025-01-07              1
2025-01-08              3
2025-01-09              4
2025-01-10              5
```

The first row of `days` is January 1; at each round, the recursive part adds the next day, as long as the date is earlier than January 10. By joining this calendar **on the left** with the social media orders, we get one row per day, and a day without orders would show up with a 0 (there is none in these ten days). Extended to the whole year, the same calendar reveals:

```sql
WITH RECURSIVE days(d) AS (
  SELECT '2025-01-01' UNION ALL SELECT date(d, '+1 day') FROM days WHERE d < '2025-12-31'),
social AS (SELECT order_date AS d, COUNT(*) AS n FROM orders WHERE channel = 'Social' GROUP BY order_date)
SELECT COUNT(*) AS total_days, SUM(social.n IS NULL) AS days_without_order
FROM days LEFT JOIN social ON social.d = days.d
```
<!--output-->
```text
 total_days  days_without_order
        365                  13
```

**13 days out of 365** had no social media order at all in 2025. (`SUM(condition)` counts the rows where the condition is true, in SQLite and in MySQL; elsewhere, write `SUM(CASE WHEN … THEN 1 ELSE 0 END)`.) Without a calendar, these days would simply not exist in the result of a `GROUP BY`: a daily average computed only over the days "present" would be **too high**. This is one of the most frequent errors in time series analysis: the zeros that are missing.

Recursive CTEs are also used to walk through **hierarchies** (an organization chart where each row names its manager, categories with several levels). The starting row is the **root** (the person without a manager); at each round, the recursive part adds the people whose manager has just been found, incrementing a level counter. The workbook has you write it on a team of six people (exercise 3.12). A recursion stops when the recursive part no longer produces a new row; **if you forget the stopping condition, the query may run forever**, which makes the recursive CTE one of the rare places where SQL can "freeze" your session. Some systems set a limit: by default, SQL Server stops with an error after 100 rounds and MySQL after 1,000, so a 365-day calendar requires raising the limit in SQL Server (`OPTION (MAXRECURSION 366)`).

### 3.4.6 Writing queries that people can reread

A query is read far more often than it is written: by you in six months, by a colleague, by the person who will take over the analysis. A few habits make queries easy to reread:

- **One clause per line**, keywords in capitals, indentation that shows the structure; **meaningful** aliases (`customer_revenue`, not `t1`).
- **Comments** that say **why** (`-- internal returns are excluded`), not what the code does. In SQL, a line comment starts with `--`.
- **Test each CTE separately**: select it alone, check its number of rows and a total, then move on to the next.
- **Name the columns** of the result (`AS revenue_2025`) and round **at the end**, not in the intermediate steps.
- **Keep queries under version control** (Git) next to the results: this is what makes the analysis reproducible.
- **Avoid `SELECT *`** and "magic" numbers (a sales tax rate, a date) repeated in the query: put them in a `parameters` CTE or in a comment.

> ⚠️ **Pitfall: a CTE is not always a cache.** Depending on the database, a CTE referenced several times may be **recomputed** at each reference (SQL Server does this) or computed once and kept for the duration of the query (recent versions of SQLite and PostgreSQL do, as with `customer_revenue` in the first query of this section). If a step is expensive and used several times, you can store it in a temporary table. For the analyst, the practical rule is to **measure** before worrying: on the shop's volumes, none of this is visible; on hundreds of millions of rows, it shows at once (section 3.5 gives the tools).

> ✅ **Key takeaways.**
> - A **CTE** (`WITH name AS (…)`) gives a step a name; we chain the steps from top to bottom, each one able to use the previous ones.
> - For a complex query: **question → grain of the result → source tables → joins one by one → filters and aggregates → check**.
> - **An important number is checked with a second tool**: here, SQL and pandas both give \$24,886 for the ten best customers, or 1.88% of \$1,324,764.
> - A **recursive CTE** builds a calendar (so as not to forget the empty days) or walks through a hierarchy.
> - Always aggregate **from the detail**; comment, name, test step by step.

> 📒 **Practice.** Workbook, chapter 3: application 3.5 (returns), application 3.7 (loyalty and cohorts), exercise 3.12 (an organization chart with a recursive CTE).


## 3.5 ➕ Going further: advanced SQL

> 🧭 **Supplementary section.** It extends the core path with the notions you meet as soon as you work on a real company database: subqueries, indexes and optimization, views, transactions, triggers and security. Nothing here is needed for the rest of the volume.

### 3.5.1 Subqueries: a query inside a query

A **subquery** is a `SELECT` placed in parentheses inside another one. We have already come across some (the denominator of a percentage in 3.1.7). They have three main uses, depending on what the subquery returns.

**A single value** (a *scalar* subquery), used like a constant in a comparison or a calculation. Which products are more expensive than the catalog's average price?

```sql
SELECT COUNT(*) AS products_above_average,
       (SELECT ROUND(AVG(selling_price), 2) FROM products) AS average_price
FROM products
WHERE selling_price > (SELECT AVG(selling_price) FROM products)
```
<!--output-->
```text
 products_above_average  average_price
                     47          35.88
```

The subquery `(SELECT AVG(selling_price) FROM products)` is evaluated once and replaced with its result: **47 products out of 120** exceed the average price of \$35.88. We could not write `WHERE selling_price > AVG(selling_price)`: an aggregate is not allowed in the `WHERE` (the order of execution of section 3.1.7).

**A list of values** (a list subquery), with `IN`. How many products have led to at least one refund of more than \$100?

```sql
SELECT COUNT(*) AS products_concerned
FROM products
WHERE product_id IN (SELECT l.product_id
                     FROM order_lines l JOIN returns r USING (line_id)
                     WHERE r.refund_amount > 100)
```
<!--output-->
```text
 products_concerned
                 55
```

The subquery returns the list of identifiers of the products concerned, and the outer query keeps only those products: **55 products** (nearly half the catalog) have already had a refund of more than \$100, which is an invitation to look closely at the expensive items.

**A correlated subquery** is a subquery that **depends on the current row** of the outer query: it is "re-evaluated" for each row. It is used for comparisons with the row's group. Which product is the most expensive in each category?

```sql
SELECT p.category, p.product_name, p.selling_price
FROM products p
WHERE p.selling_price = (SELECT MAX(q.selling_price) FROM products q WHERE q.category = p.category)
ORDER BY p.category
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
```

For each product `p`, the subquery looks for the highest price among the products `q` **of the same category** (`q.category = p.category`), and the condition keeps only the products that reach this maximum. The result has six rows, one per category, from the deck chair at \$152.90 for garden to the pencil case at \$21.90 for stationery. This way of writing is correct, but a **ranking with a window function** (section 3.3.3) does the same thing more readably and, on large volumes, often much faster: correlated subqueries are **candidates for rewriting**.

Finally, `EXISTS (subquery)` does not ask **what**, only **whether** there is at least one row. It is the preferred form for presence tests: it stops at the first match found. How many customers have already returned something?

```sql
SELECT COUNT(*) AS customers_with_return
FROM customers c
WHERE EXISTS (SELECT 1
              FROM orders o
              JOIN order_lines l USING (order_id)
              JOIN returns r USING (line_id)
              WHERE o.customer_id = c.customer_id)
```
<!--output-->
```text
 customers_with_return
                  2443
```

**2,443 customers** (out of 6,000) have already sent an item back: about two in five, and even one in two among the 4,806 who have ordered at least once. This proportion will weigh on the returns policy. The `SELECT 1` of the subquery has no importance: only the existence of a row matters. `NOT EXISTS` is its opposite, and it is an anti-join (section 3.2.3).

> ⚠️ **Pitfall: `NOT IN` and missing values.** As soon as the list contains a missing value (`NULL`), `x NOT IN (list)` is never true (its result is false or **unknown**), and the query therefore returns **no rows**. The same query written with `NOT EXISTS` does not have this flaw. When in doubt, prefer `NOT EXISTS`.

### 3.5.2 Indexes and execution plans

When we ask the database for a customer's orders, it can read the table **row by row** to the end (a **full scan**), or consult an **index**, like a reader who looks up a word in the index of a book instead of rereading the whole thing. An index is a sorted structure, maintained by the database, that lets it **find rows without reading everything**. In return, it takes up space and slows writing down a little, since it has to be kept up to date.

The database offers to **explain** the plan it has chosen: `EXPLAIN QUERY PLAN` in SQLite, `EXPLAIN` in PostgreSQL and MySQL. The word `SCAN` signals a full read, `SEARCH` a lookup through an index. Let us write a small function that returns a query's plan, and examine four queries:

```python
def plan(query):
    return [row[3] for row in con.execute("EXPLAIN QUERY PLAN " + query)]

print(plan("SELECT COUNT(*) FROM orders WHERE channel = 'Website'"))
print(plan("SELECT COUNT(*) FROM orders WHERE customer_id = 2"))
print(plan("SELECT COUNT(*) FROM orders WHERE strftime('%Y', order_date) = '2025'"))
print(plan("SELECT COUNT(*) FROM orders WHERE order_date >= '2025-01-01' AND order_date < '2026-01-01'"))
```
<!--output-->
```text
['SCAN orders']
['SEARCH orders USING COVERING INDEX idx_ord_customer (customer_id=?)']
['SCAN orders USING COVERING INDEX idx_ord_date']
['SEARCH orders USING COVERING INDEX idx_ord_date (order_date>? AND order_date<?)']
```

The four plans are instructive. There is no index on `channel`: the first query does a **full scan** of `orders`. The second uses the index on `customer_id` (`SEARCH … INDEX`; the word `COVERING` means that the index alone is enough, without reading the table). The third and the fourth are about the date, which is indexed, **but not in the same way**: when we apply a **function** to the column (`strftime('%Y', order_date)`), the database can no longer make use of the order of the index and has to **go through all of it** (`SCAN`); when we express the same condition as an **interval** (`>= … AND < …`), it does a direct **lookup** (`SEARCH`). Both versions give the same result, but **not with the same effort**. Let us now create an index on `channel` to see the plan change:

```python
con.execute("CREATE INDEX idx_ord_channel ON orders(channel)")
print(plan("SELECT COUNT(*) FROM orders WHERE channel = 'Website'"))
```
<!--output-->
```text
['SEARCH orders USING COVERING INDEX idx_ord_channel (channel=?)']
```

The plan goes from `SCAN` to `SEARCH`, through the new index `idx_ord_channel`. Yet an index is **not always useful**: here, the column contains only three values, and an index really helps only if the condition **isolates few rows** (we say that it is *selective*). Looking for the orders of a single customer out of 6,000 (selective) benefits greatly from it; looking for "all the website orders" (42% of the table), much less.

### 3.5.3 A few optimization rules

On the shop's volumes, all the queries in this chapter answer almost instantly. On millions of rows, a few rules make the difference:

- **Filter early**: put the `WHERE` conditions as close to the tables as possible, to reduce the number of rows before the joins and the aggregates.
- **Select only the useful columns**: avoid `SELECT *`, which carries useless columns around and rules out some fast index access.
- **Do not apply a function to an indexed column** in a `WHERE` (the plan of 3.5.2): express the condition on the raw column.
- **Aggregate before joining** when you can: it is faster **and** it avoids the multiplication of rows (section 3.2.6).
- **Avoid `LIKE '%word'`** (a wildcard at the start): an ordinary index cannot look up "ends with". `LIKE 'word%'`, on the other hand, can use one, depending on the database and its settings (by default, SQLite does not: see application 3.9 in the workbook).
- **Read the plan** before blaming the database: a `SCAN` on a large table in a slow query often points to the missing index.

> 🧭 **In practice.** An analyst does not, as a rule, create the indexes of a production database: that is the role of the team that runs it. But knowing how to **read a plan** lets you make a precise request ("query X reads the whole `orders` table; an index on `channel, order_date` would speed it up"), which database administrators appreciate.

### 3.5.4 Views: giving a query a name

A **view** is a query saved under a name: it behaves like a table, but holds no data of its own; it is recomputed each time it is used. Views are used to **share** a piece of logic ("this is what revenue means") so that all reports compute the same thing, and to **simplify** queries. Let us create a view that puts together the lines, their orders and their products, that is, the join we wrote in 3.2.2:

```sql
CREATE VIEW v_sales AS
SELECT l.line_id, o.order_id, o.order_date, o.channel, o.customer_id,
       p.category, p.product_name, l.quantity, l.amount
FROM order_lines l
JOIN orders o ON o.order_id = l.order_id
JOIN products p ON p.product_id = l.product_id
```

It can then be queried like any table, without rewriting the joins:

```sql
SELECT channel, ROUND(SUM(amount), 0) AS revenue_2025, COUNT(DISTINCT customer_id) AS customers
FROM v_sales
WHERE order_date >= '2025-01-01'
GROUP BY channel
ORDER BY revenue_2025 DESC
```
<!--output-->
```text
channel  revenue_2025  customers
Website      617715.0       2844
   Shop      560974.0       2731
 Social      146074.0       1139
```

The **website** brings in \$617,715 of revenue in 2025, ahead of the **shop** (\$560,974) and **social media** (\$146,074); the three amounts add up to \$1,324,763, that is, the \$1,324,764 of section 3.3 up to rounding. The numbers of customers (2,844, 2,731 and 1,139) **cannot be added up**: the same customer can buy through several channels, and `COUNT(DISTINCT customer_id)` counts each one only once **per channel**. The benefit of the view is **organizational**: if we decide tomorrow to exclude test orders, we correct **the view**, and all the reports are corrected at once. In some databases (PostgreSQL, Oracle), a **materialized view** stores the result and refreshes it on demand: we gain speed, we lose freshness.

> ⚠️ **Pitfall: a view freezes a grain.** `v_sales` has the grain "one order line": counting orders from it requires `COUNT(DISTINCT order_id)`, just as the example counts customers with `COUNT(DISTINCT customer_id)`. Document the grain of each view in a comment.

### 3.5.5 Transactions: all or nothing

A **transaction** groups several operations into an indivisible block: either **all** of them succeed (`COMMIT`), or **none** is applied (`ROLLBACK`). This is the guarantee that prevents, for example, reducing the stock without recording the corresponding order if the machine stops between the two. The properties of a transaction are summed up by the acronym **ACID**: atomicity (all or nothing), consistency (the rules of the database are respected), isolation (two simultaneous transactions do not see each other half done), durability (what has been committed survives a failure). A demonstration on a small stock table:

```python
con.execute("CREATE TABLE demo_stock (product_id INTEGER PRIMARY KEY, quantity INTEGER)")
con.execute("INSERT INTO demo_stock VALUES (1, 10), (2, 5)")
con.commit()
con.execute("UPDATE demo_stock SET quantity = quantity - 3 WHERE product_id = 1")
print("during the transaction:", con.execute("SELECT quantity FROM demo_stock WHERE product_id = 1").fetchone()[0])
con.rollback()
print("after the rollback    :", con.execute("SELECT quantity FROM demo_stock WHERE product_id = 1").fetchone()[0])
```
<!--output-->
```text
during the transaction: 7
after the rollback    : 10
```

During the transaction, the quantity is 7; after the `ROLLBACK`, it is back to 10: the operation never took place. An analyst, who mostly **reads**, rarely meets transactions, but should know that they exist: a number read **in the middle** of a data load can be inconsistent if the database does not isolate reads properly, hence the value of reading the data **after** the nightly jobs have finished.

### 3.5.6 Triggers and stored procedures

A **trigger** is a piece of SQL that the database runs **automatically** when an event occurs (insert, update, delete). It is used to keep an **audit log**: who changed which price, and when. A minimal example: each time a price is changed, a row is added to a log.

```python
con.executescript("""
CREATE TABLE demo_prices (product_id INTEGER PRIMARY KEY, price REAL);
CREATE TABLE demo_log (product_id INTEGER, old_price REAL, new_price REAL);
CREATE TRIGGER trg_price AFTER UPDATE OF price ON demo_prices
BEGIN INSERT INTO demo_log VALUES (OLD.product_id, OLD.price, NEW.price); END;
INSERT INTO demo_prices VALUES (1, 20.0);
UPDATE demo_prices SET price = 22.0 WHERE product_id = 1;""")
print(con.execute("SELECT * FROM demo_log").fetchall())
```
<!--output-->
```text
[(1, 20.0, 22.0)]
```

The log contains one row: product 1, the old price 20, the new one 22. `OLD` and `NEW` refer to the values before and after the change. Triggers have a cost: they make the behavior of the database **less visible** (a change sets off effects that cannot be seen in the query), and they are best kept for auditing and integrity rules.

A **stored procedure** is a program saved **inside** the database, called by its name with parameters. SQLite has none; PostgreSQL, SQL Server, MySQL and Oracle do, each with its own language. Here, as an illustration, is the form of a PostgreSQL function that returns the revenue of a year:

```sql
-- PostgreSQL: not run (SQLite has no stored procedures)
CREATE FUNCTION revenue_for(target_year integer) RETURNS numeric AS $$
  SELECT SUM(l.amount)
  FROM order_lines l JOIN orders o USING (order_id)
  WHERE EXTRACT(YEAR FROM o.order_date) = target_year;
$$ LANGUAGE sql;
-- call: SELECT revenue_for(2025);
```

For an analyst, the benefit is to **reuse** approved logic without copying it; the drawback is that it lives in the database and not in your code repository: make sure it is **documented and versioned**.

### 3.5.7 Security: SQL injection

When an application or a script builds a query **by pasting in text typed by a user**, someone with bad intentions can slip SQL into it. This is **SQL injection**, one of the most widespread and most costly vulnerabilities. Suppose that a form asks "which channel?" and that the script pastes the answer into the query:

```python
user_input = "Website' OR '1'='1"
dangerous = f"SELECT COUNT(*) FROM orders WHERE channel = '{user_input}'"
careful = "SELECT COUNT(*) FROM orders WHERE channel = ?"
print("pasted into the text:", con.execute(dangerous).fetchone()[0])
print("as a parameter      :", con.execute(careful, (user_input,)).fetchone()[0])
```
<!--output-->
```text
pasted into the text: 36395
as a parameter      : 0
```

The booby-trapped input turns the condition into `channel = 'Website' OR '1'='1'`, which is **always true**: the query counts **all** the orders (36,395), although the channel requested does not exist. With a **parameter** (`?`), the database treats the input as a **value** and not as SQL, and finds 0 orders, which is the right answer. The rule is absolute: **never build a query by concatenating external data**; use parameterized queries. In the same spirit, analysts are given a **read-only** account limited to the tables they need (the principle of least privilege): a typo must not be able to erase a table.


> ✅ **Key takeaways.**
> - A **subquery** returns a value, a list, or is used to test existence (`EXISTS`); correlated subqueries can often be rewritten with a window function. Prefer `NOT EXISTS` to `NOT IN`.
> - An **index** speeds up **selective** lookups; a function applied to an indexed column keeps it from being used. `EXPLAIN` shows the plan: `SCAN` (read everything) or `SEARCH` (through an index).
> - A **view** names a query so that everyone computes the same thing; a **transaction** is an all-or-nothing block; a **trigger** reacts automatically to an event.
> - **Never paste** user input into a query: use **parameters**.

> 📒 **Practice.** Workbook, chapter 3: application 3.9 (indexes and execution plans), exercise 3.14.


## 3.6 ➕ Going further: PostgreSQL, MySQL, SQL Server, Oracle

> 🧭 **Supplementary section.** The SQL you have learned is a **standardized** language, but every vendor has added its own habits. An analyst often changes company, project or data warehouse: this section gives you a map of the main differences, so that you know what to check before copying a query from one system to another.
>
> **Honesty.** Only SQLite (and DuckDB, an engine close to PostgreSQL) is installed on the machine that produced this book. **The PostgreSQL, MySQL, SQL Server and Oracle examples are therefore not run**, and flagged as such. We compared them with the vendors' documentation in January 2027; the details vary with the version, so **always check the documentation of your product.**

### 3.6.1 One standard, several dialects

The SQL language has been standardized since 1986 (by ANSI, then by ISO in 1987), and the standard has grown in stages (explicit joins, recursive queries, window functions, temporal types...). In practice, each system follows the standard **in its own way**: it never implements all of it, and it adds its own functions. What you have learned in this chapter (`SELECT … FROM … WHERE … GROUP BY`, joins, `CASE`, `COALESCE`, window functions, CTEs) works, **apart from a few details**, in all four systems; what differs is mostly everything that touches **dates**, **text**, **limiting rows** and **types**.

| System | Where you meet it | Features to know |
|----------|----------------|------------------------------|
| **PostgreSQL** | free database, very widely used for analysis and warehouses | close to the standard; rich types (dates, arrays, JSON); `ILIKE`; `DISTINCT ON`; `GENERATE_SERIES` |
| **MySQL** (and MariaDB) | websites, applications | window functions and CTEs only since version 8 (10.2 for MariaDB); no `FULL JOIN`; historically permissive behavior |
| **SQL Server** | companies using the Microsoft ecosystem | **T-SQL** dialect: `TOP n`, square brackets around names, `+` to concatenate, `GETDATE()`, `DATEADD` |
| **Oracle** | large companies, banks, insurers | `FETCH FIRST`, dummy table `DUAL` (optional since 23ai, now called 26ai), `NVL`, `SYSDATE`; an empty string is treated as `NULL` |
| **SQLite** | embedded applications, working files (this chapter) | flexible typing; no stored procedures; only one write at a time |

### 3.6.2 The correspondence table

Here are the differences an analyst meets most often, one row per need. Outside the SQLite column, they come from the **documentation**, not from a run: test them on your version.

| Need | SQLite | PostgreSQL | MySQL | SQL Server | Oracle |
|------------|----------------|----------------------|-----------------|------------------|----------------|
| Limit to n rows | `LIMIT n` | `LIMIT n` | `LIMIT n` | `SELECT TOP n …` | `FETCH FIRST n ROWS ONLY` |
| Concatenate text | `a \|\| b` | `a \|\| b` | `CONCAT(a, b)` | `a + b` or `CONCAT` (`\|\|` since 2025) | `a \|\| b` |
| Today's date | `date('now')` | `CURRENT_DATE` | `CURDATE()` | `CAST(GETDATE() AS date)` | `TRUNC(SYSDATE)` |
| Year of a date | `strftime('%Y', d)` (text) | `EXTRACT(YEAR FROM d)` | `YEAR(d)` | `YEAR(d)` | `EXTRACT(YEAR FROM d)` |
| First day of the month | `strftime('%Y-%m-01', d)` | `DATE_TRUNC('month', d)` | `DATE_FORMAT(d, '%Y-%m-01')` | `DATETRUNC(month, d)` (since 2022) | `TRUNC(d, 'MM')` |
| Add 7 days | `date(d, '+7 day')` | `d + INTERVAL '7 days'` | `DATE_ADD(d, INTERVAL 7 DAY)` | `DATEADD(day, 7, d)` | `d + 7` |
| Case-insensitive text | `LIKE` (ignores case for ASCII) | `ILIKE` | `LIKE` (by default; depends on the collation) | `LIKE` (depends on the collation) | `LOWER(a) LIKE …` (`LIKE` is case-sensitive) |
| Quoted name | `"name"` | `"name"` | `` `name` `` | `[name]` or `"name"` | `"name"` |
| `7 / 2` | `3` | `3` | `3.5` | `3` | `3.5` |
| `FULL JOIN` | yes (≥ 3.39) | yes | **no** | yes | yes |
| `JOIN … USING` | yes | yes | yes | **no** (write `ON`) | yes (without an alias in front of the column) |
| `EXCEPT` | yes | yes | yes (≥ 8.0.31) | yes | `MINUS` (`EXCEPT` since 21c) |
| Recursive CTE | `WITH RECURSIVE` | `WITH RECURSIVE` | `WITH RECURSIVE` | `WITH` alone | `WITH` alone |
| Series of numbers or dates | recursive CTE | `GENERATE_SERIES` | recursive CTE | recursive CTE (`GENERATE_SERIES` since 2022, numbers only) | `CONNECT BY LEVEL` |
| Column neither grouped nor aggregated | tolerated | refused (unless it depends on a declared primary key) | refused by default | refused | refused |

(The *collation* is the setting that decides how a database compares and sorts text.) Four points deserve a comment. **Integer division** first: the same `7 / 2` is 3 or 3.5 depending on the system, which is exactly the trap of section 3.1.9, with one more reason to **force the decimal type** (`7 / 2.0`) to be portable. Next, Oracle's **empty string**, which it treats as `NULL`: `promo_code = ''` is never true there, and the difference between "empty" and "missing" that we saw in 3.1.8 disappears. Then, in PostgreSQL, `DATE_TRUNC` and `d + INTERVAL '7 days'` return a **date with a time** (midnight), even when `d` is a plain date: add `::date` to get a date back. Finally, **subqueries in the `FROM`** (sections 3.2.7 and 3.3.3): SQLite and Oracle accept them without a name, but MySQL, SQL Server and PostgreSQL before version 16 require an alias after the parenthesis, `FROM (SELECT …) AS t`.

### 3.6.3 The same queries, elsewhere

Let us take two queries from this chapter and write them in other dialects. The **five most expensive items** (section 3.1.4):

```sql
-- SQL Server: not run
SELECT TOP 5 product_name, category, selling_price FROM products ORDER BY selling_price DESC;

-- Oracle: not run
SELECT product_name, category, selling_price FROM products ORDER BY selling_price DESC FETCH FIRST 5 ROWS ONLY;

-- MySQL and PostgreSQL: same as SQLite (LIMIT 5)
```

The **number of orders per month** (section 3.1.5), where the difference in the handling of dates shows:

```sql
-- PostgreSQL: not run
SELECT DATE_TRUNC('month', order_date) AS month, COUNT(*) AS order_count
FROM orders WHERE order_date >= DATE '2025-07-01' GROUP BY 1 ORDER BY 1;
```

In SQL Server, we would have to replace `DATE_TRUNC` with `DATEFROMPARTS(YEAR(order_date), MONTH(order_date), 1)` (or, since the 2022 version, with `DATETRUNC(month, order_date)`) and **repeat this expression** in the `GROUP BY`: this system does not accept the alias there, a consequence of the order of execution studied in 3.1.7 (the alias does not exist yet at the grouping step); PostgreSQL and MySQL, and Oracle since 23ai, accept it out of tolerance. Finally, the logic of a **left join that looks for what is missing** is written identically in all four systems: it is the portable core of the language.

### 3.6.4 DuckDB: a dialect close to PostgreSQL, that we can run

Since we do not have a PostgreSQL server at hand, we use **DuckDB** to show a few constructions of this dialect. DuckDB is an analytical engine that runs inside your session, like SQLite, but whose syntax is very close to that of PostgreSQL; it can read **CSV files directly**. Let us connect it to our files:

```python
import duckdb
DATA_DIR = os.environ["DATA"]
dk = duckdb.connect()
dk.sql(f"CREATE VIEW orders AS SELECT * FROM read_csv('{DATA_DIR}/orders.csv', header=true)")
dk.sql(f"CREATE VIEW products AS SELECT * FROM read_csv('{DATA_DIR}/products.csv')")
print(dk.sql("SELECT channel, COUNT(*) AS n FROM orders GROUP BY channel ORDER BY n DESC").df().to_string(index=False))
```
<!--output-->
```text
channel     n
   Shop 16975
Website 15463
 Social  3957
```

The count by channel is identical to the one obtained with SQLite (16,975, 15,463 and 3,957 orders): the **same result**, from another engine, and from the original files rather than the database. One more check. Let us look at three functions of the PostgreSQL dialect: `DATE_TRUNC` (start of a period), `ILIKE` (case-insensitive search) and `GENERATE_SERIES` (a series of dates).

```python
print(dk.sql("SELECT date_trunc('month', order_date) AS month, COUNT(*) AS n FROM orders WHERE order_date >= DATE '2025-11-01' GROUP BY 1 ORDER BY 1").df().to_string(index=False))
print(dk.sql("SELECT product_name, selling_price FROM products WHERE product_name ILIKE 'candle%' ORDER BY selling_price LIMIT 3").df().to_string(index=False))
print(dk.sql("SELECT * FROM generate_series(DATE '2025-01-01', DATE '2025-01-03', INTERVAL 1 DAY) AS t(day)").df().to_string(index=False))
```
<!--output-->
```text
     month    n
2025-11-01 1509
2025-12-01 1853
          product_name  selling_price
         Candle nordic           16.9
Candle scented compact           27.9
         Candle nordic           28.9
       day
2025-01-01
2025-01-02
2025-01-03
```

`DATE_TRUNC('month', …)` brings each date back to the first day of its month (we find again 1,509 orders in November and 1,853 in December); `ILIKE` finds the candles **whatever the case** (whereas `LIKE 'candle%'`, without the capital letter, would find nothing in PostgreSQL or in DuckDB); `GENERATE_SERIES` produces in one line the calendar we built with a recursive CTE in 3.4.5. DuckDB even offers shortcuts that PostgreSQL does not have, such as `QUALIFY`, which filters on the result of a window function without going through an outer query:

```python
print(dk.sql("""SELECT category, product_name, selling_price FROM products
                QUALIFY ROW_NUMBER() OVER (PARTITION BY category ORDER BY selling_price DESC) = 1
                ORDER BY category""").df().to_string(index=False))
print(dk.sql("SELECT 7 / 2 AS division, 7 // 2 AS integer_division").df().to_string(index=False))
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
 division  integer_division
      3.5                 3
```

The first result gives the most expensive product of each category again, as in 3.5.1 but in **a single query** without a subquery. The second illustrates the difference in division: DuckDB returns **3.5** for `7 / 2` (it reserves `//` for integer division), whereas SQLite returns 3. One SQL text, two results: exactly the kind of trap this chapter protects you from.

### 3.6.5 Writing portable SQL

If your query has to run on several systems, or if you will be changing databases within a year, a few rules limit the damage:

- **Stay in the core of the language**: `CASE`, `COALESCE`, `CAST`, explicit joins, `GROUP BY`, CTEs, window functions. These constructions are everywhere.
- **Isolate the dialect functions** (dates, text) in **a single step** (a CTE or a view): the day you change systems, you correct only one place.
- **Force the types**: `CAST(x AS DECIMAL(12, 2))`, `100.0 * a / b`, so that divisions give the same result everywhere.
- **Write dates in ISO format** `YYYY-MM-DD`, the least ambiguous one, with the `DATE` keyword where it exists (PostgreSQL, MySQL, Oracle); SQL Server does not have it: write `CAST('2025-07-01' AS date)`.
- **Test on the target system** with a known dataset, then compare the totals with those of the old system before trusting the result.

> ✅ **Key takeaways.**
> - SQL is a standard, but each product has its own dialect; the differences mostly concern **dates**, **text**, **limiting the number of rows** (`LIMIT`, `TOP`, `FETCH FIRST`) and **types** (division!).
> - The core (joins, aggregates, `CASE`, CTEs, window functions) is portable; isolate the rest.
> - **This chapter ran only SQLite and DuckDB**: the PostgreSQL, MySQL, SQL Server and Oracle examples are to be **checked in the documentation** of your version.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.13 (translating queries from one dialect to another).


## Chapter 3 summary

You can now:

- **read a relational database**: tables, grain (what one row stands for), primary and foreign keys, types, and why a well-designed database **declares** its keys;
- **query a table** with `SELECT`, `WHERE` (comparisons, `IN`, `LIKE`, `BETWEEN`, precedence of `AND` and `OR`), `ORDER BY`, `LIMIT` and `DISTINCT`, and compute columns with `CASE` and date functions;
- **aggregate** with `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `GROUP BY` and `HAVING`, knowing the **logical order of execution** (`FROM`, `WHERE`, `GROUP BY`, `HAVING`, `SELECT`, `ORDER BY`, `LIMIT`) and the golden rule of grouping;
- **handle missing values** (`NULL`, three-valued logic, `COALESCE`, `NULLIF`) and avoid four silent traps: integer division, the average of averages, `BETWEEN` on timestamps, `LIMIT` without `ORDER BY`;
- **join tables** (`INNER`, `LEFT`, `FULL`, `CROSS`, self-join), write an **anti-join** to find what is missing, put a filter in the right place (`ON` or `WHERE`), join on a composite key, and **stack or compare sets** (`UNION ALL`, `INTERSECT`, `EXCEPT`);
- **spot the multiplication of rows** after a one-to-many join and avoid it (aggregate before joining, count distinct elements, apply the three-count test);
- **compute without losing the detail** with window functions: shares, rankings (`ROW_NUMBER`, `RANK`, `DENSE_RANK`), comparisons with the previous row (`LAG`, `LEAD`), running totals, moving averages, slices (`NTILE`);
- **structure a complex query** as named CTEs, with a six-step method (question, grain, sources, joins, filters and aggregates, check), build a calendar with a recursive CTE, and **check a result with a second tool**;
- (optionally) **use subqueries, indexes, views, transactions and triggers**, read an execution plan, protect yourself from SQL injection, and **find your way among the dialects** of PostgreSQL, MySQL, SQL Server and Oracle.

The chapter has put numbers on the questions the owner asked in passing in the hallway. They all come from queries really run on the shop's database:

| Question | Measured result |
|---|---|
| What was our revenue in 2025? | \$1,324,764 (found by four routes: sum by category, running total of a window, CTE, pandas) |
| How much do our ten best customers weigh? | \$24,886, or **1.88%** of 2025 revenue |
| Is the customer base concentrated? | the 10% of customers who spend the most: 32.9% of revenue; the top 20%: 51.9% |
| How many customers have never ordered? | 1,194 out of 6,000 (one in five) |
| Loyalty in 2025 | 3,133 loyal customers, 742 new, 931 lost (no order in 2025) |
| What is the typical gap between two orders of a customer? | 86.4 days on average, over all the gaps |
| Where do returns come from? (2025) | website: 8.8% of lines; shop: 3.3% |
| When do we sell the most? | December (+27.8% on November); Saturdays |
| What does a badly written join cost? | the advertising budget of \$75,995 becomes \$2,991,731 after a join on the date: nearly **forty times** too much |

The common thread of the chapter fits in one sentence: **a query is a precise description of the table we want, and precision starts with the grain**. Most of the serious errors seen here (double counting, customers filtered out by mistake, averages of averages, missing days) are errors of grain: we thought we were counting orders, we were counting lines; we thought we were keeping all the customers, we were filtering them; we thought we were averaging orders, we were averaging averages. Before each query, write in one sentence what **one row of the result** will stand for; after each query, **check a total** by another route.

Chapter 4 takes up these same questions with two other languages for analysis, **Python (pandas)** and **R (tidyverse)**. You will find there, in another form, the filters, groupings, joins and windows of this chapter; SQL remains the tool of choice for **extracting and summarizing** data at the source, and pandas or R take over to **explore, model and draw**.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 (getting to know the database, sales by channel, best customers, order values and double counting, returns, monthly change, loyalty and cohorts, RFM segmentation, indexes and execution plans) and exercises 3.1 to 3.14, all with solutions.

