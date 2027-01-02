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

```python hide
O.fig_order_value()
```
<!--output-->
```text
figure: ch01-order-value.png
```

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

```python hide
O.fig_bins()
```
<!--output-->
```text
figure: ch01-bins.png
```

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

```python hide
O.fig_delivery_times()
```
<!--output-->
```text
figure: ch01-delivery-times.png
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

```python hide
O.fig_bars()
```
<!--output-->
```text
figure: ch01-bars.png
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

```python hide
O.fig_monthly_series()
```
<!--output-->
```text
figure: ch01-monthly-series.png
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

```python hide
O.fig_truncated_axis()
```
<!--output-->
```text
figure: ch01-truncated-axis.png
```

![The same average order value by year, with an axis cut at \$97, then an axis from zero.](figures/ch01-truncated-axis.png)

On the left, the 2025 bar looks **almost three times** as tall as the 2024 bar; on the right, you see a rise of 3.5%. Both charts use the same numbers. The rule: **a bar chart starts at zero**. For a line, where you look at the shape and not at the height, you may tighten the axis, provided you say so.

**The pitfall of too many bins.** A histogram with 177 bins or a chart with 30 bars drowns the shape in noise. Group.

> ✅ **Key takeaways.** A variable is **summarized** (center, spread, shape), **drawn** (according to its type), and **told in one sentence**. The median, the quartiles, and the percentiles are the safest summaries of a skewed variable; the logarithm is the tool for amounts; a bar starts at zero; a series is read in order.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercises 1.1 to 1.4.
