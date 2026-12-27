## ➕ 4.4 Orchestration

*Supplementary section: it extends 4.1 (the pipeline as a graph), and the rest of the chapter does not depend on it.*

So far, each step has been launched by hand. In production, **the same steps run every day** (extract the customers of the day, validate, compute the features, score, publish), and someone has to take care of what can go wrong: a source that is unavailable, a step that fails, a missed day to catch up on. This function is called **orchestration**: a tool, the **orchestrator**, knows the graph of tasks, starts them at the planned time in the right order, retries them when they fail, keeps a trace of what happened and sends an alert if needed. The best known is **Apache Airflow**; there are others (Prefect, Dagster, managed services from cloud providers, see chapter 6), and the principle is the same.

> 💡 **Intuition.** An orchestrator **computes** nothing: it is a site foreman who knows in what order the trades must come in, who calls the electrician back if they did not show up, and who notes down what is done. The work itself (validation, training, scoring) stays in your Python, SQL or Spark functions.

### The concepts: task, graph, logical day

- a **task** is a unit of work that succeeds or fails ("validate the data of the day");
- a **task graph** (DAG) says which task depends on which other; two tasks with no dependency between them can run **in parallel**;
- a **run** is an instance of the graph for a given **logical day**: "the processing of March 12", launched perhaps on March 13. The distinction is essential: the graph receives **the date it must process**, not the date on which it happens to run;
- each task of a run has a **state**: scheduled, running, succeeded, failed, retried, or **skipped** (because a task it depends on failed).

The execution order follows from the graph: it is a **topological sort**, an order in which each task comes after all those it depends on. Python's standard library provides one (`graphlib`). Take the shop's daily scoring, with a quality alert task that depends on the validation, just like the computation of the features:

```python
from graphlib import TopologicalSorter
deps = {"validate": {"extract"}, "features": {"validate"}, "quality_alert": {"validate"},
        "score": {"features"}, "publish": {"score"}}
ts = TopologicalSorter(deps); ts.prepare()
while ts.is_active():
    ready = ts.get_ready(); print(sorted(ready)); ts.done(*ready)
```
<!--output-->
```text
['extract']
['validate']
['features', 'quality_alert']
['score']
['publish']
```

Each line is a **level**: the tasks of one level do not depend on one another and can run at the same time (here, the computation of the features and the quality alert). This is the parallelism that the orchestrator exploits, and it is also what makes **explicit dependencies** valuable: without them, we do not know what can safely be rerun.

### Retries, idempotence and backfill

Three properties separate a pipeline that "works" from a pipeline **that holds up in production**.

**Retries.** Many failures are **transient** (a dropped connection, a database that is overloaded for a moment): running the task again a few seconds later is enough. If each attempt fails independently with probability $q$, the probability that at least one of the $r+1$ attempts succeeds is
$$
1 - q^{\,r+1}.
$$
For $q = 0.1$ and two retries ($r = 2$), this gives $1 - 0.1^{3} = 0.999$: a frequent transient failure becomes almost invisible. We space the attempts further and further apart (**exponential backoff**: 30 s, 1 min, 2 min...) to let the system recover. But beware: a retry **only cures random failures**. A deterministic error (invalid data, a bug) fails on every attempt, and the retries merely delay the alert.

**Idempotence.** A task is **idempotent** if running it twice (or ten times) has the same effect as running it once. This is the condition for retries and backfills to be safe: if a task fails halfway and is then rerun, it must not leave the same rows twice. We almost always get this in one of three ways: **overwrite** the output of the day rather than add rows to it (one partition per day), do an **upsert** (insert or update according to a key), or write to a temporary file and then **rename** it in one go (an atomic operation).

**Backfill.** When we put a new pipeline into service, or correct an error, we have to **replay past days**. An orchestrator can launch the graph for each logical day of a range; this is where idempotence and the logical day described above pay off.

### A mini-orchestrator you can run

Airflow is not run in this book (see below), but **its principles fit in about thirty lines of Python**, and that is the best way to see them. The small orchestrator of `build/tools_ch04.py` (class `MiniOrchestrator`) does exactly what we have just described: it goes through the tasks in topological order, reruns those that fail (at most 2 times), marks as "skipped" any task with a dependency that failed, and keeps a **log** of every attempt. We declare the four tasks of the daily scoring: each one receives the **logical day** as its argument.

```python hide
ORCH = os.path.join(WORK, "orch"); os.makedirs(os.path.join(ORCH, "table"), exist_ok=True)
sc_pool = v2.predict_proba(Xpool)[:, 1]
BROKEN, TRANSIENT, attempts = {3}, {1: 2}, {}                # day 3: broken source; day 1: 2 transient failures

def batch_of_day(day):
    return Xpool.iloc[day * 40:(day + 1) * 40]

def call_unstable_source(day):
    attempts[day] = attempts.get(day, 0) + 1
    if attempts[day] <= TRANSIENT.get(day, 0):
        raise ConnectionError("source unreachable")

def write_raw(day):
    batch = batch_of_day(day).copy()
    if day in BROKEN:
        batch["promo_share"] = batch["promo_share"] * 100               # bug in the export: percentage instead of fraction
    batch.to_csv(f"{ORCH}/raw_{day}.csv")

def read_raw(day):
    return pd.read_csv(f"{ORCH}/raw_{day}.csv", index_col=0)

def write_scores(day):
    batch = read_raw(day)
    pd.DataFrame({"id": batch.index, "proba": v2.predict_proba(batch)[:, 1]}).to_csv(f"{ORCH}/scores_{day}.csv", index=False)

def publish_partition(day):                                    # idempotent: we overwrite the partition of the day
    shutil.copy(f"{ORCH}/scores_{day}.csv", f"{ORCH}/table/day={day}.csv")

def publish_append(day):                                       # NOT idempotent: we append to the end of a single file
    f = f"{ORCH}/single_table.csv"
    pd.read_csv(f"{ORCH}/scores_{day}.csv").to_csv(f, mode="a", header=not os.path.exists(f), index=False)

def table_rows():
    import glob
    return sum(len(pd.read_csv(f)) for f in glob.glob(f"{ORCH}/table/*.csv"))
NUM("p_success", 1 - 0.1 ** 3)
```
<!--output-->
```text
NUM p_success 0.999
```

```python
orch = MiniOrchestrator(retries=2)

@orch.task("extract")
def extract(day):
    call_unstable_source(day)                      # fails twice on day 1 (simulated transient failure)
    write_raw(day)
@orch.task("validate", depends_on=["extract"])
def validate(day):
    assert read_raw(day)["promo_share"].between(0, 1).all(), "promo share outside [0, 1]"
@orch.task("score", depends_on=["validate"])
def score(day):
    write_scores(day)
@orch.task("publish", depends_on=["score"])
def publish(day):
    publish_partition(day)
```

Let us run the graph for the first six days. Day 1 suffers two transient failures; on day 3, the source sends a broken export (the promotion share as a percentage, as in 4.1).

```python
states = {day: orch.run(day) for day in range(6)}
log = pd.DataFrame(orch.log, columns=["day", "task", "attempt", "state"])
print(log[((log["day"] == 1) & (log["task"] == "extract")) | ((log["day"] == 3) & (log["task"] != "extract"))].to_string(index=False))
```
<!--output-->
```text
 day     task  attempt                    state
   1  extract        1 failed (ConnectionError)
   1  extract        2 failed (ConnectionError)
   1  extract        3                       ok
   3 validate        1  failed (AssertionError)
   3 validate        2  failed (AssertionError)
   3 validate        3  failed (AssertionError)
   3    score        0                  skipped
   3  publish        0                  skipped
```

On day 1, the extraction failed twice and then succeeded on the third attempt: **the retries absorbed the failure**. On day 3, the validation failed three times in a row (retries are no help against a deterministic error); the orchestrator then **skipped** the next two tasks rather than score wrong data. This is the behavior we want: a data test that fails **blocks** what follows (4.1). Here is an overview of the final state of each task, day by day:

```python hide
n_attempts = log.groupby(["day", "task"])["attempt"].max()
tab_states = pd.DataFrame({t: [states[j][t] for j in range(6)] for t in ["extract", "validate", "score", "publish"]}, index=[f"day {j}" for j in range(6)])
NUM("n_ok", int((tab_states == "ok").sum().sum())); NUM("n_skipped", int((tab_states == "skipped").sum().sum())); NUM("n_failed", int((tab_states == "failed").sum().sum()))
assert states[1]["extract"] == "ok" and states[3]["validate"] == "failed" and states[3]["publish"] == "skipped"
```
<!--output-->
```text
NUM n_ok 21
NUM n_skipped 2
NUM n_failed 1
```

```python hide-code
print(tab_states.to_string())
```
<!--output-->
```text
      extract validate    score  publish
day 0      ok       ok       ok       ok
day 1      ok       ok       ok       ok
day 2      ok       ok       ok       ok
day 3      ok   failed  skipped  skipped
day 4      ok       ok       ok       ok
day 5      ok       ok       ok       ok
```

Out of 24 tasks, 21 succeeded, 1 failed and 2 were skipped: the incident is **contained** within one day and leaves the others intact, since the days are independent.

### Correct and catch up: idempotence put to the test

The source is repaired; we still have to **replay day 3**, and to be on the safe side we even replay the whole period. The mini-orchestrator is unchanged: it is the property of the tasks (overwriting the partition of the day) that prevents duplicates. To convince ourselves, let us compare with a publication **by appending**, which is not idempotent:

```python hide
BROKEN.clear()                                                      # the source is fixed
states3 = orch.run(3)
rows_after_fix = table_rows()
for j in range(6):
    orch.run(j)                                                     # we replay everything: nothing must change
rows_after_replay = table_rows()
for _ in range(2):
    publish_append(0)                                               # same day published twice by appending
rows_append = len(pd.read_csv(f"{ORCH}/single_table.csv"))
NUM("rows_expected", 6 * 40); NUM("rows_fixed", rows_after_fix); NUM("rows_replay", rows_after_replay); NUM("rows_append", rows_append)
assert states3["publish"] == "ok" and rows_after_fix == 240 == rows_after_replay and rows_append == 80
```
<!--output-->
```text
NUM rows_expected 240
NUM rows_fixed 240
NUM rows_replay 240
NUM rows_append 80
```

After the correction, the published table contains 240 rows (6 days × 40 customers = 240, as expected); **replaying the six days** changes nothing (240 rows). By contrast, publishing day 0 alone twice by appending gives 80 rows for 40 customers: each retry would have **duplicated** the data. This is why we design tasks to be idempotent **before** handing them over to an orchestrator.

```python hide
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.9), gridspec_kw={"width_ratios": [1.0, 1.15]})
a.set_xlim(0, 6); a.set_ylim(0, 5); a.axis("off")
pos = {"extract": (1.0, 2.5), "validate": (2.3, 2.5), "score": (3.6, 2.5), "publish": (4.9, 2.5)}
colors = {"ok": AQUA, "failed": RED, "skipped": MUTED}
for t, (x, y) in pos.items():
    e = states[3][t]
    box(a, x, y, 1.05, 0.9, t, colors[e], size=8.5, filled=(e != "skipped"))
    a.text(x, y - 0.75, e, ha="center", fontsize=8, color=colors[e])
for (t1, p1), (t2, p2) in zip(list(pos.items())[:-1], list(pos.items())[1:]):
    arrow(a, (p1[0] + 0.53, p1[1]), (p2[0] - 0.53, p2[1]))
a.set_title("Day 3: the validation fails, the rest is skipped", fontsize=10)
tasks = ["extract", "validate", "score", "publish"]
for j in range(6):
    for k, t in enumerate(tasks):
        e = states[j][t]
        b.add_patch(plt.Rectangle((j, 3 - k), 0.92, 0.88, color=colors[e], alpha=0.85 if e != "skipped" else 0.35))
        n_att = int(n_attempts.get((j, t), 0))
        if n_att > 1:
            b.text(j + 0.46, 3 - k + 0.44, f"{n_att} attempts", ha="center", va="center", fontsize=8, color="white")
b.set_xlim(0, 6); b.set_ylim(0, 4); b.set_xticks(np.arange(6) + 0.46); b.set_xticklabels([f"day {j}" for j in range(6)], fontsize=8.5)
b.set_yticks(3 - np.arange(4) + 0.44); b.set_yticklabels(tasks, fontsize=9)
b.set_title("Final state of each task (green: ok; red: failed; gray: skipped)", fontsize=9.5)
for s in ("top", "right", "left", "bottom"):
    b.spines[s].set_visible(False)
b.tick_params(length=0); b.grid(False)
fig.tight_layout(); style.save(fig, "ch04-orchestration.png")
```
<!--output-->
```text
figure: ch04-orchestration.png
```

![Left: the graph of day 3, where the validation failed and the next two tasks are skipped. Right: the final state of each task for the first six days (the number of attempts is shown when it is greater than one), before the correction.](figures/ch04-orchestration.png)

### The real tools

In a real project, we do not write our own orchestrator; we declare the same graph in a tool. Here is the same scoring in **Airflow** and in **Prefect**, **not executed** (these libraries are not installed on the machine that produced this book): their interfaces evolve from one major version to the next, so **check the documentation** of the version you use.

```python noexec
# Airflow: not executed (do not copy as is: the API varies with the version)
from airflow.decorators import dag, task
from datetime import datetime

@dag(schedule="@daily", start_date=datetime(2026, 1, 1), catchup=True,
     default_args={"retries": 2})
def daily_scoring():
    @task
    def extract(ds=None): ...          # ds: the logical day, supplied by Airflow
    @task
    def validate(ds=None): ...
    extract() >> validate()            # ">>": "validate depends on extract"

daily_scoring()
```

```python noexec
# Prefect: not executed
from prefect import flow, task

@task(retries=2, retry_delay_seconds=30)
def extract(day): ...

@flow
def daily_scoring(day):
    extract(day)
```

Airflow's `catchup=True` parameter is the backfill: if the graph is activated with a start date in the past, it launches a run for **each missed day**. Another tool, **dbt**, orchestrates SQL transformations: each model is a query, and the dependencies are declared by the `ref` function; from them dbt deduces the graph, the order and the data tests (non-null column, unique values).

```sql noexec
-- dbt model "daily_scores": not executed
select c.customer_id, s.proba, s.day
from {{ ref('valid_customers') }} c
join {{ ref('raw_scores') }} s using (customer_id)
```

> 🧭 **In practice.** We do not choose an orchestrator for its features but for **what we know how to operate**. For a single daily pipeline, a simple scheduled job (`cron`) with logs and an alert on the exit code is enough, and will be more reliable than a heavy system that is poorly administered. The orchestrator becomes useful when **dependencies** multiply, when we have to **backfill** days, or when several teams share data. And the orchestrator itself must be **monitored**: a scheduler that has stopped without anyone knowing produces the worst of incidents, the one where nothing runs and nothing raises an alert.

> 📒 **Practice.** The workbook has you orchestrate a training pipeline with retries and backfill (application 4.5) and make idempotent a task that duplicates its outputs (exercise 4.6).
