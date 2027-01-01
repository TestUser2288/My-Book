## 4.2 tidyverse fundamentals

The **tidyverse** is a set of R packages that share one philosophy: tidy tables (one row per observation, one column per variable) and simple **verbs**, which read like sentences and are linked by a **pipe**. This section repeats, in R, the operations of section 4.1, on the same data and with the same results.

### 4.2.1 R, packages, and the pipe

Like Python, R is a language in which you store values under names. Two differences stand out right away: assignment is written with an arrow `<-` (`x <- 5`), and positions **start at 1** (the first item of a list is number 1, not number 0). The basic structures are **vectors** (`c(...)`, whose elements can have names) and **functions**.

```r
channels <- c("Shop", "Website", "Social")
discounts <- c(SALE = 0.20, HELLO = 0.10, LOYALTY = 0.05)
discounted_price <- function(price, code) price * (1 - ifelse(code %in% names(discounts), discounts[code], 0))
cat(channels[1], length(channels), discounts["SALE"], "\n")
cat(round(discounted_price(49.9, "LOYALTY"), 2), round(discounted_price(49.9, "NONE"), 2), "\n")
```
<!--output-->
```text
Shop 3 0.2 
47.4 49.9 
```

We get exactly the values of the Python program in 4.1.1 (the `ifelse` function plays the part of `get` with a default value). For the rest, R comes with **packages** that you install once (`install.packages("tidyverse")`) and load in each session with `library`. The `tidyverse` package loads several at once: `readr` to read files, `dplyr` to work with tables, `tidyr` to reshape them, `ggplot2` for charts, `stringr` for text, `lubridate` for dates, `forcats` for categories.

```r
library(tidyverse)
orders <- read_csv("data/orders.csv", show_col_types = FALSE)
orders |> head(3)
```
<!--output-->
```text
# A tibble: 3 × 7
  order_id order_date order_time customer_id channel delivery_mode promo_code
     <dbl> <date>     <time>           <dbl> <chr>   <chr>         <chr>     
1        1 2023-01-01 15:35             2637 Website Home delivery <NA>      
2        2 2023-01-01 16:32               96 Shop    Store pickup  <NA>      
3        3 2023-01-01 18:07             3490 Shop    Store pickup  <NA>      
```

(This book does not reproduce the messages printed when packages load.) An R table is called a **tibble**: a data frame with a more readable display, which shows the type of each column under its name (`<dbl>` for a decimal number, `<chr>` for text, `<date>` for a date) and prints only what fits on the screen. Two remarks on this result. First, **`readr` recognizes dates in ISO format** (`2023-01-01`) as it reads them, whereas pandas needs `parse_dates`. Second, the row numbers of a tibble are only a display: the table has no "index" like the pandas one.

The **pipe** `|>` is R's central tool for analysis. It takes what is on its left and passes it as the first argument to the function on its right: `orders |> head(3)` is equivalent to `head(orders, 3)`. A chain of verbs then reads from top to bottom, **"and then"**: "take the orders, **and then** keep those of 2025, **and then** group by channel…".

### 4.2.2 Reading with readr

`read_csv` reads a file separated by commas; `read_csv2` reads a file made with European settings (semicolon separator, decimal comma). For finer control, the `locale` argument sets the decimal mark and the encoding, and `col_types` forces the column types. Let us load all the tables of the chapter, then take a look with `glimpse`, the equivalent of `dtypes` plus a few values.

```r
lines <- read_csv("data/order_lines.csv", show_col_types = FALSE)
products <- read_csv("data/products.csv", show_col_types = FALSE)
customers <- read_csv("data/customers.csv", show_col_types = FALSE)
returns <- read_csv("data/returns.csv", show_col_types = FALSE)
days <- read_csv("data/daily_activity.csv", show_col_types = FALSE)
cat(nrow(orders), nrow(lines), nrow(customers), nrow(returns), "\n")
glimpse(orders)
```
<!--output-->
```text
36395 83905 6000 5002 
Rows: 36,395
Columns: 7
$ order_id      <dbl> 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 2…
$ order_date    <date> 2023-01-01, 2023-01-01, 2023-01-01, 2023-01-01, 2023-01-01, 2023-01-01, 202…
$ order_time    <time> 15:35:00, 16:32:00, 18:07:00, 17:10:00, 12:00:00, 19:32:00, 18:10:00, 15:52…
$ customer_id   <dbl> 2637, 96, 3490, 743, 2931, 3017, 1418, 1038, 2689, 995, 3722, 4054, 495, 654…
$ channel       <chr> "Website", "Shop", "Shop", "Shop", "Shop", "Shop", "Shop", "Shop", "Website"…
$ delivery_mode <chr> "Home delivery", "Store pickup", "Store pickup", "Store pickup", "Store pick…
$ promo_code    <chr> NA, NA, NA, NA, NA, NA, "LOYALTY", NA, "LOYALTY", NA, NA, "SALE", NA, NA, NA…
```

The four row counts are the ones pandas gave in 4.1.3. The `glimpse` summary lists each column with its type and its first values: this is the "look at your data" reflex that comes before anything else.

```python hide
T.bridge_write(pd.DataFrame({"n": [len(orders), len(lines), len(customers), len(returns)]}), "dims")
T.bridge_write(pd.DataFrame({"n": [n_query, int(n_isin), int(n_nov)]}), "counts")
T.bridge_write(promo_share.reset_index().rename(columns={"with_code": "promo_share"}), "promo_share")
```

```r hide-code
check(tibble(n = c(nrow(orders), nrow(lines), nrow(customers), nrow(returns))), "dims", nd = 0)
```
<!--output-->
```text
identical to the pandas result: TRUE 
```

### 4.2.3 The dplyr verbs

Five verbs cover most of the daily work on a table, plus `count` and `left_join`.

| Verb | Role | pandas equivalent |
|---|---|---|
| `select()` | choose columns | `df[["a", "b"]]` |
| `filter()` | keep rows | `df[condition]`, `df.query()` |
| `mutate()` | create or change columns | `df.assign()` |
| `arrange()` | sort | `df.sort_values()` |
| `summarise()` with `group_by()` | summarize, by group | `df.groupby().agg()` |
| `count()` | count the rows for each value | `df.value_counts()` |
| `left_join()` | link two tables | `df.merge(how="left")` |

Let us start with `filter`. Conditions separated by a comma must **all** be met (an "and"); `%in%` tests whether a value belongs to a vector, and `between` whether it falls in an interval. Here are the three counts of 4.1.5.

```r
n1 <- orders |> filter(channel == "Website", year(order_date) == 2025, promo_code == "SALE") |> nrow()
n2 <- orders |> filter(channel %in% c("Shop", "Social")) |> nrow()
n3 <- orders |> filter(between(order_date, as.Date("2025-11-01"), as.Date("2025-11-30"))) |> nrow()
cat(n1, n2, n3, "\n")
```
<!--output-->
```text
495 20932 1509 
```

```r hide-code
check(tibble(n = c(n1, n2, n3)), "counts", nd = 0)
```
<!--output-->
```text
identical to the pandas result: TRUE 
```

Three numbers identical to those of pandas (495, 20,932, and 1,509). Note two differences in the writing. R knows that a missing value in a condition gives neither true nor false, and **drops** the row, while pandas treats `NaN == "SALE"` as false: the result is the same. And `mutate` lets a column use the one just created **immediately**, without the `lambda` notation of pandas.

```r
l2 <- lines |> mutate(gross = quantity * unit_price, discount_usd = gross * discount_pct / 100)
cat(round(max(abs(l2$gross - l2$discount_usd - l2$amount)), 2), "\n")
l2 |> arrange(desc(amount)) |> select(line_id, quantity, unit_price, discount_pct, amount) |> head(5)
```
<!--output-->
```text
0.01 
# A tibble: 5 × 5
  line_id quantity unit_price discount_pct amount
    <dbl>    <dbl>      <dbl>        <dbl>  <dbl>
1   64161        4       157.            0   630.
2   68712        4       157.            0   630.
3   70638        4       157.            0   630.
4   78317        4       157.            0   630.
5   10446        4       153.            0   612.
```

A descending sort is written `desc()`, and `select` chooses the columns to display. We find the amounts of 4.1.6 again, but not exactly the same lines: four lines are **tied** at \$629.96 and three at \$611.60, and each tool orders them in its own way, so there is nothing unique about fifth place. (The tibble displays only three significant digits, hence `157.` for 157.49: the **display** is rounded, not the value.) That leaves the pair `group_by` and `summarise`, which reproduces the grouping of 4.1.8: the share of 2025 orders placed with a promo code, by channel.

```r
promo_share_r <- orders |>
  filter(year(order_date) == 2025) |>
  group_by(channel) |>
  summarise(promo_share = round(100 * mean(!is.na(promo_code)), 1))
promo_share_r
```
<!--output-->
```text
# A tibble: 3 × 2
  channel promo_share
  <chr>         <dbl>
1 Shop           15.1
2 Social         15  
3 Website        15.8
```

```r hide-code
check(promo_share_r, "promo_share", nd = 1)
```
<!--output-->
```text
identical to the pandas result: TRUE 
```

The `!` means "not": `!is.na(promo_code)` is true when a code exists, and the mean of true and false values is the proportion of true ones, as in Python. Finally, the verb `count` counts the rows for each value; it is the short version of `group_by` followed by `summarise(n = n())`.

```r
orders |> count(channel, sort = TRUE)
```
<!--output-->
```text
# A tibble: 3 × 2
  channel     n
  <chr>   <int>
1 Shop    16975
2 Website 15463
3 Social   3957
```

### 4.2.4 Dates, text, and categories: lubridate, stringr, forcats

Three tidyverse packages make common operations on dates, text, and categories more pleasant. **lubridate** extracts the parts of a date (`year`, `month`, `isoweek`) and rounds a date down to the start of its month (`floor_date`). **stringr** works on text (`str_to_title`, `str_detect`, `str_replace`). **forcats** orders and groups categories (`fct_infreq` ranks them by frequency).

```r
orders |> mutate(month = floor_date(order_date, "month")) |> count(month) |> head(3)
str_to_title(c("ÉTAGÈRE RUSTIC", "rug nordic"))
levels(fct_infreq(orders$promo_code))
```
<!--output-->
```text
# A tibble: 3 × 2
  month          n
  <date>     <int>
1 2023-01-01   785
2 2023-02-01   642
3 2023-03-01   801
[1] "Étagère Rustic" "Rug Nordic"    
[1] "SALE"    "LOYALTY" "HELLO"  
```

The first result gives the number of orders in the first three months; the second restores capital initials (and handles accented letters correctly); the third lists the promo codes from the most to the least frequent. In Python, the same operations are `dt.to_period("M")`, `str.title()`, and `value_counts()`: the logic is the same, only the syntax differs.

### 4.2.5 pandas and tidyverse equivalents

Once you understand the logic, moving from one language to the other is a matter of translation. The following table serves as a cheat sheet.

| Operation | pandas (Python) | tidyverse (R) |
|---|---|---|
| Read a CSV | `pd.read_csv("f.csv")` | `read_csv("f.csv")` |
| See the structure | `df.dtypes`, `df.head()` | `glimpse(df)`, `head(df)` |
| Choose columns | `df[["a", "b"]]` | `select(df, a, b)` |
| Filter | `df[df["a"] > 3]`, `df.query("a > 3")` | `filter(df, a > 3)` |
| Create a column | `df.assign(c=lambda d: d.a * 2)` | `mutate(df, c = a * 2)` |
| Sort | `df.sort_values("a", ascending=False)` | `arrange(df, desc(a))` |
| Summarize by group | `df.groupby("g").agg(m=("a", "mean"))` | `group_by(df, g)` then `summarise(m = mean(a))` |
| Count | `df["g"].value_counts()` | `count(df, g)` |
| Join | `df.merge(t, on="k", how="left")` | `left_join(df, t, by = "k")` |
| Missing? | `df["a"].isna()` | `is.na(df$a)` |
| Wide to long | `df.melt(...)` | `pivot_longer(df, ...)` |
| Long to wide | `df.pivot_table(...)` | `pivot_wider(df, ...)` |

### 4.2.6 What surprises you when you switch from one to the other

Three differences cause most translation errors. The first, which we have already seen: Python counts positions **from zero**, R **from one**. The second: **assignment** is written `=` in Python and `<-` in R, where `=` is mostly used to name the arguments of a function; the **equality** test, on the other hand, is written `==` in both languages. The third is sneakier: the **default** treatment of missing values.

```python
x = pd.Series([1.0, 2.0, np.nan])
print(x.sum(), x.mean())
```
<!--output-->
```text
3.0 1.5
```

```r
x <- c(1, 2, NA)
sum(x); mean(x); mean(x, na.rm = TRUE)
```
<!--output-->
```text
[1] NA
[1] NA
[1] 1.5
```

Python (pandas) **ignores** missing values and returns 3 for the sum and 1.5 for the mean. R **propagates** the missing value: the sum of a vector that contains an `NA` is `NA`, so you have to write `na.rm = TRUE` to ignore it. Neither choice is wrong, but they lead to opposite bugs: in pandas, you forget that a calculation left out some rows; in R, you notice right away that an `NA` is lying around. The lesson applies everywhere: **always count your missing values before you calculate**.

> ✅ **Key takeaways.** The tidyverse organizes its verbs by function: `select` (columns), `filter` (rows), `mutate` (calculations), `arrange` (sorting), `group_by` + `summarise` (summaries), `count`, `left_join`; the `|>` pipe links them, like the dots of pandas method chaining. The results are those of pandas, only the syntax changes; the pitfalls are indexing (from 1) and missing values (propagated by default).

> 📒 **Practice.** Workbook, chapter 4: application 4.3, exercise 4.6.
