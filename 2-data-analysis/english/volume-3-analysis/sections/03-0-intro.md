# Chapter 3: Regression for Business Questions

> "All else being equal: the most beautiful phrase in statistics, and the easiest to misuse."

One Tuesday morning in December, the owner puts a sheet of paper on your desk: the schedule for the January sale. She is hesitating between three weeks of promotion and two.

"When we run a promotion, we get more orders, anyone can see that. But in January we always sell little, and in December we always sell a lot. **How many orders a day does the promotion really bring us?** And the advertising: I spend more than \$1,000 a week, does it pay off?"

You already know half of the answer. In Volume I (section 1.4), you learned to measure a **correlation** and to be wary of it: advertising and sales rise together because **the season** makes them rise together. But "being wary" does not answer the owner's question. You need a tool that **separates the effects**: the share due to the promotion, the share due to the day of the week, the share due to the season, the share due to advertising. That tool is **regression**.

Regression is probably the most widely used statistical method in business, for two very different reasons. You can use it to **explain** ("the promotion increases orders by 19%") or to **estimate** and predict ("how many orders tomorrow?"). These two uses do not call for the same precautions, and this chapter teaches you not to confuse them.

## The path through this chapter

The **core path** has two sections:

- **3.1 Linear regression to explain and to estimate**: *how does a line, then a plane, then a model with several variables sum up a relationship?* Least squares by hand, reading a results table, categorical variables (days, months, channels), logarithms, interactions, the checks (residuals, collinearity, influential points), and the difference between explaining and predicting.
- **3.2 Interpreting coefficients for non-specialists**: *how do you say what the model says, without betraying it?* Model sentences, percentage effects, effect plots, what can and cannot be compared, and the wording mistakes that do the most damage.

An optional section (➕) completes the picture: **3.3 Logistic regression for business outcomes**, when the quantity to explain is no longer a number but a yes or a no (is an order line returned?), with odds, odds ratios, and the choice of a decision threshold.

> 🧭 **How to read this chapter.** The common thread is the owner's question. At each step, we compare what the model finds with what we know, since the shop's data are **simulated**: we know the **built-in** effect of the promotion, of advertising, of rain, of the days of the week. This "truth" is how we see when a regression keeps its promise, and when it cannot keep it (for example when the effect is too small to be measured).

## The chapter's data

> 📦 **The data.** Two sets of data from the shop, which you have known since Volume I.
>
> - `daily_activity.csv`: one row per day from January 2023 to December 2025 (1,096 days, of which 1,090 are usable here: the spend of the last seven days does not exist for the first six), with the day's number of orders and revenue, the temperature, the rain, a **promotion** indicator (winter and summer sales, "Black Friday" week), and the day's **ad spend**. We will add the spend of the **last seven days**, which is more telling than that of a single day.
> - `order_lines.csv`, `orders.csv`, `returns.csv`, and `products.csv`: the 83,905 order lines, with their channel, their category, and whether or not they were returned (section 3.3).
>
> The data are already clean (cleaning is the subject of Volume II). They are **simulated** by `build/shop_data_a1.py`.

```python
import pandas as pd
import statsmodels.formula.api as smf
import tools_ch03 as O

days = O.load_days()      # one day per row, with the spend of the last seven days in $ thousand
print(len(days), "days;", days["date"].min().date(), "->", days["date"].max().date())
print("orders per day: mean", round(days["order_count"].mean(), 1), "| promotion days:",
      int(days["promo_active"].sum()))
```
<!--output-->
```text
1090 days; 2023-01-07 -> 2025-12-31
orders per day: mean 33.3 | promotion days: 153
```

```python hide
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from style import setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK2
setup()
def NUM(key, value):
    print("NUM", key, value)
NUM("n_days", len(days)); NUM("n_days_model", len(days))
NUM("mean_orders", round(days["order_count"].mean(), 1)); NUM("n_promo", int(days["promo_active"].sum()))
NUM("weekly_ads_mean", round(days["weekly_ads"].mean(), 2))
```
<!--output-->
```text
NUM n_days 1090
NUM n_days_model 1090
NUM mean_orders 33.3
NUM n_promo 153
NUM weekly_ads_mean 1.45
```
