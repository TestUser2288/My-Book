# Chapter 4: Documentation and Data Dictionaries

> "A number that nobody can rebuild is a number that nobody can defend."


The owner stops you at the coffee machine, a folder in hand. "My colleague in accounting went back to your fourth-quarter analysis for the annual accounts. **She can't find your number.** You told me \$211,434 for the website, and she gives me a different figure. What's missing?"

You take the question calmly, because you know there are two possible answers. Either one of you made a mistake, or (and this is the more common case) **you are both right**, but you are not talking about the same number. Let us run the experiment on the shop's data: four honest calculations of "fourth-quarter revenue for the website channel", which differ only by a choice that nobody wrote down.

```python
website_q4 = x[(x["channel"] == "Website") & (x["order_date"] >= "2025-10-01")]
variants = {
    "with tax, after discounts, up to December 31": website_q4["amount"].sum(),
    "before tax (example sales tax of 20%)": website_q4["amount"].sum() / 1.2,
    "before discounts": (website_q4["quantity"] * website_q4["unit_price"]).sum(),
    "extraction stopped on December 15": website_q4[website_q4["order_date"] <= "2025-12-15"]["amount"].sum(),
}
for name, v in variants.items():
    print(f"{T.usd(v):>14}  {name}")
```
<!--output-->
```text
   $211,433.79  with tax, after discounts, up to December 31
   $176,194.83  before tax (example sales tax of 20%)
   $214,992.95  before discounts
   $166,108.12  extraction stopped on December 15
```

Four numbers, all of them **correct**, with nearly \$49,000 between the lowest and the highest: the **tax**, the **discounts**, the **date** of the extraction. There is no calculation error here; what is missing is the **sentence** that says which one was calculated. Here is what your colleague would have liked to find next to the number.


![The number \$211,434 and the six questions asked by anyone who has to rebuild it: from which source, extracted when, with tax or before tax, which rows were left out, which definition of the quarter, with which version of the code.](figures/ch04-what-is-missing.png)

This chapter teaches you to answer these six questions **before** anyone asks them, by **documenting** what you received (the datasets), what you did with it (the transformations), what the columns mean (the dictionary) and, to go further, **where each number comes from** (the lineage).

## Why an analyst documents

Documentation is not red tape; it is the part of the work that **makes the rest reusable**. Here are four reasons, all of which you will meet in your first year.

- **Redo.** In three months, the owner will ask you for the same analysis on the next quarter. If the work is written down, it can be **replayed** in ten minutes; if not, it has to be **redone** in three days, with slightly different results and no way to know why.
- **Understand.** A `status` column that contains `PAID`, `paid`, and `Paid` does not explain itself. Neither does a `total` column that changes units in September. Documentation makes these traps **visible to the next person**, including you in six months.
- **Audit.** A number that goes into the annual accounts, a loan application, or a pricing decision can be challenged. Being able to show the **chain** (the source, the rules, the checks) turns an opinion into a demonstration.
- **Hand over.** One day, someone will take over your job. Documentation is the difference between a ten-minute handover and a ten-day investigation.

> 💡 **Intuition.** Documenting means writing for **someone intelligent who was not at the meeting**. This person can read Python, SQL, and tables; what they do not know is what **you** knew when you did the work. Almost always, this person is you in six months.

## The path through this chapter

The core path has two steps, which match the two kinds of things you document.

- **4.1 Documenting datasets and transformations**: the dataset sheet (where the data come from, what one row represents, what is known about their defects), then the **log** of a cleaning (a rule, a reason, row counts before and after), written by the code itself.
- **4.2 Building a data dictionary**: what each column means (label, type, unit, allowed values, coding of missing values, sensitivity), how to produce a skeleton automatically, how to **check that it stays true**, and how to agree on a single definition of "active customer", "canceled order", or "average order value".

An optional section extends this path: **➕ 4.3 Data lineage and audit trails**, to know **where a number comes from**, prove that an input has not changed (fingerprints), keep an audit log, and replay a result from the raw files thanks to its documentation.

## The data for this chapter

> 📦 **Four of the shop's datasets.** The chapter documents files that you already know or will meet again: `crm_customers.csv` (the CRM, 7,140 rows, messy: it is the example for the sheet and the log), `customers.csv` and `products.csv` (the clean reference tables from Volume I), and `customer_profiles.csv` (the profile of 6,000 customers, with missing values: it is the example for the dictionary). The orders (`orders.csv`, `order_lines.csv`) are used to calculate the numbers we document. All of them are **simulated**; the `truth_*.csv` files serve only to **judge** our choices at the end of a study: we never open them to clean.

All the code in this chapter is **really run**: what you read under a block is what the code produced, not an illustration.

> 📒 **Practice.** Chapter 4 of the workbook offers eight applications (sheets, logs, dictionaries, lineage, fingerprints) and twelve exercises with solutions; each section of the book points to the ones that extend it.


## 4.1 Documenting datasets and transformations

There are two separate things to document: **what you received** (a dataset, with its history and its defects) and **what you did with it** (a series of transformations, each with a rule and a reason). The first goes into a **sheet**, the second into a **log**. This section shows both, then how to store them so that someone else, or you later on, can replay everything from the raw file.


### 4.1.1 What to document: one sheet per dataset

A dataset is more than a table: it is a table **with a history**. Two files that look identical may not mean the same thing, depending on who produced them, when, and with what scope. The dataset sheet (also called a *datasheet*, or the dataset's "identity card") records ten pieces of information.

| Heading | The question it answers | Example for the CRM |
|----------------|------------------------------|------------------------------|
| **Source** | Who produced it, with which tool? | export from the shop's CRM |
| **Extraction date** | On what date was it obtained? | December 31, 2025 |
| **Scope** | What is in it, and what is not? | customers entered since 2018, duplicates included |
| **Grain** | What is **one row**? | one entry of a record, not one customer |
| **Key** | What identifies a row? | `crm_id`, the entry number |
| **Contents** | How many rows and columns, what fingerprint? | measured by the code |
| **Known limits** | Which defects have already been spotted? | duplicates, mixed formats, test rows |
| **Version** | Which version, which file name? | `v1` |
| **Owner** | Who answers questions about this dataset? | the customer relations team |
| **Rights and sensitivity** | Are we allowed to use it, and how? | personal data, internal use |

Two of these headings do half the work on their own: the **grain** (what is one row?) and the **source** (where does it come from?). In Volume I, you saw that forgetting the grain causes double counting; forgetting the source causes most of the numbers that fail to match.

> 💡 **Intuition.** The sheet answers a single question, asked by someone who has never seen the file: **"Can I trust it for what I want to do with it?"** If the sheet does not let them answer, it is incomplete.

### 4.1.2 Filling in the CRM's sheet

Part of the sheet can be **measured** (the number of rows and columns, the fingerprint of the contents); the rest has to be **asked** (of the person who made the export) or **observed** by looking at the data. Let us combine the two: the function `dataset_sheet` takes the information entered by hand and adds what the table itself reveals.

```python
T.dataset_sheet(crm, **{
    "name": "crm_customers (v1)", "source": "export from the shop's CRM", "extraction date": "2025-12-31",
    "scope": "customers entered since 2018, duplicates included", "one row =": "one entry of a record (not one customer)",
    "key": "crm_id (entry number)", "owner": "customer relations team",
    "known limits": "duplicates, mixed formats, test rows", "rights": "personal data, internal use"})
```
<!--output-->
```text
name                  : crm_customers (v1)
source                : export from the shop's CRM
extraction date       : 2025-12-31
scope                 : customers entered since 2018, duplicates included
one row =             : one entry of a record (not one customer)
key                   : crm_id (entry number)
owner                 : customer relations team
known limits          : duplicates, mixed formats, test rows
rights                : personal data, internal use
rows                  : 7,140
columns               : 11
content fingerprint   : 6b9a2cebb28b
```

The CRM has **7,140 rows** and **11 columns**. The **fingerprint** is a twelve-character code calculated from the entire contents: the same sheet, applied later to the same file, will give the same fingerprint; if someone changes a single cell, it will change (we come back to this in 4.3). It is a simple way to **prove** that we are talking about the same file.

Three remarks about this sheet.

- **The "known limits" heading is the most useful and the most neglected.** Write down what you already know, even roughly: "duplicates likely, not measured", "amounts sometimes empty", "dates in mixed formats". A limit that is reported is a trap the next reader avoids.
- **The grain is not the customer.** A row of the CRM is an **entry**, and a customer entered three times appears three times. Writing "one row = one entry of a record" keeps a colleague from taking `len(crm)` as the number of customers.
- **The sheet is stored with the file.** Put it in the same folder and give it the same name (`crm_customers_v1.md`), or at the top of the project folder: a data file without its sheet is an orphan.

> ⚠️ **Pitfall.** Do not **deduce** the sheet by looking at the file. The table can tell you the number of rows, but not why the customers from 2018 are there, nor who made the export. Ask the source, **in writing**, and keep the answer.

> 📒 **Practice.** Workbook, chapter 4: application 4.1, exercises 4.1 and 4.2.

### 4.1.3 Documenting a transformation: the decision log

The sheet describes the raw data. We still have to document **what we do with them**. Cleaning data is a series of **decisions**: we remove the test rows, we put the email addresses in lowercase, we merge the duplicates. Each one is open to debate, and each one has a measurable effect. The **decision log** records five pieces of information for each step.

1. **The rule**: what you do, in one precise sentence ("remove the rows whose address is `test@example.com`").
2. **The reason**: why ("they are not customers"). This is the part that nobody writes, and that everybody misses later.
3. **The row counts**: how many rows **before**, how many **after**.
4. **The number of rows affected**: removed, or modified without being removed.
5. **A fingerprint of the result**: to be able to check, later, that replaying the steps leads to the **same table**.

These row counts are not decoration: they obey a **conservation equation**.

> 📐 **The conservation equation.** For any series of steps that only removes or modifies rows, the number of rows read, minus the number of rows removed at each step, is the final number of rows: $N_{\text{read}}-\sum_k r_k=N_{\text{final}}$. If the calculation does not balance, a step has **lost** or **invented** rows without saying so. It is the simplest and most powerful check on a cleaning.

What makes the log valuable is that it turns a claim ("I cleaned the CRM") into a **verifiable sequence**: each line of the log can be replayed, challenged, and corrected separately.

### 4.1.4 A log written by the code

Keeping this log by hand is tedious and fragile: you forget a step, or copy a count wrongly. It is better for **the code to write it itself**, at each step, at the moment it acts. The principle takes a few lines: a small class `Log` whose method `step` receives the table before, the table after, the rule, and the reason, and records the rest automatically.

```python
j = T.Log("crm", crm)
is_test = crm["email"].fillna("").str.strip().str.lower().eq("test@example.com")
after = j.step(crm, crm[~is_test].copy(), "remove the test rows", "they are not customers")
print(j.table()[["step", "rule", "before", "after", "removed"]].to_string(index=False))
```
<!--output-->
```text
step                                  rule  before  after  removed
read read the raw file, everything as text    7140   7140        0
   1                  remove the test rows    7140   7000      140
```

In this example, a single step is recorded: 7,140 rows read, 140 test rows removed, 7,000 rows left. The function `clean_crm`, supplied with the chapter, chains **four** steps of this kind. Here is what it records.

```python
clean, log = T.clean_crm(crm)
t = log.table()
print(t[["step", "before", "after", "removed", "modified", "fingerprint"]].to_string(index=False))
print("read, removed, final:", log.conservation())
```
<!--output-->
```text
step  before  after  removed  modified  fingerprint
read    7140   7140        0         0 6b9a2cebb28b
   1    7140   7000      140         0 85a6f1f14d17
   2    7000   7000        0       357 b462ae06ecab
   3    7000   7000        0      5624 26447e37f77b
   4    7000   6323      677         0 4b3aa97529de
read, removed, final: (7140, 817, 6323)
```

The last line is the conservation equation: **7,140 rows read, 817 removed (140 + 677), 6,323 final rows**. It balances. The four steps are as follows.

| Step | Rule | Reason |
|------|--------------------------------|------------------------------|
| 1 | remove the test rows (address `test@example.com`) | they are not customers |
| 2 | email addresses: remove the spaces, convert to lowercase; set to empty those that do not have exactly one `@` or that contain two dots in a row | an address can only be compared once normalized; an invalid address is not information |
| 3 | phone numbers: keep only the digits | a common format, to be able to compare |
| 4 | duplicates: one row per normalized address, keeping the smallest `crm_id` | two entries of the same address are the same customer |


![CRM row count after each step: 7,140 rows read, 140 test rows removed, 357 addresses and 5,624 phone numbers normalized, then 677 duplicates removed. The orange bars are the steps that remove rows, the blue bars those that modify without removing.](figures/ch04-crm-log.png)

Two columns deserve a word. **"modified"** counts the rows in which the value of at least one cell changed: 357 addresses were corrected or set to empty (spaces, capitals, invalid address), and 5,624 phone numbers changed format. No row disappeared at these steps: the row count does not move, but the log shows the **extent** of the transformation. **"fingerprint"** is that of the table obtained at the end of the step; two people who apply the same rules to the same file will get the same fingerprints, step by step (provided they keep the rows in the same order and the columns in the same types). If they diverge at step 3, the disagreement is **located** immediately.

The log also lets us question a rule. Keeping only the digits does not bring every phone number to one format: the 1,420 numbers written with the international prefix `+99` keep those two digits in place of the leading 0. Before **comparing** phone numbers, that prefix would have to be dealt with too, and the log would gain a line.

> 💡 **Intuition.** The log is a **bank statement**: every debit is justified, and the closing balance is checked. We do not ask a bank for a balance on trust, and we should not ask anyone to believe an analyst's number without a statement either.

> 📒 **Practice.** Workbook, chapter 4: application 4.2, exercise 4.3.

### 4.1.5 The log against the truth: what it shows, what it does not say

The log records **what we did**. It does not say whether it was **right**. Since the CRM is simulated, we can open the truth file (`truth_crm.csv`) to find out what our four steps really achieved. This is a luxury you never have in real life; it lets us measure the difference between "I applied the rule" and "the rule was right".

```text
test rows removed at step 1          : 140 out of 140 (other rows removed: 0)
rows removed at step 4               : 677, of which 674 true duplicates and 3 wrong merges
final rows                           : 6323 for 5997 distinct customers (truth: 6,000)
true duplicates that remain          : 326
```

There are four lessons here.

1. **Step 1 is perfect**: the 140 test rows, and only those, were removed.
2. **Step 4 removes almost only true duplicates** (674 out of 677) but **wrongly merges three different customers** into others who had the same normalized address: people with the same first and last name, whose addresses coincide. The rule "one address equals one customer" is reasonable, **not infallible**: the log writes it down, the truth judges it.
3. **326 duplicates remain**, because the rule only sees addresses that are **identical**: duplicates whose address is missing or different slip through. The 6,323 final rows describe 5,997 distinct customers, when there are 6,000: **three customers have disappeared** and 326 rows are surplus. Finding the others requires fuzzy matching on names, the subject of section 2.5.
4. **The log hid nothing**: it is precisely because the rule, the reason, and the row counts are written down that we can measure its defects afterwards. A cleaning without a log leaves the same result, with no way to discuss it.

> ⚠️ **Pitfall.** A well-kept log does not make a cleaning correct; it makes it **open to challenge**, which is better than a cleaning nobody can examine. Never write "data cleaned" in the log without the row counts: that is not documentation, it is a claim.

### 4.1.6 README, comments, file names: the rest of the documentation

The sheet and the log are the core. Around them, three habits complete the system.

**A project README.** It is the first file opened by anyone who discovers the folder. It fits in twenty lines and answers: *what is this project for? how do I run it again? what is in each folder? whom do I contact?*

```markdown
# Summary of the fourth quarter of 2025: shop

**Question**: revenue, average order value, and return rate by channel, Q4 2025 against Q4 2024.
**Deliverables**: `output/summary_q4.csv`, `output/chart_q4.png`, `output/message_owner.md`.

## Running it again
1. Put the raw files in `input/` (see their sheets: `input/*.md`).
2. Run `python run.py` (a single command, everything from the raw files).
3. Compare `output/log.csv` with the previous version.

## Folders
`input/` raw files, never modified · `work/` intermediate files · `output/` deliverables · `docs/` dictionary, glossary

**Author**: analysis · **Last updated**: 2026-01-05 · **Data version**: v1
```

**Comments that say *why*.** A comment that repeats the code is noise; a comment that explains a **decision** is documentation. Compare.

```python
# useless: the code already says it
df = df[df["total"] < 1000]   # keep totals below 1000

# useful: it says WHY
df = df[df["total"] < 1000]   # above: probably in cents (the website changed units on September 15), set aside to be converted
```

**File names that carry the date and the version.** No `data_final.csv`, `data_final2.csv`, or `data_REALLY_final.csv`. A simple convention is enough: `name_YYYY-MM-DD_vN.ext`, with the **extraction date** (not the day you opened the file) and a version number that goes up each time the contents change. When a file covers a period rather than a day, the period takes the place of the date, with the year first again.

| Avoid | Prefer | Why |
|------------------------|------------------------------------|------------------------------|
| `customers_final.csv` | `crm_customers_2025-12-31_v1.csv` | you can read the extraction date, and the file can be found again |
| `customers_final2.csv`, `customers_REAL.csv` | `crm_customers_2025-12-31_v2.csv` | a version is a number, not an adjective |
| `Copy of sales (3).xlsx` | `sales_2025-Q4_v3.xlsx` | no copies without a proper name |
| `export 05-12.csv` | `register_export_2025-12-05_v1.csv` | dates in ISO format (year first): no doubt between May 12 and December 5, and alphabetical order is chronological order |

> 🧭 **In practice.** **Never** modify a raw file: copy it into `work/` and work on the copy. The raw file in `input/` stays as it was on the day it was delivered, together with its sheet and its fingerprint; it is what lets you **replay everything**.

### 4.1.7 Reproducibility: redoing everything from the raw files

The ultimate test of documentation is simple: **can someone else, or you in six months, redo the work from the raw files and get the same result?** In concrete terms: a single command that reads the raw files, applies the steps in order, and writes the log and the deliverables. No manual operation between two steps, no hidden state.

This can be **checked**: run the whole cleaning a second time, from the raw file read again, and compare the fingerprints.

```python
raw2 = T.load("crm_customers", dtype=str)            # read the file again: no state is kept
clean2, log2 = T.clean_crm(raw2)
print("same final fingerprint:", T.fingerprint_df(clean2) == T.fingerprint_df(clean))
print("same fingerprints at each step:", list(log2.table()["fingerprint"]) == list(log.table()["fingerprint"]))
```
<!--output-->
```text
same final fingerprint: True
same fingerprints at each step: True
```

The two runs produce exactly the same result, step by step. This is the practical definition of **reproducibility**: not "we should get roughly the same thing", but "the fingerprints are identical".

> ⚠️ **Pitfall.** An operation that depends on **chance** (a sample drawn without a seed), on the **clock** (today's date written into the result), or on the **order** in which a folder is read (files taken in the order the system lists them) breaks reproducibility. Set the seed, pass the date as a parameter, sort the files.

### 4.1.8 Good and bad documentation

Let us finish with two portraits. Documentation is good when it is **short, verifiable, and up to date**. It is bad when it is vague, impossible to check, or out of date.

| Bad documentation | Good documentation | What changes |
|----------------------|------------------------------------|----------------------|
| "Data cleaned." | "7,140 rows read, 140 test rows and 677 email duplicates removed, 6,323 final rows." | row counts that can be checked |
| "CRM export." | "CRM export of December 31, 2025, all customers entered since 2018, v1, fingerprint `6b9a2cebb28b`." | a date, a scope, a version |
| "Amounts are in dollars." | "`total`: dollars up to September 14, 2025, **cents** from September 15 on (change on the website)." | the unit and where it stops |
| "See the notebook." | "`python run.py` redoes everything from `input/`; expected result: fingerprint `4b3aa97529de`." | a command and an expected result |
| "Old dictionary, may still be valid." | "Dictionary v3, checked automatically against the file on January 5, 2026." | a dated check |

The last row announces the next section: a data dictionary that is never checked always ends up lying.

### 4.1.9 How much to document? In proportion to the stakes

Documenting everything to the same degree would be absurd: nobody fills in a ten-heading sheet for a calculation that will be thrown away within the hour. The rule is to keep the documentation **in proportion to the stakes** and to the **lifetime** of the work. Three levels cover almost every case.

| Level | Example | What you write |
|--------------------|--------------------------------|----------------------------------|
| **Throwaway exploration** | looking at a file to get an idea, a quick calculation | one line at the top of the notebook: the question, the source, the date |
| **Recurring report** | the quarterly summary, a monthly dashboard | the sheets of the input files, the log of the steps, a README, a command that redoes everything |
| **Number with consequences** | annual accounts, a loan application, a pricing or staffing decision | all of the above, plus the checked dictionary, the glossary, the fingerprints, the audit log, and a review by another person |

Work changes level without warning: Monday's throwaway exploration becomes Friday's number in the annual accounts. The right reflex is to ask yourself, **from the start**, "could this be useful again, to me or to someone else?" If the answer is yes, move up one level before producing the number, not after.

> 🧭 **In practice.** Document **as you work**, not at the end. A cleaning rule written down when you decide on it takes ten seconds; reconstructing it three weeks later takes an hour and comes out wrong.

> ✅ **Key takeaways.** One **sheet** per dataset (source, extraction date, scope, grain, key, contents, limits, version, owner, rights); one **log** per transformation (rule, reason, row counts before and after, rows affected, fingerprint) **written by the code**; the **conservation equation** (rows read − rows removed = final rows) as the basic check; the **raw files left intact**, a command that **redoes everything**, and identical fingerprints from one run to the next. On the CRM: 7,140 rows read, 817 removed, 6,323 left, including 326 duplicates that only fuzzy matching will find.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 and 4.2, exercises 4.1 to 4.5.


## 4.2 Building a data dictionary

The sheet describes a file; the **data dictionary** describes its **columns**. It is the document that says what `avg_satisfaction` means, what unit `annual_income` is in, which values are allowed in `acquisition_channel`, and what an empty cell stands for. This section shows how to build one without spending days on it (an automatic skeleton, completed by hand), how to **store** it, how to **check that it stays true**, and how to agree, beyond the columns, on the **words** the business uses.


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

```python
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

```yaml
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


## Chapter 4 summary

You can now:

- **explain why we document** (redo, understand, audit, hand over) and **recognize what is missing** when a number cannot be found again: the source, the extraction date, the scope, the tax, the discounts, the definition of the words;
- **fill in a dataset sheet** (source, extraction date, scope, grain, key, contents, known limits, version, owner, rights) and know why the **grain** and the **source** are its two decisive headings;
- **keep the log of a cleaning**: a rule, a reason, row counts before and after, the rows removed and modified, a fingerprint of the result, and **have the code write it**; check the **conservation equation** (rows read − rows removed = final rows);
- **judge a cleaning** by something other than its own log: a log makes it **open to challenge**, a truth (when there is one) **measures** it;
- **organize the documentation**: README, comments that say *why*, dated and versioned file names, raw files never modified, a command that redoes everything, and a reproducibility test based on fingerprints;
- **build a data dictionary**: an automatic skeleton (types, missing values, distinct values, bounds, example) completed by hand (label, unit, allowed values, required, coding of missing values, rule or source, sensitivity), stored next to the file as CSV or YAML;
- **check that a dictionary stays true** with an automatic test that stops the chain, and agree on **a single definition** of the business's words thanks to a glossary;
- (optionally) **draw a lineage** at the level of files and of columns, go upstream and measure the impact downstream, **prove that a file has not changed** with its fingerprint, keep an **audit log**, **version** a delivery with a manifest, and **replay a number from the raw files**.

The chapter put numbers on ideas that often stay abstract. All of them come from calculations really run on the shop's data:

| Question | Measured result |
|------------------------|----------------------------------------|
| One "Q4 revenue for the website", four honest calculations | \$211,434 (with tax), \$176,195 (before tax), \$214,993 (before discounts), \$166,108 (extraction stopped on December 15) |
| Log of the CRM cleaning | 7,140 rows read, 140 test rows and 677 email duplicates removed, **6,323** final rows (conservation equation checked) |
| What this cleaning really achieved (truth) | all 140 test rows were removed; of the 677 duplicates removed, 674 are true and **3** are wrong merges; **326** true duplicates remain; 5,997 distinct customers out of 6,000 |
| Reproducibility | two runs from the raw file: same fingerprints at each step |
| The dictionary of `customer_profiles` against a degraded file | 4 anomalies detected out of 4 (added column, missing column, drifted type, value outside the domain) |
| The CRM's dictionary against the raw CRM | 2,808 cities outside the domain, 2,428 consents outside the domain, 2,161 empty consents although they are required |
| How many "active customers"? | **2,654**, **3,148**, or **3,875** depending on the definition (out of 6,000 signed up) |
| Status of the website's orders, before normalization | `paid`: 3,629; `PAID`: 1,537; `Paid`: 907; `cancelled`: 186: filtering on `paid` would lose 40% of the paid rows |
| Lineage of the Q4 summary | 9 items upstream of the message, 4 sources; modifying `products` affects 4 items |
| Replaying the website's number from the raw files | \$211,433.79 on 4,911 rows, with a check of the fingerprints |

The chapter's common thread fits in one sentence: **a number is a conclusion, its documentation is the proof**. Most disagreements in analysis ("she can't find my number") come from what was not written down: a tax, a filter, a definition, a date. We do not document out of scruple; we document so that the number **outlives** the person who produced it.

> ⚠️ **An honest reminder.** None of the lineage or catalog tools mentioned in 4.3.7 was run here: they are described, not demonstrated. The CRM, the orders, and the profiles are **simulated**; the "truth" that served to judge the CRM cleaning does not exist in a real case, where you have only the log.

Chapter 5 closes the volume with a question that touches all the documentation we have just built: a column marked as **sensitive** in a dictionary changes what you are allowed to **keep, share, and publish**. That is the subject of **data privacy and anonymization**.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.8 (dataset sheet, cleaning log, dictionaries, dictionary test, glossary, lineage, fingerprints, replaying a number) and exercises 4.1 to 4.12.

