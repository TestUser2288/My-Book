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


```python hide
import sqlite3
import sys

import numpy as np
import pandas as pd
sys.path.insert(0, "build")
from shop_db import build_shop

con = build_shop()                         # the complete database, in memory (fixed seed)
db_file = sqlite3.connect("data/shop.db")
con.backup(db_file)                        # the file supplied with the book = the in-memory database
db_file.close()
assert [con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in
        ("categories", "products", "customers", "orders", "order_lines")] == [4, 16, 80, 400, 693]
```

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
