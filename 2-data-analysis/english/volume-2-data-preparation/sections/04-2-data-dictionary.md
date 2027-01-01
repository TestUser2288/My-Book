## 4.2 Building a data dictionary

The sheet describes a file; the **data dictionary** describes its **columns**. It is the document that says what `avg_satisfaction` means, what unit `annual_income` is in, which values are allowed in `acquisition_channel`, and what an empty cell stands for. This section shows how to build one without spending days on it (an automatic skeleton, completed by hand), how to **store** it, how to **check that it stays true**, and how to agree, beyond the columns, on the **words** the business uses.

```python hide
profiles = T.load("customer_profiles")
```

### 4.2.1 What a dictionary is for, and what it contains

Imagine that you receive the file `customer_profiles.csv` with no explanation. You see a column `avg_satisfaction`: is it out of 5? out of 10? calculated from how many responses? A column `annual_income`: in dollars? the customer's or the household's? actual or estimated? A dictionary answers these questions **once and for all**, instead of leaving every reader to ask them in every analysis.

For each column, we document eleven attributes. The first ones describe the column, the next ones say which values can be found in it, and the last ones where it comes from.

| Attribute | Question | Example for `annual_income` |
|----------------|------------------------------|------------------------------|
| **Name** | What is it called in the file? | `annual_income` |
| **Label** | What does it represent, in one sentence? | estimated annual household income |
| **Type** | What type of value, technical and logical? | decimal (`float64`), an amount |
| **Unit** | In what unit? | \$ |
| **Allowed values** | What domain, what bounds? | positive; for a category, the list of its values |
| **Required** | Can it be empty? | not required: it can be empty |
| **Coding of missing values** | What does an empty cell mean? | "not estimated" |
| **Example** | What does a value look like? | 54,000 |
| **Calculation rule or source** | Where does it come from? | external estimation model |
| **Sensitivity** | Does it need protection? | personal |
| **Version** | Since when, with what changes? | v1 |

Two of them deserve a closer look. The **type** is twofold: there is the **technical** type (what the computer says: integer, decimal, text) and the **logical** type (what the column means: a date, an identifier, a category, an amount). A date read as text has the technical type `str` and the logical type "date": the dictionary must give **both**, because the gap between them announces a cleaning job to be done. The **coding of missing values** is the one most often forgotten: an empty cell can mean "not asked", "unknown", "refused", or "zero", and the analysis changes completely depending on the answer (chapter 1).

> 💡 **Intuition.** A dictionary is a **contract** between the person who produces the file and those who use it: "here is what you will find in each column". When the contract is broken (a column changes units without notice), it is the contract that lets you **see it**.

### 4.2.2 Starting from a skeleton produced by the code

Writing a dictionary by hand, column by column, is slow and a source of mistakes. Yet a good part of the information can be **read** directly from the table: the technical type, the share of missing values, the number of distinct values, the minimum, the maximum, an example. The function `skeleton` gathers them in one row per column.

```python
sk = T.skeleton(profiles)
print(sk.to_string(index=False))
```
<!--output-->
```text
             column    type  missing_pct  distinct     min       max  example
        customer_id   int64          0.0      6000       1      6000        1
                age   int64          0.0        68      18        85       33
acquisition_channel     str          0.0         3    Shop   Website     Shop
      annual_income float64         17.3       555  6900.0  104400.0  54000.0
        orders_2025   int64          0.0        24       0        25        0
         spend_2025 float64          5.0      2838     0.0   3382.33      0.0
   avg_satisfaction float64          9.4       312     1.0       5.0     4.61
       site_minutes float64          0.0       533     0.2      86.4      2.4
```

At a glance, this skeleton already points to what will need documenting: three columns have **missing values** (17.3% of incomes, 5.0% of spend values, 9.4% of satisfaction scores), `acquisition_channel` takes only **three values** (it is a category: we will list them), `avg_satisfaction` runs from 1.0 to 5.0 (a score out of 5), and `customer_id` has as many distinct values as there are rows (it is a key).

But this skeleton **cannot** tell you the essential things. It does not know that `annual_income` is an **estimated** income, and the **household's**; that `age` is the age **on December 31, 2025**; that `spend_2025` is **with tax** and **after discounts**; that `avg_satisfaction` is a mean of **survey responses** (and therefore empty for anyone who did not respond). Neither the unit, nor the calculation rule, nor the sensitivity can be deduced from the values. An automatic skeleton does the **easiest** part of the work; the rest requires someone who knows the business.

> ⚠️ **Pitfall.** Do not confuse the **observed minimum and maximum** with the **allowed values**. The skeleton says that `avg_satisfaction` runs from 1.0 to 5.0 *in this file*; it does not guarantee that the score is not allowed to be 0 or 6. The rule is a **decision** (a score from 1 to 5), to be written by hand.

### 4.2.3 Completing it by hand

We complete the skeleton with what only someone from the business knows: the label, the unit, the allowed values, whether the column is required, the coding of missing values, the calculation rule, the sensitivity. The simplest way is to enter this information in a structured text file, then **merge** it with the skeleton: the automatic part always stays up to date, the human part is entered once. Here, in YAML format, are the main attributes of one column.

```python
import yaml
dico = T.full_dictionary(profiles, "customer_profiles")
card = dico[dico["column"] == "annual_income"].iloc[0]
keys = ["column", "label", "unit", "type", "missing_pct", "missing_code", "rule_or_source", "sensitivity"]
entry = {k: (None if pd.isna(card[k]) else card[k]) for k in keys}
print(yaml.safe_dump({k: (v.item() if hasattr(v, "item") else v) for k, v in entry.items()}, allow_unicode=True, sort_keys=False))
```
<!--output-->
```text
column: annual_income
label: Estimated annual household income
unit: $
type: float64
missing_pct: 17.3
missing_code: empty = not estimated
rule_or_source: external estimation model (see limits)
sensitivity: personal
```

The dataset's full dictionary then fits in one readable table. Here are its main columns.

```python
print(dico[["column", "label", "unit", "missing_pct", "sensitivity"]].to_string(index=False))
```
<!--output-->
```text
             column                                          label              unit  missing_pct sensitivity
        customer_id                            Customer identifier                            0.0    indirect
                age                              Age on 2025-12-31             years          0.0    personal
acquisition_channel     Channel through which the customer arrived                            0.0            
      annual_income              Estimated annual household income                 $         17.3    personal
        orders_2025                Number of orders placed in 2025            orders          0.0            
         spend_2025 Total spend in 2025, with tax, after discounts                 $          5.0            
   avg_satisfaction                  Average reported satisfaction score from 1 to 5          9.4            
       site_minutes                      Time spent on the website           minutes          0.0    personal
```

The **"sensitivity"** column deserves a word: it does not serve the analysis, it serves **protection**. It uses three labels: **personal** for columns that describe or name a person (name, address, age, city), **indirect** for those that lead back to a person through another table (the customer identifier), and **confidential** for those the business does not want to disclose (the purchase cost). Fill it in now, because chapter 5 will need it.

> 🧭 **In practice.** Have the dictionary filled in by **two people**: the one who knows the data (the analyst) for the types and the missing values, and the one who knows the business (the owner, a manager) for the labels, the units, and the rules. A column that nobody can describe is a column you should not use.

> 📒 **Practice.** Workbook, chapter 4: application 4.3, exercises 4.6 and 4.7.

### 4.2.4 Where to store the dictionary: a few formats

A dictionary is useful only if it is **easy to find, readable, and usable by a program**. Here are five common formats; none is the best everywhere.

| Format | Strengths | Weaknesses | When to use it |
|------------------|--------------------------|--------------------------|--------------------------|
| **Spreadsheet** (`.xlsx`) | everyone can open it, easy entry for non-technical people | harder for a program to read, goes out of date silently | dictionary written by business teams |
| **CSV** | simple, easy to version, readable by a program | no formatting, no nested structure | dictionary of a single dataset, feeding an automatic check |
| **YAML** (or JSON) | structured, nested, readable by a human and a program | requires some care with the syntax | dictionary that drives a process |
| **Markdown** | reads as is, stored with the code (README) | not designed to be read by a program | published documentation |
| **Database comments** | the dictionary lives **in** the database, next to the column | specific to each database engine, often ignored | company databases |

Whatever the format, the dictionary is stored **next to the file** it describes, with the same name, the same version, and the same date. It can also be **published** in a form that is pleasant to read: here is the dictionary of `customer_profiles` rendered as a web page.

```python hide
F4.capture_dictionary(dico)
```
<!--output-->
```text
figure: ch04-dictionary-screenshot.png
```

![The dictionary of customer_profiles published as a web page: one row per column, with label, unit, type, share of missing values, and sensitivity. Real screenshot of a page produced locally and rendered with a headless browser.](figures/ch04-dictionary-screenshot.png)

> 🧭 **In practice.** For an analyst working alone, **one CSV per dataset** (one row per column), stored next to the file, is the best trade-off between simplicity and usefulness. It opens in a spreadsheet, it is versioned with the code, and it can be **checked by a program**, which is what we do next.

### 4.2.5 A dictionary that lies: checking it automatically

The worst dictionary is the one that **is wrong without anyone knowing**: a column has changed units, a column has been added, a forbidden value has appeared. It is then more dangerous than no dictionary at all, because it inspires trust. A dictionary is **checked** like everything else: with an automatic test, run again each time a file arrives.

The function `check_dictionary` compares a table with its dictionary and lists the differences: column missing from the dictionary or from the file, different type, value outside the domain, empty cell in a required column. On the file as we described it, everything is in order; then we **degrade** it on purpose in four ways to see what the test catches.

```python
print("customer_profiles:", T.check_dictionary(profiles, dico) or "no anomaly")
profiles2 = profiles.assign(segment="A").drop(columns="site_minutes")
profiles2["age"] = profiles2["age"].astype(float)
profiles2.loc[0, "acquisition_channel"] = "Store"
for a in T.check_dictionary(profiles2, dico):
    print("-", a)
```
<!--output-->
```text
customer_profiles: no anomaly
- column missing from the dictionary: segment
- type of age: expected int64, found float64
- acquisition_channel: 1 value(s) outside the domain (Shop|Website|Social)
- dictionary column missing from the file: site_minutes
```

All four kinds of damage were detected: a column that appeared, a column that disappeared, a type that drifted, and an unknown value. None of these anomalies necessarily makes a calculation crash, and all of them can distort a result without anyone noticing. The same test, applied to the raw CRM, this time compares its dictionary with **real defects**.

```python
crm_dico = T.full_dictionary(crm, "crm_customers")
for a in T.check_dictionary(crm, crm_dico):
    print("-", a)
```
<!--output-->
```text
- city: 2808 value(s) outside the domain (20 allowed values)
- marketing_consent: 2428 value(s) outside the domain (yes|no)
- marketing_consent: 2161 empty value(s) although the column is required
```

Here the dictionary is **right** (it says what we expect of a city, of a consent), and it is **the file** that does not comply: 2,808 cities written in some way other than "City A" to "City T" (case, typo, trailing period, Arabic), 2,428 consents written in some way other than "yes" or "no" (`Y`, `1`, `TRUE`, `YES`...), and 2,161 empty consents. The test is not a complaint about the data, it is the **specification for the cleaning**: exactly the kind of work you learned to do in chapter 1.

We plug this test into the processing chain so that it stops the chain when the file no longer honors its contract.

```python noexec
anomalies = T.check_dictionary(df, dico)
assert not anomalies, "\n".join(anomalies)     # the build stops: the file no longer matches its dictionary
```

> ⚠️ **Pitfall.** A test that fails **without blocking anything** is a witness nobody hears. Decide in advance what a failure does: stop the chain, send a message, or put the file in quarantine. A check that triggers nothing is a decoration.

> 📒 **Practice.** Workbook, chapter 4: application 4.4, exercise 4.8.

### 4.2.6 Dictionary and business glossary: a single definition

The dictionary says what a **column** contains. But many disagreements are not about a column: they are about a **word**. What is an "active customer"? A "canceled order"? An "average order value"? Everyone has their own definition, and the numbers diverge without anyone having made a mistake, as we saw with the four numbers in the introduction.

Take "active customer". Here are three reasonable definitions, on the same orders, as of December 31, 2025.

```python
ref = pd.Timestamp("2025-12-31")
orders["day"] = pd.to_datetime(orders["order_date"])
def active(days, minimum=1):
    r = orders[orders["day"] > ref - pd.Timedelta(days=days)]
    return int((r.groupby("customer_id").size() >= minimum).sum())
print("at least 1 order in 12 months :", active(365))
print("at least 1 order in 6 months  :", active(183))
print("at least 2 orders in 12 months:", active(365, 2))
print("signed-up customers           :", len(T.load("customers")))
```
<!--output-->
```text
at least 1 order in 12 months : 3875
at least 1 order in 6 months  : 3148
at least 2 orders in 12 months: 2654
signed-up customers           : 6000
```

Depending on the definition, the shop has **2,654, 3,148, or 3,875 active customers**, not to mention the 6,000 who signed up. The gap between the smallest count and the largest is **more than 1,200 customers**, or nearly a third of the largest. A campaign budgeted "per active customer" would cost almost half as much again (3,875 customers against 2,654) depending on who wrote the definition. Hence the **business glossary**: a short document that gives **one definition per word**, with its exact calculation.

| Term | Definition adopted | Calculation | Counterexample |
|--------------|--------------------------|------------------------------|------------------------|
| **Active customer** | customer who placed at least one paid order in the last 12 months | distinct `customer_id` in the orders from January 1 to December 31 | a customer who signed up but never ordered is not active |
| **Canceled order** | order whose status is `cancelled` once the case is normalized; **excluded** from revenue and from the number of orders | `lower(status) = 'cancelled'` | a returned order is not canceled: it was delivered |
| **Average order value** | revenue **with tax, after discounts**, divided by the number of **distinct** orders, calculated on the total | `SUM(amount) / COUNT(DISTINCT order_id)` | the mean of the channels' average order values is not the average order value |
| **Quarter** | calendar quarter: Q4 = October 1 to December 31 inclusive | `date >= '2025-10-01' AND date < '2026-01-01'` (also right when the column contains the time) | an extraction stopped on December 15 is not a quarter |

We see the same thing with the **canceled order**: in the website's raw export, the "paid" status is written in **three ways**.

```python
so = T.load("site_orders")
print(so["status"].value_counts().to_dict())
```
<!--output-->
```text
{'paid': 3629, 'PAID': 1537, 'Paid': 907, 'cancelled': 186}
```

Three spellings of the same word (`paid`, `PAID`, `Paid`) and 186 `cancelled` rows. A rule that counted "the rows whose status is `paid`" would see only 3,629 of the 6,073 paid rows, or **60%**: about **40%** of the paid rows would vanish from revenue. It is the dictionary that must say that the status has two values **after normalization**, and the glossary that says canceled orders are excluded.

> 💡 **Intuition.** The dictionary says **what is in the file**; the glossary says **what the words of the business mean**. Without the second, two analysts who read the first perfectly can still announce two different numbers.

Three rules make a glossary useful.

1. **One word, one definition, one owner.** The person who can settle a disagreement is named.
2. **The calculation written next to the sentence.** "Active customer" is not enough; `COUNT(DISTINCT customer_id)` over a precise period is.
3. **Words change, their history does not.** If you redefine "active customer" (from 12 to 6 months), **keep** the old definition in an earlier version and recalculate the old numbers, otherwise the curve jumps.

### 4.2.7 Three dictionaries for the shop

Let us bring together what we have just built for three datasets: the reference table `customers`, the reference table `products`, and the raw CRM. For each one, the table counts the columns, those that are sensitive, those that are required, those whose values are **listed** (a domain), and those with missing values.

```python hide-code
rows_r = []
for name in ["customers", "products", "crm_customers"]:
    d = T.load(name, dtype=str if name == "crm_customers" else None)
    dd = T.full_dictionary(d, name)
    rows_r.append({"dataset": name, "columns": len(dd), "sensitive (personal or indirect)": int(dd["sensitivity"].isin(["personal", "indirect"]).sum()),
                   "confidential": int((dd["sensitivity"] == "confidential").sum()), "required": int((dd["required"] == "yes").sum()),
                   "listed domain": int(dd["allowed_values"].fillna("").ne("").sum()), "with missing": int((dd["missing_pct"] > 0).sum())})
print(pd.DataFrame(rows_r).to_string(index=False))
```
<!--output-->
```text
      dataset  columns  sensitive (personal or indirect)  confidential  required  listed domain  with missing
    customers        8                                 5             0         8              4             0
     products        7                                 0             1         7              1             0
crm_customers       11                                 9             0         7              3             3
```

The CRM is by far the most **sensitive** dataset: 9 columns out of 11 are personal data or lead back to them. The reference table `products` has no personal data, but its `purchase_cost` is **confidential** for the business: the dictionary must say so, to prevent it from being published by accident. And it is the CRM again that has **three columns with missing values**, which the team will have to decide to treat or to accept. This table is the beginning of an **inventory** of the business's data: it shows where the risks and the work ahead are.

### 4.2.8 Keeping the dictionary alive: versions and changes

A dictionary is never "finished": columns evolve, units change, new values appear. What matters is to **track** these changes instead of suffering them. Two habits are enough.

**A change log** at the top of the dictionary: for each modification, the date, the change, the reason, and the name of the person. For example: "2025-09-15: `total` goes from dollars to cents (change of the website's platform); previous unit: dollars". This is what allows someone, six months later, to understand why a series **jumps** on a precise date.

**A version number that says how serious the change is.** There are two kinds of modification.

| Type of change | Example | Effect on existing analyses | Version |
|------------------|--------------------------------|--------------------------------|------------|
| **Compatible** | add a column, clarify a label, add a value to a category | none in principle: yesterday's analyses still run (recheck those that list the category's values) | 1.1 → 1.2 |
| **Incompatible** | change a column's unit, rename or delete a column, redefine a word of the glossary | yesterday's analyses may give a **wrong** result without any visible error | 1.2 → **2.0** |

An **incompatible** change is **announced** before it happens: who reads this column? (the column lineage of section 4.3 answers), who has to adapt their calculation? From what date? The automatic test of section 4.2.5 catches some incompatible changes **after** the fact: a renamed or deleted column always, a change of units only if the dictionary sets bounds (`min_allowed` and `max_allowed`, which `check_dictionary` can read), a new definition never. The change log and the lineage let you **anticipate** them.

> 💡 **Intuition.** A dictionary is like an appliance's manual: most useful when the appliance changes. Its value is measured by how easily you can find **what changed and when**.

> ✅ **Key takeaways.** A dictionary describes each column (**label, technical and logical type, unit, allowed values, required or not, coding of missing values, rule or source, sensitivity**); you produce an **automatic skeleton** (types, missing values, distinct values, bounds, example) and **complete it by hand**; you store it next to the file, as CSV or YAML; you **check it with a test** that stops the chain; and you add a **glossary** that gives **a single definition** of each word the business uses: on the same orders, "active customers" number 2,654, 3,148, or 3,875.

> 📒 **Practice.** Workbook, chapter 4: applications 4.3 to 4.5, exercises 4.6 to 4.9.
