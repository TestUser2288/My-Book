## 5.2 SQL queries: selection, joins, aggregation

> 💡 **Intuition.** SQL is a **declarative** language: you do not say *how* to find the result ("go through the table, compare, copy..."), you describe *what you want* ("the orders above \$100 placed through the Social channel"), and the database chooses the best method on its own. It is like ordering at a restaurant: you say "today's special, no onions", not the recipe.

### 5.2.1 Anatomy of a query: `SELECT ... FROM ...`

The basic query has two mandatory parts: **what** (`SELECT`, the columns) and **where** (`FROM`, the table).

```sql
SELECT order_id, channel, amount
FROM orders
LIMIT 4;
```
<!--output-->
```text
 order_id channel  amount
        1    Shop    44.8
        2 Website    34.5
        3  Social    88.2
        4  Social    30.1
```

You can **compute** new columns and **rename** them with `AS` (an *alias*). The shop's amounts include a 19% sales tax; let us compute the price before tax and the tax:

```sql
SELECT order_id,
       amount                           AS with_tax,
       ROUND(amount / 1.19, 2)          AS before_tax,
       ROUND(amount - amount / 1.19, 2) AS tax
FROM orders
LIMIT 4;
```
<!--output-->
```text
 order_id  with_tax  before_tax   tax
        1      44.8       37.65  7.15
        2      34.5       28.99  5.51
        3      88.2       74.12 14.08
        4      30.1       25.29  4.81
```

Here is the complete "all-in-one" query, with every possible clause, **in the order in which you write them**:

```text
SELECT   columns or calculations    -- what to display
FROM     table                      -- where it comes from
JOIN     other_table ON ...         -- link other tables
WHERE    condition on rows          -- which rows to keep
GROUP BY columns                    -- group
HAVING   condition on groups        -- which groups to keep
ORDER BY columns                    -- sort
LIMIT    n                          -- at most n rows
```

> ⚠️ **The writing order is not the execution order.** Logically, the database proceeds like this: (1) `FROM` / `JOIN` (assemble the rows), (2) `WHERE` (filter the rows), (3) `GROUP BY` (group), (4) `HAVING` (filter the groups), (5) `SELECT` (compute the requested columns), (6) `ORDER BY` (sort), (7) `LIMIT` (cut). A classic consequence: an alias defined in the `SELECT` does **not exist yet** when the `WHERE` runs (some DBMSs tolerate the alias in `ORDER BY` or `GROUP BY`, but not in `WHERE`; SQLite is an exception and accepts it even there, but do not count on it elsewhere). If a query rejects your alias in a `WHERE`, this is why.

> 📐 **Link with relational algebra (5.1.2).** A query `SELECT a, b FROM T WHERE c` reads $\pi_{a,b}\bigl(\sigma_c(T)\bigr)$: first the **selection** (the rows), then the **projection** (the columns). The vocabulary is misleading: SQL's `SELECT` corresponds to the *projection* of the algebra, not to its *selection*! The `WHERE` is the real selection.

### 5.2.2 Filtering with `WHERE`

`WHERE` keeps the rows for which the condition is **true**. The comparisons are `=` (a single equals sign, unlike Python), `<>` (different), `<`, `<=`, `>`, `>=`. Combine them with `AND`, `OR`, `NOT`.

```sql
SELECT COUNT(*) AS n
FROM orders
WHERE channel = 'Social' AND amount > 100;
```
<!--output-->
```text
 n
11
```

(Text goes between **single quotes**: `'Social'`. Double quotes are for column names.) So there are few large orders through the Social channel. To test a list of values, use `IN`; for an interval (**bounds included**), `BETWEEN`; to search for a pattern in text, `LIKE` (`%` stands for any sequence of characters, `_` for a single character):

```sql
SELECT COUNT(*) AS december_orders
FROM orders
WHERE order_date BETWEEN '2025-12-01' AND '2025-12-31';
```
<!--output-->
```text
 december_orders
              57
```

```sql
SELECT product_id, name, list_price
FROM products
WHERE name LIKE '%Scented%';
```
<!--output-->
```text
 product_id           name  list_price
         14  Scented water        14.0
         16 Scented candle        20.0
```

**Watch the precedence.** `AND` comes **before** `OR`, just as multiplication comes before addition. The expression `A OR B AND C` therefore reads `A OR (B AND C)`, which is not at all `(A OR B) AND C`. Let us measure the gap on an example. We want to count "the orders above \$100 placed through the Social channel or the website":

```sql
SELECT 'without parentheses' AS version, COUNT(*) AS n
FROM orders
WHERE channel = 'Social' OR channel = 'Website' AND amount > 100
UNION ALL
SELECT 'with parentheses', COUNT(*)
FROM orders
WHERE (channel = 'Social' OR channel = 'Website') AND amount > 100;
```
<!--output-->
```text
            version   n
without parentheses 152
   with parentheses  25
```

Without parentheses, the query counts **all** the orders from the Social channel (whatever the amount) *plus* the website orders above \$100: 152 rows. With parentheses, it counts the large orders (above \$100) from social media *or* the website: 25 rows. A factor of 6 in the result, because of two characters.

> ⚠️ **Golden rule.** As soon as you mix `AND` and `OR`, **use parentheses**, even when they are technically unnecessary. Your reader (and you, six months from now) will be grateful.

### 5.2.3 Sorting, limiting, removing duplicates

`ORDER BY` sorts (`ASC`, ascending, by default; `DESC`, descending). Remember (5.1.2) that without `ORDER BY`, **the order of the rows is not guaranteed**. `LIMIT n` keeps only the first `n`: essential for a "top 5".

```sql
SELECT order_id, order_date, channel, amount
FROM orders
ORDER BY amount DESC
LIMIT 5;
```
<!--output-->
```text
 order_id order_date channel  amount
      157 2025-06-23 Website   255.7
       61 2025-03-28 Website   243.8
      208 2025-07-31 Website   217.1
      243 2025-08-26    Shop   212.4
      362 2025-12-16    Shop   208.8
```

You can sort on several columns (`ORDER BY channel, amount DESC`: first by channel, then, within the same channel, from the largest to the smallest amount). `DISTINCT` removes duplicates:

```sql
SELECT DISTINCT city
FROM customers
ORDER BY city;
```
<!--output-->
```text
  city
City A
City B
City C
City D
City E
City F
City G
City H
```

Three useful details about these clauses. **(1)** You can sort on an **alias** defined in the `SELECT` (`ORDER BY revenue`) or on the **position** of the column (`ORDER BY 2`), but the first form is much more readable. **(2)** SQLite puts `NULL`s (5.2.7) **first** in an ascending sort and last in a descending sort; other DBMSs do the opposite, and most accept `NULLS FIRST` / `NULLS LAST` to make it explicit. **(3)** `LIMIT n OFFSET m` skips the first `m` rows before keeping `n`: this is the classic way to **paginate** a result (page 3 with 10 rows per page: `LIMIT 10 OFFSET 20`). Finally, remember that `LIMIT` without `ORDER BY` gives an **arbitrary** result: for a "top 5", sorting is mandatory.

### 5.2.4 Aggregating: `COUNT`, `SUM`, `AVG`, `GROUP BY`

So far, each row of the result matched one row of the table. The heart of data analysis is the opposite: **summarizing** many rows in a few numbers. The **aggregate functions** are `COUNT` (number of rows), `SUM` (sum), `AVG` (mean), `MIN`, `MAX`.

```sql
SELECT COUNT(*)                      AS order_count,
       COUNT(DISTINCT customer_id)   AS distinct_customers,
       ROUND(SUM(amount), 2)         AS revenue,
       ROUND(AVG(amount), 2)         AS average_order,
       MIN(amount)                   AS smallest,
       MAX(amount)                   AS largest
FROM orders;
```
<!--output-->
```text
 order_count  distinct_customers  revenue  average_order  smallest  largest
         400                  66  24098.3          60.25       8.6    255.7
```

The 400 orders add up to about \$24,098, an average order value of **\$60.25**: exactly the mean from chapter 3. SQL and pandas compute the same thing; only the syntax changes. Another interesting fact: of the 80 registered customers, **only 66** have placed at least one order.

> 💡 **A pandas ↔ SQL correspondence table** (which you will find again in 4.4): `df[df.channel == "Website"]` ↔ `WHERE channel = 'Website'`; `df.groupby("channel")["amount"].mean()` ↔ `SELECT channel, AVG(amount) ... GROUP BY channel`; `df.sort_values("amount")` ↔ `ORDER BY amount`.

**`GROUP BY`** splits the table into **groups** (one per value of the column) and applies the aggregations **within each group**. Here, per channel, are the number of orders, the average order value, the revenue, the mean satisfaction and the mean delivery time:

```sql
SELECT channel,
       COUNT(*)                        AS orders,
       ROUND(AVG(amount), 2)           AS average_order,
       ROUND(SUM(amount))              AS revenue,
       ROUND(AVG(satisfaction), 2)     AS satisfaction,
       ROUND(AVG(delivery_days), 2)    AS mean_delivery
FROM orders
GROUP BY channel
ORDER BY revenue DESC;
```
<!--output-->
```text
channel  orders  average_order  revenue  satisfaction  mean_delivery
Website     148          59.50   8807.0          3.79           4.70
   Shop     114          74.81   8528.0          4.49           0.00
 Social     138          49.01   6764.0          3.72           4.49
```

In a single nine-line query, we have a snapshot of the business. The **website** brings in the most revenue because it has the most orders; the **shop**, with fewer orders, has the highest average order value and the highest satisfaction (its delivery time is zero: customers leave with their purchase). The **Social** channel has the most modest baskets.

> ⚠️ **The `GROUP BY` rule.** In a `SELECT` with `GROUP BY`, each displayed column must be **either in the `GROUP BY` or inside an aggregate function**. Asking for `SELECT channel, amount ... GROUP BY channel` makes no sense: which value of `amount` should be chosen among the 148 rows of the "Website" group? (SQLite picks one, arbitrarily, without complaining; PostgreSQL refuses with an error, which is safer.)

**`WHERE` versus `HAVING`.** `WHERE` filters the **rows before** grouping; `HAVING` filters the **groups after** aggregation. You cannot write `WHERE COUNT(*) > 10`, because the count does not exist yet at that point.

```sql
SELECT city, COUNT(*) AS customers
FROM customers
GROUP BY city
HAVING COUNT(*) >= 11
ORDER BY customers DESC, city;
```
<!--output-->
```text
  city  customers
City A         13
City B         11
City G         11
City H         11
```

A very practical use of `GROUP BY ... HAVING`: **detecting duplicates**. Back to our remark in 5.1.2: can a customer be identified by first and last name? Let us look for the pairs that appear more than once (`GROUP_CONCAT` glues the cities together into a single text):

```sql
SELECT first_name, last_name, COUNT(*) AS namesakes, GROUP_CONCAT(city, ' / ') AS cities
FROM customers
GROUP BY first_name, last_name
HAVING COUNT(*) > 1
ORDER BY namesakes DESC, last_name;
```
<!--output-->
```text
first_name last_name  namesakes                   cities
      Leah    Foster          3 City A / City H / City E
      Theo     Smith          3 City A / City C / City F
      Anna     Evans          2          City B / City B
       Zoe    Garcia          2          City G / City F
      Elsa     Green          2          City D / City H
       Wes    Harris          2          City C / City A
       Lou    Miller          2          City H / City G
       Zoe     Moore          2          City E / City B
```

Eight first name and last name pairs appear several times, including three "Leah Foster"! And two "Anna Evans" live in the same city: without the `customer_id` number, it would be **impossible** to tell them apart. The primary key is not a luxury.

> 💡 **`COUNT(*)` or `COUNT(column)`?** `COUNT(*)` counts the **rows**. `COUNT(column)` counts the rows where the column is **not empty** (`NULL`): we will come back to this in 5.2.7, it is one of the great classics of counting errors.

### 5.2.5 Joins: linking tables

The problem: the `orders` table says *which customer number* placed each order, but not their name or their city. To display them together, you have to **join** the two tables.

**A join is a filtered Cartesian product.** Back to the relational algebra of 5.1.2: $R\bowtie_{\text{cond}}S=\sigma_{\text{cond}}(R\times S)$. Let us see it concretely. The Cartesian product "customers × orders" forms **all possible pairs** (one customer, one order), even absurd ones:

```sql
SELECT COUNT(*) AS possible_pairs
FROM customers CROSS JOIN orders;
```
<!--output-->
```text
 possible_pairs
          32000
```

There are indeed 80 × 400 = 32,000 pairs. But only **400** are "the right ones": those where the order's customer number is the customer's own. Filtering gives us the join:

```sql
SELECT COUNT(*) AS valid_pairs
FROM customers CROSS JOIN orders
WHERE customers.customer_id = orders.customer_id;
```
<!--output-->
```text
 valid_pairs
         400
```

This is exactly what `JOIN ... ON` does (we write it that way for readability, and because the engine runs it far more cleverly than by building the 32,000 pairs). The equivalent:

```sql
SELECT c.first_name, c.last_name, c.city, o.order_date, o.amount
FROM orders    AS o
JOIN customers AS c ON c.customer_id = o.customer_id
ORDER BY o.amount DESC
LIMIT 5;
```
<!--output-->
```text
first_name last_name   city order_date  amount
     Jules    Garcia City G 2025-06-23   255.7
       Lou     Smith City F 2025-03-28   243.8
      Nina     Evans City H 2025-07-31   217.1
       Sam    Foster City A 2025-08-26   212.4
       Sam    Foster City A 2025-12-16   208.8
```

Two details for readability: we give the **tables short aliases** (`o`, `c`), and we **prefix** each column with the table it comes from (`c.last_name`), which avoids ambiguity when two tables have a column with the same name (such as `customer_id`).

> 💡 **Reading a join.** `JOIN customers AS c ON c.customer_id = o.customer_id` reads: "for each order `o`, fetch the row of `customers` whose number is `o.customer_id` and attach its columns". Always: **foreign key = primary key**.

**Joining more than two tables** is done by chaining `JOIN`s. What is the revenue per **product category**? We have to go from `order_lines` to `products`, then to `categories`:

```sql
SELECT cat.name                                  AS category,
       SUM(l.quantity)                           AS units_sold,
       ROUND(SUM(l.quantity * l.unit_price))     AS revenue
FROM order_lines AS l
JOIN products    AS p   ON p.product_id    = l.product_id
JOIN categories  AS cat ON cat.category_id = p.category_id
GROUP BY cat.name
ORDER BY revenue DESC;
```
<!--output-->
```text
 category  units_sold  revenue
  Jewelry         200   7006.0
 Textiles         184   6994.0
  Pottery         180   6950.0
Cosmetics         196   3148.0
```

The first three categories are almost level (**jewelry** just edges out **textiles** and **pottery**, at around \$7,000 each); **cosmetics** sell in large numbers (196 units, almost as many as jewelry with 200) but at low prices, so their total is much lower. This kind of gap between "what sells the most" and "what earns the most" is exactly the kind of information we are looking for.

Remember also the promise made in 5.1.3: the order lines were supposed to be built so that each order "comes to" its amount. Let us check it, with a query that counts the **inconsistent** orders (those whose amount differs from the sum of their lines):

```sql
SELECT COUNT(*) AS inconsistent_orders
FROM (
    SELECT o.order_id
    FROM orders AS o
    JOIN order_lines AS l ON l.order_id = o.order_id
    GROUP BY o.order_id
    HAVING ABS(o.amount - SUM(l.quantity * l.unit_price)) > 0.005
);
```
<!--output-->
```text
 inconsistent_orders
                   0
```

Zero: everything is consistent. This kind of **consistency check** (known as a data quality test) is a reflex to have every time you receive a database. You have also just seen a **subquery** (the query in parentheses in the `FROM`); we come back to it in 5.2.6.

**`INNER JOIN` versus `LEFT JOIN`.** The plain `JOIN` (really `INNER JOIN`) keeps only the rows that **have a match on both sides**. A customer who has never ordered **disappears** from the result! If you want to keep *all* the customers, even those with no orders, use `LEFT JOIN`: every row of the **left** table is kept, and the columns of the right table are filled with `NULL` when there is no match.

```sql
SELECT c.customer_id, c.first_name, c.last_name, c.city
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id
LIMIT 6;
```
<!--output-->
```text
 customer_id first_name last_name   city
          10        Lou    Miller City H
          23       Hugo     Green City G
          31        Wes     Smith City E
          38       Theo     Evans City D
          42       Hugo    Garcia City B
          56       Lina    Foster City B
```

```sql hide
SELECT COUNT(*) AS n FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id WHERE o.order_id IS NULL;
```
<!--output-->
```text
 n
14
```

The six rows above are the first of the fourteen customers who registered but never bought anything: a valuable list for a win-back campaign ("10% off your first purchase"). The pattern **`LEFT JOIN ... WHERE right IS NULL`** ("the rows on the left with no match on the right") is one of the most useful in all of SQL. With an `INNER JOIN`, these fourteen customers would never have been found, since they have no order to join.

> 📐 **The four joins, in one sentence each.** `INNER`: the intersection (valid pairs only). `LEFT`: all the valid pairs, plus the rows on the left with no partner (filled in with `NULL`). `RIGHT`: the reverse (rarely used: you simply swap the two tables). `FULL`: both. SQLite supports `INNER`, `LEFT`, `CROSS` and, since version 3.39, `RIGHT` and `FULL`.

**The self-join.** Nothing prevents you from joining a table **with itself** (by giving it two different aliases). That is what you need to display, for each referred customer, the name of their referrer:

```sql
SELECT f.first_name || ' ' || f.last_name AS referral,
       r.first_name || ' ' || r.last_name AS referrer
FROM customers AS f
JOIN customers AS r ON r.customer_id = f.referrer_id
ORDER BY f.customer_id
LIMIT 5;
```
<!--output-->
```text
    referral    referrer
 Luke Garcia Paul Martin
  Zoe Hughes  Hugo Kelly
 Theo Garcia Paul Martin
Jules Garcia  Lou Miller
  Alex Kelly Anna Miller
```

(The `||` operator glues two texts together.) Imagine the same table read twice: once in the role of the referred friends (`f`), once in the role of the referrers (`r`).

**Set operations** `UNION` (union without duplicates), `UNION ALL` (union keeping duplicates), `INTERSECT` (intersection) and `EXCEPT` (difference) combine **two queries of the same shape**. How many customers have bought both in the shop and on the website?

```sql
SELECT COUNT(*) AS shop_and_website_customers
FROM (
    SELECT customer_id FROM orders WHERE channel = 'Shop'
    INTERSECT
    SELECT customer_id FROM orders WHERE channel = 'Website'
);
```
<!--output-->
```text
 shop_and_website_customers
                         21
```

### 5.2.6 Subqueries: a query inside a query

A **subquery** is a query placed in parentheses inside another one. There are three common uses.

**(a) A single value**, usable like a number: "the orders whose amount is above the mean".

```sql
SELECT COUNT(*) AS orders_above_the_mean,
       ROUND(AVG(amount), 2) AS their_mean_amount
FROM orders
WHERE amount > (SELECT AVG(amount) FROM orders);
```
<!--output-->
```text
 orders_above_the_mean  their_mean_amount
                   160              95.12
```

The subquery `(SELECT AVG(amount) FROM orders)` equals 60.25; the outer query therefore keeps the orders above that threshold. There are **160 out of 400**: 40%, well below half, the sign of a right-skewed distribution (the mean is above the median, 3.1.3).

**(b) A list of values**, with `IN`: "the customers who have placed at least one order above \$200".

```sql
SELECT c.customer_id, c.first_name, c.last_name
FROM customers AS c
WHERE c.customer_id IN (SELECT customer_id FROM orders WHERE amount > 200);
```
<!--output-->
```text
 customer_id first_name last_name
           2        Sam    Foster
          14      Jules    Garcia
          39        Lou     Smith
          71       Nina     Evans
```

**(c) An existence condition**, with `EXISTS`: "the customers who have already bought in the shop". Here the subquery is **correlated**: it refers to the current row of the outer query (`customers.customer_id`).

```sql
SELECT COUNT(*) AS customers_seen_in_the_shop
FROM customers
WHERE EXISTS (SELECT 1 FROM orders AS o
              WHERE o.customer_id = customers.customer_id AND o.channel = 'Shop');
```
<!--output-->
```text
 customers_seen_in_the_shop
                         26
```

> 💡 **When should you prefer a join to a subquery?** Both often work. A simple rule: if you need columns from the other table in the result, **join**. If the other table only serves as a **filter** (existence, membership), **`EXISTS` / `IN`**. CTEs (5.3) will make nested queries much more readable.

### 5.2.7 The traps: `NULL` and dates

Two sources of error keep coming back in beginners' queries (and everyone else's): **missing** values (`NULL`), which follow a three-valued logic that intuition does not guess, and **dates**, which are text in disguise. This subsection deals with them one after the other.

#### `NULL`: neither zero nor empty text, but "**unknown**"

`NULL` means "**missing or unknown value**". It is not zero, and it is not empty text. And it follows a **three-valued** logic: true, false and *unknown*. Any comparison with `NULL` gives *unknown*: `NULL = NULL` is not true (are two unknowns equal? We do not know!), and `NULL <> 5` is not true either. And `WHERE` keeps only the rows that are **true**.

In our database, the `phone` column contains `NULL`s (the customer did not give a number). Let us count:

```sql
SELECT COUNT(*)                     AS customers,
       COUNT(phone)                 AS with_phone,
       SUM(phone IS NULL)           AS without_phone
FROM customers;
```
<!--output-->
```text
 customers  with_phone  without_phone
        80          65             15
```

`COUNT(*)` counts the 80 rows; `COUNT(phone)` ignores the `NULL`s and counts only 65. (In SQLite, `phone IS NULL` is 1 or 0, hence the sum.) The **right** way to test for a missing value is `IS NULL` (or `IS NOT NULL`). Here is what happens if you naively write `= NULL`:

```sql
SELECT COUNT(*) AS with_equals_null
FROM customers
WHERE phone = NULL;
```
<!--output-->
```text
 with_equals_null
                0
```

Result: **zero**, even though there are customers without a phone, and no error message. A second, sneakier trap: the **"different from" filter** that forgets the unknowns.

```sql
SELECT (SELECT COUNT(*) FROM customers WHERE phone <> '7725588')                   AS different,
       (SELECT COUNT(*) FROM customers WHERE phone <> '7725588' OR phone IS NULL)  AS different_or_unknown;
```
<!--output-->
```text
 different  different_or_unknown
        64                    79
```

Of the 80 customers, only one has the number `7725588`; so we would expect 79 "other" customers. The `<>` filter finds only **64**: the fifteen customers without a phone have vanished, because for them the condition is not "true" but "unknown". You have to add `OR phone IS NULL` explicitly.

Aggregate functions, for their part, **ignore** `NULL`s: `AVG(referrer_id)` averages only the referred customers (which makes no sense anyway, a number that identifies someone is not a quantity). To replace a `NULL` with a default value, use **`COALESCE`**, which returns its first non-empty argument:

```sql
SELECT customer_id, first_name, COALESCE(phone, '(not provided)') AS phone
FROM customers
LIMIT 4;
```
<!--output-->
```text
 customer_id first_name          phone
           1        Wes        7725588
           2        Sam (not provided)
           3       Adam (not provided)
           4       Anna (not provided)
```

Finally, the **most dangerous** trap in the chapter: `NOT IN` with a subquery that contains a `NULL`. Let us look for the customers who **have not referred anyone**, that is, whose number never appears in the `referrer_id` column:

```sql
SELECT (SELECT COUNT(*) FROM customers
        WHERE customer_id NOT IN (SELECT referrer_id FROM customers))                       AS naive,
       (SELECT COUNT(*) FROM customers
        WHERE customer_id NOT IN (SELECT referrer_id FROM customers WHERE referrer_id IS NOT NULL)) AS corrected,
       (SELECT COUNT(*) FROM customers AS c
        WHERE NOT EXISTS (SELECT 1 FROM customers AS f WHERE f.referrer_id = c.customer_id)) AS with_not_exists;
```
<!--output-->
```text
 naive  corrected  with_not_exists
     0         55               55
```

The naive version gives **zero** (so every customer has referred someone? That is absurd); the other two give 55. Why? The list `(SELECT referrer_id FROM customers)` contains `NULL`s (all the customers who were not referred). Now, `x NOT IN (a, b, NULL)` reads `x <> a AND x <> b AND x <> NULL`; the last term is *unknown*, so the whole thing is never true, whatever the value of `x`. The filter removes every row without the slightest warning.

> ⚠️ **Practical rule.** To express "is not in the other table", use **`NOT EXISTS`** (immune to `NULL`s) or `LEFT JOIN ... IS NULL`, or failing that add `WHERE col IS NOT NULL` in the subquery. Avoid `NOT IN (subquery)` on a column that may contain `NULL`s.

#### Dates

As we said in 5.1.4, SQLite stores dates as ISO 8601 text; you handle them with the functions `strftime`, `date` and `julianday`. The analyst's first reflex: **group by month**.

```sql
SELECT strftime('%Y-%m', order_date)  AS month,
       COUNT(*)                       AS orders,
       ROUND(SUM(amount))             AS revenue
FROM orders
GROUP BY month
ORDER BY month;
```
<!--output-->
```text
  month  orders  revenue
2025-01      16    996.0
2025-02      20   1168.0
2025-03      25   1687.0
2025-04      36   1843.0
2025-05      36   2314.0
2025-06      33   2491.0
2025-07      42   2571.0
2025-08      44   2435.0
2025-09      31   1713.0
2025-10      20   1272.0
2025-11      40   2284.0
2025-12      57   3325.0
```

`strftime('%Y-%m', ...)` extracts "year-month" (`%Y` year, `%m` month, `%d` day, `%w` day of the week, 0 = Sunday). We can see the seasonality: a low in January and February, a strong summer, a small dip in October, and the holiday peak in **December** (57 orders, \$3,325).

Other useful operations: `date('2025-12-31', '-90 days')` (subtract a duration), `julianday(d2) - julianday(d1)` (number of days between two dates).

```sql
SELECT date('2025-12-31', '-90 days')          AS ninety_days_ago,
       date('2025-03-15', 'start of month')    AS start_of_month,
       CAST(julianday('2025-12-31') - julianday('2025-01-01') AS INTEGER) AS days_elapsed;
```
<!--output-->
```text
ninety_days_ago start_of_month  days_elapsed
     2025-10-02     2025-03-01           364
```

> ⚠️ **Never use `date('now')` in an analysis that is meant to be reproducible.** `'now'` changes every day: your query will give a different result tomorrow, and nobody will be able to rerun it. In this book, "today's date" is **fixed** at **December 31, 2025** (the database's cutoff date). In a company, the cutoff date is passed as a parameter.

### 5.2.8 `CASE WHEN`: classify and cross-tabulate

`CASE WHEN` is SQL's "if... then... else". It is used to create **classes** from a numerical variable and, combined with `SUM`, to build **cross tabulations**. Here is the first use: splitting the orders by delivery time, to see whether customers who wait longer are less satisfied.

```sql
SELECT CASE WHEN delivery_days = 0 THEN '0 d (pickup)'
            WHEN delivery_days <= 3 THEN '1 to 3 d'
            WHEN delivery_days <= 6 THEN '4 to 6 d'
            ELSE '7 d or more' END      AS delivery_time,
       COUNT(*)                         AS orders,
       ROUND(AVG(satisfaction), 2)      AS mean_satisfaction
FROM orders
GROUP BY delivery_time
ORDER BY MIN(delivery_days);
```
<!--output-->
```text
delivery_time  orders  mean_satisfaction
 0 d (pickup)     114               4.49
     1 to 3 d      88               4.03
     4 to 6 d     156               3.76
  7 d or more      42               3.17
```

Satisfaction **falls steadily** with delivery time: from 4.49 for a pickup in the shop to 3.17 for a week or more. This is exactly the relationship we brought out with correlation in chapter 3, found again here with simple SQL aggregations. (As always, be careful not to jump to causality: shop pickup differs from online orders in many other ways.)

The second use, `SUM(CASE WHEN channel = 'Website' THEN amount ELSE 0 END)`, puts each channel in its own column: this is a **cross tabulation** (*pivot*). SQL has no universal command for it, and this trick is almost always enough.

> 📒 **Practice.** Workbook, chapter 5: applications 5.3 (the ten best customers), 5.4 (revenue by month and by channel) and 5.5 (dormant customers), exercises 5.2 to 5.7.

> ✅ **Key takeaways**
>
> - Writing order: `SELECT, FROM, JOIN, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT`. Execution order: `FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT`.
> - `WHERE` filters the **rows** (before grouping); `HAVING` filters the **groups** (after).
> - A **join** is a Cartesian product filtered by `foreign key = primary key`. `LEFT JOIN` keeps the rows with no match: it is the tool for finding "those who have never...".
> - `NULL` = "unknown": test it with `IS NULL`, never with `=`. `COUNT(col)` ignores `NULL`s. Beware of `NOT IN` when the list may contain a `NULL`.
> - Dates in ISO 8601, `strftime` to group, never `date('now')` in a reproducible analysis.
> - Use **parentheses** whenever `AND` and `OR` are mixed.
