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

```python hide
import os, re, sys, shutil, tempfile, time, warnings, collections
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "build")
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK2, MUTED
style.setup()
import shop_data4, fig_ch03

# temporary folder (outside the repository): deleted at the end of the chapter (file 03-4)
TMP = tempfile.mkdtemp(prefix="v4c3_")                      # respects TMPDIR (set by the Makefile)
FOLDER = shop_data4.large_volume(2_000_000, 4, folder=os.path.join(TMP, "large"))
print("files:", sorted(os.listdir(FOLDER)))
```
<!--output-->
```text
files: ['part-00.parquet', 'part-01.parquet', 'part-02.parquet', 'part-03.parquet']
```
