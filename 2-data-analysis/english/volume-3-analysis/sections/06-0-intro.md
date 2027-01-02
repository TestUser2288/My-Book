# Chapter 6: KPI Design and Metric Frameworks

> "What gets measured gets managed, provided you know what you are measuring, and why."

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch06 as O
D = os.environ["DATA"]
d = O.load(D)
k25, k24 = O.kpis(d, 2025), O.kpis(d, 2024)
print("order lines:", len(d["x"]), "| sessions:", len(d["sess"]), "| deliveries:", len(d["deliv"]))
```
<!--output-->
```text
order lines: 83905 | sessions: 127022 | deliveries: 19420
```

One Monday in January, the owner walks into your office with a stack of paper. "Every Monday, I get **forty numbers**: revenue by day, by channel, by category, the number of visits, the number of returns, the stock of every product, the delivery times… I spend an hour on them, I no longer know what matters, and last week I discovered a delivery problem **three weeks after** it had started. **Which ones should I follow?**"

It is one of the questions analysts hear most often, and one of the most badly framed: people think they are asking for a list, when they are asking for **a way to decide**. A number is a KPI only if it leads to action. The previous chapters of this volume taught you to **explore**, to **test**, to **explain**, and to **forecast**; this one teaches you to **choose what you look at, every week, and under what conditions you can trust it**.

## The path of this chapter

The chapter follows the owner's question, from the definition of a number to the reading of its changes.

- **6.1 What makes a good KPI.** A KPI (*key performance indicator*) is a number that is **tied to a decision**, **defined in writing**, and **hard to game**. We compute a dozen of the shop's indicators, with a single piece of code, and we flush out the calculation traps and the side effects: what happens when the number becomes a goal.
- **6.2 Metric trees and frameworks.** An overall number (revenue) **breaks down** into factors (traffic, conversion, order value): the tree tells you **where to look** when the number moves. We also compare the best-known frameworks (balanced scorecard, AARRR, OKR, North Star) with a critical eye.
- **6.3 Targets, baselines, and thresholds.** A number with nothing to compare it to says nothing. We see what a target is made of, which baselines to use (previous year, budget, industry), how to draw **alert thresholds** based on the real variability, and how to tell **noise from signal**.

The chapter ends with a **one-page dashboard** and a **KPI dictionary** that the owner can read in five minutes.

> 💡 **Intuition.** A dashboard is not a photo album of the data: it is an **instrument panel**. A pilot does not watch every dial all the time; they follow a few, whose normal values they know, and they know what they will do if one of them leaves its zone.

## The chapter's data

We go back to the shop of the previous chapters (Volume I, and Volume III, chapter 1). Everything is **simulated**, and the built-in truth is known (docstring of `build/analysis_data_a3.py`); we reveal it when it sheds light on an indicator.

> 📦 **The data.** `orders.csv` and `order_lines.csv` (2023 to 2025), `products.csv`, `returns.csv`, `customers.csv`, `daily_activity.csv`, `web_sessions.csv` (127,022 website sessions in 2025), `deliveries.csv`, `daily_stock.csv` (20 products in 2025), `budget_actual_2025.csv`, `monthly_income_statement.csv`, `annual_balance_sheet.csv`, and `industry_benchmark.csv` (**fictional** median and quartiles of the industry). As in Volume I, the shop's prices include sales tax (in the US, it is usually added at the register); the rate is set at 20% **for illustration**.

The data do not all cover the same periods: website sessions and stock levels are available only for **2025**, while orders go back to 2023. When an indicator exists only for 2025, we will say so; that is already a lesson of this chapter: **an indicator with no history cannot be compared with its own past**.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.6 and exercises 6.1 to 6.12; each one points to the section of the book that sheds light on it.
