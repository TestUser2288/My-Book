## 2.6 ➕ Going further: Google Sheets and Data Studio (formerly Looker Studio)

> 🧭 **Supplementary section.** Many teams work in the cloud rather than in a file: **Google Sheets** for the spreadsheet, **Data Studio** for dashboards (the tool was called Looker Studio from 2022 to 2026, and you will still meet that name). This section presents their spirit, their functions that do not exist in Excel, and the equivalences with what you have learned. **Nothing here could be run** (we have no account and no access to these services): all the examples of formulas are **not run** and to be checked in your environment; we recompute with SQL or pandas the results they should give.

```python hide
import os, sys, sqlite3, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_ch02 as T

L, P, C = T.load_2025()
```

### 2.6.1 Google Sheets: what is similar, what is different

Google Sheets takes up most of Excel's vocabulary: cells, ranges, relative and absolute references, pivot tables, most of the functions of section 2.1 (`SUM`, `SUMIFS`, `IF`, `VLOOKUP`, `XLOOKUP`, `FILTER`, `SORT`, `UNIQUE`...). An Excel workbook can be imported, and a Sheets document exported in `.xlsx` format, with possible differences in the functions specific to each and in the formatting. As in Excel, function names and separators can change with the language and the locale of the document (the details are to be checked in the settings).

The differences that matter for an analyst:

- **Real-time collaboration** is built in: several people edit the same document, with comments, suggestions and version history. This is the great advantage, and the risk (uncontrolled changes: section 2.4).
- **Formulas over a whole column** are written with `ARRAYFORMULA`: `=ARRAYFORMULA(J2:J * K2:K * (1 - L2:L / 100))` applies the calculation to each row without copying the formula.
- **`QUERY`** queries a range with a language close to SQL (see below): it is the most powerful function in Sheets, and it has no direct equivalent in Excel.
- **`IMPORTRANGE`** reads a range from **another** Sheets **document**: `=IMPORTRANGE("address", "Lines!A1:M")`, once access has been granted. Practical, but fragile (the source document can be moved, deleted, or its access withdrawn).
- Other useful functions: `SPLIT` (cut up a text) and `GOOGLEFINANCE` (stock prices), specific to Sheets; `REGEXEXTRACT` (regular expressions) and `IMAGE`, which now also exist in Excel for Microsoft 365.
- **Computing power is limited**: a Sheets document accepts a maximum number of cells (20 million since 2026, 10 million before), and becomes slow well before that. For large volumes, the same conclusion as with Excel applies (2.5.4).
- Automation is done with **Google Apps Script**, a language based on JavaScript, comparable to VBA macros (not run here).

#### QUERY: SQL in a cell

The function `QUERY(data, query, headers)` takes a range and a query written in a small language inspired by SQL. The columns are designated by their **letter** (`Col1`, `Col2`... if the range is a formula). To list the Website's revenue by category, from largest to smallest:

```text
=QUERY(Lines!A1:M, "select I, sum(M) where E = 'Website' group by I order by sum(M) desc label sum(M) 'revenue'", 1)
```

(Not run; `I` is the `category` column, `M` the `amount` column, `E` the `channel` column.) This query is exactly a SQL grouping query: `SELECT`, `WHERE`, `GROUP BY`, `ORDER BY`. We can therefore **check the expected result** in SQL, with SQLite, on the same data.

```python
con = sqlite3.connect(":memory:")
L.to_sql("lines", con, index=False)
req = "SELECT category, ROUND(SUM(amount), 2) AS revenue FROM lines WHERE channel = 'Website' GROUP BY category ORDER BY revenue DESC"
res_sql = pd.read_sql(req, con)
print(res_sql.head(4).to_string(index=False))
```
<!--output-->
```text
category   revenue
  Garden 166201.16
    Home 140788.49
   Décor 118835.74
Cookware 109609.91
```

```python hide-code
pivot_web = L[L["channel"] == "Website"].groupby("category")["amount"].sum().round(2)
print('largest gap between the SQL query and the "Website" column of the pivot table in section 2.2:', round(float((res_sql.set_index("category")["revenue"] - pivot_web).abs().max()), 6))
print("total of the six categories:", T.fmt(float(res_sql["revenue"].sum())))
```
<!--output-->
```text
largest gap between the SQL query and the "Website" column of the pivot table in section 2.2: 0.0
total of the six categories: 617,715.45
```

The SQL query, and therefore the `QUERY` function that mirrors it, puts **Garden first (\$166,201.16)**, ahead of Home (\$140,788.49), Décor (\$118,835.74) and Cookware (\$109,609.91). It matches exactly the "Website" column of the pivot table in section 2.2, and the total of the six categories (\$617,715.45) is the Website's revenue. Learning SQL (chapter 3) is therefore also the best way to learn `QUERY`.

### 2.6.2 Data Studio: dashboards connected to sources

**Data Studio** is an online dashboard tool (its first name; it then became "Looker Studio", and took back its original name in 2026). It does not store your data itself, apart from a cache or an extract: it **connects** to sources (Google Sheets, CSV files, databases, web analytics services...) and displays charts, tables and indicators that update when the source changes. Three notions are enough to get started:

- a **dimension** is a field that describes (category, channel, month); a **metric** is a field that is aggregated (amount, quantity). It is the distinction between "rows and columns" and "values" in a pivot table;
- a **calculated field** is defined by a formula on the fields of the source: `SUM(amount) / COUNT_DISTINCT(order_id)` gives the **average order value**, a ratio of sums (2.2.4), whose expected value we computed in 2.5.2: \$102.33;
- **filters** and **controls** (drop-down list, date selector) let readers explore the dashboard on their own.

The points to watch are those of any dashboard connected to live data. **Freshness**: the dashboard may display cached data (a manual or scheduled refresh may be needed). **Access**: does a person who sees the dashboard see the data of the source? The connection credentials and the permissions have to be set. **Responsibility**: if the source changes (a renamed column), the dashboard breaks, and the reader does not always know it. **Confidentiality**: connecting customers' personal data to an online service requires knowing where they are hosted and who has access to them (Volume II, supplementary chapter on confidentiality). Volume IV of the series (Visualization and Communication) will return to dashboard design.

### 2.6.3 Table of equivalences

This table gathers the operations of the chapter in the four tools you will meet. Use it as a **cheat sheet** when you move from one to another.

| Operation | Excel | Google Sheets | SQL | pandas |
|---|---|---|---|---|
| Conditional sum | `SUMIFS` | `SUMIFS` | `SELECT SUM(…) … WHERE …` | `df.loc[cond, "col"].sum()` |
| Count under a condition | `COUNTIFS` | `COUNTIFS` | `SELECT COUNT(*) … WHERE …` | `(cond).sum()` |
| Lookup | `XLOOKUP` | `XLOOKUP`, `VLOOKUP` | `JOIN` | `merge` |
| Distinct values | `UNIQUE` | `UNIQUE` | `SELECT DISTINCT` | `drop_duplicates`, `unique` |
| Filter | `FILTER` | `FILTER` | `WHERE` | Boolean mask |
| Sort | `SORT` | `SORT` | `ORDER BY` | `sort_values` |
| Group and aggregate | pivot table | pivot table, `QUERY` | `GROUP BY` | `groupby`, `pivot_table` |
| Query in a cell | — | `QUERY` | — | — |
| Split a text | `TEXTSPLIT`, wizard | `SPLIT` | `SUBSTR`, `INSTR` | `str.split` |
| Unpivot | Power Query | formulas (`FLATTEN`, `SPLIT`) | `UNION ALL` | `melt` |
| Calculation over a whole column | copied formula, dynamic arrays | `ARRAYFORMULA` | expression in `SELECT` | vectorization |

> ✅ **Key takeaways.**
> - **Google Sheets** resembles Excel for functions and pivot tables; it stands out for **collaboration**, `QUERY`, `IMPORTRANGE` and `ARRAYFORMULA`. Like Excel, it is not made for large volumes: its limit counts cells, not rows.
> - **`QUERY` is a cousin of SQL**: the expected result is checked with a SQL query (here, \$617,715.45 spread over 6 categories, Garden first).
> - **Data Studio** (formerly Looker Studio) connects dashboards to live sources: think **freshness, access rights, confidentiality**.
> - A **table of equivalences** between Excel, Sheets, SQL and pandas saves you from relearning each time.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercise 2.12.
