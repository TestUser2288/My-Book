# Chapter 1: Statistics Essentials

> "A number without context is an opinion passing itself off as a fact."

It is your second week at the shop. The owner puts their head around your office door, holding a handwritten table:

"Our average order value is **\$100**. Is that a good number?"

You open your mouth to say "yes" or "no", and you stop. Good **compared with what**? With last year, with what the competition does, with what it would take to cover the costs? And above all: is this "\$100" an amount that **many customers really spend**, or the result of a few large orders that pull the average up? Both situations give the same number, and yet they call for very different decisions.

This chapter gives you the **vocabulary** to answer this kind of question. The statistics you will meet here is not "heavy mathematics": it is a small number of ideas that come back in every analysis, and that you need to have **at your fingertips** before you open Excel, write an SQL query, or start a notebook.

## The path through this chapter

The **core path** has four sections, each of which answers one of the owner's questions:

- **1.1 Descriptive statistics**: *how do we sum up thousands of orders in a few honest numbers?* The center (mean, median), the spread (standard deviation, quartiles), the shape (skewness, outliers), and the averages that mislead.
- **1.2 Distributions and the normal curve**: *what shape do the things we observe take?* Counting returns and orders, measuring ages and amounts: a few "distributions" are enough to describe most situations.
- **1.3 Sampling and sampling error**: *if I observe only some of the customers, how far off can my number be?* The confidence interval, the sample size, and the biases that no sample size can fix.
- **1.4 Correlation and causation**: *sales go up when advertising goes up: is it advertising that makes them go up?* Measuring a relationship, then learning not to jump to a conclusion.

An optional section (➕) completes the chapter: **1.5 Everyday business math**, with percentages, growth rates, weighted averages, margins, and rounding, that is, the calculations you will do **every day**.

> 🧭 **How to read this chapter.** Every idea follows the same rhythm: a concrete **question**, a **small example worked by hand** (on a few rows, so that you can see what is going on), the **formula** explained, then the **application to the shop's data**. Code is kept to the bare minimum: what matters is understanding what you are computing. The exercises and the applications to redo yourself are in the **workbook**, pointed to by the 📒 symbol at the end of each section.

## The chapter's data

> 📦 **The data.** The whole volume relies on the **simulated** data of the shop (the generator is in `build/shop_data_a1.py`): a small home and decoration retailer, with **6 categories** and **120 products**, three sales channels (`Shop`, `Website`, `Social`), and customers spread over twenty fictional cities ("City A" to "City T"). In this chapter, we use:
>
> - `orders.csv` and `order_lines.csv`: 36,395 orders and 83,905 order lines between January 2023 and December 2025;
> - `customers.csv`: 6,000 registered customers;
> - `returns.csv`: the lines that customers sent back;
> - `daily_activity.csv`: one row per day (orders, revenue, weather, promotion, advertising spend).
>
> Because the data are made up, we know the **truth** that generated them, and we will reveal it along the way: it is the only way to **check** that a statistical method really answers the question asked, something reality almost never allows.

An order is made of one or more **lines** (a product, a quantity, a price). The **order value** is the sum of the amounts of its lines: averaged over all orders, it gives what the owner calls the "average order value". Let us load the data and compute this first number.

```python
import pandas as pd
orders = pd.read_csv("data/orders.csv")
lines = pd.read_csv("data/order_lines.csv")
order_value = lines.groupby("order_id")["amount"].sum()     # one order = one or more lines
print(len(orders), "orders,", len(lines), "lines")
print("average order value:", round(order_value.mean(), 2), "$")
```
<!--output-->
```text
36395 orders, 83905 lines
average order value: 100.38 $
```

```python hide
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK, INK2, MUTED, GRID
style.setup()
import tools_ch01 as T
X = T.X
def NUM(key, value):
    print("NUM", key, value)
d = T.load()
od, li, days, cust = d.orders, d.lines, d.days, d.customers
NUM("average_order", order_value.mean())
NUM("n_orders", len(orders))
NUM("n_lines", len(lines))
NUM("n_customers", len(cust))
assert abs(od["order_value"].mean() - order_value.mean()) < 1e-9
```
<!--output-->
```text
NUM average_order 100.37525154554197
NUM n_orders 36395
NUM n_lines 83905
NUM n_customers 6000
```

This average is correct, but it does not answer the owner's question yet. The four sections that follow explain why, and what you need to compute **on top of it**.
