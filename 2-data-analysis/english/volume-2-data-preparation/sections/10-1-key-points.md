# Key Points

> "A clean number is not a corrected number: it is a number whose every transformation is known."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (clean and reconcile the register and the website into one reliable table) and a forty-question **self-assessment** are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: nine steps, from the inventory of the sources to the decision to deliver, a variant on deduplicating the CRM, then forty questions with solutions.

## The key points, chapter by chapter

| Chapter | What you should take away |
|---|---|
| **1. Data Cleaning** | A gap has a **mechanism** (MCAR, MAR, MNAR) that decides what a deletion distorts; a zero, an empty cell, and a code (9999, "ND") are three different things. An outlier is not always an error: the **business rule** spots errors better than the distance to the mean. Identical lines are not all duplicates. Formats and units change along the way (the switch to **cents** on September 15, the register's schema drift). ➕ Text, accents, **mojibake**, encoding; no imputation repairs an MNAR gap. |
| **2. Transforming and Merging Data** | A derived variable is a **decision** (to be documented). Before and after a join, you **count**: a key that is not unique (two products with the same name) **multiplies** the rows. You stack files with **one** reading function that takes parameters, and you change the **grain** with a control total. ➕ From wide to long; **fuzzy** matching: normalize, measure, block, three zones (accept, review, reject), and the cost of the errors decides the threshold. |
| **3. Data Quality and Reconciliation** | Quality is measured along **dimensions** (completeness, validity, uniqueness, consistency, accuracy, timeliness) **for a use**. A check is a rule that **returns its failures**. To reconcile: compare the **row counts**, compare the **totals**, **explain** the gap down to zero; the definition of the number (cancellations included?) is a decision. ➕ Tolerances, an exception report sorted by amount; pandera and Great Expectations for a recurring pipeline. |
| **4. Documentation and Data Dictionaries** | No trust without a **trace**: a dataset sheet, a decision **log** with row counts before and after, a data dictionary **tested** against the real file, single definitions in a glossary ("active customer"). Redoing everything **from the raw files** is the best documentation. ➕ Lineage; a **fingerprint** proves that a file is identical, not that it is right. |
| **➕ 5. Data Privacy and Anonymization** | Direct identifiers, **quasi-identifiers**, sensitive data; purpose, minimization, retention, rights. A hash **without a key** can be reversed with a dictionary; **pseudonymizing is not anonymizing**. **K-anonymity** measures the risk (a quarter of the customers are unique on four columns), and generalization reduces it at the price of lost information; hiding small counts is useless if you publish the totals. |
| **Project (workbook)** | Inventory → one reading function for twelve files → cleaning the register (empty amounts, scan duplicates proved by the database) → cleaning the website (duplicates, tests, cancellations, units) → reconciliation with the database and a **coverage check** (one channel missing) → single table → checks → log and dictionary → decision, then opening the truth. |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **Data are clean for a use.** No cleaning is neutral: each rule (delete, correct, impute, merge) answers a question and is written down.
> 2. **Count before and after.** A join, a filter, a deduplication: if you do not know how many rows moved, you do not know what you did.
> 3. **The control total is the analyst's best friend.** A reference source (a database, a printed total) turns "it looks right" into "the gap is \$0.00".
> 4. **Never delete what you cannot prove.** A blind `drop_duplicates` would have deleted 87 real sales; the cautious rule removed 68 lines, among them all 67 real double scans.
> 5. **A decision about a definition is not a gap in the data.** Canceled orders, with tax or before tax, the "active customer": you decide, you write it down, you stick to it.
> 6. **Everything is replayed and everything is documented.** A script that starts from the raw files, a log, an up-to-date dictionary: handing over is part of the work.

## What now?

You can now **read messy sources, clean them, merge them, check them, and document them**, and you know where the provable ends. **Volume III** moves on to the **analysis**: exploration, hypothesis tests, A/B tests, regression, segmentation, time series, and metrics. To practice until then, go back to the project with the Social channel, which the two exports do not cover.

> ✅ **Key takeaways, quite simply.** Preparing data means **making every number explainable**: where it comes from, what was done to it, how far off it may be, and what it does not say.
