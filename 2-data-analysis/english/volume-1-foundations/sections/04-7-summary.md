## Chapter 4 summary

You can now:

- **read** a file with the right separator, decimal mark, encoding, and dates, in Python (`read_csv`) as well as in R (`read_csv`, `read_delim`); **put back in order** a messy export (titles, total, repeated headers, missing values, text) and **reconcile** the result with a known total;
- **select**, **filter**, **compute**, **sort**, and **count** with pandas (`[]`, `.loc`, `.iloc`, `query`, `assign`, `value_counts`) and with the tidyverse (`select`, `filter`, `mutate`, `arrange`, `count`), and translate one language into the other;
- **group** (`groupby` and `agg`, `group_by` and `summarise`, `transform` for shares), **join** without multiplying the rows (`validate`, `relationship`), and **reshape** between wide and long format (`pivot_table`, `melt`, `pivot_wider`, `pivot_longer`);
- **compare** periods with moving averages and ISO weeks, and **write a function** that produces the Monday table;
- **organize** an analysis in a **reproducible** notebook (hidden state, "run all"), produce a report with R Markdown or Quarto, and recognize when it is time to move from the notebook to a script;
- (optionally) **draw** with `ggplot2` (layers, facets), test the logic of a Shiny application, **vectorize** a calculation with NumPy, read a file with polars, convert a notebook into an HTML report.

The chapter put numbers on the shop, and the main ones were **obtained in two ways**:

| Question | What we measured |
|----------|----------------------------------------|
| 2025 revenue | \$1,324,763.72, identical in pandas and in R |
| Register export | 285 rows read, 280 sales kept, 8 amounts to rebuild; a gap of \$2.62 with the total, explained by a 5% discount |
| Average order value by channel | \$100.90 (shop), \$100.50 (social media), \$99.80 (website); the average amount **of a line** is about \$43.50 |
| The website's share of revenue | from 37.1% in 2023 to 46.6% in 2025; the website moves ahead of the shop in September 2024 |
| Return rate by channel | 3.1% (shop), 6.7% (social media), 9.0% (website); \$221,010 refunded, or 6.05% of revenue |
| Monday table, week 45 of 2025 | \$30,240.00 against \$27,729.40 (+9.1%); shop −9.6%, website +16.6%, social media +60.4% on a small base |
| Notebook | the same code gives 90 or 80 depending on the order in which the cells are run |

Three ideas go beyond this chapter. **First, writing an analysis as a program makes it repeatable**: the owner gets the table every Monday, you save an hour, and the colleague's wrong-row mistake disappears. **Second, the cross-check is a reflex**: a number obtained with two independent tools (pandas and R, the database and the register export) deserves trust; a gap is a piece of information. **Finally, a percentage without the amount behind it, or an average that does not say what is being averaged, is misleading**: the average of a line is not that of an order, and +60% on a small base is not a trend.

> 🧭 **In practice: a checklist before you deliver a number.**
> 1. The data were **read with the right arguments**, and you **looked at them** (`head`, `dtypes`, `glimpse`).
> 2. The **missing values** were counted, and you know why they are missing.
> 3. Each **join** was validated (`validate`, `relationship`): the number of rows did not change without a reason.
> 4. A **known total** was found again (an export, a dashboard, another tool).
> 5. The calculation was **redone** in a second tool, or by a second method.
> 6. The notebook or script runs **from top to bottom** in a fresh session.
> 7. The number comes with **what it measures** (average of what, over which period, on what base).

Chapter 5 closes this volume by going back to the source: **where do data come from**? It describes the types of data and their levels of measurement, the main families of sources, and the design of a survey, from the shop's satisfaction survey to its biases.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.10 (first contact with pandas, filters, translation into the tidyverse, register export, joins and margin, reshaping, Monday table, reproducible notebook, ggplot2, polars and NumPy) and exercises 4.1 to 4.13.
