# Chapter 3: Big Data and Distributed Computing — exercises and applications

> 🧭 This workbook chapter goes with chapter 3 of the book. The **applications** go through the studies of the book again, step by step and with the code (MapReduce, Amdahl's law, Spark plans, skew, message log, windows and watermark); the **exercises** are worked out by hand first, then checked by computation. Data: a simulated history of **one million transactions** from the shop (function `large_volume` of `build/shop_data4.py`, written to a temporary folder) and the 8,000 customer reviews (`data/reviews.csv`). Prerequisites: chapter 3 of the book; Python with pandas, PySpark and DuckDB (and a recent Java, which Spark needs).

## Applications

### Setup

To be run once. It imports the tools, generates the million transactions in a temporary folder (deleted at the end of the chapter) and starts Spark in local mode. Allow about fifteen seconds for Spark to start.

```python
import os, re, sys, shutil, tempfile, time, zlib, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from pyspark.sql import SparkSession, functions as F, Window

sys.path.insert(0, "build")
import shop_data4

TMP = tempfile.mkdtemp(prefix="v4c3workbook_")
FOLDER = shop_data4.large_volume(1_000_000, 4, folder=os.path.join(TMP, "large"))
spark = (SparkSession.builder.master("local[2]").appName("workbook3")
         .config("spark.ui.enabled", "false").config("spark.sql.shuffle.partitions", "4")
         .config("spark.sql.adaptive.enabled", "false")
         .config("spark.sql.warehouse.dir", TMP + "/warehouse").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")
sales = spark.read.parquet(FOLDER)
print("files:", len(os.listdir(FOLDER)), "; rows:", sales.count(), "; partitions:", sales.rdd.getNumPartitions())

def plan(df):                                        # physical plan, without internal identifiers or paths
    t = df._jdf.queryExecution().executedPlan().toString()
    t = re.sub(r"#\d+L?", "", t)
    t = re.sub(r", \[plan_id=\d+\]", "", t)
    t = re.sub(r"(Location|Batched|ReadSchema|PushedFilters|PartitionFilters|DataFilters|Format|InputPaths)[^\n]*", "", t)
    return "\n".join(l.rstrip() for l in t.splitlines() if l.strip())
```
<!--output-->
```text
files: 4 ; rows: 1000000 ; partitions: 2
```

### Application 3.1 — A complete MapReduce on the reviews (section 3.1.4)

**Context.** The owner wants the **average rating per product category** over the 8,000 reviews. **Goal.** Write the three phases (map, shuffle, reduce) by hand, with a combiner, and measure what the combiner spares the network.

**Step 1: cut into partitions and apply the map function.** Four partitions, like four machines; each machine emits pairs (category, (rating, 1)).

```python
reviews = pd.read_csv("data/reviews.csv")
rows = list(zip(reviews["category"], reviews["rating"]))
partitions = [rows[i::4] for i in range(4)]

def map_partition(rows):
    return [(cat, (rating, 1)) for cat, rating in rows]

pairs = [map_partition(p) for p in partitions]
print("partitions:", [len(p) for p in pairs], "; pairs emitted in total:", sum(len(p) for p in pairs))
```
<!--output-->
```text
partitions: [2000, 2000, 2000, 2000] ; pairs emitted in total: 8000
```

**Step 2: the combiner.** Before the shuffle, each machine adds up locally its pairs of the same category.

```python
def combine(pairs):
    local = {}
    for cat, (s, n) in pairs:
        a, b = local.get(cat, (0, 0))
        local[cat] = (a + s, b + n)
    return list(local.items())

combined = [combine(p) for p in pairs]
print("pairs to shuffle without a combiner:", sum(len(p) for p in pairs))
print("pairs to shuffle with a combiner:", sum(len(p) for p in combined))
```
<!--output-->
```text
pairs to shuffle without a combiner: 8000
pairs to shuffle with a combiner: 16
```

**Step 3: the shuffle.** We send each pair to machine `hash(category) mod 3` (three *reduce* machines). We use `zlib.crc32`, a **stable** hash (Python's own `hash` changes from one run to the next for strings).

```python
reducers = [collections.defaultdict(list) for _ in range(3)]
for p in combined:
    for cat, value in p:
        reducers[zlib.crc32(cat.encode()) % 3][cat].append(value)
for i, r in enumerate(reducers):
    print("reduce machine", i, ":", sorted(r))
```
<!--output-->
```text
reduce machine 0 : []
reduce machine 1 : ['B']
reduce machine 2 : ['A', 'C', 'D']
```

**Step 4: reduce, then check.**

```python
means = {}
for r in reducers:
    for cat, values in r.items():
        means[cat] = sum(s for s, _ in values) / sum(n for _, n in values)
mr = pd.Series(means).sort_index().round(3)
ref = reviews.groupby("category")["rating"].mean().sort_index().round(3)
print(mr.to_string())
print("identical to pandas:", bool(np.allclose(mr, ref)))
```
<!--output-->
```text
A    3.828
B    3.841
C    3.871
D    3.838
identical to pandas: True
```

**Key takeaways.** The result is **exactly** that of pandas, and the combiner reduced the number of pairs that travel. It works because the sum and the count are **associative**. For a **mean**, we cannot combine means (the mean of the means is wrong if the pieces do not have the same size): we combine **(sum, count) pairs**, and divide at the end.

### Application 3.2 — Amdahl's law on your machine (section 3.1.5)

**Context.** We want to know **what share of our computation can be parallelized**, and predict the gain from additional machines. **Goal.** Measure durations with 1, 2 and 4 processes, deduce $p$ from them, then extrapolate.

**Step 1: measure on your computer.** This block is not run here: the durations depend on the machine. Run it on yours (in a Python file, because `multiprocessing` requires the functions to be defined in a file).

```python noexec
import time
from multiprocessing import Pool

def work(n):                                      # a computation that keeps the processor busy
    return sum(i * i % 7 for i in range(n))

if __name__ == "__main__":
    pieces = [3_000_000] * 8
    for k in (1, 2, 4):
        t0 = time.perf_counter()
        with Pool(k) as pool:
            pool.map(work, pieces)
        print(k, "processes:", round(time.perf_counter() - t0, 2), "s")
```

**Step 2: estimate $p$ from durations.** Suppose you measured 120 s with 1 process, 70 s with 2 and 45 s with 4. From $S(n)=T(1)/T(n)=1/[(1-p)+p/n]$ we get $p=\dfrac{1-1/S(n)}{1-1/n}$.

```python
T = {1: 120.0, 2: 70.0, 4: 45.0}
for n in (2, 4):
    S = T[1] / T[n]
    p = (1 - 1 / S) / (1 - 1 / n)
    print(f"n = {n}: speedup {S:.2f}; parallel fraction p = {p:.3f}")
```
<!--output-->
```text
n = 2: speedup 1.71; parallel fraction p = 0.833
n = 4: speedup 2.67; parallel fraction p = 0.833
```

**Step 3: predict.** With the estimated $p$ (it is the same for $n=2$ and $n=4$, which supports the model), what would 8, 16 and 64 machines give? And what is the ceiling?

```python
p = 5 / 6
for n in (8, 16, 64):
    print(f"n = {n:2d}: predicted speedup {1 / ((1 - p) + p / n):.2f}")
print("ceiling:", round(1 / (1 - p), 2))
```
<!--output-->
```text
n =  8: predicted speedup 3.69
n = 16: predicted speedup 4.57
n = 64: predicted speedup 5.57
ceiling: 6.0
```

**Key takeaways.** A $p$ that is **consistent** across several values of $n$ supports the model; if it decreases when $n$ increases, **communication** is weighing in (Amdahl's law is then optimistic). Here, going from 16 to 64 machines gains almost nothing: the ceiling is 6.

### Application 3.3 — Reading execution plans and choosing a join (sections 3.2.4 and 3.2.7)

**Context.** A computation is slow; before touching the code, we read its plan. **Goal.** Count the shuffles (`Exchange`) of four queries and draw a rule from them.

**Step 1: a shuffle counter.**

```python
def shuffles(df):
    t = plan(df)
    return t.count("Exchange hashpartitioning") + t.count("Exchange rangepartitioning") + t.count("Exchange SinglePartition")

q1 = sales.filter(F.col("amount") > 10).select("channel", "amount")
q2 = sales.groupBy("channel").agg(F.sum("amount"))
q3 = sales.groupBy("channel").agg(F.sum("amount").alias("revenue")).orderBy("revenue")
q4 = sales.groupBy("store", "channel").agg(F.sum("amount").alias("s")).groupBy("channel").agg(F.sum("s"))
for name, q in [("filter + projection", q1), ("groupBy", q2), ("groupBy + orderBy", q3), ("two groupBy", q4)]:
    print(f"{name:22s}: {shuffles(q)} shuffle(s)")
```
<!--output-->
```text
filter + projection   : 0 shuffle(s)
groupBy               : 1 shuffle(s)
groupBy + orderBy     : 2 shuffle(s)
two groupBy           : 2 shuffle(s)
```

**Step 2: the joins.** We join the transactions to a catalog of 500 products, with and without a broadcast.

```python
catalog = spark.createDataFrame(pd.DataFrame({"product_id": np.arange(1, 501, dtype=np.int32),
                                              "category": np.array(["Cooking", "Home", "Garden", "Hobbies"])[np.arange(500) % 4]}))
with_bc = sales.join(F.broadcast(catalog), "product_id").groupBy("category").agg(F.sum("amount"))
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
without_bc = sales.join(catalog, "product_id").groupBy("category").agg(F.sum("amount"))
print("with broadcast:", shuffles(with_bc), "shuffle(s);", "BroadcastHashJoin" in plan(with_bc))
print("without broadcast:", shuffles(without_bc), "shuffle(s);", "SortMergeJoin" in plan(without_bc))
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "10485760")
```
<!--output-->
```text
with broadcast: 1 shuffle(s); True
without broadcast: 3 shuffle(s); True
```

**Step 3: the same result?** The two strategies must give the same totals.

```python
a = with_bc.orderBy("category").toPandas()
b = without_bc.orderBy("category").toPandas()
print("same totals per category:", bool(np.allclose(a.iloc[:, 1], b.iloc[:, 1])))
```
<!--output-->
```text
same totals per category: True
```

**Key takeaways.** A filter or a projection **does not shuffle**; a `groupBy` or an `orderBy` shuffles once each; a join without a broadcast adds two. The broadcast changes the **cost** of a join, never its **result**.

### Application 3.4 — Key skew and salting (section 3.2.9)

**Context.** A reseller (customer number 1) accounts for 30% of the transactions. **Goal.** Measure the imbalance, correct it with salting, and check that the final aggregation is unchanged.

**Step 1: create the skew and measure it.**

```python
skewed = sales.withColumn("key", F.when(F.rand(7) < 0.3, F.lit(1)).otherwise(F.col("customer_id")))

def per_partition(df):
    t = df.withColumn("p", F.spark_partition_id()).groupBy("p").count().orderBy("p").toPandas()
    return t["count"].to_numpy()

before = per_partition(skewed.repartition(4, "key"))
print("rows per partition:", before.tolist(), "; largest / mean:", round(before.max() / before.mean(), 2))
```
<!--output-->
```text
rows per partition: [174612, 475813, 174050, 175525] ; largest / mean: 1.9
```

**Step 2: add salt.** We add a grain of salt between 0 and 31 and distribute by the pair (key, salt).

```python
salt = F.floor(F.rand(8) * 32).cast("int")
salted = skewed.withColumn("salt", salt)
after = per_partition(salted.repartition(4, "key", "salt"))
print("rows per partition:", after.tolist(), "; largest / mean:", round(after.max() / after.mean(), 2))
```
<!--output-->
```text
rows per partition: [287706, 259473, 221620, 231201] ; largest / mean: 1.15
```

**Step 3: aggregate in two steps.** We first sum by (key, salt), then aggregate again by key. The result must be identical to the direct aggregation.

```python
direct = skewed.groupBy("key").agg(F.round(F.sum("amount"), 2).alias("revenue"))
two_steps = (salted.groupBy("key", "salt").agg(F.sum("amount").alias("s"))
             .groupBy("key").agg(F.round(F.sum("s"), 2).alias("revenue")))
d = direct.orderBy("key").toPandas()
e = two_steps.orderBy("key").toPandas()
print("keys:", len(d), "; same totals:", bool(np.allclose(d["revenue"], e["revenue"])))
print("share of key 1 in the revenue:", round(float(d.loc[d["key"] == 1, "revenue"].iloc[0] / d["revenue"].sum()), 3))
```
<!--output-->
```text
keys: 194037 ; same totals: True
share of key 1 in the revenue: 0.301
```

**Key takeaways.** Salting spreads the load; the two-step aggregation gives the **same result** because the sum is associative. It makes sense only for operations that we know how to **recombine**; it is useless, or even harmful, if no key dominates.

### Application 3.5 — A message log and an idempotent consumer (section 3.3.3)

**Context.** The sales arrive in a Kafka-style log. **Goal.** Share the partitions between two consumers, suffer a crash, and still obtain correct totals.

**Step 1: the log and the messages.** Each sale carries a unique identifier, and the key is the store.

```python
class Log:
    def __init__(self, partitions):
        self.partitions = [[] for _ in range(partitions)]
    def publish(self, key, value):
        p = zlib.crc32(str(key).encode()) % len(self.partitions)
        self.partitions[p].append((key, value))
        return p, len(self.partitions[p]) - 1
    def read(self, p, offset, maximum=10_000):
        return self.partitions[p][offset:offset + maximum]

log = Log(4)
sample = sales.select("transaction_id", "store", "amount").orderBy("transaction_id").limit(2000).toPandas()
for ident, store, amount in sample.itertuples(index=False):
    log.publish(store, (int(ident), float(amount)))
print("messages per partition:", [len(p) for p in log.partitions])
```
<!--output-->
```text
messages per partition: [404, 796, 421, 379]
```

**Step 2: two consumers, one group.** Each one reads the partitions whose number has the same parity as its rank. Consumer 0 **crashes** after processing 30 messages of its first partition, **before** recording its offset; when it restarts, it reads again from the last recorded offset (0).

```python
def consume(partitions, crashes_after=None):
    """Returns the messages processed (possibly with duplicates)."""
    processed = []
    for p in partitions:
        read = [(key, ident, amount) for key, (ident, amount) in log.read(p, 0)]
        if crashes_after and p == partitions[0]:
            processed += read[:crashes_after]        # processed, but the offset was not recorded before the crash...
        processed += read                            # ... so on restart everything is read again from the recorded offset (0)
    return processed

c0 = consume([0, 2], crashes_after=30)
c1 = consume([1, 3])
everything = c0 + c1
print("messages processed:", len(everything), "; messages published:", len(sample))
```
<!--output-->
```text
messages processed: 2030 ; messages published: 2000
```

**Step 3: naive, then idempotent.**

```python
expected = sample.groupby("store")["amount"].sum().round(2)
naive = pd.DataFrame(everything, columns=["store", "id", "amount"]).groupby("store")["amount"].sum().round(2)
idem = pd.DataFrame(everything, columns=["store", "id", "amount"]).drop_duplicates("id").groupby("store")["amount"].sum().round(2)
print("naive correct:", bool(np.allclose(naive, expected)), "; idempotent correct:", bool(np.allclose(idem, expected)))
```
<!--output-->
```text
naive correct: False ; idempotent correct: True
```

**Key takeaways.** A crash between the processing and the recording of the offset produces **duplicates** (the "at least once" guarantee). The remedy is a unique identifier and **idempotent** processing. Here, `drop_duplicates("id")` plays this role; in production, we remember the identifiers already seen (in a database, with a retention period) or we write with a key that overwrites instead of adding.

### Application 3.6 — Windows and watermark (sections 3.3.4 and 3.3.5)

**Context.** Events arrive out of order. **Goal.** Count them by tumbling and sliding windows, then measure **what a watermark that is too tight costs**.

**Step 1: the events.** Four hundred events simulated with a fixed seed: event time in seconds, amount, and **arrival delay** (most arrive on time, a few are late by up to two minutes).

```python
rng = np.random.default_rng(3)
n = 400
event_time = np.sort(rng.uniform(0, 1800, n))                  # 30 minutes of activity
delay = np.where(rng.random(n) < 0.1, rng.uniform(30, 120, n), rng.uniform(0, 5, n))
amount = rng.gamma(2.0, 20.0, n).round(2)
ev = pd.DataFrame({"time": event_time, "amount": amount, "arrival": event_time + delay}).sort_values("arrival").reset_index(drop=True)
print("events:", len(ev), "; arrived after a more recent event:", int((ev["time"].cummax() > ev["time"]).sum()))
```
<!--output-->
```text
events: 400 ; arrived after a more recent event: 92
```

**Step 2: tumbling and sliding windows (batch computation, exact).**

```python
tumbling = ev.groupby((ev["time"] // 300 * 300).astype(int))["amount"].agg(["count", "sum"]).round(1)
print(tumbling.to_string())
sliding = {d: ev[(ev["time"] >= d) & (ev["time"] < d + 300)]["amount"].sum() for d in range(0, 1800 - 299, 150)}
print("sliding (300 s every 150 s):", {d: round(v) for d, v in sliding.items()})
```
<!--output-->
```text
      count     sum
time               
0        58  2410.4
300      68  2803.3
600      65  2580.9
900      75  2875.7
1200     73  3316.6
1500     61  2259.0
sliding (300 s every 150 s): {0: 2410, 150: 3257, 300: 2803, 450: 2645, 600: 2581, 750: 2399, 900: 2876, 1050: 3571, 1200: 3317, 1350: 2322, 1500: 2259}
```

**Step 3: the watermark.** We process the events in order of **arrival**; a 300 s tumbling window is closed when the watermark (largest event time seen, minus $D$) reaches its end.

```python
def with_watermark(ev, D, width=300):
    latest, dropped, total = 0.0, 0.0, 0.0
    for h, m in zip(ev["time"], ev["amount"]):
        if (h // width) * width + width <= latest - D:
            dropped += m                                       # window already closed: event lost
        else:
            total += m
        latest = max(latest, h)
    return total, dropped

for D in (0, 10, 30, 60, 120):
    kept, lost = with_watermark(ev, D)
    print(f"D = {D:3d} s: amount kept {kept:8.1f}; lost {lost:6.1f} ({lost / ev['amount'].sum():.1%})")
```
<!--output-->
```text
D =   0 s: amount kept  15827.5; lost  418.4 (2.6%)
D =  10 s: amount kept  16097.6; lost  148.4 (0.9%)
D =  30 s: amount kept  16153.4; lost   92.6 (0.6%)
D =  60 s: amount kept  16190.4; lost   55.5 (0.3%)
D = 120 s: amount kept  16246.0; lost    0.0 (0.0%)
```

**Step 4: the cost of the watermark in latency.** A 300 s window can be published only when the watermark reaches its end, that is, **$D$ seconds after** its end at the earliest.

```python
for D in (0, 30, 120):
    print(f"D = {D:3d} s: the result of the window [0, 300) is final only at time {300 + D} s (event time)")
```
<!--output-->
```text
D =   0 s: the result of the window [0, 300) is final only at time 300 s (event time)
D =  30 s: the result of the window [0, 300) is final only at time 330 s (event time)
D = 120 s: the result of the window [0, 300) is final only at time 420 s (event time)
```

**Key takeaways.** The wider the watermark, the less we lose, but the longer we wait: the loss falls to zero once $D$ exceeds the maximum delay (here, 120 s is enough). The right $D$ is chosen by looking at the **distribution of the delays** observed, not by instinct.

## Exercises

### Exercise 3.1 ⭐ — How much memory for which table? (section 3.1.1)

A transaction row takes up about 65 bytes in memory. (a) How much memory would 400 million rows take? Do they fit in a 16 GB computer? (b) We need only the `amount` column (8 bytes per value): what about now?

### Exercise 3.2 ⭐ — Partitioning by hashing (section 3.1.3)

Seven customers have the numbers 12, 25, 33, 40, 58, 61, 77. They are spread over four machines (numbered 0 to 3) by the rule "number modulo 4". (a) Which machine receives each customer? (b) Which machine is the busiest, and by how much does it exceed the mean?

### Exercise 3.3 ⭐⭐ — A combiner by hand (section 3.1.4)

Three machines read the sentences "a b a", "b c" and "a a c" and count the words. (a) Write the pairs emitted by the map phase. (b) How many pairs cross the network without a combiner? With a combiner? (c) Give the final result.

### Exercise 3.4 ⭐ — Applying Amdahl's law (section 3.1.5)

80% of the work of a job can be parallelized. Compute the speedup with 4 and 16 machines, then the ceiling.

### Exercise 3.5 ⭐⭐ — Recovering the parallel fraction (section 3.1.5)

With 8 machines, a job is 4 times faster. (a) What fraction $p$ can be parallelized? (b) What is the ceiling? (c) How many machines are needed for a speedup of 5?

### Exercise 3.6 ⭐⭐ — How many copies? (section 3.1.7)

Each machine fails, independently, with probability $q=0.02$ over some period. (a) What is the probability of losing a block copied on 3 machines? (b) How many copies are needed to go below $10^{-9}$? (c) Out of 1,000 machines, how many fail on average?

### Exercise 3.7 ⭐ — Counting the stages of a plan (section 3.2.4)

Here is a simplified plan (read from bottom to top, as in the book):

```text
Sort revenue DESC
+- Exchange rangepartitioning(revenue)
   +- HashAggregate (final): sum per store
      +- Exchange hashpartitioning(store)
         +- HashAggregate (partial)
            +- Filter (amount > 0)
               +- Scan parquet [store, amount]
```

(a) How many shuffles? (b) Into how many stages does Spark cut this computation? (c) Which operations are narrow?

### Exercise 3.8 ⭐⭐ — Narrow or wide? (section 3.2.4)

Sort into narrow and wide transformations: `select`, `filter`, `withColumn`, `groupBy().agg()`, broadcast join (on the side of the large table), sort-merge join, `distinct`, `orderBy`, `union`, `coalesce`, `repartition`, window function with `partitionBy`.

### Exercise 3.9 ⭐⭐ — How much data travels? (section 3.2.7)

A table of 2 million rows of 65 bytes is joined to a catalog of 500 rows of 20 bytes, on a cluster of 10 executors. Estimate the amount of data sent (a) by the broadcast join, (b) by the sort-merge join (assume that both tables are shuffled in full). (c) What is the ratio?

### Exercise 3.10 ⭐⭐ — Sizing the partitions (section 3.2.6)

We process 50 GB on 5 executors with 4 cores each. (a) How many partitions of 128 MB? (b) How many per core? (c) How many "waves" of tasks are needed to process everything?

### Exercise 3.11 ⭐⭐ — Skew in figures (section 3.2.9)

One million rows are spread over 4 partitions by hashing the key; a single key accounts for 30% of the rows, the others are uniform. (a) How many rows are in the largest partition? What is its ratio to the mean? (b) Same question with 100 partitions. (c) What do you conclude about the effect of adding machines?

### Exercise 3.12 ⭐⭐⭐ — A median cannot be combined (sections 3.1.4 and 3.2)

(a) Two partitions contain $\{1, 2, 3, 100\}$ and $\{4, 5, 6\}$. Compare the exact median with the **mean of the medians** of the partitions. (b) On the amounts of the million transactions, compare the exact median with Spark's approximate median (`percentile_approx`).

### Exercise 3.13 ⭐⭐ — Small files (section 3.2.10)

A DataFrame of 40 partitions is written with `partitionBy("channel")` (3 values). (a) How many files at most? (b) Same question after `coalesce(4)`. (c) If opening a file has a fixed cost of 50 ms, what is the total fixed cost in each case?

### Exercise 3.14 ⭐ — Partitions and offsets of a log (section 3.3.3)

Six messages with keys 7, 8, 9, 10, 13, 16 are published in this order in a topic with three partitions, with the rule "key modulo 3". (a) For each message, give (partition, offset). (b) A consumer reads partition 1 from offset 2: what does it see? (c) What is the flaw of this partitioning?

### Exercise 3.15 ⭐⭐ — Delivery guarantees (section 3.3.3)

A consumer has ten messages to process. It crashes **once**, while processing the sixth, then restarts. How many messages are processed in total (counting repetitions), and how many are missing, depending on whether the offset is recorded (a) **before** the processing or (b) **after** it? Which guarantee does each order provide?

### Exercise 3.16 ⭐⭐ — Tumbling and sliding windows (section 3.3.4)

Events occur at seconds 5, 12, 25, 31, 44 and 58. (a) Count them by tumbling windows of 20 s. (b) Count them by sliding windows of 20 s that move forward by 10 s (starting from the window $[-10, 10)$). (c) Check that the total number of memberships is the number of events multiplied by 2.

### Exercise 3.17 ⭐⭐ — The watermark by hand (section 3.3.5)

Events arrive in the following order, identified by their event time (in seconds): 10, 50, 90, 30, 130, 70, 20. The tumbling windows last 60 s; the tolerated delay is $D=40$ s. (a) Which events are dropped? (b) What minimum value of $D$ would have kept all the events?

### Exercise 3.18 ⭐⭐⭐ — Session windows (section 3.3.4)

A web user's events occur at seconds 4, 10, 15, 40, 44 and 90. A session closes after a silence of at least 20 s. (a) How many sessions are there, and which ones? (b) How long does each one last (from the first to the last event)? (c) Write a function that computes this for any list of times.

## Solutions

### Solution 3.1

(a) $400\times10^6\times65=26\times10^9$ bytes, or **26 GB**: **no**, this does not fit in 16 GB. (b) With the `amount` column alone: $400\times10^6\times8=3.2$ GB, which fit easily. **Lesson**: reading only the useful columns (columnar storage, section 3.1.9) can be enough to avoid distributing.

```python
print("all the columns:", 400e6 * 65 / 1e9, "GB; amount column alone:", 400e6 * 8 / 1e9, "GB")
```
<!--output-->
```text
all the columns: 26.0 GB; amount column alone: 3.2 GB
```

### Solution 3.2

(a) $12\bmod4=0$, $25\bmod4=1$, $33\bmod4=1$, $40\bmod4=0$, $58\bmod4=2$, $61\bmod4=1$, $77\bmod4=1$. (b) Machine 1 receives customers 25, 33, 61 and 77, that is, **4 out of 7**. The mean is $7/4=1.75$; the ratio is $4/1.75\approx2.29$: machine 1 has **2.3 times the mean load**. With so few keys, chance alone is enough to create an imbalance.

```python
customers = [12, 25, 33, 40, 58, 61, 77]
load = collections.Counter(c % 4 for c in customers)
print(dict(sorted(load.items())), "; largest / mean:", round(max(load.values()) / (len(customers) / 4), 2))
```
<!--output-->
```text
{0: 2, 1: 4, 2: 1} ; largest / mean: 2.29
```

### Solution 3.3

(a) Map: machine 1: (a,1) (b,1) (a,1); machine 2: (b,1) (c,1); machine 3: (a,1) (a,1) (c,1). (b) **Without a combiner**, all 8 pairs cross the network. **With a combiner**: machine 1 sends (a,2) (b,1); machine 2: (b,1) (c,1); machine 3: (a,2) (c,1): **6 pairs**, or 25% fewer. (c) Reduce: $a=2+2=4$, $b=1+1=2$, $c=1+1=2$; a total of 8 words, like the 8 input words.

```python
inputs = ["a b a", "b c", "a a c"]
partial = [collections.Counter(p.split()) for p in inputs]
print("pairs without a combiner:", sum(len(p.split()) for p in inputs), "; with a combiner:", sum(len(c) for c in partial))
print("result:", dict(sum(partial, collections.Counter())))
```
<!--output-->
```text
pairs without a combiner: 8 ; with a combiner: 6
result: {'a': 4, 'b': 2, 'c': 2}
```

### Solution 3.4

$S(4)=\dfrac{1}{0.2+0.8/4}=\dfrac{1}{0.4}=2.5$; $S(16)=\dfrac{1}{0.2+0.05}=4$; ceiling $=\dfrac1{0.2}=5$. Quadrupling the machines (from 4 to 16) gains only 60%.

```python
amdahl = lambda p, n: 1 / ((1 - p) + p / n)
print(round(amdahl(0.8, 4), 2), round(amdahl(0.8, 16), 2), round(1 / (1 - 0.8), 2))
```
<!--output-->
```text
2.5 4.0 5.0
```

### Solution 3.5

(a) $\dfrac14=(1-p)+\dfrac p8=1-\dfrac{7p}{8}$, so $p=\dfrac{8}{7}\times\dfrac34=\dfrac67\approx0.857$. (b) Ceiling $=\dfrac1{1-p}=7$. (c) For $S=5$: $\dfrac15=\dfrac17+\dfrac{6/7}{n}$, so $\dfrac{6/7}{n}=\dfrac15-\dfrac17=\dfrac2{35}$ and $n=\dfrac67\times\dfrac{35}{2}=15$. **Fifteen machines** to go from 4 to 5: the return is poor.

```python
p = 6 / 7
print(round(p, 3), round(1 / (1 - p), 2), round(amdahl(p, 8), 2), round(amdahl(p, 15), 2))
```
<!--output-->
```text
0.857 7.0 4.0 5.0
```

### Solution 3.6

(a) $q^3=0.02^3=8\times10^{-6}$. (b) We want $0.02^k\le10^{-9}$, that is, $k\ge\dfrac{9}{-\log_{10}0.02}=\dfrac{9}{1.699}\approx5.3$: **6 copies**. (c) $1000\times0.02=20$ failed machines on average: at this scale, **failures are the norm**. The calculation assumes **independent** failures: a power cut in a server rack hits several copies at once, which is why the copies are placed in different locations.

```python
print(f"{0.02 ** 3:.1e}", int(np.ceil(9 / -np.log10(0.02))), 1000 * 0.02)
```
<!--output-->
```text
8.0e-06 6 20.0
```

### Solution 3.7

(a) **Two** shuffles: `Exchange hashpartitioning(store)` for the aggregation, `Exchange rangepartitioning(revenue)` for the sort. (b) **Three stages**: we cut at each `Exchange` (read, filter and partial aggregation; final aggregation; sort). (c) The narrow ones are the `Scan`, the `Filter` and the **partial** aggregation (which works in place); the final aggregation and the sort start only once the shuffle is finished.

### Solution 3.8

**Narrow**: `select`, `filter`, `withColumn`, broadcast join (on the side of the large table: it does not move), `union`, `coalesce` (merges neighboring partitions without a shuffle). **Wide**: `groupBy().agg()`, sort-merge join, `distinct`, `orderBy`, `repartition`, window function with `partitionBy`.

### Solution 3.9

(a) **Broadcast**: the catalog weighs $500\times20$ bytes, or 10 KB; it is sent to each of the 10 executors: $10\times10=100$ KB. (b) **Sort-merge**: the whole large table is shuffled, $2\times10^6\times65$ bytes, or 130 MB, plus 10 KB. (c) The ratio is $130\,\text{MB}/100\,\text{KB}=1{,}300$: the broadcast sends **one thousand three hundred times less** data.

```python
print("broadcast:", 500 * 20 * 10, "bytes; shuffle:", 2_000_000 * 65 + 500 * 20, "bytes; ratio:", round((2_000_000 * 65 + 500 * 20) / (500 * 20 * 10)))
```
<!--output-->
```text
broadcast: 100000 bytes; shuffle: 130010000 bytes; ratio: 1300
```

### Solution 3.10

(a) $50\,\text{GB}=50{,}000\,\text{MB}$; $50{,}000/128\approx390.6$, so **391 partitions**. (b) The cluster has $5\times4=20$ cores: $391/20\approx19.6$ partitions per core. (c) Each core processes one task at a time: we need $\lceil391/20\rceil=\mathbf{20}$ waves. More than four partitions per core is not a flaw: what decides is the **size** of the pieces (small enough to fit in memory, large enough for the overhead to remain negligible).

```python
n = int(np.ceil(50_000 / 128)); print(n, round(n / 20, 1), int(np.ceil(n / 20)))
```
<!--output-->
```text
391 19.6 20
```

### Solution 3.11

(a) The dominant key weighs $300{,}000$ rows; the other $700{,}000$ are spread uniformly: $700{,}000/4=175{,}000$ per partition. The largest has $300{,}000+175{,}000=475{,}000$ rows; the mean is $250{,}000$; the ratio is **1.9**. (b) With 100 partitions: $300{,}000+7{,}000=307{,}000$ for a mean of $10{,}000$: the ratio is **30.7**. (c) **Adding machines makes the imbalance worse**: the partition of the dominant key never falls below 300,000 rows, while the mean keeps decreasing. The duration of the computation remains that of this partition: it is Amdahl's ceiling in its "one overloaded task" version, and the whole point of salting.

```python
for k in (4, 100):
    biggest = 300_000 + 700_000 / k
    print(k, "partitions:", int(biggest), "rows; ratio", round(biggest / (1_000_000 / k), 1))
```
<!--output-->
```text
4 partitions: 475000 rows; ratio 1.9
100 partitions: 307000 rows; ratio 30.7
```

### Solution 3.12

(a) The exact median of $\{1,2,3,4,5,6,100\}$ is **4**. The medians of the partitions are $2.5$ (for $\{1,2,3,100\}$) and $5$; their mean is $3.75$: **wrong**, because the median is **not associative**: it cannot be rebuilt from partial medians. (b) We need another algorithm: each partition is summarized by a **sketch** (a histogram, approximate quantiles), then the summaries are combined. This is what `percentile_approx` does, with a controlled error.

```python
a, b = [1, 2, 3, 100], [4, 5, 6]
print("exact:", np.median(a + b), "; mean of the medians:", (np.median(a) + np.median(b)) / 2)
exact = float(sales.toPandas()["amount"].median())
approx = sales.agg(F.percentile_approx("amount", 0.5, 10000)).first()[0]
print("exact median:", round(exact, 2), "; approximate:", round(approx, 2), "; relative gap < 1%:", abs(approx - exact) / exact < 0.01)
```
<!--output-->
```text
exact: 4.0 ; mean of the medians: 3.75
exact median: 29.98 ; approximate: 29.99 ; relative gap < 1%: True
```

### Solution 3.13

(a) Each of the 40 partitions may contain rows from all three channels: **up to $40\times3=120$ files**. (b) After `coalesce(4)`: **up to $4\times3=12$ files**. (c) $120\times50\,\text{ms}=6\,\text{s}$ versus $12\times50\,\text{ms}=0.6\,\text{s}$: **ten times less** fixed cost, for exactly the same data. With 100,000 files, this cost becomes hours.

### Solution 3.14

(a) $7\bmod3=1$, $8\bmod3=2$, $9\bmod3=0$, $10\bmod3=1$, $13\bmod3=1$, $16\bmod3=1$. In order of arrival: key 7 → (1, 0); key 8 → (2, 0); key 9 → (0, 0); key 10 → (1, 1); key 13 → (1, 2); key 16 → (1, 3). (b) From offset 2 of partition 1, it reads keys **13 and 16**. (c) Partition 1 receives **4 messages out of 6**: it is unbalanced, as in exercise 3.2. Hashing **few distinct keys** balances badly; a good topic has **many more keys than partitions**.

```python
keys = [7, 8, 9, 10, 13, 16]
count = collections.Counter()
for c in keys:
    p = c % 3; print(c, "→", (p, count[p])); count[p] += 1
```
<!--output-->
```text
7 → (1, 0)
8 → (2, 0)
9 → (0, 0)
10 → (1, 1)
13 → (1, 2)
16 → (1, 3)
```

### Solution 3.15

(a) **Offset recorded before**: after the restart, the sixth message is considered read, but its processing was not finished. It is **lost**: 9 messages processed, 1 missing. This is the **at most once** guarantee. (b) **Offset recorded after**: the sixth message, processed but not acknowledged, is **read again**: it was processed twice, which makes 11 processings for 10 messages, 0 missing, 1 duplicate. This is the **at least once** guarantee. To have neither loss nor duplicate (**exactly once**), we record the offset after **idempotent** processing (identifiers), or we group the processing and the recording of the offset in one transaction.

### Solution 3.16

(a) $[0,20)$: 5, 12 → **2**; $[20,40)$: 25, 31 → **2**; $[40,60)$: 44, 58 → **2**. (b) $[-10,10)$: 5 → **1**; $[0,20)$: 5, 12 → **2**; $[10,30)$: 12, 25 → **2**; $[20,40)$: 25, 31 → **2**; $[30,50)$: 31, 44 → **2**; $[40,60)$: 44, 58 → **2**; $[50,70)$: 58 → **1**. (c) $1+2+2+2+2+2+1=12=6\times2$: each event belongs to **two** sliding windows (duration 20 s, step 10 s: duration divided by step).

```python
ev = [5, 12, 25, 31, 44, 58]
windows = {d: [t for t in ev if d <= t < d + 20] for d in range(-10, 60, 10)}
print({d: len(v) for d, v in windows.items()}, "; memberships:", sum(len(v) for v in windows.values()))
```
<!--output-->
```text
{-10: 1, 0: 2, 10: 2, 20: 2, 30: 2, 40: 2, 50: 1} ; memberships: 12
```

### Solution 3.17

At each arrival, we compare the **end of the window** of the event with the watermark, computed from the largest time seen **before** this event ($D=40$).

| Arrival | Largest time seen before | Watermark | Window (end) | Outcome |
|---|---|---|---|---|
| 10 | 0 | −40 | $[0,60)$ (60) | kept |
| 50 | 10 | −30 | $[0,60)$ (60) | kept |
| 90 | 50 | 10 | $[60,120)$ (120) | kept |
| 30 | 90 | 50 | $[0,60)$ (60) | kept: $60>50$ |
| 130 | 90 | 50 | $[120,180)$ (180) | kept |
| 70 | 130 | 90 | $[60,120)$ (120) | kept: $120>90$ |
| 20 | 130 | 90 | $[0,60)$ (60) | **dropped**: $60\le90$ |

(a) **Only event 20** is dropped. (b) When 20 arrived, the watermark would have had to be below 60: $130-D<60$, that is, **$D>70$** (for example $D=71$ s).

```python
def dropped(order, D, width=60):
    latest, out = 0, []
    for h in order:
        if h // width * width + width <= latest - D:
            out.append(h)
        latest = max(latest, h)
    return out

order = [10, 50, 90, 30, 130, 70, 20]
print("D = 40:", dropped(order, 40), "; D = 70:", dropped(order, 70), "; D = 71:", dropped(order, 71))
```
<!--output-->
```text
D = 40: [20] ; D = 70: [20] ; D = 71: []
```

### Solution 3.18

(a) The silences: $10-4=6$, $15-10=5$, $40-15=25$ ($\ge20$: **new session**), $44-40=4$, $90-44=46$ (**new session**). Three sessions: $\{4,10,15\}$, $\{40,44\}$ and $\{90\}$. (b) Durations (first to last event): $15-4=11$ s, $44-40=4$ s, and $0$ s for the session with a single event. (c) The code below sorts the times, then cuts at each silence of at least `silence` seconds.

```python
def sessions(times, silence=20):
    out = []
    for h in sorted(times):
        if out and h - out[-1][-1] < silence:
            out[-1].append(h)
        else:
            out.append([h])
    return out

s = sessions([4, 10, 15, 40, 44, 90])
print(s, "; durations:", [x[-1] - x[0] for x in s])
```
<!--output-->
```text
[[4, 10, 15], [40, 44], [90]] ; durations: [11, 4, 0]
```

### Cleanup

```python
spark.stop()
shutil.rmtree(TMP, ignore_errors=True)
print("temporary folder deleted:", not os.path.exists(TMP))
```
<!--output-->
```text
temporary folder deleted: True
```
