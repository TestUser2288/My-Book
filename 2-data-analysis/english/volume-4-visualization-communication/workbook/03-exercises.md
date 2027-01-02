# Chapter 3: Visualization with Python — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 3 of the book. The **applications** are small guided studies on the shop's data: you redo them step by step, then you work on the **exercises**, whose **solutions** are at the end. Almost all the exercises ask you to **produce** or **critique** a chart, and most of the solutions **show** the expected figure. The screenshots of interactive tools are real screenshots of free tools, run locally.

A first cell loads the libraries and the data; the following cells use the names it defines.

```python
import os, sys
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import style, tools_ch03 as O
style.setup()

x = O.sales()                   # one row per order line: amount, date, channel, customer, category
j = O.days()                    # one row per day of activity
deliv = O.read("deliveries.csv", parse_dates=["order_date", "ship_date", "delivery_date"])
print(len(x), "order lines |", len(j), "days |", len(deliv), "deliveries")
```
<!--output-->
```text
83905 order lines | 1096 days | 19420 deliveries
```

```python hide
def fmt(x, nd=1):
    return f"{x:,.{nd}f}"
```

## Applications

### Application 3.1 — From the default chart to a chart that says something (sections 3.1.1 and 3.1.2)

**Goal.** Start from the chart matplotlib produces with no settings, then turn it into a chart that carries a message, following the book's five touches.

**Step 1: the default chart.** 2025 revenue by product category, with no settings at all.

```python
cat = x[x["year"] == 2025].groupby("category")["amount"].sum().sort_values(ascending=False) / 1000
fig, ax = plt.subplots()
ax.bar(cat.sort_index().index, cat.sort_index().values)
O.save(fig, "ch03-wb-categories-default.png")
print(cat.sort_index().round(1).to_dict())
```
<!--output-->
```text
figure: ch03-wb-categories-default.png
{'Bath': 117.5, 'Cookware': 233.3, 'Décor': 258.7, 'Garden': 354.0, 'Home': 304.6, 'Stationery': 56.6}
```

![The default chart: bars all the same color, in alphabetical order.](figures/ch03-wb-categories-default.png)

**Step 2: the five touches.** Descending order, **horizontal** bars (category names read better), direct labels, no axis and no grid, **one** accent color on the category that matters, a title that states the message.

```python
ranked = cat.sort_values()                                   # horizontal bars: the largest at the top
fig, ax = plt.subplots(figsize=(5.8, 3.3))
colors = [style.BLUE if c == ranked.idxmax() else style.MUTED for c in ranked.index]
bars = ax.barh(ranked.index, ranked.values, color=colors, height=0.62)
ax.bar_label(bars, labels=[f"${v:,.0f}k" for v in ranked.values], padding=3)
ax.set(xlim=(0, ranked.max() * 1.15), xticks=[]); ax.grid(False); ax.spines["bottom"].set_visible(False)
share = ranked.max() / ranked.sum() * 100
ax.set_title(f"{ranked.idxmax()} is the top category: {share:.0f}% of 2025 revenue",
             loc="left", fontweight="bold", fontsize=10)
O.save(fig, "ch03-wb-categories-final.png")
print(ranked.idxmax(), "|", f"{share:.1f}%",
      "| ratio between the first and the last:", round(ranked.max() / ranked.min(), 2))
```
<!--output-->
```text
figure: ch03-wb-categories-final.png
Garden | 26.7% | ratio between the first and the last: 6.25
```

![The same data after the five touches.](figures/ch03-wb-categories-final.png)

**Step 3: check the title.** The title is computed: it must never lie. Count, in one line, how many categories exceed one sixth of revenue (the share of an "average" category), and say whether the category we highlighted is really an exception or whether the six categories look alike.

```python
print((cat / cat.sum()).round(3).to_dict(), "| above one sixth:", int((cat / cat.sum() > 1 / 6).sum()))
```
<!--output-->
```text
{'Garden': 0.267, 'Home': 0.23, 'Décor': 0.195, 'Cookware': 0.176, 'Bath': 0.089, 'Stationery': 0.043} | above one sixth: 4
```

Four categories out of six exceed one sixth of revenue: Garden (27%) is **the first**, ahead of Home (23%), but it does not "dominate". The title "top category" is honest; "dominates" would not be.

**Key takeaways.** An accent color makes sense only if **one** element really stands out; if the bars are close, the honest message is "they look alike", not "one category dominates".

### Application 3.2 — Time series and small multiples (sections 3.1.3 to 3.1.5)

**Goal.** Compare three years month by month with direct labels, then see what a shared scale changes in small multiples.

**Step 1: three years overlaid.** We put months 1 to 12 on the x-axis and one line per year; the label of the year is written at the end of its line.

```python
# index: months 1 to 12; columns: years
mm = x.groupby(["year", x["order_date"].dt.month])["amount"].sum().unstack(0) / 1000
colors = {2023: style.MUTED, 2024: style.INK2, 2025: style.BLUE}
fig, ax = plt.subplots(figsize=(6.4, 3.3))
for a in mm.columns:
    ax.plot(mm.index, mm[a], color=colors[a], linewidth=2.2 if a == 2025 else 1.4)
    ax.text(12.15, mm[a].iloc[-1] + {2023: -5, 2024: 5, 2025: 0}[a], str(a),
            color=colors[a], va="center", fontweight="bold")
ax.set(xlim=(1, 12.9), xticks=range(1, 13), xlabel="month", ylabel="$ thousand")
growth = mm[2025].sum() / mm[2024].sum() * 100 - 100
ax.set_title(f"2025 beats 2024 by {growth:.0f}%, and the seasonal shape does not change",
             loc="left", fontweight="bold", fontsize=10)
O.save(fig, "ch03-wb-years.png")
print({a: round(mm[a].sum()) for a in mm.columns}, "| best month of 2025:", mm[2025].idxmax())
```
<!--output-->
```text
figure: ch03-wb-years.png
{2023: 1139, 2024: 1189, 2025: 1325} | best month of 2025: 12
```

![Three years overlaid, month by month.](figures/ch03-wb-years.png)

**Step 2: small multiples, with and without a shared scale.** At the top, each channel has **its own** scale; at the bottom, all of them share the same one.

```python
m = x.groupby(["month", "channel"])["amount"].sum().unstack()[O.CHANNELS] / 1000
t = m.index.to_timestamp()
fig, axes = plt.subplots(2, 3, figsize=(8, 4.4), sharex=True)
for k, channel in enumerate(O.CHANNELS):
    for l_ in (0, 1):
        axes[l_, k].plot(t, m[channel], color=O.COLORS[channel])
    axes[0, k].set_title(channel, loc="left", color=O.COLORS[channel], fontweight="bold")
    axes[1, k].set_ylim(0, m.values.max() * 1.05)
    axes[1, k].xaxis.set_major_locator(mdates.YearLocator())
    axes[1, k].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
axes[0, 0].set_ylabel("free scale ($ thousand)", fontsize=9); axes[1, 0].set_ylabel("shared scale ($ thousand)", fontsize=9)
O.save(fig, "ch03-wb-multiples.png")
print("monthly maximum ($ thousand):", {c: round(m[c].max()) for c in O.CHANNELS})
```
<!--output-->
```text
figure: ch03-wb-multiples.png
monthly maximum ($ thousand): {'Shop': 81, 'Website': 90, 'Social': 20}
```

![Small multiples: free scale at the top, shared scale at the bottom.](figures/ch03-wb-multiples.png)

**Key takeaways.** The top row answers "what **shape** does each channel have?" (the season is visible everywhere), the bottom row answers "**how much** does each channel weigh?" (Social is small). We do not choose at random: we choose according to the question.

### Application 3.3 — A theme, a contrast, a format (section 3.1.6)

**Goal.** Store the settings in a theme applied locally, measure the contrast of the palette, and choose a file format.

**Step 1: a local theme.** `plt.rc_context` applies settings **for the duration of a block**, without changing the rest of the script. We check it on one setting, the weight of the titles.

```python
theme = {"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": style.GRID,
         "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.frameon": False, "axes.axisbelow": True}
rev = O.revenue_by_channel(x) / 1000
with plt.rc_context(theme):
    fig, ax = plt.subplots(figsize=(4.6, 2.6))
    ax.bar(rev.index, rev.values, color=[O.COLORS[c] for c in rev.index], width=0.6)
    ax.set_title("2025 revenue ($ thousand)")
    inside = plt.rcParams["axes.titleweight"]
O.save(fig, "ch03-wb-theme.png")
print("settings in the theme:", len(theme), "| title weight inside the block:", inside,
      "| after the block:", plt.rcParams["axes.titleweight"])
```
<!--output-->
```text
figure: ch03-wb-theme.png
settings in the theme: 8 | title weight inside the block: bold | after the block: regular
```

![A chart drawn with the local theme.](figures/ch03-wb-theme.png)

**Step 2: measure the contrast.** The book's function gives the contrast ratio; we apply it to the colors of the palette **on a white background** and on the book's background, and we look for a version of aqua dark enough for **text** (a ratio of at least 4.5).

```python
def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

def darken(h, f):
    return "#" + "".join(f"{int(int(h[i:i + 2], 16) * f):02x}" for i in (1, 3, 5))

names = ("BLUE", "ORANGE", "AQUA", "VIOLET", "RED")
print({n: tuple(round(contrast(getattr(style, n), bg), 1) for bg in ("#ffffff", style.SURFACE)) for n in names})
f = next(f for f in np.arange(1.0, 0.2, -0.02) if contrast(darken(style.AQUA, f), style.SURFACE) >= 4.5)
dark = darken(style.AQUA, f)
print("aqua darkened for text:", dark, "| factor", round(f, 2), "| contrast", round(contrast(dark, style.SURFACE), 1))
```
<!--output-->
```text
{'BLUE': (4.4, 4.3), 'ORANGE': (3.2, 3.1), 'AQUA': (2.8, 2.7), 'VIOLET': (8.6, 8.3), 'RED': (4.0, 3.9)}
aqua darkened for text: #14845c | factor 0.76 | contrast 4.6
```

**Step 3: choose a format.** We save the same cloud of **20,000 points** as PNG, SVG, and PDF, with and without `rasterized=True` for the SVG.

```python
rng = np.random.default_rng(0)
px_, py_ = rng.normal(size=20000), rng.normal(size=20000)
folder = O.temp_folder()
sizes = {}
for name, ras in (("png", False), ("svg", False), ("svg rasterized", True), ("pdf", False)):
    fig, ax = plt.subplots(figsize=(4, 3)); ax.scatter(px_, py_, s=3, rasterized=ras)
    path = os.path.join(folder, "cloud." + name.split()[0]); fig.savefig(path, dpi=200); plt.close(fig)
    sizes[name] = os.path.getsize(path) // 1024
O.delete_folder(folder)
print("size in KB:", sizes)
```
<!--output-->
```text
size in KB: {'png': 46, 'svg': 2090, 'svg rasterized': 46, 'pdf': 300}
```

**Key takeaways.** The weight of a vector file grows with the number of objects: for a dense cloud, **rasterize** the points while keeping the axes and the text as vectors.

### Application 3.4 — seaborn: distribution, heatmap, and interval (section 3.1.7)

**Goal.** Compare the delivery times of the three carriers, spot the late deliveries by month, then tell the uncertainty of a mean from the spread of the observations.

**Step 1: delivery times by carrier.** The delivery time is the number of days between shipping and delivery. One color is enough: the axis already names the carriers, and in this book blue, orange, and aqua side by side mean the three channels.

```python
deliv["days"] = (deliv["delivery_date"] - deliv["ship_date"]).dt.days
g = sns.catplot(data=deliv, x="carrier", y="days", kind="box", color=style.BLUE, height=3.2, aspect=1.5, fliersize=2)
g.set_axis_labels("", "delivery time (days)")
g.figure.subplots_adjust(top=0.86)
g.figure.suptitle("Carrier A is the fastest, Carrier C the slowest", x=0.02, ha="left", fontweight="bold", fontsize=11)
O.save(g.figure, "ch03-wb-delivery-times.png")
print(deliv.groupby("carrier")["days"].agg(["median", "mean", "max"]).round(1).to_string())
```
<!--output-->
```text
figure: ch03-wb-delivery-times.png
           median  mean  max
carrier                     
Carrier A     3.0   3.6   10
Carrier B     4.0   4.2   10
Carrier C     5.0   5.0   10
```

![Delivery times by carrier (box plots). For A and B, the median is the same as the first quartile: its line coincides with the bottom edge of the box.](figures/ch03-wb-delivery-times.png)

**Step 2: the late rate by month and carrier.** A heatmap with the values written in the cells.

```python
late = deliv.pivot_table(index="carrier", columns=deliv["order_date"].dt.month, values="late", aggfunc="mean") * 100
fig, ax = plt.subplots(figsize=(7.4, 2.4))
sns.heatmap(late, annot=True, fmt=".0f", cmap=style.SEQ, cbar=False, linewidths=0.5, ax=ax)
ax.set(xlabel="month of the order", ylabel=""); ax.grid(False)
ax.set_title("Share of late deliveries (%): December stands out", loc="left", fontweight="bold", fontsize=10)
O.save(fig, "ch03-wb-late.png")
cells = late.stack()
worst, best = cells.idxmax(), cells.idxmin()
print(f"worst cell: {worst[0]}, month {int(worst[1])} ({cells.max():.0f}%)",
      f"| best: {best[0]}, month {int(best[1])} ({cells.min():.0f}%)")
```
<!--output-->
```text
figure: ch03-wb-late.png
worst cell: Carrier C, month 12 (85%) | best: Carrier A, month 4 (10%)
```

![Late rate by carrier and by month.](figures/ch03-wb-late.png)

**Step 3: an interval is not a spread.** By default, `sns.barplot` draws a confidence interval of the mean; with `errorbar="sd"`, it draws the standard deviation. We read both side by side.

```python
fig, (g1, g2) = plt.subplots(1, 2, figsize=(7, 2.9), sharey=True)
sns.barplot(data=deliv, x="carrier", y="days", color=style.BLUE, ax=g1)
sns.barplot(data=deliv, x="carrier", y="days", color=style.BLUE, errorbar="sd", ax=g2)
g1.set_title("confidence interval of the mean"); g2.set_title("standard deviation of the deliveries")
g1.set(ylabel="delivery time (days)"); g2.set(ylabel="")
for a in (g1, g2):
    a.set_xticks(range(3), ["A", "B", "C"]); a.set_xlabel("carrier")
O.save(fig, "ch03-wb-ci-sd.png")
s = deliv.groupby("carrier")["days"].agg(["mean", "std", "count"])
print("half-width of the interval:", (1.96 * s["std"] / np.sqrt(s["count"])).round(2).to_dict())
print("standard deviations:", s["std"].round(2).to_dict())
```
<!--output-->
```text
figure: ch03-wb-ci-sd.png
half-width of the interval: {'Carrier A': 0.02, 'Carrier B': 0.02, 'Carrier C': 0.03}
standard deviations: {'Carrier A': 1.02, 'Carrier B': 1.0, 'Carrier C': 1.0}
```

![On the left, the interval of the mean (tiny); on the right, the standard deviation (wide).](figures/ch03-wb-ci-sd.png)

**Key takeaways.** With nearly 20,000 deliveries, the interval of the mean is tiny: it says that the mean is precise, not that all the parcels arrive at the same time. The caption must name what the error bar represents.

### Application 3.5 — A tested figure, and the same one in R (sections 3.1.8 and 3.1.9)

**Goal.** Wrap a chart in a function, test the data it draws, then write it in ggplot2.

**Step 1: the function and its test.** The function receives the table of days and a year, and returns the figure of monthly revenue.

```python
def monthly_figure(days, year):
    d = days[days["year"] == year].groupby("month")["revenue"].sum() / 1000
    fig, ax = plt.subplots(figsize=(5.6, 3))
    ax.plot(d.index, d.values, color=style.BLUE, marker="o")
    ax.set(xticks=range(1, 13), xlabel="month", ylabel="$ thousand")
    ax.set_title(f"{year} revenue: ${d.sum():,.0f}k", loc="left", fontweight="bold")
    return fig

fig = monthly_figure(j, 2025)
drawn = fig.axes[0].lines[0].get_ydata()
expected = j[j["year"] == 2025].groupby("month")["revenue"].sum().to_numpy() / 1000
print("points drawn:", len(drawn), "| equal to the table:", np.allclose(drawn, expected),
      "| title:", fig.axes[0].get_title(loc="left"))
O.save(fig, "ch03-wb-monthly-test.png")
```
<!--output-->
```text
points drawn: 12 | equal to the table: True | title: 2025 revenue: $1,325k
figure: ch03-wb-monthly-test.png
```

![The figure produced by the tested function.](figures/ch03-wb-monthly-test.png)

**Step 2: the same thing in R.** We redo the series in ggplot2 and compare its total with the Python total.

```r
library(ggplot2)
dd <- read.csv(file.path(Sys.getenv("DATA"), "daily_activity.csv"))
dd$year <- as.integer(substr(dd$date, 1, 4)); dd$month <- as.integer(substr(dd$date, 6, 7))
d <- aggregate(revenue ~ month, data = dd[dd$year == 2025, ], FUN = function(v) sum(v) / 1000)
p <- ggplot(d, aes(month, revenue)) + geom_line(color = "#2a78d6") + geom_point(color = "#2a78d6") +
  scale_x_continuous(breaks = 1:12, minor_breaks = NULL) +
  labs(x = "month", y = "$ thousand", title = "2025 revenue by month") + theme_minimal()
ggsave(file.path(dirname(Sys.getenv("DATA")), "figures", "ch03-wb-ggplot-monthly.png"), p,
       width = 5.6, height = 3, dpi = 200, bg = "white")
cat("2025 total ($ thousand):", round(sum(d$revenue), 1), "\n")
```
<!--output-->
```text
2025 total ($ thousand): 1324.8 
```

![The same series drawn with ggplot2.](figures/ch03-wb-ggplot-monthly.png)

```python
print("2025 total ($ thousand), Python side:", round(expected.sum(), 1))
```
<!--output-->
```text
2025 total ($ thousand), Python side: 1324.8
```

**Key takeaways.** Both languages give the **same total**: the test is about the numbers, not about the look of the two figures.

### Application 3.6 — plotly: an interactive page (section 3.2)

**Goal.** Build a plotly figure with a useful tooltip, check its structure, measure the weight of the page, and photograph it.

```python
import plotly.express as px
cc = x[x["year"] == 2025].groupby(["category", "channel"], as_index=False)["amount"].sum()
fig = px.bar(cc, x="category", y="amount", color="channel", color_discrete_map=O.COLORS,
             template="simple_white", category_orders={"channel": O.CHANNELS})
fig.update_traces(hovertemplate="<b>%{x}</b>, %{fullData.name}<br>$%{y:,.0f}<extra></extra>")
fig.update_layout(xaxis_title=None, yaxis_title="$, 2025", legend_title=None, title="2025 revenue by category and channel")
folder = O.temp_folder()
for name, mode in (("standalone", True), ("cdn", "cdn")):
    path = os.path.join(folder, name + ".html"); fig.write_html(path, include_plotlyjs=mode)
    print(name, ":", round(os.path.getsize(path) / 1024), "KB")
print("series:", [t.name for t in fig.data], "| one series per channel:", len(fig.data) == 3)
O.capture_html(os.path.join(folder, "standalone.html"), os.path.join(O.FIG, "ch03-wb-plotly.png"), 900, 460,
               hover=".bars .point >> nth=4")
O.delete_folder(folder)
```
<!--output-->
```text
standalone : 4713 KB
cdn : 10 KB
series: ['Shop', 'Website', 'Social'] | one series per channel: True
existing screenshot: ch03-wb-plotly.png
```

![Real screenshot of the plotly page: tooltip on one segment of a stacked bar.](figures/ch03-wb-plotly.png)

The bars are **stacked** by default (`barmode="relative"`): the total height reads well, the comparison of one channel across categories much less so, except for the channel at the bottom. Try `barmode="group"` and say what you gain and what you lose (exercise 3.11).

### Application 3.7 — Streamlit and Dash: testing without a browser (section 3.3)

**Goal.** Write a tiny Streamlit app, test it with `AppTest`, then test the callback function of a Dash app in the same spirit.

**Step 1: Streamlit.** The app has a category selector and two numbers.

```python
from streamlit.testing.v1 import AppTest
folder = O.temp_folder()
code = '''import os, pandas as pd, streamlit as st
d = os.environ["DATA"]
p = pd.read_csv(f"{d}/products.csv")[["product_id", "category"]]
l = pd.read_csv(f"{d}/order_lines.csv").merge(p, on="product_id")
cat = st.selectbox("Category", sorted(l["category"].unique()))
v = l[l["category"] == cat]
st.metric("Revenue ($)", f"{v['amount'].sum():,.0f}")
st.metric("Lines sold", f"{len(v):,}")
'''
app = os.path.join(folder, "mini.py"); open(app, "w").write(code)
at = AppTest.from_file(app, default_timeout=120).run()
print("first category:", at.selectbox[0].value, [m.value for m in at.metric])
at.selectbox[0].select("Garden").run()
lg = x[x["category"] == "Garden"]
print("Garden:", [m.value for m in at.metric], "| expected:", fmt(lg["amount"].sum(), 0), fmt(len(lg), 0))
```
<!--output-->
```text
first category: Bath ['324,037', '10,347']
Garden: ['970,379', '14,977'] | expected: 970,379 14,977
```

**Step 2: Dash.** We declare an app with a callback function, then **call the function directly**.

```python
from dash import Dash, dcc, html, Input, Output
ap = Dash(__name__)
ap.layout = html.Div([dcc.Dropdown(["Shop", "Website", "Social"], "Website", id="channel"), html.Div(id="output")])

@ap.callback(Output("output", "children"), Input("channel", "value"))
def update(channel):
    return f"{channel}: ${x[(x['channel'] == channel) & (x['year'] == 2025)]['amount'].sum():,.0f}"

print(update("Website"), "|", update("Social"))
print("expected:", fmt(O.revenue_by_channel(x)["Website"], 0), "|", fmt(O.revenue_by_channel(x)["Social"], 0))
O.delete_folder(folder)
```
<!--output-->
```text
Website: $617,715 | Social: $146,074
expected: 617,715 | 146,074
```

**Key takeaways.** In both cases, the test checks the **calculation** without starting a server or a browser; the page itself must be looked at with your own eyes.

### Application 3.8 — Shiny: a reactive graph that computes only once (section 3.3.4)

**Goal.** Check with `testServer` that a `reactive` expression is computed **only once** even if two outputs read it.

```r
library(shiny)
d <- Sys.getenv("DATA")
p <- read.csv(file.path(d, "products.csv"))[, c("product_id", "category")]
l <- merge(read.csv(file.path(d, "order_lines.csv")), p, by = "product_id")
computations <- 0
server <- function(input, output, session) {
  sel <- reactive({ computations <<- computations + 1; l[l$category == input$category, ] })
  output$rev <- renderText(format(round(sum(sel()$amount)), big.mark = ","))
  output$n <- renderText(nrow(sel()))
}
testServer(server, {
  session$setInputs(category = "Garden")
  cat("revenue ($):", output$rev, "| lines:", output$n, "| computations of the filter:", computations, "\n")
  session$setInputs(category = "Cookware")
  cat("revenue ($):", output$rev, "| lines:", output$n, "| computations of the filter:", computations, "\n")
})
```
<!--output-->
```text
revenue ($): 970,379 | lines: 14977 | computations of the filter: 1 
revenue ($): 658,996 | lines: 14750 | computations of the filter: 2 
```

Two outputs read `sel()`, but the filter is computed **only once per change of category**: this is what "reactive graph" means.

### Application 3.9 — Maps on a fictional plane (section 3.4)

**Goal.** Compare the cities by number of customers and by number of customers per 1,000 inhabitants, with proportional circles, and see what normalizing changes.

```python
v = O.city_sales(x)
v["customers"] = O.read("customers.csv").groupby("city").size()
v["customers_1000"] = v["customers"] / v["population"] * 1000
fig, axes = plt.subplots(1, 2, figsize=(9, 3.9))
titles = ("number of customers", "customers per 1,000 inhabitants")
for ax, col, title in zip(axes, ("customers", "customers_1000"), titles):
    ax.scatter(v["x_km"], v["y_km"], s=v[col] / v[col].max() * 700, color=style.BLUE, alpha=0.55, edgecolor="white")
    for city, r in v.nlargest(3, col).iterrows():
        ax.annotate(city, (r["x_km"], r["y_km"]), ha="center", va="center", fontsize=8, color=style.INK)
    ax.set(xlim=(-5, 125), ylim=(-5, 95), aspect="equal", xticks=[], yticks=[]); ax.grid(False)
    ax.set_title(title, loc="left", fontsize=10)
O.save(fig, "ch03-wb-maps.png")
print("top three cities:", list(v.nlargest(3, "customers").index),
      "| per 1,000 inhabitants:", list(v.nlargest(3, "customers_1000").index))
print(f"correlation between customers and population: {v['customers'].corr(v['population']):.2f}")
```
<!--output-->
```text
figure: ch03-wb-maps.png
top three cities: ['City A', 'City B', 'City C'] | per 1,000 inhabitants: ['City C', 'City D', 'City A']
correlation between customers and population: -0.01
```

![Proportional circles: on the left, the number of customers; on the right, the density of customers.](figures/ch03-wb-maps.png)

City B drops off the podium when we normalize (City D steps onto it): the number of customers measures the **size** of the customer base, the density measures the shop's **penetration**. On a real map, the first usually follows the population, and that is why we normalize. Check it before you say it: in our simulated data, the two are unrelated (correlation close to 0).

## Exercises

### Exercise 3.1 ⭐ — Three layers (section 3.1.1)

A chart shows, for each of the 120 products, the selling price (x-axis) and the quantity sold in 2025 (y-axis); the points are colored by category and their size is proportional to the product's revenue. Describe this chart in terms of the **three layers**: data, aesthetics, geometry. How many visual attributes are used?

### Exercise 3.2 ⭐ — Critique and redo (section 3.1.2)

The code below draws revenue by channel with five flaws, all covered in section 3.1.2. **List the five flaws**, then **redo** the chart and correct them.

```python noexec
rev = x[x["year"] == 2025].groupby("channel")["amount"].sum()
fig, ax = plt.subplots()
ax.bar(rev.index, rev.values, color=["red", "green", "blue"])
ax.set_ylim(100000, rev.max() * 1.02)
ax.set_title("Chart 1")
```

### Exercise 3.3 ⭐⭐ — A title that states the message, and stays true (section 3.1.3)

For the monthly revenue series of 2025, write in one sentence the message you want to get across. Then write the **computed** title (with `f"…"`) and add an **assertion** that fails if the message stops being true (for example if the peak month changes). Why does this matter when the script is rerun on next month's data?

### Exercise 3.4 ⭐⭐ — Shared or free scale? (section 3.1.5)

Draw the 2025 revenue of each of the six categories in six small charts (by month), first with `sharey=True`, then with `sharey=False`. For each version, write the **question** it answers best.

### Exercise 3.5 ⭐ — A readable orange (section 3.1.6)

The contrast ratio of the palette's orange on the book's background is 3.1: enough for a bar, not enough for text (which needs 4.5). Find a **darkened** version of the orange whose contrast exceeds 4.5, and say why we do not write all the labels in the pure color of the series.

### Exercise 3.6 ⭐⭐ — Which format for which use? (section 3.1.6)

For each of the following four uses, choose PNG, SVG, or PDF and justify your choice in one sentence: (a) a figure to insert in an email to management; (b) a cloud of 200,000 points in a printed report; (c) a simple figure to enlarge on a poster; (d) a figure for a web page.

### Exercise 3.7 ⭐⭐ — Writing the caption of an interval (section 3.1.7)

With `sns.lineplot`, draw the **monthly average of the number of orders per day** in 2025 (one value per day, grouped by month), with the default uncertainty band. Write the **caption** that says what the band represents, then a second version with `errorbar="sd"` and its caption. Which one answers "how much do the days of the same month vary?"

### Exercise 3.8 ⭐⭐ — The test that catches an invisible error (section 3.1.8)

The function below sorts the values but not the labels: the chart is **wrong without anything showing** when it runs. Write the test that catches it, then correct the function.

```python noexec
def channel_bars(rev):
    fig, ax = plt.subplots()
    ax.bar(rev.index, rev.sort_values(ascending=False).values)
    return fig
```

### Exercise 3.9 ⭐⭐ — From matplotlib to ggplot2 (section 3.1.9)

Write in R with ggplot2 a histogram of the 2025 order values (one value per order), **one per channel** (three small histograms on the same scale), with a vertical line at the median. What is the equivalent of `sharey=True`?

### Exercise 3.10 ⭐ — Same figure, two levels (section 3.2.1)

With `plotly.graph_objects`, build the line chart of monthly revenue for the Website channel. Compare it with the `plotly.express` version: how many series in each? Which key of `fig.to_dict()` contains the layout?

### Exercise 3.11 ⭐⭐ — A useful tooltip (section 3.2.2)

Write a `hovertemplate` that displays, for each bar of revenue by category, the name of the category, the revenue in thousands of dollars, and **its share of the total**. Check that the shares of all the bars add up to 100%. Then try `barmode="group"` on the figure of application 3.6 and say what you gain and what you lose.

### Exercise 3.12 ⭐⭐ — Interactive or static? (section 3.2.3)

For each situation, say whether an interactive figure is a good choice, and why: (a) a monthly report sent as a PDF; (b) a dashboard the owner consults every Monday; (c) a slide shown in a meeting; (d) an exploration page for the analyst who is looking for abnormal days.

### Exercise 3.13 ⭐⭐ — What does Streamlit replay? (section 3.3.2)

A Streamlit app loads a 200 MB file (without a cache), displays a selector, then a filtered chart. The user changes the selector four times. How many times is the file read? What does `@st.cache_data` change? In what way is this execution model simpler, and more expensive, than Shiny's?

### Exercise 3.14 ⭐⭐⭐ — The edge case (section 3.3.3)

The callback function of section 3.3.3 (Dash) receives a list of channels. What happens if it receives an **empty list** (the user has unchecked everything)? Write a naive version and a test that catches the problem, then the robust version, which displays a message rather than a misleading number.

### Exercise 3.15 ⭐⭐ — Normalizing a map (section 3.4)

Rank the cities by 2025 revenue, then by revenue **per inhabitant**. How many cities are in the top five of both rankings? What conclusion would a reader of each ranking draw?

### Exercise 3.16 ⭐⭐⭐ — The pitfall of averaging rates (section 3.4)

We want the revenue per inhabitant of each of the four regions. Compute it in **two ways**: the average of the cities' ratios, and the ratio of the totals (the region's revenue divided by its inhabitants). Do the results differ? Which one is right, and why? Should you present the result with a map or with bars?

## Solutions

### Solution 3.1

- **Data**: a table of 120 rows (one per product) with the price, the quantity sold, the category, and the revenue.
- **Aesthetics**: price → horizontal position; quantity → vertical position; category → color; revenue → size. **Four visual attributes**.
- **Geometry**: points (one per product).

The chart is readable but crowded: size is hard to judge (see chapter 1, section 1.1, on comparing areas). If size does not serve the question asked, it is better to remove it.

### Solution 3.2

The five flaws: (1) colors **without meaning** (red, green, blue: many color-blind readers confuse red and green, and none of them ties the channel to its color in the rest of the document); (2) a **truncated axis** that starts at 100,000: the bars no longer start at zero and exaggerate the gaps; (3) **unsorted** bars (alphabetical order); (4) **no number** on the bars and no unit on the axis; (5) a title that says nothing ("Chart 1") instead of stating the message. The superfluous frame and grid are a sixth, minor flaw.

```python
rev = x[x["year"] == 2025].groupby("channel")["amount"].sum().sort_values(ascending=False) / 1000
fig, ax = plt.subplots(figsize=(5.6, 3.2))
bars = ax.bar(rev.index, rev.values, color=[O.COLORS[c] for c in rev.index], width=0.62)
ax.bar_label(bars, labels=[f"${v:,.0f}k" for v in rev.values], padding=3)
ax.set(ylim=(0, rev.max() * 1.15), yticks=[]); ax.grid(False); ax.spines["left"].set_visible(False)
share = rev[["Website", "Shop"]].sum() / rev.sum() * 100
ax.set_title(f"The Website and the Shop bring in {share:.0f}% of 2025 revenue", loc="left", fontweight="bold")
O.save(fig, "ch03-wb-s32.png")
print(f"axis cut at 100,000: the Social bar looks {(rev.min() - 100) / (rev.max() - 100) * 100:.0f}% as tall as the",
      f"largest one, when it is really {rev.min() / rev.max() * 100:.0f}%")
```
<!--output-->
```text
figure: ch03-wb-s32.png
axis cut at 100,000: the Social bar looks 9% as tall as the largest one, when it is really 24%
```

![The corrected chart.](figures/ch03-wb-s32.png)

### Solution 3.3

Message: "December is the peak month of 2025." The title is computed, and an assertion protects the message.

```python
import calendar
d = j[j["year"] == 2025].groupby("month")["revenue"].sum() / 1000
peak = d.idxmax()
assert peak == 12, "the message 'December is the peak month' is no longer true"
title = (f"{calendar.month_name[peak]} is the peak month of 2025: ${d.max():,.0f}k, "
         f"{d.max() / d.drop(peak).mean():.1f} times the average of the other months")
fig, ax = plt.subplots(figsize=(6.6, 3))
ax.plot(d.index, d.values, color=style.BLUE, marker="o")
ax.set(xticks=range(1, 13), xlabel="month", ylabel="$ thousand")
ax.set_title(title, loc="left", fontweight="bold", fontsize=9)
O.save(fig, "ch03-wb-s33.png")
print(title)
```
<!--output-->
```text
figure: ch03-wb-s33.png
December is the peak month of 2025: $184k, 1.8 times the average of the other months
```

![The computed title states the message.](figures/ch03-wb-s33.png)

Without the assertion, a script rerun on other data could display "November is the peak month" next to a comment typed by hand that still talks about December: the chart and the text would contradict each other without anyone noticing. The assertion **fails loudly**: that is what we want.

### Solution 3.4

```python
cm = x[x["year"] == 2025].groupby(["category", x["order_date"].dt.month])["amount"].sum().unstack(0) / 1000
fig, axes = plt.subplots(2, 6, figsize=(10, 3.8), sharex=True)
fig.subplots_adjust(wspace=0.4)
for k, c in enumerate(cm.columns):
    for l_ in (0, 1):
        axes[l_, k].plot(cm.index, cm[c], color=style.BLUE)
    axes[0, k].set_title(c, loc="left", fontsize=10, fontweight="bold")
    axes[1, k].set_ylim(0, cm.values.max() * 1.05); axes[1, k].set_xticks([1, 6, 12])
axes[0, 0].set_ylabel("free scale\n($ thousand)"); axes[1, 0].set_ylabel("shared scale\n($ thousand)")
O.save(fig, "ch03-wb-s34.png")
print("monthly maximum ($ thousand):", cm.max().round(1).to_dict())
```
<!--output-->
```text
figure: ch03-wb-s34.png
monthly maximum ($ thousand): {'Bath': 18.0, 'Cookware': 33.7, 'Décor': 60.9, 'Garden': 56.7, 'Home': 44.7, 'Stationery': 7.8}
```

![Six categories, by month: free scale at the top, shared scale at the bottom.](figures/ch03-wb-s34.png)

The **shared scale** answers "which category weighs the most, and by how much?"; the **free scale** answers "is the season the same in every category?" (we compare shapes: Garden peaks in summer, the others at the end of the year). Here the monthly maximums run from \$8,000 (Stationery) to \$61,000 (Décor): with the shared scale, Stationery is flattened but we see that it is small; with the free scale, we can read its season but we would think it weighs as much as the others. The more the categories differ in size, the more the choice matters.

### Solution 3.5

```python
def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

for f in (1.0, 0.8, 0.7, 0.6, 0.5):
    h = "#" + "".join(f"{int(int(style.ORANGE[i:i + 2], 16) * f):02x}" for i in (1, 3, 5))
    print(f"factor {f:.1f}: {h} -> contrast {contrast(h, style.SURFACE):.1f}")
```
<!--output-->
```text
factor 1.0: #eb6834 -> contrast 3.1
factor 0.8: #bc5329 -> contrast 4.6
factor 0.7: #a44824 -> contrast 5.8
factor 0.6: #8d3e1f -> contrast 7.2
factor 0.5: #75341a -> contrast 9.0
```

At 80% of the original color (`#bc5329`), the contrast already reaches 4.6: that is enough; at 70% (`#a44824`) it reaches 5.8, with a safety margin. We do not write all the labels in the pure color of the series because **pure orange is too light for text**: a bar is a large solid area, which a contrast of 3 is enough to make out, whereas small letters need 4.5. A common solution: color the **bar** with the pure color and the **label** with the dark gray of the text, or with the darkened version.

### Solution 3.6

(a) **PNG**: universal, light for a simple figure, displayed by every email program. (b) **PNG** (or PDF with `rasterized=True`): 200,000 points in vector form would give a huge, slow file; the size of an image does not depend on the number of points. (c) **SVG or PDF**: vector files stay sharp at any size. (d) **SVG** for a simple chart (sharp on every screen, light), **PNG** for a dense one.

### Solution 3.7

```python
d = j[j["year"] == 2025]
fig, (g1, g2) = plt.subplots(1, 2, figsize=(8, 3), sharey=True)
sns.lineplot(data=d, x="month", y="order_count", color=style.BLUE, ax=g1)
sns.lineplot(data=d, x="month", y="order_count", color=style.BLUE, errorbar="sd", ax=g2)
g1.set_title("band: 95% confidence interval of the mean", fontsize=9)
g2.set_title("band: standard deviation of the days", fontsize=9)
for a in (g1, g2):
    a.set(xticks=range(1, 13), xlabel="month", ylabel="orders per day")
O.save(fig, "ch03-wb-s37.png")
s = d[d["month"] == 12]["order_count"]
print("December: mean", round(s.mean(), 1), "| half-width of the interval", round(1.96 * s.std() / np.sqrt(len(s)), 1),
      "| standard deviation", round(s.std(), 1))
```
<!--output-->
```text
figure: ch03-wb-s37.png
December: mean 59.8 | half-width of the interval 5.1 | standard deviation 14.5
```

![On the left, the interval of the mean; on the right, the standard deviation.](figures/ch03-wb-s37.png)

Caption of the default version: "The line is the average number of orders per day; the band is the **95% confidence interval** of that average (it measures the precision of the monthly average, not the variation of the days)." Caption of the second: "The band is **plus or minus one standard deviation** of the month's daily orders." It is the **second** that answers "how much do the days of the same month vary?"

### Solution 3.8

The test compares the heights of the bars **with their labels**: it catches the error of a bar that carries another channel's name.

```python
def channel_bars(rev):
    fig, ax = plt.subplots()
    ax.bar(rev.index, rev.sort_values(ascending=False).values)         # faulty version: sorted values, unsorted labels
    return fig

def channel_bars_fixed(rev):
    rev = rev.sort_values(ascending=False)
    fig, ax = plt.subplots()
    ax.bar(rev.index, rev.values)
    return fig

def read_bars(fig):
    ax = fig.axes[0]
    return {t.get_text(): b.get_height() for t, b in zip(ax.get_xticklabels(), ax.patches)}

rev = x[x["year"] == 2025].groupby("channel")["amount"].sum()
for name, f in (("faulty", channel_bars), ("fixed", channel_bars_fixed)):
    fig = f(rev); fig.canvas.draw()
    seen = read_bars(fig)
    print(name, "version, every bar carries the right number:", all(np.isclose(seen[c], rev[c]) for c in seen))
    plt.close(fig)
```
<!--output-->
```text
faulty version, every bar carries the right number: False
fixed version, every bar carries the right number: True
```

The faulty version looks fine to the eye (three bars, labels) but fails the test: the bars carry the numbers of other channels. It is the most serious error a chart can have, precisely because it is **invisible**.

### Solution 3.9

```r
library(ggplot2); library(dplyr, warn.conflicts = FALSE)
d <- Sys.getenv("DATA")
l <- read.csv(file.path(d, "order_lines.csv")); o <- read.csv(file.path(d, "orders.csv"))
ov <- inner_join(l, o, by = "order_id") |> filter(substr(order_date, 1, 4) == "2025") |>
  group_by(order_id, channel) |> summarise(order_value = sum(amount), .groups = "drop")
med <- ov |> group_by(channel) |> summarise(median_value = median(order_value))
p <- ggplot(ov, aes(order_value)) + geom_histogram(binwidth = 20, boundary = 0, fill = "#2a78d6") +
  geom_vline(data = med, aes(xintercept = median_value), color = "#eb6834") + facet_wrap(~ channel) +
  coord_cartesian(xlim = c(0, 700)) + labs(x = "order value ($)", y = "orders") + theme_minimal()
ggsave(file.path(dirname(d), "figures", "ch03-wb-s39.png"), p, width = 7, height = 2.6, dpi = 200, bg = "white")
print(as.data.frame(med |> mutate(median_value = round(median_value, 1))))
```
<!--output-->
```text
  channel median_value
1    Shop         82.0
2  Social         81.2
3 Website         81.2
```

![Three histograms of order values, with a line at the median.](figures/ch03-wb-s39.png)

In `facet_wrap`, the scales are **shared by default** (`scales = "fixed"`), the equivalent of `sharey=True`; to free them, write `facet_wrap(~ channel, scales = "free_y")`. (`coord_cartesian` zooms in on orders below \$700 without removing the others from the calculation.)

### Solution 3.10

```python
import plotly.express as px
import plotly.graph_objects as go
months = x["order_date"].dt.to_period("M").dt.to_timestamp()
site = x[x["channel"] == "Website"].groupby(months)["amount"].sum().reset_index()
f_go = go.Figure(go.Scatter(x=site["order_date"], y=site["amount"], mode="lines", line_color=style.ORANGE))
f_px = px.line(site, x="order_date", y="amount")
print("series: go", len(f_go.data), "| px", len(f_px.data), "| keys of to_dict:", sorted(f_go.to_dict()))
print("same y values:", list(f_go.data[0].y) == list(f_px.data[0].y))
```
<!--output-->
```text
series: go 1 | px 1 | keys of to_dict: ['data', 'layout']
same y values: True
```

Each figure has one series; the layout is under the key `layout`. With `px`, the color is not set (it takes the template's default color); with `go`, we set it explicitly (`line_color`).

### Solution 3.11

```python
cat = x[x["year"] == 2025].groupby("category", as_index=False)["amount"].sum()
cat["share"] = cat["amount"] / cat["amount"].sum() * 100
cat["k"] = cat["amount"] / 1000
fig = px.bar(cat.sort_values("k", ascending=False), x="category", y="k", custom_data=["share"], template="simple_white")
fig.update_traces(hovertemplate="<b>%{x}</b><br>$%{y:,.0f}k, %{customdata[0]:.1f}% of the total<extra></extra>",
                  marker_color=style.BLUE)
fig.update_layout(xaxis_title=None, yaxis_title="$ thousand", title="2025 revenue by category")
print("sum of the shares:", round(cat["share"].sum(), 6), "| tooltip:", fig.data[0].hovertemplate)
folder = O.temp_folder(); path = os.path.join(folder, "cat.html"); fig.write_html(path, include_plotlyjs=True)
O.capture_html(path, os.path.join(O.FIG, "ch03-wb-s311.png"), 800, 420, hover=".bars .point >> nth=0")
O.delete_folder(folder)
```
<!--output-->
```text
sum of the shares: 100.0 | tooltip: <b>%{x}</b><br>$%{y:,.0f}k, %{customdata[0]:.1f}% of the total<extra></extra>
existing screenshot: ch03-wb-s311.png
```

![Real screenshot: the tooltip gives the value and the share.](figures/ch03-wb-s311.png)

With `barmode="group"` (bars side by side), you **gain** the comparison of a channel from one category to the next (all the bars start at zero); you **lose** the reading of the category's total. **Stacked** bars do the opposite. The right choice depends on the question: "how much in total?" or "which channel leads?"

### Solution 3.12

(a) **No**: a PDF has no hover; the figure must stand on its own (direct labels, a title that states the message). (b) **Yes**: a regular reader explores by channel and by month; but the essential message stays visible without any gesture. (c) **No**: nobody clicks during a meeting; a sharp image, with the key fact annotated. (d) **Yes**: the analyst searches, hovers, and zooms; this is the use where interactivity pays off most. Whenever you **deliver**, keep an image of what was shown.

### Solution 3.13

The script **replays in full** at every change: without a cache, the file is read **five times** (once on loading, and once after each of the four changes). With `@st.cache_data`, it is read only **once** (the result is kept and reused). The model is **simpler** (a linear script, no dependency graph to declare) but more **expensive**: at every click, everything that is not in the cache is recomputed, whereas Shiny recomputes only the expressions that depend on the changed input.

### Solution 3.14

With an empty list, the naive function filters down to an empty table, and the `.sum()` of an empty table is 0: the app displays "\$0" without telling users that they have selected nothing. Depending on the chart, an empty table can also raise an error. The test calls the function with the empty list.

```python
def update_robust(channels):
    if not channels:
        return "Choose at least one channel."
    s = x[x["channel"].isin(channels) & (x["year"] == 2025)]
    return f"{', '.join(channels)}: ${s['amount'].sum():,.0f}"

def update_naive(channels):
    s = x[x["channel"].isin(channels) & (x["year"] == 2025)]
    return f"{', '.join(channels)}: ${s['amount'].sum():,.0f}"

def test_empty(f):
    return "$0" not in f([])                                 # an empty selection must not display an amount

for name, f in (("naive", update_naive), ("robust", update_robust)):
    print(f"{name}, empty list: {f([])!r} | test passed: {test_empty(f)}")
print("robust, one channel:", update_robust(["Website"]))
```
<!--output-->
```text
naive, empty list: ': $0' | test passed: False
robust, empty list: 'Choose at least one channel.' | test passed: True
robust, one channel: Website: $617,715
```

The naive version does not crash but **lies by omission**: a "\$0" in large type suggests that there were no sales. The robust version says what is going on. A dashboard must plan for the "nothing selected" state like any other.

### Solution 3.15

```python
v = O.city_sales(x)
r1, r2 = v["revenue"].rank(ascending=False), v["per_inhabitant"].rank(ascending=False)
common = sorted(set(r1[r1 <= 5].index) & set(r2[r2 <= 5].index))
print("top five by revenue       :", list(r1.nsmallest(5).index))
print("top five per inhabitant   :", list(r2.nsmallest(5).index))
print("cities in both            :", len(common), common)
```
<!--output-->
```text
top five by revenue       : ['City A', 'City B', 'City C', 'City D', 'City E']
top five per inhabitant   : ['City C', 'City D', 'City A', 'City E', 'City I']
cities in both            : 4 ['City A', 'City C', 'City D', 'City E']
```

Four cities out of five are in both rankings (A, C, D, and E): the difference is **City B**, second by revenue but missing from the ranking per inhabitant (170,000 inhabitants, about \$1 each), where **City I** takes the last place. A reader of the ranking by **revenue** sees a major market in City B; a reader of the ranking **per inhabitant** sees a market barely tapped. Both are right for their own question; the mistake is to present one as if it answered the other.

### Solution 3.16

```python
by_region = v.groupby("region").agg(revenue=("revenue", "sum"), population=("population", "sum"),
                                    mean_of_rates=("per_inhabitant", "mean"))
by_region["ratio_of_totals"] = by_region["revenue"] / by_region["population"]
by_region["overestimate_%"] = (by_region["mean_of_rates"] / by_region["ratio_of_totals"] - 1) * 100
print(by_region[["mean_of_rates", "ratio_of_totals", "overestimate_%"]]
      .round({"mean_of_rates": 2, "ratio_of_totals": 2, "overestimate_%": 0}).to_string())
fig, ax = plt.subplots(figsize=(5.4, 2.8))
ranked = by_region["ratio_of_totals"].sort_values()
bars = ax.barh(ranked.index, ranked.values, color=style.BLUE, height=0.55)
ax.bar_label(bars, labels=[f"${r:.2f}" for r in ranked.values], padding=3)
ax.grid(False); ax.set(xlabel="2025 revenue per inhabitant", xticks=[], xlim=(0, ranked.max() * 1.15))
ax.set_title(f"{ranked.index[-1]} sells the most per inhabitant", loc="left", fontweight="bold", fontsize=10)
O.save(fig, "ch03-wb-s316.png")
```
<!--output-->
```text
          mean_of_rates  ratio_of_totals  overestimate_%
region                                                  
Region 1           2.01             1.42            42.0
Region 2           1.07             0.69            55.0
Region 3           3.92             2.01            95.0
Region 4           0.53             0.30            80.0
figure: ch03-wb-s316.png
```

![Revenue per inhabitant by region, computed as the ratio of the totals.](figures/ch03-wb-s316.png)

The **right** method is the **ratio of the totals**: the region's revenue divided by its population. The average of the ratios gives the same weight to a small city and a large one, although they do not have the same number of inhabitants: it is an **unweighted** average of rates. Here the ranking of the regions is the same, but every value is too high, from 42% for Region 1 to nearly double for Region 3 (\$3.92 against \$2.01): we would have announced a wrong number. For four regions, **bars** are enough and work better: the ranking is immediate and the values are written; a map of four zones would only add position, which the question is not about.
