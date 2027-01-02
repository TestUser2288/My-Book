# Chapter 1: Exploratory Data Analysis

> "Before you look for why, look at what it looks like."

The owner puts her head around your office door, a cup of coffee in her hand:

"Before you tell me *why* sales move, tell me what they **look like**. I don't even know what a normal day is around here."

You were about to launch a model, a test, a regression. She is right to stop you: you do not choose a method of analysis before you have **looked** at the data. The previous volumes taught you to read data (Volume I), then to make them reliable (Volume II). This chapter opens Volume III with the step that every experienced analyst takes first, and never skips: **exploratory data analysis**, or *EDA*.

The purpose of exploration is not to **prove** anything. It serves four purposes, and only those:

1. **Understand the shape** of each variable (where the center is, how far the tail goes, how many categories there are), to know which summaries make sense;
2. **Spot the relationships** between variables, to form precise questions that the following chapters will test;
3. **Discover the surprises**: patterns you expected (the season, the weekend) and anomalies you did not (an outage, an entry error);
4. **Decide** what comes next: which method, on which data, with which precautions.

You recognize a successful exploration by a simple deliverable: one page on which you can write, for each important variable, **one sentence** that describes it and **one action** that follows from it.

## The path through this chapter

The **core path** has three sections, which go from the simplest question to the subtlest:

- **1.1 Univariate analysis**: *what does each variable look like on its own?* Histograms and their bins, the box plot, quantiles, the log scale; sorted bars for categories; the series over time. Three reading pitfalls.
- **1.2 Bivariate and multivariate analysis**: *how do two variables, then three, vary together?* Scatter plots and smoothing, group comparisons, cross-tabulations, the correlation matrix, and a phenomenon that frightens every analyst: **Simpson's paradox**, which we will meet in the shop's real data.
- **1.3 Spotting patterns and anomalies**: *what is regular, and what stands out?* Day of the week, season, change of level; then a simple and robust method to detect **incidents** in sales, evaluated against the built-in truth. An anomaly is not an error, and an error is not an event: the difference decides what you do about it.

An optional section (➕) completes the chapter: **1.4 A reusable EDA checklist**, with a function that automatically produces a first exploration report on any table.

> 🧭 **How to read this chapter.** Each section starts from a **question** of the owner's, looks at the shop's **data**, and ends with **what can be said** (and what cannot). The code is short: what matters is knowing **what to look at**, not knowing how to write the chart. The figures are produced by hidden code, which lives in `build/tools_ch01.py`. This chapter assumes Volume I (descriptive statistics: median, quartiles, standard deviation, section 1.1; correlation, section 1.4) and Volume II (clean data).

## The data of the chapter

> 📦 **The data.** The whole volume relies on the shop's **simulated** data (the generator is in `build/analysis_data_a3.py`):
>
> - `orders.csv` and `order_lines.csv`: 36,395 orders and 83,905 lines between January 2023 and December 2025;
> - `customers.csv`, `products.csv` (120 products, 6 categories), and `returns.csv`;
> - `daily_activity.csv`: one row per day (orders, revenue, temperature, rain, promotion, advertising spend);
> - `deliveries.csv`: the delivered orders (Website and Social), with the carrier and the dates;
> - `daily_incidents.csv`: the same days of activity, but with **injected incidents**, whose exact list is in `truth_incidents.csv`. We will open that last file only at the end of section 1.3, the way you open an answer key.
>
> Since the data are made up, we know the **truth** that generated them; we will reveal it when it is instructive.

We start by loading the tables. An order is made of one or more **lines**; its **order value** is the sum of its lines.

```python
import sys, warnings
sys.path.insert(0, "build")
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import tools_ch01 as O

data = O.load()
orders, lines, products = (data[k] for k in ["orders", "lines", "products"])
returns, days, customers = (data[k] for k in ["returns", "days", "customers"])
deliveries, days_inc, truth = (data[k] for k in ["deliveries", "days_inc", "truth"])
print(len(orders), "orders,", len(lines), "lines,", len(products), "products,",
      len(customers), "customers,", len(days), "days")
cols = ["order_id", "order_date", "channel", "delivery_mode", "promo_code", "order_value"]
print(orders[cols].head(3).to_string(index=False))
```
<!--output-->
```text
36395 orders, 83905 lines, 120 products, 6000 customers, 1096 days
 order_id order_date channel delivery_mode promo_code  order_value
        1 2023-01-01 Website Home delivery                    83.8
        2 2023-01-01    Shop  Store pickup                    80.7
        3 2023-01-01    Shop  Store pickup                    60.8
```

Before computing anything, we ask the question that every good analyst asks in front of a table: **what does a row represent, and what are the columns?** Here, a row of `orders` is an order, a row of `days` is a day, a row of `deliveries` is a delivery. As the chapter goes on, we will see that choosing the right table is already choosing the right question.


## 1.1 Univariate analysis

> **The owner's question.** "The average order value is \$100. But do *all* my orders look like that?"

**Univariate** analysis looks at **one variable at a time**. It is the first step of any exploration, and the one most often rushed: people jump to the relationships between variables before they have understood each of them. Yet a misunderstood variable distorts everything else. A mean computed on a very skewed distribution, a rare category treated like the others, a series whose season nobody looked at: you pay for these mistakes later, in the models.

The method is always the same and takes three moves: **summarize** with a few numbers, **draw** the distribution, **write one sentence** that says what you saw. The type of the variable decides the summary and the chart.

| Type of variable | Example in the shop | Summaries | Charts |
|---|---|---|---|
| Quantitative, continuous | value of an order (\$) | median, quartiles, mean, standard deviation, skewness | histogram, box plot |
| Quantitative, discrete | delivery time (days) | frequency of each value, median, percentiles | bar chart, one bar per value |
| Categorical | channel, promo code, reason for return | frequencies, share of the main category | sorted bars |
| Temporal | revenue by month | level, trend, season | line chart |

### 1.1.1 A quantitative variable: order value

Let us start with the value of the 36,395 orders. Volume I introduced the summaries (center, spread, shape); here we gather them in a single glance.

```python
x = orders["order_value"]
q = x.quantile([0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99])
print("quantiles ($):", q.round(1).to_dict())
print("mean", round(x.mean(), 1), "| standard deviation", round(x.std(), 1),
      "| skewness", round(x.skew(), 2), "| minimum", x.min(), "| maximum", x.max())
print("share of orders below the mean:", round((x < x.mean()).mean() * 100, 1), "%")
within = ((x - x.mean()).abs() < x.std()).mean()
print("share of orders within one standard deviation of the mean:", round(within * 100, 1), "%")
```
<!--output-->
```text
quantiles ($): {0.01: 4.0, 0.05: 13.9, 0.25: 42.9, 0.5: 79.8, 0.75: 135.4, 0.95: 254.5, 0.99: 383.7}
mean 100.4 | standard deviation 80.7 | skewness 1.85 | minimum 2.32 | maximum 987.9
share of orders below the mean: 60.8 %
share of orders within one standard deviation of the mean: 78.2 %
```

The median (\$79.8) is clearly below the mean (\$100.4): **six orders out of ten are worth less than the mean**. The 99th percentile is \$383.7, nearly four times the mean, and the maximum is \$987.9. The skewness of 1.85 confirms what these numbers suggested: a distribution stretched **to the right**, with many small orders and a few large ones. Let us draw it.


![The value of 36,395 orders: histogram on an ordinary scale (with mean and median), histogram on a log scale, box plot.](figures/ch01-order-value.png)

Three readings of the same order values, each of which answers a different question:

- **The ordinary histogram** (left) shows the shape: a peak around \$30 to \$60, then a long tail. The mean (solid line) is pulled to the right by the tail; the median (dashed line) stays closer to the peak.
- **The log scale** (middle) stretches the small amounts and compresses the large ones. From one tick to the next, the amount is multiplied (by 2 or 2.5) instead of growing by a fixed quantity. The shape becomes almost a bell: a sign that order values behave by **multiples** more than by **additions**. It also shows what the ordinary scale was hiding: a small block of orders worth a few dollars, on the left (orders for a single small item).
- **The box plot** (right) sums up the distribution in five numbers: the box goes from the first to the third quartile (\$42.9 to \$135.4), the orange line is the median, and the whiskers extend to the most distant values that are not considered extreme (the orders beyond them, numerous here, are not drawn, to keep the figure readable). It does not show the shape, but it makes it easy to **compare** several groups side by side, which we will do in 1.2.

```python
lx = np.log(x)
print("skewness of order value:", round(x.skew(), 2), "| skewness of its logarithm:", round(lx.skew(), 2))
print("ratio of the 99th percentile to the median:", round(x.quantile(0.99) / x.median(), 1))
```
<!--output-->
```text
skewness of order value: 1.85 | skewness of its logarithm: -0.71
ratio of the 99th percentile to the median: 4.8
```

> 💡 **When should you switch to logarithms?** When the variable is positive, strongly right-skewed, and when **relative differences** ("twice as much") make more sense than absolute ones ("\$50 more"). That is the case for amounts, durations, and sizes. The logarithm does not change the data, only the scale on which you read them. Here, it takes the skewness from 1.85 to −0.71: the long right tail is gone, replaced by a milder tail on the left (the small orders). The models of chapter 3 will make use of it.

> ⚠️ **Pitfall: the standard deviation of a skewed variable.** The standard deviation of order value (\$80.7) is 80% of its mean (\$100.4). For a bell curve, 68% of the values would lie within one standard deviation of the mean, that is, between \$20 and \$181. Here, 78.2% of the orders do: the rule does not hold, since the distribution is not bell-shaped. To describe the spread of a skewed variable, **prefer quartiles and percentiles**, which assume no shape at all.

### 1.1.2 Choosing the bins of a histogram

A histogram depends on a choice that many analysts make without thinking: the **number of bins**. Too few, and you flatten the shape; too many, and you draw noise.

```python
for rule in ["sturges", "fd"]:
    print(f"rule {rule}: {len(np.histogram_bin_edges(x, bins=rule)) - 1} bins")
```
<!--output-->
```text
rule sturges: 17 bins
rule fd: 177 bins
```

**Sturges'** rule (which depends only on the number of observations) suggests 17 bins. The **Freedman-Diaconis** rule (`fd`, which also takes the spread into account) suggests 177: it considers that, with 36,395 observations, you can afford a very fine drawing. Here are three choices side by side.


![The same order values with 5, 17, and 177 bins.](figures/ch01-bins.png)

With **5 bins**, the histogram is readable but misleading: the first bin (0 to \$200) holds almost everything, and the peak is gone. With **177 bins**, you see the peak and the tail, but also irregularities that teach you nothing about the shape: sampling noise, and a few catalog prices that come up often. The **17 bins** are a good compromise for a presentation, at the cost of one detail: the first bin becomes the tallest, and you can no longer see that very small orders are rarer. For an exploration, **try two or three values** and keep the drawing that shows the shape without the saw teeth. The rule is not sacred: it is there to keep you from starting with a bad choice.

> 🧭 **In practice.** When you use a small number of bins, choose **readable edges** (0, 50, 100, 150… rather than 0, 47.3, 94.6…). What is hard to read is not remembered.

### 1.1.3 A discrete variable: delivery time

Delivery time, counted from the order to the delivery, is measured in whole days: it is a **discrete** variable. We show it with a bar chart (one bar per value), not with a binned histogram.

```python
d = deliveries["delivery_days"]
print("delivered orders:", len(d), "| median", d.median(), "days | mean", round(d.mean(), 2),
      "| 90th percentile:", d.quantile(0.9), "days | maximum", d.max())
print("share delivered in 8 days or less:", round((d <= 8).mean() * 100, 1),
      "% | in 10 days or more:", round((d >= 10).mean() * 100, 2), "%")
```
<!--output-->
```text
delivered orders: 19420 | median 6.0 days | mean 5.71 | 90th percentile: 8.0 days | maximum 14
share delivered in 8 days or less: 96.2 % | in 10 days or more: 1.07 %
```


![Delivery times: a bar chart, with the median and the 90th percentile.](figures/ch01-delivery-times.png)

The median is 6 days and the 90th percentile 8 days. This gives the owner a useful sentence: "**more than 9 orders out of 10 (96.2%) are delivered in 8 days or less**." It says more than "the average delivery time is 5.71 days", because a customer does not experience an average: they experience **their own** wait. High percentiles (90, 95, 99) are the right summaries of a **service level**. Notice the tail on the right, too: a few orders take 10 days or more. In chapter 11, we will find out where they come from.

### 1.1.4 A categorical variable: frequencies and sorted bars

For a categorical variable, the summary is a **frequency table**: how many rows per category, as a count and as a percentage. The chart is **one horizontal bar per category**, **sorted by frequency**. A pie chart is almost always a bad idea: the eye is poor at comparing angles, and good at comparing aligned lengths.

```python
def shares(s):
    return s.value_counts(normalize=True).mul(100).round(1).to_dict()
print(shares(orders["promo_code"].replace("", "none")))
print(shares(returns["reason"]))
print(shares(orders["channel"]))
```
<!--output-->
```text
{'none': 84.2, 'SALE': 8.3, 'LOYALTY': 6.7, 'HELLO': 0.9}
{'Wrong item': 31.4, 'Changed mind': 30.3, 'Defect': 18.2, 'Late delivery': 12.1, 'Another reason': 8.0}
{'Shop': 46.6, 'Website': 42.5, 'Social': 10.9}
```


![Frequencies of three categorical variables: promo code of orders, reason for returns, category of lines sold.](figures/ch01-bars.png)

Three sentences can be read off right away. **Promo codes**: 84.2% of orders use no code; among the codes, `SALE` (8.3%) dominates. **Reasons for returns**: "wrong item" and "changed mind" together make up 61.7% of returns, while "defect" accounts for only 18.2%: going by the stated reason, most returns are not a product quality problem. **Categories**: the six categories range from 12.3% to 19.8% of the lines sold, with no crushing leader.

Two precautions concern **rare categories**. The code `HELLO` appears in only 0.9% of orders. A category that rare is **fragile**: any statistic computed on it (an average order value, a return rate) will rest on few rows. You can group it with others under "Other", provided you say so, or keep it and read its numbers with caution. And when a variable has **many categories**, draw only the most frequent ones and group the rest.

> ⚠️ **Pitfall: several categories that are really one.** A clean categorical variable does not contain `City A`, `CITY A`, and `Cty A`: that is the work of Volume II. But exploration is also the moment when you **notice**. If your frequency table shows 119 spellings for 20 cities, do not move on: clean.

### 1.1.5 A time variable: the monthly series

A variable measured over time is shown as a **line**, with time on the horizontal axis. Let us look at the monthly revenue of three years. (The shop's prices include sales tax, so this revenue is "with tax".)

```python
monthly = orders.groupby(orders["order_date"].dt.to_period("M"))["order_value"].sum()
yearly = orders.groupby(orders["order_date"].dt.year)["order_value"].sum()
print("annual revenue with tax ($ thousand):", (yearly / 1000).round(0).to_dict())
print("change from one year to the next (%):", (yearly.pct_change() * 100).round(1).dropna().to_dict())
print("lowest month:", monthly.idxmin(), round(monthly.min() / 1000, 1),
      "| highest month:", monthly.idxmax(), round(monthly.max() / 1000, 1), "($ thousand)")
ratio = {y: round(float(monthly[f"{y}-08"] / monthly[f"{y}-07"]), 2) for y in (2023, 2024, 2025)}
print("August / July:", ratio)
```
<!--output-->
```text
annual revenue with tax ($ thousand): {2023: 1139.0, 2024: 1189.0, 2025: 1325.0}
change from one year to the next (%): {2024: 4.4, 2025: 11.4}
lowest month: 2023-02 62.7 | highest month: 2025-12 183.8 ($ thousand)
August / July: {2023: 0.88, 2024: 0.87, 2025: 0.81}
```


![Monthly revenue with tax, January 2023 to December 2025.](figures/ch01-monthly-series.png)

The line tells three things that neither the mean nor the median would:

1. **A season**: every year, a low in January and February, a climb in spring, a peak in November and December. The lowest month is February 2023 (\$62.7 thousand), the highest December 2025 (\$183.8 thousand).
2. **A trend**: annual revenue goes from \$1,139 thousand (2023) to \$1,189 thousand (2024), then \$1,325 thousand (2025), that is, +4.4% then +11.4%. From one year to the next the season repeats, but the level rises.
3. **A summer dip**: August is lower than July every year (0.88, 0.87, then 0.81 of its level). This kind of detail is better measured with a decomposition tool (chapter 5) than by eye.

> 🧭 **A series is not a distribution.** A histogram of monthly revenue over three years would mix February with December, the season with the trend: it would say nothing. For a time variable, you look at **the order**. The test is simple: if shuffling the rows does not change the drawing, it is a distribution; if it does, it is a series.

### 1.1.6 Summing up in one sentence, and three reading pitfalls

Every univariate exploration should end with a sentence. It forces you to decide what you have really learned. Here is what we can write about our five variables.

| Variable | The sentence |
|------------|------------------------------------------------|
| Order value | "The typical order is worth \$80 (median); six orders out of ten are below the mean of \$100; one order in twenty exceeds about \$255." |
| Delivery time | "More than nine orders out of ten are delivered in 8 days or less." |
| Promo code | "More than eight orders out of ten use no code; `SALE` is the dominant code." |
| Reason for return | "Six returns out of ten come from a wrong item or a change of mind, not from a defect." |
| Revenue | "Seasonal (low in February, peak in December) and growing: +4.4% then +11.4%." |

Three pitfalls await the reader of these charts.

**The pitfall of the mean.** We have seen it: on a skewed distribution, the mean is not the "typical" order. Report both, or the median.

**The pitfall of the truncated axis.** A bar chart whose vertical axis does not start at zero exaggerates differences: the height of the bars is no longer proportional to the values.

```python
by_year = orders.groupby(orders["order_date"].dt.year)["order_value"].mean()
print("average order value by year:", by_year.round(1).to_dict(),
      "| rise from 2024 to 2025:", round((by_year[2025] / by_year[2024] - 1) * 100, 1), "%")
```
<!--output-->
```text
average order value by year: {2023: 99.7, 2024: 98.9, 2025: 102.3} | rise from 2024 to 2025: 3.5 %
```


![The same average order value by year, with an axis cut at \$97, then an axis from zero.](figures/ch01-truncated-axis.png)

On the left, the 2025 bar looks **almost three times** as tall as the 2024 bar; on the right, you see a rise of 3.5%. Both charts use the same numbers. The rule: **a bar chart starts at zero**. For a line, where you look at the shape and not at the height, you may tighten the axis, provided you say so.

**The pitfall of too many bins.** A histogram with 177 bins or a chart with 30 bars drowns the shape in noise. Group.

> ✅ **Key takeaways.** A variable is **summarized** (center, spread, shape), **drawn** (according to its type), and **told in one sentence**. The median, the quartiles, and the percentiles are the safest summaries of a skewed variable; the logarithm is the tool for amounts; a bar starts at zero; a series is read in order.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercises 1.1 to 1.4.


## 1.2 Bivariate and multivariate analysis

> **The owner's question.** "On the days I spend more on advertising, I sell more. And my website customers don't buy like the ones in the shop, do they?"

Once each variable is understood on its own, we look at them **two by two** (**bivariate** analysis), then **three or more at a time** (**multivariate** analysis). The goal is not yet to prove a cause, but to spot the **relationships** and to form precise questions. Once again, the method depends on the type of the two variables.

| Variable 1 | Variable 2 | Chart | Summary |
|---|---|---|---|
| Quantitative | Quantitative | scatter plot, smoothed curve | correlation (Pearson, Spearman) |
| Quantitative | Categorical | one box per group, means with intervals | mean and median per group |
| Categorical | Categorical | cross-tabulation, stacked bars | row profiles, rate per group |

### 1.2.1 Two quantitative variables: scatter plot and correlation

Let us take up the owner's remark: do the orders of the day depend on the advertising spend of the day? Each day is a point.

```python
for name, col in [("advertising", "ad_spend"), ("temperature", "avg_temp")]:
    pearson = days[col].corr(days["order_count"])
    spearman = days[col].corr(days["order_count"], method="spearman")
    print(f"correlation orders - {name}: {pearson:.2f} (Pearson), {spearman:.2f} (Spearman)")
```
<!--output-->
```text
correlation orders - advertising: 0.53 (Pearson), 0.38 (Spearman)
correlation orders - temperature: -0.21 (Pearson), -0.15 (Spearman)
```


![Orders of the day against the advertising spend of the day (left) and against temperature (right), with a smoothed curve.](figures/ch01-scatter.png)

On the left, the cloud slopes upward: Pearson's correlation is 0.53. The **smoothed curve** (a local regression, which follows the trend without imposing a straight line) shows that the relationship is not a perfect line: almost flat below \$200 of spend, then rising. On the right, the smoothed curve draws a "mountain": fewer orders, on average, when it is very cold or very hot, with a maximum around 10 °C (50 °F). The correlation is −0.21: a single number is a poor summary of a relationship that goes up and then comes back down.

> 💡 **Pearson, Spearman, and a picture.** **Pearson's** coefficient measures how closely the points line up along a **straight line**. **Spearman's** uses only the **ranks**: it measures whether the relationship is **monotonic** (always increasing or always decreasing), straight or not, and it is less sensitive to extreme values. When the two differ a lot (here 0.53 and 0.38 for advertising), it is a signal: the relationship is not a straight line, or a few extreme days weigh heavily. **Always draw the scatter plot before you believe a coefficient**: Volume I showed it with Anscombe's datasets.

Here is the most important point of this section. The correlation of 0.53 between advertising spend and orders **does not say** that advertising drives sales. Both variables may depend on a third one: **the season**. The owner spends more in November and December, and that is also when the shop sells the most. Let us check by comparing "within the same month": from each variable, we subtract the average of its month.

```python
days_m = days.assign(month=days["date"].dt.month)
for c in ["ad_spend", "order_count", "avg_temp"]:
    days_m[c + "_gap"] = days_m[c] - days_m.groupby("month")[c].transform("mean")
gap = days_m["order_count_gap"]
print("orders - advertising, within the same month:", round(days_m["ad_spend_gap"].corr(gap), 2))
print("orders - temperature, within the same month:", round(days_m["avg_temp_gap"].corr(gap), 2))
```
<!--output-->
```text
orders - advertising, within the same month: 0.1
orders - temperature, within the same month: -0.04
```

The correlation with advertising falls from 0.53 to 0.10, and the one with temperature goes from −0.21 to −0.04. **Most of the relationship came from the season.** A weak residual link (0.10) remains for advertising. Is it causal? Volume I raised the question; we will come back to it with the tools of chapter 3. Exploration has done its job: it has turned one question ("does advertising drive sales?") into another, more precise one ("**within the same season**, what is the effect of extra spending?").

### 1.2.2 A quantitative variable and a categorical variable: comparing groups

Comparing an amount across categories is the most common question an analyst gets: order value by channel, delivery time by carrier, spending by segment. We draw **one box per group**, side by side on the same axis, and we sum up with the **mean and its confidence interval**.

```python
def compare(df, group, value):
    g = df.groupby(group)[value].agg(["mean", "median", "std", "count"])
    g["half_width"] = 1.96 * g["std"] / np.sqrt(g["count"])
    return g.round(2).to_string()
print(compare(orders, "channel", "order_value"))
print(compare(deliveries, "carrier", "delivery_days"))
```
<!--output-->
```text
           mean  median    std  count  half_width
channel                                          
Shop     100.90   79.80  80.87  16975        1.22
Social   100.52   79.70  81.48   3957        2.54
Website   99.77   79.76  80.39  15463        1.27
           mean  median   std  count  half_width
carrier                                         
Carrier A  5.21     5.0  1.35   8734        0.03
Carrier B  5.82     6.0  1.32   6915        0.03
Carrier C  6.68     7.0  1.33   3771        0.04
```


![Order value by channel (left) and delivery time by carrier (right): two group comparisons.](figures/ch01-groups.png)

Two comparisons, two opposite conclusions.

- **Order value by channel.** The three boxes are almost identical. The means (\$100.9 in the shop, \$99.8 on the website, \$100.5 on social media) differ by less than \$1.2, and their intervals (±\$1.2, ±\$1.3, and ±\$2.5) **overlap widely**: we cannot say that the three channels have different order values. This does not prove that they are identical; but since the intervals are narrow, any gap between the shop and the website is hardly more than \$3 per order. That is a useful result: the owner can stop worrying that "website customers spend less".
- **Delivery time by carrier.** The means (5.2, 5.8, and 6.7 days) are more than half a day apart, and the intervals (±0.03 to ±0.04 day) do not overlap at all: the difference is **clear-cut**. Carrier C delivers on average a day and a half later than Carrier A, and 9.1% of its deliveries take more than 8 days, against 1.7% for A. Here is a real lead, which chapter 11 will follow.

> 🧭 **In practice: reading an interval.** When two confidence intervals **do not overlap**, the difference is probably real. When they overlap widely, you cannot claim anything (this is the logic of the tests in chapter 2). The case in between (a slight overlap) calls for a test: do not conclude by eye.

### 1.2.3 Two categorical variables: cross-tabulations and profiles

For two categorical variables, we build a **cross-tabulation**, then read it as **row percentages** (the profile of each group), not as raw counts. Counts depend on the size of the groups; profiles compare them on equal terms.

```python
t = pd.crosstab(orders["channel"], orders["delivery_mode"], normalize="index")
print((t * 100).round(1).to_string())
```
<!--output-->
```text
delivery_mode  Home delivery  Pickup point  Store pickup
channel                                                 
Shop                     0.0           0.0         100.0
Social                  54.7          38.4           6.9
Website                 55.4          37.5           7.1
```


![Delivery mode by channel, as a percentage of each channel's orders.](figures/ch01-profiles.png)

The contrast is sharp: **all** the shop's orders are store pickups (by definition of the channel), while the website and social media have nearly identical profiles (55% home delivery, 37 to 38% pickup point, 7% store pickup). This relationship is **structural**: it teaches us nothing new, it checks that the data follow a rule of the business. That, too, is a job of exploration.

Two other cross-tabulations are more instructive.

```python
lc = lines.merge(orders[["order_id", "channel"]], on="order_id")
lc["returned"] = lc["line_id"].isin(returns["line_id"])
print((lc.groupby("channel")["returned"].mean() * 100).round(1).to_dict())
t = pd.crosstab(orders["channel"], orders["promo_code"].replace("", "none"), normalize="index")
print((t * 100).round(1).to_string())
```
<!--output-->
```text
{'Shop': 3.1, 'Social': 6.7, 'Website': 9.0}
promo_code  HELLO  LOYALTY  SALE  none
channel                               
Shop          0.9      6.4   8.3  84.4
Social        0.7      6.6   8.8  83.9
Website       0.9      7.0   8.1  84.1
```

The **return rate** (share of lines sent back) depends strongly on the channel: 3.1% in the shop, 6.7% on social media, 9.0% on the website. **Promo codes**, on the other hand, are used the same way everywhere: about 84% of orders without a code in each channel, `SALE` between 8.1% and 8.8%. How can we say, without a test, whether a gap is "large"? We sum up the **strength** of the relationship between two categorical variables with a measure that goes from 0 (independence) to 1 (perfect association), *Cramér's V*, built from the **chi-square**:

```python
from scipy.stats import chi2_contingency
def cramer(t):
    chi2 = chi2_contingency(t)[0]
    return (chi2 / (t.values.sum() * (min(t.shape) - 1))) ** 0.5
print("channel and return:", round(cramer(pd.crosstab(lc["channel"], lc["returned"])), 3),
      "| channel and promo code:", round(cramer(pd.crosstab(orders["channel"], orders["promo_code"])), 3))
```
<!--output-->
```text
channel and return: 0.118 | channel and promo code: 0.01
```

The channel-return relationship (0.118) is **more than ten times** as strong as the channel-promo one (0.010): the channel matters for understanding returns, not for understanding the use of codes. The chi-square test, which tells whether a relationship is larger than chance would produce, is presented in chapter 2; for now, remember that **the larger the counts, the smaller the relationships the test detects**: to judge how **important** a relationship is, a measure of strength such as Cramér's V tells you more than the probability (the p-value) that the test returns.

### 1.2.4 Three variables or more

As soon as you cross three variables, two tools take over: **colors and facets** (small charts side by side, one per group) to **see**; the **correlation matrix** to **scan** many variables at once.

```python
cols = ["order_count", "revenue", "avg_temp", "rain_mm", "promo_active", "ad_spend"]
print(days[cols].corr().round(2).to_string())
```
<!--output-->
```text
              order_count  revenue  avg_temp  rain_mm  promo_active  ad_spend
order_count          1.00     0.92     -0.21    -0.03          0.07      0.53
revenue              0.92     1.00     -0.07    -0.04         -0.01      0.42
avg_temp            -0.21    -0.07      1.00    -0.03         -0.08     -0.36
rain_mm             -0.03    -0.04     -0.03     1.00          0.03      0.03
promo_active         0.07    -0.01     -0.08     0.03          1.00      0.14
ad_spend             0.53     0.42     -0.36     0.03          0.14      1.00
```


![Correlation matrix of the daily indicators.](figures/ch01-correlations.png)

You read the matrix by looking for the **dark** cells, and by distrusting each of them. Here:

- `order_count` and `revenue` are almost redundant (0.92): one explains the other, so there is no point in putting both in the same analysis.
- **Advertising** is related to orders (0.53) and to **temperature** (−0.36): the owner spends more when it is cold, that is, at the end of the year. This is the path of confounding: temperature does not act on advertising, it is the **season** that acts on both.
- **Rain** is related to nothing (from −0.04 to 0.03): at this scale (the day, all categories together), it does not show.
- The **promotion** seems unrelated to revenue (−0.01); the next section shows that this absence is deceptive.

> ⚠️ **Pitfall: a correlation matrix does not show nonlinear relationships.** A "mountain" relationship (temperature) can give a coefficient close to zero. A matrix **scans**, it does not **conclude**: every cell that interests you deserves its scatter plot.

### 1.2.5 Simpson's paradox in the real data

Here is the most disconcerting pitfall of bivariate analysis. Let us compare average daily revenue on days **with** and **without** a promotion.

```python
print("average revenue per day ($):", days.groupby("promo_active")["revenue"].mean().round(0).to_dict(),
      "| share of promotion days:", round(days["promo_active"].mean() * 100, 1), "%")
four = days_m[days_m["month"].isin([1, 6, 7, 11])]
m = four.groupby(["month", "promo_active"])["revenue"].mean().unstack().round(0)
m["gap ($)"] = m[1] - m[0]
print(m.rename(columns={0: "without promotion", 1: "with promotion"}).to_string())
```
<!--output-->
```text
average revenue per day ($): {0: 3339.0, 1: 3300.0} | share of promotion days: 14.0 %
promo_active  without promotion  with promotion  gap ($)
month                                                   
1                        2253.0          2601.0    348.0
6                        3338.0          3411.0     73.0
7                        3078.0          3283.0    205.0
11                       4224.0          4872.0    648.0
```


![Average daily revenue with and without a promotion: all days together (left), then within the same month (right).](figures/ch01-simpson.png)

All days together, promotion days bring in slightly **less** (\$3,300) than the others (\$3,339). It is tempting to conclude that the promotion **destroys** revenue. But look month by month: in **each** of the four months that contain both promotion days and days without one (January, June, July, November), promotion days bring in **more**: +\$348, +\$73, +\$205, and +\$648. Taken one by one, these gaps remain uncertain (the one in June may well be due to chance); it is the fact that they all point the same way that should catch your attention.

How can both readings be true at once? Because **promotions are not spread at random over the year**. They fall mostly in January and July (seasonal sales), two slow months: 105 of the 153 promotion days, against 21 in June and 27 in November. The days "without promotion" include December, the best month of the year, which has **no** promotion day at all. Comparing promotion days (mostly in low season) with days without a promotion (high season included) compares **different populations**. This is **Simpson's paradox**: a relationship observed on the whole reverses (or disappears) when you look at it **within each subgroup**.

> 💡 **Which number should you believe?** To answer "does the promotion drive sales?", you must compare **comparable** days: here, within the same month, because the season is the variable that weighs on everything else. The aggregate number is accurate, but it answers another question ("on average, are promotion days better?"), and it is a **bad** answer to the first one. The general rule: when a group is not formed at random, **look for the variable that determines both membership in the group and the outcome**. It is called a **confounder**.

The **built-in truth** of these data is that the promotion increases the number of orders on a given day by 18%. Over the four comparable months, exploration finds a rise in the same direction (for example, from 24 to 30 orders a day in January, from 44 to 55 in November), but not yet its exact size: isolating an effect takes a regression model, the subject of chapter 3.

### 1.2.6 What multivariate exploration allows, and what it does not

Three habits to keep from this section.

1. **A coefficient does not replace a picture.** Draw the scatter plot, the box, the profile.
2. **A relationship is not a cause.** Before you interpret, ask which third variable could act on both (the season, the channel, the size).
3. **Compare like with like.** When the groups are not formed at random, compare **at the same level of the confounder** (within the same month, within the same channel…), or adjust with a model.

> ✅ **Key takeaways.** The type of the two variables decides the chart and the summary: scatter plot and correlation (two quantitative), boxes and means with intervals (one of each), cross-tabulations and profiles (two categorical). Three variables: facets and a correlation matrix. The season explains most of the link between advertising and sales; Simpson's paradox shows that an aggregate number can say the opposite of every subgroup.

> 📒 **Practice.** Workbook, chapter 1: applications 1.3 and 1.4, exercises 1.5 to 1.8.


## 1.3 Spotting patterns and anomalies

> **The owner's question.** "There were some strange days last year: I remember a website outage, but I no longer know when. Can you find them, and tell me whether it's serious?"

A sales series is made of **regular patterns** (the season, the day of the week, the trend) and of **departures from the road** (an outage, an error, an event). Telling them apart is the heart of exploring a series: **you can only spot what is abnormal once you know what is normal**. This section therefore starts with the patterns, then looks for the anomalies, and ends with the question that decides what to do about an anomaly: what is it?

### 1.3.1 Regular patterns: the week and the year

Two rhythms overlap in sales: the **week** (a Saturday is not a Tuesday) and the **year** (December is not February). We measure them with a **profile**: the average by day of the week, or by month, divided by the overall average.

```python
jx = days.assign(wd=days["date"].dt.dayofweek, month=days["date"].dt.month)
avg = jx["order_count"].mean()
week = (jx.groupby("wd")["order_count"].mean() / avg).round(2)
year = (jx.groupby("month")["order_count"].mean() / avg).round(2)
print("daily average:", round(avg, 1), "orders")
print("index by day of the week (Mon to Sun):", week.tolist())
print("index by month (Jan to Dec):", year.tolist())
```
<!--output-->
```text
daily average: 33.2 orders
index by day of the week (Mon to Sun): [0.95, 0.9, 0.94, 0.99, 1.15, 1.39, 0.67]
index by month (Jan to Dec): [0.85, 0.74, 0.84, 0.91, 0.98, 0.93, 0.87, 0.71, 1.03, 1.03, 1.42, 1.68]
```


![Average orders by day of the week (left) and by month (right).](figures/ch01-seasonality.png)

The average is 33.2 orders a day, but there is **no such thing as a typical day**: a Saturday is worth 1.39 times the average, a Sunday 0.67 times; December is worth 1.68 times the average, February 0.74. These two rhythms have an immediate practical consequence for detecting anomalies: **comparing a Sunday in February with the overall average makes no sense**. The reference for a day must be a **similar** day.

### 1.3.2 A change of level

Another pattern is the **change of level**: from some date on, the series starts to run around another value. It can come from a decision (a price change), an event (a new channel opening), or an error (a change of unit, Volume II).

Has the monthly average order value changed level? Let us look at it bluntly first, then for the same products.

```python
cc = orders.assign(year=orders["order_date"].dt.year, month=orders["order_date"].dt.month)
pm = cc.groupby(["year", "month"])["order_value"].mean().unstack(0)
print("average order value 2025 / 2024, month by month:", (pm[2025] / pm[2024]).round(2).tolist())
l2 = lines.merge(orders[["order_id", "order_date"]], on="order_id")
l2 = l2.merge(products[["product_id", "selling_price"]], on="product_id")
index = (l2["unit_price"] / l2["selling_price"]).groupby(l2["order_date"].dt.year).mean()
print("price paid / catalog price, by year:", index.round(3).to_dict())
```
<!--output-->
```text
average order value 2025 / 2024, month by month: [1.08, 1.09, 1.05, 1.02, 1.01, 0.96, 1.08, 1.01, 1.01, 1.04, 1.02, 1.07]
price paid / catalog price, by year: {2023: 1.0, 2024: 1.0, 2025: 1.03}
```


![Monthly average order value (left), where the season hides everything, and price paid relative to the 2023-2024 catalog price (right), where a 3% step appears.](figures/ch01-price-break.png)

The **month-by-month** average order value swings between \$85 and \$117: the season (the mix of products changes through the year) completely hides a 3% price change. The ratio of 2025 to 2024, month by month, does not show it clearly either (from 0.96 to 1.09 depending on the month: the 3% rise blends into natural variation). But **for the same products** (the price paid divided by the catalog price, line by line), the step is perfectly clear: the index is 1.000 in 2023 and 2024, then 1.030 in 2025. This is the built-in truth: a 3% price increase on January 1, 2025.

> 💡 **Detecting a change of level.** An aggregate measure (the average order value) mixes **composition effects** (which products, which months) and **level effects** (the price). To isolate a change of level, compare **at constant composition**: same product, same month, same channel. It is the same logic as "within the same month" in 1.2.

### 1.3.3 Extreme values: a first method, and its limits

A classic way to spot extreme values is the **1.5 interquartile range** rule: flag any value above Q3 + 1.5 × IQR or below Q1 − 1.5 × IQR. Let us try it on **daily** revenue, in the series that contains injected incidents (`daily_incidents.csv`).

```python
ji1 = days_inc.drop_duplicates("date")
q1, q3 = ji1["revenue"].quantile([0.25, 0.75])
upper = q3 + 1.5 * (q3 - q1)
high = ji1[ji1["revenue"] > upper]
print("days of activity:", len(ji1), "| upper bound: $", round(upper), "| days flagged:", len(high))
month = high["date"].dt.month
print("share of these days in December:", round((month == 12).mean() * 100),
      "% | in November or December:", round(month.isin([11, 12]).mean() * 100), "%")
```
<!--output-->
```text
days of activity: 1096 | upper bound: $ 6535 | days flagged: 29
share of these days in December: 69 % | in November or December: 90 %
```

The rule flags 29 days, of which 69% fall in December and 90% in November or December: these are not anomalies, they are **the season**. The rule compares each day with **all** the days of three years, whereas the right reference is "similar days" (same day of the week, same time of year). It also misses anomalies on the **low** side: the lower bound, Q1 − 1.5 × IQR, is negative here (−\$68), and no day, not even one of total outage, can fall below it.

### 1.3.4 Detecting incidents: a simple and robust method

Here is a method that respects the season and the week, in three steps.

1. **Local reference.** For each day, we take the **median** of the days of the same kind (the same day of the week) in the weeks before and after, **excluding the day itself**: four weeks on each side for the day's average order value, only two for the number of orders, whose level changes quickly with the season.
2. **Relative gap.** We compare the day with its reference **in logarithms** (a gap of −50% and one of +100% are then symmetric).
3. **Robust z-score.** We subtract the median gap, then divide by a **robust standard deviation** computed with the *MAD* (the median absolute deviation: the median of the distances to the median, multiplied by 1.4826 to be comparable to a standard deviation). A day is flagged if its score goes beyond a **threshold**.

The advantage of the MAD over the standard deviation is that **the anomalies we are looking for do not inflate it**: one day multiplied by 10 barely changes the median.

We apply this method to **two signals**: the **number of orders** (an outage or a closure makes it drop) and the **day's average order value**, that is, revenue divided by the number of orders (a giant order or an entry error makes it jump). We add a **uniqueness** rule for duplicated dates.

```python
jz, duplicates = O.incident_days(days_inc)
print("duplicated dates:", sorted(d.strftime("%Y-%m-%d") for d in duplicates))
wd = jz["date"].dt.dayofweek.values
nb = jz["order_count"].astype(float)
_, mad = O.robust_z(nb, O.local_reference(nb, wd, 2))
print("orders: typical gap between a day and its reference (MAD, in logs):", round(mad, 2))
signals = O.flag(jz, duplicates, 4)
print("days flagged at threshold 4:", len(signals))
```
<!--output-->
```text
duplicated dates: ['2025-10-20']
orders: typical gap between a day and its reference (MAD, in logs): 0.22
days flagged at threshold 4: 11
```

We now evaluate the method against the truth (the file of injected incidents). We open it only now, like an answer key.

```python
true_dates = set(truth["date"])
print(truth[["date", "type"]].assign(date=truth["date"].dt.strftime("%Y-%m-%d")).to_string(index=False))
rows = []
for threshold in (3, 3.5, 4, 5):
    s = O.flag(jz, duplicates, threshold)
    p, r = O.precision_recall(s, true_dates)
    rows.append((threshold, len(s), len(s & true_dates), round(p * 100), round(r * 100)))
cols = ["threshold", "flagged", "real ones", "precision %", "recall %"]
print(pd.DataFrame(rows, columns=cols).to_string(index=False))
```
<!--output-->
```text
      date          type
2025-03-12   site_outage
2025-03-13   site_outage
2025-03-14   site_outage
2025-06-18     b2b_order
2025-09-09   entry_error
2025-04-28  shop_closure
2025-04-29  shop_closure
2025-10-20 duplicate_day
 threshold  flagged  real ones  precision %  recall %
       3.0       25          6           24        75
       3.5       13          6           46        75
       4.0       11          6           55        75
       5.0        4          3           75        38
```


![Daily revenue in 2025 (log scale): days flagged at threshold 4 and incidents actually injected.](figures/ch01-incidents.png)

Two measures, already met in Volume II (sections 1.2 and 2.5): **precision** is the share of flagged days that are real incidents ("when the alarm rings, is it right?"); **recall** is the share of real incidents that were flagged ("are all the incidents caught?"). No threshold gives 100% on both.

![Precision and recall of the method by z-score threshold.](figures/ch01-thresholds.png)

Let us read the results. **The entry error** (revenue × 10, on September 9) is spotted at every threshold: its average order value is ten times the usual one, and the score reaches 15. **The B2B order** (+\$4,200, on June 18) is flagged too, thanks to the day's average order value, up to a threshold of about 4.7 (its score is 4.75). **The outage days** (March 12 to 14) and **the closure days** (April 28 and 29), which cost about 55% and 45% of sales, are **harder**: the number of orders of an ordinary day already strays from its reference by 20 to 25% as a matter of course (the typical gap of 0.22 printed above), largely through the plain chance of a few dozen orders. A 45% drop is then only $\ln(0.55)/0.22\approx-2.7$: on average, such a day stays under the threshold. At threshold 4, we catch three of the five; at threshold 5, only one. **The duplicate** (October 20) is caught by the uniqueness rule, whatever the threshold.

The threshold is a **trade-off**: at 2.5, the method catches all eight incidents, but it flags 48 days, 40 of them ordinary; a high threshold flags almost nothing but real incidents, yet misses the more modest ones. The right setting depends on the **cost** of each mistake: a false alarm costs a few minutes of investigation; a missed incident can distort a budget. Read these percentages with caution, too: with only eight incidents, each one weighs 12.5 points of recall. And in real life there is no truth file: you form an opinion by checking a sample of the flagged days by hand.

### 1.3.5 Anomaly, error, event: three different things

The method flags **unusual days**; it does not say **why** they are unusual. Let us look at the flagged days that are not injected incidents.

```python
s4 = O.flag(jz, duplicates, 4)
false_alarms = sorted(d for d in s4 if d not in true_dates)
print("days flagged at threshold 4 that are not injected incidents:")
print([d.strftime("%Y-%m-%d") for d in false_alarms])
```
<!--output-->
```text
days flagged at threshold 4 that are not injected incidents:
['2023-01-29', '2024-01-01', '2024-01-02', '2024-01-05', '2024-01-07']
```

That does not make these days errors. **Four out of five** fall in the first week of **January 2024**, when the series plunges from the December peak to the January low. The local reference (the two weeks before and after) mixes two regimes there, which makes the day look "abnormally low" next to it. These are **real** days of low activity, with nothing to correct: a **regularity of the calendar** that the method did not know about. The fifth, January 29, 2023, is a quiet Sunday (15 orders) whose average order value is unusually **high** (\$152): with so few orders, a few large ones are enough. That is simply **chance**.

So we must **tell three things apart**, because we do not do the same thing with each:

| Nature | Example | What do we do? |
|---|---|---|
| **Data error** | revenue × 10 (typing), duplicated day | we **correct** or **exclude** it, and we document it (Volume II) |
| **Exceptional real event** | B2B order, website outage, closure | we **keep** the value, **annotate** it, and decide whether it should enter averages and forecasts |
| **Poorly known regularity** | low at the start of January, public holidays | we **improve the reference** (calendar of known events), we do not correct the data |

> ⚠️ **Pitfall: deleting an anomaly "because it gets in the way".** Removing a website outage from a series because it distorts the average amounts to saying that the shop never has outages. The decision (exclude, annotate, keep) depends on the **question asked**: to estimate "normal" demand, you can exclude the outage; to estimate **actual** revenue, you keep it.

The best long-term remedy is not a better algorithm but an up-to-date **calendar of events** (sales, closures, outages, campaigns, public holidays). With it, a flagged anomaly is checked at once against a known explanation; without it, you investigate all over again every time.

> ✅ **Key takeaways.** To spot an anomaly, **compare with a local reference** (a similar day, a nearby period), not with the overall average; measure the relative gap; scale it with a **robust score** (MAD); **set the threshold according to the cost of mistakes**; evaluate precision and recall when you have a truth. A flagged day is a **question**, not an answer: error, event, or poorly known regularity, each calls for a different response.

> 📒 **Practice.** Workbook, chapter 1: applications 1.5 and 1.6, exercises 1.9 to 1.12.


## 1.4 ➕ Going further: a reusable EDA checklist

> **The owner's question.** "Next time I open a new file, I want you to always run the same checks. Can you write them down for me?"

The three previous sections followed a path: look at each variable, then at the relationships, then at the patterns and anomalies. An experienced analyst does not rediscover it with each file: they follow it like a **checklist** (like a pilot before takeoff). It protects you from oversights, especially on busy days.

### 1.4.1 The list, in six steps

The order matters: there is no point in studying a relationship (step 5) between two columns with the wrong type (step 2).

| Step | Questions to ask | Reflexes | Warning to raise |
|----------|----------------|--------------|--------------|
| **1. The table** | What does a row represent (the **grain**)? Which column identifies it? How many rows, how many columns, what period? | `shape`, `info`, `head`, unique key | a key that repeats, a row that is not what you thought |
| **2. The types** | Does each column have the right type (number, date, category, text)? | `dtypes`, explicit conversions | dates as text, numbers as text, identifiers read as numbers |
| **3. Missing values** | What share of values is missing, and **where**? | `isna().mean()`, missing values by group | more than 5% missing, missing values concentrated in one group |
| **4. Each variable** | Center, spread, shape, categories? | quantiles, histogram, sorted bars | strong skewness, dominant category, rare categories, constant column |
| **5. Relationships** | Which variables vary together? Which third variable could explain everything? | correlation matrix, boxes by group, cross-tabulations, "within the same season" | very strong correlation (redundant variables), Simpson |
| **6. Time and anomalies** | What rhythms (week, season, trend)? Which days stand out, and are they errors, events, or poorly known regularities? | profiles, local reference, robust score, calendar of events | break in level, isolated value, duplicated date |

Each line takes a few minutes to check; **write down** what you find, even when all is well, because the absence of anomalies is information.

### 1.4.2 Automating the first round

Part of this list can be programmed. The chapter's `eda_report` function computes, for any table, the types, the missing values, a summary of the numeric and categorical variables, and the strong correlations, and raises **alerts** in plain language. Let us apply it to the customer file.

```python
r = O.eda_report(customers, key="customer_id")
print(r["rows"], "rows,", r["columns"], "columns")
print(r["types"].to_string())
print(*r["alerts"], sep="\n")
```
<!--output-->
```text
6000 rows, 8 columns
                      type  missing_pct  distinct
customer_id          int64          0.0      6000
signup_date            str          0.0      2541
birth_year           int64          0.0        68
city                   str          0.0        20
acquisition_channel    str          0.0         3
loyalty_card         int64          0.0         2
valid_email          int64          0.0         2
marketing_consent    int64          0.0         2
customer_id: a different value on every row (an identifier?)
signup_date: dates stored as text (convert them)
city: 2 rare category(ies) (under 1%)
```

The report raises three alerts. `customer_id` has a different value on every row: it is indeed an **identifier** (no duplicate-key alert), which is reassuring. `signup_date` is stored as **text**: it must be converted to a date before you compute a customer's tenure. `city` has two rare categories (under 1% of customers each): numbers about those cities will rest on few customers. Finally, the table shows 0% missing in every column: no cell is empty (which does not say that the values are right).

Let us try it on the daily data, which contain continuous measurements.

```python
r2 = O.eda_report(days, key="date")
print(r2["numeric"].to_string())
print(*r2["alerts"], sep="\n")
```
<!--output-->
```text
                min   median     mean      max  skewness
weekday         1.0     4.00     4.00     7.00      0.00
order_count     9.0    30.50    33.21    97.00      1.24
revenue       736.8  3100.66  3333.17  9982.99      0.96
avg_temp       -2.6    13.20    13.09    27.70     -0.01
rain_mm         0.0     0.00     1.72    27.00      2.70
promo_active    0.0     0.00     0.14     1.00       NaN
ad_spend       50.5   174.45   208.06   781.60      1.37
date: a different value on every row (an identifier?)
revenue: a different value on every row (an identifier?)
rain_mm: very skewed (2.70): look at the median and the log scale
order_count and revenue: strong correlation (0.92)
```

The alerts are different: the column `rain_mm` is **very skewed** (many days without rain, a few days of heavy rain), but the advice about the log scale does not apply as it stands, since zero has no logarithm; `order_count` and `revenue` are **redundant** (correlation of 0.92). The function also reports `date` and `revenue` as "a different value on every row": for `date`, that is what you expect of a key; for an amount, it is a false alarm, of no consequence. The skewness of `promo_active` is not computed (`NaN`): it is of no interest for a column of 0s and 1s.

> ⚠️ **Pitfall: believing an alert, or believing its absence.** An alert is a **question** (intended? unimportant? to be corrected?), never a conclusion. And the absence of an alert proves nothing: the function does not see that one day's revenue is ten times too high, nor that a category is misspelled, nor that December dominates everything. **An automatic report replaces the typing, not the looking.**

### 1.4.3 What the report does not do, and how to complete it

The function does not replace three things, which the analyst adds by hand:

1. **The charts.** A histogram, a scatter plot, or a series shows what a table of numbers hides. Draw them for the variables that the report has flagged.
2. **The business rules.** An amount must equal quantity × price, a delivery date comes after the order date: these rules are written as **checks** (Volume II, section 3.2) and added to the list.
3. **The calendar of events.** Sales, closures, outages, campaigns: without it, every anomaly is an investigation.

### 1.4.4 Writing up an exploration

An exploration ends with a **short written report**. Here is a reusable outline, which fits on one page.

> **File explored:** name, grain, period, number of rows, source.
>
> **Quality:** types corrected, missing values (where, how many), duplicates, useless columns.
>
> **What we learned about each variable** (one sentence per important variable).
>
> **Notable relationships**, with the third variable considered.
>
> **Rhythms** (week, season, trend) and **anomalies** (date, nature: error, event, regularity), with the action decided.
>
> **Open questions** and **proposed method** for what comes next (test, regression, segmentation, series).

This page is the **deliverable** of the exploration: it is what the owner will read, and it is what decides the next step.

> ✅ **Key takeaways.** An exploration always follows the same thread: table, types, missing values, variables, relationships, time and anomalies. Automate the first round, keep your eyes for the rest, and **write down** what you found, including that all is well.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercises 1.13 and 1.14.


## Chapter 1 summary

You can now:

- **explore** a single variable with the three-move method (summarize, draw, write one sentence): median, quartiles, and percentiles for a skewed variable, **log scale** for amounts, **one bar per value** for a discrete variable, **sorted bars** for a categorical one, a **line** for a series;
- **choose the bins** of a histogram (Sturges' and Freedman-Diaconis rules, trying two or three values) and avoid three reading pitfalls: the mean, the truncated axis, too many bins;
- **explore relationships** according to the type of the two variables (scatter plot and correlation, boxes and means with intervals, cross-tabulations and profiles, correlation matrix), and read a **measure of strength** such as Cramér's V;
- **recognize a confounder** (the season) by comparing "within the same season", and a **Simpson's paradox** (promotion days bring in less on average, but more within the same month);
- **measure regular patterns** (index by day of the week and by month) and a **change of level** at constant composition (the 3% price increase);
- **detect incidents** with a local reference, a relative gap, and a robust z-score (MAD), **evaluate** the method with precision and recall, and **tell apart** an error, an event, and a poorly known regularity;
- (optionally) **run through an exploration checklist**, automate its first round, and write the one-page report.

The following table sums up **what we measured** on the shop's data, with the **built-in truth** when it is known.

| Question | Measured result | What to remember |
|---|---|---|
| Order value: mean and median | \$100.4 and \$79.8; skewness 1.85 | six orders out of ten are below the mean; report the median |
| The "68%" rule on order value | 78.2% within one standard deviation | do not read the standard deviation as you would for a bell curve |
| Order value, in logarithms | skewness −0.71 | the log scale brings the shape closer to a bell |
| Bins of a histogram | 17 (Sturges) against 177 (Freedman-Diaconis) | try two or three values |
| Delivery times | median 6 days; 96.2% in 8 days or less | for a service level, use percentiles |
| Annual revenue | \$1,139, \$1,189, then \$1,325 thousand (+4.4% then +11.4%) | strong season (low in February, peak in December) and a trend |
| Correlation advertising - orders | 0.53 overall, 0.10 within the same month | the season explains most of the link |
| Order value by channel | \$100.9, \$99.8, \$100.5 (overlapping intervals) | no detectable difference between channels |
| Delivery time by carrier | 5.2, 5.8, 6.7 days (separate intervals) | Carrier C is clearly slower |
| Return rate by channel | 3.1%, 6.7%, 9.0% (Cramér's V 0.118) | the channel matters for returns, not for promo codes (0.010) |
| Promotion and revenue | \$3,300 against \$3,339 overall, but more in every comparable month | Simpson's paradox: compare within the same season |
| Weekly rhythm | Saturday 1.39 times the average, Sunday 0.67 | there is no "typical day" |
| The 2025 price increase | invisible in the monthly order value; index 1.000 then 1.030 for the same products | compare at constant composition |
| The 1.5 interquartile range rule on revenue | 29 days flagged, 90% in November or December | the season creates false alarms |
| Incident detection (threshold 4) | 11 days flagged, 6 real ones out of 8: precision 55%, recall 75% | a threshold is a trade-off between false alarms and missed incidents |

The thread running through the chapter fits in one sentence: **before you model, look, draw, and compare comparable things**. Each result of an exploration is a **better question**: *does advertising drive sales within the same season? Does Carrier C explain the late deliveries? By how much does the promotion increase orders?* The following chapters answer them with tools that measure uncertainty: tests and A/B tests (chapter 2), regression (chapter 3), segmentation (chapter 4), time series (chapter 5).

> 🧭 **In practice: a checklist before you move on.**
> 1. You know what **a row** represents and what identifies it (introduction, 1.4).
> 2. Each important variable has **its sentence** (1.1); amounts have been looked at on a log scale.
> 3. Group comparisons have **intervals**, and you have looked for the confounder (1.2).
> 4. The **rhythms** (week, season) are known, the anomalies dated and **qualified** (error, event, regularity) (1.3).
> 5. The **one-page report** is written (1.4).

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.7 (summarizing order value, choosing bins, scatter plots and season, comparing groups, weekly profiles and price index, detecting incidents, automatic report) and exercises 1.1 to 1.14.

Chapter 2 takes up the question that naturally follows exploration: **is this difference real, or due to chance?** That is the subject of hypothesis tests and A/B tests.
