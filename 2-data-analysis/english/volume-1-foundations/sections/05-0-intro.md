# Chapter 5: Data Types, Data Collection, and Survey Design

> "Before you ask what the data say, ask what they measure, where they come from, and who decided that they should exist."

The shop's owner hands you a sheet of paper. In 2025, the team invited every customer who had ordered during the year to answer a satisfaction survey. About one customer in four responded, and the average rating is **3.64 out of 5**. "That's a nice number," the owner says. "Can I believe it? Can I show it to my banker?"

This is not a statistics question in the sense of the earlier chapters: the point is not to compute a mean or draw a curve, but to know **what this number stands for**. What does "satisfied" mean when you answer by ticking a box from 1 to 5? Can you average ticked boxes? Do the customers who responded resemble those who did not? Who filled in the form twice, and who ticked "5" everywhere in eight seconds to get it over with? How should the questions have been asked, and to whom?

Everything else in this volume assumes that you can answer these questions. The chapters on statistics, Excel, SQL, and programming give you tools to **compute**; this chapter teaches you to **look at what you are computing**. It is deliberately the last one of the volume: you now have enough practice for worked examples, taken from the shop's tables, to shed light on each idea.

> 🧭 **What this chapter assumes.** The ideas of mean, median, standard deviation, and sample (chapter 1) and the use of pandas (chapter 4). Nothing else is needed; the supplementary sections (➕) use a little more code.

## The path through this chapter

| Section | Question | Main idea |
|--------|------------------------------|----------------------------------------|
| 5.1 | What does a column contain, and what can we compute from it? | A statistical type is not a computer type; a table has a **grain** |
| 5.2 | Where do the data come from, and what are they worth? | Every source has a population, a freshness, an owner, rights… and a bias |
| 5.3 | Can we believe a survey? | The number depends on who responds: nonresponse can be measured, partly corrected, and bounded |
| ➕ 5.4 | How do we ask the questions, choose the people, avoid the biases? | Wording, sampling designs, sample size, survey biases |
| ➕ 5.5 | How do we collect data through an API or by scraping pages? | Open data, paginated and rate-limited APIs, polite (and fragile) *scraping* |

## The data of this chapter

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generator `build/shop_data_a1.py`): the shop is fictional, and so are its customers. Because we wrote the simulator, we know the **built-in truth**, and we reveal it when it sheds light on an analysis: a luxury that real life never offers.

- `customers.csv`: 6,000 customers, with their city, birth year, acquisition channel, and loyalty card (sections 5.1 to 5.5).
- `orders.csv` and `order_lines.csv`: 36,395 orders and 83,905 order lines from 2023 to 2025 (sections 5.1 to 5.4).
- `products.csv`: the catalog of 120 products (sections 5.2 and 5.5).
- `returns.csv`: the order lines that were returned (sections 5.2 and 5.4).
- `satisfaction_survey.csv`: the **958 responses** received to the 2025 survey (sections 5.1 to 5.3). The survey was sent to **3,875 invited customers**, that is, everyone who had ordered in 2025.
- For section 5.5, a **local mini-server** (written in `build/tools_ch05.py`) plays the part of a website and an API: no outside network access is needed, and nothing that is collected leaves your machine.

```python hide
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from style import setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK2, GRID
import tools_ch05 as O
setup()
T = O.load()
cust, orders, lines, prod, ret, days, survey = (T[k] for k in ["customers", "orders", "lines", "products", "returns", "days", "survey"])
inv = O.invited(orders, cust)
survey_u, straight = O.clean_survey(survey)
print("NUM n_customers", len(cust)); print("NUM n_orders", len(orders)); print("NUM n_lines", len(lines)); print("NUM n_prod", len(prod))
print("NUM n_inv", len(inv)); print("NUM n_resp_raw", len(survey)); print("NUM n_resp_unique", len(survey_u))
print("NUM mean_raw", round(float(survey["overall_satisfaction"].mean()), 4))
print("NUM resp_rate", round(len(survey_u) / len(inv), 4))
```
<!--output-->
```text
NUM n_customers 6000
NUM n_orders 36395
NUM n_lines 83905
NUM n_prod 120
NUM n_inv 3875
NUM n_resp_raw 958
NUM n_resp_unique 931
NUM mean_raw 3.6388
NUM resp_rate 0.2403
```
