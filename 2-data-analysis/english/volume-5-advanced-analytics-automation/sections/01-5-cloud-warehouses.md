## 1.5 ➕ Going further: BigQuery, Snowflake, Redshift, Azure Synapse

> 🧭 Optional section. None of the four services named here is run in this book. What we show **locally**, with Parquet files and DuckDB, are the **mechanisms** they rest on: columnar storage and partitioning.

```python hide
import os, re, sys, glob, shutil, tempfile
import numpy as np
import pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as O
```

### 1.5.1 What a cloud data warehouse changes, and what it does not

A cloud data warehouse is a **rented** warehouse: you install nothing, you manage no servers, you send data and SQL queries to a service, and you pay for what you use. Four services are very well known: **BigQuery**, **Snowflake**, **Redshift**, and **Azure Synapse**. They differ in many details, but they share some ideas.

- **Separate storage and compute.** The data live in shared storage, cheap and durable; the computing power **starts, stops, and scales** independently. Several teams can query the same data with different compute units, without getting in one another's way.
- **Columnar storage.** The data are stored **column by column** and compressed. A query that needs only three columns out of thirty reads only those three.
- **Elasticity.** You can have a lot of power for one hour, then none at all. What used to cost a purchased server now costs a duration of use.
- **Pay-per-use billing**, in various forms: by the volume of data **read**, by compute **time**, or by reserved **capacity**; storage is generally billed separately.

![Separate storage and compute: several compute units, started and stopped independently, read the same shared storage (a generic diagram, with no product's identity).](figures/ch01-storage-compute.png)

```python hide
O.fig_storage_compute()
```
<!--output-->
```text
figure: ch01-storage-compute.png
```

What **does not change** is everything this chapter has taught: the **star**, the **grain**, additive measures, conformed dimensions, slowly changing dimensions, reconciliation checks. A badly modeled cloud warehouse gives, on a larger scale and at a higher price, the same four revenues. **Modeling does not depend on the tool.**

> ⚠️ **Pitfall: believing the service takes care of the method.** A powerful service runs a wrong query quickly. Power speeds up the **answer**, not its **correctness**.

### 1.5.2 Columnar storage, demonstrated locally

A CSV file stores the data **row by row**: to read one column, you have to go through every row in full. **Parquet**, a very widespread open file format (readable by DuckDB as well as by cloud data warehouses), stores them **column by column**, compresses them, and records in a file footer what each column contains.

Let us write the shop's fact table in both formats, in a temporary folder:

```python
TMP = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"), prefix="ch01_")
con.executescript("CREATE TABLE dwh.sales_year AS SELECT v.*, d.year FROM dwh.fact_sales v "
                  "JOIN dwh.dim_date d USING (date_key) ORDER BY line_id")
con.executescript(f"COPY dwh.sales_year TO '{TMP}/sales.csv' (HEADER)")
con.executescript(f"COPY dwh.sales_year TO '{TMP}/sales.parquet' "
                  "(FORMAT parquet, COMPRESSION zstd)")
kb = lambda f: os.path.getsize(f"{TMP}/{f}") / 1024
print(f"CSV: {kb('sales.csv'):.0f} KB; Parquet: {kb('sales.parquet'):.0f} KB; "
      f"ratio: {kb('sales.csv') / kb('sales.parquet'):.1f}")
```
<!--output-->
```text
CSV: 5959 KB; Parquet: 818 KB; ratio: 7.3
```

The same content is **7.3 times smaller** in Parquet, because each column compresses well (the values of a column look alike: one channel out of seven, a quantity from one to four). The file's footer also says **how many bytes each column takes up**:

```python
m = con.df(f"""SELECT path_in_schema AS column_name, SUM(total_compressed_size) AS bytes
               FROM parquet_metadata('{TMP}/sales.parquet') GROUP BY 1 ORDER BY 2 DESC""")
m["share_pct"] = (100 * m["bytes"] / m["bytes"].sum()).round(1)
print(m.head(5).to_string(index=False))
```
<!--output-->
```text
      column_name    bytes  share_pct
     customer_key 127203.0       15.5
          line_id 121672.0       14.8
amount_before_tax 113165.0       13.8
  amount_with_tax 113067.0       13.8
    purchase_cost  92996.0       11.3
```

A query that adds up **only** `amount_with_tax` therefore reads just **13.8%** of the file and ignores the rest. (Identifier columns, in which almost all the values are different, are among those that compress the least.)

![Left, the space each column takes up in the Parquet file of the fact table: reading amount_with_tax alone means reading the orange bar. Right, one file per year: filtering on the year avoids opening the others.](figures/ch01-parquet.png)

```python hide
O.fig_parquet(m.set_index("column_name")["bytes"])
```
<!--output-->
```text
figure: ch01-parquet.png
```

> 💡 **Intuition.** A CSV is a **bound ledger**: to get the sum of one column, you have to turn every page. A columnar file is a **binder with tabs**: you open the tab you want. The wider the table (forty columns in a real fact table), the greater the advantage.

### 1.5.3 Partitioning, and what it changes about cost

Second idea: **split** the table into several files according to a column (most often the date), so that a query that filters on this column **opens only the files concerned**. This is **partitioning**. DuckDB can write it in one statement, and read it back opening only what is needed:

```python
con.executescript(f"COPY dwh.sales_year TO '{TMP}/sales_part' "
                  "(FORMAT parquet, COMPRESSION zstd, PARTITION_BY (year))")
print(sorted(os.path.relpath(f, f"{TMP}/sales_part") for f in glob.glob(f"{TMP}/sales_part/*/*")))
source = f"read_parquet('{TMP}/sales_part/*/*.parquet', hive_partitioning = true)"
plan = con.df(f"EXPLAIN SELECT SUM(amount_with_tax) FROM {source} WHERE year = 2025").iloc[0, 1]
print("files opened:", re.search(r"Scanning Files: (\d+/\d+)", plan).group(1))
```
<!--output-->
```text
['year=2023/data_0.parquet', 'year=2024/data_0.parquet', 'year=2025/data_0.parquet']
files opened: 1/3
```

Out of the three years, **a single file** is opened for the 2025 query: this is **partition pruning**. The result is the same as when reading everything, with about two-thirds less data to read.

In cloud data warehouses, this idea has a **financial** consequence. Depending on the service and the plan, you are billed partly or entirely by the **volume of data read**. The good practices that follow are the same everywhere:

- **select only the useful columns** (`SELECT *` reads every column, and some services bill it as such);
- **filter on the partition column**, so that the other partitions are not read;
- **aggregate into marts** the queries that dashboards repeat, rather than reading the fact table again every time;
- **check what a row limit really changes**: in some services, adding `LIMIT 10` does not reduce the amount read; verify it in the documentation of your version.

The services also offer **clustering** within the partitions (by product, for example), or **sort and distribution keys**, which pursue the same goal: placing the rows wisely, so that a query reads or moves as few of them as possible. Here is what such a declaration looks like, for **illustration** only (the syntax of one dialect, which varies from one service to another; not run, not verified here):

```sql noexec
-- Illustrative syntax, "cloud data warehouse" style:
-- table partitioned by date, clustered by product
CREATE TABLE sales (
  line_id INT64, order_date DATE, product_key INT64, amount_with_tax NUMERIC
)
PARTITION BY order_date
CLUSTER BY product_key;
```

### 1.5.4 The four named services: a cautious comparison

The following table places the four services **by the ideas they share and the way they organize them**. It reflects the author's knowledge as of **fall 2026**, **without running anything**; offers, names, and prices change fast. **Check the documentation of your version before making any decision.**

| | BigQuery | Snowflake | Redshift | Azure Synapse |
|---|---|---|---|---|
| **Compute** | serverless: the service allocates the power | **virtual** warehouses, started and stopped on demand | a **cluster** of nodes (a serverless version exists) | dedicated pools (reserved capacity) and a serverless pool |
| **Billing (broadly)** | by volume read, or by reserved capacity | by the time the compute is running, according to its size | by the size and running time of the cluster, or by use in the serverless version | by reserved capacity, or by volume read for the serverless pool |
| **Physical organization** | partitions and clustering | automatic splitting, optional clustering keys | **distribution** and **sort** keys | **distribution** (hash, round-robin, or replicated) |
| **Language** | SQL, with its own extensions | SQL, with its own extensions | SQL, very close to PostgreSQL | SQL (T-SQL family) |
| **What to watch** | the volume read per query | how long the compute stays on | the sizing of the cluster, the choice of keys | the reserved capacity, the choice of distribution |

A word about the last column: Microsoft also offers a more recent warehouse, within **Microsoft Fabric** (the same T-SQL family of languages, separate storage and compute, tables saved as Parquet files), along with tools for migrating to it from Azure Synapse. For a new project, compare the two.

### 1.5.5 Choosing, and choosing at the right scale

You do not choose a service by comparing features. The real criteria lie elsewhere:

- **the existing ecosystem**: where are the data, the dashboard tools, and the skills already?
- **volume and concurrency**: how much data, and how many people querying at the same time?
- **governance**: access rights, data location, encryption, traceability;
- **cost control**: what kind of billing, which alerts, who keeps watch?
- **reversibility**: in what format are the data, and how do you get them out?

And above all, **the right scale**. Our fact table of **83,905 rows** fits in a file of less than one megabyte (in Parquet); a DuckDB file, or an ordinary relational database, is plenty for the shop. A cloud data warehouse is justified when the **volume**, the **number of users**, or the need to **share** exceeds what a single machine can do, not before. An organization can very well have a **well-modeled** warehouse on a small tool, and a **badly modeled** one on the biggest service on the market.

```python hide
assert TMP.startswith(os.environ.get("TMPDIR", "/tmp")) and os.path.isdir(TMP)
shutil.rmtree(TMP)
assert not os.path.exists(TMP)
```

> ✅ **Key takeaways.**
> - A cloud data warehouse **separates storage from compute**, stores data **in columns**, and is billed **by use** (volume read, time, or capacity). The **modeling** does not change.
> - **Columnar storage** (Parquet) compresses, and reads only the columns requested; **partitioning** opens only the files concerned. Both can be demonstrated locally.
> - You control the cost by **choosing the columns**, **filtering on the partition**, and **aggregating into marts**.
> - Choose a service on its ecosystem, governance, cost, and reversibility; **the right scale** for the shop is a simple file.

> 📒 **Practice.** Workbook, chapter 1: application 1.7 and exercise 1.12.
