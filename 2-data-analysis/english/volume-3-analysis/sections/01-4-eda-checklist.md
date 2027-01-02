## 1.4 ➕ Going further: a reusable EDA checklist

> **The owner's question.** "Next time I open a new file, I want you to always run the same checks. Can you write them down for me?"

The three previous sections followed a path: look at each variable, then at the relationships, then at the patterns and anomalies. An experienced analyst does not rediscover it with each file: they follow it like a **checklist** (like a pilot before takeoff). It protects you from oversights, especially on busy days.

### 1.4.1 The list, in six steps

The order matters: there is no point in studying a relationship (step 5) between two columns with the wrong type (step 2).

| Step | Questions to ask | Reflexes | Warning to raise |
|----------|----------------|--------------|--------------|
| **1. The table** | What does a row represent (the **grain**)? Which column identifies it? How many rows, how many columns, what period? | `shape`, `info`, `head`, unique key | a key that repeats, a row that is not what you thought |
| **2. The types** | Does each column have the right type (number, date, category, text)? | `dtypes`, explicit conversions | dates as text, numbers as text, identifiers read as numbers |
| **3. Missing values** | What share of values is missing, and **where**? | `isna().mean()`, missing values by group | more than 5% missing, missing values concentrated in one group |
| **4. Each variable** | Center, spread, shape, categories? | quantiles, histogram, sorted bars | strong skewness, dominant category, rare categories, constant column |
| **5. Relationships** | Which variables vary together? Which third variable could explain everything? | correlation matrix, boxes by group, cross-tabulations, "within the same season" | very strong correlation (redundant variables), Simpson |
| **6. Time and anomalies** | What rhythms (week, season, trend)? Which days stand out, and are they errors, events, or poorly known regularities? | profiles, local reference, robust score, calendar of events | break in level, isolated value, duplicated date |

Each line takes a few minutes to check; **write down** what you find, even when all is well, because the absence of anomalies is information.

### 1.4.2 Automating the first round

Part of this list can be programmed. The chapter's `eda_report` function computes, for any table, the types, the missing values, a summary of the numeric and categorical variables, and the strong correlations, and raises **alerts** in plain language. Let us apply it to the customer file.

```python
r = O.eda_report(customers, key="customer_id")
print(r["rows"], "rows,", r["columns"], "columns")
print(r["types"].to_string())
print(*r["alerts"], sep="\n")
```
<!--output-->
```text
6000 rows, 8 columns
                      type  missing_pct  distinct
customer_id          int64          0.0      6000
signup_date            str          0.0      2541
birth_year           int64          0.0        68
city                   str          0.0        20
acquisition_channel    str          0.0         3
loyalty_card         int64          0.0         2
valid_email          int64          0.0         2
marketing_consent    int64          0.0         2
customer_id: a different value on every row (an identifier?)
signup_date: dates stored as text (convert them)
city: 2 rare category(ies) (under 1%)
```

The report raises three alerts. `customer_id` has a different value on every row: it is indeed an **identifier** (no duplicate-key alert), which is reassuring. `signup_date` is stored as **text**: it must be converted to a date before you compute a customer's tenure. `city` has two rare categories (under 1% of customers each): numbers about those cities will rest on few customers. Finally, the table shows 0% missing in every column: no cell is empty (which does not say that the values are right).

Let us try it on the daily data, which contain continuous measurements.

```python
r2 = O.eda_report(days, key="date")
print(r2["numeric"].to_string())
print(*r2["alerts"], sep="\n")
```
<!--output-->
```text
                min   median     mean      max  skewness
weekday         1.0     4.00     4.00     7.00      0.00
order_count     9.0    30.50    33.21    97.00      1.24
revenue       736.8  3100.66  3333.17  9982.99      0.96
avg_temp       -2.6    13.20    13.09    27.70     -0.01
rain_mm         0.0     0.00     1.72    27.00      2.70
promo_active    0.0     0.00     0.14     1.00       NaN
ad_spend       50.5   174.45   208.06   781.60      1.37
date: a different value on every row (an identifier?)
revenue: a different value on every row (an identifier?)
rain_mm: very skewed (2.70): look at the median and the log scale
order_count and revenue: strong correlation (0.92)
```

The alerts are different: the column `rain_mm` is **very skewed** (many days without rain, a few days of heavy rain), but the advice about the log scale does not apply as it stands, since zero has no logarithm; `order_count` and `revenue` are **redundant** (correlation of 0.92). The function also reports `date` and `revenue` as "a different value on every row": for `date`, that is what you expect of a key; for an amount, it is a false alarm, of no consequence. The skewness of `promo_active` is not computed (`NaN`): it is of no interest for a column of 0s and 1s.

> ⚠️ **Pitfall: believing an alert, or believing its absence.** An alert is a **question** (intended? unimportant? to be corrected?), never a conclusion. And the absence of an alert proves nothing: the function does not see that one day's revenue is ten times too high, nor that a category is misspelled, nor that December dominates everything. **An automatic report replaces the typing, not the looking.**

### 1.4.3 What the report does not do, and how to complete it

The function does not replace three things, which the analyst adds by hand:

1. **The charts.** A histogram, a scatter plot, or a series shows what a table of numbers hides. Draw them for the variables that the report has flagged.
2. **The business rules.** An amount must equal quantity × price, a delivery date comes after the order date: these rules are written as **checks** (Volume II, section 3.2) and added to the list.
3. **The calendar of events.** Sales, closures, outages, campaigns: without it, every anomaly is an investigation.

### 1.4.4 Writing up an exploration

An exploration ends with a **short written report**. Here is a reusable outline, which fits on one page.

> **File explored:** name, grain, period, number of rows, source.
>
> **Quality:** types corrected, missing values (where, how many), duplicates, useless columns.
>
> **What we learned about each variable** (one sentence per important variable).
>
> **Notable relationships**, with the third variable considered.
>
> **Rhythms** (week, season, trend) and **anomalies** (date, nature: error, event, regularity), with the action decided.
>
> **Open questions** and **proposed method** for what comes next (test, regression, segmentation, series).

This page is the **deliverable** of the exploration: it is what the owner will read, and it is what decides the next step.

> ✅ **Key takeaways.** An exploration always follows the same thread: table, types, missing values, variables, relationships, time and anomalies. Automate the first round, keep your eyes for the rest, and **write down** what you found, including that all is well.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercises 1.13 and 1.14.
