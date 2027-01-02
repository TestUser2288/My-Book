# Chapter 4: Segmentation and Cohort Analysis

> "An average describes a customer who does not exist. A segment describes a group you can talk to."

```python hide
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_ch04 as O
T = O.load()
customers, orders, lines, sessions = T["customers"], T["orders"], T["lines"], T["sessions"]
g = O.customer_table(orders, lines)
print("customers:", len(customers), "| with at least one order:", len(g), "| signed up since 2023:", int((customers["signup_date"] >= "2023-01-01").sum()),
      "| orders:", len(orders), "| sessions:", len(sessions))
assert (len(customers), len(g), len(orders), len(sessions)) == (6000, 4806, 36395, 127022)
```
<!--output-->
```text
customers: 6000 | with at least one order: 4806 | signed up since 2023: 2000 | orders: 36395 | sessions: 127022
```

One Thursday, the owner of the shop asks two questions that sound like one: "**Which customers should I pamper? And our new customers, do they come back?**" She has set aside a few thousand dollars for the year-end holidays: a thank-you card, a promo code, a phone call. She cannot send it to everyone, and she senses that "the customers" are not one block: some drop by every month, others once a year, and others buy only during the sales.

In chapter 3, you learned to explain one number with other numbers. Here the method changes: instead of relating **one** variable to others, you will **group customers who are alike** (**segmentation**) and **follow groups over time** (**cohort analysis**). These two moves answer two different questions, and you need to be able to tell them apart.

> 💡 **Intuition.** A **segment** answers the question "**who are they?**": you take a snapshot of the customer base on a given date, and you sort customers by what they *do* (how often they order, how much they spend, which channel they use). A **cohort** answers the question "**what becomes of them?**": you take the customers who **came in together** (in the same quarter) and you watch what they do, quarter after quarter. The first is a photograph, the second a film.

## A vocabulary for this chapter

Eight words come back throughout the chapter; here they are, each with an example from the shop.

| Word | Meaning | Example from the shop |
|---|---|---|
| **Segment** | group of customers who are alike on chosen variables, and for whom you can reserve an action | "the steady buyers", "the deal hunters" |
| **Rule-based segmentation** | segments defined by hand, with business thresholds | "at least three orders in twelve months" |
| **Statistical segmentation** | segments discovered by an algorithm (k-means) | four groups computed from five variables |
| **Cohort** | customers who came in (signed up, or bought for the first time) during the same period | the 167 customers who signed up in the first quarter of 2023 |
| **Retention** | share of a cohort's customers who are still active at a given age | 36% of a cohort's customers order in the following quarter |
| **RFM** | segmentation based on **R**ecency, **F**requency, and **M**onetary value | "champions": recent and frequent |
| **Customer lifetime value** | revenue or margin a customer brings in during their life as a customer | what a new customer brings in over one year |
| **Funnel** | series of steps people go through to buy, with the loss at each step | session, cart, checkout, order |

## The path through this chapter

The core path answers the owner's two questions; the two optional sections give you tools in everyday use.

- **4.1 Customer and portfolio segmentation**: segments from business rules, then from k-means (one iteration computed by hand, choosing the number of segments, reading and naming them), and how to **check** that a segmentation is worth something (stability, predictive power) rather than take its word for it.
- **4.2 Cohort analysis**: define a cohort, build the **retention matrix**, read it, **separate the effects of age, period, and cohort**, avoid the two classic pitfalls (small counts, cut-off observation), measure retention in revenue, and finally answer "do my new customers come back?".
- **➕ 4.3 RFM analysis, customer lifetime value, churn analysis**: score customers by quintiles, estimate a customer lifetime value with a formula and with cohorts, and see why a silent customer is not a lost customer.
- **➕ 4.4 Funnel, retention, and cohort tables**: read the website's funnel (the 127,022 sessions of 2025), and present a cohort table to someone who has no time to decipher it.

As in the previous chapters, **every result is compared with the built-in truth** of the data when it is known, and the chapter insists on what these methods **do not prove**: a segment is not a cause, and a weaker cohort does not necessarily mean weaker customers.

> 🧪 **A warning right away.** These methods always produce a result: k-means returns groups even on a cloud of points with no structure, and a cohort matrix fills up even when the counts are tiny. So we will learn to *test* each result before using it.

## The chapter's data

> 📦 **The data.** The shop's tables from the previous volumes: `customers.csv` (6,000 customers), `orders.csv` (36,395 orders from 2023 to 2025), `order_lines.csv` (the lines and their amounts), `products.csv`, `returns.csv`, and, for section 4.4, `web_sessions.csv` (127,022 website sessions in 2025). They are **simulated**. Two special features shape the whole chapter.
>
> - **Only 4,806 customers placed an order** between 2023 and 2025; 1,194 are registered without any order. Of the 6,000 customers, **4,000 were already registered in January 2023** (so their first *observed* order is not their real first order) and **2,000 signed up between 2023 and 2025**: they are the only ones whose whole history we know, and they are the ones who make up our cohorts.
> - The observation date is **December 31, 2025**. Everything "recent" or "old" is measured from that date.

The first of these two facts is not a technical detail: it decides **which** cohort analyses are legitimate, and we will come back to it at the start of section 4.2.
