## 1.1 Data warehouse concepts

Before drawing a single table, you need to understand **why** analytical questions are not answered directly on the database that takes the orders. This section sets the vocabulary (OLTP, OLAP, layers, ETL, ELT, lake) and the reasons for separating operations from analysis.

```python hide
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as O

nb = {t: con.df(f"SELECT COUNT(*) AS n FROM src.{t}")["n"][0] for t in ["orders", "order_lines", "products", "customers"]}
assert nb == {"orders": 36395, "order_lines": 83905, "products": 120, "customers": 6000}
```

### 1.1.1 Two ways of using the same data

In the shop, data serve two very different purposes.

The **first** is to **record** what happens: a customer places an order, we create one order and three lines, we reduce the stock, we take the payment. Each operation touches **a few rows**, must be **immediate**, and must **never** leave the database in an inconsistent state (an order without its lines). This is **transactional** processing, or **OLTP** (*online transaction processing*).

The **second** is to **analyze**: "how much revenue by category and by month over three years?" Each operation **reads thousands or millions of rows**, adds them up, and nobody needs the result within a millisecond. This is **analytical** processing, or **OLAP** (*online analytical processing*).

Here are the two, side by side, on the shop's database. First a recording or lookup operation, which finds **one** order:

```sql
SELECT o.order_id, o.order_date, l.product_id, l.quantity, l.amount
FROM src.orders o JOIN src.order_lines l USING (order_id)
WHERE o.order_id = 12345;
```
<!--output-->
```text
 order_id order_date  product_id  quantity  amount
    12345 2024-02-02          49         1    29.9
    12345 2024-02-02         101         1    18.9
    12345 2024-02-02          20         1    27.9
```

Then an analytical question, which **reads the whole table** of lines:

```sql
SELECT year(o.order_date) AS year, o.channel, ROUND(SUM(l.amount)) AS revenue_with_tax
FROM src.orders o JOIN src.order_lines l USING (order_id)
GROUP BY 1, 2 ORDER BY 1, 2;
```
<!--output-->
```text
 year channel  revenue_with_tax
 2023    Shop          593612.0
 2023  Social          122880.0
 2023 Website          422440.0
 2024    Shop          558143.0
 2024  Social          128787.0
 2024 Website          502531.0
 2025    Shop          560974.0
 2025  Social          146074.0
 2025 Website          617715.0
```

The first query returns three lines out of 83,905; the second reads them **all**. The two jobs do not have the same needs, and what makes one efficient gets in the way of the other.

| | Operations (OLTP) | Analysis (OLAP) |
|---|---|---|
| **Goal** | record, correct, look up an operation | compare, add up, follow over time |
| **Typical query** | "order 12345" | "revenue by category and by month" |
| **Rows read per query** | a few | thousands to millions |
| **Writes** | many, small, immediate | rare, in batches (loads) |
| **Organization** | **normalized**: each fact written **only once** | **denormalized**: wide tables, deliberate redundancy |
| **History** | the **current** state (overwritten) | **the whole history** (kept) |
| **Who uses it** | checkout, website, logistics team | analysts, management, dashboards |
| **Expected quality** | consistency of each operation | **consistency between the numbers** |

> 💡 **Intuition.** The operational database is a **cash register**: perfect for taking payments, badly suited to answering "how have our sales evolved?" The warehouse is the **sales ledger** that you file once a day, so that you can leaf through it.

### 1.1.2 Why separate analysis from operations

It is tempting to analyze directly in the operational database: it already contains everything. Six reasons argue for a separation.

1. **Load.** A query that reads three years of sales can slow down the checkout on a Saturday afternoon. You do not make the cashier and the accountant work on the same machine.
2. **History.** The operational database overwrites: a customer changes cities, and the old city disappears. To understand the past, you must **keep** the old values (section 1.4).
3. **Integration of several sources.** The shop has a checkout, a website, social media, accounts, a carrier. Each has its own identifiers, formats, and delays. The warehouse is the only place where they **meet**.
4. **Shared definitions.** Revenue is defined **once** (before tax, before returns, without shipping fees); every question uses it.
5. **Quality.** Checks ("no order line without a known product") are made on arrival, **before** errors spread into the reports.
6. **Access rights.** You may not want to show customers' email addresses to someone who only analyzes sales; the warehouse simply does not contain them.

The third reason first runs into **identifiers**, and you can already see it with a single source. The shop has **120 products but only 60 names**: two distinct products carry the same name, at different prices.

```sql
SELECT product_name, COUNT(*) AS id_count,
       MIN(selling_price) AS min_price, MAX(selling_price) AS max_price
FROM src.products GROUP BY product_name HAVING COUNT(*) > 1
ORDER BY product_name LIMIT 5;
```
<!--output-->
```text
   product_name  id_count  min_price  max_price
  Apron compact         2       29.9       42.9
   Basket matte         2       36.9      104.9
 Bath oil matte         2       19.9       25.9
Bathrobe modern         2       11.9       44.9
  Binder rustic         2        6.9       17.9
```

A report that groups "by product name" merges two products into one. A warehouse **does not resolve** this ambiguity on the company's behalf, but it forces you to **see** it and to **handle** it once: the key of the product dimension will be the **identifier**, never the name (section 1.3.5).

> ⚠️ **Pitfall: mistaking a copy for a warehouse.** Copying the operational database to another server gives you a "mirror", useful for not slowing down the checkout, but **not a warehouse**: the tables are still normalized for recording, there is no history, and every question means guessing the joins and the definitions all over again.

### 1.1.3 The layers of a warehouse

A warehouse is not a single database but a **series of stages**, each in its own space (a *schema* in a SQL database):

![The layers of a warehouse: sources, staging area (src), warehouse (dwh), data marts (mart), uses.](figures/ch01-layers.png)

```python hide
O.fig_layers()
```
<!--output-->
```text
figure: ch01-layers.png
```

- **The sources** are the original systems: the checkout's database, the website's exports, the carrier's files. We do not touch them.
- **The staging area** (the `src` schema in this chapter) receives a **raw, dated copy** of the sources, with no business rule. If tomorrow's load fails, we can rerun it from here without querying the checkout again.
- **The warehouse** (the `dwh` schema) contains the data once **cleaned, typed, and modeled**: the fact and dimension tables of the next sections. It is the **source of truth** for the numbers.
- **The data marts** (the `mart` schema) are views or tables **derived from the warehouse**, tailored to one topic and one audience: a "sales" mart for marketing, a "logistics" mart for the delivery manager, a "finance" mart for the accountant (section 1.4).
- **The uses** (dashboard, workbook, report, API) read **only** the marts or the warehouse, never the sources.

In our DuckDB database, the staging area already contains the shop's tables:

```sql
SELECT table_name, estimated_size AS row_count
FROM duckdb_tables() WHERE schema_name = 'src' ORDER BY table_name;
```
<!--output-->
```text
      table_name  row_count
       customers       6000
     daily_stock       7300
      deliveries      19420
income_statement         36
     order_lines      83905
          orders      36395
        products        120
         returns       5002
```

> 🧭 **In practice: a rule for layers.** You **never fix a value by hand** in the warehouse. If a value is wrong, you fix **the rule that produces it** (or the source), then you **rerun** the load. This is what makes the warehouse **reproducible**: Chapter 2 will teach you to automate it, and the whole volume rests on this principle.

### 1.1.4 ETL or ELT?

Bringing data from the source to the warehouse is called **loading**, and there are two possible orders of operations.

- **ETL** (*extract, transform, load*): you **extract** the data, **transform** them in an external program (Python, for example), then **load** the result into the warehouse. The warehouse receives only clean data.
- **ELT** (*extract, load, transform*): you **extract**, you **load as is** into the staging area, then you **transform inside the warehouse** with SQL. The warehouse's engine does most of the work.

| | ETL | ELT |
|---|---|---|
| **Where the data are transformed** | in an external program | in the warehouse's engine (SQL) |
| **What is kept** | only the transformed result | the raw copy **and** the result |
| **Rerunning a transformation** | the source must be extracted again | the raw copy is read again |
| **Suitable when** | the engine is weak, or sensitive data must be masked before they enter | the engine is powerful (true of modern warehouses) |

In this volume we mostly practice **ELT**: the `src` area receives a copy of the files, and the SQL of section 1.2 builds the star. The two orders are not opposed: a real load mixes them (first mask a piece of personal data, then transform in the warehouse). Chapter 2 covers full and incremental loads, recovery after an error, and automation.

### 1.1.5 Warehouse, data lake, and "lakehouse"

A **data lake** is a large store of **files** (CSV, JSON, images, logs, Parquet) kept as they are, **with no schema imposed on write**; you decide on their structure **on read**. A warehouse, by contrast, **imposes** a schema on write: a table, typed columns, keys.

| | Warehouse | Data lake |
|---|---|---|
| **Data** | structured, modeled | all formats, raw |
| **Schema** | on write | on read |
| **Audience** | analysts, management | data scientists, engineers |
| **Strength** | consistency, reference numbers | flexibility, low storage cost |
| **Risk** | rigidity, modeling cost | a **swamp**: files that nobody can read anymore |

You will also hear about the **lakehouse**: files in a lake, but with a management layer that adds tables, transactions, and a schema, so that you can run analyses on it as you would on a warehouse. It is a trend in the tools; it does not change the **modeling** work this chapter teaches. Products change fast: **check in the documentation of your version** what each one really guarantees.

> 💡 **Intuition.** A lake without a warehouse is a **basement full of unlabeled boxes**; a warehouse without a lake is a **tidy set of shelves that holds only what you had planned for**. Most organizations have both, and what matters is knowing what is in which space.

### 1.1.6 What a warehouse does not do

A warehouse is a tool, not a solution.

- **It does not make the data accurate.** If the checkout records a wrong price, the warehouse keeps it faithfully. **Checks** (Chapter 2) detect; they do not guess.
- **It does not choose the definitions.** Before or with tax, before or net of returns: this is a **decision for the company**, which the analyst gets written down and approved (Volume III, Chapter 6, on defining KPIs).
- **It does not replace the dashboard.** It feeds it: the star schema is precisely the model that visualization tools expect (Volume IV, section 2.1).
- **It has a cost**: modeling time, maintenance, and the discipline of going through it. For a small shop, a simple DuckDB file is enough; what matters is the **method**, not the size of the infrastructure.

> ✅ **Key takeaways.**
> - Operations **record** (few rows, current state, normalized); analysis **compares** (many rows, history, denormalized). We separate them for load, history, integration, definitions, quality, and access rights.
> - A warehouse has **layers**: staging (raw copy), warehouse (modeled, source of truth), marts (by topic), uses. Never fix by hand: fix the rule and rerun.
> - **ELT**: load first, transform afterward in SQL; **ETL**: transform before loading. In practice they are mixed.
> - A **lake** stores raw files, a **warehouse** modeled tables; without a method, a lake turns into a swamp.

> 📒 **Practice.** Workbook, chapter 1: application 1.1 and exercise 1.1.
