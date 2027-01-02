# Chapter 13: ➕ Sensitivity Analysis, Simulation, and Scenarios

> "Every forecast is wrong; the only question is by how much, and in which direction."

> 🧭 **Supplementary chapter.** It is entirely optional: the rest of the volume does not assume it. It brings together the tools you take out when the owner asks **what would happen if**. It assumes chapter 3 (regression, to read an elasticity) and chapter 6 (metrics, to know which result we are looking at), and it builds on the shop's accounts from chapter 9, summarized here.

The shop's owner writes to you one Friday evening, before closing next year's budget. "*Suppliers are announcing increases, online advertising is getting more expensive, and I am wondering whether I should cut my prices by 5% to bring people in. If I cut my prices by 5%, or if advertising gets more expensive, or if returns go up, what happens to my operating income? I do not need an exact forecast, just to know what really matters and what can go wrong.*"

The request is typical: it is not about the past (the previous chapters described, tested, explained) but about an **uncertain future**. Three tools let us answer it honestly, from the simplest to the richest.

- **Sensitivity analysis** (section 13.1) varies **one parameter at a time** around the known situation and measures the effect on operating income: it says **what matters**.
- **Monte Carlo simulation** (section 13.2) varies **all the parameters together**, each following a plausible distribution: it says **how far the result can go**, and with what probability.
- **Scenarios** (section 13.3) tell **a few coherent futures** and set them against the possible decisions: they say **what to do**, and from what threshold we would change our minds.

One thread runs through these three sections: an income model is a **factory of conditional answers**. It never says "operating income will be \$X", it says "*if* the assumptions are these, operating income is \$X". The analyst's whole job is to make these "ifs" **visible, quantified, and open to discussion**.

> ⚠️ **What this chapter is not.** It is not a forecasting course (chapter 5 gives the basics) nor a tool that makes the decision in the owner's place. The model is **small on purpose**; it simplifies the shop the way a city map simplifies a city: useful for finding your way, misleading if you take it for the territory.

## The path through this chapter

Each section answers one question.

| Section | Question | Central idea |
|----|----------------|----------------------------|
| 13.1 | What weighs most on operating income? | A small model, calibrated and **checked**; the tornado chart; the ranges you choose decide the ranking; two parameters at a time |
| 13.2 | How far can operating income vary? | We draw the parameters from distributions justified by the data (or declared as assumptions); probability of a loss; number of simulations; dependence |
| 13.3 | What should we do, and when would we change our minds? | Scenarios that are stories, quantified what-ifs, options compared under uncertainty, tipping points, one page for the owner |

## The chapter's data

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generators `build/shop_data_a1.py` and `build/analysis_data_a3.py`): the shop is fictional, and the **sales tax is set at 20% for illustration** and included in the displayed prices. The model's parameters are estimated on **the year 2025**; the assumptions that do not come from the data are flagged as such.

- `monthly_income_statement.csv`: the accounts for 36 months (revenue before tax, purchases, costs), to calibrate and **check** the model (section 13.1).
- `orders.csv`, `order_lines.csv`, `products.csv`, `returns.csv`: the sales of 2025 by channel, the order values, the purchase costs, and the refunds.
- `web_sessions.csv` and `campaigns.csv`: the website's traffic by source, the conversion, the advertising spend (the cost of a paid session).
- `deliveries.csv` and `daily_activity.csv`: the carriers (section 13.3) and the effect of a promotion on daily orders.

```python hide
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import brentq
from style import setup, save, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK2, GRID
import tools_ch13 as O
setup()
T = O.load()
b = O.calibrate(T)
R = lambda **k: O.income(b, **k)
base = R()
```
