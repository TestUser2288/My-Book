## 5.4 Normalization and schema design

> 💡 **Intuition.** Why did we split the shop's data into five tables, instead of a single big one, as in Excel? Because a single table **repeats** the same information (a customer's city appears on each of their orders), and **everything that is repeated ends up contradicting itself**. **Normalization** is the method of storing each fact **only once**, in its proper place. This section explains *why* the schema of 5.1 is good, and gives you the method to design one yourself. We will end with two topics of **performance and reliability**: indexes and transactions.

### 5.4.1 The problem: the big single sheet

Suppose the owner had kept her spreadsheet habit: **a single sheet** with one row per item sold, containing everything we know about the order, the customer and the product. Let us build this sheet for the **first eight orders**, by gluing the five tables of 5.1 together with joins (to do so, we create in the database some working tables prefixed with `ex_`, which are deleted at the end of the section).

```sql hide
CREATE TABLE ex_sheet (
    order_id INTEGER NOT NULL, product_id INTEGER NOT NULL,
    order_date TEXT, customer_id INTEGER, first_name TEXT, last_name TEXT, city TEXT,
    product_name TEXT, category_id INTEGER, category_name TEXT, list_price REAL,
    quantity INTEGER, unit_price REAL,
    PRIMARY KEY (order_id, product_id)
);
INSERT INTO ex_sheet
SELECT o.order_id, p.product_id, o.order_date, c.customer_id, c.first_name, c.last_name, c.city,
       p.name, cat.category_id, cat.name, p.list_price, l.quantity, l.unit_price
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN order_lines AS l ON l.order_id = o.order_id
JOIN products AS p ON p.product_id = l.product_id
JOIN categories AS cat ON cat.category_id = p.category_id
WHERE o.order_id <= 8;
```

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

```sql hide
UPDATE ex_sheet SET city = 'City A'
WHERE customer_id = 5 AND order_id = 8 AND product_id = 5;
```

**2. Insertion anomaly.** The owner wants to add a new product to the catalog, not yet sold. Impossible: the sheet has room only for *order lines*, and the primary key requires an order number. The database answers: `NOT NULL constraint failed: ex_sheet.order_id`.

```python hide
try:
    con.execute("INSERT INTO ex_sheet (product_id, product_name, list_price) VALUES (17, 'Lantern', 90)")
except sqlite3.IntegrityError as error:
    print("rejected:", error)
```
<!--output-->
```text
rejected: NOT NULL constraint failed: ex_sheet.order_id
```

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

```python hide
dependencies = [
    (["order_id"],                ["order_date", "customer_id"]),
    (["customer_id"],             ["first_name", "last_name", "city"]),
    (["product_id"],              ["product_name", "category_id", "list_price"]),
    (["category_id"],             ["category_name"]),
    (["order_id", "product_id"],  ["quantity", "unit_price"]),
]

def closure(X, deps):
    """Set of the attributes determined by X (fixed-point algorithm)."""
    res, changed = set(X), True
    while changed:
        changed = False
        for left, right in deps:
            if set(left) <= res and not set(right) <= res:
                res |= set(right)
                changed = True
    return res
```

Before using it, let us check that these dependencies are **respected by the data** in the sheet: for each dependency $X\to Y$, no group of rows with the same $X$ may contain two different values of $Y$.

```python hide
sheet = pd.read_sql_query("SELECT * FROM ex_sheet", con)

def holds(df, X, Y):
    """True if X -> Y is not contradicted by any pair of rows."""
    return bool((df.groupby(X)[Y].nunique() <= 1).all().all())

for left, right in dependencies:
    print(f"{' + '.join(left):22s} -> {', '.join(right):40s} {holds(sheet, left, right)}")

print()
print("city -> customer_id ?       ", holds(sheet, ["city"], ["customer_id"]))
print("order_id -> unit_price ?    ", holds(sheet, ["order_id"], ["unit_price"]))
```
<!--output-->
```text
order_id               -> order_date, customer_id                  True
customer_id            -> first_name, last_name, city              True
product_id             -> product_name, category_id, list_price    True
category_id            -> category_name                            True
order_id + product_id  -> quantity, unit_price                     True

city -> customer_id ?        False
order_id -> unit_price ?     False
```

The test confirms that the five dependencies are respected; the two "false" dependencies (`city` $\to$ `customer_id`, `order_id` $\to$ `unit_price`) are **contradicted** by the data, as expected. Note the logical subtlety: a dataset can only **refute** a dependency (one pair of rows is enough), never **prove** it; only knowledge of the business ("a customer has only one default delivery city") can assert it.

Now let us compute some closures and look for the key of the sheet. The closure of {`customer_id`} is {`customer_id`, `first_name`, `last_name`, `city`}; that of {`order_id`} adds the date and the customer (`order_date`, `customer_id`) and, by transitivity, the customer's `first_name`, `last_name` and `city`. The only candidate key is the pair (`order_id`, `product_id`):

```python hide
from itertools import combinations

attributes = set(sheet.columns)
print("closure of {order_id}    :", sorted(closure(["order_id"], dependencies)))
print("closure of {customer_id} :", sorted(closure(["customer_id"], dependencies)))
print()

# candidate keys: minimal subsets whose closure is all the attributes
keys = []
for k in range(1, 4):
    for X in combinations(sorted(attributes), k):
        if closure(X, dependencies) == attributes and not any(set(c) <= set(X) for c in keys):
            keys.append(X)
print("candidate key(s):", keys)
```
<!--output-->
```text
closure of {order_id}    : ['city', 'customer_id', 'first_name', 'last_name', 'order_date', 'order_id']
closure of {customer_id} : ['city', 'customer_id', 'first_name', 'last_name']

candidate key(s): [('order_id', 'product_id')]
```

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

```sql hide
SELECT 'single sheet' AS table_, COUNT(*) AS row_count FROM ex_sheet
UNION ALL SELECT 'lines',      COUNT(*) FROM ex_lines
UNION ALL SELECT 'orders',     COUNT(*) FROM ex_orders3
UNION ALL SELECT 'customers',  COUNT(*) FROM ex_customers
UNION ALL SELECT 'products',   COUNT(*) FROM ex_products3
UNION ALL SELECT 'categories', COUNT(*) FROM ex_categories;
```
<!--output-->
```text
      table_  row_count
single sheet         16
       lines         16
      orders          8
   customers          7
    products         12
  categories          4
```

The big sheet has become five small tables: exactly the structure of 5.1! Normalization is what led to our schema, and drawing the entities first (5.1.2) would have given the same result faster. The anomalies have disappeared: changing Anna's city takes **a single** `UPDATE` on **a single** row; adding a product to the catalog is a simple `INSERT` into `products`; deleting a sale leaves the product and the customer intact.

> 💡 **The safety test: "decompose without losing anything".** Splitting a table into several must not **lose information**. Let us check that, if we glue the pieces back together with joins, we recover **exactly** the original sheet, no more and no less. We rejoin the five small tables (5.2.5) and compare in both directions with `EXCEPT`: the rebuilt rows missing from the sheet, then the reverse (the check is run behind the scenes).

```sql hide
CREATE TEMP VIEW ex_rejoined AS
SELECT l.order_id, l.product_id, o.order_date, o.customer_id, c.first_name, c.last_name, c.city,
       p.product_name, p.category_id, cat.category_name, p.list_price, l.quantity, l.unit_price
FROM ex_lines AS l
JOIN ex_orders3     AS o   ON o.order_id     = l.order_id
JOIN ex_customers   AS c   ON c.customer_id  = o.customer_id
JOIN ex_products3   AS p   ON p.product_id   = l.product_id
JOIN ex_categories  AS cat ON cat.category_id = p.category_id;
```

```sql hide
SELECT (SELECT COUNT(*) FROM (SELECT * FROM ex_rejoined EXCEPT SELECT * FROM ex_sheet)) AS extra,
       (SELECT COUNT(*) FROM (SELECT * FROM ex_sheet  EXCEPT SELECT * FROM ex_rejoined)) AS missing;
```
<!--output-->
```text
 extra  missing
     0        0
```

The check returns zero and zero: the decomposition is **lossless**. (And thanks to the remark in 5.4.1 about Anna's city, we took care to repair the sheet before splitting it: normalizing data that are **already contradictory** would have faithfully copied the contradiction into the `ex_customers` table, with two rows for the same customer. A normalized schema makes *new* inconsistencies impossible, for example by declaring `customer_id` the primary key of `customers`, but it does not repair the old ones.)

> 📐 **Why lossless decomposition works (Heath's theorem).** Let $R(X,Y,Z)$ be a table with the dependency $X\to Y$. Then $R=\pi_{X,Y}(R)\bowtie\pi_{X,Z}(R)$. *Proof.* The inclusion $R\subseteq\pi_{XY}(R)\bowtie\pi_{XZ}(R)$ is obvious (every row is recovered by gluing its own pieces back together). Conversely, let $(x,y,z)$ be in the join: $(x,y)$ comes from a row $(x,y,z')\in R$ and $(x,z)$ from a row $(x,y',z)\in R$. These two rows have the **same value $x$**, so, since $X\to Y$, the **same value $y=y'$**. The row $(x,y',z)=(x,y,z)$ is therefore in $R$. $\square$ Without the dependency, the join could manufacture **false rows**: that is the trap of decomposing "by feel".

To finish cleanly, our working tables are deleted behind the scenes (so that the database goes back to being that of 5.1).

```python hide
con.execute("DROP VIEW IF EXISTS ex_rejoined")
for t in ["ex_lines", "ex_orders3", "ex_customers", "ex_products3", "ex_categories",
          "ex_orders", "ex_products", "ex_sheet"]:
    con.execute(f"DROP TABLE IF EXISTS {t}")
con.commit()
print([r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")])
```
<!--output-->
```text
['categories', 'customers', 'order_lines', 'orders', 'products']
```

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

```sql noexec
-- Ask the database how it intends to run the query, then create the index:
EXPLAIN QUERY PLAN SELECT * FROM orders WHERE customer_id = 2;
CREATE INDEX idx_orders_customer ON orders(customer_id);
```

```python hide-code
def plan(query):
    for row in con.execute("EXPLAIN QUERY PLAN " + query):
        print("  ", row[3])

print("Before the index:")
plan("SELECT * FROM orders WHERE customer_id = 2")
con.execute("CREATE INDEX idx_orders_customer ON orders(customer_id)")
print("After CREATE INDEX:")
plan("SELECT * FROM orders WHERE customer_id = 2")
print("Search by primary key (automatic index):")
plan("SELECT * FROM orders WHERE order_id = 2")
print("Filter on a column with no index:")
plan("SELECT * FROM orders WHERE amount > 100")
```
<!--output-->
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

```python hide-code
import time, math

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

gain = without_index / with_index
print("rows in the table:", con.execute("SELECT COUNT(*) FROM ex_big").fetchone()[0])
print("speedup of at least:", 10 ** int(math.log10(gain)), "times")
con.execute("DROP TABLE ex_big")
```
<!--output-->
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
