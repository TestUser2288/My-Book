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

```python hide
if os.environ.get("REGENERATE_SCREENSHOTS") == "1":
    from tools_capture import capture
    capture(P.log_page(excerpt, "pipeline.log (excerpt)"), "figures/ch02-log.png", width=980, height=215, html=True)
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

```python hide
ex3 = wh3.execute("SELECT * FROM runs ORDER BY run_id").df()
P.fig_calendar(ex3, "ch02-run-calendar.png")
```
<!--output-->
```text
figure: ch02-run-calendar.png
```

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

```python hide
rej = wh3.execute("""SELECT substr(file, 8, 7) AS month, reason, count(*) AS n FROM rejects
                     WHERE file IN (SELECT unnest(?)) GROUP BY ALL""", [latest]).df()
P.fig_rejects(rej, "ch02-rejects.png")
```
<!--output-->
```text
figure: ch02-rejects.png
```

![The rows in quarantine at the end of the year, by month and by reason: November holds the 25 duplicates, the other months only have a few orphan rows or a few credit notes.](figures/ch02-rejects.png)

The quarantine is a **working tool**, not a trash can. We must decide **who** reads it, **how often**, and **what we do with it**: send the rows back to the source team for correction, or fix the reference table. Here is the case of a customer missing from the customer table: customer 90001 is a new customer that the order system already knew but the customer table did not yet. Once the customer has been added, we **rerun the month**: the quarantined row enters the warehouse, and nothing else changes.

```python hide-code
file_q = wh3.execute("SELECT file FROM rejects WHERE content LIKE '%,90001,%'").fetchone()[0]
announced_q = int(man.loc[man["file"] == file_q, "announced_rows"].iloc[0])
wh4 = P.new_warehouse(); cust4 = P.load_dimensions(wh4)
for known_customers in (cust4, cust4 | {90001}):
    P.run(wh4, os.path.join(LANDING, file_q), announced_q, known_customers, P.Clock())
print(wh4.execute("SELECT run_id AS run, rows_loaded AS loaded, rows_rejected AS rejected, message FROM runs").df().to_string(index=False))
```
<!--output-->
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

```python hide-code
calls, waits = {"n": 0}, []

def moody_service():
    calls["n"] += 1
    if calls["n"] < 3:
        raise ConnectionError("network unavailable")
    return "data received"

print(with_retries(moody_service, sleep=waits.append), "| attempts:", calls["n"], "| waits (s):", [round(a, 1) for a in waits])
try:
    with_retries(lambda: extract(os.path.join(LANDING, "orders_2025-09.csv")), sleep=waits.append)
except ValueError as e:
    print("permanent error, no further attempt:", e)
```
<!--output-->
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

```python hide-code
dates = sorted(man["delivery_date"].unique())
seen, naive = set(), 0
for d in dates:
    seen |= {m for _, m in P.evaluate_alerts(wh3, d)}
    day = wh3.execute("SELECT count(*) FROM runs WHERE strftime(started_at, '%Y-%m-%d') = ? AND (status = 'FAILED' OR rows_rejected > 0)", [d]).fetchone()[0]
    naive += day
print("useful alerts over the year:", len(seen), "| alerts of a naive rule:", naive)
print(*sorted(seen), sep="\n")
```
<!--output-->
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
