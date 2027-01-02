# Chapter 3: Visualization with Python

> "A chart you cannot redo is only a picture; a chart you can redo is an analysis."

The owner writes to you one Monday morning: "*Can you make me the chart of sales by channel for Thursday's meeting? In readable colors, with the numbers on the bars. And if you can, let me click on it to see the details.*" Three requests in one breath: a chart that is **right**, a chart that is **readable**, a chart that is **interactive**. Chapters 1 and 2 laid down the principles (which type of chart, which layout, which dashboard); this one teaches you to **build them with code**.

Why code rather than a point-and-click tool? For a reason we have already met throughout the series: **reproducibility**. A chart built with the mouse is rebuilt with the mouse, with the same slips; a chart built by a script is rebuilt with one command, the following month, on the new data, and you can **test** that it really shows the numbers it claims to show. This is also why, in this chapter, **the code is the subject**: the blocks stay short, but you will see almost all of them.

## The path through this chapter

- **3.1 matplotlib and seaborn**: the anatomy of a figure, the basic charts (bars, lines, scatter plots, histograms), direct labels, small multiples, the book's own theme, then seaborn for statistical charts; the same figure in R with ggplot2 to compare the syntaxes.
- **3.2 plotly and interactive charts**: hover, zoom, filtering through the legend; real screenshots of interactive figures; when interactivity helps, and when it gets in the way.
- ➕ **3.3 Dashboards with Dash, Streamlit, and Shiny**: the same mini-dashboard written in three free tools, tested, photographed.
- ➕ **3.4 Maps and geospatial visualization**: proportional circles and polygons on a **fictional** plane, normalizing per inhabitant, knowing when a map is useless.

## The chapter's data

The same shop data as in the previous volumes (sales by order line, customers, daily activity, web sessions, deliveries), plus a file of **fictional cities** with coordinates on an imaginary plane (`cities.csv`): no map of the real world is used. All the data are **simulated**.

> 🧭 **In practice.** The figures in this chapter are produced by the code you read. The screenshots of interactive tools (plotly, Dash, Streamlit, Shiny) are **real screenshots** of these **free** tools, run on the machine that wrote the book; no interface of any commercial software is reproduced.

```python
import sys
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import style, tools_ch03 as O
style.setup()                       # the book's own theme (see 3.1.6)
x = O.sales()                       # one row per order line: amount, date, channel, customer, category
print(len(x), "order lines |", x["order_date"].min().date(), "->", x["order_date"].max().date())
```
<!--output-->
```text
83905 order lines | 2023-01-01 -> 2025-12-31
```


## 3.1 matplotlib and seaborn

**matplotlib** is Python's basic drawing library: many others (seaborn, pandas, scikit-learn) use it behind the scenes. It is a little wordy, but it gives you control over **every** element of a figure, and that control is what separates a default chart from a chart that gets a message across.

### 3.1.1 Three layers, and the anatomy of a figure

Every statistical chart, whatever the tool, can be described in **three layers**. The **data** (a table), the **aesthetics** (which column goes to which visual attribute: horizontal position, height, color, size), and the **geometry** (the shape drawn: bars, lines, points). Take a bar chart of revenue by channel: the table is "one channel and one revenue per row", the aesthetics are "channel on the x-axis, revenue as height, color by channel", and the geometry is "one bar per row".


![The three layers of a chart. Diagram drawn with matplotlib.](figures/ch03-three-layers.png)

This grammar is explicit in ggplot2 (see 3.1.9); it is implicit in matplotlib, where you **draw** step by step. You therefore need the vocabulary of what you are drawing.


![Anatomy of a matplotlib figure. Diagram drawn with matplotlib.](figures/ch03-anatomy.png)

A **Figure** is the whole image; it contains one or more **Axes**, that is, drawing areas with their title and their two **Axis** objects (the horizontal axis and the vertical axis, with ticks and labels). Everything drawn there (a line, a bar, a piece of text, the legend) is an **Artist**. Almost every move in this chapter is "take the Axes and tell it what to draw", and the good habit is the **object-oriented interface**: you create `fig, ax = plt.subplots()`, then you write `ax.bar(…)`, `ax.set_title(…)`. (The older interface, `plt.bar(…)`, acts on an implicit "current Axes": it is enough for a quick try, and becomes confusing as soon as there are two charts.)

Here is the chart the owner asked for, **with no settings at all**: 2025 revenue by channel.

```python
rev = x[x["year"] == 2025].groupby("channel")["amount"].sum() / 1000
fig, ax = plt.subplots()
ax.bar(rev.index, rev.values)
O.save(fig, "ch03-bars-default.png")
print(rev.round(1).to_dict())
```
<!--output-->
```text
figure: ch03-bars-default.png
{'Shop': 561.0, 'Social': 146.1, 'Website': 617.7}
```

![The default chart: correct, but it says nothing.](figures/ch03-bars-default.png)

This chart is **accurate**, and that is all we can say for it: no title, no numbers, bars all the same color in alphabetical order, tick marks in thousands of dollars with no unit, and a grid that adds nothing. The reader has to hunt for the message; we are going to hand it over.

### 3.1.2 From the default chart to a chart that says something

We apply five touches, each one justified in chapter 1: **order** the bars (from largest to smallest, unless there is a natural order), **label the bars directly** rather than forcing people to read the axis, **remove** what serves no purpose (vertical axis, grid, frame), **color with a purpose** (one color per channel, the same throughout the document), and **put the message in the title**, not a description.

```python
rev = x[x["year"] == 2025].groupby("channel")["amount"].sum().sort_values(ascending=False) / 1000
fig, ax = plt.subplots(figsize=(5.6, 3.2))
bars = ax.bar(rev.index, rev.values, color=[O.COLORS[c] for c in rev.index], width=0.62)
ax.bar_label(bars, labels=[f"${v:,.0f}k" for v in rev.values], padding=3, color=style.INK)
ax.set(ylim=(0, rev.max() * 1.15), yticks=[])
ax.grid(False)
ax.spines["left"].set_visible(False)
share = rev[["Website", "Shop"]].sum() / rev.sum() * 100
ax.set_title(f"The Website and the Shop bring in {share:.0f}% of 2025 revenue", loc="left", fontweight="bold")
O.save(fig, "ch03-bars-final.png")
print({c: f"{v:,.0f}" for c, v in rev.items()}, "|", f"{share:.1f}%")
```
<!--output-->
```text
figure: ch03-bars-final.png
{'Website': '618', 'Shop': '561', 'Social': '146'} | 89.0%
```

![The same chart after the five touches: the message is in the title, the numbers are on the bars.](figures/ch03-bars-final.png)

The percentage in the title is not typed by hand: it is **computed** (`share`). When the script is rerun on next month's sales, the number stays right. That is the advantage of code, and it is also a pitfall: the words around the number ("the Website and the Shop") are fixed, and an automatic title must never say something false when the data change. So we test it (see 3.1.8). The vertical axis is gone because each bar carries its number; **do not remove** an axis when the numbers are not written somewhere else.

> ⚠️ **Pitfall.** Bars must **start at zero**: their length represents the value. Cutting the vertical axis short (for example, starting it at 500) makes the Website's bar look almost twice as tall as the Shop's, when the real gap is 10%; section 1.4 shows this pitfall in detail. For a line, on the other hand, you may tighten the axis: we read a position, not a length.

### 3.1.3 Lines: time series

To show a change over time, we switch to a **line**. Good practice is to **drop the legend** and write the name of each series **at the end of its line** (direct labeling): the eye no longer has to shuttle between the line and a box of colors.

```python
m = x.groupby(["month", "channel"])["amount"].sum().unstack()[O.CHANNELS] / 1000
t = m.index.to_timestamp()
fig, ax = plt.subplots(figsize=(7.0, 3.4))
for channel in O.CHANNELS:
    ax.plot(t, m[channel], color=O.COLORS[channel])
    ax.text(t[-1] + pd.Timedelta(days=12), m[channel].iloc[-1], channel,
            color=O.COLORS[channel], va="center", fontweight="bold")
ax.set_xlim(t[0], t[-1] + pd.Timedelta(days=95)); ax.set_ylabel("$ thousand per month")
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
ax.annotate("December 2025: the three-year high", xy=(t[-1], m["Website"].iloc[-1]), xytext=(t[-3], 84),
            ha="right", arrowprops=dict(arrowstyle="->", color=style.MUTED))
ax.set_title("In 2025, the Website overtakes the Shop", loc="left", fontweight="bold")
O.save(fig, "ch03-monthly-series.png")
ahead = m["Website"] > m["Shop"]
print("peak:", m.sum(axis=1).idxmax(), "|", f"${m.sum(axis=1).max():,.0f}k")
print("months with the Website ahead of the Shop:", ahead.groupby(ahead.index.year).sum().to_dict())
```
<!--output-->
```text
figure: ch03-monthly-series.png
peak: 2025-12 | $184k
months with the Website ahead of the Shop: {2023: 0, 2024: 3, 2025: 10}
```

![Monthly revenue by channel: direct labels, one annotation on the key fact.](figures/ch03-monthly-series.png)

At a glance we see the **seasonality** (a peak at the end of every year), the growth of the Website (from \$422,000 in 2023 to \$618,000 in 2025), and the Website overtaking the Shop: never ahead in 2023, ahead in three months of 2024, then in ten months out of twelve in 2025. The annotation (`ax.annotate`) points to the one fact we want to draw the eye to: **one annotation per chart is enough**; ten annotations drown the message.

### 3.1.4 Histograms and scatter plots

The **histogram** shows the shape of a distribution (Volume I, section 1.1); the **scatter plot** shows the relationship between two variables. The order values of 2025 are **skewed**: we first show them on a linear scale, then on a **logarithmic** scale, which spreads out the small values and makes the shape easier to read.

```python
order_value = x[x["year"] == 2025].groupby("order_id")["amount"].sum()
fig, (g, d) = plt.subplots(1, 2, figsize=(7.6, 3))
g.hist(order_value, bins=np.arange(0, 700, 20), color=style.BLUE)
log_bins = np.logspace(np.log10(order_value.min()), np.log10(order_value.max()), 30)
d.hist(order_value, bins=log_bins, color=style.BLUE)
d.set_xscale("log")
for ax_, title in ((g, "linear scale"), (d, "logarithmic scale")):
    ax_.axvline(order_value.median(), color=style.ORANGE); ax_.set_title(title); ax_.set_xlabel("order value ($)")
g.set_ylabel("orders")
g.text(order_value.median() + 10, g.get_ylim()[1] * 0.9, f"median ${order_value.median():.0f}", color=style.ORANGE)
O.save(fig, "ch03-histograms.png")
print(len(order_value), "orders | mean", round(order_value.mean(), 1), "| median", round(order_value.median(), 1),
      "| maximum", round(order_value.max()), "| beyond $680:", int((order_value > 680).sum()))
```
<!--output-->
```text
figure: ch03-histograms.png
12946 orders | mean 102.3 | median 81.6 | maximum 988 | beyond $680: 9
```

![The order values of 2025. On the left, on a linear scale, a long tail stretches to the right; on the right, on a log scale, the shape is almost symmetric.](figures/ch03-histograms.png)

The median (\$82) is well below the mean (\$102): the distribution is stretched toward the large orders. On the log scale the shape becomes almost symmetric, which is what we expect of amounts that come from **multiplying** factors (a price, a quantity, a discount) rather than adding them. The choice of scale is an analyst's decision, and we **say** which one we made. We also say what is missing: the bins on the left stop at \$680, so the 9 largest orders are off that chart.

The scatter plot, for its part, lets us see a relationship without assuming it. Here is daily advertising spend against the number of orders, with promotion days set apart.

```python
j = O.days(); j25 = j[j["year"] == 2025]
fig, ax = plt.subplots(figsize=(5.6, 3.4))
for promo, color, name in ((0, style.MUTED, "ordinary day"), (1, style.ORANGE, "promotion day")):
    d_ = j25[j25["promo_active"] == promo]
    ax.scatter(d_["ad_spend"], d_["order_count"], s=14, alpha=0.6, color=color, label=name)
ax.set(xlabel="advertising spend of the day ($)", ylabel="orders of the day")
ax.legend(loc="upper left", fontsize=8)
ax.set_title("More advertising, more orders: a link, not a proof", loc="left", fontweight="bold")
O.save(fig, "ch03-scatter.png")
print("correlation:", round(j25["ad_spend"].corr(j25["order_count"]), 2))
```
<!--output-->
```text
figure: ch03-scatter.png
correlation: 0.54
```

![Advertising spend and orders, day by day in 2025: a clear link, which is not a cause (Volume III, chapter 2).](figures/ch03-scatter.png)

The correlation is 0.54: spend and orders rise together. A chart **shows**, it does not **prove**: we know (Volume III, section 2.3) that the season pushes both of them up. A transparency (`alpha`) of 0.6 keeps the points from hiding one another when there are many of them.

### 3.1.5 Small multiples

When you want to compare several groups, **several small identical charts** beat one crowded chart: this is the principle of **small multiples**. With matplotlib, it is `plt.subplots(1, 3)`, and the argument that matters is `sharey=True`: all the charts share the **same vertical scale**, so their heights can be compared.

```python
fig, axes = plt.subplots(1, 3, figsize=(8, 2.7), sharey=True)
for ax, channel in zip(axes, O.CHANNELS):
    ax.plot(t, m[channel], color=O.COLORS[channel])
    ax.set_title(channel, loc="left", color=O.COLORS[channel], fontweight="bold")
    ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
axes[0].set_ylabel("$ thousand per month")
O.save(fig, "ch03-small-multiples.png")
print("monthly maximum ($ thousand):", {c: round(m[c].max()) for c in O.CHANNELS})
```
<!--output-->
```text
figure: ch03-small-multiples.png
monthly maximum ($ thousand): {'Shop': 81, 'Website': 90, 'Social': 20}
```

![One small chart per channel, on the same vertical scale: the Social channel is small, and you can see it.](figures/ch03-small-multiples.png)

With `sharey=True`, the Social channel looks **small**, which it is (a maximum of \$20,000 a month, against \$90,000 for the Website). Without this argument, each chart would be stretched over the full height and the Social channel would seem as important as the others. Whether to **share the scale or not** is a choice of meaning: share it to compare orders of magnitude, free it to compare **shapes**.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 and 3.2, exercises 3.1 to 3.4.

### 3.1.6 The book's own theme

The touches above would be tedious to repeat in every script. We store them in a **theme**: a set of settings applied once (`style.setup()`), which fixes the fonts, the sizes, the background, the quiet grid, the removal of useless frames and, above all, a fixed **palette**. Here is the core of the `style.py` file used throughout the book.

```python
plt.rcParams.update({
    "axes.spines.top": False, "axes.spines.right": False,      # no useless frame
    "axes.grid": True, "grid.color": style.GRID,               # quiet grid
    "axes.titlesize": 11, "font.size": 10,                     # readable sizes
    "legend.frameon": False,
    "figure.facecolor": style.SURFACE, "savefig.dpi": 200,
})
print({n: getattr(style, n) for n in ("BLUE", "ORANGE", "AQUA", "VIOLET", "RED")})
```
<!--output-->
```text
{'BLUE': '#2a78d6', 'ORANGE': '#eb6834', 'AQUA': '#1baf7a', 'VIOLET': '#4a3aa7', 'RED': '#e34948'}
```

A palette is a **design choice**: five distinct colors, in a fixed order, and the **same color for the same thing** throughout the document (the Website is always orange). It must also be **measured**: the contrast ratio between a color and the background (the formula comes from the web accessibility guidelines, WCAG, which ask for at least 3 for a graphical element).

```python
def luminance(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

names = ("BLUE", "ORANGE", "AQUA", "RED", "VIOLET", "GRID")
print({n: round(contrast(getattr(style, n), style.SURFACE), 1) for n in names})
```
<!--output-->
```text
{'BLUE': 4.3, 'ORANGE': 3.1, 'AQUA': 2.7, 'RED': 3.9, 'VIOLET': 8.3, 'GRID': 1.3}
```

Violet (8.3), blue (4.3), red (3.9), and orange (3.1) pass the threshold of 3; **aqua** (2.7) stays below it: you must **never** rely on it alone. In our charts, aqua always comes with a **name** (a direct label): color is never the only information. This accessibility rule is developed in chapter 1 (section 1.3). The grid, on purpose, has a contrast of 1.3: it should be **barely visible**.

**Saving** a figure means choosing the **format** and the **resolution**. A chart for a document or a slide is saved as an **image** (PNG) at 200 dots per inch (print shops often ask for 300), or as a **vector file** (SVG, PDF), which stays sharp at any size and is light for a simple chart.

```python
import os, tempfile
folder = O.temp_folder()
sizes = {}
for ext in ("png", "svg", "pdf"):
    path = os.path.join(folder, "default." + ext)
    O.default_bars(x).savefig(path, dpi=200)
    sizes[ext] = os.path.getsize(path) // 1024
print("size in KB:", sizes)
O.delete_folder(folder)
```
<!--output-->
```text
size in KB: {'png': 22, 'svg': 19, 'pdf': 9}
```

For this simple chart, the vector files are lighter than the image. They are **heavier** for a cloud of 100,000 points (each point is an object): in that case we rasterize (`rasterized=True`). The rule of thumb: **vector for charts with few elements, PNG for dense scatter plots and for tools that do not accept vector files**. The size of the figure (`figsize`, in inches) must match the space it is meant for: a figure 5.6 inches wide fits the text width of a report without being shrunk, and the text stays at the size you wanted.

### 3.1.7 seaborn: statistical charts

**seaborn** is built on matplotlib. In one line, it provides **statistical** charts (distributions by group, heatmaps, scatter plots with a trend line), and it takes care of the aggregations. It returns objects that give access to matplotlib's own: you can then touch them up with `ax.set_title` as before.

Here are the order values by channel, as a **box plot** (median, quartiles, extreme values):

```python
p25 = x[x["year"] == 2025].groupby(["order_id", "channel"], as_index=False)["amount"].sum()
g = sns.catplot(data=p25, x="channel", y="amount", order=O.CHANNELS, kind="box", hue="channel",
                palette=O.COLORS, height=3.2, aspect=1.5, fliersize=2)
g.set_axis_labels("", "order value ($)")
g.figure.subplots_adjust(top=0.86)
g.figure.suptitle("Order values look alike from one channel to the next", x=0.02, ha="left", fontweight="bold")
O.save(g.figure, "ch03-seaborn-order-values.png")
print(p25.groupby("channel")["amount"].median().round(1).reindex(O.CHANNELS).to_dict())
```
<!--output-->
```text
figure: ch03-seaborn-order-values.png
{'Shop': 82.0, 'Website': 81.2, 'Social': 81.2}
```

![Distribution of order values by channel (seaborn, box plots).](figures/ch03-seaborn-order-values.png)

The three boxes are almost identical: the medians run from \$81 to \$82. Without the chart, we might have believed that people spend more per order on the Website; with it, we see that order values **hardly differ** between channels (the difference lies in the **number** of orders). The **heatmap** (`heatmap`) shows two categorical variables and one value: here, the average number of orders per day by month and day of the week.

```python
pivot = j25.pivot_table(index="month", columns="weekday", values="order_count", aggfunc="mean")
fig, ax = plt.subplots(figsize=(6.2, 4))
sns.heatmap(pivot, annot=True, fmt=".0f", cmap=style.SEQ, cbar=False, linewidths=0.5, ax=ax)
ax.set_xticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], rotation=0)
ax.set(xlabel="", ylabel="month"); ax.tick_params(axis="y", rotation=0); ax.grid(False)
ax.set_title("Saturdays and December stand out (orders per day, 2025)", loc="left", fontweight="bold", fontsize=10)
O.save(fig, "ch03-seaborn-heatmap.png")
print("Saturday in December:", round(pivot.loc[12, 6]), "| Sunday in January:", round(pivot.loc[1, 7]))
```
<!--output-->
```text
figure: ch03-seaborn-heatmap.png
Saturday in December: 85 | Sunday in January: 20
```

![Average orders per day by month and day of the week (heatmap).](figures/ch03-seaborn-heatmap.png)

A Saturday in December has 85 orders on average, a Sunday in January 20: more than four times as many. A heatmap is a good tool for **crossed patterns** (season × week), provided you **write the values** in the cells (`annot=True`) and use a **sequential** color scale (from light to dark), not a rainbow.

There remains a subtlety that seaborn is discreet about: several of its charts **add confidence intervals by default** (a band around a line in `lineplot`, an error bar on a bar in `barplot`). This interval describes the uncertainty about the **mean**, computed by resampling the observations; it **assumes** that the observations are **independent**, and it does not describe the **spread** of the values.

```python
dec = j[j["month"] == 12]["order_count"]
se = dec.std() / np.sqrt(len(dec))
print("December, 3 years:", len(dec), "days | mean", round(dec.mean(), 1), "| standard deviation of the days",
      round(dec.std(), 1), "| standard error of the mean", round(se, 2))
print("confidence interval of the mean: %.1f to %.1f | observed days: %d to %d"
      % (dec.mean() - 1.96 * se, dec.mean() + 1.96 * se, dec.min(), dec.max()))
```
<!--output-->
```text
December, 3 years: 93 days | mean 55.9 | standard deviation of the days 13.9 | standard error of the mean 1.44
confidence interval of the mean: 53.1 to 58.8 | observed days: 31 to 97
```

The December mean is known to within about **±3 orders** (from 53 to 59), whereas individual days run from 31 to 97. A reader who takes the band for the **range of the days** is wrong by a factor of about ten. When the chart must show variability, show the **days** (box plot, scatter plot); when it must show the precision of a mean, show the interval **and say so in the caption**.

### 3.1.8 Reproducibility: a figure is a function

A chart script becomes reliable when you wrap it in a **function that receives the data and returns the figure**, without reading a file or changing any global state. You can then rerun it on other data and **test** it.

```python
def figure_sales_by_channel(data, year):
    rev = data[data["year"] == year].groupby("channel")["amount"].sum().sort_values(ascending=False) / 1000
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    bars = ax.bar(rev.index, rev.values, color=[O.COLORS[c] for c in rev.index], width=0.62)
    ax.bar_label(bars, labels=[f"${v:,.0f}k" for v in rev.values], padding=3)
    ax.set(ylim=(0, rev.max() * 1.15), yticks=[]); ax.grid(False)
    return fig

for year in (2024, 2025):
    fig = figure_sales_by_channel(x, year)
    heights = [b.get_height() for b in fig.axes[0].patches]
    expected = x[x["year"] == year].groupby("channel")["amount"].sum().sort_values(ascending=False) / 1000
    print(year, "| bar heights:", [round(float(h), 1) for h in heights],
          "| equal to the table:", np.allclose(heights, expected.values))
    plt.close(fig)
```
<!--output-->
```text
2024 | bar heights: [558.1, 502.5, 128.8] | equal to the table: True
2025 | bar heights: [617.7, 561.0, 146.1] | equal to the table: True
```

We do not test the **pixels** (they change from one version to the next) but the **data drawn**: the heights of the bars, the values of the lines (`ax.lines[0].get_ydata()`), the text of the title. This test catches the most serious error a chart can have, the one nobody sees: a bar showing a number other than the one in the table. Two more rules of reproducibility: **fix the seeds** when the chart contains randomness (a scatter plot jittered at random so that points do not pile up, `rng = np.random.default_rng(0)`), and **let the script save the figure**, never a screenshot.

> ✅ **Key takeaways.** A matplotlib figure is a `Figure` that contains `Axes`; you build it up with five touches (order, direct labels, removing the superfluous, color with a purpose, a title that states the message), you store the settings in a theme, and you wrap each chart in a function that can be tested.

### 3.1.9 The same figure in R with ggplot2

R and ggplot2 express the three layers of 3.1.1 **explicitly**. Here is the same chart: the data (`rev`), the aesthetics (`aes`), the geometry (`geom_col`), then the touches. The figure saved is R's, not Python's.

```r
library(ggplot2); library(dplyr, warn.conflicts = FALSE)
folder <- Sys.getenv("DATA")
l <- read.csv(file.path(folder, "order_lines.csv")); o <- read.csv(file.path(folder, "orders.csv"))
rev <- inner_join(l, o, by = "order_id") |> filter(substr(order_date, 1, 4) == "2025") |>
  group_by(channel) |> summarise(revenue = sum(amount) / 1000)
p <- ggplot(rev, aes(reorder(channel, -revenue), revenue, fill = channel)) + geom_col(width = 0.62) +
  geom_text(aes(label = paste0("$", format(round(revenue), big.mark = ","), "k")), vjust = -0.5) +
  scale_fill_manual(values = c(Shop = "#2a78d6", Website = "#eb6834", Social = "#1baf7a")) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.12))) +
  labs(x = NULL, y = NULL, title = "The Website and the Shop bring in 89% of 2025 revenue") +
  theme_minimal() +
  theme(legend.position = "none", axis.text.y = element_blank(), panel.grid = element_blank(),
        plot.title = element_text(face = "bold", size = 10), plot.title.position = "plot")
ggsave(file.path(dirname(folder), "figures", "ch03-ggplot-bars.png"), p,
       width = 6.2, height = 3.2, dpi = 200, bg = "white")
print(as.data.frame(rev |> mutate(revenue = round(revenue, 1))))
```
<!--output-->
```text
  channel revenue
1    Shop   561.0
2  Social   146.1
3 Website   617.7
```

![The same chart with ggplot2: same data, same colors, layered syntax.](figures/ch03-ggplot-bars.png)

Both figures say the same thing. The difference lies in the **way of thinking**: ggplot2 **describes** the chart (you add layers with `+`), matplotlib **draws** it (you give orders to an Axes). The following table puts the equivalent moves side by side.

| Move | matplotlib / seaborn | ggplot2 |
|----------------------|------------------------------|------------------------------|
| Bars | `ax.bar(x, y)` | `geom_col()` |
| Scatter plot | `ax.scatter(x, y)` | `geom_point()` |
| Line | `ax.plot(x, y)` | `geom_line()` |
| Histogram | `ax.hist(v, bins=…)` | `geom_histogram(bins = …)` |
| Color by a column | `color=[…]`, `hue=` (seaborn) | `aes(fill = channel)` |
| Small multiples | `plt.subplots(1, 3)`; `sns.relplot(col=…)` | `facet_wrap(~ channel)` |
| Title, labels | `ax.set_title`, `ax.set(xlabel=…)` | `labs(title = …, x = …)` |
| Theme | `plt.rcParams`, `style.setup()` | `theme_minimal()`, `theme(…)` |
| Save | `fig.savefig(…, dpi=…)` | `ggsave(…, dpi = …)` |

### 3.1.10 ➕ The other chart libraries

matplotlib and seaborn are not the only options, and it is useful to know a few others, if only to recognize their code. We do not run them here (they are not part of the book's environment); **check** their features **in the documentation of your version**.

- **plotnine** brings ggplot2's grammar of graphics to Python: you write `ggplot(data, aes(...)) + geom_col()`, as in 3.1.9. It is the natural choice for anyone coming from R.
- **Altair** is **declarative**: you describe the link between columns and visual attributes, and the library produces a specification (in JSON format, from the Vega-Lite family) that the browser draws. Charts become interactive with very little code, and the specification is a text that can be put under version control.
- **Bokeh** produces interactive web pages, like plotly, with an emphasis on large volumes of data and on server applications.

Three questions settle the choice: **the medium** (static image or web page), **the team** (which syntax does it know?), and **the control** you need (matplotlib remains the finest). Whatever the library, the rules of chapters 1 and 2 do not change: a tool chooses neither the message nor the right type of chart.

> ⚠️ **Pitfall: figures pile up.** matplotlib keeps every figure created with `plt.subplots` in memory until you close it (`plt.close(fig)`). A script that produces hundreds of them (one chart per customer, for example) without closing them triggers a warning, and ends up filling the memory. The functions of this chapter that save a figure close it afterward; take up the same habit.

> 📒 **Practice.** Workbook, chapter 3: applications 3.3 to 3.5, exercises 3.5 to 3.9.


## 3.2 plotly and interactive charts

An **interactive** chart reacts to the mouse: a tooltip appears on hover, you can zoom, you can hide a series by clicking on its legend entry. For the owner who wanted to "click to see the details", it is the natural answer, and **plotly** is one of the most widely used free libraries for it. Its figures are web pages: they open in a browser, fit into a dashboard (section 3.3), and can be sent as an attachment. In this printed book, you cannot click: the figures in this section are therefore **real screenshots** (headless browser) of **real** plotly pages, with the simulated gesture (hover, click) given in the caption.

### 3.2.1 Two levels: plotly express and graph_objects

plotly is used at two levels. **plotly express** (`px`) makes a complete figure in one line from a table, a little like seaborn. **graph_objects** (`go`) builds the figure piece by piece, like matplotlib, and lets you adjust everything. We start with `px`, and go down to `go` when we need a precise customization.

```python
import os
import plotly.express as px
import plotly.graph_objects as go
rev = x[x["year"] == 2025].groupby("channel", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
f1 = px.bar(rev, x="channel", y="amount", color="channel", color_discrete_map=O.COLORS)
f2 = go.Figure(go.Bar(x=rev["channel"], y=rev["amount"], marker_color=[O.COLORS[c] for c in rev["channel"]]))
print(type(f1).__name__, "|", len(f1.data), "series for px,", len(f2.data), "for go |", sorted(f2.to_dict()))
print("same heights:", sorted(float(v) for s in f1.data for v in s.y) == sorted(float(v) for v in f2.data[0].y))
```
<!--output-->
```text
Figure | 3 series for px, 1 for go | ['data', 'layout']
same heights: True
```

A plotly figure is a plain **data structure**: series (`data`, which plotly calls *traces*) and a layout (`layout`), which you can display, modify, or convert to JSON text. This is what allows the web page to redraw it at every gesture. Note that `px` creates **one series per value of the color column** (here three series of one bar), while our `go` figure has a single series of three bars: the visible result is the same, the internal structure is not.

### 3.2.2 Hover, zoom, legend: interactivity in three gestures

Here is the chart of sales by channel, made interactive and dressed in a **plain template** (`simple_white`). The important point is the text of the tooltip (`hovertemplate`): it says **exactly** what we want to read, with its unit, instead of the technical default text.

```python
folder = O.temp_folder()
fig = px.bar(rev, x="channel", y="amount", color="channel", color_discrete_map=O.COLORS, template="simple_white")
fig.update_traces(hovertemplate="<b>%{x}</b><br>$%{y:,.0f} in 2025<extra></extra>")
fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title="$", title="2025 revenue by channel: hover over a bar")
bars_page = os.path.join(folder, "bars.html")
fig.write_html(bars_page, include_plotlyjs=True)
print("standalone HTML page:", round(os.path.getsize(bars_page) / 1e6, 1), "MB")
O.capture_html(bars_page, os.path.join(O.FIG, "ch03-plotly-bars.png"), 900, 460, hover=".bars .point >> nth=1")
```
<!--output-->
```text
standalone HTML page: 4.8 MB
existing screenshot: ch03-plotly-bars.png
```

![Real screenshot of a plotly figure: hovering over the Shop's bar displays a tooltip; the toolbar (camera, zoom, pan, selection, reset) is at the top right.](figures/ch03-plotly-bars.png)

The HTML file weighs several megabytes because it **embeds the library** (`include_plotlyjs=True`): it works **offline**, which is what you want for something sent by email; with `include_plotlyjs="cdn"`, it weighs only about ten kilobytes but needs a connection to load the library. For a time series, two settings change everything: the **unified hover mode** (`hovermode="x unified"`), which shows all the series of the same month in a single tooltip, and the **range slider** (`rangeslider`), which lets you zoom in on a period.

```python
by_month = x.groupby([x["month"].dt.to_timestamp().rename("month"), "channel"], as_index=False)["amount"].sum()
fig = px.line(by_month, x="month", y="amount", color="channel", color_discrete_map=O.COLORS, template="simple_white")
fig.update_traces(hovertemplate="$%{y:,.0f}")
fig.update_xaxes(rangeslider_visible=True, tickformat="%b %Y")
fig.update_layout(hovermode="x unified", yaxis_title="$ per month", xaxis_title=None, legend_title=None,
                  title="Monthly revenue by channel")
series_page = os.path.join(folder, "series.html")
fig.write_html(series_page, include_plotlyjs=True)
O.capture_html(series_page, os.path.join(O.FIG, "ch03-plotly-hover.png"), 1000, 520, hover=(0.78, 0.3))
print("series:", [t.name for t in fig.data])
```
<!--output-->
```text
existing screenshot: ch03-plotly-hover.png
series: ['Shop', 'Social', 'Website']
```

![Real screenshot: unified hover over one month (all three channels in one tooltip) and range slider under the chart.](figures/ch03-plotly-hover.png)

The other two gestures are simulated in the same way: a **click on a name in the legend** hides that series (here we take out the Website to look closely at the Shop and Social), and a **drag** across the chart selects an area to enlarge.

```python
O.capture_html(series_page, os.path.join(O.FIG, "ch03-plotly-zoom.png"), 1000, 520,
               click=['.legend .traces:has-text("Website")'], drag=[(0.62, 0.5, 0.9, 0.5)])
print("screenshots of this section:", sorted(f for f in os.listdir(O.FIG) if f.startswith("ch03-plotly")))
```
<!--output-->
```text
existing screenshot: ch03-plotly-zoom.png
screenshots of this section: ['ch03-plotly-bars.png', 'ch03-plotly-hover.png', 'ch03-plotly-zoom.png']
```

![Real screenshot: legend entry clicked (series hidden) and area enlarged by dragging.](figures/ch03-plotly-zoom.png)

### 3.2.3 When interactivity helps, and when it gets in the way

Interactivity **helps** when the reader has to **explore**: many points or series, details on demand (the exact amount of a month), filters they choose themselves. It serves a dashboard consulted every week well (chapter 2). It **gets in the way** in four cases.

1. **The medium is static.** A printed report, a PDF, a slide: hovering does not exist. A figure meant for these media must **stand on its own**: direct labels, the key fact annotated, a title that states the message, as in 3.1.
2. **The message must not have to be found.** If the important fact appears only on hover, most readers will never see it. The essential information is **visible without any gesture**; interactivity adds only the **detail**.
3. **Accessibility.** By default, a tooltip cannot be reached from the keyboard or with a screen reader, and on a phone, which has no mouse, it takes a precise tap. Back up the interactivity with a **table** or an **alternative text** that gives the message.
4. **Reproducibility.** An interactive page is hard to archive and to cite; **keep an image** of what was shown at the meeting.

> ⚠️ **Pitfall.** An interactive figure **charms**: it gives the impression of an in-depth analysis. But adding hover and zoom improves neither the question nor the accuracy of the number. A good static chart beats a bad interactive one.

### 3.2.4 plotly or matplotlib?

The choice is not about quality but about **use**. The table sums up what we have seen.

| | matplotlib / seaborn | plotly |
|----------------------|----------------------|----------------------|
| Main output | static image (PNG, SVG, PDF) | interactive web page (HTML) |
| Printed report, PDF, slide | **yes** | no (you need a static export) |
| Exploration, dashboard | possible, not comfortable | **yes** |
| Control of details | **very fine** | good, through `update_layout` |
| File size | a few dozen KB | several MB (embedded library) |
| Keyboard and screen reader accessibility | image + alternative text | needs care (accompanying table) |
| Keeping a record of a meeting | **very good** (one image) | more fragile (a page to archive) |

A common practice: **explore** with plotly, **deliver** a matplotlib image or a screenshot. In both cases, the discipline is the same: a title that states the message, units, color with a purpose, a single annotation.

> ✅ **Key takeaways.** plotly produces interactive web pages (hover, zoom, filtering through the legend) from a data structure; use it to **explore** and for **dashboards**, never as the only carrier of a message: the essential information must stay visible **without any gesture**, and an image must remain as a record.

> 📒 **Practice.** Workbook, chapter 3: application 3.6, exercises 3.10 to 3.12.


## 3.3 ➕ Going further: dashboards with Dash, Streamlit, and Shiny

Dashboard tools with a graphical interface (chapter 2) do not always fit: you may want a dashboard that is **version-controlled**, **tested**, connected to any source, and deployable without license fees. Three **free** tools meet this need in a few dozen lines of code: **Dash** (Python, by the makers of plotly), **Streamlit** (Python), and **Shiny** (R, and since 2023 Python too). This section writes the **same** mini-dashboard in all three, **tests** it without a browser, then **photographs** it for real.

### 3.3.1 The shared specification

The owner asks for: "*one screen with the revenue and the number of orders, the split by category, the change by month, and two settings: the channels to include and the year.*" That makes two **inputs** (channels, year), one shared **calculation** (filter the sales), and **outputs**: two numbers, a bar chart, a line chart. The three tools differ in the way they link the inputs to the outputs: this is their **execution model**.

| Tool | Execution model | What the tool does each time an input changes |
|------------|----------------------|------------------------------|
| **Streamlit** | the script **replays** from top to bottom | runs the whole script again (the loaded data are kept in a cache) |
| **Dash** | declared **callback functions** | calls the function tied to the changed input, with its declared inputs and outputs |
| **Shiny** | a **reactive graph** | recomputes only the expressions that depend on the changed input |

The three apps below are **written in this book**: the code you read is extracted by the chapter's build script, saved in a temporary folder, then **tested and run**. So there is no copy of the app that could drift away from the text.

### 3.3.2 Streamlit: a script that replays

```python
# app_streamlit.py (1/2)
import os, pandas as pd, plotly.express as px, streamlit as st
@st.cache_data
def load():
    d = os.environ["DATA"]
    o = pd.read_csv(f"{d}/orders.csv", parse_dates=["order_date"])
    p = pd.read_csv(f"{d}/products.csv")[["product_id", "category"]]
    l = pd.read_csv(f"{d}/order_lines.csv").merge(p, on="product_id")
    return l.merge(o[["order_id", "order_date", "channel"]], on="order_id")
sales = load()
st.title("The shop's sales")
```

```python
# app_streamlit.py (2/2)
all_channels = sorted(sales["channel"].unique())
channels = st.sidebar.multiselect("Channels", all_channels, default=all_channels)
year = st.sidebar.slider("Year", 2023, 2025, 2025)
v = sales[sales["channel"].isin(channels) & (sales["order_date"].dt.year == year)]
st.metric("Revenue ($)", f"{v['amount'].sum():,.0f}")
st.metric("Orders", f"{v['order_id'].nunique():,}")
st.plotly_chart(px.bar(v.groupby("category", as_index=False)["amount"].sum(), x="category", y="amount"))
by_month = v.groupby(v["order_date"].dt.to_period("M").astype(str), as_index=False)["amount"].sum()
st.plotly_chart(px.line(by_month, x="order_date", y="amount"))
```

The script reads like a page: a title, settings in the sidebar, numbers, two charts. The data are loaded **once** (`@st.cache_data`); otherwise they would be read again at every click. **Testing** a Streamlit app without a browser is possible: `AppTest` runs the script, lets you **operate the widgets**, and **read the elements produced**.

```python
import os, sys
from streamlit.testing.v1 import AppTest
apps = O.apps_folder()
print("apps extracted from the book:", O.extract_apps("sections/03-3-dash-streamlit-shiny.md", apps))
at = AppTest.from_file(os.path.join(apps, "app_streamlit.py"), default_timeout=120).run()
s25 = x[x["year"] == 2025]
print("2025:", [m.value for m in at.metric], "| expected:", O.fmt(s25["amount"].sum()), O.fmt(s25["order_id"].nunique()))
at.sidebar.multiselect[0].unselect("Social").run()
at.sidebar.slider[0].set_value(2024).run()
s24 = x[(x["year"] == 2024) & (x["channel"] != "Social")]
print("2024 without Social:", [m.value for m in at.metric],
      "| expected:", O.fmt(s24["amount"].sum()), O.fmt(s24["order_id"].nunique()), "| exceptions:", len(at.exception))
```
<!--output-->
```text
apps extracted from the book: ['app_dash.py', 'app_shiny.R', 'app_streamlit.py']
2025: ['1,324,764', '12,946'] | expected: 1,324,764 12,946
2024 without Social: ['1,060,674', '10,730'] | expected: 1,060,674 10,730 | exceptions: 0
```

We check what matters: **the numbers displayed are those of the pandas table**, including after removing a channel and changing the year. The test does not see what the page looks like (colors, alignment): it validates the **calculation**, not the **rendering**. That is exactly the division of labor we want: the machine checks the numbers, the eye checks the page.

### 3.3.3 Dash: callback functions

```python
# app_dash.py (1/2)
import os, pandas as pd, plotly.express as px
from dash import Dash, dcc, html, Input, Output
d = os.environ["DATA"]
o = pd.read_csv(f"{d}/orders.csv", parse_dates=["order_date"])[["order_id", "order_date", "channel"]]
p = pd.read_csv(f"{d}/products.csv")[["product_id", "category"]]
v = pd.read_csv(f"{d}/order_lines.csv").merge(p, on="product_id").merge(o, on="order_id")
CHANNELS = sorted(v["channel"].unique())
app = Dash(__name__)
app.layout = html.Div([
    html.H3("The shop's sales"),
    dcc.Checklist(id="channels", options=CHANNELS, value=CHANNELS, inline=True),
    dcc.Slider(2023, 2025, 1, value=2025, id="year", marks={a: str(a) for a in (2023, 2024, 2025)}),
    html.Div(id="kpi", style={"marginTop": "16px"}),
    dcc.Graph(id="cat", style={"height": "230px"}),
    dcc.Graph(id="series", style={"height": "230px"})], style={"width": "760px", "margin": "auto"})
```

```python
# app_dash.py (2/2)
@app.callback(Output("kpi", "children"), Output("cat", "figure"), Output("series", "figure"),
              Input("channels", "value"), Input("year", "value"))
def update(channels, year):
    s = v[v["channel"].isin(channels) & (v["order_date"].dt.year == year)]
    kpi = f"Revenue: ${s['amount'].sum():,.0f} | orders: {s['order_id'].nunique():,}"
    cat = px.bar(s.groupby("category", as_index=False)["amount"].sum(), x="category", y="amount")
    by_month = s.groupby(s["order_date"].dt.to_period("M").astype(str), as_index=False)["amount"].sum()
    return kpi, cat, px.line(by_month, x="order_date", y="amount")
if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 8050)))
```

Dash clearly separates the **layout** (`app.layout`, a tree of components) from the **behavior** (the function `update`, wired up with `Input` and `Output`). Each component has an identifier; the decorator declares "when `channels` or `year` changes, call `update` and put the result in `kpi`, `cat`, and `series`". It is wordier than Streamlit, but the **dependency graph is explicit**, which helps for large apps. The simplest test calls the **callback function directly**, without a server.

```python
import importlib.util
os.environ["PORT"] = "0"
spec = importlib.util.spec_from_file_location("app_dash", os.path.join(apps, "app_dash.py"))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
kpi, fig_cat, fig_series = mod.update(["Shop", "Website"], 2025)
s = x[(x["year"] == 2025) & (x["channel"] != "Social")]
print(kpi, "| expected:", O.fmt(s["amount"].sum()), O.fmt(s["order_id"].nunique()))
print("categories in the chart:", sorted(fig_cat.data[0].x), "| months:", len(fig_series.data[0].x))
```
<!--output-->
```text
Revenue: $1,178,689 | orders: 11,520 | expected: 1,178,689 11,520
categories in the chart: ['Bath', 'Cookware', 'Décor', 'Garden', 'Home', 'Stationery'] | months: 12
```

### 3.3.4 Shiny: a reactive graph

```r
# app_shiny.R (1/2)
library(shiny); library(dplyr, warn.conflicts = FALSE); library(ggplot2)
d <- Sys.getenv("DATA")
p <- read.csv(file.path(d, "products.csv"))[, c("product_id", "category")]
v <- inner_join(read.csv(file.path(d, "order_lines.csv")), read.csv(file.path(d, "orders.csv")), by = "order_id") |>
  inner_join(p, by = "product_id") |>
  mutate(year = as.integer(substr(order_date, 1, 4)), month = substr(order_date, 1, 7))
all_channels <- sort(unique(v$channel))
ui <- fluidPage(titlePanel("The shop's sales"), sidebarLayout(
  sidebarPanel(checkboxGroupInput("channels", "Channels", all_channels, selected = all_channels),
               sliderInput("year", "Year", 2023, 2025, 2025, step = 1, sep = "")),
  mainPanel(textOutput("kpi"), plotOutput("cat", height = 220), plotOutput("series", height = 220))))
```

```r
# app_shiny.R (2/2)
server <- function(input, output, session) {
  sel <- reactive(filter(v, channel %in% input$channels, year == input$year))
  output$kpi <- renderText(paste0("Revenue: $", format(round(sum(sel()$amount)), big.mark = ","),
                                  " | orders: ", format(n_distinct(sel()$order_id), big.mark = ",")))
  output$cat <- renderPlot(sel() |> group_by(category) |> summarise(revenue = sum(amount)) |>
    ggplot(aes(reorder(category, -revenue), revenue)) + geom_col(fill = "#2a78d6") +
    scale_y_continuous(labels = scales::label_comma()) + labs(x = NULL, y = "$") + theme_minimal())
  output$series <- renderPlot(sel() |> group_by(month) |> summarise(revenue = sum(amount)) |>
    ggplot(aes(month, revenue, group = 1)) + geom_line(color = "#eb6834") +
    scale_y_continuous(labels = scales::label_comma()) + labs(x = NULL, y = "$") + theme_minimal())
}
shinyApp(ui, server)
```

The heart of Shiny is `reactive`: the expression `sel()` is computed only **if one of its inputs has changed**, and the three outputs **reuse** it (the filtering is done once, not three times). Streamlit and Dash also filter only once per change here, but for another reason: the Streamlit script filters at the top, and replays in full; in Dash, a single callback function feeds all three outputs. `testServer` runs the server **without a browser**.

```r
library(shiny)
app <- shinyAppFile(file.path(Sys.getenv("TMPDIR"), "ch03-apps", "app_shiny.R"))
testServer(app, {
  session$setInputs(channels = c("Shop", "Website"), year = 2025)
  cat("kpi:", output$kpi, "\n")
  session$setInputs(year = 2024)
  cat("kpi:", output$kpi, "\n")
})
```
<!--output-->
```text
kpi: Revenue: $1,178,689 | orders: 11,520 
kpi: Revenue: $1,060,674 | orders: 10,730 
```

With the same settings, the tools give the **same numbers**: Shop and Website in 2025 for Dash and Shiny, Shop and Website in 2024 for Streamlit and Shiny. Together with the comparison to pandas in the first two tests, this is good evidence that the three apps compute the same thing.

### 3.3.5 The three apps, photographed

We start each app in a local subprocess on a free port, photograph it with a headless browser, then **stop** the process: no app stays running. These are real screenshots of these free tools.

```python
env = {"DATA": os.environ["DATA"], "PORT": "{port}"}
fig_ = lambda name: os.path.join(O.FIG, name)
O.photograph_app([sys.executable, "-m", "streamlit", "run", os.path.join(apps, "app_streamlit.py"),
                  "--server.headless", "true", "--server.address", "127.0.0.1", "--server.port", "{port}",
                  "--browser.gatherUsageStats", "false"],
                 fig_("ch03-app-streamlit.png"), "Revenue", env=env, height=1300)
O.photograph_app([sys.executable, os.path.join(apps, "app_dash.py")],
                 fig_("ch03-app-dash.png"), "Revenue", env=env, height=620)
run_shiny = ("shiny::runApp(file.path(Sys.getenv('TMPDIR'), 'ch03-apps', 'app_shiny.R'), "
             "port = {port}, launch.browser = FALSE)")
O.photograph_app(["Rscript", "-e", run_shiny], fig_("ch03-app-shiny.png"), "Revenue", env=env, height=520)
print(sorted(f for f in os.listdir(O.FIG) if f.startswith("ch03-app-")))
```
<!--output-->
```text
existing screenshot: ch03-app-streamlit.png
existing screenshot: ch03-app-dash.png
existing screenshot: ch03-app-shiny.png
['ch03-app-dash.png', 'ch03-app-shiny.png', 'ch03-app-streamlit.png']
```

![Real screenshot of the Streamlit app: settings on the left, two numbers, two charts.](figures/ch03-app-streamlit.png)

![Real screenshot of the Dash app: the same content, with the layout we wrote ourselves.](figures/ch03-app-dash.png)

![Real screenshot of the Shiny app (R): same settings, same numbers.](figures/ch03-app-shiny.png)

The **default style** differs (Streamlit looks polished with no effort, Dash and Shiny ask for a little styling), but **the content is the same**. We also see the limit of a dashboard produced in a few lines: no titles that state a message, axis labels that are raw column names, no visual hierarchy; section 2.3 (designing a dashboard) explains what you would add before delivering it.

### 3.3.6 Deployment, secrets, and choosing the tool

Making these apps available to other people raises questions the notebook never asked. **Where does it run?** On a server (a company machine, a hosting service) that someone must keep available. **Who is allowed to see it?** You need authentication, or access restricted to the internal network. **Where are the secrets?** The database password, the API keys: **never in the code** or in the repository, but in **environment variables** or a secrets manager (here, the only external setting is the data folder, `DATA`). **Who maintains it?** An app is a small **product**: it has versions, bugs, users. Automating data processing is covered in Volume V, chapter 2.

When should you choose which? **Streamlit** to go fast and get a good-looking result: prototypes, simple internal tools; its model (the script replays) is easy to understand, less suited to highly interactive interfaces. **Dash** for dashboards built around plotly charts, with fine control of the interactions, and when you need a specific component. **Shiny** when the team works in **R**, or for complex reactive graphs. In every case, these tools are for someone who **can program**: for a decision maker who wants to build their own dashboard without code, the tools of chapter 2 remain the right choice.

> ✅ **Key takeaways.** Dash, Streamlit, and Shiny make a dashboard with a few dozen lines of code: replayed script, callback functions, or reactive graph. **Test the calculation** without a browser (`AppTest`, a direct call to the callback, `testServer`) and **look at the page** yourself; keeping secrets out of the code, deploying, and maintaining are real work.

> 📒 **Practice.** Workbook, chapter 3: applications 3.7 and 3.8, exercises 3.13 and 3.14.


## 3.4 ➕ Going further: maps and geospatial visualization

The owner asks: "*can you show me where our sales come from? A map would speak to people.*" A map is the right chart when **position matters** (where the customers are, where the warehouses are) and the wrong one when the question is about a **ranking** or a **change over time**. This section builds two types of maps, **without any real geographic data**: the shop's 20 cities are points on a **fictional plane** (in kilometers), which is enough to meet all the classic pitfalls without downloading a base map or depending on a third-party service.

### 3.4.1 The data: cities on a fictional plane

The file `cities.csv` gives, for each city, two coordinates (`x_km`, `y_km`) in a rectangle of 120 by 90 kilometers, a fictional **region**, and a fictional **population**. We add each city's 2025 revenue (customers have a city; orders have a customer).

```python
v = O.city_sales(x)
cols = ["region", "population", "revenue", "per_inhabitant"]
print(v.sort_values("revenue", ascending=False)[cols].head(5).round({"revenue": 0, "per_inhabitant": 1}))
print(f"total revenue of the 20 cities: ${v['revenue'].sum():,.0f} | inhabitants: {v['population'].sum():,}")
```
<!--output-->
```text
          region  population   revenue  per_inhabitant
city                                                  
City A  Region 1       43700  184324.0             4.2
City B  Region 1      170000  164880.0             1.0
City C  Region 3       11300  121696.0            10.8
City D  Region 3       17000  116870.0             6.9
City E  Region 3       47800  102757.0             2.1
total revenue of the 20 cities: $1,324,764 | inhabitants: 1,307,700
```

**Revenue** and **revenue per inhabitant** do not tell the same story: a large city can sell a lot without its population buying much. We will see it in two ways.

### 3.4.2 Proportional circles

When you have a **number per place**, the most faithful map is often the one with **proportional circles**: one circle per city, centered on its position, whose **area** is proportional to the value. We make the **area** proportional, not the radius: doubling the value must double the area; if we doubled the radius, the area would be multiplied by four and the eye would overestimate the gap (the `s` argument of `scatter` is indeed an area).

```python
fig, ax = plt.subplots(figsize=(6.4, 4.6))
ax.scatter(v["x_km"], v["y_km"], s=v["revenue"] / v["revenue"].max() * 1500,
           color=style.BLUE, alpha=0.55, edgecolor="white")
for city, r in v.nlargest(5, "revenue").iterrows():
    ax.annotate(f"{city}\n${r['revenue'] / 1000:.0f}k", (r["x_km"], r["y_km"]),
                ha="center", va="center", fontsize=8, color=style.INK)
ax.set(xlabel="km (fictional plane; circle area = 2025 revenue)", ylabel="km", aspect="equal",
       xlim=(-5, 125), ylim=(-5, 95))
ax.grid(False)
share5 = v.nlargest(5, "revenue")["revenue"].sum() / v["revenue"].sum() * 100
ax.set_title(f"Five cities out of 20 bring in {share5:.0f}% of 2025 revenue", loc="left", fontweight="bold", fontsize=10)
O.save(fig, "ch03-map-circles.png")
print(f"the top 5 cities account for {share5:.0f}% of revenue")
```
<!--output-->
```text
figure: ch03-map-circles.png
the top 5 cities account for 52% of revenue
```

![Proportional-circle map on a fictional plane: the top 5 cities are annotated.](figures/ch03-map-circles.png)

The map shows **where** the business is concentrated: in the south of the plane, not evenly over the territory. We kept a scale in kilometers and the same scale on both axes (`aspect="equal"`): without it, distances would be distorted. It does not, however, let you **read** the values of the unlabeled cities: for that, you need a table or bars.

### 3.4.3 A colored (choropleth) map on fictional territories

A **choropleth** map colors **zones** according to a value. With no administrative boundaries, we cut the plane into **zones of influence**: each city gets its **Voronoi polygon**, the set of points of the plane that are closer to it than to any other city. The calculation takes a few lines (the function `voronoi_polygons` in `tools_ch03.py` cuts a rectangle along the perpendicular bisector of each pair of cities). We then color with a **sequential** scale (from light to dark), never with a rainbow.

```python
from matplotlib.patches import Polygon
pts = v[["x_km", "y_km"]].to_numpy()
zones = O.voronoi_polygons(pts, bounds=(0, 120, 0, 90))
fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
titles = ("revenue ($ thousand)", "revenue per inhabitant ($)")
for ax, col, title in zip(axes, ("revenue", "per_inhabitant"), titles):
    val = v[col] / (1000 if col == "revenue" else 1)
    norm = plt.Normalize(val.min(), val.max())
    for city, poly, value in zip(v.index, zones, val):
        ax.add_patch(Polygon(poly, facecolor=style.SEQ(norm(value)), edgecolor="white", linewidth=1))
        if city in ("City A", "City B", "City C", "City D"):
            px_, py_ = v.loc[city, ["x_km", "y_km"]]
            ax.text(px_, py_ + 3, city[-1], ha="center", fontweight="bold",
                    color="white" if norm(value) > 0.3 else style.INK)
    ax.scatter(pts[:, 0], pts[:, 1], s=6, color=style.INK)
    ax.set(xlim=(0, 120), ylim=(0, 90), aspect="equal", xticks=[], yticks=[]); ax.grid(False)
    ax.set_title(title, loc="left", fontsize=10)
    fig.colorbar(plt.cm.ScalarMappable(norm, style.SEQ), ax=ax, shrink=0.7)
O.save(fig, "ch03-map-choropleth.png")
print("zones:", len(zones), "| darkest city, per inhabitant:", v["per_inhabitant"].idxmax(),
      "| by revenue:", v["revenue"].idxmax())
print("correlation between revenue and population:", round(v["revenue"].corr(v["population"]), 2))
```
<!--output-->
```text
figure: ch03-map-choropleth.png
zones: 20 | darkest city, per inhabitant: City C | by revenue: City A
correlation between revenue and population: 0.06
```

![Two colored maps of the same fictional plane, with Cities A to D marked: on the left, revenue; on the right, revenue per inhabitant.](figures/ch03-map-choropleth.png)

The two maps agree in places (Cities C and D are dark on both sides) and part ways in others. **City B**, second in revenue, is pale on the right-hand map: 170,000 inhabitants who bring in about \$1 each. Conversely, **City C**, with 11,300 inhabitants, brings in nearly \$11 per inhabitant. A reader of the left-hand map sees a major market in City B; a reader of the right-hand map, a market barely tapped. **Neither is wrong**: they answer two different questions ("where is the revenue?" and "where do we sell the most for a given population?"). The golden rule: **on a real map, an absolute value mostly reflects population** (more inhabitants, more customers); to measure an intensity, **normalize** (per inhabitant, per customer, per store). Our simulated cities are an exception: here revenue and population are almost unrelated (correlation 0.06), so do not expect this on your own data. Mapmakers sum the rule up this way: circles for totals, colored zones for rates.

### 3.4.4 The large-area bias

There is a second pitfall, a **visual** one: the eye judges how important a zone is by its **area**, not by its value. Yet the area of a territory says almost nothing about how many people live there: in many countries, the big cities are dots on the map while thinly populated regions cover most of it. Let us measure it on our plane.

```python
def area(p):
    return 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1)))
v["zone_area"] = [area(p) for p in zones]
big = v.nlargest(5, "population")
print("correlation between zone area and population:", round(v["zone_area"].corr(v["population"]), 2))
print(f"the 5 most populated cities: {big['population'].sum() / v['population'].sum() * 100:.0f}% of inhabitants,",
      f"{big['zone_area'].sum() / v['zone_area'].sum() * 100:.0f}% of the map")
```
<!--output-->
```text
correlation between zone area and population: 0.17
the 5 most populated cities: 54% of inhabitants, 24% of the map
```

The correlation is weak: the size of the zones does not follow the population. The five most populated cities hold more than half of the inhabitants but take up only a quarter of the map, no more than any five zones out of twenty would: a colored map **visually under-represents** the places where most people live, and gives weight to thinly populated territories. The remedies are well known: **proportional circles** (3.4.2), which give each place a size tied to its value; **tile maps** (one cell of the same size per entity); and above all **adding a table or bars** to any map that is used to compare.

### 3.4.5 A map, or a table?

If the question is "which are the top five cities?", a map is the **wrong** tool: nobody ranks areas by eye. A sorted horizontal bar chart answers better, and its axis gives the values too.

```python
ranked = v.sort_values("revenue")
top5 = list(ranked.index[-5:])
fig, ax = plt.subplots(figsize=(6.2, 4.6))
ax.barh(ranked.index, ranked["revenue"] / 1000,
        color=[style.BLUE if city in top5 else style.MUTED for city in ranked.index])
ax.set(xlabel="2025 revenue ($ thousand)"); ax.grid(axis="y", visible=False); ax.set_axisbelow(True)
ax.set_title(f"The top five cities (in blue) bring in {share5:.0f}% of 2025 revenue", loc="left", fontweight="bold", fontsize=10)
O.save(fig, "ch03-map-or-bars.png")
rank = v["revenue"].rank(ascending=False); rank_p = v["per_inhabitant"].rank(ascending=False)
print("rank correlation (revenue, per inhabitant):", round(rank.corr(rank_p), 2))
print("cities in the top five of both rankings:", sorted(set(rank[rank <= 5].index) & set(rank_p[rank_p <= 5].index)))
```
<!--output-->
```text
figure: ch03-map-or-bars.png
rank correlation (revenue, per inhabitant): 0.62
cities in the top five of both rankings: ['City A', 'City C', 'City D', 'City E']
```

![The cities ranked with sorted horizontal bars.](figures/ch03-map-or-bars.png)

The bars make the ranking immediate, with the top five cities in blue. They do not say **where** the cities are: that is the map's job. The winning combination is therefore **the map for position, the bars for value**: two charts that complete each other rather than one chart that does both badly.

### 3.4.6 Projection: why a map distorts

Representing a curved surface (the Earth) on a flat sheet means **distorting** it: no projection preserves areas, distances, and angles all at once. Our fictional plane is flat, so it is free of this problem; with real coordinates (latitude and longitude, expressed in degrees), you need to know about it. A degree of longitude, for example, does not represent the same distance everywhere.

```python
for lat in (0, 45, 60, 75):
    print(f"latitude {lat:2d}°: 1° of longitude is {111.32 * np.cos(np.radians(lat)):6.1f} km"
          " | 1° of latitude is about 111 km")
```
<!--output-->
```text
latitude  0°: 1° of longitude is  111.3 km | 1° of latitude is about 111 km
latitude 45°: 1° of longitude is   78.7 km | 1° of latitude is about 111 km
latitude 60°: 1° of longitude is   55.7 km | 1° of latitude is about 111 km
latitude 75°: 1° of longitude is   28.8 km | 1° of latitude is about 111 km
```

(For readers who think in miles: 111 km is about 69 miles.) A chart drawn directly in degrees (longitude on the x-axis, latitude on the y-axis) therefore stretches the regions far from the equator from east to west. Mapping tools handle projections for you, but you must know that they exist and **choose** the one that suits the question (areas, distances, or angles).

### 3.4.7 The real tools: described, not run here

With real geographic data, you use specialized libraries: **geopandas** (pandas tables with a column that is a geometry, with spatial joins and projections) and **folium** (interactive maps in the browser, over base maps). Here is what a real choropleth map looks like; this block is **not run** here (no geographic data are used in this book and no network access is made).

```python
# not run: needs geopandas and a file of administrative boundaries (hypothetical)
import geopandas as gpd
zones = gpd.read_file("region_boundaries.geojson")              # one row per region, one "geometry" column
regions_map = zones.merge(sales_by_region, on="region")         # attribute join
regions_map.plot(column="revenue_per_inhabitant", cmap="Blues", legend=True, edgecolor="white")
```

Questions of **rights** come up as soon as you leave the fictional plane. **Tiles** (the base map images that interactive maps download) come from third-party services, with **terms of use**, mandatory **attribution**, and sometimes usage limits or a cost; read them. **Administrative boundaries** and **address databases** also have a license, which may forbid redistribution: check it before you publish a map. Finally, a map of **people** (customers, patients) can reveal personal information: precise points on a map are **addresses**; **aggregate** them (by zone, with thresholds for small counts) before you show them (Volume II, chapter 5).

> ✅ **Key takeaways.** A map is useful when **position** matters; make the **area** proportional (circles), **normalize** absolute values (per inhabitant), beware of the **large-area bias**, and add **bars** to any map that must be used to compare. Projections distort, base maps have licenses, and precise points about people are personal data.

> 📒 **Practice.** Workbook, chapter 3: application 3.9, exercises 3.15 and 3.16.


## Chapter 3 summary

You can now:

- **describe** a chart by its three layers (data, aesthetics, geometry) and name matplotlib's objects (Figure, Axes, Axis, Artist);
- **turn** a default chart into a chart that carries a message with five touches: order, direct labels, removing the superfluous, color with a purpose, a title that states the message;
- **draw** bars, lines, histograms (linear and log scales), scatter plots, and **small multiples**, with or without a shared scale;
- **store** your settings in a theme, **measure** the contrast of a palette, **choose** the file format;
- **use** seaborn (box plots, heatmaps) and **read** its confidence intervals without mistaking them for a spread;
- **wrap** a chart in a function and **test** the data it draws;
- **write** the same figure in ggplot2 and move from one syntax to the other;
- **build** interactive plotly figures (hover, zoom, legend), know when they help or get in the way, and **photograph** them for a static medium;
- (optionally) **write** the same dashboard with Streamlit, Dash, and Shiny, **test** it without a browser, and **photograph** it;
- (optionally) **draw** maps with proportional circles and colored zones, **normalize** per inhabitant, recognize the large-area bias, and know when to prefer bars.

The thread running through the chapter fits in one sentence: **a chart is a program you can replay, test, and reread**. What we gained with code (reproducibility, tests, a theme) is worth something only if the design choices of chapter 1 are applied: the right type of chart, a clear layout, accessible colors, a title that states the message.

Chapter 4 moves from the chart to the **story**: how to put charts, numbers, and text together to **tell an analysis** and write a report that will be read.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 (bars, series, theme, seaborn, testing and ggplot2, plotly, Streamlit and Dash, Shiny, maps) and exercises 3.1 to 3.16.

