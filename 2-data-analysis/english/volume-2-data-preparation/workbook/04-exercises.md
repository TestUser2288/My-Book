# Chapter 4: Documentation and Data Dictionaries — exercises and applications

> 🧭 This chapter of the workbook extends chapter 4 of the book. The **applications** are small guided studies, to be redone step by step: a dataset sheet, the log of a cleaning, dictionaries, the test of a dictionary, a glossary, a lineage, fingerprints, and the replay of a number from the raw files. The **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ longer) ask you to apply one idea from the book; each refers to the section concerned, and a **solution** follows. The `truth_*.csv` files serve only to **judge** your choices once the work is done.

```python
import os, sys, json, shutil, tempfile
import numpy as np
import pandas as pd

sys.path.insert(0, "build")
import tools_ch04 as T

TMP4C = tempfile.mkdtemp(prefix="doc4c_", dir=os.environ.get("TMPDIR"))
```

## Applications

### Application 4.1 — The sheet of the website export (section 4.1.2)

**Goal.** Fill in the sheet of a dataset you have just received: the export of the website's orders (`site_orders.csv`). We **measure** what the file reveals, we **observe** its defects, then we record them under the heading "known limits".

**Step 1: read without guessing anything, and look at the grain.** We read everything as text and check whether the announced key (`order_ref`) really identifies a row.

```python
so = T.load("site_orders", dtype=str)
print("rows:", len(so), "| columns:", len(so.columns))
print("duplicated order_ref:", int(so["order_ref"].duplicated().sum()))
print("test orders (email test@example.com):", int(so["customer_email"].str.strip().str.lower().eq("test@example.com").sum()))
print("statuses:", so["status"].value_counts().to_dict())
```
<!--output-->
```text
rows: 6259 | columns: 9
duplicated order_ref: 121
test orders (email test@example.com): 60
statuses: {'paid': 3629, 'PAID': 1537, 'Paid': 907, 'cancelled': 186}
```

**Reading the result.** The file has 6,259 rows and 9 columns. The announced key is **not unique**: 121 rows repeat an `order_ref` already seen. 60 rows are test orders, and the paid status is written in three ways (`paid`, `PAID`, `Paid`), on top of 186 `cancelled` rows. These are limits to record in the sheet.

**Step 2: the change of units.** The website team mentioned that `total` changes units on some date. We **check** it: we convert the text to numbers and compare the median totals before and after September 15.

```python
value = pd.to_numeric(so["total"].str.replace(r"[^\d,.]", "", regex=True).str.replace(",", "."), errors="coerce")
after = so["created_at"] >= "2025-09-15"
print("median total before September 15:", value[~after].median(), "| after:", value[after].median())
print("ratio:", round(value[after].median() / value[~after].median(), 1))
```
<!--output-->
```text
median total before September 15: 82.93 | after: 7808.0
ratio: 94.2
```

**Reading the result.** The median total goes from \$82.93 before September 15 to 7,808 after: a ratio of about **100** (94 here, the difference coming from the normal variation of order values from one period to another). The change of units is **confirmed by the data**: this line of the sheet is no longer a rumor.

**Step 3: the sheet.** We record what we know, including the defects we discovered.

```python
T.dataset_sheet(so, **{
    "name": "site_orders (v1)", "source": "export from the website's platform", "extraction date": "2025-12-31",
    "scope": "orders of the Website channel, year 2025", "one row =": "one order, EXCEPT export duplicates",
    "key": "order_ref (not unique: duplicates)", "known limits": "duplicates, test orders, status in 3 cases",
    "limit no. 2": "total as text; in cents from September 15 on", "rights": "email addresses: personal data"})
```
<!--output-->
```text
name                  : site_orders (v1)
source                : export from the website's platform
extraction date       : 2025-12-31
scope                 : orders of the Website channel, year 2025
one row =             : one order, EXCEPT export duplicates
key                   : order_ref (not unique: duplicates)
known limits          : duplicates, test orders, status in 3 cases
limit no. 2           : total as text; in cents from September 15 on
rights                : email addresses: personal data
rows                  : 6,259
columns               : 9
content fingerprint   : 62e9ab3b38ed
```

**Your turn.** Add the "version" heading and the owner of the dataset. What would you say to the person who delivered the export, to obtain the exact extraction date?

### Application 4.2 — The log of the website export's cleaning (sections 4.1.3 and 4.1.4)

**Goal.** Clean the website's export, recording **every** decision in a log, check the conservation equation, then judge the cleaning with the truth.

**Step 1: the cleaning function.** Four steps: test orders, export duplicates, canceled orders (following the glossary's definition), then conversion of the total into dollars.

```python
def clean_website(raw):
    j = T.Log("website", raw)
    df = raw.copy()
    test = df["customer_email"].str.strip().str.lower().eq("test@example.com")
    df = j.step(df, df[~test].copy(), "remove the test orders", "they are not customers")
    df = j.step(df, df.drop_duplicates("order_ref").copy(), "one row per order_ref", "a retried export does not create an order")
    df["status"] = df["status"].str.lower()
    df = j.step(df, df[df["status"] != "cancelled"].copy(), "remove the canceled orders", "excluded from revenue (glossary)")
    nb = pd.to_numeric(df["total"].str.replace(r"[^\d,.]", "", regex=True).str.replace(",", "."), errors="coerce")
    cents = df["created_at"] >= "2025-09-15"
    df["total_usd"] = np.where(cents, nb / 100, nb)
    df = j.step(df, df, "total: text to number; cents to dollars from September 15 on", "the unit depends on the date", modified=int(cents.sum()))
    return df, j

site_clean, lg = clean_website(so)
print(lg.table()[["step", "before", "after", "removed", "modified"]].to_string(index=False))
print("read, removed, final:", lg.conservation())
```
<!--output-->
```text
step  before  after  removed  modified
read    6259   6259        0         0
   1    6259   6199       60         0
   2    6199   6078      121         0
   3    6078   5897      181         0
   4    5897   5897        0      2367
read, removed, final: (6259, 362, 5897)
```

**Reading the result.** 6,259 rows read, 60 + 121 + 181 removed, 5,897 final rows: the conservation equation balances. Step 4 removes nothing but **modifies 2,367 rows** (the 2,367 orders from September 15 on, whose total goes from cents to dollars).

**Step 2: judge with the truth.** The truth file says which rows were tests, export duplicates, or canceled orders, and what the true total was.

```python
tru = T.load("truth_site")
base = tru[~tru["defect"].isin(["test", "export_duplicate"])].drop_duplicates("order_ref")
print("truth: tests", int((tru["defect"] == "test").sum()), "| duplicates", int((tru["defect"] == "export_duplicate").sum()),
      "| canceled", int((base["defect"] == "cancelled").sum()))
chk = site_clean.merge(tru.drop_duplicates("order_ref")[["order_ref", "true_total"]], on="order_ref")
print("largest gap between total_usd and the true total: $", round((chk["total_usd"] - chk["true_total"]).abs().max(), 2))
print("orders left:", len(site_clean), "| revenue:", T.usd(site_clean["total_usd"].sum()))
```
<!--output-->
```text
truth: tests 60 | duplicates 121 | canceled 181
largest gap between total_usd and the true total: $ 0.0
orders left: 5897 | revenue: $600,164.13
```

**Reading the result.** The cleaning removes **exactly** what the truth says: 60 tests, 121 duplicates, 181 canceled orders, and the converted total matches the true total with no gap at all. Cleaned revenue is \$600,164.13. There is nothing normal about this perfect result: the rules are **exact** because the defects were manufactured to fit them; on real data, a cleaning would also make wrong merges, as in the book (section 4.1.5).

**Your turn.** What would happen if we forgot to convert the cents? Calculate the revenue **without** the conversion and compare.

### Application 4.3 — The dictionary of `customers` and `products` (sections 4.2.2 and 4.2.3)

**Goal.** Produce a skeleton for two reference tables, complete it with the business information, store it as CSV, and read it back.

**Step 1: the skeletons.**

```python
customers = T.load("customers")
products = T.load("products")
print(T.skeleton(customers)[["column", "type", "missing_pct", "distinct", "min", "max"]].to_string(index=False))
print()
print(T.skeleton(products)[["column", "type", "distinct", "min", "max"]].to_string(index=False))
```
<!--output-->
```text
             column  type  missing_pct  distinct        min        max
        customer_id int64          0.0      6000          1       6000
        signup_date   str          0.0      2541 2018-01-01 2025-12-30
         birth_year int64          0.0        68       1940       2007
               city   str          0.0        20     City A     City T
acquisition_channel   str          0.0         3       Shop    Website
       loyalty_card int64          0.0         2          0          1
        valid_email int64          0.0         2          0          1
  marketing_consent int64          0.0         2          0          1

       column    type  distinct           min             max
   product_id   int64       120             1             120
 product_name     str        60 Apron compact Étagère compact
     category     str         6          Bath      Stationery
selling_price float64        64           2.9           152.9
purchase_cost float64       117          1.53            71.1
     supplier     str         8    Supplier A      Supplier H
  launch_date     str       118    2018-01-30      2023-11-25
```

**Step 2: completing and storing.** `full_dictionary` merges the skeleton and the information entered by hand (`META`). We store the result as CSV, then read it back.

```python
dc, dp = T.full_dictionary(customers, "customers"), T.full_dictionary(products, "products")
path = os.path.join(TMP4C, "dictionary_products_v1.csv")
dp.to_csv(path, index=False)
reread = pd.read_csv(path)
print("read back:", reread.shape, "| dictionary columns:", list(reread.columns))
print(reread[["column", "label", "unit", "allowed_values", "sensitivity"]].fillna("").to_string(index=False))
```
<!--output-->
```text
read back: (7, 11) | dictionary columns: ['column', 'type', 'missing_pct', 'example', 'label', 'unit', 'allowed_values', 'required', 'missing_code', 'rule_or_source', 'sensitivity']
       column                           label              unit                             allowed_values  sensitivity
   product_id              Product identifier                                                                          
 product_name                      Trade name                                                                          
     category                        Category                   Cookware|Home|Décor|Stationery|Garden|Bath             
selling_price Catalog selling price, with tax                 $                                                        
purchase_cost  Unit purchase cost, before tax                 $                                            confidential
     supplier                        Supplier                                                                          
  launch_date       Date added to the catalog date (yyyy-mm-dd)                                                        
```

**Step 3: a trap the skeleton points out.** Does `product_name` have as many distinct values as there are rows? And what does the dictionary say about it?

```python
print("products:", len(products), "| distinct names:", products["product_name"].nunique())
print("rule written in the dictionary:", dp.loc[dp["column"] == "product_name", "rule_or_source"].iloc[0])
```
<!--output-->
```text
products: 120 | distinct names: 60
rule written in the dictionary: catalog; NOT unique (see limits)
```

**Reading the result.** The catalog has 120 products but only **60 distinct names**: each name is carried by two products (almost always at different prices). A join on the name would double the rows. The dictionary says so in plain words ("NOT unique"): this is the sentence that keeps a colleague from joining on `product_name`.

**Your turn.** Which columns of `customers` would you mark as "sensitive", and why? Compare with the dictionary's `sensitivity` column.

### Application 4.4 — The dictionary test (section 4.2.5)

**Goal.** Turn the dictionary into a **check**: let it stop the chain, then use it as the specification for a cleaning.

**Step 1: a check that blocks.** We wrap the verification in a function that raises an error.

```python
def control(df, dico, name):
    anomalies = T.check_dictionary(df, dico)
    if anomalies:
        raise AssertionError(f"{name} does not match its dictionary:\n- " + "\n- ".join(anomalies))
    return "ok"

print("customers:", control(customers, dc, "customers"))
degraded = customers.drop(columns="valid_email").assign(country="Country P1")
degraded.loc[3, "loyalty_card"] = 5
try:
    control(degraded, dc, "degraded customers")
except AssertionError as e:
    print(e)
```
<!--output-->
```text
customers: ok
degraded customers does not match its dictionary:
- column missing from the dictionary: country
- loyalty_card: 1 value(s) outside the domain (0|1)
- dictionary column missing from the file: valid_email
```

**Reading the result.** The check raises an error that **names the three anomalies**: the added column `country`, the value `5` outside the domain `0|1` of `loyalty_card`, and the missing column `valid_email`. The chain would stop there, before a wrong calculation goes out.

**Step 2: the CRM's dictionary as a specification.** On the raw CRM, the test lists what has to be cleaned. We correct the **consent** (seven spellings), then run it again.

```python
crm = T.load("crm_customers", dtype=str)
dcrm = T.full_dictionary(crm, "crm_customers")
print("before:", [a for a in T.check_dictionary(crm, dcrm) if a.startswith("marketing_consent")])
yes = {"yes", "y", "1", "true"}
crm["marketing_consent"] = crm["marketing_consent"].str.strip().str.lower().map(lambda v: np.nan if pd.isna(v) else ("yes" if v in yes else v))
print("after:", [a for a in T.check_dictionary(crm, dcrm) if a.startswith("marketing_consent")])
```
<!--output-->
```text
before: ['marketing_consent: 2428 value(s) outside the domain (yes|no)', 'marketing_consent: 2161 empty value(s) although the column is required']
after: ['marketing_consent: 2161 empty value(s) although the column is required']
```

**Reading the result.** Normalization makes the 2,428 consents outside the domain disappear (`Y`, `1`, `TRUE`, `YES`... become `yes`). The **2,161 empty ones** remain: these are consents that were **never filled in**, and a cleaning cannot invent them.

**Your turn.** Empty consents remain although the column is required. Is this a defect of the data or of the dictionary? Argue your case, then propose a change to the dictionary (and note it in a change log).

### Application 4.5 — A glossary for the shop (section 4.2.6)

**Goal.** Measure what a definition changes, then fix it in a glossary that a program can use.

**Step 1: "active customer" under three definitions, by acquisition channel.**

```python
orders = T.load("orders"); orders["day"] = pd.to_datetime(orders["order_date"])
cus = T.load("customers").set_index("customer_id")
ref = pd.Timestamp("2025-12-31")
def active(days, minimum=1):
    r = orders[orders["day"] > ref - pd.Timedelta(days=days)].groupby("customer_id").size()
    return r[r >= minimum].index
res = pd.DataFrame({"1 order, 12 months": cus.loc[active(365), "acquisition_channel"].value_counts(),
                    "1 order, 6 months": cus.loc[active(183), "acquisition_channel"].value_counts(),
                    "2 orders, 12 months": cus.loc[active(365, 2), "acquisition_channel"].value_counts()})
print(res.assign(**{"signed up": cus["acquisition_channel"].value_counts()}).to_string())
```
<!--output-->
```text
                     1 order, 12 months  1 order, 6 months  2 orders, 12 months  signed up
acquisition_channel                                                                       
Shop                               1916               1561                 1323       2957
Website                            1496               1216                 1019       2329
Social                              463                371                  312        714
```

**Reading the result.** As of December 31, 2025, the shop channel has 1,916 active customers under the first definition, out of 2,957 signed up; the website 1,496 out of 2,329; social media 463 out of 714. The three definitions do not change the ranking of the channels (shop, website, social media), and the proportion of customers with at least two orders among those who have one is similar from one channel to another (about 67% to 69%): the choice of definition moves the **total**, not the comparison between channels. It is worth knowing, so as not to worry needlessly when two colleagues quote different totals.

**Step 2: "average order value" under three definitions.**

```python
lines = T.load("order_lines")
x = lines.merge(orders, on="order_id")
x25 = x[x["order_date"] >= "2025-01-01"]
with_tax = x25["amount"].sum() / x25["order_id"].nunique()
before_tax = with_tax / 1.2
by_channel = (x25.groupby("channel")["amount"].sum() / x25.groupby("channel")["order_id"].nunique())
print("with tax, after discounts:", T.usd(with_tax), "| before tax:", T.usd(before_tax), "| mean of the channels' averages:", T.usd(by_channel.mean()))
```
<!--output-->
```text
with tax, after discounts: $102.33 | before tax: $85.27 | mean of the channels' averages: $102.38
```

**Reading the result.** The average order value in 2025 is \$102.33 with tax, after discounts, and \$85.27 before tax. The mean of the channels' average order values (\$102.38) is close to it **here**, because the three averages are close to one another; if they were very different, and the channels of unequal size, the gap would be larger. The glossary's rule (calculate on the total) protects against this risk, even when it is small.

**Step 3: the glossary, in YAML.** We write the adopted definitions in a form a program can read, then read it back.

```python
import yaml
glossary = {"active_customer": {"definition": "at least one paid order in the last 12 months", "calculation": "COUNT(DISTINCT customer_id), orders from January 1 to December 31", "owner": "shop owner"},
            "average_order_value": {"definition": "revenue with tax, after discounts / distinct orders, on the total", "calculation": "SUM(amount) / COUNT(DISTINCT order_id)", "owner": "analysis"}}
path = os.path.join(TMP4C, "glossary_v1.yaml")
open(path, "w", encoding="utf-8").write(yaml.safe_dump(glossary, allow_unicode=True, sort_keys=False))
print(list(yaml.safe_load(open(path, encoding="utf-8"))), "|", yaml.safe_load(open(path, encoding="utf-8"))["average_order_value"]["calculation"])
```
<!--output-->
```text
['active_customer', 'average_order_value'] | SUM(amount) / COUNT(DISTINCT order_id)
```

**Your turn.** Add the book's "canceled order" entry and a "quarter" entry. What would be the counterexample for each?

### Application 4.6 — The lineage of a report and impact analysis (sections 4.3.2 and 4.3.3)

**Goal.** Describe the dependencies of a deliverable, go upstream, measure the impact downstream, and draw the graph.

**Step 1: build the lineage.** We start from a shortened version of the book's summary and add a parameter file (the tax rate) on which the margin calculation depends.

```python
L = T.Lineage()
for name in ["orders", "order_lines", "products", "parameters.yaml"]:
    L.add(name, "source")
L.add("revenue_by_channel.sql", "query", ["orders", "order_lines"])
L.add("margin.py", "script", ["order_lines", "products", "parameters.yaml"])
L.add("summary_q4.csv", "table", ["revenue_by_channel.sql", "margin.py"])
L.add("message_owner.md", "output", ["summary_q4.csv"])
print("sources of the message:", L.sources("message_owner.md"))
print("if the tax rate changes:", L.downstream("parameters.yaml"))
print("if `orders` changes:", L.downstream("orders"))
```
<!--output-->
```text
sources of the message: ['order_lines', 'orders', 'parameters.yaml', 'products']
if the tax rate changes: ['margin.py', 'message_owner.md', 'summary_q4.csv']
if `orders` changes: ['message_owner.md', 'revenue_by_channel.sql', 'summary_q4.csv']
```

**Step 2: the items without effect.** Which items depend **neither** on the parameters **nor** on the orders? And is there a source on which nothing depends (and which is therefore useless)?

```python
touched = set(L.downstream("parameters.yaml")) | set(L.downstream("orders"))
print("items not affected:", sorted(set(L.nodes) - touched - {"parameters.yaml", "orders"}))
print("unused sources:", [n for n in L.nodes if not L.nodes[n]["depends"] and not L.downstream(n)])
```
<!--output-->
```text
items not affected: ['order_lines', 'products']
unused sources: []
```

**Reading the result.** No source is unused. The items reached neither by the tax rate nor by the orders are `order_lines` and `products`: they are other sources. If the tax rate changes, `margin.py`, the summary, and the message must be run again; if the orders change, `revenue_by_channel.sql`, the summary, and the message: `margin.py` is **not** affected, since it does not read the orders.

**Step 3: the drawing.**

```python hide
import fig_ch04 as F4
L.draw("ch04-c-lineage.png", title="Lineage of the summary, with the parameter file", highlight=["parameters.yaml"] + L.downstream("parameters.yaml"), width=10.0, height=3.8)
```
<!--output-->
```text
figure: ch04-c-lineage.png
```

![Lineage of the summary with its parameter file: in full color, everything that depends on the tax rate.](figures/ch04-c-lineage.png)

**Your turn.** Add a node `chart_q4.png` that depends on `summary_q4.csv`. What does the list "if `orders` changes" become?

### Application 4.7 — Fingerprints and manifest (sections 4.3.4 and 4.3.6)

**Goal.** Build a manifest, detect a modification, and understand what the fingerprint of a **table** says about the order of the rows.

**Step 1: the manifest of a delivery and its verification.**

```python
files = ["customers.csv", "products.csv", "orders.csv", "order_lines.csv"]
manif = {f: T.fingerprint_file(os.path.join(T.data_dir(), f))[:12] for f in files}
def verify(manif, folder):
    return {f: T.fingerprint_file(os.path.join(folder, f))[:12] == h for f, h in manif.items()}
print(verify(manif, T.data_dir()))
```
<!--output-->
```text
{'customers.csv': True, 'products.csv': True, 'orders.csv': True, 'order_lines.csv': True}
```

**Step 2: a discreet modification.** We copy the delivery, change **one** value in one file, and verify again.

```python
copy = os.path.join(TMP4C, "delivery"); os.makedirs(copy)
for f in files:
    shutil.copy(os.path.join(T.data_dir(), f), copy)
p = os.path.join(copy, "products.csv")
open(p, "w", encoding="utf-8").write(open(p, encoding="utf-8").read().replace("Cookware", "Cookwares", 1))
print(verify(manif, copy))
```
<!--output-->
```text
{'customers.csv': True, 'products.csv': False, 'orders.csv': True, 'order_lines.csv': True}
```

**Reading the result.** The modification of **a single word** in `products.csv` is detected (`False`); the three other files still match.

**Step 3: a table's fingerprint depends on the order of the rows.** Shuffling the rows does not change the **contents**, but it changes the fingerprint, unless we sort before calculating it.

```python
m = products.sample(frac=1, random_state=1)
print("same fingerprint after shuffling:", T.fingerprint_df(m) == T.fingerprint_df(products))
print("same fingerprint after sorting on the key:", T.fingerprint_df(m.sort_values("product_id")) == T.fingerprint_df(products.sort_values("product_id")))
```
<!--output-->
```text
same fingerprint after shuffling: False
same fingerprint after sorting on the key: True
```

**Reading the result.** The same contents, in another order, give **another** fingerprint; sorted on the key before the calculation, the same one. To compare **contents**, sort before calculating the fingerprint (the fingerprint of the file, for its part, depends on every byte, and therefore also on the order of the rows).

**Your turn.** In a manifest, should you calculate the fingerprint of the file or of the table once read? Give one argument for each choice.

### Application 4.8 — Replaying a number from the raw files (section 4.3.8)

**Goal.** Document a second number, replay it, cross-check it with an independent calculation, and find out whether the documentation **detects** a replaced file.

**Step 1: the documentation and the replay.** The target number: revenue with tax for the social media channel in the third quarter of 2024.

```python
doc = {"question": "Revenue with tax, Social channel, Q3 2024",
       "sources": {"orders": {"file": "orders.csv", "fingerprint": manif["orders.csv"]},
                   "order_lines": {"file": "order_lines.csv", "fingerprint": manif["order_lines.csv"]}},
       "filters": [("channel", "==", "Social"), ("order_date", ">=", "2024-07-01"), ("order_date", "<=", "2024-09-30")],
       "measure": "amount"}
res = T.replay(doc)
print(res)
```
<!--output-->
```text
{'fingerprints_ok': True, 'value': 30903.86, 'rows': 657}
```

**Step 2: an independent cross-check.** We redo the calculation **without** the `replay` function, with a join written by hand.

```python
x = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id")
y = x[(x["channel"] == "Social") & (x["order_date"].between("2024-07-01", "2024-09-30"))]
print("cross-check:", round(y["amount"].sum(), 2), "| rows:", len(y), "| identical:", round(y["amount"].sum(), 2) == res["value"])
```
<!--output-->
```text
cross-check: 30903.86 | rows: 657 | identical: True
```

**Reading the result.** The replay gives \$30,903.86 on 657 rows, and the independent calculation (a join written by hand) confirms it.

**Step 3: the replaced file.** We replay the documentation on the modified copy from application 4.7, in which `products.csv` is no longer the original. Does the documentation notice?

```python
res_copy = T.replay(doc, folder=copy)
print("on the copy whose products.csv has changed:", res_copy)
```
<!--output-->
```text
on the copy whose products.csv has changed: {'fingerprints_ok': True, 'value': 30903.86, 'rows': 657}
```

**Reading the result.** On the copy, the fingerprints are still "ok": the documentation describes only **two sources** (`orders` and `order_lines`), not `products`. Documentation protects only what it declares.

**Your turn.** What should be added to the documentation for it to see the change in `products.csv`? And what would `fingerprints_ok` have been if `orders.csv` had been modified in the copy?

## Exercises

### Exercise 4.1 ⭐ — What is missing? (section 4.1.1)

A colleague sends you a file with only these words: "`sales_final2.xlsx`: cleaned sales, figures in dollars, see my notebook." List **six** pieces of information that are missing for you to be able to redo their work and defend their numbers.

### Exercise 4.2 ⭐ — The supplier catalog's sheet (section 4.1.2)

Fill in the sheet of `supplier_catalog.csv` with `T.dataset_sheet`: source, extraction date (invented, but say so), scope, grain, key, limits. Check with code that the announced key is really unique, and report it in the limits if it is not.

### Exercise 4.3 ⭐⭐ — The conservation equation (section 4.1.3)

A cleaning log says: 5,000 rows read; step 1: 120 rows removed; step 2: 300 rows modified, none removed; step 3: 480 rows removed; step 4: 35 rows removed. The final report announces **4,380** rows. Does the conservation equation hold? If not, how large is the gap, and what does it mean?

### Exercise 4.4 ⭐⭐ — Naming your files (section 4.1.6)

Rename these five files following the convention `name_YYYY-MM-DD_vN.ext` (or with the period, year first, for a file that covers a quarter): `customers_final.csv` (extracted on March 5, 2025, first version), `customers_final2.csv` (same extraction, corrected), `Copy of sales (3).xlsx` (sales for Q1 2025, third version), `export 12-02.csv` (register export of December 2, 2025), `report_REAL.docx` (report for Q2 2025, second version). What do you gain by writing the date in ISO format?

### Exercise 4.5 ⭐ — Comments that say why (section 4.1.6)

Rewrite these three comments so that they explain **the reason** and not the action, inventing a plausible reason drawn from the shop's data: (a) `df = df[df["amount"] > 0]  # keep the positive amounts`; (b) `df["total"] = df["total"] / 100  # divide by 100`; (c) `df = df.drop_duplicates("email")  # remove the duplicates`.

### Exercise 4.6 ⭐⭐ — What the skeleton cannot say (section 4.2.2)

Produce the skeleton of `site_orders` (read as text). Note **three** things it teaches you, then **three** things it cannot teach you and that only a human can write.

### Exercise 4.7 ⭐⭐ — The dictionary of five columns (section 4.2.3)

Write the dictionary (label, technical type, logical type, unit, allowed values, required, coding of missing values, rule or source) of `order_ref`, `created_at`, `status`, `total`, and `currency` in `site_orders`. Show the change of units of `total` and the three spellings of the paid `status`.

### Exercise 4.8 ⭐⭐ — A test on the status (section 4.2.5)

Write the dictionary entry for `status` with its allowed values (`paid`, `cancelled`), run `check_dictionary` on the raw file, then normalize the case and run it again. How many rows are outside the domain before, and after?

### Exercise 4.9 ⭐ — A single definition of "canceled order" (section 4.2.6)

Write the glossary entry for "canceled order" (definition, calculation, counterexample, owner). How many `cancelled` rows does the website's raw file contain, and how many canceled orders are left once the export duplicates are removed?

### Exercise 4.10 ⭐⭐ — The lineage of a campaign (section 4.3.2)

An email campaign follows this chain: `matching.py` reads `crm.csv` and `website.csv`; it produces `unique_customers.csv`; `campaign.csv` is built from `unique_customers.csv` and `consents.csv`; `email_sent.log` results from `campaign.csv`. Write the lineage and answer: if `consents.csv` changes, what has to be run again? And where exactly does `email_sent.log` come from?

### Exercise 4.11 ⭐⭐⭐ — An audit log that cannot be erased (section 4.3.5)

Write five events in an audit log, then a function `append_only(old, new)` that checks that the old state of the file is a **prefix** of the new one. Show that it accepts an addition and refuses the modification of an old line.

### Exercise 4.12 ⭐⭐⭐ — Documentation that gets it wrong (section 4.3.8)

A colleague left you this documentation: "Revenue with tax, Website channel, Q4 2025 = \$211,433.79; filters: `channel == 'Website'`, `order_date >= '2025-10-01'`, `order_date <= '2025-12-30'`." Replay it. Do you find the announced number? Find the cause of the gap, correct the documentation, and measure the effect of the error.

## Solutions

### Solution 4.1

What is missing, at the very least: (1) the **source** (where the raw data come from, which system); (2) the **extraction date**; (3) the **scope** (which years, which channels, which rows excluded); (4) the **grain** (one row = an order, an order line, a customer?); (5) the **cleaning rules** with their row counts ("cleaned" does not say what was removed); (6) the **definition** of the numbers: with tax or before tax, after discounts or not, which periods. And also: the **version** of the file, the actual **unit** ("dollars" with no period of validity is suspicious), the **location of the notebook**, and how to run it again. The colleague's sentence is a claim, not documentation.

### Solution 4.2

```python
cat = T.load("supplier_catalog", dtype=str)
T.dataset_sheet(cat, **{"name": "supplier_catalog (v1)", "source": "catalog sent by the supplier", "extraction date": "2025-11-20 (assumed)",
                    "scope": "products offered by the supplier, not all of the shop's", "one row =": "one item of the supplier's catalog",
                    "key": "supplier_code", "known limits": "descriptions rewritten (case, accents, abbreviations), codes different from the shop's"})
print("supplier_code unique:", cat["supplier_code"].is_unique)
```
<!--output-->
```text
name                  : supplier_catalog (v1)
source                : catalog sent by the supplier
extraction date       : 2025-11-20 (assumed)
scope                 : products offered by the supplier, not all of the shop's
one row =             : one item of the supplier's catalog
key                   : supplier_code
known limits          : descriptions rewritten (case, accents, abbreviations), codes different from the shop's
rows                  : 118
columns               : 5
content fingerprint   : abeb778a5fb6
supplier_code unique: True
```

The key is indeed unique (`True`), but it is **not** the shop's: the note "codes different from the shop's" is the most useful limit, because it announces that a **matching** (section 2.5) will be needed before any join.

### Solution 4.3

Expected final rows: $5{,}000-120-480-35=4{,}365$ (step 2 removes nothing). The report announces 4,380: **15 rows too many**. So the conservation equation does **not** hold: either a step **created** rows that the log does not mention (for example a join that duplicated rows, or files stacked twice), or a step removed fewer rows than it declares. Do not look for the error in the result, look for it in the log, at the step where the "after" count does not equal "before" minus "removed".

### Solution 4.4

`customers_2025-03-05_v1.csv`; `customers_2025-03-05_v2.csv`; `sales_2025-Q1_v3.xlsx`; `register_export_2025-12-02_v1.csv`; `report_2025-Q2_v2.docx`. Writing **year-month-day** has a great advantage: the **alphabetical order** of the names is the **chronological order**, and there is no ambiguity about `12-02` (December 2, or February 12 for a reader who puts the day first?).

### Solution 4.5

(a) `# negative amounts are credit notes (returns), handled separately in the returns analysis`; (b) `# the website has exported totals in cents since 2025-09-15`; (c) `# the same person may have been entered several times: we keep the oldest entry (smallest crm_id)`. Note for (c): `drop_duplicates` keeps the **first** row it meets, so the table has to be sorted by `crm_id` beforehand, and rows without an email set aside, otherwise they would all be merged into one. Each comment answers the question a reviewer would ask: **why**?

### Solution 4.6

```python
sk6 = T.skeleton(T.load("site_orders", dtype=str))
print(sk6[["column", "type", "missing_pct", "distinct", "example"]].to_string(index=False))
```
<!--output-->
```text
        column type  missing_pct  distinct                   example
     order_ref  str          0.0      6138                WEB-023473
    created_at  str          0.0      6002       2025-01-01 09:27:00
        status  str          0.0         4                      PAID
customer_email  str          0.0      3373 mivino.ravsen@example.org
 customer_name  str          0.0      2844             Mivino Ravsen
         total  str          0.0      3153                   34,92 $
      currency  str          0.0         3                       USD
    promo_code  str         84.2         3                   LOYALTY
 shipping_mode  str          0.0         3              Store pickup
```

The skeleton **teaches** you that: (1) every column is text, including `total` and `created_at` (so nothing is typed); (2) `promo_code` is empty for about 84% of the rows (having no code is a normal case, not an error); (3) `order_ref` has **fewer distinct values than there are rows**, 6,138 against 6,259 (export duplicates). It **cannot** tell you: (1) that `total` is in dollars before September 15 and in **cents** after; (2) that `paid`, `PAID`, and `Paid` are the **same** status; (3) that `test@example.com` marks test orders to be set aside. The values may raise a suspicion, but none of these three meanings is written in them: they come from the source or from an investigation.

### Solution 4.7

| Column | Label | Technical → logical type | Unit | Allowed values | Req. | Missing | Rule or source |
|----------------|--------------|----------------|----------------|----------------------|------|--------|----------------------|
| `order_ref` | Order reference | `str` → identifier | | `WEB-` + 6 digits (or `WEB-T` + 4 digits for a test) | yes | never empty | the website's platform; **not unique** (export duplicates) |
| `created_at` | Date and time of creation | `str` → date-time | | ISO; **no time zone** before September 15, in **UTC** (`Z`) after | yes | never empty | platform |
| `status` | Order status | `str` → category | | `paid`, `cancelled` once in lowercase; paid is written `paid`, `PAID`, or `Paid` | yes | never empty | platform |
| `total` | Order total with tax, after discounts | `str` → amount | \$ up to 2025-09-14, **cents** from 09-15 on | positive | yes | never empty | sum of the lines; **text** with `$`, comma or point |
| `currency` | Currency | `str` → category | | `USD`; written `USD`, `usd`, or `$` | yes | never empty | platform |

The dictionary writes down **the traps** the skeleton does not see: the unit that changes on a date, the case of the status, the format of the total.

### Solution 4.8

```python
dsite = pd.DataFrame([{"column": "status", "type": "str", "allowed_values": "paid|cancelled", "required": "yes"}])
so_c = T.load("site_orders", dtype=str)[["status"]]
print("before:", T.check_dictionary(so_c, dsite))
so_c["status"] = so_c["status"].str.lower()
print("after:", T.check_dictionary(so_c, dsite) or "no anomaly")
```
<!--output-->
```text
before: ['status: 2444 value(s) outside the domain (paid|cancelled)']
after: no anomaly
```

Before normalization, the test reports **2,444** rows (those written `PAID` or `Paid`) as **outside the domain**; after `str.lower()`, no anomaly is left. This is the proof that **normalizing** the case is a cleaning step **required by the dictionary**.

### Solution 4.9

Glossary entry: **canceled order**. *Definition*: order whose status is `cancelled` once in lowercase; *calculation*: `lower(status) = 'cancelled'`; *treatment*: excluded from revenue and from the number of orders; *counterexample*: an order **returned** after delivery is not canceled; *owner*: the shop's owner.

```python
so9 = T.load("site_orders", dtype=str)
print("cancelled rows in the raw file:", int((so9["status"].str.lower() == "cancelled").sum()))
print("distinct canceled orders:", int(so9.loc[so9["status"].str.lower() == "cancelled", "order_ref"].nunique()))
```
<!--output-->
```text
cancelled rows in the raw file: 186
distinct canceled orders: 181
```

The raw file has **186** `cancelled` **rows** but only **181 distinct canceled orders**: five rows are **export duplicates** of canceled orders. Counting rows instead of distinct orders is exactly the grain error the definition must prevent.

### Solution 4.10

```python
L10 = T.Lineage()
for name in ["crm.csv", "website.csv", "consents.csv"]:
    L10.add(name, "source")
L10.add("matching.py", "script", ["crm.csv", "website.csv"])
L10.add("unique_customers.csv", "table", ["matching.py"])
L10.add("campaign.csv", "table", ["unique_customers.csv", "consents.csv"])
L10.add("email_sent.log", "output", ["campaign.csv"])
print("if consents.csv changes:", L10.downstream("consents.csv"))
print("sources of email_sent.log:", L10.sources("email_sent.log"))
```
<!--output-->
```text
if consents.csv changes: ['campaign.csv', 'email_sent.log']
sources of email_sent.log: ['consents.csv', 'crm.csv', 'website.csv']
```

If `consents.csv` changes, **`campaign.csv`** must be rebuilt, then the mailing that produces **`email_sent.log`**; `matching.py` and `unique_customers.csv` are not affected. The mailing log has **three sources**: `crm.csv`, `website.csv`, and `consents.csv`. A lineage of this kind makes a legal risk visible: the consent file feeds the mailing list directly.

### Solution 4.11

```python
a1 = os.path.join(TMP4C, "audit_yesterday.jsonl"); a2 = os.path.join(TMP4C, "audit_today.jsonl")
events = [("2026-01-05 09:00", "analyst", "receipt", "crm_v1.csv", "aaa"), ("2026-01-05 09:30", "analyst", "cleaning", "crm_clean.csv", "bbb"),
          ("2026-01-05 10:00", "owner", "approval", "crm_clean.csv", "bbb"), ("2026-01-06 08:00", "analyst", "receipt", "website_v1.csv", "ccc"),
          ("2026-01-06 08:20", "analyst", "cleaning", "website_clean.csv", "ddd")]
for e in events[:3]:
    T.record(a1, *e)
shutil.copy(a1, a2)
for e in events[3:]:
    T.record(a2, *e)

def append_only(old, new):
    a, n = open(old, encoding="utf-8").read(), open(new, encoding="utf-8").read()
    return n.startswith(a)

print("addition accepted:", append_only(a1, a2))
open(a2, "w", encoding="utf-8").write(open(a2, encoding="utf-8").read().replace("approval", "review", 1))
print("after an old line is touched up:", append_only(a1, a2))
```
<!--output-->
```text
addition accepted: True
after an old line is touched up: False
```

An audit log **is only valid if it is never touched up**: the check "the old contents are a prefix of the new ones" accepts an addition and refuses the slightest modification of a past line (here, "approval" changed to "review"). For a stronger guarantee, the fingerprints can also be **chained** (each line contains the fingerprint of the previous one), so that nobody can touch up the past without breaking the chain, or having to recalculate everything that follows.

### Solution 4.12

```python
doc12 = {"sources": {"orders": {"file": "orders.csv", "fingerprint": T.fingerprint_file(os.path.join(T.data_dir(), "orders.csv"))[:12]},
                     "order_lines": {"file": "order_lines.csv", "fingerprint": T.fingerprint_file(os.path.join(T.data_dir(), "order_lines.csv"))[:12]}},
         "filters": [("channel", "==", "Website"), ("order_date", ">=", "2025-10-01"), ("order_date", "<=", "2025-12-30")], "measure": "amount"}
wrong = T.replay(doc12)
doc12["filters"][2] = ("order_date", "<=", "2025-12-31")
right = T.replay(doc12)
print("with <= 2025-12-30:", wrong["value"], "| with <= 2025-12-31:", right["value"], "| gap:", round(right["value"] - wrong["value"], 2))
```
<!--output-->
```text
with <= 2025-12-30: 210063.78 | with <= 2025-12-31: 211433.79 | gap: 1370.01
```

The announced number (\$211,433.79) is **not** found: the upper bound of the filter is **December 30** instead of **31**, so that the last day of the quarter is forgotten. The corrected documentation (`<= '2025-12-31'`) gives back \$211,433.79. The effect of the error is the gap displayed, \$1,370.01: the revenue **of a single day** (December 31), which nobody would have seen without replaying. That is the point of **executable** documentation: a writing error becomes a detectable error.

## Hints for the "Your turn" questions of the applications

- **4.1.** The sheet gains `version: v1` and `owner: website team (to be confirmed)`. Ask the person who made the export, in writing: "on what date and at what time was the export run, and with what period filter?"
- **4.2.** Without the conversion, cleaned revenue would be **\$23,891,020.95** instead of \$600,164.13, or nearly **forty times** too much: the 2,367 orders from September 15 on would weigh a hundred times their value.
- **4.3.** In `customers`, five columns are marked as sensitive: the identifier (indirect), the birth year, the city, and the consent (personal), and the validity of the email (indirect). The acquisition channel, the loyalty card, and the signup date are not, but **combined** with the city and the birth year they can help find a person: this is the subject of chapter 5.
- **4.4.** An empty consent is first of all a defect **of data entry** (or a consent that was never collected): the dictionary is right to say "required". You can decide to treat it as "no" out of caution, **to be written** in the dictionary (`empty = not filled in, treated as a refusal`) and in the change log, with the date and the reason.
- **4.5.** "Canceled order": status `cancelled` once in lowercase, excluded from revenue; counterexample: a returned order. "Quarter": calendar quarter, from the first day of January, April, July, or October to the last day of the third month, bounds **included**; counterexample: an extraction stopped on the 15th of the last month.
- **4.6.** With `chart_q4.png` depending on `summary_q4.csv`, the list "if `orders` changes" gains the chart. It becomes: `chart_q4.png`, `message_owner.md`, `revenue_by_channel.sql`, `summary_q4.csv`.
- **4.7.** The fingerprint of the **file** proves that the bytes are the same (fast, independent of how the file is read, but sensitive to a mere change of line endings). The fingerprint of the **table once read** ignores these format details, provided you sort and set the types, but it assumes that the reading itself is reproducible.
- **4.8.** `replay` checks only the sources declared in `sources`. For the modification of `products.csv` to be seen, `products.csv` (and its fingerprint) would have to be declared in the documentation, which makes sense as soon as the calculation uses it (a margin, a category). If `orders.csv` had been modified, `fingerprints_ok` would have been `False`, since that file is declared.

```python hide
shutil.rmtree(TMP4C, ignore_errors=True)
```
