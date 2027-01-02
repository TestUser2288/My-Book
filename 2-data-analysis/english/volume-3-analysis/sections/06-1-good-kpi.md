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

```python hide
x25 = d["x"][d["x"]["year"] == 2025]
rc = x25.groupby("channel")["returned"].agg(["mean", "size"])
assert round((10 + 2) / 2, 1) == 6.0 and round((100 * 0.10 + 900 * 0.02) / 1000 * 100, 1) == 2.8
assert round(rc["mean"].mean() * 100, 2) == 6.36 and round(x25["returned"].mean() * 100, 2) == 6.29
assert [round(v * 100, 1) for v in rc["mean"]] == [3.3, 6.9, 8.8]
x24_ = d["x"][d["x"]["year"] == 2024]     # effect of the channel weights on the return rate: 2024 rates, 2025 weights
assert round(((x24_.groupby("channel")["returned"].mean() * x25["channel"].value_counts(normalize=True)).sum() - x24_["returned"].mean()) * 100, 1) == 0.3
```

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

```python hide
dec = d["x"][d["x"]["month"] == "2025-12"]
r = d["ret"].merge(d["x"][["line_id", "order_date"]], on="line_id")
assert round(dec["returned"].mean() * 100, 2) == 6.76
assert len(d["ret"][(d["ret"]["return_date"] >= "2025-12-01") & (d["ret"]["return_date"] <= "2025-12-31")]) == 275 and len(dec) == 4259
assert round(275 / 4259 * 100, 2) == 6.46
assert int(((r["return_date"] >= "2026-01-01") & (r["order_date"] >= "2025-01-01")).sum()) == 101
```

#### Small counts

A rate computed on few observations is **unstable**: a single row moves the number. By hand, for an on-time delivery rate of 78%, the uncertainty of one week (the standard deviation due to chance alone) is $\sqrt{0.78\times0.22/n}$: about 5.9 points for 50 orders, 3.6 points for 134, and 1.9 points for 500. A dashboard by **pickup point** or by **product** (a few dozen orders a week) therefore makes rates swing in ways that mean nothing. The remedy is to **group** (by month, by product family) or to display the **count** next to the rate; we will make this a rule when we get to thresholds (6.3.5).

```python hide
for n_, exp in [(50, 5.9), (134, 3.6), (500, 1.9)]:
    assert round(float(np.sqrt(0.78 * 0.22 / n_)) * 100, 1) == exp
```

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

```python hide
O.fig_goodhart(d)
ind = O.goodhart_indices(d)
assert [round(v) for v in ind["promo"]] == [108, 79] and [round(v) for v in ind["minimum"]] == [122, 95] and [round(v) for v in ind["traffic"]] == [107, 93]
assert round(g.loc[1, "n"] / g.loc[0, "n"] - 1, 3) == 0.079 or round(g.loc[1, "n"] / g.loc[0, "n"] - 1, 2) == 0.08
assert round(1 - g.loc[1, "margin"] / g.loc[0, "margin"], 2) == 0.21
```
<!--output-->
```text
figure: ch06-goodhart.png
```

What can you do about it? Three habits help.

1. **Pair each KPI with a counter-metric.** Orders with margin, average order value with revenue, conversion with the number of orders. The side effect shows as soon as the two diverge.
2. **Target an outcome, not a means.** "Increase total margin" rather than "the number of orders".
3. **Look at the distribution, not just the average.** An average order value that rises because the small orders disappear shows up in the histogram.

> ✅ **Key takeaways.** A good KPI is **defined in writing**, **comparable**, **actionable**, and **paired with a counter-metric**. The calculation traps (average of averages, denominator, period) make a number lie; the traps of use (Goodhart) make it lie **once it is targeted**. Section 6.2 teaches you to break a number down so that you know what to look at when it moves.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 and 6.2, exercises 6.1 to 6.5.
