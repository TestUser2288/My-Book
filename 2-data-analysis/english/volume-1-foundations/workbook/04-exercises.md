# Chapter 4: Python and R for Analysis — exercises and applications

> 🧭 **How to use this chapter.** The **applications** are small guided studies on the shop's data: read the question, try it, then compare with the code and the reading we suggest. The **exercises** (⭐ easy, ⭐⭐ medium, ⭐⭐⭐ hard) each refer to a section of the book; their **solutions** are at the end. Each block of code is short and can be run as it is. Everything is **simulated**: the shop does not exist. The chapter is **self-contained**: it reloads its data and libraries.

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
options(tidyverse.quiet = TRUE, width = 100, pillar.width = 100, pillar.sigfig = 7)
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

## Applications

### Application 4.1 — First contact with the orders (sections 4.1.2 to 4.1.4)

**Goal.** Read a table with pandas, look at it, slice it. **Question.** What period do the orders cover, how many different customers placed an order, and how many orders are there per year?

**Step 1: read and look.** We read `orders.csv`, specifying the date column.

```python
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
print(orders.shape)
print(orders["order_date"].min().date(), orders["order_date"].max().date())
print(orders["customer_id"].nunique())
```
<!--output-->
```text
(36395, 7)
2023-01-01 2025-12-31
4806
```

**Step 2: count by year.** We extract the year from the date with `dt.year`, then count and sort by year.

```python
print(orders["order_date"].dt.year.value_counts().sort_index())
```
<!--output-->
```text
order_date
2023    11418
2024    12031
2025    12946
Name: count, dtype: int64
```

**Step 3: select.** The first three website orders, with only three columns.

```python
print(orders.loc[orders["channel"] == "Website", ["order_id", "order_date", "promo_code"]].head(3))
```
<!--output-->
```text
    order_id order_date promo_code
0          1 2023-01-01        NaN
8          9 2023-01-01    LOYALTY
10        11 2023-01-01        NaN
```

**Reading the result.** The table has 36,395 orders, from January 1, 2023 to December 31, 2025, placed by 4,806 different customers (out of 6,000 signed up: not all of them ordered during the period). The number of orders per year goes from 11,418 to 12,031, then 12,946, or about +5% then +8%. The row numbers 0, 8, and 10 shown to the left of the website orders are a reminder that `.loc` keeps the **labels** of the original table.

### Application 4.2 — Returns (sections 4.1.5 to 4.1.7)

**Goal.** Filter, count, spot missing values. **Question.** What are the reasons for returns, and how many returns reach \$100?

**Step 1: read and summarize.** `describe` gives the statistics of the refund amount column.

```python
returns = pd.read_csv("data/returns.csv", parse_dates=["return_date"])
print(returns["refund_amount"].describe().round(1))
print(returns.isna().sum().sum())
```
<!--output-->
```text
count    5002.0
mean       44.2
std        39.9
min         2.3
25%        18.9
50%        32.9
75%        56.6
max       472.5
Name: refund_amount, dtype: float64
0
```

**Step 2: the reasons.** The proportion of each reason, as a percentage.

```python
print((returns["reason"].value_counts(normalize=True) * 100).round(1))
```
<!--output-->
```text
reason
Wrong item        31.4
Changed mind      30.3
Defect            18.2
Late delivery     12.1
Another reason     8.0
Name: proportion, dtype: float64
```

**Step 3: filter.** Returns of \$100 or more, then those of \$100 or more **and** caused by a defect.

```python
large = returns[returns["refund_amount"] >= 100]
print(len(large), len(large[large["reason"] == "Defect"]))
```
<!--output-->
```text
437 83
```

**Reading the result.** The 5,002 returns have no missing values. A return refunds \$44.20 on average, but the **median** is \$32.90 and the maximum \$472.50: a few large refunds pull the mean upward (the sign of a skewed distribution, seen in 1.1). "Wrong item" (31.4%) and "Changed mind" (30.3%) account for six returns out of ten; product defects make up only 18.2%. In all, 437 returns reach or exceed \$100, 83 of them because of a defect.

### Application 4.3 — The same work in R (section 4.2)

**Goal.** Translate applications 4.1 and 4.2 into the tidyverse, and check that the numbers agree. **Step 1: the orders.** The number of rows, the number of distinct customers, the orders per year.

```r
orders <- read_csv("data/orders.csv", show_col_types = FALSE)
cat(nrow(orders), n_distinct(orders$customer_id), "\n")
by_year <- orders |> count(year = year(order_date))
by_year
```
<!--output-->
```text
36395 4806 
# A tibble: 3 × 2
   year     n
  <dbl> <int>
1  2023 11418
2  2024 12031
3  2025 12946
```

**Step 2: the returns.** The reasons as percentages, and the number of returns of at least \$100.

```r
returns <- read_csv("data/returns.csv", show_col_types = FALSE)
reasons <- returns |> count(reason, sort = TRUE) |> mutate(pct = round(100 * n / sum(n), 1))
reasons
cat(sum(returns$refund_amount >= 100), "\n")
```
<!--output-->
```text
# A tibble: 5 × 3
  reason             n   pct
  <chr>          <int> <dbl>
1 Wrong item      1571  31.4
2 Changed mind    1518  30.3
3 Defect           908  18.2
4 Late delivery    605  12.1
5 Another reason   400   8  
437 
```

**Step 3: check.** Do the two languages give the same counts? The hidden block writes the pandas results and compares them; its verdict appears below.

```python hide
T.bridge_write(orders["order_date"].dt.year.value_counts().sort_index().rename_axis("year").reset_index(name="n"), "by_year")
T.bridge_write(pd.DataFrame({"n": [len(large)]}), "large")
```

```r hide-code
check(by_year, "by_year", nd = 0)
check(tibble(n = sum(returns$refund_amount >= 100)), "large", nd = 0)
```
<!--output-->
```text
identical to the pandas result: TRUE 
identical to the pandas result: TRUE 
```

**Reading the result.** The two languages give the same counts (36,395 rows, 4,806 customers, the same numbers per year, 437 returns of at least \$100). Note two differences in form: `count(year = year(order_date))` creates the variable **inside** `count`, and R calls the column of counts `n`.

### Application 4.4 — Putting the register export back in order (section 4.3.1)

**Goal.** Turn a file made to be read by a human into a usable table, and **reconcile** it. **Question.** What is the week's revenue by category, and what are the five best-selling items?

**Step 1: read, skipping the titles.** Everything is read as text (the stray lines prevent any conversion).

```python
raw = pd.read_csv("data/register_export_raw.csv", sep=";", encoding="cp1252", skiprows=3)
print(raw.shape)
```
<!--output-->
```text
(285, 8)
```

**Step 2: remove the stray lines and convert.**

```python
register = raw[raw["Ticket no."].notna() & (raw["Ticket no."] != "Ticket no.")].copy()
register["Date"] = pd.to_datetime(register["Date"], format="%d/%m/%Y")
for col in ["Qty", "Unit price", "Amount"]:
    register[col] = pd.to_numeric(register[col].str.replace(",", "."))
register["Amount"] = register["Amount"].fillna((register["Qty"] * register["Unit price"]).round(2))
register["Category"] = register["Category"].str.capitalize()
register["Item"] = register["Item"].str.capitalize()
print(len(register), round(register["Amount"].sum(), 2))
```
<!--output-->
```text
280 11564.09
```

**Step 3: answer the question.**

```python
print(register.groupby("Category")["Amount"].sum().round(2).sort_values(ascending=False))
print(register.groupby("Item")["Qty"].sum().sort_values(ascending=False).head(5))
```
<!--output-->
```text
Category
Home          3033.93
Décor         2882.50
Cookware      2441.00
Garden        1482.25
Bath          1114.11
Stationery     610.30
Name: Amount, dtype: float64
Item
Candle nordic     16
Bath oil matte    15
Frame modern      11
Bowl modern       11
Lamp modern       11
Name: Qty, dtype: int64
```

**Step 4: reconcile.** The file's total is \$11,561.47: where does the gap come from?

```python
file_total = float(raw.iloc[-1]["Amount"].replace(",", "."))
print(round(register["Amount"].sum() - file_total, 2))
```
<!--output-->
```text
2.62
```

**Reading the result.** On the 280 sales kept, the rebuilt revenue is \$11,564.09, which is \$2.62 more than the file's total: this is the 5% discount on a line whose amount was missing (see 4.3.1). By category, home products come first (\$3,033.93), ahead of décor (\$2,882.50) and cookware (\$2,441.00); stationery comes last (\$610.30). The best-selling item is the nordic candle (16 units), ahead of the matte bath oil (15).

### Application 4.5 — Joins and margin by product (sections 4.3.2 and 4.3.3)

**Goal.** Link three tables and compute margins. **Question.** Which five product names bring in the largest total **margin**, and does the margin rate depend on the channel?

**Step 1: build the sales table.** Lines, orders, and products, with `validate` to guarantee that no row is multiplied.

```python
lines = pd.read_csv("data/order_lines.csv")
products = pd.read_csv("data/products.csv")
sales = (lines.merge(orders, on="order_id", validate="m:1")
              .merge(products[["product_id", "product_name", "category", "purchase_cost"]], on="product_id", validate="m:1"))
print(len(lines), len(sales))
```
<!--output-->
```text
83905 83905
```

**Step 2: the margin of each line.** Margin = amount paid − quantity × purchase cost.

```python
sales["margin"] = sales["amount"] - sales["quantity"] * sales["purchase_cost"]
top = sales.groupby("product_name")["margin"].sum().sort_values(ascending=False).head(5)
print(top.round(0))
```
<!--output-->
```text
product_name
Deck chair nordic    96041.0
Planter modern       73806.0
Figurine rustic      68237.0
Lantern matte        59265.0
Lamp modern          58435.0
Name: margin, dtype: float64
```

**Step 3: the margin by channel.**

```python
by_channel = sales.groupby("channel")[["margin", "amount"]].sum()
print((by_channel["margin"] / by_channel["amount"] * 100).round(1))
```
<!--output-->
```text
channel
Shop       47.4
Social     47.3
Website    47.4
dtype: float64
```

**Reading the result.** The join keeps the 83,905 rows: none was multiplied. The five product names with the largest total margin are the nordic deck chair (\$96,041), the modern planter (\$73,806), the rustic figurine (\$68,237), the matte lantern (\$59,265), and the modern lamp (\$58,435); three of them are garden items. Be careful: the catalog has 120 products for 60 names, so each total combines **two** products with the same name; to rank the products themselves, you would group by `product_id`. The **margin rate** (margin divided by the amount) is the same in all three channels (47.3% to 47.4%): the channel changes the volume, not the rate.

### Application 4.6 — Reshaping: each channel's revenue, month by month (section 4.3.4)

**Goal.** Go from long to wide format and back, then compute a share. **Question.** What share of 2025 monthly revenue does the website represent, and in which month is it highest?

**Step 1: the wide format.** A month × channel table for 2025.

```python
s25 = sales[sales["order_date"].dt.year == 2025].assign(month=lambda d: d["order_date"].dt.month)
wide = s25.pivot_table(index="month", columns="channel", values="amount", aggfunc="sum").round(0)
print(wide.head(3))
```
<!--output-->
```text
channel     Shop  Social  Website
month                            
1        38882.0  8938.0  41358.0
2        33079.0  5479.0  34084.0
3        39039.0  8440.0  42308.0
```

**Step 2: the website's share.**

```python
website_share = (wide["Website"] / wide.sum(axis=1) * 100).round(1)
print(website_share.idxmax(), website_share.max(), website_share.idxmin(), website_share.min())
```
<!--output-->
```text
9 49.0 8 41.5
```

**Step 3: back to long format**, as a chart would require.

```python
long = wide.reset_index().melt(id_vars="month", var_name="channel", value_name="revenue")
print(long.shape)
print(long.head(2))
```
<!--output-->
```text
(36, 3)
   month channel  revenue
0      1    Shop  38882.0
1      2    Shop  33079.0
```

**Step 4: in R**, with `pivot_wider` then `pivot_longer`.

```r
sales_r <- read_csv("data/order_lines.csv", show_col_types = FALSE) |>
  left_join(read_csv("data/orders.csv", show_col_types = FALSE), by = "order_id")
wide_r <- sales_r |> filter(year(order_date) == 2025) |> group_by(month = month(order_date), channel) |>
  summarise(revenue = round(sum(amount)), .groups = "drop") |> pivot_wider(names_from = channel, values_from = revenue)
long_r <- pivot_longer(wide_r, -month, names_to = "channel", values_to = "revenue")
cat(dim(long_r), "\n")
```
<!--output-->
```text
36 3 
```

```python hide
T.bridge_write(wide.reset_index(), "wide_months")
```

```r hide-code
check(wide_r, "wide_months", nd = 0)
```
<!--output-->
```text
identical to the pandas result: TRUE 
```

**Reading the result.** In January 2025, the shop brings in \$38,882, social media \$8,938, and the website \$41,358. The website's share is highest in September (49.0%) and lowest in August (41.5%). The long format has 36 rows (12 months × 3 channels), and the R version, with `pivot_wider` then `pivot_longer`, gives an identical table.

### Application 4.7 — The Monday table, as a function (sections 4.3.5 and 4.3.6)

**Goal.** Write a function that, from **today's date**, produces the table for the week **that has just ended**, and that refuses to answer if the week is not complete. **Question.** What does it return on Monday, November 10, 2025? And on Monday, January 5, 2026?

**Step 1: sales by ISO week.**

```python
iso = sales["order_date"].dt.isocalendar()
sales = sales.assign(iso_year=iso["year"].astype(int), week=iso["week"].astype(int))
weekly = sales.groupby(["iso_year", "week", "channel"], as_index=False)["amount"].sum()
```

**Step 2: the completed week, for a given date.** We go back seven days, read the ISO year and week, and check that the data run through the Sunday.

```python
def completed_week(date):
    d = pd.Timestamp(date) - pd.Timedelta(days=7)
    iso = d.isocalendar()
    sunday = d + pd.Timedelta(days=6 - d.weekday())
    if sales["order_date"].max() < sunday:
        raise ValueError(f"week {iso.year}-W{iso.week:02d} incomplete: the data stop on {sales['order_date'].max().date()}")
    return int(iso.year), int(iso.week)
```

**Step 3: the table.** We reuse the book's `monday_table` function (4.3.6), repeated here.

```python
def monday_table(week, year):
    cur = weekly[(weekly.iso_year == year) & (weekly.week == week)].set_index("channel")["amount"]
    pre = weekly[(weekly.iso_year == year - 1) & (weekly.week == week)].set_index("channel")["amount"]
    t = pd.DataFrame({"this_week": cur, "same_week_last_year": pre})
    t.loc["Total"] = t.sum()
    t["change_pct"] = (t["this_week"] / t["same_week_last_year"] - 1) * 100
    return t.round(1)

year, week = completed_week("2025-11-10")
print(year, week)
print(monday_table(week, year))
```
<!--output-->
```text
2025 45
         this_week  same_week_last_year  change_pct
channel                                            
Shop       11561.5              12783.9        -9.6
Social      4581.9               2856.3        60.4
Website    14096.7              12089.2        16.6
Total      30240.0              27729.4         9.1
```

**Step 4: the edge case.**

```python
try:
    completed_week("2026-01-05")
except ValueError as e:
    print("refused:", e)
```
<!--output-->
```text
refused: week 2026-W01 incomplete: the data stop on 2025-12-31
```

**Reading the result.** On Monday, November 10, 2025, the function returns week 45 of 2025 and the same table as the book's. On Monday, January 5, 2026, it **refuses**: ISO week 2026-W01, from December 29 to January 4, is known only up to December 31. A function that refuses is better than a function that delivers, without saying so, a table based on an incomplete week.

### Application 4.8 — A reproducible notebook (section 4.4)

**Goal.** Build a notebook with a program, run it in a fresh kernel, check that it reproduces itself, then introduce a hidden state and detect it. **Question.** Does the "orders by channel" notebook give the same result twice in a row?

**Step 1: the cells.**

```python
cells = [
    ("md", "# Orders by channel"),
    ("code", "import pandas as pd\no = pd.read_csv('data/orders.csv')"),
    ("code", "res = o['channel'].value_counts().sort_index()\nprint(res.to_dict())"),
]
```

**Step 2: run twice, compare.**

```python
nb_a, err_a = T.run_notebook(cells, os.getcwd())
nb_b, err_b = T.run_notebook(cells, os.getcwd())
print(T.text_outputs(nb_a)[-1])
print(T.text_outputs(nb_a) == T.text_outputs(nb_b), err_a, err_b)
```
<!--output-->
```text
{'Shop': 16975, 'Social': 3957, 'Website': 15463}
True None None
```

**Step 3: a hidden state.** We add a cell that uses a variable defined **further down**. Run from top to bottom in a fresh kernel, it fails.

```python
cells_bug = cells[:2] + [("code", "print(len(o) * factor)"), ("code", "factor = 2")]
_, error = T.run_notebook(cells_bug, os.getcwd())
print(error)
```
<!--output-->
```text
NameError: name 'factor' is not defined
```

**Reading the result.** The notebook gives the same result twice (16,975 orders in the shop, 3,957 on social media, 15,463 on the website) and without an error: this is the basic reproducibility test. The version in which the variable is defined **after** it is used fails with a `NameError` in a fresh kernel. In a session where the last cell had already been run, the error would have gone unnoticed: this is the hidden state of 4.4.2.

### Application 4.9 — A chart with ggplot2 (section 4.5)

**Goal.** Produce a readable chart with three layers. **Question.** How does weekly revenue in 2025 compare with 2024, channel by channel?

**Step 1: prepare the data (long format).**

```r
by_week <- sales_r |> mutate(iso_year = isoyear(order_date), week = isoweek(order_date)) |>
  filter(iso_year %in% c(2024, 2025), week <= 52) |>
  group_by(iso_year, week, channel) |> summarise(revenue = sum(amount) / 1000, .groups = "drop")
cat(nrow(by_week), "\n")
```
<!--output-->
```text
312 
```

**Step 2: the chart.** One facet per channel, one color per year.

```r
g <- ggplot(by_week, aes(x = week, y = revenue, color = factor(iso_year))) +
  geom_line(linewidth = 0.8) +
  facet_wrap(~channel, ncol = 1, scales = "free_y") +
  scale_color_manual(values = c("2024" = "#898781", "2025" = "#2a78d6")) +
  labs(x = "ISO week", y = "$ thousand", color = NULL) +
  theme_minimal(base_size = 10) + theme(legend.position = "top")
ggsave("figures/ch04-c-weekly.png", g, width = 7.5, height = 5.2, dpi = 200)
```

![Weekly revenue by channel (in thousands of dollars), 2025 against 2024. Note that the vertical scale differs from one facet to another.](figures/ch04-c-weekly.png)

**Step 3: count the winning weeks.** In how many weeks out of 52 is 2025 ahead of 2024, channel by channel?

```r
by_week |> pivot_wider(names_from = iso_year, values_from = revenue) |>
  group_by(channel) |> summarise(weeks_2025_ahead = sum(`2025` > `2024`))
```
<!--output-->
```text
# A tibble: 3 × 2
  channel weeks_2025_ahead
  <chr>              <int>
1 Shop                  22
2 Social                28
3 Website               44
```

**Reading the result.** The year 2025 is ahead of 2024 in 44 weeks out of 52 on the website, 28 on social media, and only 22 in the shop: week by week, we find the annual diagnosis of 4.3.2 again (the website's share rises, the shop's share falls). The vertical scale is free (`scales = "free_y"`): it shows the shape of each curve, but you must not compare the height of one facet with that of another.

### Application 4.10 — polars and NumPy (section 4.6)

**Goal.** Redo one calculation with polars (in lazy mode) and another with NumPy, and compare them with pandas. **Question.** How many orders fall in each amount band (under \$50, \$50 to \$150, over \$150)?

**Step 1: with polars, in lazy mode.**

```python
import polars as pl
pl.Config.set_tbl_formatting("MARKDOWN")
pl.Config.set_tbl_hide_dataframe_shape(True)
order_values_pl = (pl.scan_csv("data/order_lines.csv").group_by("order_id").agg(order_value=pl.col("amount").sum())
                   .with_columns(band=pl.when(pl.col("order_value") < 50).then(pl.lit("1: under $50"))
                                 .when(pl.col("order_value") <= 150).then(pl.lit("2: $50 to $150")).otherwise(pl.lit("3: over $150")))
                   .group_by("band").agg(orders=pl.len()).sort("band").collect())
print(order_values_pl)
```
<!--output-->
```text
| band           | orders |
| ---            | ---    |
| str            | u32    |
|----------------|--------|
| 1: under $50   | 10874  |
| 2: $50 to $150 | 17990  |
| 3: over $150   | 7531   |
```

**Step 2: with NumPy and pandas**, using the vectorized "if".

```python
order_value = lines.groupby("order_id")["amount"].sum().to_numpy()
band = np.where(order_value < 50, "1", np.where(order_value <= 150, "2", "3"))
counts = pd.Series(band).value_counts().sort_index()
print(counts.to_dict(), (counts.to_numpy() == order_values_pl["orders"].to_numpy()).all())
```
<!--output-->
```text
{'1': 10874, '2': 17990, '3': 7531} True
```

**Reading the result.** The two calculations give the same counts: 10,874 orders under \$50 (30%), 17,990 from \$50 to \$150 (49%), and 7,531 over \$150 (21%). The lazy mode of polars ran nothing before `collect()`; NumPy's vectorized "if" replaces a loop over 36,395 orders.

## Exercises

### Exercise 4.1 ⭐ — Types and reading (section 4.1.3)

Read `customers.csv` **without**, then **with** the argument `parse_dates=["signup_date"]`. What is the type of `signup_date` in each case? How many customers signed up in 2024? What is the median birth year?

### Exercise 4.2 ⭐ — `.loc` versus `.iloc` (section 4.1.4)

On the `orders` table, how many rows do `orders.loc[0:4]` and `orders.iloc[0:4]` return? Explain the difference. Then filter with `web = orders.loc[orders["channel"] == "Website"]`: what does `web.iloc[0]["order_id"]` return?

### Exercise 4.3 ⭐ — Combined filters (section 4.1.5)

How many orders were placed **on the website**, **in 2024**, with **home delivery** **and** a promo code filled in? Write the filter with Boolean conditions, then with `query`, and check that the two counts are equal.

### Exercise 4.4 ⭐⭐ — Computed columns (section 4.1.6)

In `order_lines.csv`, add the column `discount_usd` (the discount amount of each line, in dollars). What share of the lines has a discount? What is the total amount of the discounts granted over three years?

### Exercise 4.5 ⭐ — Missing values and counts (section 4.1.7)

In `orders`, what proportion of orders has **no** promo code, channel by channel? Replace the missing values with "none" and check that the counts by code add up to the number of orders.

### Exercise 4.6 ⭐ — Translating into the tidyverse (section 4.2)

Write in R, with the pipe: the **three cities** with the most customers who signed up **before 2023** (use `customers.csv`). Then write the pandas version and compare.

### Exercise 4.7 ⭐⭐ — Average order value by channel and by year (section 4.3.2)

Compute the **average order value** (revenue divided by the number of orders) for each channel and each year, then the **change** in the average order value between 2023 and 2025. Has the average order value changed noticeably?

### Exercise 4.8 ⭐⭐ — Return rate by delivery mode (section 4.3.3)

By linking `order_lines`, `orders`, and `returns`, compute the **return rate** (share of lines returned) by **delivery mode**. How do you explain it? Check that the joins did not change the number of rows.

### Exercise 4.9 ⭐⭐ — Wide and long (section 4.3.4)

Build the **category × quarter** table of 2025 revenue (wide format), then its long format, and compute the **share of each quarter** in the annual revenue of each category. Which category is the most concentrated in the fourth quarter?

### Exercise 4.10 ⭐⭐ — Moving average (section 4.3.5)

In `daily_activity.csv`, compute a **28-day** moving average of the number of orders. On what date is it highest? Why does the 7-day moving average give a different date?

### Exercise 4.11 ⭐⭐⭐ — Hidden state (section 4.4)

A notebook contains four cells: (1) `x = 10`, (2) `y = x * 2`, (3) `x = 100`, (4) `print(y)`. What value does the last cell display when the notebook is run **from top to bottom**? And if you run (1), (2), (3), then **run (2) again** before running (4)? Check with `run_notebook`.

### Exercise 4.12 ⭐⭐⭐ — Calendar year versus ISO year (sections 4.3.5 and 4.3.6)

How many orders have an **ISO year different** from their calendar year? Give the dates concerned and their revenue. What would happen if you grouped by (calendar year, ISO week) to build the Monday table?

### Exercise 4.13 ⭐⭐ — polars (section 4.6)

With polars in lazy mode, compute, for each channel, the **number of distinct customers** who placed an order in 2025, and compare with pandas.

## Solutions

### Solution 4.1

```python
cu_text = pd.read_csv("data/customers.csv")
cu_dates = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
print(cu_text["signup_date"].dtype, cu_dates["signup_date"].dtype)
print((cu_dates["signup_date"].dt.year == 2024).sum(), cu_dates["birth_year"].median())
```
<!--output-->
```text
str datetime64[us]
666 1982.0
```

Without `parse_dates`, `signup_date` is text (`str`); with it, it is a date (`datetime64`). 666 customers signed up in 2024: this count is direct with a real date (`dt.year`). The median birth year is 1982, which means a median age of about 43 in 2025.

### Solution 4.2

```python
ords = pd.read_csv("data/orders.csv")
print(len(ords.loc[0:4]), len(ords.iloc[0:4]))
print(ords.loc[ords["channel"] == "Website"].iloc[0]["order_id"])
```
<!--output-->
```text
5 4
1
```

`loc[0:4]` returns **5** rows (labels 0 to 4, end included), `iloc[0:4]` returns **4** (positions 0 to 3, end excluded). The first website order is number 1: `.iloc[0]` counts from the first row **of the filtered result**, not of the original table.

### Solution 4.3

```python
od = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
c1 = od[(od["channel"] == "Website") & (od["order_date"].dt.year == 2024) & (od["delivery_mode"] == "Home delivery") & od["promo_code"].notna()]
c2 = od.query("channel == 'Website' and order_date.dt.year == 2024 and delivery_mode == 'Home delivery' and promo_code.notna()")
print(len(c1), len(c2))
```
<!--output-->
```text
463 463
```

Both versions give 463 orders. The Boolean version is wordier but works everywhere; `query` is more readable when there are many conditions.

### Solution 4.4

```python
ln = pd.read_csv("data/order_lines.csv")
ln["discount_usd"] = ln["quantity"] * ln["unit_price"] * ln["discount_pct"] / 100
print(round((ln["discount_usd"] > 0).mean() * 100, 1), round(ln["discount_usd"].sum(), 2))
```
<!--output-->
```text
15.8 78316.07
```

15.8% of the lines have a discount, for a total of \$78,316.07 over three years, a little more than 2% of revenue (\$3,653,157, seen in 4.6.1).

### Solution 4.5

```python
codes = od["promo_code"].fillna("none")
print((od.assign(without=od["promo_code"].isna()).groupby("channel")["without"].mean() * 100).round(1).to_dict())
print(codes.value_counts().sum() == len(od))
```
<!--output-->
```text
{'Shop': 84.4, 'Social': 83.9, 'Website': 84.1}
True
```

The share of orders without a code is 84.4% in the shop, 83.9% on social media, and 84.1% on the website: it does not depend on the channel. The counts by code do add up to the number of orders (`True`): `fillna` did not lose any row.

### Solution 4.6

```r
cu <- read_csv("data/customers.csv", show_col_types = FALSE)
top_cities <- cu |> filter(signup_date < as.Date("2023-01-01")) |> count(city, sort = TRUE) |> head(3)
top_cities
```
<!--output-->
```text
# A tibble: 3 × 2
  city       n
  <chr>  <int>
1 City A   579
2 City B   497
3 City C   417
```

```python
cu_py = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
print(cu_py[cu_py["signup_date"] < "2023-01-01"]["city"].value_counts().head(3).reset_index())
```
<!--output-->
```text
     city  count
0  City A    579
1  City B    497
2  City C    417
```

```python hide
T.bridge_write(cu_py[cu_py["signup_date"] < "2023-01-01"]["city"].value_counts().head(3).reset_index().rename(columns={"count": "n"}), "top_cities")
```

```r hide-code
check(top_cities, "top_cities", nd = 0)
```
<!--output-->
```text
identical to the pandas result: TRUE 
```

The three cities are City A (579 customers), City B (497), and City C (417), in R as in pandas; only the name of the count column differs (`n` in R, `count` in pandas).

### Solution 4.7

```python
ln2 = pd.read_csv("data/order_lines.csv")
s = ln2.merge(od, on="order_id", validate="m:1").assign(year=lambda d: d["order_date"].dt.year)
t = s.groupby(["channel", "year"]).agg(revenue=("amount", "sum"), n=("order_id", "nunique"))
average_order = (t["revenue"] / t["n"]).unstack().round(1)
print(average_order)
print(((average_order[2025] / average_order[2023] - 1) * 100).round(1).to_dict())
```
<!--output-->
```text
year      2023  2024   2025
channel                    
Shop     100.3  99.4  103.1
Social    99.9  99.0  102.4
Website   98.9  98.3  101.6
{'Shop': 2.8, 'Social': 2.5, 'Website': 2.7}
```

The average order value is about \$98 to \$100 in all three channels in 2023 and 2024, and \$101.60 to \$103.10 in 2025: +2.8% in the shop, +2.5% on social media, +2.7% on the website. The change is modest, and matches the 3% price increase of January 1, 2025 (built-in truth): orders have not changed in nature, prices went up.

### Solution 4.8

```python
rt = pd.read_csv("data/returns.csv")
w = ln2.merge(od[["order_id", "delivery_mode", "channel"]], on="order_id", validate="m:1").assign(returned=lambda d: d["line_id"].isin(rt["line_id"]))
print(len(ln2) == len(w))
print((w.groupby("delivery_mode")["returned"].mean() * 100).round(1).to_dict())
print(pd.crosstab(w["delivery_mode"], w["channel"]).to_string())
print((w.pivot_table(index="delivery_mode", columns="channel", values="returned") * 100).round(1).to_string())
```
<!--output-->
```text
True
{'Home delivery': 8.5, 'Pickup point': 8.7, 'Store pickup': 3.4}
channel         Shop  Social  Website
delivery_mode                        
Home delivery      0    4949    19728
Pickup point       0    3483    13249
Store pickup   39362     639     2495
channel        Shop  Social  Website
delivery_mode                       
Home delivery   NaN     6.5      9.0
Pickup point    NaN     6.9      9.2
Store pickup    3.1     6.9      8.0
```

The number of rows is unchanged (`True`). The return rate is 8.5% for home delivery, 8.7% for pickup points, and 3.4% for store pickup. Be careful not to conclude that store pickup "prevents" returns: store pickup is almost exclusively a purchase **in the shop** (39,362 lines out of 42,496), and it is the **channel** that explains the gap (3.1% in the shop, see 4.3.3). Within a given channel (last table), the delivery modes look alike: from 6.5% to 6.9% on social media, from 8.0% to 9.2% on the website. This is an example of a **composition** effect.

### Solution 4.9

```python
pr = pd.read_csv("data/products.csv")
s25 = s[s["year"] == 2025].merge(pr[["product_id", "category"]], on="product_id", validate="m:1")
s25 = s25.assign(quarter=s25["order_date"].dt.quarter)
wide9 = s25.pivot_table(index="category", columns="quarter", values="amount", aggfunc="sum")
share = (wide9.div(wide9.sum(axis=1), axis=0) * 100).round(1)
print(share)
print(share[4].idxmax(), share[4].max())
```
<!--output-->
```text
quarter        1     2     3     4
category                          
Bath        23.4  22.1  17.7  36.8
Cookware    23.0  22.5  18.1  36.3
Décor       21.3  19.7  17.0  42.0
Garden       8.4  29.0  40.5  22.0
Home        24.0  21.6  17.2  37.2
Stationery  21.6  22.3  20.9  35.2
Décor 42.0
```

```python
long9 = wide9.reset_index().melt(id_vars="category", var_name="quarter", value_name="revenue")
print(long9.shape, long9.groupby("quarter")["revenue"].sum().round(0).to_dict())
```
<!--output-->
```text
(24, 3) {1: 251609.0, 2: 310783.0, 3: 314572.0, 4: 447800.0}
```

Décor is the category most concentrated in the fourth quarter (42.0% of its annual revenue), against 35% to 37% for the other categories except garden; garden is the exception: 40.5% in the third quarter and only 22.0% in the fourth. The long format has 24 rows (6 categories × 4 quarters), and the quarterly totals are \$251,609, \$310,783, \$314,572, and \$447,800.

### Solution 4.10

```python
dy = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
dy["m28"] = dy["order_count"].rolling(28).mean()
dy["m7"] = dy["order_count"].rolling(7).mean()
print(dy.loc[dy["m28"].idxmax(), "date"].date(), round(dy["m28"].max(), 1))
print(dy.loc[dy["m7"].idxmax(), "date"].date(), round(dy["m7"].max(), 1))
```
<!--output-->
```text
2025-12-25 61.4
2025-12-04 64.4
```

The 28-day moving average is highest on December 25, 2025 (61.4 orders per day over the last 28 days), and the 7-day one on December 4, 2025 (64.4). The shorter the window, the more sensitive its maximum is to an isolated peak; the long window measures the underlying trend.

### Solution 4.11

```python
A, B, C, D = ("code", "x = 10"), ("code", "y = x * 2"), ("code", "x = 100"), ("code", "print(y)")
top_down, _ = T.run_notebook([A, B, C, D], os.getcwd())
out_of_order, _ = T.run_notebook([A, B, C, B, D], os.getcwd())
print(T.text_outputs(top_down)[-1], T.text_outputs(out_of_order)[-1])
```
<!--output-->
```text
20 200
```

From top to bottom, the last cell displays **20**: `y` was computed when `x` was 10, and does not update when `x` changes. If you run (2) again after (3), `y` is recomputed with `x = 100`, and the last cell displays **200**. So the same document gives 20 or 200 depending on the order in which you clicked: this is hidden state.

### Solution 4.12

```python
ord_iso = od.assign(iso_y=od["order_date"].dt.isocalendar()["year"].astype(int), cal_y=od["order_date"].dt.year)
gap = ord_iso[ord_iso["iso_y"] != ord_iso["cal_y"]]
print(len(gap), sorted(gap["order_date"].dt.date.astype(str).unique()))
gap_revenue = ln2[ln2["order_id"].isin(gap["order_id"])]["amount"].sum()
print(round(gap_revenue, 2))
```
<!--output-->
```text
254 ['2023-01-01', '2024-12-30', '2024-12-31', '2025-12-29', '2025-12-30', '2025-12-31']
22186.07
```

254 orders have an ISO year different from their calendar year: those of January 1, 2023 (a Sunday, which belongs to week 52 of 2022), of December 30 and 31, 2024 (week 1 of 2025), and of December 29, 30, and 31, 2025 (week 1 of 2026), for \$22,186.07 of revenue. If you grouped by (calendar year, ISO week), December 30 and 31, 2024 would be filed under "2024, week 1" with the first days of January **2024**: a single group would bring together days a year apart, and the Monday table for week 1 would be wrong.

### Solution 4.13

```python
res13 = (pl.scan_csv("data/orders.csv", try_parse_dates=True)
         .filter(pl.col("order_date").dt.year() == 2025)
         .group_by("channel").agg(customers=pl.col("customer_id").n_unique()).sort("channel").collect())
pd13 = od[od["order_date"].dt.year == 2025].groupby("channel")["customer_id"].nunique().sort_index()
print(res13)
print((res13["customers"].to_numpy() == pd13.to_numpy()).all())
```
<!--output-->
```text
| channel | customers |
| ---     | ---       |
| str     | u32       |
|---------|-----------|
| Shop    | 2731      |
| Social  | 1139      |
| Website | 2844      |
True
```

In 2025, 2,731 distinct customers ordered in the shop, 1,139 on social media, and 2,844 on the website; polars and pandas agree (`True`). The sum (6,714) exceeds the 6,000 customers in the database: the same customer can order through several channels, which is why you cannot add up distinct customers across channels.
