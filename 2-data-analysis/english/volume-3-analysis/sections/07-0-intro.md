# Chapter 7: ➕ Variance and Root-Cause Analysis

> "A variance is not an answer: it is a question that the budget puts to reality."

> 🧭 **Supplementary chapter.** It is optional: the rest of the volume does not assume it. It shows how to go from a number that "does not match the budget" to an explanation **in figures** (breaking the variance down), then to a **cause** you can defend (testing hypotheses), or to the honest admission that no conclusion is possible.

At the January meeting, the owner states the problem: "*Revenue for 2025 is 3.6% above budget and margin 8.6% above, and yet the Shop channel is below budget on both. What happened? And what do I change for 2026?*"

That is two questions in one. The first is **descriptive**: *where* are the variances, and *what* are they made of? The second is **causal**: *why*? They do not call for the same methods, and confusing the two is the classic mistake: a variance gets explained by the first plausible story, without anyone having checked it.

## The path through this chapter

- **7.1 Budget versus actual**: reading a variance (absolute, relative, favorable or unfavorable), building the variance table, deciding which variances deserve an explanation, and recognizing the pitfalls (offsetting variances, an unrealistic budget, periods that do not match).
- **7.2 Breaking down a variance (price, volume, mix)**: splitting the revenue variance, then the margin variance, into effects that **add up exactly** to the total variance.
- **7.3 Finding the causes**: the five whys, the fishbone diagram, **testable** hypotheses that we test with the data, and how to write an honest conclusion.

## The chapter's data

The file `budget_actual_2025.csv` gives, for each month of 2025, each category, and each channel, the budget and the actual figures (revenue, quantities, average price, margin). Revenue and prices include the 20% example sales tax, as everywhere in the shop's files; the margin is computed before tax. The budget was built from the **actual figures of 2024**, multiplied by a growth coefficient, with a few planning errors depending on the category: this is what most companies do. To test hypotheses, we also use the shop's database (`orders.csv`, `order_lines.csv`, `products.csv`), the daily activity (`daily_activity.csv`), and the stock of the twenty best-selling products (`daily_stock.csv`). All the data are **simulated**; the built-in truth is in the docstring of `build/analysis_data_a3.py`.

In this chapter, **Shop**, **Website**, and **Social** with a capital letter are the three sales channels; "the shop" is the whole business.

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch07 as O

D = os.environ["DATA"]
read = lambda name, **kw: pd.read_csv(os.path.join(D, name), **kw)
bud = read("budget_actual_2025.csv")
orders = read("orders.csv", parse_dates=["order_date"])
lines = read("order_lines.csv")
prod = read("products.csv")
days = read("daily_activity.csv", parse_dates=["date"])
stock = read("daily_stock.csv", parse_dates=["date"])
orders["year"] = orders["order_date"].dt.year
SALES_TAX = 0.20
```
