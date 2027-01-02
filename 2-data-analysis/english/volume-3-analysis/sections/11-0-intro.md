# Chapter 11: ➕ Operations and Supply Chain Analytics

> "A customer does not judge your warehouse: they judge the day the parcel arrives."

> 🧭 **Supplementary chapter.** It is entirely optional: the rest of the volume does not rely on it. It applies the tools of chapters 1 and 2 (distributions, confidence intervals, comparing proportions) to questions of **operations**: delivering on time, not running out of stock, choosing reliable suppliers.

The owner of the shop writes to you one Tuesday, sounding a little weary: "*Several customers are complaining about late deliveries, and on my side I keep running out of products that sell well. I don't know whether the problem comes from the carriers, from my suppliers, or from the way I order. Can you take a look?*"

It is a question for an analyst, and it has a peculiarity: **three problems hide behind a single complaint**. A late parcel may come from preparation (the shop), from transit (the carrier), or from a period of high demand (December). A stockout may come from a slow supplier, from a reorder point set too low, or from demand that has risen. These causes blur together in an average, and separating them is precisely the analyst's job.

The chapter follows the chain starting from the end, the one the customer sees: first what the customer experienced (the delivery, section 11.1), then what the shop controls the most (its inventory, section 11.2), and finally what it controls the least (its suppliers, section 11.3). Three ideas organize it. The first is that **a delay is described by its distribution, not by its average**: the customer who waits eight days is not comforted by an average of six. The second is that inventory is a **trade-off you can put a number on**, between the service provided and the money tied up: each point of stockouts avoided has a price. The third is that a comparison between suppliers or between carriers only makes sense with its **uncertainty**: over a few dozen orders, everyone looks good or bad depending on the week.

> ⚠️ **What this chapter is not.** It is not a logistics course: we do not optimize delivery routes, size a warehouse, or model networks. We measure what the shop's data allow us to measure, with simple formulas and honesty about their limits.

## The path through this chapter

Each section answers one question from the owner.

| Section | Question | Central idea |
|---|------|------------|
| 11.1 | Are deliveries late, and because of whom? | Time per step, percentiles rather than the mean, comparing carriers with intervals, the December effect |
| 11.2 | Why are there stockouts, and how can we reduce them? | Turnover and days of cover, reorder point and safety stock, economic order quantity, service/stock trade-off replayed on the data |
| 11.3 | Which suppliers are reliable? | Promised versus actual lead time, fill rate, scorecard with intervals, impact on stockouts |

## The chapter's data

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generator `build/analysis_data_a3.py`): the shop is fictional. We therefore know the **built-in truth**, and we will reveal it at the end of each study, so that you can see what the analysis recovers and what it misses.

- `deliveries.csv`: one row per order sent (Website and Social channels, 2023 to 2025), with the carrier, the ship and delivery dates, the time promised to the customer (six days), a late flag, and a damaged-parcel flag (section 11.1).
- `daily_stock.csv`: the stock level, the demand, and any stockout of **twenty products**, **every day of 2025**, with the reorder point in force (section 11.2).
- `purchase_orders.csv`: **1,500 purchase orders** from 2023 to 2025, with the supplier, the promised and actual lead times, and the quantities ordered and received (section 11.3).
- `products.csv`, `order_lines.csv`, `returns.csv`: the price and cost of the products, the order lines, and the returns, to link a late delivery to a cost (sections 11.1 and 11.2).

The deliveries file also contains "Store pickup" orders: the customer comes to collect the parcel, and yet a carrier appears in the file (a transfer from warehouse to store, or a default entry). A pickup is not a delivery in the customer's sense: we set these orders aside from the start, and that is our first analyst's decision to document.

```python hide
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from style import setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK2
import tools_ch11 as O
setup()

def NUM(k, v, nd=None):
    if nd is not None:
        v = f"{v:,.{nd}f}"
    elif isinstance(v, (int, np.integer)):
        v = f"{int(v):,}"
    print("NUM", k, v)

deliv, purch, stk, prod = O.load()
deliv_raw = pd.read_csv("data/deliveries.csv")
NUM("n_deliv_raw", len(deliv_raw))
NUM("n_pickup", int((deliv_raw["delivery_mode"] == "Store pickup").sum()))
NUM("n_deliv", len(deliv))
NUM("n_stock_rows", len(stk))
NUM("n_stock_products", stk["product_id"].nunique())
NUM("n_purchases", len(purch))
```
<!--output-->
```text
NUM n_deliv_raw 19,420
NUM n_pickup 1,373
NUM n_deliv 18,047
NUM n_stock_rows 7,300
NUM n_stock_products 20
NUM n_purchases 1,500
```

In the raw file, 1,373 of the 19,420 rows are store pickups; that leaves **18,047 deliveries** to analyze.
