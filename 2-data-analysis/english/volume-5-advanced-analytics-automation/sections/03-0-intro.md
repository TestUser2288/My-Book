# Chapter 3: Introduction to Predictive Analytics

> "Predicting is not guessing: it is saying what you expect to see, and how wrong you could be."

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch03 as O
import figs_ch03 as F

D = os.environ["DATA"]
d = O.load(D)
print("orders:", len(d["orders"]), "| customers:", len(d["cust"]), "| months:", len(d["M"]), "| January 2025:", int(d["M"].loc["2025-01"]))
assert len(d["orders"]) == 36395 and len(d["M"]) == 36 and int(d["M"].loc["2025-01"]) == 963
```
<!--output-->
```text
orders: 36395 | customers: 6000 | months: 36 | January 2025: 963
```

One Monday in December, the owner looks in at your office door with two questions, asked the way people ask simple questions:

> "*How many orders will we have in January? I have teams to schedule. And also… which customers will probably never come back? I would like to write to them before it is too late.*"

These two questions look alike in their grammar ("will we have", "will come back") and in nothing else. The first asks for **a number**: how many orders, with what margin of error. The second asks for **a probability per person**: for each customer, what is the chance of coming back. In both cases, we are not describing the past, nor explaining why it happened: we are **announcing** something that has not happened yet. That is the subject of this chapter.

The previous volumes taught you to describe (Volumes I and II), then to explain and to estimate an effect (Volume III). You already know everything you need to **build** a predictive model: a regression, a time series, a logistic regression. What changes is **how you judge it** and **what you use it for**. A model that explains the past well may predict the future badly; a model that predicts well may be of no use for any decision; and it is very easy to fool yourself without knowing it, by letting the model see a little of the future it claims to predict.

> 💡 **Intuition.** A forecast is not an oracle, it is a **promise in numbers** that can be checked. You make it **before**, you compare it with reality **after**, and you keep the model only if it does better than a commonsense rule (the "naive baseline"). The whole chapter follows from this.

You are writing here as an **analyst**, not as a machine learning specialist. That means few models, well chosen, **well evaluated**, explained to the owner, and tied to a **decision**. Sophisticated algorithms (forests, boosting, neural networks) are the business of data science; Series 1 of this collection (independent of this one: you do not need to have read it) is devoted to them. Section 3.3 teaches you precisely how to **recognize the moment** when you should hand over to data science, and how to prepare the handover well.

## The path through this chapter

The chapter follows the owner's two questions, then the question "what do we do with a model?".

- **3.1 What predictive analytics brings.** Four kinds of questions (describe, diagnose, predict, prescribe), the difference between **predicting, explaining, and deciding**, the **value of a forecast** (it is the decision it changes, computed in dollars), the horizon, the level of detail, the freshness of the data, and the **naive baseline** that every model must beat.
- **3.2 Simple predictive models.** Two complete cases on the shop. **Case A**, how many orders in January: seasonal baselines, count regression, evaluation by **rolling origin**, a forecast with its range. **Case B**, which customers buy again within 90 days: building the target, looking only at the past, splitting **by time**, logistic regression and decision tree, AUC, calibration, gain curve, **data leakage**, and choosing whom to contact **according to the costs**.
- **3.3 When to hand over to data science.** The signs that a simple model is no longer enough, an **honest test** (simple model against boosting), the **handover file**, the life of a model once it is in service (**drift**, recalibration), model risk, and ethics.
- **3.4 ➕ AutoML and no-code tools.** What these tools automate, a **mini-AutoML** written in a few lines, and the **leaderboard trap**: the winner of an internal competition is often flattered.

## The chapter's data

> 📦 **The data.** The shop's files from the previous volumes, **simulated** and clean: `orders.csv`, `order_lines.csv`, `products.csv`, `returns.csv`, `customers.csv`, and `daily_activity.csv` (1,096 days from 2023 to 2025). No new file: the tables of this chapter (the monthly series of orders, and a "snapshot" of each customer on a given date) are **computed** by `build/tools_ch03.py`, and the figures by `build/figs_ch03.py`. As everywhere in this book, we know the **built-in truth**: the code that makes the data, `build/shop_data_a1.py`, makes orders depend on the season, the day of the week, a trend of +6% a year, and promotions, and gives each customer a personal "propensity" to buy. At the end of a study, we can therefore say what a model could have achieved at best.

A word on what the chapter does not do: it runs **no commercial** machine learning or AutoML **product**. Those of section 3.4 are described, never reproduced on screen; what they do is rebuilt in a few lines with scikit-learn, to understand the principle.
