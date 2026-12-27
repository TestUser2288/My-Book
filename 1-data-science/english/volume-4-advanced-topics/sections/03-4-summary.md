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

```python hide
spark.stop()
shutil.rmtree(TMP, ignore_errors=True)
print("temporary folder deleted:", not os.path.exists(TMP))
```
<!--output-->
```text
temporary folder deleted: True
```
