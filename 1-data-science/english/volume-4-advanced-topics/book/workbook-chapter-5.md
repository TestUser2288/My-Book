# Chapter 5: Data Engineering — exercises and applications

> 🧭 This workbook chapter goes with chapter 5 of the book. The **applications** go through, step by step, what the book summarized: a complete ETL, its SQL version, the incremental load, the quality rules, the data contract, the reconciliation of products and customers, lineage and pseudonymization, then data collection on a local site. The **exercises** (by hand first, then with code) have solutions at the end. Data: the four raw exports in `data/sources/` (orders, CRM, catalog, supplier) and their truth files (`truth_*.csv`). Prerequisites: sections 5.1 to 5.5 of the book, depending on the exercise.

## Setup

A single cell loads the raw data **as text** (we do not let the library guess) and the functions of the chapter, stored in `build/tools_ch05.py`: reading, typing of the orders, reject reasons, normalization of labels, local demo server, lineage log. The applications use them.

```python
import os, sys, re, hashlib, hmac, time, tempfile, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
import duckdb
from rapidfuzz import fuzz
from rapidfuzz.distance import Levenshtein, JaroWinkler
from tools_ch05 import *

raw = read_source("orders_export")
crm = read_source("customers_crm"); crm["crm_id"] = crm["crm_id"].astype(int)
catalog = read_source("product_catalog"); catalog["list_price"] = catalog["list_price"].astype(float)
supplier = read_source("product_supplier"); supplier["cost_price"] = supplier["cost_price"].astype(float)
known_customers, known_products = set(crm["crm_id"]), set(catalog["product_id"])
TMP = tempfile.mkdtemp(prefix="wb05_", dir=os.environ.get("TMPDIR"))         # intermediate files, deleted at the end
print({"orders": len(raw), "crm": len(crm), "catalog": len(catalog), "supplier": len(supplier)})
```
<!--output-->
```text
{'orders': 19700, 'crm': 5000, 'catalog': 48, 'supplier': 40}
```

## Applications

### Application 5.1 — An ETL step by step (sections 5.1.2 to 5.1.5)

**Goal.** Turn the 19,700 raw order rows into a clean table, accounting for **every** row we set aside.

**Step 1: extract without guessing, then look at what we read.** We keep everything as text and add loading metadata. A first profile shows the formats we meet.

```python
extracted = raw.copy()
extracted["_loaded_on"] = "2025-12-31"
extracted["_file"] = "orders_export.csv"
date_format = extracted["date"].map(lambda s: "YYYY-MM-DD" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s)
                                    else "DD/MM/YYYY" if "/" in s else "MM-DD-YYYY")
print(date_format.value_counts().to_string())
print("prices with a decimal comma:", int(extracted["unit_price"].str.contains(",").sum()))
```
<!--output-->
```text
date
YYYY-MM-DD    11786
DD/MM/YYYY     5897
MM-DD-YYYY     2017
prices with a decimal comma: 5824
```

Three date formats coexist (59.8% in ISO format, 29.9% `DD/MM/YYYY`, 10.2% `MM-DD-YYYY`), and nearly one price in three (5,824 rows) uses a decimal comma: a "smart" read would have made its own guess for each of them.

**Step 2: type explicitly.** The `MM-DD-YYYY` format is ambiguous ("12-03-2025": December 3 or March 12?): we established, with the cash register team, that a hyphen signals the American format. This decision is **written down** in the function `parse_date`, not kept in somebody's head.

```python
typ = type_orders(extracted)
print(typ.dtypes.to_string())
print("unreadable dates:", int(typ["date"].isna().sum()), "| missing quantities:", int(typ["quantity"].isna().sum()))
```
<!--output-->
```text
order_id                int64
date           datetime64[us]
customer_id             int64
product_id                str
quantity              float64
unit_price            float64
_loaded_on                str
_file                     str
unreadable dates: 0 | missing quantities: 286
```

**Step 3: deduplicate, then reject with a reason.** We count at each step so that we can write the conservation equation.

```python
no_exact_dup = typ.drop_duplicates()
unique = no_exact_dup.drop_duplicates("order_id")
reason = reject_reason(unique, known_customers, known_products)
clean_a = unique[reason.isna()]
rejects_a = unique[reason.notna()].assign(reason=reason[reason.notna()])
print("rows read", len(typ), "| duplicates", len(typ) - len(unique), "| rejects", len(rejects_a), "| clean", len(clean_a))
print("conservation:", len(typ) - (len(typ) - len(unique)) - len(rejects_a) == len(clean_a))
print(rejects_a["reason"].value_counts().to_string())
```
<!--output-->
```text
rows read 19700 | duplicates 1700 | rejects 782 | clean 17218
conservation: True
reason
unknown customer             334
missing quantity             245
zero or negative quantity    203
```

The equation holds: $19{,}700-1{,}700-782=17{,}218$. Each of the 782 rows set aside has a **reason**: nothing disappeared silently.

**Step 4: test.** One test on cases written by hand, and two safeguards on the table produced. The last one compares it with the chapter's complete function.

```python
assert parse_date("03/12/2025") == pd.Timestamp("2025-12-03")
assert parse_date("12-03-2025") == pd.Timestamp("2025-12-03")
assert pd.isna(parse_date("December 3"))
assert clean_a["order_id"].is_unique and (clean_a["quantity"] >= 1).all()
clean_b, rejects_b, stats = etl_orders(raw, known_customers, known_products)
assert clean_a.drop(columns=["_loaded_on", "_file"]).reset_index(drop=True).equals(clean_b.drop(columns="amount").reset_index(drop=True))
print("all tests pass;", stats)
```
<!--output-->
```text
all tests pass; {'raw_rows': 19700, 'after_exact_duplicates': 18000, 'after_unique_key': 18000, 'rejects': 782, 'clean': 17218}
```

> 💡 **Key takeaway.** Removing the 1,700 exact duplicates **also** removes every repeated key: after typing, two rows with the same `order_id` are identical in every column (no order contradicts itself). If this were not the case, we would have to **choose** which one to keep, and say so.

### Application 5.2 — The same transformation in SQL with DuckDB (section 5.1.6)

**Goal.** Write the cleaning rules in SQL, run them where the data is, and **check** that the result is identical to that of pandas.

**Step 1: load the raw data into a staging table.** DuckDB reads a DataFrame directly; we declare the three tables that the rules need.

```python
con = duckdb.connect()
con.register("staging_orders", raw)
con.register("crm", crm[["crm_id"]])
con.register("catalog", catalog[["product_id"]])
print(con.execute("SELECT count(*) AS n_rows, count(DISTINCT order_id) AS orders FROM staging_orders").df().to_string(index=False))
```
<!--output-->
```text
 n_rows  orders
  19700   18000
```

**Step 2: the cleaning query.** It types, deduplicates (`DISTINCT ON`), then applies the business rules. You will recognize, line by line, the rules of the Python function.

```python
con.execute("""
CREATE TABLE clean_sql AS
WITH typed AS (
  SELECT CAST(order_id AS INT) AS order_id,
         CASE WHEN date LIKE '____-__-__' THEN strptime(date, '%Y-%m-%d')
              WHEN date LIKE '__/__/____' THEN strptime(date, '%d/%m/%Y')
              ELSE strptime(date, '%m-%d-%Y') END AS date,
         CAST(customer_id AS INT) AS customer_id, product_id,
         CAST(quantity AS DOUBLE) AS quantity,
         CAST(replace(unit_price, ',', '.') AS DOUBLE) AS unit_price
  FROM staging_orders),
uniques AS (SELECT DISTINCT ON (order_id) * FROM typed)
SELECT *, round(quantity * unit_price, 2) AS amount FROM uniques
WHERE quantity >= 1 AND unit_price > 0
  AND customer_id IN (SELECT crm_id FROM crm) AND product_id IN (SELECT product_id FROM catalog)""")
print(con.execute("SELECT count(*) AS n_rows, round(sum(amount), 2) AS revenue FROM clean_sql").df().to_string(index=False))
```
<!--output-->
```text
 n_rows   revenue
  17218 893243.24
```

**Step 3: compare the two paths.** Porting a transformation from one tool to another is something we **test**: we require equality row by row, not just on the total.

```python
a = con.execute("SELECT * FROM clean_sql ORDER BY order_id").df()
b = clean_b.sort_values("order_id").reset_index(drop=True)
print("same identifiers:", (a["order_id"].to_numpy() == b["order_id"].to_numpy()).all(),
      "| same amounts:", np.allclose(a["amount"].to_numpy(), b["amount"].to_numpy()))
```
<!--output-->
```text
same identifiers: True | same amounts: True
```

**Step 4: a mart in SQL.** The monthly revenue by category, which feeds the owner's dashboard.

```python
con.register("full_catalog", catalog[["product_id", "category"]])
mart = con.execute("""SELECT strftime(date_trunc('month', p.date), '%Y-%m') AS month, c.category, round(sum(p.amount), 2) AS revenue
                      FROM clean_sql p JOIN full_catalog c USING (product_id)
                      GROUP BY 1, 2 ORDER BY 1, 2""").df()
print(mart.head(4).to_string(index=False)); print(len(mart), "rows (12 months × 4 categories); total", round(mart["revenue"].sum(), 2))
```
<!--output-->
```text
  month category  revenue
2025-01        A 18296.46
2025-01        B 18099.45
2025-01        C 20840.94
2025-01        D 18256.75
48 rows (12 months × 4 categories); total 893243.24
```

### Application 5.3 — An idempotent incremental load (section 5.1.7)

**Goal.** Load the clean orders **in batches**, replay a batch after an "incident", and compare the naive append with the merge by key.

**Step 1: three batches by period.**

```python
clean_b["month"] = clean_b["date"].dt.month
batches = {1: clean_b[clean_b["month"] <= 4], 2: clean_b[clean_b["month"].between(5, 8)], 3: clean_b[clean_b["month"] >= 9]}
cols = ["order_id", "date", "customer_id", "product_id", "quantity", "unit_price", "amount"]
print({k: len(v) for k, v in batches.items()}, "total", sum(len(v) for v in batches.values()))
```
<!--output-->
```text
{1: 5611, 2: 5893, 3: 5714} total 17218
```

**Step 2: the merge by key (*upsert*).** The primary key declares uniqueness; `ON CONFLICT … DO UPDATE` updates instead of duplicating.

```python
con.execute("CREATE TABLE target (order_id INT PRIMARY KEY, date TIMESTAMP, customer_id INT, product_id VARCHAR, quantity DOUBLE, unit_price DOUBLE, amount DOUBLE)")
def load(batch):
    con.register("batch", batch[cols])
    con.execute("""INSERT INTO target SELECT * FROM batch ON CONFLICT (order_id) DO UPDATE
                   SET quantity = excluded.quantity, unit_price = excluded.unit_price, amount = excluded.amount""")
    return con.execute("SELECT count(*) FROM target").fetchone()[0]
print("after each batch:", [load(batches[k]) for k in (1, 2, 3)])
print("after replaying batch 2, then batch 3:", load(batches[2]), load(batches[3]))
```
<!--output-->
```text
after each batch: [5611, 11504, 17218]
after replaying batch 2, then batch 3: 17218 17218
```

**Step 3: the same scenario with the naive append.** Without a key, `INSERT` adds everything it is given.

```python
con.execute("CREATE TABLE naive AS SELECT * FROM (SELECT * FROM clean_sql LIMIT 0)")
for k in (1, 2, 2, 3):                                  # batch 2 is replayed
    con.register("batch", batches[k][cols]); con.execute("INSERT INTO naive (order_id, date, customer_id, product_id, quantity, unit_price, amount) SELECT * FROM batch")
print("naive append with replay:", con.execute("SELECT count(*) FROM naive").fetchone()[0], "rows; duplicate keys:",
      con.execute("SELECT count(*) - count(DISTINCT order_id) FROM naive").fetchone()[0])
```
<!--output-->
```text
naive append with replay: 23111 rows; duplicate keys: 5893
```

**Step 4: a correction at the source.** Batch 2 comes back with 50 corrected prices (+3%); the merge must **update** these rows without adding any.

```python
corrected = batches[2].copy()
idx = corrected.sample(50, random_state=1).index
corrected.loc[idx, "unit_price"] = (corrected.loc[idx, "unit_price"] * 1.03).round(2)
corrected["amount"] = (corrected["quantity"] * corrected["unit_price"]).round(2)
before = con.execute("SELECT sum(amount) FROM target").fetchone()[0]
n = load(corrected)
after = con.execute("SELECT sum(amount) FROM target").fetchone()[0]
expected = corrected.loc[idx, "amount"].sum() - batches[2].loc[idx, "amount"].sum()
print("rows:", n, "| change in revenue:", round(after - before, 2), "| expected:", round(expected, 2))
```
<!--output-->
```text
rows: 17218 | change in revenue: 76.53 | expected: 76.53
```

The table still has **17,218** rows, and its revenue changes by **\$76.53**, exactly the sum of the differences on the 50 corrected rows. Replaying batch 2 changes nothing (17,218 rows); with the naive append, the same scenario leaves 5,893 duplicate keys.

### Application 5.4 — Quality rules, score and thresholds (sections 5.2.1 to 5.2.5)

**Goal.** Write the rules as functions, compute the violation rate of each one and a score by dimension, and decide with a grid of thresholds.

**Step 1: rules that return "true if the row is faulty".**

```python
def empty(d, col):                 return d[col].isna()
def out_of_domain(d, col, lo, hi): return d[col].notna() & ~d[col].between(lo, hi)
def repeated(d, col):              return d.duplicated(col)
def orphan(d, col, ref):           return ~d[col].isin(ref)

rules = [("completeness", "date filled in", empty(typ, "date")), ("completeness", "quantity filled in", empty(typ, "quantity")),
         ("completeness", "price filled in", empty(typ, "unit_price")),
         ("validity", "quantity ≥ 1", out_of_domain(typ, "quantity", 1, 1e6)), ("validity", "price in (0, 1,000]", out_of_domain(typ, "unit_price", 0.01, 1000)),
         ("validity", "date in 2025", out_of_domain(typ, "date", pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-31"))),
         ("uniqueness", "order_id unique", repeated(typ, "order_id")),
         ("consistency", "known customer", orphan(typ, "customer_id", known_customers)), ("consistency", "known product", orphan(typ, "product_id", known_products))]
snapshot = pd.DataFrame([(d, r, int(m.sum()), round(100 * m.mean(), 2)) for d, r, m in rules], columns=["dimension", "rule", "violations", "rate (%)"])
print(snapshot.to_string(index=False))
```
<!--output-->
```text
   dimension                rule  violations  rate (%)
completeness      date filled in           0      0.00
completeness  quantity filled in         286      1.45
completeness     price filled in           0      0.00
    validity        quantity ≥ 1         226      1.15
    validity price in (0, 1,000]           0      0.00
    validity        date in 2025           0      0.00
  uniqueness     order_id unique        1700      8.63
 consistency      known customer         359      1.82
 consistency       known product           0      0.00
```

**Step 2: an overall score and a score by dimension.** A row is compliant if it breaks **no** rule; we combine the violations with a logical "or" (do not add up the rates: one row can break several rules).

```python
viol = np.column_stack([m.to_numpy() for _, _, m in rules]).any(axis=1)
by_dim = {d: round(float(100 * (1 - np.column_stack([m.to_numpy() for dd, _, m in rules if dd == d]).any(axis=1).mean())), 1) for d in dict.fromkeys(d for d, _, _ in rules)}
score = round(float(100 * (1 - viol.mean())), 1)
print("overall score:", score, "|", by_dim)
print("sum of the rates:", round(snapshot["rate (%)"].sum(), 2), "% > rate of rows affected:", round(100 * viol.mean(), 2), "%")
```
<!--output-->
```text
overall score: 87.4 | {'completeness': 98.5, 'validity': 98.9, 'uniqueness': 91.4, 'consistency': 98.2}
sum of the rates: 13.05 % > rate of rows affected: 12.6 %
```

**Step 3: the decision.**

```python
def decision(s):
    return "publish" if s >= 95 else "publish and alert the owner of the source" if s >= 85 else "stop the load"
print(score, "->", decision(score))
month = typ["date"].dt.month
print("rate of faulty rows by month (%):", (pd.Series(viol, index=typ.index).groupby(month).mean() * 100).round(1).tolist())
```
<!--output-->
```text
87.4 -> publish and alert the owner of the source
rate of faulty rows by month (%): [13.0, 13.6, 12.5, 11.7, 13.0, 11.9, 13.0, 13.6, 11.7, 13.4, 11.8, 12.1]
```

**Step 4: the profiling that changes the rule.** Which identifiers hide behind the "unknown customers"?

```python
unknown = typ.loc[orphan(typ, "customer_id", known_customers), "customer_id"]
print(unknown.value_counts().to_string())
without_anonymous = orphan(typ, "customer_id", known_customers | {999999})
print("violations of \"known customer\" when identifier 999999 is accepted:", int(without_anonymous.sum()))
```
<!--output-->
```text
customer_id
999999    359
violations of "known customer" when identifier 999999 is accepted: 0
```

The 359 "unknown customers" are **a single identifier**, 999999, the default value for sales without an account. Once this case is recognized as legitimate, the rule has no violations left: the quality rule encoded a **business decision** that had to be made explicit.

### Application 5.5 — An executable data contract (section 5.2.7)

**Goal.** Write the contract of an export, enforce it when each batch arrives, and separate what **blocks** from what only **alerts**.

**Step 1: the contract and its checker.** The contract says which columns we expect, which ones can never be empty, and the rate of empty values tolerated elsewhere. The checker returns the list of breaches, split into *errors* (we stop) and *warnings* (we notify).

```python
contract = {"columns": ["order_id", "date", "customer_id", "product_id", "quantity", "unit_price"],
            "not_null": ["order_id", "date", "customer_id", "product_id"], "max_empty_rate": {"quantity": 0.02, "unit_price": 0.0}}

def verify(batch, contract):
    errors, warns = [], []
    errors += [f"missing column: {c}" for c in contract["columns"] if c not in batch.columns]
    warns += [f"unexpected column: {c}" for c in batch.columns if c not in contract["columns"]]
    errors += [f"forbidden empties: {c}" for c in contract["not_null"] if c in batch.columns and batch[c].isna().any()]
    errors += [f"too many empties in {c}: {batch[c].isna().mean():.1%}" for c, m in contract["max_empty_rate"].items() if c in batch.columns and batch[c].isna().mean() > m]
    return errors, warns
```

**Step 2: four trial batches.** Today's batch, a batch where a column is renamed, a batch where a column is added, and a batch where a required field is partly empty.

```python
trials = {"today's batch": raw,
          "renamed column": raw.rename(columns={"quantity": "qty"}),
          "added column": raw.assign(channel="Website"),
          "empty customer identifier": raw.assign(customer_id=raw["customer_id"].where(raw.index % 500 != 0))}
for name, batch in trials.items():
    e, w = verify(batch, contract)
    print(f"{name:26s} errors={e} | warnings={w}")
```
<!--output-->
```text
today's batch              errors=[] | warnings=[]
renamed column             errors=['missing column: quantity'] | warnings=['unexpected column: qty']
added column               errors=[] | warnings=['unexpected column: channel']
empty customer identifier  errors=['forbidden empties: customer_id'] | warnings=[]
```

**Step 3: plug it into the load.** Only **errors** stop it; a warning is logged and the load goes on.

```python
def load_if_compliant(batch):
    e, w = verify(batch, contract)
    if e:
        return f"REFUSED ({len(e)} error(s))"
    return f"loaded ({len(w)} warning(s))"
print({name: load_if_compliant(batch) for name, batch in trials.items()})
```
<!--output-->
```text
{"today's batch": 'loaded (0 warning(s))', 'renamed column': 'REFUSED (1 error(s))', 'added column': 'loaded (1 warning(s))', 'empty customer identifier': 'REFUSED (1 error(s))'}
```

An **added** column does not prevent the load (it is ignored and logged); a **missing** column or an **empty** required field stops it. The contract separates what breaks the pipeline from what merely deserves a notice.

### Application 5.6 — Matching the products (sections 5.3.2 to 5.3.4)

**Goal.** For each of the supplier's 40 descriptions, find the right product in the catalog, and measure what **each level** of text preparation is worth.

**Step 1: see the problem.** No common key, but labels that look alike.

```python
truth_p = read_source("truth_products")
right = dict(zip(truth_p["supplier_ref"], truth_p["product_id"]))
print(supplier.merge(truth_p, on="supplier_ref").merge(catalog[["product_id", "label"]], on="product_id")
      [["description", "label"]].head(6).to_string(index=False))
```
<!--output-->
```text
        description           label
 Dish  cotton (lot)  Dish in cotton
         Glass dish   Dish in glass
Dish  ceramic (lot) Dish in ceramic
       Ceramic bowl Bowl in ceramic
        BOWL cotton  Bowl in cotton
   Bowl  wool (lot)    Bowl in wool
```

**Step 2: a search function, with the text preparation as a parameter.**

```python
def best_product(description, prepare, measure=fuzz.ratio):
    scores = [measure(prepare(description), prepare(l)) for l in catalog["label"]]
    k = int(np.argmax(scores))
    return catalog["product_id"][k], scores[k]

def right_answers(prepare, measure=fuzz.ratio):
    return sum(best_product(d, prepare, measure)[0] == right[r] for r, d in zip(supplier["supplier_ref"], supplier["description"]))
levels = {"raw texts": str, "lowercase": lambda s: str(s).lower(), "partial normalization": lambda s: normalize(s, expand=False, sort=False),
          "full normalization": normalize}
print(pd.Series({n: right_answers(p) for n, p in levels.items()}, name="right answers out of 40").to_string())
```
<!--output-->
```text
raw texts                29
lowercase                37
partial normalization    37
full normalization       40
```

**Step 3: compare the measures on raw texts.** Can a "smarter" measure replace normalization?

```python
measures = {"ratio (insertions and deletions)": fuzz.ratio, "token_sort_ratio": fuzz.token_sort_ratio, "token_set_ratio": fuzz.token_set_ratio, "partial_ratio": fuzz.partial_ratio}
print(pd.Series({n: right_answers(str, m) for n, m in measures.items()}, name="right answers out of 40 (raw texts)").to_string())
```
<!--output-->
```text
ratio (insertions and deletions)    29
token_sort_ratio                    28
token_set_ratio                     23
partial_ratio                       18
```

No measure goes from 29 to 40 on the raw texts: `token_sort_ratio` even drops to 28, because **case** still separates "BOWL cotton" from "Bowl in cotton". Preparing the text matters more than the measure: what the raw labels lack is the work of `normalize`, not a cleverer formula.

**Step 4: the price clue.** Is the cost price always between 45% and 65% of the list price? If so, we can rule out incompatible candidates.

```python
tracked = supplier.assign(product_id=supplier["supplier_ref"].map(right)).merge(catalog[["product_id", "list_price"]], on="product_id")
price_ratio = tracked["cost_price"] / tracked["list_price"]
print("cost price / list price: min", round(price_ratio.min(), 3), "| max", round(price_ratio.max(), 3))
```
<!--output-->
```text
cost price / list price: min 0.45 | max 0.647
```

**Step 5: the exact join on the normalized text.** If normalization is enough, no fuzzy measure is needed.

```python
key_cat = catalog.assign(key=catalog["label"].map(normalize))
key_sup = supplier.assign(key=supplier["description"].map(normalize))
joined = key_sup.merge(key_cat[["key", "product_id"]], on="key", how="left")
print("descriptions without a match:", int(joined["product_id"].isna().sum()), "| duplicate catalog keys:", int(key_cat["key"].duplicated().sum()),
      "| right answers:", int((joined["product_id"] == joined["supplier_ref"].map(right)).sum()))
```
<!--output-->
```text
descriptions without a match: 0 | duplicate catalog keys: 0 | right answers: 40
```

A simple **exact join** on the normalized text finds all 40 products, with no duplicate key on the catalog side: here, fuzzy similarity is not needed. The cost price (45% to 65% of the list price) remains a good **safeguard** when two labels are ambiguous.

### Application 5.7 — Matching the customers (sections 5.3.5 to 5.3.7)

**Goal.** Find the duplicates in the CRM with blocking, name similarity and cross-checks, measure precision and recall, route the doubtful cases, then merge.

**Step 1: prepare the working table.** `crm_with_typos` adds the truth (`true_id`) and typos in the last name of 35% of the recent duplicates.

```python
cl, n_typos = crm_with_typos(crm, read_source("truth_customers"))
for c in ["first_name", "last_name", "city"]:
    cl[c + "_n"] = cl[c].map(lambda s: normalize(s, expand=False, sort=False))
n_true = int(cl.groupby("true_id").size().pipe(lambda g: g * (g - 1) // 2).sum())
print(len(cl), "records |", cl["true_id"].nunique(), "people |", n_true, "duplicate pairs |", n_typos, "typos added")
```
<!--output-->
```text
5000 records | 4200 people | 800 duplicate pairs | 288 typos added
```

**Step 2: the cost of blocking.** How many pairs would we have to compare with each key?

```python
def block_pairs(cols):
    g = cl.groupby(cols).size()
    return int((g * (g - 1) // 2).sum())
for name, cols in {"same city": ["city_n"], "first name + city": ["first_name_n", "city_n"], "first name + city + date": ["first_name_n", "city_n", "signup_date"]}.items():
    print(f"{name:26s}{block_pairs(cols):>10,}")
print("all pairs:", f"{len(cl) * (len(cl) - 1) // 2:,}")
```
<!--output-->
```text
same city                  1,041,310
first name + city             53,153
first name + city + date         828
all pairs: 12,497,500
```

**Step 3: compare the names within the blocks, and evaluate.** The narrow blocking keeps only 828 pairs; we score each one with Jaro-Winkler on the last name, then measure at several thresholds.

```python
pairs = candidate_pairs(cl, ["first_name_n", "city_n", "signup_date"])
scores = np.array([JaroWinkler.similarity(cl["last_name_n"][i], cl["last_name_n"][j]) for i, j in pairs])
correct = np.array([cl["true_id"][i] == cl["true_id"][j] for i, j in pairs])
rows = [(th, int((scores >= th).sum()), round(100 * correct[scores >= th].mean(), 1), round(100 * correct[scores >= th].sum() / n_true, 1)) for th in (0.7, 0.8, 0.9, 0.95, 1.0)]
print(pd.DataFrame(rows, columns=["threshold", "pairs merged", "precision (%)", "recall (%)"]).to_string(index=False))
```
<!--output-->
```text
 threshold  pairs merged  precision (%)  recall (%)
      0.70           803           99.6       100.0
      0.80           803           99.6       100.0
      0.90           803           99.6       100.0
      0.95           729           99.7        90.9
      1.00           530           99.6        66.0
```

**Step 4: three zones.** Automatic merge from 0.95 up, review between 0.80 and 0.95, kept apart below.

```python
zones = pd.cut(scores, [-1, 0.80, 0.95, 2], right=False, labels=["kept apart", "review", "automatic merge"])
print(pd.DataFrame({"zone": zones, "true": correct}).groupby("zone", observed=True)["true"].agg(pairs="size", true_duplicates="sum").to_string())
```
<!--output-->
```text
                 pairs  true_duplicates
zone                                   
kept apart          25                0
review              74               73
automatic merge    729              727
```

At the 0.95 threshold, the automatic merge is wrong only twice out of 729; the review concerns 74 pairs. Of the 25 least similar pairs, **none** is a duplicate. The three wrong merges at the 0.80 threshold are people with the same name who signed up on the same day.

**Step 5: the golden record.** We link the merged pairs (connected components of a graph), then keep the oldest record of each group.

```python
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
merges = [(i, j) for (i, j), s in zip(pairs, scores) if s >= 0.80]
m = coo_matrix(([1] * len(merges), ([i for i, _ in merges], [j for _, j in merges])), shape=(len(cl), len(cl)))
cl["group"] = connected_components(m, directed=False)[1]
golden = cl.sort_values("crm_id").groupby("group").first()
print("records:", len(cl), "-> golden records:", len(golden), "| real people:", cl["true_id"].nunique())
```
<!--output-->
```text
records: 5000 -> golden records: 4198 | real people: 4200
```

Five thousand records become 4,198 people, against 4,200 in reality: the two missing records come from the people with the same name who were wrongly merged.

### Application 5.8 — Lineage and pseudonymization (sections 5.4.2 to 5.4.5)

**Goal.** Have the pipeline record its steps, query the resulting graph, then pseudonymize a column and measure how much of it an attacker recovers.

**Step 1: a lineage log.**

```python
log = LineageLog()
log.record("loading", ["orders_export"], ["stg_orders"], len(raw), len(raw))
log.record("typing and deduplication", ["stg_orders"], ["typed_orders"], len(raw), len(unique))
log.record("validation", ["typed_orders", "customers_crm", "product_catalog"], ["clean_orders", "rejected_orders"], len(unique), len(clean_a))
log.record("mart by category", ["clean_orders", "product_catalog"], ["mart_revenue_category"], len(clean_a), 4)
print(log.table().assign(inputs=lambda d: d["inputs"].map(", ".join), outputs=lambda d: d["outputs"].map(", ".join)).to_string(index=False))
```
<!--output-->
```text
                    step                                       inputs                       outputs  rows_in  rows_out
                 loading                                orders_export                    stg_orders    19700     19700
typing and deduplication                                   stg_orders                  typed_orders    19700     18000
              validation typed_orders, customers_crm, product_catalog clean_orders, rejected_orders    18000     17218
        mart by category                clean_orders, product_catalog         mart_revenue_category    17218         4
```

**Step 2: walk up and down the graph.** A single function does the work of the book's `upstream` and `downstream`.

```python
def neighbors(table, steps, direction):
    start, end = ("outputs", "inputs") if direction == "upstream" else ("inputs", "outputs")
    found = set()
    for e in steps:
        if table in e[start]:
            for t in e[end]:
                found |= {t} | neighbors(t, steps, direction)
    return found
print("upstream of mart_revenue_category:", sorted(neighbors("mart_revenue_category", log.steps, "upstream")))
print("downstream of product_catalog:", sorted(neighbors("product_catalog", log.steps, "downstream")))
```
<!--output-->
```text
upstream of mart_revenue_category: ['clean_orders', 'customers_crm', 'orders_export', 'product_catalog', 'stg_orders', 'typed_orders']
downstream of product_catalog: ['clean_orders', 'mart_revenue_category', 'rejected_orders']
```

**Step 3: the bare hash against the secret key.** The attacker knows the format of the addresses (`first.lastN@example.test`) and has the lists of first and last names: 1.6 million candidates.

```python
def fingerprint(v):           return hashlib.sha256(v.lower().encode()).hexdigest()
def pseudonym(v, key):        return hmac.new(key, v.lower().encode(), hashlib.sha256).hexdigest()
emails = crm["email"].str.lower().unique()
first_names, last_names = sorted(set(crm["first_name"].str.lower())), sorted(set(crm["last_name"].str.lower()))
dictionary = {fingerprint(f"{p}.{n}{i}@example.test") for p in first_names for n in last_names for i in range(1, 5001)}
bare = [fingerprint(e) for e in emails]
protected = [pseudonym(e, b"the-shop-secret-key") for e in emails]
print("candidates:", len(dictionary), "| addresses:", len(emails))
print("recovered with the bare hash:", sum(x in dictionary for x in bare), "| with the secret key:", sum(x in dictionary for x in protected))
```
<!--output-->
```text
candidates: 1600000 | addresses: 4200
recovered with the bare hash: 4200 | with the secret key: 0
```

**Step 4: quasi-identifiers.** Even without an email, how many people are **unique** given the attributes we keep?

```python
people = cl.drop_duplicates("true_id").assign(year=lambda d: d["signup_date"].str[:4])
def share_unique(cols):
    return round(float(100 * (people.groupby(cols)["true_id"].transform("size") == 1).mean()), 1)
print({"city + first name": share_unique(["city", "first_name"]), "+ signup year": share_unique(["city", "first_name", "year"]),
       "+ signup date": share_unique(["city", "first_name", "signup_date"])})
```
<!--output-->
```text
{'city + first name': 0.0, '+ signup year': 1.5, '+ signup date': 99.1}
```

With the city and the first name, nobody is unique; with the signup year, 1.5% are; with the **exact date**, 99.1%. Pseudonymizing the email alone therefore does not protect people: the **combination** of attributes re-identifies them.

### Application 5.9 — Collecting from the local site (sections 5.5.3 to 5.5.6)

**Goal.** Read `robots.txt`, extract the catalog from an HTML page, go through a paginated API that refuses one request in seven, and guard against a change of layout. Everything happens on your machine.

**Step 1: start the demo site.** `local_server` runs the server in a thread and closes it at the end of the `with` block.

```python
import requests
from bs4 import BeautifulSoup
from urllib import robotparser
reviews_demo = pd.read_csv("data/reviews.csv").head(400).fillna("")
with local_server(catalog, reviews_demo) as base:
    robots = robotparser.RobotFileParser(base + "/robots.txt"); robots.read()
    print("catalog allowed:", robots.can_fetch("*", base + "/catalog"), "| /private/ allowed:", robots.can_fetch("*", base + "/private/customers"),
          "| delay requested:", robots.crawl_delay("*"), "s")
    print("forced access to /private/customers: code", requests.get(base + "/private/customers", timeout=5).status_code)
```
<!--output-->
```text
catalog allowed: True | /private/ allowed: False | delay requested: 1 s
forced access to /private/customers: code 403
```

**Step 2: scrape the catalog page.**

```python
def extract(html):
    soup = BeautifulSoup(html, "html.parser")
    return pd.DataFrame([{"product_id": d["data-id"], "label": d.select_one(".name").text, "price": float(d.select_one(".price").text.replace("$", ""))}
                         for d in soup.select("div.product")])
with local_server(catalog, reviews_demo) as base:
    page = extract(requests.get(base + "/catalog", timeout=5).text)
print(page.shape, "| identical to the catalog:", bool((page["product_id"] == catalog["product_id"]).all() and np.allclose(page["price"], catalog["list_price"])))
```
<!--output-->
```text
(48, 3) | identical to the catalog: True
```

**Step 3: the paginated API, first without precautions.** The server refuses one request in seven (code 429). How many reviews does the naive collector lose, and does it know?

```python
with local_server(catalog, reviews_demo) as base:
    responses = [requests.get(f"{base}/api/reviews?page={p}&size=25", timeout=5) for p in range(1, 17)]
received = sum(len(r.json()["results"]) for r in responses if r.status_code == 200)
print("codes:", [r.status_code for r in responses])
print("reviews received:", received, "out of", len(reviews_demo))
```
<!--output-->
```text
codes: [200, 200, 200, 200, 200, 200, 429, 200, 200, 200, 200, 200, 200, 429, 200, 200]
reviews received: 350 out of 400
```

**Step 4: the robust collector.** It tries again after a 429, with an increasing wait, and stops after a bounded number of attempts.

```python
def read_page(session, url, attempts=5):
    for k in range(attempts):
        r = session.get(url, timeout=5)
        if r.status_code == 429:
            time.sleep(float(r.headers.get("Retry-After", 0)) + 0.01 * 2 ** k); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError(f"gave up after {attempts} attempts: {url}")

with local_server(catalog, reviews_demo) as base:
    s, collected, page_no = requests.Session(), [], 1
    while page_no:
        response = read_page(s, f"{base}/api/reviews?page={page_no}&size=25")
        collected += response["results"]; page_no = response["next"]
c = pd.DataFrame(collected)
print(len(c), "reviews | unique identifiers:", c["review_id"].nunique(), "| identical to the source:", c["text"].tolist() == reviews_demo["text"].tolist())
```
<!--output-->
```text
400 reviews | unique identifiers: 400 | identical to the source: True
```

**Step 5: the layout changes.** The `div.product` selector no longer finds anything in `/catalog-v2`; a volume check detects it.

```python
with local_server(catalog, reviews_demo) as base:
    v2 = requests.get(base + "/catalog-v2", timeout=5).text
found = len(extract(v2))
print("products found in the new page:", found, "| article[id] finds:", len(BeautifulSoup(v2, "html.parser").select("article[id]")))
print("volume check:", "OK" if found >= 40 else "ALERT: empty or truncated result, load stopped")
```
<!--output-->
```text
products found in the new page: 0 | article[id] finds: 48
volume check: ALERT: empty or truncated result, load stopped
```

## Exercises

The exercises are ordered by difficulty (⭐ direct calculation, ⭐⭐ reasoning, ⭐⭐⭐ synthesis or experiment). Try them **by hand first**; the solutions follow.

### Exercise 5.1 ⭐ — The conservation equation (sections 5.1.3 and 5.1.4)

A pipeline reads **12,400** rows. It sets aside **1,100** duplicates, rejects **4%** of the remaining rows, and loads the rest.

(a) How many rows are rejected? How many are loaded?
(b) Write the conservation equation and check it.
(c) The next day, it reads 12,600 rows, sets aside 1,150 duplicates, rejects 600 rows and loads 10,850. The alert threshold is a reject rate of 5% **of the remaining rows**. What should the pipeline do?

### Exercise 5.2 ⭐⭐ — Idempotent or not? (section 5.1.7)

For each operation, say whether it is **idempotent** (running it again gives the same result as a single run) and, if not, how to fix it.

(a) `INSERT INTO sales SELECT * FROM batch` into a table without a key.
(b) `INSERT … ON CONFLICT (id) DO UPDATE SET amount = excluded.amount`.
(c) `DELETE FROM sales WHERE batch = 7` followed by the insertion of batch 7.
(d) `UPDATE stock SET quantity = quantity - 3`.
(e) Writing the file `sales_2025-12-31.parquet`, overwriting the previous one if it exists.
(f) Adding a line "load finished" at the end of a log file.

### Exercise 5.3 ⭐⭐⭐ — The watermark that loses rows (section 5.1.7)

Each order of the first three months of 2025 reaches the warehouse with a **delay**: 90% arrive the same day, 10% between 1 and 30 days later (seed 0). Every night, from January 1 to April 30, a pipeline loads the new rows. Compare two methods: **A**, load the rows whose order date is later than the latest date already loaded (the watermark); **B**, load the rows that arrived since the previous night. How many rows does each method lose?

### Exercise 5.4 ⭐ — Which dimension? (section 5.2.2)

Assign each defect to a dimension of quality (completeness, validity, uniqueness, consistency, accuracy, freshness).

(a) The "phone" field is empty for 18% of the customers.
(b) An order is dated February 31.
(c) The same customer appears under two numbers.
(d) On Monday, the sales dashboard shows last Thursday's figures.
(e) An order refers to a product that does not exist in the catalog.
(f) A product is sold for \$12 although its cost price is \$15.

### Exercise 5.5 ⭐⭐ — A score without the wrong formula (section 5.2.4)

On 10,000 rows, we measure: 300 empty values (completeness), 150 values outside the domain (validity), 500 duplicates (uniqueness) and 50 orphan references (consistency). One hundred rows combine a duplicate **and** an empty value.

(a) How many rows are faulty? What is the overall score?
(b) What does the book's grid decide (≥ 95% publish; 85 to 95% publish and alert; < 85% stop)?
(c) If we did not know the overlap, between which bounds could the score lie?

### Exercise 5.6 ⭐⭐ — A statistical rule and its threshold (section 5.2.6)

We want to flag, as a warning, the prices that are "unlikely for their product": those that exceed **k times the median** price of that product. (a) How many rows are flagged for k = 3, 4, 5 and 8? (b) How should we choose k? (c) Are the flagged rows spread evenly across the product categories?

### Exercise 5.7 ⭐ — Levenshtein by hand (section 5.3.3)

(a) What is the Levenshtein distance between "kitten" and "sitting"? Give a sequence of operations.
(b) What is the normalized similarity $1-d/\max(|a|,|b|)$ between "sophie" and "sofie"?
(c) "John Dawson" and "Dawson John" refer to the same person, but their Levenshtein distance is high. Which treatment from the book solves the problem?

### Exercise 5.8 ⭐⭐ — Precision, recall, costs (section 5.3.6)

A database contains **100** true duplicate pairs. Depending on the similarity threshold:

| Threshold | Pairs merged | Of which true |
|---|---|---|
| 0.95 | 60 | 59 |
| 0.80 | 130 | 95 |
| 0.60 | 400 | 100 |

(a) Compute precision, recall and F1 for each threshold.
(b) A wrong merge costs **10** (two people melted into one, hard to undo) and a duplicate left in place costs **1**. Which threshold minimizes the total cost?
(c) What if both errors cost 1?

### Exercise 5.9 ⭐⭐⭐ — Choosing a blocking key (section 5.3.5)

A blocking key must be **economical** (few pairs) and **safe** (it does not separate true duplicates). On the table `cl` of application 5.7 (with its typos), evaluate five keys: the city; the first name and the city; the first name and the signup date; the first three letters of the last name and the city; the signup date alone. For each one, give the number of pairs to compare and the share of the 800 true pairs that it keeps (the **pair completeness**). Then add typos to the **first name** (the first letter missing, for 35% of the recent duplicates): what happens to the completeness of the key "first name + signup date"? Propose a **multiple blocking** (the union of two keys) and evaluate it.

### Exercise 5.10 ⭐ — k-anonymity by hand (section 5.4.5)

Eight people, with their city and year of birth: 1 (A, 1990), 2 (A, 1990), 3 (A, 1991), 4 (B, 1990), 5 (B, 1991), 6 (B, 1991), 7 (B, 1992), 8 (C, 1990). Cities A and C are in the North region, B in the South region.

(a) What is the *k* of the table if we keep only the city?
(b) With the city and the year of birth: what is *k*, and what share of the people is unique?
(c) Propose a generalization that gives **k ≥ 4**.

### Exercise 5.11 ⭐⭐ — Does a public salt protect? (section 5.4.5)

We replace the email with `sha256(salt + email)`, with a salt that is **the same for every row and published** in the documentation of the dataset. An attacker has the same dictionary of 1.6 million candidates as in application 5.8. (a) How many addresses do they recover? (b) What distinguishes this salt from a secret key? (c) What would have to change for the attack to fail?

### Exercise 5.12 ⭐⭐ — An extractor that survives a change of page (sections 5.5.4 to 5.5.6)

(a) By hand: a collector tries a request at most 5 times, waiting 1, 2, 4, then 8 seconds between two attempts. What is the total wait in the worst case?
(b) The server refuses one request in seven. To collect 16 pages, how many requests are sent in total?
(c) Write a function `extract_any(html)` that returns the same table for both layouts (`/catalog` and `/catalog-v2`), and check that it finds the 48 products with their prices.

## Solutions

### Solution 5.1

(a) Remaining rows: $12{,}400-1{,}100=11{,}300$. Rejects: $0.04\times11{,}300=452$. Rows loaded: $11{,}300-452=10{,}848$.

(b) Inputs − duplicates − rejects = outputs: $12{,}400-1{,}100-452=10{,}848$. ✔

(c) Remaining rows: $12{,}600-1{,}150=11{,}450$. Reject rate: $600/11{,}450\approx5.24\%$, above the 5% threshold. The pipeline **stops the load** and warns a human: the day before, the rate was 4%, and this jump is the sign of an incident at the source. (The equation still holds: $12{,}600-1{,}150-600=10{,}850$; a conservation equation that holds is **not** proof of quality, only proof that nothing was lost.)

### Solution 5.2

(a) **Not idempotent**: each rerun adds the rows once more. Fix: declare a key and merge (*upsert*).
(b) **Idempotent**: a second run writes the same values on the same keys.
(c) **Idempotent**: we replace the whole batch with itself. This holds provided the deletion and the insertion happen in **a single transaction**: otherwise a failure between the two loses the batch.
(d) **Not idempotent**: each rerun removes 3 units. Fix: write an **absolute value** (`SET quantity = <value computed from the batch>`), not an increment.
(e) **Idempotent**: the name depends on the business date, and overwriting gives the same file.
(f) **Not idempotent**: the line is added at each run. For a log this is intended (we keep the history), but then we must **not read it as a state**.

### Solution 5.3

We simulate the delays, then play 120 nights with each method.

```python
typ_q1 = clean_b[clean_b["month"] <= 3].copy()
rng = np.random.default_rng(0)
delay = np.where(rng.random(len(typ_q1)) < 0.10, rng.integers(1, 31, len(typ_q1)), 0)
typ_q1["arrival"] = typ_q1["date"] + pd.to_timedelta(delay, unit="D")

watermark, loaded_a, loaded_b = pd.Timestamp("2024-12-31"), set(), set()
for night in pd.date_range("2025-01-01", "2025-04-30"):
    available = typ_q1[typ_q1["arrival"] <= night]                                  # what has reached the warehouse
    new_a = available[available["date"] > watermark]                                # A: filter on the business date
    new_b = available[available["arrival"] > night - pd.Timedelta(days=1)]          # B: filter on the arrival date
    loaded_a |= set(new_a["order_id"]); loaded_b |= set(new_b["order_id"])
    watermark = max(watermark, new_a["date"].max() if len(new_a) else watermark)
print("rows to load:", len(typ_q1), "| late:", int((delay > 0).sum()), "| lost by A:", len(typ_q1) - len(loaded_a), "| lost by B:", len(typ_q1) - len(loaded_b))
```
<!--output-->
```text
rows to load: 4210 | late: 438 | lost by A: 438 | lost by B: 0
```

Method A **loses 438 rows out of 4,210** (10.4%), that is, **every** late row, even those that are only one day late: each night, the orders that arrived on time push the watermark up to the current day, and whatever arrives later with an earlier date is never read. Method B loses nothing, because the arrival date **always increases**: a row cannot arrive "before" the previous night. The price to pay is storing this technical date, but we get it for free with the loading metadata (`_loaded_on`).

### Solution 5.4

(a) **Completeness**: an expected value is absent.
(b) **Validity**: the date does not belong to the domain of possible dates.
(c) **Uniqueness**: one real thing is represented twice (one customer, two numbers).
(d) **Freshness**: the data is too old for its intended use.
(e) **Consistency**: a reference does not find its target between two sources.
(f) **Accuracy** (or business consistency): the value contradicts a trusted cross-check (the cost price exceeds the selling price). We can only detect it by comparing it with a **reference**.

### Solution 5.5

(a) Distinct faulty rows: $300+150+500+50-100=900$ (we subtract the 100 rows counted twice). Score: $1-900/10{,}000=91\%$.

(b) 91% is between 85% and 95%: we **publish and alert** the owner of the source.

(c) Without knowing the overlap, the number of faulty rows is at least $\max(300,150,500,50)=500$ (if all the other violations fall on the duplicates) and at most $300+150+500+50=1{,}000$ (no overlap). The score is therefore **between 90% and 95%**: the decision remains "publish and alert", unless the result lands exactly on 95%. This is why we compute the logical "or" row by row instead of adding up the rates.

### Solution 5.6

```python
median = typ.groupby("product_id")["unit_price"].transform("median")
for k in (3, 4, 5, 8):
    print(f"k = {k}: {int((typ['unit_price'] > k * median).sum())} rows flagged")
by_cat = typ[typ["unit_price"] > 5 * median].merge(catalog[["product_id", "category"]], on="product_id")["category"].value_counts()
print("breakdown by category for k = 5:", by_cat.to_dict())
```
<!--output-->
```text
k = 3: 660 rows flagged
k = 4: 186 rows flagged
k = 5: 57 rows flagged
k = 8: 7 rows flagged
breakdown by category for k = 5: {'D': 16, 'A': 15, 'B': 14, 'C': 12}
```

(a) The number of flagged rows collapses as k increases: 660 for k = 3, 186 for k = 4, 57 for k = 5, 7 for k = 8.
(b) The right k is the one that flags a **number of rows a human can review** while letting normal variations through: with k = 3, 660 rows (3.4%) swamp the review; with k = 8, only seven rows are flagged and doubtful prices slip through. **k = 5** (57 rows, 0.3%) is a good compromise; a sample checked by hand (20 flagged rows) tells whether we are catching errors or just unusual but genuine prices.
(c) The rows flagged for k = 5 are spread almost evenly across the categories (D: 16, A: 15, B: 14, C: 12): the rule does not target one category in particular. If they had been concentrated in one of them, we would have suspected a natural spread in its prices, and refined the rule **by category**.

### Solution 5.7

(a) The distance is **3**: *kitten* → *sitten* (replace k with s) → *sittin* (replace e with i) → *sitting* (insert g).
(b) *sophie* → *sofie* takes 2 operations (replace p with f, delete h): $d=2$, maximum length 6, similarity $1-2/6\approx0.667$.
(c) **Token-based comparison** (*token sort*), or the normalization that **sorts the words**, makes the order irrelevant.

```python
print(Levenshtein.distance("kitten", "sitting"), Levenshtein.distance("sophie", "sofie"),
      round(Levenshtein.normalized_similarity("sophie", "sofie"), 3), "|", round(fuzz.ratio("John Dawson", "Dawson John")),
      round(fuzz.token_sort_ratio("John Dawson", "Dawson John")))
```
<!--output-->
```text
3 2 0.667 | 55 100
```

The first two numbers confirm the distances (3 and 2), then comes the similarity 0.667. To the right of the bar, the similarity ratio (as a percentage) is **55** for "John Dawson" against "Dawson John" and **100** once the words are sorted.

### Solution 5.8

(a)

| Threshold | Precision | Recall | F1 |
|---|---|---|---|
| 0.95 | $59/60=0.983$ | $59/100=0.59$ | $0.738$ |
| 0.80 | $95/130=0.731$ | $95/100=0.95$ | $0.826$ |
| 0.60 | $100/400=0.25$ | $100/100=1$ | $0.4$ |

(b) Cost = $10\times$ wrong merges + $1\times$ duplicates left. Threshold 0.95: $10\times1+41=51$. Threshold 0.80: $10\times35+5=355$. Threshold 0.60: $10\times300+0=3{,}000$. **The 0.95 threshold** wins clearly: when a wrong merge is expensive, we demand high precision and send the rest to the **review queue**.

(c) With equal costs: 0.95 → $1+41=42$; 0.80 → $35+5=40$; 0.60 → $300$. **The 0.80 threshold** becomes the best, by a small margin. The threshold is always chosen from the costs, not from precision alone or F1 alone.

### Solution 5.9

```python
true_pairs = {frozenset(p) for p in candidate_pairs(cl, ["true_id"])}
cl["last3"] = cl["last_name_n"].str[:3]
def evaluate(d, cols):
    P = {frozenset(p) for p in candidate_pairs(d, cols)}
    return len(P), round(100 * len(P & true_pairs) / len(true_pairs), 1)
keys = {"city": ["city_n"], "first name + city": ["first_name_n", "city_n"], "first name + date": ["first_name_n", "signup_date"],
        "3 letters of last name + city": ["last3", "city_n"], "date alone": ["signup_date"]}
print(pd.DataFrame([(n, *evaluate(cl, c)) for n, c in keys.items()], columns=["key", "pairs", "pair completeness (%)"]).to_string(index=False))
```
<!--output-->
```text
                          key   pairs  pair completeness (%)
                         city 1041310                  100.0
            first name + city   53153                  100.0
            first name + date    1227                  100.0
3 letters of last name + city   61329                   79.9
                   date alone    9595                  100.0
```

**Pair completeness** is the recall of the blocking: a pair that is not in the same block will **never be compared**, however careful the score. Four keys keep all 800 true pairs, but at very different costs: "first name + date" requires 1,227 pairs, "date alone" nearly 9,600, "city" more than a million. The key "three letters of the last name + city" is **not very safe**: it loses 20.1% of the true pairs, because the typo in the last name often hits one of the first three letters.

Now let us add typos to the first name of the recent duplicates, and compare two single keys with their union.

```python
rng = np.random.default_rng(7)
cl2 = cl.copy()
hit = cl2.index[(cl2["crm_id"] > 4200) & (rng.random(len(cl2)) < 0.35)]
cl2.loc[hit, "first_name_n"] = cl2.loc[hit, "first_name_n"].str[1:]                     # first letter missing
only_a, only_b = ["first_name_n", "signup_date"], ["last3", "signup_date"]
union = {frozenset(p) for c in (only_a, only_b) for p in candidate_pairs(cl2, c)}
print("first name + date:", evaluate(cl2, only_a), "| 3 letters of last name + date:", evaluate(cl2, only_b))
print("union of the two keys:", len(union), "pairs,", round(100 * len(union & true_pairs) / len(true_pairs), 1), "% of the true pairs")
```
<!--output-->
```text
first name + date: (881, 61.5) | 3 letters of last name + date: (1181, 79.9)
union of the two keys: 1634 pairs, 92.0 % of the true pairs
```

"First name + date", safe until now, keeps only **61.5%** of the true pairs; "3 letters of last name + date" keeps **79.9%** of them. Each key fails on **different** typos (the first name for one, the last name for the other), so their **union** rises to **92.0%** with 1,634 pairs to compare. It does not find the duplicates that have a typo in the first name **and** in the first three letters of the last name: multiple blocking reduces the risk, it does not remove it.

### Solution 5.10

(a) Groups: A = {1, 2, 3} (3 people), B = {4, 5, 6, 7} (4), C = {8} (1). The smallest group has 1 person: **k = 1** (person 8 is unique).

(b) Groups (city, year): (A, 1990) = 2, (A, 1991) = 1, (B, 1990) = 1, (B, 1991) = 2, (B, 1992) = 1, (C, 1990) = 1. **k = 1**, and people 3, 4, 7 and 8 are unique: **4 out of 8, or 50%**.

(c) We generalize: the city becomes the **region**, the year becomes the **decade** (all the years in the 1990s merge). Groups: North = {1, 2, 3, 8} (4 people), South = {4, 5, 6, 7} (4). So **k = 4**. The price is a loss of precision: we no longer know the city or the exact year.

### Solution 5.11

```python
public_salt = "salt-published-in-the-documentation:"
salted = {hashlib.sha256((public_salt + e).encode()).hexdigest() for e in emails}
salted_dictionary = {hashlib.sha256((public_salt + f"{p}.{n}{i}@example.test").encode()).hexdigest() for p in first_names for n in last_names for i in range(1, 5001)}
print("addresses recovered with the public salt:", len(salted & salted_dictionary), "out of", len(salted))
```
<!--output-->
```text
addresses recovered with the public salt: 4200 out of 4200
```

(a) The attacker **recovers every address**: all they have to do is recompute their dictionary with the known salt. A public salt has a single merit, defeating **generic** precomputed tables (the ones found online); it does not stop a targeted attack.
(b) A **secret key** is known only to the organization: without it, the attacker cannot precompute anything, and each attempt would require access to the system. It is the **secret** that protects, not the function.
(c) Use an **HMAC with a secret key** (as in application 5.8), kept **outside the dataset** and renewed if it leaks. And, for data to be shared, first ask whether the identifier is **necessary** at all (data minimization).

### Solution 5.12

(a) The waits happen **between** two attempts: 1 + 2 + 4 + 8 = **15 seconds** in the worst case (5 attempts, 4 pauses).

(b) One request in seven is refused: requests number 7 and 14 are, and request 21 is never reached. To get 16 pages, we need **16 + 2 = 18 requests**.

(c)

```python
def extract_any(html):
    soup = BeautifulSoup(html, "html.parser")
    if soup.select("div.product"):                                                  # original layout
        rows = [(d["data-id"], float(d.select_one(".price").text.replace("$", ""))) for d in soup.select("div.product")]
    else:                                                                           # new layout
        rows = [(a["id"], float(a.select_one("b").text)) for a in soup.select("article[id]")]
    return pd.DataFrame(rows, columns=["product_id", "price"])

with local_server(catalog, reviews_demo) as base:
    v1, v2 = (extract_any(requests.get(base + p, timeout=5).text) for p in ("/catalog", "/catalog-v2"))
for name, t in (("v1", v1), ("v2", v2)):
    print(name, len(t), "products | prices identical to the catalog:", bool((t["product_id"] == catalog["product_id"]).all() and np.allclose(t["price"], catalog["list_price"])))
```
<!--output-->
```text
v1 48 products | prices identical to the catalog: True
v2 48 products | prices identical to the catalog: True
```

Two layouts, a single function: the **identifiers** (`data-id`, `id`) are the same in both, and they are what we rely on, rather than style classes, which change more often. And the volume check (at least 40 products) remains essential: the day a **third** layout arrives, the function returns an empty table, and it is the check that raises the alert.

```python
import shutil
shutil.rmtree(TMP, ignore_errors=True)
```
