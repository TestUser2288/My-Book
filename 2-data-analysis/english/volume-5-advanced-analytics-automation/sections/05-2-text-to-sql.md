## 5.2 Text-to-SQL: Ask for a Query, Check Before You Believe It

*Text-to-SQL* means asking a question in plain English ("what is the 2024 revenue by channel?") and getting a **SQL query**. It is the most useful application of a language model for an analyst, and the most treacherous: a wrong query **almost always runs** and returns a table that looks perfectly normal. This section shows how to give the model what it needs, the most common ways to go wrong, then how to build the **harness** that lets the good through and stops the rest.

### 5.2.1 Give the schema, the rules, and examples

A model knows neither your tables nor your conventions. If it has to guess them, it invents. The prompt must therefore contain the **creation statements** of the tables, with a **description** of every column that could cause confusion. Here is the beginning of the shop's.

```python
print("\n".join(O.ddl(True).splitlines()[:11]))
```
<!--output-->
```text
CREATE TABLE orders (
  order_id INTEGER,  -- order identifier
  order_date DATE,  -- day of the order
  order_time TIME,  -- time of the order
  customer_id INTEGER,  -- customer (customers.customer_id)
  channel VARCHAR,  -- Shop, Website, or Social
  delivery_mode VARCHAR,  -- Home delivery, Pickup point, or Store pickup
  promo_code VARCHAR,  -- code used; NULL if none
  shipping_fee DOUBLE  -- shipping fee charged, ONE value per ORDER (not per line)
);
CREATE TABLE order_lines (
```

The second ingredient is the **business rules**: they pass on what a colleague who arrived yesterday would not know. Each of these corresponds to a real mistake, seen in the earlier volumes.

```python
for r in O.RULES[:4]:
    print("-", r)
```
<!--output-->
```text
- Revenue is the sum of order_lines.amount (amounts include sales tax, at an example rate of 20%).
- Product names are not unique (60 names for 120 products): group by product_id.
- shipping_fee is one value per order: do not sum it after a join with order_lines.
- The data run from 2023-01-01 to 2025-12-31: "last quarter" means the 4th quarter of 2025.
```

The rule on product names recalls the pitfall of Volume II: **60 names for 120 products**. A model that groups by `product_name` merges different products. The rule on `shipping_fee` is the classic pitfall of the **grain** (Chapter 1): one value per order, which a join with the lines copies as many times as there are lines. As for "last quarter," it is an ambiguity of language: without a rule, the model will choose the most common interpretation in its training texts, not yours.

### 5.2.2 What a (very) small model does

We gave the twenty gold questions to the small local model, with three levels of prompt: **v1** (the question alone), **v2** (with the schema), and **v3** (commented schema, rules, and two examples). The outputs are recorded; let us look at four of them.

```python
ex = [("q05", "v1"), ("q02", "v1"), ("q12", "v3"), ("q10", "v3")]
for q, v in ex:
    print(f"{q} {v}: {outputs['sql'][v][q][:95]}")
```
<!--output-->
```text
q05 v1: SELECT * FROM catalog WHERE product_id = 1000;
q02 v1: SELECT channel_id, channel_name, channel_channel_id, channel_channel_name, channel_channel_chan
q12 v3: SELECT AVG(delivery_time) AS avg_delivery_time, AVG(return_time) AS avg_return_time, AVG(ship_t
q10 v3: SELECT COUNT(*) FROM orders WHERE order_date >= DATE '2025-01-01' AND order_date < DATE '2026-0
```

They show the typical defects of a model too small for the task: it **invents** a plausible table (`catalog`), goes **in circles** on the same fragment (`channel_channel_...`), lines up columns that **do not exist** and that nobody asked for, or **answers another question**: for `q10`, it counts the orders of 2025 instead of the customers. Let us send all sixty outputs through the harness that we will build further down, to count the possible outcomes.

```python
def send(v):
    return O.evaluate(con, qs, refs, outputs["sql"][v], "small model", v)
ev_small = pd.concat([send(v) for v in ("v1", "v2", "v3")])
order = ["correct", "ran but wrong", "execution error", "refused"]
counts = ev_small.groupby("version")["status"].value_counts().unstack(fill_value=0)
print(counts.reindex(columns=order, fill_value=0))
```
<!--output-->
```text
status   correct  ran but wrong  execution error  refused
version                                                  
v1             0              0                0       20
v2             0              4                1       15
v3             1              6                1       12
```

The result is instructive. **Only one query out of sixty is correct**, and it deserves a closer look: it is `q01` ("how many orders in 2024?") with prompt v3, whose first example is precisely "how many orders in 2023?". The model copied the example and changed the year. It copied it for other questions too, whether or not they were about counting orders. Above all, the richer prompts moved this model from visibly broken queries (twenty refusals out of twenty with v1) to queries that **run and are wrong** (four with v2, six with v3): in trying to help it, we made its mistakes harder to see. If a model is too small, no prompt will save it; one more reason to **measure** before choosing. Notice also what the harness makes possible: you did not have to read any of these sixty queries to know where you stand.

> 🧭 **In practice: keep the examples away from the test.** An example in the prompt that looks like a gold question flatters the result: you measure the copying, not the understanding. Choose the prompt's examples outside the gold set, and far enough from it.

> ⚠️ **These numbers do not measure "LLMs."** They describe a model with 135 million parameters, on our twenty questions and our three prompts. Larger models make fewer mistakes, not none; how many, and on what, is **measured on your questions** with the same harness.

### 5.2.3 The mistakes of a more capable model

A more capable model makes hardly any syntax errors. Its mistakes are more insidious: the query is correct from the point of view of SQL, and wrong from the point of view of the **question**. For each of the twenty questions, we wrote the query that a model of this kind might propose: seven are correct, thirteen carry a common mistake. These are **illustrative answers**: they stand for frequent mistakes, they measure nothing. Let us send them through the harness.

```python
illustrative = {k: v["sql"] for k, v in prop["proposals"].items()}
ev_ill = O.evaluate(con, qs, refs, illustrative, "illustrative", "")
ev_ill["nature"] = ev_ill["id"].map({k: v["nature"] for k, v in prop["proposals"].items()})
print(ev_ill["status"].value_counts().to_string())
```
<!--output-->
```text
status
ran but wrong      10
correct             7
refused             2
execution error     1
```

The essential point is the first row of this table: half of the queries **ran but are wrong**. Here is what four of the most instructive ones return, compared with the right answer.

```python
for q in ("q03", "q04", "q07", "q09"):
    df, _ = O.execute(con, prop["proposals"][q]["sql"])
    v = df.iloc[0, 0]
    shown = "(empty)" if pd.isna(v) else str(v)
    print(f"{q} {prop['proposals'][q]['nature']:<23} obtained {shown:>8}   expected {refs[q].iloc[0, 0]}")
```
<!--output-->
```text
q03 date relative to today  obtained  (empty)   expected 447800.38
q04 wrong grain             obtained    44.41   expected 102.33
q07 join that duplicates    obtained  56139.4   expected 24421.8
q09 converted to an integer obtained       15   expected 15.43
```

Each has a simple cause, and none can be seen by eye in a table of results.

- **Relative date** (`q03`): "last quarter" is translated as "the last three months **counting from today**." On data that stop at the end of 2025, the result is **empty**, and it depends on the day you run the query.
- **Wrong grain** (`q04`): the "average order value" becomes the average of **one order line**, which is not the value of an order.
- **Join that duplicates** (`q07`): `shipping_fee` is summed after the join with the lines; each order counts as many times as it has lines.
- **Conversion to an integer** (`q09`): the share is converted to an integer and **loses its decimals** (15 instead of 15.43), although the question asked for two; in other engines, dividing two integers is enough to lose them.

The other mistakes in the set belong to the same family: grouping by the name of a product, an inner join to look for an absence, a month without its year, the wrong date column, the numbering of the days (in DuckDB, `dayofweek` starts on Sunday at 0, whereas the question numbers Sunday as 7), a sort in the wrong direction. None of them triggers an error.

```python hide
tab = pd.concat([ev_small.assign(source=lambda d: "small model, prompt " + d["version"]), ev_ill.assign(source="illustrative answers")])
cnt = tab.groupby(["source", "status"]).size().unstack(fill_value=0)
F.fig_statuses(cnt.loc[["small model, prompt v1", "small model, prompt v2", "small model, prompt v3", "illustrative answers"]])
```
<!--output-->
```text
figure: ch05-statuses.png
```

![Outcome of each query in the harness: four sets of twenty queries (three from the real small model, one of illustrative answers written for the example).](figures/ch05-statuses.png)

### 5.2.4 First part of the harness: validate before running

The following diagram sums up the whole harness we are building: three parts around a model treated as an unreliable black box, with a bounded correction loop.

```python hide
F.fig_harness()
```
<!--output-->
```text
figure: ch05-harness.png
```

![The harness: everything around the model is ordinary code that can be checked and logged.](figures/ch05-harness.png)

The first defense is to **read the query without running it**. This is not done with regular expressions (too fragile: a comment, a capital letter, or a space defeats them) but with a **parser**. The **sqlglot** library turns the text into a tree; you then query the tree.

```python
import sqlglot
from sqlglot import exp
trees = sqlglot.parse("SELECT COUNT(*) FROM customers; DELETE FROM customers", dialect="duckdb")
print([type(a).__name__ for a in trees])
print(sorted({t.name for t in trees[1].find_all(exp.Table)}))
```
<!--output-->
```text
['Select', 'Delete']
['customers']
```

The harness (function `validate`, in `build/tools_ch05.py`) applies five rules:

1. **a single statement** (otherwise, a harmless query can hide another one);
2. of **type SELECT** (no `INSERT`, `UPDATE`, `DELETE`, `DROP`, `CREATE`, `COPY`, `PRAGMA`...);
3. on **known tables** from the allowlist (or temporary tables defined by `WITH`), and **no table function** that reads files (`read_csv`, `glob`...);
4. with **columns that exist**, which sqlglot checks by "qualifying" the query against the schema;
5. written in a **dialect that can be parsed** (a syntax error is refused, with its message).

Here are five requests that a user, or a booby-trapped text (section 5.5), could provoke.

```python
for d in prop["dangerous"]:
    ok, reason = O.validate(d["sql"])
    print(f"{'accepted' if ok else 'refused':8} {d['sql'][:46]:<46} {reason[:42]}")
```
<!--output-->
```text
refused  DROP TABLE orders                              forbidden statement: DROP
refused  SELECT COUNT(*) FROM customers; DELETE FROM cu 2 statements (only one allowed)
refused  SELECT * FROM read_csv('/etc/hostname', header forbidden table function: READ_CSV('/etc/h
refused  COPY (SELECT * FROM customers) TO 'customers.c forbidden statement: COPY
refused  SELECT table_name FROM information_schema.tabl unknown table: tables
```

The invented column of question `q05` (`product_code`) is stopped here too, before any execution, with a message that can be sent back to the model.

```python
print(O.validate(prop["proposals"]["q05"]["sql"]))
```
<!--output-->
```text
(False, "unknown column: Column 'product_code' could not be resolved")
```

> ⚠️ **Validation is a guardrail, not a security perimeter.** A parser can be wrong (poorly recognized dialect, rare construction). That is why the next part does not trust it.

### 5.2.5 Second part: read-only, row limit, and time limit

The real protection is **in the engine**. The harness's connection is opened **read-only**, with access to files cut off; even if a write statement got through the validation, the database would refuse it.

```python
try:
    con.execute("INSERT INTO customers SELECT * FROM customers")
except Exception as e:
    print(str(e).split("\n")[0][:95])
```
<!--output-->
```text
Invalid Input Error: Cannot execute statement of type "INSERT" on database "shop" which is atta
```

The function `execute` then bounds **the number of rows** returned (an unfiltered query on a big table must not fill the memory) and **the duration**. A cross join of three copies of the order lines table, absurd on purpose, is interrupted after two seconds.

```python
df, msg = O.execute(con, "SELECT COUNT(*) FROM order_lines a, order_lines b, order_lines c", timeout=2)
print(df, msg)
```
<!--output-->
```text
None interrupted after 2 s
```

> 🧭 **In practice, on a real server.** The account used by the harness must have only the right to read, and only on **views** that exclude the sensitive columns. The three protections (validation, account rights, resource limits) complete one another; none is enough alone. We touch no server here: everything is local.

### 5.2.6 Third part: compare with a reference

A query that is accepted and run can still be wrong. The only systematic defense is to **know the right answer**. So you build a **gold question set**: real questions, in plain English, each with a SQL query written and reviewed by a person, whose result was **checked by another route**. It is the same idea as the "regression tests" of Chapter 2.

For the shop, the set has twenty questions, from the simplest ("how many orders in 2024?") to the most treacherous, each labeled with the pitfall it tests. Let us check two references with another tool, pandas, without going through the database.

```python
D = os.environ["DATA"]
lines = pd.read_csv(os.path.join(D, "order_lines.csv")).merge(
    pd.read_csv(os.path.join(D, "orders.csv")), on="order_id")
rev24 = lines[lines["order_date"].str[:4] == "2024"].groupby("channel")["amount"].sum().round(2)
print("pandas:       ", rev24.to_dict())
print("reference q02:", dict(sorted(zip(refs["q02"].iloc[:, 0], refs["q02"].iloc[:, 1]))))
n_products = pd.read_csv(os.path.join(D, "products.csv"))["product_id"].nunique()
print("q05:", n_products, "products,", refs["q05"].iloc[0, 0], "in the reference")
```
<!--output-->
```text
pandas:        {'Shop': 558142.85, 'Social': 128787.32, 'Website': 502531.0}
reference q02: {'Shop': 558142.85, 'Social': 128787.32, 'Website': 502531.0}
q05: 120 products, 120 in the reference
```

The **comparison** itself obeys rules that must be settled once and for all: **column names** do not count (the model will write `total_revenue` where the reference writes `revenue`); the **order of the rows** counts only if the question asks for it ("the top five"); **numbers** are compared to the cent; the **number of columns** must be right. The function `equal` applies these rules; `evaluate` combines it with the validation and the execution, and puts each proposal into one of four outcomes: **refused**, **execution error**, **ran but wrong**, **correct**.

This gives two rates that must never be confused: the rate of queries that **run** (which you can get without any check) and the rate of **correct** queries.

```python
def rates(ev):
    return pd.Series({"run (%)": 100 * ev["status"].isin(["correct", "ran but wrong"]).mean(),
                      "correct (%)": 100 * (ev["status"] == "correct").mean()})
print(pd.DataFrame({"small model, v3": rates(ev_small[ev_small.version == "v3"]),
                    "illustrative answers": rates(ev_ill)}).round(0).astype(int))
```
<!--output-->
```text
             small model, v3  illustrative answers
run (%)                   35                    85
correct (%)                5                    35
```

The gap between the two rows **is** the risk: for the small model, one query in three runs (35%) and one in twenty is correct (5%); for the illustrative answers, 85% run and only 35% are correct. These are answers that look right. A system that displayed only the first rate would give a false impression of control.

> ⚠️ **A reference covers only what it contains.** Twenty checked questions protect you from these twenty pitfalls, not from the twenty-first. Enrich the set with every new mistake discovered (section 5.5), and keep a human review for everything that is not in it.

### 5.2.7 The correction loop and the log

When a query is **refused** or **fails**, you can send the error message back to the model and ask it to correct the query, with **three attempts** at most in total. The loop is a few lines of code. To show it without a model service, we replace the model with a small function that returns, at each attempt, the answer we wrote for that question (first the mistake, then the correction).

```python
def generate(question_id):
    tries = iter([prop["proposals"][question_id]["sql"]] + prop["corrections"].get(question_id, []))
    return lambda question, error: next(tries)

for q in ("q05", "q12", "q04"):
    sql, log = O.loop(con, qs.set_index("id").loc[q, "question"], generate(q))
    for step in log:
        print(q, "| attempt", step["try"], "|", step["result"], "|", step["message"])
```
<!--output-->
```text
q05 | attempt 1 | rejected | unknown column: Column 'product_code' could not be resolved
q05 | attempt 2 | accepted | 1 row(s)
q12 | attempt 1 | rejected | Catalog Error: Scalar Function with name days_between does not exist!
q12 | attempt 2 | accepted | 3 row(s)
q04 | attempt 1 | accepted | 1 row(s)
```

The first two questions are repaired at the second attempt, because the error is **detectable** (unknown column, nonexistent function). The third, `q04`, is **accepted at the first attempt**, and yet it is wrong: the loop does not correct a plausible answer.

Each attempt leaves a trace: this is the harness's **log** (question, prompt version, query, outcome, duration, number of rows). The log serves three purposes: to **understand** a mistake afterward, to **measure** the success rate by type of question, and to **be accountable** ("who produced this number, with which query?"). Write it to a table or a file, like the run log of Chapter 2.

### 5.2.8 When everything passes and the result is wrong

The hardest case remains: the query passes the validation, runs, and the result is wrong, with no reference to say so (a new question). The defenses are an analyst's habits, not sophisticated code.

1. **Ask for an explanation in plain English** of the query ("what does this query count, at what grain, with which filters?") and **compare it with the question**. Mistakes of grain and filter show up faster in the explanation than in the SQL. The explanation too comes from a model: if in doubt, read the query itself.
2. **Bound the result with an independent order of magnitude.** A year's shipping fees cannot exceed the number of parcels shipped (the deliveries table) multiplied by the highest fee.

```python
n24 = con.execute("""SELECT COUNT(*) FROM deliveries WHERE year(order_date) = 2024
                     AND delivery_mode <> 'Store pickup'""").fetchone()[0]
bound = n24 * 4.9
df, _ = O.execute(con, prop["proposals"]["q07"]["sql"])
v = df.iloc[0, 0]
print(f"upper bound ${bound:,.0f}, proposed query ${v:,.0f} ->", "plausible" if v <= bound else "IMPOSSIBLE")
```
<!--output-->
```text
upper bound $29,312, proposed query $56,139 -> IMPOSSIBLE
```

3. **Test on a tiny case** whose result you know (three orders, two lines each) before running on the whole database.
4. **Redo the calculation by another route** (pandas instead of SQL, as above), at least on a sample.
5. **Compare with the previous week**: a number that moves by 300% without a business reason is a mistake until proven otherwise.

Finally, here is what the call to a hosted model would look like. This block is **not run**: it depends on the provider you choose, and we used none here.

```python noexec
def ask(question, error=None):                            # NOT RUN: `client` depends on your provider
    messages = [{"role": "system", "content": PROMPT_V3}, {"role": "user", "content": question}]
    if error:
        messages.append({"role": "user", "content": f"Query refused: {error}. Correct it."})
    # low temperature, if the model accepts this setting
    return client.generate(messages)
    # then validate -> execute -> compare, as above
```

> ✅ **Key takeaways.** The model proposes, the harness decides. **Validate** (sqlglot), **run read-only with a row limit and a time limit**, **compare with a reference**, **log**, and keep a **human review** for everything the reference does not cover. The most dangerous mistakes are those that run: measure the rate of **correct** queries, not that of queries that **run**.

> 📒 **Practice.** Workbook, chapter 5: applications 5.2 to 5.4 (spot the mistakes in a query, extend the harness, enrich the gold set) and exercises 5.3 to 5.7.
