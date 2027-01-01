## Chapter 2 summary

You can now:

- **create derived variables** while knowing the decisions they hide: a **margin** (before tax, after the discount, ratio of sums), **parts of dates** (keeping the ISO year with the ISO week), **classes** (`cut`, `qcut`, written boundaries), **indicators** and **time gaps** between rows (sort, group, shift), normalized **text keys**; and **document** them with a card;
- spot the three traps of derived variables: **division by zero**, the **`NaN` that spreads** (`sum` ignores, `+` propagates), and **data leakage** (a calculation that uses the future);
- **join** tables by choosing the **type** of join, declaring the **cardinality** (`validate=`), applying the **four checks** (rows, sum, rows without a match, uniqueness of the key), and recognizing the **n–n** join that multiplies the rows (a name is never a key);
- **stack** twelve files whose **format drifts** (encoding, separator, decimal mark, column names, date), by **detecting** the format of each one and using the **total row** as a control total;
- read an **export** as a document: statuses and currencies written in several ways, a **change of unit** (cents) spotted by its order of magnitude and confirmed by another source, **test** orders, **duplicates**, and **cancellations** removed while counting;
- **harmonize** two sources into a **sales table** with a common schema, **check it** against an independent reference, and **explain every gap**; **look for what is missing** with anti-joins and comparisons (an entire channel absent from the sources);
- **aggregate** by reasoning about the **grain**: named aggregates, `transform` for shares, **non-additive** distinct counts, running totals and moving averages, the **star** schema (facts and dimensions), and **check with** internal **invariants** **and** with an external comparison;
- (optionally) **go from wide to long format** (`melt`, `pivot`, `pivot_table`), read a **spreadsheet typed by hand** and decide by category of cell (number, zero, unknown), join two tables **of the same grain**;
- (optionally) **link records without a common key**: normalize, measure a similarity, **block**, score, decide with **three zones** according to the **cost of errors**, audit with an independent clue, and never overwrite the original data.

The chapter put numbers on ideas that are often remembered as mere advice:

| What we saw | What we measured |
|---|---|
| Register files read without rebuilding | \$13,077 less than the total displayed at the foot of the files |
| After rebuilding the empty amounts | \$3,499 more (0.62%): mainly the duplicated lines |
| Join on the name alone | from 12,678 to 25,356 lines, revenue doubled |
| Amounts of the website | median of \$87 in August, \$8,426 in October: change of unit |
| Channel absent from both sources | 11% of the year's revenue |
| Customers counted month by month, then summed | 2.7 times the real number of customers |
| Exact keys on the CRM, raw email | 40% of the duplicate pairs found; normalized phone: 100% |
| Blocking (city, birth year) | 576 times fewer comparisons, with 98% of the true pairs kept |
| Catalog: name alone against name and price | 54% against 99% correct matches |

Three lessons go beyond this chapter. **First, no error is displayed**: a join that doubles the rows, a misread decimal, a unit that changes, a non-additive count all give plausible numbers; only the comparison **before and after**, the **control total**, and the **external reference** reveal them. **Next, delete nothing without proof**: keep, flag, and document the remaining uncertainty, because two identical lines can be legitimate and two identical names can stand for two things. **Finally, each correction is a business decision** (what to do with an empty amount, an "ND", a doubtful merge): write it down, measure it, and have it approved by the person who bears the consequences.

> 🧭 **In practice: the checklist for preparing data.**
> 1. Count the rows **before and after** each operation (join, stack, filter) and explain the gap.
> 2. Compare a **total** with an **independent** source (total row, database, another tool).
> 3. Declare the **cardinality** of each join (`validate=`) and verify the **uniqueness** of the keys.
> 4. **Detect** the format of each source (encoding, separator, decimal mark, unit) rather than guessing it.
> 5. Never treat "unknown" as "zero"; flag the rebuilt values.
> 6. Keep the **finest** table and derive the aggregates from it; state the **grain** of each table.
> 7. **Document** each variable created and each decision (chapter 4).

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.10 (derived variables, time gaps and data leakage, checking a join, reading the register, cleaning the website export, sales table, aggregation and checks, stock, deduplicating the CRM, supplier's catalog) and exercises 2.1 to 2.14.

Chapter 3 turns these checks into a method: the **dimensions of quality** (accuracy, completeness, consistency, timeliness), the **validation checks** that you write once and for all, and the **reconciliation** of sources, with its tolerance thresholds and exception reports.

```python hide
NUM("sum_gap_total", ctrl["gap"].sum()); NUM("sum_gap_left", gap_left); NUM("sum_gap_left_pct", gap_left / ctrl["displayed_total"].sum() * 100)
NUM("sum_n_before", len(register)); NUM("sum_n_after", len(by_name)); NUM("sum_med_aug", medians.loc[8]); NUM("sum_med_oct", medians.loc[10])
NUM("sum_share_social", revenue_channels["Social"] / revenue_channels.sum() * 100); NUM("sum_cust_ratio", monthly.sum() / v25["customer_id"].nunique())
NUM("sum_rec_email", r_email["recall"] * 100); NUM("sum_rec_phone", r_pn["recall"] * 100); NUM("sum_reduction", n_pairs_tot / len(block)); NUM("sum_rec_block", rb["recall"] * 100)
NUM("sum_share_name", (real_products["id_name_only"] == real_products["true_id"]).mean() * 100); NUM("sum_share_np", (real_products["product_id"] == real_products["true_id"]).mean() * 100)
shutil.rmtree(TMP2, ignore_errors=True)
print("temporary folder removed:", not os.path.exists(TMP2))
```
<!--output-->
```text
NUM sum_gap_total 13077.49
NUM sum_gap_left 3498.679999999935
NUM sum_gap_left_pct 0.6236796288796986
NUM sum_n_before 12678
NUM sum_n_after 25356
NUM sum_med_aug 87.0
NUM sum_med_oct 8426.0
NUM sum_share_social 11.026446285832767
NUM sum_cust_ratio 2.7409032258064516
NUM sum_rec_email 40.2
NUM sum_rec_phone 100.0
NUM sum_reduction 575.8733367812309
NUM sum_rec_block 98.4
NUM sum_share_name 53.70370370370371
NUM sum_share_np 99.07407407407408
temporary folder removed: True
```
