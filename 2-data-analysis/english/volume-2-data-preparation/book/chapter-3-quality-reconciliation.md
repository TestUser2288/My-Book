# Chapter 3: Data Quality and Reconciliation

> "A number that is precise and wrong does more damage than one that is vague and honest."


## Why a chapter on quality?

A data error rarely costs money on the day it happens. It costs money **later**, when someone makes a decision based on a wrong number: ordering too much stock, contacting the same customer twice, believing that a campaign doubled sales when in fact a platform changed its unit. Three ideas guide the chapter.

- **Quality can be measured.** "The data are dirty" is not a diagnosis. "3.2% of emails are missing, 1.4% of those filled in are malformed, and 14.3% of the rows (test rows aside) are copies of another row" is one, and you can track it over time and compare it with a threshold.
- **Quality depends on the use.** A customer file can be excellent for computing revenue by city and useless for sending emails. We do not say "clean" or "dirty": we say "good enough for *what*".
- **A number is only worth its cross-check.** One source alone proves nothing; two sources that agree, or whose disagreement you can **explain** to the dollar, are worth a lot. That is reconciliation.

> 💡 **Intuition.** The accountant and the pilot share the same reflex: they **cross-check**. The accountant compares the bank statement with the ledger; the pilot checks the altimeter against the variometer and the chart. Neither trusts a single instrument, and neither accepts a gap they cannot explain.

## The path of this chapter

The core path follows an analyst who receives unfamiliar files.

- **3.1 Dimensions of quality**: accuracy, completeness, consistency, timeliness (plus validity and uniqueness); for each one, a definition, a numerical indicator, and an example from the shop's files; a quality dashboard by source, with thresholds.
- **3.2 Validation checks**: rules written as small functions that return **the failing rows**; checks on form, range, dependency, uniqueness, totals, and time; a report of the results; the same check in SQL; and the decision to make when a check fails.
- **3.3 Reconciling sources**: comparing two sources in three steps (count, sum, explain); a waterfall that explains **100%** of a gap; three real-life cases (the website against the database, the register against the database, the supplier's catalog against the products).

Two optional sections extend this path: **➕ 3.4 Reconciliation rules, tolerance thresholds, exception reports** (putting reconciliation on a production footing) and **➕ 3.5 Validation frameworks: pandera and Great Expectations** (letting a library run the checks).

## The chapter's data

> 📦 **Five messy sources, one reference database.** The shop's files were **manufactured** from a clean database, with known defects; the "truth" is kept apart, which lets us **judge** a check or a match. The `truth_*` files are never inputs to a treatment: we open them only to judge a result, to find out whether we were right.
> - **`crm_customers.csv`**: the CRM, 7,140 rows for 6,000 customers (duplicate customers, test rows, mixed formats);
> - **`site_orders.csv`** and **`site_lines.csv`**: the web platform's export for the Website channel in 2025, 6,259 header rows;
> - **`register/register_2025-01.csv` … `register_2025-12.csv`**: 12 files from the shop's cash register, 12,678 lines in all, whose format changed twice during the year;
> - **`supplier_catalog.csv`**: a supplier's catalog, 118 rows, with its own codes and its own descriptions;
> - **`entered_amounts.csv`**: 6,000 order lines typed in by hand, with a few data entry errors;
> - the **reference database** (`orders.csv`, `order_lines.csv`, `products.csv`), clean: this is what we reconcile against.

All these files are **simulated**. The register, the CRM, and the website's export were set up with **European settings**: dates put the day first (`03/04/2025` is April 3), and some amounts have a decimal comma. We set the date of the report at January 5, 2026: that is the "now" of this chapter, useful for measuring how fresh the data are. The code in this chapter really is run when the book is built, and the numbers quoted come from those runs.

> 🧭 **In practice: three questions before you touch a file.** (1) *Where does it come from, and who produces it?* (2) *What does one row represent?* (the grain, see Volume I, section 5.1.4) (3) *On what date was it extracted, and does it cover the period I think it does?* These three questions prevent half the mistakes in this chapter.

The guided applications and the exercises of this chapter are in the workbook: you will measure the quality of the CRM, write your own checks, and reconcile the shop's files step by step.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 and exercises 3.1 to 3.12 (each one refers to the section of the book that it puts into practice).


## 3.1 Dimensions of quality: accuracy, completeness, consistency, timeliness

Saying that data are "of good quality" means nothing until you have said **in what respect**. An address can be filled in but wrong, correct but out of date, right but written in three ways. Quality practitioners have therefore split the notion into **dimensions**, each with its own question and its own indicator. This section presents the six you will meet most often (the four in the title, plus validity and uniqueness), measures them on the shop's files, then brings them together in a dashboard.

### 3.1.1 Data are of quality "for a use"

The most useful definition is the one found in quality standards: data are of good quality when they are **fit for the use you want to make of them**. They are neither clean nor dirty in themselves. Take the shop's CRM and two uses:

- **sending a newsletter**: you need a well-formed email address, a consent, and a single row per person;
- **splitting customers by age band**: you need a birth date that is readable and plausible; the email does not matter at all.

The same file can be excellent for the second use and poor for the first. That is why every measure of quality starts with the question: *quality for what?* We will come back to these two uses, with numbers, in 3.1.7.

> 💡 **Intuition.** Data quality is like the quality of clothing: a coat that is perfect for winter is useless at the beach. We judge **fitness**, not perfection.

Here are the six dimensions, with the question each one asks.

| Dimension | Question | Example in the shop |
|---|---|---|
| **Completeness** | Are the expected values there? | is the customer's email filled in? |
| **Validity** | Do the values respect the required form and the permitted values? | does the email look like an email? |
| **Uniqueness** | Is each real thing represented only once? | does the customer appear twice? |
| **Consistency** | Do the data avoid contradicting each other, between columns and between sources? | does the register's total equal the sum of its lines? |
| **Accuracy** | Are the values close to reality? | is the order amount the right one? |
| **Timeliness** | Are the data recent enough for the use? | does the export contain yesterday's sales? |

### 3.1.2 Completeness: what is missing

**Completeness** is the share of the expected values that are actually present. It is measured at three levels: the **cell** (what share of a column's cells is filled in?), the **row** (what share of the rows has all its required fields?), and the **table** (do we have all the rows we expect, for example every day of the year?).

A first look at the CRM, column by column, takes one line:

```python
completeness = (crm.notna().mean() * 100).round(1)
print(completeness.sort_values().head(4).to_string())
```
<!--output-->
```text
marketing_consent     69.7
postal_code           94.1
email                 96.8
first_name           100.0
```


Three columns have missing values: consent is absent from 30.3% of the rows, the postal code from 5.9%, and the email from 3.2%. But pay attention to what the absence **means**. An empty cell can mean "not asked", "refused", "forgotten", or "does not exist". For a consent, absence does **not** mean "yes": it means "we do not know", and the cautious rule is not to write to the person. At the level of the row, only 63.8% of the rows (4,557) have an email, a postal code, and a consent all at once.

> ⚠️ **Pitfall: absence in disguise.** A "missing" value is not always empty. In another of the shop's files (the stock spreadsheet), absence is written "ND" or "—", and a product out of stock is noted "out" instead of 0; in a form, you will find "0000000000" or "unknown". These values count as **present** for a naive indicator, although they are not usable as they stand. Before measuring completeness, list the placeholder values of each column (chapter 1 of this volume deals with cleaning them).

Missing values are not all alike for the analysis: everything depends on **why** they are missing (at random, according to another variable, or because of the value itself); section 1.1 of this volume sets out the types. Here we only measure their **extent**.

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercise 3.1.

### 3.1.3 Validity and uniqueness: form and copies

**Validity** asks whether a value respects the rules of form: an email contains an `@`, a postal code has five digits, a consent is "yes" or "no". You can check it knowing nothing but the rule, often with a **regular expression** (a text pattern). Here is the test for an email, written to accept all ordinary forms and to refuse doubled `@` signs and consecutive dots:

```python
RE_EMAIL = r"[^@\s.]+(\.[^@\s.]+)*@[^@\s.]+(\.[^@\s.]+)+"
filled = crm["email"].notna()
malformed = filled & ~crm["email"].str.fullmatch(RE_EMAIL, na=False)
print("malformed emails:", int(malformed.sum()), "out of", int(filled.sum()))
```
<!--output-->
```text
malformed emails: 95 out of 6909
```


95 addresses, or 1.4% of the emails filled in, are malformed. Likewise, 199 postal codes have only four digits: the leading zero was lost when the postal code was read as a number (we saw this in Volume I, section 5.1.3: an identifier is read as text). The "city" field takes 119 different spellings for 20 cities, and the "consent" field 7. These differences in form are not errors of substance, but they **prevent counting**: you cannot group "City A" and "CITY A" without normalizing them.

**Validity** has two limits. First, it says nothing about **meaning**: `0000000000` is a perfectly valid phone number in form, and it belongs to a test row. Second, a value can respect the form and be wrong (a birth date of `03/04/1980` is valid, whether it stands for April 3 or March 4). Accuracy, which answers this second question, requires a reference (3.1.5).

**Uniqueness** requires that one real thing not be represented several times. For a key such as the order number, the test is simple: no duplicates. For a person, there is no reliable key, and we fall back on a clue, for example the normalized email:

```python
key = crm["email"].str.strip().str.lower()
duplicate = key.notna() & key.ne("test@example.com") & key.duplicated(keep="first")
print("redundant rows by email:", int(duplicate.sum()), "out of", len(crm))
```
<!--output-->
```text
redundant rows by email: 677 out of 7140
```


The test finds 677 redundant rows, or 9.7% of the file without its 140 test rows. A word of caution: this number is a **measurement**, not the truth. We will see in 3.1.8 how many duplicates it lets through.

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.2 and 3.3.

### 3.1.4 Consistency: no contradictions

**Consistency** requires that the data not contradict each other. We look at it on three levels.

- **Between the columns of one row.** A customer cannot have signed up before being born, or at the age of six; a postal code belongs to a city; the amount cannot exceed the quantity multiplied by the price.
- **Between the rows of one table.** Two rows that describe the same customer must not give that customer two birth dates.
- **Between sources.** The total that the register prints at the bottom of its file must equal the sum of its lines; the website's export must match, order by order, what the database records. This last kind of consistency is the business of **reconciliation** (3.3).

Here is a check between columns: the age at signup. The signup date is always written day first; the birth date comes in several formats, which the function `parse_birth` (in `build/tools_ch03.py`) reads, also day first.

```python
birth = T.parse_birth(crm["birth_date"])
signup = pd.to_datetime(crm["signup_date"], format="%d/%m/%Y")
signup_age = (signup - birth).dt.days / 365.25
print("signed up before age 16:", int((signup_age < 16).sum()), "| unreadable birth dates:", int(birth.isna().sum()))
```
<!--output-->
```text
signed up before age 16: 277 | unreadable birth dates: 666
```


Two observations. First, 666 birth dates (9.3%) cannot be read at all: 44 do not exist on the calendar (February 31, month 13, and so on), and the other 622 were typed the American way (`month/day/year`) with a day above 12, which our day-first reading takes for a month. Second, and more worrying, there are 1,051 of these American-style entries in all, and the remaining 429 give a **perfectly readable** date: it is right in the 31 cases where the day and the month are the same number, and **wrong** in the other 398 (March 4 has become April 3). The consistency check sees almost none of them. A check catches only what it knows how to see. The age check also flags 277 customers who "signed up before age 16": without investigating, we do not know whether the birth date or the signup date is wrong, and so we **flag** the row instead of correcting it.

> ⚠️ **Pitfall: read without guessing.** When the format of a date is ambiguous, do not choose silently: count the ambiguous rows, flag them, and ask the source which format it uses. Converting 1,051 dates by guesswork gives you a file that looks clean and lies.

### 3.1.5 Accuracy: close to reality

**Accuracy** asks whether the value is close to the reality it describes. It is the most important dimension and the hardest to measure, because in general we do not know what the reality is: we need a **reference**, that is, another source judged more reliable (the database, a statement, a physical inventory, or the built-in truth in the case of our simulated data).

For the shop, the reference database lets us measure the accuracy of the website's export: order by order, is the total read in the export equal to the one in the database?

```python
t_site = site["total"].map(T.site_amount_to_number)
db_total = lines.groupby("order_id")["amount"].sum()
site_in_db = site["order_ref"].str.extract(r"WEB-(\d{6})")[0].astype(float).map(db_total)
exact = (t_site - site_in_db).abs().dropna() <= 0.01
print("orders whose total, as read, is exact:", round(100 * exact.mean(), 1), "%")
```
<!--output-->
```text
orders whose total, as read, is exact: 59.8 %
```


Only 59.8% of the orders are exact. Split the export into two periods and the answer becomes crystal clear: 100.0% accurate **before** September 15, 0.0% **from that day on**. This is not a gradual breakdown: it is a single event (the platform changed the unit of its amounts, which became cents), which 3.2.5 and 3.3.3 will detect and explain.

Accuracy can also be approached without an external reference, through **plausibility bounds**. For the 6,000 order lines typed in by hand, an amount must be strictly positive and must not exceed the quantity multiplied by the price: 98.6% of the lines respect this rule, and the other 85 are the data entry errors injected into the file (shifted decimal point, flipped sign, zero, value 9999). This **plausibility** rule does not prove that a value is accurate, but it does prove the **inaccuracy** of those that break it.

### 3.1.6 Timeliness: how recent is it?

**Timeliness** (also called freshness) measures the gap between the state of the world and the state of the data. You read it in two places: the **date of the last record** (is it recent?) and the **refresh rate** (is the source updated often enough for the use?). A daily dashboard fed by a monthly export is never up to date, however good each row may be.

```python
last = {"CRM (last signup)": signup.max(), "Website (last order)": pd.to_datetime(site["created_at"].str.replace("Z", ""), format="ISO8601").max(),
        "Register (last sale)": register["date"].max()}
for name, d in last.items():
    print(f"{name:22s} {d:%Y-%m-%d}   delay: {(REF - d.normalize()).days} days")
```
<!--output-->
```text
CRM (last signup)      2025-12-30   delay: 6 days
Website (last order)   2025-12-31   delay: 5 days
Register (last sale)   2025-12-31   delay: 5 days
```

The report is dated January 5, 2026, and the three sources stop on December 30 or 31: the delay is five to six days, which is **normal** for an annual review and **too long** for weekly monitoring. Here again, fitness for use decides.

Timeliness has another, more insidious side: the **stability of the definition over time**. Data can be up to date and change meaning along the way, like the website's amount, which switched to cents on September 15. A long series is consistent only if each column means the same thing from beginning to end; this is what the checks over time of 3.2.5 verify.

### 3.1.7 A quality dashboard

To steer the work, we gather these measures into a **dashboard**: one row per source, one column per dimension, one color per level. Each box is the average of a few simple **indicators** (percentages of compliant rows). The function `quality_indicators` (in `build/tools_ch03.py`) computes twenty-six indicators on our three sources; here is how we put them together:

```python
ind = T.quality_indicators(crm, site, site_l, register, files, orders, lines, products, REF)
sc = ind[ind["dimension"] != "Timeliness"].groupby(["source", "dimension"])["value"].mean().round(1)
print(sc.loc["CRM"].to_string())
```
<!--output-->
```text
dimension
Completeness    86.9
Consistency     95.2
Uniqueness      90.3
Validity        95.0
```

```text
dimension  Completeness  Validity  Uniqueness  Consistency  Accuracy
source                                                              
CRM                86.9      95.0        90.3         95.2       n/a
Register           96.9       n/a        98.8         25.0      99.5
Website           100.0      79.9        98.1         59.8      59.8
```


The first line of code computes the indicators, and the second averages those that are percentages (timeliness is a delay in days, read separately); the table that follows gives the score of each dimension for each source.

![Quality dashboard of the shop's three sources: score by dimension (percentage of compliance, delay in days for timeliness), colored according to example thresholds (green from 98%, orange from 90% to 98%, red below; for timeliness, green up to 7 days). "n/a": dimension not measured with the data we have.](figures/ch03-dashboard.png)

The thresholds (98% and 90%) are **example conventions**: they must be set with the people who use the data, for each use. Timeliness aside, the dashboard has 5 red boxes, 4 orange, and 4 green. Three readings:

- the **CRM** is orange on uniqueness (90.3%), validity (95.0%), and consistency (95.2%), and its average completeness (86.9%, in red) is dragged down by the consent column;
- the **website** has an accuracy of 59.8%: this is the change of unit on September 15;
- the **register** is accurate line by line (99.5% of its lines are found in the database) but not very **consistent** (25.0% on average): its files do not all have the same format, and not one of its control totals is met.

Back to the use. Is the CRM usable **for sending the newsletter**? We need a well-formed email, a "yes" consent, and a row that is neither a test nor a copy of another: that leaves only 58.1% of the rows (4,149). Is it usable **for splitting customers by age**? We need a plausible birth date: 88.4% of the rows (6,310) qualify. The same file, two verdicts: that is what "quality for a use" means.

> ✅ **Key takeaways.** A quality dashboard is read **by source, by dimension, and by use**. It is there to decide *what to fix first*, not to hand out grades.

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.4 and 3.5.

### 3.1.8 Four pitfalls of quality indicators

An indicator is an **instrument**, with its limits. Here are four common mistakes.

**First pitfall: the indicator is not the thing.** The uniqueness test by email found 677 redundant rows (9.7%). The built-in truth, which we can open for once, contains 1,000 (14.3%): the test lets almost a third of them through, because copies do not always share the email (it is missing or damaged, for example with a doubled `@` or a doubled dot). A duplicate indicator measures only **the duplicates it knows how to recognize**.


**Second pitfall: an overzealous indicator is wrong too.** On the register, looking for **identical** lines flags 154 of them, or 1.2% of the lines, whereas double scanning explains only 67 (0.5%): the others are legitimate purchases of the same item on two lines of the same ticket. A rule must be judged on its **false positives** as much as on what it misses.

**Third pitfall: one hundred percent proves nothing.** A "phone" column filled 100% with `0000000000` is complete and valid. An average of scores can also hide a disaster: a dashboard with an average compliance of 97% can contain a vital column at 60%. Look at the **indicators**, not only at their average.

**Fourth pitfall: measuring what is easy.** We readily measure completeness and validity, which need no reference, and neglect accuracy, which does need one. Yet the most expensive errors are often errors of accuracy (a unit that changes, a shifted amount) that neither completeness nor validity can see.

> ✅ **Key takeaways from section 3.1.**
> - Data are of quality **for a use**; we measure **dimensions**: completeness, validity, uniqueness, consistency, accuracy, timeliness.
> - Each dimension is expressed as one or more **percentages of compliant rows** (or a delay in days); a dashboard brings them together by source.
> - Accuracy requires a **reference**; without one, we measure only plausibility.
> - An indicator is an instrument: it misses some cases (unrecognized duplicates) and invents others (false positives).

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.1 to 3.5.


## 3.2 Validation checks

The previous section **measured** quality. This one **enforces** it: a validation check is a rule that every row (or every file) must respect, verified automatically, with a result that says **how many rows fail, which ones, and what we do about them**. It is the basic tool of any reliable processing chain: without checks, a defect comes to light only on the day someone is surprised by it.

### 3.2.1 A check is a rule that returns its failures

A good check has four qualities.

- **It is explicit**: it has a readable name ("malformed email"), not a number.
- **It returns the failing rows**, not just a "yes" or a "no". Knowing that there are 95 malformed emails is useful; having the list of the 95 rows is what lets you act.
- **It has a severity**: an error that blocks (a total that does not add up) is not a warning (a city written in capitals).
- **It can be rerun**: you launch it again on each new delivery of data, without changing anything.

In pandas, the simplest form of a check is a function that receives a column and returns a **Boolean mask** of the failing rows: `True` wherever the rule is broken. You can then count (`mask.sum()`), look (`df[mask]`), and, later, correct or exclude.

> 💡 **Intuition.** A check is a **smoke detector**: it does not fight the fire, it reports it early, in the exact place. The decision (put it out, evacuate, ignore it) comes afterward (3.2.8).

### 3.2.2 Checks on form: type, format, list of values

The most common checks look at the **form** of a value. Three families cover almost every need.

- **Type**: is the value a number, a date, a text? We test it by trying to convert: `to_numeric` from pandas, with `errors="coerce"`, returns a missing value wherever the conversion fails, and we count those missing values (apart from the cells that were already empty).
- **Format**: does the value match a pattern? We use a **regular expression** (a small pattern language: `\d{5}` means "five digits", `[^@\s]+` "one or more characters that are neither `@` nor a space").
- **List of values**: does the value belong to an allowed set (`yes`, `no`)?

We write the mechanics of the format once, and reuse them for every column:

```python
def format_failures(series, pattern):
    """filled-in rows whose value does not match the pattern (regular expression)"""
    return series.notna() & ~series.str.fullmatch(pattern, na=False)

def list_failures(series, allowed):
    """filled-in rows whose value is not in the list"""
    return series.notna() & ~series.isin(allowed)
```

Both functions deliberately ignore **missing** values: absence is a matter of completeness (3.1.2), not of format. Mixing the two would produce an unreadable report, where every empty cell would count as a "format error".

Let us apply them to the CRM, together with the reading functions for cities and birth dates:

```python
crm_rules = {
    "malformed email": format_failures(crm["email"], T.RE_EMAIL),
    "postal code ≠ 5 digits": format_failures(crm["postal_code"], T.RE_POSTAL),
    "consent outside {yes, no}": list_failures(crm["marketing_consent"], ["yes", "no"]),
    "city not recognized": T.canonical_city(crm["city"]).isna(),
    "unreadable birth date": birth.isna(),
    "test row": crm["email"].eq("test@example.com"),
}
print(T.summarize_checks(crm_rules, len(crm)).to_string(index=False))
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


Here the rates are computed over **all** the rows (95 emails out of 7,140 make 1.3%), whereas 3.1.3 divided by the values filled in (1.4%): always say which denominator you use. The consent check is the noisiest: 2,428 rows fail, because "Yes", "YES", "Y", "1", and "TRUE" are not "yes" in the strict sense. This is an excellent example of a **rule that is too strict**: the check is right (the form is not standardized), but the proper response is to **normalize** (all five spellings mean "yes"), not to reject. Conversely, the 95 malformed emails and the 199 four-digit postal codes call for a correction or an investigation.

> 📒 **Practice.** Workbook, chapter 3: application 3.2, exercise 3.6.

### 3.2.3 Checks on range and on dependency between columns

A **range check** verifies that a value stays within bounds (a positive amount, an age between 16 and 100). A fixed bound is chosen with the people who know the business; a statistical bound is deduced from the data, like the rule of 1.5 interquartile ranges (see Volume I, section 1.1.3).

A **dependency check** compares several columns of the same row: the amount of an order line cannot exceed the quantity multiplied by the price, and cannot be negative or zero. This second type of rule uses information that the first ignores. Let us compare them on the 6,000 order lines typed in by hand, 85 of which contain a known data entry error (the last line of the calculation uses the truth, only to judge):

```python
q1, q3 = entered["amount"].quantile([0.25, 0.75])
range_rule = entered["amount"] > q3 + 1.5 * (q3 - q1)                         # statistical rule, a single column
cross_rule = (entered["amount"] <= 0) | (entered["amount"] > entered["quantity"] * entered["unit_price"] + 0.01)
true = entered["anomaly"].notna()                                             # the truth (for evaluation only)
for name, r in {"range (1.5 interquartile ranges)": range_rule, "dependency (0 < amount ≤ qty × price)": cross_rule}.items():
    print(f"{name:38s} flagged {int(r.sum()):4d} | true {int((r & true).sum()):3d} | false alarms {int((r & ~true).sum()):3d}")
```
<!--output-->
```text
range (1.5 interquartile ranges)       flagged  403 | true  52 | false alarms 351
dependency (0 < amount ≤ qty × price)  flagged   85 | true  85 | false alarms   0
```


The range rule, which looks only at the amount, flags 403 lines above \$109.32 but only 52 of them are true errors; the other 351 are large, perfectly legitimate purchases. The dependency rule flags 85 lines, **all** of them true errors, with 0 false alarms. It even catches the **negative** and **zero** amounts, which the statistical rule, used here only on the high side, does not see. Do not expect such a perfect score in real life: an amount typed too low would still be positive and below quantity × price, and would slip through.

> 💡 **Intuition.** A value is not an outlier on its own: it is one **in relation to something else**. An amount of \$400 is ordinary for ten chairs and absurd for one \$2 pen. The most precise checks compare **columns with each other** (amount and price, order date and delivery date, city and postal code).

### 3.2.4 Checks on uniqueness and counts: control totals

Three very profitable checks have nothing sophisticated about them.

- **The uniqueness of a key**: an order number must appear only once (`series.duplicated()`). On the website's export, the test finds 121 repeated numbers.
- **Control totals**: when a source gives a total, we **recompute** it from the detail. The register prints one at the bottom of each file; comparing it with the sum of the lines is an end-to-end check.
- **Counts between tables**: every header must have its lines, and every line its header.

```python
read = register.groupby("file")["amount"].sum().round(2)
printed = files.set_index("file")["printed_total"]
ctrl = pd.DataFrame({"read": read, "printed": printed, "gap": (read - printed).round(2)})
ctrl["gap_pct"] = (100 * ctrl["gap"] / ctrl["printed"]).round(2)
print(ctrl.head(6).to_string())
```
<!--output-->
```text
                          read   printed      gap  gap_pct
file                                                      
register_2025-01.csv  37826.31  38882.41 -1056.10    -2.72
register_2025-02.csv  32273.46  33079.41  -805.95    -2.44
register_2025-03.csv  37863.67  39038.90 -1175.23    -3.01
register_2025-04.csv  45426.14  45832.57  -406.43    -0.89
register_2025-05.csv  43381.31  44905.92 -1524.61    -3.40
register_2025-06.csv  42277.42  43118.16  -840.74    -1.95
```


**Not one** of the twelve files meets its total: the gap ranges from 0.9% to 3.4% in absolute value, and all 12 files exceed the 0.5% tolerance. This is not an error in the total (we will see in 3.3.4 that it is exact), but the sign that the sum of the lines read is **incomplete**: the empty amounts are missing from it. The check does not say *why*; it says *that there is something to explain*, and that is its job.

The count between tables is just as telling:

```python
no_line = ~site["order_ref"].isin(site_l["order_ref"])
print("headers without any line:", int(no_line.sum()), "| lines without a header:", int((~site_l["order_ref"].isin(site["order_ref"])).sum()))
print(site.loc[no_line, "customer_email"].value_counts().to_string())
```
<!--output-->
```text
headers without any line: 60 | lines without a header: 0
customer_email
test@example.com    60
```

The 60 orders without lines all have the same address, `test@example.com`: they are the web team's test orders. A simple referential integrity check ("every order has at least one line") found them without knowing that they existed. Such rows, whose counterpart is missing in the other table, are called **orphans**; they are almost always the symptom of another defect.

### 3.2.5 Checks over time: holes, future dates, and breaks

Series of data have one more dimension, **time**, and three checks go with it.

- **Impossible dates**: in the future (an order dated tomorrow) or before the business started.
- **Holes**: a day or a week without any row although activity is never zero. In the website's export, there are 0 days without an order in 2025; no date is in the future (0).
- **Breaks**: a level, a unit, or a format that changes abruptly. This is the most dangerous one, because each row remains valid.

The break of September 15 is detected by comparing each day with the week before it:

```python
site["date"] = pd.to_datetime(site["created_at"].str.replace("Z", ""), format="ISO8601").dt.normalize()
site["t"] = site["total"].map(T.site_amount_to_number)
daily = site.groupby("date")["t"].median()
daily_ratio = daily / daily.rolling(7).median().shift(1)
first = daily_ratio[daily_ratio > 10]
print("first day whose median amount is more than 10 times that of the week before:", first.index[0].date(), "| ratio:", round(first.iloc[0]))
```
<!--output-->
```text
first day whose median amount is more than 10 times that of the week before: 2025-09-15 | ratio: 147
```


On September 15, 2025, the ratio is 147: the median amount of an order jumps from about \$80 the week before to more than 11,600. No row, taken on its own, is invalid; it is the **series** that breaks. (A change of unit multiplies by 100; the rest comes from the ordinary variation between days, with about seventeen orders a day.)

![Median amount of the website's orders by month, read without precautions (logarithmic scale). It is around \$80 from January to August, then in the thousands from September on: since September 15, the platform has exported its amounts in cents.](figures/ch03-website-break.png)

The monthly median is \$85.7 in August and 8,396 in October, or 98 times more. An analyst who had simply added up the website's amounts would have announced a revenue forty times the real one (3.3.3). The check over time costs five lines and prevents this mistake.

> ⚠️ **Pitfall: a row-by-row check is blind to breaks.** Checks on form, range, and uniqueness judge each row in isolation. To see a break, you must compare **periods**: a level, an average, a distribution of values. The general rule is to check each quantitative column **over time**, before aggregating it.

> 📒 **Practice.** Workbook, chapter 3: applications 3.3 and 3.4, exercises 3.7 and 3.8.

### 3.2.6 A check report

When checks multiply, we put them in a **report**: one row per rule, with the source, the severity, the number of failures, the rate, and an example. Here is the principle, on the CRM checks; the full report brings the three sources together:

```python
report = T.summarize_checks({f"CRM: {k}": v for k, v in crm_rules.items()}, len(crm))
report["severity"] = ["warning", "error", "warning", "warning", "error", "error"]
print(report.sort_values("rate_pct", ascending=False).head(5).to_string(index=False))
```
<!--output-->
```text
                         check  failures  rate_pct severity
CRM: consent outside {yes, no}      2428      34.0  warning
    CRM: unreadable birth date       666       9.3    error
      CRM: city not recognized       634       8.9  warning
   CRM: postal code ≠ 5 digits       199       2.8    error
                 CRM: test row       140       2.0    error
```


The principle comes down to three moves: **gather** the masks, turn them into a table, **sort** by importance. The figure gives the complete view of the three sources: 14 rules, 9 of them classed as "error".

![Check report: share of failing rows for each rule on the three sources, with the number of rows in parentheses. Red: error (to correct or to block); orange: warning.](figures/ch03-check-report.png)

A good report gives, for each rule, **a few examples of failing rows**: that is what makes the report actionable. Here are three malformed emails from the CRM:

```python
print(crm.loc[crm_rules["malformed email"], ["crm_id", "email"]].head(3).to_string(index=False))
```
<!--output-->
```text
crm_id                         email
  6450  vemonea..ostlin@mail.example
  2108 fevinia..valvane@mail.example
  2106   orlonel..kelkan@example.org
```

The doubled dot jumps out (in other rows, it is the `@` that is doubled): the example tells you the cause faster than the counter does.

### 3.2.7 The same checks in SQL

When the data live in a database, the checks are written in SQL, in two ways.

The first is **preventive**: the database **refuses** an invalid row when it is written, thanks to **constraints** declared on the table (`PRIMARY KEY`, `NOT NULL`, `UNIQUE`, `CHECK`). This is the strongest check, since invalid data never get in:


```python
con.execute("""CREATE TABLE clean_customers (crm_id INTEGER PRIMARY KEY, postal_code TEXT CHECK (postal_code IS NULL OR length(postal_code) = 5),
                                              consent TEXT CHECK (consent IN ('yes', 'no')))""")
try:
    con.execute("INSERT INTO clean_customers VALUES (1, '1234', 'yes')")
except sqlite3.IntegrityError as e:
    print("row refused:", e)
```
<!--output-->
```text
row refused: CHECK constraint failed: postal_code IS NULL OR length(postal_code) = 5
```

Notice the `IS NULL OR` for the postal code. It is there for the reader: in SQL, a `CHECK` constraint refuses a row only if its condition is **false**, and a condition on an empty value is neither true nor false. An empty consent would therefore be accepted too; to forbid it, add `NOT NULL`.

The second way is **detective**: we query data that are already there, with check queries that return the failing rows. Here is the format check on the postal code:

```sql
SELECT COUNT(*) AS failures FROM crm WHERE postal_code IS NOT NULL AND length(postal_code) <> 5;
```
<!--output-->
```text
 failures
      199
```

the uniqueness check on the normalized email, by grouping:

```sql
SELECT lower(trim(email)) AS normalized_email, COUNT(*) AS n_rows FROM crm
WHERE email IS NOT NULL AND email <> 'test@example.com'
GROUP BY lower(trim(email)) HAVING COUNT(*) > 1 ORDER BY n_rows DESC LIMIT 3;
```
<!--output-->
```text
              normalized_email  n_rows
   zomonin.valgren@example.org       3
    yulono.wenmer@mail.example       3
tamonia.nevtier21@courier.test       3
```

and the orphan check, with an anti-join (Volume I, section 3.2.3):

```sql
SELECT COUNT(*) AS headers_without_lines FROM site s LEFT JOIN site_lines l ON l.order_ref = s.order_ref WHERE l.order_ref IS NULL;
```
<!--output-->
```text
 headers_without_lines
                    60
```

The first and third queries give the same numbers as pandas (199 and 60); the second lists the addresses that are repeated most. The two approaches complement each other: the constraint guards the door, the check query inspects the house. A well-designed database declares its constraints, but files (CSV, exports, spreadsheets) have **no** constraints at all: that is where checks in code are indispensable.

> 📒 **Practice.** Workbook, chapter 3: application 3.2, exercise 3.9.

### 3.2.8 What to do when a check fails?

A check that fails calls for a **decision**, and the decision depends on the severity. There are four possible responses.

| Response | When | Example in the shop |
|---|---|---|
| **Block** | the error invalidates everything that follows | the register's total does not add up: we do not publish the month's revenue |
| **Quarantine** | the faulty rows are set aside, the rest goes through | the test orders are moved to a separate table |
| **Correct** | the correction is certain and reversible | normalize "Yes", "Y", "1" to "yes" |
| **Warn** | the gap is known and tolerable | a city written in capitals |

Three rules of common sense.

1. **Never correct silently.** Every automatic correction must be counted, logged, and reproducible: "2,428 consents normalized to "yes", 140 "no" kept". A file corrected without a trace is a file whose contents nobody knows any longer.
2. **Keep the original.** We do not modify the source: we produce a cleaned version alongside it, and we keep the raw one, which is the only evidence in case of a dispute.
3. **Decide on the severity before launching the checks**, not after seeing the results. A severity set after the fact always ends up playing down whatever is inconvenient.

> ✅ **Key takeaways from section 3.2.**
> - A check is a named rule that **returns the failing rows**, with a severity, and that can be rerun on each delivery.
> - Checks **between columns** are more precise than range checks on one column; **control totals** and **counts between tables** catch defects that no row check can see.
> - A row-by-row check is blind to **breaks over time**: we compare periods.
> - In SQL, we **prevent** (constraints) and we **detect** (check queries); on files, everything has to be written.
> - A check that fails calls for a decision: **block, quarantine, correct, or warn**; never correct silently.

> 📒 **Practice.** Workbook, chapter 3: applications 3.2 to 3.4, exercises 3.6 to 3.9.


## 3.3 Reconciling sources

The checks of the previous section judge **one** source against its own rules. **Reconciliation** compares **two** sources that claim to describe the same reality (the December sales, the list of products) and seeks to **explain every gap**. It is what accountants do when they compare the bank statement with the ledger: you do not stop at "the two totals are close", you stop at "the gap of \$12,051.53 is exactly these 121 orders exported twice".

### 3.3.1 Two sources, one measure

To reconcile, you must first agree on three things.

- **The measure**: which number are we talking about? (revenue from **all orders** or **without cancellations**? **with tax** or before tax? on which date: that of the order or that of the payment?)
- **The scope**: which rows are concerned? (the Website channel only? the year 2025? the test orders?)
- **The reference source**: if the two say different things, which one do we believe first? We choose the one **closest to the event** (the register records the sale at the moment it takes place) or the one that is **checked the most** (the database feeds the accounts). This choice is a convention, and it must be written down.

We will reconcile three pairs of the shop's sources, in increasing order of difficulty.

| Pair | Measure | Matching key | Difficulty |
|---|---|---|---|
| **Website against database** | revenue of the Website channel in 2025 | order number | the export is messy (unit, duplicates, tests) |
| **Register against database** | revenue of the Shop channel in 2025 | ticket + item + quantity + price | twelve files, three formats, empty amounts |
| **Catalog against products** | list of products and their cost | **none**: a foreign code, a rewritten description | the key has to be built |

### 3.3.2 The method in three steps

A serious reconciliation always follows the same order, from the coarsest to the finest.

1. **Count.** Do the two sources have the same number of rows (of orders, customers, products)? A gap in the counts already tells you whether rows are being lost, duplicated, or invented.
2. **Sum.** Do the two sources have the same total? We compare the totals of the agreed measure, and we note the gap (absolute and relative).
3. **Explain.** We break the gap down into **causes** with numbers, until the sum of the causes equals the gap. Only this step turns "it is more or less right" into "it is right, and here is why".

> 💡 **Intuition.** It is a treasure hunt: the first step says *whether there is* a problem, the second *how big* it is, the third *where it is hiding*. You are done only when the remaining gap is zero (or below a tolerance decided in advance, see 3.4).

The waterfall chart is the tool that makes the third step readable: one bar for the starting total, one bar per cause (upward or downward), and one bar for the final total, which must land exactly on the reference.

### 3.3.3 The website against the database: off by a factor of forty

Let us start with the first two steps on the website's export, for the Website channel in 2025. We count the rows, then we add up the amounts **without precautions** (the text becomes a number, and that is all):

```python
t_export = site["total"].map(T.site_amount_to_number)
db_site = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")]
db_revenue = db_site["order_id"].map(lines.groupby("order_id")["amount"].sum()).sum()
print("count:", len(site), "export rows against", len(db_site), "orders in the database")
print("sum  :", f"${t_export.sum():,.2f} against ${db_revenue:,.2f}")
```
<!--output-->
```text
count: 6259 export rows against 6078 orders in the database
sum  : $25,012,599.35 against $617,715.45
```


The export has 181 more rows than the database (6,259 against 6,078), and its total is **40.5 times** that of the database. This gap is no rounding error: several causes are hiding in it, which section 3.2 taught us to recognize. Let us take them in order, starting with the heaviest.

**First cause: the unit.** From September 15 on, the date changes format (it ends with `Z`) and, at the same time, the amounts are expressed in **cents**. We can see it by comparing the average amounts before and after:

```python
after = site["created_at"].str.endswith("Z")                       # date format of the new platform
print(t_export.groupby(after).mean().round(1).to_string())
```
<!--output-->
```text
created_at
False     102.5
True     9781.2
```


The average amount is \$102.5 before (the `False` row) and 9,781.2 after (the `True` row): about a hundred times more, for orders that have not changed. We divide by one hundred the amounts of the 2,518 rows in the new format (the result is called `t_usd` below). Note that we **infer** the change of unit from what we observe; we have not read it anywhere: it will have to be **confirmed** by the website team.

**Second and third causes: the tests and the copies.** The test orders are recognized by their address, the copies by their repeated number (the platform exported some orders again). We set them aside and build the waterfall:

```python
test = site["customer_email"].eq("test@example.com")
copy = site["order_ref"].duplicated(keep="first") & ~test
steps = [("Raw sum of the export", t_export.sum()), ("amounts in cents (÷ 100)", t_usd.sum() - t_export.sum()),
         ("test orders", -t_usd[test].sum()), ("export duplicates", -t_usd[copy].sum())]
tab = pd.DataFrame(steps, columns=["step", "amount"]); tab["running_total"] = tab["amount"].cumsum()
print(tab.round(2).to_string(index=False))
print("database:", round(db_revenue, 2), "| remaining gap:", abs(round(tab["running_total"].iloc[-1] - db_revenue, 2)))
```
<!--output-->
```text
                    step       amount  running_total
   Raw sum of the export  25012599.35    25012599.35
amounts in cents (÷ 100) -24382796.13      629803.22
             test orders       -36.24      629766.98
       export duplicates    -12051.53      617715.45
database: 617715.45 | remaining gap: 0.0
```


![Reconciliation waterfall of the Website channel: from the raw sum of the export (25 million dollars) to the revenue in the database (618,000 dollars). On the left, the overview; on the right, a zoom on the two small causes (truncated axis: the first and last bars are cut off).](figures/ch03-website-waterfall.png)

The waterfall is exact: **the remaining gap is \$0.0**. The change of unit alone explains \$24,382,796, the 121 export duplicates \$12,051.53, and the 60 test orders \$36.24. What is left, 6,078 orders for \$617,715.45, **equals** the database, cent for cent. Note two details. The test orders weigh almost nothing in dollars (each is entered as `1,00`, which our division by one hundred turns into one cent for the 24 dated after the change), but they are not harmless in a **count** (60 orders that do not exist). And if we had corrected only the unit, we would have kept \$12,000 of duplicates.

> ⚠️ **Pitfall: correcting in the wrong order.** If you remove the duplicates **before** converting the unit, you remove amounts whose size depends on the date: the gap computed for each step changes, even if the final total is still right. Decide on an order and stick to it: here, first the **formats** (unit), then the **stray rows** (tests, duplicates).

There remain three points that are not gaps but matters of **definition**.

**Cancellations.** The export contains canceled orders. The database contains them too (it carries no status): they are therefore **in both totals**, and create no gap. But they matter for the revenue actually **collected**:

```python
canceled = clean["status"].str.lower().eq("cancelled")
print("canceled orders:", int(canceled.sum()), "| amount:", f"${clean.loc[canceled, 'usd'].sum():,.2f}")
```
<!--output-->
```text
canceled orders: 181 | amount: $17,551.32
```


181 orders are canceled, for \$17,551.32 (2.8% of revenue). This amount explains **no gap between the sources**, but it does explain the gap between two **definitions** of revenue: \$617,715.45 for all orders, \$600,164.13 without cancellations. When management says "the website gives me one number and accounting another", the first thing to ask is: *with or without cancellations?* (Beware of a coincidence: the export also had 181 rows too many, but those are 60 tests and 121 duplicates, not the canceled orders. Two equal counts do not prove that we are talking about the same rows.)

**Rounding.** Is an order's header total the sum of its lines? Each line is rounded to the cent, and the total adds up these rounded amounts; if we recompute the lines without rounding, small gaps appear.

```python
line_sum = site_l.assign(m=site_l["qty"] * site_l["unit_price"] * (1 - site_l["discount_pct"] / 100)).groupby("order_ref")["m"].sum()
diff = clean["usd"].values - clean["order_ref"].map(line_sum).values
print("sum of the gaps:", f"${diff.sum():.3f}", "| largest gap:", f"${np.abs(diff).max():.3f}", "| orders off by more than half a cent:", int((np.abs(diff) > 0.005).sum()))
```
<!--output-->
```text
sum of the gaps: $0.078 | largest gap: $0.016 | orders off by more than half a cent: 172
```


The rounding gaps are quite real (172 orders), but their sum is \$0.078 over more than six thousand orders: they cancel each other out. We do not **explain** them one by one; we set a **tolerance** (for example, one cent per line) and check that they stay below it (3.4.2).

**The time zone.** The new format ends with `Z`, which means "UTC time". If the times really had been converted to UTC, some orders would change date: in New York, an order placed at 11:30 p.m. would be dated the next day; in Paris, one placed at 12:30 a.m. would be dated the day before. The website's **daily** totals would no longer match those of the database. Let us check, order by order, what the database says:

```python
cl = clean.assign(order_id=clean["order_ref"].str.extract(r"WEB-(\d{6})")[0].astype(int)).merge(orders[["order_id", "order_date", "order_time"]], on="order_id")
same_day = (pd.to_datetime(cl["created_at"].str.replace("Z", ""), format="ISO8601").dt.strftime("%Y-%m-%d") == cl["order_date"])
same_time = (cl["created_at"].str[11:16] == cl["order_time"])
print("same day as the database:", round(100 * same_day.mean(), 1), "% | same time as the database:", round(100 * same_time.mean(), 1), "%")
```
<!--output-->
```text
same day as the database: 100.0 % | same time as the database: 100.0 %
```


The dates and times are **identical** to those in the database, including after September 15. Either the `Z` is a misleading label (the time written is the local time), or the database is in UTC too; in both cases, **the two sources agree on the day of every order**, and the time zone creates no gap in our daily totals. It could still distort an analysis **by hour**, and even by day if both sources were in UTC: the website's orders run from 8:00 a.m. to 9:59 p.m., so a shift of two hours would take none of them past midnight, but the four or five hours of New York would. What matters is to have **checked** it instead of assuming it, and to put the question to the website team.

> 📒 **Practice.** Workbook, chapter 3: application 3.5, exercise 3.11.

### 3.3.4 The register against the database: twelve files, three formats

The shop's cash register sends one file per month. During the year, the software changed format twice. We can see it by grouping the files by their characteristics:

```python
print(files.groupby(["encoding", "separator", "decimal", "columns"]).agg(files=("file", "count"), first=("file", "min"), last=("file", "max")).to_string())
```
<!--output-->
```text
                                     files                 first                  last
encoding  separator decimal columns                                                   
cp1252    ;         ,       8            6  register_2025-01.csv  register_2025-06.csv
utf-8-sig ,         .       9            3  register_2025-10.csv  register_2025-12.csv
          ;         ,       8            3  register_2025-07.csv  register_2025-09.csv
```

Three formats: from January to June, a `cp1252` file with `;` and a decimal comma; from July to September, the same but in UTF-8 (and the header of the quantity column becomes "Quantity", while the date switches to a two-digit year); from October to December, a comma as the separator, a decimal point, fields in quotation marks, and a **ninth column** (the discount). The function `read_register` in `build/tools_ch03.py` absorbs these differences; writing one is a cleaning task, covered in sections 1.4.6 and 2.2.3, and what interests us here is what it returns: a single table of 12,678 lines.

First and second steps:

```python
db_shop = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id")
db_shop = db_shop[(db_shop["channel"] == "Shop") & (db_shop["order_date"] >= "2025-01-01")]
print("count:", len(register), "lines in the register against", len(db_shop), "in the database")
print("sum  : read", round(register["amount"].sum(), 2), "| printed total", round(files["printed_total"].sum(), 2), "| database", round(db_shop["amount"].sum(), 2))
```
<!--output-->
```text
count: 12678 lines in the register against 12611 in the database
sum  : read 547896.42 | printed total 560973.91 | database 560973.91
```


Two lessons. The register has 67 **more** lines than the database, and the sum of the amounts read is lower by \$13,077.49: two defects that pull in opposite directions (extra lines, missing amounts). And the **total printed** by the register (\$560,973.91) is **equal** to that of the database (\$560,973.91): this total is right, and it is the lines we have read that are at fault.

For the third step, we have to go down to the level of the **line**. The register has no line identifier; we build a key from the ticket number, the item (in lowercase), the quantity, the price, and a **rank** that separates identical lines on the same ticket (the rank is 0 for the first, 1 for the second, and so on). The matching is done with an **outer merge**, which keeps the lines from both sides and indicates where they come from:

```python
r = T.match_register_database(register, orders, lines, products)
print(r["_merge"].value_counts().to_string())
```
<!--output-->
```text
_merge
both          12611
left_only        67
right_only        0
```


12,611 lines are found on both sides, **67** exist only in the register, and **0** only in the database. No line of the database is absent from the register (nothing is lost), but 67 register lines have no counterpart: they are **copies**, that is, lines scanned twice. The rank shows it: the copy takes rank 1 (or 2, if the customer really had bought the item on two lines), and the database has no line of that rank for this ticket.

> 💡 **Intuition.** Without the rank, the merge would have matched both copies to the **same** line of the database, and we would have seen nothing: the duplicates would simply have doubled the rows after the join (the trap of Volume I, section 3.2.6). The key must be **fine enough for each line to have only one possible match**.

We can now explain the gap in the sum. We remove the copies, fill in the empty amounts (a register line without an amount, but which exists in the database), then take the discounts into account:

```python
copies = r[r["_merge"] == "left_only"]
empty = r[(r["_merge"] == "both") & r["amount"].isna()]
qp = empty["qty"] * empty["unit_price"]
steps = [("Sum of the amounts read", register["amount"].sum()), ("scan copies", -copies["amount"].sum()),
         ("empty amounts filled in (qty × price)", qp.sum()), ("discounts on the empty lines", -(qp - empty["amount_db"]).sum())]
tab_r = pd.DataFrame(steps, columns=["step", "amount"]); tab_r["running_total"] = tab_r["amount"].cumsum()
print(tab_r.round(2).to_string(index=False))
```
<!--output-->
```text
                                 step    amount  running_total
              Sum of the amounts read 547896.42      547896.42
                          scan copies  -3126.29      544770.13
empty amounts filled in (qty × price)  16518.59      561288.72
         discounts on the empty lines   -314.81      560973.91
```


![Reconciliation waterfall of the register: from the sum of the amounts read in the twelve files to the total printed by the register, equal to that of the database. Truncated vertical axis.](figures/ch03-register-waterfall.png)

The remaining gap is \$0.0: the explanation is **complete**. The 398 empty amounts found in the database are worth \$16,518.59 at full price; the discounts (which the register prints only from October on) bring them back to their exact value, \$314.81 less. Remember the mechanics: **each step of the waterfall is a number that we have computed, not a remainder that we have "filed away somewhere"**. A gap that can be explained only by a "miscellaneous" item is not explained.

One last check of the reconciliation: are the copies we found really the duplicates of the double scan? The built-in truth gives, for each file, the number of duplicated lines: the twelve counts **coincide** with those of our matching. In a real study, you do not have this truth: you would replace it with a question to the register team ("could you have a double scan?") and with the fact that the printed total is met.

> 📒 **Practice.** Workbook, chapter 3: application 3.6, exercise 3.10.

### 3.3.5 The catalog against the products: building the key

The third case is the most frequent in practice and the most delicate: two lists **without a common key**. The supplier's catalog has its own codes (`F-1497`) and its own descriptions; the shop has its product numbers. Only the **description** brings them together, and it is written differently: capitals, accents removed, word order, abbreviations, stray spaces.

We start with a **normalization** that removes differences of pure form (accents, case, spaces), then we join on the name:

```python
def name_key(s):
    return s.map(lambda x: T.strip_accents(str(x)).lower().strip())
catalog["key"], products["key"] = name_key(catalog["description"]), name_key(products["product_name"])
m = catalog.merge(products[["product_id", "key", "purchase_cost"]], on="key", how="left")
print("rows after joining on the name:", len(m), "for", len(catalog), "catalog rows | without a match:", int(m["product_id"].isna().sum()))
```
<!--output-->
```text
rows after joining on the name: 196 for 118 catalog rows | without a match: 40
```


Two surprises. First, the join produced 196 rows for 118 catalog rows: the shop's products have only 60 distinct names for 120 products (each name is carried by two products, at different prices), so each catalog row that finds its name is doubled: this is **the trap of Volume I** (section 3.2.6). Second, 40 catalog rows have no match at all.

To separate products with the same name, we add a **second key**: the **price**. The catalog's purchase price must be close to the shop's purchase cost, within a few percent; we keep the pairs whose relative gap is at most 3.5% (an example threshold, whose effect application 3.7 of the workbook measures):

```python
m["price_gap"] = (m["purchase_price_before_tax"] / m["purchase_cost"] - 1).abs()
ok = m[m["price_gap"] <= 0.035]
print("codes matched by name + price:", ok["supplier_code"].nunique(), "| codes that still point to two products:", int(ok["supplier_code"].duplicated().sum()))
rest = catalog[~catalog["supplier_code"].isin(ok["supplier_code"])]
print(rest[["supplier_code", "description", "purchase_price_before_tax"]].head(5).to_string(index=False))
```
<!--output-->
```text
codes matched by name + price: 78 | codes that still point to two products: 2
supplier_code       description  purchase_price_before_tax
       F-1707     Diffu. modern                       4.86
       F-1798 New item 6 Glossy                      31.38
       F-1553     Glove. modern                       9.77
       F-1147  compact Étagère                       14.76
       F-1280   compact Garland                      13.98
```


The "name + price" key matches 78 catalog codes, 2 of which still point to **two** products (two products with the same name whose costs are too close to be told apart); these cases are **exceptions**, to be handed to someone, not to be guessed. There remain 40 rows without a match, and the top of the list shows why ("Diffu. modern" is an abbreviation, "compact Étagère" has its words in reverse order).

What does the built-in truth say? Among the codes matched without ambiguity, **76** are exact and 0 wrong: the key is reliable when it decides. Among the 40 remaining rows, 10 are genuinely new products from the supplier (which do not exist in the shop: they **must not** be matched), and 30 are products that we **do have** and that the simple normalization failed to recognize. On the shop's side, 41 products have no matched catalog row: 12 are absent from the supplier's catalog, and the others are hidden among the unrecognized rows. The 30 hard cases are a matter for **fuzzy matching** (section 2.5 of this volume): measures of resemblance between texts rather than strict equality.

> ⚠️ **Pitfall: a manufactured key is not a key.** A manufactured key (normalized name + price) matches things that look alike, not things that are identical. It can be wrong, and the error is silent: if one of two products with the same name and similar costs is missing from our list, the catalog row will be attached to the other without any alert. So we measure **three numbers**: how many certain matches, how many ambiguous, how many unmatched, and we treat each category separately.

> 📒 **Practice.** Workbook, chapter 3: application 3.7.

### 3.3.6 A catalog of the causes of gaps

The three examples showed the most common causes of gaps. Knowing them in advance saves time: go through them **in this order**, from those that weigh on the whole total to those that affect a few rows.

| Cause | Symptom | Where we saw it |
|---|---|---|
| **Unit or scale** | constant ratio (×100, ×1,000) between the two totals | website export, cents from September 15 on |
| **Duplicates** | more rows in one source than in the other | export duplicates of the website; double scan at the register |
| **Stray rows** | rows without a counterpart: tests, orphans | the website's test orders |
| **Missing values** | total lower than the printed total | the register's empty amounts |
| **Scope and definition** | gap equal to a known subset | canceled orders (with or without) |
| **Calendar and time zone** | gaps that move from one day to the next | checked: none here |
| **Rounding** | gaps of a few cents, which cancel out | header total against sum of the lines |
| **Discounts, taxes, fees** | gap proportional to the rows concerned | discounts not printed before October |
| **Badly built key** | false or multiple matches | products with the same name in the catalog |

### 3.3.7 When to stop?

A reconciliation stops when the remaining gap is **explained or tolerable**, and not before. There are three exit criteria.

- **Zero gap**: as for the website and the register, the waterfall lands exactly on the reference. This is the ideal case.
- **Explained but nonzero gap**: a known cause cannot be quantified precisely (the discounts before October, if we had not had the database). We write it down, with a **range**.
- **Tolerable gap**: below a threshold set in advance (3.4.2), and with causes of the same nature as rounding.

There are also reasons **not** to stop: a gap that changes sign from one month to the next, a cause whose weight is growing, a "miscellaneous" item that exceeds the threshold. In all these cases, the reconciliation is not finished.

Always finish with a **reconciliation note** of half a page: the sources and their extraction dates, the measure and the scope, the three steps with their numbers, the waterfall, the decisions made ("the website's amounts are divided by one hundred from September 15 on, to be confirmed"), and the remaining exceptions with a person in charge. It is this note, far more than the code, that allows someone else to **redo and believe** your result (chapter 4 of this volume turns it into a standard document).

> ✅ **Key takeaways from section 3.3.**
> - To reconcile is to compare two sources on **the same measure and the same scope**, and to **explain every gap** by causes with numbers.
> - The method: **count, sum, explain**; the waterfall makes the third step readable, and must land **exactly** on the reference.
> - The common causes: unit, duplicates, stray rows, missing values, definitions, calendar, rounding, discounts, badly built keys.
> - Without a common key, we **build** one (normalization, price, rank) and distinguish certain, ambiguous, and unmatched cases.
> - A reconciliation ends with a **note**: the numbers, the decisions, the exceptions, and the person in charge of each.

> 📒 **Practice.** Workbook, chapter 3: applications 3.5 to 3.7, exercises 3.10 and 3.11.


## 3.4 ➕ Going further: reconciliation rules, tolerance thresholds, exception reports

> 🧭 **Supplementary section.** It does not change the method of 3.3; it puts it on a **production footing**. When a reconciliation is done once, an analysis notebook is enough. When it is repeated every month, you need written rules, thresholds decided in advance, and an exception report that other people can work through without you. The rest of the volume does not depend on it.

### 3.4.1 Writing a reconciliation rule

A reconciliation rule is a **contract** between two sources. It is described in eight fields.

| Field | Question | Example (register against database) |
|---|---|---|
| **Identifier** | what do we call it? | R3 |
| **Measure** | what are we comparing? | revenue with tax, after discounts |
| **Source A, source B** | which one is the reference? | A: register files; B: database (reference) |
| **Scope** | which rows? | Shop channel, year 2025 |
| **Key** | how do we match? | ticket + item + quantity + price + rank |
| **Tolerance** | what gap do we accept? | \$1 on the total, \$0.01 per line |
| **Severity** | what happens if there is a gap? | error: we do not publish the month's revenue |
| **Owner** | who deals with the gap? | register team |

Writing these eight fields before running the rule forces you to settle questions that would otherwise be decided by feel ("the website and the register are close, that will do"). Two rules in the same table do not contradict each other, because each has its own scope and its own reference.

### 3.4.2 Tolerance thresholds

A gap of zero is rare as soon as the sources do not round in the same way; so you must decide **from what gap on you start to worry**. There are three ways to set a threshold.

- **Absolute**: a gap of more than \$1 on the total, of more than one cent on a line. Suited to amounts in dollars and to totals whose order of magnitude is known.
- **Relative**: a gap of more than 0.5% of the reference total. Suited to cases where the order of magnitude varies (a month of December weighs twice as much as a month of February).
- **Combined**: we accept the gap if it is below the **larger** of the two thresholds (one dollar **or** 0.01%), which prevents a relative threshold from becoming ridiculously small for a very small total.

We also distinguish the tolerance **per line** (each amount agrees to the cent) from the tolerance **on the total** (the sum agrees). The two do not say the same thing: a total can agree because errors of opposite signs **cancel each other out**. The golden rule is to check both, and to look also at the sum of the gaps **in absolute value**: if it is much larger than the algebraic sum, errors are canceling out and deserve a look.

```python
def within_tolerance(a, b, abs_tol=0.01, rel_tol=0.0):
    """true if |a − b| does not exceed the larger of the two tolerances"""
    return abs(a - b) <= max(abs_tol, rel_tol * abs(b))

read_t, ref_t = register["amount"].sum(), db_shop["amount"].sum()
print("raw sum:", within_tolerance(read_t, ref_t, abs_tol=1.0), "| within 0.5%:", within_tolerance(read_t, ref_t, abs_tol=1.0, rel_tol=0.005))
```
<!--output-->
```text
raw sum: False | within 0.5%: False
```


The register's raw sum passes **neither** threshold: the gap is 2.33% of the total, more than four times the 0.5% tolerance. Let us return to the website example (3.3.3): the rounding gaps between the header total and the sum of the lines come to \$0.078 as an algebraic sum and \$3.09 in absolute value. This difference between the two sums (the algebraic sum is much smaller than the sum of the absolute values) says that the errors have opposite signs and cancel out, as rounding errors do: this is the behavior of **noise**, not of a bias. If the two sums had been equal, all the gaps would have had the same sign, and we would have had to look for a **systematic** cause (a rounding rule that differs from one source to the other, for example).

> ⚠️ **Pitfall: a tolerance that swallows a bias.** A wide threshold makes reconciliation easy and useless. Set the thresholds **before** seeing the gaps, **justify them** (for example: half a cent of rounding per line, multiplied by the square root of the number of lines), and keep an eye on the **trend**: a gap of 0.3% every month, always in the same direction, is a bias even if it is below the threshold.

### 3.4.3 Applying the rules: before and after cleaning

Let us put the rules to work on the website and the register. Each rule is evaluated **before** and then **after** the corrections of 3.3, which gives a reconciliation dashboard (A is the source, B the reference):

```python
rules = [("R1", "Website revenue (all orders)", t_export.sum(), db_revenue, 1.0, 0.0, clean["usd"].sum()),
         ("R2", "Website orders", len(site), len(db_site), 0, 0.0, len(clean)),
         ("R3", "Register revenue", read_t, ref_t, 1.0, 0.0, tab_r["running_total"].iloc[-1]),
         ("R4", "Register lines", len(register), len(db_shop), 0, 0.0, int((r["_merge"] == "both").sum())),
         ("R6", "Website rounding (algebraic sum)", float(diff.sum()), 0.0, 1.0, 0.0, float(diff.sum()))]
res = pd.DataFrame([{"rule": i, "label": n, "A": round(a, 2), "B": round(b, 2), "before": "OK" if within_tolerance(a, b, at, rt) else "GAP",
                     "after": "OK" if within_tolerance(ap, b, at, rt) else "GAP"} for i, n, a, b, at, rt, ap in rules])
print(res.to_string(index=False))
```
<!--output-->
```text
rule                            label           A         B before after
  R1     Website revenue (all orders) 25012599.35 617715.45    GAP    OK
  R2                   Website orders     6259.00   6078.00    GAP    OK
  R3                 Register revenue   547896.42 560973.91    GAP    OK
  R4                   Register lines    12678.00  12611.00    GAP    OK
  R6 Website rounding (algebraic sum)        0.08      0.00     OK    OK
```


Before cleaning, 1 rule out of 5 is met (rounding, where there is nothing to clean); afterward, all 5 are. This is the expected result: the cleaning of 3.3 **resolved** the gaps in counts and totals. Rule R5, on the catalog (match rate), is not in this table because it compares no two totals: it measures a **rate** (78 codes out of 118 here, or 66%) that simple normalization is not enough to bring up to the threshold, and it stays open until fuzzy matching (section 2.5).

For the tolerance per line, we check that each amount read in the register agrees, to the cent, with the database:

```python
both = r[r["_merge"] == "both"].dropna(subset=["amount"])
line_gap = (both["amount"] - both["amount_db"]).abs()
print("lines compared:", len(both), "| off by more than one cent:", int((line_gap > 0.01).sum()), "| largest gap:", round(float(line_gap.max()), 4))
```
<!--output-->
```text
lines compared: 12213 | off by more than one cent: 0 | largest gap: 0.0
```


Of the 12,213 lines compared, not one falls outside the one-cent tolerance (0): when the register has an amount, it is **right**; it was the **missing** amounts that were the problem.

### 3.4.4 The exception report

A reconciliation in production yields two deliverables: the **dashboard** of the rules (above) and the **list of exceptions**, that is, the rows or batches of rows that break a rule and require an action. An exception includes at least:

- **where**: the source and the reference (file and ticket, order number, supplier code);
- **what**: the nature of the gap (copy, empty amount, test, unrecognized description);
- **how much**: the amount at stake, when there is one;
- **why**: the probable cause;
- **who**: the owner, the person who can correct it **at the source**;
- **where it stands**: the status (to do, in progress, corrected at the source, accepted).

We gather the exceptions from our three pairs into a common table. To keep it narrow, we leave out the probable cause, which is the same for all the exceptions of one nature:

```python
def exceptions(source, nature, ref, amount, owner):
    return pd.DataFrame({"source": source, "nature": nature, "reference": ref, "amount": amount, "owner": owner, "status": "to do"})

exc_report = pd.concat([
    exceptions("Register", "scan copy", copies["file"] + " / " + copies["ticket"], copies["amount"], "register team"),
    exceptions("Register", "empty amount", empty["file"] + " / " + empty["ticket"], empty["amount_db"], "register team"),
    exceptions("Website", "export duplicate", site.loc[copy, "order_ref"], t_usd[copy], "web team"),
    exceptions("Website", "test order", site.loc[test, "order_ref"], t_usd[test], "web team"),
    exceptions("Catalog", "unrecognized description", rest["supplier_code"], np.nan, "purchasing")], ignore_index=True)
print(exc_report.sort_values("amount", ascending=False).head(5).to_string(index=False))
```
<!--output-->
```text
  source           nature                     reference  amount         owner status
Register        scan copy register_2025-04.csv / T26399  485.76 register team  to do
Register     empty amount register_2025-05.csv / T27879  364.32 register team  to do
 Website export duplicate                    WEB-025612  287.60      web team  to do
 Website export duplicate                    WEB-028792  279.38      web team  to do
 Website export duplicate                    WEB-031582  274.31      web team  to do
```


The report has 686 exceptions, 645 of which have an amount. Each one is **actionable**: an owner and a reference are enough for someone other than you to deal with it. (The 2 ambiguous catalog codes of 3.3.5 would have to be added as well.) Note what the report does **not** contain: the website's amounts in cents. That is not a row-by-row exception but a **batch defect** (2,518 rows at once), which is dealt with in one go, at the source, by a single decision ("export in dollars"). A good report separates **systemic defects**, which are corrected upstream, from **individual exceptions**, which are dealt with one by one.

### 3.4.5 Sorting: where is the money?

When there are many exceptions, we do not deal with them in order of arrival but in order of **weight**. An exception has two weights: its **amount** and its **count**. We summarize them by nature:

```python
print(by_nature.sort_values("amount", ascending=False).round(2).to_string(index=False))
```
<!--output-->
```text
  source                   nature  rows   amount
Register             empty amount   398 16203.78
 Website         export duplicate   121 12051.53
Register                scan copy    67  3126.29
 Website               test order    60    36.24
 Catalog unrecognized description    40      NaN
```


![Reconciliation exceptions by nature: amount at stake and number of rows. The catalog's exceptions have no amount and do not appear.](figures/ch03-exceptions.png)

The empty amounts account for 52% of the amount of the exceptions that have one, and the website's export duplicates for 38%: two natures weigh almost everything, and dealing with these two settles most of the financial stakes. The 40 catalog descriptions without a match have **no** amount, but they block another use (tracking purchase costs): the criterion for priority does not come down to dollars.

> 💡 **Intuition.** This is the Pareto principle again: one or two natures of exception carry the largest share of the stakes. Look for them first, but do not forget that an exception that costs little **today** can be the early sign of a wider defect (the test orders, harmless in dollars, showed up as orphans in 3.2.4).

### 3.4.6 Resolving and tracking

An exception is not resolved when you **exclude** it from the analysis, but when its **cause** has been dealt with. A simple life cycle is enough:

| Status | Meaning | Who decides |
|---|---|---|
| **To do** | detected, nobody has dealt with it yet | the analyst |
| **In progress** | an owner has taken on the case | the owner of the exception |
| **Corrected at the source** | the data are corrected where they are produced | the owner of the exception |
| **Accepted** | the gap is known and tolerable, with a written justification | the shop's owner, with the analyst |

Three habits make the tracking last.

1. **Go back to the root cause.** Correcting 121 export duplicates is pointless if the export produces 121 new ones the following month. For each nature, ask: *what has to change at the source so that this exception does not come back?* (a unique key in the export, a check for breaks in the unit, a form that enforces the date format).
2. **Measure the stock and the age of the exceptions.** The number of open exceptions and how old they are indicate the health of the process: a growing stock is a symptom.
3. **Rerun on each delivery.** The rules run on each new export, and the results are archived: you can see whether a gap comes back, and you can prove, three months later, that it was known.

> ✅ **Key takeaways from section 3.4.**
> - A reconciliation rule is written in **eight fields** (identifier, measure, sources, scope, key, tolerance, severity, owner) **before** it is run.
> - A tolerance is set **in advance**: absolute, relative, or combined, per line **and** on the total; comparing the sum of the gaps with the sum of their absolute values distinguishes noise from a bias.
> - An exception report gives, for each exception, **where, what, how much, why, who, where it stands**; we separate **batch defects**, dealt with at the source, from individual exceptions.
> - We sort by weight (amount and count) and go back to the **root cause** so that the exception does not come back.

> 📒 **Practice.** Workbook, chapter 3: application 3.8, exercise 3.12.


## 3.5 ➕ Going further: validation frameworks, pandera and Great Expectations

> 🧭 **Supplementary section.** So far we have written our checks by hand, with pandas functions. That is the right way to **understand**; it is not always the right way to **maintain** a pipeline that runs every week. Two open-source libraries, **pandera** and **Great Expectations**, let you **declare** the rules rather than program them. The rest of the volume does not depend on it.

### 3.5.1 Why a validation framework?

Homemade functions show three weaknesses as the checks multiply. They **scatter** (each analyst writes their own, with their own conventions); they **are hard to read** (a rule is buried in the code that applies it); and they **produce inconsistent reports** (a table here, a message there). A validation framework brings:

- a **declarative language**: you describe what the data must be ("the postal code has five digits"), not how to verify it;
- a **reusable schema**: the same description serves for each delivery, each month, each file;
- a **standard report**: how many rules are met, which ones failed, with which examples;
- **integration** into processing chains: a check that fails can stop the processing.

> 💡 **Intuition.** Moving from homemade functions to a framework is like moving from a **scribbled shopping list** to a **written specification**. The list is enough as long as you are alone and the shopping trips are rare; the specification lets you delegate and repeat.

### 3.5.2 pandera: a schema for a DataFrame

**pandera** is the lighter of the two: a Python library that describes the expected **schema** of a DataFrame (columns, types, checks) and validates it. Here is the schema of four columns of the CRM, including the three whose form we checked by hand:

```python
import pandera.pandas as pa
crm_schema = pa.DataFrameSchema({
    "crm_id": pa.Column(str, unique=True),
    "email": pa.Column(str, pa.Check.str_matches(r"^" + T.RE_EMAIL + r"$"), nullable=True),
    "postal_code": pa.Column(str, pa.Check.str_matches(r"^\d{5}$"), nullable=True),
    "marketing_consent": pa.Column(str, pa.Check.isin(["yes", "no"]), nullable=True),
})
try:
    crm_schema.validate(crm, lazy=True)
except pa.errors.SchemaErrors as e:
    pa_failures = e.failure_cases
print(pa_failures.groupby("column").size().to_string())
```
<!--output-->
```text
column
email                  95
marketing_consent    2428
postal_code           199
```


Three things to note. The schema fits in a few readable lines: **it reads like a specification**. The option `nullable=True` says that a missing value is allowed: this is the separation between completeness and validity of 3.2.2. And the option `lazy=True` asks pandera to **check everything** before reporting the failures, instead of stopping at the first one: without it, you would see only one defect at a time. The counts (95 emails, 199 postal codes, 2,428 consents) are exactly those of our homemade functions (3.2.2): the framework invents nothing, it **organizes**.

> ⚠️ **Pitfall: patterns are "anchored" or not.** pandera's `str_matches` check looks for the pattern **at the beginning** of the value (it does not check the end): `\d{5}` would accept "12345678". We anchor the pattern with `^` and `$`, as above. Frameworks do not excuse you from understanding what a rule does.

The `failure_cases` table (here `pa_failures`) lists each failure with its column, the rule, the faulty value, and the **index** of the row: it is the failure report of 3.2.6, produced without effort. Rules **between columns** are declared at the level of the DataFrame:

```python
amount_schema = pa.DataFrameSchema(
    {"quantity": pa.Column(int, pa.Check.ge(1)), "unit_price": pa.Column(float, pa.Check.gt(0)), "amount": pa.Column(float, pa.Check.gt(0))},
    checks=pa.Check(lambda d: d["amount"] <= d["quantity"] * d["unit_price"] + 0.01, name="line amount ≤ qty × price"), strict=False)
try:
    amount_schema.validate(entered, lazy=True)
except pa.errors.SchemaErrors as e:
    amount_failures = e.failure_cases
print(amount_failures.groupby("check")["index"].nunique().to_string())
```
<!--output-->
```text
check
greater_than(0)              32
line amount ≤ qty × price    53
```


The dependency rule (`line amount ≤ qty × price`) and the range rule (`amount > 0`) find 53 and 32 failing rows: between them, 85 rows, which are the 85 known data entry errors, no more and no less. The framework finds exactly what our functions had found, with a syntax that reads like a specification.

The real gain from pandera appears when **the same schema is used several times**. The register's twelve files have the same logical content: we write the schema once and run it on each file.

```python
register_schema = pa.DataFrameSchema({"qty": pa.Column(int, pa.Check.in_range(1, 20)), "unit_price": pa.Column(float, pa.Check.gt(0)),
                                      "amount": pa.Column(float, pa.Check.gt(0), nullable=False)}, strict=False)
missing = {}
for name, block in register.groupby("file"):
    try:
        register_schema.validate(block, lazy=True)
    except pa.errors.SchemaErrors as e:
        missing[name[-6:-4]] = int(e.failure_cases["index"].nunique())
print(missing)
```
<!--output-->
```text
{'01': 36, '02': 22, '03': 28, '04': 31, '05': 31, '06': 30, '07': 21, '08': 20, '09': 31, '10': 38, '11': 48, '12': 63}
```


Here we declared the amount **not nullable**: each empty amount becomes a failure, and the loop counts 399 failing lines over 12 files. These are the 398 empty amounts of section 3.3.4, plus one empty amount in a scan copy. One schema, twelve files, one count per file: that is the spirit of a delivery check.

> 📒 **Practice.** Workbook, chapter 3: application 3.9.

### 3.5.3 Great Expectations: expectations, suites, reports

**Great Expectations** (often shortened to GX) is richer and heavier. It starts from the same idea, describing the **expectations** you have of the data, but organizes everything around a few objects: a **data source** (a DataFrame, a file, a database), an **expectation** ("the values of this column match this pattern"), an **expectation suite** that groups several rules, a **validation definition** that links a suite to data, and, finally, **reports** (the *Data Docs*) that nonspecialists can read.

The smallest example validates **one** expectation on a batch of data:

```python
import great_expectations as gx
with T.quiet():
    ctx = gx.get_context(mode="ephemeral")
    batch_def = ctx.data_sources.add_pandas("shop").add_dataframe_asset("crm").add_batch_definition_whole_dataframe("all")
    batch = batch_def.get_batch(batch_parameters={"dataframe": crm})
    res = batch.validate(gx.expectations.ExpectColumnValuesToMatchRegex(column="postal_code", regex=r"^\d{5}$"))
print("success:", res.success, "| unexpected values:", res.result["unexpected_count"], "out of", res.result["element_count"], "rows")
```
<!--output-->
```text
success: False | unexpected values: 199 out of 7140 rows
```

The `ephemeral` context lives in memory and leaves no file behind; it is the mode for experiments. The expectation fails (199 unexpected values: the four-digit codes), and the result says how many.

> ⚠️ **Pitfall: a count that does not have the same denominator.** For this expectation, Great Expectations reports the percentage of unexpected values **among the values filled in**, not among all the rows: 199 unexpected values make 3.0% of the postal codes filled in, and 2.8% of all the rows. When you compare with your own indicators, make sure that you are dividing by the same thing.

A **suite** groups the expectations that you want to verify together; the option `mostly` sets the **minimum proportion** of compliant values for the expectation to be met (for example 99%), which translates the tolerance thresholds of 3.4.2:

```python
E = gx.expectations
with T.quiet():
    suite = ctx.suites.add(gx.ExpectationSuite(name="crm"))
    for e in [E.ExpectColumnValuesToNotBeNull(column="email", mostly=0.95), E.ExpectColumnValuesToMatchRegex(column="postal_code", regex=r"^\d{5}$", mostly=0.99),
              E.ExpectColumnValuesToBeInSet(column="marketing_consent", value_set=["yes", "no"], mostly=0.9), E.ExpectColumnValuesToBeUnique(column="crm_id")]:
        suite.add_expectation(e)
    definition = ctx.validation_definitions.add(gx.ValidationDefinition(name="crm_def", data=batch_def, suite=suite))
    result = definition.run(batch_parameters={"dataframe": crm})
print("expectations met:", result.statistics["successful_expectations"], "out of", result.statistics["evaluated_expectations"])
for x in result.results:
    print(f"{x.expectation_config.type:42s} {'OK  ' if x.success else 'FAIL'}  {x.result['unexpected_percent']:.1f}% unexpected")
```
<!--output-->
```text
expectations met: 2 out of 4
expect_column_values_to_not_be_null        OK    3.2% unexpected
expect_column_values_to_match_regex        FAIL  3.0% unexpected
expect_column_values_to_be_in_set          FAIL  48.8% unexpected
expect_column_values_to_be_unique          OK    0.0% unexpected
```


Of the four expectations, 2 are met: the email is sufficiently filled in (fewer than 5% missing) and the identifiers are unique. The postal code (too many four-digit codes) and the consent (too many spellings outside the list) fail. The values of `mostly` (95%, 99%, 90%) are choices that depend on the use, like the thresholds of the dashboard in 3.1.7.

### 3.5.4 The Data Docs

The main attraction of Great Expectations is that it produces an **HTML report** that people can open and share without reading a line of code: the *Data Docs*. Here is what the same suite gives, in a complete GX project. This is a **real screenshot** (taken with a headless browser) of the result page that the library produced on our data.

![Validation result page of Great Expectations (Data Docs) for the shop's CRM: four expectations evaluated, two met, two failed. The page's "Failed Only" filter is on: for the first failed expectation (the consent), we see the number of unexpected values and a sample. Real screenshot of open-source software (Apache 2.0 license) run for this book; the logo, which loads from the Internet, has been hidden.](figures/ch03-gx-datadocs.png)

At the top, you can read the overall **status** and the statistics of the suite; below, **each expectation** (here only those that failed), with its description in plain language, the number and percentage of unexpected values, and a **sample** of these values. On the left, a table of contents by column. Note the wording "48.76% of 7140 total rows": as the pitfall above explains, this percentage is in fact computed on the 4,979 consents filled in. This is the kind of page you can put on a shared space so that the owner, or the website team, can look up the state of the data **without you**. Be careful, though: a sample of unexpected values can contain personal data (an email, a name), so decide who may see the page (chapter 5).

### 3.5.5 Choosing: homemade functions, pandera, or Great Expectations?

The three approaches do the same job; they differ in the effort they ask for and in what they give back.

| | Homemade functions | pandera | Great Expectations |
|---|---|---|---|
| **Getting started** | immediate | one dependency, a few minutes | several objects to configure, heavier |
| **Readability of the rules** | depends on the author | **declarative schema**, very readable | named expectations, very readable |
| **Report** | to be written | detailed table of failures | **shareable HTML report** |
| **Thresholds ("at least 99%")** | to be written | possible, with a custom check | built in (`mostly`) |
| **Integration into a pipeline** | free-form | tests in the code | checkpoints, actions, orchestrators |
| **When to adopt it** | explorations, a single file | **recurring chain in Python**, schema validation on input | several teams, reports to share, many sources |

A few common-sense guidelines. To **explore** an unfamiliar file, homemade functions are enough and read better. To **make a recurring treatment written in Python reliable**, pandera gives the best value for its simplicity. To **share the state of the data with people who do not program**, or to manage many sources, Great Expectations earns back its complexity. In every case, **the tool does not replace thinking**: what we check (the rules), the thresholds, the severity, and what we do about a failure remain human decisions, written down in the data documentation (chapter 4).

> ✅ **Key takeaways from section 3.5.**
> - A validation framework **declares** the rules (schema, expectations) instead of programming them, makes them **reusable**, and produces a standard **report**.
> - **pandera** validates a DataFrame against a schema; `lazy=True` reports all the failures; one schema serves for each delivery.
> - **Great Expectations** organizes sources, expectations, suites, and reports (Data Docs); `mostly` translates a tolerance threshold.
> - Watch out for the **pitfalls in reading the results**: unanchored patterns, the denominator of the percentages.
> - Choose according to the use: homemade functions to explore, pandera for a recurring treatment, Great Expectations to share and to scale up.

> 📒 **Practice.** Workbook, chapter 3: application 3.9.


## Chapter 3 summary

You can now:

- **measure the quality of a file** along six dimensions (completeness, validity, uniqueness, consistency, accuracy, timeliness), each with a **percentage of compliant rows** (or a delay in days), and bring them together in a **dashboard** by source and by use;
- **judge an indicator**: it measures only what it knows how to see (the duplicates recognized by email number only 677 out of 1,000), and it can raise false alarms (exact copies in the register: 154 flagged for 67 true ones);
- **write validation checks** as small functions that return the failing rows: form (type, format, list), range, **dependency between columns**, uniqueness, **control totals**, counts between tables, **checks over time**; gather their results in a report, and write them in **SQL** too (constraints and check queries);
- **decide what to do about a failure**: block, quarantine, correct, or warn, and never correct silently;
- **reconcile two sources** in three steps (count, sum, explain), build a **waterfall** that lands exactly on the reference, build a key when there is none, and distinguish certain, ambiguous, and unmatched cases;
- (optionally) **write reconciliation rules** with their tolerance thresholds, keep an **exception report** (where, what, how much, why, who, where it stands), and **prioritize** it;
- (optionally) **declare** your checks with **pandera** or **Great Expectations**, and read a *Data Docs* report.

The following table sums up **what we measured** on the shop's files.

| Question | Measured result |
|---|---|
| CRM records with email, postal code, **and** consent | 63.8% |
| CRM: rows usable for a newsletter, for a split by age | 58.1%; 88.4% |
| Entered amounts: range rule (1.5 interquartile ranges) against dependency rule | 52 true errors and 351 false alarms; 85 true errors and 0 false alarms |
| Website: break in the unit detected | on September 15, 2025, median amount multiplied by 147 |
| Website: raw sum of the export against database, gap explained by a waterfall | \$25,012,599 against \$617,715.45; remaining gap \$0.0 |
| Register: sum read against printed total, gap explained by a waterfall | \$547,896.42 against \$560,973.91; remaining gap \$0.0 |
| Register: scan copies found by line-by-line matching | 67 lines, confirmed file by file |
| Catalog: codes matched by name + price, ambiguous among them, unmatched | 78; 2; 40 |

The thread running through the chapter fits in one sentence: **quality is measured, checked, and reconciled, and every gap must be explainable to the dollar**. Three habits to keep:

> 🧭 **In practice: three habits.**
> 1. **Measure before you correct.** A dashboard by source and by dimension tells you what to repair first; an indicator is an instrument, not the truth.
> 2. **Write the check, not only the correction.** A check that returns its failing rows, rerun on each delivery, detects the break of September 15; a correction made by hand does not.
> 3. **Do not stop at "more or less".** A reconciliation is finished when the gap is explained by causes with numbers, or is below a tolerance set in advance, and when a note records it.

> ⚠️ **An honest reminder.** The files are **simulated** and their "truth" is known: that is what allowed us to say that there were 1,000 duplicates and that the register's copies really were those ones. In a real study, you will not have this truth: you will have questions to ask the teams that produce the data, and gaps that you explain or that you **declare unexplained**. The thresholds (98%, 0.5%, \$1) are **examples**, to be set with the users.

Chapter 4 extends this thinking: everything we have decided (the rules, the thresholds, the corrections, the exceptions) must be **written down** so that someone else can understand it and do it again. That is the purpose of **data documentation** and **data dictionaries**.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 (measuring the quality of the CRM, writing checks, range and dependency checks, detecting a break, reconciling the website, the register, and the catalog, tolerances and exceptions, pandera and Great Expectations) and exercises 3.1 to 3.12.
