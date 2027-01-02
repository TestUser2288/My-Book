# Chapter 10: ➕ Marketing and Web Analytics (Google Analytics)

> "A click is not a visit, a visit is not an order, and an order is not necessarily due to the ad that came before it."

> 🧭 **Supplementary chapter.** It applies the methods of this volume (proportions and confidence intervals, funnels, regression, tests) to the shop's **marketing and web** activity. Nothing in it is needed for the rest of the volume.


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


## 10.1 Sessions, sources, and the conversion funnel

Before talking about money, we need to know **who comes to the website, by which path, and what they do there**. This section sets out the vocabulary, measures conversion by source with its uncertainty, follows the funnel step by step, then warns against a few classic traps.

### 10.1.1 The vocabulary: visitor, session, source, conversion

Web analytics tools share a small vocabulary, which you will find (under similar names) in Google Analytics and its competitors:

- A **visitor** (or *user*) is a browser identified by a small file (a *cookie*). It is **not** a person: the same person on a phone and on a computer makes two visitors, and two people in front of the same computer make only one.
- A **session** is a series of actions by one visitor, which ends after a period of inactivity (30 minutes in many tools). A loyal visitor produces **several** sessions.
- The **source** (or *channel*) says where the session comes from: `direct` (typed address, bookmark, or unknown origin), `organic` (search engine, excluding ads), `paid` (paid advertising), `email`, `social` (social media), `referral` (a link from another site).
- The **device**: mobile, desktop, tablet.
- A **new visitor** is a browser never seen before.
- A **conversion** is an action we have decided to count (here: an **order**). The **conversion rate** is the number of conversions divided by the number of sessions (or of visitors: you have to say which).

> ⚠️ **The denominator pitfall.** "Conversion rate" means nothing without its denominator. In this chapter, it is **orders ÷ sessions**. A tool may also compute it per user, and the two numbers differ: a visitor who comes three times before buying counts as three sessions and one conversion.

The chapter's file has one row per session. Let us see what it describes.

```python
print(s.head(4).to_string(index=False))
print(s.groupby("source").size().sort_values(ascending=False).to_string())
```
<!--output-->
```text
 session_id       date  source  device  new_visitor  page_views  duration_s  add_to_cart  checkout_started  ordered  order_id
          1 2025-01-01  social  tablet            0           3          73            0                 0        0       NaN
          2 2025-01-01 organic desktop            0           5          39            0                 0        0       NaN
          3 2025-01-01    paid  mobile            1           3          51            0                 0        0       NaN
          4 2025-01-01  social  mobile            1           3          26            0                 0        0       NaN
source
organic     43187
direct      35566
paid        17783
social      15243
email        8892
referral     6351
```

The website mainly receives **organic** and **direct** traffic; paid traffic makes up only about one seventh of the sessions.

### 10.1.2 Traffic and conversion by source

The first reading of a traffic report is a table: sessions, orders, conversion rate. It takes one statement to compute, but the rate alone is misleading if we forget that it is **estimated on a finite number of sessions**: we attach a **confidence interval** to it (Volume I, section 1.3). For a proportion, we use the Wilson interval here, more reliable than the normal approximation when the proportion is small.

```python
g = s.groupby("source").agg(sessions=("ordered", "size"), orders=("ordered", "sum"))
g["conversion_%"] = (g["orders"] / g["sessions"] * 100).round(2)
ci = [O.wilson(k, n) for k, n in zip(g["orders"], g["sessions"])]
g["ci_low_%"] = [round(a * 100, 2) for a, b in ci]
g["ci_high_%"] = [round(b * 100, 2) for a, b in ci]
print(g.sort_values("conversion_%", ascending=False).to_string())
```
<!--output-->
```text
          sessions  orders  conversion_%  ci_low_%  ci_high_%
source                                                       
email         8892     772          8.68      8.11       9.29
direct       35566    2467          6.94      6.68       7.21
organic      43187    1736          4.02      3.84       4.21
referral      6351     239          3.76      3.32       4.26
paid         17783     535          3.01      2.77       3.27
social       15243     329          2.16      1.94       2.40
```

Reading the result: conversion goes from **8.68% for email** to **2.16% for social media**, a ratio of four. The intervals of email, direct, and paid do not overlap: these differences are not noise. On the other hand, **referral** (from 3.32% to 4.26%) and **organic** (from 3.84% to 4.21%) do overlap: we cannot conclude that one converts better than the other (an overlap is not a test; the one in the workbook, application 10.1, confirms it). The smaller the source, the wider the interval: referral has only 6,351 sessions.

![Conversion rate by source, with the 95% confidence interval. Email and direct convert best; social and paid convert least.](figures/ch10-conversion-source.png)


> 💡 **A source is read with two numbers.** Its conversion (the rate) and its **volume** (the sessions). Email converts three times better than paid, but it brings in only 7% of sessions: developing it takes more than a click.

The device, for its part, changes almost nothing: we find **4.81%** on mobile, **4.73%** on desktop, and **4.84%** on tablet, with intervals that overlap widely (from 4.66% to 4.97% on mobile, from 4.54% to 4.93% on desktop). In these data, a "mobile first" website is neither better nor worse than another; on a real website, the difference is often large, and that is the reason to look.


### 10.1.3 The funnel: where do we lose visitors?

The overall conversion rate sums up a **path**: see a product, add it to the cart, start the checkout, order. At each step, some of the visitors leave. A **funnel** counts how many sessions get through each step, and the **pass-through rate** from one step to the next says where we lose the most.

```python
n = len(s)
steps = {"sessions": n, "add to cart": int(s["add_to_cart"].sum()),
         "checkout started": int(s["checkout_started"].sum()), "order": int(s["ordered"].sum())}
values = list(steps.values())
for (name, v), prev in zip(steps.items(), [None] + values[:-1]):
    print(f"{name:20s} {v:>7,d}", "" if prev is None
          else f"  pass-through from the previous step: {v / prev * 100:.1f}%")
```
<!--output-->
```text
sessions             127,022 
add to cart           18,116   pass-through from the previous step: 14.3%
checkout started      10,358   pass-through from the previous step: 57.2%
order                  6,078   pass-through from the previous step: 58.7%
```

Out of 127,022 sessions, **14.3%** add an item to the cart; of these, **57.2%** start the checkout; and of those, **58.7%** end up ordering. The most **massive** loss is the first one (85.7% of sessions add nothing), but the most **actionable** is often the last: a session that started the checkout showed an intention to buy, and 41.3% of them stop before the end.

Let us look at the same thing **by source**: one channel's funnel may break at a different place from another's.

```python
f = s.groupby("source")[["add_to_cart", "checkout_started", "ordered"]].sum()
f["sessions"] = s.groupby("source").size()
tab = pd.DataFrame({"cart_%": f["add_to_cart"] / f["sessions"] * 100,
                    "checkout_%": f["checkout_started"] / f["add_to_cart"] * 100,
                    "order_%": f["ordered"] / f["checkout_started"] * 100}).round(1)
print(tab.loc[["email", "direct", "organic", "referral", "paid", "social"]].to_string())
```
<!--output-->
```text
          cart_%  checkout_%  order_%
source                               
email       17.8        68.6     71.0
direct      16.5        62.5     67.0
organic     13.4        55.0     54.4
referral    12.6        56.1     53.2
paid        12.6        49.8     48.0
social      11.9        46.3     39.3
```

The three columns show that the weak sources lose people **at every step**: sessions from social media add to the cart less often (11.9% against 17.8% for email), start the checkout less often (46.3% against 68.6%), and finish it much less often (39.3% against 71.0%). The conversion gap is therefore not an accident at one step: this is probably a less determined audience, from start to finish.

![Funnel by source: share of sessions reaching each step. Social and paid lose more at each step than email and direct.](figures/ch10-funnel.png)


### 10.1.4 The season: traffic and conversion vary over the year

One month's numbers cannot be compared with another's without care. Website traffic goes from about 9,000 to 10,000 sessions a month from January to October, then to **14,524 in November and 14,838 in December** (+50%). Conversion varies too, but less clearly.

```python
monthly = s.assign(month=s["date"].dt.month).groupby("month").agg(sessions=("ordered", "size"),
                                                                  conversion=("ordered", "mean"))
monthly["conversion_%"] = (monthly["conversion"] * 100).round(2)
print(monthly[["sessions", "conversion_%"]].to_string())
```
<!--output-->
```text
       sessions  conversion_%
month                        
1          9903          4.55
2          9020          3.79
3          9886          4.03
4          9582          4.64
5          9775          4.95
6          9789          4.78
7         10159          4.51
8          9929          3.54
9          9627          5.46
10         9990          5.31
11        14524          4.92
12        14838          6.13
```

Conversion goes from **3.54% in August to 6.13% in December**, or 2.6 points between the lowest and the highest month; between two neighboring months, the difference is most often below one point. Two readings are called for. First, the **change from one month to the next mixes chance and season**: with 10,000 sessions and a conversion rate close to 5%, a confidence interval of ±0.4 point is normal, so a 0.5-point difference between two neighboring months proves nothing. Second, the relevant comparison is **with the same month of the previous year**, not with the month before: we do not compare December with November, we compare December 2025 with December 2024 (our file covers only 2025: we would have to ask for the 2024 sessions).


### 10.1.5 Traffic quality versus volume: the paradox

An owner who wants "more visitors" often gets **more traffic and a lower overall conversion rate**. This is not a paradox: it is a **mix** effect. The overall conversion rate is the **average of the conversion rates by source, weighted by the number of sessions** (Volume I, section 1.5.3). Adding sessions from a source that converts less than average brings the average down, even if orders increase.

Let us measure it. Imagine that the shop gets 10,000 additional sessions, either from social media (conversion 2.16%) or from email (8.68%), assuming that these sessions convert like those of their source.

```python
base = s["ordered"].sum() / len(s) * 100
for src in ["social", "email"]:
    cv = s.loc[s["source"] == src, "ordered"].mean()
    new = (s["ordered"].sum() + 10000 * cv) / (len(s) + 10000) * 100
    print(f"+10,000 {src:6s} sessions: +{10000 * cv:.0f} orders, overall conversion {base:.2f}% -> {new:.2f}%")
```
<!--output-->
```text
+10,000 social sessions: +216 orders, overall conversion 4.78% -> 4.59%
+10,000 email  sessions: +868 orders, overall conversion 4.78% -> 5.07%
```

The 10,000 social media sessions add **216 orders** and **lower** the overall conversion rate from 4.78% to 4.59%; the 10,000 email sessions add 868 orders and raise it to 5.07%. A dashboard that shows only the overall conversion rate therefore makes the social media campaign look like a deterioration, when in fact it adds sales. The reverse is also true: we can "improve" the overall conversion rate by **removing** weak traffic, while losing orders. The right measure of each source is its **contribution** (orders, margin) compared with its **cost** (section 10.2), not the overall conversion rate.

A second mix effect concerns **new visitors**. Overall, they convert less (4.55%) than known visitors (5.04%). But source by source, the gap becomes tiny or changes direction: 7.00% against 6.86% for direct, 3.95% against 4.11% for organic. The reason is that **email** mostly reaches known visitors (only 15% new, against 55% in the other sources) and converts a lot. The overall gap is therefore due to the **composition** by source, not to a "new visitor" effect: this is the mechanism of Simpson's paradox from Volume I, applied to the web.


### 10.1.6 Four pitfalls of traffic reports

Traffic reports are easy to produce and easy to misread. Here are four pitfalls you will meet all the time.

**"Direct" traffic is a catch-all.** Here it makes up **28%** of sessions and **40.6%** of orders. It is not an acquisition channel: these are sessions whose origin is **unknown or erased** (typed address, bookmark, messaging app, a link whose origin was lost…). Part of this traffic is **mislabeled** email or social media traffic. When you see direct converting at 7%, do not conclude "my customers type in my address": ask **how much of it comes from elsewhere**. The remedy is to label the links of every campaign systematically (campaign parameters in the addresses).

**A session is not a user.** A visitor who comes three times before buying generates three sessions, two of them without a purchase: conversion **per session** is lower than conversion **per user**. Only compare numbers computed in the same way.

**Bots and nonhuman traffic** inflate sessions and deflate conversion. Here, 10.5% of sessions see only one page (the same rate, between 10.4% and 10.8%, whatever the source): the absence of any difference by source shows that the simple "bounce" distinguishes nothing in these data, and that a metric is informative only if it varies.

**A conversion is not a person.** An order is linked to a session, but we do not know whether the customer was already known. In our database, 345 of the 6,078 orders of 2025 are the customer's **first observed order** (over our three years of data); the other 5,733 come from customers who had already ordered. This will matter for the acquisition cost (section 10.2).


> ✅ **Key takeaways.**
> - The **conversion rate** is a ratio: always say **what you divide by what**, and give it a **confidence interval**.
> - Conversion varies a lot from one source to another (from 2.2% to 8.7% here), and the **funnel** shows at which step we lose visitors.
> - Compare with the **same month** of the previous year, not with the month before.
> - The **overall** conversion rate is a weighted average: more weak traffic lowers the average while adding sales. Judge each source on its **contribution** and its **cost**.
> - "Direct" traffic is a catch-all, a session is not a user, and an order is not a new customer.

> 📒 **Practice.** Workbook, chapter 10: applications 10.1 and 10.2, exercises 10.1 to 10.4.


## 10.2 Acquisition cost, return on investment, and attribution

The owner asks whether the spending is **profitable**. To answer, we have to move from visits to **dollars**: how much an order costs, how much it brings in, and above all whether the advertising **caused** it. This section moves forward in three stages: measure (costs, return, margin), look at the link between spend and orders, then tackle the hardest question, **causality**.

### 10.2.1 From click to order: three costs

The file `campaigns.csv` gives, for each month and each source that costs money, the **spend**, the **impressions** (times shown), and the **clicks**. From it we draw three costs:

- the **cost per click** (CPC) $=\dfrac{\text{spend}}{\text{clicks}}$;
- the **cost per session**, when we set the spend against the sessions measured by the website;
- the **cost per order** $=\dfrac{\text{spend}}{\text{orders from the source}}$.

```python
cost = camp.groupby("source")[["spend", "impressions", "clicks"]].sum()
cost["sessions"] = s.groupby("source").size().reindex(cost.index)
cost["orders"] = s.groupby("source")["ordered"].sum().reindex(cost.index)
cost["cpc"] = cost["spend"] / cost["clicks"]
cost["cost_per_session"] = cost["spend"] / cost["sessions"]
cost["cost_per_order"] = cost["spend"] / cost["orders"]
print(cost[["spend", "clicks", "sessions", "orders"]].round(0).astype(int).to_string())
```
<!--output-->
```text
        spend  clicks  sessions  orders
source                                 
email    8240   55290      8892     772
paid    42374   68231     17783     535
social  22529   49193     15243     329
```

The second display gives the unit costs.

```python
print(cost[["cpc", "cost_per_session", "cost_per_order"]].round(2).to_string())
```
<!--output-->
```text
         cpc  cost_per_session  cost_per_order
source                                        
email   0.15              0.93           10.67
paid    0.62              2.38           79.20
social  0.46              1.48           68.48
```

An order costs on average **\$10.67** by email, **\$68.48** on social media, and **\$79.20** through paid advertising, while the gross margin of a website order is about \$32 in 2025 (computed in section 10.2.2). The comparison is brutal: at \$10.67, email is profitable; at more than \$68, the other two channels are not **if we count only this order**. Let us keep this idea in mind: we will discuss it without brushing it aside.

One detail catches the eye: the ad platforms report **68,231 clicks** for paid advertising, but the website measures only **17,783 sessions** from this source, about **26%**. These two numbers do not measure the same thing: the click is counted **by the platform** when the person clicks; the session is counted **by you** when the page loads and the tracking runs. In between, there are accidental clicks, bots, pages abandoned before loading, tracking refusals… (see section 10.3). The gap is **deliberately large** in the simulated data: on a real website, the two numbers are usually much closer, and a very low ratio should trigger a technical check before any conclusion.


### 10.2.2 ROAS, ROI: from revenue to margin

Two acronyms come up again and again:

- **ROAS** (*return on ad spend*) is the attributed revenue divided by the spend: $\text{ROAS}=\dfrac{\text{attributed revenue}}{\text{spend}}$;
- **ROI** (return on investment) relates the **net gain** to the spend: $\text{ROI}=\dfrac{\text{margin}-\text{spend}}{\text{spend}}$.

ROAS is easy to compute and **misleading**: it compares revenue, which contains the purchase cost of the products (and the sales tax, if we are not careful), with a spend. A ROAS of 3 does not say whether we are making or losing money: everything depends on the **margin**. The **break-even ROAS** is the inverse of the margin rate: with a gross margin of 38% of revenue before tax, we need a ROAS (before tax) above $1/0.38\approx2.6$ to cover the advertising, and that is before paying for staff, rent, and delivery.

Let us compute these measures by source, linking each order to its gross margin before tax (revenue before tax minus the purchase cost of the items, Volume I, section 1.5.4).

```python
w = s[s["order_id"].notna()].merge(m, on="order_id")
g = w.groupby("source").agg(orders=("revenue", "size"), revenue=("revenue", "sum"), margin=("margin", "sum"))
r = cost[["spend"]].join(g)
r["roas"] = r["revenue"] / r["spend"]                      # revenue before tax
r["roi_%"] = (r["margin"] - r["spend"]) / r["spend"] * 100
r["margin_after_ads"] = r["margin"] - r["spend"]
digits = {"spend": 0, "revenue": 0, "margin": 0, "roas": 2, "roi_%": 1, "margin_after_ads": 0}
print(r[list(digits)].round(digits).to_string())
```
<!--output-->
```text
          spend  revenue   margin  roas  roi_%  margin_after_ads
source                                                          
email    8240.0  61897.0  23090.0  7.51  180.2           14850.0
paid    42374.0  43859.0  16656.0  1.04  -60.7          -25718.0
social  22529.0  28913.0  11109.0  1.28  -50.7          -11419.0
```

Reading the result. Email has a ROAS of **7.5** and an ROI of **+180%**: \$8,240 spent for \$23,090 of margin, a net gain of about \$14,850. Paid advertising has a ROAS of **1.04** and an ROI of **−61%**: \$42,374 spent for \$16,656 of margin, a **loss** of about \$25,700. Social media is at **−51%**. A ROAS of 1.04 **looks** acceptable ("I get my spending back in revenue") while the channel destroys value: that is why ROAS alone is not enough.

![ROAS before tax by source (bars) and break-even ROAS (dashed line). Only email is above the break-even line; paid advertising and social media are below it.](figures/ch10-roi-source.png)


Two reservations nevertheless prevent us from concluding "paid advertising must be cut":

1. The calculation counts only the sale made **in the session** that came from this source. A customer acquired today may come back: this is **customer lifetime value**, studied in chapter 4 (section 4.3).
2. The ROI assumes that **all** these orders are due to the advertising. If the customer would have bought anyway, the advertising brought in nothing (sections 10.2.5 and 10.2.6).


### 10.2.3 The cost of acquiring a customer

An order is not a **new customer**. The **customer acquisition cost** (CAC) is the spend divided by the number of **new customers** obtained. In our data, an order belongs to a new customer when it is the first **observed** order of that customer.

```python
new = w.groupby("source")["first_order"].sum()
cac = (cost["spend"] / new.reindex(cost.index)).round(0)
# margin over 24 months of a customer who signed up in 2023 (computed in the workbook, application 10.3)
value = 149.1
print(pd.DataFrame({"new_customers": new.reindex(cost.index), "cac_dollars": cac}).to_string())
print("value of a customer over 24 months (gross margin): $" + str(value),
      "| new customers of the year, all sources:", int(new.sum()), "out of", len(w), "orders")
```
<!--output-->
```text
        new_customers  cac_dollars
source                            
email              42        196.0
paid               32       1324.0
social             23        980.0
value of a customer over 24 months (gross margin): $149.1 | new customers of the year, all sources: 345 out of 6078 orders
```

The numbers are **spectacular**: **\$1,324** per new customer for paid advertising (32 new customers), **\$980** for social media (23 new), **\$196** for email (42 new). Compare this with what a customer brings in: about **\$149** of gross margin over the first two years (detailed calculation in the workbook). At first glance, we are losing money everywhere.

This must be qualified, for two reasons. First, **only 345 orders out of 6,078** are first orders: the great majority of sales come from existing customers, whom the advertising also reaches, and which cannot be counted as acquisition. Second, these calculations charge all the spend to **new** customers, whereas part of the budget serves to **retain** existing ones. The cost per order (10.2.1, \$79 for paid) and the CAC (\$1,324) therefore answer two different questions, and **neither** says what the advertising caused: if some of these sales would have happened anyway, its true cost is higher; if it starts purchases that are completed through another source, it is lower. **Only a test** (10.2.6) could tell. What we can say without a test: at these levels, and with orders linked in this way, paid advertising does not pay for itself on a new customer's first order.


### 10.2.4 Spend and orders: average cost is not marginal cost

The cost per order is an **average** cost. To decide whether to increase or reduce the budget, what counts is the cost of the **additional order**: what the 1,001st order would cost if we spend a little more. The two can differ a lot (diminishing returns: the first dollars reach the easy audiences, the next ones audiences that are less and less receptive).

To measure it, we compare **month by month** the paid spend and the orders from that source.

![Paid advertising spend and orders from the paid source, by month in 2025. The higher the spend, the more orders there are, but November and December combine high spend and high season.](figures/ch10-spend-orders.png)


The relationship is clear (**correlation of 0.84** between spend and orders). A simple regression gives a slope of about **0.021 order per dollar**, in other words an apparent marginal cost of about **\$48** per additional order (1 ÷ 0.021), **less** than the average cost of \$79. It is tempting to conclude: "let us increase the budget."

But look at the November and December points: spend is high there **and** so is the season (total traffic goes from 10,000 to 14,500 sessions). **Spend is correlated with the season** (correlation of 0.94 between paid spend and the month's total traffic), exactly as in the advertising example of Volume I. To separate the two, we add the month's total traffic as a control variable.

```python
import statsmodels.formula.api as smf
naive = smf.ols("ord ~ spend", q).fit()
adjusted = smf.ols("ord ~ spend + total_traffic", q).fit()
for name, mod in [("no control", naive), ("with the month's traffic", adjusted)]:
    b, (lo, hi) = mod.params["spend"], mod.conf_int().loc["spend"]
    print(f"{name:24s} orders per $1,000: {1000 * b:5.1f}  (95% CI: {1000 * lo:5.1f} to {1000 * hi:5.1f})  "
          f"| p = {mod.pvalues['spend']:.3f}")
```
<!--output-->
```text
no control               orders per $1,000:  20.9  (95% CI:  11.3 to  30.4)  | p = 0.001
with the month's traffic orders per $1,000:   3.7  (95% CI: -21.8 to  29.2)  | p = 0.750
```

Without control, \$1,000 of spend seems to bring in **20.9 orders** (from 11.3 to 30.4: the interval is clear). With the month's traffic as a control, the effect falls to **3.7 orders** per \$1,000, with an interval that contains zero and goes from −21.8 to 29.2: **we know almost nothing anymore**, neither that the spend has no effect, nor that it has one. (Total traffic contains the paid sessions themselves; with the traffic from the other sources only, the result is the same: 4.2 orders, from −21.5 to 29.8.) Twelve months are enough to show that a link exists, but not to separate it from the season. This is the same lesson as in Volume I: a correlation between a spend and a result does not measure the effect of the spend when both follow the same season. To measure a **marginal cost**, we must make the spend **vary** independently of the season: that is a **test**.


### 10.2.5 Attribution: who gets the credit for an order?

In real life, a customer does not come just once. They see an ad on a social network, come back through a search engine three days later, click on an email, then type in the website's address to buy. **Which source should get the order?** This is the question of **attribution**, and the answers differ.

The most common models:

- **last click**: all the credit to the **last** source before the purchase;
- **first click**: all the credit to the **first**;
- **linear**: the credit is shared **equally** among all the touchpoints;
- **U-shaped** (position-based): 40% to the first touchpoint, 40% to the last, 20% shared among those in the middle.

Our sessions have only one source each: we therefore cannot compare these models on the real data. We will **make up 4,000 customer journeys**, of 1 to 5 touchpoints, arranging for social media and advertising to come rather at the **start** of the journeys, and direct and email rather at the **end** (which is common in practice). **These journeys are invented**; they serve only to show how the chosen model moves the credit around.

```python
journeys = O.made_up_journeys(4000)
print("examples:", journeys[:3])
models = ["last click", "first click", "linear", "U-shaped"]
cred = pd.DataFrame({mo: O.attribution(journeys, mo) for mo in models}).mul(100).round(1)
print(cred.loc[["direct", "email", "organic", "paid", "social", "referral"]].to_string())
```
<!--output-->
```text
examples: [['social', 'email', 'organic', 'paid', 'direct'], ['organic', 'social', 'social'], ['paid', 'paid', 'email', 'organic']]
          last click  first click  linear  U-shaped
direct          40.8         16.6    26.5      27.7
email           24.6         11.6    19.0      18.5
organic         17.8         25.5    22.6      22.0
paid             9.6         21.0    14.8      15.1
social           3.8         20.8    12.9      12.6
referral         3.4          4.6     4.3       4.1
```

The same population of 4,000 orders gives **different rankings**. With **last click**, direct receives 40.8% of the credit and email 24.6%, while paid advertising (9.6%) and social media (3.8%) look almost useless. With **first click**, the roles are reversed: social media goes up to **20.8%** and paid advertising to **21.0%**, while direct falls to 16.6%. The linear and U-shaped models lie in between.

![Share of the credit given to each source by attribution model, over 4,000 made-up journeys. Last click favors direct and email; first click favors social media and paid advertising.](figures/ch10-attribution.png)


No model is "the right one": each is a **convention**. (Your tool may not offer them all: Google Analytics 4 dropped first click, linear, time decay, and position-based in the fall of 2023, and kept only last click and a "data-driven" model; *not run here*.) Last click rewards the source that **closes** the sale (email, direct) and ignores those that **start** it (social media, advertising); first click does the opposite. A dashboard that shows only one model makes a decision for you. The good practice: **compare at least two models**, and act on a budget only if the conclusion **survives** the change of model. In our example, the only robust finding is that email and direct close more often than they start (65% of last touchpoints, 28% of first ones), and that paid and social do the opposite.


### 10.2.6 Incrementality: what the advertising really caused

Even a good attribution model shares out **the orders that took place**; it does not say how many **would not have taken place without the advertising**. The only way to find out is the same as for an A/B test (chapter 2): **compare** an exposed group with an unexposed **control group**, formed **at random**. What is added in the exposed group is called **incremental**.

We make up a test: 60,000 people, 20% of whom, drawn at random, do **not** see the ad. The baseline purchase rate is 3%, and the ad adds 0.3 point (**built-in truth**: in real life, we would not know it).

```python
t = O.holdout_test()
exp, ctl = t[t["exposed"] == 1], t[t["exposed"] == 0]
print(f"exposed: {len(exp):,} people, purchase rate {exp['purchase'].mean() * 100:.2f}% "
      f"| control: {len(ctl):,} people, {ctl['purchase'].mean() * 100:.2f}%")
incremental = exp["purchase"].sum() - ctl["purchase"].mean() * len(exp)
last_click = int(exp.loc[exp["clicked"] == 1, "purchase"].sum())
print(f"incremental purchases (estimated): {incremental:.0f} "
      f"| purchases attributed by last click: {last_click}")
```
<!--output-->
```text
exposed: 47,994 people, purchase rate 3.31% | control: 12,006 people, 2.95%
incremental purchases (estimated): 174 | purchases attributed by last click: 683
```

The 47,994 exposed people buy at **3.31%**, the 12,006 control people at **2.95%**: the difference is **0.36 point**. Over the exposed people, this represents about **174 incremental purchases**. Yet last click credits the advertising with **683 purchases** (those of exposed people who clicked before buying). The gap is **one to four**: according to this estimate, about three out of four purchases "attributed" to the advertising would have taken place without it. This is what the test reveals and what attribution cannot see.

Three precautions for a real test:

- The control group must be **drawn at random** (or, failing that, be a comparable geographic area or a control period), not chosen by hand.
- It must be **large enough**: here, the 0.36-point difference on 12,006 control people remains uncertain: its 95% interval goes from 0.02 to 0.70 point (workbook, application 10.4; see also section 2.5 on power).
- The test measures the effect of **this** advertising, on **this** population, **now**: it does not generalize blindly.


### 10.2.7 Four pitfalls of a profitability calculation

**Cannibalization between channels.** A person who receives an email from the shop is **already** a customer or interested: they might have bought by typing in the address ("direct"). Email shows a ROAS of 7.5, but this number **probably overstates** its effect, because its audience is already won over. Conversely, paid advertising targets a colder audience: it may bring fewer immediate sales and more **awareness**, which last click does not see.

**Every platform counts itself a winner.** Each ad platform often credits itself with the orders it touched: add up their reports, and the total exceeds the actual number of orders. The only reliable total is that of **your order database**.

**The attribution window.** Is an order placed 28 days after a click due to that click? Each tool sets its window (7, 30, 90 days); changing it changes the numbers. Set it **before** looking at the results.

**ROI on the first order.** We have seen it: counting only the first order understates the value of a loyal customer, but counting that value in full credits the advertising with sales it did not cause. No simple calculation settles the matter: one more reason to **test**.

> ✅ **Key takeaways.**
> - Three costs: **per click**, **per order**, **per new customer**. The last is the highest and the most honest about acquisition.
> - **ROAS** compares revenue with a spend and says nothing about the margin; **ROI in dollars of margin** is the right measure. The break-even ROAS is the inverse of the margin rate.
> - Spend and orders **follow the season**: a monthly correlation does not give the marginal cost. To know it, we must **vary** the spend.
> - **Attribution** models are **conventions**: compare at least two before acting.
> - **Incrementality** is measured with a **control group** drawn at random; it can divide by four the credit given by last click.

> 📒 **Practice.** Workbook, chapter 10: applications 10.3 and 10.4, exercises 10.5 to 10.8.


## 10.3 Reading a web analytics tool without being fooled

In a real company, we almost never analyze a "raw" session file like the one in this chapter: we read **reports** produced by a web analytics tool, the most widespread of which is **Google Analytics**. This section does not run that tool and reproduces none of its screens. It explains **how to read its reports**, what makes them incomplete, and how to **reconcile** them with the order database, which remains the reference.

> ⚠️ **Not run here, and to be checked.** The names of reports, metrics, and menus in a commercial tool **change from one version to another** and with the language. The terms below are general **concepts**; for any precise name, exact definition, or metric calculation, **consult the documentation of the version you use**.

### 10.3.1 A tool's vocabulary, and what is really computed

A tool's report is only a **calculation on events**. The table matches the common concepts with what we have computed in this chapter, with the pitfall of each.

| Concept in a tool (not run here) | What it is | Equivalent in this chapter | Pitfall |
|-------------|-----------------|---------------|-----------------|
| **User** | a browser or device recognized by an identifier | not in the file (one session per row) | a user is not a person (two devices = two users) |
| **Session** | a group of events by one user, ended by inactivity | one row of `web_sessions.csv` | the exact definition (length of inactivity, midnight) differs from one tool to another; in Google Analytics 4, 30 minutes of inactivity by default, adjustable |
| **Event** | a measured action (page view, click, add to cart, purchase) | the columns `add_to_cart`, `checkout_started`, `ordered` | a badly placed event fires twice or never (10.3.5) |
| **Conversion** (key event) | an event we declare important | `ordered` | we count events, not necessarily actual orders |
| **Channel group** | default grouping of sources | the `source` column | the grouping rules are the tool's, not yours |
| **Source / medium / campaign** | the precise origin of a session | `source` (a single value) | without campaign parameters in the links, a good part falls into "direct" |
| **Conversion rate** | conversions ÷ (sessions or users) | `ordered / sessions` | the denominator changes the number (10.1.1) |
| **Bounce / engagement rate** | share of sessions "without interaction" or "engaged" | `page_views == 1` here | the definition has changed: in Google Analytics 4, a bounce is a session that is not "engaged" (no more than 10 seconds, no key event, fewer than two pages) |
| **Funnel** | steps of a path | section 10.1.3 | an open funnel and a closed one do not count the same way |
| **Attribution model** | rule for sharing the credit | section 10.2.5 | the models available and the window depend on the tool (10.2.5) |

The principle for reading a report: **never accept a number whose definition you do not know**. Before comparing two reports, two periods, or two tools, check that they count the same thing.

### 10.3.2 Incomplete data: consent and blockers

A web analytics tool sees only the visitors whose **browser runs its tracking code**. People who **refuse** tracking (consent requested by a banner, according to the rules of your country) and those who use a tracking **blocker** are **invisible**, or replaced by an **estimate**: some tools model the behavior of those who refuse from that of the visitors who accept (with Google Analytics, this depends on how the website has set up its consent banner: in the "basic" setup, nothing at all is sent for a visitor who refuses). This is not a detail: on some websites, it is a quarter of the traffic or more, and the proportion varies with the source, the device, and the audience.

To measure the effect, we **make up** a "tool view": we assume that the proportion of visitors measured depends on the source (from 55% for social media to 95% for email, whose audience is already made up of customers). **These rates are invented**; in real life, they are known only by comparing with the order database.

```python
view = O.tool_view(s)
cmp_src = pd.DataFrame({"actual_sessions": s.groupby("source").size(),
                        "seen_sessions": view.groupby("source").size(),
                        "actual_orders": s.groupby("source")["ordered"].sum(),
                        "seen_orders": view.groupby("source")["ordered"].sum()})
cmp_src["actual_share_%"] = (cmp_src["actual_orders"] / cmp_src["actual_orders"].sum() * 100).round(1)
cmp_src["seen_share_%"] = (cmp_src["seen_orders"] / cmp_src["seen_orders"].sum() * 100).round(1)
n_seen = int(view["ordered"].sum())
print(f"sessions seen: {len(view):,} ({len(view) / len(s) * 100:.1f}%) "
      f"| orders seen: {n_seen:,} ({n_seen / s['ordered'].sum() * 100:.1f}%)")
print(cmp_src[["actual_orders", "seen_orders", "actual_share_%", "seen_share_%"]].to_string())
```
<!--output-->
```text
sessions seen: 95,496 (75.2%) | orders seen: 4,821 (79.3%)
          actual_orders  seen_orders  actual_share_%  seen_share_%
source                                                            
direct             2467         2084            40.6          43.2
email               772          736            12.7          15.3
organic            1736         1321            28.6          27.4
paid                535          330             8.8           6.8
referral            239          158             3.9           3.3
social              329          192             5.4           4.0
```

The made-up tool sees **75.2%** of sessions and **79.3%** of orders: a quarter of the sessions and a fifth of the orders are missing, and above all they are missing **unevenly**. Email's share of orders goes from 12.7% to **15.3%**, that of paid advertising from 8.8% to **6.8%**, that of social media from 5.4% to **4.0%**. This imbalance distorts decisions: let us compute the ROAS of each source with the orders **seen** instead of the actual orders.

```python
spend_s = camp.groupby("source")["spend"].sum()
wv = view[view["order_id"].notna()].merge(m, on="order_id")
roas = pd.DataFrame({"actual_roas": w.groupby("source")["revenue"].sum() / spend_s,
                     "tool_roas": wv.groupby("source")["revenue"].sum() / spend_s}).dropna().round(2)
print(roas.loc[["email", "social", "paid"]].to_string())
```
<!--output-->
```text
        actual_roas  tool_roas
source                        
email          7.51       7.14
social         1.28       0.74
paid           1.04       0.65
```

The ROAS of paid advertising goes from **1.04** to **0.65** and that of social media from **1.28** to **0.74**, while that of email hardly moves (from 7.51 to 7.14). A tool that undercounts the "cold" sources more makes them look **even less profitable** than they are. Without reconciliation with the database, we would be wrong by more than **a third** on the paid channel.

> 💡 **Missing data are not missing at random.** Refusing to be tracked depends on the audience and the source: it is the same problem as the "not at random" missing values of Volume II (section 1.1.3). It cannot be fixed by multiplying by a single coefficient.


### 10.3.3 Sampling, privacy thresholds, and delays

Three other properties of these tools change how a report should be read. They are described here without being run; the exact names and thresholds are **to be checked** in the documentation.

**Sampling.** To answer a complex question quickly on a lot of data, a tool may compute its report on only **part** of the sessions and **extrapolate**. The result is an **estimate with its uncertainty**, not a count: a visibly sampled report (some tools show it with an icon or a note) cannot be compared with an exact count. Let us measure the effect on our data by keeping only 10% of the sessions.

```python
smp = s.sample(frac=0.10, random_state=1)
rows = []
for src, gg in smp.groupby("source"):
    k, n = int(gg["ordered"].sum()), len(gg)
    lo, hi = O.wilson(k, n)
    rows.append((src, n, round(k / n * 100, 2), round(lo * 100, 2), round(hi * 100, 2)))
print(pd.DataFrame(rows, columns=["source", "sample_sessions", "conversion_%", "ci_low_%",
                                  "ci_high_%"]).to_string(index=False))
```
<!--output-->
```text
  source  sample_sessions  conversion_%  ci_low_%  ci_high_%
  direct             3524          6.13      5.38       6.97
   email              877          9.58      7.80      11.71
 organic             4327          4.09      3.54       4.72
    paid             1751          3.08      2.37       4.00
referral              621          3.54      2.35       5.31
  social             1602          2.43      1.79       3.31
```

On 10% of the sessions, email conversion is estimated at 9.58% with an interval from **7.80% to 11.71%**, whereas the exact calculation gives 8.68%; social media conversion is estimated at 2.43% for a true value of 2.16%. The small sources suffer most: referral has only 621 sessions in the sample, and its interval goes from 2.35% to 5.31%. Conclusion: a sampled report **is enough for a general trend**, not for comparing two small sources.

**Privacy thresholds.** To protect people, a tool may **hide** rows whose count is too small (for example in demographic reports on a small number of users). A report with missing rows therefore does not add up: the sum of the visible rows may be lower than the total shown. This is the idea of small counts from Volume II (chapter 5, section 5.4.2).

**Processing delays.** A tool's data are not always final when we read them: the last few days may be **incomplete** and fill in later (Google Analytics 4 announces 24 to 48 hours of processing, and some data arrive later still). A report read in the morning often shows yesterday too low. Never compare "yesterday" with a complete average without waiting for the processing delay.


### 10.3.4 Reconciling the tool and the order database

The web analytics tool and the **order database** do not tell the same story, and the database is the authority on revenue. The analyst's job is to **understand the gap**, following the three-step method of Volume II (section 3.3.2): compare the **counts**, compare the **totals**, **explain** the difference.

**Step 1: the counts.** In 2025, the database contains **12,946 orders**, of which **6,078** for the `Website` channel, 5,442 for `Shop`, and 1,426 for `Social` (selling through social media, not to be confused with the website's traffic *source* `social`). A web analytics tool, installed on the **website**, can only see orders **placed on the website**: at best 47% of the year's orders.

![From the orders in the database to those seen by the web analytics tool. Sales in the shop and through social media do not go through it; among those of the website, part escapes tracking (made-up tool view).](figures/ch10-reconciliation.png)


**Step 2: the totals, month by month.** Within the scope of the website, we compare the number of orders **per month** between the database and the session file.

```python
db_site = ord25[ord25["channel"] == "Website"].groupby(ord25["order_date"].dt.month).size()
web = s.groupby(s["date"].dt.month)["ordered"].sum()
seen = view.groupby(view["date"].dt.month)["ordered"].sum()
rec = pd.DataFrame({"database": db_site, "web_sessions": web, "made_up_tool": seen})
rec["web_gap"] = rec["web_sessions"] - rec["database"]
rec["tool_coverage_%"] = (rec["made_up_tool"] / rec["database"] * 100).round(1)
print(rec.loc[[1, 6, 11, 12]].to_string())
print("total gap, web sessions - database:", int(rec["web_gap"].abs().sum()),
      "| yearly coverage of the made-up tool:",
      f"{rec['made_up_tool'].sum() / rec['database'].sum() * 100:.1f}%")
```
<!--output-->
```text
    database  web_sessions  made_up_tool  web_gap  tool_coverage_%
1        451           451           362        0             80.3
6        468           468           381        0             81.4
11       715           715           558        0             78.0
12       910           910           719        0             79.0
total gap, web sessions - database: 0 | yearly coverage of the made-up tool: 79.3%
```

The session file matches the database **exactly** (zero gap, because the simulated data link every order to a session). The made-up tool, for its part, covers **79.3%** of orders over the year, with a monthly coverage that stays close to that level. In a real situation, we read this coverage as an **indicator of tracking quality**: we compute it every month, and a **sudden drop** (for example after a change to the consent banner or an update of the website) is the sign of a technical problem, not of a fall in sales.

**Step 3: explain.** The possible causes of a coverage gap fall into a few families: the **scope** (sales outside the website), **consent and blockers**, **implementation errors** (code missing from a page), **duplicate events** (next section), and processing **delays**. We test them one by one, as we did for the register and the website in Volume II.


### 10.3.5 The reliability of events: a purchase counted twice

Tools count **events** triggered by code placed in the pages. If this code is badly placed, it fires **twice** (for example when the visitor reloads the confirmation page) or **never** (a page without the code, a loading error, a browser that blocks it). In both cases, the number of conversions moves away from the number of orders.

Let us make up the first case: for 3% of orders, the "purchase" event is sent twice.

```python
ev = O.duplicate_events(s)
print(f"purchase events received: {len(ev):,} | distinct orders: {ev['order_id'].nunique():,} "
      f"| surplus: {(len(ev) / ev['order_id'].nunique() - 1) * 100:.1f}%")
deduplicated = ev.drop_duplicates("order_id")
print(f"after removing duplicates on the order identifier: {len(deduplicated):,}")
```
<!--output-->
```text
purchase events received: 6,262 | distinct orders: 6,078 | surplus: 3.0%
after removing duplicates on the order identifier: 6,078
```

The tool would record **6,262** purchases for **6,078** actual orders, a surplus of **3.0%**: the tool's revenue would be inflated by about as much. The remedy is to **give each purchase a unique identifier** (the order number) and to **remove duplicates**: it is the equivalent, for an event, of the unique key of Volume II (section 2.2.2). Google Analytics 4, for example, provides a parameter for this, `transaction_id`, which its documentation asks you to send with every purchase precisely to avoid duplicates (*not run here*). A tool's revenue that is systematically higher than the database's is a classic sign of duplicates (or of a tax, shipping fees, or canceled orders counted on one side only); revenue that is lower suggests missing events.


### 10.3.6 A checklist before believing a report

Before making a decision based on a web analytics report, ask these questions:

1. **What is the definition** of each metric (session, conversion, rate), for **this version** of the tool?
2. **Is the report sampled?** Are small rows hidden?
3. **Are the data complete** for the period (processing delay)?
4. **What share of the traffic is invisible** (consent, blockers), and **is it the same for every source**?
5. **Are conversions free of duplicates** and aligned with the order database?
6. **Does the scope** match the question (sales in the shop, sales by phone, marketplace)?
7. **Is a comparison** made over the **same period** and with the **same settings**?
8. **Could a test** say whether the spend **caused** the orders (10.2.6)?

> ✅ **Key takeaways.**
> - A tool's report is a **calculation on events**: demand its **definition** before reading it.
> - A tool's data are **incomplete** (consent, blockers, delays), and **unevenly** so depending on the source: this can reverse a budget decision.
> - The **order database** remains the reference: **reconcile** every month (counts, totals, explanation) and track the tool's **coverage**.
> - **Events** can be counted twice or never: **remove duplicates** on the order identifier.
> - The menus and names of a commercial tool change: **check the documentation** of your version.

> 📒 **Practice.** Workbook, chapter 10: application 10.5, exercises 10.9 and 10.10.


## Chapter 10 summary

You can now:

- **speak the language of the web** (visitor, session, source, conversion) and always state the **denominator** of a conversion rate;
- **measure conversion by source** with its **confidence interval**, follow a **funnel** step by step, compare with the **same month** of the previous year;
- **explain** why more traffic can lower the overall conversion rate (mix effect) and recognize the pitfalls of "direct" traffic, of the session, and of the first order;
- **compute** three costs (per click, per order, per new customer), tell **ROAS** from **ROI in dollars of margin**, and know the **break-even** ROAS;
- **recognize** that a monthly correlation between spend and orders follows the **season** and does not give the marginal cost;
- **compare** **attribution** models (last click, first click, linear, U-shaped) and **measure what is incremental** with a control group;
- **read a web analytics tool**: demand the definitions, anticipate incomplete data (consent, blockers), sampling, thresholds, and delays, **reconcile** with the order database, and **remove duplicate** events.

The chapter has put numbers on ideas that often remain convictions:

| Question | What we measured |
|---|---|
| Conversion of sessions | 4.78% on average; from 2.16% (social) to 8.68% (email) |
| Funnel | 14.3% of sessions add to the cart; 57.2% of these start the checkout; 58.7% of those order |
| Adding 10,000 social media sessions | +216 orders, but the overall conversion rate falls from 4.78% to 4.59% |
| ROAS before tax | email 7.51; social 1.28; paid advertising 1.04 (break-even ≈ 2.6) |
| ROI on margin | email +180%; social −51%; paid advertising −61% |
| Spend and orders | 20.9 orders per \$1,000 without control; 3.7 (from −21.8 to 29.2) with the month's traffic |
| Attribution (made-up journeys) | paid advertising receives 9.6% of the credit with last click and 21.0% with first click |
| Incremental (made-up test) | 174 incremental purchases against 683 attributed by last click |
| Tool view (made up) | 79.3% of orders seen; the ROAS of paid advertising falls from 1.04 to 0.65 |

The thread running through the chapter fits in one sentence: **a marketing number makes sense only when related to its definition, its cost, and what would have happened without it**. Conversion describes, ROI puts a number on it, and only the comparison with a control group establishes the cause; and the tool that produces the numbers must itself be **reconciled** with the order database.

> ⚠️ **An honest reminder.** The journeys with several touchpoints, the control group, the tool view, and the duplicate events are **made up** to illustrate a mechanism: they do not describe the real shop. Google Analytics was not run; its concepts are described, and are **to be checked** in the documentation of your version.

This chapter was **supplementary**: the rest of the volume does not assume it. Chapter 11 moves to new ground: **operations** and the **supply chain** (deliveries, inventory, suppliers).

> 📒 **Practice.** Workbook, chapter 10: applications 10.1 to 10.5 (conversion by source, funnel, profitability by source, attribution and control group, reconciliation of a web tool) and exercises 10.1 to 10.10.
