# Chapter 6: KPI Design and Metric Frameworks

> "What gets measured gets managed, provided you know what you are measuring, and why."


One Monday in January, the owner walks into your office with a stack of paper. "Every Monday, I get **forty numbers**: revenue by day, by channel, by category, the number of visits, the number of returns, the stock of every product, the delivery times… I spend an hour on them, I no longer know what matters, and last week I discovered a delivery problem **three weeks after** it had started. **Which ones should I follow?**"

It is one of the questions analysts hear most often, and one of the most badly framed: people think they are asking for a list, when they are asking for **a way to decide**. A number is a KPI only if it leads to action. The previous chapters of this volume taught you to **explore**, to **test**, to **explain**, and to **forecast**; this one teaches you to **choose what you look at, every week, and under what conditions you can trust it**.

## The path of this chapter

The chapter follows the owner's question, from the definition of a number to the reading of its changes.

- **6.1 What makes a good KPI.** A KPI (*key performance indicator*) is a number that is **tied to a decision**, **defined in writing**, and **hard to game**. We compute a dozen of the shop's indicators, with a single piece of code, and we flush out the calculation traps and the side effects: what happens when the number becomes a goal.
- **6.2 Metric trees and frameworks.** An overall number (revenue) **breaks down** into factors (traffic, conversion, order value): the tree tells you **where to look** when the number moves. We also compare the best-known frameworks (balanced scorecard, AARRR, OKR, North Star) with a critical eye.
- **6.3 Targets, baselines, and thresholds.** A number with nothing to compare it to says nothing. We see what a target is made of, which baselines to use (previous year, budget, industry), how to draw **alert thresholds** based on the real variability, and how to tell **noise from signal**.

The chapter ends with a **one-page dashboard** and a **KPI dictionary** that the owner can read in five minutes.

> 💡 **Intuition.** A dashboard is not a photo album of the data: it is an **instrument panel**. A pilot does not watch every dial all the time; they follow a few, whose normal values they know, and they know what they will do if one of them leaves its zone.

## The chapter's data

We go back to the shop of the previous chapters (Volume I, and Volume III, chapter 1). Everything is **simulated**, and the built-in truth is known (docstring of `build/analysis_data_a3.py`); we reveal it when it sheds light on an indicator.

> 📦 **The data.** `orders.csv` and `order_lines.csv` (2023 to 2025), `products.csv`, `returns.csv`, `customers.csv`, `daily_activity.csv`, `web_sessions.csv` (127,022 website sessions in 2025), `deliveries.csv`, `daily_stock.csv` (20 products in 2025), `budget_actual_2025.csv`, `monthly_income_statement.csv`, `annual_balance_sheet.csv`, and `industry_benchmark.csv` (**fictional** median and quartiles of the industry). As in Volume I, the shop's prices include sales tax (in the US, it is usually added at the register); the rate is set at 20% **for illustration**.

The data do not all cover the same periods: website sessions and stock levels are available only for **2025**, while orders go back to 2023. When an indicator exists only for 2025, we will say so; that is already a lesson of this chapter: **an indicator with no history cannot be compared with its own past**.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.6 and exercises 6.1 to 6.12; each one points to the section of the book that sheds light on it.


## 6.1 What makes a good KPI

An indicator is a **number in the service of a decision**. This section sets out the criteria of a good KPI, computes those of the shop, then turns to the traps: those of calculation (one word, several formulas) and those of use (an indicator that you target often stops being a good indicator).

### 6.1.1 One number, one decision

Take the owner's forty numbers again. For each of them, a single question: **"if this number leaves its normal zone, what do we do?"** There are three possible answers.

- **"We change something."** It is a steering indicator: the on-time delivery rate drops, we call the carrier; the stockout rate rises, we order earlier.
- **"Now we know, that's all."** It is a context number (the week's number of order lines): useful for interpreting the others, useless to follow on its own.
- **"We don't know."** It is a number to remove from the dashboard, or to tie to a decision before keeping it.

A KPI is therefore defined by a **trio**: a number, **a person who can act**, **a possible action**. Take away any of the three, and you have a statistic, not a KPI.

We also distinguish two families.

| Family | Question asked | Example for the shop | Weakness |
|---|---|---|---|
| **Outcome** (lagging) | What did we achieve? | revenue, margin, active customers | arrives **too late** to correct anything |
| **Steering** (leading) | Where are we heading, and what can we still change? | website visits, additions to cart, shipping time, stockouts | **speaks less** to senior management |

Outcome indicators tell you whether you have won; steering indicators tell you **why**, and **in time**. The owner needed a steering indicator: the on-time delivery rate would have flagged the problem in about a week, not in three.

#### From forty to ten: sorting in practice

To sort the owner's forty numbers, we put them through the three answers above, one at a time. Here is the result for twelve of them, which gives the **flavor** of the exercise.

| Number received on Monday | Decision tied to it? | Verdict |
|---|---|---|
| Revenue of the week | monthly review of the trajectory | **keep** (outcome) |
| On-time deliveries of the week | call the carrier | **keep** (steering) |
| Stockout rate of the 20 main products | order earlier | **keep** (steering) |
| Return rate of the week | correct a product page or a supplier problem | **keep** (steering) |
| Website conversion | review the buying path | **keep** (steering) |
| Number of order lines | none on its own | **remove** (the average order value gives the context) |
| Revenue on Tuesday, Wednesday, Thursday… | none: the daily noise is too strong | **group** by week |
| Stock of each product (120 rows) | replenishment order | **move out of the dashboard** into an operational report; keep only the stockout rate |
| Website page views | none on its own | **remove** |
| Number of registered customers | none on its own | **replace** with active customers |
| Ad spend | budget decisions | **keep**, with the cost per order (chapter 10) |
| Website share of revenue | channel strategy | **keep** (strategic context, quarterly) |

We go from forty to about ten, **without losing a single decision**. Notice that sorting is also a matter of **frequency**: the same indicator can be weekly for a manager and quarterly for the owner.

> ✅ **Key takeaways.** For each number: **which decision, who makes it, when**. A useful dashboard combines a few outcome indicators with, above all, steering indicators that announce them.

### 6.1.2 The written definition: the KPI sheet

Two people who talk about the "return rate" are not necessarily talking about the same thing: returns as a share of lines sold? of orders? of revenue? counted on the date of the sale or the date of the return? For the March number to be comparable with April's, and the shop's with the industry's, the definition must be **written down** once and for all. Here is the minimal sheet.

| Item | Example: "return rate" |
|---|---|
| **Name** | Return rate (lines) |
| **Decision tied to it** | Improve a product's quality or description, negotiate with a supplier |
| **Formula** | order lines returned ÷ order lines sold |
| **Scope** | all channels; sales of the period (even if the return comes later) |
| **Period and reference date** | week or month **of the sale** |
| **Source** | tables `order_lines` and `returns` |
| **Owner** | the purchasing manager |
| **Frequency** | weekly |
| **Favorable direction** | down |
| **Known limits** | returns on the latest sales arrive late: the value is **underestimated** for three weeks |

This sheet looks like paperwork; it is the first line of defense against arguments over numbers. We will build the definitions of the dashboard's KPIs in section 6.3.6.

### 6.1.3 The criteria of a good indicator

A short list is enough to test an indicator. It must be:

1. **tied to a decision**, as we have just seen;
2. **measurable** reliably, with data available at the frequency you want;
3. **comparable** over time (the same definition from one period to the next) and with a baseline (a budget, the previous year, the industry);
4. **understandable** by those who use it, without a manual;
5. **actionable**: a specific person can act on it;
6. **hard to game**: improving the number must mean improving reality (we come back to this in 6.1.6).

You may also know the acronym **SMART** (specific, measurable, achievable, realistic, time-bound); it mostly describes a **target** (section 6.3), not an indicator. Remember the six questions above instead.

Two points of vocabulary come up all the time.

**Rate or volume?** A **volume** (the number of orders) grows with the size of the business, the season, advertising; a **rate** (the share of sessions that end in an order, the return rate) **normalizes** it. To steer quality, we prefer a rate; to steer size, a volume. In both cases, always look at **the denominator**: a rate that rises because its denominator collapses does not signal an improvement.

**Absolute or relative value?** A 5% rise in revenue does not mean the same thing if the industry is growing by 10% or shrinking by 3%. Hence the need for baselines (section 6.3).

### 6.1.4 Computing the shop's indicators, once

Now for the data. The golden rule when you set up a dashboard: **each indicator is computed by a single function**, which everyone uses. Otherwise, one name covers two formulas and the numbers diverge. Our function `kpis` returns the shop's indicators for a given year (it is written in `build/tools_ch06.py`; its code is short, and each formula follows a sheet like the one in 6.1.2). Here, first, is the "core": the six indicators available for 2024 and 2025.

```python
core = ["Revenue with tax ($)", "Orders", "Average order value ($)", "Gross margin rate (before tax, %)",
        "Return rate (lines, %)", "Website share of revenue (%)"]
print(pd.DataFrame({"2024": pd.Series(k24), "2025": pd.Series(k25)}).loc[core].round(2).to_string())
```
<!--output-->
```text
                                         2024        2025
Revenue with tax ($)               1189461.17  1324763.72
Orders                               12031.00    12946.00
Average order value ($)                 98.87      102.33
Gross margin rate (before tax, %)       36.17       37.96
Return rate (lines, %)                   5.83        6.29
Website share of revenue (%)            42.25       46.63
```

Revenue grows by 11.4%; orders, by 7.6%; the average order value, by 3.5%; the margin rate gains 1.8 points. The **return rate**, for its part, rises by 0.5 points: growth does not come free. More than half of that rise (0.3 points) simply comes from the growing weight of the website, where customers return more. Seven other indicators are computed for 2025 only: for conversion and stockouts, the data go no further back; for the others, it is a choice made to save space.

```python
others = [c for c in k25 if c not in core]
print(pd.Series({c: k25[c] for c in others}).round(2).to_string())
```
<!--output-->
```text
Website conversion rate (%)              4.78
On-time deliveries (%)                  73.47
Stockout rate (%)                        7.36
Customers active over 12 months (%)     64.58
Customer acquisition cost ($)           98.58
Staff costs / revenue before tax (%)    12.78
Inventory turnover (per year)            4.23
```

A number on its own still says nothing: **73% of deliveries on time**, is that good? It depends on the baseline (section 6.3). Notice too that each row hides a definition: the "customers active over 12 months" are the customers with at least one order in 2025, divided by the 6,000 customers in the database; the "acquisition cost" divides the marketing spend of 2025 by the number of customers whose **first order** (in our files, which start in 2023) dates from 2025. With another definition (for example, the number of customers who signed up during the year), the number would change. **An indicator exists only with its sheet.**

> 🧪 **Remark.** Several of these numbers are **ratios of two sums** (margin over revenue, returns over lines). Always compute them as `sum(numerator) ÷ sum(denominator)` over the whole period, never by averaging rates that have already been computed: that is the first trap of the next section.

### 6.1.5 The calculation traps

These traps are **silent**: the number is wrong, but it looks reasonable.

#### The average of averages

An overall rate is not the average of the rates of its parts, unless the parts have the same size. An example worked by hand: two channels. The first has 100 orders and 10% of returns; the second, 900 orders and 2% of returns. The average of the two rates is $(10+2)/2=6\%$; the overall rate is $(100\times0.10+900\times0.02)/1{,}000=2.8\%$. Less than half. You must **weight** by the denominator, in other words go back to the sums. In our data, the three channels have return rates of 3.3%, 6.9%, and 8.8% for very different numbers of lines; their simple average (6.36%) is slightly off from the overall rate (6.29%).


#### One word, three formulas

"The return rate" can be computed in three ways. Let us compare them for 2025.

```python
order_ret = x25.groupby("order_id")["returned"].max()
in_dollars = x25.loc[x25["returned"], "amount"].sum() / x25["amount"].sum()
print("by lines:", round(x25["returned"].mean() * 100, 2), "%")
print("by orders (at least one return):", round(order_ret.mean() * 100, 2), "%")
print("in dollars (returned sales / sales):", round(in_dollars * 100, 2), "%")
```
<!--output-->
```text
by lines: 6.29 %
by orders (at least one return): 13.64 %
in dollars (returned sales / sales): 6.38 %
```

The first two numbers differ by a **factor of two** because the denominator changes (an order has several lines). None of the three definitions is wrong; only one must be **the** definition of the KPI, and the industry's must be the same for the comparison to mean anything.

#### Periods that do not line up

A return arrives a few days **after** the sale. If you divide the returns **recorded** in December by December's sales, you mix two populations. Of the lines sold in December 2025, 6.76% were returned (matching each return to its sale); the returns **recorded** in December, divided by the lines sold in December, give 6.46%. And 101 returns of 2025 sales are **dated 2026**: an indicator computed on December 31 is incomplete. Hence the note "underestimated for three weeks" in the sheet, and the rule: **date the indicator by the sale**, and let the period mature.


#### Small counts

A rate computed on few observations is **unstable**: a single row moves the number. By hand, for an on-time delivery rate of 78%, the uncertainty of one week (the standard deviation due to chance alone) is $\sqrt{0.78\times0.22/n}$: about 5.9 points for 50 orders, 3.6 points for 134, and 1.9 points for 500. A dashboard by **pickup point** or by **product** (a few dozen orders a week) therefore makes rates swing in ways that mean nothing. The remedy is to **group** (by month, by product family) or to display the **count** next to the rate; we will make this a rule when we get to thresholds (6.3.5).


#### The running total that hides the trend

An indicator **accumulated** since the start of the year (revenue from January to date) can only go up: it is always "positive" and never raises an alert. You read a trend on **separate periods** (the week, the month) or on a **rolling** window (the last 12 months). The running total is for comparing with an annual budget, not for detecting a problem.

> ⚠️ **Pitfall.** Before comparing two values of a KPI, check three things: **same formula**, **same denominator**, **same period**. Many spectacular "changes" come from a change of definition, like the website's switch to cents in Volume II.

### 6.1.6 When the KPI becomes the target: Goodhart's law

There is a more insidious trap: the **use** of the number. The economist Charles Goodhart stated, in a more technical form, an idea that is summed up today as follows: *when a measure becomes a target, it ceases to be a good measure.* As soon as a number is rewarded, people optimize the number, sometimes at the expense of what it was meant to represent. Here are three examples with our data.

**The number of orders and promotions.** The owner wants "more orders": so we run promotions. Compare the promotion days (seasonal sales and Black Friday) with the other days.

```python
daily = d["x"].groupby("order_date").agg(margin=("margin_bt", "sum"), n=("order_id", "nunique"))
j = d["days"].set_index("date").join(daily)
g = j.groupby("promo_active")[["n", "margin"]].mean().round(1)
print(g.rename(index={0: "other days", 1: "promotion days"},
               columns={"n": "orders/day", "margin": "margin before tax/day ($)"}))
```
<!--output-->
```text
                orders/day  margin before tax/day ($)
promo_active                                         
other days            32.8                     1053.9
promotion days        35.4                      836.4
```

On promotion days, there are **8% more orders** but **21% less margin**: the margin rate falls from 37.9% to 30.4%. If you reward the number of orders, you choose the promotion, and the business gets poorer. (These days are not ordinary days: they fall in January, in June and July, and in November. The comparison is descriptive; measuring the *causal* effect of a promotion takes the methods of chapter 2.)

**The average order value and a minimum order.** To "raise the average order value", you can refuse small orders (a \$40 minimum, for example): the indicator rises mechanically.

```python
op = x25.groupby("order_id")["amount"].sum()
large = op[op >= 40]
print("orders under $40:", round((op < 40).mean() * 100, 1), "% | average order value:", round(op.mean(), 2),
      "->", round(large.mean(), 2), "| revenue:", round((large.sum() / op.sum() - 1) * 100, 1), "%")
```
<!--output-->
```text
orders under $40: 22.3 % | average order value: 102.33 -> 125.02 | revenue: -5.1 %
```

The average order value **jumps by 22%**, revenue **drops by 5%**: you have won the indicator and lost sales. (The calculation assumes that every small order disappears; in reality, some customers would add to their cart, and the loss would be smaller.)

**Conversion and low-quality traffic.** Conversion measures the share of sessions that end in an order. If you buy a lot of "social" traffic (2.2% conversion), orders increase but conversion falls; if the team is judged on conversion, it will stop buying that traffic, even when it is profitable. Let us simulate 20,000 more "social" sessions, converting like that source's current sessions.

```python
s = d["sess"]; C, N = s["ordered"].sum(), len(s); cr = s.loc[s["source"] == "social", "ordered"].mean()
after = (C + 20000 * cr) / (N + 20000)
print("conversion:", round(C / N * 100, 2), "% ->", round(after * 100, 2), "% | orders:", C, "->",
      round(C + 20000 * cr))
```
<!--output-->
```text
conversion: 4.78 % -> 4.43 % | orders: 6078 -> 6510
```

Conversion **falls by 7%** while orders **rise by 7%**. Neither number, on its own, says whether that traffic was worth buying: for that, you need the **cost per order** and the margin (chapter 10).

![Three indicators that become goals: each time, one number (in blue) improves while another (in orange) gets worse; looking at only one of them misleads. Indices, 100 = baseline situation.](figures/ch06-goodhart.png)


What can you do about it? Three habits help.

1. **Pair each KPI with a counter-metric.** Orders with margin, average order value with revenue, conversion with the number of orders. The side effect shows as soon as the two diverge.
2. **Target an outcome, not a means.** "Increase total margin" rather than "the number of orders".
3. **Look at the distribution, not just the average.** An average order value that rises because the small orders disappear shows up in the histogram.

> ✅ **Key takeaways.** A good KPI is **defined in writing**, **comparable**, **actionable**, and **paired with a counter-metric**. The calculation traps (average of averages, denominator, period) make a number lie; the traps of use (Goodhart) make it lie **once it is targeted**. Section 6.2 teaches you to break a number down so that you know what to look at when it moves.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 and 6.2, exercises 6.1 to 6.5.


## 6.2 Metric trees and frameworks

An overall number (revenue, margin) moves for **several reasons at once**. A **metric tree** breaks it down into simpler factors: when the number changes, the tree shows **which branch to search**. This section builds the shop's trees, then reviews the best-known frameworks, which are ways of organizing several trees.

### 6.2.1 A multiplicative tree: sessions × conversion × order value

The first classic breakdown in e-commerce: website revenue is the **product** of three factors.

$$\text{website revenue}=\underbrace{\text{sessions}}_{\text{traffic}}\times\underbrace{\frac{\text{orders}}{\text{sessions}}}_{\text{conversion}}\times\underbrace{\frac{\text{revenue}}{\text{orders}}}_{\text{average order value}}.$$

It is an **identity**: cancel the fractions, and the product gives back revenue, to the dollar. Let us check it on the 2025 data.

```python
site = x25[x25["channel"] == "Website"]
sessions, orders, revenue = len(d["sess"]), site["order_id"].nunique(), site["amount"].sum()
conversion, order_value = orders / sessions, revenue / orders
print("sessions:", sessions, "| conversion:", round(conversion * 100, 3), "% | average order value: $",
      round(order_value, 2))
print("product: $", round(sessions * conversion * order_value, 2), "| website revenue: $",
      round(revenue, 2))
```
<!--output-->
```text
sessions: 127022 | conversion: 4.785 % | average order value: $ 101.63
product: $ 617715.45 | website revenue: $ 617715.45
```

The equality is exact, as it must be. Each factor corresponds to **a family of actions** and to **a team**: traffic is a matter of acquisition (advertising, search ranking, email), conversion of the website's usability and of the offer, and the average order value of the product range, prices, and add-on sales. When revenue falls, you no longer ask "why?" but **"which of the three factors fell?"**.

![The tree of website revenue in 2025: three factors whose product gives back revenue exactly. Traffic is itself a sum (an additive tree) of sources.](figures/ch06-revenue-tree.png)


The "sessions" factor breaks down in turn, but **additively**: total traffic is the sum of its sources (organic 34%, direct 28%, paid 14%, social 12%, email 7%, referral 5%). Trees therefore mix **products** (read as percentage changes) and **sums** (read as contributions in dollars).

### 6.2.2 Additive trees, and the margin tree

An **additive** tree cuts a total into parts that add up: revenue by channel, by category, by month. Its reading rule is simple: the change in the total is the **sum of the changes** in the branches. Here is the change from 2024 to 2025 by channel.

```python
x24 = d["x"][d["x"]["year"] == 2024]
t = pd.concat([x24.groupby("channel")["amount"].sum().rename("2024"),
               x25.groupby("channel")["amount"].sum().rename("2025")], axis=1)
t["change ($)"] = t["2025"] - t["2024"]
t["share of change"] = (t["change ($)"] / t["change ($)"].sum() * 100).round(0)
print(t.round(0).astype(int).to_string())
print("total: $", round(t["change ($)"].sum()))
```
<!--output-->
```text
           2024    2025  change ($)  share of change
channel                                             
Shop     558143  560974        2831                2
Social   128787  146074       17287               13
Website  502531  617715      115184               85
total: $ 135303
```

(The rows are rounded to the dollar, hence the one-dollar gap with the total. The table reads without any calculation: the **website** explains 85% of the rise in revenue, the shop almost none of it.)


By category, the rise comes mainly from **Garden** (+\$44,245) and **Home** (+\$36,014), then from Décor (+\$23,669), Cookware (+\$16,127), Bath (+\$10,193), and Stationery (+\$5,054).

The same exercise works for **margin**: a margin is a product of three factors, like revenue.

$$\text{gross margin}=\text{orders}\times\underbrace{\text{average order value before tax}}_{\text{items}\times\text{average price}}\times\text{margin rate}.$$

In 2025, the 12,946 orders, an average order value before tax of \$85.27, and a margin rate of 37.96% give back the gross margin of \$419,017 (an identity to check in the workbook, application 6.3). As with the website, we now know that margin can move because we sell **more often** (orders), **more each time** (order value), or **better** (margin rate: prices, purchase costs, discounts, and the **mix**, meaning how sales are spread across products).

Let us apply the same logic to the **change in margin** between 2024 and 2025. Three factors, three effects: we value each effect by replacing the factors one by one, from their 2024 value to their 2025 value, in order (orders, then order value before tax, then margin rate).

```python
m24, m25 = x24["margin_bt"].sum(), x25["margin_bt"].sum()
n24, n25 = x24["order_id"].nunique(), x25["order_id"].nunique()
h24, h25 = x24["amount"].sum() / 1.2 / n24, x25["amount"].sum() / 1.2 / n25
t24, t25 = m24 / (x24["amount"].sum() / 1.2), m25 / (x25["amount"].sum() / 1.2)
e_volume, e_value, e_rate = (n25 - n24) * h24 * t24, n25 * (h25 - h24) * t24, n25 * h25 * (t25 - t24)
print("change in margin: $", round(m25 - m24), "= volume", round(e_volume), "+ order value",
      round(e_value), "+ margin rate", round(e_rate))
```
<!--output-->
```text
change in margin: $ 60450 = volume 27270 + order value 13517 + margin rate 19662
```

Gross margin gains **\$60,450**: \$27,270 thanks to volume, \$13,517 thanks to order value, and **\$19,662 thanks to the margin rate** (from 36.2% to 38.0%). The last effect is the most interesting: is the shop selling better products, with fewer discounts? Check before you believe it. Catalog prices went up by 3% on January 1, 2025, and our table gives only one purchase cost per product, the same for both years. At 2024 prices, the margin rate of 2025 would have been 36.1%: the gain comes **from the price increase**, not from the mix or the discounts. The tree **located** the change; it took one more calculation to understand it, and chapter 7 gives the method.


### 6.2.3 Reading the tree to locate a change

When a number moves, the tree lets you **split the change** between the factors. For a product of two factors, $\text{revenue}=n\times p$, the change between two years splits as follows:

$$\Delta\text{revenue}=\underbrace{(n_{25}-n_{24})\,p_{24}}_{\text{volume effect}}+\underbrace{n_{25}\,(p_{25}-p_{24})}_{\text{order value effect}}.$$

(We chose to value the volume effect at the previous year's average order value, and the order value effect at the new year's volume: the sum gives back the change exactly, with nothing left over.)

```python
n24, n25 = x24["order_id"].nunique(), x25["order_id"].nunique()
p24, p25 = x24["amount"].sum() / n24, x25["amount"].sum() / n25
volume, value = (n25 - n24) * p24, n25 * (p25 - p24)
print("change in revenue: $", round(x25["amount"].sum() - x24["amount"].sum()), "= volume",
      round(volume), "+ order value", round(value))
```
<!--output-->
```text
change in revenue: $ 135303 = volume 90463 + order value 44840
```

Of the \$135,303 of growth, **two thirds** (\$90,463) come from more orders, **one third** (\$44,840) from larger orders. This is the starting point of a **variance analysis** (the subject of supplementary chapter 7): the tree tells you **where** the change is; it does not yet tell you **why**. For the *why*, you need hypotheses and tests (chapters 2 and 3).

> 🧪 **Remark.** There are several ways to split a change between two factors: valuing the volume effect at the new year's order value would give a slightly different split. What matters is to **choose a convention, write it down**, and stick to it; the tree is there to **locate**, not to attribute to the dollar.

### 6.2.4 The frameworks

A complete dashboard covers several trees: a framework helps you **forget nothing** and **balance** the points of view. Here are four widely used frameworks, summarized and then applied to the shop; none of them is "the right one": they are **lenses for reading** a business.

| Framework | Principle | Applied to the shop |
|---|---|---|
| **Balanced scorecard** | four points of view: finance, customers, internal processes, learning | margin; active customers; on-time deliveries, stockouts; training of the sales team |
| **AARRR** ("pirate metrics") | five stages of the customer journey: acquisition, activation, retention, revenue, referral | sessions; addition to cart; active customers; revenue; (referral: not measured in this volume's data) |
| **OKR** (objectives and key results) | one qualitative objective, 2 to 4 measurable results, over a quarter | "Deliver on time"; on-time deliveries from 73% to 85%… |
| **North Star** | a single metric that sums up the value delivered to customers | "orders delivered on time and with no return" |

#### The AARRR journey in our data

The AARRR framework reads well as a **funnel**: at each step, you count how many sessions continue. (The funnel of a single visit covers acquisition, activation, and revenue; retention is read in the cohorts of chapter 4.)

```python
s = d["sess"]
steps = {"sessions": len(s), "add to cart": s["add_to_cart"].sum(),
         "checkout started": s["checkout_started"].sum(), "order": s["ordered"].sum()}
funnel = pd.Series(steps).to_frame("n")
funnel["pct_of_sessions"] = (funnel["n"] / len(s) * 100).round(1)
print(funnel.to_string())
```
<!--output-->
```text
                       n  pct_of_sessions
sessions          127022            100.0
add to cart        18116             14.3
checkout started   10358              8.2
order               6078              4.8
```

Of 127,022 sessions, 14.3% add a product to the cart, 8.2% start the checkout, and 4.8% place an order: **12,038 sessions with a filled cart end without an order**. The right action depends on the step where you lose the most.

The same funnel, **by traffic source**, shows where to act: an "email" session converts at 8.7%, a "social" session at 2.2%.

```python
f = s.groupby("source")[["add_to_cart", "checkout_started", "ordered"]].mean().mul(100).round(1)
print(f.sort_values("ordered", ascending=False).to_string())
```
<!--output-->
```text
          add_to_cart  checkout_started  ordered
source                                          
email            17.8              12.2      8.7
direct           16.5              10.3      6.9
organic          13.4               7.4      4.0
referral         12.6               7.1      3.8
paid             12.6               6.3      3.0
social           11.9               5.5      2.2
```

The gaps between sources exist **at every step**: from the addition to the cart (17.8% for email, 11.9% for social) through to the completed payment. The share of started checkouts that end in an order runs from **71% for email to 40% for social**. "Social" traffic is therefore less ready to buy **all along** the journey: the action is not to improve one particular step, it is to **target** this traffic better (or to judge it on something other than immediate conversion).


#### An objective and its key results (OKR)

The OKR method separates the **qualitative** ("what is the objective?") from the **measurable** ("how will we see that it has been met?"). Here is an example for the shop, with starting values taken from the data:

> **Objective of the quarter: "Deliver on time, with no nasty surprises".**
> - Key result 1: on-time deliveries from **73.5%** to **85%**.
> - Key result 2: damaged parcels from **1.8%** to **1.0%**.
> - Key result 3: "late delivery" returns down by a third.

An OKR is a **target** with a measured starting point: we will see in 6.3 how to set the "85%" without being arbitrary.

#### The North Star: one number that sums up the value

The idea of the North Star is to choose **one metric that improves only if the customer is really well served**. For the shop, one candidate: the share of shipped orders (website and social media) delivered **on time and with no return**. It combines logistics (lateness) and quality (returns), two dimensions that separate indicators look at in isolation.

```python
l = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"].copy()
l["returned"] = l["order_id"].map(x25.groupby("order_id")["returned"].max()).fillna(False).astype(bool)
ok = (l["late"] == 0) & ~l["returned"]
print("delivered on time:", round((1 - l["late"].mean()) * 100, 1), "% | no return:",
      round((~l["returned"]).mean() * 100, 1), "% | both:", round(ok.mean() * 100, 1), "%")
```
<!--output-->
```text
delivered on time: 73.5 % | no return: 81.9 % | both: 59.9 %
```

Two indicators at 73% and 82% combine into **60%**: only six orders out of ten are delivered on time **and** kept in full. This number, lower and more telling, is the one you can share with the whole team.


### 6.2.5 The limits of a framework

No framework chooses for you. Three reservations.

- **A framework is a checklist, not an analysis.** It makes sure you do not forget a dimension (referral, for example, which we do not measure); it does not tell you exactly what to measure, or which value is good.
- **A framework can hide the context.** AARRR was designed for digital products; a business with a physical channel (42% of revenue in 2025) does not fit into it without some adaptation.
- **Too many indicators kill the indicator.** Every framework tempts you to add boxes; the practical rule is to **keep only what triggers a decision** (section 6.1.1) and to stay under about ten indicators per dashboard.

> ✅ **Key takeaways.** Break the overall number down into a **tree**: products (conversion, order value) give percentage changes, sums (channels, categories) give contributions in dollars. The tree **locates** a change without explaining it. Frameworks help you cover every angle, never to decide; keep the **smallest number of indicators** that still trigger an action.

> 📒 **Practice.** Workbook, chapter 6: applications 6.3 and 6.4, exercises 6.6 to 6.8.


## 6.3 Targets, baselines, and thresholds

An indicator with nothing to compare it to says nothing: 73% of deliveries on time, is that good or bad? This section answers three practical questions: **what to compare with** (baselines), **what to aim for** (targets), and **when to start worrying** (thresholds). The last one is the hardest, because it forces you to separate **noise**, which always moves, from **signal**, which deserves action.

### 6.3.1 What a target is made of

A target is not a wish; it is a **value, a deadline, and a starting point**. Always spell out three ingredients.

1. **The baseline**: which measured value are we starting from? ("73.5% today", not "much better".)
2. **The ambition**: how much progress do we want, and why this value?
3. **The horizon**: how long will it take, and with what resources?

A reasonable target is **anchored in what has already happened**. Here is the history of the shop's revenue before tax.

```python
rev_bt = d["inc"].assign(year=d["inc"]["month"].str[:4]).groupby("year")["revenue_before_tax"].sum()
print(pd.DataFrame({"revenue before tax ($)": rev_bt.round(0).astype(int),
                    "growth (%)": (rev_bt.pct_change() * 100).round(1)}).to_string())
```
<!--output-->
```text
      revenue before tax ($)  growth (%)
year                                    
2023                  949111         NaN
2024                  991218         4.4
2025                 1103969        11.4
```

Growth was **4.4%** in 2024, then **11.4%** in 2025. An 8% growth target for 2026 lies between the two past years; aiming for 15% would exceed the best year observed, and you would have to say **which levers** would get you there (traffic, conversion, order value: the tree of 6.2.1). A target that is not tied to any lever is just a number.

> 💡 **Intuition.** A good target is **achievable but demanding**: you can say, branch by branch of the tree, where the gain will come from. It is also **open to revision**: you correct it when the assumption it rests on changes (a new carrier, a new channel).

#### Tying the target to the levers: an example

Here is how to justify the "85% of deliveries on time" in the objective of 6.2.4. The 2025 deliveries are split among three carriers, one of which is clearly worse than the others; and December is bad for all of them.

```python
deliv25 = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"]
deliv25 = deliv25.assign(ok=lambda t: 1 - t["late"], dec=lambda t: t["order_date"].str[5:7] == "12")
tab = deliv25.groupby("carrier").agg(share=("ok", "size"), on_time=("ok", "mean"))
tab["share"] = tab["share"] / tab["share"].sum()
tab["excl. December"] = deliv25[~deliv25["dec"]].groupby("carrier")["ok"].mean()
tab["December"] = deliv25[deliv25["dec"]].groupby("carrier")["ok"].mean()
print((tab * 100).round(1).to_string())
```
<!--output-->
```text
           share  on_time  excl. December  December
carrier                                            
Carrier A   44.8     84.7            88.7      61.7
Carrier B   35.5     73.6            78.5      44.1
Carrier C   19.7     47.8            54.0      15.0
```

Carrier C delivers **less than half** of its parcels on time (47.8%), against 84.7% for A, and December is bad for **everyone**: even the best carrier drops to 61.7% that month. So there are two levers, and we can put a number on each: replace C with A, and bring December back to the level of the rest of the year.

```python
ok_excl = deliv25[~deliv25["dec"]].groupby("carrier")["ok"].mean()
share = deliv25["carrier"].value_counts(normalize=True)
current = deliv25["ok"].mean()
a_and_c, b_only = share["Carrier A"] + share["Carrier C"], share["Carrier B"]     # A takes over C's parcels
both = ok_excl["Carrier A"] * a_and_c + ok_excl["Carrier B"] * b_only
tab2 = deliv25.groupby("carrier")["ok"].mean()
c_to_a = tab2["Carrier A"] * a_and_c + tab2["Carrier B"] * b_only
print("current:", round(current * 100, 1), "% | C replaced with A:", round(c_to_a * 100, 1),
      "% | and December like the rest of the year:", round(both * 100, 1), "%")
```
<!--output-->
```text
current: 73.5 % | C replaced with A: 80.7 % | and December like the rest of the year: 85.1 %
```

Replacing C alone takes on-time deliveries from 73.5% to 80.7%; adding a December as good as the rest of the year takes them to 85.1%. The **85%** objective is therefore **just within reach, provided you act on both levers**; with only one, it is not (a normal December, without changing carriers, would give about 78%). That is what "anchoring a target in the levers" means: you can tell, line by line, where the points will come from. (These simulations assume that the new parcels behave like the same carrier's existing ones; an assumption to check along the way.)


### 6.3.2 Choosing a baseline

A number can be compared with **four baselines**, which answer four different questions.

| Baseline | Question | Advantage | Limit |
|---|---|---|---|
| **The previous period** (last month) | Are we doing better than yesterday? | always available | mixes season and trend |
| **The same period last year** | Are we doing better, season for season? | neutralizes the season | last year was not necessarily a good model |
| **The budget** or the target | Are we doing what we planned? | ties the indicator to the strategy | worth what the budget is worth (6.3.3) |
| **The industry** (benchmark) | Are we doing as well as others? | shows the level of play | definitions often differ; what others did is not necessarily what you should do |

For the fourth, we have a file of **fictional industry figures** (median, first and third quartiles). Let us compare the shop's 2025 indicators with the middle half of the industry: "better" means beyond the favorable quartile, "worse" means beyond the other quartile, on the wrong side.

```python
pos = O.industry_position(d)
print(pos[["indicator", "shop", "quartile_1", "median", "quartile_3", "position"]].to_string(index=False))
```
<!--output-->
```text
                           indicator   shop  quartile_1  median  quartile_3          position
   Gross margin rate (before tax, %)  37.96        33.0    38.0        42.0   within the norm
              Return rate (lines, %)   6.29         3.5     5.5         8.5   within the norm
             Average order value ($) 102.33        70.0    92.0       118.0   within the norm
         Website conversion rate (%)   4.78         1.8     2.6         3.8            better
        Website share of revenue (%)  46.63        20.0    35.0        50.0   within the norm
       Inventory turnover (per year)   4.23         3.0     4.2         5.8   within the norm
                   Stockout rate (%)   7.36         2.0     4.0         7.0             worse
              On-time deliveries (%)  73.47        86.0    92.0        96.0             worse
       Customer acquisition cost ($)  98.58        11.0    18.0        27.0             worse
 Customers active over 12 months (%)  64.58        30.0    42.0        55.0            better
Staff costs / revenue before tax (%)  12.78        19.0    24.0        29.0 to be interpreted
```

![The shop against the industry: one dot per indicator, the blue band being the zone between the industry's first and third quartiles (fictional values). For stockouts, acquisition cost, and the return rate, lower is better. A triangle marks a value very far from the band, brought back to the edge of the chart.](figures/ch06-benchmark.png)


Four lessons.

- **Website conversion (4.78%) and the share of active customers (64.6%) are above the industry's third quartile**: strengths, but to be checked before you celebrate. A website's conversion depends on the definition of a session and on the traffic; highly qualified traffic (email, direct) inflates it.
- **On-time deliveries (73.5%), stockouts (7.4%), and the customer acquisition cost (\$98.6)** are on the **wrong side**: the first two confirm the owner's concern; the gap on the last one (\$98.6 against a median of \$18) is so large that you must first **check the definition** (new customers or registered customers, which marketing expenses are included) before you see a commercial problem in it.
- **Staff costs relative to revenue (12.8%)** are far below the median: we cannot tell whether that is good news (efficiency) or a sign of understaffing. The indicator has **no single good direction**: it is "to be interpreted", and its sheet must say so.
- The indicators "within the norm" are not necessarily good: **the industry norm can be mediocre**.

> ⚠️ **Pitfall.** A benchmark is almost always computed with **other definitions, another scope, and other companies** than yours. Before comparing, check that the indicator is defined the same way; if not, compare **trends** rather than levels. And remember that the values in this file are **made up**.

### 6.3.3 The budget: how much precision can you expect?

The budget is the most widely used baseline, and the most misunderstood: people treat it as the truth, when it is a **forecast**, with its own error. Let us measure that error for 2025: the file `budget_actual_2025.csv` gives budget and actuals by month, category, and channel.

```python
b = d["budget"]; bm = b.groupby("month")[["revenue_budget", "revenue_actual"]].sum()
em = (bm["revenue_actual"] / bm["revenue_budget"] - 1) * 100
ec = (b["revenue_actual"] / b["revenue_budget"] - 1) * 100
print("year: budget", round(b["revenue_budget"].sum()), "| actual", round(b["revenue_actual"].sum()),
      "| variance", round((b["revenue_actual"].sum() / b["revenue_budget"].sum() - 1) * 100, 1), "%")
print("months: from", round(em.min(), 1), "% to", round(em.max(), 1), "% | standard deviation",
      round(em.std(), 1), "points | months off by more than 5%:", int((em.abs() > 5).sum()), "of 12")
print("cells (month x category x channel): median absolute variance", round(ec.abs().median(), 1),
      "% | cells off by more than 5%:", round((ec.abs() > 5).mean() * 100), "%")
```
<!--output-->
```text
year: budget 1278700 | actual 1324764 | variance 3.6 %
months: from -7.9 % to 11.0 % | standard deviation 6.0 points | months off by more than 5%: 7 of 12
cells (month x category x channel): median absolute variance 15.1 % | cells off by more than 5%: 82 %
```

Over the year, actual revenue exceeds the budget by 3.6%. By month, the variance runs from −7.9% to +11.0%, with a standard deviation of six points: **seven months out of twelve** fall outside a ±5% range. In detail (month × category × channel), the median absolute variance reaches 15%, and 82% of the cells are off by more than 5%. The practical conclusion: **an alert threshold narrower than the budget's usual error raises alerts all the time**. If the budget is off by ±6 points from one month to the next, a red light at ±5% will come on about every other month (seven times out of twelve in 2025), and nobody will look at it anymore.

> ✅ **Key takeaways.** A budget has a **precision**, which you measure on past years. A threshold on the variance from budget must be **wider than that precision**; otherwise you produce alerts that are not alerts.

### 6.3.4 Noise or signal?

Even without a budget, an indicator **always moves**. A return rate of 6.3% will not be 6.3% every week, simply because **chance** decides, each week, which order lines will be returned. The central question of a dashboard is: **is this change larger than what chance alone can produce?**

An example worked by hand. Each week, about 530 lines are sold, and each has a 5.9% chance of being returned, **with nothing changing**. The number of returns follows a binomial distribution, with a standard deviation of $\sqrt{530\times0.059\times0.941}\approx5.4$ returns, that is, $5.4/530\approx1.0$ point of the rate. A week at 6.9% instead of 5.9% is therefore **nothing unusual**. Let us check by simulation: 100,000 weeks drawn with a **constant** true value.

```python
rng = np.random.default_rng(6)
n, p = 530, 0.059
gap = (rng.binomial(n, p, 100000) / n - p) * 100
print("weeks more than 0.5 points from the true value:", round((abs(gap) >= 0.5).mean() * 100), "%")
print("weeks more than 1 point away:", round((abs(gap) >= 1).mean() * 100), "% | more than 1.5 points:",
      round((abs(gap) >= 1.5).mean() * 100), "%")
```
<!--output-->
```text
weeks more than 0.5 points from the true value: 65 %
weeks more than 1 point away: 31 % | more than 1.5 points: 14 %
```

![Gap between a weekly rate and its true value when nothing changes: nearly one week in three is off by at least one point (in orange).](figures/ch06-noise.png)


**Nearly two weeks in three** are at least half a point away from the true value, **nearly one in three** at least one point, and one in seven more than a point and a half, **without any cause at all**. If the owner reacts to every one-point change, she will be reacting to noise one week in three.

The shop's data confirm it: over 52 weeks of 2025, the standard deviation of the weekly return rate is 0.97 points, against the 1.04 points expected from sampling chance alone (a ratio of 0.93). **All the variability of the weekly return rate is compatible with pure noise**: there is no "good" or "bad" week to comment on.


### 6.3.5 Thresholds based on variability: control charts

Control charts, invented to monitor production lines, answer the previous question. You plot the indicator over time, with its **center value** and **limits** at ±3 standard deviations of the expected noise. For a **proportion** (return rate, on-time deliveries, conversion), the standard deviation of one week's noise is $\sqrt{\bar p(1-\bar p)/n}$, where $n$ is the week's count: the limits are wider when $n$ is small.

The reading rule is very simple: a point **outside the limits** is a **signal** (there is probably a cause); a point inside them **can be explained by noise** (you do not react, though you have not proven that nothing changed). We add an **orange** zone between 2 and 3 standard deviations on the unfavorable side, and we get three colors based on measurement, not on intuition. Chance alone turns on the orange light about one week a year for each indicator: an isolated orange is something to watch, a red is something to investigate. Let us apply this to on-time deliveries, computing the center value and the limits **before November 24** (the "normal" history), then judging every week with at least 100 deliveries.

```python
deliv = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"].assign(ok=lambda t: 1 - t["late"])
wl = O.weekly(deliv, "order_date", "ok"); wl = wl[wl["size"] >= 100]
base = wl[wl.index < "2025-11-24"]
pbar = base["sum"].sum() / base["size"].sum()
z = (wl["mean"] - pbar) / np.sqrt(pbar * (1 - pbar) / wl["size"])
status = np.where(z > -2, "green", np.where(z > -3, "orange", "red"))
print("center value:", round(pbar * 100, 1), "% | weeks:", len(wl), "|",
      pd.Series(status).value_counts().to_dict())
print(pd.DataFrame({"week": wl.index.strftime("%m/%d"), "on time (%)": (wl["mean"] * 100).round(1),
                    "z": z.round(1).values}).tail(5).to_string(index=False))
```
<!--output-->
```text
center value: 78.2 % | weeks: 48 | {'green': 44, 'red': 4}
 week  on time (%)     z
11/24         77.8  -0.1
12/01         46.1 -12.7
12/08         50.2 -10.7
12/15         43.5 -13.6
12/22         44.7 -13.2
```

Of 48 weeks, **44 are green and 4 are red**, and the four reds are **the four weeks of December**: 46% of deliveries on time in the week of December 1, more than twelve standard deviations below normal. A control chart would have raised the alert **from the very first week of December** (in practice a week later, once the promised six-day delivery time has run out); the owner, who was looking at forty numbers, saw it three weeks later.

The same chart applied to the return rate shows **no point outside the limits**: nothing suggests that the return rate changed during the year, and that is precisely what you want to know so that you do **not** spend time on it.

![Control charts for 2025. Left, the return rate stays within the limits (no signal). Right, on-time deliveries leave the limits in December (red dots): the signal appears from the first week.](figures/ch06-control-charts.png)


**Seasonal indicators.** A control chart on raw revenue would be useless: December is not "abnormal", it is seasonal. Instead, you compare **with the same period last year** and you monitor **growth**. The twelve monthly growth rates of 2025 have a mean of 11.4% and a standard deviation of 6.5 points; the only month that declined, **May (−1.2%)**, is 1.9 standard deviations from the mean: short of the alert limit of two standard deviations, and so **a month to watch, not to comment on**.


Four precautions for using these charts.

- **Compute the limits on a "normal" history**, not on the period you are judging: had we included December, the center value would have dropped from 78.2% to 73.5%. December is so bad that it would still have left the limits, but a milder deterioration could have gone unnoticed, and three good ordinary weeks would have been flagged by mistake.
- **Take the season into account** for a seasonal indicator: you do not judge December's revenue against the year's average, but against the previous December (chapter 5).
- **Ask whether the observations are independent**, because the formula for the standard deviation assumes it. A stockout often lasts several days: the 140 product-days of a week carry less information than 140 separate draws, the real noise is stronger, and the chart raises too many alerts.
- **Do not confuse signal and cause**: the chart tells you *when* something changed, not *what*. Here, the cause is to be sought in year-end logistics (carriers, volumes), which chapter 11 takes up.

### 6.3.6 The one-page dashboard and the KPI dictionary

Now we put everything together. A successful dashboard fits on **one page**, contains only indicators tied to a decision, shows for each one its **value**, its **comparison** (previous year or industry), and its **trend**, and colors its status **by a written rule**. Here is the shop's for 2025: the eight indicators we kept, with their monthly trend; the color of the frame is the **position against the industry** (6.3.2).

![The shop's dashboard for 2025: eight indicators, each with its annual value, its comparison (2024 or the industry), and its monthly trend. The frame is green when the indicator is better than the industry, blue within the norm, red when worse, gray with no benchmark.](figures/ch06-dashboard.png)


Two things stand out at once: **on-time deliveries collapse at the end of the year** (and stockouts rise over the same period), while revenue and orders grow. This is exactly the kind of message that forty numbers were drowning out.

That leaves the **KPI dictionary**: one sheet per indicator (6.1.2), gathered into a table. The alert thresholds come from the control charts of 6.3.5, for a week of typical size: they are computed before November 24 for deliveries, and over the whole year for the other three. This is a simplification: conversion and stockouts rise at the end of the year, which shifts their center value (the workbook redoes the calculation, application 6.6).

```python
th = O.weekly_thresholds(d)
print(pd.DataFrame({k: {"center (%)": round(v["p"], 1), "orange (%)": round(v["orange"], 1),
                        "red (%)": round(v["red"], 1), "typical n": round(v["n"])} for k, v in th.items()}).T.to_string())
```
<!--output-->
```text
                     center (%)  orange (%)  red (%)  typical n
Return rate (lines)         6.3         8.3      9.3      568.0
On-time deliveries         78.2        71.1     67.5      134.0
Website conversion          4.8         3.9      3.5     2397.0
Stockouts                   7.2        11.6     13.8      139.0
```

| KPI | Formula | Scope and period | Owner | Frequency | Orange / red alert |
|---|---|---|---|---|---|
| **On-time deliveries** | orders delivered within the promised time ÷ orders delivered | Website and Social; week of the **order** | logistics manager | weekly | below 71% / below 67.5% |
| **Return rate** | lines returned ÷ lines sold | all channels; week of the **sale**, **matured** for three weeks | purchasing manager | weekly | above 8.3% / above 9.3% |
| **Website conversion** | orders ÷ sessions | website; week | website manager | weekly | below 3.9% / below 3.5% |
| **Stockouts** | product-days out of stock ÷ product-days | 20 main products; week | purchasing manager | weekly | above 11.6% / above 13.8% |
| **Average order value** | revenue with tax ÷ distinct orders | all channels; month | shop owner | monthly | more than 4% below the same month last year |
| **Gross margin rate** | (revenue before tax − purchase cost) ÷ revenue before tax | all channels; month | shop owner | monthly | more than 1 point below the same month last year |


For the two monthly indicators, we compare with the **same month last year**, so as not to sound the alarm at every sales period. In 2025, the monthly growth of the average order value has a mean of 3.6% and a standard deviation of 3.9 points: −4% is two standard deviations away. The yearly change in the margin rate varies by only 0.4 points (standard deviation) from one month to the next: a 1-point drop would therefore be clearly out of the ordinary.

This dictionary is the dashboard's **memory**: the day a number moves, nobody has to wonder what it measures, who looks after it, and when to sound the alarm.

### 6.3.7 The review rhythm: who reads what, and when

A dashboard is worth only as much as the **ritual** that goes with it. Three rhythms complement one another.

- **Every week**, 15 minutes: the **steering** indicators (deliveries, returns, stockouts, conversion), read with their colors. A single question: **has anything left its zone?** If so, a person is put in charge and a date is set.
- **Every month**, one hour: the **outcome** indicators (revenue, margin, average order value) against last year and the budget; you split the change along the tree (6.2) and decide whether or not to investigate a cause (chapter 7).
- **Every quarter or every year**: the **targets** and the **thresholds** themselves. You remove the indicators that triggered no decision, correct the thresholds that have become too wide or too narrow, and rewrite the sheets if a definition has changed.

One piece of advice on method: **write down every decision made** while reading the dashboard. An indicator that has not triggered a single decision in a year does not deserve its place; an indicator that has triggered ten should be monitored more closely.

> ✅ **Key takeaways.** A target has a **baseline, an ambition, a horizon**; a baseline answers a specific question (yesterday, last year, the budget, the industry) and has its limits. An alert threshold must be **wider than the noise**: you set it with a **control chart** on a normal history. The one-page dashboard shows value, comparison, trend, and status, and it rests on a **dictionary**.

> 📒 **Practice.** Workbook, chapter 6: applications 6.5 and 6.6, exercises 6.9 to 6.12.


## Chapter 6 summary

You now know how to:

- **choose an indicator** by the decision it informs (a number, a person who can act, a possible action), and tell **outcome** from **steering**, **rate** from **volume**;
- **write a KPI sheet** (formula, scope, period, source, owner, frequency, favorable direction, limits) and **compute** all of a company's indicators with **a single function**;
- **spot the calculation traps**: the average of averages (2.8% for the overall rate against 6% for the simple average in the example worked by hand), one word and three formulas (6.3%, 13.6%, or 6.4% of "returns"), periods that do not line up (101 returns of 2025 sales dated 2026), the running total that masks the trend;
- **recognize Goodhart's law** and counter it with a **counter-metric**: the number of orders is 8% higher on promotion days while the margin is 21% lower, a \$40 minimum order raises the average order value by 22% and costs up to 5% of revenue, low-quality traffic lowers conversion by 7% while adding 7% to orders;
- **break a number down into a tree**: multiplicative (website revenue = 127,022 sessions × 4.785% × \$101.63 = \$617,715, to the dollar) and additive (channels, categories), and split a change between volume and order value (\$90,463 against \$44,840) to **locate** it without explaining it;
- **place** the frameworks (balanced scorecard, AARRR, OKR, North Star) and see their limits;
- **set a target** (baseline, ambition, horizon), **choose a baseline** (yesterday, last year, budget, industry) and know its limits, and **measure the precision of a budget** (monthly standard deviation of six points);
- **tell noise from signal** by simulation and with **control charts**: nearly one week in three is at least a point away from a rate that does not change, and yet the four weeks of December leave the limits for on-time deliveries, from the very first one;
- **put together a one-page dashboard** and its **KPI dictionary**.

The following table sums up what we measured on the shop in 2025.

| Question | Result |
|---|---|
| Growth 2024-2025: revenue, orders, average order value | +11.4%; +7.6%; +3.5% |
| Where does the growth come from? | Website channel: 85% of the change; volume: \$90,463 of \$135,303 |
| Indicators on the wrong side of the industry | on-time deliveries (73.5%), stockouts (7.4%), acquisition cost (\$98.6, definition to be checked) |
| Proposed "North Star" metric | orders delivered on time and with no return: 59.9% |
| Precision of the budget | monthly variance from −7.9% to +11.0%, 7 months out of 12 off by more than 5% |
| Alert threshold for on-time deliveries | orange below 71%, red below 67.5%; December: red four weeks in a row |

The thread of the chapter fits in one sentence: **an indicator is useful only if it is defined, compared with something, and read with the variability of chance in mind**. Three habits to remember:

> 🧭 **In practice: three habits.**
> 1. **One sheet per KPI and a single function to compute it.** It is the best insurance against arguments over numbers and against "spectacular" changes that come from a shifting definition.
> 2. **A counter-metric next to each goal.** When the targeted number rises and its counter-metric falls, people are optimizing the number and no longer the reality.
> 3. **Thresholds that are measured, never set by eye.** A red light that comes on one week in three by chance is worse than no light at all.

> ⚠️ **An honest reminder.** The data are **simulated**, the industry figures are **made up**, and the comparison of promotion days is **descriptive**: it does not measure the causal effect of a promotion (chapter 2). The thresholds are computed on a single year of data and should be revised with more history.

Chapter 7, which is supplementary, extends the breakdown of 6.2: it splits a **variance from budget** among its sources (price, volume, mix) and teaches you to go from "where" to "why".

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.6 (sheet and calculation of a KPI, definition traps, margin tree, funnel, baselines and budget, control charts and weekly status) and exercises 6.1 to 6.12.
