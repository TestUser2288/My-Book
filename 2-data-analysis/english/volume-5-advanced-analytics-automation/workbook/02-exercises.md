# Chapter 2: ETL and Workflow Automation — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 2 of the book. In it you **read** delivered files without modifying them, **write** rules and a quarantine, **prove** that a load is idempotent, **control** a pipeline from the command line, **read a log** to find the failure, **plug in** checks and alerts, **build** small orchestration tools, and **read** an API, then **send** a report. The workbook stands alone: it reloads its data and imports the pieces of the pipeline from `build/tools_ch02.py` (the complete version of what the book builds step by step). Everything is **simulated**, offline: the warehouse is a temporary DuckDB file, and the servers (API, email) are local and stopped in the same block. It contains **nine applications** and **fourteen exercises**, all with solutions.

A single cell loads the libraries and the data. Run it once, before anything else.

```python
import os, sys, io, re, json, time, logging, warnings, subprocess
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
logging.getLogger("apscheduler").setLevel(logging.CRITICAL)
sys.path.insert(0, "build")
import tools_ch02 as P
from tools_ch02 import fmt

D = os.environ["DATA"]
LANDING = os.path.join(D, "ch02-landing")
man = P.manifest(LANDING)
customers = set(pd.read_csv(os.path.join(D, "customers.csv"))["customer_id"])
TRUTH = P.truth(LANDING)
# the latest version delivered for each month
latest = man.sort_values("delivery_date").groupby("month").tail(1)

def path(file):
    return os.path.join(LANDING, file)

print(len(man), "files,", man["month"].nunique(), "months,", fmt(len(customers), 0), "customers",
      "| expected total: $" + fmt(TRUTH["total_original"], 2))
```
<!--output-->
```text
15 files, 12 months, 6,000 customers | expected total: $1,324,763.72
```

## Applications

### Application 2.1 — Reading a delivery without modifying it (section 2.1)

**Goal.** Read files of different formats while keeping everything as text, detect an encoding, and see what a wrong decoding looks like.

**Step 1: read as text.** We read the June file with the pipeline's function and compare with the number of rows announced.

```python
f = latest[latest["month"] == "2025-06"].iloc[0]
df = P.extract(path(f["file"]))
print(f["file"], "|", fmt(len(df), 0), "rows read,", fmt(f["announced_rows"], 0), "announced",
      "| types:", df.dtypes.astype(str).unique().tolist())
print(df.head(3).to_string(index=False))
```
<!--output-->
```text
orders_2025-06.csv | 2,333 rows read, 2,333 announced | types: ['str']
line_id order_id order_date customer_id channel product_id quantity amount
  64650    28036 2025-06-01        3961  Social         43        2  49.24
  64651    28036 2025-06-01        3961  Social         69        1   8.14
  64652    28036 2025-06-01        3961  Social         50        1  73.03
```

**Step 2: the encoding.** The August file is not in UTF-8. Let us read its bytes, try to decode them as UTF-8, then as `cp1252`.

```python
raw = open(path("orders_2025-08.csv"), "rb").read()
try:
    raw.decode("utf-8")
except UnicodeDecodeError as e:
    print("UTF-8 impossible:", str(e)[:60])
print("cp1252: channels read →", sorted(set(pd.read_csv(io.StringIO(raw.decode("cp1252")))["channel"])))
```
<!--output-->
```text
UTF-8 impossible: 'utf-8' codec can't decode byte 0xa0 in position 1765: inval
cp1252: channels read → ['Shop', 'Social\xa0', 'Website']
```

The byte `0xa0` is a nonbreaking space in `cp1252` (Python displays it as `\xa0`): someone left one after the name of the `Social` channel.

**Step 3: the silent error.** Decoding as UTF-8 **with replacement** of the unreadable bytes raises no error: we simply get wrong text. Let us count the replacement characters, and the rows whose channel is no longer in the known list.

```python
wrong = raw.decode("utf-8", errors="replace")
channel = pd.read_csv(io.StringIO(wrong))["channel"].str.strip()
print("replacement characters:", wrong.count("�"),
      "| unknown channels:", int((~channel.isin(P.CHANNELS)).sum()), "rows")
```
<!--output-->
```text
replacement characters: 212 | unknown channels: 212 rows
```

*What to remember.* A decoding that raises no error is not a correct decoding: we check the **values** (list of known channels), not only the absence of an exception.

### Application 2.2 — Data contract and quarantine (section 2.1)

**Goal.** Apply the chapter's transformation to every month, count the rejected rows by reason and by month, then **write one more rule**.

**Step 1: the year's rejected rows.** One row per month, one column per reason.

```python
rows = []
for _, f in latest.iterrows():
    v, r = P.transform(P.extract(path(f["file"])), customers)
    rows.append({"month": f["month"], **r["reason"].value_counts().to_dict(), "valid": len(v)})
rejects_by_month = pd.DataFrame(rows).fillna(0).set_index("month").astype(int)
print(rejects_by_month.to_string())
```
<!--output-->
```text
         unknown customer  negative amount  valid  exact duplicate
month                                                             
2025-01                 1                1   2225                0
2025-02                 0                1   1711                0
2025-03                 4                1   2023                0
2025-04                 2                1   2225                0
2025-05                 1                0   2387                0
2025-06                 2                1   2330                0
2025-07                 0                3   2240                0
2025-08                 3                1   1803                0
2025-09                 1                0   2521                0
2025-10                 1                0   2644                0
2025-11                 0                0   3459               25
2025-12                 3                0   4259                0
```

**Step 2: one more rule, the date must fall in the month of the file.** No file in the landing folder breaks it; so we test it on a made-up case, by shifting the dates by forty days.

```python
def outside_month(valid, month):
    return valid["order_date"].dt.strftime("%Y-%m") != month

v, _ = P.transform(P.extract(path("orders_2025-04.csv")), customers)
shifted = v.assign(order_date=v["order_date"] + pd.Timedelta(days=40))
print("intact file:", int(outside_month(v, "2025-04").sum()), "rows outside the month",
      "| shifted dates:", fmt(outside_month(shifted, "2025-04").sum(), 0), "rows outside the month")
```
<!--output-->
```text
intact file: 0 rows outside the month | shifted dates: 2,225 rows outside the month
```

*What to remember.* A validity rule is **tested on a case where we know the answer**: on clean data it says nothing, and we do not know whether it works.

### Application 2.3 — Making a load idempotent (section 2.1)

**Goal.** Compare three loading strategies (append, merge, partition replacement) by running each of them twice.

**Step 1: the plain append doubles.** We load February twice into a table without a key.

```python
wh = P.new_warehouse(); P.load_dimensions(wh)
wh.execute("CREATE TABLE naive AS SELECT * FROM fact_line WHERE false")
vf, _ = P.transform(P.extract(path("orders_2025-02.csv")), customers)
batch = vf.assign(file="orders_2025-02.csv")[P.COLS + ["file"]]
wh.register("batch", batch)
for _ in range(2):
    wh.execute("INSERT INTO naive SELECT * FROM batch")
print("valid rows:", fmt(len(vf), 0), "| rows in the table after two loads:",
      fmt(wh.execute("SELECT count(*) FROM naive").fetchone()[0], 0))
```
<!--output-->
```text
valid rows: 1,711 | rows in the table after two loads: 3,422
```

**Step 2: the merge and the partition replacement.** Two warehouses, two strategies, two loads each; we compare the fingerprints.

```python
def load_partition(con, v, file, month):
    con.execute("DELETE FROM fact_line WHERE strftime(order_date, '%Y-%m') = ?", [month])
    con.register("batch2", v.assign(file=file)[P.COLS + ["file"]])
    con.execute("INSERT INTO fact_line SELECT * FROM batch2")

A, B = P.new_warehouse(), P.new_warehouse()
for _ in range(2):
    P.load(A, vf, "orders_2025-02.csv")
    load_partition(B, vf, "orders_2025-02.csv", "2025-02")
print("merge:", P.fingerprint(A)[:2], "| partition:", P.fingerprint(B)[:2],
      "| same fingerprints:", P.fingerprint(A) == P.fingerprint(B))
```
<!--output-->
```text
merge: (1711, 72642.44) | partition: (1711, 72642.44) | same fingerprints: True
```

**Step 3: where they differ.** If the resend of a month **contains fewer rows** than the first file (a row was withdrawn at the source), the merge keeps the old row, and the partition replacement deletes it. Let us check.

```python
resend = vf.iloc[5:]                                   # the resend no longer has the first five rows
P.load(A, resend, "resend.csv"); load_partition(B, resend, "resend.csv", "2025-02")
print("rows after the resend: merge", fmt(P.fingerprint(A)[0], 0),
      "| partition", fmt(P.fingerprint(B)[0], 0),
      "| rows of the resend:", fmt(len(resend), 0))
```
<!--output-->
```text
rows after the resend: merge 1,711 | partition 1,706 | rows of the resend: 1,706
```

*What to remember.* The merge **never deletes**; the partition replacement aligns the warehouse with the latest delivery, including for rows that were **withdrawn**. The choice depends on what the source promises: a complete resend (partition) or corrections of rows (merge). In production, the delete and the insert of a partition replacement belong in **one transaction**, so that no reader finds the month empty.

### Application 2.4 — Controlling the pipeline from the command line, and scheduling it (section 2.2)

**Goal.** Use the pipeline's interface as a scheduler would: dry run, target month, exit code; then compute its run dates.

**Step 1: the interface.** We build the pipeline's argument parser and try it.

```python
parser = P.build_parser()
args = parser.parse_args(["--month", "2025-10", "--max-reject-rate", "0.01"])
print({k: v for k, v in vars(args).items() if k != "landing"})
print(parser.format_usage().strip())
```
<!--output-->
```text
{'month': '2025-10', 'dry_run': False, 'max_reject_rate': 0.01}
usage: pipeline [-h] [--landing LANDING] [--month MONTH] [--dry-run]
                [--max-reject-rate MAX_REJECT_RATE]
```

**Step 2: three launches in a separate process.**

```python
def launch(*args):
    r = subprocess.run([sys.executable, "build/tools_ch02.py", "pipeline", *args],
                       capture_output=True, text=True)
    return r.returncode, r.stdout.strip().splitlines()

code, output = launch("--dry-run")
print("dry run:", code, "|", len(output), "lines, the first one:\n ", output[0])
code, output = launch("--month", "2025-10")
print("October:", code, "\n ", output[-1])
code, output = launch("--month", "2025-10", "--max-reject-rate", "0.0001")
print("October, very strict limit:", code, "\n ", output[-1])
```
<!--output-->
```text
dry run: 0 | 12 lines, the first one:
  [dry run] would load orders_2025-01.csv (2,227 rows announced)
October: 0 
  2025-11-06 06:00:09 INFO    end orders_2025-10_v2.csv: 2,644 inserted, 0 updated, 1 rejected
October, very strict limit: 1 
  2025-11-06 06:00:09 ERROR   orders_2025-10_v2.csv: CheckFailed: 1 of 2,645 rows rejected (limit 0.01%)
```

**Step 3: the run dates.** Let us write `0 6 3 * *` and compute its next six dates from December 4, 2025.

```python
from datetime import datetime
t, dates = datetime(2025, 12, 4), []
for _ in range(6):
    t = P.next_run("0 6 3 * *", t)
    dates.append(t.strftime("%Y-%m-%d %H:%M"))
print(dates)
```
<!--output-->
```text
['2026-01-03 06:00', '2026-02-03 06:00', '2026-03-03 06:00', '2026-04-03 06:00', '2026-05-03 06:00', '2026-06-03 06:00']
```

*What to remember.* The exit code (0 or 1) is the only thing the scheduler reads; the **dry run** must stop before anything is written.

### Application 2.5 — Reading a log and finding the failure (section 2.3)

**Goal.** Diagnose a failure from the log and the table of runs, then repair it **by rerunning**. We replay the year while causing a failure: in the month of June, the **customer table** came through empty. Act as if you did not know it, and look for the signs.

**Step 1: the year, with its failure.**

```python
wh = P.new_warehouse(); cu = P.load_dimensions(wh); h = P.Clock(); log, buffer = P.make_log(h)
for _, f in latest.sort_values("delivery_date").iterrows():
    h.go_to(f["delivery_date"])
    known = set() if f["month"] == "2025-06" else cu
    P.run(wh, path(f["file"]), int(f["announced_rows"]), known, h, log)
print("\n".join(l for l in buffer.getvalue().splitlines() if "ERROR" in l or "WARNING" in l))
```
<!--output-->
```text
2025-07-03 06:00:09 ERROR   orders_2025-06.csv: CheckFailed: 2,333 of 2,333 rows rejected (limit 2.00%)
```

**Step 2: make the diagnosis.** Answer before reading on: **which month** failed, **which check** stopped the load, and **what in these lines points to the cause**? A hint: in the table of runs, look at the number of rejected rows.

```python
print(wh.execute("""SELECT month, status, rows_read, rows_rejected, message
                    FROM runs WHERE status = 'FAILED'""").df().to_string(index=False))
print("revenue loaded: $" + fmt(wh.execute("SELECT sum(amount) FROM fact_line").fetchone()[0], 0),
      "| expected: $" + fmt(TRUTH["total_original"], 0))
```
<!--output-->
```text
  month status  rows_read  rows_rejected                                                 message
2025-06 FAILED       2333           2333 CheckFailed: 2,333 of 2,333 rows rejected (limit 2.00%)
revenue loaded: $1,217,834 | expected: $1,324,764
```

June failed, and the limit on rejected rows stopped it. **Every** row was rejected: a file never goes wrong to that extent by chance, so the suspect is what all the rows are compared with, that is, the customer table.

**Step 3: repair by rerunning.** The customer table is restored; we rerun June, then check the total.

```python
f = latest[latest["month"] == "2025-06"].iloc[0]
h.go_to("2025-07-04")
print(P.run(wh, path(f["file"]), int(f["announced_rows"]), cu, h, log),
      "| total: $" + fmt(wh.execute("SELECT sum(amount) FROM fact_line").fetchone()[0], 2))
```
<!--output-->
```text
SUCCESS | total: $1,324,763.72
```

*What to remember.* An **all-or-nothing** load leaves the warehouse intact; idempotence lets us rerun without wondering what was loaded; the **limit on rejected rows** turned a silent failure (everything in quarantine, wrong number) into a visible one.

### Application 2.6 — Checks before and after, reconciliation (section 2.3)

**Goal.** Write a check at the source, bring out what row-by-row rules do not see, and reconcile the warehouse with a reference **month by month**.

**Step 1: the check at the source, on the fifteen files.**

```python
def source_check(file, announced):
    try:
        read = len(P.extract(path(file)))
    except P.EmptySource:
        read = 0
    return read, read == announced

res = [(f["file"], *source_check(f["file"], int(f["announced_rows"]))) for _, f in man.iterrows()]
bad = pd.DataFrame(res, columns=["file", "rows read", "compliant"]).query("not compliant")
print(bad.to_string(index=False))
```
<!--output-->
```text
              file  rows read  compliant
orders_2025-09.csv          0      False
orders_2025-10.csv       2249      False
```

**Step 2: a join that loses rows.** Row-by-row rules do not see a join that drops rows; the **conservation** check does. We join the March rows with the catalog **after removing five products from it**.

```python
raw = P.extract(path("orders_2025-03_v2.csv"))
v, r = P.transform(raw, customers)
products = pd.read_csv(os.path.join(D, "products.csv"))
# inner join: products 1 to 5 disappear
v_lost = v.merge(products.iloc[5:][["product_id"]], on="product_id")
print("valid rows:", fmt(len(v), 0), "| after the join:", fmt(len(v_lost), 0),
      "| rows conserved:", len(raw) == len(v_lost) + len(r))
print("amount lost: $" + fmt(v["amount"].sum() - v_lost["amount"].sum(), 2))
```
<!--output-->
```text
valid rows: 2,023 | after the join: 1,867 | rows conserved: False
amount lost: $7,656.87
```

**Step 3: reconcile the warehouse by month.** We load the year and compare each month with the reference (the original revenue, known to the generator).

```python
wh = P.new_warehouse(); cu = P.load_dimensions(wh)
P.replay(wh, LANDING, cu, P.Clock())
monthly = wh.execute("""SELECT strftime(order_date, '%Y-%m') AS month, round(sum(amount), 2) AS revenue
                        FROM fact_line GROUP BY 1 ORDER BY 1""").df()
monthly["reference"] = monthly["month"].map(lambda m: TRUTH["by_month"][m]["total_original"])
monthly["gap"] = (monthly["revenue"] - monthly["reference"]).round(2)
print("months with a gap:", int((monthly["gap"].abs() > 0.005).sum()), "of", len(monthly),
      "| largest gap: $" + fmt(monthly["gap"].abs().max(), 2))
```
<!--output-->
```text
months with a gap: 0 of 12 | largest gap: $0.00
```

*What to remember.* The check "rows and amounts **conserved**" does not depend on any business rule: it catches errors in joins and filters. Reconciling **by month**, and not only on the total, prevents two errors of opposite sign from canceling out.

### Application 2.7 — A graph runner and SQL models (section 2.4)

**Goal.** Use the two toys of section 2.4 on a neighboring case: a dashboard that depends on two loads.

**Step 1: one graph, one failure.** The load of the deliveries fails; what becomes of the rest?

```python
graph = {"load_orders": set(), "load_deliveries": set(), "sales_mart": {"load_orders"},
         "logistics_mart": {"load_deliveries"}, "dashboard": {"sales_mart", "logistics_mart"},
         "send": {"dashboard"}}
done = []
def task(name, failure=False):
    def f():
        done.append(name)
        if failure:
            raise RuntimeError("parcel API unreachable")
    return f

actions = {t: task(t, failure=(t == "load_deliveries")) for t in graph}
state = P.run_graph(graph, actions)
print({t: s for t, s in state.items()})
```
<!--output-->
```text
{'load_orders': 'ok', 'load_deliveries': 'failed', 'sales_mart': 'ok', 'logistics_mart': 'skipped', 'dashboard': 'skipped', 'send': 'skipped'}
```

**Step 2: SQL models with `ref()`.** We load three months, then define three models: a base view, revenue by channel and by month, and the **share** of each channel in the month (a window function).

```python
wh = P.new_warehouse(); cu = P.load_dimensions(wh); h = P.Clock()
for _, f in latest.head(3).iterrows():
    P.run(wh, path(f["file"]), int(f["announced_rows"]), cu, h)
MODELS = {
    "base": "SELECT strftime(order_date, '%Y-%m') AS month, channel, amount FROM fact_line",
    "channel_revenue": """SELECT month, channel, round(sum(amount), 2) AS revenue
                          FROM {{ ref('base') }} GROUP BY ALL""",
    "channel_share": """SELECT month, channel, revenue,
                               round(100 * revenue / sum(revenue) OVER (PARTITION BY month), 1) AS share
                        FROM {{ ref('channel_revenue') }}"""}
order, _ = P.build_models(wh, MODELS)
print(order)
print(wh.execute("""SELECT * FROM channel_share
                    WHERE month = '2025-03' ORDER BY channel""").df().to_string(index=False))
print({t: P.test_model(wh, "channel_share", t) for t in ("unique:month,channel", "not_null:share")})
```
<!--output-->
```text
['base', 'channel_revenue', 'channel_share']
  month channel  revenue  share
2025-03    Shop 39038.90   43.5
2025-03  Social  8440.16    9.4
2025-03 Website 42308.24   47.1
{'unique:month,channel': 0, 'not_null:share': 0}
```

**Step 3: impact analysis.** If we change `base`, which models must be rebuilt? We follow the graph of the `ref()` downstream.

```python
refs = {n: set(re.findall(r"ref\('(\w+)'\)", s)) for n, s in MODELS.items()}
def downstream(source, refs):
    touched = {n for n, dep in refs.items() if source in dep}
    for n in list(touched):
        touched |= downstream(n, refs)
    return touched
print('models to rebuild if "base" changes:', sorted(downstream("base", refs)))
```
<!--output-->
```text
models to rebuild if "base" changes: ['channel_revenue', 'channel_share']
```

*What to remember.* The graph gives the build **order** and the **impact** of a change; the tests catch errors of structure (duplicates, empty values) but not errors of meaning.

### Application 2.8 — Reading a paginated API (section 2.6)

**Goal.** Read every page of an API that fails now and then, **reconcile** what we read, and see that a wrong key **is not retried**.

**Step 1: the complete reading and the reconciliation.**

```python
KEY = "demo-key-0000"
trace = []
with P.api_server(20121, KEY) as url:
    parcels, total = P.read_api(url, KEY, trace=trace)
deliveries = pd.read_csv(os.path.join(D, "deliveries.csv"))
print("pages:", len({c for c, _ in trace}), "| requests:", len(trace), "| read:", fmt(len(parcels), 0),
      "| announced:", fmt(total, 0),
      "| file of Volume III:", fmt((deliveries["order_date"] >= "2025-01-01").sum(), 0))
```
<!--output-->
```text
pages: 16 | requests: 18 | read: 7,504 | announced: 7,504 | file of Volume III: 7,504
```

**Step 2: one metric, two routes.** The rate of late deliveries by carrier, computed on the data of the API and then on the file: the two must be identical.

```python
api_rate = parcels.groupby("carrier")["late"].mean().round(4)
file_rate = deliveries[deliveries["order_date"] >= "2025-01-01"].groupby("carrier")["late"].mean().round(4)
print(pd.DataFrame({"API (%)": api_rate * 100, "file (%)": file_rate * 100}).round(1).to_string())
print("identical:", bool((api_rate == file_rate).all()))
```
<!--output-->
```text
           API (%)  file (%)
carrier                     
Carrier A     15.3      15.3
Carrier B     26.4      26.4
Carrier C     52.2      52.2
identical: True
```

**Step 3: a wrong key.** How many requests do we make with a wrong key?

```python
trace2 = []
with P.api_server(20121, KEY) as url:
    try:
        P.read_api(url, "wrong-key", trace=trace2)
    except Exception as e:
        print(type(e).__name__, "after", len(trace2), "request | code:", trace2[-1][1])
```
<!--output-->
```text
HTTPError after 1 request | code: 401
```

*What to remember.* We retry **transient** failures (429, 500), never identity errors (401); and we always reconcile the number of rows read with the total announced.

### Application 2.9 — Sending a report, after the checks (section 2.6)

**Goal.** Assemble an email from the warehouse, send it to the test server, **reread** it, and **block** it if a check fails.

**Step 1: the message, for a given month.**

```python
import smtplib
from email.message import EmailMessage
wh = P.new_warehouse(); cu = P.load_dimensions(wh); P.replay(wh, LANDING, cu, P.Clock())

def monthly_message(con, month):
    rev = con.execute("""SELECT channel, round(sum(amount)) AS revenue FROM fact_line
                         WHERE strftime(order_date, '%Y-%m') = ?
                         GROUP BY channel ORDER BY channel""", [month]).df()
    tab = pd.DataFrame({"Channel": rev["channel"],
                        "Revenue with tax ($)": rev["revenue"].map(lambda x: fmt(x, 0))})
    m = EmailMessage()
    m["From"], m["To"] = "reports@shop.example", "owner@shop.example"
    m["Subject"] = f"Revenue {month}: ${fmt(rev['revenue'].sum() / 1000, 0)} thousand with tax"
    m.set_content(tab.to_string(index=False))
    m.add_alternative(P.report_html(tab, f"Revenue {month}", "Checked rows only."), subtype="html")
    m.add_attachment(rev.to_csv(index=False), subtype="csv", filename=f"revenue_{month}.csv")
    return m

msg = monthly_message(wh, "2025-06")
print(msg["Subject"], "|", [p.get_content_type() for p in msg.walk() if not p.is_multipart()])
```
<!--output-->
```text
Revenue 2025-06: $107 thousand with tax | ['text/plain', 'text/html', 'text/csv']
```

**Step 2: the guardrail, we send only if the checks pass.**

```python
def publish(message, checks, port):
    failures = [name for name, ok in checks.items() if not ok]
    if failures:
        raise RuntimeError("report NOT sent, failed check: " + "; ".join(failures))
    with smtplib.SMTP("127.0.0.1", port, timeout=10) as s:
        s.send_message(message)
    return "sent"

wh_revenue = wh.execute("SELECT sum(amount) FROM fact_line").fetchone()[0]
checks = {"total = reference": abs(wh_revenue - TRUTH["total_original"]) < 0.005,
          "no unresolved failure": not P.evaluate_alerts(wh, "2026-01-05", max_reject_rate=1)}
with P.smtp_server(20131) as inbox:
    print(publish(msg, checks, 20131))
    try:
        publish(msg, {**checks, "month checked": False}, 20131)
    except RuntimeError as e:
        print(e)
import email, email.policy
got = email.message_from_bytes(inbox[0]["bytes"], policy=email.policy.default)
print("messages received by the test server:", len(inbox),
      "| attachment:", next(got.iter_attachments()).get_filename())
```
<!--output-->
```text
sent
report NOT sent, failed check: month checked
messages received by the test server: 1 | attachment: revenue_2025-06.csv
```

*What to remember.* The guardrail sits **between** the calculation and the sending: a report that has not passed its checks does not go out, and the error message says which one failed.

## Exercises

The exercises are grouped here; the solutions follow, in the *Solutions* part. Try before you look. The stars show the difficulty: ⭐ direct application, ⭐⭐ some reasoning or a combination, ⭐⭐⭐ a small experiment or a design choice.

### Exercise 2.1 ⭐ — ETL or ELT? (sections 2.1.1 and 2.1.6)

For each of these situations, say whether the transformation is better done **before** the load (ETL) or **after** it (ELT), and why: (a) a file in `cp1252` with dates as `DD/MM/YYYY`; (b) revenue by month and by channel; (c) a column of email addresses to pseudonymize before the data enter the warehouse; (d) a metric recomputed every night over eight hundred million rows in a cloud warehouse; (e) the share of each channel in the month's revenue, for a dashboard.

### Exercise 2.2 ⭐ — Why read everything as text? (section 2.1.2)

A three-row file contains product identifiers written `007`, `012`, and `130`. Read it with pandas' default reading, then with `dtype=str`. What is lost in the first case, and why does it matter for a key?

### Exercise 2.3 ⭐⭐ — A watermark on the delivery date (section 2.1.4)

Instead of keeping the last **order date** loaded, we keep the last **delivery date** of a loaded file. Write `to_load(man, last)`, which returns, in order, the files of the manifest delivered **after** that date. Apply it when the last delivery loaded is that of April 3, 2025 (the first March file): is the March resend kept? What weakness remains, and what extra information should we keep to guard against it?

### Exercise 2.4 ⭐⭐ — The key that gets recycled (section 2.1.5)

Imagine that the source **recycles** its identifiers: in the April file, the first ten rows carry the `line_id` values of the first ten rows of March. Load March, then April, by merge: how many March rows disappear? Then write `collisions(a, b)`, which detects the identifiers that two batches share but whose **content differs**, and show that it detects the problem.

### Exercise 2.5 ⭐ — Writing cron expressions (section 2.2.3)

Write the cron expressions for: (a) every Monday at 7:30 a.m.; (b) the 1st and the 15th of every month at 6 a.m.; (c) every 10 minutes from 8 a.m. to 6 p.m., Monday to Friday; (d) every day at 12:30 a.m. Check each one with `P.next_run`, from Wednesday, November 5, 2025 at 10:17 a.m. What precaution should you take if you then use these expressions with APScheduler?

### Exercise 2.6 ⭐⭐ — What must we catch up on? (section 2.2.5)

You are given a small manifest and the list of files already loaded successfully.

```python
man_t = pd.DataFrame({"month": ["2025-01", "2025-02", "2025-02", "2025-03"],
                      "file": ["a.csv", "b.csv", "b_v2.csv", "c.csv"],
                      "delivery_date": ["2025-02-03", "2025-03-03", "2025-03-10", "2025-04-03"]})
ok_t = pd.DataFrame({"file": ["a.csv", "b.csv"]})
```

Write `to_do(man, ok)`, which returns the months to load (or reload) with the file to use. What should it answer here, and why?

### Exercise 2.7 ⭐⭐⭐ — The lock that outlives its process (section 2.2.6)

Show, with an experiment, the difference between an `flock` file lock and a "PID file" lock created with `os.O_EXCL` when the process that holds it **is killed**. What do you observe, and what would it take to make the second one safe?

### Exercise 2.8 ⭐ — Which log level? (section 2.3.2)

Sort these eight events by level (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`): (a) "start loading `orders_2025-04.csv`"; (b) "SQL query executed in 0.4 s"; (c) "25 rows in quarantine"; (d) "empty file"; (e) "warehouse unreachable after four attempts"; (f) "retry 2 of 4 after a network error"; (g) "end of load: 2,225 rows"; (h) "renamed column detected: `line_total` becomes `amount`".

### Exercise 2.9 ⭐⭐ — Where to set the limit on rejected rows? (section 2.3.5)

For the latest version of each month, compute the share of rejected rows. Which month is the most affected, and below what limit would it be refused? What becomes of that month if we **leave exact duplicates out** of the rate? Which limit and which rule do you choose, and why?

### Exercise 2.10 ⭐⭐ — A volume rule, and its false alarms (section 2.3.7)

A colleague suggests: "alert if a month's number of rows is below 80% of the average of the three previous months". Apply this rule to the **first file delivered** for each month (taking as the reference the **final** row counts of the three previous months), then compare it with the rule based on the **manifest** (rows read against rows announced). Which months does each rule flag? Which one do you recommend?

### Exercise 2.11 ⭐⭐ — Which tool for which need? (section 2.4.7)

For each situation, choose between a script with cron, dbt, an orchestrator such as Airflow, or a low-code tool, and justify in two sentences: (a) an analyst alone, one monthly file, a local warehouse; (b) a team of six that maintains eighty SQL tables that depend on one another; (c) forty tasks of different kinds (extractions, Python scripts, queries), crossed dependencies, a need to replay three months of history; (d) "when a supplier drops a file in a shared folder, copy it elsewhere and tell the purchasing department".

### Exercise 2.12 ⭐⭐ — The break-even point of a robot (section 2.5.4)

With the assumptions of the section (a manual task of 20 minutes a week; a robot that takes 24 hours to build; three hours per incident), compute the cumulative time over **three years** of the manual task and of the robot, for a number of incidents per year from 0 to 8. Up to how many incidents a year does the robot win? What do you conclude about the reliability of the estimate?

### Exercise 2.13 ⭐⭐ — Tracking down secrets (section 2.6.3)

Here is an excerpt from a script.

```python
EXAMPLE = '''API_KEY = "sk-demo-1234567890"
url = "https://user:mypassword@service.example/api"
log.info("headers: %s", {"Authorization": "Bearer abc123def456"})
password = os.environ["SMTP_PASSWORD"]
requests.get(url, params={"token": "abcdef"})'''
```

Write `find_secrets(text)`, which returns the numbers and the text of the suspicious lines (with regular expressions), apply it, and say which line or lines **should not** be flagged, and why.

### Exercise 2.14 ⭐⭐⭐ — The distribution sheet (section 2.6.5)

Write the **distribution sheet** of the shop's monthly report (to whom, when, what, which data, which version, who answers, what to do if it fails, how to know whether it is read). Then write `check_attachment(df)`, which **refuses** to attach to an email a table containing columns of personal data, and test it on the table of revenue by channel, then on an excerpt of `customers.csv`.

## Solutions

### Solution 2.1

The question to ask each time is: does the transformation belong to the file, or to the analysis?

| Situation | Before or after? | Why |
|---|---|---|
| (a) `cp1252` file, dates as `DD/MM/YYYY` | **before** (ETL) | the encoding and the format of the file are defects **of the file**; the warehouse should never see them |
| (b) revenue by month and channel | **after** (ELT) | it is an aggregate tied to the **analysis**; a SQL view on the warehouse is enough |
| (c) addresses to pseudonymize | **before** | personal data must not enter the warehouse if they are not needed there |
| (d) nightly metric over 800 million rows | **after**, inside the warehouse | we compute where the data are: taking them out to compute elsewhere costs more |
| (e) share of each channel | **after** | a SQL window function, defined once and shared (see application 2.7) |

### Solution 2.2

```python
text = "product_id,reference\n007,A1\n012,B2\n130,C3\n"
print(pd.read_csv(io.StringIO(text)).to_string(index=False))
print(pd.read_csv(io.StringIO(text), dtype=str).to_string(index=False))
```
<!--output-->
```text
 product_id reference
          7        A1
         12        B2
        130        C3
product_id reference
       007        A1
       012        B2
       130        C3
```

The default reading guesses that `product_id` is a number: "007" becomes `7` and "012" becomes `12`, and the **leading zeros are lost**. For a key, this is serious: `7` and `007` may be two different products, and a join with a reference table that writes "007" will find nothing. By reading **everything as text**, we keep the exact value and then convert **explicitly**, column by column, when we know that the conversion is safe.

### Solution 2.3

```python
def to_load(man, last):
    return man[man["delivery_date"] > last].sort_values("delivery_date")["file"].tolist()

print(to_load(man, "2025-04-03")[:3])
import hashlib
file_hash = lambda f: hashlib.md5(open(path(f), "rb").read()).hexdigest()[:8]
print("March v1:", file_hash("orders_2025-03.csv"), "| March v2:", file_hash("orders_2025-03_v2.csv"))
```
<!--output-->
```text
['orders_2025-03_v2.csv', 'orders_2025-04.csv', 'orders_2025-05.csv']
March v1: 5e8dc97f | March v2: 96f871de
```

The March resend (delivered on April 14) is **kept**, since its delivery date is later than that of the first file: a watermark on the **delivery** catches resends, unlike the watermark on the order date. Its weakness: it assumes that every new file has a **strictly more recent** delivery date. Two files delivered on the same day, or a file **replaced in place** (same name, same date, different content), escape the rule. The answer is to keep, for each loaded file, its **name and its fingerprint** (a hash of its content): a file whose fingerprint changes is a new file, whatever its date. Here, the two March files have different fingerprints.

### Solution 2.4

```python
va, _ = P.transform(P.extract(path("orders_2025-03_v2.csv")), customers)
vb, _ = P.transform(P.extract(path("orders_2025-04.csv")), customers)
vb2 = vb.copy()
vb2.loc[vb2.index[:10], "line_id"] = va["line_id"].iloc[:10].to_numpy()
wh = P.new_warehouse(); P.load_dimensions(wh)
P.load(wh, va, "March"); P.load(wh, vb2, "April")
print("rows expected:", fmt(len(va) + len(vb2), 0), "| rows in the warehouse:", fmt(P.fingerprint(wh)[0], 0))

def collisions(a, b):
    m = a.merge(b, on="line_id", suffixes=("_a", "_b"))
    return m[(m["order_id_a"] != m["order_id_b"]) | (m["amount_a"] != m["amount_b"])]
print("collisions detected:", len(collisions(va, vb2)))
```
<!--output-->
```text
rows expected: 4,248 | rows in the warehouse: 4,238
collisions detected: 10
```

Ten March rows were **overwritten by April rows** without any error: the merge trusts the key. The `collisions` check detects them **before** the load. An identifier already present with the **same** content is a simple resend, which is legitimate. With a **different order**, it is a conflict: the same key now names another sale. With the same order but a **different amount**, it may be a correction (this is the case of the March resend) and someone must confirm it. The rule to remember: the natural key is a contract that we **check** (uniqueness, stability), not an assumption.

### Solution 2.5

```python
t0 = datetime(2025, 11, 5, 10, 17)
for name, expr in (("(a)", "30 7 * * 1"), ("(b)", "0 6 1,15 * *"),
                   ("(c)", "*/10 8-18 * * 1-5"), ("(d)", "30 0 * * *")):
    print(name, f"{expr:20s}", P.next_run(expr, t0))
```
<!--output-->
```text
(a) 30 7 * * 1           2025-11-10 07:30:00
(b) 0 6 1,15 * *         2025-11-15 06:00:00
(c) */10 8-18 * * 1-5    2025-11-05 10:20:00
(d) 30 0 * * *           2025-11-06 00:30:00
```

The four expressions are: (a) `30 7 * * 1`, (b) `0 6 1,15 * *`, (c) `*/10 8-18 * * 1-5`, (d) `30 0 * * *`. Notice that `8-18` for the hours gives a last run at **6:50 p.m.** (the range covers the whole of hour 18). To stop at 6 p.m. sharp, we need two lines: `*/10 8-17 * * 1-5` and `0 18 * * 1-5`. With APScheduler, **do not use weekday numbers** (`1` means Tuesday there, in the version seen in the chapter): write `mon-fri`, or use the named parameters of the trigger, then **compute the next runs** and read them.

### Solution 2.6

```python
def to_do(man, ok):
    latest_t = man.sort_values("delivery_date").groupby("month").tail(1)
    return latest_t[~latest_t["file"].isin(ok["file"])][["month", "file"]]

print(to_do(man_t, ok_t).to_string(index=False))
```
<!--output-->
```text
  month     file
2025-02 b_v2.csv
2025-03    c.csv
```

The function answers **two** months: February, with **`b_v2.csv`** (the latest delivered version is not the one that was loaded: `b.csv` was, but a resend has arrived since), and March with `c.csv` (never loaded). January is not returned: its latest file is loaded. The trap of the exercise is to look only for **missing months** and to forget the **resends**.

### Solution 2.7

```python
import tempfile, shutil, fcntl
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
flock_path, pid_path = os.path.join(folder, "a.lock"), os.path.join(folder, "b.pid")
child = f"""import fcntl, os, time
f = open({flock_path!r}, "w"); fcntl.flock(f, fcntl.LOCK_EX)
os.close(os.open({pid_path!r}, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
print("ready", flush=True); time.sleep(60)"""
p = subprocess.Popen([sys.executable, "-c", child], stdout=subprocess.PIPE, text=True)
p.stdout.readline(); p.kill(); p.wait()
f = open(flock_path, "w")
try:
    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    print("flock: lock obtained after the death of the process")
except BlockingIOError:
    print("flock: still blocked")
try:
    os.close(os.open(pid_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)); print("PID file: lock obtained")
except FileExistsError:
    print("PID file: the orphan lock still blocks")
f.close(); shutil.rmtree(folder)          # folder created by mkdtemp in TMPDIR: explicit path, never empty
```
<!--output-->
```text
flock: lock obtained after the death of the process
PID file: the orphan lock still blocks
```

The `flock` lock is tied to the **process**: the system releases it when the process disappears, even when it is killed outright. The "PID file" is tied to the **file system**: it stays after the death of the process and blocks the following runs until a human deletes it. To make it safe, each start would have to **read the PID** the file contains (so the program must write it there), check that this process **still exists** (and that it really is our program), and if not **take over the lock**, with the race this implies between two simultaneous starts: this is precisely what `flock` does for free, on Linux and macOS.

### Solution 2.8

Ask two questions of each event: can the run go on, and must someone do something?

| Event | Level | Why |
|---|---|---|
| (a) start of the load | `INFO` | normal operation, useful for reconstructing the story |
| (b) SQL query in 0.4 s | `DEBUG` | technical detail, useful only to understand why something is slow |
| (c) 25 rows in quarantine | `WARNING` | unusual, not serious, to be watched |
| (d) empty file | `ERROR` | this run cannot continue, but the pipeline remains healthy |
| (e) warehouse unreachable after four attempts | `CRITICAL` | no load is possible any more: a human must step in |
| (f) retry 2 of 4 | `WARNING` | a transient failure that has a cost; if the retry succeeds, there is no alert |
| (g) end of the load | `INFO` | normal operation, with the numbers |
| (h) renamed column detected | `WARNING` | tolerated by the contract, but **worth reporting**: the source changed without notice |

Cases (c), (f), and (h) are the most debatable: they are **warnings**, neither the ordinary (`INFO`) nor the failure (`ERROR`). They deserve a line in the log, but **not an alert** sent to someone, unless they repeat or exceed a limit set in advance.

### Solution 2.9

```python
wh = P.new_warehouse(); cu = P.load_dimensions(wh)
rates = []
for _, f in latest.iterrows():
    raw = P.extract(path(f["file"]))
    _, r = P.transform(raw, cu)
    rates.append((f["month"], len(raw), len(r), int((r["reason"] == "exact duplicate").sum())))
t = pd.DataFrame(rates, columns=["month", "read", "rejected", "duplicates"])
t["rate (%)"] = (t["rejected"] / t["read"] * 100).round(2)
t["without duplicates (%)"] = ((t["rejected"] - t["duplicates"]) / t["read"] * 100).round(2)
print(t.sort_values("rate (%)", ascending=False).head(4).to_string(index=False))
```
<!--output-->
```text
  month  read  rejected  duplicates  rate (%)  without duplicates (%)
2025-11  3484        25          25      0.72                    0.00
2025-03  2028         5           0      0.25                    0.25
2025-08  1807         4           0      0.22                    0.22
2025-04  2228         3           0      0.13                    0.13
```

November is the most affected month, with 0.72% of its rows rejected, **all** of them exact duplicates: a limit of 0.5% would have refused it, a limit of 1% would have let it through. If we leave duplicates out of the rate, November falls to zero: an exact duplicate is **harmless** for the number (the original row is loaded), whereas an orphan row or a negative amount may hide a real error. A reasonable rule: a **low** limit (around 0.5%) on the rejected rows **other than duplicates**, which stops the load, and a simple **warning** (log, no alert) for the duplicates. The exact figure matters less than the fact that it is **written down, adjustable, and known** to whoever reads the reports.

### Solution 2.10

```python
first = man.sort_values("delivery_date").groupby("month").head(1).set_index("month")
def rows_read(f):
    return len(P.extract(path(f))) if os.path.getsize(path(f)) else 0
final = pd.Series({m: rows_read(f) for m, f in latest.set_index("month")["file"].items()}).sort_index()
reference = final.rolling(3).mean().shift(1)
first_read = pd.Series({m: rows_read(f) for m, f in first["file"].items()}).sort_index()
volume_rule = first_read[first_read < 0.8 * reference].index.tolist()
manifest_rule = [m for m, f in first.iterrows() if rows_read(f["file"]) != f["announced_rows"]]
print("volume rule:", volume_rule, "\nmanifest rule:", manifest_rule)
```
<!--output-->
```text
volume rule: ['2025-08', '2025-09'] 
manifest rule: ['2025-09', '2025-10']
```

```python hide
NUM = lambda k, v: print("NUM", k, v)
NUM("august", first_read["2025-08"]); NUM("ref_august", round(reference["2025-08"])); NUM("ref_october", round(reference["2025-10"]))
```
<!--output-->
```text
NUM august 1807
NUM ref_august 2321
NUM ref_october 2191
```

The volume rule flags **August** (a false alarm: the month is naturally slow, with 1,807 rows against an average of 2,321 over the three previous months) and **September** (empty file, a real failure), but **misses October**: the truncated file (2,249 rows) stays above 80% of the average of the three previous months, because activity in October is higher than in summer. The manifest rule flags **exactly** the two failures (September and October) and raises no false alarm, because it compares the file with **what the source says it wrote** and not with an average that ignores the season. That is the one to recommend; we keep the volume rule, with a wider margin and a comparison with **last year** when we have it, as an additional **plausibility** check.

### Solution 2.11

- **(a)** A **script with cron** (or APScheduler). One file a month and a local warehouse do not justify another system to maintain; quality comes from idempotence and checks, not from the tool.
- **(b)** **dbt** (or an equivalent SQL transformation tool). Eighty dependent tables call for a build order deduced automatically, tests at each run, and documentation shared among six people.
- **(c)** An **orchestrator** such as Airflow. Tasks of various kinds, crossed dependencies, and the need to replay history are exactly what it provides (graph, targeted reruns, run history).
- **(d)** A **low-code** tool. This is routing between two applications (copy a file, send a message) without any calculation: it is quicker than a script and the department concerned can maintain it.

In every case, **no tool brings idempotence or checks**: these are properties of the tasks, not of the orchestrator.

### Solution 2.12

```python
manual_3_years = 20 * 52 / 60 * 3
tab = pd.DataFrame({"incidents per year": range(9)})
tab["robot, 3 years (h)"] = 24 + 3 * 3 * tab["incidents per year"]
tab["manual, 3 years (h)"] = round(manual_3_years, 1)
tab["robot wins"] = tab["robot, 3 years (h)"] < manual_3_years
print(tab.to_string(index=False))
```
<!--output-->
```text
 incidents per year  robot, 3 years (h)  manual, 3 years (h)  robot wins
                  0                  24                 52.0        True
                  1                  33                 52.0        True
                  2                  42                 52.0        True
                  3                  51                 52.0        True
                  4                  60                 52.0       False
                  5                  69                 52.0       False
                  6                  78                 52.0       False
                  7                  87                 52.0       False
                  8                  96                 52.0       False
```

Over three years, the manual task costs 52 hours. The robot costs 24 hours plus three hours per incident, for three years: it wins up to **three incidents a year** (51 hours), and loses from four on (60 hours). Yet the number of incidents is precisely what we know least before building: at three, the gain is **one hour** over three years, in other words nothing; at four, the loss is eight hours. The estimate is therefore **very sensitive** to the least certain assumption, and a robot whose gain hangs on one incident a year does not justify the expense, without even counting the risk of a decision based on a wrong result when the robot "succeeds in the wrong place".

### Solution 2.13

```python
def find_secrets(text):
    patterns = [r"(?i)[\"']?(api[_-]?key|secret|token|password)[\"']?\s*[:=]\s*[\"'][^\"']+[\"']",
                r"://[^/\s:]+:[^@\s]+@", r"Bearer\s+[A-Za-z0-9._-]+"]
    return [(i + 1, l.strip()) for i, l in enumerate(text.splitlines())
            if any(re.search(m, l) for m in patterns)]

for number, line in find_secrets(EXAMPLE):
    print(number, line)
```
<!--output-->
```text
1 API_KEY = "sk-demo-1234567890"
2 url = "https://user:mypassword@service.example/api"
3 log.info("headers: %s", {"Authorization": "Bearer abc123def456"})
5 requests.get(url, params={"token": "abcdef"})
```

Lines **1** (hard-coded key), **2** (password in the address), **3** (key in a log line), and **5** (token hard-coded in the parameters) are flagged. Line **4** **must not be**: it reads the password from an **environment variable**, which is the right practice; a detector that flagged it would end up being ignored. Rewritten: `API_KEY = secret("API_KEY")` (the chapter's function `secret` fails clearly if the variable is missing), the address **without** credentials, with the authentication passed in a header, a log filter that masks `Bearer …`, and a token read from the environment. A detector of this kind is plugged in **before the commit** (an automatic check); if it is too late, we **revoke** the leaked key instead of merely deleting the line, because the history keeps it.

### Solution 2.14

**The distribution sheet of the monthly report.**

| Question | Answer |
|---|---|
| **To whom?** | the "shop-management" list, managed by the owner; one person keeps it up to date |
| **When?** | on the 3rd of every month, **after** the month is loaded and **only if** all the checks have passed; late rather than wrong |
| **What?** | revenue by channel, compared with the previous month, as a table in the body; the detail as an attachment; a link to the dashboard |
| **Which data?** | aggregates by channel and by month; **no** customer data |
| **Which version?** | the month and the calculation date in the subject; the note on the rows set aside in the body |
| **Who answers?** | the analyst's reply address; a named replacement |
| **If it fails?** | retries (network), then an alert to the analyst; the owner is told that a report is late |
| **Is it read?** | a checkpoint every quarter: we ask the recipients whether they use it; if not, we drop it or change it |

```python
FORBIDDEN = {"email", "address", "first_name", "last_name", "phone", "birth_year", "customer_id"}

def check_attachment(df):
    found = sorted(FORBIDDEN & {c.lower() for c in df.columns})
    if found:
        raise ValueError("attachment refused, columns of personal data: " + ", ".join(found))
    return "attachment accepted"

by_channel = pd.DataFrame({"channel": ["Shop", "Website", "Social"], "revenue": [60587, 64851, 18454]})
print(check_attachment(by_channel))
try:
    extract3 = pd.read_csv(os.path.join(D, "customers.csv"), nrows=3)
    check_attachment(extract3[["customer_id", "birth_year", "city"]])
except ValueError as e:
    print(e)
```
<!--output-->
```text
attachment accepted
attachment refused, columns of personal data: birth_year, customer_id
```

The guardrail is **simple-minded**, and that is its strength: it refuses on the **name** of the columns, without trying to understand. It is completed by a design rule (attach only aggregates) and by regular reading of what really goes out: a check based on a list of forbidden names lets through a column that has been renamed (`id` instead of `customer_id`), hence the value of a **list of allowed columns** ("only these columns may go out") as soon as the report has settled.
