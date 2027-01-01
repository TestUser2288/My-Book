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

```python hide
shutil.rmtree(TMP4, ignore_errors=True)
```
