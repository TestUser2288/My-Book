# Volume project and self-assessment — exercises and applications

> 🧭 This chapter of the workbook closes Volume V. It contains **the volume project**: building, from end to end, **an automated reporting pipeline that feeds a dashboard** and delivers it, with the guardrails that keep a wrong number from being sent. It needs no new ideas: each step relies on a chapter of the book (warehouse, loading, checks, scheduling, forecasting, checking a text). Then comes the **self-assessment** (forty questions). Everything is **simulated**; the mail server is a **local test** server: no message leaves the machine.

## Volume project

### P.1 The request, and its translation into specifications

The owner writes to you: "*At the start of every month, I want the dashboard on my phone, without you having to touch anything. And above all: if something looks off, I would rather receive nothing than a wrong number.*" That is a full set of **specifications** in two sentences, and the second one is the more important. You translate it into a **scoping sheet**.

| Item | Answer |
|---|---|
| Who reads it, and to decide what? | The owner, on the third day of the month: follow the business and decide on supplier orders. |
| Which metrics? | Revenue before tax, gross margin, orders, average order value, **website share**, **late deliveries**, and the **forecast** for the next month. |
| Which sources? | The **monthly deliveries** of order files (chapter 2), the deliveries table, the customer and product reference tables. |
| When? | On the third day of every month at 6 a.m.: `0 6 3 * *`. |
| What if a check fails? | **Publish nothing**, send an **alert** to the analyst, keep the previous state. |
| Who is responsible? | The analyst (you); a named backup and a written recovery plan. |

> ✅ **Key takeaways.** A request for automation translates into **stop conditions** as much as into metrics: what the system does **when all is well** is easy; what it does **when something is wrong** is the real specification.

After this scoping sheet, the project follows nine steps, each relying on a chapter.

| Step | Question | Chapter of the book |
|---|---|---|
| P.2 The warehouse | Which tables, at which grain? | 1.2, 1.3 |
| P.3 Loading | How do we load twelve months, some with faulty files? | 2.1, 2.3 |
| P.4 Idempotence and scheduling | Can we rerun safely, and when does it run? | 2.1, 2.2 |
| P.5 The metrics | Calculated **once**, checked by a second route | 1.2, Volume III, 6 |
| P.6 The forecast | How many orders in January, and within what range? | 3.1, 3.2 |
| P.7 The commentary | An automatic text in which every number is checked | 5.4 |
| P.8 Publishing | The page, the email, and the **guardrail** | 2.3, 2.6 |
| P.9 Breaking it on purpose | Does the pipeline stay silent when it is wrong? | 2.3, 4.3 |
| P.10 The handover | Documentation, limits, a variant | 3.3, 4.3 |

```python hide
import os
import sys
import email
from email import policy
import numpy as np
import pandas as pd

sys.path.insert(0, "build")
import tools_ch02 as P
import tools_ch10 as O
import tools_ch05 as C5

D = P.DATA
```

> 📦 **The data.** The shop's datasets (Volume III), chapter 2's **landing folder of monthly files for 2025** (`data/ch02-landing/`, with its built-in defects: an empty file, a truncated file, duplicates, orphan rows, negative amounts), and `deliveries.csv`. The project's tools are in `build/tools_ch10.py`; the loading pipeline is the one from chapter 2 (`build/tools_ch02.py`).

### P.2 Step 1: the warehouse

The model is the one from chapter 1, cut down to what the report needs: **two fact tables** at different grains, linked by **conformed** dimensions.

| Table | Grain (one row per…) | Type |
|---|---|---|
| `fact_line` | order line | transaction |
| `fact_delivery` | shipped order | accumulating (milestone dates) |
| `dim_date`, `dim_customer`, `dim_product` | day; customer; product | dimensions |

```python
con, customers = O.open_warehouse()            # empty star, metric views
n_hist = O.load_history(con)                   # 2023-2024: loaded only once
n_dlv, n_rej = O.load_deliveries(con)          # checks: unique keys, dates in order
print(f"{n_hist:,} history rows | {n_dlv:,} deliveries loaded, {n_rej} rejected")
tables = con.sql("SELECT table_name FROM information_schema.tables ORDER BY 1").df()
print(tables["table_name"].tolist())
```
<!--output-->
```text
54,078 history rows | 19,420 deliveries loaded, 0 rejected
['dim_customer', 'dim_date', 'dim_product', 'fact_delivery', 'fact_line', 'rejects', 'runs', 'v_kpi_month', 'v_late_month']
```

We **never** join the two fact tables to each other (book, 1.3): we aggregate each one by month, then bring the results together through the shared dimension (`month`). The view `v_kpi_month` calculates sales, the view `v_late_month` late deliveries.

### P.3 Step 2: loading the twelve months

The load replays the deliveries in the order in which they arrived (the manifest gives their dates). Each file goes through the **data contract**, the **check of the announced row count**, the **quarantine**, a load **by merge** inside a transaction, and one row in the **runs table**.

```python
h = P.Clock()
log, trace = P.make_log(h)
P.replay(con, P.LANDING, customers, h, log)
by_status = con.sql("SELECT status, count(*) AS n FROM runs GROUP BY 1 ORDER BY 1").df()
failed = con.sql("SELECT month, message FROM runs WHERE status = 'FAILED'").df()
print(by_status.to_string(index=False))
print(failed.to_string(index=False))
```
<!--output-->
```text
 status  n
 FAILED  2
SUCCESS 13
  month                                       message
2025-09      EmptySource: orders_2025-09.csv is empty
2025-10 CheckFailed: 2,249 rows read, 2,645 announced
```

Two deliveries failed **without writing anything** (September's empty file and October's truncated one), and their resends then succeeded. The **cross-check** compares the source with the warehouse, to the cent.

```python
src = pd.read_csv(f"{D}/order_lines.csv").merge(pd.read_csv(f"{D}/orders.csv"), on="order_id")
src25 = src[src["order_date"] >= "2025-01-01"]
wh = con.sql("SELECT sum(amount), count(*) FROM fact_line WHERE file <> 'history'").fetchone()
print(f"source: ${src25['amount'].sum():,.2f} on {len(src25):,} rows",
      f"| warehouse: ${wh[0]:,.2f} on {wh[1]:,} rows")
```
<!--output-->
```text
source: $1,324,763.72 on 29,827 rows | warehouse: $1,324,763.72 on 29,827 rows
```

The warehouse total matches the Volume III database: the valid rows are all there, and those that were not valid (duplicates, orphans, negative amounts) are in **quarantine** with their reason.

### P.4 Step 3: rerunning safely, scheduling

A pipeline that runs on its own will be rerun: by the schedule, by a catch-up, by you on a day of panic. You have to **prove** that rerunning changes nothing, then write down when it runs.

```python
before = P.fingerprint(con)                    # row count, total, signature
P.replay(con, P.LANDING, customers, h, log)    # replay everything, a second time
after = P.fingerprint(con)
print("identical state:", before == after, "|", after)
print(P.to_catch_up(con, P.LANDING).shape[0], "months to catch up")
print("next run of `0 6 3 * *` after January 4, 2026:",
      P.next_run("0 6 3 * *", pd.Timestamp("2026-01-04")))
```
<!--output-->
```text
identical state: True | (83905, 3653157.28, 'ea98f1c551641bba9c3f08a4632250b0')
0 months to catch up
next run of `0 6 3 * *` after January 4, 2026: 2026-02-03 06:00:00
```

The **fingerprint** is identical: the state of the warehouse does not depend on how many times the deliveries are replayed. Their **order**, however, does matter: the merge keeps the **last** version loaded, and the first March file (twelve amounts multiplied by ten) must go through **before** its corrected resend. That is why `replay` always follows the dates of the manifest. This property is what makes **catching up** safe. The trigger is left to a scheduler (cron, or a Python scheduler as in the book, 2.2); the **next run date** is written down and **tested** like any other rule.

> ⚠️ **Pitfall.** The September file is delivered on October 3, **empty**, and corrected on the 9th. For six days, September is "failed": the dashboard must neither ignore it silently nor display zero. That is the job of the guardrail in step P.8.

### P.5 Step 4: the metrics, calculated once

The metrics live in **one SQL view** (`v_kpi_month`); the dashboard, the commentary, and the forecast all read the same one.

| Metric | Definition |
|---|---|
| Revenue | sum of the line amounts, **before tax** (example sales tax of 20%, included in the prices) |
| Gross margin | revenue before tax minus quantity × purchase cost |
| Orders | number of **distinct** orders (not lines) |
| Average order value | revenue before tax / orders |
| Website share | amount of the lines sold on the website / total amount |
| Late deliveries | share of deliveries that took longer than the promised time, by order month |

```python
k = O.metrics(con)
dec = k[k["month"] == "2025-12"].iloc[0]
print(k.tail(3).round(2).to_string(index=False))
costs = pd.read_csv(f"{D}/products.csv")[["product_id", "purchase_cost"]]
x = src.merge(costs, on="product_id").assign(month=lambda d: d["order_date"].str[:7])
pd_revenue = x.groupby("month")["amount"].sum() / 1.2
gap = float(np.abs(pd_revenue.values - k["revenue"].values).max())
print("largest gap with pandas (revenue before tax):", round(gap, 6), "dollars")
```
<!--output-->
```text
  month  orders   revenue   margin  avg_order  website_share  late_rate
2025-10    1150 100053.27 38931.03      87.00           0.47       0.22
2025-11    1509 119909.65 44087.58      79.46           0.45       0.23
2025-12    1853 153204.07 59917.32      82.68           0.49       0.54
largest gap with pandas (revenue before tax): 0.0 dollars
```

Two routes, one result (SQL in the warehouse, pandas on the original files): the gap is zero when rounded to a millionth of a dollar (what remains is the rounding error of floating-point numbers). December tells a story: the late-delivery rate jumps, as in Volume III (Carrier C).

### P.6 Step 5: the forecast for January

The owner places supplier orders at the start of the month, with the report in hand: this calls for a **forecast of orders with a range**, judged **honestly**. The method is the one from chapter 3 in its simplest version: the same month last year, multiplied by the growth of the last twelve months, and a range drawn from **past errors** (rolling origin over twelve months).

```python
c = k.set_index("month")["orders"]
p, low, high, errors = O.forecast_next_month(c)
naive = np.abs([c.iloc[i] / c.iloc[i - 12] - 1 for i in range(len(c) - 12, len(c))])
print(f"January 2026: {p:,.0f} orders (80% range: {low:,.0f} to {high:,.0f})")
print(f"mean error over 12 months: method {np.abs(errors).mean():.1%},",
      f"same month last year alone {naive.mean():.1%}")
```
<!--output-->
```text
January 2026: 1,036 orders (80% range: 986 to 1,114)
mean error over 12 months: method 4.7%, same month last year alone 7.9%
```

The method **beats the baseline** (same month last year, with no growth correction), and its range is honest **provided you read it for what it is**: it rests on only twelve errors. Chapter 3 offers a regression that knows the calendar of the sales periods; it gives a similar number. Here, the goal is for a forecast to **come out of the pipeline with its range**, not for it to be the best possible one.

### P.7 Step 6: an automatic commentary in which every number is checked

The dashboard comes with a short commentary. It is produced by a **template** from **calculated** numbers (not by a language model: for a text this simple, the template is safer; book, 5.4) and **checked** before it is sent.

```python
m_prev, m_year = k[k["month"] == "2025-11"].iloc[0], k[k["month"] == "2024-12"].iloc[0]
facts = {"revenue": round(dec["revenue"]), "orders": int(dec["orders"]),
         "average_order_value": round(dec["avg_order"], 1),
         "revenue_vs_previous_month_pct": round(100 * (dec["revenue"] / m_prev["revenue"] - 1), 1),
         "revenue_vs_previous_year_pct": round(100 * (dec["revenue"] / m_year["revenue"] - 1), 1),
         "late_deliveries_pct": round(100 * dec["late_rate"], 1)}
text = (f"In December 2025, revenue before tax reached ${facts['revenue'] / 1000:.1f} thousand, "
        f"up {facts['revenue_vs_previous_year_pct']}% from a year earlier, on {facts['orders']:,} orders. "
        f"Late deliveries rose to {facts['late_deliveries_pct']}%.")
checked = C5.check_numbers(text, facts)
print(text)
print(checked[["number", "status"]].to_string(index=False))
```
<!--output-->
```text
In December 2025, revenue before tax reached $153.2 thousand, up 16.9% from a year earlier, on 1,853 orders. Late deliveries rose to 54.0%.
         number    status
$153.2 thousand confirmed
          16.9% confirmed
          1,853 confirmed
          54.0% confirmed
```

Every number is **confirmed** by a calculated fact. The same check, applied to a text written by hand or by a model, catches the errors.

```python
wrong = ("In December 2025, revenue grew 21% in one year, "
         "with 1,905 orders and 54.0% of deliveries late.")
print(C5.check_numbers(wrong, facts)[["number", "status"]].to_string(index=False))
```
<!--output-->
```text
number    status
   21% not found
 1,905 not found
 54.0% confirmed
```

Two numbers are **not found**: the text would not go out. A reminder from the book (5.4): this check catches a number that does not exist, **not** a true number attached to the wrong subject; a human still has to read the first issue before it is sent.

### P.8 Step 7: the page, the email, and the guardrail

Here is the heart of the project: a function that runs on every due date (the 3rd of the month) and that **decides** between publishing and staying silent. The commentary checked in step P.7 becomes the body of the message.

```python
def publish(con, today, port, commentary=""):
    alerts = list(dict.fromkeys(P.evaluate_alerts(con, today)))   # without duplicates
    if any(s == "CRITICAL" for s, _ in alerts):        # an unresolved failure: we do not publish
        reasons = "<br>".join(m for _, m in alerts)
        O.send("<p>" + reasons + "</p>", "127.0.0.1", port,
               "[ALERT] Report not published",
               "This month's dashboard was not sent: see the alerts.",
               recipients=("analyst@shop.example",))
        return "BLOCKED"
    k = O.metrics(con)
    statuses = dict(con.sql("SELECT month, arg_max(status, run_id) FROM runs "
                            "GROUP BY month ORDER BY month").fetchall())
    forecast = O.forecast_next_month(k.set_index("month")["orders"])[:3]
    page = O.dashboard_page(k, forecast, alerts, statuses)
    O.send(page, "127.0.0.1", port, "Monthly report",
           "Hello, please find this month's dashboard attached.\n\n" + commentary)
    return "SENT"
```

We try it on the **complete** warehouse (as of January 5, 2026) with the test server.

```python
with P.smtp_server(20190) as received:
    print(publish(con, "2026-01-05", 20190, commentary=text))
msg = email.message_from_bytes(received[0]["bytes"], policy=policy.default)
files = [a.get_filename() for a in msg.iter_attachments()]
print(len(received), "message(s) | subject:", msg["Subject"], "| attachment:", files)
```
<!--output-->
```text
SENT
1 message(s) | subject: Monthly report | attachment: ['dashboard.html']
```

```python hide
if os.environ.get("REGENERATE_SCREENSHOTS") == "1":
    from tools_capture import capture
    html_page = [a for a in msg.iter_attachments()][0].get_content()
    path = os.path.join(os.environ.get("TMPDIR", "/tmp"), "workbook10_dashboard.html")
    open(path, "w", encoding="utf-8").write(html_page)
    capture("file://" + path, "figures/ch10-dashboard.png", width=1100, height=550)
    os.remove(path)
```

![The dashboard produced by the pipeline for December 2025: six numbers (the first three with their change over one year), revenue compared with 2024, late deliveries by month, the January forecast with its range, the alerts, and the status of the twelve loads. A real screenshot of an HTML page generated by the project; no product interface is reproduced.](figures/ch10-dashboard.png)

Read the page as the owner would: **five seconds** are enough to see that December is a strong month (+17% in one year), that **more than one delivery in two is late** (a business alert, to be settled with the logistics manager), and that January should bring about 1,036 orders, against 963 last year (the forecast is compared with **last January**, not with December: we compare like with like). One "warning" alert reports 25 rows in quarantine in November; none is critical.

> 🧭 **In practice.** A page that **shows its own checks** (the status of the twelve loads, the alerts) inspires more trust than a silent one, and saves the owner from having to ask "is this up to date?".

### P.9 Step 8: breaking it on purpose

A pipeline is not judged when all is well. Let us replay **Monday, November 3**: the October file has just arrived **truncated**, and the resend is not there yet.

```python
con2, cust2 = O.open_warehouse()
O.load_history(con2); O.load_deliveries(con2)
m, h2 = P.manifest(P.LANDING), P.Clock()
for _, r in m[m["delivery_date"] <= "2025-11-03"].iterrows():
    h2.go_to(r["delivery_date"])
    P.run(con2, os.path.join(P.LANDING, r["file"]), int(r["announced_rows"]), cust2, h2)
with P.smtp_server(20191) as received2:
    state = publish(con2, "2025-11-03", 20191)
subject = email.message_from_bytes(received2[0]["bytes"], policy=policy.default)["Subject"]
print(state, "|", len(received2), "message | subject:", subject)
print(P.evaluate_alerts(con2, "2025-11-03"))
```
<!--output-->
```text
BLOCKED | 1 message | subject: [ALERT] Report not published
[('CRITICAL', '2025-10: unresolved failure (CheckFailed: 2,249 rows read, 2,645 announced)')]
```

The pipeline **stayed silent**: no dashboard went out, the analyst received an alert, and the owner keeps the previous report. This is exactly the behavior requested in P.1. Notice also what **this** alert rule does not see: a file that is **complete but wrong** (shifted amounts) would get through. Only a **plausibility** check (this month's number compared with the same month last year) would catch it: that is the subject of exercise P.1 below.

> ✅ **Key takeaways.** Testing a pipeline means **breaking it on purpose** and watching what it does: does it stop, does it warn, does it write something wrong? A check that has never been triggered in a test is not a check, it is a wish.

### P.10 Step 9: the handover, the limits, a variant

**Handover.** A pipeline is not finished until someone else can take it over. The recovery plan fits on one page.

| Question | Answer |
|---|---|
| What happens on the third day of the month? | the month's file is loaded, then checks, metrics, forecast, page, email |
| How do we know it is fine? | the page shows a green check mark for each month loaded; the `runs` table; the log |
| What do we do about a critical alert? | read the reason; ask the source team for a resend; **rerun** the same load (it is idempotent) |
| Where is the quarantine, and who reads it? | the `rejects` table; the analyst, every month |
| Who changes the definition of a metric? | the analyst, **in the SQL view only**; the page and the commentary follow |
| When should we hand over to data science? | if the forecast has to support a major decision (book, 3.3) |

**Limits, stated honestly.**

- The data are **simulated**, and so is the landing folder: the defects are the ones we programmed; real failures are more imaginative.
- The forecast rests on **three years** of history and a range drawn from twelve errors.
- The check is about **volume** (the announced row count); it does not see a file that is complete but wrong.
- No orchestration tool was run (Airflow, dbt, Power Automate): the schedule is described and tested through its expression, not by a service in production.
- The mail server is a **local test** server; real delivery requires credentials (**secrets**) and a managed mailing list.

**Variant.** Redo the project with another decision: **tracking stockouts** (table `daily_stock`, grain "product and day", a **semi-additive** measure) instead of sales. Which tables do you add? Which check blocks publication? Which early-warning indicator (book, 4.5) gives notice before the stockout?

### Project exercises

**Exercise P.1 ⭐⭐.** Add a **plausibility check** to the pipeline: if the revenue before tax of a loaded month differs by more than 40% from that of the **same month last year**, raise a "warning" alert. Check that it does not fire on any of the twelve months of 2025, then that it does fire if the amounts of one month are **multiplied by ten** (the March error from chapter 2).

```python
def plausibility(k, threshold=0.40):
    k = k.assign(yr=k["month"].str[:4], m=k["month"].str[5:])
    ref = k[k["yr"] == "2024"].set_index("m")["revenue"]
    cur = k[k["yr"] == "2025"].set_index("m")["revenue"]
    gap = (cur / ref - 1)
    return gap[gap.abs() > threshold]

print("months out of range, real data:", plausibility(k).round(2).to_dict())
broken = k.copy(); broken.loc[broken["month"] == "2025-03", "revenue"] *= 10
print("months out of range, March multiplied by ten:", plausibility(broken).round(2).to_dict())
```
<!--output-->
```text
months out of range, real data: {}
months out of range, March multiplied by ten: {'03': 9.38}
```

**Exercise P.2 ⭐⭐⭐.** What happens if the pipeline is launched **twice at the same time** (two overlapping schedules)? Propose a **lock** (book, 2.2) and say what your pipeline should do when the lock is taken: wait, stop, warn?

**Exercise P.3 ⭐⭐.** Write, in five lines, the **alert message** that an analyst receives when a load fails: what information does it contain so that someone can **act without opening the code**?

**Solution P.1.** No month of 2025 differs by more than 40% from the same month of 2024 (depending on the month, the gap runs from -1% to +19%); March multiplied by ten is off by more than 900% and is flagged. Plug this check in **before** the publishing step. A "warning" alert appears on the page but does not block the email; for a gap this large, add a second threshold (100%, for example) above which the alert becomes **critical** and blocks.

**Solution P.2.** Two simultaneous runs would write to the same database: idempotence protects the **data** (the merges converge), but not the **consistency** of the email (two messages, or a dashboard built halfway through). A lock (a file or a database row created exclusively at the start and deleted at the end, with an **expiry time** so that it does not block forever after a crash) prevents both. When it is taken: **stop cleanly and log it** (the run in progress will do the work); warn someone only if the lock has been held for longer than the normal duration.

**Solution P.3.** A good message says **what** ("the load for month 2025-10 failed"), **why** ("2,249 rows read, 2,645 announced"), **what was done** ("nothing was written; the previous state is kept"), **what is published** ("no report went out"), **what to do** ("ask the source team to resend the file, then rerun; command: …"), and **whom** to notify. No secrets and no personal data.

## Self-assessment

**How to use it.** Answer out loud or in writing **before** you read the solution, in one or two sentences. The solution names the sections to reread. Thirty-five correct answers out of forty mean that the volume is well absorbed; the questions on the optional sections (➕ 1.4, 1.5, 2.4 to 2.6, 3.4, 4.4 to 4.6, chapter 5) count if you have read them.

### Data warehouses and modeling (chapter 1)

1. What is the difference between an **OLTP** system and an **OLAP** system? Why not run the analyses directly on the first one?
2. A warehouse is organized in **layers**. Name three and say what each one contains.
3. Why must you **declare the grain** of a fact table before you design it? What is the grain of `fact_line`?
4. Classify as an **additive**, **semi-additive**, or **non-additive** measure: the amount of an order line; the closing stock of the day; the late-delivery rate; the unit price.
5. The three carriers have late rates of 16.0%, 26.6%, and 51.0% on 8,734, 6,915, and 3,771 deliveries. Why does the **simple average** of the three rates differ from the overall rate, and which one should be published?
6. The shipping fees of an order are copied onto each of its lines: their sum comes to \$75,458 instead of \$46,085. How large is the error, and how do you fix it **at the source**?
7. A customer moves from City A to City B in 2024. What happens to the "city" attribute under **type 1**, and under **type 2**? Which columns does type 2 add?
8. (➕ 1.5) Why is a **Parquet** file smaller than a CSV, and faster to read when you need a single column? What is **partitioning**?

### ETL and automation (chapter 2)

9. What is an **idempotent** load? How do you obtain it, and how do you **prove** it?
10. The October file opens without an error but contains 2,249 rows, while 2,645 were announced. What share of the rows is missing, what does the pipeline do, and why would no "the file opens" check have seen it?
11. Why can a **date watermark** ("load only what is later than the last load") miss corrections? What does **merging on the key** do?
12. What does the cron expression `0 6 3 * *` mean? What difference between cron and other scheduling tools should you know about?
13. In November, 25 rows out of 3,484 are exact duplicates. What percentage is that, and should the pipeline **fail**, **warn**, or **stay silent**? Why a **quarantine** rather than a deletion?
14. An API sometimes answers "too many requests". How long do you wait at least with four attempts, a base of 1 s, and a wait that doubles each time? Why add some randomness?
15. What is a **useful alert**? What is a **heartbeat**, and why do you need one?
16. Where do you store an email password? (➕ 2.5) When is a **user-interface robot** a good choice, and when is it the last resort?

### Predictive analytics (chapter 3)

17. Distinguish **predicting**, **explaining**, and **deciding** on the example "which customers will not come back?".
18. Why do you need a **naive baseline**? On twelve one-month-ahead forecasts, the naive method has an error of 19.9%, the seasonal one 7.3%, and the Poisson regression 3.4%: by how much does the regression reduce the seasonal method's error?
19. What is **data leakage**? Give an example for predicting a repurchase within 90 days.
20. Why do we split training and test sets **in time** rather than at random?
21. What does the **AUC** measure? Six customers have scores of 0.9, 0.8, 0.7, 0.6, 0.4, and 0.2; the first two and the fourth bought again. What is the AUC?
22. Contacting 20% of the customers reaches 37% of the repurchases. What is the **lift**? What does it mean?
23. A message costs \$0.80; a repurchase brings in \$25 of margin. Above which repurchase probability do you contact a customer, **if** the message caused the repurchase? Why is this assumption fragile?
24. When should you hand over to data science? (➕ 3.4) Why is it that "the more you try, the more the winner is flattered"?

### Risk and insurance analytics (chapter 4)

25. The reported loss ratio for 2025 is 82% and expenses are 28%. What is the **combined ratio**? What does a ratio above 100% mean?
26. A portfolio has 1,200 claims for 15,000 policy-years. What is the **frequency**? Why do we divide by **exposure** and not by the number of policies?
27. Why can't you compare the **reported** loss ratio of 2025 with those of earlier years? What is **IBNR**?
28. The payment development factors are 2.22, 1.20, 1.10, and 1.07. What share of the final cost is paid in the first year?
29. The largest 1% of claims account for 28.6% of the cost. What does this change when you compare the loss ratios of two zones?
30. Why compare loan cohorts **at equal age** and not by their raw default rate to date?
31. The probability that a loan 30 to 59 days past due defaults within six months is 41.6%. How many defaults do you expect among 500 loans in this bucket? (➕ 4.5) Why can't an early warning detect everything?
32. What distinguishes **management** reporting from **regulatory** reporting? Why **test the checks by injecting errors**?

### Using LLMs for analysis (chapter 5)

33. Why do we say that an LLM produces what is **plausible** and not what is **true**? What does this imply for a number calculated by a model?
34. What can you send to a hosted service, and what must you never send?
35. Name the three parts of a **text-to-SQL harness** and what each one prevents.
36. Out of twenty questions, 17 generated queries run and 7 give the right answer. What are the execution rate and the accuracy rate? Why is the first one misleading?
37. The products table has 120 products but 60 names. What happens to a generated query that groups "by product name"?
38. Is a **synthetic** dataset **anonymous**? What does the "leak" of a noisy copy measure?
39. What does a **number checker** verify, and what does it let through?
40. What is a **prompt injection**? Give two defensive rules.

## Solutions to the questions

For the numerical questions, let us **calculate** rather than trust our memory.

```python
import numpy as np
import pandas as pd

dlv = pd.read_csv(f"{D}/deliveries.csv")
g = dlv.groupby("carrier")["late"].agg(["mean", "size"])
print("Q5  rate by carrier (%):", (g["mean"] * 100).round(1).tolist(),
      "| simple average:", round(g["mean"].mean() * 100, 1),
      "| overall:", round(dlv["late"].mean() * 100, 1))
print(f"Q6  excess shipping fees: {75458 / 46085 - 1:.1%}")
print(f"Q10 share missing: {1 - 2249 / 2645:.1%}")
print(f"Q13 share of duplicates: {25 / 3484:.2%}")
waits = [1 * 2 ** k for k in range(3)]
print("Q14 minimum waits:", waits, "s, total", sum(waits), "s")
print(f"Q18 reduction of the seasonal method's error: {(7.3 - 3.4) / 7.3:.0%}")
s, y = np.array([0.9, 0.8, 0.7, 0.6, 0.4, 0.2]), np.array([1, 1, 0, 1, 0, 0])
pairs = [(a > b) + 0.5 * (a == b) for a in s[y == 1] for b in s[y == 0]]
print("Q21 AUC:", round(float(np.mean(pairs)), 3), "over", len(pairs), "pairs")
print("Q22 lift:", round(37 / 20, 2))
print(f"Q23 probability threshold: {0.80 / 25:.1%}")
print(f"Q25 combined ratio: {82 + 28}%")
print(f"Q26 frequency: {1200 / 15000:.1%}")
print(f"Q28 share paid in the 1st year: {1 / (2.22 * 1.20 * 1.10 * 1.07):.1%}")
print("Q31 expected defaults:", round(500 * 0.416))
print(f"Q36 execution rate, accuracy rate: {17 / 20:.1%}, {7 / 20:.1%}")
prod = pd.read_csv(f"{D}/products.csv")
print("Q37 products, names:", len(prod), prod["product_name"].nunique())
```
<!--output-->
```text
Q5  rate by carrier (%): [16.0, 26.6, 51.0] | simple average: 31.2 | overall: 26.6
Q6  excess shipping fees: 63.7%
Q10 share missing: 15.0%
Q13 share of duplicates: 0.72%
Q14 minimum waits: [1, 2, 4] s, total 7 s
Q18 reduction of the seasonal method's error: 53%
Q21 AUC: 0.889 over 9 pairs
Q22 lift: 1.85
Q23 probability threshold: 3.2%
Q25 combined ratio: 110%
Q26 frequency: 8.0%
Q28 share paid in the 1st year: 31.9%
Q31 expected defaults: 208
Q36 execution rate, accuracy rate: 85.0%, 35.0%
Q37 products, names: 120 60
```

**Chapter 1.**

1. **OLTP**: the system that **records** (orders, payments); many small writes, current data, a normalized model. **OLAP**: the system that **analyzes**; large aggregated reads, a history, a model designed for the question. Analyzing on the OLTP system slows down operations, does not keep the history, and mixes definitions (section 1.1).
2. For example: **staging** (raw data, kept as they are), **warehouse** (data cleaned and modeled, a star), **marts** (aggregates for one use: sales, logistics, finance). On top come the **uses** (dashboards, reports, models) (1.1).
3. The grain says what **one row represents**; without it, you add up things that are not of the same kind, and you duplicate. The grain of `fact_line` is **one order line** (1.3).
4. Amount: **additive**. Closing stock: **semi-additive** (additive across products, not over time). Late rate: **non-additive** (store the number of late deliveries and the number of deliveries, then recalculate the ratio). Unit price: **non-additive** (1.3).
5. The simple average (31.2%) gives the same weight to a small carrier (3,771 deliveries) as to a large one (8,734); the **overall** rate (26.6%) weights by volume: that is the one to publish, **after** storing components (late deliveries, deliveries) and not rates (1.3).
6. The overstatement is **63.7%**. At the source: a fact table **at its own grain** (one row per order) for the shipping fees, instead of repeating them on the lines (1.3).
7. **Type 1**: the value is overwritten, and the customer is in "City B" **everywhere**, including for earlier purchases: the history is falsified. **Type 2**: a row is **added**; it takes a start date, an end date, and a "current" flag; the join uses the order date (1.4).
8. A **columnar** file stores each column together: similar values, which therefore **compress well**, and only the requested columns are read. **Partitioning** splits the file by value (year, month) so that **only the useful pieces are read** (1.5).

**Chapter 2.**

9. Rerunning gives **the same state**. You obtain it with a **merge** on a stable natural key (insert or replace), inside a **transaction**. You prove it by replaying twice and comparing a **fingerprint** (row count, total, signature) (2.1, P.4).
10. **15.0%** of the rows are missing. The pipeline compares the number read with the number **announced by the source** (the manifest), fails **without writing anything**, and sends an alert. "The file opens" proves nothing: empty, truncated, or badly encoded files can open without an error (2.1, 2.3).
11. A row **corrected later** keeps an old date: the watermark does not reload it. **Merging on the key** replaces the row whatever its date, provided that the key is **truly stable** (2.1).
12. **At 6 a.m., on the 3rd of every month, whatever the day of the week.** Tools differ on how they number the days (Monday = 0 or 1, Sunday = 0, 6, or 7) and on how they combine day of the month and day of the week ("or" in classic cron, "and" in some libraries): **test it** (2.2).
13. **0.72%**: the pipeline **warns** (a threshold of 0.5% triggers a "warning" alert) but does not **stop**; it is not enough to cast doubt on the rest. The **quarantine** keeps the row with its reason: it can be corrected and put back, whereas deleting it would destroy the evidence (2.3).
14. 1 + 2 + 4 = **7 seconds** at least (three waits). The randomness ("jitter") keeps all the clients from retrying **at the same instant** and overloading the service again (2.3, 2.6).
15. An alert that is **rare** and **actionable**, with an **owner** and what to do; too many alerts produce **alert fatigue**, and nobody reads any of them. A **heartbeat** is an **expected** "all is well" signal: if it is missing, the pipeline is no longer running; without it, you never detect what **does not happen** (2.3).
16. In the **environment** or in a **secrets vault**, never in the code, the log, or an error message (2.6). A user-interface robot is justified when **no API and no export** exists, and as a **temporary** measure; it is the last resort, fragile and costly to maintain (2.5).

**Chapter 3.**

17. **Predicting**: estimating the probability that a customer will not come back. **Explaining**: understanding **why** (which characteristics are associated with it). **Deciding**: choosing what to do (contact them? offer a discount?). A score says **who** will buy again, not **who will buy again because of a message**: only a trial measures the effect (3.1).
18. Without a baseline, you cannot tell whether a 7% error is good or bad. The regression reduces the seasonal method's error by **53%** (3.1, 3.2).
19. Using, in order to predict, information **that was not known on the prediction date**. Example: a variable "number of orders in the next 90 days" (the target itself) or "reactivated customer" calculated after the cutoff date: the AUC climbs for no good reason (3.2).
20. Because in production you predict **the future** from the past: a random split leaves information from the future in the training set and gives an optimistic result; a split in time reproduces the real situation (3.2).
21. The AUC is the **probability that a customer who buys again has a higher score than a customer who does not**. Here, **0.889** (8 pairs out of 9 in the right order) (3.2).
22. **1.85**: the list of the 20% with the highest scores contains 1.85 times as many repurchases as a random draw (which would capture 20% of them) (3.2).
23. You contact a customer if p × 25 > 0.80, that is, p > **3.2%**. The assumption is fragile: a customer with a high probability of buying again **buys again without a message**; what matters is the **effect** of the message (the uplift), which only a trial can measure (3.2).
24. When the expected gain over the baseline is **clear** and quantified, and when the volumes, real-time needs, nonlinear effects, or governance requirements go beyond what an analyst can maintain alone; you **do not hand over** for a small gain (3.3). Each attempt adds one more chance of **being lucky** on the validation set: the best of a ranking is flattered by its own draw; hence a sealed test set, validation in time, and the one-standard-deviation rule (3.4).

**Chapter 4.**

25. **110%**. Above 100%, the insurance business loses money **before investment income**: premiums cover less than claims and expenses together (4.1, 4.4).
26. **8%** per policy-year, that is, 8 claims for 100 policy-years. We divide by **exposure** because a policy in force for three months did not run the same risk as one in force for a year (4.1).
27. Because recent claims are **incomplete**: late reports and late payments. **IBNR** (incurred but not reported) claims and the payments still to come have to be estimated; comparing means comparing at **equal maturity** (4.1).
28. 1 / (2.22 × 1.20 × 1.10 × 1.07) = about **31.9%** (4.1).
29. A small number of files dominates the cost: the loss ratio of a segment is **very noisy** and can wrongly point to "the worst zone". Give an **interval**, and **cap** the large claims or treat them separately (4.1, 4.4).
30. A recent loan has had **less time** to default: the raw rate of a young cohort is biased downward (right censoring). At equal age (18 months, for example), the cohorts are comparable (4.2).
31. 500 × 0.416 ≈ **208** defaults. An early warning does not see **sudden** defaults (with no prior signal): their share sets a **ceiling** on recall (4.5).
32. **Management** reporting is for steering the business (internal audience, definitions chosen by the company, flexibility); **regulatory** reporting follows definitions **set from outside**, required formats and deadlines, with traceability requirements. In both cases: a reconciliation with the accounts, a four-eyes review (a second person checks), a log. A check that has never failed in a test is unproven: you **inject an error** to verify that the check catches it (4.3, 4.6).

**Chapter 5.**

33. An LLM **predicts likely pieces of text**; it does not calculate and has no access to the truth. A number in a model's answer must be **calculated by code** (SQL, pandas) and **checked**; the model is there to write, not to count (5.1).
34. You can send the **schema**, the **calculation rules**, and **aggregates**. Never rows about individual customers to a hosted service without a contractual framework, and never a **secret** (key, password) (5.1, 5.5).
35. **Validation** of the SQL (parsing, allowlist: read-only, permitted tables); **bounded execution** (read-only connection, row limit, timeout); **comparison** with a reference query. They prevent, respectively, the dangerous or invented query, the costly accident, and the query that runs but is wrong (5.2).
36. Execution rate **85%**, accuracy rate **35%**. The first is misleading: a query that runs may answer **another** question (a join that duplicates rows, the wrong grain, the wrong period) (5.2).
37. It merges **two distinct products under one name**: 60 groups instead of 120, and wrong numbers with no visible error. Group by `product_id`, and state this trap in the schema given in the prompt (5.2).
38. **No**: a synthetic dataset can copy real rows or make it possible to find them again. The "leak" of the noisy copy measures the share of rows that can be **traced back** to the real data (95%: almost nothing was protected) (5.3).
39. It verifies that each **number in the text** exists among the calculated facts (with the right unit, correctly rounded), and a companion check verifies that the **direction** of a change is right. It lets through a **true number attached to the wrong subject**; **proofreading** is still necessary (5.4).
40. A text contained in the **data** (a customer comment, a free-text field) that gives **orders** to the model. Defenses: **separate** instructions from data, and **never run** or publish an output without automatic validation; give the model no right that you would not give to the untrusted text (5.5).

## Your self-assessment grid

For each row: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Distinguish OLTP, OLAP, and the layers of a warehouse | 1.1 |
| Build a star schema and verify it | 1.2 |
| Declare the grain, choose facts and dimensions, additive measures | 1.3 |
| Handle attributes that change (types 1, 2, 3) | 1.4 |
| Know where cloud warehouses, columnar storage, and partitioning fit | 1.5 |
| Make a load idempotent and prove it | 2.1 |
| Schedule, catch up, lock | 2.2 |
| Log, check, alert, retry | 2.3 |
| Know where dbt, Airflow, and RPA fit; read an API and send a report | 2.4, 2.5, 2.6 |
| Build a forecast with a baseline and a range | 3.1, 3.2 |
| Build a classification model without leakage and judge it by AUC, gain, and calibration | 3.2 |
| Decide to hand over, write a handover file | 3.3 |
| Judge the result of an AutoML tool | 3.4 |
| Analyze claims, a triangle, a loss ratio, a combined ratio | 4.1, 4.4 |
| Monitor a loan portfolio (cohorts, transitions, concentration) | 4.2 |
| Design reliable reporting, reconciled and tested | 4.3, 4.6 |
| Build an early warning without using the future | 4.5 |
| Frame a text-to-SQL assistant, synthetic data, a generated text | 5.2, 5.3, 5.4 |
| Set a usage policy for a language model | 5.5 |
| Deliver an automated reporting pipeline, with a guardrail and a handover | Volume project |
