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

```python hide
assert round(cost.loc["paid", "spend"]) == 42374 and int(cost.loc["paid", "clicks"]) == 68231 and int(cost.loc["paid", "sessions"]) == 17783
assert round(cost.loc["email", "cost_per_order"], 2) == 10.67 and round(cost.loc["social", "cost_per_order"], 2) == 68.48 and round(cost.loc["paid", "cost_per_order"], 2) == 79.20
assert round(cost.loc["paid", "cpc"], 2) == 0.62 and round(cost.loc["social", "cpc"], 2) == 0.46 and round(cost.loc["email", "cpc"], 2) == 0.15
assert round(cost.loc["paid", "sessions"] / cost.loc["paid", "clicks"] * 100) == 26
assert round(s.loc[s["order_id"].notna(), ["order_id"]].merge(m, on="order_id")["margin"].mean()) == 32
```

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

```python hide
order_src = ["email", "social", "paid"]
fig, ax = plt.subplots(figsize=(6.0, 3.2))
vals = [r.loc[k, "roas"] for k in order_src]
threshold = (r["revenue"].sum() / r["margin"].sum())
ax.bar(order_src, vals, color=[AQUA, RED, ORANGE], width=0.55)
ax.axhline(threshold, color=MUTED, ls="--", lw=1.2)
ax.text(2.45, threshold + 0.15, f"break-even ≈ {threshold:.1f}", ha="right", fontsize=8, color="#52514e")
for i, v in enumerate(vals):
    ax.text(i, v + 0.12, f"{v:.2f}", ha="center", fontsize=9)
ax.set_ylim(0, 8.4); ax.set_ylabel("ROAS (revenue before tax ÷ spend)"); ax.set_title("ROAS by source that costs money", loc="left")
save(fig, "ch10-roi-source.png")
```
<!--output-->
```text
figure: ch10-roi-source.png
```

Two reservations nevertheless prevent us from concluding "paid advertising must be cut":

1. The calculation counts only the sale made **in the session** that came from this source. A customer acquired today may come back: this is **customer lifetime value**, studied in chapter 4 (section 4.3).
2. The ROI assumes that **all** these orders are due to the advertising. If the customer would have bought anyway, the advertising brought in nothing (sections 10.2.5 and 10.2.6).

```python hide
assert round(r.loc["email", "roas"], 1) == 7.5 and round(r.loc["paid", "roas"], 2) == 1.04 and round(r.loc["social", "roas"], 2) == 1.28
assert round(r.loc["email", "roi_%"]) == 180 and round(r.loc["paid", "roi_%"]) == -61 and round(r.loc["social", "roi_%"]) == -51
assert round(r.loc["email", "margin"]) == 23090 and round(r.loc["paid", "margin"]) == 16656 and round(r.loc["email", "margin_after_ads"]) == 14850 and round(r.loc["paid", "margin_after_ads"]) == -25718
assert round(r["revenue"].sum() / r["margin"].sum(), 1) == 2.6
assert round(w["margin"].sum() / w["revenue"].sum() * 100) == 38
```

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

```python hide
assert int(new.sum()) == 345 and int(new["paid"]) == 32 and int(new["social"]) == 23 and int(new["email"]) == 42
assert cac["paid"] == 1324 and cac["social"] == 980 and cac["email"] == 196
cust = pd.read_csv(os.path.join(O.D, "customers.csv"), parse_dates=["signup_date"])
nv = cust[(cust["signup_date"] >= "2023-01-01") & (cust["signup_date"] < "2023-10-01")]
mm = m.merge(nv[["customer_id", "signup_date"]], on="customer_id")
mm = mm[mm["order_date"] < mm["signup_date"] + pd.Timedelta(days=730)]
assert round(mm["margin"].sum() / len(nv), 1) == 149.1
```

### 10.2.4 Spend and orders: average cost is not marginal cost

The cost per order is an **average** cost. To decide whether to increase or reduce the budget, what counts is the cost of the **additional order**: what the 1,001st order would cost if we spend a little more. The two can differ a lot (diminishing returns: the first dollars reach the easy audiences, the next ones audiences that are less and less receptive).

To measure it, we compare **month by month** the paid spend and the orders from that source.

![Paid advertising spend and orders from the paid source, by month in 2025. The higher the spend, the more orders there are, but November and December combine high spend and high season.](figures/ch10-spend-orders.png)

```python hide
sm = s.assign(month=s["date"].dt.strftime("%Y-%m")).groupby(["month", "source"]).agg(sessions=("ordered", "size"), ord=("ordered", "sum")).reset_index()
cp = camp.merge(sm, on=["month", "source"])
q = cp[cp["source"] == "paid"].copy()
tot = s.assign(month=s["date"].dt.strftime("%Y-%m")).groupby("month").size().rename("total_traffic")
q = q.merge(tot, left_on="month", right_index=True)
fig, ax = plt.subplots(figsize=(6.0, 3.3))
ax.scatter(q["spend"], q["ord"], color=BLUE, s=34, zorder=3)
for _, rw in q.iterrows():
    if rw["month"] in ("2025-02", "2025-11", "2025-12", "2025-06"):
        ax.annotate({"02": "Feb.", "06": "June", "11": "Nov.", "12": "Dec."}[rw["month"][5:]], (rw["spend"], rw["ord"]), textcoords="offset points", xytext=(-9, 7) if rw["month"] == "2025-06" else (5, 4), fontsize=8, color="#52514e")
ax.xaxis.set_major_formatter("{x:,.0f}"); ax.margins(x=0.09)
ax.set_xlabel("Paid spend of the month ($)"); ax.set_ylabel("Orders from the paid source")
ax.set_title("Spend and orders, paid source, 2025", loc="left")
save(fig, "ch10-spend-orders.png")
```
<!--output-->
```text
figure: ch10-spend-orders.png
```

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

```python hide
assert round(np.corrcoef(q["spend"], q["ord"])[0, 1], 2) == 0.84 and round(np.corrcoef(q["spend"], q["total_traffic"])[0, 1], 2) == 0.94
assert round(naive.params["spend"], 3) == 0.021 and round(1 / naive.params["spend"]) == 48
other = s[s["source"] != "paid"].assign(month=lambda d: d["date"].dt.strftime("%Y-%m")).groupby("month").size().rename("other_traffic")
a2 = smf.ols("ord ~ spend + other_traffic", q.merge(other, left_on="month", right_index=True)).fit()
assert [round(1000 * v, 1) for v in (a2.params["spend"], *a2.conf_int().loc["spend"])] == [4.2, -21.5, 29.8]
assert round(1000 * naive.params["spend"], 1) == 20.9 and round(1000 * naive.conf_int().loc["spend", 0], 1) == 11.3 and round(1000 * naive.conf_int().loc["spend", 1], 1) == 30.4
assert round(1000 * adjusted.params["spend"], 1) == 3.7 and round(1000 * adjusted.conf_int().loc["spend", 0], 1) == -21.8 and round(1000 * adjusted.conf_int().loc["spend", 1], 1) == 29.2
```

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

```python hide
fig, ax = plt.subplots(figsize=(6.6, 3.5))
order_src = ["direct", "email", "organic", "paid", "social", "referral"]
width = 0.2
for i, (mo, col) in enumerate(zip(models, [BLUE, ORANGE, AQUA, VIOLET])):
    ax.bar(np.arange(6) + (i - 1.5) * width, cred.loc[order_src, mo], width, color=col, label=mo)
ax.set_xticks(range(6)); ax.set_xticklabels(order_src); ax.set_ylabel("% of the credit")
ax.legend(frameon=False, ncol=4, fontsize=8, loc="upper right")
ax.set_title("Attribution: the chosen model decides the ranking", loc="left")
save(fig, "ch10-attribution.png")
```
<!--output-->
```text
figure: ch10-attribution.png
```

No model is "the right one": each is a **convention**. (Your tool may not offer them all: Google Analytics 4 dropped first click, linear, time decay, and position-based in the fall of 2023, and kept only last click and a "data-driven" model; *not run here*.) Last click rewards the source that **closes** the sale (email, direct) and ignores those that **start** it (social media, advertising); first click does the opposite. A dashboard that shows only one model makes a decision for you. The good practice: **compare at least two models**, and act on a budget only if the conclusion **survives** the change of model. In our example, the only robust finding is that email and direct close more often than they start (65% of last touchpoints, 28% of first ones), and that paid and social do the opposite.

```python hide
assert [round(cred.loc[k, "last click"], 1) for k in ["direct", "email", "paid", "social"]] == [40.8, 24.6, 9.6, 3.8]
assert [round(cred.loc[k, "first click"], 1) for k in ["social", "paid", "direct"]] == [20.8, 21.0, 16.6]
assert len(journeys) == 4000
```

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

```python hide
assert [len(exp), len(ctl)] == [47994, 12006] and round(exp["purchase"].mean() * 100, 2) == 3.31 and round(ctl["purchase"].mean() * 100, 2) == 2.95
assert round(incremental) == 174 and last_click == 683
```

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
