# Chapter 2: ETL and Workflow Automation

> "A number made by hand is right only on the Mondays when nobody is on vacation."


## The Monday you were not there

Every Monday morning, the owner receives the weekly update: the revenue of the current month, by channel, with the number of orders and the average order value. Since the beginning of the year, you have been the one who makes it. The order system drops one file a month; you open it, you fix what needs fixing (a badly written date, a renamed column, a few duplicate rows), you paste the result into the tracking workbook, you refresh the pivot tables, then you send the message. Forty-five minutes, when all goes well.

One Monday in November, you are on vacation. A colleague takes over, in good faith. They open the October file, delivered on November 3, paste it, and send. Nobody notices anything. Here is what the file really contained.

```python
path = os.path.join(LANDING, "orders_2025-10.csv")
received = pd.read_csv(path)
actual = TRUTH["by_month"]["2025-10"]["total_original"]
print("rows in the delivered file:", fmt(len(received), 0))
print("revenue in the file: $" + fmt(received["amount"].sum(), 0))
print("actual October revenue: $" + fmt(actual, 0))
print("gap: " + fmt((received["amount"].sum() / actual - 1) * 100, 1, True) + "%")
```
<!--output-->
```text
rows in the delivered file: 2,249
revenue in the file: $102,601
actual October revenue: $120,064
gap: -14.5%
```

The file was **cut off on the way**: about one row in seven is missing, and with it almost fifteen percent of the revenue. Yet the exporter announced 2,645 rows, but nobody compared that number with what arrived. For three weeks, the owner made decisions with an October figure that was nearly \$17,500 too low. There is no calculation error here: there is a **process** that checks nothing and depends on one person.

> 💡 **Intuition.** It is not the person on vacation who failed, it is the chain. A manual chain rests on the eye of someone who "senses" that something is off; a program only has the checks we wrote for it. Automation is therefore not "doing it faster": it is **writing down what the eye did without saying so**.

This chapter builds, step by step, the chain that would have prevented this. It reads the files that arrive, checks them, sets aside what is doubtful, loads the rest into a warehouse without ever loading it twice, runs at a set time, records what it does in a log, raises the alarm when it fails, and sends the report. Each piece is simple. The work lies in making them hold together.

## The path through this chapter

Each section starts from a question that someone really asks.

| Section | The starting question | What you will be able to do |
|---|---|---|
| **2.1 ETL principles** | "How do we get from a delivered file to a table we can trust?" | extract, transform, load; full or incremental load; **idempotence** (running again without doubling) |
| **2.2 Scheduled scripts and pipelines** | "What if it started by itself, on the 3rd of every month?" | split into steps, set parameters, run from the command line, schedule (cron, APScheduler), catch up on missed months, prevent two simultaneous runs |
| **2.3 Errors and logging** | "How do we know that it worked, and why it did not?" | log, table of runs, quarantine, checks before and after, retries, **useful alerts** |
| **➕ 2.4 Orchestration tools** | "Is there something sturdier than my script?" | what dbt, Airflow, and low-code tools do (described, not run); two toys that we do run, to understand the principle |
| **➕ 2.5 Robotic automation** | "And when there is neither a file nor an API?" | when a robot that operates a screen is justified, and why it remains the last resort |
| **➕ 2.6 APIs and distribution** | "How do we read an online service, and send the report?" | read a paginated API with retries, manage secrets, send an email with an attachment, think about distribution |

Sections 2.1 to 2.3 form the core path and are read in order. The next three are optional and independent of one another.

## The chapter's data

> 📦 **The data.** A **landing folder** of files delivered by the shop's order system, in `data/ch02-landing/`, and two reference tables from Volume III (`customers.csv`, `products.csv`). Everything is **simulated**, with a fixed seed (script `build/tools_ch02.py`).

The landing folder holds one file per month of 2025 (`orders_2025-01.csv` to `orders_2025-12.csv`), with one row per **order line** (line and order identifiers, date, customer, channel, product, quantity, amount with tax), and a **manifest** that gives, for each file, its delivery date and the number of rows the exporter says it wrote. As in the earlier volumes, every amount includes sales tax, at the example rate of 20%. The total of the original rows is that of Volume III: 29,827 rows, 12,946 orders, \$1,324,764 of revenue with tax in 2025.

Three months were delivered **twice**: a first, defective file, then a resend with the suffix `_v2`.

```python
man = P.manifest(LANDING)
print("files:", len(man), "| months:", man["month"].nunique(),
      "| rows announced in total:", fmt(man["announced_rows"].sum(), 0))
print(man.groupby("month").size().loc[lambda s: s > 1].rename("files").to_string())
```
<!--output-->
```text
files: 15 | months: 12 | rows announced in total: 37,074
month
2025-03    2
2025-09    2
2025-10    2
```

The files are not all clean, and that is on purpose: a format that changes during the year, a different encoding, an empty file, duplicate rows, unknown customers. You will discover them along the way, as in real life, and the complete list (the "built-in truth") is given in the chapter summary so that you can judge what your pipeline found.

> ⚠️ **Pitfall: a realistic example, not a toy.** The files are small (less than 200 KB), but the defects are the kind you really meet. A pipeline that only handles the clean case has not been tested.

## What this chapter assumes

- **SQL and Python**: Volume I, chapters 3 and 4 (we use **DuckDB**, a database that fits in one file and is queried in SQL, as a local warehouse; Volume I, section 3.6.4).
- **Cleaning and quality checks**: Volume II, chapter 1 (formats, dates, duplicates), section 3.2 (validation checks), and section 3.5 (pandera). Here we do not redo those checks: we **plug them into a chain that starts by itself**.
- **A simple automated report**: Volume IV, section 4.4 (a program that produces the week's report). This chapter is its industrial extension: everything that must surround it before we can **trust it on a Monday when you are away**.
- **Data warehouse**: chapter 1 of this volume. We refer to it for the star schema (section 1.2) and the grain (section 1.3). The target of this chapter is a minimal version of it, explained as we go.

## What is run, and what is not

All the code in this chapter runs on an ordinary machine, offline: the warehouse is a DuckDB file created in a temporary folder, the "scheduling" uses the APScheduler library with intervals of a few seconds, the API is a small service started locally on port 20120 and then stopped, and the email server is a local **test** server on port 20130: no message leaves the machine. The products that are not installed here (dbt, Airflow, Power Automate, UiPath, cloud warehouses) are **described, never run**, and every piece of code that concerns them carries the words "not run here". The menus and parameter names of these products change from one version to the next: check them in the documentation of your version.


## 2.1 ETL principles

A data pipeline is a chain that takes files or tables we do not control and turns them into tables we can rely on. This section gives the vocabulary and the three ideas that separate a script that works once from a chain that lasts: we **separate** reading, transforming, and loading; we **never write** to the raw copy; and above all we make the load **idempotent**, meaning that we can run it again without changing the result.

### 2.1.1 Three verbs and a chain

**ETL** stands for three verbs: **E**xtract (pull the data out of their source), **T**ransform (shape them and check them), **L**oad (write them to the warehouse). These three actions are found in every system, in very different clothes: a notebook, a scheduled script, a graphical tool, or a cloud service.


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

```text
              step  plain append ($)  merge ($)
1          January         89,178.95  89,178.95
2         February        161,821.39 161,821.39
3            March        256,012.48 256,012.48
4      March rerun        350,203.57 256,012.48
5  March corrected        439,990.87 251,608.69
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


## 2.2 Scheduled scripts and pipelines

The previous section supplied the parts: read, check, load. For all this to run **without you**, three things remain: splitting the work into steps that follow one another, making it controllable from the outside (a command line, parameters), and triggering it at a set time, knowing how to restart it and how to catch up when it has missed an appointment.

### 2.2.1 A pipeline is a series of steps that depend on one another

A pipeline is not one long script, it is a series of **steps**, each doing one thing and only one. Each step receives what the previous one produced and hands something to the next. This split has three advantages: we can test a step in isolation, we can rerun it alone when it has failed, and we always know **where** the work stopped.

Our steps are those of the diagram in section 2.1: find the month's file, extract it, transform it, load the valid rows, put the others in quarantine, check the result, publish. We write them as a **dependency graph**: for each step, the list of those that must be finished before it.

```python
from graphlib import TopologicalSorter
GRAPH = {"find": set(), "extract": {"find"}, "transform": {"extract"}, "quarantine": {"transform"},
         "load": {"transform"}, "check": {"load"}, "publish": {"check"}}
print(list(TopologicalSorter(GRAPH).static_order()))
```
<!--output-->
```text
['find', 'extract', 'transform', 'quarantine', 'load', 'check', 'publish']
```


![The graph of the steps of the monthly pipeline: each arrow says "the step on the right can start only when the one on the left is finished". The quarantine and the load are independent of each other. Drawn diagram.](figures/ch02-pipeline-dag.png)

The standard module `graphlib` supplies the order of execution: a step never appears before the ones it depends on. This is called a **directed acyclic graph** (*DAG*): directed because the arrows have a direction, acyclic because we can never come back to where we started, otherwise a step would be waiting for its own end. This vocabulary returns in section 2.4, because every orchestrator uses it.

The steps do not only follow one another, they take **parameters**. Our pipeline works for a given month, on a given landing folder, with a given limit on rejected rows: these are parameters, not constants buried in the code. Here is the simplest version of the chain, which takes the month and the target as arguments.

```python
CONFIG = {"landing": LANDING, "max_reject_rate": 0.02}

def latest_version(landing, month):
    m = P.manifest(landing)
    return m[m["month"] == month].sort_values("delivery_date").iloc[-1]

def pipeline(month, target, config=CONFIG):
    f = latest_version(config["landing"], month)
    valid, rejects = transform(extract(os.path.join(config["landing"], f["file"])), customers)
    inserted, updated = P.load(target, valid, f["file"])
    return {"file": f["file"], "inserted": inserted, "updated": updated, "rejected": len(rejects)}
```

This first version announces its limit on rejected rows but does not apply it yet: the complete chain of section 2.3 does. The rule "take the **latest delivered version** of the month" is a business decision, written in a single place: when the March resend arrives, the chain automatically prefers it to the first file. Let us try March twice in a row, on a new warehouse.

```python
wh2 = P.new_warehouse()
cust2 = P.load_dimensions(wh2)
print(pipeline("2025-03", wh2))
print(pipeline("2025-03", wh2))
```
<!--output-->
```text
{'file': 'orders_2025-03_v2.csv', 'inserted': 2023, 'updated': 0, 'rejected': 5}
{'file': 'orders_2025-03_v2.csv', 'inserted': 0, 'updated': 2023, 'rejected': 5}
```

The second call loads nothing new and replaces the 2,023 rows already there: this is the idempotence of section 2.1, at work without our having to think about it. A pipeline that takes the **month as a parameter** and is **idempotent** can be replayed for any month, in any order, as many times as we like: this is the property that makes the rest of the section possible.

> 💡 **Intuition.** Parameters are the buttons of the pipeline, idempotence is its safety net. Without parameters, we cannot replay an old month; without idempotence, we do not dare to.

### 2.2.2 Controlling it from outside: the command line

A scheduler does not know how to call a Python function: it knows how to **run a command** and read its **exit code** (0 if all is well, anything else if not). So our pipeline needs a front door on the command line. The standard module `argparse` takes care of it, with a help page as a bonus.

```python
import argparse
parser = argparse.ArgumentParser(prog="pipeline",
                                 description="Loads the orders delivered each month into the warehouse.")
parser.add_argument("--landing", default="data/ch02-landing", help="folder of the delivered files")
parser.add_argument("--month", help="a single month (YYYY-MM); otherwise every month")
parser.add_argument("--dry-run", action="store_true", help="writes nothing: lists what would be done")
parser.add_argument("--max-reject-rate", type=float, default=0.02,
                    help="maximum share of rejected rows")
print(parser.parse_args(["--month", "2025-03", "--dry-run"]))
```
<!--output-->
```text
Namespace(landing='data/ch02-landing', month='2025-03', dry_run=True, max_reject_rate=0.02)
```

The complete script is `build/tools_ch02.py` (subcommand `pipeline`); it wraps the chain we are building. Let us run it as a scheduler would: in a separate process, reading its output and its exit code. First as a **dry run**, which writes nothing.

```python
import subprocess
def launch(*arguments):
    r = subprocess.run([sys.executable, "build/tools_ch02.py", "pipeline", *arguments],
                       capture_output=True, text=True)
    print(r.stdout.rstrip())
    print("exit code:", r.returncode)
launch("--month", "2025-03", "--dry-run")
```
<!--output-->
```text
[dry run] would load orders_2025-03_v2.csv (2,028 rows announced)
exit code: 0
```

The `--dry-run` option is one of the most useful we can offer: before starting an operation on twelve months, we see what it would do. It is worth something only if it **really does nothing else**; here, it stops before writing anything. Now for real, then with a very strict limit on rejected rows, which should make November fail (25 duplicate rows out of more than 3,400).

```python
launch("--month", "2025-03")
launch("--month", "2025-11", "--max-reject-rate", "0.005")
```
<!--output-->
```text
2025-04-14 06:00:06 INFO    start orders_2025-03_v2.csv
2025-04-14 06:00:09 INFO    end orders_2025-03_v2.csv: 2,023 inserted, 0 updated, 5 rejected
exit code: 0
2025-12-03 06:00:06 INFO    start orders_2025-11.csv
2025-12-03 06:00:09 ERROR   orders_2025-11.csv: CheckFailed: 25 of 3,484 rows rejected (limit 0.50%)
exit code: 1
```

The exit code **1** of the second call is the essential information for the scheduler: it is what triggers an alert, another attempt, or a stop. A script that fails but returns 0 is the worst of all scripts, because nobody is warned.

> ⚠️ **Pitfall: the script that swallows its errors.** An exception caught by a `try/except` that merely prints a message lets the script end "normally". In a pipeline, an error must either be **handled** (we know what to do) or **travel up** to the exit code.

### 2.2.3 Scheduling: cron

On Linux and macOS, the historical scheduler is called **cron**. For each task, we give it an **expression** of five fields that says *when* to start it, followed by the command. Windows has the Task Scheduler, which does the same job with dialog boxes.


![The five fields of a cron expression, here "0 6 3 * *": minute 0, hour 6, day 3 of the month, every month, every day of the week. Drawn diagram.](figures/ch02-cron.png)

Each field accepts the same notations. Hours run from 0 to 23: there is no a.m. or p.m. in cron.

| Notation | Meaning | Example | Reading |
|---|---|---|---|
| `*` | every value | `0 6 * * *` | every day at 6 a.m. |
| `a,b` | list | `0 6,18 * * *` | at 6 a.m. and 6 p.m. |
| `a-b` | range | `0 6 * * 1-5` | at 6 a.m., Monday to Friday |
| `*/n` | step | `*/15 8-18 * * *` | every 15 minutes, from 8:00 a.m. to 6:45 p.m. |

Nothing beats writing a small evaluator to understand this: a function that, for an expression and a date, gives the **next run**. It takes about twenty lines (the code is in `build/tools_ch02.py`). For each field, it computes the set of allowed values (`*`, lists, ranges, steps); then it goes through the days from the given date and returns the first minute that satisfies the five fields. One rule is worth knowing: when the day of the month **and** the day of the week are both specified, classic cron fires if **either one** matches.


The test: from Wednesday, November 5, 2025 at 10:17 a.m., when do four typical expressions fire? We print the next two runs of each.

```python
since = datetime(2025, 11, 5, 10, 17)
for expr in ["0 6 3 * *", "0 6 * * 1", "*/15 8-18 * * 1-5", "30 7 1 * *"]:
    print(f"{expr:20s}", next_run(expr, since), "|", next_run(expr, next_run(expr, since)))
```
<!--output-->
```text
0 6 3 * *            2025-12-03 06:00:00 | 2026-01-03 06:00:00
0 6 * * 1            2025-11-10 06:00:00 | 2025-11-17 06:00:00
*/15 8-18 * * 1-5    2025-11-05 10:30:00 | 2025-11-05 10:45:00
30 7 1 * *           2025-12-01 07:30:00 | 2026-01-01 07:30:00
```

Our evaluator reasons like classic cron. The APScheduler library, which we use just below, also offers `CronTrigger.from_crontab`. You might think that it gives the same answers. Let us compare.

```python
from apscheduler.triggers.cron import CronTrigger
since_utc = since.replace(tzinfo=timezone.utc)
for expr in ["0 6 3 * *", "0 6 * * 1", "0 0 13 * 5"]:
    aps = CronTrigger.from_crontab(expr, timezone="UTC").get_next_fire_time(None, since_utc)
    print(f"{expr:12s} classic cron: {next_run(expr, since)} | APScheduler: {aps.replace(tzinfo=None)}")
```
<!--output-->
```text
0 6 3 * *    classic cron: 2025-12-03 06:00:00 | APScheduler: 2025-12-03 06:00:00
0 6 * * 1    classic cron: 2025-11-10 06:00:00 | APScheduler: 2025-11-11 06:00:00
0 0 13 * 5   classic cron: 2025-11-07 00:00:00 | APScheduler: 2025-12-13 00:00:00
```

The last two results **differ**, and it is not a bug in our evaluator. In the version of APScheduler used here (3.11), the weekday numbers of `from_crontab` **start on Monday** (0 = Monday, so `1` means Tuesday), whereas classic cron starts on Sunday; and when the day of the month **and** the day of the week are both specified, APScheduler requires **both** (a 13th that falls on day number 5 of its own numbering, that is a Saturday, hence December 13), whereas classic cron accepts **either one** (the 13th **or** a Friday, hence Friday, November 7).

> ⚠️ **Pitfall: two "crons" that do not behave alike.** An expression copied from one tool to another may fire on a different day without any error. Two precautions: write the days **as names** (`mon`, `tue`…) when the tool allows it, and **compute the next runs** and read them before going into production. Check the convention in the documentation of your version.

A few pieces of practical advice that save evenings of troubleshooting.

- **The time.** Choose an explicit time zone (the safest: UTC) and avoid the hours when the clocks change: in a zone with daylight saving time, 2:30 a.m. does not exist on one day of the year, and some hour of the night occurs twice on another.
- **The margin.** The file is "delivered on the 3rd": scheduling the load on the 3rd at 6 a.m. is betting that the delivery comes before. A later load is better, or, better still, a pipeline that **checks that the file is there** and tries again later (section 2.3).
- **The owner.** Every scheduled task has a name, a person responsible, and an address for complaints. A task without an owner is a task we discover the day it breaks.

### 2.2.4 Scheduling from Python: APScheduler

When the system's scheduler is not available, or when we want the calendar to be part of the program, we can schedule **from Python**. The **APScheduler** library runs tasks in a separate thread, according to a trigger (interval, cron, single date). To illustrate it without waiting a month, let us use an interval of **one second** and let three runs happen before stopping cleanly.

```python
import threading
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
ticks, done = [], threading.Event()

def task():
    ticks.append(time.monotonic())
    if len(ticks) == 3:
        done.set()

scheduler = BackgroundScheduler()
scheduler.add_job(task, IntervalTrigger(seconds=1))
scheduler.start(); done.wait(timeout=10); scheduler.shutdown(wait=True)
print(len(ticks), "runs, rounded gaps (s):", [round(b - a) for a, b in zip(ticks, ticks[1:])])
```
<!--output-->
```text
3 runs, rounded gaps (s): [1, 1]
```

Three details of this code matter more than the scheduling itself. First, we **wait for a signal** (`done.wait`) rather than for a fixed delay, so that the example is reliable. Next, we stop with `shutdown(wait=True)`, which lets the task in progress finish: a brutal stop could cut a load in half. Finally, the scheduler lives **inside the process**: if the process stops, nothing fires any more. That is its main weakness compared with cron, which the system manages.

Three APScheduler settings are worth knowing, because they decide what happens when the calendar **collides with reality**.

| Setting | The question it answers | Cautious value for a load |
|-----------------|------------------------------|------------------------------|
| `max_instances` | What if the previous task is not finished when the next run is due? | `1`: we do not start two loads in parallel |
| `coalesce` | Several runs were missed (machine off): replay only one, or all of them? | `True`: one is enough, because the pipeline catches up on everything that is missing |
| `misfire_grace_time` | How late can a run start and still be worth starting? | a few hours: a late load is better than no load |

Let us check the first one. A slow task (one second) is scheduled every 0.4 seconds, with `max_instances=1`. It must never run twice at the same time, and the runs that come due while it is working must be **refused** (and reported, never lost silently).

```text
never two at the same time: True | refused runs reported: True
```

### 2.2.5 Rerunning and catching up

The calendar has holes: the machine was off, the file only arrived on the 9th, the scheduler crashed. A good pipeline knows how to **fill the holes** without being told which ones. This is **catching up**, or *backfill*.

The principle is to **compare what should be loaded with what has been**. What should be: the latest delivered version of each month in the manifest. What has been: the successful runs, which our chain records in a table, `runs` (section 2.3). The difference is the list of what remains to be done.

Imagine that the scheduler only worked from January to May, before a machine failure.

```python
h2 = P.Clock("2025-06-04 06:00:00")
last = man.sort_values("delivery_date").groupby("month").tail(1)
for _, f in last.head(5).iterrows():
    P.run(wh2, os.path.join(LANDING, f["file"]), int(f["announced_rows"]), cust2, h2)
print(P.to_catch_up(wh2, LANDING)[["month", "file"]].to_string(index=False))
```
<!--output-->
```text
  month                  file
2025-06    orders_2025-06.csv
2025-07    orders_2025-07.csv
2025-08    orders_2025-08.csv
2025-09 orders_2025-09_v2.csv
2025-10 orders_2025-10_v2.csv
2025-11    orders_2025-11.csv
2025-12    orders_2025-12.csv
```

The list holds the seven months from June to December. All we have to do is replay them: since the load is idempotent, there is no need to wonder whether one of them had been **partially** loaded.

```text
to catch up: 0 | rows loaded: 29,827 | revenue with tax: $1,324,763.72
```

After catching up, nothing is left to do, and the warehouse contains **exactly** the 29,827 original rows and the revenue of Volume III (\$1,324,763.72): the orphan rows, the credit notes, and the duplicates were put in quarantine, and the total of what remains is right, to the cent. Section 2.3 comes back to this reconciliation.

> 💡 **Intuition: scheduling is easy; catching up is what makes a pipeline robust.** A pipeline that only knows how to "do today's work" depends on its own punctuality. A pipeline that knows how to "do everything that is missing" does not care that it missed three appointments.

### 2.2.6 Preventing simultaneous runs

One last danger: two runs at the same time. It happens more often than you would think: a load takes longer than planned and the next task starts, or a colleague reruns by hand while the scheduler is at work. Two processes that write to the same table give an error at best, an inconsistent state at worst.

The answer is a **lock**. On Linux, a file lock (`flock`) has the advantage of being **released automatically** if the process dies: no orphan lock that would block everything until a human steps in.

```python
import fcntl, contextlib

@contextlib.contextmanager
def lock(path):
    with open(path, "w") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("a run is already in progress")
        yield
```

Let us put it to work: a first run takes the lock and does its job, a second one tries to start in the meantime.

```text
{'B': 'refused: a run is already in progress', 'A': 'finished'}
```

The second run is **refused with a clear message** instead of running in parallel. In a real deployment, the lock is a file at a fixed location (for example in the system's temporary folder, named after the pipeline); here, it sits in the temporary folder of the demonstration warehouse, deleted at the end.

> 🧭 **In practice: what to settle before going into production.**
> - **Who** runs it (a service account, not a personal account) and **where** (a machine that is always on, and backed up).
> - **When**, in which time zone, with what margin after the files are delivered.
> - **How to rerun it**: by hand, with a month as a parameter, without breaking anything.
> - **What happens if two runs overlap**, or if one of them is interrupted.
> - **Who is warned** when it fails (section 2.3).

> ✅ **Key takeaways.**
> - A pipeline is a series of **steps** that depend on one another: a directed **graph** without cycles.
> - It takes **parameters** (month, folder, limits) and runs from the **command line**, with a reliable exit code and a **dry run** option.
> - **cron** (or the system's scheduler) starts it; APScheduler schedules from Python. Writing conventions differ from one tool to another: **compute the next runs** before you trust an expression.
> - **Catching up** compares "what should be loaded" with "what has been"; it is safe only if the load is **idempotent**.
> - A **lock** prevents two simultaneous runs; prefer a lock that the system releases if the process dies.

> 📒 **Practice.** Workbook, chapter 2: application 2.4, exercises 2.5 to 2.7.


## 2.3 Error handling and logging

A pipeline that works on the day it goes live proves nothing. What counts is what it does **on the day something goes wrong**, and how quickly you are told and can understand. This section gives our chain what it still lacks: a **log** that tells the story, a **table of runs** that counts, a **quarantine** that keeps what is doubtful, **checks** before and after the load, **retries** for transient failures, and **alerts** that only ring when they should.

### 2.3.1 What can go wrong

Before adding guardrails, we must know what they guard against. The troubles of a pipeline fall into five families, which call for different answers.

| Family | Examples in our landing folder | Answer |
|---|---|---|
| **The source** | file missing, empty (September), truncated (October), resent (March) | check at the source (manifest), alert, wait for a resend |
| **The format** | renamed column (May), dates as `DD/MM/YYYY` (July), encoding (August) | data contract, **written** tolerance, clear failure otherwise |
| **The rows** | duplicates (November), unknown customers, negative amounts | quarantine with a reason, tolerance threshold |
| **The processing** | bug, not enough memory, locked database | exceptions, retries if the failure is transient, log |
| **The orchestration** | duplicate run, forgotten run, scheduler stopped | lock (section 2.2), catch-up, "nothing happened" alert |

Let us put the complete chain to the test: we **replay the history** of the year, delivery after delivery, in the order in which the files arrived. The complete run (`P.run`) contains everything we are about to detail: reading, contract, checks, transformation, load in a transaction, quarantine, trace.

```python
wh3 = P.new_warehouse()
cust3 = P.load_dimensions(wh3)
h3 = P.Clock()
log_file = os.path.join(P.folder_of(wh3), "pipeline.log")
log, buffer = P.make_log(h3, file=log_file)
P.replay(wh3, LANDING, cust3, h3, log)
print(wh3.execute("""SELECT status, count(*) AS runs FROM runs
                     GROUP BY ALL ORDER BY 1""").df().to_string(index=False))
```
<!--output-->
```text
 status  runs
 FAILED     2
SUCCESS    13
```

Of the fifteen deliveries, **two failed**: the empty September file and the truncated October file. In both cases, **nothing was written** to the warehouse, and the resends of October 9 and November 6 were then loaded normally. This is what the colleague who stood in for you in the introduction needed: a failure that is **visible and harmless** rather than a wrong number.

### 2.3.2 The log: telling what we do

The **log** is the account, line by line, of what the pipeline did. Python's standard `logging` module offers the essentials: **levels** of severity, **handlers** that decide where to write (screen, file, server), and **formatters** that decide what it looks like.

| Level | What goes there | Example |
|---|---|---|
| `DEBUG` | technical detail, useful only to understand a bug | "SQL query sent" |
| `INFO` | normal operation: start, end, row counts | "end April: 2,225 rows loaded" |
| `WARNING` | something unusual but not serious | "25 rows in quarantine" |
| `ERROR` | a step failed, the pipeline stops or skips it | "empty file" |
| `CRITICAL` | the whole pipeline is out of service | "warehouse unreachable" |

We set the level of the log: at `INFO`, the `DEBUG` messages are ignored. Here is the principle, with a log that writes to a memory buffer so that we can see what it contains.

```python
stream = io.StringIO()
demo = logging.getLogger("demo")
demo.setLevel(logging.INFO)
handler = logging.StreamHandler(stream)
handler.setFormatter(logging.Formatter("%(levelname)-7s %(message)s"))
demo.addHandler(handler)
demo.debug("query sent")
demo.info("end April: %d rows loaded", 2225)
demo.warning("%d rows in quarantine", 25)
demo.error("empty file")
print(stream.getvalue())
```
<!--output-->
```text
INFO    end April: 2225 rows loaded
WARNING 25 rows in quarantine
ERROR   empty file
```

The `DEBUG` message does not appear: it is below the level we set. In production, we add the date and time to the format (`%(asctime)s`), the name of the program and, for logs that a machine will read, a fixed structure.

A **free-text** log is easy for the eye and hard for a machine. A **structured** log, one JSON line per event, lets us **filter** it ("all the failures of October") and **count** without regular expressions. A formatter of a few lines is enough.

```python
class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({"level": record.levelname, "month": getattr(record, "month", ""),
                           "message": record.getMessage()}, ensure_ascii=False)

handler.setFormatter(JsonFormatter())
demo.info("end %s: %d rows loaded", "orders_2025-04.csv", 2225, extra={"month": "2025-04"})
demo.error("%s is empty", "orders_2025-09.csv", extra={"month": "2025-09"})
print("\n".join(stream.getvalue().splitlines()[-2:]))
```
<!--output-->
```text
{"level": "INFO", "month": "2025-04", "message": "end orders_2025-04.csv: 2225 rows loaded"}
{"level": "ERROR", "month": "2025-09", "message": "orders_2025-09.csv is empty"}
```

So that the outputs of this book are **identical at every run**, the logs of our pipeline use a **fake clock** that moves forward by three seconds at each reading (and jumps to the delivery date of each file). In reality, it would be the system's time. Here is what the year's log wrote around the two failures, in September and October.

```python
excerpt = [l for l in buffer.getvalue().splitlines() if "2025-10-03" <= l[:10] <= "2025-11-06"]
print("\n".join(excerpt))
```
<!--output-->
```text
2025-10-03 06:00:06 INFO    start orders_2025-09.csv
2025-10-03 06:00:12 ERROR   orders_2025-09.csv: EmptySource: orders_2025-09.csv is empty
2025-10-09 06:00:06 INFO    start orders_2025-09_v2.csv
2025-10-09 06:00:12 INFO    end orders_2025-09_v2.csv: 2,521 inserted, 0 updated, 1 rejected
2025-11-03 06:00:06 INFO    start orders_2025-10.csv
2025-11-03 06:00:12 ERROR   orders_2025-10.csv: CheckFailed: 2,249 rows read, 2,645 announced
2025-11-06 06:00:06 INFO    start orders_2025-10_v2.csv
2025-11-06 06:00:12 INFO    end orders_2025-10_v2.csv: 2,644 inserted, 0 updated, 1 rejected
```


![The pipeline's log around the two failures: the empty September file, then the first October file, refused because it contains 2,249 rows when 2,645 were announced; the resends of October 9 and November 6 are loaded normally. Real screenshot of a log generated locally, rendered in HTML (the level is spelled out and in color).](figures/ch02-log.png)

A good log message answers four questions: **what** (which step, which file), **how many** (rows read, loaded, rejected), **with what result** and, in case of error, **why**. It **never** contains a secret (password, access key) or personal data (email address, customer name): a log travels far more than the database does.

> ⚠️ **Pitfall: the log that says everything, or nothing.** A chatty log hides what matters in the noise; a silent log says nothing on the day you need it. Rule of thumb: **one line at the start, one line at the end, one line per decision or anomaly**, with the numbers.

### 2.3.3 The table of runs: the log for machines

The log is made for a human who is searching. To answer questions such as "which month was not loaded?" or "how many rows were rejected this year?", we also keep a **table**: one row per run, with its month, its file, its start and end times, its status, its counters, and its message. This is the table read by the catch-up (section 2.2.5), the alerts (2.3.7) and, later, the dashboard that shows the pipeline's health.

```python
print(wh3.execute("""SELECT month, file, status, rows_read AS read,
                            rows_loaded AS loaded, rows_rejected AS rejected
                     FROM runs WHERE month IN ('2025-09', '2025-10')
                     ORDER BY run_id""").df().to_string(index=False))
```
<!--output-->
```text
  month                  file  status  read  loaded  rejected
2025-09    orders_2025-09.csv  FAILED     0       0         0
2025-09 orders_2025-09_v2.csv SUCCESS  2522    2521         1
2025-10    orders_2025-10.csv  FAILED  2249       0         0
2025-10 orders_2025-10_v2.csv SUCCESS  2645    2644         1
```

The four rows tell both stories at a glance: for September and October, a **failure** (0 rows loaded) followed by a **success** when the resend arrived. The same content, laid out as a calendar, gives the overview of the year.


![The calendar of the year's fifteen runs: a circle for a success, a cross for a failure, placed at the date of the run on the line of the month processed. March, September, and October needed a second delivery; the crosses of September and October are the two failures.](figures/ch02-run-calendar.png)

> 💡 **Intuition.** The log answers "what happened?", the table of runs answers "where do we stand?". We need both, and the table is the one we connect to alerts and dashboards.

### 2.3.4 The quarantine: set aside, do not throw away

The rows that the transformation rejects do not disappear: they are written to the table `rejects`, with the file, the row number in the file, the reason, and the content. Let us look at what the quarantine contains at the end of the year, for the **latest version** delivered for each month (the first versions of March, September, and October are superseded).

```python
latest = man.sort_values("delivery_date").groupby("month").tail(1)["file"].tolist()
q = wh3.execute("""SELECT reason, count(*) AS rows FROM rejects WHERE file IN (SELECT unnest(?))
                   GROUP BY ALL ORDER BY 2 DESC""", [latest]).df()
print(q.to_string(index=False))
```
<!--output-->
```text
          reason  rows
 exact duplicate    25
unknown customer    18
 negative amount     9
```

The quarantine contains exactly the defects that were **injected** into the files: 25 duplicates (all in November), 18 rows whose customer is not in the customer table, and 9 negative amounts. A chain that did not find these numbers would have a defect of its own, in its checks or in its counting.


![The rows in quarantine at the end of the year, by month and by reason: November holds the 25 duplicates, the other months only have a few orphan rows or a few credit notes.](figures/ch02-rejects.png)

The quarantine is a **working tool**, not a trash can. We must decide **who** reads it, **how often**, and **what we do with it**: send the rows back to the source team for correction, or fix the reference table. Here is the case of a customer missing from the customer table: customer 90001 is a new customer that the order system already knew but the customer table did not yet. Once the customer has been added, we **rerun the month**: the quarantined row enters the warehouse, and nothing else changes.

```text
 run  loaded  rejected                   message
   1    2225         3 2,225 inserted, 0 updated
   2    2226         2 1 inserted, 2,225 updated
```

The second run updates the rows already there and adds the one that was in quarantine; the number of rejected rows goes down by one. We corrected at the **source** (the customer table) and then **reran**, instead of editing a row by hand in the warehouse: it is the only way to stay reproducible.

### 2.3.5 Quality checks: before and after

A safe chain checks at **two moments**. Before the load, we verify that what we received is usable; after it, we verify that what we wrote matches what we meant to write. Input checks protect the warehouse; output checks protect the reader of the report. The checking techniques themselves (completeness, validity, consistency) were covered in Volume II (section 3.2): here, we **plug them into** the chain.

| Moment | Check | Our landing folder |
|---|---|---|
| **Before** | the file is not empty | September |
| **Before** | the columns of the contract are there | May (different name, tolerated) |
| **Before** | **rows read = rows announced** by the manifest | October |
| **Before** | the share of rejected rows stays under the limit | limit of 2% |
| **After** | **rows read = rows loaded + rows rejected** (nothing was lost) | every month |
| **After** | **sum of the source amounts = sum loaded + sum rejected** (to the cent) | every month |
| **After** | all the dates fall in the month of the file | every month |
| **After** | the warehouse total matches that of **another source** | see below |

The two conservation checks take a few lines. Let us test them on the March file, first as it is, then after having **lost ten rows** on the way (as would happen with a join that drops rows without anyone noticing).

```python
def reconcile(raw, valid, rejects):
    source = pd.to_numeric(raw["amount"], errors="coerce").sum()
    target = valid["amount"].sum() + pd.to_numeric(rejects["amount"], errors="coerce").sum()
    return {"rows conserved": len(raw) == len(valid) + len(rejects),
            "amounts conserved": bool(abs(source - target) < 0.005)}

raw = extract(os.path.join(LANDING, "orders_2025-03_v2.csv"))
valid, rejects = transform(raw, customers)
print("intact:", reconcile(raw, valid, rejects))
print("ten rows lost:", reconcile(raw, valid.iloc[10:], rejects))
```
<!--output-->
```text
intact: {'rows conserved': True, 'amounts conserved': True}
ten rows lost: {'rows conserved': False, 'amounts conserved': False}
```

The second check is the most precious: it **does not depend on any business rule**. It simply says "everything that went in came out, somewhere", and it catches a whole category of errors (joins that lose or multiply rows, filters that are too greedy) that row-by-row rules do not see.

That leaves the last check in the table, which no longer looks at the file but at **another source**: the warehouse total must match that of the order database of Volume III, which here plays the part of a system independent of the landing folder (Volume II, section 3.3 on reconciliation).

```python
D = os.environ["DATA"]
o25 = pd.read_csv(os.path.join(D, "orders.csv")).query("order_date >= '2025-01-01'")
db_revenue = pd.read_csv(os.path.join(D, "order_lines.csv")).merge(o25[["order_id"]])["amount"].sum()
wh_revenue = wh3.execute("SELECT sum(amount) FROM fact_line").fetchone()[0]
print("database: $" + fmt(db_revenue, 2), "| warehouse: $" + fmt(wh_revenue, 2),
      "| gap: $" + fmt(abs(wh_revenue - db_revenue), 2))
print("same state as after the catch-up:", P.fingerprint(wh3) == P.fingerprint(wh2))
```
<!--output-->
```text
database: $1,324,763.72 | warehouse: $1,324,763.72 | gap: $0.00
same state as after the catch-up: True
```

The gap is zero: the warehouse matches the revenue of the database, **to the cent**, in spite of a truncated file, an empty file, duplicates, and entry errors. And the state obtained by replaying the history in the order of arrival is **identical**, fingerprint included, to that of the catch-up in section 2.2.5, which had loaded only the latest version of each month: idempotence guarantees it.

For checks of **form** (types, allowed values, uniqueness), we can also rely on a validation library such as **pandera** (Volume II, section 3.5), which expresses the contract as a schema and reports **all** the defects at once rather than the first one. Here is the schema of the columns that matter for the report, applied to the valid rows, then to a version in which one amount has been made negative.

```python
import pandera.pandas as pa
schema = pa.DataFrameSchema({"line_id": pa.Column(int, unique=True),
                             "amount": pa.Column(float, pa.Check.ge(0)),
                             "channel": pa.Column(str, pa.Check.isin(CHANNELS))})
schema.validate(valid)
damaged = valid.assign(amount=valid["amount"].where(valid.index != 3, -5.0))
try:
    schema.validate(damaged, lazy=True)
except pa.errors.SchemaErrors as e:
    print(e.failure_cases[["column", "check", "failure_case"]].to_string(index=False))
```
<!--output-->
```text
column                       check  failure_case
amount greater_than_or_equal_to(0)          -5.0
```

> 🧭 **In practice: which check goes where?** **Blocking** checks (empty file, missing columns, conservation violated) stop the load. **Warning** checks (share of rejected rows above a low limit) let the load go through but report it. The limit is a business choice: at 2% of rejected rows, the November file passes (25 rows out of 3,484, or 0.7%); at 0.5%, it would have been refused. What matters is that the limit is **written down**, **adjustable**, and **known** to the owner.

### 2.3.6 Retries: trying again when it can help

Not all failures are alike. A network that drops for a second, a service that answers "too many requests", a database locked for a moment: trying again a little later has every chance of succeeding. An empty file, a missing column, a conservation check violated: trying a hundred times will change nothing.

| Failure | Transient? | What to do |
|---|---|---|
| connection dropped, timeout, overloaded service (429, 503) | **yes** | retry after a wait |
| file missing **for now** (late delivery) | **yes** | retry later, with a time limit |
| empty file, missing column, contract violated | no | stop, warn |
| bug (division by zero, unexpected type) | no | stop, warn, fix |

For transient failures, the classic method is **exponential backoff**: we retry after 1 second, then 2, then 4, adding a little randomness (*jitter*) so that a thousand processes that failed at the same time do not all come back at the same instant. In the code, we **pass the sleeping function as an argument**, so that we can test without waiting.

```python
def with_retries(function, attempts=4, base=1.0, sleep=time.sleep,
                 transient=(ConnectionError, TimeoutError)):
    rng = np.random.default_rng(0)
    for k in range(attempts):
        try:
            return function()
        except transient:
            if k == attempts - 1:
                raise
            sleep(base * 2 ** k * (1 + 0.25 * rng.random()))
```

Here it is on a function that fails twice and then succeeds, and on another that fails for a **permanent** reason:

```text
data received | attempts: 3 | waits (s): [1.2, 2.1]
permanent error, no further attempt: empty file
```

The first failure is overcome in three attempts (the real waits would have been about one second, then two). The second, an empty file, **surfaces right away**: we do not retry what cannot fix itself. Every retry has a **limit** (four attempts here): without one, a pipeline silently retries something it should have reported.

> ⚠️ **Pitfall: retries without idempotence.** Retrying a load that half succeeded doubles rows if the load is not idempotent. One more reason to write loads in a transaction (all or nothing) and by merge, as in section 2.1.

### 2.3.7 Alerts: ringing at the right moment

The log and the table of runs are useless if nobody reads them. The **alert** is what goes and gets someone. The trap works both ways: too few alerts, and we learn of the failure from the owner; too many, and we **stop opening** the messages, including on the day when one of them really matters. This is **alert fatigue**.

The rule that answers it: **alert only on what calls for an action**, by an identified person, who knows what to do. Here is our pipeline's set of rules, sorted by severity.

| Severity | Rule | Expected action |
|---|---|---|
| **Critical** | a month failed and has not been resolved since | contact the source, rerun by hand |
| **Critical** | **no successful load for more than 35 days** | the scheduler may have stopped |
| **Warning** | more than 0.5% of a month's rows in quarantine | read the quarantine, tell the source team |
| *No alert* | one rejected row, an isolated warning, a retry that succeeded | available in the log for whoever wants it |

Let us apply these rules **through the year**, on the dates when they could have been read. For comparison, we also count the alerts that a naive rule would have sent: "warn as soon as a row is rejected or a run fails".

```text
useful alerts over the year: 3 | alerts of a naive rule: 15
2025-09: unresolved failure (EmptySource: orders_2025-09.csv is empty)
2025-10: unresolved failure (CheckFailed: 2,249 rows read, 2,645 announced)
2025-11: 25 of 3,484 rows in quarantine
```

Out of fifteen runs, the naive rule would have rung **every time** (one rejected row is enough: fifteen alerts out of fifteen), against **three** useful alerts: two failures and the month of November. When every run triggers an alert, none of them is an alert any more.

There remains the sneakiest failure, the one that **nothing reports**: if the scheduler has stopped, it does not fail, it **does nothing**, and no rule based on failures is triggered. We catch it with a **heartbeat** (or *dead man's switch*): a rule that alerts when something has **not** happened for longer than expected. Let us check it: if we look on February 20, 2026 and nothing has been loaded since January 3, the 35-day rule is triggered.

```python
print([m for _, m in P.evaluate_alerts(wh3, "2026-02-20") if m.startswith("no successful")])
```
<!--output-->
```text
['no successful load for more than 35 days']
```

This rule must run **somewhere other than in the scheduler it watches** (another machine, a monitoring service): a stopped scheduler would not run it either.

> 🧭 **In practice: a few rules for alerts that help.**
> - **One owner** per alert (a person or a group), and a message that says **what happened, since when, and what to do** first.
> - **No repetition**: an alert already sent is not sent again every day; we send it again if its severity changes.
> - **A different channel for each severity**: a message for "warning", a call or a notification for "critical".
> - **Test the alert path** itself: once a quarter, cause a fake failure and check that someone receives it. An alert that arrives nowhere is worse than no alert at all, because it gives the feeling of being protected.

### 2.3.8 Failing loudly

Everything above comes down to one principle: **a pipeline must fail loudly**. Between a program that crashes with a clear message and a program that delivers a wrong number without a word, the first costs a morning of troubleshooting, the second a decision based on an error. In practice:

- a check that fails **stops** the chain and prevents **publication** (we do not send the report of a month that has not been checked);
- the program returns a nonzero **exit code**, which the scheduler can read;
- the **message** names the file, the check, and the numbers involved ("2,249 rows read, 2,645 announced");
- the warehouse stays in the state it was in **before** (transaction), so no reader comes across a half-loaded state;
- and a **human** is warned, through a channel they read.

> ✅ **Key takeaways.**
> - Five families of trouble: the **source**, the **format**, the **rows**, the **processing**, the **orchestration**. Each has its answer.
> - The **log** tells the story (what, how many, result, why; never a secret or personal data); the **table of runs** counts, and feeds alerts and dashboards.
> - The **quarantine** keeps what is doubtful, with its reason; we correct at the source, then rerun.
> - We check **before** (file not empty, columns, number of rows announced) and **after** (nothing lost in rows or in amounts; match with another source).
> - We **retry** transient failures with exponential backoff and a limit, never permanent ones.
> - Alerts are **rare, actionable, and have an owner**; a **heartbeat** catches the failure that makes no noise.
> - **Failing loudly** is better than being wrong in silence.

> 📒 **Practice.** Workbook, chapter 2: applications 2.5 and 2.6, exercises 2.8 to 2.10.


## 2.4 ➕ Going further: dbt, Airflow, Power Automate, and scheduling with Python

> 🧭 **Optional section.** It describes tools that this book **does not run** (dbt, Airflow, Power Automate): what is said about them comes from their public documentation, without a trial here, and parameter names as well as syntax change from one version to the next. To understand their principle all the same, you will write **two toys** that do run.

Our pipeline fits in a script, a cron job, and a table of runs. That is enough for a shop. When chains multiply (twenty sources, three teams, dashboards that depend on one another), the same needs keep coming back, and we hand them over to dedicated tools.

### 2.4.1 What cron cannot do

cron starts a command at a given time, and that is all. The table compares what it leaves for you to write with what an orchestration tool provides.

| Need | cron + script | Orchestration tool |
|---|---|---|
| **Dependencies** between tasks (task C waits for A **and** B) | write it yourself | declared in a graph, respected by the scheduler |
| **Resuming** at the point of failure | write it yourself | "rerun from the failed task" |
| **History** and interface | a log, a table | an interface that shows each run, its durations, its logs |
| **Catching up** on past dates | write it yourself (section 2.2.5) | built in (we ask it to "replay January 1 to March 31") |
| **Alerts**, automatic retries | write it yourself | settings for each task |
| **Parallelism**, several machines | difficult | provided for |
| **Secrets**, connections | environment variables | built-in vault, or a link to one |

The price is real: an orchestrator is **one more system to install, monitor, update, and secure**. For ten simple tasks, it costs more than it brings.

### 2.4.2 Airflow: scheduling and supervising task graphs

**Apache Airflow** is an open-source orchestrator. In it, we describe a **DAG** (the directed acyclic graph of section 2.2.1) in Python: each node is a **task**, created from an **operator** (run a Python function, a command, a SQL query…), and the dependencies are written with the `>>` operator. The scheduler starts the runs according to a calendar, a web interface shows the state of each task for each date, and each run is attached to a **logical date**: so we can ask the system to replay past dates (*catchup*, *backfill*).

Here is what a DAG for our chain looks like, in the style of Airflow 3. **This code is not run here**, and the syntax (in particular the imports and the calendar parameter) varies with the version: it shows the form, it is not meant to be copied.

```python
from datetime import datetime
from airflow.sdk import DAG
from airflow.providers.standard.operators.python import PythonOperator

with DAG("monthly_orders", start_date=datetime(2025, 1, 1), schedule="0 6 3 * *",
         catchup=True, max_active_runs=1) as dag:
    extract = PythonOperator(task_id="extract", python_callable=extract_file)
    transform = PythonOperator(task_id="transform", python_callable=transform_rows)
    load = PythonOperator(task_id="load", python_callable=load_warehouse, retries=3)
    check = PythonOperator(task_id="check", python_callable=check_load)
    extract >> transform >> load >> check
```

In these lines you will recognize the notions of section 2.2: the cron expression (`schedule`), one run at a time (`max_active_runs`), catching up (`catchup`, to be requested explicitly: it is off by default since Airflow 3), retries (`retries`), and the dependency graph (`>>`). What the tool brings is not a new idea: it is the **plumbing** (interface, history, targeted reruns, alerts) that we would have had to write. What it does **not** do: it does not write the tasks, and a DAG whose tasks are not idempotent replays badly, with Airflow or without it.

### 2.4.3 dbt: transformation in SQL, tested and documented

**dbt** (*data build tool*) looks after a single part of the chain, the transformation **inside the warehouse** (the letter T of the ELT in section 2.1.6). We write **models**: each one is a SQL file that contains a single `SELECT`. A model names the ones it depends on with `{{ ref('name') }}`; from these references, dbt deduces the **build order** and the **lineage graph** (which table depends on which), then creates the tables or the views. We can attach **tests** to them (uniqueness, no empty values, allowed values, reference to another table) and **documentation**.

Here is what a model and its accompanying test file look like. They are **not run here**.

```sql
-- models/revenue_month.sql
{{ config(materialized='table') }}
select strftime(order_date, '%Y-%m') as month, channel, sum(amount) as revenue_with_tax
from {{ ref('stg_lines') }}
group by 1, 2
```

```yaml
# models/revenue_month.yml
models:
  - name: revenue_month
    columns:
      - name: revenue_with_tax
        data_tests: [not_null]      # written "tests:" before dbt 1.8
```

Models can be materialized as a **view** (computed on reading), as a **table** (recomputed at each run), or as an **incremental** table (only the new rows are added). This last mode brings back **exactly** the pitfall of section 2.1.4: if it relies on "the rows more recent than the last date loaded", it misses the **corrections** of old rows, and in practice teams add an overlap window or a merge key. A tool does not excuse you from understanding the problem it solves.

### 2.4.4 Power Automate and "low-code" tools

**Power Automate** (and its equivalents) is a tool for building **flows** out of blocks, without writing code: a **trigger** ("an email arrives with an attachment", "a file is dropped", "every Monday at 7 a.m."), then a series of **actions** (save the attachment in a folder, add a row to a table, send a message) linked to other services by **connectors**. For a simple need ("when the file arrives, copy it to the shared folder and tell the team"), it is quicker than a script, and people who do not program can handle it.

Its limits are those of every graphical tool: heavy transformations are painful in it, licenses and quotas matter, version control and tests come less naturally than with code, and a flow built by someone who then leaves soon becomes **opaque**. A good rule: use it to **trigger and route** (drop, notify, relay), and keep the **calculation** in code that is versioned and tested. *This tool is not run here, and its interface is not reproduced: check what it can do in the documentation of your version.*

### 2.4.5 First toy: a graph runner

To understand what an orchestrator does, let us write one in a few lines. It goes through the graph in order (with the `graphlib` module seen in 2.2.1), runs each task, **skips** those with a failed predecessor, and knows how to **resume** by rerunning only what is not finished.

```python
def run_graph(graph, actions, state=None):
    state = dict(state or {})
    for task in TopologicalSorter(graph).static_order():
        if state.get(task) == "ok":
            continue
        if any(state.get(p) != "ok" for p in graph.get(task, ())):
            state[task] = "skipped"
            continue
        try:
            actions[task]()
            state[task] = "ok"
        except Exception:
            state[task] = "failed"
    return state
```

Let us use it on the seven steps of section 2.2: each action writes its name in a list, and the warehouse is **locked** when the time comes to load.

```text
run: ['find', 'extract', 'transform', 'quarantine', 'load'] 
state: {'find': 'ok', 'extract': 'ok', 'transform': 'ok', 'quarantine': 'ok', 'load': 'failed', 'check': 'skipped', 'publish': 'skipped'}
```

The load failed; the check and the publication, which depend on it, are **skipped**: we do not publish on top of a load that did not take place. The quarantine, which does not depend on the load, is done. Once the failure is repaired, we run again **with the previous state**.

```python
calls.clear()
actions["load"] = action("load")
state2 = run_graph(GRAPH, actions, state1)
print("rerun:", calls, "\nstate:", state2)
```
<!--output-->
```text
rerun: ['load', 'check', 'publish'] 
state: {'find': 'ok', 'extract': 'ok', 'transform': 'ok', 'quarantine': 'ok', 'load': 'ok', 'check': 'ok', 'publish': 'ok'}
```


![The state of the graph after the load failed: the first three steps and the quarantine are finished (✓), the load has failed (✗), the check and the publication are skipped (–). The color and the symbol say the same thing. Diagram drawn from the real state of the small runner.](figures/ch02-graph-failure.png)

Only the **unfinished** tasks are run again: this is the "rerun from the failure" that orchestrators offer. Yet our toy has **no parallelism** (it runs one task at a time), **no memory** (the state disappears with the program), **no interface**, and **no automatic retry**. It shows the principle, it replaces nothing.

### 2.4.6 Second toy: SQL models with `ref()`

The idea of dbt also fits in a few lines: models written in SQL, a search for the `ref('...')` that gives the build order, simple tests. Let us write it on our warehouse. Four models: a base view, then revenue by day, by month, and by product category and month.

```python
MODELS = {
    "stg_lines": "SELECT line_id, order_date, channel, product_id, amount FROM fact_line",
    "revenue_day": """SELECT order_date, channel, sum(amount) AS revenue_with_tax
                      FROM {{ ref('stg_lines') }} GROUP BY ALL""",
    "revenue_month": """SELECT strftime(order_date, '%Y-%m') AS month, channel,
                               sum(revenue_with_tax) AS revenue_with_tax
                        FROM {{ ref('revenue_day') }} GROUP BY ALL""",
    "category_month": """SELECT strftime(l.order_date, '%Y-%m') AS month, p.category,
                                sum(l.amount) AS revenue_with_tax
                         FROM {{ ref('stg_lines') }} l JOIN dim_product p USING (product_id) GROUP BY ALL""",
}
order, compiled_sql = P.build_models(wh3, MODELS)
print("build order:", order)
print(compiled_sql["revenue_day"])
```
<!--output-->
```text
build order: ['stg_lines', 'revenue_day', 'category_month', 'revenue_month']
SELECT order_date, channel, sum(amount) AS revenue_with_tax
                      FROM stg_lines GROUP BY ALL
```

The `{{ ref('...') }}` were used twice: to **order** the models (none is built before the ones it depends on), and to be replaced with the name of the view. The **lineage** can be read directly from these references.


![The lineage of the four models: the blue models are computed from the warehouse tables (green). The graph is deduced from the `ref()` references written in the SQL. Drawn diagram.](figures/ch02-model-lineage.png)

That leaves the **tests**. Two are enough to understand: "no duplicate key" and "no empty value". Let us apply them to the models, then to a **faulty** model which, because of a mistake in a union, takes the rows of the `Website` channel twice.

```text
revenue_month {'unique:month,channel': 0, 'not_null:revenue_with_tax': 0}
category_month {'unique:month,category': 0}
stg_wrong {'unique:line_id': 13928}
```

The correct models pass (zero failing rows), the faulty model fails: it has **duplicated** rows, and the uniqueness test saw it before a dashboard could display inflated revenue. This is the heart of what dbt brings: transformations that are **versioned**, **ordered automatically**, and **tested at each run**.

> ⚠️ **Pitfall: the tool does not replace judgment.** A "unique" test passes on a model that contains a **wrong** sum. Tests catch some categories of errors, not all of them; the reconciliations of section 2.3.5 (rows and amounts conserved, match with another source) remain essential.

### 2.4.7 Choosing

There is no best tool, only a tool that fits a situation. Here are four common ones.

| Your situation | A reasonable choice |
|---|---|
| One or two pipelines, a small warehouse, you alone | a script, cron or APScheduler, a table of runs (this chapter) |
| Many SQL transformations in a warehouse, several analysts | a transformation tool such as **dbt**: shared order, tests, and documentation |
| Dozens of dependent tasks, several teams, history to replay | an **orchestrator** such as Airflow (or an equivalent managed service) |
| A simple need to trigger actions between applications, without a programmer | a **low-code** tool such as Power Automate, for routing more than for computing |

In every case, the quality of a chain owes less to the tool than to its **properties**: idempotent tasks, checks before and after, a log and alerts, a named owner.

> ✅ **Key takeaways.**
> - An orchestrator brings the **plumbing** (dependencies, targeted reruns, history, catch-up, alerts); it brings **neither** idempotence **nor** checks.
> - **Airflow** describes task graphs in Python; **dbt** manages SQL transformations (order deduced from the `ref()`, tests, lineage); **low-code** tools route more than they compute. *None of them is run in this book.*
> - Two toys written in a few lines (a graph runner, SQL models with `ref()`) are enough to understand the principle, without the sturdiness or the features.
> - More tools means more systems to maintain: add one only if the need is real.

> 📒 **Practice.** Workbook, chapter 2: application 2.7, exercise 2.11.


## 2.5 ➕ Going further: robotic process automation (UiPath and the others)

> 🧭 **Optional section.** No RPA tool is installed here: everything that concerns a product (UiPath, for example) is described from its public documentation, **not run here**, and none of its interfaces is reproduced. The illustrations that do run are small programs written for the occasion.

So far, we have automated exchanges of **files** and calls to **APIs**, that is, interfaces made for programs. In some situations there are none: an old application that exports nothing, a supplier portal that offers only an entry screen, a copying task between two programs that do not talk to each other. **Robotic process automation** (RPA) answers this need in its own particular way: a software "robot" **reproduces what a person would do in front of the screen**, clicking, typing text, copying values from one window to another.

### 2.5.1 What a robot does, and what it does not do

RPA platforms (UiPath is one of the best known, there are others) generally offer a graphical editor in which we chain **activities** (open an application, click a button, read a text field, type a value, loop over the rows of a table), a **runtime environment** (the robot), and an **orchestrator** that schedules the robots, manages their credentials, and keeps their logs. We often distinguish **attended** robots (they work on a person's computer, and that person starts them) from **unattended** robots (they run alone, on a server, at a set time).

A robot **understands** nothing: it follows a recipe written in advance, in a world assumed to stand still. It does not know that a column has moved, that an error message has appeared, or that a number is absurd, unless someone planned for it. That is why it comes **last** in the hierarchy of automation:

| Level | Interface used | Robustness | Example |
|---|---|---|---|
| 1 | documented **API** | high: the interface is a versioned contract | reading a carrier's parcels (section 2.6) |
| 2 | **File or database** delivered for this use | high if the format is stable | the monthly exports of this chapter |
| 3 | **Web scraping** (a program that fetches pages) | medium: the page can change | retrieving a table published on a portal |
| 4 | **Screen robot** (clicks and typing on the screen) | low: any change of screen breaks it | copying between two unconnected programs |

### 2.5.2 When RPA is justified

It is justified when **all** these conditions are met: the task is **repetitive** and follows **precise rules**, the data are **structured**, there is **neither an API nor an export** we can use, the application **rarely** changes, and the volume is large enough to pay for the construction. Two typical contexts: a **stopgap** (until a real integration is built, or an old program is replaced), and a **large volume** of identical entries in an application we cannot modify.

It is **not** justified when a higher-level alternative exists or can be requested, when the task calls for **judgment** (unless that part is given to a person, at the right place in the process), or when the application changes often.

### 2.5.3 Fragility, in miniature

To get a feeling for why level 4 is the last resort, let us look at level 3, which resembles it: retrieving a value from a web page. Our little "robot" reads the day's revenue on the page of the register application, locating the area by its identifier. It is written to **fail loudly** if the area does not exist.

```python
from bs4 import BeautifulSoup

def read_revenue(html):
    area = BeautifulSoup(html, "html.parser").select_one("#daily-revenue .value")
    if area is None:
        raise LookupError("daily revenue area not found: has the page changed?")
    return float(area.text.replace("$", "").replace(",", ""))
```


Here is what happens when the publisher of the application **redesigns the page**: the number is the same, but the names of the elements have changed.

```python
for name, page in (("original page", page_v1), ("redesigned page", page_v2)):
    try:
        print(name + ": $" + fmt(read_revenue(page), 2))
    except LookupError as e:
        print(name + ": FAILED,", e)
```
<!--output-->
```text
original page: $4,523.80
redesigned page: FAILED, daily revenue area not found: has the page changed?
```

The well-written robot **stops and says so**. A robot written without this precaution would have returned "nothing", then written a zero in the report, without an error. And yet the **meaning** of the page has not changed: only its clothes have. A screen robot, which looks for a button at a given place on the screen, an image, or an entry field, is exposed to the same fragility at every update of the application, of the screen resolution, or of the language of the interface.

> ⚠️ **Pitfall: the robot that succeeds in the wrong place.** The worst failure of a robot is not the crash, it is clicking in the wrong place and **carrying on**. Make it check, at each step, that it really is where it believes it is (a window title, a label), and reconcile its results with a control total, as in section 2.3.5.

### 2.5.4 Do the math before you build

A robot costs something to **build** and something to **maintain**, and maintenance is the item we forget. For a task that someone does by hand today, twenty minutes a week, let us compare three options **with rough assumptions** (they are made up for the example: replace them with your own).

| | Assumption |
|---|---|
| Manual task | 20 minutes a week, or 17.3 hours a year |
| Screen robot | 24 hours to build; 6 incidents a year (screen changes) of 3 hours each |
| Loading from a file or an API | 16 hours to build; 2 incidents a year of 1.5 hours each |

```text
      option  build (h) maintenance (h/year) paid back in
     by hand          0                 17.3            —
screen robot         24                 18.0        never
 file or API         16                  3.0    1.1 years
```


![Cumulative hours, over four years, of the manual task (gray), a screen robot (orange), and loading from a file or an API (blue), with the assumptions of this paragraph. The robot always costs more than carrying on by hand: its maintenance exceeds the time it saves; loading from a file pays back its construction in a little over a year.](figures/ch02-automation-cost.png)

With these assumptions, the robot **never pays for itself**: its maintenance (eighteen hours a year) exceeds the time it saves (seventeen hours). Loading from a file or an API pays back its construction in a little over a year. The assumptions are **fragile**, and that is precisely the lesson: if the robot breaks twice a year instead of six times, it pays for itself in about two years. So before building, ask *how many times a year does the application change* and *how much does a breakdown cost*, not only how many minutes the task takes.

### 2.5.5 Governing your robots

A robot is a **user** in the company, often busier than the others, and one that never complains. It needs precise governance.

- **An identity of its own**, with the **minimum rights** it needs, never a person's account: if that person leaves, the robot stops the day the account is closed or, worse, keeps running with rights that nobody should have any more.
- **Secrets in a vault**, not in the flow, not in the log (section 2.6.3).
- **A named owner** and a **business contact**: who answers when it breaks, who agrees to its changes.
- **A complete log** and, when it fails, a **capture of the screen**: without it, we are left guessing what the robot "saw".
- **An emergency switch**: knowing how to stop it within a minute, and knowing what it will have left half done.
- **A legal and contractual framework**: respect the terms of use of the applications and portals it operates, do not bypass an access control, do not copy personal data beyond what the purpose allows (Volume II, chapter 5).
- **An exit plan**: the robot is a **stopgap**; the job of replacing it with a proper integration must be written down somewhere.

> ✅ **Key takeaways.**
> - RPA reproduces the actions of a person in front of a screen; it is useful **when there is neither an API nor a file**, as a last resort.
> - The closer the interface is to the **screen**, the more **fragile** the automation: API, file, web page, screen robot, in decreasing order of robustness.
> - A robot must **fail loudly** and check **where it is** at each step; a robot that succeeds in the wrong place is the worst case.
> - The payback calculation must include **maintenance**, which often outweighs construction.
> - A robot is a user: **its own identity**, minimum rights, secrets in a vault, an owner, a log, a switch, an exit plan.

> 📒 **Practice.** Workbook, chapter 2: exercise 2.12.


## 2.6 ➕ Going further: API integration and email report distribution

> 🧭 **Optional section.** The two ends of the chain: **reading** data that a service makes available, and **sending** the result. The API in this section is a small **local** service, started and then stopped within the chapter (port 20120), and the email server is a local **test** server (port 20130): nothing leaves the machine.

### 2.6.1 An API in three ideas

An **API** (*application programming interface*) is an entrance made for programs: instead of downloading a file by hand, we send a **request** to an address and receive a **response**, most often in JSON. Three ideas are enough to get started.

1. **A request has an address, parameters, and an identity.** Here: `GET /parcels`, with the parameters `cursor=c0` and `size=500`, and a **key** sent in a header (`Authorization: Bearer …`) that says who is asking.
2. **A response has a code that says how it went**, even before its content.
3. **An API limits what we can ask of it**: volume per page, number of requests per minute, access rights.

| Code | Meaning | What to do |
|---|---|---|
| **200** | success | read the response |
| **401** / **403** | not identified / not authorized | stop: the key is missing, expired, or insufficient |
| **404** | not found | stop: the address or the identifier is wrong |
| **429** | too many requests | wait (the `Retry-After` header says how long, in seconds or as a date), then retry |
| **500**, **502**, **503** | failure on the service's side | retry after a wait, only a few times |

Our fictional service is that of a **carrier**: it returns the parcels of 2025 (ship date, delivery date, promised time, late or not). To make the examples reproducible, it is **programmed** to fail: its seventh request gets an error 500 and the tenth an error 429. Here first is what the service answers to a request **without a key**, then with the demonstration key.


```text
without a key: 401
with a key: 200 | next: c2 | total: 7504
 order_id   carrier  ship_date delivery_date  promised_days  late
    23450 Carrier A 2025-01-03    2025-01-07              6     0
    23452 Carrier A 2025-01-10    2025-01-13              6     0
```

The response contains the data, a **cursor** (`next`) that points to the following page, and the **total** announced: an equivalent of the manifest of section 2.1, not to be neglected.

### 2.6.2 Reading every page, patiently

An API does not return everything at once: it splits the data into **pages**. To read everything, we must follow the cursors until there are none left. We must also **withstand the transient failures** of section 2.3.6: retry on 429 and 500, respecting the `Retry-After` header when the service gives one, and stop for good on the other errors (401, 404).

```python
trace = []

def fetch(session, address, params, sleep=time.sleep):
    for attempt in range(5):
        r = session.get(address, params=params, timeout=10)
        trace.append((params["cursor"], r.status_code))
        if r.status_code not in (429, 500, 502, 503):
            r.raise_for_status()
            return r.json()
        sleep(float(r.headers.get("Retry-After", 2 ** attempt)))      # our service answers in seconds
    raise RuntimeError("too many failures on page " + params["cursor"])
```

The function that goes through the pages is then short.

```python
def read_all(url, key):
    session = requests.Session()
    session.headers["Authorization"] = "Bearer " + key
    rows, cursor = [], "c0"
    while cursor:
        page = fetch(session, url + "/parcels", {"cursor": cursor, "size": 500})
        rows += page["data"]
        cursor = page["next"]
    return pd.DataFrame(rows), page["total"]
```

Let us run it on a fresh service, then **reconcile** the result with two references: the total announced by the API and the deliveries file of Volume III.

```python
with P.api_server(20120, os.environ["PARCEL_API_KEY"]) as url:
    parcels, announced_total = read_all(url, os.environ["PARCEL_API_KEY"])
deliveries = pd.read_csv(os.path.join(os.environ["DATA"], "deliveries.csv"))
print("pages:", len({c for c, _ in trace}), "| requests:", len(trace),
      "| codes received:", dict(Counter(k for _, k in trace)))
print("rows read:", fmt(len(parcels), 0), "| total announced:", fmt(announced_total, 0),
      "| 2025 deliveries in Volume III:", fmt((deliveries["order_date"] >= "2025-01-01").sum(), 0))
```
<!--output-->
```text
pages: 16 | requests: 18 | codes received: {200: 16, 500: 1, 429: 1}
rows read: 7,504 | total announced: 7,504 | 2025 deliveries in Volume III: 7,504
```


![The eighteen requests needed to read the sixteen pages: the seventh (error 500) and the tenth (429, too many requests) are retried, and the reading ends without anyone having to step in. Chart drawn from the real requests made to the local service.](figures/ch02-api-trace.png)

The three numbers agree: everything has been read. The two transient failures were **absorbed** by the retries, without any intervention. Notice also what the function **does not do**: it does not retry a 401 (the key is wrong, a hundred attempts would change nothing), and it stops after five attempts.

To bring these data into the warehouse, we first write them **as they are** in the raw landing folder (one file per extraction, dated), then load them **by merge** on their key, like the files of section 2.1: an API that returns the same page twice must not double the parcels. For large extractions, when the API allows it, we also ask for "only what has changed since a given date" (services often call this a *modified since* parameter), with the same **reservation** as for the watermark of section 2.1.4: a service that corrects old data must then offer a **modification** date, not only a creation date.

> ⚠️ **Pitfall: reading an API as if it were free and unlimited.** Quotas, prices, terms of use, and data protection apply to APIs as they do to files. Read the documentation, **ask for the minimum** of fields and rows, cache what does not change, and do not store personal data you do not need.

### 2.6.3 Secrets: never in the code

The API key is a **secret**: whoever holds it can act in the company's name. Some elementary rules.

- **Not in the code.** A secret written in a script ends up in a Git repository, then in a history that anyone with access can read, **even after the line has been deleted**.
- **In the environment or in a vault.** The program reads an **environment variable** (or queries a secrets vault); the value is set by the person who deploys it. In development, an **unversioned** `.env` file (listed in `.gitignore`) stands in for the vault.
- **Never in the log or in an error message.** A log travels more than the database does.
- **One secret per use, replaceable.** If one of them leaks, we **revoke** it and generate a new one; that is why a secret is never shared among ten uses.

```python
def secret(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"environment variable {name} is missing: see the vault "
                           "(or the unversioned .env file)")
    return value

class MaskSecrets(logging.Filter):
    def filter(self, record):
        record.msg, record.args = re.sub(r"Bearer \S+", "Bearer ***", record.getMessage()), ()
        return True
```

The function `secret` fails **immediately and clearly** if the variable is missing (better than an obscure 401 error twenty minutes later). The filter, attached to the log, masks what looks like a key before the line is written: a second line of defense, because programming mistakes do happen.

```text
clear error: environment variable NONEXISTENT_PASSWORD is missing: see the vault (or the unversioned .env file)
in the log: request with the header Authorization: Bearer ***
```

### 2.6.4 Distributing the result by email

The report exists, now it has to reach its readers. An email is built in three layers: **headers** (sender, recipients, subject), a **body** (ideally in two versions, plain text and HTML, for mail programs that display only one of them), and **attachments**. The standard library `email` assembles them, and `smtplib` sends them to an SMTP server.

Let us prepare the content: November revenue by channel, compared with October, computed on the warehouse of section 2.3.

```text
Channel November ($, with tax) October ($, with tax) Change
   Shop                 60,587                51,321 +18.1%
 Social                 18,454                12,208 +51.2%
Website                 64,851                56,535 +14.7%
total November: $143,892 | October: $120,064
```

We turn it into a message: plain text, HTML version, and the detail as an attachment.

```python
import smtplib
from email.message import EmailMessage
note = "Computed on checked rows; 25 duplicate rows set aside in November (quarantine)."
msg = EmailMessage()
msg["From"], msg["To"] = "reports@shop.example", "owner@shop.example"
msg["Reply-To"] = "analyst@shop.example"
msg["Subject"] = f"November 2025 revenue: ${fmt(total_nov / 1000, 0)} thousand with tax"
msg.set_content(f"November: ${fmt(total_nov, 0)} with tax, against ${fmt(total_oct, 0)} in October.\n"
                f"{note}\nThe detail is attached.")
msg.add_alternative(P.report_html(report, "November 2025 revenue", note), subtype="html")
msg.add_attachment(rev.to_csv(index=False), subtype="csv", filename="revenue_november_2025.csv")
```

The addresses use the reserved domain `.example`, which points to no real mailbox. Sending takes one function, with a **dry run option** as for the pipeline (section 2.2.2): in a dry run, we display what would go out without sending anything.

```python
def send(message, host="127.0.0.1", port=20130, dry_run=False):
    if dry_run:
        return '[dry run] "' + message["Subject"] + '" to ' + message["To"]
    with smtplib.SMTP(host, port, timeout=10) as server:
        server.send_message(message)
    return "sent"
```

Let us try, in order: the dry run, the sending to the test server, then the sending when **nobody is listening** (the transient failure of section 2.3.6, with three attempts).

```text
[dry run] "November 2025 revenue: $144 thousand with tax" to owner@shop.example
sent
server unreachable after 3 attempts: ConnectionRefusedError
```

The test server has kept the message. Let us reread it **as its recipient would**, to check what really went out: the subject, the recipients, the attachments and their content.

```python
import email, email.policy
got = email.message_from_bytes(inbox[0]["bytes"], policy=email.policy.default)
att = next(got.iter_attachments())
print("subject:", got["Subject"], "| to:", got["To"])
print("parts:", [p.get_content_type() for p in got.walk() if not p.is_multipart()])
print("attachment:", att.get_filename(), "| same content as the original:",
      att.get_content().splitlines() == rev.to_csv(index=False).splitlines())
```
<!--output-->
```text
subject: November 2025 revenue: $144 thousand with tax | to: owner@shop.example
parts: ['text/plain', 'text/html', 'text/csv']
attachment: revenue_november_2025.csv | same content as the original: True
```


![The message as the test server received it: subject, sender, recipient, attachment, and the table of the HTML body. Real screenshot of an HTML page built from the message as reread; the layout is generic and reproduces no existing mail program.](figures/ch02-email.png)

To send **for real**, we must also connect to a company SMTP server, encrypt the connection, and log in, with credentials that are **secrets** too, read from the environment. **Not run here**, the code looks like this:

```python
import ssl
with smtplib.SMTP("smtp.company.example", 587) as server:
    # encrypts the connection, and checks the server's certificate
    server.starttls(context=ssl.create_default_context())
    server.login(secret("SMTP_USER"), secret("SMTP_PASSWORD"))
    server.send_message(msg)
```

### 2.6.5 Thinking about distribution

Sending is easy; sending **well** takes a few decisions, made once and in writing.

| Question | Good practice |
|---|---|
| **To whom?** | a **mailing list** managed separately, not an address typed into the code; one person responsible for the list |
| **When?** | **after** the checks and never before: a report that goes out in spite of a failed check is worse than a late report |
| **What?** | a readable summary in the body, the detail as an attachment **or, better, a link** to the dashboard, which stays up to date |
| **Which data?** | the **minimum**: no customer addresses or personal data in an attachment that will travel from inbox to inbox |
| **Which version?** | the **calculation date** and the period in the subject, and the note on the rows set aside in the body |
| **Who answers?** | a **human** reply address (`Reply-To`): a report that nobody can ask questions about is read with suspicion |
| **And if it fails?** | retries (section 2.3.6), then an alert to the analyst, never silence |
| **Who really reads it?** | **ask**: an automatic report that nobody reads any more is a cost, not a service |

> 🧭 **In practice: the first sending goes to yourself.** Before plugging in the management list, send the first three cycles to the analyst alone, compare them with what you would have produced by hand (this is the **cross-check** of this volume), then open up the distribution. Keep a permanent **test mode** too (the dry run of this chapter) for future changes.

> ✅ **Key takeaways.**
> - We read an API with an **address**, an **identity**, and **response codes**; we **follow the cursors** of the pagination and **reconcile** the number of rows read with the total announced.
> - We **retry** 429 and 500 (wait, limited attempts, respect for `Retry-After`), never 401 or 404.
> - A **secret** lives in the environment or in a vault: never in the code, never in the log; its absence must cause an **early, clear** failure.
> - An email is built from **headers, a body (plain text and HTML), and attachments**; we **reread** it to check what went out, and we offer a **dry run**.
> - Distribution is a decision: **who, when (after the checks), what (the minimum), which version, who answers, who reads**.

> 📒 **Practice.** Workbook, chapter 2: applications 2.8 and 2.9, exercises 2.13 and 2.14.


## Chapter 2 summary

We started from a Monday of vacation and an October figure wrong by almost fifteen percent that nobody had noticed. We built the chain that would have prevented it: it reads, checks, sets aside, loads without doubling, starts by itself, tells its story, warns, and sends. The following table sums up what each section added.

| Section | What you can now do |
|---|---|
| **2.1 ETL principles** | separate extracting, transforming, and loading; read as text and without modifying the raw data; write a **data contract** and a **quarantine**; choose between a full and an incremental load; make a load **idempotent** (merge on the key) and prove it with a fingerprint |
| **2.2 Scheduled scripts** | split into dependent steps, **set parameters**, run from the **command line** with a reliable exit code and a **dry run**; read a **cron** expression and beware of the differences from one tool to another; schedule with APScheduler; **catch up** on missed months; lock |
| **2.3 Errors and logging** | **log** (text and JSON), keep a **table of runs**, **check before and after** (number of rows announced, rows and amounts conserved, match with another source), **retry** transient failures, write **alerts** that are rare and useful, **fail loudly** |
| **➕ 2.4 Tools** | know where dbt, Airflow, and low-code tools fit (not run here); understand their principle through a graph runner and SQL models with `ref()` written in a few lines |
| **➕ 2.5 RPA** | know **when** a screen robot is justified and why it remains the last resort, do the **math with maintenance included**, and govern it |
| **➕ 2.6 APIs and distribution** | read a paginated API with retries, **reconcile** the number of rows read with the total announced, keep your **secrets** out of the code, send an email with an attachment and **reread** it, think through the distribution |

### The built-in truth, and what the chain found

The files of the landing folder had been booby-trapped from the start (the text at the top of the script `build/tools_ch02.py` says how). Here is the list, and what the chain did with each item. The numbers in the table are checked by the code of this chapter.


| Built-in defect | Detected or handled by | Result |
|---|---|---|
| **March**: 12 amounts multiplied by 10 in the first file (\$4,404 too much) | the resend of April 14, loaded **by merge** | the 12 amounts are corrected; no duplicate |
| **May**: the amount column is called `line_total` | the contract (written alias) | loaded normally |
| **July**: dates as `DD/MM/YYYY` | the contract (tolerated format, in writing) | loaded normally |
| **August**: file in `cp1252`, with a nonbreaking space after `Social` | reading with a fallback, stripping of spaces, then the list of known channels | loaded normally |
| **September**: empty file | the check at the source | failure **without writing**, then the resend is loaded |
| **October**: truncated file (2,249 rows read, 2,645 announced) | the **manifest** (number of rows announced) | failure **without writing**, then the resend is loaded |
| **November**: 25 exact duplicate rows | the quarantine ("exact duplicate") | 25 rows set aside, a **"warning" alert** (0.7% of rows rejected) |
| **18 orphan rows** (customer missing from the customer table) | the quarantine ("unknown customer") | 18 rows set aside; each can be brought back once the customer table is corrected |
| **9 negative amounts** (credit notes) | the quarantine ("negative amount") | 9 rows set aside |
| **Total** | reconciliation with the database of Volume III | **\$1,324,763.72**, to the cent, and the **same** state whether we replay the history or catch up on the latest files |

The chain found everything that had been injected, without inventing anything. One honest remark: nothing in the pipeline itself had noticed the March amounts. Before the resend arrived, the warehouse was \$4,404 too high, and only the reconciliation with another source could have shown it. Remember the method more than the numbers: we **build in** the defects, we **write down** what we expect to find, and we compare. This is how a pipeline is tested: on cases where the answer is known.

### The pitfalls of the chapter

- **Believing that "the file opens" means "the file is good"**: a file that is empty, truncated, badly encoded, or renamed opens without an error. Ask the source for the number of rows.
- **A date watermark** that misses the corrections of old rows; the merge on the natural key absorbs them, provided the key is **really** stable.
- **A load that is not idempotent**: the first rerun doubles the rows, and we always rerun on a day when something has already gone wrong.
- **A script that swallows its errors** and returns exit code 0.
- **Two different "crons"**: weekday numbers, and the way the day of the month combines with the day of the week, are not the same from one tool to another.
- **Alerts for everything**: we end up reading none of them. And **no alert** for what does not happen (the heartbeat).
- **A screen robot that succeeds in the wrong place**, or whose maintenance was forgotten in the payback calculation.
- **A secret in the code, in the log, or in an error message.**
- **A report that goes out in spite of a failed check.**

### A checklist for putting a pipeline into service

1. **The source**: a written contract (columns, types, key), a manifest or a control total, an owner on the source side.
2. **The raw data** are kept, never modified.
3. **The transformation** is written as readable rules; what is rejected goes to **quarantine** with its reason, and someone reads it.
4. **The load** is idempotent and runs in a **transaction**; we ran it twice to prove it.
5. **The checks**: before (file, columns, number of rows), after (rows and amounts conserved, match with another source); a blocking check stops the chain **and** prevents publication.
6. **The log** (one line per decision, with the numbers, without secrets) and the **table of runs**.
7. **The schedule**: explicit time zone, margin after the delivery, a **lock**, a tested **catch-up**, a **dry run** option.
8. **The alerts**: rare, actionable, with an owner; a **heartbeat**; an alert path that has been **tested**.
9. **The secrets** in the environment or in a vault.
10. **The distribution**: managed list, minimum of data, version and date, human reply address, first sending to you alone.
11. **A written recovery plan**: who reruns what, in what order, with which command.

> ✅ **Key takeaway, quite simply.** A reliable pipeline is not one that never breaks down: it is one that, **on the day it breaks down**, does not lie, damages nothing, can be rerun without danger, and tells you.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.9, exercises 2.1 to 2.14. The **volume project** (an automated reporting pipeline that feeds a dashboard) builds on this chapter: see the workbook, "Volume project and self-assessment".
