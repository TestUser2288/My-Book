# Chapter 3: Big Data and Distributed Computing

> "When one machine is no longer enough, we do not look for a bigger machine: we learn to make several machines work together. And that is where the real problems begin."

> 🧭 **Where this chapter fits.** Chapters 1 and 2 changed the **model** (neural networks, transformers). This one changes the **scale**: what becomes of an analysis when the data no longer fit in memory, or when the computation takes hours? It assumes the SQL of Volume I (chapter 5, especially the window functions of section 5.3) and pandas (Volume I, section 4.4).

The shop has grown a lot. In its early days, four hundred orders fitted in a small table; today, the website, the social networks and the store produce **millions of transactions** a year. The owner still asks the same questions ("how much did we sell per channel and per month?", "which products sell together?", "which customers buy the most?"), but the laptop is starting to struggle, and then to crash.

What should we do? Two opposite reflexes are to be avoided.

- **The "big data" reflex**: "a hundred million rows, we need a *cluster*!" This is often wrong. Today's machines handle tens of gigabytes very well, and a cluster is expensive in money, in complexity and in failures.
- **The "it will be fine" reflex**: carrying on with the usual tools and hoping for the best. As long as the data fit in memory, this is reasonable; beyond that, the program stops on a memory error without warning.

This chapter teaches you to **choose with your eyes open**. It explains why and how a computation is spread over several machines, what we gain and what we lose, and then presents the most widely used tool, **Apache Spark**.

## The path through this chapter

- **3.1 Concepts of distributed computing**: the four limits of a machine, the **partitioning** of data, the **MapReduce** model (computed by hand, then programmed), **Amdahl's law**, which puts a ceiling on the gains, **failures** and the CAP theorem, **columnar** formats such as Parquet, and above all **when not to distribute**.
- **3.2 Spark and PySpark**: the architecture (driver, executors, tasks), **lazy evaluation** and the **execution plan**, the transformations that move data (the *shuffle*), joins, window functions, the pitfalls (key skew, small files) and an honest comparison with DuckDB and pandas.
- ➕ **3.3 Hadoop, Kafka, and stream processing**: the ecosystem that came before Spark, message logs (Kafka), and computing on data that never stop arriving (time windows, late events, delivery guarantees).

## The data of this chapter

> 📦 **A simulated transaction history.** We use **two million transactions** from the shop, simulated with a fixed seed by the function `large_volume` in the `build/` folder. Each row has seven columns:
>
> | Column | Content |
> |---|---|
> | `transaction_id` | unique number (integer) |
> | `date` | day of the transaction, in 2025 |
> | `customer_id` | one of the 200,000 customers |
> | `product_id` | one of the 500 products |
> | `store` | one of ten cities ("City A" to "City J") |
> | `channel` | `Shop`, `Website` or `Social` |
> | `amount` | amount in dollars |
>
> These files are **not under version control**: they weigh several tens of megabytes and can be regenerated in a few seconds. The examples in this chapter create them in a temporary folder, which is deleted afterwards.

> 💡 **Why two million and not two billion?** Because the book must run on an ordinary computer. The mechanisms (partitions, shuffle, execution plan) are **the same** at every scale, and we measure their consequences at sizes where they already show. One honest consequence: with two million rows, **a single computer is more than enough**, and the chapter will show it.


## 3.1 Concepts of distributed computing

To distribute a computation is to cut it into pieces that **several machines process at the same time**, then to put the results back together. The idea fits in one sentence; its consequences fill a whole section. Before seeing how it is done, let us see **why** we are sometimes forced to do it, and **what it costs**.

### 3.1.1 Four reasons to go beyond one machine

A machine runs into four limits, which do not all arrive at the same time.

1. **Memory.** To compute a total per channel, we have to read the data. If they do not fit in RAM, a tool like pandas, which loads everything, stops with an error.
2. **Disk.** A single disk has a limited capacity and a limited throughput: reading a terabyte in one go takes hours, even if the computation is trivial.
3. **Time.** An analysis that takes a whole night is acceptable once; if we want to run it ten times a day, we have to make it ten times faster.
4. **Failure.** A machine breaks down from time to time. The longer a computation lasts, the greater the probability that a failure interrupts it.

Let us put a figure on the first limit with our data. Once loaded in pandas, the two million transactions take up:


About **64 bytes per row**, or **128 MB** for two million rows: this fits without effort. But the same history over **one billion rows** (a large retailer over several years) would need **about 64 GB**: far more than the memory of a desktop computer (16 or 32 GB). The computation is not what is difficult; it is that **the data no longer fit in one place**.

> 💡 **A rule of thumb for deciding.** Before you consider a cluster of machines, compare the size of your data with what a single machine can do. A modern machine with 64 GB of memory and a fast disk comfortably handles **several tens of gigabytes**, sometimes much more with memory-efficient tools (section 3.1.9). Distributing has a real cost in complexity: we pay it only when we have to.

### 3.1.2 Scaling up or scaling out?

There are two ways of coping with more data.

- **Vertical scaling** (*scale up*): buy a more powerful machine, with more memory, more cores, a faster disk. This is **simple** (the program does not change) but **limited** (there is a largest machine) and **expensive** (the price grows faster than the power).
- **Horizontal scaling** (*scale out*): add ordinary machines and share the work. There is, in principle, no ceiling, and the price grows roughly like the power. But the program must be **designed to be distributed**, and the machines have to communicate, which is slow and can fail.

Sharing a computation can take two forms. **Data parallelism** applies **the same operation** to different pieces of the data (this is what almost all of this chapter does). **Task parallelism** runs **different operations** at the same time (for example, a price calculation and an inventory calculation). The first scales very well, because we can almost always cut the data into more pieces.

### 3.1.3 Cutting up the data: partitions

To distribute data, we cut them into **partitions**, each entrusted to one machine. How do we decide that a row goes into a given partition? Here are three common rules.

| Rule | Principle | Advantage | Drawback |
|---|---|---|---|
| **At random / round-robin** | the rows are dealt out in turn | pieces of equal size | the same key ends up everywhere |
| **By hashing the key** | we compute `hash(key) mod n`: the partition depends only on the key | all the rows of the same key are **in the same place** | a very frequent key makes a partition too large |
| **By ranges** | partition 1 for the January dates, partition 2 for February... | very efficient range queries | possible imbalance (December is busier) |

Let us see hashing on a tiny example. Five customers, three machines, and the rule "customer number modulo 3" (a simplified hash function):

| Customer | 17 | 42 | 105 | 256 | 301 |
|---|---|---|---|---|---|
| Remainder of the division by 3 | 2 | 0 | 0 | 1 | 1 |
| Machine | 3 | 1 | 1 | 2 | 2 |

Customers 42 and 105 are on the same machine, and so are 256 and 301. Remember the essential property: **when we group by customer, everything about a given customer is already on a single machine**, and each machine can compute the totals of its customers **without talking to the others**.

> ⚠️ **The other side of the coin: key skew.** If 30% of the transactions concern a single customer (a reseller, for example), the machine that receives this customer gets at least 30% of the work, while the others sit idle. The computation is as slow as the busiest machine. We will measure this phenomenon, called **skew**, in section 3.2.9.

### 3.1.4 MapReduce: counting words on several machines

In 2004, engineers at Google published a computing model so simple that it changed the profession: **MapReduce**. Its idea: **many computations can be cut into three phases**, only one of which requires data to move around.

1. **Map**: each machine applies **a function to its own data** and produces (key, value) pairs. No communication.
2. **Shuffle**: **all the pairs with the same key are gathered** on the same machine. This is the expensive phase, because the data cross the network.
3. **Reduce**: each machine **combines** the values of each key it has received.

The classic example is **counting the words** of three reviews, each on a different machine. The three machines read "the parcel is here", "the parcel is broken" and "the price is good".

![Word count with MapReduce: each machine produces (word, 1) pairs; the shuffle gathers the pairs of the same word on the same machine; each machine adds up.](figures/ch03-mapreduce.png)

By hand:

| Phase | Machine 1 | Machine 2 | Machine 3 |
|---|---|---|---|
| **map** | (the,1) (parcel,1) (is,1) (here,1) | (the,1) (parcel,1) (is,1) (broken,1) | (the,1) (price,1) (is,1) (good,1) |
| **shuffle** | the → 1,1,1; is → 1,1,1 | parcel → 1,1; price → 1 | here → 1; broken → 1; good → 1 |
| **reduce** | the: 3; is: 3 | parcel: 2; price: 1 | here: 1; broken: 1; good: 1 |

Only the **shuffle** moves data from one machine to another. The map function knows only its own rows; the reduce function knows only the values of one key. It is this **deliberate ignorance** that lets us share the work without complicated coordination: if a machine breaks down, we simply rerun its piece somewhere else.

Let us program this on the shop's 8,000 customer reviews, with **one process per partition** on our machine (the logic is identical to that of a cluster, minus the communication). Here are the two phases:


```python
import collections, re

def map_partition(texts):                        # map phase: counts the words of one piece
    c = collections.Counter()
    for t in texts:
        c.update(re.findall(r"\w+", t.lower()))
    return c

def reduce_counters(counters):                   # reduce phase: adds up the partial counts
    total = collections.Counter()
    for c in counters:
        total.update(c)
    return total
```

We cut the reviews into four pieces, start one process per piece, merge, and **check** that the result is identical to that of a sequential computation:

```python
from multiprocessing import Pool

reviews = pd.read_csv("data/reviews.csv")["text"].fillna("").tolist()
pieces = [reviews[i::4] for i in range(4)]
with Pool(4) as pool:
    distributed = reduce_counters(pool.map(map_partition, pieces))
print("identical to the sequential computation:", distributed == map_partition(reviews))
print(len(distributed), "distinct words; the most frequent:", distributed.most_common(3))
```
<!--output-->
```text
identical to the sequential computation: True
649 distinct words; the most frequent: [('the', 7393), ('is', 2776), ('not', 2599)]
```

The distributed result is **exactly** the sequential result. This is no coincidence: we were able to cut the work up because **addition is associative and commutative** (the counts can be added in any order). When a combining operation does not have this property (a median, for example), combining partial results is not enough: we have to think of another strategy.

> 🧪 **What about the time saved?** It depends on the machine and on its load: we do not quote it here, since a duration does not reproduce from one run to the next. Amdahl's law, below, gives a bound that does not depend on the machine. The workbook invites you to measure the gain on your own computer.

> 📒 **Practice.** Workbook, chapter 3: application 3.1 (a complete MapReduce on the reviews), exercises 3.1 to 3.3.

### 3.1.5 Amdahl's law: why ten times more machines is not ten times faster

If we use $n$ machines, do we go $n$ times faster? Almost never, because part of the work **cannot be shared**: reading the input file, assembling the results, writing the output. Let $p$ be the **fraction of the time that can be parallelized** (the part we can share), and $1-p$ the sequential fraction. With $n$ machines:

- the sequential part always takes the same time, $(1-p)\,T$;
- the parallel part is divided by $n$: it takes $\dfrac{p\,T}{n}$.

The total time is therefore $T\left[(1-p)+\dfrac{p}{n}\right]$, and the **speedup** (the ratio of the initial time to the new one) is

$$S(n)=\frac{T}{T\left[(1-p)+p/n\right]}=\frac{1}{(1-p)+\dfrac{p}{n}}.$$

This is **Amdahl's law** (1967). When $n$ becomes huge, $p/n$ tends to 0 and the speedup tends to

$$S(\infty)=\frac{1}{1-p}.$$

**A worked example.** A job takes 100 minutes, 10 of which are sequential ($p=0.9$). With $n=10$ machines: $S(10)=\dfrac{1}{0.1+0.9/10}=\dfrac{1}{0.19}\approx5.26$. Ten times more machines, only **five and a quarter times** faster. With 100 machines: $S(100)=\dfrac{1}{0.1+0.009}\approx9.17$. And even with infinitely many machines, we never exceed $\dfrac1{0.1}=10$: the 10 sequential minutes remain.


![Amdahl's speedup as a function of the number of machines, for three parallel fractions: the larger the sequential part, the sooner we hit a ceiling.](figures/ch03-amdahl.png)


Read the chart: with 99% of the work parallelizable, 64 machines give a speedup of about **39**, far from 64; with 90%, about **8.8**; with 50%, barely **2**. The practical lesson matters more than the formula: **before adding machines, look for the sequential part** (reading, assembling, shuffling) and reduce it.

> ⚠️ **Amdahl's law is optimistic.** It ignores the cost of communication between machines, which **increases** with their number. Beyond a certain point, adding machines can even **slow down** the computation. Conversely, if we **make the problem bigger** along with the cluster (twice as much data, twice as many machines), the sequential part weighs less: this is **Gustafson's** law, which explains why large platforms remain efficient on very large volumes.

### 3.1.6 The shuffle: where performance is decided

In MapReduce, the map phase is "free" (each machine works at home) but the **shuffle** is expensive: the data cross the network, are written to disk and read back, and **everyone waits for the slowest**. Remember the rule of thumb that guides every distributed optimization:

> **The cost of a distributed computation is measured above all by the amount of data that travels.** A good program shares the work early, **filters and aggregates before the shuffle**, and shuffles as little as possible.

This is what a **combiner** does: before the shuffle, each machine **adds up its own pairs locally**. In our example, a machine that had seen "the" three times would send a single pair (the,3) instead of three pairs (the,1). On real volumes, the difference is measured in gigabytes.

### 3.1.7 Failures: replicate and recompute

On a cluster of a thousand machines, there is **always** a machine that is down. Two strategies tackle this problem.

**Replicate the data.** We keep several copies of each piece on different machines (typically three). If each machine fails independently with probability $q=0.01$ over some period, the probability that all **three** copies disappear is $q^3=10^{-6}$, one in a million. The price: **three times** the disk space.

**Recompute instead of saving.** Rather than saving every intermediate result, we **remember how we obtained it** (the "recipe": read this file, filter, group). If a partition is lost, we **replay the recipe** on the original piece. This is the principle of **lineage** in Spark, which we will meet again.

### 3.1.8 The CAP theorem and consistency

When data are **copied onto several machines**, a question arises: what happens if the network is cut between two of them? The **CAP theorem** (Brewer, 2000; proved by Gilbert and Lynch, 2002) states it this way: a distributed system cannot guarantee all three of the following at once:

- **Consistency**: every reader sees the latest write;
- **Availability**: every request receives a response;
- **Partition tolerance**: the system keeps working in spite of a cut in the network.

Since network cuts **do happen** in real life, we have to tolerate them; the real choice is **between consistency and availability during the cut**. A **consistent** system refuses to answer as long as the copies do not agree (a bank transfer). An **available** system answers with what it knows, even if the value is a little old (a counter of "likes"). We then speak of **eventual consistency**: if nobody writes anymore, all the copies end up converging.

> 💡 **The right reflex.** Do not ask "which system is the best?" but "**what does a slightly outdated answer cost, compared with no answer at all?**" The reply changes from one application to another, and it is what guides the choice.

### 3.1.9 Formats: reading rows or columns

How do we store a table in a file? There are two philosophies.

- **By rows** (CSV, JSON, transactional databases): we write one whole row after another. This is ideal for **adding an order** or reading **a whole record**.
- **By columns** (Parquet, ORC, analytical warehouses): we write the whole `amount` column, then the whole `channel` column, and so on. This is ideal for **analyses**, which almost always read only **a few columns over many rows**.

![A table of four rows stored by rows (left) or by columns (right): to add up the amounts, columnar storage reads only the useful column.](figures/ch03-row-column.png)

The columnar format has three other advantages. The values of a column **look alike**, so they **compress** well (the `channel` column holds only three distinct values: we store a small dictionary and some numbers). The file contains **statistics** (minimum, maximum) for each block, which make it possible to **skip** the useless blocks. Finally, it keeps the **types** of the columns (an integer stays an integer), whereas a CSV is text. Let us measure the difference on our two million rows, written once as CSV and once as Parquet:


The Parquet file is about **3.5 times smaller** than the CSV (28 MB versus 97 MB), and reading **a single column** from it is **much faster**: we do not read the other six, and we do not convert text into numbers. These differences, of several times over, are found at every scale; this is why **Parquet is the default format for analyses on large volumes**.

There remains the **storage** itself. For very large volumes, we often use **object storage** (a service that keeps files in "buckets" and finds them by name) rather than a classic disk: it is cheap, almost unlimited, and accessible from every machine. The price is a higher latency per access, hence the benefit of reading **large columnar files** rather than many small ones.

### 3.1.10 When NOT to distribute

Before setting up a cluster, let us look at what a single machine can do. **DuckDB** is an analytical database engine that runs **inside the Python process**, reads Parquet files directly, uses all the cores and processes the data **by columns**. On our two million transactions:

```python
import duckdb

con = duckdb.connect()
result = con.sql(f"""
    SELECT channel, COUNT(*) AS transactions, ROUND(SUM(amount)) AS revenue
    FROM read_parquet('{FOLDER}/*.parquet') GROUP BY channel ORDER BY channel""").df()
print(result.to_string(index=False))
```
<!--output-->
```text
channel  transactions    revenue
   Shop        500725 19162622.0
 Social        599994 22972662.0
Website        899281 34445539.0
```

The answer arrives **with no server and no configuration, in a few lines**. For a few million rows, and even a few hundred million on a well-equipped machine, this is the sensible tool. Here is a grid for deciding:

| Your situation | Sensible tool |
|---|---|
| data that fit in memory (up to a few GB) | pandas |
| data from a few GB to a few tens of GB, on one machine | **DuckDB**, or pandas reading in chunks |
| more data than one machine can store or read in an acceptable time; repeated jobs | **Spark** (section 3.2) on a cluster |
| data that arrive continuously and call for an answer within seconds | **stream processing** (section 3.3) |

> ⚠️ **The résumé pitfall.** Writing "Spark" on a job application is tempting, but **setting up and running a cluster** is a profession (monitoring, updates, costs). A team that uses Spark on data that fit on one machine **wastes time and money**. The right question is never "which tool is fashionable?" but "**what is the smallest infrastructure that does the job?**"

> ✅ **Key takeaways.**
> - We distribute for four reasons: **memory, disk, time and failure**. If one machine is enough, **it is enough**.
> - We cut the data into **partitions** (by hashing, by ranges...); hashing puts all the rows of a key in the same place, at the risk of **skew**.
> - **MapReduce**: *map* (local), **shuffle** (network, expensive), *reduce* (local). It works because the combining operation is **associative**.
> - **Amdahl**: $S(n)=1/[(1-p)+p/n]$; the sequential part imposes a **ceiling** of $1/(1-p)$. The cost of communication makes things worse.
> - Failures: we **replicate** the data and we **recompute** from the lineage. **CAP**: during a network cut, we have to choose between consistency and availability.
> - **Parquet** (columnar, compressed, typed) beats CSV several times over in size and in reading. For a few million rows, **DuckDB** on one machine is enough.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.2 and exercises 3.1 to 3.6.


## 3.2 Spark and PySpark

**Apache Spark** is a distributed computing engine that has become, since the 2010s, the reference tool for processing large tables of data. It takes up the idea of MapReduce (cut, compute locally, shuffle, combine) but **keeps the data in memory** between two steps and offers an interface very close to pandas and to SQL. **PySpark** is its Python interface.

### 3.2.1 The architecture: one driver and several executors

A Spark program is made of:

- a **driver**: the process that runs your Python script. It **builds the plan** of the computation, cuts it into tasks and follows their progress;
- **executors**: processes spread over the machines of the cluster, which run the **tasks** and keep the partitions in memory;
- a **resource manager**, which allocates the machines (YARN, Kubernetes, or Spark's built-in manager).

![The architecture of Spark: the driver asks the resource manager for executors, then sends them tasks and collects the results.](figures/ch03-spark-architecture.png)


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


One partition receives **47.5% of the rows** (30% for the reseller, plus its share of the other customers) instead of 25%: it holds about **1.9 times the mean**, and it sets the duration of the computation, while the other three finish and wait. Adding machines would hardly help: **key 1 stays on a single one**.

The remedy is called **salting**. We **add a random grain of salt** to the key, which **splits it** into several subkeys ("1-0", "1-1", ..., "1-31"), spread over different partitions. We first aggregate on the salted key (each piece has a normal size), then we **aggregate again** the partial results on the true key, which costs little: only 32 rows are left for key 1.

```python
salt = F.floor(F.rand(8) * 32).cast("int")                           # a grain of salt between 0 and 31
salted = skewed.withColumn("salt", salt).repartition(4, "key", "salt")   # key 1 is now spread out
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


## ➕ 3.3 Hadoop, Kafka, and stream processing

> 🧭 **Optional section.** It puts Spark back into its ecosystem (where it comes from, what surrounds it) and tackles computing on data that **never stop arriving**. You can skip it without losing the thread of the volume; it is useful if you come across these tools at work.

### 3.3.1 Where Spark comes from: the Hadoop ecosystem

Before Spark, there was **Hadoop**, born around 2006 from Google's publications on MapReduce and on its distributed file system. Hadoop provides three building blocks.

| Building block | Role |
|---|---|
| **HDFS** (*Hadoop Distributed File System*) | storing large files, **cut into blocks** (usually 128 MB) that are **replicated** on several machines (three copies by default) |
| **YARN** | sharing the machines among the applications (the "resource manager" of section 3.2.1) |
| **MapReduce** | the computing model of section 3.1.4, **writing to disk between steps** |

The replication of HDFS applies what we saw in section 3.1.7: a lost block is **copied again automatically** from one of the two other copies. Tools were then grafted onto this base: **Hive** (writing SQL that is translated into MapReduce), **HBase** (a distributed database)...

Spark supplanted MapReduce for a simple reason: **MapReduce writes to disk after each step**, whereas Spark **keeps the data in memory** from one step to the next. For an iterative algorithm (machine learning, for example), the gain can reach one to two orders of magnitude. Today, Spark readily runs **without Hadoop**: instead of HDFS, we use **object storage** in the cloud (section 3.1.9), and instead of YARN, often **Kubernetes**. Hadoop is still very present in the large companies that installed it in the 2010s; for an analyst, being able to recognize it is enough.

> 💡 **Lakehouse.** Recent table formats (**Delta Lake**, **Apache Iceberg**, **Apache Hudi**) add to Parquet files sitting on object storage what raw files lacked: **transactions** (a write succeeds entirely or not at all), a **history of versions** and the modification of rows. The result, halfway between the data warehouse and the lake of files, is sometimes called a *lakehouse*. We will come back to it in chapter 5 (data engineering).

### 3.3.2 Batch or stream?

So far, we have processed data **at rest**: a complete history, a computation that starts and ends. This is **batch processing**. Yet many uses call for an answer **while the data are arriving**: detecting a credit card fraud, updating a sales dashboard every minute, raising an alert when a sensor crosses a threshold. This is **stream processing** (*streaming*).

| | **Batch** | **Stream** |
|---|---|---|
| Data | a finite set, known in advance | a sequence **without end** |
| Answer | at the end of the computation | **continuous**, a provisional result kept up to date |
| Typical latency | minutes to hours | seconds, or less |
| Difficulty | volume | **time**: order of arrival, delays, restarts |

A stream brings a new difficulty: we cannot wait for "the end" to compute. So we need (1) a place to **keep the messages** until someone reads them (Kafka), and (2) a way of **cutting up time** in order to aggregate (windows).

### 3.3.3 Kafka: a log of messages

**Apache Kafka** is the most widely used message transport system. Its central idea is very simple: a **log** to which we only ever **append** messages, without ever changing them, and which **each reader goes through at its own pace**.

Here is the vocabulary.

| Term | Meaning |
|---|---|
| **Topic** | a named log: `transactions`, `clicks`... |
| **Partition** | a topic is cut into partitions, each of which is **an ordered log**; this is the unit of parallelism |
| **Offset** | the number of a message **within its partition** (0, 1, 2...) |
| **Producer** | a program that **publishes** messages |
| **Consumer** | a program that **reads**; it remembers how far it has read (its offset) |
| **Consumer group** | consumers that **share the partitions** of a topic: each partition is read by **only one** member of the group |

Since Kafka is not installed in the book's environment (it is a service, not a library), here is a **minimal log in Python** that reproduces the way it works. It takes only a few lines, which shows how simple the idea is:

```python
import zlib

class Log:
    """A minimal Kafka topic: partitions, to which messages can only be appended."""
    def __init__(self, partitions):
        self.partitions = [[] for _ in range(partitions)]

    def publish(self, key, value):
        p = zlib.crc32(str(key).encode()) % len(self.partitions)    # same key, same partition
        self.partitions[p].append((key, value))
        return p, len(self.partitions[p]) - 1                       # (partition, offset)

    def read(self, p, offset, maximum=10):
        return self.partitions[p][offset:offset + maximum]
```

Let us publish six purchases by three customers (two of them buy several times), in a topic with three partitions:

```python
sales_log = Log(partitions=3)
for customer, amount in [("c17", 20), ("c42", 35), ("c17", 12), ("c105", 8), ("c42", 50), ("c17", 9)]:
    print(customer, amount, "→ (partition, offset) =", sales_log.publish(customer, amount))
```
<!--output-->
```text
c17 20 → (partition, offset) = (2, 0)
c42 35 → (partition, offset) = (0, 0)
c17 12 → (partition, offset) = (2, 1)
c105 8 → (partition, offset) = (0, 1)
c42 50 → (partition, offset) = (0, 2)
c17 9 → (partition, offset) = (2, 2)
```

Two properties can be seen in the result. **All the messages of a given customer go into the same partition** (so the order is preserved for that customer, whereas it is not guaranteed **between** partitions). And each message has an **offset**: a reader needs to remember only this number to know where it is. Since the log is never modified, **two independent readers** can read the same messages, and we can **replay the past**: just start again from an older offset. This is what sets Kafka apart from a classic message queue, where a message disappears once it has been read.

```python
last_read = {p: 0 for p in range(3)}                    # one reader's offset in each partition
for p in range(3):
    for key, amount in sales_log.read(p, last_read[p]):
        last_read[p] += 1
print("offsets remembered per partition:", last_read)
last_read = {p: 0 for p in range(3)}                    # replay the past: start again from zero
print("messages read again from the beginning:", sum(len(sales_log.read(p, 0)) for p in range(3)))
```
<!--output-->
```text
offsets remembered per partition: {0: 3, 1: 0, 2: 3}
messages read again from the beginning: 6
```

#### Delivery guarantees

What happens when a consumer **crashes** in the middle of its work? Everything depends on when it **records its progress** (the *commit* of its offset).

| Guarantee | Order of operations | Consequence |
|---|---|---|
| **At most once** | record the offset, **then** process | a crash loses messages, never a duplicate |
| **At least once** | process, **then** record the offset | a crash causes **duplicates**, never a loss |
| **Exactly once** | **idempotent** processing, or a transaction | neither loss nor duplicate (at the price of a careful design) |

The "at least once" guarantee is the most common. It forces us to write **idempotent** processing: doing the same operation again must not change the result. Let us simulate a crash between the processing and the recording of the offset, on three transactions with identifiers:

```python
transactions = [("t1", 20), ("t2", 35), ("t3", 12)]
total, seen = 0, set()
for attempt in range(2):                                 # the consumer crashes after t2 in attempt 0, then restarts
    for ident, amount in transactions[: 2 if attempt == 0 else 3]:
        total += amount                                  # naive processing: we just add
print("naive total:", total, "; correct total:", sum(m for _, m in transactions))
total = 0
for attempt in range(2):
    for ident, amount in transactions[: 2 if attempt == 0 else 3]:
        if ident not in seen:                            # idempotence: we skip an identifier already processed
            seen.add(ident); total += amount
print("idempotent total:", total)
```
<!--output-->
```text
naive total: 122 ; correct total: 67
idempotent total: 67
```

The naive processing **counts twice** the first two transactions, replayed after the restart; the idempotent processing, which remembers the **identifiers already seen**, lands on the right total. A unique identifier per message is therefore **a gift to give yourself from the design stage**.

### 3.3.4 Cutting up time: windows

We cannot add up an infinite stream; we add up **over a window of time**. Three types are common.

![The three types of windows on eight events: tumbling (each event in a single window), sliding (in several) and session (delimited by silences).](figures/ch03-windows.png)


- **Tumbling windows**: consecutive slices of the same duration, without overlap ("the sales of each minute").
- **Sliding windows**: of the same duration too, but they **move forward by steps smaller** than their duration, so they overlap ("the sales of the last 20 seconds, updated every 10 seconds"). Each event belongs to several windows.
- **Session windows**: a window lasts **as long as the activity goes on** and closes after a silence ("a web user's visit, which ends when they have been inactive for more than 30 minutes").

Let us take eleven purchases from the online shop, with their **time** and their **amount**. They arrive in four batches, in the order below (time in seconds since 10 a.m., amount in dollars):

```python
batches = [[(0, 10), (30, 20), (70, 5)], [(80, 15), (95, 5), (130, 10)], [(140, 8), (20, 99), (190, 12)], [(200, 6), (250, 9)]]
events = pd.DataFrame([(s, m) for batch in batches for s, m in batch], columns=["second", "amount"])
events["window"] = events["second"] // 60 * 60                    # start of the one-minute tumbling window
print(events.groupby("window")["amount"].agg(["count", "sum"]).to_string())
```
<!--output-->
```text
        count  sum
window            
0           3  129
60          3   25
120         2   18
180         2   18
240         1    9
```

The batch computation gives the **exact result**: five windows, with \$129 in the first (including \$99 from a purchase that arrived only **in the third batch**, but took place at second 20). This detail is at the heart of streaming.

### 3.3.5 Event time, late events, and the watermark

Two clocks coexist:

- **event time**: when the purchase **took place**;
- **processing time**: when the system **received it**.

They differ, sometimes by a lot: a phone without a network sends its events a quarter of an hour later; a message is lost, then sent again. Our eleven messages contain an example: the \$99 purchase took place at second 20, but **it arrived after events from second 140**. We call it a **late event**.

To compute the sales of the first minute, **when can we say that the window is complete**? We never know for sure: a late event can always turn up. So we set a rule: **the watermark**. It is expressed as a maximum tolerated delay: "no event arrives more than $D$ seconds late". At each moment, the **watermark = (most recent event time observed) − $D$**. A window **closes** when the watermark reaches its end; the events that arrive afterwards for this window are **dropped**.

The tradeoff cannot be avoided: a **small** $D$ gives results quickly, but we lose the latecomers; a **large** $D$ recovers them, but **delays** the final result of each window. Let us simulate it in pure Python, processing the messages **in their order of arrival**:

```python
def with_watermark(batches, max_delay, width=60):
    latest, dropped, windows = 0, [], collections.defaultdict(int)
    for batch in batches:
        for second, amount in batch:
            start = second // width * width
            if start + width <= latest - max_delay:              # the window is already closed
                dropped.append((second, amount))
            else:
                windows[start] += amount
            latest = max(latest, second)
    return dict(sorted(windows.items())), dropped
```

```python
for D in (60, 120):
    win, dropped = with_watermark(batches, max_delay=D)
    print(f"tolerated delay {D:3d} s: first window = ${win[0]}; dropped events = {dropped}")
```
<!--output-->
```text
tolerated delay  60 s: first window = $30; dropped events = [(20, 99)]
tolerated delay 120 s: first window = $129; dropped events = []
```

With a tolerance of 60 seconds, the window from 0 to 60 s closes as soon as the event of second 130 is seen; the \$99 that arrives next is **dropped** and the first window underestimates the total. With 120 seconds, it is **kept**. The choice of the watermark is therefore **a business decision**: how much delay do we tolerate, against how much latency?

> ⚠️ **Dropping an event is silent.** No error message warns you that a value was ignored. In production, we **count the dropped events** and monitor this counter: a rise points to a problem upstream (the network, a sensor's clock).

### 3.3.6 Streaming in Spark: Structured Streaming

Spark processes a stream with **the same interface as a batch**. The stream is seen as a **table that keeps growing**; we write the query as for a finite table, and Spark **updates its result** with each new batch. Let us do this with the eleven purchases, dropped as four JSON files into a folder (each file simulates a batch of messages; in production, it would be a Kafka topic).


```python
from pyspark.sql.types import StructType, StructField, StringType, DoubleType

schema = StructType([StructField("t", StringType()), StructField("amount", DoubleType())])
sales_stream = (spark.readStream.schema(schema).option("maxFilesPerTrigger", 1).json(stream_dir)   # one batch per cycle
                .withColumn("t", F.to_timestamp("t")))
query = (sales_stream.groupBy(F.window("t", "60 seconds")).agg(F.sum("amount").alias("revenue"))
         .writeStream.format("memory").queryName("sales_per_minute").outputMode("complete")
         .trigger(availableNow=True).start())
query.awaitTermination(120)
```

The aggregation is the same as for a batch (`groupBy` on a `window` of 60 seconds); what changes is `writeStream`, which says **where and how** to write the successive results. The **`complete`** mode rewrites the whole table at each batch; `update` writes only the rows that changed; `append` writes a row only once its window is **closed** (and so needs a watermark). Let us compare the result of this stream with the batch computation of the previous section:

```python
result = spark.sql("SELECT window.start AS start, revenue FROM sales_per_minute ORDER BY 1").toPandas()
expected = events.groupby("window")["amount"].sum().to_numpy()
print("windows:", len(result), "; identical to the batch computation:", np.allclose(result["revenue"], expected))
```
<!--output-->
```text
windows: 5 ; identical to the batch computation: True
```

The stream, processed batch by batch, ends up with **exactly the same result as the batch computation**, including for the \$99 that arrived late: **without a watermark, Spark keeps the whole state** and accepts latecomers, forever. This is exact, but the state **grows without limit**: on a stream that lasts for months, memory eventually runs out. This is precisely what `withWatermark("t", "60 seconds")` is for: it allows Spark to **forget** the old windows. Its exact behavior (which events are dropped, when the results are emitted) depends on the output mode and on the version; read the documentation of your version before relying on it, and **test** with your own data rather than guessing the behavior. Our simulation in the previous section shows the principle, not the details of Spark's implementation.


### 3.3.7 A sales dashboard, end to end

Let us assemble the building blocks for a dashboard that shows the sales of the last minute.

1. The **cash registers and the website** publish each sale to a Kafka topic, **with a unique identifier** and the store as the key (the sales of a store arrive in order).
2. A **Spark Structured Streaming application** reads the topic, aggregates by **one-minute windows** with a **watermark of a few minutes** (the maximum delay of the cash registers), and **ignores duplicates** by identifier.
3. It **writes the results** to a database or a Parquet file, which the dashboard reads.
4. A **counter of dropped events** and a counter of **consumer lag** (how many messages the consumer is behind the log) are **monitored**: if either one climbs, we are alerted.

> ✅ **Key takeaways.**
> - **Hadoop** = HDFS (replicated storage) + YARN (resources) + MapReduce (writing to disk between steps). Spark supplanted it by keeping the data **in memory**.
> - **Batch**: a finite set; **stream**: a sequence without end, with a continuous answer. The difficulty of streaming is **time**.
> - **Kafka** = a **log** to which messages are appended, cut into **partitions**; each reader remembers its **offset**, so we can **replay the past**.
> - **At least once** is the common guarantee: write **idempotent** processing (a unique identifier per message).
> - **Windows**: tumbling, sliding, session. **Watermark**: the maximum tolerated delay; an event that comes later is **dropped, silently**.
> - Spark processes a stream with **the same interface** as a batch (`readStream`, `writeStream`).

> 📒 **Practice.** Workbook, chapter 3: applications 3.5 to 3.6 and exercises 3.14 to 3.18.


## Chapter 3 summary

You can now:

- **decide whether to distribute**: the four limits of a machine (memory, disk, time, failure), what a modern machine can do on its own, and why **DuckDB** or pandas is enough far more often than people think;
- **cut up a computation**: partitions by hashing or by ranges, the **MapReduce** model (*map*, shuffle, *reduce*), and the reason why it works (an **associative** combination);
- **put a bound on a gain**: **Amdahl's law** $S(n)=1/[(1-p)+p/n]$ and its ceiling $1/(1-p)$, with the cost of the shuffle making things worse;
- **reason about failures** (replication, lineage) and about the **CAP theorem** (consistency or availability during a network cut);
- **choose a format**: Parquet (columnar, compressed, typed) versus CSV (by rows);
- **write Spark**: the driver and executors architecture, **lazy evaluation**, reading a **plan** and its `Exchange` lines, `repartition`, `coalesce`, `cache`, the **broadcast join**, window functions, the cost of UDFs;
- **spot and correct** **key skew** (with salting) and the **small files problem**;
- (optionally) **place Hadoop and Kafka**, tell **batch from stream**, choose a **window** and a **watermark**, and write **idempotent** processing under the "at least once" guarantee.

The common thread of the chapter fits in one sentence: **distributing is a means, not an end, and its cost is measured in data that travel**. One machine that is enough is better than ten that coordinate; when it is no longer enough, performance is decided in the **shuffle**: we read it in the plan, we reduce it by filtering and aggregating early, and we keep a single key from overwhelming it.

Chapter 4 changes the subject: what matters now is no longer computing a result, but **making it reliable over time**. A model goes into production, it ages, its data change: this is the purpose of **MLOps** (experiment tracking, deployment, monitoring).

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.6 (MapReduce on the reviews, Amdahl's law on your machine, execution plan and join, skew and salting, idempotent message log, windows and watermark) and exercises 3.1 to 3.18.

