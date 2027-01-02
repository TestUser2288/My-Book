# How to use this workbook

> "You do not know what a chart says until you have written the sentence."

This workbook is the **companion to the book** of Volume IV (*Visualization and Communication*). The book explains the principles; the workbook puts them to work. It contains, chapter by chapter, **guided applications**, **exercises**, and their **solutions**, then the **volume project** (a dashboard and a short presentation for a decision maker) and the **self-assessment**. In this volume, most exercises ask you to **produce** or to **critique** a chart or a text, and their solutions **show** the figure or the text expected.

## How to work with it

1. **Read the section of the book first.** Every section that continues here ends with a line like this one:
   > 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.
2. **Ask the three questions before you draw.** Before any code, write: *who is reading? which decision does this inform? what is the one thing to remember?* This is the central habit of the volume.
3. **Sketch by hand.** A thirty-second sketch on paper keeps a tool's default settings from leading you.
4. **Write the title as a sentence.** "Revenue by month" is a label; "In 2025, the website sold more than the shop" is a message.
5. **Critique before you fix.** For a chart to improve, first name what misleads or what clutters, then redraw it.
6. **Try before you look at the solution.** The questions are grouped in the *Exercises* part, the solutions in the *Solutions* part of the same chapter.
7. **Check your numbers.** A figure is a statement: a number written on a chart must be recoverable by a calculation.

## Numbering and levels

Each chapter of the workbook matches the chapter of the book with the same number.

| Item | Numbering | Example |
|---|---|---|
| Application | `Application N.k` | Application 1.1: first application of chapter 1 |
| Exercise | `Exercise N.k` | Exercise 1.3: third exercise of chapter 1 |
| Solution | `Solution N.k` | Solution 1.3: solution to exercise 1.3 |

Stars show how difficult an exercise is:

| Level | Meaning |
|---|---|
| ⭐ | direct application of an idea or a technique seen in the section |
| ⭐⭐ | asks you to combine two ideas, or to reason a little |
| ⭐⭐⭐ | calls for some thought, a choice of form, or a small experiment |

An exercise names the section of the book it practices, for example "(section 1.2)".

## Data and environment

The data are those of the book, in the `data/` folder: the datasets of Volume III (the shop, its orders, its web sessions, its accounts, its logistics, its human resources) and `cities.csv`. They are all **simulated**, with fixed seeds (script `build/visual_data_a4.py`): your results will be identical to the book's. The full catalog is in the section "The Volume's Map, Data, and Environment" of the book; here are the essentials.

| File | Contents | Chapters |
|----------------------------------------|------------------------------|--------------|
| `orders.csv`, `order_lines.csv`, `customers.csv`, `products.csv`, `returns.csv` | the shop's database | 1 to 5 |
| `daily_activity.csv`, `daily_incidents.csv` | one row per day (and the same series with incidents) | 1 to 5 (incidents: 1) |
| `web_sessions.csv`, `campaigns.csv` | website traffic and advertising spend | 1, 2, 5; mini-diagnostic |
| `budget_actual_2025.csv`, `monthly_income_statement.csv` | budget and income statement | 1, 5 |
| `deliveries.csv`, `daily_stock.csv` | logistics | 1 to 5, project (stock: 2) |
| `cities.csv` | fictional cities on a fictional map | 1, 2, 3 |

The other files in the folder (A/B tests, balance sheet, industry, purchasing, human resources) are not used in any calculation of the volume: they are there for your own experiments.

> ⚠️ **The numbers are fictional.** The shop, its customers, and its results are invented. Do not draw any conclusion about the real world from these data: they are there to teach you to **show**.

Each chapter of the workbook is **self-contained**: it starts with its imports and reloads its data. The applications are sized to run in **a few seconds** on an ordinary computer, without a network connection.

## Running the code

Work from the volume's folder (the one that contains `data/` and `figures/`), because the paths are relative (`data/orders.csv`). You can work in a Jupyter notebook, in an editor with the `python` command, or in RStudio for R.

> ⚠️ **Paths.** If Python answers `FileNotFoundError`, you are almost always in the wrong folder: check with `import os; print(os.getcwd())`.

> ⚠️ **Saving a figure.** To keep a figure, save it with `fig.savefig("my-chart.png", dpi=200, bbox_inches="tight")` rather than relying on what the editor displays: that file is the one you will put in a report.

> ⚠️ **Commercial tools.** The chapter 2 exercises that talk about Power BI or Tableau are done **on paper or with mock-ups**: these tools are not run here. If you have them, the documentation of your version is the authority.

## Checking your installation

Three short blocks check that the libraries are installed, that the data load, and that you can produce a figure file, in Python, in SQL, then in R. The version numbers may differ from ours, as long as everything runs.

```python
import os, tempfile
from importlib.metadata import version
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

print({p: version(p) for p in ["pandas", "matplotlib", "seaborn", "plotly"]})
orders = pd.read_csv("data/orders.csv"); days = pd.read_csv("data/daily_activity.csv")
print("orders:", len(orders), "| days of activity:", len(days))
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
fig, ax = plt.subplots(figsize=(3, 2)); ax.plot([0, 1], [0, 1])
path = os.path.join(folder, "test.png"); fig.savefig(path); plt.close(fig)
print("figure saved:", os.path.getsize(path) > 1000)
```
<!--output-->
```text
{'pandas': '3.0.6', 'matplotlib': '3.11.2', 'seaborn': '0.13.2', 'plotly': '7.1.0'}
orders: 36395 | days of activity: 1096
figure saved: True
```

```python
import sqlite3
con = sqlite3.connect(":memory:")
orders.to_sql("orders", con, index=False)
query = "select channel, count(*) as orders from orders group by channel order by channel"
print(pd.read_sql(query, con).to_string(index=False))
```
<!--output-->
```text
channel  orders
   Shop   16975
 Social    3957
Website   15463
```

```r
library(ggplot2)
orders <- read.csv(file.path(Sys.getenv("DATA", "data"), "orders.csv"))
f <- tempfile(fileext = ".png")
ggsave(f, ggplot(orders, aes(channel)) + geom_bar(), width = 3, height = 2)
print(table(orders$channel)); cat("figure saved:", file.size(f) > 1000, "\n")
```
<!--output-->
```text

   Shop  Social Website 
  16975    3957   15463 
figure saved: TRUE 
```

You should see a version for each library, **36,395 orders** and **1,096 days** of activity, **the same table** by channel in SQL and in R, and the confirmation that a figure was saved. If everything agrees, you are ready.

## Starting mini-diagnostic

Eight questions to check that the basic reflexes of visualization are in place. Answer in writing, then compare with the solutions below; each solution names the chapter to reread if the answer escaped you.

```python hide
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import sys
sys.path.insert(0, "build")
from style import setup, BLUE, ORANGE, AQUA, RED, MUTED, INK, INK2, SURFACE
setup()
lines = pd.read_csv("data/order_lines.csv"); customers = pd.read_csv("data/customers.csv"); camp = pd.read_csv("data/campaigns.csv"); dlv = pd.read_csv("data/deliveries.csv", parse_dates=["order_date"])
products = pd.read_csv("data/products.csv")
x = lines.merge(orders[["order_id", "order_date", "channel", "customer_id"]], on="order_id").merge(products[["product_id", "category"]], on="product_id")
x["month"], x["year"] = x["order_date"].str[:7], x["order_date"].str[:4]
order_values = x.groupby("order_id")["amount"].sum()
o25 = orders[orders["order_date"] >= "2025-01-01"].assign(m=lambda t: t["order_id"].map(order_values))
value_channel = o25.groupby("channel")["m"].mean()
revenue_cat = x[x["year"] == "2025"].groupby("category")["amount"].sum().sort_values(ascending=False)
mm = x.groupby(["month", "channel"])["amount"].sum().unstack()
since = mm.loc["2024-09":]
revenue_month25 = x[x["year"] == "2025"].groupby("month")["amount"].sum(); ads_month = camp.groupby("month")["spend"].sum()
d25 = dlv[dlv["order_date"] >= "2025-01-01"]
on_time = (1 - d25.groupby(d25["order_date"].dt.to_period("W"))["late"].mean()) * 100
city_revenue = x[x["year"] == "2025"].merge(customers[["customer_id", "city"]], on="customer_id").groupby("city")["amount"].sum().sort_values(ascending=False)

# Figure Q2: truncated axis
fig, ax = plt.subplots(figsize=(5.2, 3.2))
ax.bar(value_channel.index, value_channel.values, color=BLUE); ax.set_ylim(100, 104); ax.grid(False)
ax.set_title("Average order value by channel", loc="left"); ax.set_ylabel("$")
fig.savefig("figures/ch00-c-axis.png", dpi=200, bbox_inches="tight"); plt.close(fig)
# Figure Q3: six-slice pie chart
fig, ax = plt.subplots(figsize=(4.6, 3.6))
ax.pie(revenue_cat.values, labels=revenue_cat.index, colors=["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b"], autopct="%1.0f%%", textprops={"fontsize": 8})
ax.set_title("2025 revenue by category", loc="left")
fig.savefig("figures/ch00-c-pie.png", dpi=200, bbox_inches="tight"); plt.close(fig)
# Figure Q5: two axes
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.plot(range(12), revenue_month25.values / 1000, color=BLUE); ax.set_ylabel("revenue ($ thousand)", color=BLUE)
ax2 = ax.twinx(); ax2.plot(range(12), ads_month.values / 1000, color=ORANGE); ax2.set_ylabel("advertising spend ($ thousand)", color=ORANGE); ax2.grid(False)
ax.set_xticks(range(12)); ax.set_xticklabels(["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]); ax.set_title("Advertising and revenue, 2025", loc="left")
fig.savefig("figures/ch00-c-dual-axis.png", dpi=200, bbox_inches="tight"); plt.close(fig)
# Figure Q7: weekly deliveries
fig, ax = plt.subplots(figsize=(6.4, 3.0))
ax.plot(range(1, len(on_time) + 1), on_time.values, color=BLUE); ax.set_ylim(0, 100); ax.set_ylabel("on-time deliveries (%)"); ax.set_xlabel("week of 2025")
ax.set_title("On-time deliveries by week", loc="left")
fig.savefig("figures/ch00-c-deliveries.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("four figures written")
```
<!--output-->
```text
four figures written
```

1. For each of these questions from the owner, which type of chart do you choose (line, bars, sorted horizontal bars, scatter plot, histogram, pie)? (a) "How has revenue moved month after month over three years?" (b) "Which channel sells the most?" (c) "What share of revenue does each category represent?" (d) "On the days when we spend more on advertising, do we sell more?" (e) "What do my orders look like: many small ones, a few big ones?"
2. The chart below compares the average order value of the three channels in 2025. What impression does it give? What is the real relative gap between the highest channel and the lowest?
   ![Average order value by channel, 2025, with a vertical axis that starts at \$100.](figures/ch00-c-axis.png)
3. The next chart splits 2025 revenue among six categories. Why is it hard to read, and what do you suggest instead?
   ![A pie chart with six slices: 2025 revenue by category, in six bright colors.](figures/ch00-c-pie.png)
4. Someone suggests the title: "Since September 2024, the website has outsold the shop **every month**". Is it accurate? Write the correct title.
5. What does this chart with two vertical axes lead you to believe, and why should you be wary of it? What monthly correlation do these two series give?
   ![Monthly revenue and advertising spend in 2025 on two vertical axes in different colors.](figures/ch00-c-dual-axis.png)
6. (a) A light gray text (`#999999`) is written on a white background: is the contrast sufficient for body text (threshold of 4.5:1)? (b) A dashboard signals "good" in green (`#1baf7a`) and "bad" in red (`#e34948`): why is this risky?
7. Here is the weekly on-time delivery rate in 2025. Write a **headline title**, one that states the conclusion, then one **sentence** of commentary with the numbers.
   ![Weekly on-time delivery rate in 2025: steady at around 78% until the end of November, then a sharp drop in December.](figures/ch00-c-deliveries.png)
8. A bar chart shows the 2025 revenue of the twenty cities, in alphabetical order. Is it readable? What share of revenue do the top five cities represent, and how would you improve the chart?

The **solutions** rely on calculations: the code is below.

```python
gap = value_channel.max() / value_channel.min() - 1
print("Q2 order values:", value_channel.round(2).to_dict(), "| largest relative gap:", f"{gap:.1%}")
print("Q3 shares (%):", (revenue_cat / revenue_cat.sum() * 100).round(1).to_dict())
print("Q4 months since 2024-09:", len(since),
      "| Website > Shop:", int((since["Website"] > since["Shop"]).sum()),
      "| exceptions:", since.index[since["Website"] <= since["Shop"]].tolist())
print("Q5 monthly correlation, revenue / advertising:",
      round(float(np.corrcoef(revenue_month25.values, ads_month.values)[0, 1]), 2))
```
<!--output-->
```text
Q2 order values: {'Shop': 103.08, 'Social': 102.44, 'Website': 101.63} | largest relative gap: 1.4%
Q3 shares (%): {'Garden': 26.7, 'Home': 23.0, 'Décor': 19.5, 'Cookware': 17.6, 'Bath': 8.9, 'Stationery': 4.3}
Q4 months since 2024-09: 16 | Website > Shop: 13 | exceptions: ['2024-11', '2025-04', '2025-08']
Q5 monthly correlation, revenue / advertising: 0.81
```

```python
def luminance(h):
    r, g, b = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

print(f"Q6a contrast of #999999 on white: {contrast('#999999', '#ffffff'):.2f}:1")
print(f"Q6b contrast between the green and the red: {contrast('#1baf7a', '#e34948'):.2f}:1")
print(f"Q7 on time: weeks up to the end of November {on_time.iloc[:-5].mean():.1f}%",
      f"| last four weeks {on_time.iloc[-4:].mean():.1f}%")
print(f"Q8 share of the top five cities: {city_revenue.head(5).sum() / city_revenue.sum():.1%}",
      f"| no. 1 city: {city_revenue.index[0]}, {city_revenue.iloc[0] / city_revenue.sum():.1%}")
```
<!--output-->
```text
Q6a contrast of #999999 on white: 2.85:1
Q6b contrast between the green and the red: 1.40:1
Q7 on time: weeks up to the end of November 78.3% | last four weeks 45.8%
Q8 share of the top five cities: 52.1% | no. 1 city: City A, 13.9%
```

**1.** (a) A **line**: a change over time reads like a path (36 points, a time axis). (b) **Sorted horizontal bars**: you compare quantities between categories, from the largest to the smallest. (c) **Bars** (sorted); a pie chart is justified only for **two to four** very different slices, which is not the case with the six categories. (d) A **scatter plot**: you are looking for a relationship between two numerical variables. (e) A **histogram**: you look at the shape of a distribution (many small orders, a few big ones). To reread: chapter 1, section 1.1.

**2.** The axis starts at \$100 instead of 0: the gap between the highest channel and the lowest looks huge, although the average order values are \$103.08, \$102.44, and \$101.63: a relative gap of only **1.4%**. For bars, the axis must start at **zero** (section ➕ 1.4). If you want to show small gaps, change the form (dots with an interval) and say that the gap is small. To reread: chapter 1, section ➕ 1.4.

**3.** Six slices, six bright colors with no link to the meaning, and neighboring slices (Décor 19.5%, Cookware 17.6%) that you cannot rank by eye: the eye compares **angles** badly (here the percentages written on the slices do the work: it is the text that informs, not the shape). Suggest **sorted horizontal bars**, with the value written at the end, and a single color (perhaps highlighting the category you are talking about). The top three categories (Garden, Home, Décor) make up 69% of revenue on their own: that is the message, and it can become the title. To reread: chapter 1, sections 1.1 and 1.2.

**4.** No. Since September 2024 (16 months, up to December 2025), the website has outsold the shop in **13 months out of 16**; the exceptions are November 2024, April 2025, and August 2025. Correct title: "**Since September 2024, the website has outsold the shop in 13 months out of 16**". "Every month" would have been false, and the first person to check would have seen it: a title states a conclusion, and an **accurate** one. To reread: chapter 1, section 1.2, and chapter 4, section 4.1.

**5.** The two lines rise and fall more or less together, which suggests that advertising **makes** the revenue. But the two axes are **chosen freely** (you can stretch them until the lines overlap), and the monthly correlation (0.81) is carried by the **season**: November and December are strong months both for sales and for spending. Volume III showed that, at equal season, the effect of advertising cannot be detected. Two charts, one above the other over the same period, would be better, or a scatter plot, with a cautious title. To reread: chapter 1, section ➕ 1.4.

**6.** (a) The contrast of `#999999` on white is **2.85:1**, below 4.5:1: it is not sufficient for body text (and it is even below the 3:1 threshold for graphical elements). (b) The green and the red have a contrast of only **1.40:1** with each other: they have almost the **same lightness**, so they are easily confused by someone who cannot tell these colors apart (about 8% of men) and in black-and-white printing. Always back up the color with a **sign** (a symbol, the words "good" and "bad", a shape), or choose colors that differ in lightness (a dark blue and a light orange, for example). To reread: chapter 1, section ➕ 1.3.

**7.** *Title:* "**On-time deliveries collapse in December**" (or "...fall from 78% to less than 50% in December"). *Sentence:* "Until the end of November, about 78% of deliveries arrive on time; over the last four weeks of the year, the rate falls to 46% on average, so we need more delivery capacity before the holidays." The title states the **fact**; the sentence gives the **two numbers** and **what they mean for action**. To reread: chapter 4, section 4.1.

**8.** Twenty bars in alphabetical order are **unreadable**: you see neither the ranking nor the essentials. The top five cities represent **52.1%** of revenue (the first one, City A, nearly 14%). **Sort** the bars, show the **top five**, and group the rest under "other cities", or use sorted horizontal bars with the values written out. The message becomes: "five cities make half of our revenue". To reread: chapter 1, section 1.2.
