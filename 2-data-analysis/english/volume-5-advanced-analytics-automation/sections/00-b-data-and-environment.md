# The Volume's Map, Data, and Environment

This section serves as a reference: the **catalog of datasets**, the **truth files**, the **environment** you need to redo the examples, what the volume **runs** and what it only **describes**, and the writing **conventions**. It takes ten minutes to read.

## The datasets

Everything is **simulated**, with fixed seeds. The volume takes over the datasets of Volume III **unchanged** (`build/analysis_data_a3.py`, built on the shop's database from Volumes I and II) and adds, for chapter 4, two portfolios from **fictional** institutions, produced by `build/risk_data_a5.py`: a small **auto insurer** and a small **bank**. When it needs to, each chapter also creates its own small datasets (price histories, monthly file deliveries, a set of questions), kept in `data/` under the prefix `ch0N-`.

```python hide
import os
import numpy as np
import pandas as pd

tables = {f[:-4]: pd.read_csv(f"data/{f}") for f in sorted(os.listdir("data")) if f.endswith(".csv") and not f.startswith("ch0")}
```

The last column says which chapters (book or workbook) use the file.

| File | Contents | Rows | Main use |
|--------------------------------|------------------------------------|----------------|----------------------|
| `customers.csv` | customers (signup, birth year, city, acquisition channel, loyalty card) | 6,000 | chapters 1 to 3 and 5 |
| `products.csv` | catalog (category, price, purchase cost, supplier); **60 names for 120 products** | 120 | chapters 1 to 3 and 5 |
| `orders.csv` | one row per order (date, customer, channel, delivery, promo code) | 36,395 | chapters 1 to 3 and 5 |
| `order_lines.csv` | one row per item in an order | 83,905 | chapters 1 to 3 and 5 |
| `returns.csv` | returned lines | 5,002 | chapters 1, 3, and 5 |
| `daily_activity.csv` | one row per day: orders, revenue, weather, promotion, advertising | 1,096 | chapter 3 (forecasting) |
| `deliveries.csv` | deliveries of the Website and Social orders | 19,420 | chapters 1, 2, and 5, project |
| `daily_stock.csv` | stock level of 20 products in 2025 | 7,300 | chapter 1 (types of facts) |
| `monthly_income_statement.csv` | the shop's income statement | 36 | chapter 1 (reconciliation) |
| `web_sessions.csv`, `campaigns.csv`, `budget_actual_2025.csv`, `annual_balance_sheet.csv`, `industry_benchmark.csv`, `purchase_orders.csv` | website traffic, advertising, budget, balance sheet, industry, purchasing | 127,022; 36; 216; 3; 12; 1,500 | not used here, kept for continuity |
| `ab_email.csv`, `ab_site.csv`, `daily_incidents.csv`, `employees.csv`, `employee_years.csv`, `departures.csv` | other datasets of Volume III | — | not used here, kept for continuity |
| `policies.csv` | **new**: 30,000 auto insurance policies (driver's age, zone, power, use, bonus-malus, channel) | 30,000 | chapter 4 |
| `exposures.csv` | policy-years: exposure, annual premium, earned premium | 84,875 | chapter 4 |
| `claims.csv`, `payments.csv` | claims reported by December 31, 2025, and their payments | 5,113; 7,093 | chapter 4 |
| `loans.csv` | **new**: 12,000 loans originated from January 2022 to June 2025 | 12,000 | chapter 4 |
| `monthly_tracking.csv` | one row per loan per month: balance, days past due, incidents, overdraft | 229,747 | chapter 4 |

```python hide
expected = {"customers": 6000, "products": 120, "orders": 36395, "order_lines": 83905, "returns": 5002, "daily_activity": 1096, "web_sessions": 127022, "campaigns": 36,
            "budget_actual_2025": 216, "monthly_income_statement": 36, "annual_balance_sheet": 3, "industry_benchmark": 12, "deliveries": 19420, "purchase_orders": 1500, "daily_stock": 7300,
            "policies": 30000, "exposures": 84875, "claims": 5113, "payments": 7093, "loans": 12000, "monthly_tracking": 229747}
for name, n in expected.items():
    assert len(tables[name]) == n, (name, len(tables[name]))
print("all the row counts in the table are exact")
```
<!--output-->
```text
all the row counts in the table are exact
```

### The two fictional institutions of chapter 4

The **insurer** sells auto insurance policies; its tables cover 2021 to 2025, valued as of **December 31, 2025**. A row of `claims.csv` is a claim **reported** by that date: accidents that happened at the end of 2025 but are not yet known are missing from it, as in real life. The **bank** lends to individuals and to businesses; `monthly_tracking.csv` follows each loan until its default (90 days past due), its repayment, or the end of the tracking period. No name, no country, and no supervisory authority exists in these data: the "thresholds" in the reporting examples are **invented**, and labeled as such.

```python
print(tables["claims"].head(3).to_string(index=False))
```
<!--output-->
```text
claim_id policy_id accident_date report_date            type status  paid_amount  case_reserve
 C000001    P00001    2024-01-16  2024-02-08 Property damage Closed      3621.78          0.00
 C000002    P00008    2024-08-28  2024-09-14 Property damage Closed      2313.84          0.00
 C000003    P00012    2025-04-26  2025-04-28   Bodily injury   Open         0.00       8841.08
```

## The truth files

As in the previous volumes, the **simulated** data carry their **built-in truth**, described in the generator's docstring (`risk_data_a5.py` for chapter 4). Three files give it as tables, which **never** happens in real life: `truth_claims.csv` (the true final cost of each claim), `truth_loans.csv` (the age at which a loan will default, and whether the default is sudden), and `truth_incidents.csv` (Volume III). We use them **after** the analysis to judge a method ("was the calculated reserve right?", "would the alert have given warning?"), never during it.

## Regenerating the data

One command rebuilds everything, from the volume's folder. The data come out identical every time (fixed seeds).

```bash noexec
python build/risk_data_a5.py        # rewrites data/*.csv (Volume III datasets + insurer + bank)
```

## The environment

Here are the tools of the volume, and what each one is for.

| Need | Tool | Chapters |
|---|---|---|
| Handle the data | **pandas**, **SQL** | all |
| Local warehouse | **DuckDB** (a column-oriented database, in a file or in memory), Parquet | 1, 2, 5 |
| Scheduling | **cron** (the syntax), **APScheduler** | 2 |
| Logging and checks | `logging`, **pandera** | 2 |
| Email and APIs | `smtplib` with an **aiosmtpd** test server; **FastAPI**/`requests` | 2 |
| Models | **scikit-learn**, **statsmodels**, LightGBM (for comparison) | 3, 4 |
| SQL validation | **sqlglot** | 5 |
| Figures | **matplotlib** (the book's style) | all |

```python
from importlib.metadata import version
packages = ["pandas", "duckdb", "scikit-learn", "statsmodels", "APScheduler", "sqlglot"]
print({p: version(p) for p in packages})
```
<!--output-->
```text
{'pandas': '3.0.6', 'duckdb': '1.5.6', 'scikit-learn': '1.9.1', 'statsmodels': '0.15.0', 'APScheduler': '3.11.3', 'sqlglot': '30.21.0'}
```

### What the volume runs, and what it describes

- **Run**: everything that works on an ordinary computer with no account and no paid service: DuckDB, Parquet, local scheduling, a test mail server, a local API, scikit-learn and statsmodels models, SQL query validation.
- **Described, not run**: cloud warehouses (BigQuery, Snowflake, Redshift, Azure Synapse), orchestrators and transformation tools (Airflow, dbt, Power Automate), robotic process automation (UiPath), no-code machine learning tools, and any hosted language model service. To explain the principle, the book sometimes writes a **teaching toy** (a mini task-graph runner, dbt-style "SQL models"): it is presented as such, and does not claim to reproduce the product. The menus and parameter names of these tools change: *check the documentation of your version*.
- **No screenshots of commercial products**: the volume shows drawn diagrams and screenshots of pages produced by its own programs.

> ⚠️ **Pitfall.** A configuration example for a tool that was not run (a task-graph file, a query in a given dialect) is **not verified** here. It illustrates a principle; before copying it, try it in your own environment.

## Conventions

- **Currency and names**: amounts are in dollars; the cities are called "City A" to "City T" and the regions "Region 1" to "Region 4"; no one is named ("the owner", "the risk department", "the credit committee"). Selling prices **include** an example sales tax of 20% (in the United States, sales tax is usually added on top of the displayed price): "before tax" therefore means the amount divided by 1.2.
- **Dates**: the picture of the shop is taken on December 31, 2025, like those of the insurer and the bank. When a table or a chart is weekly, the week runs from **Monday to Sunday**.
- **Seeds**: every simulation sets its seed.
- **Built-in truth**: when there is one, it is revealed **after** the analysis.
- **Rule frameworks**: when a chapter mentions international rules (prudential or accounting), it is **as an example of a family of rules**; no official threshold is reproduced, and no regulatory format is imitated.

> ✅ **Key takeaways.** The data are fictional and their truth is known: they are there to teach you to **build reliable systems**, not to measure a real portfolio. The book claims nothing about a product it does not run.
