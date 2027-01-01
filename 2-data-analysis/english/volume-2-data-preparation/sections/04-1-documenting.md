## 4.1 Documenting datasets and transformations

There are two separate things to document: **what you received** (a dataset, with its history and its defects) and **what you did with it** (a series of transformations, each with a rule and a reason). The first goes into a **sheet**, the second into a **log**. This section shows both, then how to store them so that someone else, or you later on, can replay everything from the raw file.

```python hide
crm = T.load("crm_customers", dtype=str)
```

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

```python hide
F4.waterfall(t)
```
<!--output-->
```text
figure: ch04-crm-log.png
```

![CRM row count after each step: 7,140 rows read, 140 test rows removed, 357 addresses and 5,624 phone numbers normalized, then 677 duplicates removed. The orange bars are the steps that remove rows, the blue bars those that modify without removing.](figures/ch04-crm-log.png)

Two columns deserve a word. **"modified"** counts the rows in which the value of at least one cell changed: 357 addresses were corrected or set to empty (spaces, capitals, invalid address), and 5,624 phone numbers changed format. No row disappeared at these steps: the row count does not move, but the log shows the **extent** of the transformation. **"fingerprint"** is that of the table obtained at the end of the step; two people who apply the same rules to the same file will get the same fingerprints, step by step (provided they keep the rows in the same order and the columns in the same types). If they diverge at step 3, the disagreement is **located** immediately.

The log also lets us question a rule. Keeping only the digits does not bring every phone number to one format: the 1,420 numbers written with the international prefix `+99` keep those two digits in place of the leading 0. Before **comparing** phone numbers, that prefix would have to be dealt with too, and the log would gain a line.

> 💡 **Intuition.** The log is a **bank statement**: every debit is justified, and the closing balance is checked. We do not ask a bank for a balance on trust, and we should not ask anyone to believe an analyst's number without a statement either.

> 📒 **Practice.** Workbook, chapter 4: application 4.2, exercise 4.3.

### 4.1.5 The log against the truth: what it shows, what it does not say

The log records **what we did**. It does not say whether it was **right**. Since the CRM is simulated, we can open the truth file (`truth_crm.csv`) to find out what our four steps really achieved. This is a luxury you never have in real life; it lets us measure the difference between "I applied the rule" and "the rule was right".

```python hide-code
v = T.load("truth_crm")
vv = crm.assign(crm_id=crm["crm_id"].astype(int)).merge(v, on="crm_id")
kept = clean.merge(v, on="crm_id")
removed_email = vv[~vv["crm_id"].isin(clean["crm_id"]) & (vv["defects"] != "test")]
wrong_merges = int((removed_email["is_duplicate"] == 0).sum())
step1 = set(crm["crm_id"].astype(int)) - set(after["crm_id"].astype(int))
tests = set(v.loc[v["defects"] == "test", "crm_id"])
print(f"test rows removed at step 1          : {len(step1 & tests)} out of {len(tests)} (other rows removed: {len(step1 - tests)})")
print(f"rows removed at step 4               : {len(removed_email)}, of which {len(removed_email) - wrong_merges} true duplicates and {wrong_merges} wrong merges")
print(f"final rows                           : {len(kept)} for {kept['customer_id'].nunique()} distinct customers (truth: 6,000)")
print(f"true duplicates that remain          : {int(kept['is_duplicate'].sum())}")
```
<!--output-->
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

```markdown noexec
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

```python noexec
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
