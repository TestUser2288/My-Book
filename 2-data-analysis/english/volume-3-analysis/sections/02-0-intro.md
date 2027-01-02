# Chapter 2: Hypothesis Tests, A/B Tests, and Correlation

> "An observed gap is a question, not an answer."

On Monday morning, the owner arrives with a feeling of victory.

"Last week's email, the one with the new subject line: **3.4% purchases against 2.9%** for the old one. We keep it for all our campaigns, right?"

You look at the numbers. 3.4 is larger than 2.9. But 12,000 people received the email, and each group has 6,000 contacts: out of 6,000 contacts, 2.9% makes 175 buyers, and 3.4% makes 203. The difference is **28 buyers**. Did the new subject line make them buy, or did the luck of the draw, from one group to the other, happen to place 28 more buyers on one side?

That is the question of this chapter, and it is the most frequent one in an analyst's whole life: **is an observed gap real, or is it noise?** We answer with three families of tools.

- **Hypothesis tests** (section 2.1) give a disciplined way of saying "this gap is hard to reconcile with chance" or "this gap could very well be chance", and of **not confusing** the two.
- **A/B tests** (section 2.2) are hypothesis tests applied to an **experiment**: we compare two versions (an email subject line, a checkout page) by showing them to groups drawn at random. It is the safest setting for talking about a **cause**.
- **Correlation** (section 2.3) measures the relationship between two observed variables. It is a tool for exploring; it says nothing about the cause, and we will see how a high figure can mislead.

Two optional sections complete the chapter: a **catalog of the classic tests** (2.4), and the **power** of a test, that is, the sample size you need to have a chance of seeing what you are looking for (2.5).

## The path through this chapter

- **2.1 Essential tests and when to use them**: null hypothesis, p-value (and the five ways to misunderstand it), type I and type II errors, confidence interval, and a decision tree for choosing your test.
- **2.2 A/B tests: design and reading the results**: prepare a test before launching it, read the email test (not significant… and why), check the split of the groups on the checkout page test, avoid the traps (peeking, comparing ten subgroups), decide, and report.
- **2.3 Correlation analysis**: Pearson, Spearman, Kendall, scatter plots, spurious correlation, time series, and the (cautious) step from correlation to cause.
- **➕ 2.4 Catalog of statistical tests**: a table for choosing, and one worked example for each classic test.
- **➕ 2.5 Power analysis and sample size**: how many people to survey or observe, how long to wait.

> 💡 **The thread of the chapter.** A test does not say "this effect is true" or "false". It answers a narrower question: *if nothing were going on, would we often see a gap this large?* The answer only makes sense if the experiment was well designed, large enough, and read only once.

## The data of this chapter

> 📦 **The data.** Everything is **simulated** (see the docstring of `build/analysis_data_a3.py`) and already clean, and the **built-in truth** is known; we will reveal it after each analysis, so that you can judge what the method recovers and what it misses.

- `ab_email.csv`: 12,000 contacts of a mailing list (half of them customers, half of them contacts who have never bought), split at random between subject line **A** (old) and **B** (new); for each one, the open, the click, the purchase within 7 days, and its amount.
- `ab_site.csv`: about 38,600 website sessions over three weeks in June, with the old checkout page (**A**) or the new one (**B**), the device used, and whether the session led to an order.
- `daily_activity.csv`: the shop's 1,096 days, with orders, revenue, temperature, rain, the day's promotion, and advertising spend.
- The shop's tables (`orders.csv`, `order_lines.csv`, `returns.csv`, `products.csv`) for the examples in the catalog of tests.

```python hide
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import tools_ch02 as O
from style import setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED
setup()
d = O.load()
email, site, days, orders, lines, returns, products = d.email, d.site, d.days, d.orders, d.lines, d.returns, d.products
print(len(email), "contacts;", len(site), "sessions;", len(days), "days;", len(orders), "orders")
```
<!--output-->
```text
12000 contacts; 38622 sessions; 1096 days; 36395 orders
```

A reminder of the basics this chapter needs: the standard error, the confidence interval of a mean and of a proportion, and the difference between correlation and causation (Volume I, sections 1.3.3, 1.3.4, and 1.4).
