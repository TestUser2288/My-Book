# Chapter 4: Python and R for Analysis

> "A calculation you can redo in one click is worth more than a perfect calculation you will never redo."

One Monday morning, the owner stops you in the hallway:

> "Every Monday I want the same table: the week's sales by channel, compared with the same week last year. Until now, a colleague (who has since left the shop) rebuilt it by hand in a workbook. It took an hour, with a one-in-three chance of picking up the wrong row. Can you automate it?"

You already have two tools to answer with: the spreadsheet (chapter 2) and the SQL language (chapter 3). This chapter adds the third, the one that saves the most time when an analysis **repeats** or **grows**: a programming language designed for data. Analysts commonly use two of them: **Python**, with the **pandas** library, and **R**, with the set of packages called the **tidyverse**. We learn both side by side, on the same problem, and end up with the same numbers.

## The path through this chapter

- **4.1 pandas fundamentals**: a data table in Python (the *DataFrame*), how to read it, select from it, filter it, and add to it.
- **4.2 tidyverse fundamentals**: the same operations in R, with the `dplyr` verbs and the `|>` pipe.
- **4.3 Read, filter, group, reshape**: a messy register export put back in order, aggregates, joins, cross-tabulations, and finally the owner's **Monday table**.
- **4.4 Analysis notebooks**: a document that mixes text, code, and results, and the precautions that make it reproducible.
- **4.5 ➕ R: ggplot2 and Shiny**: the grammar of graphics and an interactive application.
- **4.6 ➕ Python: NumPy, polars, reports with Jupyter**: the computing engine under pandas, a faster alternative, and automatic reports.

> 🧭 **Core path.** Sections 4.1 to 4.4 are enough for the rest of the volume. Sections 4.5 and 4.6, marked ➕, widen the toolbox: read them when the need arises.

## Why a language, when Excel and SQL exist?

A spreadsheet is excellent for looking at data, trying out an idea, or producing a table that someone else will edit. SQL is excellent for querying **large volumes** stored in a database. A programming language brings three more things.

- **Effortless repetition.** A program is a written recipe: you run it again the following Monday, or on another file, without redoing the steps. A mistake corrected in the recipe is corrected for good.
- **Traceability.** The program **says** what was done, line by line: which file was read, which rows were dropped, which columns were computed. A colleague, or you in six months, can reread it and challenge it. A click in a menu leaves no trace.
- **Range.** Cleaning text, fitting a model, drawing a hundred charts, reading ten files at once: what is tedious in a spreadsheet takes a few lines.

The price is a first step up: you have to learn a syntax. This chapter makes that step as gentle as possible, by teaching only the part of the language that an analyst uses to **work with tables**. It does not replace a programming course, and does not try to.

## Python or R?

The question always comes up, and the honest answer is: **both do the job very well**, and the difference has more to do with the habits of the people around you than with what the languages can do.

| | Python (pandas) | R (tidyverse) |
|---|---|---|
| Origin | a general-purpose language that became a data language | a language designed by statisticians |
| Strengths | one language for analysis, automation, the web, and machine learning | statistics, charts (`ggplot2`), reports, very readable chains of steps |
| Syntax for working with a table | **methods** chained with dots: `table.query(...).groupby(...)` | **verbs** linked by a pipe: `filter(...)`, `group_by(...)`, `summarise(...)` |
| Where you will meet it | data teams, IT, industry | research, health, surveys, official statistics |

In an analyst job, you will meet both. Being able to read one while you write the other is a real advantage, and the concepts are the same: **select, filter, compute, group, join, reshape**. You will see that once you understand an operation in one language, you find it again in the other within minutes.

## How to read the code blocks in this chapter

Each idea is shown **twice**: a Python block (with pandas), then an R block (with the tidyverse). The two blocks answer the same question, and **their results agree**: this is the **cross-check**, an analyst's reflex that we practice throughout the volume. When two independent tools give the same number, you have a good reason to trust it; when they differ, you have found something to understand. So that this comparison is more than a claim, a hidden block really makes it, and the book prints the verdict: "identical to the pandas result: TRUE".

Here is a first illustration, before we go into detail: the 2025 revenue, computed by each language. Python reads two files, links them by order number, and adds up the year's amounts.

```python hide
import os, sys
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
import tools_ch04 as T

pd.set_option("display.width", 100)
pd.set_option("display.max_columns", 12)
T.open_bridge()
```

```r hide
options(tidyverse.quiet = TRUE, width = 100, pillar.width = 100)
library(tidyverse)
bridge <- function(name) read_csv(file.path(Sys.getenv("CH4_TMP"), paste0(name, ".csv")), show_col_types = FALSE)
check <- function(r, name, nd = 1) {
  p <- as.data.frame(bridge(name)); r <- as.data.frame(r)
  ok <- identical(dim(r), dim(p)) && all(mapply(function(a, b) {
    if (is.numeric(a) && is.numeric(b)) isTRUE(all.equal(round(a, nd), round(b, nd), tolerance = 1e-6)) else identical(as.character(a), as.character(b))
  }, r, p))
  cat("identical to the pandas result:", ok, "\n")
  invisible(ok)
}
```

```python
lines = pd.read_csv("data/order_lines.csv")
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
sales = lines.merge(orders, on="order_id")
revenue_2025 = sales.loc[sales["order_date"].dt.year == 2025, "amount"].sum()
print(round(revenue_2025, 2))
```
<!--output-->
```text
1324763.72
```

R does the same thing, with a `|>` pipe that reads "and then": read the two files, link them, keep 2025, add up.

```r
sales <- read_csv("data/order_lines.csv", show_col_types = FALSE) |>
  left_join(read_csv("data/orders.csv", show_col_types = FALSE), by = "order_id")
revenue <- sales |> filter(year(order_date) == 2025) |> summarise(revenue = sum(amount)) |> pull(revenue)
cat(sprintf("%.2f", revenue), "\n")
```
<!--output-->
```text
1324763.72 
```

```python hide
T.bridge_write(pd.DataFrame({"revenue": [round(revenue_2025, 2)]}), "revenue_2025")
```

```r hide-code
check(tibble(revenue = round(revenue, 2)), "revenue_2025", nd = 2)
```
<!--output-->
```text
identical to the pandas result: TRUE 
```

Both languages give the same revenue for 2025, to the cent. This small program already contains the essence of the chapter: read, link, filter, add up. What remains is to **understand each step** and to know how to chain them.

> 📦 **The data for this chapter.** They come from the shop, which is **simulated** (the data are fictional, generated with fixed seeds): `customers.csv` (6,000 customers), `products.csv` (120 products), `orders.csv` (36,395 orders from 2023 to 2025), `order_lines.csv` (one row per product ordered, with the quantity, the price, and the discount), `returns.csv`, `daily_activity.csv` (one row per day: orders, revenue, weather, promotion), and `register_export_raw.csv`, a **messy** cash register export that we will put back in order in 4.3. The files are in the `data/` folder; the full description is at the beginning of the volume.
