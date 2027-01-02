# The Volume's Map, Data, and Environment

This section opens the volume with four things: the **map of the chapters**, the **catalog of datasets** (with, for each one, what we know about it in advance), how to use the **truth files**, and the **environment** you need to redo all the calculations.

## The volume's map

Each chapter answers one of the owner's questions. Chapters 1 to 6 form the core path and are best read in order; the sections marked ➕ are optional, and chapters 7 to 13 are **entirely supplementary**: read them as you need them.

| Chapter | Question asked | Contents |
|---|---|---|
| **1. Exploratory Data Analysis** | "What do these data really contain?" | univariate, bivariate, and multivariate analysis, patterns and anomalies; ➕ EDA checklist |
| **2. Hypothesis Tests, A/B Tests, and Correlation** | "Does the new email work better?" | essential tests, designing and reading an A/B test, correlation; ➕ test catalog; ➕ power and sample size |
| **3. Regression for Business Questions** | "What makes my sales go up and down?" | linear regression, reading coefficients, ➕ logistic regression |
| **4. Segmentation and Cohort Analysis** | "What types of customers do I have, and do they stay?" | segmentation, cohorts; ➕ RFM, customer lifetime value, churn; ➕ funnels |
| **5. Time Series and Trend Analysis** | "How much will we sell in December?" | trend, seasonality, moving averages, simple forecasts; ➕ planning |
| **6. KPI Design and Metric Frameworks** | "Which numbers should I follow every week?" | a good metric, metric trees, targets and thresholds |
| **➕ 7. Variance and Root-Cause Analysis** | "Why did we miss the budget?" | budget versus actual, price-volume-mix, causes |
| **➕ 8. Pareto, ABC Analysis, and Benchmarking** | "Where should I focus my efforts?" | Pareto, ABC analysis, internal and external comparison |
| **➕ 9. Financial Analysis** | "Is the shop profitable?" | income statement, balance sheet, ratios, break-even point |
| **➕ 10. Marketing and Web Analytics** | "Where do my customers come from, and does my advertising money pay off?" | sessions, funnel, acquisition cost, attribution |
| **➕ 11. Operations and Supply Chain Analytics** | "Why are deliveries late?" | service level, inventory, suppliers |
| **➕ 12. HR Analytics** | "Why do people leave?" | turnover, pay and equity, predicting departures |
| **➕ 13. Sensitivity Analysis, Simulation, and Scenarios** | "What if our purchase prices went up by 5%?" | tornado chart, Monte Carlo, scenarios |
| **Volume project (workbook)** | "Answer a real question, from end to end" | one question, data, a method, a recommendation |

## The datasets

Everything is **simulated**, with fixed seeds, by the script `build/analysis_data_a3.py`: your results will be identical to the book's. The script starts from the shop's database of Volumes I and II (customers, orders, lines, returns, daily activity), taken over **unchanged**, and adds datasets made for analysis: A/B tests, web sessions, budget, accounts, logistics, human resources. These datasets are **already clean**: cleaning was the subject of Volume II; here we analyze. No data come from a real company.

```python hide
import os, glob
import numpy as np
import pandas as pd

def load(name, **kw):
    return pd.read_csv(f"data/{name}", **kw)

tables = {f[:-4]: load(f) for f in sorted(os.listdir("data")) if f.endswith(".csv")}
```

Here is the catalog. The "Chapters" column lists the chapters of the book whose calculations read the file.

| File | Contents | Rows | Chapters | Truth known? |
|--------------------------------|------------------------------|---------|-------------|---------------|
| `customers.csv` | customers (signup, birth year, city, acquisition channel, loyalty card) | 6,000 | 1, 2, 4, 6, 8, 10 | yes (Volume I) |
| `products.csv` | catalog (category, price, purchase cost, supplier) | 120 | 1 to 4, 6 to 11, 13 | yes |
| `orders.csv` | one row per order (date, customer, channel, delivery, promo code) | 36,395 | 1 to 10, 13 | yes |
| `order_lines.csv` | one row per item in an order | 83,905 | 1 to 11, 13 | yes |
| `returns.csv` | returned lines | 5,002 | 1 to 4, 6, 8, 11, 13 | yes |
| `daily_activity.csv` | one row per day: orders, revenue, weather, promotion, advertising | 1,096 | 1, 2, 3, 5, 6, 7, 13 | yes (built-in effects) |
| `daily_incidents.csv` | the same series with **injected incidents** | 1,097 | 1, 5 | yes (see "The truth files") |
| `ab_email.csv` | test of an email subject line (A versus B) | 12,000 | 2 | yes (true effect known) |
| `ab_site.csv` | test of a new checkout page | 38,622 | 2 | yes (true effect known) |
| `web_sessions.csv` | website sessions in 2025: source, device, funnel | 127,022 | 2, 4, 6, 8, 10, 13 | partly |
| `campaigns.csv` | monthly advertising spend by source | 36 | 6, 9, 10, 13 | yes |
| `budget_actual_2025.csv` | budget and actuals by month, category, and channel | 216 | 6, 7 | yes |
| `industry_benchmark.csv` | **fictional** median and quartiles of an industry | 12 | 6, 8, 9 | by construction |
| `monthly_income_statement.csv` | monthly income statement (36 months) | 36 | 6, 8, 9, 13 | yes |
| `annual_balance_sheet.csv` | balance sheet 2023–2025 | 3 | 6, 8, 9 | yes |
| `deliveries.csv` | deliveries of the Website and Social orders | 19,420 | 1, 6, 8, 11, 13 | yes (carriers) |
| `purchase_orders.csv` | orders placed with suppliers, and lead times | 1,500 | 11 | yes (Supplier E) |
| `daily_stock.csv` | stock level of 20 products in 2025 | 7,300 | 6, 7, 8, 11 | yes |
| `employees.csv`, `employee_years.csv`, `departures.csv` | employees, employee-years, departures | 64; 245; 20 | 12 | yes (drivers of departures) |

```python hide
expected = {"customers": 6000, "products": 120, "orders": 36395, "order_lines": 83905, "returns": 5002, "daily_activity": 1096, "daily_incidents": 1097, "ab_email": 12000,
            "ab_site": 38622, "web_sessions": 127022, "campaigns": 36, "budget_actual_2025": 216, "industry_benchmark": 12, "monthly_income_statement": 36, "annual_balance_sheet": 3,
            "deliveries": 19420, "purchase_orders": 1500, "daily_stock": 7300, "employees": 64, "employee_years": 245, "departures": 20}
for name, n in expected.items():
    assert len(tables[name]) == n, (name, len(tables[name]))
print("all the row counts in the table are exact")
```
<!--output-->
```text
all the row counts in the table are exact
```

### The shop's database

This is the database of the previous volumes. Here is a reminder of its columns.

| Table | Main columns |
|----------------|------------------------------------------------------------|
| `customers` | `customer_id`, `signup_date`, `birth_year`, `city`, `acquisition_channel`, `loyalty_card` (0/1), `valid_email`, `marketing_consent` |
| `products` | `product_id`, `product_name`, `category`, `selling_price`, `purchase_cost`, `supplier`, `launch_date` |
| `orders` | `order_id`, `order_date`, `order_time`, `customer_id`, `channel` (Shop, Website, Social), `delivery_mode`, `promo_code` |
| `order_lines` | `line_id`, `order_id`, `product_id`, `quantity`, `unit_price`, `discount_pct`, `amount` |
| `returns` | `return_id`, `line_id`, `return_date`, `reason`, `refund_amount` |
| `daily_activity` | `date`, `weekday`, `order_count`, `revenue`, `avg_temp`, `rain_mm`, `promo_active`, `ad_spend` |

> ⚠️ **A trap inherited from Volume I.** The catalog has 120 products but only **60 distinct names**: each name is carried by two products at different prices. In this volume, **we always identify a product by `product_id`**, never by its name.

The built-in truth of this database (docstring of `shop_data_a1.py`) is useful from chapter 1 on. **Orders** go up by 18% on promotion days and by 1.5% for every \$1,000 of weekly advertising spend; on rainy days they go down by 8% in the Shop channel and up by 5% in the Website channel. The trend is +6% a year; the season dips in January and February and in the summer, and peaks in November and December; Saturday weighs +40% and Sunday −35%. You will therefore be able to measure what your analyses recover.

```python hide-code
orders, lines, customers, returns = tables["orders"], tables["order_lines"], tables["customers"], tables["returns"]
print("period of the orders:", orders["order_date"].min(), "to", orders["order_date"].max(), "| channels:", orders["channel"].value_counts().to_dict())
print("lines per order:", round(len(lines) / len(orders), 2), "| return rate (lines):", f"{len(returns) / len(lines):.1%}")
print("products:", tables["products"]["product_id"].nunique(), "| distinct names:", tables["products"]["product_name"].nunique())
```
<!--output-->
```text
period of the orders: 2023-01-01 to 2025-12-31 | channels: {'Shop': 16975, 'Website': 15463, 'Social': 3957}
lines per order: 2.31 | return rate (lines): 6.0%
products: 120 | distinct names: 60
```

### The datasets made for analysis

Each added dataset has its own columns and its own built-in rule, summarized here.

| Dataset | Main columns | What was built into it |
|----------------------------|------------------------------------|------------------------------|
| `daily_incidents` | same as `daily_activity` | a website outage (3 days), a large order from a business (+\$4,200), an entry error (×10), a closure (2 days), a day recorded twice; `truth_incidents.csv` lists them |
| `ab_email` | `contact_id`, `group` (A/B), `send_hour`, `is_customer`, `opened`, `clicked`, `purchase_7d`, `amount_7d` | B is opened more often; the true effect on purchases is +0.4 points, **too small to be detected reliably** with this sample size |
| `ab_site` | `session_id`, `date`, `group`, `device`, `new_visitor`, `ordered`, `amount` | the effect exists **on mobile only**; the groups are not balanced (**SRM**, sample ratio mismatch) |
| `web_sessions` | `session_id`, `date`, `source`, `device`, `new_visitor`, `page_views`, `duration_s`, `add_to_cart`, `checkout_started`, `ordered`, `order_id` | conversion by source: email ≈ 9%, direct ≈ 7%, organic ≈ 4%, referral ≈ 3.5%, paid ≈ 3%, social ≈ 2% |
| `campaigns` | `month`, `source`, `spend`, `impressions`, `clicks` | three sources we pay for (paid, email, social), stronger in November and December |
| `budget_actual_2025` | `month`, `category`, `channel`, `revenue_budget`, `revenue_actual`, `quantity_*`, `avg_price_*`, `margin_*` | budget = actual 2024 × 1.08, with planning errors by category |
| `industry_benchmark` | `indicator`, `unit`, `industry_median`, `quartile_1`, `quartile_3` | **fictional** values for an "industry" |
| `monthly_income_statement` | `month`, `revenue_before_tax`, `purchases`, `gross_margin`, `staff_costs`, `rent_utilities`, `marketing`, `delivery`, … , `operating_income` | example sales tax of 20%; fixed and variable costs |
| `annual_balance_sheet` | `year`, `net_fixed_assets`, `inventory`, `receivables`, `cash`, `payables`, `other_liabilities`, `equity`, `loan`, … | a balance sheet that balances, three fiscal years |
| `deliveries` | `order_id`, `carrier`, `ship_date`, `delivery_date`, `promised_days`, `damaged`, `late` | Carrier C is slower and damages more parcels; December is a month of delays |
| `purchase_orders` | `supplier`, `product_id`, `promised_days`, `actual_days`, `ordered_quantity`, `received_quantity` | Supplier E is unreliable |
| `daily_stock` | `product_id`, `date`, `closing_stock`, `demand`, `stockout`, `reorder_point` | a restocking policy based on a reorder point, with random lead times |
| `employee_years` | `employee_id`, `year`, `job`, `site`, `gender`, `tenure`, `monthly_gross_salary`, `monthly_overtime_hours`, `absence_days`, `rating`, `promotion`, `left_during_year` | the risk of leaving rises with overtime and with a salary below the median for the job, and falls after a promotion; a 3% pay gap between women and men that the job does not explain |

```python hide-code
em, es, sw = tables["ab_email"], tables["ab_site"], tables["web_sessions"]
print("ab_email:", em.groupby("group").size().to_dict(), "| purchase rate of A and B:", em.groupby("group")["purchase_7d"].mean().round(4).to_dict())
print("ab_site: sessions per group", es.groupby("group").size().to_dict(), "| share of B:", round((es["group"] == "B").mean(), 3))
print("web_sessions: orders", int(sw["ordered"].sum()), "| overall conversion:", f"{round(sw['ordered'].mean() * 100, 2)}%")
dlv = tables["deliveries"]
print("deliveries: share late", f"{dlv['late'].mean():.1%}", "| by carrier (%):", (dlv.groupby("carrier")["late"].mean() * 100).round(1).to_dict())
ey = tables["employee_years"]
print("HR: employees", ey["employee_id"].nunique(), "| employee-years", len(ey), "| departures", int(ey["left_during_year"].sum()))
```
<!--output-->
```text
ab_email: {'A': 6000, 'B': 6000} | purchase rate of A and B: {'A': 0.0292, 'B': 0.0338}
ab_site: sessions per group {'A': 20048, 'B': 18574} | share of B: 0.481
web_sessions: orders 6078 | overall conversion: 4.78%
deliveries: share late 26.6% | by carrier (%): {'Carrier A': 16.0, 'Carrier B': 26.6, 'Carrier C': 51.0}
HR: employees 64 | employee-years 245 | departures 20
```

The numbers already show what the chapters will explore: a mailing list of 12,000 contacts cut into two equal groups, a 52/48 split in the website test (which does not look like a 50/50 random draw), 6,078 Website orders attached to sessions, and an HR dataset with only 20 departures, to be treated with caution.

> ⚠️ **Small samples.** `employee_years` contains only 20 departures, `annual_balance_sheet` only 3 rows, `campaigns` only 36: conclusions drawn from so few rows are fragile, and the chapters concerned say so. Knowing **when the data do not allow a conclusion** is part of the analysis.

> ⚠️ **Data about a group.** The employees in the HR dataset are those of a **group** the shop belongs to (warehouse and head office included): not all of them are paid through the shop's income statement. So the two datasets do not match, and we will not try to reconcile them.

## The truth files

Two sources act as an **answer key**: `truth_incidents.csv` (the five incidents injected into `daily_incidents.csv`, in 8 rows, one per affected day, with the date, the type, and the description) and, for the other datasets, the **docstring of `build/analysis_data_a3.py`**, which records the rule built into each one. You open them **after** you have done your analysis, to measure what you recovered and what you missed: never to decide what the analysis should contain.

```python hide-code
v = tables["truth_incidents"]
print(v[["date", "type"]].to_string(index=False))
```
<!--output-->
```text
      date          type
2025-03-12   site_outage
2025-03-13   site_outage
2025-03-14   site_outage
2025-06-18     b2b_order
2025-09-09   entry_error
2025-04-28  shop_closure
2025-04-29  shop_closure
2025-10-20 duplicate_day
```

## Regenerating the data

The script runs in a few seconds and reproduces **exactly** the same files (fixed seeds). Run it from the volume's folder:

```bash noexec
python build/analysis_data_a3.py        # rewrites data/*.csv
```

If you change the data, rerun the chapter's calculations too: several results we quote (for example, whether an A/B test detects an effect or not) depend on the **seed** and on the **draw**, and another draw would give other numbers, sometimes another conclusion.

## The environment

The volume uses the tools of the previous two volumes; here is what each one is for. The calculations are done in Python, to keep the focus on the methods; most of them can be redone in SQL, in R, or in a spreadsheet with the techniques of Volume I.

| Need | Tool | Chapters |
|---|---|---|
| Handle the data | **pandas** | all |
| Tests and probability distributions | **scipy.stats**, **statsmodels** | 1, 2, 3, 6, 11, 12, 13 |
| Regressions and time series | **statsmodels** (OLS, logit, decomposition, exponential smoothing) | 1, 3, 5, 9 to 13 |
| Segmentation and classification | **scikit-learn** (k-means, model evaluation) | 3, 4, 12 |
| Charts | **matplotlib** (the book's style) | all |
| Cross-checks in SQL | DuckDB, SQLite | workbook: how to use it, and chapter 6 |
| Cross-checks in R | **tidyverse** | workbook: how to use it |
| Web analytics and BI tools | Google Analytics and dashboard tools: **not run here** | 10 |

The volume needs **no** new library compared with the previous volumes. Versions used for this book:

```python
from importlib.metadata import version
print({p: version(p) for p in ["pandas", "numpy", "scipy", "statsmodels", "scikit-learn", "matplotlib"]})
```
<!--output-->
```text
{'pandas': '3.0.6', 'numpy': '2.5.3', 'scipy': '1.18.1', 'statsmodels': '0.15.0', 'scikit-learn': '1.9.1', 'matplotlib': '3.11.2'}
```

> 🧭 **Spreadsheets and commercial tools.** Excel is not installed on the machine that produces this book, and this volume shows neither spreadsheet formulas nor screenshots: every figure is drawn by the book's code. Commercial tools (Google Analytics, for example) are described, never run or reproduced.

## Conventions

- **Currency and names**: amounts are in dollars, the cities are called "City A" to "City T", and no one is named. Selling prices **include** an example sales tax of 20% (in the United States, sales tax is usually added on top of the displayed price); the accounts are before tax.
- **Dates**: we analyze the year 2025 (and 2023–2024 for trends), with the picture taken on December 31, 2025.
- **Seeds**: every simulation sets its seed, so that the results can be reproduced.
- **Order for reading a result**: estimate, uncertainty, what it allows you to conclude, what it does not allow you to conclude (see the introduction).
- **Built-in truth**: when there is one, it is revealed **after** the analysis.

> ✅ **Key takeaways.** The data are fictional, clean, and their truth is known: they are there to teach you to **choose a method** and to **measure what it recovers**. The volume has thirteen chapters, six of them core; each chapter answers one of the owner's questions, and each dataset says in advance what you should be able to find in it.
