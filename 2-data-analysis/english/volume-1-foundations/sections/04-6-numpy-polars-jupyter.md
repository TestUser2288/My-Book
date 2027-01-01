## 4.6 ➕ Python: NumPy, polars, reports with Jupyter

> 🧭 **Supplementary section.** It looks under the hood of pandas (NumPy, the computing engine), presents a faster alternative (polars), and shows how a notebook becomes an automatic report. Nothing here is needed for the rest of the volume.

### 4.6.1 NumPy: arrays and vectorization

Each numeric column of a pandas DataFrame rests on a **NumPy array**: a sequence of numbers of the same type, stored compactly in memory. NumPy is the basic library for scientific computing in Python, and you use it directly for purely numerical calculations. Its key idea is **vectorization**: an operation applies to **the whole array at once**, without writing a loop.

```python
q = lines["quantity"].to_numpy()
p = lines["unit_price"].to_numpy()
r = lines["discount_pct"].to_numpy()
amounts = q * p * (1 - r / 100)
print(amounts.shape, round(amounts.sum(), 2), round(lines["amount"].sum(), 2))
```
<!--output-->
```text
(83905,) 3653161.35 3653157.28
```

The three columns are multiplied **row by row** in a single expression, and the result is a new array of 83,905 values. The sum we get (\$3,653,161.35) matches that of the amounts in the file (\$3,653,157.28) to within \$4, about one part in a million: the cumulative effect of rounding each amount in the file to the cent. Why does vectorization matter? Because a Python loop handles the numbers **one by one**, while a vectorized operation hands the work to compiled code, which is much faster. Let us compare, on a million numbers, a loop and its vectorized equivalent; we do not quote any durations (they depend on the machine), only a test.

```python
import time
x = np.random.default_rng(0).random(1_000_000)
def best_time(f, n=3):
    trials = []
    for _ in range(n):
        t = time.perf_counter(); f(); trials.append(time.perf_counter() - t)
    return min(trials)
loop_sum, vector_sum = sum(v * 2 for v in x), (x * 2).sum()
print(np.isclose(loop_sum, vector_sum), best_time(lambda: sum(v * 2 for v in x)) > 5 * best_time(lambda: (x * 2).sum()))
```
<!--output-->
```text
True True
```

The two sums are equal, and the vectorized version is more than five times faster (in practice, on the order of twenty to a hundred times). The practical message is simple: **when you write a loop over the rows of a table, look for the equivalent vectorized operation**. pandas and NumPy have one for almost every need.

NumPy also provides direct statistical functions (`mean`, `std`, `percentile`, `corrcoef`) and `where`, which is the vectorized "if". Let us use it to spot the **exceptional days**: those whose revenue exceeds the mean by more than one standard deviation.

```python
revenue = days["revenue"].to_numpy()
threshold = revenue.mean() + revenue.std()
strong = np.where(revenue > threshold, "strong", "normal")
print(round(revenue.mean(), 1), round(revenue.std(), 1), round(threshold, 1), (strong == "strong").sum())
print(round(days.loc[strong == "strong", "date"].dt.month.isin([11, 12]).mean() * 100))
```
<!--output-->
```text
3333.2 1329.2 4662.4 172
58
```

The average revenue of a day is \$3,333.20, with a standard deviation of \$1,329.20; 172 days out of 1,096 exceed \$4,662.40. More than half of them (58%) fall in November and December: this is the year-end season that the weekly curve of section 4.3.6 already showed. (The next volume of this series, on data preparation, takes up the question again: is an "exceptional" day an **error** or an **event**?)

> ⚠️ **Pitfall: `random` without a seed.** Any calculation that draws random numbers must fix a **seed** (`np.random.default_rng(0)`) if you want to get the same result the next time you run it. Without a seed, two runs of the same notebook would give two different numbers, and nobody would know which one to believe.

### 4.6.2 polars: a fast alternative to pandas

**polars** is a more recent library than pandas, written for speed: it uses all the processor's cores, and can optimize a calculation **before** running it. It stands out for a syntax based on **expressions**: you describe what you want to compute with `pl.col("name")`, and polars decides how to run it. Here is the calculation of revenue by year and by channel, the same as in 4.3.2.

```python
import polars as pl
pl.Config.set_tbl_formatting("MARKDOWN")
pl.Config.set_tbl_hide_dataframe_shape(True)
lines_pl = pl.read_csv("data/order_lines.csv")
orders_pl = pl.read_csv("data/orders.csv", try_parse_dates=True)
res_pl = (lines_pl.join(orders_pl, on="order_id")
          .with_columns(year=pl.col("order_date").dt.year())
          .group_by("year", "channel").agg(revenue=pl.col("amount").sum().round(0))
          .sort("year", "channel"))
print(res_pl.head(4))
```
<!--output-->
```text
| year | channel | revenue  |
| ---  | ---     | ---      |
| i32  | str     | f64      |
|------|---------|----------|
| 2023 | Shop    | 593612.0 |
| 2023 | Social  | 122880.0 |
| 2023 | Website | 422440.0 |
| 2024 | Shop    | 558143.0 |
```

You can recognize each step: join (`join`), computed column (`with_columns`), grouping (`group_by` then `agg`), sort (`sort`). Unlike pandas, polars has **no row index**, and it shows the **type** of each column under its name. The figures are those of pandas, which we can check rather than take on trust:

```python
pd_revenue = wide.reset_index().melt(id_vars="year", var_name="channel", value_name="revenue").sort_values(["year", "channel"])
print(np.allclose(res_pl["revenue"].to_numpy(), pd_revenue["revenue"].to_numpy()))
```
<!--output-->
```text
True
```

The great strength of polars is its **lazy** mode. Instead of reading the file and computing right away, `scan_csv` only **describes** the calculation: nothing runs before the call to `collect`. Polars can then look at the whole plan, read only the useful columns, and remove the unnecessary steps. On a file of several gigabytes, this optimization makes the difference between a calculation that fits in memory and one that does not.

```python
plan = (pl.scan_csv("data/order_lines.csv")
        .group_by("product_id").agg(revenue=pl.col("amount").sum().round(2))
        .sort("revenue", descending=True).head(3))
print(plan.collect())
```
<!--output-->
```text
| product_id | revenue   |
| ---        | ---       |
| i64        | f64       |
|------------|-----------|
| 86         | 175236.24 |
| 87         | 128420.16 |
| 82         | 127162.57 |
```

The three products that bring in the most revenue (numbers 86, 87, and 82) are obtained without loading the columns that the calculation does not need. Both libraries have their place: pandas is everywhere, very well documented, and sufficient for the vast majority of analyses; polars shines on **large volumes** or when speed matters. Being able to read both is an advantage.

| Operation | pandas | polars |
|---|---|---|
| Read | `pd.read_csv("f.csv")` | `pl.read_csv("f.csv")`, `pl.scan_csv` (lazy) |
| Filter | `df[df["a"] > 3]` | `df.filter(pl.col("a") > 3)` |
| Create a column | `df.assign(c=...)` | `df.with_columns(c=...)` |
| Group | `df.groupby("g").agg(...)` | `df.group_by("g").agg(...)` |
| Sort | `df.sort_values("a")` | `df.sort("a")` |
| Run a lazy plan | (not applicable) | `.collect()` |

### 4.6.3 Reports with Jupyter

An executed notebook already contains the text, the code, and the results: you only have to **convert** it to get a report that can be read by someone who has neither Python nor Jupyter. The `nbconvert` library turns a notebook into an HTML page. Let us take the notebook of 4.4.2, run it, and build its report.

```python
from nbconvert import HTMLExporter
nb_report, _ = T.run_notebook(cells, os.getcwd())
html, _ = HTMLExporter().from_notebook_node(nb_report)
print(len(html) > 10_000, "Revenue 2025" in html, "1324763.72" in html)
```
<!--output-->
```text
True True True
```

The HTML page contains the notebook's title and the number computed by the code cell. On the command line, the same operation takes one line, which runs the notebook **and then** converts it. Combined with a task scheduler (see 4.3.6), it produces an up-to-date report every Monday without anyone opening Jupyter.

```bash noexec
jupyter nbconvert --to html --execute report.ipynb      # not run here: the file is written outside the book
```

For a single notebook to serve several weeks or several channels, you give it **parameters**: a cell at the top sets the week and the year, which a tool (for example `papermill`, not installed here: check what your environment offers) replaces before running it. This is the principle of the Monday table: a single recipe, parameters that change, reports that build themselves.

> ✅ **Key takeaways.** NumPy is the computing engine of pandas: a **vectorized** operation applies to a whole array at once, much faster than a loop; always fix a **seed** for random draws. polars is a fast alternative, based on **expressions** and on a **lazy** mode that optimizes the calculation before running it. `nbconvert` turns an executed notebook into an HTML report, and this can be automated.

> 📒 **Practice.** Workbook, chapter 4: application 4.10, exercise 4.13.
