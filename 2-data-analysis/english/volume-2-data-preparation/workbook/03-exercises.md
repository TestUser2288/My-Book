# Chapter 3: Data Quality and Reconciliation — exercises and applications

> 🧭 **How to use this chapter.** This chapter of the workbook extends chapter 3 of the book. The **applications** are small guided studies on the shop's messy files (the CRM, the website's export, the register files, the supplier's catalog, the amounts typed in by hand); you redo them step by step, then you go further in the "Your turn" parts. The **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ longer) each refer to a section of the book; their **solutions** are at the end. The data are **simulated**, and the "truth" is kept in the `truth_*` files: **open the truth only at the end of a study**, to judge your work, as you would open the solution to a problem. Dates in these files put the day first.

A first cell loads the libraries and the files; the others reuse the names defined here.

```python
import os, sys, io, sqlite3, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch03 as T          # reading the register, matching, useful functions of the chapter

D = os.environ["DATA"]
read = lambda name, **kw: pd.read_csv(os.path.join(D, name), **kw)
crm, site = read("crm_customers.csv", dtype=str), read("site_orders.csv", dtype=str)
site_l, orders, lines, products = read("site_lines.csv"), read("orders.csv"), read("order_lines.csv"), read("products.csv")
catalog, entered = read("supplier_catalog.csv"), read("entered_amounts.csv")
register, files = T.read_register()
print(len(crm), "CRM rows |", len(site), "website export rows |", len(register), "register lines |", len(catalog), "catalog rows")
```
<!--output-->
```text
7140 CRM rows | 6259 website export rows | 12678 register lines | 118 catalog rows
```

```python hide
def num(key, value):
    print("NUM", key, value)
REF = pd.Timestamp("2026-01-05")
```

## Applications

### Application 3.1 — Measuring the quality of the CRM (section 3.1)

**Goal.** Compute one indicator per dimension for the CRM, then read them like a dashboard.

**Step 1: completeness.** We count, column by column, the share of cells filled in, then the share of "complete" records (email, postal code, and consent present):

```python
completeness = (crm.notna().mean() * 100).round(1)
print(completeness[completeness < 100].to_string())
complete = crm[["email", "postal_code", "marketing_consent"]].notna().all(axis=1)
print("complete records:", int(complete.sum()), "out of", len(crm), f"({100 * complete.mean():.1f}%)")
```
<!--output-->
```text
email                96.8
postal_code          94.1
marketing_consent    69.7
complete records: 4557 out of 7140 (63.8%)
```

**Step 2: validity.** We apply six rules of form and keep, for each one, the number of failing rows. Missing values do not count as failures of form (they belong to completeness):

```python
def format_failures(series, pattern):
    return series.notna() & ~series.str.fullmatch(pattern, na=False)

rules = {
    "malformed email": format_failures(crm["email"], T.RE_EMAIL),
    "postal code ≠ 5 digits": format_failures(crm["postal_code"], T.RE_POSTAL),
    "consent outside {yes, no}": crm["marketing_consent"].notna() & ~crm["marketing_consent"].isin(["yes", "no"]),
    "city not recognized": T.canonical_city(crm["city"]).isna(),
    "unreadable birth date": T.parse_birth(crm["birth_date"]).isna(),
    "test row": crm["email"].eq("test@example.com"),
}
print(T.summarize_checks(rules, len(crm)).to_string(index=False))
```
<!--output-->
```text
                    check  failures  rate_pct
          malformed email        95       1.3
   postal code ≠ 5 digits       199       2.8
consent outside {yes, no}      2428      34.0
      city not recognized       634       8.9
    unreadable birth date       666       9.3
                 test row       140       2.0
```

**Step 3: uniqueness.** A row is redundant if its normalized email (spaces removed, lowercase) has already appeared higher up:

```python
key = crm["email"].str.strip().str.lower()
redundant = key.notna() & key.ne("test@example.com") & key.duplicated(keep="first")
print("redundant rows by email:", int(redundant.sum()), f"({100 * redundant.mean():.1f}% of the file)")
```
<!--output-->
```text
redundant rows by email: 677 (9.5% of the file)
```

**Reading the result.** Completeness is dragged down by the consent, validity by the consent field and by the city (spellings that differ but are acceptable: a check that is too strict and calls for **normalization**), and the uniqueness we measured is only partial (solution 3.3).

**Your turn.** Add a seventh validity indicator: "the phone number normalizes to ten digits" (use `T.normalize_phone`). How many rows fail? What does this result teach you about the **sensitivity** of the indicator?

### Application 3.2 — Writing the CRM checks and rerunning them in SQL (section 3.2)

**Goal.** Move from measures to **checks**: a severity, a sorted report, then the same rule in SQL.

**Step 1: the report.** We give each rule of the previous application a severity decided **before** looking at the results:

```python
severity = {"malformed email": "error", "postal code ≠ 5 digits": "error", "consent outside {yes, no}": "warning",
            "city not recognized": "warning", "unreadable birth date": "error", "test row": "error"}
report = T.summarize_checks(rules, len(crm))
report["severity"] = report["check"].map(severity)
print(report.sort_values(["severity", "failures"], ascending=[False, False]).to_string(index=False))
```
<!--output-->
```text
                    check  failures  rate_pct severity
consent outside {yes, no}      2428      34.0  warning
      city not recognized       634       8.9  warning
    unreadable birth date       666       9.3    error
   postal code ≠ 5 digits       199       2.8    error
                 test row       140       2.0    error
          malformed email        95       1.3    error
```

**Step 2: the quarantine.** The rows with severity "error" are moved to a separate table; the rest continue on their way:

```python
error_mask = np.zeros(len(crm), bool)
for name, m in rules.items():
    if severity[name] == "error":
        error_mask |= m.values
quarantine, clean_rows = crm[error_mask], crm[~error_mask]
print("in quarantine:", len(quarantine), "| kept:", len(clean_rows))
```
<!--output-->
```text
in quarantine: 1070 | kept: 6070
```

**Step 3: constraints and check queries.** We load the CRM into an in-memory database. A table with constraints refuses the insertion of an invalid row:

```python
con = sqlite3.connect(":memory:")
crm.to_sql("crm", con, index=False)
con.execute("CREATE TABLE clean_customers (crm_id INTEGER PRIMARY KEY, postal_code TEXT CHECK (postal_code IS NULL OR length(postal_code) = 5))")
for pc in ["75012", "1234"]:
    try:
        con.execute("INSERT INTO clean_customers VALUES (NULL, ?)", (pc,)); print(pc, "accepted")
    except sqlite3.IntegrityError as e:
        print(pc, "refused:", e)
```
<!--output-->
```text
75012 accepted
1234 refused: CHECK constraint failed: postal_code IS NULL OR length(postal_code) = 5
```

```sql
SELECT COUNT(*) AS invalid_postal_codes FROM crm WHERE postal_code IS NOT NULL AND length(postal_code) <> 5;
```
<!--output-->
```text
 invalid_postal_codes
                  199
```

**Your turn.** Write the SQL query that counts the rows whose consent is present but outside the list `yes`/`no`, then check that it gives the same number as pandas.

### Application 3.3 — Range or dependency? (section 3.2.3)

**Goal.** Compare three rules for spotting the data entry errors in the 6,000 lines of `entered_amounts.csv`, with the help of the truth to **judge** each rule.

**Step 1: the three rules.** A fixed bound, the statistical rule of 1.5 interquartile ranges, and the rule of dependency between columns:

```python
q1, q3 = entered["amount"].quantile([0.25, 0.75])
r_fixed = entered["amount"] > 1000
r_iqr = entered["amount"] > q3 + 1.5 * (q3 - q1)
r_dep = (entered["amount"] <= 0) | (entered["amount"] > entered["quantity"] * entered["unit_price"] + 0.01)
truth = read("truth_amounts.csv")
true = entered.merge(truth, on="line_id")["anomaly"].notna()
for name, r in {"fixed bound > $1,000": r_fixed, "1.5 interquartile ranges": r_iqr, "dependency": r_dep}.items():
    print(f"{name:26s} flagged {int(r.sum()):4d} | true {int((r & true).sum()):3d} | false alarms {int((r & ~true).sum()):3d}")
```
<!--output-->
```text
fixed bound > $1,000       flagged   28 | true  28 | false alarms   0
1.5 interquartile ranges   flagged  403 | true  52 | false alarms 351
dependency                 flagged   85 | true  85 | false alarms   0
```

**Step 2: which rule finds what?** For each **type** of anomaly, we look at the share found by each rule:

```python
tab = entered.merge(truth, on="line_id")
tab["fixed"], tab["iqr"], tab["dep"] = r_fixed.values, r_iqr.values, r_dep.values
res = tab[tab["anomaly"].notna()].groupby("anomaly")[["fixed", "iqr", "dep"]].mean().mul(100).round(0)
print(res.to_string())
```
<!--output-->
```text
                  fixed    iqr    dep
anomaly                              
decimal_x10         9.0   96.0  100.0
decimal_x100       81.0  100.0  100.0
placeholder_9999  100.0  100.0  100.0
sign_flipped        0.0    0.0  100.0
zero                0.0    0.0  100.0
```

**Reading the result.** The dependency rule finds **every** type of anomaly, without a false alarm, because it compares the amount with the quantity and the price. The statistical rule never sees negative or zero amounts (here it looks only upward) and drowns its true alerts in hundreds of large legitimate purchases. The fixed bound has no false alarms, but it finds only the enormous values: almost none of the decimal points shifted by ×10 (the table gives the share found by type), and nothing among the signs and the zeros. A range rule with only an upper bound **sees only the top of the distribution**.

**Your turn.** What is the largest fixed bound that gives as many true alerts as the rule of 1.5 interquartile ranges? How many fewer false alarms does it give? Why could you not have found it without the truth?

### Application 3.4 — Detecting a break in a series (section 3.2.5)

**Goal.** Find the day on which the website's export changes its unit, without knowing the date, and check that the register has no comparable break.

**Step 1: the median amount per day.**

```python
site["date"] = pd.to_datetime(site["created_at"].str.replace("Z", ""), format="ISO8601").dt.normalize()
site["t"] = site["total"].map(T.site_amount_to_number)
daily = site.groupby("date")["t"].median()
daily_ratio = daily / daily.rolling(7).median().shift(1)
print(daily_ratio[daily_ratio > 10].head(3).round(0).to_string())
```
<!--output-->
```text
date
2025-09-15    147.0
2025-09-16     86.0
2025-09-17     46.0
```

**Step 2: one threshold, several windows.** We check that the date found does not depend on the rolling window:

```python
for win in (3, 7, 14):
    r_ = daily / daily.rolling(win).median().shift(1)
    print("window of", win, "days: first day detected", r_[r_ > 10].index[0].date())
```
<!--output-->
```text
window of 3 days: first day detected 2025-09-15
window of 7 days: first day detected 2025-09-15
window of 14 days: first day detected 2025-09-15
```

**Step 3: the same question on the register.** We compare the median amount per ticket from one month to the next:

```python
tickets = register.dropna(subset=["amount"]).groupby(["file", "ticket"])["amount"].sum()
med = tickets.groupby("file").median()
print((med / med.shift(1)).round(2).describe()[["min", "max"]].to_string())
```
<!--output-->
```text
min    0.85
max    1.12
```

**Reading the result.** The website's break is detected on the same day whatever the window, with a ratio far above 10. In the register, the monthly median never moves by more than 15% from one month to the next: no break.

**Your turn.** What would happen if the break were a division by ten (dollars turned into tens of dollars)? Would your threshold of 10 detect it? How should it be chosen?

### Application 3.5 — Reconciling the website with the database (section 3.3.3)

**Goal.** Redo the waterfall of the website's revenue, in order: format, stray rows, definitions.

**Step 1: count and sum.**

```python
t_export = site["total"].map(T.site_amount_to_number)
db_site = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")]
db_revenue = db_site["order_id"].map(lines.groupby("order_id")["amount"].sum()).sum()
print("rows:", len(site), "against", len(db_site), "| sum:", round(t_export.sum(), 2), "against", round(db_revenue, 2))
```
<!--output-->
```text
rows: 6259 against 6078 | sum: 25012599.35 against 617715.45
```

**Step 2: the units, the tests, the duplicates.**

```python
after = site["created_at"].str.endswith("Z")
t_usd = t_export.where(~after, t_export / 100)
test = site["customer_email"].eq("test@example.com")
copy = site["order_ref"].duplicated(keep="first") & ~test
steps = {"unit": t_usd.sum() - t_export.sum(), "tests": -t_usd[test].sum(), "duplicates": -t_usd[copy].sum()}
print({k: round(float(v), 2) for k, v in steps.items()})
print("remaining gap:", abs(round(t_export.sum() + sum(steps.values()) - db_revenue, 2)))
```
<!--output-->
```text
{'unit': -24382796.13, 'tests': -36.24, 'duplicates': -12051.53}
remaining gap: 0.0
```

**Step 3: the daily totals.** We check that, day by day, the cleaned export and the database give the same thing (and not only over the year):

```python
clean = site[~test & ~copy].assign(usd=t_usd[~test & ~copy])
by_day_site = clean.groupby("date")["usd"].sum()
db_daily = db_site.assign(m=db_site["order_id"].map(lines.groupby("order_id")["amount"].sum())).groupby(pd.to_datetime(db_site["order_date"]))["m"].sum()
print("days compared:", len(db_daily), "| largest daily gap:", f"${(by_day_site - db_daily).abs().max():.4f}")
```
<!--output-->
```text
days compared: 365 | largest daily gap: $0.0000
```

**Your turn.** Remove the canceled orders from the export and say which number you would announce to the owner, with what sentence to define it.

### Application 3.6 — Reconciling the register with the database (section 3.3.4)

**Goal.** Read twelve files in different formats, then explain the gap between the sum of the lines and the total that the register prints.

**Step 1: the formats.** For one file, the function `T.read_register_file` returns the lines, the printed total, and the characteristics of the format:

```python
for name in ["register_2025-03.csv", "register_2025-08.csv", "register_2025-11.csv"]:
    df, total, meta = T.read_register_file(os.path.join(D, "register", name))
    print(name, "|", meta["encoding"], "| separator", repr(meta["separator"]), "|", meta["columns"], "columns |", len(df), "lines | total", total)
```
<!--output-->
```text
register_2025-03.csv | cp1252 | separator ';' | 8 columns | 916 lines | total 39038.9
register_2025-08.csv | utf-8-sig | separator ';' | 8 columns | 814 lines | total 42873.5
register_2025-11.csv | utf-8-sig | separator ',' | 9 columns | 1452 lines | total 60586.62
```

**Step 2: count and sum.**

```python
db_shop = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id")
db_shop = db_shop[(db_shop["channel"] == "Shop") & (db_shop["order_date"] >= "2025-01-01")]
print("count:", len(register), "against", len(db_shop))
print("sum  :", round(register["amount"].sum(), 2), "(read) |", round(files["printed_total"].sum(), 2), "(printed) |", round(db_shop["amount"].sum(), 2), "(database)")
```
<!--output-->
```text
count: 12678 against 12611
sum  : 547896.42 (read) | 560973.91 (printed) | 560973.91 (database)
```

**Step 3: matching line by line.** The key is ticket + item + quantity + price + rank:

```python
product_names = products[["product_id", "product_name"]]
r = T.match_register_database(register, orders, lines, product_names)
print(r["_merge"].value_counts().to_string())
copies = r[r["_merge"] == "left_only"]
empty = r[(r["_merge"] == "both") & r["amount"].isna()]
print("copies:", len(copies), "| empty amounts found in the database:", len(empty))
```
<!--output-->
```text
_merge
both          12611
left_only        67
right_only        0
copies: 67 | empty amounts found in the database: 398
```

**Step 4: the waterfall.**

```python
qp = empty["qty"] * empty["unit_price"]
steps = [register["amount"].sum(), -copies["amount"].sum(), qp.sum(), -(qp - empty["amount_db"]).sum()]
print([round(float(e), 2) for e in steps], "| total obtained:", round(sum(steps), 2), "| database:", round(db_shop["amount"].sum(), 2))
```
<!--output-->
```text
[547896.42, -3126.29, 16518.59, -314.81] | total obtained: 560973.91 | database: 560973.91
```

**Your turn.** Redo the waterfall **month by month** (use the `file` column) and build a table of twelve rows in which the remaining gap is zero everywhere.

### Application 3.7 — Reconciling the supplier's catalog (section 3.3.5)

**Goal.** Match two lists without a common key, and measure the effect of the **price tolerance**.

**Step 1: the "normalized name" key.**

```python
name_key = lambda s: s.map(lambda x: T.strip_accents(str(x)).lower().strip())
catalog["key"], products["key"] = name_key(catalog["description"]), name_key(products["product_name"])
m = catalog.merge(products[["product_id", "key", "purchase_cost"]], on="key", how="left")
m["price_gap"] = (m["purchase_price_before_tax"] / m["purchase_cost"] - 1).abs()
print(len(m), "rows after the join for", len(catalog), "catalog rows;", int(m["product_id"].isna().sum()), "without a match")
```
<!--output-->
```text
196 rows after the join for 118 catalog rows; 40 without a match
```

**Step 2: the price tolerance.** We vary the threshold and count the matched, ambiguous, and unmatched codes:

```python
for tol in (0.01, 0.035, 0.10):
    ok = m[m["price_gap"] <= tol]
    amb = ok["supplier_code"].duplicated(keep=False)
    print(f"tolerance {tol:5.1%}: matched {ok['supplier_code'].nunique():3d} | ambiguous codes {ok.loc[amb, 'supplier_code'].nunique():2d} | unmatched {len(catalog) - ok['supplier_code'].nunique():3d}")
```
<!--output-->
```text
tolerance  1.0%: matched  22 | ambiguous codes  0 | unmatched  96
tolerance  3.5%: matched  78 | ambiguous codes  2 | unmatched  40
tolerance 10.0%: matched  78 | ambiguous codes  5 | unmatched  40
```

**Step 3: the truth.** With the truth, we measure how many of the unambiguous matches are **correct**:

```python
truth_products = read("truth_products.csv")
ok = m[m["price_gap"] <= 0.035]
unamb = ok[~ok["supplier_code"].duplicated(keep=False)].merge(truth_products, on="supplier_code", suffixes=("", "_true"))
print("unambiguous matches:", len(unamb), "| exact:", int((unamb["product_id"] == unamb["product_id_true"]).sum()))
```
<!--output-->
```text
unambiguous matches: 76 | exact: 76
```

**Your turn.** With a 10% tolerance, are there any **wrong** matches among those you believe to be certain? And what happens to the number of ambiguous codes? What do you conclude about choosing a threshold that is too wide?

### Application 3.8 — Tolerances, rules, and the exception report (section 3.4)

**Goal.** Evaluate four reconciliation rules before and after cleaning, then build the exception report by owner.

**Step 1: the rules.** We reuse the objects of the previous applications (`t_export`, `db_revenue`, `clean`, `register`, `db_shop`, `copies`, `empty`). The tolerance is \$1 on the amounts and zero on the counts:

```python
def within_tolerance(a, b, abs_tol=0.01, rel_tol=0.0):
    return abs(a - b) <= max(abs_tol, rel_tol * abs(b))

rules_r = [("R1", "Website revenue", t_export.sum(), db_revenue, clean["usd"].sum(), 1.0), ("R2", "Website orders", len(site), len(db_site), len(clean), 0),
           ("R3", "Register revenue", register["amount"].sum(), db_shop["amount"].sum(), sum(steps), 1.0), ("R4", "Register lines", len(register), len(db_shop), len(register) - len(copies), 0)]
for i, n, a, b, aft, tol in rules_r:
    print(i, f"{n:20s}", "before:", "OK " if within_tolerance(a, b, tol) else "GAP", "| after:", "OK" if within_tolerance(aft, b, tol) else "GAP")
```
<!--output-->
```text
R1 Website revenue      before: GAP | after: OK
R2 Website orders       before: GAP | after: OK
R3 Register revenue     before: GAP | after: OK
R4 Register lines       before: GAP | after: OK
```

**Step 2: the exceptions.** We gather the exceptions with their owner and count them:

```python
def exceptions(source, nature, ref, amount, owner):
    return pd.DataFrame({"source": source, "nature": nature, "reference": ref, "amount": amount, "owner": owner, "status": "to do"})

exc = pd.concat([exceptions("Register", "scan copy", copies["file"] + " / " + copies["ticket"], copies["amount"], "register team"),
                 exceptions("Register", "empty amount", empty["file"] + " / " + empty["ticket"], empty["amount_db"], "register team"),
                 exceptions("Website", "export duplicate", site.loc[copy, "order_ref"], t_usd[copy], "web team"),
                 exceptions("Website", "test order", site.loc[test, "order_ref"], t_usd[test], "web team")], ignore_index=True)
print(exc.groupby("owner").agg(exceptions=("reference", "count"), amount=("amount", "sum")).round(2).to_string())
```
<!--output-->
```text
               exceptions    amount
owner                              
register team         465  19330.07
web team              181  12087.77
```

**Your turn.** Add rule R5, "match rate of the catalog ≥ 90%", and the catalog's exceptions (owner: "purchasing"). Which team has the most exceptions to deal with? Which one has the most money at stake?

### Application 3.9 — pandera and Great Expectations on the website's export (section 3.5)

**Goal.** Declare the checks on the website's export with pandera, then rerun them with Great Expectations, and compare the counts with yours.

**Step 1: the pandera schema.**

```python
import pandera.pandas as pa
site_schema = pa.DataFrameSchema({
    "order_ref": pa.Column(str, unique=True),
    "status": pa.Column(str, pa.Check.isin(["paid", "cancelled"])),
    "currency": pa.Column(str, pa.Check.isin(["USD"])),
    "customer_email": pa.Column(str, pa.Check(lambda s: s != "test@example.com", name="not a test email")),
})
try:
    site_schema.validate(site[["order_ref", "status", "currency", "customer_email"]], lazy=True)
except pa.errors.SchemaErrors as e:
    failures = e.failure_cases
print(failures.groupby(["column", "check"])["index"].nunique().to_string())
```
<!--output-->
```text
column          check                      
currency        isin(['USD'])                  1272
customer_email  not a test email                 60
order_ref       field_uniqueness                242
status          isin(['paid', 'cancelled'])    2444
```

**Step 2: the same thing with Great Expectations.**

```python
import great_expectations as gx
E = gx.expectations
with T.quiet():
    ctx = gx.get_context(mode="ephemeral")
    batch_def = ctx.data_sources.add_pandas("shop").add_dataframe_asset("site").add_batch_definition_whole_dataframe("all")
    suite = ctx.suites.add(gx.ExpectationSuite(name="site"))
    for e in [E.ExpectColumnValuesToBeUnique(column="order_ref"), E.ExpectColumnValuesToBeInSet(column="status", value_set=["paid", "cancelled"]),
              E.ExpectColumnValuesToBeInSet(column="currency", value_set=["USD"])]:
        suite.add_expectation(e)
    res = ctx.validation_definitions.add(gx.ValidationDefinition(name="site", data=batch_def, suite=suite)).run(batch_parameters={"dataframe": site})
for x in res.results:
    print(f"{x.expectation_config.type:36s} {x.expectation_config.kwargs['column']:10s} {'OK  ' if x.success else 'FAIL'} | unexpected: {x.result['unexpected_count']}")
```
<!--output-->
```text
expect_column_values_to_be_unique    order_ref  FAIL | unexpected: 242
expect_column_values_to_be_in_set    status     FAIL | unexpected: 2444
expect_column_values_to_be_in_set    currency   FAIL | unexpected: 1272
```

```python hide
num("a9_uniq_pa", int(failures[failures["column"] == "order_ref"]["index"].nunique())); num("a9_uniq_homemade", int(site["order_ref"].duplicated().sum()))
num("a9_status", int(failures[failures["column"] == "status"]["index"].nunique())); num("a9_currency", int(failures[failures["column"] == "currency"]["index"].nunique())); num("a9_test", int(failures[failures["column"] == "customer_email"]["index"].nunique()))
```
<!--output-->
```text
NUM a9_uniq_pa 242
NUM a9_uniq_homemade 121
NUM a9_status 2444
NUM a9_currency 1272
NUM a9_test 60
```

**Reading the result.** The two tools give the **same** counts for the status (2,444) and the currency (1,272); the email test (60 rows) exists only in pandera (we did not write the rule for Great Expectations). For uniqueness, they count 242 rows: **both** members of each pair of identical numbers, whereas `duplicated(keep="first")` counts only 121 (the copy). Same rule, different **counting convention**: before comparing a number of failures between two tools, check what it counts.

**Your turn.** Are the failing "statuses" real errors, or different spellings (case) of the same value? Change the rule (or normalize first) so as to flag only what is really wrong.

## Exercises

### Exercise 3.1 ⭐ — The completeness of the CRM (section 3.1.2)

Compute the completeness of each column of the CRM, then the share of records in which the email, the phone number, and the city are **all** filled in. Why is this rate equal to that of the email alone?

### Exercise 3.2 ⭐ — Validating a phone number (section 3.1.3)

After all separators have been removed, a phone number is valid if it is made up of ten digits and starts with `0` (numbers written with `+99` are brought back to `0`). How many phone numbers are invalid? What does this number say about the value of this indicator? What additional rule would detect the test rows?

### Exercise 3.3 ⭐⭐ — Choosing a uniqueness key (sections 3.1.3 and 3.1.8)

We want to measure the redundancy of the CRM. Compare three keys: the normalized email, the normalized phone number, and "email **or** phone". For each one, how many rows are redundant? Then open the truth (`truth_crm.csv`): how many redundant rows does the truth count, and, for the email and for the phone, how many groups of rows mix **different customers**?

### Exercise 3.4 ⭐⭐ — The dashboard before and after correction (section 3.1.7)

In the book's dashboard, the accuracy and the consistency of the website's export stand at 59.8%. Recompute the indicator "total matches the database" after correcting the unit (division by one hundred from September 15 on) and removing the test orders and the duplicates. What does it become?

### Exercise 3.5 ⭐ — The average that hides (section 3.1.8)

For each source that has validity indicators, compare the **average** of these indicators with the **worst** one (use `T.quality_indicators`). In which case is the average falsely reassuring?

### Exercise 3.6 ⭐ — Too strict, or normalizable? (section 3.2.2)

The rule "the website's currency is `USD`" fails for some of the rows. How many? Show that these failures are merely different spellings (`usd`, `$`) by normalizing before you check, and say which check you would keep in production.

### Exercise 3.7 ⭐⭐ — A dependency check (section 3.2.3)

For the register files from October to December (which contain the discount column), check that the amount equals `quantity × price × (1 − discount / 100)` to within one cent, on the lines where the amount is present. Why is this check impossible for the files from January to September?

### Exercise 3.8 ⭐⭐ — Does the register have a break? (section 3.2.5)

Compute the average order value (per ticket) by month in the register. What is the largest ratio between two consecutive months? Does this ratio resemble that of the website on September 15? How do you explain it?

### Exercise 3.9 ⭐⭐ — SQL constraints (section 3.2.7)

Load the CRM into an in-memory SQLite database. Write (1) a table with `CHECK` constraints on the postal code and the consent; (2) the query that returns the emails present more than once (after `lower(trim(...))`), with their number of occurrences; (3) the query that counts the website's orders without any line.

### Exercise 3.10 ⭐⭐ — The register's waterfall in December (section 3.3.4)

Take the waterfall of section 3.3.4 again, but for the month of **December** alone. What are the number of copies, the number of empty amounts, and the remaining gap?

### Exercise 3.11 ⭐⭐⭐ — The website's waterfall in September (section 3.3.3)

The month of September is cut in two by the change of unit. Build the waterfall of the website's revenue for **September alone**: how many export rows before the 15th, and how many from the 15th on? What amount does the unit error add to the month's raw sum? Is the remaining gap zero?

### Exercise 3.12 ⭐⭐⭐ — Tolerance and exceptions by month (section 3.4)

For the register, compute by month the relative gap between the sum of the amounts read and the printed total. With a relative tolerance of 0.5%, how many months pass **before** cleaning? And after cleaning (copies removed, empty amounts filled in)? Finally, build the table of exceptions by file (copies and empty amounts) and say which month has the most.

## Solutions

### Solution 3.1

```python
print((crm.notna().mean() * 100).round(1)[lambda s: s < 100].to_string())
f = crm[["email", "phone", "city"]].notna().all(axis=1)
print("email, phone, and city filled in:", round(100 * f.mean(), 1), "% | email alone:", round(100 * crm["email"].notna().mean(), 1), "%")
```
<!--output-->
```text
email                96.8
postal_code          94.1
marketing_consent    69.7
email, phone, and city filled in: 96.8 % | email alone: 96.8 %
```

The phone number and the city are 100% filled in: the "complete" record on these three columns therefore depends only on the email, and the two rates are equal. A composite indicator can never be better than its most incomplete column.

### Solution 3.2

```python
phone = T.normalize_phone(crm["phone"])
print("invalid phone numbers:", int(phone.isna().sum()), "| all-zero numbers:", int((phone == "0000000000").sum()))
```
<!--output-->
```text
invalid phone numbers: 0 | all-zero numbers: 140
```

No phone number is invalid: **all** the spellings normalize, including `0000000000`, the placeholder value of the test rows. An indicator of validity of form does not detect values that are absurd but well formed. To detect the test rows, you need a **rule on content** ("the phone number is not a string of zeros", "the email is not the team's own"), which is a matter of **business** validity, beyond form.

### Solution 3.3

```python
v = read("truth_crm.csv").assign(crm_id=lambda d: d["crm_id"].astype(str))
real = crm[crm["email"].ne("test@example.com")].copy()
real["tel"] = T.normalize_phone(real["phone"]); real["key"] = real["email"].str.strip().str.lower()
real = real.merge(v[["crm_id", "customer_id"]], on="crm_id")
print("redundant rows according to the truth:", int(v["is_duplicate"].sum()))
for name, col in {"email": "key", "phone": "tel"}.items():
    k = real[col].dropna()
    mixed = int((real.loc[k.index].groupby(col)["customer_id"].nunique() > 1).sum())
    print(f"{name:10s} redundant {int(k.duplicated().sum()):4d} | groups that mix customers: {mixed}")
either = (real["key"].notna() & real["key"].duplicated()) | (real["tel"].notna() & real["tel"].duplicated())
print("email or phone: redundant", int(either.sum()))
```
<!--output-->
```text
redundant rows according to the truth: 1000
email      redundant  677 | groups that mix customers: 3
phone      redundant 1000 | groups that mix customers: 0
email or phone: redundant 1003
```

```python hide
num("c3_true", int(v["is_duplicate"].sum())); num("c3_mail", int((real["key"].notna() & real["key"].duplicated()).sum())); num("c3_tel", int((real["tel"].notna() & real["tel"].duplicated()).sum())); num("c3_either", int(either.sum()))
num("c3_extra", int(either.sum()) - int(v["is_duplicate"].sum()))
num("c3_mixed_mail", int((real[real["key"].notna()].groupby("key")["customer_id"].nunique() > 1).sum()))
```
<!--output-->
```text
NUM c3_true 1000
NUM c3_mail 677
NUM c3_tel 1000
NUM c3_either 1003
NUM c3_extra 3
NUM c3_mixed_mail 3
```

The truth counts 1,000 redundant rows. The **phone** finds 1,000, the exact count, without any group that mixes customers; the **email** finds only 677, and 3 of its groups mix different customers (people with the same name whose addresses coincide); "email or phone" finds 1,003, or 3 more than the truth: these are the people with the same name. The best indicator is the one whose key is **the most stable from one copy to another**: here the phone number (the copies keep it, apart from its layout), not the email (missing or damaged in about one copy out of three). In real life, a phone number can also be shared by a family or change over time; here the simulation keeps it fixed. Note that a **count** equal to the truth does not prove that each row is the right one; here the check by group (no mixing of customers) confirms it.

### Solution 3.4

```python
t_export = site["total"].map(T.site_amount_to_number)
after = site["created_at"].str.endswith("Z")
t_usd = t_export.where(~after, t_export / 100)
oid = site["order_ref"].str.extract(r"WEB-(\d{6})")[0].astype(float)
db_t = oid.map(lines.groupby("order_id")["amount"].sum())
keep = ~site["customer_email"].eq("test@example.com") & ~site["order_ref"].duplicated()
for name, series in {"raw reading": t_export, "unit corrected": t_usd}.items():
    ok = ((series - db_t).abs() <= 0.01)[keep & db_t.notna()]
    print(f"{name:16s} exact orders: {100 * ok.mean():.1f}%")
```
<!--output-->
```text
raw reading      exact orders: 59.9%
unit corrected   exact orders: 100.0%
```

Once the unit is corrected, **all** the orders are exact (100%). The dashboard's 59.8% did not measure a diffuse defect but **a single batch defect**: a change of unit on 40% of the rows. (The raw reading gives 59.9% here, and not 59.8%, because the duplicates have been removed.)

### Solution 3.5

```python
ind = T.quality_indicators(crm, site, read("site_lines.csv"), register, files, orders, lines, products, REF)
val = ind[ind["dimension"] == "Validity"].groupby("source")["value"].agg(["mean", "min"]).round(1)
print(val.to_string())
```
<!--output-->
```text
         mean   min
source             
CRM      95.0  90.3
Website  79.9  61.0
```

For the website, the average of the validity indicators (about 80%) hides one indicator at 61% (the status in lowercase) and another at 99% (the test orders): the average is falsely reassuring about a column that fails for **four rows out of ten**. So look at **each indicator**, and the worst one in particular.

### Solution 3.6

```python
gap = ~site["currency"].eq("USD")
norm = site["currency"].str.upper().replace({"$": "USD"})
print("currencies ≠ USD:", int(gap.sum()), "| after normalization:", int((~norm.eq("USD")).sum()))
```
<!--output-->
```text
currencies ≠ USD: 1272 | after normalization: 0
```

The strict rule fails for about a fifth of the rows, but **none** of them is a real error: here, `usd` and `$` are two ways of writing US dollars (the shop sells only in US dollars; elsewhere, `$` alone could also be a Canadian or an Australian dollar). In production, we keep the check **after** normalization ("the normalized currency is USD"), which fails only if another currency appears.

### Solution 3.7

```python
q4 = register[register["file"] >= "register_2025-10.csv"].dropna(subset=["amount"])
expected = (q4["qty"] * q4["unit_price"] * (1 - q4["discount_pct"] / 100)).round(2)
fail = (q4["amount"] - expected).abs() > 0.011
print("lines tested:", len(q4), "| failing:", int(fail.sum()))
```
<!--output-->
```text
lines tested: 4135 | failing: 0
```

No line fails: the amount is consistent with the quantity, the price, and the discount. (The threshold is 0.011 rather than 0.01 because computers store decimals approximately: a gap of exactly one cent could otherwise come out slightly above 0.01.) For January to September, the discount column **does not exist** in the file: we can check only the inequality `amount ≤ quantity × price`, not the equality. A check depends on the **information available** in the source.

### Solution 3.8

```python
ao = register.dropna(subset=["amount"]).groupby(["file", "ticket"])["amount"].sum().groupby("file").mean()
r_ = (ao / ao.shift(1)).dropna()
print("average order value by month:", ao.round(1).tolist())
print("largest ratio between two months:", round(float(max(r_.max(), 1 / r_.min())), 2))
```
<!--output-->
```text
average order value by month: [92.9, 99.6, 94.9, 106.1, 102.3, 103.4, 108.6, 122.4, 100.9, 102.6, 95.9, 98.4]
largest ratio between two months: 1.21
```

```python hide
num("rmax_register", round(float(max(r_.max(), 1 / r_.min())), 2))
```
<!--output-->
```text
NUM rmax_register 1.21
```

The largest ratio is 1.21 (between August and September, a change of about twenty percent, the size you expect from ordinary variation in purchases): there is **no break** comparable to that of the website (a ratio of the order of 100). This agrees with what we have seen: the register's three formats change the **form** (separator, decimal mark) but not the **meaning** of the amounts, which stay in dollars.

### Solution 3.9

```python
con = sqlite3.connect(":memory:")
crm.to_sql("crm", con, index=False); site.to_sql("site", con, index=False); site_l.to_sql("site_lines", con, index=False)
con.execute("CREATE TABLE clean (id INTEGER PRIMARY KEY, postal_code TEXT CHECK (postal_code IS NULL OR length(postal_code) = 5), consent TEXT CHECK (consent IN ('yes', 'no')))")
print(con.execute("SELECT lower(trim(email)), COUNT(*) FROM crm WHERE email IS NOT NULL AND email <> 'test@example.com' GROUP BY 1 HAVING COUNT(*) > 1 ORDER BY 2 DESC LIMIT 3").fetchall())
print(con.execute("SELECT COUNT(*) FROM site s LEFT JOIN site_lines l ON l.order_ref = s.order_ref WHERE l.order_ref IS NULL").fetchone())
```
<!--output-->
```text
[('zomonin.valgren@example.org', 3), ('yulono.wenmer@mail.example', 3), ('tamonia.nevtier21@courier.test', 3)]
(60,)
```

The first query returns the addresses that are repeated most (three times each; remove `LIMIT 3` to get them all); the second counts the orders without lines: these are the test orders, which we found in 3.2.4. The `clean` table would refuse any insertion with a four-digit postal code or a consent outside the list (but it accepts an empty consent: add `NOT NULL` to forbid it).

### Solution 3.10

```python
r = T.match_register_database(register, orders, lines, products[["product_id", "product_name"]])
dec = r[r["file"] == "register_2025-12.csv"]
copies = dec[dec["_merge"] == "left_only"]
empty = dec[(dec["_merge"] == "both") & dec["amount"].isna()]
qp = empty["qty"] * empty["unit_price"]
amount_read = register.loc[register["file"] == "register_2025-12.csv", "amount"].sum()
total = files.set_index("file").loc["register_2025-12.csv", "printed_total"]
end = amount_read - copies["amount"].sum() + qp.sum() - (qp - empty["amount_db"]).sum()
print("copies:", len(copies), "| empty:", len(empty), "| read:", round(amount_read, 2), "| printed total:", total, "| after the waterfall:", round(end, 2), "| remaining gap:", abs(round(end - total, 2)))
```
<!--output-->
```text
copies: 6 | empty: 63 | read: 70924.34 | printed total: 73384.87 | after the waterfall: 73384.87 | remaining gap: 0.0
```

The remaining gap is zero: December reconciles like the whole year, with its own copies and its own empty amounts. The month has the most empty amounts of the year because it has the most lines (1,694).

### Solution 3.11

```python
t_export = site["total"].map(T.site_amount_to_number)
after = site["created_at"].str.endswith("Z")
t_usd = t_export.where(~after, t_export / 100)
month = pd.to_datetime(site["created_at"].str.replace("Z", ""), format="ISO8601").dt.month
sept = month.eq(9)
test = site["customer_email"].eq("test@example.com"); copy = site["order_ref"].duplicated() & ~test
db_s = orders[(orders["channel"] == "Website") & orders["order_date"].str.startswith("2025-09")]
db_revenue = db_s["order_id"].map(lines.groupby("order_id")["amount"].sum()).sum()
print("export rows before the 15th / from the 15th on:", int((sept & ~after).sum()), "/", int((sept & after).sum()))
print("raw sum:", round(t_export[sept].sum(), 2), "| unit error:", round((t_export[sept] - t_usd[sept]).sum(), 2), "| database:", round(db_revenue, 2))
print("tests:", round(t_usd[sept & test].sum(), 2), "| duplicates:", round(t_usd[sept & copy].sum(), 2), "| remaining gap:", abs(round(t_usd[sept & ~test & ~copy].sum() - db_revenue, 2)))
```
<!--output-->
```text
export rows before the 15th / from the 15th on: 248 / 294
raw sum: 3137730.81 | unit error: 3081125.52 | database: 55537.5
tests: 2.01 | duplicates: 1065.78 | remaining gap: 0.0
```

```python hide
num("s_before", int((sept & ~after).sum())); num("s_after", int((sept & after).sum())); num("s_raw", round(float(t_export[sept].sum()), 0)); num("s_unit", round(float((t_export[sept] - t_usd[sept]).sum()), 0)); num("s_db", round(float(db_revenue), 0))
num("s_ratio", round(float(t_export[sept].sum() / db_revenue), 0))
```
<!--output-->
```text
NUM s_before 248
NUM s_after 294
NUM s_raw 3137731.0
NUM s_unit 3081126.0
NUM s_db 55538.0
NUM s_ratio 56.0
```

September has 248 export rows in dollars (before the 15th) and 294 in cents (from the 15th on), tests and duplicates included. The month's raw sum is \$3,137,731 while the database gives \$55,538: **56 times** too much, because the unit error adds \$3,081,126 to the sum. Once the unit, the tests, and the duplicates have been dealt with, the remaining gap is **zero**.

### Solution 3.12

```python
amount_read = register.groupby("file")["amount"].sum()
printed = files.set_index("file")["printed_total"]
r = T.match_register_database(register, orders, lines, products[["product_id", "product_name"]])
copies = r[r["_merge"] == "left_only"].groupby("file")["amount"].sum()
empty = r[(r["_merge"] == "both") & r["amount"].isna()].groupby("file")["amount_db"].sum()
cleaned = amount_read - copies.reindex(amount_read.index, fill_value=0) + empty.reindex(amount_read.index, fill_value=0)
t = pd.DataFrame({"gap_before_pct": (100 * (amount_read - printed) / printed).round(2), "gap_after_pct": (100 * (cleaned - printed) / printed).round(3)})
print("months within the 0.5% tolerance: before", int((t["gap_before_pct"].abs() <= 0.5).sum()), "| after", int((t["gap_after_pct"].abs() <= 0.5).sum()))
exc = pd.DataFrame({"copies": r[r["_merge"] == "left_only"].groupby("file").size(), "empty": r[(r["_merge"] == "both") & r["amount"].isna()].groupby("file").size()}).fillna(0).astype(int)
print(exc.assign(total=exc.sum(axis=1)).sort_values("total", ascending=False).head(3).to_string())
```
<!--output-->
```text
months within the 0.5% tolerance: before 0 | after 12
                      copies  empty  total
file                                      
register_2025-12.csv       6     63     69
register_2025-11.csv       8     48     56
register_2025-10.csv       4     38     42
```

Before cleaning, none of the twelve months is within the 0.5% tolerance; afterward, **all** of them are, and the gap is even zero. The file with the most exceptions is that of **December** (the largest number of lines): the number of exceptions follows activity, so a rate per line (around 3% of empty amounts and 0.5% of copies over the year) would say more than a raw count.
