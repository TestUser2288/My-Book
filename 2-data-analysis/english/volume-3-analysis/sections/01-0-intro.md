# Chapter 1: Exploratory Data Analysis

> "Before you look for why, look at what it looks like."

The owner puts her head around your office door, a cup of coffee in her hand:

"Before you tell me *why* sales move, tell me what they **look like**. I don't even know what a normal day is around here."

You were about to launch a model, a test, a regression. She is right to stop you: you do not choose a method of analysis before you have **looked** at the data. The previous volumes taught you to read data (Volume I), then to make them reliable (Volume II). This chapter opens Volume III with the step that every experienced analyst takes first, and never skips: **exploratory data analysis**, or *EDA*.

The purpose of exploration is not to **prove** anything. It serves four purposes, and only those:

1. **Understand the shape** of each variable (where the center is, how far the tail goes, how many categories there are), to know which summaries make sense;
2. **Spot the relationships** between variables, to form precise questions that the following chapters will test;
3. **Discover the surprises**: patterns you expected (the season, the weekend) and anomalies you did not (an outage, an entry error);
4. **Decide** what comes next: which method, on which data, with which precautions.

You recognize a successful exploration by a simple deliverable: one page on which you can write, for each important variable, **one sentence** that describes it and **one action** that follows from it.

## The path through this chapter

The **core path** has three sections, which go from the simplest question to the subtlest:

- **1.1 Univariate analysis**: *what does each variable look like on its own?* Histograms and their bins, the box plot, quantiles, the log scale; sorted bars for categories; the series over time. Three reading pitfalls.
- **1.2 Bivariate and multivariate analysis**: *how do two variables, then three, vary together?* Scatter plots and smoothing, group comparisons, cross-tabulations, the correlation matrix, and a phenomenon that frightens every analyst: **Simpson's paradox**, which we will meet in the shop's real data.
- **1.3 Spotting patterns and anomalies**: *what is regular, and what stands out?* Day of the week, season, change of level; then a simple and robust method to detect **incidents** in sales, evaluated against the built-in truth. An anomaly is not an error, and an error is not an event: the difference decides what you do about it.

An optional section (➕) completes the chapter: **1.4 A reusable EDA checklist**, with a function that automatically produces a first exploration report on any table.

> 🧭 **How to read this chapter.** Each section starts from a **question** of the owner's, looks at the shop's **data**, and ends with **what can be said** (and what cannot). The code is short: what matters is knowing **what to look at**, not knowing how to write the chart. The figures are produced by hidden code, which lives in `build/tools_ch01.py`. This chapter assumes Volume I (descriptive statistics: median, quartiles, standard deviation, section 1.1; correlation, section 1.4) and Volume II (clean data).

## The data of the chapter

> 📦 **The data.** The whole volume relies on the shop's **simulated** data (the generator is in `build/analysis_data_a3.py`):
>
> - `orders.csv` and `order_lines.csv`: 36,395 orders and 83,905 lines between January 2023 and December 2025;
> - `customers.csv`, `products.csv` (120 products, 6 categories), and `returns.csv`;
> - `daily_activity.csv`: one row per day (orders, revenue, temperature, rain, promotion, advertising spend);
> - `deliveries.csv`: the delivered orders (Website and Social), with the carrier and the dates;
> - `daily_incidents.csv`: the same days of activity, but with **injected incidents**, whose exact list is in `truth_incidents.csv`. We will open that last file only at the end of section 1.3, the way you open an answer key.
>
> Since the data are made up, we know the **truth** that generated them; we will reveal it when it is instructive.

We start by loading the tables. An order is made of one or more **lines**; its **order value** is the sum of its lines.

```python
import sys, warnings
sys.path.insert(0, "build")
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import tools_ch01 as O

data = O.load()
orders, lines, products = (data[k] for k in ["orders", "lines", "products"])
returns, days, customers = (data[k] for k in ["returns", "days", "customers"])
deliveries, days_inc, truth = (data[k] for k in ["deliveries", "days_inc", "truth"])
print(len(orders), "orders,", len(lines), "lines,", len(products), "products,",
      len(customers), "customers,", len(days), "days")
cols = ["order_id", "order_date", "channel", "delivery_mode", "promo_code", "order_value"]
print(orders[cols].head(3).to_string(index=False))
```
<!--output-->
```text
36395 orders, 83905 lines, 120 products, 6000 customers, 1096 days
 order_id order_date channel delivery_mode promo_code  order_value
        1 2023-01-01 Website Home delivery                    83.8
        2 2023-01-01    Shop  Store pickup                    80.7
        3 2023-01-01    Shop  Store pickup                    60.8
```

Before computing anything, we ask the question that every good analyst asks in front of a table: **what does a row represent, and what are the columns?** Here, a row of `orders` is an order, a row of `days` is a day, a row of `deliveries` is a delivery. As the chapter goes on, we will see that choosing the right table is already choosing the right question.
