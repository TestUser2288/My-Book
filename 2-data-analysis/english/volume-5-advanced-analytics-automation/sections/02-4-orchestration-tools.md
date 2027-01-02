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

```python noexec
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

```sql noexec
-- models/revenue_month.sql
{{ config(materialized='table') }}
select strftime(order_date, '%Y-%m') as month, channel, sum(amount) as revenue_with_tax
from {{ ref('stg_lines') }}
group by 1, 2
```

```yaml noexec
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

```python hide-code
calls = []
def action(name, failure=False):
    def do():
        calls.append(name)
        if failure:
            raise RuntimeError("warehouse locked")
    return do

actions = {t: action(t) for t in GRAPH} | {"load": action("load", failure=True)}
state1 = run_graph(GRAPH, actions)
print("run:", calls, "\nstate:", state1)
```
<!--output-->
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

```python hide
positions = {"find": (0, 0.5), "extract": (2, 0.5), "transform": (4, 0.5), "quarantine": (6, -0.5), "load": (6, 1.0), "check": (8, 1.0), "publish": (10, 1.0)}
P.fig_graph(GRAPH, state1, "ch02-graph-failure.png", positions, "After the load failed: ✓ finished, ✗ failed, – skipped (an earlier task failed)")
```
<!--output-->
```text
figure: ch02-graph-failure.png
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

```python hide
model_graph = {"stg_lines": {"fact_line"}, "revenue_day": {"stg_lines"}, "revenue_month": {"revenue_day"}, "category_month": {"stg_lines", "dim_product"}, "fact_line": set(), "dim_product": set()}
pos_m = {"fact_line": (0, 0.6), "dim_product": (0, -0.7), "stg_lines": (2, 0.6), "revenue_day": (4, 1.0), "revenue_month": (6, 1.0), "category_month": (6, -0.4)}
P.fig_graph(model_graph, {"fact_line": "ok", "dim_product": "ok"}, "ch02-model-lineage.png", pos_m, "The lineage of the four models (✓: tables of the warehouse)", width=9.6, height=3.4)
```
<!--output-->
```text
figure: ch02-model-lineage.png
```

![The lineage of the four models: the blue models are computed from the warehouse tables (green). The graph is deduced from the `ref()` references written in the SQL. Drawn diagram.](figures/ch02-model-lineage.png)

That leaves the **tests**. Two are enough to understand: "no duplicate key" and "no empty value". Let us apply them to the models, then to a **faulty** model which, because of a mistake in a union, takes the rows of the `Website` channel twice.

```python hide-code
TESTS = {"revenue_month": ["unique:month,channel", "not_null:revenue_with_tax"], "category_month": ["unique:month,category"]}
for model, tests in TESTS.items():
    print(model, {t: P.test_model(wh3, model, t) for t in tests})
wh3.execute("CREATE OR REPLACE VIEW stg_wrong AS SELECT * FROM fact_line UNION ALL SELECT * FROM fact_line WHERE channel = 'Website'")
print("stg_wrong", {"unique:line_id": P.test_model(wh3, "stg_wrong", "unique:line_id")})
```
<!--output-->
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
