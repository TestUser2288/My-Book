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

```python hide
fig_ch03.windows()
```
<!--output-->
```text
figure: ch03-windows.png
```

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

```python hide
stream_dir = TMP + "/stream"
os.makedirs(stream_dir)
start = pd.Timestamp("2025-06-01 10:00:00")
for i, batch in enumerate(batches):
    pd.DataFrame({"t": [(start + pd.Timedelta(seconds=s)).strftime("%Y-%m-%d %H:%M:%S") for s, _ in batch],
                  "amount": [float(m) for _, m in batch]}).to_json(f"{stream_dir}/batch{i}.json", orient="records", lines=True)
print("batches written:", sorted(os.listdir(stream_dir)))
```
<!--output-->
```text
batches written: ['batch0.json', 'batch1.json', 'batch2.json', 'batch3.json']
```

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

```python hide
query.stop()
```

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
