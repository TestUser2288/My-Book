# Chapter 8: ➕ Pareto, ABC Analysis, and Benchmarking

> "Counting everything is pointless: you need to know what counts, and compared with whom."

> 🧭 **Supplementary chapter.** It is optional: the rest of the volume does not rely on it. It presents two **prioritization** tools that are widely used in business: ranking what weighs the most (Pareto, ABC), and seeing where you stand relative to reference points (benchmarking).

The owner comes back with a two-headed question: "*Which products really matter to the shop, and where should I put my energy and my stock? And, deep down, am I doing well compared with the other shops in my industry?*"

The first question is a matter of **concentration**: do a few products, a few customers, make up most of the revenue? The second is a matter of **comparison**: a number is neither good nor bad in itself, only relative to a reference. Both have the same trap: giving a clear-cut, reassuring answer that is **simpler than what the data allow**.

## The path through this chapter

- **8.1 Pareto and ABC analysis**: draw a Pareto curve, test the "80/20" rule on products, customers, and returns, build classes A, B, and C, cross them with margin and with the regularity of demand, and avoid the pitfalls.
- **8.2 Internal and external benchmarking**: compare channels, categories, and months with one another, then the shop with its industry (with **fictitious** data), read a positioning, and decide what to do about a gap.

## The chapter's data

We use the shop's orders, order lines, products, returns, and customers (2023–2025), as well as the website's sessions, the income statement and the balance sheet, the deliveries, and the daily stock to calculate indicators. The file `industry_benchmark.csv` gives, for twelve indicators, a **median** and two **quartiles** for an industry: these numbers are **fictitious**, made up for the exercise, and describe no real industry. All the data are **simulated**; the built-in truth is in the docstring of `build/analysis_data_a3.py`.

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch08 as O

D = os.environ["DATA"]
orders, lg, prod, ret, cust = O.load(D)
industry = pd.read_csv(os.path.join(D, "industry_benchmark.csv"))
l25 = lg[lg["year"] == 2025]
```
