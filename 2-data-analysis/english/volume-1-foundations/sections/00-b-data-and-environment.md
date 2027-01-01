# The Volume's Map, Data, and Environment

This section opens the volume with three things: the **map of the chapters**, the **catalog of datasets** (with, for each one, what it contains and what we "built into" it), and the **environment** you need to redo all the calculations.

## The volume's map

Each chapter answers one of the owner's questions, or a question that comes up along the way. The chapters can be read in order, but you can also take them separately; the sections marked ➕ are optional.

| Chapter | Question asked | Contents |
|---|---|---|
| **1. Statistics Essentials** | How do you summarize 36,000 orders? Can you believe a sample? Is this link a cause? | descriptive statistics, distributions and the normal curve, sampling, correlation and causation; ➕ percentages, growth rates, weighted averages |
| **2. Excel** | How do you build a sales tracker that others understand? | formulas and functions, pivot tables, Power Query, good practices; ➕ Power Pivot and DAX, macros, Google Sheets and Data Studio |
| **3. SQL** | How do you query the shop's database? | `SELECT`, joins, window functions, structured queries (CTEs); ➕ optimization, differences between engines |
| **4. Python and R for Analysis** | How do you automate and reproduce a calculation? | pandas, tidyverse, reading and reshaping, notebooks; ➕ ggplot2 and Shiny, NumPy, polars |
| **5. Data Types, Data Collection, and Survey Design** | Where do data come from, and how do you produce reliable ones? | types and levels of measurement, sources, survey design; ➕ questionnaires, sampling designs, APIs and web scraping |
| **Volume project (workbook)** | A first analysis from end to end | from the raw file to the summary table, with three tools |

## The volume's datasets

Everything is **simulated**, with fixed seeds, by the script `build/shop_data_a1.py`. Each dataset follows a mechanism that the script describes at the top of the file: this is the **built-in truth**. We will reveal it in the chapters where it teaches something, and the workbook lets you find it again. No data come from a real company.

Let us load the seven main tables and look at their shape.

```python hide-code
import os, sqlite3
import numpy as np
import pandas as pd

def load(name, **kw):
    return pd.read_csv(f"data/{name}.csv", **kw)

names = ["customers", "products", "orders", "order_lines", "returns", "daily_activity", "satisfaction_survey"]
D = {n: load(n) for n in names}
for n in names:
    t = D[n]
    print(f"{n:22s} {t.shape[0]:6d} rows {t.shape[1]:3d} columns {int(t.isna().sum().sum()):6d} missing")
customers, products, orders, lines, returns, daily, survey = (D[n] for n in names)
```
<!--output-->
```text
customers                6000 rows   8 columns      0 missing
products                  120 rows   7 columns      0 missing
orders                  36395 rows   7 columns  30652 missing
order_lines             83905 rows   7 columns      0 missing
returns                  5002 rows   5 columns      0 missing
daily_activity           1096 rows   8 columns      0 missing
satisfaction_survey       958 rows  12 columns   1295 missing
```

The missing values are **intentional**: an absent promo code means "no promotion" (30,652 orders out of 36,395), and the survey has unanswered questions (advice concerns only the shop, some customers stay anonymous, many leave no comment).

| Dataset | Contents | Nature | Chapters |
|--------------------|---------------------------------|-----------|----------|
| `customers.csv` | 6,000 customers: city, acquisition channel, loyalty card | simulated | all |
| `products.csv` | 120 products: category, selling price, purchase cost, supplier | simulated | all |
| `orders.csv` | 36,395 orders (2023-2025): date, time, customer, channel, delivery, promo code | simulated | all |
| `order_lines.csv` | 83,905 lines: product, quantity, unit price, discount, amount | simulated | all |
| `returns.csv` | 5,002 returns: line, date, reason, amount refunded | simulated | 1, 3, 4, 5, project |
| `daily_activity.csv` | 1,096 days: orders, revenue, weather, promotion, advertising | simulated | 1, 3, 4 |
| `satisfaction_survey.csv` | 958 responses to a satisfaction survey | simulated | 5, project |
| `sales_2025.xlsx` | Excel workbook for 2025: sheets `Lines`, `Products`, `Customers` | simulated | 2 |
| `register_export_raw.csv` | messy cash register export (one week, physical shop) | simulated | 2, 4, project |
| `shop.db` | SQLite database holding the first six tables | simulated | 2, 3, project |

### Customers and products

The `customers` table describes the shop's 6,000 customers; the `products` table describes the catalog.

| Column | Meaning |
|---|---|
| `customer_id` | unique identifier of the customer |
| `signup_date` | signup date (from 2018 to 2025) |
| `birth_year` | year of birth |
| `city` | one of the 20 cities ("City A" to "City T") |
| `acquisition_channel` | channel through which the customer arrived: `Shop`, `Website`, `Social` |
| `loyalty_card` | 1 if the customer has the loyalty card |
| `valid_email`, `marketing_consent` | 1 if the address is valid; 1 if the customer accepts marketing messages |

| Column | Meaning |
|---|---|
| `product_id`, `product_name` | identifier and name ("Candle nordic", "Throw nordic"…) |
| `category` | `Cookware`, `Home`, `Décor`, `Stationery`, `Garden`, `Bath` (20 products each) |
| `selling_price`, `purchase_cost` | selling price with tax and purchase cost, in \$ (2023-2024 catalog prices; the 2025 lines are charged 3% more) |
| `supplier` | one of the eight suppliers ("Supplier A" to "Supplier H") |
| `launch_date` | date the product entered the catalog; not used in this volume: 1,831 order lines are dated before it, the kind of inconsistency that a data check must catch (Volume II) |

```python hide-code
customers["signup_date"] = pd.to_datetime(customers["signup_date"])
print("customers: signed up before 2023:", int((customers["signup_date"] < "2023-01-01").sum()), "| since:", int((customers["signup_date"] >= "2023-01-01").sum()))
print("  mean age in 2025:", round(float((2025 - customers["birth_year"]).mean()), 1), "| most common city:", customers["city"].value_counts().index[0], round(float(customers["city"].value_counts(normalize=True).iloc[0]), 3))
print("  acquisition channel:", customers["acquisition_channel"].value_counts(normalize=True).round(3).to_dict())
print("  loyalty card:", round(float(customers["loyalty_card"].mean()), 3), "| valid email:", round(float(customers["valid_email"].mean()), 3), "| consent:", round(float(customers["marketing_consent"].mean()), 3))
margin = 1 - products["purchase_cost"] / products["selling_price"]
print("products: price from", products["selling_price"].min(), "to", products["selling_price"].max(), "$ | mean margin", round(float(margin.mean()), 3), "| from", round(float(margin.min()), 3), "to", round(float(margin.max()), 3))
print("  mean price by category:", products.groupby("category")["selling_price"].mean().round(1).to_dict())
```
<!--output-->
```text
customers: signed up before 2023: 4000 | since: 2000
  mean age in 2025: 43.3 | most common city: City A 0.144
  acquisition channel: {'Shop': 0.493, 'Website': 0.388, 'Social': 0.119}
  loyalty card: 0.351 | valid email: 0.921 | consent: 0.605
products: price from 2.9 to 152.9 $ | mean margin 0.478 | from 0.352 to 0.6
  mean price by category: {'Bath': 27.5, 'Cookware': 34.8, 'Décor': 38.0, 'Garden': 51.8, 'Home': 51.8, 'Stationery': 11.4}
```

Two-thirds of the customers (4,000 out of 6,000) had already signed up by January 1, 2023; the other 2,000 signed up during the period. The mean age is about 43, and the most common city, City A, is home to 14% of the customers. Almost half (49%) came through the shop, 39% through the website, and 12% through social media. About one customer in three (35%) has the loyalty card. The products' mean margin is 48% of the selling price with tax (from 35% to 60%); it is lower once the tax is taken out (section 1.5). As for the price, it ranges from \$2.90 to \$152.90: the `Garden` and `Home` categories hold the most expensive items (a mean price of \$51.80 each, against \$11.40 for stationery).

### Orders, lines, and returns

An **order** is a purchase by one customer, on one date and through one channel; it contains one or more **lines** (one line = one product in a certain quantity); a line may lead to a **return**.

| Table | Main columns |
|------------|----------------------------------------|
| `orders` | `order_id`, `order_date` (the day, as `yyyy-mm-dd` text), `order_time`, `customer_id`, `channel`, `delivery_mode` (`Home delivery`, `Pickup point`, `Store pickup`), `promo_code` (`SALE`, `HELLO`, `LOYALTY`, or empty) |
| `order_lines` | `line_id`, `order_id`, `product_id`, `quantity`, `unit_price` (\$), `discount_pct` (0, 5, 10, or 20), `amount` = quantity × unit price × (1 − discount) |
| `returns` | `return_id`, `line_id`, `return_date`, `reason`, `refund_amount` |

```python hide-code
orders["year"] = pd.to_datetime(orders["order_date"]).dt.year
n_l = lines.groupby("order_id").size()
print("orders from", orders["order_date"].min(), "to", orders["order_date"].max())
print("  by channel:", orders["channel"].value_counts().to_dict())
print("  by delivery mode:", orders["delivery_mode"].value_counts().to_dict())
print("  promo codes:", orders["promo_code"].fillna("(none)").value_counts().to_dict())
print("lines per order: mean", round(float(n_l.mean()), 2), "| maximum", int(n_l.max()), "| quantities:", lines["quantity"].value_counts().sort_index().to_dict())
print("  discounts:", lines["discount_pct"].value_counts().sort_index().to_dict(), "| share of discounted lines:", round(float((lines["discount_pct"] > 0).mean()), 3))
lo = lines.merge(orders[["order_id", "channel"]], on="order_id")
rc = returns.merge(lo[["line_id", "channel"]], on="line_id")
print("returns by channel (share of lines):", (rc.groupby("channel").size() / lo.groupby("channel").size()).round(3).to_dict())
print("  reasons:", returns["reason"].value_counts(normalize=True).round(3).to_dict())
print("  refunded:", round(float(returns["refund_amount"].sum()), 2), "| revenue:", round(float(lines["amount"].sum()), 2))
```
<!--output-->
```text
orders from 2023-01-01 to 2025-12-31
  by channel: {'Shop': 16975, 'Website': 15463, 'Social': 3957}
  by delivery mode: {'Store pickup': 18348, 'Home delivery': 10737, 'Pickup point': 7310}
  promo codes: {'(none)': 30652, 'SALE': 3006, 'LOYALTY': 2423, 'HELLO': 314}
lines per order: mean 2.31 | maximum 8 | quantities: {1: 71218, 2: 9288, 3: 2552, 4: 847}
  discounts: {0: 70611, 5: 5603, 10: 751, 20: 6940} | share of discounted lines: 0.158
returns by channel (share of lines): {'Shop': 0.031, 'Social': 0.067, 'Website': 0.09}
  reasons: {'Wrong item': 0.314, 'Changed mind': 0.303, 'Defect': 0.182, 'Late delivery': 0.121, 'Another reason': 0.08}
  refunded: 221010.01 | revenue: 3653157.28
```

The orders run from January 1, 2023 to December 31, 2025. They are split between the shop (16,975), the website (15,463), and social media (3,957). An order has 2.3 lines on average (up to 8), and the quantity is almost always 1 (85% of the lines). Discounts appear on 16% of the lines; they come from the promo codes: 20% with `SALE` (promotion periods), 10% with `HELLO` (orders placed within 30 days of signup, whether the first one or a later one), 5% with `LOYALTY` (customers who have the card). **Returns** affect 3.1% of the shop's lines, 6.7% of those sold through social media, and 9.0% of the website's; the most frequent reasons are "wrong item" (31%) and "changed mind" (30%), far ahead of a product defect (18%). The total refunded (\$221,010) is a little over 6% of three years of revenue (\$3,653,157.28).

### Daily activity

The `daily_activity` table summarizes each day: the number of orders and the revenue, **calculated from the orders**, plus some outside variables (temperature and rain where the shop is located, promotion day, advertising spend).

| Column | Meaning |
|---|---|
| `date`, `weekday` | date and day of the week (1 = Monday … 7 = Sunday) |
| `order_count`, `revenue` | the day's orders and revenue (\$) |
| `avg_temp`, `rain_mm` | mean temperature (°C) and rain (mm) |
| `promo_active` | 1 on sale days and "Black Friday" days (153 days in all) |
| `ad_spend` | the day's advertising spend (\$) |

```python hide-code
daily["month"] = daily["date"].str[5:7].astype(int)
print("days:", len(daily), "| promotion days:", int(daily["promo_active"].sum()), "| rainy days (> 1 mm):", int((daily["rain_mm"] > 1).sum()))
print("  mean temperature:", round(float(daily["avg_temp"].mean()), 1), "| mean advertising spend:", round(float(daily["ad_spend"].mean()), 1))
print("  mean revenue by month:", daily.groupby("month")["revenue"].mean().round(0).astype(int).to_dict())
print("  mean revenue by weekday:", daily.groupby("weekday")["revenue"].mean().round(0).astype(int).to_dict())
print("  correlation revenue / advertising spend:", round(float(daily["revenue"].corr(daily["ad_spend"])), 2), "| revenue / promotion day:", round(float(daily["revenue"].corr(daily["promo_active"])), 2))
print("  sum of orders:", int(daily["order_count"].sum()), "| sum of revenue:", round(float(daily["revenue"].sum()), 2))
```
<!--output-->
```text
days: 1096 | promotion days: 153 | rainy days (> 1 mm): 290
  mean temperature: 13.1 | mean advertising spend: 208.1
  mean revenue by month: {1: 2488, 2: 2345, 3: 2747, 4: 3031, 5: 3378, 6: 3355, 7: 3171, 8: 2689, 9: 3477, 10: 3488, 11: 4418, 12: 5357}
  mean revenue by weekday: {1: 3241, 2: 2941, 3: 3102, 4: 3317, 5: 3917, 6: 4634, 7: 2192}
  correlation revenue / advertising spend: 0.42 | revenue / promotion day: -0.01
  sum of orders: 36395 | sum of revenue: 3653157.28
```

The mean revenue of a day goes from \$2,488 in January to \$5,357 in December: the **seasonality** is strong. Saturday is the best day (\$4,634 on average) and Sunday the weakest (\$2,192). The sums of this table match those of the orders exactly (36,395 orders, \$3,653,157.28), which is a good check. The correlation of 0.42 between revenue and advertising spend is a trap that chapter 1 (section 1.4) will take apart.

### The satisfaction survey

The survey was sent to every customer who had ordered in 2025, after their last order of the year: 3,875 invitations and 958 responses in the file, that is, 931 distinct responses once the duplicates are removed (a response rate of 24.0%). Each row is one response.

| Column | Meaning |
|---|---|
| `response_id`, `response_date` | identifier and date of the response |
| `customer_id` | customer (empty for an **anonymous** response) |
| `channel`, `age_band` | channel of the last order; age band of the respondent |
| `overall_satisfaction`, `delivery_satisfaction`, `price_satisfaction` | ratings from 1 to 5 |
| `advice_satisfaction` | rating from 1 to 5 (empty outside the shop: nobody gives advice online) |
| `recommend_0_10` | "would you recommend the shop?" from 0 to 10 |
| `comment`, `response_time_s` | free comment (often empty); response time in seconds |

```python hide-code
print("responses:", len(survey), "| invitations (customers who ordered in 2025):", int(orders.loc[orders["year"] == 2025, "customer_id"].nunique()))
print("  anonymous:", round(float(survey["customer_id"].isna().mean()), 3), "| exact duplicates:", int(survey.duplicated(subset=[c for c in survey.columns if c != "response_id"]).sum()), "| empty comments:", int(survey["comment"].isna().sum()))
print("  overall satisfaction:", survey["overall_satisfaction"].value_counts().sort_index().to_dict(), "| mean:", round(float(survey["overall_satisfaction"].mean()), 2), "| ratings 4 or 5:", round(float((survey["overall_satisfaction"] >= 4).mean()), 3))
sl = (survey["overall_satisfaction"] == 5) & (survey["delivery_satisfaction"] == 5) & (survey["price_satisfaction"] == 5) & (survey["response_time_s"] < 20)
print("  5-5-5 responses in under 20 s:", int(sl.sum()), "| median response time:", float(survey["response_time_s"].median()), "s")
inv = orders[orders["year"] == 2025].drop_duplicates("customer_id", keep="last").merge(customers[["customer_id", "loyalty_card"]], on="customer_id")
inv["responded"] = inv["customer_id"].isin(survey["customer_id"].dropna().astype(int))
print("  response rate by loyalty card:", inv.groupby("loyalty_card")["responded"].mean().round(3).to_dict())
inv["recent"] = pd.to_datetime(inv["order_date"]) >= "2025-10-01"
print("  response rate by whether the last order dates from October-December:", inv.groupby("recent")["responded"].mean().round(3).to_dict())
```
<!--output-->
```text
responses: 958 | invitations (customers who ordered in 2025): 3875
  anonymous: 0.204 | exact duplicates: 27 | empty comments: 538
  overall satisfaction: {1: 27, 2: 136, 3: 266, 4: 256, 5: 273} | mean: 3.64 | ratings 4 or 5: 0.552
  5-5-5 responses in under 20 s: 35 | median response time: 70.0 s
  response rate by loyalty card: {0: 0.179, 1: 0.214}
  response rate by whether the last order dates from October-December: {False: 0.167, True: 0.205}
```

Three-quarters of the customers do not respond, and those who do **do not look like** those who do not: customers with the card respond more (21% against 18%), and so do those whose last order is recent (21% against 17%). These rates count only the identified responses, since an anonymous response cannot be linked to a customer: they are therefore all a little underestimated. The file also contains **duplicates** (27 identical responses in all), "5-5-5" responses filled in within seconds, and one-fifth of anonymous responses. These flaws are **built in**: they are there to teach you to be wary of a survey (sections 1.3 and 5.3).

### The "office" files: a workbook and a register export

Two files imitate what you receive in real life.

- **`sales_2025.xlsx`** is an Excel workbook for the year 2025 with three sheets: `Lines` (one order line per row, with the date, the customer, the channel, the product, the category, the quantity, the price, the discount, and the amount), `Products` (the catalog), and `Customers`. Chapter 2 is based on it.
- **`register_export_raw.csv`** is an export from the shop's cash register for the week of November 3 to 9, 2025, **deliberately messy**. The register was set up with European settings: semicolon as separator, decimal comma, `dd/mm/yyyy` dates, Windows encoding (`cp1252`). The file also has two title lines and an empty line, a header repeated on every "page", a few missing amounts, inconsistent capitals, and a total line at the bottom. You will use it to learn how to read a file as it arrives (chapters 2 and 4, then the project).

```python hide-code
xl = pd.read_excel("data/sales_2025.xlsx", sheet_name=None)
print("sales_2025.xlsx:", {k: v.shape for k, v in xl.items()}, "| sum of amounts:", round(float(xl["Lines"]["amount"].sum()), 2))
export_lines = open("data/register_export_raw.csv", "rb").read().decode("cp1252").splitlines()
print("raw export:", len(export_lines), "lines |", sum(1 for x in export_lines if x.startswith("Ticket no.")), "headers | empty amounts:", sum(1 for x in export_lines[4:] if x.endswith(";")))
```
<!--output-->
```text
sales_2025.xlsx: {'Lines': (29827, 13), 'Products': (120, 6), 'Customers': (6000, 5)} | sum of amounts: 1324763.72
raw export: 289 lines | 5 headers | empty amounts: 8
```

The workbook has 29,827 order lines for the year 2025 and a total amount of \$1,324,763.72, the one we obtained in the introduction by two other routes. The export contains 289 lines, of which 5 are headers (the first one and four repeats), and 8 missing amounts.

### The `shop.db` database

The first six tables also exist in a SQLite **database**, a single file that you query in SQL (chapter 3). The tables are connected by identifiers: this is the database **schema**.

```python hide
import sys
sys.path.insert(0, "build")
import style
style.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

tables = {
    "customers": (0.2, 2.9, ["customer_id", "city", "acquisition_channel", "loyalty_card", "…"]),
    "orders": (3.6, 2.9, ["order_id", "order_date", "customer_id", "channel", "promo_code", "…"]),
    "order_lines": (7.1, 2.9, ["line_id", "order_id", "product_id", "quantity", "amount", "…"]),
    "products": (7.1, 0.2, ["product_id", "category", "selling_price", "purchase_cost", "…"]),
    "returns": (3.6, 0.2, ["return_id", "line_id", "reason", "refund_amount", "…"]),
    "daily_activity": (0.2, 0.2, ["date", "order_count", "revenue", "…"]),
}
colors = {"customers": style.BLUE, "orders": style.ORANGE, "order_lines": style.ORANGE, "products": style.AQUA, "returns": style.RED, "daily_activity": style.MUTED}
fig, ax = plt.subplots(figsize=(9.4, 4.6))
ax.set_xlim(0, 10.0); ax.set_ylim(0, 4.6); ax.axis("off")
W, H = 2.7, 1.55
for name, (x, y, cols) in tables.items():
    ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.02,rounding_size=0.08", fc="white", ec=colors[name], lw=1.8))
    ax.add_patch(FancyBboxPatch((x, y + H - 0.38), W, 0.38, boxstyle="round,pad=0.02,rounding_size=0.08", fc=colors[name], ec=colors[name]))
    ax.text(x + W / 2, y + H - 0.19, name, ha="center", va="center", color="white", fontsize=9.5, weight="bold")
    for k, c in enumerate(cols):
        ax.text(x + 0.12, y + H - 0.62 - 0.18 * k, c, fontsize=7.6, color=style.INK2, family="DejaVu Sans Mono")
def link(a, b, rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-", color=style.INK2, lw=1.2, connectionstyle=f"arc3,rad={rad}"))

def tag(x, y, t, ha="center"):
    ax.text(x, y, t, ha=ha, fontsize=8, color=style.INK2, weight="bold")

link((2.9, 3.7), (3.6, 3.7)); tag(3.25, 3.85, "1—n")
link((6.3, 3.7), (7.1, 3.7)); tag(6.7, 3.85, "1—n")
link((8.45, 2.9), (8.45, 1.75)); tag(8.7, 2.3, "n—1", ha="left")
link((7.6, 2.9), (5.0, 1.75)); tag(6.0, 2.55, "1—0..1")
ax.text(1.55, 1.88, "(summarizes the activity\nof each date)", ha="center", fontsize=7.6, color=style.MUTED, style="italic")
style.save(fig, "ch00-database-schema.png")
```
<!--output-->
```text
figure: ch00-database-schema.png
```

![Schema of the shop's database: a customer places several orders, each order contains several lines, each line refers to one product and may lead to a return; the daily activity table summarizes the activity by date. Mock-up drawn with matplotlib.](figures/ch00-database-schema.png)

The links read "a customer places **several** orders, an order contains **several** lines, a line refers to **one** product and leads to **zero or one** return". These shared identifiers (`customer_id`, `order_id`, `product_id`, `line_id`) are what lets you **join** the tables, the theme of chapter 3.

```python hide-code
con = sqlite3.connect("data/shop.db")
print("tables :", [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")])
print("indexes:", [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='index' ORDER BY name")])
print("rows   :", {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ["customers", "products", "orders", "order_lines", "returns", "daily_activity"]})
con.close()
```
<!--output-->
```text
tables : ['customers', 'daily_activity', 'order_lines', 'orders', 'products', 'returns']
indexes: ['idx_line_order', 'idx_line_product', 'idx_ord_customer', 'idx_ord_date']
rows   : {'customers': 6000, 'products': 120, 'orders': 36395, 'order_lines': 83905, 'returns': 5002, 'daily_activity': 1096}
```

The four **indexes** speed up searches by customer, by date, by order, and by product (section 3.5).

### The built-in truth

The script that makes the data wrote known mechanisms into them. Here they are in summary: we will meet them one by one, and you will see that the analysis finds them (or does not, and why).

| What is built in | What we observe | Where we meet it |
|------------------|------------------|----------|
| trend of +6% a year | 11,418 orders in 2023, 12,946 in 2025 (+13.4%) | 1.5 |
| season (dip in January-February and in summer, peak in November-December) | mean daily revenue of \$2,488 in January, \$5,357 in December | 1.5, 2.2 |
| day of the week (Saturday +40%, Sunday −35%) | \$4,634 on Saturdays, \$2,192 on Sundays | 3.1 |
| share of the website: from 35% to 48% in three years | 37.4% in 2023, 46.9% in 2025 | introduction, 1.5 |
| returns: website 9%, social media 7%, shop 3% | 9.0%, 6.7%, 3.1% | 1.2, 3.4, 4.3 |
| advertising spend tied to the season, with a small real effect | correlation of 0.42 with revenue | 1.4 |
| promotions: +18% orders on promotion days | masked by the season and the discount (raw correlation of −0.01 with revenue) | 1.4, Volume III |
| survey: response bias, duplicates, anonymous responses, "5-5-5" | 24.0% distinct responses, 27 duplicates, 20% anonymous | 1.3, 5.3 |

Here is an example of a trap: the raw correlation between promotion day and revenue is **almost zero** (−0.01), even though the promotion does increase orders by 18%. Most promotion days fall in January and early summer, periods when sales are weaker (the nine days at the end of November are the exception), and the discount reduces the amount of the orders that use it: the effects mask each other. This is exactly the kind of situation an analyst must be wary of, and we will meet it again in chapter 1 and in Volume III.

## The working environment

### Python, R, and SQL

The book's calculations are done in **Python** (the pandas, NumPy, SciPy, matplotlib… libraries), in **R** (tidyverse), and in **SQL** (SQLite and DuckDB). Here are the versions used to write this volume; yours may differ, as long as everything runs.

```python hide-code
import platform, subprocess
import importlib.metadata as M
print("python", platform.python_version(), "|", ", ".join(f"{p} {M.version(p)}" for p in ["pandas", "numpy", "scipy", "statsmodels", "matplotlib", "openpyxl", "XlsxWriter", "polars", "duckdb"]))
print("SQLite", sqlite3.sqlite_version)
r = subprocess.run(["Rscript", "-e", "cat(R.version.string)"], capture_output=True, text=True)
print(r.stdout.strip())
```
<!--output-->
```text
python 3.13.3 | pandas 3.0.6, numpy 2.5.3, scipy 1.18.1, statsmodels 0.15.0, matplotlib 3.11.2, openpyxl 3.1.5, XlsxWriter 3.2.9, polars 2.0.0, duckdb 1.5.6
SQLite 3.46.1
R version 4.4.3 (2025-02-28)
```

**SQL**: the queries of chapter 3 are run with **SQLite** (a light engine, with no server), which accepts joins, window functions, and CTEs. The differences with PostgreSQL, MySQL, SQL Server, and Oracle are described in section 3.6, but **those engines are not run here**: we say so each time.

### The spreadsheet: Excel, LibreOffice, and our mock-ups

A point of honesty. **Excel is not installed** on the machine that produced this book, but **LibreOffice Calc**, a free spreadsheet that reads Excel files, is. The formulas of chapter 2 were therefore **written into workbooks, recalculated by LibreOffice, and compared with the results from pandas**: every result quoted is calculated, not copied. Three limits to keep in mind:

- the **screenshots** are **mock-ups drawn** with matplotlib, not captures of Excel;
- the names of menus and functions vary with the **version** and the **language** of Excel: we write formulas with their English names (`SUMIFS`); the same workbook opened in Excel set to another language shows translated names (`SOMME.SI.ENS` in French), and a correspondence table gives the main ones; check in your version;
- what cannot be run here (real pivot tables, Power Query, Power Pivot, macros, Google Sheets, Data Studio) is marked **"not run here"**, with a calculated equivalent when possible.

### Regenerating the data and redoing the calculations

The whole `data/` folder is regenerated identically by one script, and the book's calculations are replayed by `make check` (which verifies that every output is unchanged).

```bash noexec
python build/shop_data_a1.py      # regenerates data/ (a few seconds, fixed seeds)
make check                        # reruns every code block and reports any difference
make pdf                          # rebuilds the book and the workbook as PDFs
```

## Conventions of the volume

- **Currency and cities**: amounts in **\$**; cities "City A" to "City T"; channels `Shop`, `Website`, `Social` (written like this, in code font, when they are data values).
- **Numbers**: we write them the American way (comma for thousands, decimal point) in the text, and program outputs use the decimal point too. Only the register export uses the European way (decimal comma).
- **Dates**: `yyyy-mm-dd` in the data and the queries (unambiguous); `mm/dd/yyyy` in the spreadsheets; `dd/mm/yyyy` in the European-style register export.
- **Randomness**: every simulation sets its **seed** (`np.random.default_rng(42)`, for example), so your results are identical to ours.
- **Anonymity**: no real names, whether of shops, people, or places. The names of tools and libraries, on the other hand, are real.
- **Boxes**: 💡 intuition · 📐 for those who want the formula · 🧪 experiment · ⚠️ pitfall · ✅ key takeaways · 🧭 signpost or optional section · 📒 practice · 📦 data.

> ✅ **Key takeaways.** The shop's data are **simulated**: 36,395 orders, 83,905 lines, 6,000 customers, 120 products, three years, plus a survey, an Excel workbook, a messy register export, and a SQLite database. The **built-in truth** lets you judge what the analysis recovers. The Excel formulas are checked with LibreOffice, the screenshots are mock-ups, and everything is regenerated by a script.
