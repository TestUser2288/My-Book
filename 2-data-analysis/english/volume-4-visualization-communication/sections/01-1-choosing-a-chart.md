## 1.1 Choosing the right chart

Before drawing anything, you need to know **what the reader is looking for**: comparing, following a change, seeing a distribution, spotting a relationship, locating a gap. This section gives a method for going from the question to the chart, explains why some forms are easier to read than others (it is a matter of perception, not of taste), shows the same data told in four ways, then reviews the charts you should know and those better avoided.

### 1.1.1 Start from the question, not from the chart

A beginner opens their tool, picks "chart" from the menu, then looks at what the tool suggests. An experienced analyst does the opposite: they first write, in one sentence, **the question the chart must answer**. The type of chart almost always follows.

![Decision tree: each question you ask about the data calls for a family of charts. Diagram drawn with matplotlib.](figures/ch01-decision-tree.png)

```python hide
O.fig_tree()
```
<!--output-->
```text
figure: ch01-decision-tree.png
```

Let us read the tree with three of the owner's questions:

- "Which categories weigh the most in revenue?" This is a **comparison of quantities** between categories: horizontal bars, sorted.
- "Are sales picking up again?" This is a **change over time**: a line.
- "Are the days with a lot of advertising also the days with a lot of sales?" This is a **relationship between two variables**: a scatter plot.

Two charts do not answer the same question, even with the same data. The **first rule** of this chapter fits on one line: *if you cannot write the question, you do not yet know which chart to make*.

> 💡 **Intuition.** The right chart is the one that makes the **useful comparison** immediate. If the question is "which one is the largest?", the chart must place the quantities side by side, on the same baseline. If the question is "how is it changing?", it must connect the points in the order of time. Everything else is decoration.

Before going on, here is a distinction that prevents many mistakes: **exploring** and **explaining** do not call for the same chart. To explore, you make twenty of them, quick and ugly, for yourself alone: that is the work of Volume III. To explain, you choose **one**, and you polish it, because someone else will read it without you. This chapter deals with the second situation.

### 1.1.2 What the eye can do: the hierarchy of encodings

A chart turns numbers into **visual marks**: positions, lengths, angles, areas, colors. But not all marks are equal: experiments in the psychology of perception, repeated over several decades, show that we compare positions along a common scale very **precisely**, lengths quite well, angles less well, areas badly, and color intensities very badly.

![The six revenue figures by category encoded by position, length, angle, area, and color intensity: the same information becomes harder and harder to rank. The categories are in alphabetical order; from the second panel on, only their initial is written. Diagram drawn with matplotlib from 2025 revenue (simulated data).](figures/ch01-encodings.png)

```python hide
O.fig_encodings()
cat, share = F["cat"], F["share_cat"]
assert [round(v) for v in cat.values] == [354, 305, 259, 233, 118, 57]
assert [round(v, 1) for v in share.values] == [26.7, 23.0, 19.5, 17.6, 8.9, 4.3]
```
<!--output-->
```text
figure: ch01-encodings.png
```

In the figure, the same six revenue figures by category (from \$354 thousand for the garden to \$57 thousand for stationery) are shown in five ways. Try to **rank** the six categories from largest to smallest in each panel:

1. **Position** (dots on a common scale): the order is read effortlessly, and so is the gap.
2. **Length** (bars): almost as precise, provided that the bars start from the **same zero**.
3. **Angle** (slices of a pie chart): you can guess the order of the large slices; that of neighboring slices becomes uncertain.
4. **Area** (circles): you know that "it is bigger", not by how much.
5. **Color** (intensity): you can tell light from dark, not six levels.

A small calculation makes the difference concrete. A pie chart translates 100% into 360 degrees: the difference between two neighboring slices comes down to a few degrees.

```python
angle = F["share_cat"] * 3.6                    # 100% = 360 degrees
print(angle.round(0).head(4).to_string())
print("Garden - Home gap:", round(angle.iloc[0] - angle.iloc[1]), "degrees")
```
<!--output-->
```text
category
Garden      96.0
Home        83.0
Décor       70.0
Cookware    63.0
Garden - Home gap: 13 degrees
```

The garden weighs 16% more than the home category (\$354 against \$305 thousand); on the pie chart, that makes a **13-degree** gap between two angles of 96 and 83 degrees. On bars, the 16% gap is that between two lengths, which the eye measures directly.

> ✅ **Key takeaways.** When you have the choice, encode the important information by **position** or **length**, never by area or color alone. Color is there to **distinguish** (categories) or to **highlight** (one element), not to **measure**.

This hierarchy does not forbid anything: a pie chart, a map with circles, or a heatmap have their place. It states **the price to pay**: every time you leave position or length, you lose precision, so you must make up for it with **number labels** or with a simple message.

### 1.1.3 The same dataset, told in four ways

Let us take a single table: the monthly revenue in 2025 of each of the three channels, that is, thirty-six numbers. Four reasonable charts exist, and **each one answers a different question**.

![Monthly revenue in 2025 by channel, told in four ways: grouped bars, lines, stacked areas, heatmap. Figure built with matplotlib (simulated data).](figures/ch01-four-ways.png)

```python hide
O.fig_four_ways()
cd, cy = F["channel_dec"], F["channel_year"]
assert [round(v) for v in (cd["Website"], cd["Shop"], cd["Social"])] == [90, 73, 20] and round(cd.sum()) == 184
assert [round(cy[k] / cy.sum() * 100, 1) for k in ("Website", "Shop", "Social")] == [46.6, 42.3, 11.0]
assert round(cy.sum()) == 1325 and round(cy["Website"]) == 618
pc = O.monthly_revenue(2025, "channel")
assert list(pc.index[pc["Website"] < pc["Shop"]]) == [4, 8]
assert round(F["cat"]["Garden"] / F["cat"]["Home"], 2) == 1.16 and round(F["share_cat"]["Décor"] - F["share_cat"]["Cookware"], 1) == 1.9
assert round(F["share_cat"]["Bath"] / F["share_cat"]["Stationery"], 1) == 2.1
```
<!--output-->
```text
figure: ch01-four-ways.png
```

- **Grouped bars**: "*which channel is the strongest, month by month?*" We compare neighboring heights. In December, the website sells \$90 thousand, the shop \$73 thousand, and social media \$20 thousand. Thirty-six bars is a lot: a month is easy to read, a trend is not.
- **Lines**: "*how does each channel change?*" We follow a shape over time; the website is ahead of the shop almost every month (except in April and August), and its August dip is more pronounced. The lines are **labeled directly** (the name at the end of the line): no legend needed.
- **Stacked areas**: "*what is the total, and what is it made of?*" December's total (\$184 thousand) is read at once. On the other hand, only the bottom layer (the shop) starts from zero: the shape of the middle layer mixes its own changes with those of the layer underneath. This is not the chart for comparing the channels.
- **Heatmap**: "*when are the strong months of each channel?*" It lets you spot them very quickly (December, darker), but gives **no precise number**.

Over the whole year, the website accounts for 46.6% of revenue (\$618 thousand out of \$1,325 thousand), the shop for 42.3%, and social media for 11.0%. None of the four charts says this straight away: it is a **fifth question** (the composition of the year), which calls for yet another form (a single 100% bar, or three sorted bars).

> ⚠️ **Pitfall.** Making **a single** chart that answers every question. There is no such thing: a chart is good for **one** question, and a report contains several. Section 1.2 comes back to this with the requirement of one message per figure.

### 1.1.4 The catalog: eight charts to know

Here are the charts used most often, each introduced by its question, all drawn with the shop's data.

![Eight questions, eight charts: compare, follow over time, show a composition, see a distribution, relate two variables, compare with a target, follow a funnel, locate places. Figure built with matplotlib (simulated data).](figures/ch01-gallery.png)

```python hide
O.fig_gallery()
```
<!--output-->
```text
figure: ch01-gallery.png
```

The table below reviews the eight basic **forms**. It covers five of the panels (the gap to a target and the funnel are bars too; maps have their own section, 3.4) and adds three forms: the box plot, the waterfall, and the heatmap.

| Chart | It answers… | Remember | Pitfall |
|---|---|---|---|
| **Bars** (horizontal if the names are long) | Compare quantities between categories | **Always** start from zero; sort by value, unless there is a natural order (months, ages) | Truncated axis (1.4.1); too many bars |
| **Line** | Follow a change over time | Time is on the horizontal axis, evenly spaced; the vertical axis may start above zero **if you say so** | Connecting points that do not follow one another; too few points |
| **100% stacked bars** | Compare compositions | Put the important share at the bottom; few segments | More than four segments: only the bottom one can still be compared |
| **Histogram** | See the shape of a variable (skewness, extreme values) | Choose the bin width, and state it | An arbitrary width that creates or erases peaks |
| **Box plot** | Compare distributions between groups | Median, quartiles, and extreme values are visible | Hides shapes (two peaks); must be explained to a nontechnical audience |
| **Scatter plot** | See (and compute) the relationship between two variables | One point per unit; optional trend curve | Correlation is not causation (1.4.7) |
| **Waterfall** | Explain how one total leads to another | A single starting total, steps in order, a final total | Too many steps; no reference to the total |
| **Heatmap** | Cross two categories (day × month) | **Sequential** palette, values written in the cells | Badly chosen color ramp (1.3.1) |

Two charts in this catalog deserve a worked example: the waterfall and the heatmap, which beginners know less well.

**The waterfall** explains **how you get from one total to another**. From the gross margin of 2025 (\$417 thousand) to operating income (\$40 thousand), the path is a series of expenses.

![Waterfall: from the gross margin of 2025 (\$417 thousand) to operating income (\$40 thousand), the expenses taken away one by one. Figure built with matplotlib from the simulated income statement.](figures/ch01-waterfall.png)

```python hide
res = O.fig_waterfall()
inc = F["inc"]
ex = ["staff_costs", "rent_utilities", "marketing", "delivery", "bank_fees", "depreciation", "other_costs"]
assert round(inc["gross_margin"]) == 417 and round(inc["operating_income"]) == 40
assert [round(inc[k]) for k in ex] == [141, 65, 73, 32, 20, 23, 24]
assert round(inc["gross_margin"] - inc[ex].sum()) == round(inc["operating_income"])
assert round((inc["staff_costs"] + inc["rent_utilities"] + inc["marketing"]) / inc["gross_margin"] * 100) == 67
assert round(inc["operating_income"] / inc["gross_margin"] * 100, 1) == 9.6
```
<!--output-->
```text
figure: ch01-waterfall.png
```

Without any calculation, we read that staff (\$141 thousand), marketing (\$73 thousand), and rent and utilities (\$65 thousand) together absorb **67%** of the gross margin, and that operating income keeps only 9.6% of it. (If you add up the rounded labels, you get 39 rather than 40: it is a rounding effect, not a mistake.) A table would give the same numbers; the waterfall also gives **their relative weight** and **the order in which they follow one another**. As for its title, it states the conclusion ("absorb two-thirds of the gross margin"), which we will learn to do in 1.2.3.

**The heatmap** crosses two categories, here the day of the week and the month, and represents the number of orders by a color intensity. (Throughout the book, weeks run from Monday to Sunday.)

![Heatmap of the orders of 2025: the day of the week in rows, the month in columns, the number of orders written in each cell. Figure built with matplotlib (simulated data).](figures/ch01-heatmap.png)

```python hide
O.fig_weekly_heatmap()
wk = F["week"]
d_tot, m_tot = wk.sum(axis=1), wk.sum(axis=0)
assert wk.values.sum() == 12946
assert d_tot[5] == 2607 and d_tot[6] == 1212
assert round(d_tot[5] / wk.values.sum() * 100, 1) == 20.1 and round(d_tot[6] / wk.values.sum() * 100, 1) == 9.4
assert wk.loc[5, 12] == 341 and wk.loc[6, 2] == 63 and round(341 / 63, 1) == 5.4
assert round((m_tot[11] + m_tot[12]) / wk.values.sum() * 100) == 26
```
<!--output-->
```text
figure: ch01-heatmap.png
```

Of the 12,946 orders of 2025, Saturdays account for 2,607 (20.1%) and Sundays for 1,212 (9.4%). Two patterns appear at a glance: two **columns** (November and December, 26% of the year's orders) and one **row** (Saturday). The darkest cell (Saturdays in December, 341 orders) is worth **5.4 times** the lightest (Sundays in February, 63). Writing the values in the cells makes up for the low precision of color (1.1.2).

> 🧭 **In practice.** For a heatmap, a **sequential** ramp (from light to dark, a single hue) suits counts; a **diverging** ramp (two hues on either side of a neutral center) suits gaps to a reference (budget, average). Section 1.3.1 shows both.

### 1.1.5 What is better avoided, and why

Some charts are so common that they seem neutral. They all have an alternative that is easier to read.

**The pie chart.** It suits **two or three slices**, one of which is close to a quarter, a half, or three-quarters (angles the eye recognizes), and whose **sum is a whole**. As soon as neighboring slices have to be compared, bars win.

![Pie chart and sorted bars for the same six shares of 2025 revenue by category (Garden 26.7%, Home 23.0%, Décor 19.5%, Cookware 17.6%, Bath 8.9%, Stationery 4.3%). Figure built with matplotlib (simulated data).](figures/ch01-pie.png)

```python hide
O.fig_pie()
assert [round(v, 1) for v in F["share_cat"].values] == [26.7, 23.0, 19.5, 17.6, 8.9, 4.3]
```
<!--output-->
```text
figure: ch01-pie.png
```

On the pie chart, you can guess that Garden is the largest slice and Stationery the smallest. You **cannot see** that Décor (19.5%) is ahead of Cookware (17.6%) by less than two points, nor that Bath weighs about twice as much as Stationery. On the sorted bars, all of this is read effortlessly, and the percentages written on the right spare any guessing.

**The dual axis.** Two lines, one on the left-hand scale, the other on the right-hand scale: the reader believes that the lines "move together", but it is you who chose the two scales. Section 1.4.4 shows how almost any two series can be made to match; instead, draw two charts one above the other (same time axis), or a scatter plot.

**The radar chart (spider chart).** It lines up variables on axes that radiate from a center and connects the values with a polygon. We compare the **areas** of polygons badly, and the order of the axes (which is arbitrary) changes the shape. A series of small bars, one per variable, answers the same question with much better precision.

**3D and shadow effects.** A bar in perspective hides those behind it, distorts heights depending on the viewing angle, and adds a **third dimension that carries no information**. There is no case in which the 3D version reads better than the flat one; it only adds clutter and opportunities to mislead (1.4.2).

**The donut and the speedometer gauge.** These are hollowed-out pie charts or half pie charts: to save space, they add the loss of precision of area to that of angle. For **a single** metric compared with a target, a large number, together with its gap to the target, is easier to read.

> ⚠️ **Pitfall.** Choosing a form "because it looks modern" or "because the software suggests it first". If a form needs an explanation before it can be read, it costs your reader the time you wanted to save them.

### 1.1.6 A method in five questions

To choose, ask these five questions in order:

1. **What is the reader's question**, in one sentence? (Compare? Follow? Break down? Relate? Measure a gap?)
2. **What decision will follow?** If none, perhaps you need a number, not a chart.
3. **How many values?** Two to fifteen categories: bars. About ten dates or more: a line. Thousands of points: a scatter plot or a histogram.
4. **What precision is needed?** A fine comparison requires position or length; a rough overview tolerates color.
5. **In what context will it be read?** An office screen, a meeting room, a sheet printed in black and white? This changes the size, the colors, and the amount of information (1.2.6 and 1.3).

> ✅ **Key takeaways.** The form follows from the **question**, the precision from the **hierarchy of encodings**, the restraint from the **reader**. When two forms are equally good, take the one that needs the least explanation.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercises 1.1 to 1.3.
