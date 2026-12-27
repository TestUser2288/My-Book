## 3.1 Concepts of distributed computing

To distribute a computation is to cut it into pieces that **several machines process at the same time**, then to put the results back together. The idea fits in one sentence; its consequences fill a whole section. Before seeing how it is done, let us see **why** we are sometimes forced to do it, and **what it costs**.

### 3.1.1 Four reasons to go beyond one machine

A machine runs into four limits, which do not all arrive at the same time.

1. **Memory.** To compute a total per channel, we have to read the data. If they do not fit in RAM, a tool like pandas, which loads everything, stops with an error.
2. **Disk.** A single disk has a limited capacity and a limited throughput: reading a terabyte in one go takes hours, even if the computation is trivial.
3. **Time.** An analysis that takes a whole night is acceptable once; if we want to run it ten times a day, we have to make it ten times faster.
4. **Failure.** A machine breaks down from time to time. The longer a computation lasts, the greater the probability that a failure interrupts it.

Let us put a figure on the first limit with our data. Once loaded in pandas, the two million transactions take up:

```python hide
pdf = pd.concat([pd.read_parquet(os.path.join(FOLDER, f)) for f in sorted(os.listdir(FOLDER))], ignore_index=True)
mem = pdf.memory_usage(deep=True).sum()
print("rows:", len(pdf))
print("memory in MB:", round(mem / 1e6))
print("bytes per row:", round(mem / len(pdf)))
print("for one billion rows, in GB:", round(mem / len(pdf) * 1e9 / 1e9))
```
<!--output-->
```text
rows: 2000000
memory in MB: 128
bytes per row: 64
for one billion rows, in GB: 64
```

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

```python hide
import types
class _Space(types.ModuleType):                  # lets `multiprocessing` find the functions defined in the book's examples
    def __getattr__(self, name):
        try:
            return globals()[name]
        except KeyError:
            raise AttributeError(name)
sys.modules["__book__"] = _Space("__book__")
```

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

```python hide
def amdahl(p, n):
    return 1 / ((1 - p) + p / n)
for n in (2, 4, 10, 100):
    print(f"p = 0.9; n = {n:3d}: speedup {amdahl(0.9, n):.2f}")
print("ceiling for p = 0.9:", round(1 / (1 - 0.9), 1))
for p in (0.5, 0.9, 0.99):
    print(f"p = {p}: ceiling {1 / (1 - p):g}; with 64 machines: {amdahl(p, 64):.1f}")
```
<!--output-->
```text
p = 0.9; n =   2: speedup 1.82
p = 0.9; n =   4: speedup 3.08
p = 0.9; n =  10: speedup 5.26
p = 0.9; n = 100: speedup 9.17
ceiling for p = 0.9: 10.0
p = 0.5: ceiling 2; with 64 machines: 2.0
p = 0.9: ceiling 10; with 64 machines: 8.8
p = 0.99: ceiling 100; with 64 machines: 39.3
```

![Amdahl's speedup as a function of the number of machines, for three parallel fractions: the larger the sequential part, the sooner we hit a ceiling.](figures/ch03-amdahl.png)

```python hide
fig_ch03.amdahl()
```
<!--output-->
```text
figure: ch03-amdahl.png
```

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

```python hide
pdf.to_csv(os.path.join(TMP, "t.csv"), index=False)
pdf.to_parquet(os.path.join(TMP, "t.parquet"), index=False)
size_csv, size_pq = os.path.getsize(os.path.join(TMP, "t.csv")), os.path.getsize(os.path.join(TMP, "t.parquet"))
print("size of the CSV in MB:", round(size_csv / 1e6, 1))
print("size of the Parquet in MB:", round(size_pq / 1e6, 1))
print("ratio:", round(size_csv / size_pq, 1))
t0 = time.perf_counter(); a = pd.read_csv(os.path.join(TMP, "t.csv"), usecols=["amount"])["amount"].sum(); t_csv = time.perf_counter() - t0
t0 = time.perf_counter(); b = pd.read_parquet(os.path.join(TMP, "t.parquet"), columns=["amount"])["amount"].sum(); t_pq = time.perf_counter() - t0
print("same sum:", bool(np.isclose(a, b)))
print("reading a single column at least 3 times faster in Parquet:", t_csv / t_pq >= 3)
```
<!--output-->
```text
size of the CSV in MB: 97.0
size of the Parquet in MB: 28.0
ratio: 3.5
same sum: True
reading a single column at least 3 times faster in Parquet: True
```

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
