## 2.1 ETL principles

A data pipeline is a chain that takes files or tables we do not control and turns them into tables we can rely on. This section gives the vocabulary and the three ideas that separate a script that works once from a chain that lasts: we **separate** reading, transforming, and loading; we **never write** to the raw copy; and above all we make the load **idempotent**, meaning that we can run it again without changing the result.

### 2.1.1 Three verbs and a chain

**ETL** stands for three verbs: **E**xtract (pull the data out of their source), **T**ransform (shape them and check them), **L**oad (write them to the warehouse). These three actions are found in every system, in very different clothes: a notebook, a scheduled script, a graphical tool, or a cloud service.

```python hide
P.fig_chain("ch02-etl-chain.png")
```
<!--output-->
```text
figure: ch02-etl-chain.png
```

![The loading chain of this chapter: the delivered files are copied as they are into a landing folder, transformed and checked, then loaded into the warehouse; what is rejected goes to quarantine with its reason, and every run leaves a trace in the log and in the table of runs. Drawn diagram.](figures/ch02-etl-chain.png)

Three words in the diagram deserve a definition right away.

- The **landing folder** (also called the *staging area*) is a **raw** copy of what arrived. We correct nothing in it. If a transformation rule turns out to be wrong three months from now, we can redo the calculation from the raw data; if we had corrected the raw data, we no longer could.
- The **warehouse** is the clean database, organized into facts and dimensions (chapter 1 of this volume, sections 1.2 and 1.3). Here, a fact table of order lines and two dimensions, the customer and the product.
- The **marts** (or *data marts*) are smaller tables or views, built on the warehouse for a specific use: the owner's dashboard, for example.

One last word of vocabulary. We say **ELT** when the last two letters swap places: the data are first loaded almost raw into the warehouse, then transformed *inside* the warehouse, in SQL. This variant has become common with cloud warehouses, which compute fast on large volumes. We come back to it at the end of the section.

### 2.1.2 Extract: read what arrives, without modifying it

Extraction is the most thankless step and the one that causes the most failures. The rule is simple: **read everything as text**, and interpret nothing at this stage. Tools interpret too quickly: asked for dates, pandas reads "03/04/2025" as best it can (March 4 or April 3?); by default, it turns an identifier with a leading zero into a number, and it leaves a column of amounts as text because of one comma. If we read as text, everything remains possible afterward, and nothing is lost.

Here is the function that reads a file from the landing folder. It tries UTF-8, falls back on the older `cp1252` encoding when the file is not UTF-8, and refuses an empty file.

```python
COLUMNS = ["line_id", "order_id", "order_date", "customer_id",
           "channel", "product_id", "quantity", "amount"]

def read_raw(path):
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("cp1252")
    if not text.strip():
        raise ValueError("empty file")
    return pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
```

What does it give on the fifteen files of the landing folder? Let us look only at the ones that cause trouble, comparing the number of rows read with the number announced by the manifest, and the columns found with the columns expected.

```python hide-code
diag = []
for _, f in man.iterrows():
    try:
        d = read_raw(os.path.join(LANDING, f["file"]))
        diag.append((f["file"], len(d), f["announced_rows"], sorted(set(COLUMNS) ^ set(d.columns))))
    except ValueError as e:
        diag.append((f["file"], 0, f["announced_rows"], [str(e)]))
diag = pd.DataFrame(diag, columns=["file", "read", "announced", "column mismatch"])
print(diag[(diag["read"] != diag["announced"]) | (diag["column mismatch"].str.len() > 0)].to_string(index=False))
```
<!--output-->
```text
              file  read  announced      column mismatch
orders_2025-05.csv  2388       2388 [amount, line_total]
orders_2025-09.csv     0       2522         [empty file]
orders_2025-10.csv  2249       2645                   []
```

Three files stand out: May, whose amount column has another name; September, **empty**; and October, **truncated** (the one from the introduction). As for the August file, it is read without an error, and yet it deserves suspicion: it is encoded in `cp1252`, and a wrong decoding often raises no error, it simply produces strange characters. Let us look at the channels it contains.

```python
print(list(read_raw(os.path.join(LANDING, "orders_2025-08.csv"))["channel"].unique()))
```
<!--output-->
```text
['Shop', 'Website', 'Social\xa0']
```

The third label ends with `\xa0`. This is a **nonbreaking space**, invisible on screen, the kind that slips in when a label is pasted from a web page or a word processor. In `cp1252` it is the single byte `0xA0`, which makes no sense on its own in UTF-8: that byte is what made the first decoding fail. The fallback to `cp1252` worked, and the transformation will strip this space. But the fallback is a **bet**. Had the file been in a third encoding, we would have obtained wrong text without knowing it. In a serious chain, we detect this: we check that the values of the category columns belong to the known list (which is what the transformation will do).

> ⚠️ **Pitfall: a file that "opens" is not a correct file.** A file that is empty, truncated, badly encoded, or renamed often opens without an error. The **manifest** (the number of rows the exporter announces) is the simplest check at the source: on its own, it would have caught the truncated October and the empty September. Ask the team that exports the data for one, as you would ask for a delivery slip.

### 2.1.3 Transform: a contract, rules, a quarantine

The transformation does two distinct things. First, it checks that the delivery respects the **data contract**, the written agreement between whoever produces the file and whoever consumes it. Then it applies **rules** row by row: types, allowed values, consistency with the reference tables.

Our contract fits in one table.

| Column | Expected type | Rule |
|---|---|---|
| `line_id` | integer | natural key, unique across all deliveries |
| `order_id` | integer | not empty |
| `order_date` | date | written `YYYY-MM-DD` (or `DD/MM/YYYY`, tolerated) |
| `customer_id` | integer | must exist in the customer table |
| `channel` | text | `Shop`, `Website`, or `Social` (spaces around the label tolerated) |
| `product_id` | integer | not empty |
| `quantity` | integer | not empty |
| `amount` | number | amount of the line with tax, **not negative** (credit notes go through another channel) |

A delivery that does not have the right columns **stops**: there is no point in guessing. A delivery that has the right columns but contains a few incorrect rows **continues**, and the incorrect rows are set aside with their reason. Here first is the "columns" part, which also recognizes the other name of a renamed column.

```python
ALIAS = {"line_total": "amount"}

def apply_contract(df):
    df = df.rename(columns=ALIAS)
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise ValueError("missing columns: " + ", ".join(missing))
    return df[COLUMNS]

def extract(path):
    return apply_contract(read_raw(path))
```

Then the "rows" part. It converts the types (an unreadable value becomes a missing value, never an error that stops everything), looks for the rows that break a rule, and returns **two** tables: the valid rows and the rejected rows, each with its reason.

```python
CHANNELS = {"Shop", "Website", "Social"}
NUMBERS = ["line_id", "order_id", "customer_id", "product_id", "quantity", "amount"]

def transform(df, customers):
    d = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    d = d.fillna(pd.to_datetime(df["order_date"], format="%d/%m/%Y", errors="coerce"))
    t = df.assign(order_date=d, channel=df["channel"].str.strip(),
                  **{c: pd.to_numeric(df[c], errors="coerce") for c in NUMBERS})
    reason = np.select([df.duplicated(), t.isna().any(axis=1), ~t["channel"].isin(CHANNELS),
                        t["amount"] < 0, ~t["customer_id"].isin(customers)],
                       ["exact duplicate", "unreadable or missing value", "unknown channel",
                        "negative amount", "unknown customer"], default="")
    ok = reason == ""
    valid = t[ok].astype({c: "int64" for c in NUMBERS[:5]}).reset_index(drop=True)
    rejects = df[~ok].assign(reason=reason[~ok], row_number=np.flatnonzero(~ok) + 2)
    return valid, rejects.reset_index(drop=True)
```

Two details matter. The rules are applied in the order of the list: a row that is both duplicated and faulty is reported as "exact duplicate" rather than as a fault, which avoids counting it twice. And the tolerances are written **in the contract** rather than left to chance: the July file writes its dates as `DD/MM/YYYY`, and the August file adds a space after a channel name. Let us try the April file.

```python
customers = set(pd.read_csv(os.path.join(os.environ["DATA"], "customers.csv"))["customer_id"])
valid, rejects = transform(extract(os.path.join(LANDING, "orders_2025-04.csv")), customers)
print(fmt(len(valid), 0), "valid rows,", len(rejects), "rejected")
print(rejects[["row_number", "line_id", "customer_id", "amount", "reason"]].to_string(index=False))
```
<!--output-->
```text
2,225 valid rows, 3 rejected
 row_number line_id customer_id amount           reason
        713  900019        4598 -72.83  negative amount
        906  900001       90001  18.44 unknown customer
       1666  900013       90013   32.2 unknown customer
```

The three rejected rows are two "orphan rows" (the customer does not exist in the customer table) and one negative amount: in real life, a credit note entered by mistake among the orders.

> 💡 **Intuition: we do not throw away, we set aside.** Silently deleting a doubtful row amounts to saying "this sale never happened". Putting it in **quarantine** with its reason makes it possible to correct it at the source, to bring it back in, or to decide knowingly to leave it out. The numbers in the report must then be read as "excluding rows in quarantine", and the number of rows concerned must be known.

### 2.1.4 Load: full or incremental

Once we have the valid rows, we must write them to the warehouse. There are two main ways to do it.

| | **Full** load | **Incremental** load |
|---|---|---|
| Principle | empty the target, reload everything | add only what is new or modified |
| Advantage | simple, cannot drift | fast, suited to large volumes and to histories |
| Risk | slow when volumes grow; a window during which the target is empty | losing corrections, doubling rows |
| Suited to | small tables, **dimensions** (customers, products) | large **facts** (order lines) |

The dimensions of our warehouse are small (6,000 customers, 120 products): we reload them in full at each run. The facts (nearly 30,000 rows this year, far more in practice) are loaded in increments.

For an increment, we need a way to know "what is new". The most widespread method is the **watermark**: we keep the latest date already loaded and take only the more recent rows. It is simple, it is tempting, and it is exactly what would have kept the **wrong amounts of March**. Let us compute what the watermark would have let through when the corrected file arrives.

```python hide-code
warehouse = P.new_warehouse()
for f in ["orders_2025-01.csv", "orders_2025-02.csv", "orders_2025-03.csv"]:
    v, _ = transform(extract(os.path.join(LANDING, f)), customers)
    P.load(warehouse, v, f)
watermark = warehouse.execute("SELECT max(order_date) FROM fact_line").fetchone()[0]
v2, _ = transform(extract(os.path.join(LANDING, "orders_2025-03_v2.csv")), customers)
print("watermark:", watermark, "| rows of the resend kept by the watermark:", int((v2["order_date"] > pd.Timestamp(watermark)).sum()), "of", fmt(len(v2), 0))
```
<!--output-->
```text
watermark: 2025-03-31 | rows of the resend kept by the watermark: 0 of 2,023
```

The corrected March file concerns **past dates**: none of its rows is more recent than the watermark, so none is loaded, and the wrong amounts stay in the warehouse. A date watermark suits data that **never change after the fact** (events). As soon as a source corrects its deliveries, we need another strategy: load by **batch** (the delivered file) and **merge on the natural key**.

### 2.1.5 Idempotence: running again without danger

An operation is **idempotent** when doing it twice gives the same result as doing it once. For a pipeline, this is the most precious property: we can run it again after a failure, replay a month, correct a rule and reload, without wondering "have I already loaded this one?".

The simplest load, the **append**, is not idempotent. A load by **merge** on the natural key (also called an *upsert*, for *update* or *insert*) is: if the row exists, we replace it; if not, we add it. Here are the two, side by side.

```python
warehouse.execute("CREATE TABLE fact_append AS SELECT * FROM fact_line WHERE false")
warehouse.execute("DELETE FROM fact_line")

def load_append(con, v, file):
    con.register("batch", v.assign(file=file)[COLUMNS + ["file"]])
    con.execute("INSERT INTO fact_append SELECT * FROM batch")
```

The merge is the one in the module, `P.load`: a single SQL statement, `INSERT OR REPLACE`, which relies on the primary key declared on `line_id`. Let us replay the history of the first quarter: three deliveries, the accidental rerun of March (the scheduler restarted), then the corrected file.

```python hide-code
history = [("January", "orders_2025-01.csv"), ("February", "orders_2025-02.csv"), ("March", "orders_2025-03.csv"),
           ("March rerun", "orders_2025-03.csv"), ("March corrected", "orders_2025-03_v2.csv")]
results = []
for name, f in history:
    v, _ = transform(extract(os.path.join(LANDING, f)), customers)
    load_append(warehouse, v, f)
    P.load(warehouse, v, f)
    results.append((name, *[warehouse.execute(f"SELECT round(sum(amount), 2) FROM {t}").fetchone()[0] for t in ("fact_append", "fact_line")]))
table = pd.DataFrame(results, columns=["step", "plain append ($)", "merge ($)"])
table.index = table.index + 1
print(table.to_string(float_format=lambda x: fmt(x, 2)))
```
<!--output-->
```text
              step  plain append ($)  merge ($)
1          January         89,178.95  89,178.95
2         February        161,821.39 161,821.39
3            March        256,012.48 256,012.48
4      March rerun        350,203.57 256,012.48
5  March corrected        439,990.87 251,608.69
```

```python hide
true_q1 = sum(TRUTH["by_month"][m]["total_original"] for m in ("2025-01", "2025-02", "2025-03"))
P.fig_idempotence([r[0] for r in results], [r[1] for r in results], [r[2] for r in results], true_q1, "ch02-idempotence.png")
assert round(true_q1, 2) == results[-1][2]
```
<!--output-->
```text
figure: ch02-idempotence.png
```

![Revenue with tax loaded after each of the five deliveries of the first quarter, by a plain append (orange) and by a merge on the key (blue). The dashed line is the true total of the quarter. The merge corrects the wrong March amounts when the corrected file arrives; the append counts the March sales twice, then three times.](figures/ch02-idempotence.png)

The result leaves no room for doubt. After the rerun of March, the plain append has **doubled** the month's sales; after the corrected file, it holds **three copies** of them, with a total that has nothing to do with reality any more. The merge stays stable when March is rerun and **corrects itself** when the resend arrives: it lands on the true total of the quarter, \$251,609.

We can turn this property into a test that stays in the chain: a **fingerprint** of the state of the table, computed before and after a repeated run.

```python
def fingerprint(con):
    return con.execute("""SELECT count(*), round(sum(amount), 2),
           md5(string_agg(line_id || ':' || amount, ',' ORDER BY line_id)) FROM fact_line""").fetchone()
before = fingerprint(warehouse)
P.load(warehouse, v2, "orders_2025-03_v2.csv")
print("same state after reloading:", before == fingerprint(warehouse))
```
<!--output-->
```text
same state after reloading: True
```

There are other ways to obtain idempotence, each with its uses.

| Strategy | How | When to use it |
|---|---|---|
| **Merge on the key** | `INSERT OR REPLACE` / `MERGE` on the natural key | rows that may be corrected after the fact (our case) |
| **Partition replacement** | delete the whole month, reload the month | no reliable key, but a clean split (by month) |
| **Truncate and reload** | empty the table, reload everything | small tables, dimensions |
| **Deduplication on read** | load everything, the view keeps the most recent row | a target where updates are expensive |

> ⚠️ **Pitfall: idempotence does not make the key safe.** The merge assumes that `line_id` **really** identifies one row across all deliveries. If the source recycled its identifiers from one month to the next, the merge would overwrite sales with other, more recent sales, without an error. The natural key is a **contract**, just like the columns: we check it (uniqueness, stability) before building on it.

### 2.1.6 ELT: letting the warehouse compute

In our chain, the transformation is done in pandas, **before** the load: that is ETL. Once the data are cleanly loaded, aggregations (revenue by month and by channel, for example) are better done in SQL, **inside** the warehouse: that is ELT. The two are not opposed. Before the load, we transform what belongs to the **file** (encoding, dates, contract); after it, we transform what belongs to the **analysis** (aggregates, metrics).

Here is the monthly revenue mart, defined by a SQL view: the warehouse stores only the definition, and the calculation happens on reading. Since our amounts include 20% sales tax, dividing by 1.2 gives the revenue before tax.

```python
warehouse.execute("""CREATE OR REPLACE VIEW mart_monthly_revenue AS
    SELECT strftime(order_date, '%Y-%m') AS month, channel, count(DISTINCT order_id) AS orders,
           round(sum(amount), 2) AS revenue_with_tax, round(sum(amount) / 1.2, 2) AS revenue_before_tax
    FROM fact_line GROUP BY ALL""")
print(warehouse.execute("""SELECT * FROM mart_monthly_revenue
                           WHERE month = '2025-03' ORDER BY channel""").df().to_string(index=False))
```
<!--output-->
```text
  month channel  orders  revenue_with_tax  revenue_before_tax
2025-03    Shop     402          39038.90            32532.42
2025-03  Social      90           8440.16             7033.47
2025-03 Website     398          42308.24            35256.87
```

We do not trust a calculation until another tool has confirmed it. Let us recompute the same mart with pandas, from the rows of the warehouse, and compare.

```python hide-code
rows = warehouse.execute("SELECT * FROM fact_line").df()
pd_mart = rows.assign(month=rows["order_date"].dt.strftime("%Y-%m")).groupby(["month", "channel"]).agg(revenue_with_tax=("amount", "sum")).round(2)
sql_mart = warehouse.execute("SELECT month, channel, revenue_with_tax FROM mart_monthly_revenue").df().set_index(["month", "channel"])
print("largest gap between SQL and pandas: $" + fmt((pd_mart["revenue_with_tax"] - sql_mart["revenue_with_tax"]).abs().max(), 2), "over", len(sql_mart), "cells")
```
<!--output-->
```text
largest gap between SQL and pandas: $0.00 over 9 cells
```

> 🧭 **In practice: ETL or ELT?** For files of a few megabytes, the distinction is academic. It matters when volumes exceed the memory of one machine (we then want to compute where the data are) and when several teams reuse the same tables (the SQL logic then lives in the warehouse, versioned, tested, and shared: see the models of section 2.4).

> ✅ **Key takeaways.**
> - A pipeline separates three actions: **extract** (read as text, interpreting nothing), **transform** (contract, types, rules, quarantine), **load** (write to the warehouse).
> - The **raw landing folder** is never modified: that is what makes it possible to redo a calculation.
> - Doubtful rows go to **quarantine with their reason**; they do not disappear.
> - A date watermark misses **corrections**; a **merge on the natural key** absorbs them.
> - A load is **idempotent** when running it again gives the same state; a fingerprint checks it.
> - The delivery manifest (number of rows announced) is the cheapest check at the source.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.3, exercises 2.1 to 2.4.
