# Chapter 5: Databases and SQL

> "Data almost never live in a CSV file.
> They live in a **database**, and to talk to it you need to know **SQL**."

So far, we have worked on a table that was ready to use, loaded into memory in a notebook. In a real company, that is almost never the case: orders, customers and stock are recorded in a **database**, often several million rows spread over dozens of linked tables. Before computing even a simple mean, you therefore have to **fetch** the information, **combine** it and **summarize** it. The language for this step is called **SQL** (*Structured Query Language*). It is more than fifty years old, it is everywhere, and it is one of the skills most in demand in job ads for data scientists and data analysts.

The good news: SQL reads almost like plain English, and a small number of ideas is enough to answer 90% of real questions.

## The path through this chapter

- **5.1 The relational model and database design**: why a database rather than a file? Tables, keys, relationships. We discover the shop's database (customers, products, orders, order lines).
- **5.2 SQL queries**: select, filter, sort, aggregate, **join** several tables, nest queries, and avoid the traps of `NULL` and dates.
- **5.3 Window functions and CTEs**: the tools of experienced analysts: rankings, running totals, moving averages, comparison with the previous row, queries that read step by step, recursive queries.
- **5.4 Normalization and schema design**: why data are split into several tables, how to do it properly (normal forms), then indexes and transactions.
- ➕ **5.5 Going further: NoSQL databases** (MongoDB, Redis): when and why to leave the relational model.

> 💡 **The common thread: the shop's database.** In chapter 3, we had a single table of 400 orders. Here, the owner steps up a gear: her **400 orders** (the file `data/orders.csv`, unchanged) are stored in a real database, next to the list of her **80 customers**, her **16 products** and the **details of each order**. Everything is simulated with a fixed seed: you will get exactly the same results as in the book.

> 🛠️ **Nothing to install.** We use **SQLite**, a complete database that fits in a simple file and already comes with Python (the `sqlite3` module). No server to configure, no password. The SQL you will learn here works, with small differences (which we point out), on PostgreSQL, MySQL, SQL Server, Oracle or BigQuery. The file `data/shop.db`, supplied with the book, contains the finished database: you can also open it with any graphical tool (DB Browser for SQLite, DBeaver...) or with the command `sqlite3 data/shop.db`.

> 🧭 **How to read the `sql` blocks.** Each query is followed by **its real output** (shortened to a few rows, with `LIMIT`). To run a query from Python and get the result as a pandas table (section 4.4), you write `pd.read_sql_query("SELECT ...", con)`, where `con` is the connection to the database: that is what the tool that builds this book does behind the scenes.

> 📒 **The workbook.** The guided applications and solved exercises for this chapter are in the volume's **Exercises and Applications Workbook**, chapter 5; the book points to them at the end of the sections.


## 5.1 The relational model and database design

> 💡 **Intuition.** A relational database is **a binder of tidy tables that talk to each other** through identification numbers (the *keys*). Instead of copying everything into one big table, you store each thing in **one single place**: customers in one table, products in another, orders in a third, and you link them with numbers.

### 5.1.1 Why not simply a CSV file?

The owner started with an Excel file. One day, she found herself with `orders_v3_FINAL.xlsx`, `orders_v3_FINAL_fixed.xlsx` and `orders_v3_REALLY_FINAL.xlsx`. In one of them, the customer "Leah Martin" lives in City F, in another in City G: which one is right? Nobody knows. The problems of a flat file are always the same:

| Problem | Example at the shop | What a database does |
|---|---|---|
| **Redundancy** | a customer's address is copied onto each of their 28 orders | it is stored **only once** |
| **Inconsistency** | two rows for the same customer give two different cities | impossible: a single customer row, referenced by a number |
| **Invalid data** | a satisfaction score of 7, a "Market" channel that does not exist | **constraints** reject the entry |
| **Volume** | 10 million rows: the file no longer opens | the database reads only what it needs (thanks to *indexes*, 5.4) |
| **Simultaneous access** | two employees edit the file at the same time: one overwrites the other | **transactions** handle concurrent access (5.4) |
| **Complex questions** | "the City F customers who bought jewelry two months in a row" | a language made for it: **SQL** |

A **DBMS** (*database management system*) is the software that guarantees all this. The most common ones: **PostgreSQL** and **MySQL** (open source, very widespread on the web), **SQL Server** and **Oracle** (large companies), **SQLite** (a database in a simple file, present in your phone, your browser and Python), **BigQuery**, **Snowflake**, **Redshift** (*cloud* data warehouses). They all speak SQL, with slight regional accents (*dialects*).

### 5.1.2 The relational model

The relational model dates from 1970 (Edgar F. Codd, at IBM). It fits in a few words.

- A **table** (or *relation*) represents one type of thing: customers, products...
- A **column** (or *attribute*) is a property of that thing: `first_name`, `city`...
- A **row** (or *record*, or *tuple*) is one specific thing: customer no. 1.
- Each column has a **type** (integer, text, date...).

Here are three of the shop's customers in table form:

| customer_id | first_name | last_name | city |
|---|---|---|---|
| 1 | Wes | Harris | City C |
| 2 | Sam | Foster | City A |
| 3 | Adam | Miller | City F |

> 📐 **Rigorous definition.** Let $D_1,\dots,D_p$ be sets called **domains** (for example $D_1=\mathbb N$ for the numbers, $D_2=$ character strings). A **relation** $R$ with **schema** $R(A_1:D_1,\dots,A_p:D_p)$ is a **finite subset** of the Cartesian product
> $$R\ \subseteq\ D_1\times D_2\times\cdots\times D_p .$$
> Two important consequences, often forgotten: (1) since $R$ is a **set**, its rows have **no duplicates and no order**: asking for "the first row" makes no sense unless you specify a sorting criterion; (2) each cell contains **a single value** from its domain (we will come back to this with the first normal form, 5.4).

**Keys.** This is where the magic happens.

- A **candidate key** is a minimal set of columns that identifies a row **without ambiguity**. In `customers`, `customer_id` is one. The pair (`first_name`, `last_name`) is not: we will see in 5.2.4 that our own database contains three "Leah Foster" in three different cities, and even two "Anna Evans" who both live in City B. A name is **never** a good identifier.
- The **primary key** (PK) is the candidate key chosen as the official identifier. It can be neither empty (`NULL`) nor repeated. By convention, we use a **number** with no meaning (a *surrogate key*): it never changes, even if the person moves or changes their name.
- A **foreign key** (FK) is a column that **references the primary key of another table**. In `orders`, the `customer_id` column designates the customer who placed the order. This is how tables "talk to each other".
- **Referential integrity** is the rule that follows: a foreign key can only contain values that **exist** in the referenced table. You cannot record an order from customer no. 9999 if there is no such customer.

> 💡 **The address book analogy.** In your phone, you do not copy all of a contact's details into every text message; you keep one card for "Carla" and you write to "Carla". The card is the row in `customers`, its number is the primary key, and each message carries a foreign key to it.

**Relationships between tables** come in three types, depending on the number of rows on each side:

- **One-to-many (1–N)**: a customer places **several** orders, but each order is placed by **only one** customer. The foreign key goes on the "many" side (`orders.customer_id`).
- **Many-to-many (N–N)**: an order contains **several** products, and a product appears in **several** orders. One foreign key is no longer enough: we create an **association table** (or *junction table*) that contains one row per pair (order, product). This is the `order_lines` table, which also carries the attributes of the link: `quantity` and `unit_price`.
- **One-to-one (1–1)**: rare; in practice, the two tables are often merged.

An amusing special case: the **self-referencing** relationship. The shop has a referral program: a customer may have been **referred by another customer**. The `customers` table therefore references itself (`referrer_id` points to `customer_id`). We will use it for recursive queries (5.3).

Here is the complete **schema** of our database. Each box is a table; the label **PK** marks a primary key, **FK** a foreign key. A line links each foreign key (the "N" side, many) to the primary key it references (the "1" side).

![Schema of the shop's database: five tables. A line links each foreign key (N) to the primary key it references (1). The order_lines table is the association table between orders and products.](figures/ch05-er-schema.png)

> 📐 **Relational algebra: the math behind SQL.** SQL queries are the translation of five operations on sets, which Codd described as early as 1970. Knowing them gives you a lasting understanding that goes beyond the differences in syntax between DBMSs:
>
> | Operation | Notation | Meaning | SQL equivalent |
> |---|---|---|---|
> | **Selection** | $\sigma_{\text{condition}}(R)$ | keep certain **rows** | `WHERE` |
> | **Projection** | $\pi_{A_1,\dots,A_k}(R)$ | keep certain **columns** | `SELECT col1, col2` |
> | **Cartesian product** | $R\times S$ | **all pairs** (one row of $R$, one row of $S$) | `CROSS JOIN` |
> | **Join** | $R\bowtie_{\text{cond}}S=\sigma_{\text{cond}}(R\times S)$ | the pairs that satisfy a condition | `JOIN ... ON` |
> | **Union / difference** | $R\cup S$, $R\setminus S$ | sets of rows | `UNION`, `EXCEPT` |
>
> The most important row is the **join**: it is a **filtered** Cartesian product. We will see it "for real" in 5.2.5: 80 customers × 400 orders = 32,000 pairs, of which only 400 are the "right" ones.


### 5.1.3 Creating tables: a small example, then the supplied database

A table is created with the `CREATE TABLE` statement, which lists the columns, their types and their rules; it is filled with `INSERT`. Here, on an empty temporary database, we create two tables from the schema above, with two products.

```python
import sqlite3

trial = sqlite3.connect(":memory:")                 # an empty database, in memory
trial.executescript("""
CREATE TABLE categories (category_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY, name TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(category_id),
    list_price REAL NOT NULL CHECK (list_price > 0));
INSERT INTO categories VALUES (1, 'Pottery');
INSERT INTO products VALUES (1, 'Decorative plate', 1, 45.0), (2, 'Ceramic bowl', 1, 18.0);
""")
print(trial.execute("SELECT name, list_price FROM products").fetchall())
```
<!--output-->
```text
[('Decorative plate', 45.0), ('Ceramic bowl', 18.0)]
```

Each line of `CREATE TABLE` is a direct translation of the schema: `PRIMARY KEY` for the primary key, `REFERENCES` for the foreign key, `NOT NULL` and `CHECK` for the rules (we go through them in 5.1.4). The file `data/shop.db`, **supplied with the book**, contains the complete database built in the same way, with its five tables. It was generated by the script `build/shop_db.py` from the file `data/orders.csv` of chapter 3, with a fixed seed: you will get exactly the same results as in the book. Rebuilding the whole database, step by step, is the subject of application 5.1 in the workbook.

| Table | Rows | Contents |
|---|---|---|
| `categories` | 4 | the product families (pottery, textiles, jewelry, cosmetics) |
| `products` | 16 | the catalog, with the list price |
| `customers` | 80 | the registered customers (14 of whom have never ordered), with their referrer if they have one |
| `orders` | 400 | the 400 orders from chapter 3, with a date and a customer added |
| `order_lines` | 693 | the details of each order, product by product |

The order lines are built so that the **sum** (quantity × price) for each order comes to **exactly** its amount. The price paid may differ from the list price, usually by a few percent (promotions, price changes during the year). This is why it is essential to **copy** the price into the order line instead of reading it again from the catalog: otherwise, a new list price would rewrite past sales.

A first look at the contents: how many rows per table, and a glimpse of the customers. (`SELECT *` means "all the columns" and `LIMIT 5` "only 5 rows"; the keyword `UNION ALL` stacks the results of several queries, we will come back to it.)

```sql
SELECT 'customers' AS "table", COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_lines', COUNT(*) FROM order_lines;
```
<!--output-->
```text
      table  row_count
  customers         80
     orders        400
order_lines        693
```

```sql
SELECT * FROM customers LIMIT 5;
```
<!--output-->
```text
 customer_id first_name last_name   city signup_date   phone referrer_id
           1        Wes    Harris City C  2024-12-14 7725588        None
           2        Sam    Foster City A  2024-12-16     NaN        None
           3       Adam    Miller City F  2024-12-16     NaN        None
           4       Anna     Brown City A  2024-12-18     NaN        None
           5       Anna    Miller City A  2024-12-30 7402250        None
```

Notice the `referrer_id` column: empty for most customers (it is a `NULL`), but when it is filled in, it contains the number of another customer. The empty `phone` of some customers is also a `NULL`: it has a few surprises in store for us in 5.2.7.

Now let us read together the lines of the first four orders, because this table is the heart of the database:

```sql
SELECT * FROM order_lines WHERE order_id <= 4;
```
<!--output-->
```text
 order_id  product_id  quantity  unit_price
        1           1         1       44.80
        2          10         1       34.50
        3           2         1       17.84
        3           3         1       64.42
        3          13         1        5.94
        4          11         1       15.57
        4          14         1       14.53
```

Order no. 1 has an amount of \$44.80 in the `orders` table: a single line here, product no. 1, one unit at \$44.80. Order no. 3 has an amount of \$88.20: three lines, three different products, one unit of each (17.84 + 64.42 + 5.94 = 88.20). The `orders` table does **not** say what is in the basket; `order_lines` does. This division is the mark of a good database.

> 🧪 **Why a two-column primary key?** In `order_lines`, the primary key is the **pair** (`order_id`, `product_id`): the same order cannot contain the same product twice on two separate lines; if the customer takes three, we write `quantity = 3`. This is a **composite key**.

### 5.1.4 Types and constraints: the database defends itself

Look at the `CREATE TABLE` statements again. Besides names and types, they contain **constraints**: rules that the database enforces **by itself**.

| Constraint | Example in our schema | Effect |
|---|---|---|
| `PRIMARY KEY` | `customer_id INTEGER PRIMARY KEY` | unique, non-empty identifier |
| `NOT NULL` | `first_name TEXT NOT NULL` | the value is required |
| `UNIQUE` | `name TEXT NOT NULL UNIQUE` (categories) | no duplicates |
| `CHECK` | `satisfaction BETWEEN 1 AND 5` | the value must satisfy a condition |
| `REFERENCES` | `customer_id ... REFERENCES customers(customer_id)` | foreign key (referential integrity) |

Let us see them at work by trying to record **absurd** data:

```python
attempts = {
    "unknown customer":   "INSERT INTO orders VALUES (9001, 9999, '2025-06-01', 'Website', 50, 2, 4)",
    "unknown channel":    "INSERT INTO orders VALUES (9002, 1, '2025-06-01', 'Market', 50, 2, 4)",
    "score of 7 out of 5": "INSERT INTO orders VALUES (9003, 1, '2025-06-01', 'Website', 50, 2, 7)",
    "missing first name": "INSERT INTO customers VALUES (500, NULL, 'Test', 'City H', '2025-06-01', NULL, NULL)",
}
for label, query in attempts.items():
    try:
        con.execute(query)
    except sqlite3.IntegrityError as error:
        print(f"{label:19s} -> rejected: {error}")
```
<!--output-->
```text
unknown customer    -> rejected: FOREIGN KEY constraint failed
unknown channel     -> rejected: CHECK constraint failed: channel IN ('Social', 'Website', 'Shop')
score of 7 out of 5 -> rejected: CHECK constraint failed: satisfaction BETWEEN 1 AND 5
missing first name  -> rejected: NOT NULL constraint failed: customers.first_name
```

Each piece of absurd data is **rejected with a clear message**, and the tables stay intact (the database keeps its 400 orders). This is the big difference from an Excel sheet, where nothing stops you from typing "seven" in the scores column. A well-designed database makes entry errors **impossible** instead of letting them slip in and silently distort an analysis.

> ⚠️ **SQLite peculiarities (good to know).** (1) SQLite enforces foreign keys only if you ask it to with `PRAGMA foreign_keys = ON` (the build script turns it on; with the supplied file, you must run it on every connection, because this setting is not stored in the file). Other DBMSs always enforce them. (2) SQLite is "flexible" about types: it would accept text in an integer column. PostgreSQL is strict. (3) SQLite has **no date type**: dates are stored as text in **ISO 8601** format (`'2025-06-01'`, year-month-day). This format has the advantage that **alphabetical order is chronological order**, so dates can be compared and sorted correctly as text. Never use `'06/01/2025'`: alphabetical sorting would give nonsense.

> ⚠️ **What about money?** We store amounts as `REAL` (floating-point numbers) for simplicity. In production, this is a **bad idea**: in chapter 1 (numerical analysis, 1.5), we saw that $0.1+0.2\neq0.3$ in binary. The right choices are an exact decimal type (`NUMERIC` / `DECIMAL`), or **integers** expressed in the smallest unit: in **cents**, \$44.80 is recorded as `4480`. The accountants will thank you.

### 5.1.5 SQL on a CSV file: import in five lines

One last practical remark. You will not always have a ready-made database: often, you will be sent a CSV. The pandas library can load it into SQLite in one go, and you can then use SQL on it: very handy for complicated aggregations or for practice.

```python
import pandas as pd

con_csv = sqlite3.connect(":memory:")                           # a temporary, empty database
pd.read_csv("data/orders.csv").to_sql("orders_csv", con_csv, index=False)
query = """SELECT channel, COUNT(*) AS orders, ROUND(AVG(amount), 2) AS average_order
           FROM orders_csv GROUP BY channel ORDER BY average_order DESC"""
print(pd.read_sql_query(query, con_csv))
```
<!--output-->
```text
   channel  orders  average_order
0     Shop     114          74.81
1  Website     148          59.50
2   Social     138          49.01
```

We find the counts per channel from chapter 3 (114 orders in the shop, 148 on the website, 138 on social media) and, as a bonus, the average order values: the shop has the most generous baskets. Notice the difference from the real database: here the table was **guessed** by pandas (no key, no constraint: application 5.2 in the workbook examines it), whereas our shop database was **designed**. A quick import is fine for exploring; a designed database is essential for working with others and over time.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 (rebuild the database) and 5.2 (import a CSV and give it a real schema), exercise 5.1.

> ✅ **Key takeaways**
>
> - A relational database stores each piece of information **in one single place**, in **tables** linked by **keys** (primary, foreign).
> - **Constraints** (`NOT NULL`, `CHECK`, `REFERENCES`...) enforce the business rules **automatically**.
> - A **many-to-many** relationship goes through an **association table** (`order_lines`).
> - SQL queries translate **relational algebra**: selection, projection, Cartesian product, join (= filtered product), union.
> - Dates: ISO 8601 format, as text. Money: exact decimals or integers (cents), never floats in production.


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


## 5.4 Normalization and schema design

> 💡 **Intuition.** Why did we split the shop's data into five tables, instead of a single big one, as in Excel? Because a single table **repeats** the same information (a customer's city appears on each of their orders), and **everything that is repeated ends up contradicting itself**. **Normalization** is the method of storing each fact **only once**, in its proper place. This section explains *why* the schema of 5.1 is good, and gives you the method to design one yourself. We will end with two topics of **performance and reliability**: indexes and transactions.

### 5.4.1 The problem: the big single sheet

Suppose the owner had kept her spreadsheet habit: **a single sheet** with one row per item sold, containing everything we know about the order, the customer and the product. Let us build this sheet for the **first eight orders**, by gluing the five tables of 5.1 together with joins (to do so, we create in the database some working tables prefixed with `ex_`, which are deleted at the end of the section).


Here is an extract from the sheet: the rows of customers no. 3 and no. 5 (only a few columns, to fit the width).

```sql
SELECT order_id, product_id, customer_id, first_name, city, product_name, category_name, quantity
FROM ex_sheet
WHERE customer_id IN (3, 5)
ORDER BY order_id, product_id;
```
<!--output-->
```text
 order_id  product_id  customer_id first_name   city          product_name category_name  quantity
        3           2            3       Adam City F          Ceramic bowl       Pottery         1
        3           3            3       Adam City F     Hand-painted vase       Pottery         1
        3          13            3       Adam City F        Olive oil soap     Cosmetics         1
        5           8            5       Anna City A     Embroidered pouch      Textiles         2
        5           9            5       Anna City A           Silver ring       Jewelry         1
        5          15            5       Anna City A              Body oil     Cosmetics         1
        8           4            5       Anna City A Large serving platter       Pottery         2
        8           5            5       Anna City A          Cotton throw      Textiles         1
```

Look at customer no. 5, Anna Miller: she appears on **five rows**, and her city "City A" is written five times. The same goes for product no. 9 (Silver ring) and its category "Jewelry". This redundancy causes three kinds of problems, called **anomalies**.

**1. Update anomaly.** Anna moves to City G. The owner's employee corrects only **one** row out of five (and forgets the others):

```sql
UPDATE ex_sheet SET city = 'City G'
WHERE customer_id = 5 AND order_id = 8 AND product_id = 5;
```

```sql
SELECT customer_id, first_name, last_name, city, COUNT(*) AS row_count
FROM ex_sheet
WHERE customer_id = 5
GROUP BY customer_id, first_name, last_name, city;
```
<!--output-->
```text
 customer_id first_name last_name   city  row_count
           5       Anna    Miller City A          4
           5       Anna    Miller City G          1
```

Two cities for the same person: we no longer know which one is true. This is exactly the story of "Leah Martin" in 5.1.1. In our real database, this mistake is **impossible**: a customer's city is written in only one place.

> ⚠️ **An inconsistency does not go away by itself.** Even a `SELECT DISTINCT customer_id, city` cannot "choose" the right city: it returns both. Contradictory duplicates are **genuinely** wrong information, which only a human can settle. Let us restore the original city for what follows, with a reverse `UPDATE`.


**2. Insertion anomaly.** The owner wants to add a new product to the catalog, not yet sold. Impossible: the sheet has room only for *order lines*, and the primary key requires an order number. The database answers: `NOT NULL constraint failed: ex_sheet.order_id`.


(And if we removed the constraint, we would have a row full of holes.)

**3. Deletion anomaly.** Which products appear on only **one** row of the sheet? For those, deleting that row (for example because the order is canceled) would erase **every trace of the product**: its name, its category, its list price.

```sql
SELECT product_id, product_name, list_price, MIN(order_id) AS only_order
FROM ex_sheet
GROUP BY product_id
HAVING COUNT(*) = 1
ORDER BY product_id;
```
<!--output-->
```text
 product_id          product_name  list_price  only_order
          1      Decorative plate        45.0           1
          3     Hand-painted vase        65.0           3
          4 Large serving platter        38.0           8
         10               Pendant        35.0           2
         11       Beaded bracelet        15.0           4
         13        Olive oil soap         6.0           3
         14         Scented water        14.0           4
         15              Body oil        24.0           5
```

Canceling order no. 5 would make the body oil disappear from the catalog: we meant to delete *a sale* and we lost *a product*.

In short: in a table, **every fact must be about a single subject**. A customer, a product, an order and a sale are four different subjects; mixing them in the same table causes these three anomalies.

### 5.4.2 Functional dependencies: the theory behind normalization

> 📐 **Definition.** In a table $R$ with attributes $A$, we say that $X$ **functionally determines** $Y$, written $X\to Y$ (with $X,Y\subseteq A$), if two rows with the **same value of $X$** **necessarily have the same value of $Y$**:
> $$\forall\,t_1,t_2\in R,\quad t_1[X]=t_2[X]\ \Longrightarrow\ t_1[Y]=t_2[Y].$$
> Examples in our sheet: `customer_id` $\to$ `city` (a customer has only one city); `product_id` $\to$ `list_price`; but **not** `city` $\to$ `customer_id` (several customers live in City A).

A primary key is a special case: $K$ is a **key** of $R$ if $K\to A$ (it determines *all* the columns) and if no proper subset of $K$ does so (minimality).

Functional dependencies obey three rules, **Armstrong's axioms** (1974), which let us deduce others from them:

1. **Reflexivity**: if $Y\subseteq X$, then $X\to Y$ (trivial).
2. **Augmentation**: if $X\to Y$, then $XZ\to YZ$ for every $Z$.
3. **Transitivity**: if $X\to Y$ and $Y\to Z$, then $X\to Z$.

The **closure** $X^+$ of a set of attributes is the set of everything it determines, directly or by transitivity. You compute it by starting from $X$ and adding the determined attributes for as long as you can. Let us apply this to our sheet. The dependencies we believe to be true (the shop's business rules) are the following five:

| Dependency | Meaning |
|---|---|
| `order_id` → `order_date`, `customer_id` | an order has one date and one customer |
| `customer_id` → `first_name`, `last_name`, `city` | a customer has one name and one city |
| `product_id` → `product_name`, `category_id`, `list_price` | a product has one name, one category, one price |
| `category_id` → `category_name` | a category has one name |
| (`order_id`, `product_id`) → `quantity`, `unit_price` | a line is identified by the pair |

For the closure, the algorithm is a fixed-point one: start from $X$, and as long as a dependency whose left-hand side is already included brings new attributes, add them. (A short program runs it behind the scenes on the sheet.)


Before using it, let us check that these dependencies are **respected by the data** in the sheet: for each dependency $X\to Y$, no group of rows with the same $X$ may contain two different values of $Y$.


The test confirms that the five dependencies are respected; the two "false" dependencies (`city` $\to$ `customer_id`, `order_id` $\to$ `unit_price`) are **contradicted** by the data, as expected. Note the logical subtlety: a dataset can only **refute** a dependency (one pair of rows is enough), never **prove** it; only knowledge of the business ("a customer has only one default delivery city") can assert it.

Now let us compute some closures and look for the key of the sheet. The closure of {`customer_id`} is {`customer_id`, `first_name`, `last_name`, `city`}; that of {`order_id`} adds the date and the customer (`order_date`, `customer_id`) and, by transitivity, the customer's `first_name`, `last_name` and `city`. The only candidate key is the pair (`order_id`, `product_id`):


The only key is the pair (`order_id`, `product_id`): the primary key we had declared. The calculation also explains where the anomalies come from: many attributes depend on only **part** of the key (`first_name`, `city`... depend on `order_id` alone; `product_name`, `list_price`... on `product_id` alone), or on an attribute that is not the key (`city` depends on `customer_id`, which depends on `order_id`). We have found the source of the trouble. Now we have to cure it.

### 5.4.3 The first three normal forms

**Normal forms** are levels of "cleanliness" of a schema, each level removing one type of redundancy. Remember the phrase that sums up the first three, in the spirit of the oath a witness takes in court: *every attribute depends on **the key, the whole key, and nothing but the key*** ("so help me Codd").

| Form | Requirement | Anomaly avoided |
|---|---|---|
| **1NF** | each cell contains **a single value** (atomic); no lists and no repeated columns | cells like "Plate; Throw" |
| **2NF** | 1NF **and** no attribute depends on **part** of the key (relevant when the key is composite) | product information repeated on every sale |
| **3NF** | 2NF **and** no non-key attribute depends on **another non-key attribute** (no transitive dependency) | the customer's city copied because `customer_id` determines `city` |

**1NF.** If the owner had written the basket in a single cell (`items = "Cotton throw; Embroidered pouch"`), she could neither have counted the sales per product nor joined them to the catalog: you cannot join on a piece of text. The solution is **one row per item**: that is what our sheet does, so it is already in 1NF (and we would have had the same problem with columns `product1`, `product2`, `product3`).

**2NF.** The key of the sheet is composite (`order_id`, `product_id`). But the product information depends only on `product_id`, and the order information only on `order_id`: these are **partial dependencies**. So we split: each group of attributes goes into a table whose key is the attribute that determines it.

```sql
CREATE TABLE ex_lines AS
SELECT order_id, product_id, quantity, unit_price FROM ex_sheet;

CREATE TABLE ex_orders AS
SELECT DISTINCT order_id, order_date, customer_id, first_name, last_name, city FROM ex_sheet;

CREATE TABLE ex_products AS
SELECT DISTINCT product_id, product_name, category_id, category_name, list_price FROM ex_sheet;
```

(`DISTINCT` removes the duplicates: each order and each product is now written only once.) Redundancy has already dropped sharply, but it has not disappeared: in `ex_orders`, Anna's city is still written for **each** of her orders (no. 5 and no. 8). The cause: `order_id` $\to$ `customer_id` $\to$ `city`: this is a **transitive dependency**.

**3NF.** We extract whatever depends on a non-key attribute into its own table: the customers (key `customer_id`) on one side, the categories (key `category_id`) on the other.

```sql
CREATE TABLE ex_customers AS
SELECT DISTINCT customer_id, first_name, last_name, city FROM ex_orders;

CREATE TABLE ex_categories AS
SELECT DISTINCT category_id, category_name FROM ex_products;

CREATE TABLE ex_orders3 AS
SELECT DISTINCT order_id, order_date, customer_id FROM ex_orders;

CREATE TABLE ex_products3 AS
SELECT DISTINCT product_id, product_name, category_id, list_price FROM ex_products;
```

Let us count the rows of each table to see the difference (the count is done behind the scenes): the big 16-row sheet becomes five tables: 16 order lines, 8 orders, 7 customers, 12 products and 4 categories.


The big sheet has become five small tables: exactly the structure of 5.1! Normalization is what led to our schema, and drawing the entities first (5.1.2) would have given the same result faster. The anomalies have disappeared: changing Anna's city takes **a single** `UPDATE` on **a single** row; adding a product to the catalog is a simple `INSERT` into `products`; deleting a sale leaves the product and the customer intact.

> 💡 **The safety test: "decompose without losing anything".** Splitting a table into several must not **lose information**. Let us check that, if we glue the pieces back together with joins, we recover **exactly** the original sheet, no more and no less. We rejoin the five small tables (5.2.5) and compare in both directions with `EXCEPT`: the rebuilt rows missing from the sheet, then the reverse (the check is run behind the scenes).


The check returns zero and zero: the decomposition is **lossless**. (And thanks to the remark in 5.4.1 about Anna's city, we took care to repair the sheet before splitting it: normalizing data that are **already contradictory** would have faithfully copied the contradiction into the `ex_customers` table, with two rows for the same customer. A normalized schema makes *new* inconsistencies impossible, for example by declaring `customer_id` the primary key of `customers`, but it does not repair the old ones.)

> 📐 **Why lossless decomposition works (Heath's theorem).** Let $R(X,Y,Z)$ be a table with the dependency $X\to Y$. Then $R=\pi_{X,Y}(R)\bowtie\pi_{X,Z}(R)$. *Proof.* The inclusion $R\subseteq\pi_{XY}(R)\bowtie\pi_{XZ}(R)$ is obvious (every row is recovered by gluing its own pieces back together). Conversely, let $(x,y,z)$ be in the join: $(x,y)$ comes from a row $(x,y,z')\in R$ and $(x,z)$ from a row $(x,y',z)\in R$. These two rows have the **same value $x$**, so, since $X\to Y$, the **same value $y=y'$**. The row $(x,y',z)=(x,y,z)$ is therefore in $R$. $\square$ Without the dependency, the join could manufacture **false rows**: that is the trap of decomposing "by feel".

To finish cleanly, our working tables are deleted behind the scenes (so that the database goes back to being that of 5.1).


### 5.4.4 Go further, or stop earlier?

**Boyce-Codd normal form (BCNF)** strengthens 3NF: for *every* non-trivial dependency $X\to Y$, $X$ must contain a key (it is then called a *superkey*). In practice, 3NF is almost always enough, and a schema in 3NF is often already in BCNF. There are higher forms (4NF, 5NF) for rarer cases.

**But beware: "more normalized" is not always "better".** A normalized schema is ideal for **recording** data (*transactional* systems, known as **OLTP**: cash register, sales website, bookings): little redundancy, safe updates. For **analysis** (**OLAP** systems: data warehouses, dashboards), however, the analyst has to join five tables for the slightest question, which is slow and tedious. So data warehouses are deliberately **denormalized**, for example with a **star schema**: in the center, a large **fact** table (the sales: one row per item sold, with amounts and keys), and around it small **dimension** tables (customer, product, date) that describe the context. Our `order_lines` surrounded by `orders`, `products` and `customers` already looks like a star.

A practical rule: **normalize to write, denormalize to read**. Until you build a warehouse, a **view** gives the analyst a ready-made "big table" without duplicating the data: a view is a **query saved under a name**, which you query like a table.

```sql
CREATE VIEW v_sales AS
SELECT l.order_id, o.order_date, o.channel, o.satisfaction,
       c.customer_id, c.city,
       cat.name AS category, p.name AS product,
       l.quantity, l.unit_price, l.quantity * l.unit_price AS line_amount
FROM order_lines AS l
JOIN orders     AS o   ON o.order_id     = l.order_id
JOIN customers  AS c   ON c.customer_id  = o.customer_id
JOIN products   AS p   ON p.product_id   = l.product_id
JOIN categories AS cat ON cat.category_id = p.category_id;
```

```sql
SELECT category, channel, ROUND(SUM(line_amount)) AS revenue
FROM v_sales
GROUP BY category, channel
ORDER BY category, channel;
```
<!--output-->
```text
 category channel  revenue
Cosmetics    Shop    878.0
Cosmetics  Social   1099.0
Cosmetics Website   1170.0
  Jewelry    Shop   2256.0
  Jewelry  Social   1914.0
  Jewelry Website   2836.0
  Pottery    Shop   2397.0
  Pottery  Social   2143.0
  Pottery Website   2410.0
 Textiles    Shop   2997.0
 Textiles  Social   1607.0
 Textiles Website   2390.0
```

A query that used to need four joins now fits in four lines, and the view can evolve (change its definition) without the analysts having to change their queries.

### 5.4.5 Indexes: finding a row without reading everything

When you write `WHERE customer_id = 2`, how does the database find that customer's orders? Without help, it has to **read every row** of the table, one by one (a *full scan*). With 400 rows, it is instantaneous; with 100 million, it is unbearable. An **index** is a separate, sorted structure, comparable to the **alphabetical index at the back of a book**: instead of leafing through the whole volume to find "Chi-square", you look in the index, which points to the right page. Technically it is most often a **B-tree**: you find one value among $N$ in about $\log_2 N$ comparisons instead of $N$.

For $N=500{,}000$, that is $\log_2 N\approx19$ comparisons against 500,000: a factor of **more than 25,000**. You can ask the database **how it intends to run** a query, with `EXPLAIN QUERY PLAN` (the first tool of an analyst who cares about performance):

```sql
-- Ask the database how it intends to run the query, then create the index:
EXPLAIN QUERY PLAN SELECT * FROM orders WHERE customer_id = 2;
CREATE INDEX idx_orders_customer ON orders(customer_id);
```

```text
Before the index:
   SCAN orders
After CREATE INDEX:
   SEARCH orders USING INDEX idx_orders_customer (customer_id=?)
Search by primary key (automatic index):
   SEARCH orders USING INTEGER PRIMARY KEY (rowid=?)
Filter on a column with no index:
   SCAN orders
```

`SCAN` means "read the whole table"; `SEARCH ... USING INDEX` means "search through the tree". The primary key is **always** indexed automatically; foreign keys usually are not, which is why unindexed foreign keys are a classic cause of slowness. The filter on `amount` is still a `SCAN`: no index helps it.

To measure the gain "for real", we build behind the scenes a table of **500,000 rows** (with a recursive CTE, 5.3.6) and time the same search before and after an index (application 5.9 in the workbook repeats the experiment step by step). The exact durations depend on your machine; so we display only the **speedup factor**, rounded down to a power of ten, so that the result stays the same from one run to the next.

```text
rows in the table: 500000
speedup of at least: 100 times
```

On our machine, the gain exceeds a factor of one hundred (and the displayed precision is deliberately coarse, to stay reproducible): this is why indexes are **the** first optimization. But they are not free: an index takes up space, and it must be **updated on every insertion or change**, which slows down writing. Rule of use: index the columns **often used in a `WHERE` or a `JOIN`** (especially foreign keys), and do not index everything in sight. Finally, note that indexes can change the **time** a query takes, **never its result**.

### 5.4.6 Transactions: all or nothing

Recording an order takes several writes: a row in `orders`, then one row per item in `order_lines` (and, in a real system, the stock update). What happens if the power goes out **between** two of these writes? We would have an order **without** items: an inconsistent database. A **transaction** groups several operations into an **indivisible** block: either they all succeed (`COMMIT`), or none has any effect (`ROLLBACK`). The guarantees of a transaction are summed up by the acronym **ACID**:

| Letter | Guarantee | Meaning |
|---|---|---|
| **A**tomicity | all or nothing | if one step fails, everything is undone |
| **C**onsistency | the rules always hold | the constraints (keys, `CHECK`) are respected before and after |
| **I**solation | no interference | two simultaneous transactions do not see each other's intermediate states |
| **D**urability | it is final | once committed, the change survives a crash |

Let us see atomicity in action. We try to record an order whose **second** step fails (a product no. 999 that does not exist):

```python
def order_count():
    return con.execute("SELECT COUNT(*) FROM orders").fetchone()[0]

print("before:", order_count(), "orders")
try:
    with con:                                   # opens a transaction; automatic ROLLBACK on an exception
        con.execute("INSERT INTO orders VALUES (9001, 1, '2025-12-31', 'Website', 80, 3, 5)")
        print("during the transaction:", order_count(), "orders (the new one is visible to us)")
        con.execute("INSERT INTO order_lines VALUES (9001, 999, 1, 80)")   # nonexistent product: failure
except sqlite3.IntegrityError as error:
    print("failure:", error)
print("after :", order_count(), "orders")
```
<!--output-->
```text
before: 400 orders
during the transaction: 401 orders (the new one is visible to us)
failure: FOREIGN KEY constraint failed
after : 400 orders
```

Order no. 9001, although properly inserted in step 1, has **disappeared**: the failure of step 2 undid the whole transaction. Without a transaction, we would have kept a ghost order with no items. In the `with con:` block, Python triggers a `COMMIT` if all goes well, and a `ROLLBACK` at the first exception.

> 🧪 **Why isolation matters.** Two cashiers record the sale of the last copy of a vase at the same time. Without isolation, each reads "stock = 1", each sells, and the stock falls to −1. With an isolated transaction, the second one waits (or fails) and reads "stock = 0". DBMSs offer several **isolation levels**, from the loosest to the strictest, with a trade-off between safety and speed; the details go beyond this chapter, but remember that relational databases handle for you a problem that CSV files ignore completely.

> 📒 **Practice.** Workbook, chapter 5: application 5.9 (measure the gain from an index), exercise 5.11 (functional dependencies and decomposition into 3NF).

> ✅ **Key takeaways**
>
> - A table that mixes several subjects causes update, insertion and deletion **anomalies**.
> - A **functional dependency** $X\to Y$ says that $X$ determines $Y$. The closure $X^+$ lets you find the **keys**. Data can **refute** a dependency, not prove it.
> - **1NF**: atomic cells. **2NF**: nothing depends on part of the key. **3NF**: nothing depends on a non-key attribute. The phrase: "the key, the whole key, and nothing but the key".
> - A decomposition must be **lossless** (Heath's theorem). Normalizing does not repair data that are already contradictory.
> - **Normalize to write, denormalize to read** (OLTP versus OLAP, star schema, views).
> - An **index** speeds up searches (from $N$ to $\log N$ comparisons) at the cost of space and slower writes; `EXPLAIN QUERY PLAN` shows whether the database reads everything (`SCAN`) or uses the index (`SEARCH`).
> - A **transaction** is an "all or nothing" block (ACID).


## 5.5 ➕ Going further: NoSQL databases (MongoDB, Redis)

> 🧭 **Optional section.** The rest of the book does not depend on this section. It gives you the map of the territory "beyond relational", useful if you read job ads (MongoDB, Redis, Cassandra and Neo4j are often mentioned) or if a project one day puts you in front of one of these databases.

> ⚠️ **Honesty about execution.** MongoDB and Redis are **servers** that are not installed in the environment used to build this book. The commands meant for them are therefore marked **not run**: they have no output, and we do not claim to have seen one. Instead, we reproduce their **logic** with Python and JSON, which we do run, so that you can see *what* the data and the queries *look like*.

> 💡 **Intuition.** "NoSQL" stands for "*Not only SQL*". It is not *one* model, but a family of databases born in the 2000s at web giants (Google, Amazon, Facebook), whose needs were poorly served by relational databases: **billions** of records spread over **hundreds of machines**, data of **varied shapes** that change all the time, response times of **a few milliseconds**.

### 5.5.1 Why leave the relational model?

The relational model is excellent, but it has its costs: the **schema is rigid** (adding a field to a table of 10 billion rows is a heavy operation), **joins are expensive** when the data are spread over several machines, and the **ACID guarantees** (5.4.6) slow things down. NoSQL databases make different trade-offs. There are four main families:

| Family | Idea | Examples | Typical use case |
|---|---|---|---|
| **Key–value** | a huge dictionary: you retrieve a value by its key, very fast | **Redis**, DynamoDB | cache, shopping carts, sessions, counters, leaderboards |
| **Documents** | nested JSON documents, of free form | **MongoDB**, CouchDB | catalogs, profiles, content, semi-structured data |
| **Wide columns** | giant distributed tables, very fast writes | Cassandra, HBase | logs, sensor readings, histories |
| **Graphs** | nodes and relationships as first-class citizens | Neo4j | social networks, recommendations, fraud detection |

> 📐 **The CAP theorem (Brewer, 2000; proved by Gilbert and Lynch, 2002).** In a data system **distributed** over several machines, you cannot guarantee the following three properties at the same time: **C**onsistency (all readers see the latest write), **A**vailability (every request receives a response), and **P**artition tolerance (the system keeps working when the network between machines is cut). Since network cuts **do happen** (you cannot rule them out), you have to choose when one occurs: **consistency** (refuse to answer rather than give out-of-date data) or **availability** (answer, even if the data are slightly old: this is called *eventual consistency*). Classic relational databases lean toward consistency; many NoSQL databases, toward availability. Neither is "better" or "worse": it is a **design choice** that depends on the application (a bank transfer requires consistency; the number of "likes" on a post can be approximate for a few seconds).

### 5.5.2 Document databases: the example of MongoDB

In a document database, an order is not spread over several tables: it is **a single JSON document** that contains everything (the customer, the lines), **nested**. Here, built from our relational database (by a short program run behind the scenes; application 5.10 in the workbook goes through it), is the document for order no. 3, the one with three lines in 5.1.3:


```text
400 documents; the third one:
{"_id": 3, "date": "2025-01-04", "channel": "Social", "amount": 88.2,
 "customer": {"id": 3, "name": "Adam Miller", "city": "City F"},
 "lines": [{"product": "Ceramic bowl", "category": "Pottery", "quantity": 1, "price": 17.84},
           {"product": "Hand-painted vase", "category": "Pottery", "quantity": 1, "price": 64.42},
           {"product": "Olive oil soap", "category": "Cosmetics", "quantity": 1, "price": 5.94}]}
```

This document **contains everything needed** to display the order: no join to make, a single read is enough. This is the central argument for document databases: what is read together is stored together. You query them with filters on the fields, including inside nested lists. Here is "the orders of at least \$100 that contain a piece of jewelry", first the MongoDB way (filters are described with documents):

```javascript
// Not run: requires a MongoDB server.
db.orders.countDocuments({
  amount: { $gte: 100 },
  "lines.category": "Jewelry"
})
```

A short Python program (run behind the scenes) applies the same logic, a filter on the nested fields, to our documents; let us compare its result with the **relational** answer (the SQL join of 5.2) to check that we do get the same thing:

```text
document version (Python)  : 27
relational version (SQL)   : 27
```

Same result, two philosophies: in one, you **rebuild** the links when reading (join); in the other, you **pre-assembled** them when writing (nesting).

Note that you do not even need to leave SQLite to play with documents: it can store JSON in a text column and query it with the functions `json_extract` and `json_each`. So can PostgreSQL (with the `jsonb` type), which allows a mix of both worlds. Let us put the 400 documents in a table `ex_docs` (one column of JSON text) and query it.


```sql
SELECT json_extract(doc, '$.channel')                      AS channel,
       COUNT(*)                                            AS orders,
       ROUND(AVG(json_extract(doc, '$.amount')), 2)        AS average_order
FROM ex_docs
GROUP BY channel
ORDER BY channel;
```
<!--output-->
```text
channel  orders  average_order
   Shop     114          74.81
 Social     138          49.01
Website     148          59.50
```

We find the average order values per channel from 5.2.4 again. (`'$.channel'` is a *path* inside the document; `$.customer.city` would reach a nested field.) The same jewelry question, with `json_each`, which "unfolds" the list of lines:

```sql
SELECT COUNT(*) AS jewelry_orders_over_100
FROM ex_docs
WHERE json_extract(doc, '$.amount') >= 100
  AND EXISTS (SELECT 1 FROM json_each(ex_docs.doc, '$.lines') AS l
              WHERE json_extract(l.value, '$.category') = 'Jewelry');
```
<!--output-->
```text
 jewelry_orders_over_100
                      27
```

For a full aggregate, MongoDB uses a **pipeline** of steps that follow one another (the same spirit as the CTEs of 5.3):

```javascript
// Not run: revenue and number of orders per channel, for orders of $100 and above.
db.orders.aggregate([
  { $match: { amount: { $gte: 100 } } },
  { $group: { _id: "$channel", revenue: { $sum: "$amount" }, orders: { $sum: 1 } } },
  { $sort: { revenue: -1 } }
])
```

**The other side of the coin: redundancy.** Each document contains the customer's city. How many documents would have to be changed if Sam Foster (customer no. 2) moved? A count run behind the scenes gives the answer:


**Twenty-three documents** (as many as this customer's orders)! This is exactly the update anomaly of 5.4.1: by choosing **nesting**, you accept **redundancy**, and it is up to the application to manage it. In the world of documents, you decide case by case what to nest (what is read together and rarely changes) and what to reference (what changes often). No model is free.

### 5.5.3 Key–value databases: the example of Redis

**Redis** is the simplest of models: a giant dictionary **in memory** (hence extremely fast: hundreds of thousands of operations per second). You store values under a key: `SET key value`, `GET key`. It also offers practical types: counters, lists, sets, **sorted sets** (leaderboards). Here are a few typical commands for an online shop:

```bash
# Not run: requires a Redis server.
redis-cli SET cart:2 '{"items": 3, "total": 88.2}' EX 3600         # customer 2's cart, expires in 1 hour
redis-cli GET cart:2
redis-cli INCR visits:home_page                                    # atomic counter
redis-cli ZADD customer_ranking 1874.3 "Sam Foster" 1701.7 "Wes Harris"   # set sorted by score
redis-cli ZREVRANGE customer_ranking 0 2 WITHSCORES                # the top 3
```

The number one use case is the **cache**: storing the result of a slow query (for example the revenue dashboard) so as not to recompute it on every visit. Imagine seven requests in a row (Website, Website, Shop, Website, Shop, Social, Website): the first time a channel is requested, the SQL query is run (*cache miss*) and its result is stored in a dictionary; the following times, the answer comes straight from the "cache" (*cache hit*). Result: seven requests, only **three** SQL queries (application 5.11 in the workbook programs this little cache). The classic problem remains: **when does the cache expire?** (If a new order arrives, the cached value becomes wrong.) Redis solves this with a **time to live** (`EX 3600`, as above): the key erases itself. A famous quip sums up the difficulty: "*there are only two hard things in computer science: cache invalidation and naming things.*"

### 5.5.4 So, which one to choose?

| Criterion | Relational (SQL) | NoSQL |
|---|---|---|
| Data structure | stable, well defined | variable, evolving |
| Relationships between data | many (joins) | few, or nested |
| Consistency | strong (ACID) | often "eventual" |
| Queries | very rich (SQL) | more limited, specialized |
| Volume | from small to very large | designed for the very large, distributed |
| Data analysis | **excellent** | often has to be exported first |

For a data scientist, the practical answer is this. **Start with relational** (PostgreSQL in particular: reliable, free, and able to store JSON): it meets the vast majority of needs, and analysis is most comfortable there. Move to NoSQL only when a specific need requires it (ultra-fast cache, distributed volume, free-form data, graphs). In large companies, in fact, you often find **several databases at once** (this is called *polyglot persistence*): a relational DBMS for orders, Redis for the cache, a document engine for the catalog, a data warehouse for analysis. As an analyst, you will often be the one who **brings them together**, hence the value of knowing each of these families.

> 📒 **Practice.** Workbook, chapter 5: applications 5.10 (JSON documents) and 5.11 (a cache in Python).

> ✅ **Key takeaways**
>
> - **NoSQL** = "not only SQL": four families (key–value, documents, columns, graphs), born for **very large volume**, a **flexible** schema and **distribution**.
> - The **CAP theorem** forces a choice, when the network is cut, between consistency and availability.
> - A **document** database nests what is read together: reading without joins, but **redundancy** to manage (the update anomaly of 5.4.1).
> - A **key–value** database (Redis) is an ultra-fast dictionary, ideal as a **cache**; the whole art is knowing when to expire it.
> - In practice: **start with relational**, choose NoSQL when a specific need demands it.
> - The MongoDB and Redis commands in this section have **not** been run; their logic was reproduced and checked in Python/SQLite.


## Chapter 5 summary

You can now:

- **explain why** a relational database is better than a file (redundancy, inconsistency, constraints, volume, simultaneous access), and read a schema: tables, **primary and foreign keys**, 1–N and N–N relationships;
- **write complete SQL queries**: `SELECT`, `WHERE`, `ORDER BY`, `GROUP BY`/`HAVING`, **joins** (`INNER`, `LEFT`, self-join), subqueries, set operations;
- **avoid the classic traps**: `AND`/`OR` precedence, `NULL` (three truth values, `NOT IN`), dates and `date('now')`, `WHERE` versus `HAVING`;
- **compute without collapsing the rows** thanks to **window functions** (rankings, running totals, moving averages, `LAG`/`LEAD`), structure a query with **CTEs**, and walk through hierarchies by **recursion**;
- **design a schema**: functional dependencies, 1NF/2NF/3NF, lossless decomposition, and know when to denormalize (OLTP versus OLAP, views, star schema);
- understand what **indexes** (`EXPLAIN QUERY PLAN`) and **transactions** (ACID) do;
- (optionally) place **NoSQL** databases (documents, key–value) and the **CAP** theorem on the map.

> 📒 **Practice.** Chapter 5 of the volume's workbook is devoted to this chapter: eleven guided applications (rebuild the database, import a CSV, the best customers, cross tabulations, dormant customers, RFM segmentation, calendar, referral networks, measuring an index, JSON documents and a cache) and eleven solved exercises.

Chapter 6 closes the "toolbox" part with the working habits of a professional: **Git** to keep the history of your analyses (including your SQL queries, which are code like any other), **Jupyter notebooks** to mix code, results and explanations, and the **command line** to automate everything. After that, the volume's closing project, found in the workbook, will bring together everything you have learned, from mathematics to SQL, in a single end-to-end study.
