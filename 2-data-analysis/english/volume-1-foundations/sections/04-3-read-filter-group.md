## 4.3 Read, filter, group, reshape

The previous sections laid down the basic operations. This one puts them to work on an analyst's cases: putting a messy export back in order, summarizing by group, linking tables, changing the shape of a table, computing moving averages, and comparing weeks from one year to the next. It ends with the answer to the owner: **the Monday table**.

### 4.3.1 Reading a messy export

The file `register_export_raw.csv` is an export from the cash register of the physical shop for the week of November 3 to 9, 2025. The register was set up with European settings, and the file looks like what a lot of management software produces: made to be **read by a human**, not by a program. Before reading it with pandas, let us look at it as it is, line by line.

```python
with open("data/register_export_raw.csv", encoding="cp1252") as f:
    raw_lines = f.read().splitlines()
print("\n".join(raw_lines[:6]))
print("...")
print(raw_lines[-1])
```
<!--output-->
```text
Register export - Shop;;;;;;;
Period: 03/11/2025 to 09/11/2025;;;;;;;
;;;;;;;
Ticket no.;Date;Time;Item;Category;Qty;Unit price;Amount
T33133;03/11/2025;09:00;BOX RUSTIC;Home;2;52,43;104,86
T33137;03/11/2025;10:35;Rug nordic;Home;1;64,79;64,79
...
;;;;;;Total;11561,47
```

We can see five typical defects. Three **title** lines come before the column headers. The separator is the **semicolon**, and decimals are written with a **comma** (`52,43`). Dates are in **day/month/year** format: `03/11/2025` is November 3, not March 11. The last line is a **total**, which is not a sale. And, as we will see, the header **is repeated** in several places (the software prints it again on each "page"). A sixth defect is invisible: the file is encoded in `cp1252`, the old encoding of Windows files, and not in UTF-8. Read with the wrong encoding, it produces an error or garbled accents (here, those of `Décor`).

```python
try:
    pd.read_csv("data/register_export_raw.csv", sep=";")
except UnicodeDecodeError as e:
    print(type(e).__name__, "-", e.reason)
```
<!--output-->
```text
UnicodeDecodeError - invalid continuation byte
```

With the right arguments, the file can be read. We skip the three title lines with `skiprows=3`.

```python
raw = pd.read_csv("data/register_export_raw.csv", sep=";", encoding="cp1252", skiprows=3)
print(raw.shape)
print(raw["Qty"].dtype, raw["Amount"].dtype)
```
<!--output-->
```text
(285, 8)
str str
```

There are 285 rows, but the result is disappointing: even the quantity is read as **text**. The reason is that the column contains words (the repeated header line): a single non-numeric cell is enough for the whole column to be read as text. Prices and amounts also have their decimal comma, and the word "Total" has slipped into the price column. So we must remove these stray lines **before** converting. We keep the rows whose ticket number is filled in and is not the text "Ticket no.", then we convert the dates (in `%d/%m/%Y` format) and the numbers (replacing the decimal comma with a point).

```python
register = raw[raw["Ticket no."].notna() & (raw["Ticket no."] != "Ticket no.")].copy()
print(len(raw) - len(register), "rows removed:", raw["Ticket no."].isna().sum(), "total,", (raw["Ticket no."] == "Ticket no.").sum(), "repeated headers")
file_total = float(raw.iloc[-1]["Amount"].replace(",", "."))
register["Date"] = pd.to_datetime(register["Date"], format="%d/%m/%Y")
for col in ["Qty", "Unit price", "Amount"]:
    register[col] = pd.to_numeric(register[col].str.replace(",", "."))
print(register[["Date", "Qty", "Unit price", "Amount"]].dtypes)
```
<!--output-->
```text
5 rows removed: 1 total, 4 repeated headers
Date          datetime64[us]
Qty                    int64
Unit price           float64
Amount               float64
dtype: object
```

That leaves the **missing values**: eight rows have no amount. We can **rebuild** it (quantity × unit price), but before doing so, let us check that this calculation is legitimate and measure its effect by comparing it with the total that the file itself announces. This comparison is a reflex: **every transformation must be reconciled with a known figure**.

```python
print(register["Amount"].isna().sum())
missing = register[register["Amount"].isna()]
tickets = missing["Ticket no."].str[1:].astype(int)
print(orders.loc[orders["order_id"].isin(tickets), ["order_id", "promo_code"]].dropna())
print(missing.loc[missing["Ticket no."] == "T33353", ["Item", "Qty", "Unit price"]])
register["Amount"] = register["Amount"].fillna((register["Qty"] * register["Unit price"]).round(2))
print(round(register["Amount"].sum(), 2), file_total, round(register["Amount"].sum() - file_total, 2))
```
<!--output-->
```text
8
       order_id promo_code
33352     33353    LOYALTY
           Item  Qty  Unit price
205  Box rustic    1       52.43
11564.09 11561.47 2.62
```

The rebuilt total is \$11,564.09, and the file announces \$11,561.47: **a gap of \$2.62**. Where does it come from? A ticket's number is the order's number in our tables (ticket `T33353` is order 33353), which is how we were able to look up the promo codes. One of the eight tickets without an amount (number 33353) was paid with the code `LOYALTY`, which gives a 5% discount, and the calculation "quantity × price" ignores discounts. Five percent of \$52.43, the price of the line concerned, is \$2.62. The gap is explained to the cent: we **know** that the remaining 280 rows are reliable, and that the rebuilt total is too high by one discount that the register does not give us. In practice, we would keep the rebuilt values and document them (chapter 4 of Volume II deals with documenting transformations).

The last defect is the **text**. Some items are in capitals (`BOX RUSTIC`) and some categories in lowercase (`home`), which creates false duplicates: for pandas, `Home` and `home` are two categories.

```python
print(register["Category"].nunique(), register["Item"].nunique())
register["Category"] = register["Category"].str.capitalize()
register["Item"] = register["Item"].str.capitalize()
print(register["Category"].nunique(), register["Item"].nunique())
```
<!--output-->
```text
10 71
6 58
```

A consistent format brings the 10 apparent categories down to 6, which are the real ones, and the 71 apparent items down to 58. Let us do the same work in R. The `readr` package reads everything as text with `col_types = cols(.default = col_character())`, then `dmy` converts day-month-year dates and `parse_number` converts the numbers, with the decimal comma declared in `locale` (it describes **the file**, not your own computer's settings). The function `coalesce` replaces a missing value with another value, and `str_to_sentence` capitalizes the first letter.

```r
raw <- read_delim("data/register_export_raw.csv", delim = ";", skip = 3, col_types = cols(.default = col_character()),
                  locale = locale(encoding = "cp1252", decimal_mark = ","))
number <- function(x) parse_number(x, locale = locale(decimal_mark = ","))
register_r <- raw |>
  filter(!is.na(`Ticket no.`), `Ticket no.` != "Ticket no.") |>
  mutate(Date = dmy(Date), across(c(Qty, `Unit price`, Amount), number)) |>
  mutate(Amount = coalesce(Amount, round(Qty * `Unit price`, 2)),
         across(c(Category, Item), str_to_sentence))
cat(nrow(register_r), round(sum(register_r$Amount), 2), n_distinct(register_r$Category), n_distinct(register_r$Item), "\n")
```
<!--output-->
```text
280 11564.09 6 58 
```

```python hide
T.bridge_write(pd.DataFrame({"n": [len(register), round(register["Amount"].sum(), 2), register["Category"].nunique(), register["Item"].nunique()]}), "register")
```

```r hide-code
check(tibble(n = c(nrow(register_r), round(sum(register_r$Amount), 2), n_distinct(register_r$Category), n_distinct(register_r$Item))), "register", nd = 2)
```
<!--output-->
```text
identical to the pandas result: TRUE 
```

Same number of rows (280), same total, same counts of categories and items. Notice how the R program, with its verbs, reads almost like the list of defects we have just gone through: that is the point of the "and then" style.

> 🧭 **In practice: the routine for an unfamiliar file.** (1) Look at the raw text before reading. (2) Read **everything as text** if you have any doubt about the types. (3) Remove the stray lines (titles, totals, repeated headers). (4) Convert types, dates, and numbers. (5) Handle the missing values, knowing why they are missing. (6) Standardize the text. (7) **Reconcile** with a known total. Volume II devotes a whole chapter to these tasks; remember from now on that each step must be written down in code, not done by hand.

### 4.3.2 Grouping: a question, a group, a calculation

Almost every analysis question comes down to: "how much, **by** what?" Grouping (*split-apply-combine*) cuts the table into groups, computes a summary in each one, then puts the results together. To get started, we need a **sales** table that links, row by row, the order (date, channel), the product (category, cost), and the amount. This is the job of a **join**, whose mechanism section 4.3.3 will explain in detail; let us take it for granted for now.

```python
sales = (lines.merge(orders, on="order_id")
              .merge(products[["product_id", "category", "purchase_cost"]], on="product_id", validate="m:1")
              .assign(year=lambda d: d["order_date"].dt.year))
summary = (sales.groupby("channel")
           .agg(revenue=("amount", "sum"), orders=("order_id", "nunique"), average_line=("amount", "mean"))
           .assign(average_order=lambda d: d["revenue"] / d["orders"]).round(1))
print(summary)
```
<!--output-->
```text
           revenue  orders  average_line  average_order
channel                                                
Shop     1712728.8   16975          43.5          100.9
Social    397741.7    3957          43.8          100.5
Website  1542686.8   15463          43.5           99.8
```

`groupby("channel")` splits by channel; `agg` computes **several** summaries at once, each with the name of its result column (`revenue=("amount", "sum")` reads "`revenue` is the sum of `amount`"). `nunique` counts **distinct** values: an order has several lines, so each order number must be counted once. This small table holds an important lesson: the owner asked for the "average order value", but the average **of what**? The average amount **of a line** is about \$43.50 in all three channels; the average amount **of an order** is about \$100. Both are correct, they answer two different questions, and mistaking one for the other leads to the wrong decision. Here the average order value is \$100.90 in the shop, \$100.50 on social media, and \$99.80 on the website: almost identical, despite very different revenues.

Grouping is also used to compute **shares**. The `transform` method returns, for each row, the result of the group it belongs to (here, the total revenue of the year): we can then compute each channel's share without losing the detail of the rows.

```python
revenue_year_channel = sales.groupby(["year", "channel"], as_index=False)["amount"].sum()
year_total = revenue_year_channel.groupby("year")["amount"].transform("sum")
revenue_year_channel["share_pct"] = (revenue_year_channel["amount"] / year_total * 100).round(1)
print(revenue_year_channel.pivot(index="year", columns="channel", values="share_pct"))
```
<!--output-->
```text
channel  Shop  Social  Website
year                          
2023     52.1    10.8     37.1
2024     46.9    10.8     42.2
2025     42.3    11.0     46.6
```

The table is easy to read: in 2023, the shop brings in 52.1% of revenue and the website 37.1%; in 2025, the website (46.6%) has overtaken the shop (42.3%), while social media stays stable, around 11%. The owner was asking whether the website is "taking customers away from the shop": the question is subtler than that (the shop's revenue fell from 2023 to 2024, then leveled off), but the underlying **trend** is there, and it comes from this first grouping. A falling share does not prove, though, that customers moved from one channel to another: for that, we would have to follow the customers themselves.

Here is the same work in R. `group_by` followed by `summarise` computes the summaries; `n_distinct` is the equivalent of `nunique`.

```r
sales_r <- lines |>
  left_join(orders, by = "order_id") |>
  left_join(select(products, product_id, category, purchase_cost), by = "product_id") |>
  mutate(year = year(order_date))
summary_r <- sales_r |> group_by(channel) |>
  summarise(revenue = sum(amount), orders = n_distinct(order_id), average_line = mean(amount)) |>
  mutate(average_order = revenue / orders, across(where(is.numeric), \(x) round(x, 1)))
summary_r
```
<!--output-->
```text
# A tibble: 3 × 5
  channel  revenue orders average_line average_order
  <chr>      <dbl>  <dbl>        <dbl>         <dbl>
1 Shop    1712729.  16975         43.5         101. 
2 Social   397742.   3957         43.8         100. 
3 Website 1542687.  15463         43.5          99.8
```

```python hide
T.bridge_write(summary.reset_index(), "channel_summary")
```

```r hide-code
check(summary_r, "channel_summary", nd = 1)
```
<!--output-->
```text
identical to the pandas result: TRUE 
```

For the share by year, `mutate` applied to a **grouped** table plays the part of `transform`: the sum inside `mutate` is computed within each group.

```r
sales_r |> group_by(year, channel) |> summarise(revenue = sum(amount), .groups = "drop_last") |>
  mutate(share_pct = round(100 * revenue / sum(revenue), 1)) |> select(-revenue) |> pivot_wider(names_from = channel, values_from = share_pct)
```
<!--output-->
```text
# A tibble: 3 × 4
# Groups:   year [3]
   year  Shop Social Website
  <dbl> <dbl>  <dbl>   <dbl>
1  2023  52.1   10.8    37.1
2  2024  46.9   10.8    42.2
3  2025  42.3   11      46.6
```

The shares are those of pandas (and, here again, the display of a tibble is rounded: `101.` for an average order value of \$100.90 in the previous table, while the stored value really is 100.9). The result is printed with a note, "Groups: year": the table stayed **grouped** by year after `summarise`, which changes the behavior of the verbs that follow. The argument `.groups = "drop"` or the function `ungroup()` removes this grouping: it is a classic dplyr pitfall, which explains some surprising results when you forget to ungroup.

### 4.3.3 Joining: linking two tables with a key

A **join** links the rows of two tables that share a value, the **key**: the order number links `lines` to `orders`, the product number links `lines` to `products`. Three variants cover most cases.

| Join | Rows kept | pandas | dplyr |
|---|---|---|---|
| **left** | all the rows of the left table; the columns from the right are missing when there is no match | `how="left"` | `left_join` |
| **inner** | only the rows that have a match on both sides | `how="inner"` | `inner_join` |
| **full** | all the rows of both tables | `how="outer"` | `full_join` |

Without a `how` argument, `merge` makes an **inner** join: that is what we have done so far, without losing anything, because every line has its order and its product. The **left** join is the most useful: you start from the table you care about (the sales lines) and **add** information to it, without losing any rows. The main danger is **row multiplication**: if the key is not unique in the right table, each left row is duplicated as many times as it has matches, and all the totals are wrong **without any error appearing**. Let us simulate this by adding a duplicate of product number 1 to the product catalog.

```python
duplicated = pd.concat([products, products.head(1)])
print(len(lines.merge(products, on="product_id")), len(lines.merge(duplicated, on="product_id")))
try:
    lines.merge(duplicated, on="product_id", validate="m:1")
except Exception as e:
    print(type(e).__name__, "-", str(e).split(";")[0])
```
<!--output-->
```text
83905 85345
MergeError - Merge keys are not unique in right dataset
```

With the correct catalog, the join keeps the 83,905 rows; with the duplicate, it produces 85,345, which is 1,440 more: the number of order lines for product 1, **counted twice**. The revenue of this product would be doubled with no warning. The argument `validate="m:1"` ("many to one") tells pandas what we expect: several rows on the left for a single one on the right. If this is not the case, pandas **refuses** and raises an error. It is insurance that costs a few characters: get into the habit of writing it.

In dplyr, the equivalent argument is `relationship = "many-to-one"`.

```r
duplicated_r <- bind_rows(products, head(products, 1))
cat(nrow(suppressWarnings(left_join(lines, products, by = "product_id"))),
    nrow(suppressWarnings(left_join(lines, duplicated_r, by = "product_id"))), "\n")
tryCatch(left_join(lines, duplicated_r, by = "product_id", relationship = "many-to-one"),
         error = function(e) cat("error:", conditionMessage(e) |> str_split_1("\n") |> head(1), "\n"))
```
<!--output-->
```text
83905 85345 
error: Each row in `x` must match at most 1 row in `y`. 
```

Same numbers, same refusal. (By default, dplyr only gives a **warning** when it detects a "many-to-many" relationship; we have hidden it here, but in real life never ignore it.) Now let us use our joins. Two questions the owner has had for a long time: what is the **margin** by category, and what share of the lines is **returned**? We recognize a return by the presence of the line in `returns`.

```python
returned = lines[["line_id"]].assign(returned=lines["line_id"].isin(returns["line_id"]))
return_rate = (sales.merge(returned, on="line_id").groupby("category")["returned"].mean() * 100).round(1)
margin = sales.assign(margin=lambda d: d["amount"] - d["quantity"] * d["purchase_cost"]).groupby("category")[["margin", "amount"]].sum()
cat_table = pd.DataFrame({"return_rate_pct": return_rate, "margin_rate_pct": (margin["margin"] / margin["amount"] * 100).round(1)})
print(cat_table)
```
<!--output-->
```text
            return_rate_pct  margin_rate_pct
category                                    
Bath                    6.1             45.0
Cookware                6.1             46.9
Décor                   6.0             49.0
Garden                  6.2             47.5
Home                    5.9             47.4
Stationery              5.4             46.3
```

Return rates are almost identical from one category to another (between 5.4% and 6.2%), and the margin rate (margin divided by the selling price, see 1.5) ranges from 45.0% for bath products to 49.0% for décor. Be careful: this quick rate compares an amount with tax to a cost before tax, so it is flattering; the before-tax calculation of section 1.5 gives lower rates, but the same category comes first and the same one last. Here is the same calculation in R.

```r
returned_r <- lines |> mutate(returned = line_id %in% returns$line_id) |> select(line_id, returned)
cat_table_r <- sales_r |> left_join(returned_r, by = "line_id") |> group_by(category) |>
  summarise(return_rate_pct = round(100 * mean(returned), 1),
            margin_rate_pct = round(100 * sum(amount - quantity * purchase_cost) / sum(amount), 1))
cat_table_r
```
<!--output-->
```text
# A tibble: 6 × 3
  category   return_rate_pct margin_rate_pct
  <chr>                <dbl>           <dbl>
1 Bath                   6.1            45  
2 Cookware               6.1            46.9
3 Décor                  6              49  
4 Garden                 6.2            47.5
5 Home                   5.9            47.4
6 Stationery             5.4            46.3
```

```python hide
T.bridge_write(cat_table.reset_index(), "cat_table")
```

```r hide-code
check(cat_table_r, "cat_table", nd = 1)
```
<!--output-->
```text
identical to the pandas result: TRUE 
```

The return rate, almost uniform **by category**, is anything but uniform **by channel**. Changing the grouping changes the story: this is what analysis is for.

```python
rate_by_channel = sales.merge(returned, on="line_id").groupby("channel")["returned"].mean().mul(100).round(1)
print(rate_by_channel.to_dict(), f"| refunded: ${returns['refund_amount'].sum():,.0f}")
```
<!--output-->
```text
{'Shop': 3.1, 'Social': 6.7, 'Website': 9.0} | refunded: $221,010
```

One line in 11 sold on the website is returned (9.0%), against one in 32 in the shop (3.1%) and 6.7% on social media. The total amount refunded over three years is \$221,010, or 6.05% of revenue: this is a first answer to the question "how much do returns cost us?" (the amount **refunded**; the full cost would also take into account the items put back on the shelf and the handling time), and a sign that the **channel**, much more than the category, is the lever to look into.

### 4.3.4 Reshaping: wide format and long format

The same table can be written in two ways. The **wide format** has one column per category value: a `Shop` column, a `Social` column, a `Website` column. It is the format for reading, that of a summary table. The **long format** has one row per observation: one row per (year, channel) pair, with a `channel` column and a `revenue` column. It is the format for computing, the one that charts, models, and groupings prefer.

```python hide
import fig_ch04 as F
F.fig_wide_long()
```
<!--output-->
```text
figure: ch04-wide-long.png
```

![The same table in wide format (left) and in long format (right): the column names `Shop`, `Social`, `Website` become values of a `channel` column. Revenue in thousands of dollars.](figures/ch04-wide-long.png)

Two operations take you from one to the other: **pivoting** to wide (`pivot_table` in pandas, `pivot_wider` in tidyr) and **unpivoting** to long (`melt` in pandas, `pivot_longer` in tidyr).

```python
wide = revenue_year_channel.pivot_table(index="year", columns="channel", values="amount", aggfunc="sum").round(0)
long = wide.reset_index().melt(id_vars="year", var_name="channel", value_name="revenue")
print(wide)
print(long.head(4))
```
<!--output-->
```text
channel      Shop    Social   Website
year                                 
2023     593612.0  122880.0  422440.0
2024     558143.0  128787.0  502531.0
2025     560974.0  146074.0  617715.0
   year channel   revenue
0  2023    Shop  593612.0
1  2024    Shop  558143.0
2  2025    Shop  560974.0
3  2023  Social  122880.0
```

The first result is the summary table you would put in a report; the second is the same information, arranged so that a chart or a calculation can use it (one column for the axis, one for the color, one for the value). The same round trip in R:

```r
wide_r <- sales_r |> group_by(year, channel) |> summarise(revenue = round(sum(amount)), .groups = "drop") |>
  pivot_wider(names_from = channel, values_from = revenue)
long_r <- wide_r |> pivot_longer(-year, names_to = "channel", values_to = "revenue")
wide_r
head(long_r, 3)
```
<!--output-->
```text
# A tibble: 3 × 4
   year   Shop Social Website
  <dbl>  <dbl>  <dbl>   <dbl>
1  2023 593612 122880  422440
2  2024 558143 128787  502531
3  2025 560974 146074  617715
# A tibble: 3 × 3
   year channel revenue
  <dbl> <chr>     <dbl>
1  2023 Shop     593612
2  2023 Social   122880
3  2023 Website  422440
```

> 💡 **Intuition.** If the column headers are **values** (channels, months, years), the table is wide; if they are **names of variables** (the channel, the month, the amount), it is long. A chart almost always wants a long table; a human reader almost always prefers a wide one.

### 4.3.5 Moving windows and comparisons over time

A daily figure is noisy: a rainy Saturday, a sale day. To see the trend, we **smooth** it with a **moving average**: for each day, the average of the last seven days. In pandas, `rolling(7).mean()` computes it; with `center=True`, the window is centered on the day instead of ending on that day.

```python
days = days.assign(revenue_7d=days["revenue"].rolling(7).mean(),
                   revenue_7d_centered=days["revenue"].rolling(7, center=True).mean())
print(days.iloc[5:9][["revenue", "revenue_7d", "revenue_7d_centered"]].round(0).assign(date=days["date"].dt.date))
print(pd.Timestamp("2025-12-31").isocalendar())
```
<!--output-->
```text
   revenue  revenue_7d  revenue_7d_centered        date
5   2691.0         NaN               2431.0  2023-01-06
6   2391.0      2027.0               2328.0  2023-01-07
7   1732.0      2162.0               2169.0  2023-01-08
8   3091.0      2431.0               2172.0  2023-01-09
datetime.IsoCalendarDate(year=2026, week=1, weekday=3)
```

The first six days have **no** moving average: it takes seven days of history to compute one (hence the `NaN` on January 6). The centered version exists from the fourth day on, but it needs three days of **future**, which rules it out for forecasting. On January 7, 2023, the day's revenue was \$2,391, while the average of the last seven days was \$2,027: smoothing changes the reading.

To compare a week with the same week last year, we need a definition of "week". We use the **ISO week**: it starts on Monday and belongs to the year that contains its Thursday. The consequence is surprising: **December 31, 2025** belongs to **week 1 of 2026**. For this reason, a year-over-year comparison must use **the ISO year** (and not the calendar year); otherwise the first and last days of the year would be filed in the wrong week. Let us compute revenue by ISO week and by channel.

```python
iso = sales["order_date"].dt.isocalendar()
sales = sales.assign(iso_year=iso["year"].astype(int), week=iso["week"].astype(int))
weekly = sales.groupby(["iso_year", "week", "channel"], as_index=False)["amount"].sum()
print(weekly[(weekly["week"] == 45) & (weekly["iso_year"] >= 2024)])
```
<!--output-->
```text
     iso_year  week  channel    amount
290      2024    45     Shop  12783.90
291      2024    45   Social   2856.28
292      2024    45  Website  12089.19
446      2025    45     Shop  11561.47
447      2025    45   Social   4581.86
448      2025    45  Website  14096.67
```

Two rows per channel for week 45: the one for 2024 and the one for 2025. We have the ingredients of the Monday table.

> ⚠️ **Pitfall: shifting by 52 weeks.** For "the same week last year", you could shift the weekly series by 52 rows. But some ISO years have **53** weeks: the shift then drifts by one week. Joining on the pair (ISO year minus one, week number), as we are about to do, is safer. A week 53 (there is one in 2026) will simply have no counterpart in the previous year: you will have to say so, not invent a figure.

### 4.3.6 The Monday table

We can now answer the owner. We write a **function** that takes a week number and a year, and returns the table: sales by channel for that week, for the same week a year earlier, and the percentage change. A function is a reusable recipe: it is what takes us from a **one-off** calculation to **automation**.

```python
def monday_table(week, year):
    cur = weekly[(weekly.iso_year == year) & (weekly.week == week)].set_index("channel")["amount"]
    pre = weekly[(weekly.iso_year == year - 1) & (weekly.week == week)].set_index("channel")["amount"]
    t = pd.DataFrame({"this_week": cur, "same_week_last_year": pre})
    t.loc["Total"] = t.sum()
    t["change_pct"] = (t["this_week"] / t["same_week_last_year"] - 1) * 100
    return t.round(1)

monday = monday_table(45, 2025)
print(monday)
```
<!--output-->
```text
         this_week  same_week_last_year  change_pct
channel                                            
Shop       11561.5              12783.9        -9.6
Social      4581.9               2856.3        60.4
Website    14096.7              12089.2        16.6
Total      30240.0              27729.4         9.1
```

The week of November 3 to 9, 2025 brought in \$30,240.00 in total, against \$27,729.40 for the corresponding week of 2024: **+9.1%**. But the total hides opposite movements: the shop is down 9.6% (\$11,561.50 against \$12,783.90), the website is up 16.6%, and social media is up 60.4%. This last figure is impressive, but it starts from a **small base** (\$2,856.30 last year): an extra \$1,725.60 is enough, which means 14 more orders (39 against 25). An analyst never delivers a percentage without the amount behind it. Let us write the same function in R.

```r
weekly_r <- sales_r |> mutate(iso_year = isoyear(order_date), week = isoweek(order_date)) |>
  group_by(iso_year, week, channel) |> summarise(amount = sum(amount), .groups = "drop")
weekly_r <- bind_rows(weekly_r, weekly_r |> group_by(iso_year, week) |> summarise(amount = sum(amount), channel = "Total", .groups = "drop"))
monday_table_r <- function(w, y) {
  weekly_r |> filter(week == w, iso_year %in% c(y, y - 1)) |>
    mutate(period = if_else(iso_year == y, "this_week", "same_week_last_year")) |>
    select(channel, period, amount) |> pivot_wider(names_from = period, values_from = amount) |>
    relocate(this_week, .after = channel) |>
    mutate(change_pct = (this_week / same_week_last_year - 1) * 100, across(where(is.numeric), \(x) round(x, 1)))
}
monday_r <- monday_table_r(45, 2025)
monday_r
```
<!--output-->
```text
# A tibble: 4 × 4
  channel this_week same_week_last_year change_pct
  <chr>       <dbl>               <dbl>      <dbl>
1 Shop       11562.              12784.       -9.6
2 Social      4582.               2856.       60.4
3 Website    14097.              12089.       16.6
4 Total      30240               27729.        9.1
```

```python hide
T.bridge_write(monday.reset_index(), "monday")
```

```r hide-code
check(monday_r, "monday", nd = 1)
```
<!--output-->
```text
identical to the pandas result: TRUE 
```

Both languages produce the same table. One last cross-check, of a different kind: the shop's revenue in week 45 of 2025 is **\$11,561.47** in the `weekly` table, and this is **exactly** the total announced by the register export of section 4.3.1. The messy file, put back in order step by step, and the data in the database tell the same story: the figures are reliable.

```python hide
import fig_ch04 as F
F.fig_weeks(weekly)
```
<!--output-->
```text
figure: ch04-weeks.png
```

![Total weekly revenue (in thousands of dollars) by ISO week, 2025 against 2024. The orange dot is week 45, the one in the Monday table.](figures/ch04-weeks.png)

It remains to "automate": to make the function able to produce, on its own, the table for the **week that has just ended**. From today's date, `isocalendar()` gives the year and the number of the ISO week; we go back one week to get the **completed** week, then we call the function. The whole program fits in a script file, which the computer runs by itself every Monday morning thanks to a task scheduler (`cron` on Linux, Task Scheduler on Windows).

```bash noexec
# crontab: every Monday at 7 a.m., run the script that writes the table to the shared folder
0 7 * * 1  cd /path/to/the/project && python monday_table.py
```

> ✅ **Key takeaways.** You read an unfamiliar file in three steps: **look**, **read with the right arguments**, **clean**; and every transformation is **reconciled** with a known figure. Grouping means answering "how much, **by** what?": `groupby` + `agg` (pandas), `group_by` + `summarise` (dplyr), `transform` or `mutate` for shares. A left join **adds** information; check with `validate` / `relationship` that it does not **multiply** the rows. The wide format is for reading, the long format is for computing. To compare weeks, use **ISO weeks** and the **ISO year**, and never deliver a percentage without the amount behind it.

> 📒 **Practice.** Workbook, chapter 4: applications 4.4 to 4.7, exercises 4.7 to 4.10 and 4.12.
