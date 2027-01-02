## 3.1 matplotlib and seaborn

**matplotlib** is Python's basic drawing library: many others (seaborn, pandas, scikit-learn) use it behind the scenes. It is a little wordy, but it gives you control over **every** element of a figure, and that control is what separates a default chart from a chart that gets a message across.

### 3.1.1 Three layers, and the anatomy of a figure

Every statistical chart, whatever the tool, can be described in **three layers**. The **data** (a table), the **aesthetics** (which column goes to which visual attribute: horizontal position, height, color, size), and the **geometry** (the shape drawn: bars, lines, points). Take a bar chart of revenue by channel: the table is "one channel and one revenue per row", the aesthetics are "channel on the x-axis, revenue as height, color by channel", and the geometry is "one bar per row".

```python hide
O.save(O.three_layers(), "ch03-three-layers.png")
```
<!--output-->
```text
figure: ch03-three-layers.png
```

![The three layers of a chart. Diagram drawn with matplotlib.](figures/ch03-three-layers.png)

This grammar is explicit in ggplot2 (see 3.1.9); it is implicit in matplotlib, where you **draw** step by step. You therefore need the vocabulary of what you are drawing.

```python hide
O.save(O.anatomy(), "ch03-anatomy.png")
```
<!--output-->
```text
figure: ch03-anatomy.png
```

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

```python hide
a = x.groupby(["year", "channel"])["amount"].sum().unstack() / 1000
assert [round(a.loc[2023, "Website"]), round(a.loc[2025, "Website"])] == [422, 618]
assert ahead.groupby(ahead.index.year).sum().tolist() == [0, 3, 10] and m.sum(axis=1).idxmax() == pd.Period("2025-12")
assert round((a.loc[2025, "Website"] - 500) / (a.loc[2025, "Shop"] - 500), 1) == 1.9 and (order_value > 680).sum() == 9
assert 81 <= p25.groupby("channel")["amount"].median().min() and p25.groupby("channel")["amount"].median().max() < 82.6
assert (dec.min(), dec.max()) == (31, 97) and round(1.96 * se) == 3
assert round(pivot.loc[12, 6]) == 85 and round(pivot.loc[1, 7]) == 20 and pivot.loc[12, 6] / pivot.loc[1, 7] > 4
assert round(order_value.median()) == 82 and round(order_value.mean()) == 102 and round(j25["ad_spend"].corr(j25["order_count"]), 2) == 0.54
assert (round(m["Social"].max()), round(m["Website"].max())) == (20, 90)
```
