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

```python hide
positions = {"find": (0, 0.5), "extract": (2, 0.5), "transform": (4, 0.5), "quarantine": (6, -0.5), "load": (6, 1.0), "check": (8, 1.0), "publish": (10, 1.0)}
P.fig_graph(GRAPH, None, "ch02-pipeline-dag.png", positions, "The seven steps of the monthly pipeline and their dependencies")
```
<!--output-->
```text
figure: ch02-pipeline-dag.png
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

```python hide
P.fig_cron("ch02-cron.png")
```
<!--output-->
```text
figure: ch02-cron.png
```

![The five fields of a cron expression, here "0 6 3 * *": minute 0, hour 6, day 3 of the month, every month, every day of the week. Drawn diagram.](figures/ch02-cron.png)

Each field accepts the same notations. Hours run from 0 to 23: there is no a.m. or p.m. in cron.

| Notation | Meaning | Example | Reading |
|---|---|---|---|
| `*` | every value | `0 6 * * *` | every day at 6 a.m. |
| `a,b` | list | `0 6,18 * * *` | at 6 a.m. and 6 p.m. |
| `a-b` | range | `0 6 * * 1-5` | at 6 a.m., Monday to Friday |
| `*/n` | step | `*/15 8-18 * * *` | every 15 minutes, from 8:00 a.m. to 6:45 p.m. |

Nothing beats writing a small evaluator to understand this: a function that, for an expression and a date, gives the **next run**. It takes about twenty lines (the code is in `build/tools_ch02.py`). For each field, it computes the set of allowed values (`*`, lists, ranges, steps); then it goes through the days from the given date and returns the first minute that satisfies the five fields. One rule is worth knowing: when the day of the month **and** the day of the week are both specified, classic cron fires if **either one** matches.

```python hide
from datetime import datetime, timedelta, timezone
from tools_ch02 import cron_field, next_run
```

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

```python hide-code
from apscheduler.events import EVENT_JOB_MAX_INSTANCES
state = {"running": 0, "max": 0, "refused": 0}

def slow():
    state["running"] += 1; state["max"] = max(state["max"], state["running"])
    time.sleep(1.0)
    state["running"] -= 1

scheduler = BackgroundScheduler()
scheduler.add_listener(lambda e: state.update(refused=state["refused"] + 1), EVENT_JOB_MAX_INSTANCES)
scheduler.add_job(slow, IntervalTrigger(seconds=0.4), max_instances=1)
scheduler.start(); time.sleep(2.6); scheduler.shutdown(wait=True)
print("never two at the same time:", state["max"] == 1, "| refused runs reported:", state["refused"] > 0)
```
<!--output-->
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

```python hide-code
for _, f in P.to_catch_up(wh2, LANDING).iterrows():
    P.run(wh2, os.path.join(LANDING, f["file"]), int(f["announced_rows"]), cust2, h2)
total = wh2.execute("SELECT round(sum(amount), 2), count(*) FROM fact_line").fetchone()
print("to catch up:", len(P.to_catch_up(wh2, LANDING)), "| rows loaded:", fmt(total[1], 0), "| revenue with tax: $" + fmt(total[0], 2))
```
<!--output-->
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

```python hide-code
lock_path = os.path.join(P.folder_of(wh2), "pipeline.lock")
outcome, first_started = {}, threading.Event()

def run_a():
    with lock(lock_path):
        first_started.set(); time.sleep(0.5); outcome["A"] = "finished"

thread = threading.Thread(target=run_a); thread.start(); first_started.wait()
try:
    with lock(lock_path):
        outcome["B"] = "finished"
except RuntimeError as e:
    outcome["B"] = "refused: " + str(e)
thread.join()
print(outcome)
```
<!--output-->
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
