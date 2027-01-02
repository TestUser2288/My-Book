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

```python hide
v1, _ = transform(extract(os.path.join(LANDING, "orders_2025-03.csv")), customers)
v2, _ = transform(extract(os.path.join(LANDING, "orders_2025-03_v2.csv")), customers)
march_excess = v1["amount"].sum() - v2["amount"].sum()
found = wh3.execute("SELECT reason, count(*) AS n FROM rejects WHERE file IN (SELECT unnest(?)) GROUP BY ALL", [latest]).df().set_index("reason")["n"].to_dict()
october = wh3.execute("SELECT message FROM runs WHERE file = 'orders_2025-10.csv'").fetchone()[0]
assert round(march_excess) == 4404, march_excess
assert found == {"exact duplicate": 25, "unknown customer": 18, "negative amount": 9}, found
assert "2,249 rows read, 2,645 announced" in october
assert TRUTH["total_original"] == round(wh3.execute("SELECT sum(amount) FROM fact_line").fetchone()[0], 2)
print("March excess:", round(march_excess), "| quarantine:", dict(sorted(found.items())), "| October:", october)
```
<!--output-->
```text
March excess: 4404 | quarantine: {'exact duplicate': 25, 'negative amount': 9, 'unknown customer': 18} | October: CheckFailed: 2,249 rows read, 2,645 announced
```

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
