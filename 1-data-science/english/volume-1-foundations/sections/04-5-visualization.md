## 4.5 First visualizations

> 💡 **Intuition.** Nobody really "reads" a table of 400 rows; a well-chosen chart is understood in three seconds. In 3.1, with Anscombe's quartet, we saw that very different data can have **the same statistics**: only the drawing reveals the difference. So visualizing is not decoration, it is a **thinking tool** (you draw to *understand*) and a **communication tool** (you draw to *convince* without misleading).
>
> This section has three goals: to know **which chart to choose** for a given question (4.5.1), to know **how to draw it** with the most widely used libraries (matplotlib and pandas, seaborn, then ggplot2 in R: 4.5.2 to 4.5.5), and to know how to **avoid misleading charts** (4.5.6).

> 🧭 **For the rest of the book.** Here we will only make the fundamental charts. Interactive charts, maps and complete dashboards are covered in the Data Analyst series.

The figures in this section use the data from 4.4 (same seeds, same results) and the book's palette: thin lines, a quiet grid, no needless frame. Only the useful excerpts are reproduced; the full code of each figure is in the section's source file, which is run every time the book is built.

```python hide
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BLUE, ORANGE, AQUA, VIOLET = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7"     # the book's palette
COLORS = {"Social": BLUE, "Website": ORANGE, "Shop": AQUA}

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e1e0d9", "grid.linewidth": 0.6,
    "axes.titlesize": 11, "axes.labelcolor": "#52514e", "legend.frameon": False,
})

# the dataset from 4.4 (identical: same seeds)
df = pd.read_csv("data/orders.csv")
rng = np.random.default_rng(7)
days = rng.integers(0, 140, size=len(df))
df["date"] = pd.Timestamp("2026-01-05") + pd.to_timedelta(days, unit="D")
df["customer_id"] = rng.integers(1, 121, size=len(df))
df = df.sort_values("date").reset_index(drop=True)
df["week"] = df["date"].dt.to_period("W").dt.start_time
weekly = df.groupby("week").agg(orders=("amount", "count"), revenue=("amount", "sum"))
print(df.shape, "|", len(weekly), f"weeks | total revenue: ${df['amount'].sum():,.1f}")
order = ["Social", "Website", "Shop"]
```
<!--output-->
```text
(400, 7) | 20 weeks | total revenue: $24,098.3
```

### 4.5.1 Which chart for which question?

The beginner's first mistake is to start by asking "which pretty chart?". The right approach goes the other way: you start from the **question**, then the **type of the variables** (look again at the table in 3.1.1), and the chart almost chooses itself.

| The question | The variables | The chart | Why |
|---|---|---|---|
| How are the amounts distributed? | 1 numerical | **histogram** (or box plot) | shows the shape: symmetry, tail, outliers |
| What share does each channel have? | 1 categorical | **bar chart** (sorted) | you compare aligned lengths, which the eye does very well |
| Which channel sells the most? | 1 categorical + 1 numerical | **bars** (one value per group) or **box plots** (the whole distribution) | comparing groups |
| How does revenue change? | 1 numerical + time | **line chart** | the line connects the points: you see the trend |
| Do late deliveries lower satisfaction? | 2 numerical | **scatter plot** | shows the shape of the relationship, not just a number |
| How do two categorical variables combine? | 2 categorical | **heatmap** of a cross-tabulation | color = frequency |

> 💡 **Three questions before you draw.** (1) *What message* do I want to get across, in one sentence? (2) *Which variables* are involved, and of what type? (3) *Who will read* this chart, and in how much time? A chart for your own exploration can be rough; a chart for a busy boss must contain **one message and only one**.

> ⚠️ **What about pie charts?** They are everywhere, but they are a poor choice as soon as there are more than three slices: the eye is bad at comparing angles and areas, and much better at comparing **lengths**. To show 3 channels, a pie chart is acceptable; for 8 products, sorted bars are always easier to read. ("3D" pie charts should be avoided at all costs, see 4.5.6.)

### 4.5.2 Anatomy of a matplotlib chart

**matplotlib** is the basic visualization library in Python: almost all the others (pandas, seaborn…) are built on it. It is very complete, and therefore a little intimidating; understanding its structure is enough to find your way around.

![The parts of a matplotlib chart: the Figure (the whole page), the Axes (the coordinate system, dashed frame), then the elements drawn inside it.](figures/ch04-anatomy.png)

- The **Figure** is the whole page (its size is set with `figsize=(width, height)` in inches).
- The **Axes** (it looks plural, but it is *one* coordinate system) is the area where you draw. A figure can contain just one or several (a 2×2 grid, for example).
- Inside an Axes live **objects**: lines, bars, points, text, legend, ticks, grid.

There are two ways to use it. The "state" interface (`plt.plot(...)`) acts on "the current chart": very short, but confusing as soon as there are several panels. The **object-oriented** interface explicitly creates the figure and the axes, then sends commands to *the axes*: it is the one we will always use, because it leaves no ambiguity about "where" you are drawing.

```python
fig, ax = plt.subplots(figsize=(8.5, 3.6))            # a figure containing a single Axes
ax.plot(weekly.index, weekly["revenue"], marker="o", ms=4, color=BLUE)
ax.set(title="The shop's weekly revenue",
       xlabel="week (Monday)", ylabel="revenue ($)")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))   # dates as month and day
fig.savefig("figures/ch04-first-chart.png", dpi=150, bbox_inches="tight")
plt.close(fig)                                         # frees the memory
```

![Our first chart: a line showing revenue per week.](figures/ch04-first-chart.png)

Everything is there: a **title**, **axes named with their unit**, a line with **markers** (one point per week, so as not to suggest that we know the values between weeks). The line is uneven from one week to the next, which is normal: each week has only between 14 and 27 orders, so a few large orders are enough to make the total jump. To see the **trend**, we smooth with a moving average, which we will add in 4.5.3.

> 💡 **The pattern behind every matplotlib chart.** (1) `fig, ax = plt.subplots(...)`; (2) `ax.plot / ax.bar / ax.hist / ax.scatter(...)`; (3) `ax.set_title / set_xlabel / set_ylabel`; (4) `fig.savefig(...)`. For *several* panels: `fig, axes = plt.subplots(2, 2)` returns an array of Axes that you index with `axes[0, 0]`, `axes[0, 1]`, and so on (it is a NumPy array, see 4.4.2).

### 4.5.3 The four essential charts, with pandas

pandas offers a `.plot` method on its Series and DataFrames, which calls matplotlib behind the scenes and **returns the Axes**: so you can combine it with everything above, by passing it the `ax=` argument. Here are the four charts you will draw most often, in a single figure with four panels. In one line each, they are written like this:

1. a **histogram** of the amounts;
2. **horizontal bars** of revenue by channel (sorted);
3. a **line chart** of weekly revenue with its moving average;
4. a **scatter plot** of delivery time and satisfaction.

The full code of the figure adds the titles, labels and annotations. For the fourth chart, one detail matters. Delivery time is a whole number of days and satisfaction a whole rating from 1 to 5: many orders fall *on exactly the same point*, and a normal scatter plot would hide most of them. We **shift them randomly by a tiny amount** (this is called *jitter*) and make the points translucent: dense areas appear darker.

```python noexec
df["amount"].plot.hist(bins=30, color=BLUE)                         # histogram
channel_revenue = df.groupby("channel")["amount"].sum().sort_values()
channel_revenue.plot.barh(color=BLUE)                               # horizontal bars, sorted
weekly["revenue"].rolling(4).mean().plot()                          # smoothed line
df.plot.scatter(x="delivery_days", y="satisfaction", alpha=0.3)     # scatter plot
```

```python hide
fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.2))
fig.subplots_adjust(hspace=0.38, wspace=0.28)

# 1. histogram (pandas)
ax = axes[0, 0]
df["amount"].plot.hist(bins=30, ax=ax, color=BLUE, alpha=0.7, edgecolor="white")
ax.axvline(df["amount"].median(), color=ORANGE, ls="--", lw=2)
ax.text(df["amount"].median() + 5, ax.get_ylim()[1] * 0.9, "median", color=ORANGE)
ax.set(title="Histogram: the distribution of amounts", xlabel="amount of an order ($)", ylabel="number of orders")

# 2. horizontal bars, sorted (pandas)
ax = axes[0, 1]
channel_revenue = df.groupby("channel")["amount"].sum().sort_values()
channel_revenue.plot.barh(ax=ax, color=[COLORS[c] for c in channel_revenue.index], alpha=0.8)
for i, v in enumerate(channel_revenue):
    ax.text(v + 80, i, f"${v:,.0f}", va="center")
ax.set(title="Bars: revenue by channel", xlabel="revenue ($)", ylabel="", xlim=(0, channel_revenue.max() * 1.2))
ax.grid(axis="y", visible=False)

# 3. line + moving average (pandas)
ax = axes[1, 0]
weekly["revenue"].plot(ax=ax, color=BLUE, alpha=0.45, marker="o", ms=3, label="one week")
weekly["revenue"].rolling(4).mean().plot(ax=ax, color=ORANGE, lw=2.5, label="4-week moving average")
ax.set_ylim(top=2100)                                   # leave room at the top for the legend
ax.legend(loc="upper left")
ax.set(title="Line: change over time", xlabel="week", ylabel="revenue ($)")

# 4. scatter plot with jitter (matplotlib)
ax = axes[1, 1]
jitter = np.random.default_rng(5)
x = df["delivery_days"] + jitter.uniform(-0.25, 0.25, len(df))
y = df["satisfaction"] + jitter.uniform(-0.25, 0.25, len(df))
ax.scatter(x, y, s=14, alpha=0.35, color=VIOLET, edgecolors="none")
ax.set_yticks(range(1, 6))
ax.set(title="Scatter plot: delivery time and satisfaction", xlabel="delivery time (days)", ylabel="satisfaction rating")

fig.savefig("figures/ch04-essentials.png", dpi=150, bbox_inches="tight")
plt.close(fig)
r = df[["delivery_days", "satisfaction"]].corr().iloc[0, 1]
print("correlation delivery time / satisfaction:", round(r, 2))
print("revenue share of the leading channel:", f"{channel_revenue.iloc[-1] / channel_revenue.sum():.0%}")
```
<!--output-->
```text
correlation delivery time / satisfaction: -0.53
revenue share of the leading channel: 37%
```

![The four essential charts: histogram, sorted bars, line with a moving average, jittered scatter plot.](figures/ch04-essentials.png)

**How to read each panel** (this is also how you should *caption* a chart in a report):

- **Histogram**: the shape is skewed to the right, with a long tail of large orders; the median (orange line, \$51) is well below the mean (\$60), which is pulled up by the large orders (see 3.1.5 again).
- **Bars**: you read the order of the channels at first glance, and the values are written at the end of the bars: no more guessing from the axis. The bars are **sorted**: a ranking must be easy to read.
- **Line**: the pale line is each week's revenue, very uneven; the smoother orange line shows the **trend**.
- **Scatter plot**: the longer the delivery time, the more low ratings appear; the correlation displayed (−0.53) is negative and moderate: a delay *tends* to lower the rating, without this being an absolute rule (many late orders still get a 4).

> 🧪 **Why does `.plot` return the Axes?** Because this way everything can be changed afterward: title, limits, annotations. If you write `ax = df["amount"].plot.hist()`, you can then call `ax.set_title(...)`. pandas also offers `.plot.bar()`, `.plot.line()`, `.plot.box()`, `.plot.scatter(x=, y=)`, `.plot.pie()`, `.plot.area()`… For quick exploration, it is unbeatable (one line per chart).

### 4.5.4 seaborn: statistical charts in one line

**seaborn** is a layer on top of matplotlib that specializes in **statistical** charts. Its strength: you give it the **whole table** (`data=df`) and say which column goes where (`x=`, `y=`, `hue=` for color), and seaborn takes care of the grouping, the legends and the colors.

Two examples. First, the distribution of amounts **by channel**, as a histogram and as a box plot (we just add `hue=` for the color):

```python hide
import seaborn as sns

sns.set_theme(style="whitegrid", rc={"axes.spines.top": False, "axes.spines.right": False})
```

```python
import seaborn as sns

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
sns.histplot(data=df, x="amount", hue="channel", hue_order=order, palette=COLORS, element="step", alpha=0.3, ax=axes[0])
sns.boxplot(data=df, x="channel", y="amount", order=order, hue="channel", palette=COLORS, ax=axes[1])
axes[0].set(title="Overlaid histograms by channel", xlabel="amount ($)", ylabel="number of orders")
axes[1].set(title="Box plots by channel", xlabel="", ylabel="amount ($)")
fig.savefig("figures/ch04-seaborn-distributions.png", dpi=150, bbox_inches="tight")
print(df.groupby("channel")["amount"].median().reindex(order).round(1).to_string())
```
<!--output-->
```text
channel
Social     41.5
Website    49.5
Shop       64.8
```

![With seaborn, one line is enough to split the data by channel: overlaid histograms and box plots.](figures/ch04-seaborn-distributions.png)

The printed medians confirm what we see: \$64.8 for the shop, \$49.5 for the website, \$41.5 for Social. (Is this difference real or due to chance? That is a question for a statistical test, 3.4.)

Second example: a **heatmap** for the combination of two categorical variables, the channel and the satisfaction rating. We first compute the cross-tabulation (in proportions by channel), then we color it:

```python
tab = pd.crosstab(df["channel"], df["satisfaction"], normalize="index").loc[order]
print(tab.round(2))

fig, ax = plt.subplots(figsize=(6.5, 3))
sns.heatmap(tab, annot=True, fmt=".0%", cmap="Blues", cbar=False, linewidths=2, linecolor="white", ax=ax)
fig.savefig("figures/ch04-seaborn-heatmap.png", dpi=150, bbox_inches="tight")
```
<!--output-->
```text
satisfaction     1     2     3     4     5
channel                                   
Social        0.00  0.06  0.31  0.49  0.14
Website       0.01  0.05  0.25  0.54  0.16
Shop          0.00  0.00  0.04  0.42  0.54
```

![Heatmap: each row (channel) adds up to 100%. The darker the cell, the more frequent the rating in that channel.](figures/ch04-seaborn-heatmap.png)

Each row of the table adds up to 1 (that is, 100%): we read "*among* the shop's orders, 54% gave a rating of 5" (against 14% for Social and 16% for the Website). The darkest cell in the Shop row is on the right (rating 5), while those of Social and the Website are on rating 4, with a large share of 3s: the shop, where delivery is immediate, has the most satisfied customers.

> 💡 **matplotlib, pandas or seaborn?** You do not have to pick just one: seaborn and pandas **draw in matplotlib Axes**, which you can touch up with the methods in 4.5.2. Rule of thumb: pandas `.plot` for a quick look, seaborn for statistical charts with groups, matplotlib for anything that needs pixel-level customization.

### 4.5.5 ggplot2: the grammar of graphics in R

In R, the reference library is **ggplot2**. Its idea, the "**grammar of graphics**", is to **describe** a chart in layers rather than draw it step by step:

- the **data** (`ggplot(data, ...)`);
- an **aesthetic mapping** `aes(x=, y=, fill=)`: which column goes on which axis or into which color;
- one or more **geometries** `geom_...()`: histogram, bars, points, lines;
- optionally **facets** (`facet_wrap`) to make one panel per group, **scales** and a **theme**.

You add these layers together with the `+` sign. Let us reproduce the histogram by channel; R reads the same CSV file (the basics of the R language are presented in 4.2):

```r
library(ggplot2)
orders <- read.csv("data/orders.csv")
orders$channel <- factor(orders$channel, levels = c("Social", "Website", "Shop"))

p <- ggplot(orders, aes(x = amount, fill = channel)) +
  geom_histogram(bins = 30, colour = "white") +             # one geometry: the histogram
  facet_wrap(~ channel, ncol = 1) +                         # one panel per channel
  scale_fill_manual(values = c(Social = "#2a78d6", Website = "#eb6834", Shop = "#1baf7a")) +
  labs(title = "Distribution of amounts by channel", x = "amount ($)", y = "number of orders") +
  theme_minimal(base_size = 11) + theme(legend.position = "none")
ggsave("figures/ch04-ggplot-amounts.png", plot = p, width = 7, height = 5, dpi = 150)
```

```r hide
print(aggregate(amount ~ channel, data = orders, FUN = function(x) round(median(x), 1)))
```
<!--output-->
```text
  channel amount
1  Social   41.5
2 Website   49.5
3    Shop   64.8
```

![The same kind of chart with ggplot2: one panel per channel (facets), same horizontal scale.](figures/ch04-ggplot-amounts.png)

We find the same medians as in Python (\$41.5 for Social, \$49.5 for the Website, \$64.8 for the Shop), which confirms that both tools are reading the same data. The following table sums up the difference in philosophy:

| | matplotlib / seaborn (Python) | ggplot2 (R) |
|---|---|---|
| Style | **imperative**: you build step by step (figure → axes → elements) | **declarative**: you describe the result in layers |
| Splitting by group | `hue=` (seaborn) or a loop over the groups | `fill=`, `colour=`, or `facet_wrap()` |
| Fine customization | very extensive, but wordy | extensive, through `theme()` and `scale_*()` |
| Combining several layers | successive calls on the same `ax` | `+ geom_...()` |

> 🧪 **Honest execution.** The charts in this section were all produced by code run every time the book is built (except three explanatory drawings, produced by `build/fig_ch04.py`: the anatomy of a figure, broadcasting and the truncated axis); the R block really was run (R with ggplot2). Library versions may slightly change the look (fonts, margins) without changing the information.

### 4.5.6 Good charts, bad charts: the pitfalls of misleading graphics

A chart can lie without a single data point being false. Here are the seven most common pitfalls. The first deserves a demonstration.

**Pitfall no. 1: the truncated axis.** Let us compare the average satisfaction of the Social channel and the Website. The two charts below show **exactly the same two numbers**: 3.72 for Social and 3.79 for the Website, a real gap of 2%.

```python hide
means = df[df["channel"].isin(["Social", "Website"])].groupby("channel")["satisfaction"].mean()
social, website = means["Social"], means["Website"]
print("means:", round(social, 2), "and", round(website, 2))
print(f"real gap: +{(website / social - 1) * 100:.1f}%")
print("Website bar / Social bar if the axis starts at 3.70:", round((website - 3.70) / (social - 3.70), 1), "times taller")
```
<!--output-->
```text
means: 3.72 and 3.79
real gap: +2.0%
Website bar / Social bar if the axis starts at 3.70: 5.2 times taller
```

![Same data, two opposite impressions: on the left the axis starts at 3.70, on the right at 0.](figures/ch04-truncated-axis.png)

On the left, with an axis that starts at 3.70, the Website's bar looks **more than 5 times taller** than Social's (5.2 times, using the means to four decimals: $(3.7905-3.70)/(3.7174-3.70)$); on the right, on a full axis, the two bars are almost identical, which matches the real gap of 2%. **Rule: in a bar chart, the axis must start at 0**, because it is the *length* of the bar that carries the information. (For a line chart or a scatter plot, it is the position that counts: you may zoom in, as long as you say so.)

**The other pitfalls, and their remedies:**

| Pitfall | Why it is a problem | Remedy |
|---|---|---|
| **3D pie chart, or one with many slices** | perspective distorts areas; the eye is bad at comparing angles | sorted bars, in 2D |
| **Double vertical axis** | you can make any correlation "visible" by choosing the scales | two charts, one above the other, or a single axis |
| **Too many colors** | 10 colors in no order: nobody remembers the legend | 3 to 5 colors, with a meaning (one color = one channel, throughout the document) |
| **Overlapping points** | 400 observations hiding one another (see jitter, 4.5.3) | transparency, jitter, or a 2D histogram |
| **Vague title** ("Chart 3") | the reader has to guess the conclusion | a title that **states** the message: "The shop has the most satisfied customers" |
| **Axes with no name or unit** | "60", but 60 what? | always name them and give the unit (\$, days, %) |

> ✅ **The checklist of a good chart.** (1) One message, and a title that states it. (2) The right type of chart for the question (table in 4.5.1). (3) Axes named with their units; **zero for bars**. (4) **Sorted** bars when they represent a ranking. (5) Few colors, with a constant meaning. (6) Readable in black and white and by color-blind readers: do not rely on a red/green contrast alone. (7) The source of the data and the date, if you are sharing it with others.

### 4.5.7 Saving and reusing: from figure to report

A chart is only useful if it leaves your computer. `fig.savefig(path)` chooses the format from the extension, with a few settings worth knowing:

| Format | When to use it |
|---|---|
| **PNG** (`.png`) | web pages, slides, e-mails: a "pixel" image, lightweight |
| **SVG / PDF** (`.svg`, `.pdf`) | printing, articles, LaTeX: a **vector** image, sharp at any size |
| `dpi=` | resolution in pixels per inch: **150** for the screen, **300** for print |
| `bbox_inches="tight"` | trims the unnecessary white margins |

In practice, `fig.savefig("example.pdf", dpi=150, bbox_inches="tight")` is enough: the extension chooses the format (we have checked that PNG, SVG and PDF all save correctly).

```python hide
import os
import tempfile

folder = tempfile.mkdtemp()
fig, ax = plt.subplots(figsize=(4, 2.5))
ax.bar(order, [df[df["channel"] == c]["amount"].sum() for c in order], color=[COLORS[c] for c in order])
for ext in ["png", "svg", "pdf"]:
    path = os.path.join(folder, f"example.{ext}")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    print(f".{ext} saved, non-zero size:", os.path.getsize(path) > 0)
plt.close(fig)
```
<!--output-->
```text
.png saved, non-zero size: True
.svg saved, non-zero size: True
.pdf saved, non-zero size: True
```


Let us put everything together in a **function** that produces, in a single figure, the dashboard the owner attaches to her Monday report: the smoothed revenue line, each channel's share, the breakdown of ratings. Each panel has a **title that states its conclusion, computed from the data** (not written by hand): if the figures change, the title stays true. As the owner reads it, it says that revenue is trending up (from \$1,080 to \$1,434 per week as a moving average), that the Website and the Shop each account for more than a third of sales, and that three customers out of four are satisfied (4 or 5). That is the complete path: from **raw data** (a CSV file) to **tables** (pandas, 4.4), then to **figures** ready to drop into a report, all in a script you can run again every week. This is the spirit of **reproducible research**, which we will meet again in chapter 6. The full function is built step by step in application 4.6 of the workbook.

![The dashboard produced by the function: three panels, each with a title that states its conclusion.](figures/ch04-dashboard.png)

> 📒 **Practice.** Workbook, chapter 4: application 4.6 (the dashboard); exercise 4.12 (an honest chart).
