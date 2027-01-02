# Chapter 10: ➕ Marketing and Web Analytics (Google Analytics)

> "A click is not a visit, a visit is not an order, and an order is not necessarily due to the ad that came before it."

> 🧭 **Supplementary chapter.** It applies the methods of this volume (proportions and confidence intervals, funnels, regression, tests) to the shop's **marketing and web** activity. Nothing in it is needed for the rest of the volume.

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch10 as O
import matplotlib.pyplot as plt
from style import setup as style_setup, save, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED
style_setup()
s, camp, orders, lines, prod = O.load()
m = O.order_margins(orders, lines, prod)
print("sessions:", len(s), "| linked orders:", int(s["ordered"].sum()), "| campaign rows:", len(camp))
```
<!--output-->
```text
sessions: 127022 | linked orders: 6078 | campaign rows: 36
```

The owner writes to you at the start of the week:

"*I spend about \$3,500 a month on paid advertising, plus campaigns on social media and by email. Is it profitable? And which channel should I develop?*"

The question looks simple. It actually contains **four** questions, each of which calls for a different method:

1. **Where do visitors come from, and which ones buy?** This is **traffic** and **conversion** analysis (section 10.1).
2. **How much does an order, or a customer, cost?** This is **acquisition cost** (section 10.2).
3. **Did this spending *cause* any orders?** This is a question of **attribution** and **incrementality**, much harder than the previous two (section 10.2).
4. **Can we trust the numbers of the web analytics tool?** This is **reconciliation** with the actual orders (section 10.3).

## The path through this chapter

- **10.1 Sessions, sources, and the conversion funnel**: the vocabulary (visitor, session, source, device), conversion by source with its confidence interval, the funnel and where people drop out, the season, and the "more traffic, lower conversion" trap.
- **10.2 Acquisition cost, return on investment, and attribution**: cost per click, per order, per new customer; ROAS and ROI in dollars of margin; the link between spend and orders; attribution models; the idea of a control group.
- **10.3 Reading a web analytics tool without being fooled**: how the vocabulary of a tool like Google Analytics matches our calculations, incomplete data (consent, blockers), sampling, and reconciliation with the order database.

> ⚠️ **Honesty about the tool.** Google Analytics is a commercial product whose interface, report names, and some calculations **change with the version**. This chapter **does not run it** and reproduces none of its screens: it describes its **concepts** (marked "not run here") and redoes **the same calculations** with pandas, on a session file that we control. For any precise menu or name: *to be checked in the documentation of your version*.

## The data for this chapter

> 📦 **The data.** They are **simulated** (built-in truth in the docstring of `build/analysis_data_a3.py`).
> - `web_sessions.csv`: 127,022 website sessions in 2025 (`source`, `device`, `new_visitor`, pages viewed, duration, funnel steps, `order_id` for the sessions that ordered).
> - `campaigns.csv`: monthly spend, impressions, and clicks of the three sources that **cost money** (`paid`, `email`, `social`).
> - `orders.csv`, `order_lines.csv`, `products.csv`: the shop's database, to link a session to an order, an amount, and a margin (the shop's prices include an example sales tax of 20%).

One point of method before we start. In `web_sessions.csv`, **each session has a single source** and **each order is linked to a single session**: this is a simplification that real life never offers (a customer often visits several times before buying). When a section needs journeys with several touchpoints, we **make them up**, and we say so.

The 6,078 orders of the `Website` channel in 2025 are all linked to a session: over these 127,022 sessions, the overall conversion rate is 4.78%.

```python hide
assert len(s) == 127022 and int(s["ordered"].sum()) == 6078 and round(s["ordered"].mean() * 100, 2) == 4.78
```
