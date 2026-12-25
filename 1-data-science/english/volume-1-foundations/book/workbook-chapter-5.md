# Chapter 5: Databases and SQL — exercises and applications

> 🧭 This workbook chapter goes with chapter 5 of the book. The **applications** are small guided studies (rebuild the database, spot the best customers, segment the customer base…); the **exercises** are for you to work on alone before reading the **solutions**. Everything relies on the book's shop database (`data/shop.db`: 80 customers, 16 products, 400 orders, 693 order lines). **"Today's" date is December 31, 2025.** Prerequisites: sections 5.1 to 5.4 of the book.

## Setup

The workbook is self-contained: we open an **in-memory copy** of the supplied database, so that we can create and delete trial tables without ever changing the original file. The `sql` blocks run on this connection `con`.

```python
import sqlite3
import pandas as pd

con = sqlite3.connect(":memory:")
sqlite3.connect("data/shop.db").backup(con)            # copy of the supplied database
con.execute("PRAGMA foreign_keys = ON")                # SQLite enforces foreign keys only on request
print([r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")])
```
<!--output-->
```text
['categories', 'customers', 'order_lines', 'orders', 'products']
```

## Applications

### Application 5.1 — Rebuild the shop's database

**Goal.** Understand how the book's database was made: write its skeleton, then regenerate it with the supplied script and check that it is identical to the file.

**Step 1: the skeleton.** The first three tables (the **category**, the **product** and the **customer**) depend only on themselves or on tables already created. Let us create them in an empty database.

```python
skeleton = sqlite3.connect(":memory:")
skeleton.execute("PRAGMA foreign_keys = ON")
skeleton.executescript("""
CREATE TABLE categories (category_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY, name TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(category_id),
    list_price REAL NOT NULL CHECK (list_price > 0));
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY, first_name TEXT NOT NULL, last_name TEXT NOT NULL, city TEXT NOT NULL,
    signup_date TEXT NOT NULL, phone TEXT,
    referrer_id INTEGER REFERENCES customers(customer_id));
""")
```

**Step 2: the tables that reference the previous ones.** An order references a customer; an order line references an order and a product, and its primary key is the pair (order, product).

```python
skeleton.executescript("""
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date TEXT NOT NULL,
    channel TEXT NOT NULL CHECK (channel IN ('Social', 'Website', 'Shop')),
    amount REAL NOT NULL, delivery_days INTEGER NOT NULL,
    satisfaction INTEGER CHECK (satisfaction BETWEEN 1 AND 5));
CREATE TABLE order_lines (
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0), unit_price REAL NOT NULL,
    PRIMARY KEY (order_id, product_id));
""")
print([r[0] for r in skeleton.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")])
```
<!--output-->
```text
['categories', 'customers', 'order_lines', 'orders', 'products']
```

**Step 3: filling the tables.** The rows of this database are not typed by hand: they are **simulated** by the function `build_shop()` of the script `build/shop_db.py`, with a fixed seed. It reads the 400 orders of the file `data/orders.csv`, gives each a date and a customer, invents the list of customers (including a few who never order) and makes up each order from one to three products, so that the sum (quantity × price) comes to the amount. Let us regenerate the database and compare it with the supplied file, table by table.

```python
import sys
sys.path.insert(0, "build")
from shop_db import build_shop

fresh = build_shop()
for table in ["categories", "products", "customers", "orders", "order_lines"]:
    a = fresh.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall()
    b = con.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall()
    print(f"{table:12s} {len(a):4d} rows; identical to the supplied file: {a == b}")
```
<!--output-->
```text
categories      4 rows; identical to the supplied file: True
products       16 rows; identical to the supplied file: True
customers      80 rows; identical to the supplied file: True
orders        400 rows; identical to the supplied file: True
order_lines   693 rows; identical to the supplied file: True
```

**Step 4: check consistency.** A manufactured database must be **checked**. Three checks: each order comes to its amount; each referenced customer exists; all the dates are in the year 2025.

```sql
SELECT
  (SELECT COUNT(*) FROM orders AS o
    WHERE ABS(o.amount - (SELECT SUM(quantity * unit_price) FROM order_lines AS l
                          WHERE l.order_id = o.order_id)) > 0.005)                       AS inconsistent_orders,
  (SELECT COUNT(*) FROM orders WHERE customer_id NOT IN (SELECT customer_id FROM customers)) AS unknown_customers,
  (SELECT COUNT(*) FROM orders WHERE order_date NOT BETWEEN '2025-01-01' AND '2025-12-31') AS dates_outside_2025;
```
<!--output-->
```text
 inconsistent_orders  unknown_customers  dates_outside_2025
                   0                  0                   0
```

> **Going further.** Change the seed in `build/shop_db.py` (on a working copy!) and run it again: which of the shop's statistics stay stable (the number of orders? the average order value?) and which ones move (the names? the dormant customers?)?

### Application 5.2 — Import a CSV and give it a real schema

**Goal.** Start from a raw CSV file, of the kind you receive in practice, and turn it into a **designed** table, with a primary key and constraints.

**Step 1: the quick import.** `pandas` loads the CSV into SQLite in one go; the types are guessed, but no rule is set.

```python
raw = sqlite3.connect(":memory:")
pd.read_csv("data/orders.csv").to_sql("orders_csv", raw, index=False)
print(raw.execute("SELECT sql FROM sqlite_master").fetchone()[0])
```
<!--output-->
```text
CREATE TABLE "orders_csv" (
"channel" TEXT,
  "amount" REAL,
  "delivery_days" INTEGER,
  "satisfaction" INTEGER
)
```

**Step 2: the designed table.** We create a real table with a number, types and business rules, then copy the CSV data into it with `INSERT ... SELECT`.

```python
raw.executescript("""
CREATE TABLE clean_orders (
    order_id INTEGER PRIMARY KEY,
    channel TEXT NOT NULL CHECK (channel IN ('Social', 'Website', 'Shop')),
    amount REAL NOT NULL CHECK (amount > 0),
    delivery_days INTEGER NOT NULL CHECK (delivery_days >= 0),
    satisfaction INTEGER CHECK (satisfaction BETWEEN 1 AND 5));
INSERT INTO clean_orders (channel, amount, delivery_days, satisfaction)
SELECT channel, amount, delivery_days, satisfaction FROM orders_csv;
""")
print(raw.execute("SELECT COUNT(*), ROUND(AVG(amount), 2) FROM clean_orders").fetchone())
```
<!--output-->
```text
(400, 60.25)
```

**Step 3: the table defends itself.** Let us try to slip in some absurd rows: a negative amount, a score of 9, an unknown channel.

```python
for row in ["('Website', -5, 2, 4)", "('Website', 50, 2, 9)", "('Market', 50, 2, 4)"]:
    try:
        raw.execute(f"INSERT INTO clean_orders (channel, amount, delivery_days, satisfaction) VALUES {row}")
        print(row, "-> accepted (!)")
    except sqlite3.IntegrityError as error:
        print(row, "-> rejected:", error)
```
<!--output-->
```text
('Website', -5, 2, 4) -> rejected: CHECK constraint failed: amount > 0
('Website', 50, 2, 9) -> rejected: CHECK constraint failed: satisfaction BETWEEN 1 AND 5
('Market', 50, 2, 4) -> rejected: CHECK constraint failed: channel IN ('Social', 'Website', 'Shop')
```

**Questions.** (1) Which constraint rejected each of the three rows? (2) What other checks would you add (an upper limit for the amount? a date?)? (3) Why could the CSV table not reject these rows?

### Application 5.3 — The ten best customers

**Context.** The owner wants to know her ten best customers. We join customers and orders, group by customer, and sort by decreasing revenue.

```sql
SELECT c.customer_id,
       c.first_name || ' ' || c.last_name   AS customer,
       c.city,
       COUNT(*)                     AS orders,
       ROUND(SUM(o.amount), 2)      AS revenue,
       ROUND(AVG(o.amount), 2)      AS average_order,
       MAX(o.order_date)            AS last_order
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id
ORDER BY revenue DESC
LIMIT 10;
```
<!--output-->
```text
 customer_id     customer   city  orders  revenue  average_order last_order
           2   Sam Foster City A      23   1874.3          81.49 2025-12-24
           1   Wes Harris City C      28   1701.7          60.77 2025-12-20
          47  Ines Miller City C      22   1317.3          59.88 2025-12-17
          11  Luke Garcia City H      18   1218.9          67.72 2025-12-29
          45 Anna Bennett City A      15   1009.3          67.29 2025-12-25
          17  Leah Foster City A      15    937.6          62.51 2025-12-22
          39    Lou Smith City F      10    833.1          83.31 2025-12-10
          27   Zoe Garcia City G      13    808.9          62.22 2025-12-28
          14 Jules Garcia City G       5    566.0         113.20 2025-11-09
          51   Elsa Green City D      12    552.0          46.00 2025-12-10
```

**Reading the result.** The best customer by revenue is Sam Foster (\$1,874, average order value of \$81); the most loyal is Wes Harris (28 orders). The tenth (Elsa Green) brings in \$552, **less than a third** of the first: the customer base is very unequal. Notice `GROUP BY c.customer_id` and not `GROUP BY c.last_name`: grouping by name would have merged the namesakes.

**Your turn.** (1) Add each customer's share of total revenue (use a subquery, 5.2.6). (2) Add the channel each customer uses most (hint: a window function or a correlated subquery).

### Application 5.4 — Revenue by month and by channel

**Context.** We want a table with one channel per column: a **cross tabulation** (*pivot*). The trick `SUM(CASE WHEN … THEN … ELSE 0 END)` puts each channel in its own column.

```sql
SELECT strftime('%Y-%m', order_date) AS month,
       ROUND(SUM(CASE WHEN channel = 'Social'  THEN amount ELSE 0 END)) AS social,
       ROUND(SUM(CASE WHEN channel = 'Website' THEN amount ELSE 0 END)) AS website,
       ROUND(SUM(CASE WHEN channel = 'Shop'    THEN amount ELSE 0 END)) AS shop,
       ROUND(SUM(amount))                                               AS total
FROM orders
GROUP BY month
ORDER BY month;
```
<!--output-->
```text
  month  social  website   shop  total
2025-01   262.0    379.0  356.0  996.0
2025-02   382.0    203.0  582.0 1168.0
2025-03   737.0    824.0  126.0 1687.0
2025-04   367.0    919.0  557.0 1843.0
2025-05   693.0    679.0  942.0 2314.0
2025-06   816.0    723.0  951.0 2491.0
2025-07   647.0    992.0  932.0 2571.0
2025-08   601.0   1161.0  672.0 2435.0
2025-09   454.0    675.0  584.0 1713.0
2025-10   324.0    531.0  416.0 1272.0
2025-11   551.0    759.0  974.0 2284.0
2025-12   928.0    960.0 1437.0 3325.0
```

**Reading the result.** The website leads in seven months out of twelve, the shop in five (February, May, June, November and December, when it makes \$1,437 out of \$3,325), the Social channel never; its best month is December (\$928). The three columns add up to the `total` column (to within a dollar, because of rounding): it is a common-sense check.

**Your turn.** Add a column "Social channel's share" as a percentage of the month's total, then find the month in which it is highest.

### Application 5.5 — Spot the "dormant" customers

**Context.** A customer who used to buy regularly and no longer comes back is a warning sign (it is called *churn* when they leave for good). A **dormant** customer has placed **at least 3 orders** but **none for more than 90 days** before the cutoff date (December 31, 2025). The threshold can be computed: `date('2025-12-31', '-90 days')` gives October 2, 2025.

```sql
SELECT c.customer_id,
       c.first_name || ' ' || c.last_name   AS customer,
       COUNT(*)                     AS orders,
       MAX(o.order_date)            AS last_order,
       CAST(julianday('2025-12-31') - julianday(MAX(o.order_date)) AS INTEGER) AS days_without_purchase
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id
HAVING COUNT(*) >= 3 AND MAX(o.order_date) < '2025-10-02'
ORDER BY days_without_purchase DESC;
```
<!--output-->
```text
 customer_id    customer  orders last_order  days_without_purchase
          20 Adam Garcia       3 2025-05-07                    238
          62  Anna Evans       3 2025-06-16                    198
          37 Elsa Harris       3 2025-07-21                    163
          16  Alex Kelly       5 2025-07-26                    158
          40  Ines Evans       3 2025-08-14                    139
          50  Lina Evans       4 2025-08-17                    136
           8 Theo Miller       6 2025-08-30                    123
           6  Hugo Kelly       6 2025-09-24                     98
          29  Noah Kelly       7 2025-09-26                     96
```

**Reading the result.** Nine customers meet these criteria: that is the owner's win-back list. The one away the longest (Adam Garcia, last order on May 7) has not come back for 238 days. Note the use of `HAVING` with **two conditions on the group**: the number of orders **and** the date of the last one.

**Your turn.** Add each dormant customer's past revenue and sort the win-back list by decreasing value: whom should the owner write to first?

### Application 5.6 — Segment the customer base by spending quartiles

**Context.** Marketers like **RFM** segmentations: **R**ecency (how long since the customer last bought?), **F**requency (how many times have they bought?), **M**onetary value (how much have they spent?). Two steps: a first CTE computes the three indicators per customer; the second uses `NTILE(4)`, which splits the customers, sorted by decreasing spending, into **4 groups of equal size**, give or take one (quartiles).

```sql
WITH rfm AS (
    SELECT customer_id,
           CAST(julianday('2025-12-31') - julianday(MAX(order_date)) AS INTEGER) AS recency_days,
           COUNT(*)                     AS frequency,
           ROUND(SUM(amount), 2)        AS spending
    FROM orders
    GROUP BY customer_id
),
segments AS (
    SELECT *, NTILE(4) OVER (ORDER BY spending DESC) AS quartile
    FROM rfm
)
SELECT quartile,
       COUNT(*)                          AS customers,
       ROUND(MIN(spending))              AS min_spending,
       ROUND(MAX(spending))              AS max_spending,
       ROUND(SUM(spending))              AS total_spending,
       ROUND(AVG(frequency), 1)          AS mean_purchases,
       ROUND(AVG(recency_days))          AS days_since_last_purchase
FROM segments
GROUP BY quartile
ORDER BY quartile;
```
<!--output-->
```text
 quartile  customers  min_spending  max_spending  total_spending  mean_purchases  days_since_last_purchase
        1         17         427.0        1874.0         14063.0            12.6                      20.0
        2         17         270.0         427.0          5678.0             5.8                      49.0
        3         16         122.0         270.0          3086.0             3.6                      66.0
        4         16          33.0         122.0          1270.0             1.8                     153.0
```

**Reading the result.** Quartile 1 (the 17 biggest customers) spends **\$14,063 out of \$24,098**, or **58%** of revenue, and these customers last came back 20 days ago on average. Quartile 4 (16 customers) accounts for only 5% and has not come back for 153 days on average. We recognize the **Pareto** principle ("80-20", here closer to "25-58"): a minority of customers makes up a majority of revenue. This information changes the strategy: pamper quartile 1, win back quartile 3, do not chase quartile 4 too hard.

**Your turn.** Replace `NTILE(4)` with `NTILE(10)`: what share of revenue does the top decile make?

### Application 5.7 — Time in the data: a complete calendar, and the time between orders

**Context.** A sales table contains only the days on which there were sales: the days **without** sales do not appear, which distorts daily averages. The classic remedy: generate **every day** of the year with a recursive CTE, then join them to the orders with a `LEFT JOIN`.

```sql
WITH RECURSIVE days(d) AS (
    SELECT '2025-01-01'
    UNION ALL
    SELECT date(d, '+1 day') FROM days WHERE d < '2025-12-31'
),
sales_per_day AS (
    SELECT j.d, COUNT(o.order_id) AS orders
    FROM days AS j
    LEFT JOIN orders AS o ON o.order_date = j.d
    GROUP BY j.d
)
SELECT strftime('%Y-%m', d)          AS month,
       COUNT(*)                      AS days,
       SUM(orders = 0)               AS days_without_orders,
       ROUND(AVG(orders), 2)         AS orders_per_day
FROM sales_per_day
GROUP BY month
ORDER BY month;
```
<!--output-->
```text
  month  days  days_without_orders  orders_per_day
2025-01    31                   19            0.52
2025-02    28                   15            0.71
2025-03    31                   15            0.81
2025-04    30                    7            1.20
2025-05    31                    9            1.16
2025-06    30                   10            1.10
2025-07    31                    7            1.35
2025-08    31                    7            1.42
2025-09    30                    8            1.03
2025-10    31                   18            0.65
2025-11    30                    7            1.33
2025-12    31                   10            1.84
```

**Reading the result.** In January, **19 days out of 31** went by without a single order, and they appear in no sales table. Without the calendar, December's "average per day" would be computed only over the days when something was sold (and so **overestimated**); with it, the average covers all 31 days. This is a concrete example of **selection bias** in a query: the days without sales are missing from the table, and therefore invisible.

**Part two: the time between two orders by the same customer.** For each order, `LAG(order_date)` computed *within the customer's partition* gives the date of their previous order. Here is what this gives for customer no. 1.

```sql
SELECT customer_id, order_date,
       LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS previous_order,
       CAST(julianday(order_date)
            - julianday(LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id))
            AS INTEGER)                                                              AS days_elapsed
FROM orders
WHERE customer_id = 1
ORDER BY order_date, order_id
LIMIT 6;
```
<!--output-->
```text
 customer_id order_date previous_order  days_elapsed
           1 2025-01-05            NaN           NaN
           1 2025-02-01     2025-01-05          27.0
           1 2025-02-11     2025-02-01          10.0
           1 2025-02-14     2025-02-11           3.0
           1 2025-03-08     2025-02-14          22.0
           1 2025-03-09     2025-03-08           1.0
```

**Your turn.** How many days without orders are there in total over the year? Which month has the longest run of consecutive days without orders (hint: number the days, 5.3.2)?

### Application 5.8 — The referral network: chains and revenue generated

**Context.** The book counted each ambassador's referrals. We now want to see **the complete referral chain** of each member of a network, and put a figure on what the network brings in. The text `path` glues the names together along the branch (it also lets us sort in tree-traversal order).

```sql
WITH RECURSIVE tree(customer_id, depth, path) AS (
    SELECT customer_id, 0, first_name || ' ' || last_name
    FROM customers
    WHERE customer_id = 10
    UNION ALL
    SELECT c.customer_id, t.depth + 1, t.path || ' > ' || c.first_name || ' ' || c.last_name
    FROM customers AS c
    JOIN tree      AS t ON c.referrer_id = t.customer_id
)
SELECT customer_id, depth, path
FROM tree
ORDER BY path;
```
<!--output-->
```text
 customer_id  depth                                                              path
          10      0                                                        Lou Miller
          14      1                                         Lou Miller > Jules Garcia
          23      2                            Lou Miller > Jules Garcia > Hugo Green
          28      3              Lou Miller > Jules Garcia > Hugo Green > Anna Martin
          55      4 Lou Miller > Jules Garcia > Hugo Green > Anna Martin > Theo Green
          18      1                                           Lou Miller > Sam Miller
```

**Reading the result.** Each customer's `path` gives **their entire referral chain** from the ambassador: Theo Green (depth 4) came through Anna Martin, who came through Hugo Green, who came through Jules Garcia, who came through Lou Miller. Notice that Lou Miller (customer no. 10) **has never placed an order**: this is one of the fourteen customers who registered without buying. Yet this ambassador brought in five customers: a query that looked only at purchases would judge them worthless.

**Your turn.** Compute the revenue **generated** by this network (the sum of its members' orders, without the root): it is the basis for a referral bonus. (The solution to exercise 5.10 does this calculation for the three largest networks.)

### Application 5.9 — Measure the gain from an index

**Context.** On 400 rows, an index changes nothing. To **see it**, we build a table of 500,000 rows with a recursive CTE, then time the same search before and after creating an index.

```python
import time

con.executescript("""
CREATE TABLE ex_big (id INTEGER PRIMARY KEY, customer_id INTEGER, amount REAL);
WITH RECURSIVE s(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM s WHERE i < 500000)
INSERT INTO ex_big SELECT i, (i * 7919) % 50000, ROUND(10 + (i * 31) % 190, 2) FROM s;
""")

def duration(repetitions=20):
    start = time.perf_counter()
    for k in range(repetitions):
        con.execute("SELECT COUNT(*), SUM(amount) FROM ex_big WHERE customer_id = ?", (123 + k,)).fetchone()
    return (time.perf_counter() - start) / repetitions

without_index = duration()
con.execute("CREATE INDEX idx_big_customer ON ex_big(customer_id)")
with_index = duration()
print("rows in the table:", con.execute("SELECT COUNT(*) FROM ex_big").fetchone()[0])
print("the index speeds up the search:", without_index > 10 * with_index)
con.execute("DROP TABLE ex_big")
```
<!--output-->
```text
rows in the table: 500000
the index speeds up the search: True
```

**Reading the result.** The exact durations depend on your machine; the program therefore prints only a robust **verdict** (the gain exceeds a factor of ten). Print `without_index / with_index` to find the exact factor on your machine. Check too, with `EXPLAIN QUERY PLAN`, that the query goes from `SCAN` to `SEARCH`.

**Your turn.** Measure the opposite effect: how long does it take to insert 100,000 rows with and without an index? (An index is not free: see 5.4.5.)

### Application 5.10 — From the relational database to JSON documents

**Context.** A document database stores an order in **a single document**. We rebuild these documents from our five tables, query them in Python, and compare with the SQL answer.

```python
import json

lines = {}
for i, product, category, quantity, price in con.execute("""
        SELECT l.order_id, p.name, cat.name, l.quantity, l.unit_price
        FROM order_lines AS l
        JOIN products AS p ON p.product_id = l.product_id
        JOIN categories AS cat ON cat.category_id = p.category_id
        ORDER BY l.order_id, l.product_id"""):
    lines.setdefault(i, []).append({"product": product, "category": category, "quantity": quantity, "price": price})

documents = [
    {"_id": i, "date": date, "channel": channel, "amount": amount,
     "customer": {"id": customer_id, "name": f"{first_name} {last_name}", "city": city}, "lines": lines[i]}
    for i, date, channel, amount, customer_id, first_name, last_name, city in con.execute("""
        SELECT o.order_id, o.order_date, o.channel, o.amount, c.customer_id, c.first_name, c.last_name, c.city
        FROM orders AS o JOIN customers AS c ON c.customer_id = o.customer_id ORDER BY o.order_id""")
]
print(len(documents), "documents")
print(json.dumps(documents[2], ensure_ascii=False))
```
<!--output-->
```text
400 documents
{"_id": 3, "date": "2025-01-04", "channel": "Social", "amount": 88.2, "customer": {"id": 3, "name": "Adam Miller", "city": "City F"}, "lines": [{"product": "Ceramic bowl", "category": "Pottery", "quantity": 1, "price": 17.84}, {"product": "Hand-painted vase", "category": "Pottery", "quantity": 1, "price": 64.42}, {"product": "Olive oil soap", "category": "Cosmetics", "quantity": 1, "price": 5.94}]}
```

**Querying the documents.** The orders of at least \$100 that contain a piece of jewelry, in Python on the documents, then in SQL on the tables: the two answers must agree.

```python
with_jewelry = [d["_id"] for d in documents
                if d["amount"] >= 100 and any(l["category"] == "Jewelry" for l in d["lines"])]
sql = """SELECT COUNT(DISTINCT o.order_id) FROM orders AS o
         JOIN order_lines AS l ON l.order_id = o.order_id
         JOIN products AS p ON p.product_id = l.product_id
         WHERE o.amount >= 100 AND p.category_id = 3"""
print("document version (Python)  :", len(with_jewelry))
print("relational version (SQL)   :", con.execute(sql).fetchone()[0])
print("documents to change if customer no. 2 moves:", sum(1 for d in documents if d["customer"]["id"] == 2))
```
<!--output-->
```text
document version (Python)  : 27
relational version (SQL)   : 27
documents to change if customer no. 2 moves: 23
```

**Reading the result.** Same result, two philosophies: one **rebuilds** the links when reading (join), the other **pre-assembled** them when writing (nesting). But nesting has a price: the customer's city is copied into each of their 23 documents, and all of them would have to be changed: this is the update anomaly of 5.4.1.

**Your turn.** Store these documents in a SQLite table (`CREATE TABLE ex_docs (doc TEXT)`) and compute the average order value per channel with `json_extract`.

### Application 5.11 — A cache in Python

**Context.** The number one use case for key–value databases such as Redis is the **cache**: storing the result of a slow query so as not to recompute it on every visit. Here is the mechanism with a simple dictionary.

```python
cache = {}
sql_query_count = 0

def channel_revenue(channel):
    global sql_query_count
    key = f"revenue:{channel}"
    if key in cache:                                   # "cache hit": immediate answer
        return cache[key]
    sql_query_count += 1                               # "cache miss": query the real database
    cache[key] = con.execute("SELECT ROUND(SUM(amount)) FROM orders WHERE channel = ?", (channel,)).fetchone()[0]
    return cache[key]

for channel in ["Website", "Website", "Shop", "Website", "Shop", "Social", "Website"]:
    print(f"{channel:10s}", channel_revenue(channel))
print("7 requests, SQL queries actually run:", sql_query_count)
```
<!--output-->
```text
Website    8807.0
Website    8807.0
Shop       8528.0
Website    8807.0
Shop       8528.0
Social     6764.0
Website    8807.0
7 requests, SQL queries actually run: 3
```

**Reading the result.** Seven requests, only three queries. The classic problem remains: **when does the cache expire?** If a new order arrives, the cached value becomes wrong.

**Your turn.** Add a time to live to each entry (store the time of writing with the value, and refuse values older than *n* seconds). What have you reimplemented? (Answer: Redis's `EX` parameter.)

## Exercises

*Try each exercise alone first (on paper, or by writing the query in your editor), then check by running it, and only then read the solution. ⭐ direct application, ⭐⭐ requires some reasoning, ⭐⭐⭐ synthesis.*

### Exercise 5.1 ⭐ — Keys and constraints (section 5.1)

The owner wants to record customers' **reviews** of products. A review has a number, is written by **one** customer about **one** product, on a date, with a score from 1 to 5 and an optional comment. A customer can leave **only one review per product**. (a) What is the primary key, and what are the foreign keys? (b) Write the `CREATE TABLE` with all the constraints. (c) Check that a valid review is accepted, and that three invalid reviews (a score of 6, a duplicate customer/product pair, a nonexistent product) are rejected.

### Exercise 5.2 ⭐ — Filtering (section 5.2)

How many orders **above \$100** were placed **in the shop** in **December 2025**? Display the three largest.

### Exercise 5.3 ⭐ — Aggregating and joining (section 5.2)

For each **customer city**, give the number of customers who have ordered, the number of orders, the revenue and the average order value, sorted by decreasing revenue. Which city has the best average order value? Is it also the one with the highest revenue?

### Exercise 5.4 ⭐⭐ — `HAVING`, outer join (section 5.2)

Which products sold **fewer than 40 units** over the year? For each, give the units sold and the revenue. Should the shop stop selling all these products?

### Exercise 5.5 ⭐⭐ — Anti-join (section 5.2)

The customers who live near the shop (**City H, City C, City A**) but have **never bought there** are a prime target for an invitation. List them in two different ways (`NOT EXISTS` and `LEFT JOIN ... IS NULL`), and check that both give the same number.

### Exercise 5.6 ⭐⭐ — `NULL` (section 5.2.7)

(a) For each city, what is the **percentage of customers whose phone number is filled in**? (b) An intern writes `WHERE referrer_id != 3` to count the customers **who were not referred by customer no. 3**. How many rows do they get? How many should they get? Correct the query.

### Exercise 5.7 ⭐⭐ — Dates, with a statistical eye (sections 5.2.7 and 3.4)

Which is the busiest **day of the week** (in number of orders and in revenue)? Is this difference between days significant, or is it noise? (Use a chi-square goodness-of-fit test, chapter 3.)

### Exercise 5.8 ⭐⭐⭐ — Window (section 5.3)

For **each category**, which product has the **highest revenue**?

### Exercise 5.9 ⭐⭐⭐ — CTEs and windows (section 5.3)

(a) What proportion of active customers has ordered **at least twice** (the repurchase rate)? (b) For these customers, compare the amount of their **first** order with that of their **last**: how many spend more at the end than at the beginning?

### Exercise 5.10 ⭐⭐⭐ — Recursion (section 5.3.6)

For the three customers with the most referrals (direct or not), compute the **number of members** in their network (not counting themselves) and the **total revenue from these members**. Who is the most profitable ambassador?

### Exercise 5.11 ⭐⭐⭐ — Functional dependencies (section 5.4)

The shop records its deliveries in a single table: `deliveries(delivery_id, order_id, carrier, carrier_phone, delivery_city, fee)`. Business rules: a delivery concerns one order, is handled by one carrier and goes to one city; a carrier has only one phone number; the **fee depends only on the delivery city** (one rate per city). (a) Write the functional dependencies. (b) Determine the key. (c) Is the table in 2NF? In 3NF? (d) Propose a decomposition into 3NF, and check it with the `closure` function of 5.4.2.

## Solutions

### Solution 5.1

(a) The primary key is `review_id`. The foreign keys are `customer_id` (to `customers`) and `product_id` (to `products`). The rule "one review per customer and per product" becomes a constraint `UNIQUE (customer_id, product_id)`: the pair is a **candidate key** in addition to `review_id`. (b) and (c):

```sql
CREATE TABLE ex_reviews (
    review_id    INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers(customer_id),
    product_id   INTEGER NOT NULL REFERENCES products(product_id),
    review_date  TEXT    NOT NULL,
    score        INTEGER NOT NULL CHECK (score BETWEEN 1 AND 5),
    comment      TEXT,
    UNIQUE (customer_id, product_id)
);
INSERT INTO ex_reviews VALUES (1, 2, 8, '2025-12-02', 5, 'Beautiful embroidery');
```

```python
attempts = {
    "score of 6":                 "INSERT INTO ex_reviews VALUES (2, 3, 8, '2025-12-03', 6, NULL)",
    "duplicate customer/product": "INSERT INTO ex_reviews VALUES (3, 2, 8, '2025-12-04', 4, NULL)",
    "nonexistent product":        "INSERT INTO ex_reviews VALUES (4, 2, 99, '2025-12-05', 4, NULL)",
}
for label, query in attempts.items():
    try:
        con.execute(query)
        print(f"{label:27s} -> accepted (!)")
    except sqlite3.IntegrityError as error:
        print(f"{label:27s} -> rejected: {error}")
print("reviews recorded:", con.execute("SELECT COUNT(*) FROM ex_reviews").fetchone()[0])
con.execute("DROP TABLE ex_reviews")
```
<!--output-->
```text
score of 6                  -> rejected: CHECK constraint failed: score BETWEEN 1 AND 5
duplicate customer/product  -> rejected: UNIQUE constraint failed: ex_reviews.customer_id, ex_reviews.product_id
nonexistent product         -> rejected: FOREIGN KEY constraint failed
reviews recorded: 1
```

The valid review is recorded, and the three others are each rejected by a different constraint (`CHECK`, `UNIQUE`, foreign key). The comment is optional: it is the only column that may be left empty.

### Solution 5.2

We filter on three conditions (`AND`); ISO dates compare like text (5.1.4): "from December 1" is enough, since the database stops on the 31st.

```sql
SELECT COUNT(*) AS order_count
FROM orders
WHERE channel = 'Shop' AND order_date >= '2025-12-01' AND amount > 100;
```
<!--output-->
```text
 order_count
           6
```

```sql
SELECT order_id, order_date, amount
FROM orders
WHERE channel = 'Shop' AND order_date >= '2025-12-01' AND amount > 100
ORDER BY amount DESC
LIMIT 3;
```
<!--output-->
```text
 order_id order_date  amount
      362 2025-12-16   208.8
      376 2025-12-22   147.6
      391 2025-12-29   128.5
```

### Solution 5.3

We need to join `customers` (the city) and `orders` (the amounts). To count *distinct customers*, use `COUNT(DISTINCT ...)`.

```sql
SELECT c.city,
       COUNT(DISTINCT c.customer_id)  AS active_customers,
       COUNT(*)                       AS orders,
       ROUND(SUM(o.amount))           AS revenue,
       ROUND(AVG(o.amount), 2)        AS average_order
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.city
ORDER BY revenue DESC;
```
<!--output-->
```text
  city  active_customers  orders  revenue  average_order
City A                13     100   6456.0          64.56
City C                 9      80   4619.0          57.73
City H                 9      49   3407.0          69.53
City G                 7      38   2200.0          57.89
City D                 6      41   2101.0          51.25
City F                 6      34   2043.0          60.09
City B                 8      31   1735.0          55.95
City E                 8      27   1538.0          56.96
```

City A leads in revenue (\$6,456) but not in average order value: **City H** has the best average (\$69.53), with far fewer orders (49 against 100). Revenue is the product *number of orders × average order value*: a high volume of small baskets can beat a low volume of large ones.

### Solution 5.4

`LEFT JOIN` so as not to lose a product that might have **never sold** (it would have 0 units, or `NULL`: see `COALESCE`). The filter on an aggregated value is written with `HAVING`.

```sql
SELECT p.name                                         AS product,
       COALESCE(SUM(l.quantity), 0)                   AS units,
       ROUND(COALESCE(SUM(l.quantity * l.unit_price), 0)) AS revenue
FROM products AS p
LEFT JOIN order_lines AS l ON l.product_id = p.product_id
GROUP BY p.product_id
HAVING COALESCE(SUM(l.quantity), 0) < 40
ORDER BY units;
```
<!--output-->
```text
          product  units  revenue
        Small rug     13   1593.0
Hand-painted vase     37   2411.0
       Silk scarf     37   2031.0
```

Three products. But **low volume does not mean low value**: the small rug, at \$120 each, sold only 13 units and yet brings in \$1,593, more than many products that sell well. The hand-painted vase and the silk scarf (37 units each) are even among the store's top products by revenue. Dropping them would be a mistake: the right indicator depends on the question (turnover, revenue, margin). None of our products went unsold.

### Solution 5.5

The `NOT EXISTS` version: we keep the customers from these cities for whom there is **no** order in the shop. The `LEFT JOIN` version: we join **only** the shop orders (the condition on the channel goes in the `ON`, not in the `WHERE`!), then keep those who have no partner.

```sql
SELECT c.customer_id, c.first_name, c.last_name, c.city
FROM customers AS c
WHERE c.city IN ('City H', 'City C', 'City A')
  AND NOT EXISTS (SELECT 1 FROM orders AS o
                  WHERE o.customer_id = c.customer_id AND o.channel = 'Shop')
ORDER BY c.customer_id;
```
<!--output-->
```text
 customer_id first_name last_name   city
          10        Lou    Miller City H
          20       Adam    Garcia City H
          28       Anna    Martin City A
          32       Theo      Reed City C
          55       Theo     Green City C
          65       Elsa     Green City H
          75       Lina     Green City C
          78       Leah     Kelly City H
```

```sql
SELECT COUNT(*) AS with_left_join
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id AND o.channel = 'Shop'
WHERE c.city IN ('City H', 'City C', 'City A')
  AND o.order_id IS NULL;
```
<!--output-->
```text
 with_left_join
              8
```

Eight customers, whichever method we use. If we had put `o.channel = 'Shop'` in the `WHERE`, the query would have removed precisely the rows "with no partner" (whose `o.channel` is `NULL`), and the result would have been empty: a textbook case from 5.2.7. Among these eight customers, some have **never** bought anything at all (like Lou Miller, the great ambassador of 5.3.6): for them, the invitation to the shop would lead to a first purchase.

### Solution 5.6

(a) `phone IS NOT NULL` is 1 or 0: its mean is the proportion of numbers filled in.

```sql
SELECT city,
       COUNT(*)                                  AS customers,
       SUM(phone IS NOT NULL)                    AS with_phone,
       ROUND(100.0 * AVG(phone IS NOT NULL), 1)  AS percentage
FROM customers
GROUP BY city
ORDER BY percentage DESC;
```
<!--output-->
```text
  city  customers  with_phone  percentage
City D          7           7       100.0
City B         11          11       100.0
City G         11          10        90.9
City F          7           6        85.7
City E         10           8        80.0
City H         11           8        72.7
City A         13           9        69.2
City C         10           6        60.0
```

The numbers are always filled in for City D and City B, but only 60% of the time for City C. (b) The comparison `!=` returns *unknown* when `referrer_id` is `NULL`: the 49 customers **with no referrer** are removed, although they were obviously not referred by customer no. 3.

```sql
SELECT (SELECT COUNT(*) FROM customers WHERE referrer_id != 3)                        AS naive,
       (SELECT COUNT(*) FROM customers WHERE referrer_id != 3 OR referrer_id IS NULL) AS corrected,
       (SELECT COUNT(*) FROM customers WHERE referrer_id = 3)                         AS referred_by_3,
       (SELECT COUNT(*) FROM customers WHERE referrer_id IS NULL)                     AS no_referrer;
```
<!--output-->
```text
 naive  corrected  referred_by_3  no_referrer
    30         79              1           49
```

The intern gets 30 rows, when there should be 79 (80 customers minus the only one referred by customer no. 3). The 49 with no referrer are missing; 30 + 49 = 79. You can also write `WHERE referrer_id IS NOT 3` (a SQLite operator that handles `NULL` properly) or `COALESCE(referrer_id, 0) != 3`.

### Solution 5.7

`strftime('%w', ...)` gives 0 for Sunday... 6 for Saturday; a `CASE` gives readable names.

```sql
SELECT CASE strftime('%w', order_date)
            WHEN '0' THEN 'Sunday'    WHEN '1' THEN 'Monday'   WHEN '2' THEN 'Tuesday'
            WHEN '3' THEN 'Wednesday' WHEN '4' THEN 'Thursday' WHEN '5' THEN 'Friday'
            ELSE 'Saturday' END                AS day,
       COUNT(*)                                AS orders,
       ROUND(SUM(amount))                      AS revenue
FROM orders
GROUP BY strftime('%w', order_date)
ORDER BY orders DESC, revenue DESC;
```
<!--output-->
```text
      day  orders  revenue
Wednesday      66   3722.0
   Monday      63   4071.0
   Friday      61   3794.0
   Sunday      56   3350.0
  Tuesday      54   3203.0
 Thursday      50   3319.0
 Saturday      50   2641.0
```

Wednesday leads in number of orders (66), Monday in revenue. But is the gap anything other than noise? A chi-square goodness-of-fit test (3.4) of the hypothesis "orders are spread **uniformly** over the seven days":

```python
from scipy import stats
counts = [r[0] for r in con.execute(
    "SELECT COUNT(*) FROM orders GROUP BY strftime('%w', order_date) ORDER BY strftime('%w', order_date)")]
chi2, p = stats.chisquare(counts)
print("counts (Sunday ... Saturday):", counts)
print(f"chi-square = {chi2:.2f}, p-value = {p:.3f}")
```
<!--output-->
```text
counts (Sunday ... Saturday): [56, 63, 54, 66, 50, 61, 50]
chi-square = 4.21, p-value = 0.648
```

With a p-value far above 5%, we **cannot reject** uniformity: the differences between days are compatible with pure chance. (That is only to be expected: these dates were simulated with no day-of-the-week effect.) The lesson: a ranking ("Wednesday is the best day") is not a discovery until it has been tested against chance.

### Solution 5.8

We first compute the revenue per product (CTE `per_product`), then a `RANK` per category, and keep only rank 1 (5.3.2).

```sql
WITH per_product AS (
    SELECT cat.name AS category, p.name AS product,
           ROUND(SUM(l.quantity * l.unit_price)) AS revenue
    FROM order_lines AS l
    JOIN products   AS p   ON p.product_id = l.product_id
    JOIN categories AS cat ON cat.category_id = p.category_id
    GROUP BY p.product_id
)
SELECT category, product, revenue
FROM (
    SELECT *, RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS position
    FROM per_product
)
WHERE position = 1
ORDER BY category;
```
<!--output-->
```text
 category           product  revenue
Cosmetics          Body oil   1128.0
  Jewelry       Silver ring   2638.0
  Pottery Hand-painted vase   2411.0
 Textiles        Silk scarf   2031.0
```

The silver ring dominates jewelry, the hand-painted vase pottery, the silk scarf textiles and the body oil cosmetics. (`RANK` would show two rows in the event of an exact tie; there is none here.)

### Solution 5.9

(a) An "active" customer is one with at least one order. (b) We number each customer's orders in both directions (ascending and descending `ROW_NUMBER`): the first order has rank 1 in ascending order, the last has rank 1 in descending order.

```sql
SELECT COUNT(*)                                         AS active_customers,
       SUM(n >= 2)                                      AS repeat_customers,
       ROUND(100.0 * SUM(n >= 2) / COUNT(*), 1)         AS repurchase_rate_pct
FROM (SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id);
```
<!--output-->
```text
 active_customers  repeat_customers  repurchase_rate_pct
               66                58                 87.9
```

```sql
WITH numbered AS (
    SELECT customer_id, amount,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date, order_id)           AS from_start,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC, order_id DESC) AS from_end,
           COUNT(*)     OVER (PARTITION BY customer_id)                                         AS order_count
    FROM orders
),
first_and_last AS (
    SELECT customer_id,
           MAX(CASE WHEN from_start = 1 THEN amount END) AS first_amount,
           MAX(CASE WHEN from_end   = 1 THEN amount END) AS last_amount
    FROM numbered
    WHERE order_count >= 2
    GROUP BY customer_id
)
SELECT COUNT(*)                          AS customers,
       SUM(last_amount > first_amount)   AS spend_more_at_the_end,
       ROUND(AVG(first_amount), 2)       AS mean_first,
       ROUND(AVG(last_amount), 2)        AS mean_last
FROM first_and_last;
```
<!--output-->
```text
 customers  spend_more_at_the_end  mean_first  mean_last
        58                     29       61.91       57.4
```

Of 66 active customers, 58 have ordered again at least once: a **repurchase rate of 87.9%**, which is excellent. Among them, exactly half (29 out of 58) spend more on their last order than on their first, and the mean amounts are close (\$61.91 against \$57.40): **no tendency** to spend more over time in these data (here again, a test comparing means, in the sense of chapter 3, would be needed before concluding that it is anything other than chance).

### Solution 5.10

A recursive CTE walks through the networks, keeping the **root** of each one as in 5.3.6. We leave the root itself (depth 0) out of the count and the revenue.

```sql
WITH RECURSIVE network(customer_id, root, depth) AS (
    SELECT customer_id, customer_id, 0 FROM customers WHERE referrer_id IS NULL
    UNION ALL
    SELECT c.customer_id, n.root, n.depth + 1
    FROM customers AS c JOIN network AS n ON c.referrer_id = n.customer_id
),
customer_revenue AS (
    SELECT customer_id, SUM(amount) AS revenue FROM orders GROUP BY customer_id
)
SELECT n.root,
       c.first_name || ' ' || c.last_name     AS ambassador,
       COUNT(*)                               AS members,
       ROUND(COALESCE(SUM(cr.revenue), 0), 2) AS member_revenue
FROM network AS n
JOIN customers AS c ON c.customer_id = n.root
LEFT JOIN customer_revenue AS cr ON cr.customer_id = n.customer_id
WHERE n.depth > 0
GROUP BY n.root
ORDER BY members DESC, member_revenue DESC
LIMIT 3;
```
<!--output-->
```text
 root  ambassador  members  member_revenue
   10  Lou Miller        5           808.2
    7 Paul Martin        4          2048.7
    1  Wes Harris        4          1117.0
```

The `LEFT JOIN` is essential: a member who has never ordered has no row in `customer_revenue`; with an ordinary `JOIN`, they would disappear from the member count. The three largest networks are those of Lou Miller (no. 10, 5 members), Paul Martin (no. 7, 4 members) and Wes Harris (no. 1, 4 members; ranked after Paul because ties are broken by revenue). The most **profitable** ambassador is **Paul Martin**: the four members of that network spent \$2,048.70, against \$1,117.00 for those of Wes Harris's and only \$808.20 for the five members of the largest network, Lou Miller's. So the **largest** network is not the most **profitable**: you have to measure what you want to optimize.

### Solution 5.11

(a) Dependencies:
- `delivery_id` $\to$ `order_id`, `carrier`, `delivery_city` (a delivery determines its order, its carrier and its destination);
- `carrier` $\to$ `carrier_phone`;
- `delivery_city` $\to$ `fee`.

(b) The closure of `delivery_id` contains all the attributes (it reaches `carrier_phone` through `carrier` and `fee` through `delivery_city`), and it is a single attribute: so it is **the key**. (c) **2NF**: yes, trivially, because the key consists of **a single** attribute (there can be no partial dependency). **3NF**: **no**, because two dependencies are **transitive**: `delivery_id` $\to$ `carrier` $\to$ `carrier_phone`, and `delivery_id` $\to$ `delivery_city` $\to$ `fee`. The concrete consequence: a carrier's phone number is repeated on all its deliveries, and a city's rate on every delivery to it (the anomalies of 5.4.1). (d) Decomposition: `deliveries(delivery_id, order_id, carrier, delivery_city)`, `carriers(carrier, carrier_phone)`, `rates(delivery_city, fee)`. A check by calculation:

```python
def closure(X, deps):
    """Attributes determined by X (fixed-point algorithm)."""
    res, changed = set(X), True
    while changed:
        changed = False
        for left, right in deps:
            if set(left) <= res and not set(right) <= res:
                res |= set(right)
                changed = True
    return res

deps = [
    (["delivery_id"],    ["order_id", "carrier", "delivery_city"]),
    (["carrier"],        ["carrier_phone"]),
    (["delivery_city"],  ["fee"]),
]
everything = {"delivery_id", "order_id", "carrier", "carrier_phone", "delivery_city", "fee"}
print("closure of {delivery_id}:", sorted(closure(["delivery_id"], deps)))
print("it is a key:", closure(["delivery_id"], deps) == everything)
```
<!--output-->
```text
closure of {delivery_id}: ['carrier', 'carrier_phone', 'delivery_city', 'delivery_id', 'fee', 'order_id']
it is a key: True
```

```python
# In each table of the decomposition, the key does determine all the table's columns.
decomposition = {
    "deliveries": ({"delivery_id", "order_id", "carrier", "delivery_city"}, {"delivery_id"}),
    "carriers":   ({"carrier", "carrier_phone"}, {"carrier"}),
    "rates":      ({"delivery_city", "fee"}, {"delivery_city"}),
}
for name, (attributes, key) in decomposition.items():
    print(f"{name:11s} key {sorted(key)} determines the whole table: {closure(key, deps) >= attributes}")
```
<!--output-->
```text
deliveries  key ['delivery_id'] determines the whole table: True
carriers    key ['carrier'] determines the whole table: True
rates       key ['delivery_city'] determines the whole table: True
```

In each table, the key determines all the other columns, and the two transitive dependencies have each been isolated in their own table (no dependency between non-key columns remains): the schema is in 3NF, and even in BCNF since the only determinant in each table is its key. The decomposition is **lossless** (Heath's theorem, 5.4.3): each split separates a determining attribute (`carrier`, `delivery_city`) from what it determines, and keeps it in the original table as a foreign key.
