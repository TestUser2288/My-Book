# Key Points

> "A number without its source is an opinion."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (a first analysis, from the raw file to the summary table) and a forty-question **self-assessment** are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: eight steps, from reading a messy export to the message for the owner, a variant on the satisfaction survey, then forty questions with solutions.

## The key points, chapter by chapter

| Chapter | What you should take away |
|---|---|
| **1. Statistics Essentials** | A summary covers the **center**, the **spread**, and the **shape**; for skewed amounts, the **median** and the quartiles say more than the mean. The normal distribution is a tool, not a law of nature. A **sample** gives an estimate surrounded by an **error** (standard error, confidence interval) that size reduces, but size never removes **bias**. A **correlation** is not a cause: the season explains most of the link between advertising and sales. ➕ Percentages and points, growth rates, weighted averages, margin, sales tax, rounding. |
| **2. Excel** | A spreadsheet is a **reliable calculation tool** if it is structured: tidy data (one row, one observation), separate calculations, assumptions kept apart, checks. Master references (`$`), conditional functions, `XLOOKUP`/`INDEX`+`MATCH`, text, and dates; the **pivot table** summarizes in a few clicks but must be **refreshed**; **Power Query** records a cleaning job that you can **replay**. ➕ Power Pivot and DAX, VBA, Google Sheets. The formulas in this volume are checked with LibreOffice, not with Excel. |
| **3. SQL** | A query is read in its **logical order**: `FROM`, `WHERE`, `GROUP BY`, `HAVING`, `SELECT`, `ORDER BY`. The **grain** of a table governs everything; a one-to-many **join** followed by a sum **counts things more than once**. **Window functions** rank, compare, and accumulate without losing the detail; **CTEs** name the steps. Every important query is **cross-checked** with a second tool. ➕ Indexes, execution plans, SQL injection; dialects (PostgreSQL, MySQL, SQL Server, Oracle). |
| **4. Python and R** | An analyst **describes a calculation** rather than redoing it by hand: read (types, separators, encoding), filter, group, join, reshape (wide/long). pandas and the tidyverse say the same thing with a different syntax; a **notebook** is reliable only if it reruns from top to bottom. ➕ ggplot2, Shiny, NumPy, polars, Jupyter. |
| **5. Data Types, Collection, Surveys** | A column has a **type** and a **level of measurement** that decide what you may calculate; a tidy table has a **grain**. Every source has an identity card (freshness, rights, **bias**). A survey is **designed** (objective, population, questions, pilot); the **response rate** and the nonresponse **mechanism** matter more than the number of responses; an **NPS** comes with an interval. ➕ Sampling designs, sample size, APIs and web scraping within the rules. |
| **Project (workbook)** | Understand the tables → read a raw file → **reconcile** → calculate the summary with three tools → metrics (average order value, returns, margin) → verifiable workbook → chart → five-line **message** with its limits. |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **A question before a tool.** Excel, SQL, Python, and R answer the same question; you choose according to the size of the data, how often the work is repeated, and the audience.
> 2. **The grain first.** Knowing what one row represents prevents double counting, the most frequent and most silent error.
> 3. **Two tools are better than one.** A total cross-checked with SQL and pandas (or with a spreadsheet) is worth more than a single total, even a correct one: a discrepancy is a signal.
> 4. **An average has to be justified.** Median, weighting, average of averages, order value on the total: each summary answers a specific question.
> 5. **What you observed is not what happened.** Sampling bias, nonresponse, partial source: always ask *who* is in the data.
> 6. **Redo, document, doubt.** A result that cannot be redone is worth nothing; a result without its limits is a slogan.

## What now?

You can now **read data, query them with four tools, summarize and measure uncertainty, collect properly, and deliver a first verified analysis**. **Volume II** is devoted to what comes before any serious analysis: **preparing the data** (missing values, outliers, duplicates, merges, quality, reconciliation, documentation). To practice until then, redo the volume project with another quarter or another channel.

> ✅ **Key takeaways, quite simply.** An analyst sells **trust** as much as numbers: knowing where the number comes from, what it measures, how it was cross-checked, and what it does not say.
