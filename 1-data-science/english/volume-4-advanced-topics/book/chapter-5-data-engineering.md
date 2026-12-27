# Chapter 5: Data Engineering

> "A sophisticated model built on doubtful data is a very well calculated mistake."

The previous chapters assumed that **the input table existed**: clean, typed, free of duplicates, with the right columns. In a company, this is almost never the case. Data is born in different systems (the store's cash register, the website, a customer service spreadsheet, a supplier's file), each with **its own formats, keys, habits and errors**. Someone has to bring it in, check it, reconcile it and deliver it, **every day**, without damaging it. This work is called **data engineering**, and it largely decides whether the models in the rest of this volume will be of any use.

The owner of the shop hands you four files "exported as is" from her tools: a list of orders, the customer list from her customer relationship software (the CRM), the catalog of her products, and a supplier's list. This chapter tells, step by step, how to turn them into **reliable tables**.

## The path through this chapter

- **5.1 ETL design**: extract, transform, load; the layers (raw, cleaned, mart); rejecting properly; **idempotence** and incremental loads; ETL in pandas and ELT in SQL with DuckDB.
- **5.2 Data quality**: the dimensions of quality, rules written as small functions, a score, thresholds, and the **concrete cost** of dirty data on revenue.
- **5.3 Reconciliation**: finding out that "Bowl  cotton (lot)" and "Bowl in cotton" are the same product, and that two rows of the CRM are the same person; comparing strings, **blocking** to scale up, measuring precision and recall.
- ➕ **5.4 Governance, lineage and data protection**: who is responsible for what, where each figure comes from, and how to protect personal data (pseudonymization).
- ➕ **5.5 Collecting data by scraping and through an API**: web pages and paginated APIs, rate limiting, politeness and legality, on a **local demo site**.

> 🧭 **This chapter's data.** Four deliberately **dirty** exports, in `data/sources/`: `orders_export.csv`, `customers_crm.csv`, `product_catalog.csv` and `product_supplier.csv`. They are **simulated**, with a known truth (`truth_products.csv`, `truth_customers.csv`) that lets us **measure** the quality of a reconciliation. This is impossible on real data, where the truth is never known. No code in this chapter opens an outside connection: the collection examples query a small site built **on your own machine**.


The four files have **19,700**, **5,000**, **48** and **40** rows respectively. The gaps are already a clue: the catalog describes 48 products, the supplier delivers 40 of them; the CRM contains 5,000 rows, but how many people? This is what the chapter will establish.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.9 and exercises 5.1 to 5.12, section by section.


## 5.1 ETL design

An **ETL** (*Extract, Transform, Load*) is the process that **extracts** data from its sources, **transforms** it (typing, cleaning, matching) and **loads** it into a place where we can work with it. This section shows how to **design** one so that it is readable, testable and, above all, **safe to run again**. The common thread: turn the 19,700 raw order rows into a clean table, while keeping track of everything we set aside.

### 5.1.1 The vocabulary: layers, ETL and ELT

A serious pipeline does not transform everything in one go: it stores the data in successive **layers**, each with a clear contract.

| Layer | Content | Golden rule |
|---|---|---|
| **Sources** | the original systems (cash register, CRM, supplier file) | we do not touch them: we read them |
| **Staging** (landing area) | **raw** copy of what was extracted, as is, with loading metadata | immutable: we never correct the raw data, we keep what we need to replay everything |
| **Cleaned** | typed, deduplicated, validated data | one row = one valid order |
| **Rejects** (or *dead letter*) | refused rows, with the **reason** for the refusal | nothing disappears silently |
| **Marts** | ready-to-use tables (revenue by month, by category) | built only from the cleaned layer |


Two philosophies disagree on **where** to do the transformations.

- **ETL**: we transform **before** loading, in an external engine (a Python script, for example), and load only clean data.
- **ELT**: we first load the **raw** data into the data warehouse, then transform it **inside**, in SQL. This has become the norm with powerful warehouses: we keep the raw data, and each transformation is a query that we can read again, put under version control and replay. We will do both on the same data in 5.1.6.


![The layers of a data pipeline: the sources feed a raw staging area, which is typed, deduplicated and validated to give the cleaned layer; refused rows go to a reject table with their reason; the marts are built from the cleaned layer alone.](figures/ch05-etl-layers.png)

### 5.1.2 Extract: reading without distorting anything

The first step looks harmless and often goes wrong. A "smart" `read_csv` **guesses** the types: it would turn `"03/12/2025"` into text, `"12,38"` into text too, an empty quantity into a floating-point number, and an identifier `"007"` into `7`. Each guess is a **silent decision**. The rule is to read everything **as text** and let the next step decide, explicitly.

```python
df = pd.read_csv("data/sources/orders_export.csv", dtype=str, na_values=[""], keep_default_na=False)
df["_loaded_on"] = "2025-12-31"            # loading metadata: when, from where, which version
df["_file"] = "orders_export.csv"
```

The two added columns, which start with `_`, are **technical metadata**. They do not describe the order but **the history of the row**: without them, there is no way to know later which batch a doubtful value came from.

### 5.1.3 Transform: type, normalize, deduplicate, validate

The raw orders hide three kinds of defects, to be handled **in this order**.

**1. Mixed formats.** Dates arrive in three forms: `2025-04-26` (60% of the rows), `03/12/2025` (30%, day before month, the European format) and `12-24-2025` (10%, month before day, the American format). The pitfall: `03/12/2025` and `12-03-2025` can mean **the same December 3 or two different days**, depending on the convention. Here the **separator** removes the ambiguity (slashes for day first, hyphens with the year last for month first), provided we have **checked this on the data** and written it down. As for prices, some use a decimal point and others a decimal comma (30% of the rows).

```python
def parse_date(s):
    s = str(s).strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return pd.to_datetime(s, format="%Y-%m-%d")
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", s):
        return pd.to_datetime(s, format="%d/%m/%Y")
    if re.fullmatch(r"\d{2}-\d{2}-\d{4}", s):
        return pd.to_datetime(s, format="%m-%d-%Y")
    return pd.NaT                      # an unknown format becomes visible, it is not guessed
```

**2. Duplicates.** The table contains 1,700 extra rows: some orders come back once or even twice more with the same number. A `drop_duplicates()` applied **before** normalizing removes only **1,524** of them, because 176 copies differ in the **price format** (`12.38` on one side, `12,38` on the other). After typing, the copies become identical and all 1,700 are eliminated. The lesson is general: **normalize before comparing**, otherwise near-duplicates slip through.

**3. Invalid values.** Once typed and deduplicated, 18,000 orders remain. Among them, 782 (4.3%) break a business rule: 334 refer to a customer missing from the CRM, 245 have no quantity, 203 have a zero or negative quantity. We do **not correct** them (how could we guess a quantity?) and we do **not delete** them either: we put them in the reject table, with their reason.

> 💡 **The conservation equation.** A good pipeline checks itself with an accounting equality: $19{,}700 - 1{,}700 \text{ (duplicates)} - 782 \text{ (rejects)} = 17{,}218 \text{ (clean)}$. If this equality does not hold to the exact row, some rows were lost or duplicated along the way. Writing this check as an automated test is one of the best habits you can form.

### 5.1.4 Rejecting properly: the reject table

Setting a row aside is a decision that must remain **traceable**. The reject table (*dead letter table*) keeps the original row, the **reason** and the date, which allows three things: **correcting at the source** (is the store entering quantities badly?), **replaying** the corrected rows on the next run, and **measuring** the drift (is the reject rate rising?).

```text
                           rows
reason                         
unknown customer            334
missing quantity            245
zero or negative quantity   203
```

An alert threshold on the **reject rate** protects the pipeline: if it exceeds, say, 10%, we **stop the load** and warn a human, rather than publish revenue based on a truncated sample. Here, 4.3% is within the norm.

### 5.1.5 Testing the transformations

A data transformation is code, and code gets tested. The most useful tests are **cases worked out by hand**, which we know to be right without running anything.

```python
def test_parse_date():
    assert parse_date("2025-12-03") == pd.Timestamp("2025-12-03")
    assert parse_date("03/12/2025") == pd.Timestamp("2025-12-03")     # day first
    assert parse_date("12-03-2025") == pd.Timestamp("2025-12-03")     # month first
    assert pd.isna(parse_date("December 3"))                          # unknown: visible, not guessed

test_parse_date()
```

Two other tests are worth almost all the rest: **the conservation equation** above, and **idempotence** (replaying the transformation on its own output must change nothing). We come back to it in 5.1.7.

### 5.1.6 ELT: the same thing in SQL with DuckDB

Now let us do the same transformation **in the database**, in SQL. DuckDB is an analytical query engine that fits in a Python library: it reads a pandas DataFrame or a file and runs SQL on it.


```python
con.execute("""
CREATE TABLE clean_sql AS
WITH typed AS (
  SELECT CAST(order_id AS INT) AS order_id, CAST(customer_id AS INT) AS customer_id, product_id,
         CASE WHEN date LIKE '%/%' THEN strptime(date, '%d/%m/%Y')
              WHEN regexp_matches(date, '^[0-9]{2}-[0-9]{2}-[0-9]{4}$') THEN strptime(date, '%m-%d-%Y')
              ELSE strptime(date, '%Y-%m-%d') END AS date,
         try_cast(quantity AS DOUBLE) AS quantity,
         try_cast(replace(unit_price, ',', '.') AS DOUBLE) AS unit_price
  FROM staging_orders),
uniques AS (SELECT DISTINCT ON (order_id) * FROM typed)
SELECT *, round(quantity * unit_price, 2) AS amount FROM uniques
WHERE quantity >= 1 AND unit_price > 0 AND customer_id IN (SELECT crm_id FROM crm) AND product_id IN (SELECT product_id FROM catalog)""")
```


The result is **identical** to that of the pandas script: 17,218 clean orders and \$893,243.24 of revenue, row by row. This is not luck, it is a **test**: when we port a transformation from one tool to another, we check that the results are equal. The benefit of ELT lies elsewhere: the SQL query **is** the documentation of the rule, an analyst can read it without knowing Python, and it runs where the data is, without moving it.

From the cleaned layer, a **mart** is just an aggregation:

```text
          orders    revenue
category                   
A           4278  222190.42
B           4265  218570.96
C           4402  231831.04
D           4273  220650.82
total revenue of the mart ($): 893243.24
```

### 5.1.7 Idempotence and incremental loads

A pipeline runs **every night**, and one day it will fail halfway through. What happens when we **run it again**? One property decides everything: **idempotence**. An operation is idempotent if running it twice (or ten times) gives **the same result as running it once**.

Take a load in **batches**: January to April, May to August, September to December. The naive load *appends* each batch (`INSERT`). If batch 2 is replayed after an incident, its rows are added **twice**. The solution is to declare the table's **key** and to write the rows with a **merge** (*upsert*: *update or insert*): if the key exists, we update, otherwise we insert.

```python
con.execute("CREATE TABLE target (order_id INT PRIMARY KEY, date TIMESTAMP, customer_id INT, product_id VARCHAR, quantity DOUBLE, unit_price DOUBLE, amount DOUBLE)")
con.execute("""INSERT INTO target SELECT * FROM batch
               ON CONFLICT (order_id) DO UPDATE SET quantity = excluded.quantity,
               unit_price = excluded.unit_price, amount = excluded.amount""")
```


The figures speak for themselves. After each batch, the table goes from 5,611 to 11,504, then to **17,218** rows. Replaying batch 2, then batch 3, **changes nothing**: 17,218. With the naive load, the same scenario ends with **23,111** rows, 5,893 too many (the replayed batch). Finally, when batch 2 comes back with 50 corrected prices, the merge **updates** these 50 rows without adding any: revenue changes by +\$197.82, exactly what we expected.

> ⚠️ **The "watermark" pitfall on the business date.** To avoid rereading the whole source every night, we often keep a *watermark*: "load only what is later than the last date loaded". But an order **can arrive late**: entered on January 3, it reaches the warehouse only in December. Its `date` (January) is earlier than the watermark, so it is **never read again**.


In our simulation, 40 orders dated January to April arrive in a fourth batch: **none** has a date later than the December 31 watermark, so all 40 would be lost. There are two remedies: filter on a **batch identifier** or a **technical loading date** (which always increases) rather than on the business date; or reread a wide enough **sliding window** and rely on the upsert to avoid duplicates.

### 5.1.8 Changing schemas, logging, batch or stream

**Schemas change.** One day, the cash register adds a `channel` column to its exports. A rigid pipeline breaks; a **tolerant** pipeline reads columns by **name** and treats the absence or the appearance of a column as an expected case. DuckDB can merge by name several files whose columns differ:


The rows of the old batch get a **missing** value for the new column, instead of making the load fail. We still have to **decide** what to do with these missing values, and to tell the producer of the data: this is the purpose of **data contracts** (5.2.7).

**Log.** Each step records what it read, what it produced and how many rows, in a **lineage log**. It is used to diagnose problems, to check the conservation equation, and later to answer "where does this figure come from?" (5.4.2).

**Batch or stream.** Our pipeline works in **batches**: every night, a bundle of rows. Other cases require handling each event as soon as it arrives (fraud detection, alerts): this is **stream processing** (*streaming*), presented in ➕ 3.3. The principles of this chapter (idempotence, traceable rejects, tolerant schema) apply just as much there, with the added difficulty of events that arrive late or out of order.

> ✅ **Key takeaways (ETL design).**
> - A **layered** architecture (immutable raw → cleaned → marts) and a **reject table**: nothing disappears silently.
> - **Read without guessing** (`dtype=str`), **normalize before comparing**, **type explicitly**.
> - The **conservation equation** (inputs − duplicates − rejects = outputs) is a test every pipeline must pass.
> - An **idempotent** pipeline (key + merge) can be run again safely; a naive append duplicates.
> - A **watermark on the business date** loses late data: prefer a batch identifier or a sliding window.
> - The same processing can be written in pandas (ETL) or in SQL (ELT): check that **the results are equal**.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.3 (ETL step by step, ELT in SQL, incremental load) and exercises 5.1 to 5.3.


## 5.2 Data quality

In 5.1, the pipeline **set aside** 782 rows and 1,700 duplicates. That was the right decision, but it raises a question we avoid too often: **how bad** was the original data, **where**, and **is it getting worse**? A pipeline that cleans without measuring is a bandage; a pipeline that **measures** quality is a steering instrument.

### 5.2.1 The concrete cost of dirty data

Let us start with what speaks to the owner: money. We compute the 2025 revenue **with no checks at all** (multiply quantity by price on each row, then add up), and then remove the defects one by one.

```text
                           stage  revenue ($)  change ($)
    Naive calculation, no checks    987829.85        0.00
   After removing the duplicates    903094.46   -84735.39
After removing the rejected rows    893243.24    -9851.22
overestimate of revenue by the naive calculation ($, %): (94586.61, 10.6)
```

The naive calculation **overestimates** revenue by \$94,586.61, or 10.6%. Duplicates weigh the most (\$84,735.39): an order exported twice is counted twice. The rejected rows (\$9,851.22) push in different directions: an unknown customer makes the total go *up* (the sale exists, but we do not know to whom), a negative quantity makes it go *down* (it is probably a return, badly entered). **No error cancels out reliably.** This is why quality is handled with explicit rules, and not with "it should more or less balance out".

### 5.2.2 The dimensions of quality

"Quality" is a vague word. Practitioners break it down into **dimensions**, each answering a precise question that can be measured by a rate.

| Dimension | Question asked | Example in our orders | Measure |
|---|---|---|---|
| **Completeness** | Are the expected values there? | Empty quantity | share of missing values |
| **Validity** | Does the value respect the format and the domain? | Quantity ≥ 1, price between 0 and 1,000 | share of values outside the domain |
| **Uniqueness** | Is one real thing represented only once? | Same `order_id` twice | share of repeated keys |
| **Consistency** | Do the sources contradict each other? | Customer missing from the CRM | share of orphan references |
| **Accuracy** | Does the value match reality? | Cost price above the selling price | gap from a trusted reference |
| **Freshness** | Is the data recent enough? | Latest order 9 days old | age of the last update |

> 💡 **Accuracy, the difficult dimension.** The other five can be measured with the data itself. Accuracy requires an **external reference**: we cannot know that a price is wrong without knowing the right one. So we check it through **cross-checks** (the cost price must be lower than the selling price), **statistical plausibility** (5.2.6) or **samples verified by hand**.

### 5.2.3 Rules written as small functions

A quality rule is a function that returns, for each row, **true if the row breaks it**. A few generic functions are enough to write all our rules.

```python
def empty(d, col):                 return d[col].isna()
def out_of_domain(d, col, lo, hi): return d[col].notna() & ~d[col].between(lo, hi)
def repeated(d, col):              return d.duplicated(col)
def orphan(d, col, ref):           return ~d[col].isin(ref)

rules = [("completeness", "quantity filled in", "blocking", empty(typ, "quantity")),
         ("validity", "quantity ≥ 1", "blocking", out_of_domain(typ, "quantity", 1, 1e6)),
         ("uniqueness", "order_id unique", "blocking", repeated(typ, "order_id")),
         ("consistency", "customer known to the CRM", "blocking", orphan(typ, "customer_id", known_customers))]
```

The **severity** level decides what happens next: a *blocking* rule sets the row aside (it goes to the reject table), a *warning* rule lets it through but flags it. The full table of the pipeline's nine rules, with their violation rates, gives the initial snapshot:

```text
   dimension                         rule severity  violations  rate (%)
completeness               date filled in blocking           0      0.00
completeness              price filled in blocking           0      0.00
completeness           quantity filled in blocking         286      1.45
 consistency    customer known to the CRM blocking         359      1.82
 consistency product known to the catalog blocking           0      0.00
  uniqueness              order_id unique blocking        1700      8.63
    validity                 date in 2025 blocking           0      0.00
    validity          price in (0, 1,000] blocking           0      0.00
    validity                 quantity ≥ 1 blocking         226      1.15
rows with at least one violation (number, %): (2482, 12.6)
```

Three observations. First, **only four rules are broken**: the other five, at zero, are useful guarantees (the source system produces no negative price, no date outside the year, no phantom product). Next, **uniqueness** dominates: 8.6% of the rows are repeats. Finally, the total number of rows affected is lower than the sum of the violations, because **a row can break several rules** at once (a duplicate with an empty quantity, for example).

### 5.2.4 A score, thresholds, a decision

To decide what to do, we need to **summarize**. The most common **quality score** is the share of rows that break **no** blocking rule; we also compute it **by dimension** to know where to act.

```text
OVERALL SCORE    87.4
completeness     98.5
consistency      98.2
uniqueness       91.4
validity         98.9
```

The overall score is a **dashboard** in itself, but it is only worth something **compared** with thresholds agreed with the business team. A simple grid is enough:

| Score | Decision |
|---|---|
| ≥ 95% | we publish |
| 85% to 95% | we publish **and** alert the owner of the source |
| < 85% | we **stop** the load; a human decides |

With 87.4%, we are in the "publish and alert" zone, and it is **uniqueness** (91.4%) that pulls the score down: the data is usable, but the source must be corrected. Setting rows aside **repairs** nothing: it is correction at the source (the cash register that exports twice, the form that accepts an empty quantity) that raises the score for good.

### 5.2.5 Monitoring over time

A snapshot is not enough: what matters is the **trend**. A defect rate that goes from 12% to 30% in a week signals an incident (a modified export, a broken form) long before anyone complains. The dashboard below brings the two views together: the violation rate of each rule, and the monthly evolution of the overall rate with its alert threshold.


![Quality dashboard: left, the violation rate of each rule (four rules broken, five at zero); right, the overall rate by month, stable between 12 and 14% and below the 15% alert threshold.](figures/ch05-quality-dashboard.png)

The overall rate is **stable**, between 12 and 14% every month: the problem is **structural** (the source always produces the same defects), not an incident. An isolated spike would have told another story and triggered the alert.

### 5.2.6 Profiling: letting the data give itself away

Before writing rules, we **profile**: we look at the most frequent values, the extremes, the values that are "too good to be true". Profiling reveals what no rule had foreseen. Let us look, for example, at **which** customers are unknown to the CRM.

```text
             rows
customer_id      
999999        359
distinct identifiers among the unknown customers: 1
```

The 359 "orphan" rows are **not** customers entered incorrectly: they **all carry the same identifier**, 999999. This is the **cash register's default value** when a sale is made without a customer account. So the "known customer" rule was too strict in substance: these sales are **real**, and rejecting them (as in 5.1) removes legitimate revenue. The right decision depends on the question asked: for a **revenue** figure, we keep them with an "anonymous" customer; for a **loyalty analysis**, we exclude them. A quality rule is never purely technical: it encodes a **business decision**.

A second family of checks is **statistical**: a value that is plausible in absolute terms can be **abnormal for its product**. We flag, as a warning, any price greater than five times the median of its product.

```text
 order_id product_id  unit_price  product_median
    11747       P015      157.27           24.56
    10197       P040      150.33           26.92
     2706       P047      161.12           28.23
    17725       P033      254.81           28.78
     9283       P047      150.95           28.23
suspicious prices (number, %): (57, 0.29)
```

These 57 rows (0.3%) are not rejected: they are **submitted for review**. This is the difference between a blocking rule (the value is impossible) and a warning (the value is unlikely).

### 5.2.7 Data contracts

The best time to deal with a defect is **before** it enters the pipeline. A **data contract** is a written agreement between the producer of the data (the cash register) and its consumers (the pipeline): which columns, of which type, with which guarantees. We make it **executable**, so that a violation is detected when the file arrives rather than in the director's report.

```python
contract = {"columns": ["order_id", "date", "customer_id", "product_id", "quantity", "unit_price"],
            "not_null": ["order_id", "date", "customer_id", "product_id"],
            "max_empty_rate": {"quantity": 0.02}}

def verify(batch, contract):
    missing = [c for c in contract["columns"] if c not in batch.columns]
    extra = [c for c in batch.columns if c not in contract["columns"]]
    empties = [c for c in contract["not_null"] if c in batch.columns and batch[c].isna().any()]
    over = [c for c, m in contract["max_empty_rate"].items() if c in batch.columns and batch[c].isna().mean() > m]
    return {"missing columns": missing, "extra columns": extra, "forbidden empties": empties, "thresholds exceeded": over}
```

Let us apply it to today's batch, then to a batch where the cash register has **renamed** one column and **added** another, as in 5.1.8.

```text
today's batch -> {'missing columns': [], 'extra columns': [], 'forbidden empties': [], 'thresholds exceeded': []}
modified batch -> {'missing columns': ['quantity'], 'extra columns': ['qty', 'channel'], 'forbidden empties': [], 'thresholds exceeded': []}
```

The first batch passes every check: its rate of empty quantities (1.45%) stays below the 2% threshold, the contract's margin of tolerance. The second is **refused before any processing**, with a message that says exactly what to correct: the `quantity` column is missing, `qty` and `channel` are unexpected. A contract turns a silent failure into a clear message, addressed to the right person.

> ✅ **Key takeaways (data quality).**
> - Quality is **measured** by dimension (completeness, validity, uniqueness, consistency, accuracy, freshness), each with a rate.
> - A rule is a **function** that points out the faulty rows; we distinguish **blocking** rules from **warnings**.
> - A **score**, overall and by dimension, compared with **thresholds** agreed with the business, triggers an action: publish, alert, stop.
> - We monitor the **trend**: a stable rate is a structural defect, a spike is an incident.
> - **Profiling** reveals what the rules had not foreseen (here, a default customer identifier); a rule encodes a **business decision**.
> - An executable **data contract** detects structural changes **on arrival**, before any calculation.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5 (rules and score, data contract) and exercises 5.4 to 5.6.


## 5.3 Reconciliation: finding out that two rows describe the same thing

The shop's catalog says "Bowl in cotton"; the supplier's list says "BOWL cotton". In the CRM, the same customer sometimes appears twice, under two spellings. To a human, this is obvious. To a SQL join, these are **different values**, and therefore different entities: a product's revenue is cut in two, the number of customers is inflated. Finding out that two records refer to the same entity is called **reconciliation** (*entity resolution*, or *record linkage*).

### 5.3.1 The problem, on our data

```text
product_id           label
      P001  Dish in cotton
      P002   Dish in glass
      P003 Dish in ceramic
      P004 Bowl in ceramic
supplier_ref         description
     F-15128  Dish  cotton (lot)
     F-47481          Glass dish
     F-80941 Dish  ceramic (lot)
     F-60568        Ceramic bowl
```

There is no common key: the catalog uses `P001`, the supplier `F-15128`. We have to compare the **labels**, and these differ in case, double spaces, word order ("Ceramic bowl"), stray words ("(lot)") and abbreviations ("Throw cer."). The approach is always the same, in three steps: **normalize** the texts, **measure** how similar they are, **decide** according to a threshold.

### 5.3.2 Normalize before comparing

Nine times out of ten, normalization does most of the work. It puts everything in lowercase, removes accents and stop words, expands abbreviations and **sorts the words** so that their order no longer matters.

```text
         raw label    normalized
Dish  cotton (lot)   cotton dish
       BOWL cotton   bowl cotton
      Ceramic bowl  bowl ceramic
        Throw cer. ceramic throw
```

After normalization, "Ceramic bowl" and "Bowl in ceramic" become the **same** text: `bowl ceramic`. The comparison becomes trivial again.

### 5.3.3 Measuring the similarity between two texts

When two texts are **not** identical after normalization (a typo, a missing letter), we measure the distance between them. Three common measures:

- **Levenshtein distance**: the smallest number of edits (inserting, deleting or replacing one character) needed to go from one word to the other. "dawson" → "dawosn" takes 2 replacements. We convert it into a similarity between 0 and 1 with $1 - d / \max(|a|, |b|)$.
- **Jaro-Winkler similarity**: designed for **people's names**. It counts the common characters that are close to each other, penalizes transpositions and **rewards an identical beginning**, which suits typos, since they tend to affect the end of a word.
- **Token-based comparison** (*token sort*, *token set*): we split into words before comparing, in order to ignore word order or extra words.

```python
from rapidfuzz.distance import Levenshtein, JaroWinkler
print(Levenshtein.distance("dawson", "dawosn"), round(JaroWinkler.similarity("dawson", "dawosn"), 3))
```
<!--output-->
```text
2 0.961
```

```text
     a        b  Levenshtein  similarity (Lev.)  Jaro-Winkler
dawson   dawosn            2               0.67          0.96
daniel danielle            2               0.75          0.95
morris    moran            3               0.50          0.79
martin   harper            4               0.33          0.56
```

The transposition "dawson / dawosn" stays very close (Jaro-Winkler 0.96), and so does "daniel / danielle" (0.95). More subtle: "morris / moran" are **two different names** but already score 0.79, far from the 0.56 of two unrelated names. No measure can tell whether two similar names are the same person: this is why we **combine** similarity with other clues (5.3.5).

### 5.3.4 Matching the products

Let us compare each supplier description with the 48 labels of the catalog and keep the best one. A test on the 40 references **for which we know the right answer** measures the quality of each level of text preparation.

```python
from rapidfuzz import fuzz

def best_product(description, prepare):
    scores = [fuzz.ratio(prepare(description), prepare(l)) for l in catalog["label"]]
    k = int(np.argmax(scores))
    return catalog["product_id"][k], scores[k]
```

```text
                      text preparation  right answers (out of 40)  accuracy (%)
                             Raw texts                         29          72.5
                           + lowercase                         37          92.5
         + spaces, accents, stop words                         37          92.5
+ sorted words, expanded abbreviations                         40         100.0
```

The progression is the result to remember: **preparing the text matters more than choosing the measure**. On raw texts, more than one match in four fails. Lowercase alone recovers eight products; cleaning up spaces and stop words adds nothing by itself here, because the three labels that still fail have their **words in reverse order** ("Glass dish"); sorting the words fixes them. With full normalization, we reach **100%**. In this particular case, the best score is even **exactly 100** for all 40 references: after normalization, the labels are **identical**, and "fuzzy similarity" is no longer needed. A simple join on the normalized text would have been enough.

> 💡 **Do not bring out the fuzzy artillery too early.** Approximate comparison is expensive (every row against all the others) and risky (it accepts near-matches that are not matches). We normalize first, try the exact join, and only go fuzzy for what is left.

The supplier gives one more clue, already useful: its **cost price**. A product bought for \$15 cannot be sold for \$12. This cross-check (on our known data, the cost price is between 45% and 65% of the list price) is used to **rule out** absurd candidates when two labels are ambiguous.

### 5.3.5 Matching the customers: blocking, score, decision

Customers are a harder case: there is no label to normalize, but records (first name, last name, city, signup date) in which we may find two people with the **same name**, and one person **entered twice with a typo**. Here the truth is known: out of 5,000 records, **800 are duplicates** of another record.

> 🧭 **An easy key, but not always available.** The email address, put in lowercase, finds **all 800 duplicates** without a single error. When it is reliable, it is the best identifier and we should stop there. To make the exercise instructive, we assume that it is **unavailable** (empty field, or personal address replaced by a work address), which happens more often in practice than one might think. We also add **typos** to the last name in 35% of the recent duplicates, as manual entry would.


**First attempt: exact equality** on (first name, last name, city, date). On the raw texts, then on the normalized ones:

```text
                              pairs found  of which true  recall (%)
equality on raw texts                   2              0         0.0
equality on normalized texts          530            528        66.0
```

On the raw texts, equality finds **none** of the duplicates: the two pairs it returns are different people with the same name who signed up on the same day. Normalization raises recall from **0% to 66.0%** (528 true pairs out of 800); what remains is the duplicates whose **last name has a typo**. For these, we need an approximate comparison. But comparing each of the 5,000 records with the 4,999 others means nearly **12.5 million** pairs. With a million records, it would be $5 \times 10^{11}$. We must **reduce** the number of pairs to examine.

**Blocking** means comparing only records that **already share the same value** on a coarse key (same city, same first name, same signup date). The choice of key is a trade-off: too broad, it leaves too many pairs; too narrow, it **separates duplicates** that will never be compared.

```text
                         blocking key  pairs to compare  share of pairs (%)
              No blocking (all pairs)          12497500             100.000
                            Same city           1041310               8.332
        Same first name and same city             53153               0.425
Same first name, city and signup date               828               0.007
```

With the narrowest key, we go from more than 12 million pairs to fewer than a thousand, a factor of **15,000**. It remains to **compare** each candidate pair and to decide. We measure the similarity of the **last names** with Jaro-Winkler.

```python
keys = ["first_name_n", "city_n", "signup_date"]
pairs = candidate_pairs(cl, keys)                          # blocking
scores = [JaroWinkler.similarity(cl["last_name_n"][i], cl["last_name_n"][j]) for i, j in pairs]
same_person = [cl["true_id"][i] == cl["true_id"][j] for i, j in pairs]     # truth, for evaluation
```

### 5.3.6 Precision, recall and the review queue

For each similarity threshold, two errors are possible: **wrongly merging** two different people (false positive), or **leaving apart** two records of the same person (false negative). We summarize them with two rates, already met in Volume III for classification:

$$\text{precision} = \frac{\text{pairs rightly merged}}{\text{pairs merged}}, \qquad \text{recall} = \frac{\text{pairs rightly merged}}{\text{true duplicate pairs}}$$

Low precision **destroys** customers (two people melted into one); low recall **leaves** duplicates. Their relative cost decides the threshold. The figure compares two strategies: **broad** blocking (same first name and same city) with the last name as the only clue, then **narrow** blocking, which adds the signup date.


![Left, precision-recall curves for the comparison of last names: without the signup date, precision stays very low; with it, it exceeds 99% at 100% recall. Right, number of pairs to compare according to the blocking key, from 12.5 million to 828.](figures/ch05-reconciliation-pr.png)

```text
 threshold  pairs  precision  recall
      0.60    803       99.6   100.0
      0.80    803       99.6   100.0
      0.90    803       99.6   100.0
      0.95    729       99.7    90.9
      1.00    530       99.6    66.0
 threshold  pairs  precision  recall
      0.60   8945        8.9   100.0
      0.80   4445       18.0   100.0
      0.90   3938       20.3   100.0
      0.95   3783       19.2    90.9
      1.00   3338       15.8    66.0
```

Two lessons. **The last name alone is not enough**: many people share a first name, a last name and a city, so precision never gets much above 20%, and even a perfect similarity gives only 15.8%. **The cross-check with the signup date changes everything**: precision rises above 99% **without losing any recall**, as long as the threshold stays reasonable. The lesson is general: a threshold on **one** clue is fragile, a solid decision combines **several independent clues**.

That leaves the choice of threshold. A serious organization uses **three zones** rather than a single threshold: above 0.95, the merge is automatic; below 0.80, the records stay apart; in between, the pair goes to a **review queue** for a human to decide.

```text
                       zone  pairs  true duplicates
   automatic merge (≥ 0.95)    729              727
review queue (0.80 to 0.95)     74               73
        kept apart (< 0.80)     25                0
```

The review queue contains only **74 pairs** to read (73 of which are true duplicates), against 729 merged automatically: automation handles the obvious, the human the ambiguous. That leaves **three wrong pairs** out of 803 (two in the automatic zone, one in the review queue). They come from **people with the same name who signed up on the same day**, whom the data cannot tell apart. Only a human or another source (the email, a phone number) can separate them.

### 5.3.7 The golden record

Once the duplicates are identified, we build for each person a **golden record** that replaces their multiple records. We must decide, field by field, which value **survives**: this is a **survivorship rule**. Some usual rules: keep the most recent value, the most complete one, or the one from the most reliable source. Here, we keep the **oldest record** and fill its empty fields with those of the other one.

```text
records before, golden records after, truth: (5000, 4198, 4200)
```

Five thousand records become **4,198 people**, against 4,200 in reality: the number of customers goes from a value inflated by 19% to one that is exact to within two records, which correspond to the people with the same name who were wrongly merged. This is the concrete result of reconciliation, and a simple count of the CRM's rows would never have revealed it.

> ✅ **Key takeaways (reconciliation).**
> - The approach is always the same: **normalize**, **block**, **compare**, **decide**, then build a golden record.
> - **Normalization** (case, accents, stop words, abbreviations, sorted words) does most of the work: on our products, from 72.5% to 100% right answers, with no fuzzy measure.
> - Levenshtein and Jaro-Winkler measure **typos**; no measure can tell apart two **people with the same name**.
> - **Blocking** cuts the cost by several orders of magnitude; a key that is too narrow separates duplicates.
> - We evaluate with **precision** and **recall** against a known truth, and we combine **several clues** rather than rely on a single threshold.
> - Three zones (merge, review, keep apart): the machine handles the obvious, the human the uncertain.

> 📒 **Practice.** Workbook, chapter 5: applications 5.6 and 5.7 (matching the products, matching the customers) and exercises 5.7 to 5.9.


## 5.4 ➕ Going further: governance, lineage and data protection

> 🧭 **Optional section.** It answers three questions every organization faces as soon as its pipelines multiply: *who is responsible for what?*, *where does this figure come from?* and *how do we protect the people behind the data?* You can skip it on a first reading; lineage and pseudonymization come back in the volume project.

As long as there is one file and one script, everything is in its author's head. With ten sources, twenty tables and three teams, nobody knows any more who corrects what, which table depends on which, or whether we have the right to keep the address of a customer who left three years ago. **Data governance** is the set of rules, roles and tools that answer these questions **before** an incident raises them.

### 5.4.1 Who is responsible for what?

Governance starts with **roles**, written down and assigned to named people. Without them, an anomaly reported by an analyst falls into the void.

| Role | Responsibility | Example in the shop |
|---|---|---|
| **Data owner** | decides on use, access and retention period | the owner of the shop, for customer data |
| **Data steward** | maintains the quality and the meaning of the data, settles ambiguous cases | the person who handles the review queue of 5.3 |
| **Producer** | generates the data in the source system | the cash register, the website |
| **Consumer** | uses the data for a specific need | the analyst, the forecasting model |

To these roles we add a **glossary** (what exactly does "active customer" mean?), **sensitivity levels** (public, internal, personal, confidential) and **access rules** (who can read what). A revenue figure for which two departments give different values, because they do not define a "valid order" in the same way, is the classic symptom of a missing glossary.

### 5.4.2 Lineage: where does this figure come from?

**Lineage** is the **family tree** of a piece of data: which tables it comes from, through which transformations. It has three concrete uses: **explaining** a disputed figure, **measuring the impact** of a change ("if the cash register changes its export, which tables are affected?") and **finding the cause** of an error by tracing it back.

The simplest method is to have **each step recorded** by the pipeline itself: its inputs, its outputs, the number of rows before and after. We replay this chapter's pipeline with a log.

```text
                    step                                       inputs                       outputs  rows_in  rows_out
                 loading                                orders_export                    stg_orders    19700     19700
typing and deduplication                                   stg_orders                  typed_orders    19700     18000
              validation typed_orders, customers_crm, product_catalog clean_orders, rejected_orders    18000     17218
       customer matching                                customers_crm              golden_customers     5000      4198
        mart by category                clean_orders, product_catalog         mart_revenue_category    17218         4
            mart by city               clean_orders, golden_customers             mart_revenue_city    17218        12
```

This log **is** the lineage graph: each row links input tables to output tables. To answer "where does `mart_revenue_category` come from?", we just **walk up** the links, recursively. For impact analysis, we **walk down** them.

```python
def upstream(table, steps):
    found = set()
    for e in steps:
        if table in e["outputs"]:
            for source in e["inputs"]:
                found |= {source} | upstream(source, steps)
    return found
```

```text
Where does mart_revenue_category come from? ['clean_orders', 'customers_crm', 'orders_export', 'product_catalog', 'stg_orders', 'typed_orders']
What depends on customers_crm?              ['clean_orders', 'golden_customers', 'mart_revenue_category', 'mart_revenue_city', 'rejected_orders']
What depends on product_catalog?            ['clean_orders', 'mart_revenue_category', 'mart_revenue_city', 'rejected_orders']
```

The second question is that of **impact analysis**: if the CRM changes format, **five** tables are affected, including the two marts at the end of the chain (the reject table is affected too, because validation checks that the customer exists). The figure shows the same graph, as a catalog tool would display it.


![Lineage graph: three sources (orders, CRM, catalog) feed the staging area and then the clean orders, with a branch to the rejects (the link from the CRM and the catalog to the rejects, carried by the same validation step, is not drawn); the clean orders and the customers' golden records feed two marts, by category and by city.](figures/ch05-lineage.png)

> 💡 **The log, cheap insurance.** The tools on the market (dbt, Airflow, commercial catalogs) rebuild this graph automatically from the code of the transformations. The principle is the one we have just written: every process declares **what it reads and what it produces**.

### 5.4.3 A data catalog

The **catalog** is the directory of the tables: for each one, a description, a person in charge, a sensitivity, a freshness. Even in its most modest form (a spreadsheet kept up to date), it saves every newcomer from rediscovering what the others already know.

| Table | Description | Owner | Sensitivity | Updated |
|---|---|---|---|---|
| `clean_orders` | validated, deduplicated orders | sales | internal | every night |
| `golden_customers` | one row per customer, after reconciliation | shop owner | **personal** | every night |
| `rejected_orders` | refused rows with their reason | data steward | internal | every night |
| `mart_revenue_category` | revenue by category | management | public (within the company) | every night |

The **sensitivity** column decides everything else: who can read, how long we keep the data, and whether the table must be **pseudonymized** before it is shared.

### 5.4.4 Protecting people: the principles

As soon as a table contains a person, the law (in Europe, the GDPR) imposes three reflexes that are also good engineering practice: **data minimization** (collect and keep only what we need), **purpose limitation** (use the data only for the announced purpose) and **storage limitation** (do not keep it indefinitely). Technically, we distinguish two operations that are often confused:

- **pseudonymization** replaces the identifier (the name, the email) with a code. The person can still be **re-identified** by whoever holds the key or other information: in the eyes of the law, the data remains personal;
- **anonymization** makes re-identification impossible by any reasonable means. It is much harder to guarantee than people think.

### 5.4.5 Pseudonymizing: hashing is not enough

The first reflex is to replace the email with its **hash**: a one-way function, impossible to invert directly. This is not enough, because the attacker does not need to invert anything: they **compute the hash of every plausible email** and look at which ones match.

```python
import hmac

def fingerprint(value):                       # naive: same input, same hash, for everyone
    return hashlib.sha256(value.lower().encode()).hexdigest()

def pseudonym(value, secret_key):             # with a secret key: without the key, nothing to replay
    return hmac.new(secret_key, value.lower().encode(), hashlib.sha256).hexdigest()
```

Let us simulate the attacker. They know the **format** of the shop's addresses (first name, dot, last name, number) and have lists of common first and last names. They generate 1.6 million candidates, compute their hashes, and compare them with the "pseudonymized" column.


The result: **all** the addresses "anonymized" with a bare hash are recovered, and none of those protected by a secret key. The secret changes the nature of the problem: the attacker can no longer compute in advance, they would need the key. Hence the practical rules: a **secret key** kept **outside** the dataset, never published with it, and renewed if it leaks.

> ⚠️ **Pseudonymizing does not make data anonymous.** Even without an email, a person can be recognized by **the combination** of their attributes: city, first name, signup date. These are called **quasi-identifiers**.

Let us measure this. For each combination of attributes, we compute each person's **k**: the number of people who share exactly the same values (*k-anonymity*). A k of 1 means that the person is **unique**, and therefore identifiable by anyone who knows these attributes.

```text
                attributes kept  unique people (%)  smallest k
                           city                0.0         324
              city + first name                0.0           8
city + first name + signup year                1.5           1
city + first name + signup date               99.1           1
```

With the city, or the city and the first name, nobody can be identified (the smallest group has 8 people). Add the **exact** signup date, and **99%** of people become unique: a first name, a city and a day are enough to find them. The remedy is **generalization**: replacing the date with the year brings the share of unique people down to 1.5%. We lose analytical precision, we gain protection. The right level depends on the use, and this is precisely a **governance** decision, not a technical one.

> ✅ **Key takeaways (governance and protection).**
> - Governance means **named roles** (owner, steward), a **glossary**, **sensitivity levels** and access rules.
> - **Lineage** links each table to its sources; we build it by having each step **declare** its inputs and outputs, and use it to explain, to measure impact, to find a cause.
> - A **catalog** describes each table: meaning, person in charge, sensitivity, freshness.
> - A bare hash can be **replayed** with a dictionary; we need a **secret key** kept separately.
> - Pseudonymization is not anonymization: **quasi-identifiers** re-identify; we **generalize** and measure *k*-anonymity.

> 📒 **Practice.** Workbook, chapter 5: application 5.8 (lineage and pseudonymization) and exercises 5.10 and 5.11.


## 5.5 ➕ Going further: collecting data by scraping and through an API

> 🧭 **Optional section.** Until now, the data arrived in files. Sometimes we have to **go and get it**: from a web page, or from a service that exposes it. This section shows how to do this properly, with its technical and legal limits, on a small site **built on your own machine**: no example opens a connection to the outside.

### 5.5.1 Three ways to get data

Before writing a single line of collection code, ask yourself whether it is necessary. In order of preference:

1. **A file or direct access** provided by the owner of the data (export, shared database). This is the most reliable way, and it is almost always possible to ask for it.
2. **An API** (*Application Programming Interface*): the service exposes its data in a format meant for machines (JSON), with documentation, rules of use and quotas.
3. **Web scraping**: we **read the web page** as a browser would and extract the information from it. There is no contract: the page can change without notice, and this use may be forbidden.

Scraping is the last resort: it is **fragile** (5.5.6) and **legally uncertain** (5.5.2). When an API exists, use it.

### 5.5.2 The rules of the game: law, ethics, politeness

Collecting public data is not automatically allowed. Here is a list of checks to make **beforehand**:

| Question | Why |
|---|---|
| Do the site's **terms of use** allow automated extraction? | A site can forbid it, and breaking these terms can make you liable. |
| Does the **`robots.txt`** file declare the page off limits to robots? | This is the standard mechanism by which a site says where it accepts robots. Respecting it is a basic rule. |
| Is the data **personal**? | "Public" data is still subject to data protection (5.4.4): having access does not mean having the right to do anything with it. |
| Is the content **protected** (copyright, database rights)? | Extracting is not reusing: republication may be forbidden. |
| Does your collection **put a load** on the server? | A robot that goes too fast looks like an attack. We limit the rate and identify ourselves. |

> ⚠️ **This book does not give you legal advice.** The rules vary by country and by site. When in doubt, ask for official access: it is almost always faster than an improvised collection, and free of risk.

### 5.5.3 A local demo site

To practice without a real target, we start a small server **in a thread on our own machine**. It offers: a `robots.txt` file that forbids the `/private/` folder, a `/catalog` page that lists the 48 products in HTML, and an `/api/reviews` API that returns 400 customer reviews, **paginated** and **rate limited** (the server refuses one request in seven, as a real overloaded service would).


### 5.5.4 Scraping an HTML page

A respectful collector starts by reading `robots.txt`. The standard library knows how to interpret it.

```python
import requests
from urllib import robotparser

robots = robotparser.RobotFileParser(base + "/robots.txt")
robots.read()
print(robots.can_fetch("*", base + "/catalog"), robots.can_fetch("*", base + "/private/customers"), robots.crawl_delay("*"))
```
<!--output-->
```text
True False 1
```

The `/catalog` page is allowed, the `/private/` folder is not, and the site asks for **one second between two requests** (`Crawl-delay`). If we insist on a forbidden page, the server answers with a **403** code (access denied); a good robot does not even try.

The content of an HTML page is a **tree of tags**. The `BeautifulSoup` library lets us point to elements with **CSS selectors**: `div.product` means the `div` tags of class `product`, `.price` the elements of class `price`.

```python
from bs4 import BeautifulSoup

page = requests.get(base + "/catalog", timeout=5).text
soup = BeautifulSoup(page, "html.parser")
products = [{"product_id": d["data-id"], "label": d.select_one(".name").text,
             "price": float(d.select_one(".price").text.replace("$", ""))} for d in soup.select("div.product")]
```

```text
product_id           label  price
      P001  Dish in cotton  33.09
      P002   Dish in glass  31.61
      P003 Dish in ceramic  12.75
products extracted, identical to the source catalog: (48, True)
```

Three points need attention: the **raw text** contains symbols ("\$") to remove before converting to a number; we use **stable attributes** (`data-id`) rather than the order of appearance; and we **check** the result against what we know (here, the 48 products and their prices match the catalog).

### 5.5.5 Querying a paginated, rate-limited API

An API returns **structured** data: no more decoding HTML. But it does not deliver everything at once: it splits the result into **pages**, and each response says whether there is a next one. It also **limits** the number of requests per minute: beyond that, it answers **429 Too Many Requests**, often with a `Retry-After` header that says when to try again.

A naive collector ignores this code and loses pages **without knowing it**. Let us see it first.

```text
naive collector: pages received out of 16, reviews received out of 400: (14, 350)
pages lost with no visible error: [7, 14]
```

Only 14 pages out of 16 arrived (350 reviews out of 400); pages 7 and 14 are missing, and nothing said so: the review dataset is **silently truncated**. The correct collector handles the 429 explicitly, with an **increasing wait** (*exponential backoff*) so as not to make the overload worse, and a **limited number of attempts**.

```python
import time

def read_page(session, url, attempts=5):
    for k in range(attempts):
        r = session.get(url, timeout=5)
        if r.status_code == 429:                                    # too many requests: wait, then try again
            time.sleep(float(r.headers.get("Retry-After", 0)) + 0.01 * 2 ** k)
            continue
        r.raise_for_status()                                        # any other error is a real error
        return r.json()
    raise RuntimeError(f"gave up after {attempts} attempts: {url}")
```

```python
session, collected_reviews, page = requests.Session(), [], 1
while page:                                                         # the response says whether there is a next page
    response = read_page(session, f"{base}/api/reviews?page={page}&size=25")
    collected_reviews += response["results"]
    page = response["next"]
```

```text
robust collector: reviews collected, unique identifiers, identical to the source: (400, 400, True)
```

All 400 reviews are there, **without duplicates**, identical to the source. For data engineering, the principle is that of 5.1: we **keep the raw response** (in the staging layer, with the collection date), then transform it; and a rerun must be **idempotent**, which is why a review identifier is useful, to merge rather than append.

### 5.5.6 Fragility and monitoring

A scraper relies on the **structure of the page**, which nobody promises to keep. The demo site has a second layout, `/catalog-v2`, which contains the same products with **other tags**: the `div.product` selector no longer finds anything.

```text
products found by the original selector (old page, new page): (48, 0)
products found by a selector suited to the new page, article[id]: 48
```

The worst scenario is not an error, it is an **empty result that goes unnoticed**: the pipeline carries on and the day's table is empty. The defense is that of 5.2: a **check on arrival** ("we expect 48 products, at least 40"), which stops the load and raises an alert rather than publishing nothing.


> ✅ **Key takeaways (collection).**
> - In order of preference: **direct access**, then an **API**, then **scraping** as a last resort.
> - Before collecting: terms of use, **`robots.txt`**, personal data, rights to the content. The collector **identifies itself** and **limits its rate**.
> - Go through a **paginated** API until the last page; handle a **429** response with an increasing wait and a bounded number of attempts. Ignoring a 429 **silently truncates the data**.
> - A scraper depends on the structure of the page: **stable selectors**, a **volume check** on arrival, an alert if the result is empty.
> - Keep the **raw response** with its collection date, and load it in an **idempotent** way.

> 📒 **Practice.** Workbook, chapter 5: application 5.9 (collecting from the local site) and exercise 5.12.


## Chapter 5 summary

You can now:

- **design a layered pipeline** (sources, raw staging, cleaned, rejects, marts), **read without guessing** (everything as text, explicit typing) and **lose nothing silently**: the conservation equation (19,700 rows read, 1,700 duplicates, 782 rejects, 17,218 clean orders) is a test every pipeline must pass;
- **write the same transformation in pandas (ETL) and in SQL with DuckDB (ELT)**, and check that the results are equal (17,218 orders, \$893,243.24 in both cases);
- **make a load replayable** with a key and a merge (*upsert*): naively appending a replayed batch inflates the table from 17,218 to 23,111 rows, the merge leaves it at 17,218; and be wary of a **watermark** on the business date, which loses late data;
- **measure quality** by dimension (completeness, validity, uniqueness, consistency, accuracy, freshness), with rules written as small functions, a score (87.4%), decision thresholds and a dashboard over time; **profile** to discover what the rules had not foreseen (359 rows of "unknown customers" that share a single default identifier); and **enforce a data contract** when the file arrives;
- **put a figure on the cost of dirty data**: a naive calculation overestimates revenue by \$94,586.61, or 10.6%;
- **reconcile records**: normalize (from 72.5% to 100% of products matched correctly, with no fuzzy measure), measure similarity (Levenshtein, Jaro-Winkler), **block** to go from 12.5 million to 828 pairs, judge with precision and recall, route doubtful cases to a review queue and build a **golden record** (5,000 records, 4,198 people, against 4,200 in reality);
- (optionally) **trace the lineage** of a table and measure the impact of a change, **govern** (roles, glossary, sensitivity), **pseudonymize with a secret key**, knowing that a bare hash can be recovered with a dictionary (4,200 addresses out of 4,200) and that quasi-identifiers re-identify (99% unique with city, first name and exact date);
- (optionally) **collect data by scraping and through an API** while respecting `robots.txt` and the rate limit, handle pagination and the 429 code, and guard against the empty result that goes unnoticed.

The thread of this chapter fits in one sentence: **data becomes reliable only if every transformation is explicit, measured and replayable**. Rejecting, deduplicating, matching, pseudonymizing: all these decisions encode **business** choices, which must be written down, traced and approved, rather than buried in a script.

Chapter 6 presents the **cloud platforms** where these pipelines run in practice: storage, computing on demand, and the question that decides many projects, **what it costs**.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.9 and exercises 5.1 to 5.12.

