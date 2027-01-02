## 1.4 ➕ Common mistakes and misleading charts

A chart can mislead without a single number being false. All it takes is an axis that does not start at zero, a well-chosen period, or two adjusted scales for the reader to draw a conclusion that the data do not support. This section presents **ten pitfalls**. Each is shown by a chart that misleads, then by its corrected version; and for each one we answer three questions, because that is how you measure how serious a mistake is: **who is misled, by what, with what consequence**.

One clarification before we start: most of these pitfalls are **unintentional**. We fall into them because the tool suggests it by default, because the chart "looked better" that way, or because we did not see what the reader would see. But the effect is the same, and so is the responsibility of the person who publishes.

> ⚠️ **The honesty rule.** If you like a chart **because it supports your message**, reread it as if you were trying to contradict it. The three questions of this section (who, what, what consequence) are there for that.

### 1.4.1 The truncated axis

**The pitfall.** A bar represents a value by its **length**. If the axis does not start at zero, the length no longer represents the value: it represents the **gap** to the value where the axis was cut. Revenue for 2023, 2024, and 2025 (\$1,139, \$1,189, and \$1,325 thousand) gives an example.

![On the left, the three annual revenue figures on bars whose axis is cut at \$1,100 thousand: 2025 looks almost six times as tall as 2023. On the right, the same bars with an axis at zero: +16% in two years. Figure built with matplotlib (simulated data).](figures/ch01-truncated-axis.png)

```python hide
O.fig_truncated_axis()
```
<!--output-->
```text
figure: ch01-truncated-axis.png
```

```python
t = F["t"]
visual = (t[2025] - 1100) / (t[2023] - 1100)        # heights of the bars if the axis starts at 1,100
actual = t[2025] / t[2023]
print(f"apparent height: x{visual:.1f}; actual ratio: x{actual:.2f} (+{(actual - 1) * 100:.0f}%)")
```
<!--output-->
```text
apparent height: x5.8; actual ratio: x1.16 (+16%)
```

With an axis cut at \$1,100 thousand, the bar for 2025 looks **5.8 times** as tall as the one for 2023; in reality, 2025 is only 16% higher. The chart on the right, starting at zero, tells the truth.

**Who is misled, by what, with what consequence?** *The owner, or the lender*, by the **length of the bars**, which suggests that the business has grown almost sixfold. *Consequence:* an investment or a hire decided on imaginary growth; and, when reality catches up with the enthusiasm, lasting damage to the trust in all of the analyst's charts.

**The fix.** For **bars**, the axis starts at zero, without exception. For a **line**, you may start elsewhere, provided that the axis is visible and that you are not trying to dramatize (if the gap is small, **say so** in the title: "+16% in two years").

### 1.4.2 Areas scaled by the wrong dimension, and 3D

**The pitfall.** When you represent a value by a circle, a square, or an icon, you have to decide what is proportional to the value: the **dimension** (radius, side) or the **area**. If you take the radius, a value three times as large gives a circle with **nine** times the area, and it is the area that the eye perceives.

![On the left, circles whose radius is proportional to the value (1, 2, 3): the one for value 3 looks nine times as big as the one for value 1. On the right, circles whose area is proportional to the value: the impression from 1 to 3 is respected. Diagram drawn with matplotlib.](figures/ch01-radius-area.png)

```python hide
O.fig_radius_area()
assert 3 ** 2 == 9
```
<!--output-->
```text
figure: ch01-radius-area.png
```

The same goes for **3D charts**: a bar in perspective can no longer be read against a grid, its height depends on the viewing angle, and the bars at the back are partly hidden. There is **no case** in which the 3D effect helps to read a number.

**Who is misled, by what, with what consequence?** *Any reader*, by the **area** and the **perspective**, which amplify large values. *Consequence:* gaps that are overestimated or ranked wrongly (the bar in front looks larger than the one behind, even when it is smaller).

**The fix.** Represent values by **length** (flat bars); if you absolutely must use circles (on a map), make the **area** proportional to the value, and add **number labels**. No 3D.

### 1.4.3 Different scales that make things look comparable when they are not

**The pitfall.** When you place two charts side by side, each with **its own axis**, they look equally large, even if one represents almost four times as much as the other. The monthly revenue of the shop and of social media in 2025 shows it.

![At the top, two lines (shop, social media), each with its own axis: the two variations seem to have the same magnitude. At the bottom, the same lines on the same axis from \$0 to \$85 thousand: the actual scale appears. Figure built with matplotlib (simulated data).](figures/ch01-scales.png)

```python hide
O.fig_scales()
pc = O.monthly_revenue(2025, "channel") / 1000
assert [round(pc.loc[12, k] / pc.loc[2, k], 1) for k in ("Shop", "Social")] == [2.2, 3.7]
assert [round(v, 1) for v in (pc.loc[12, "Shop"], pc.loc[12, "Social"])] == [73.4, 20.4]
assert round(F["channel_year"]["Social"] / F["channel_year"].sum() * 100, 1) == 11.0
assert round(F["channel_year"]["Shop"] / F["channel_year"]["Social"], 1) == 3.8
```
<!--output-->
```text
figure: ch01-scales.png
```

At the top, the shop's line and the social media line both climb spectacularly, and you could believe they carry comparable weight. At the bottom, with a common axis, the shop reaches \$73.4 thousand in December and social media \$20.4 thousand: social media accounts for only **11.0%** of the year's revenue. We also see that, in relative terms, social media grows **more** from February to December (×3.7) than the shop (×2.2), but from a much lower level: both readings are true, and it is the common axis that allows us to hold them together.

**Who is misled, by what, with what consequence?** *A manager who compares channels*, by the **apparent equality** of charts with free axes. *Consequence:* an advertising budget split as if the two channels carried the same weight.

**The fix.** When you **compare**, put the series on **the same axis** (small multiples with a common scale, section 1.2.5). When you want to show the **shape** of a small-scale series, you may leave its axis free, but **say so** ("each chart has its own axis") and avoid placing the charts side by side as if they were comparable.

### 1.4.4 The dual axis

**The pitfall.** Two lines on a single chart, one read on the left (in \$ thousand), the other on the right (in number of orders): you can choose the two scales so that the lines **match** or, on the contrary, so that they diverge. With the monthly advertising spend and orders of 2025, here is what a "good" choice of scales gives.

![On the left, monthly ad spend (left axis, from \$0 to \$14 thousand) and the number of orders (right axis, from 0 to 2,000) in 2025: the two lines seem to move together, because the two scales were chosen for that. On the right, the scatter plot of the same twelve months: the relationship shows without any choice of scale. Figure built with matplotlib (simulated data).](figures/ch01-dual-axis.png)

```python hide
r_dual = O.fig_dual_axis()
assert round(r_dual, 2) == 0.80
```
<!--output-->
```text
figure: ch01-dual-axis.png
```

The correlation between the two series over these twelve months is 0.80: it really exists. But the chart on the left **does not prove it**: the apparent agreement of the lines is the result of the scales chosen on the right (0 to 2,000) and on the left (0 to 14). With 0 to 3,000 on the right, the line for orders would be much flatter and would no longer look like the one for ad spend. The scatter plot on the right involves **no adjustment of one series to the other**: one point per month, ad spend on the horizontal axis, orders on the vertical axis.

**Who is misled, by what, with what consequence?** *Managers who read "advertising sells"*, by the **manufactured match** of two scales. *Consequence:* an advertising budget increased on the strength of a resemblance between lines that could have been obtained with many other pairs of series.

**The fix.** Two charts **one above the other** on the same time axis (one per series), or a scatter plot. If you use a dual axis in spite of everything, **color** each axis like its line and write the units; avoid adjusting the scales so that the lines touch. But correlation, even when real, is **not a cause**: see 1.4.7.

### 1.4.5 The cherry-picked period

**The pitfall.** "Sales have grown by 53% in three months." The sentence is based on **correct** numbers: monthly revenue goes from \$120 thousand in October to \$184 thousand in December 2025 (three months shown, two months apart). But on its own, it suggests that growth is accelerating.

![On the left, a line over three months only (October to December 2025), titled "Sales have grown by 53% in three months". On the right, three full years: the same rise happens again at the end of every year (orange zone); it is a season. Figure built with matplotlib (simulated data).](figures/ch01-cherry-picking.png)

```python hide
O.fig_cherry_picking()
od = F["oct_dec"]
assert [round((od[a][1] / od[a][0] - 1) * 100, 1) for a in (2023, 2024, 2025)] == [53.0, 54.7, 53.1]
assert round((F["m"][2] / F["m"][1] - 1) * 100) == -19 and round((od[2025][1] / od[2024][1] - 1) * 100) == 17
```
<!--output-->
```text
figure: ch01-cherry-picking.png
```

Over three full years, the same rise from October to December is found every time: +53.0% in 2023, +54.7% in 2024, +53.1% in 2025. This is not an acceleration, it is the **season**. And by choosing other endpoints, you can also tell the opposite story: from January to February 2025, revenue falls by 19%, yet nobody would say that the shop is collapsing.

**Who is misled, by what, with what consequence?** *The lender or the owner*, by the **choice of endpoints**. *Consequence:* a forecast extrapolated from a seasonal slope (too much stock ordered for January, staff hired in December for a demand that will not last).

**The fix.** Show **at least one full cycle** (one more year than what you want to talk about), compare with the **same month of the previous year**, and say why you chose the period. An honest sentence is better than a flattering period: "December revenue is 17% higher than in December 2024."

### 1.4.6 Percentages without counts

**The pitfall.** A ranking of **rates** ("the most returned products") puts at the top products with **few sales**, because a small count makes a rate jump around. Take the returns on the lines sold through social media: 120 products, with an average return rate of 6.7%.

![On the left, the ranking of the six products with the highest return rate (from 19% to 14%), without their counts. On the right, the rate of each product against the number of lines sold, with the average (solid line) and the 95% limits (dashed lines): small counts spread out like a funnel. Figure built with matplotlib (simulated data).](figures/ch01-sample-sizes.png)

```python hide
O.fig_sample_sizes()
g_ret = F["ret_g"]
top = g_ret[g_ret["n"] >= 5].sort_values("rate", ascending=False).head(6)
assert list(top["n"].astype(int)) == [27, 44, 31, 50, 44, 65] and [int(v) for v in top["r"]] == [5, 8, 5, 8, 7, 9]
assert [round(v, 1) for v in top["rate"]] == [18.5, 18.2, 16.1, 16.0, 15.9, 13.8]
assert round(100 / 27, 1) == 3.7 and g_ret["n"].median() == 64.5 and len(g_ret) == 120 and int(g_ret["n"].min()) == 17
```
<!--output-->
```text
figure: ch01-sample-sizes.png
```

On the left, the ranking looks alarming: product 116 has **18.5%** of its sales returned, almost three times the average. But product 116 was sold only **27 times** through social media, and **5** of those lines were returned. One return more or less moves its rate by **3.7 points**. The "typical" (median) product has 64.5 lines sold; the six in the ranking have between 27 and 65.

To find out whether these rates are **too** high, we compare each rate with what chance alone would give for a count of that size: a limit around the average, which tightens as the count grows (the "funnel plot" on the right).

```python
p0 = F["ret_avg"] / 100                                  # average return rate on social media
g = F["ret_g"]
se = np.sqrt(p0 * (1 - p0) / g["n"])
for name, z in (("95%", 1.96), ("99.8%", 3.09)):
    above = int((g["rate"] / 100 > p0 + z * se).sum())
    print(f"products above the {name} limit: {above}")
print("expected by chance at 95%:", round(0.025 * len(g)))
```
<!--output-->
```text
products above the 95% limit: 6
products above the 99.8% limit: 0
expected by chance at 95%: 3
```

```python hide
from scipy import stats as _st
limit = np.floor((p0 + 1.96 * se) * g["n"])
assert round(_st.binom.sf(limit, g["n"], p0).sum()) == 4
```

Six products exceed the 95% limit, against **three** expected by pure chance out of 120 products (about four with an exact calculation, because for small counts chance more easily produces high rates); none exceeds the 99.8% limit. So the right message is neither "these products are bad" nor "all is well": it is "**to watch**, with counts too small to conclude".

**Who is misled, by what, with what consequence?** *The purchasing manager*, by a **ranking of rates without counts**. *Consequence:* a product withdrawn from the catalog, or a supplier blamed, on the strength of five returns.

**The fix.** Always **give the count** next to the rate ("18.5% of 27 lines"), rank only the products with a minimum count, or draw a **funnel plot** that shows where chance is enough to explain the gap (intervals and small counts are covered in Volume III, chapters 2 and 4).

### 1.4.7 The suggested correlation

**The pitfall.** Two lines that rise together do not necessarily **cause** each other. Here are the shop's advertising spend and orders, month by month, over three years.

![On the left, the scatter plot of monthly ad spend and monthly orders over 36 months, titled "correlation 0.81". On the right, the same points with November-December in orange, March-May in blue, and the other months in gray: the season drives both advertising and sales. Figure built with matplotlib (simulated data).](figures/ch01-correlation.png)

```python hide
r_all = O.fig_suggested_correlation()
assert round(F["r_all"], 2) == 0.81 and round(F["r_rest"], 2) == 0.16
assert [round(F[k]) for k in ("ads_nd", "ads_rest", "orders_nd", "orders_rest")] == [12214, 5158, 1574, 898]
assert round(F["ads_nd"] / F["ads_rest"], 1) == 2.4 and round(F["orders_nd"] / F["orders_rest"], 1) == 1.8, (F["ads_nd"], F["ads_rest"], F["orders_nd"], F["orders_rest"])
```
<!--output-->
```text
figure: ch01-correlation.png
```

Over 36 months, the correlation is **0.81**: strong. The figure on the right explains why it proves nothing: in November and December, the shop spends on average **\$12,214** a month on advertising, against **\$5,158** in the other months (2.4 times as much), and records **1,574** orders against **898** (1.8 times as many). The season pushes both up. If we remove November and December, the correlation drops to **0.16**: almost nothing. (This pitfall and the way to untangle it are covered in Volume III, chapters 2 and 3: here, remember that the **chart** must not suggest a cause that the analysis has not established.)

**Who is misled, by what, with what consequence?** *The owner*, by a **scatter plot or a title that mentions a correlation without putting it in perspective**. *Consequence:* doubling the advertising budget while counting on an effect that the season alone explained.

**The fix.** Color or separate by the hidden variable (the season), **compare within the same season**, and write the title with caution: "Ad spend and orders rise together at the end of the year, but the season is enough to explain it."

### 1.4.8 The nine-slice pie chart

**The pitfall.** Beyond four or five slices, a pie chart can no longer be read: the colors blur together, a legend, if there is one, forces the eye to go back and forth, and neighboring slices cannot be told apart. The 2025 revenue by city (20 fictional cities) is a textbook case.

![On the left, a nine-slice pie chart (the first eight cities and "other cities"): neighboring colors and angles blur together. On the right, the same shares as sorted bars, with "other cities" (30.4%) in gray. Figure built with matplotlib (simulated data).](figures/ch01-nine-slice-pie.png)

```python hide
O.fig_nine_slice_pie()
ct = F["cities"]
assert [round(v, 1) for v in ct.values[:8]] == [13.9, 12.4, 9.2, 8.8, 7.8, 6.2, 6.0, 5.3] and round(F["other_cities"], 1) == 30.4
assert round((ct.iloc[5] - ct.iloc[6]) * 3.6, 1) == 0.8 and len(ct) == 20 and list(ct.index[5:7]) == ["City F", "City G"]
```
<!--output-->
```text
figure: ch01-nine-slice-pie.png
```

Two slices, City F (6.2%) and City G (6.0%), differ by only 0.2 points, or **0.8 degrees** of angle: nobody can separate them on a pie chart. On the bars, the order and the values are immediate. And the largest "slice" is that of the **other cities** (30.4%), which is a catch-all: we put it in gray, at the bottom, so that it is not mistaken for a city.

**Who is misled, by what, with what consequence?** *An area manager*, by too many colors and angles that are too close. *Consequence:* a wrong ranking of the cities, hence a misplaced sales priority.

**The fix.** Sorted bars, number labels, small categories grouped into a discreet "other", or a chart limited to the first eight.

### 1.4.9 Simpson's paradox in pictures

**The pitfall.** An overall average can say the opposite of every subgroup (this is Simpson's paradox, seen in Volume III, chapter 1). A chart that shows only the overall average misleads all the more because it is "simple". Average revenue per day, with and without a promotion, is an example.

![On the left, average revenue per day on days without a promotion (\$3,339) and on promotion days (\$3,300): promotions "bring in less". On the right, the same comparison month by month (January, June, July, November, the only months with promotions): promotions bring in more, every time. Figure built with matplotlib (simulated data).](figures/ch01-simpson.png)

```python hide
overall_s, month_s = O.fig_simpson()
assert round(overall_s[0]) == 3339 and round(overall_s[1]) == 3300
assert [round((month_s[1][m] / month_s[0][m] - 1) * 100, 1) for m in (1, 6, 7, 11)] == [15.5, 2.2, 6.7, 15.3]
jp = O.load()["j"].assign(m=lambda d: d["date"].dt.month)
assert jp.groupby("m")["promo_active"].sum().to_dict() == {1: 63, 2: 0, 3: 0, 4: 0, 5: 0, 6: 21, 7: 42, 8: 0, 9: 0, 10: 0, 11: 27, 12: 0}
assert round((overall_s[1] / overall_s[0] - 1) * 100, 1) == -1.2
assert round(jp[(jp["m"] == 12)]["revenue"].mean()) == 5357 and int(jp["promo_active"].sum()) == 153
```
<!--output-->
```text
figure: ch01-simpson.png
```

```python
promo = F["promo_overall"]    # average revenue per day, without (0) and with (1) a promotion
by_month = F["promo_month"]   # same, for the months that have promotions
print(promo.round(0).to_string())
print(((by_month[1] / by_month[0] - 1) * 100).round(1).to_string())
```
<!--output-->
```text
promo_active
0    3339.0
1    3300.0
month
1     15.5
6      2.2
7      6.7
11    15.3
```

On the left, a promotion day brings in \$3,300 on average, or **1.2% less** than a day without a promotion (\$3,339). On the right, month by month, promotions bring in **more**: +15.5% in January, +2.2% in June, +6.7% in July, +15.3% in November. The explanation is a matter of **composition**: the 153 promotion days fall in January (63 days), June (21), July (42), and November (27), never in December, whereas the days **without** a promotion include the whole of December, the best month of the year (\$5,357 a day on average). The overall average compares days from different seasons.

**Who is misled, by what, with what consequence?** *The owner*, by an **overall average** presented without the season. *Consequence:* dropping promotions that really do raise revenue, for a reason that lies in the calendar. (Whether they also raise the **margin**, which the discounts eat into, is another question, covered in Volume III.)

**The fix.** Compare **like with like** (same month, same day of the week) and show it: the second chart is the right one.

### 1.4.10 The log scale that is not flagged

**The pitfall.** A log scale turns **ratios** into **equal distances**: going from 1 to 10 takes up as much room as going from 10 to 100. It is valuable for values that spread over several orders of magnitude (or for growth rates), but it **compresses** the gaps, and, used without saying so, it misleads. The 2025 revenue of the 120 products, from best to worst seller, gives the example.

![On the left, the 2025 revenue of each of the 120 products as bars on a linear scale: a few products dominate. On the right, the same chart on a log scale that is not flagged: the decline looks gentle and steady. Figure built with matplotlib (simulated data).](figures/ch01-log.png)

```python hide
pl = O.fig_log()
pr = F["products"]
assert round(pr[0], 1) == 66.0 and round(pr[-1], 1) == 0.4 and round(pr[0] / pr[-1]) == 147
assert round(pr[0] / np.median(pr), 1) == 7.9 and round(pr[:10].sum() / pr.sum() * 100, 1) == 29.1 and len(pr) == 120
```
<!--output-->
```text
figure: ch01-log.png
```

On the left, we see what is true: a few products dominate (the first brings in \$66.0 thousand, or **7.9 times** the median product), and ten products alone account for **29.1%** of revenue. On the right, the same series on a log scale, with no mention of it, looks like a steady slope: the gaps between products seem modest. What is more, a **bar** on a log scale no longer measures anything: its length depends on the arbitrary place where the axis is cut.

**Who is misled, by what, with what consequence?** *A nontechnical reader*, by a **scale they did not recognize**. *Consequence:* underestimating how concentrated revenue is, and therefore the risk of depending on a few products.

**The fix.** Use the log scale **only** for lines or points (never for bars), **write it** ("log scale") on the axis or in the title, and highlight the tick marks (1, 10, 100) that make it clear that one step is a factor of 10.

### 1.4.11 A checklist before publishing

To finish, here is the list to go through **before sending** a chart. Each row refers to one of this section's pitfalls.

| Pitfall | The question to ask |
|---|---|
| Truncated axis (1.4.1) | Do my bars start at zero? |
| Areas and 3D (1.4.2) | Is the quantity represented by a length, or by an area proportional to the value? |
| Different scales (1.4.3) | If I am comparing, are the axes common? If not, is it written? |
| Dual axis (1.4.4) | Were the two scales chosen with no ulterior motive? Would a scatter plot not be more honest? |
| Cherry-picked period (1.4.5) | Does my chart show at least one full cycle? |
| Percentages without counts (1.4.6) | Is the count visible next to the rate? |
| Suggested correlation (1.4.7) | Does a hidden variable (season, size, price) explain both lines? |
| Nine-slice pie chart (1.4.8) | More than four slices? Then use bars. |
| Simpson (1.4.9) | Does my average mix subgroups that are not comparable? |
| Log scale (1.4.10) | Is it written? Are my bars on a linear scale? |

> ✅ **Key takeaways.** A misleading chart is not a false chart: it is a **true chart that suggests a false conclusion**. For every chart, ask: *who could be misled, by what, with what consequence?* And always prefer the version that shows the counts, the full axis, the whole period, and a like-for-like comparison.

> 📒 **Practice.** Workbook, chapter 1: applications 1.8 and 1.9, exercises 1.9 to 1.14.
