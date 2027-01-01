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
