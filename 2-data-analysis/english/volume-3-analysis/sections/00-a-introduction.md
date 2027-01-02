# Introduction: From the Business Question to the Right Method

> "A good analysis starts with a precise question, and ends with a sentence you can defend."

## One question, several ways to answer it

The first two volumes prepared the ground. Volume I gave you the tools (basic statistics, spreadsheets, SQL, Python and R, data collection); Volume II taught you to **make your data reliable**. What is left is the thing you were hired for: **answering questions**.

One Monday morning, the owner writes to you:

> "*Did the January promotion work? I have the feeling that revenue did not move, but the store was full.*"

This question hides several others. "Did we sell more?" asks for a **comparison**. "Was it the promotion that made people buy?" asks for an **explanation**. "Should we run one again in July?" asks for a **decision**. Each verb calls for a different method, and that is what this whole volume is about: **learning to connect the question you are asked to the method that answers it, and to say what the result allows you to conclude**.

```python hide
import os, sys
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
sys.path.insert(0, "build")

days = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
days["month"] = days["date"].dt.month
days["t"] = (days["date"] - days["date"].min()).dt.days / 365.25
orders = pd.read_csv("data/orders.csv")
lines = pd.read_csv("data/order_lines.csv")
```

## Five types of questions

Almost every business question belongs to one of these five types. Recognizing them is an analyst's first skill.

| Type of question | Example for the shop | What you do | Where in the volume |
|---|---|---|---|
| **Describe** | "What happened in 2025?" | summarize, explore, spot anomalies | chapter 1; 6 (metrics); 8 (Pareto) |
| **Compare** | "Is the new email subject line better?" | test a difference, and measure its uncertainty | chapter 2; ➕ 7, ➕ 8 |
| **Explain** | "What makes sales go up and down?" | isolate the effect of each factor | chapter 3; 4; ➕ 7, ➕ 10 |
| **Forecast** | "How much will we sell in December?" | extend a trend, with a margin of error | chapter 5; ➕ 13 |
| **Decide** | "Should we run the promotion again?" | put numbers on the options and their risks | chapter 6; ➕ 9, ➕ 13 |

Two remarks. First, **these types follow one another**: you describe to know what to compare, you compare before you explain, you explain before you forecast, and you forecast in order to decide. Second, **the type of question sets the level of proof required**: to describe, an exact calculation is enough; to compare, you have to measure uncertainty; to explain, you have to watch out for hidden causes; to decide, you have to put a number on what you stand to lose if you are wrong.

## The cycle of an analysis

A well-run analysis always follows the same thread, even when nobody writes it down.

| Step | Question to ask yourself | Typical pitfall |
|---|---|---|
| **1. The question** | What does this person want to know, and to decide what? | answering a different question from the one that was asked |
| **2. The hypothesis** | What, in my view, could explain the answer? | writing no hypothesis and looking for "whatever comes out" |
| **3. The data** | Do they have the right period, the right grain, the right definition? | data that do not measure what you think they measure |
| **4. The method** | What is the **simplest** method that answers the question? | a sophisticated method for a question that does not need one |
| **5. The result** | What does it say, and with how much uncertainty? | a number with no interval and no comparison |
| **6. The decision** | What do we conclude, and what can we not conclude? | claiming more than the data allow |

Step 4 deserves a word: **the simplest method that answers the question is almost always the right one**. A well-chosen average is worth more than an opaque model, and a readable chart is more convincing than a page of coefficients. Richer methods (regression, segmentation, simulation) are justified when the question demands them, not because we like them.

## A worked example: the promotion that "brings in nothing"

Let us take the owner's question back to the shop's data. The promotion is flagged, day by day, in `daily_activity.csv` (column `promo_active`). First approach, and the most natural one: **compare the average of the promotion days with the average of the other days**.

```python
raw = days.groupby("promo_active")[["order_count", "revenue"]].mean().round(1)
print(raw)
```
<!--output-->
```text
              order_count  revenue
promo_active                      
0                    32.8   3338.5
1                    35.4   3300.1
```

Promotion days bring in **about as much** as the others: average revenue is even slightly lower. The owner was right to wonder. But **should we conclude that the promotion is useless?** Not so fast. Three things are mixed together in this number.

1. **The price goes down.** A 20% discount reduces the amount of each order: the average order with the promotion code is lower than the others.
2. **The season plays a part.** The promotions take place in January, in late June and early July, and in late November: periods when the underlying activity is **low** (except November). Comparing these days with a yearly average compares slow days with ordinary ones.
3. **The day of the week and the weather** play a part too, but a smaller one.

```python hide-code
orders["promo"] = orders["promo_code"].fillna("").eq("SALE")
orders["amount"] = orders["order_id"].map(lines.groupby("order_id")["amount"].sum())
average = orders.groupby("promo")["amount"].mean().round(2)
print("average order without the promotion:", average[False], "| with the SALE code:", average[True], "| difference:", f"{(average[True] / average[False] - 1) * 100:.1f}%")
share = days.groupby("month")["promo_active"].mean()
print("share of promotion days: January", round(float(share[1]), 2), "| July", round(float(share[7]), 2), "| March", round(float(share[3]), 2))
print("average orders per day: January", round(float(days.groupby("month")["order_count"].mean()[1]), 1), "| December", round(float(days.groupby("month")["order_count"].mean()[12]), 1))
```
<!--output-->
```text
average order without the promotion: 101.91 | with the SALE code: 83.35 | difference: -18.2%
share of promotion days: January 0.68 | July 0.45 | March 0.0
average orders per day: January 28.3 | December 55.9
```

The numbers confirm the first two points: an order with the promotion code is worth **\$83.35** on average, against **\$101.91** (−18.2%), and the season is very uneven (28.3 orders per day on average in January, 55.9 in December), while **68% of the days in January** are promotion days, against none in March.

To **isolate** the effect of the promotion, we compare days that are **comparable**: same month, same day of the week, same trend. That is what a regression does (chapter 3); here, a model of the logarithm of the number of orders, with the month, the day of the week, the trend, and the rain as control variables.

```python
formula = "{} ~ promo_active + C(month) + C(weekday) + t + rain_mm"
for y in ["order_count", "revenue"]:
    m = smf.ols(formula.format(f"np.log({y})"), data=days).fit()
    lo, hi = np.exp(m.conf_int().loc["promo_active"]) - 1
    effect = np.exp(m.params["promo_active"]) - 1
    print(f"{y:12s} effect of the promotion: {effect:+.1%}  [{lo:+.1%}, {hi:+.1%}]")
```
<!--output-->
```text
order_count  effect of the promotion: +19.4%  [+14.7%, +24.2%]
revenue      effect of the promotion: +8.7%  [+3.2%, +14.6%]
```

Once the season is neutralized, **the promotion increases orders by about 19%** (95% confidence interval: 15% to 24%; chapter 3 widens it a little, by taking into account the links between consecutive days) and revenue by about 9%. Volume goes up, but the price goes down: the discount **wipes out more than half** of the gain, and the slow season hides the rest, which explains the owner's impression.

```python hide
raw_rev = days.groupby("promo_active")["revenue"].mean()
raw_n = days.groupby("promo_active")["order_count"].mean()
m_n = smf.ols("np.log(order_count) ~ promo_active + C(month) + C(weekday) + t + rain_mm", data=days).fit()
m_rev = smf.ols("np.log(revenue) ~ promo_active + C(month) + C(weekday) + t + rain_mm", data=days).fit()
values = {"raw": [raw_n[1] / raw_n[0] - 1, raw_rev[1] / raw_rev[0] - 1], "adjusted": [np.exp(m_n.params["promo_active"]) - 1, np.exp(m_rev.params["promo_active"]) - 1]}
import matplotlib.pyplot as plt
from style import setup, BLUE, ORANGE, MUTED
setup()
fig, ax = plt.subplots(figsize=(6.4, 3.3))
x = np.arange(2); w = 0.36
ax.bar(x - w / 2, np.array(values["raw"]) * 100, w, color=MUTED, label="raw comparison")
ax.bar(x + w / 2, np.array(values["adjusted"]) * 100, w, color=BLUE, label="same season, same weekday")
for xi, (a, b) in enumerate(zip(values["raw"], values["adjusted"])):
    ax.text(xi - w / 2, a * 100 + (1 if a > 0 else -3), f"{a * 100:+.0f}%", ha="center", fontsize=9)
    ax.text(xi + w / 2, b * 100 + 1, f"{b * 100:+.0f}%", ha="center", fontsize=9, color=BLUE)
ax.axhline(0, color="#898781", lw=0.8)
ax.set_xticks(x); ax.set_xticklabels(["orders per day", "revenue per day"]); ax.set_ylabel("gap on promotion days (%)")
ax.set_ylim(-6, 26); ax.legend(frameon=False, loc="upper right")
ax.set_title("Apparent effect and measured effect of the promotion", loc="left")
fig.savefig("figures/ch00-promotion.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("figure written")
```
<!--output-->
```text
figure written
```

![Gap between promotion days and the other days: raw comparison (gray) and comparison at equal month, day of the week, trend, and rain (blue). The second one reveals a +19% effect on orders.](figures/ch00-promotion.png)

The **built-in truth** in these data (docstring of `shop_data_a1.py`) is an effect of **+18%** on the number of orders on promotion days: the adjusted analysis recovers it (+19%), while the raw comparison (+8%) recovers **less than half** of it and could make you believe that the promotion failed. Remember the lesson: **a raw number answers the question "what happened?", not the question "what caused it?"**.

## Correlation, causation, experiment

This example raises the central problem of analysis. Two quantities that vary together (the promotion and the sales) can do so for several reasons, and only the first one means that acting on A changes B.

- **A causes B**: the promotion brings customers in.
- **B causes A**: you launch a promotion because sales are falling.
- **A third factor causes both**: the season pushes sales down **and** decides when the promotions take place. This is **confounding**, the most frequent case.
- **Chance**: with few data, random variations look like a link.

To **establish** a cause, there are two routes. The first is the **experiment**: you decide yourself, **at random**, who receives the treatment (a promotion, a new subject line, a new checkout page), and you compare; randomness makes the groups comparable on everything else. This is the principle of the **A/B test** (chapter 2). The second is the **adjusted observation**: you did not choose, but you use calculation to neutralize the factors that blur the picture (regression, chapter 3). It gives useful estimates, never as solid as an experiment: there is always a factor you did not measure.

> 💡 **Intuition.** To observe is to look at what the world did. To experiment is to do something and look at what happens. In the first case, you never fully know why the groups differ; in the second, you do know, because you are the one who made them.

## Uncertainty and honesty

A number in an analysis almost always has **two parts**: an estimate ("+19%") and its **margin of uncertainty** ("from +15% to +24%"). Keeping quiet about the second one is the most common fault in analysis reports, and the most expensive: it turns a "probably" into a "certainly".

This volume follows a simple writing rule. For each result, the analyst writes:

1. **what was measured** (the precise definition, the period, the scope);
2. **how much** (the estimate and its interval);
3. **what this allows us to conclude**;
4. **what this does not allow us to conclude** (the possible cause nobody studied, the small sample, the short period).

The fourth line is the hardest to write, and the most valuable to the person who decides. An analysis that says "I cannot settle this with these data, here is what it would take" is **better** than an analysis that settles the matter without the right to do so. We will see examples with numbers: an A/B test whose real effect exists but cannot be detected (chapter 2), a correlation that almost vanishes once the season is taken into account (chapter 2), an unexplained pay gap to handle with care (chapter 12).

## How to read this volume

The volume has **six core chapters** and **seven supplementary chapters**. The first six form a path: explore (1), compare and test (2), explain with regression (3), segment customers and follow cohorts (4), analyze time series (5), and build the metrics that let you steer all of this (6). Chapters 7 to 13 apply these tools to specific **areas** (budget variances, Pareto and benchmarking, finance, marketing and web, operations, human resources, scenarios): read them as you need them, in any order.

Inside each chapter, the numbered sections form the **core path**; those marked ➕ are optional. Each chapter opens with one of **the owner's questions** and closes with a **summary**. The **workbook** extends each chapter with guided applications and exercises with solutions; the book points to it with 📒 lines.

> 🧭 **In practice.** If you are short of time, read chapter 1 (explore before you conclude), section 2.2 (A/B tests), and section 3.2 (reading coefficients without getting them wrong). These are the three places where analysis errors cost the most.

One last point of honesty. **All the data are simulated**, including the book's "real" results: they illustrate a method and say nothing about actual retail. Some datasets are small (human resources, for example), and the chapters say so when it changes the conclusions. Nothing in this volume is financial, legal, or personnel management advice.

> ✅ **Key takeaways.** An analysis connects a **question** to a **method**, calculates a **result with its uncertainty**, and says what it **allows** and **does not allow** you to conclude. A raw number describes; to explain, you have to compare what is comparable; to decide, you have to put a number on what a mistake would cost.
