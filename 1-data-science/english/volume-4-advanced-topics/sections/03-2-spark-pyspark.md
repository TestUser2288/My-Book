## 3.2 Spark and PySpark

**Apache Spark** is a distributed computing engine that has become, since the 2010s, the reference tool for processing large tables of data. It takes up the idea of MapReduce (cut, compute locally, shuffle, combine) but **keeps the data in memory** between two steps and offers an interface very close to pandas and to SQL. **PySpark** is its Python interface.

### 3.2.1 The architecture: one driver and several executors

A Spark program is made of:

- a **driver**: the process that runs your Python script. It **builds the plan** of the computation, cuts it into tasks and follows their progress;
- **executors**: processes spread over the machines of the cluster, which run the **tasks** and keep the partitions in memory;
- a **resource manager**, which allocates the machines (YARN, Kubernetes, or Spark's built-in manager).

![The architecture of Spark: the driver asks the resource manager for executors, then sends them tasks and collects the results.](figures/ch03-spark-architecture.png)

```python hide
fig_ch03.spark_architecture()
fig_ch03.mapreduce()
fig_ch03.row_column()
```
<!--output-->
```text
figure: ch03-spark-architecture.png
figure: ch03-mapreduce.png
figure: ch03-row-column.png
```

Three terms are enough to read what follows.

| Term | Definition |
|---|---|
| **Partition** | a piece of the data; **one task processes one partition** |
| **Task** | the unit of work: an operation applied to one partition |
| **Stage** | a group of tasks that run **without exchanging data**; a stage ends where a shuffle is needed |

So that this chapter can run on a single computer, we start Spark in **local mode**: the driver and the executors are then threads of a single process (two here, `local[2]`). The **code is identical** to that of a cluster; only the configuration line changes.

```python
from pyspark.sql import SparkSession, functions as F

spark = (SparkSession.builder.master("local[2]").appName("chapter3")
         .config("spark.ui.enabled", "false")
         .config("spark.sql.shuffle.partitions", "4")       # partitions after a shuffle
         .config("spark.sql.adaptive.enabled", "false")     # fixed plan, so that the book is reproducible
         .config("spark.sql.warehouse.dir", TMP + "/warehouse")
         .getOrCreate())
spark.sparkContext.setLogLevel("ERROR")
```

> 🧪 **Why turn off adaptive optimization?** Since version 3, Spark can **readjust its plan along the way** (this is *Adaptive Query Execution*). It is useful in production, but it makes the plan depend on the data observed; so that you find exactly the same plans as in the book, we switch it off. On a real cluster, **leave it on**.

### 3.2.2 Reading data

Spark reads a folder of Parquet files directly, and treats it as **a single table**:

```python
sales = spark.read.parquet(FOLDER)
sales.printSchema()
print("rows:", sales.count(), "; partitions:", sales.rdd.getNumPartitions())
```
<!--output-->
```text
root
 |-- transaction_id: long (nullable = true)
 |-- date: timestamp_ntz (nullable = true)
 |-- customer_id: long (nullable = true)
 |-- product_id: integer (nullable = true)
 |-- store: string (nullable = true)
 |-- channel: string (nullable = true)
 |-- amount: double (nullable = true)

rows: 2000000 ; partitions: 2
```

A Spark table is a **DataFrame** (the same word as in pandas, but not the same object: this one is distributed and **does not live in your program's memory**). When reading, Spark cuts large files into pieces and groups small ones together: here, our four files fit into two partitions. This number is the **degree of parallelism** of the computation. Note in passing that Spark read the **types** from the file, without guessing anything.

### 3.2.3 Lazy evaluation: transformations and actions

This is the most important notion in Spark, and the one that confuses people the most. **Spark computes nothing when you describe a computation to it.** It merely **remembers the recipe**. It works only when you ask it for a **result**.

| | Examples | Effect |
|---|---|---|
| **Transformation** | `filter`, `select`, `groupBy`, `join`, `withColumn` | builds a new DataFrame, **without computing** |
| **Action** | `count`, `show`, `collect`, `toPandas`, `write` | **triggers** the computation and returns a result |

Why this laziness? Because by seeing **the whole recipe** before it starts, Spark can **optimize** it: read only the useful columns, apply a filter as early as possible, merge steps. An example: the revenue per channel.

```python
by_channel = (sales.groupBy("channel")
              .agg(F.count("*").alias("transactions"), F.round(F.sum("amount")).alias("revenue")))
print(type(by_channel).__name__)         # nothing has been computed: this is a recipe
by_channel.orderBy("channel").show()     # the action: the computation starts now
```
<!--output-->
```text
DataFrame
+-------+------------+-----------+
|channel|transactions|    revenue|
+-------+------------+-----------+
|   Shop|      500725|1.9162622E7|
| Social|      599994|2.2972662E7|
|Website|      899281|3.4445539E7|
+-------+------------+-----------+
```

The first statement **computed nothing**: `by_channel` is a recipe. The computation starts only with the action `show`.

> ⚠️ **An action on every line is the classic pitfall.** If you call `count()` to "see where we are" after each transformation, **each call reruns the whole computation, starting from reading the files**. Compute what you need, **only once**, or cache the result (section 3.2.6).

To see this, let us ask Spark to show us the recipe it settled on, without running it.

### 3.2.4 Reading an execution plan

The **physical plan** (displayed by the `explain` method; we retrieve it as text) is the list of operations that Spark will really carry out, from the **last** (at the top) to the **first** (at the bottom).

```python hide
def plan(df):
    """Spark's physical plan, without the internal identifiers or the file paths (reproducible)."""
    text = df._jdf.queryExecution().executedPlan().toString()
    text = re.sub(r"#\d+L?", "", text)
    text = re.sub(r", \[plan_id=\d+\]", "", text)
    text = re.sub(r"(Location|Batched|ReadSchema|PushedFilters|PartitionFilters|DataFilters|Format|InputPaths)[^\n]*", "", text)
    return "\n".join(l.rstrip() for l in text.splitlines() if l.strip())
```

```python
print(plan(by_channel))
```
<!--output-->
```text
*(2) HashAggregate(keys=[channel], functions=[count(1), sum(amount)], output=[channel, transactions, revenue])
+- Exchange hashpartitioning(channel, 4), ENSURE_REQUIREMENTS
   +- *(1) HashAggregate(keys=[channel], functions=[partial_count(1), partial_sum(amount)], output=[channel, count, sum])
      +- *(1) ColumnarToRow
         +- FileScan parquet [channel,amount]
```

Let us read it **from bottom to top**.

1. `FileScan parquet [channel,amount]`: we read the files, and **only the columns `channel` and `amount`** (Spark saw that the other columns are of no use). The line `ColumnarToRow` converts the columns read into rows for the next step.
2. `HashAggregate` with `partial_count` and `partial_sum`: each task computes **its own subtotals** per channel, locally. This is the exact equivalent of the *combiner* of section 3.1.6.
3. `Exchange hashpartitioning(channel, 4)`: the **shuffle**. The subtotals of each channel are sent to the same partition (out of four, as we configured). This is the only place where data move around.
4. The final `HashAggregate`: we add up the subtotals received.

We find **map, shuffle, reduce** again, without having written them: Spark translated a high-level description into an optimized MapReduce. Remember the distinction it draws:

- a **narrow** transformation uses **a single** input partition to produce an output partition (`filter`, `select`, `withColumn`): it is done **in place**, without the network;
- a **wide** transformation needs **several** input partitions (`groupBy`, `join`, `distinct`, `orderBy`): it requires a shuffle, which appears in the plan under the name **`Exchange`**.

> 💡 **The plan reflex.** When a Spark computation is slow, the first thing to do is to read its plan and **count the `Exchange` lines**. Each one is a point of communication; a good program has as few as possible, and places them **after** the filters and the partial aggregations.

Spark cuts the plan into **stages** at each `Exchange`. A stage runs without communication; the next stage cannot start before **all** the tasks of the previous one have finished (this is the "everyone waits for the slowest").

### 3.2.5 The same computation in SQL

Spark also understands SQL, and both ways of writing lead **to the same plan**. For analysts, this is a windfall: all the SQL of Volume I can be reused.

```python
sales.createOrReplaceTempView("sales")
in_sql = spark.sql("""
    SELECT channel, COUNT(*) AS transactions, ROUND(SUM(amount)) AS revenue
    FROM sales GROUP BY channel""")
print("same result:", in_sql.orderBy("channel").toPandas().equals(by_channel.orderBy("channel").toPandas()))
print("same plan:", plan(in_sql) == plan(by_channel))
```
<!--output-->
```text
same result: True
same plan: True
```

Choose the style that your team reads best: neither is faster than the other.

Here is a slightly richer example, which chains a filter, date calculations, an aggregation and a sort: the monthly revenue of the online shop.

```python
monthly = (sales.filter(F.col("channel") == "Website")
           .withColumn("month", F.month("date"))
           .groupBy("month").agg(F.round(F.sum("amount")).alias("revenue"))
           .orderBy("month"))
print(monthly.toPandas().head(4).to_string(index=False))
```
<!--output-->
```text
 month   revenue
     1 2929826.0
     2 2648709.0
     3 2920430.0
     4 2812932.0
```

For analyses of a reasonable size, we bring **the result** (not the data!) back into pandas with `toPandas()`, and go on with our usual tools (charts, statistics).

> ⚠️ **`collect()` and `toPandas()` bring everything back to the driver.** On a result of ten rows, this is perfect. On a DataFrame of a hundred million rows, it is a guaranteed memory failure. **Aggregate first, bring back afterwards.**

### 3.2.6 Partitions and memory: `repartition`, `coalesce`, `cache`

The number of partitions determines the parallelism. Too few, and some cores stay idle; too many, and the cost of organizing the tasks exceeds the useful work. Two operations let you adjust it.

- `repartition(n)` redistributes the data into $n$ equal partitions: it is a **full shuffle** (an `Exchange`), and therefore expensive; you can also **repartition by column**.
- `coalesce(n)` **merges** neighboring partitions without a shuffle: cheaper, but only able to **reduce** the number.

```python
print("when reading:", sales.rdd.getNumPartitions())
print("after repartition(8):", sales.repartition(8).rdd.getNumPartitions())
print("after coalesce(2):", sales.coalesce(2).rdd.getNumPartitions())
```
<!--output-->
```text
when reading: 2
after repartition(8): 8
after coalesce(2): 2
```

A rule of thumb: plan for **at least two to four partitions per available core** and, on large volumes, cut them into pieces of about **100 to 200 MB** (the larger of the two numbers wins).

Another tool: the **cache**. When you reuse the same DataFrame several times, Spark **recomputes the whole recipe** at each action. `cache()` asks it to **keep the result in memory** after the first computation.

```python
clean = sales.filter(F.col("amount") > 0).cache()
n1 = clean.count()                           # first computation: read and filter, result stored in memory
n2 = clean.count()                           # second call: read from memory
print("same number of rows:", n1 == n2, "; data in the cache:", clean.is_cached)
clean.unpersist()
```
<!--output-->
```text
same number of rows: True ; data in the cache: True
```

The cache is not free: it uses memory (which will be missing elsewhere). **Only put in it a DataFrame that you reuse several times**, and release it with `unpersist()` when you no longer need it.

### 3.2.7 Joins

Joining two distributed tables is the most expensive operation in Spark. To bring together two rows that have the same key, **these rows must be on the same machine**. Spark chooses between two strategies.

- **The sort-merge join**: **both** tables are shuffled by the key (two `Exchange`), sorted, then merged. This is the general case; it works for two large tables, but it is **slow**.
- **The broadcast join**: if one of the tables is **small**, a **copy of it is sent to every executor**. The large table **does not move**, because each of its pieces finds the copy of the small table on the spot. There is **no shuffle of the large table**.

Let us join the transactions to the catalog of 500 products, to compute the revenue per category:

```python
catalog = spark.createDataFrame(pd.DataFrame({
    "product_id": np.arange(1, 501, dtype=np.int32),
    "category": np.array(["Cooking", "Home", "Garden", "Hobbies"])[np.arange(500) % 4]}))
by_category = (sales.join(F.broadcast(catalog), "product_id")
               .groupBy("category").agg(F.round(F.sum("amount")).alias("revenue")))
print(plan(by_category))
```
<!--output-->
```text
*(2) HashAggregate(keys=[category], functions=[sum(amount)], output=[category, revenue])
+- Exchange hashpartitioning(category, 4), ENSURE_REQUIREMENTS
   +- *(1) HashAggregate(keys=[category], functions=[partial_sum(amount)], output=[category, sum])
      +- *(1) Project [amount, category]
         +- *(1) BroadcastHashJoin [product_id], [product_id], Inner, BuildRight, false, false
            :- *(1) Filter isnotnull(product_id)
            :  +- *(1) ColumnarToRow
            :     +- FileScan parquet [product_id,amount]
            +- BroadcastExchange HashedRelationBroadcastMode(List(cast(input[0, int, true] as bigint)),false)
               +- LocalTableScan [product_id, category]
```

The plan contains `BroadcastHashJoin`: **the broadcast was used**. The catalog goes through a `BroadcastExchange` (the copy sent to the executors); the only other `Exchange` is that of the final aggregation, and **the two million rows are not shuffled for the join**. Without the hint `F.broadcast`, Spark chooses the broadcast by itself if one of the tables is smaller than a threshold (10 MB by default). Let us see what happens when we forbid the broadcast:

```python
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")      # automatic broadcast forbidden
without = sales.join(catalog, "product_id").groupBy("category").agg(F.sum("amount"))
text = plan(without)
print("sort-merge join:", "SortMergeJoin" in text, "; shuffles (Exchange):", text.count("Exchange hashpartitioning"))
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "10485760")  # back to the default value
```
<!--output-->
```text
sort-merge join: True ; shuffles (Exchange): 3
```

Without the broadcast, Spark **shuffles both tables by the key** (two `Exchange`) before merging them, then does the aggregation (a third one): two million rows cross the network for a join with five hundred rows.

```python
print(by_category.orderBy("category").toPandas().to_string(index=False))
```
<!--output-->
```text
category    revenue
 Cooking 19186073.0
  Garden 19136956.0
 Hobbies 19117146.0
    Home 19140648.0
```

> 💡 **The golden rule of joins.** When a table is small (a catalog, a list of stores, a lookup table), **broadcast it**. It is by far the best optimization within an analyst's reach.

### 3.2.8 Window functions and custom functions

The **window functions** of SQL (Volume I, section 5.3) also exist in Spark, and they **distribute well**: the table is shuffled by the partition key of the window, then each group is processed independently. Let us find, for each store, the day with the highest revenue:

```python
from pyspark.sql import Window

by_day = sales.groupBy("store", "date").agg(F.sum("amount").alias("revenue"))
window = Window.partitionBy("store").orderBy(F.desc("revenue"))
best = (by_day.withColumn("rank", F.row_number().over(window)).filter("rank = 1")
        .select("store", "date", F.round("revenue").alias("revenue")).orderBy("store"))
print(best.toPandas().head(3).to_string(index=False))
```
<!--output-->
```text
 store       date  revenue
City A 2025-05-03  25465.0
City B 2025-05-16  24716.0
City C 2025-11-19  24805.0
```

The computation takes two steps: an aggregation, then a ranking within each store. Note that **`partitionBy` determines the shuffle**: a window without `partitionBy` would bring **all** the rows into a single partition, and lose all parallelism (Spark then issues a warning).

Finally, it is tempting to write **a Python function** for a computation that Spark does not know (a **UDF**, *user-defined function*). It is possible, but **expensive**: each row has to be **sent from Spark's engine to a Python process, then sent back**. Spark's built-in functions (`F.round`, `F.when`, `F.month`...) run inside the engine itself and **can be optimized**; a UDF is a black box that Spark can neither optimize nor vectorize.

> ✅ **A good reflex.** Before writing a UDF, look for the matching built-in function (there are more than 400). If the UDF cannot be avoided, prefer a **vectorized UDF** (*pandas UDF*), which processes batches of rows instead of one row at a time.

### 3.2.9 Key skew and salting

Let us return to the problem announced in section 3.1.3. The shop's data are well spread, but imagine that **a reseller** (customer number 1) accounts for **30% of the transactions**. Let us group by customer, that is, by hashing the key.

```python hide
skewed = sales.withColumn("key", F.when(F.rand(7) < 0.3, F.lit(1)).otherwise(F.col("customer_id")))
def rows_per_partition(df):
    t = df.withColumn("p", F.spark_partition_id()).groupBy("p").count().orderBy("p").toPandas()
    return t["count"].to_numpy()
before = rows_per_partition(skewed.repartition(4, "key"))
print("rows per partition, raw key:", before.tolist())
print("ratio of largest to mean:", round(before.max() / before.mean(), 2))
```
<!--output-->
```text
rows per partition, raw key: [351057, 950627, 348689, 349627]
ratio of largest to mean: 1.9
```

One partition receives **47.5% of the rows** (30% for the reseller, plus its share of the other customers) instead of 25%: it holds about **1.9 times the mean**, and it sets the duration of the computation, while the other three finish and wait. Adding machines would hardly help: **key 1 stays on a single one**.

The remedy is called **salting**. We **add a random grain of salt** to the key, which **splits it** into several subkeys ("1-0", "1-1", ..., "1-31"), spread over different partitions. We first aggregate on the salted key (each piece has a normal size), then we **aggregate again** the partial results on the true key, which costs little: only 32 rows are left for key 1.

```python
salt = F.floor(F.rand(8) * 32).cast("int")                           # a grain of salt between 0 and 31
salted = skewed.withColumn("salt", salt).repartition(4, "key", "salt")   # key 1 is now spread out
```

```python hide
after = rows_per_partition(salted)
print("rows per partition, salted key:", after.tolist())
print("ratio of largest to mean:", round(after.max() / after.mean(), 2))
fig_ch03.skew(before, after, before.max() / before.mean(), after.max() / after.mean())
```
<!--output-->
```text
rows per partition, salted key: [575589, 518147, 443853, 462411]
ratio of largest to mean: 1.15
figure: ch03-skew.png
```

![Number of rows per partition before and after salting: the very frequent key swells one partition; the salt spreads the load.](figures/ch03-skew.png)

After salting, the largest partition is only about **1.15 times** the mean: the load is almost uniform. The price of salting is **one more aggregation step** and more complicated code: we use it only when the plan, or the monitoring of the tasks, shows **one task much longer than the others**. In recent versions of Spark, the adaptive optimization that we turned off **detects and corrects** some join skews automatically: one more reason to leave it on in production.

### 3.2.10 Writing: partitioning and small files

The result of a computation is usually written in Parquet. Two decisions matter.

**Partition by column.** `partitionBy("channel")` creates **one subfolder per value** (`channel=Website/`, `channel=Shop/`...). A query that filters on `channel` **reads only the folder concerned**: this is **partition pruning**, and it can divide the reading time by the number of values.

```python
output = TMP + "/by_channel"
sales.write.mode("overwrite").partitionBy("channel").parquet(output)
print(sorted(d for d in os.listdir(output) if not d.startswith(("_", "."))))
```
<!--output-->
```text
['channel=Shop', 'channel=Social', 'channel=Website']
```

Choose a column with **few distinct values** (channel, country, month); a column like `customer_id` would create 200,000 folders and a disaster.

**Avoid small files.** Each writing task produces **one file per partition**. If the DataFrame has 40 partitions and you also partition by a column with 3 values, you can end up with as many as 120 tiny files. This is the **small files problem**: each file has a fixed cost (opening it, reading its metadata, scheduling a task), which soon exceeds the cost of reading its data. We prevent it by **reducing the number of partitions** (`coalesce`) before writing.

```python hide
def n_files(folder):
    return sum(1 for _, _, fs in os.walk(folder) for f in fs if f.endswith(".parquet"))
sales.repartition(40).write.mode("overwrite").parquet(TMP + "/small")
sales.repartition(40).coalesce(2).write.mode("overwrite").parquet(TMP + "/big")
print("40 partitions written: files =", n_files(TMP + "/small"))
print("after coalesce(2): files =", n_files(TMP + "/big"))
```
<!--output-->
```text
40 partitions written: files = 40
after coalesce(2): files = 2
```

Writing a DataFrame of 40 partitions gives **40 files**; after `coalesce(2)`, **only 2**: the same data, **twenty times fewer files to open**. Aim for files of 100 MB to 1 GB, not of a few kilobytes.

### 3.2.11 Spark, DuckDB or pandas? An honest comparison

The three tools answer the same question. Let us check this, then compare them on our two million rows: the revenue per store.

```python
import duckdb

via_spark = sales.groupBy("store").agg(F.round(F.sum("amount"), 2).alias("revenue")).orderBy("store").toPandas()
via_duckdb = duckdb.sql(f"SELECT store, ROUND(SUM(amount), 2) AS revenue FROM read_parquet('{FOLDER}/*.parquet') GROUP BY store ORDER BY store").df()
via_pandas = pdf.groupby("store")["amount"].sum().round(2).reset_index(name="revenue")
print("Spark = DuckDB:", np.allclose(via_spark["revenue"], via_duckdb["revenue"]))
print("Spark = pandas:", np.allclose(via_spark["revenue"], via_pandas["revenue"]))
```
<!--output-->
```text
Spark = DuckDB: True
Spark = pandas: True
```

```python hide
def duration(f, times=3):
    best_time = 1e9
    for _ in range(times):
        t0 = time.perf_counter(); f(); best_time = min(best_time, time.perf_counter() - t0)
    return best_time
t_spark = duration(lambda: sales.groupBy("store").agg(F.sum("amount")).collect())
t_duck = duration(lambda: duckdb.sql(f"SELECT store, SUM(amount) FROM read_parquet('{FOLDER}/*.parquet') GROUP BY store").df())
t_pandas = duration(lambda: pd.concat([pd.read_parquet(os.path.join(FOLDER, f)) for f in sorted(os.listdir(FOLDER))]).groupby("store")["amount"].sum())
print("Spark slower than DuckDB:", t_spark > t_duck, "; Spark and pandas within a factor of 10:", max(t_spark, t_pandas) / min(t_spark, t_pandas) < 10)
```
<!--output-->
```text
Spark slower than DuckDB: True ; Spark and pandas within a factor of 10: True
```

The **three tools give the same result**. What sets them apart is **where and how** they work.

| | **pandas** | **DuckDB** | **Spark** |
|---|---|---|---|
| Where it runs | in your program | in your program | a cluster (or a local mode) |
| Volume limit | the machine's memory | the machine's disk (it works in chunks) | **the size of the cluster** |
| Startup | immediate | immediate | several seconds (starting the Java virtual machine) |
| Parallelism | a single core (most of the time) | all the cores | **all the machines** |
| Interface | Python | SQL | Python, SQL, Scala |
| When to choose it | exploration, small volumes | analyses from a few GB to a few hundred GB | **beyond one machine**, or **infrastructure already in place** |

On our two million rows, **Spark gains nothing**: DuckDB, which has nothing to start, answers faster, and pandas stays in the same order of magnitude (we measured all three, without quoting a duration that would not reproduce). The fixed cost of Spark (Java virtual machine, organizing the tasks, shuffles) pays off only with volumes, or machines, that justify it. This is not a flaw, it is the **price of its generality**: it is designed for the case where the others can do nothing more. As long as that is not your case, **do not use it**.

> ✅ **Key takeaways.**
> - Spark = a **driver** that plans, **executors** that run **tasks** on **partitions**. Local mode lets you learn on one computer with **the same code**.
> - **Lazy evaluation**: transformations build a recipe, **actions** trigger the computation. Avoid an action on every line.
> - A **plan** (`explain`) is read from bottom to top; each **`Exchange`** is a shuffle, and therefore a cost. **Narrow** transformations (in place) versus **wide** ones (shuffle).
> - A **broadcast join** for any small table: the large one is never shuffled. **Avoid UDFs** when a built-in function exists.
> - **Key skew**: one overloaded task sets the duration of everything; we correct it with **salting**.
> - Write in **Parquet partitioned** by a column with few values; avoid **small files**.
> - Spark gives the **same results** as pandas or DuckDB; it is justified only **when one machine is no longer enough**.

> 📒 **Practice.** Workbook, chapter 3: applications 3.3 to 3.4 and exercises 3.7 to 3.13.
