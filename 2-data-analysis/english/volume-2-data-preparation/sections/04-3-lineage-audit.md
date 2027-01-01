## 4.3 ➕ Going further: data lineage and audit trails

> 🧭 **Supplementary section.** It extends the documentation of a dataset and of a cleaning with the question every reader of a report asks: **where does this number come from?** It shows how to draw the chain of dependencies (the **lineage**), prove that a file has not changed (**fingerprints**), keep an **audit log**, and **replay** a result from the raw files. Nothing here is needed for the rest of the volume.

### 4.3.1 Where does this number come from?

**Data lineage** is the map of dependencies: which source feeds which table, which query produces which result, which chart rests on which table. We ask it two questions, one in each direction.

- **Upstream**: *where does this number come from?* We go back from the result to its sources. This is the question of the auditor, of the colleague in accounting, of the owner who has doubts.
- **Downstream**: *if this file changes, what is affected?* We go down from the source to its deliverables. This is the question of the analyst who is about to modify a table and wants to know what might break: **impact analysis**.

Without lineage, these two questions are settled by hand, by searching through folders and asking colleagues: slow, incomplete, and above all impossible to **verify**. With lineage, even a simple one, they are settled in one line.

### 4.3.2 A hand-written lineage, at file level

You do not need software to begin. A lineage is a **dictionary**: for each item, the list of the items it depends on. Here is the one for the fourth-quarter summary (the one from the Volume I project): four source tables, three processing steps, a summary table, a chart, and the message to the owner.

```python
L = T.Lineage()
for name in ["orders", "order_lines", "products", "returns"]:
    L.add(name, "source")
L.add("revenue_by_channel.sql", "query", ["orders", "order_lines"])
L.add("margin.py", "script", ["order_lines", "products"])
L.add("return_rate.sql", "query", ["order_lines", "returns", "orders"])
L.add("summary_q4.csv", "table", ["revenue_by_channel.sql", "margin.py", "return_rate.sql"])
L.add("chart_q4.png", "output", ["summary_q4.csv"])
L.add("message_owner.md", "output", ["summary_q4.csv", "chart_q4.png"])
print("upstream of the message:", L.upstream("message_owner.md"))
print("sources of the message:", L.sources("message_owner.md"))
print("if `products` changes:", L.downstream("products"))
```
<!--output-->
```text
upstream of the message: ['chart_q4.png', 'margin.py', 'order_lines', 'orders', 'products', 'return_rate.sql', 'returns', 'revenue_by_channel.sql', 'summary_q4.csv']
sources of the message: ['order_lines', 'orders', 'products', 'returns']
if `products` changes: ['chart_q4.png', 'margin.py', 'message_owner.md', 'summary_q4.csv']
```

The first answer says that the message depends, directly or not, on **nine items**; the second, that everything rests on **four sources**; the third, that modifying the `products` table affects **four items**, including the message itself. This last answer is the **impact analysis**: before correcting a price in `products`, we already know what to run again and whom to warn. The graph below shows the same thing; the items that do not depend on `products` are faded.

```python hide
F4.table_lineage(L, highlight=["products"] + L.downstream("products"))
```
<!--output-->
```text
figure: ch04-table-lineage.png
```

![Lineage of the fourth-quarter summary: from left to right, the sources (gray), the SQL (blue) and Python (violet) processing steps, the summary table (green), the chart and the message (orange). The items that depend on the products table are in full color, the others are faded.](figures/ch04-table-lineage.png)

> 💡 **Intuition.** Lineage is a **plumbing plan**: you open it only when a leak appears or when you want to change a pipe. The moment you need it is precisely the moment you have no time to reconstruct it: it has to be drawn beforehand.

### 4.3.3 Column lineage

File lineage answers "which file?". To know **which column** and **which calculation**, we have to go down one level: **column lineage**. It answers questions such as: "what exactly has to change for the summary's average order value to change?".

```python
C = T.Lineage()
for c in ["quantity", "unit_price", "discount_pct", "channel", "order_date", "order_id"]:
    C.add(c, "source")
C.add("amount", "table", ["quantity", "unit_price", "discount_pct"])
C.add("revenue_q4_channel", "table", ["amount", "channel", "order_date"])
C.add("order_count_q4", "table", ["order_id", "channel", "order_date"])
C.add("average_order", "output", ["revenue_q4_channel", "order_count_q4"])
print("source columns of the average order value:", C.sources("average_order"))
print("what depends on `discount_pct`:", C.downstream("discount_pct"))
```
<!--output-->
```text
source columns of the average order value: ['channel', 'discount_pct', 'order_date', 'order_id', 'quantity', 'unit_price']
what depends on `discount_pct`: ['amount', 'average_order', 'revenue_q4_channel']
```

The average order value depends on **six source columns**. If the platform changes the unit of `unit_price` (cents instead of dollars), the graph shows at a glance that `amount`, `revenue_q4_channel`, and `average_order` are affected, whereas `order_count_q4` is not. This is just like the change of units of the total in the website's export, in September (see the volume's data): a column lineage would have pointed to the calculations to check.

```python hide
F4.column_lineage(C, highlight=["discount_pct"] + C.downstream("discount_pct"))
```
<!--output-->
```text
figure: ch04-column-lineage.png
```

![Column lineage of the average order value: six source columns (gray), three calculated columns (green), the final indicator (orange). In full color: what depends on the discount.](figures/ch04-column-lineage.png)

> 🧭 **In practice.** The column lineage of a large warehouse is not drawn by hand: it is **deduced** from the queries (by reading the `SELECT` statements) or declared in the transformation tools. At the scale of one analysis, a twenty-line Python dictionary, kept up to date in the project folder, is quite enough, and better than a tool that nobody maintains.

> 📒 **Practice.** Workbook, chapter 4: application 4.6, exercise 4.10.

### 4.3.4 Proving that an input has not changed: fingerprints

Lineage says **which file** feeds a number. It does not say whether that file is **the same** as last year's. Someone may have replaced it, corrected it, or exported it again. To **prove** it, we calculate a **fingerprint**: a string of characters, of fixed length, calculated from **the entire contents** of the file by a hash function (here SHA-256). Its essential property: the same contents **always** give the same fingerprint; contents that differ, even by a single character, in practice give a **completely different** one.

```python
for name in ["orders.csv", "order_lines.csv", "customers.csv"]:
    print(f"{name:22s} {T.fingerprint_file(os.path.join(T.data_dir(), name))[:16]}")
copy = os.path.join(TMP4, "orders_copy.csv")
with open(os.path.join(T.data_dir(), "orders.csv"), encoding="utf-8") as f:
    contents = f.read().replace("Website", "Websitf", 1)             # a single character modified, only once
open(copy, "w", encoding="utf-8").write(contents)
print(f"{'modified copy':22s} {T.fingerprint_file(copy)[:16]}")
```
<!--output-->
```text
orders.csv             3a0246aaa4696061
order_lines.csv        b3c8a4c60bd63f0d
customers.csv          93b787df1305fae7
modified copy          4ccf1b920eda11fb
```

A file of 36,395 orders in which **a single character** has changed has an entirely different fingerprint. We keep this fingerprint with the file's sheet: the day we replay the analysis, we recalculate the fingerprint, and we know **without opening anything** whether we are starting from the same file.

> ⚠️ **Pitfall.** A fingerprint proves that the file is **identical**, not that it is **right**. A wrong file copied as is keeps the same fingerprint. The fingerprint answers "is this really the file I documented?", never "is this file correct?". The second question belongs to the dictionary and to the quality checks (chapter 3).

### 4.3.5 The audit log: who, when, what

Lineage says where a number comes from; the audit log says **what happened**: who received which file, who transformed it, who approved it, on what date. It is a text file to which we **append** a line at each event, and in which we **never** modify one. This rule (append, never rewrite) is what gives it its value: a log that can be touched up no longer proves anything.

```python
audit = os.path.join(TMP4, "audit.jsonl")
T.record(audit, "2026-01-05 09:12", "analyst", "receipt", "crm_customers_v1.csv", T.fingerprint_df(crm))
T.record(audit, "2026-01-05 09:40", "analyst", "cleaning", "crm_clean_v1.csv", T.fingerprint_df(clean))
T.record(audit, "2026-01-06 14:05", "owner", "approval", "crm_clean_v1.csv", T.fingerprint_df(clean))
print(T.read_audit(audit).to_string(index=False))
```
<!--output-->
```text
            when     who   action                 item  fingerprint
2026-01-05 09:12 analyst  receipt crm_customers_v1.csv 6b9a2cebb28b
2026-01-05 09:40 analyst cleaning     crm_clean_v1.csv 4b3aa97529de
2026-01-06 14:05   owner approval     crm_clean_v1.csv 4b3aa97529de
```

The story reads at a glance: the analyst received the raw CRM (fingerprint `6b9a...`), transformed it into a clean file (fingerprint `4b3a...`), and the owner **approved exactly that file**, since its fingerprint is the same. If someone modifies the clean file the next day, its fingerprint will change and the approval will no longer apply to the file in circulation. That simple sentence is what an audit asks for.

Four rules make an audit log useful: **append only**; record **who, when, what, on which item, with which fingerprint**; note **approvals** as well as modifications; never put personal data in it (it holds **file names** and fingerprints, not their contents).

> 📒 **Practice.** Workbook, chapter 4: application 4.7, exercise 4.11.

### 4.3.6 Versioning data, without heavy tools

Version control tools (Git) suit code, not large data files. At the scale of one analysis, three light practices are enough.

1. **One folder per delivery**, dated: `input/2025-12-31/`, `input/2026-03-31/`. A file is never replaced: a folder is added.
2. **A manifest**: a small file that lists, for each delivery folder, the files and their fingerprints. It is versioned with the code.
3. **A check on opening**: the program compares the fingerprints of the files it is about to read with those in the manifest, and stops if there is a difference.

```python
manifest = {name: T.fingerprint_file(os.path.join(T.data_dir(), name))[:12] for name in ["orders.csv", "order_lines.csv"]}
path = os.path.join(TMP4, "MANIFEST_2025-12-31.json")
json.dump(manifest, open(path, "w"), indent=1)
print(open(path).read())
```
<!--output-->
```text
{
 "orders.csv": "3a0246aaa469",
 "order_lines.csv": "b3c8a4c60bd6"
}
```

This small manifest is the **identity card of a delivery**. It weighs a few bytes, opens in any editor, and is enough to answer the question "are we starting from the same files?". For very large volumes or many files, specialized data versioning tools exist; they use the same idea (one fingerprint per file, one description file versioned with the code).

### 4.3.7 Existing tools (not run)

Everything we have just done by hand, tools do at the scale of a company. We do not install them here: this is what they bring, **without claiming to have run them**.

- **Data catalogs** gather, for all of a company's datasets, their sheet, their dictionary, their owner, and their sensitivity, with a search function. They replace "the shared spreadsheet that nobody can find".
- **SQL-based transformation tools** (dbt is the best known) declare the dependencies between tables in the queries themselves, **deduce** the lineage graph from them, and **publish** a documentation site. They also let you write the tests (allowed values, no empty cells, uniqueness) next to the description of the column.
- **Open lineage standards** (OpenLineage, for example) describe how a processing tool reports "I read this, I produced that", so that the graphs of several tools fit together.

As an example of what you write in them, here is the dictionary of one column with its tests, in dbt's syntax (not run here; this is the form for version 1.10.5 and later: older projects write `tests:` and have no `arguments` level, so **check the documentation of your version**).

```yaml noexec
version: 2
models:
  - name: summary_q4
    description: Fourth-quarter summary by channel (revenue with tax, after discounts)
    columns:
      - name: channel
        description: Sales channel
        data_tests:
          - not_null
          - accepted_values:
              arguments:
                values: [Shop, Website, Social]
```

> 🧭 **In practice.** A lineage tool is only worth something if it is **kept up to date** by the people who produce the data. Before adopting one, start with a Python dictionary and a manifest: if you manage to keep them up to date for six months, you will know what you expect from a tool.

### 4.3.8 Mini-project: replaying a number from the raw files

Let us put everything together. The question in the introduction was: *how do we rebuild the website's \$211,434 for the fourth quarter?* If the documentation is good, the answer fits in a dictionary that says **which sources** (with their fingerprints), **which filters**, and **which measure**, and in a function `replay` that carries out this description.

```python
doc = {
    "question": "Revenue with tax, Website channel, fourth quarter of 2025",
    "sources": {"orders": {"file": "orders.csv", "fingerprint": manifest["orders.csv"]},
                "order_lines": {"file": "order_lines.csv", "fingerprint": manifest["order_lines.csv"]}},
    "filters": [("channel", "==", "Website"), ("order_date", ">=", "2025-10-01"), ("order_date", "<=", "2025-12-31")],
    "measure": "amount"}
res = T.replay(doc)
print(res)
```
<!--output-->
```text
{'fingerprints_ok': True, 'value': 211433.79, 'rows': 4911}
```

The documentation gives back **\$211,433.79**, calculated on the 4,911 order lines of the website channel from October 1 to December 31, and confirms that the files read are those of the documented delivery (`fingerprints_ok`). A colleague who reads this dictionary knows **what** to calculate, **on what**, and **how to check** that they are starting from the same files. The four numbers of the introduction (211,434, 176,195, 214,993, and 166,108) can now be told apart by one line of the dictionary: the measure (with or before tax, before or after discounts) or the date filter.

It remains to see what the function does when the documentation and reality **diverge**: we modify the expected fingerprint of the orders file, as if someone had replaced the file.

```python
doc["sources"]["orders"]["fingerprint"] = "000000000000"
print(T.replay(doc)["fingerprints_ok"])
```
<!--output-->
```text
False
```

The calculation still runs, but the flag changes to `False`: we **know** that we are no longer on the documented delivery. This is exactly what we expect of living documentation: it does not guarantee that everything is right, it guarantees that **we will know** when something has changed.

> ✅ **Key takeaways.** **Lineage** gives the map of dependencies, in both directions (**upstream**: where does this number come from; **downstream**: what is affected if this changes), at the level of files and of columns. **Fingerprints** prove that a file has not changed (not that it is right). The **audit log** records who, when, what, and with which fingerprint, by **appending** only. A **manifest** versions a delivery. With these four light tools, a number can be **replayed** from the raw files: the website's fourth-quarter revenue, \$211,433.79, is found again from about ten lines of documentation.

> 📒 **Practice.** Workbook, chapter 4: applications 4.6 to 4.8, exercises 4.10 to 4.12.
