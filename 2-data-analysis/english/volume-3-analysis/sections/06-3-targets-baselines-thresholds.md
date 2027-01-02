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

```python hide
assert [round(v * 100, 1) for v in (current, c_to_a, both)] == [73.5, 80.7, 85.1] and round((ok_excl * share).sum() * 100) == 78
assert (tab["on_time"] * 100).round(1).tolist() == [84.7, 73.6, 47.8] and round(tab.loc["Carrier A", "December"] * 100, 1) == 61.7
```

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

```python hide
O.fig_benchmark(d)
assert pos["position"].tolist() == ["within the norm", "within the norm", "within the norm", "better", "within the norm", "within the norm", "worse", "worse", "worse", "better", "to be interpreted"]
assert pos.set_index("indicator").loc["On-time deliveries (%)", "shop"] == 73.47
```
<!--output-->
```text
figure: ch06-benchmark.png
```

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

```python hide
O.fig_noise()
assert round((abs(gap) >= 0.5).mean() * 100) == 65 and round((abs(gap) >= 1).mean() * 100) == 31 and round((abs(gap) >= 1.5).mean() * 100) == 14
```
<!--output-->
```text
figure: ch06-noise.png
```

**Nearly two weeks in three** are at least half a point away from the true value, **nearly one in three** at least one point, and one in seven more than a point and a half, **without any cause at all**. If the owner reacts to every one-point change, she will be reacting to noise one week in three.

The shop's data confirm it: over 52 weeks of 2025, the standard deviation of the weekly return rate is 0.97 points, against the 1.04 points expected from sampling chance alone (a ratio of 0.93). **All the variability of the weekly return rate is compatible with pure noise**: there is no "good" or "bad" week to comment on.

```python hide
x25 = d["x"][d["x"]["year"] == 2025]
w = O.weekly(x25, "order_date", "returned"); w = w[w["size"] >= 300]
pb = w["sum"].sum() / w["size"].sum(); theo = float(np.sqrt(pb * (1 - pb) / w["size"]).mean() * 100)
assert len(w) == 52 and round(w["mean"].std() * 100, 2) == 0.97 and round(theo, 2) == 1.04 and round(w["mean"].std() * 100 / theo, 2) == 0.93
assert round(float(np.sqrt(530 * 0.059 * 0.941)), 1) == 5.4 and round(5.4 / 530 * 100, 1) == 1.0
```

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

```python hide
O.fig_pcharts(d)
assert len(wl) == 48 and round(pbar * 100, 1) == 78.2 and pd.Series(status).value_counts().to_dict() == {"green": 44, "red": 4}
assert [round(v, 1) for v in z.tail(4)] == [-12.7, -10.7, -13.6, -13.2] and round(wl["mean"].iloc[-4] * 100, 1) == 46.1
zr = (w["mean"] - pb) / np.sqrt(pb * (1 - pb) / w["size"]); assert zr.abs().max() < 2
pt = wl["sum"].sum() / wl["size"].sum(); zt = (wl["mean"] - pt) / np.sqrt(pt * (1 - pt) / wl["size"])
assert round(pt * 100, 1) == 73.5 and int((zt > 3).sum()) == 3 and int((zt < -3).sum()) == 4
```
<!--output-->
```text
figure: ch06-control-charts.png
```

**Seasonal indicators.** A control chart on raw revenue would be useless: December is not "abnormal", it is seasonal. Instead, you compare **with the same period last year** and you monitor **growth**. The twelve monthly growth rates of 2025 have a mean of 11.4% and a standard deviation of 6.5 points; the only month that declined, **May (−1.2%)**, is 1.9 standard deviations from the mean: short of the alert limit of two standard deviations, and so **a month to watch, not to comment on**.

```python hide
a_ = d["x"].groupby("month")["amount"].sum(); yy = pd.DataFrame({"m": a_.index.str[5:7], "yr": a_.index.str[:4], "v": a_.values}).pivot(index="m", columns="yr", values="v")
gr_ = (yy["2025"] / yy["2024"] - 1) * 100
assert (round(gr_.mean(), 1), round(gr_.std(), 1), round(gr_["05"], 1)) == (11.4, 6.5, -1.2) and round((gr_["05"] - gr_.mean()) / gr_.std(), 1) == -1.9
```

Four precautions for using these charts.

- **Compute the limits on a "normal" history**, not on the period you are judging: had we included December, the center value would have dropped from 78.2% to 73.5%. December is so bad that it would still have left the limits, but a milder deterioration could have gone unnoticed, and three good ordinary weeks would have been flagged by mistake.
- **Take the season into account** for a seasonal indicator: you do not judge December's revenue against the year's average, but against the previous December (chapter 5).
- **Ask whether the observations are independent**, because the formula for the standard deviation assumes it. A stockout often lasts several days: the 140 product-days of a week carry less information than 140 separate draws, the real noise is stronger, and the chart raises too many alerts.
- **Do not confuse signal and cause**: the chart tells you *when* something changed, not *what*. Here, the cause is to be sought in year-end logistics (carriers, volumes), which chapter 11 takes up.

### 6.3.6 The one-page dashboard and the KPI dictionary

Now we put everything together. A successful dashboard fits on **one page**, contains only indicators tied to a decision, shows for each one its **value**, its **comparison** (previous year or industry), and its **trend**, and colors its status **by a written rule**. Here is the shop's for 2025: the eight indicators we kept, with their monthly trend; the color of the frame is the **position against the industry** (6.3.2).

![The shop's dashboard for 2025: eight indicators, each with its annual value, its comparison (2024 or the industry), and its monthly trend. The frame is green when the indicator is better than the industry, blue within the norm, red when worse, gray with no benchmark.](figures/ch06-dashboard.png)

```python hide
O.fig_dashboard(d)
```
<!--output-->
```text
figure: ch06-dashboard.png
```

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

```python hide
assert [round(th[k]["orange"], 1) for k in th] == [8.3, 71.1, 3.9, 11.6] and [round(th[k]["red"], 1) for k in th] == [9.3, 67.5, 3.5, 13.8]
assert [round(th[k]["p"], 1) for k in th] == [6.3, 78.2, 4.8, 7.2]
mm = d["x"].groupby("month").agg(revenue=("amount", "sum"), n=("order_id", "nunique"), mg=("margin_bt", "sum")); mm["ov"] = mm["revenue"] / mm["n"]; mm["mr"] = mm["mg"] / (mm["revenue"] / 1.2) * 100
a24, a25 = mm.loc["2024-01":"2024-12"].reset_index(), mm.loc["2025-01":"2025-12"].reset_index()
go, dm = (a25["ov"] / a24["ov"] - 1) * 100, a25["mr"] - a24["mr"]
assert (round(go.mean(), 1), round(go.std(), 1), round(go.mean() - 2 * go.std())) == (3.6, 3.9, -4) and round(dm.std(), 1) == 0.4 and int((a25["mr"].diff() < -2).sum()) == 1
```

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
