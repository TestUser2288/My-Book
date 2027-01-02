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


---

# Chapter 1: Visualization Principles — exercises and applications

> 🧭 This workbook chapter goes with chapter 1 of the book. The **applications** are small guided studies on the shop's data: you redo them step by step, making or critiquing charts. The **exercises** (⭐ by hand or in one line, ⭐⭐ calculation then code, ⭐⭐⭐ more open study) have **solutions** at the end. Almost all of them ask you to **produce or judge a chart or a text**: always reread your answer as the owner would, in three seconds. The data are **simulated**; the workbook's figures have the prefix `ch01-c-`.

A first cell loads the libraries and the shop's tables; the following cells reuse the names defined here.

```python
import os, sys, itertools
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import style, tools_ch01 as O

c = O.load()                                 # the shop's tables (simulated)
x, j, deliv, sess = c["x"], c["j"], c["deliv"], c["sess"]
num = O.num                                  # formatted number: 1,325.8
print(len(x), "lines |", len(j), "days |", len(deliv), "deliveries |", len(sess), "sessions")
```
<!--output-->
```text
83905 lines | 1096 days | 19420 deliveries | 127022 sessions
```

## Applications

### Application 1.1 — One question, one form (section 1.1)

**Goal.** Start from a written question, and deduce the form of the chart from it.

**Step 1: the question.** Write it in one sentence: *"What share of 2025 revenue comes from each channel?"* This is a **composition** (shares of a total) with three categories: sorted bars are suitable, and a pie chart would be acceptable here (three slices, one of them close to a half).

**Step 2: the calculation.** We compute the shares and sort them.

```python
revenue = O.monthly_revenue(2025, "channel").sum().sort_values()    # 2025 revenue, in $
share = revenue / revenue.sum() * 100
print(share.round(1).to_string())
```
<!--output-->
```text
channel
Social     11.0
Shop       42.3
Website    46.6
```

**Step 3: the figure.** Horizontal sorted bars, an accent color on the channel of the message, values written, a title that states the conclusion.

```python
fig, ax = plt.subplots(figsize=(7, 2.4))
ax.barh(share.index, share.values, color=[O.GRAY, O.GRAY, O.BLUE])
ax.grid(False); ax.set_xticks([])
for i, v in enumerate(share.values):
    ax.text(v + 0.8, i, num(v, 1) + "%", va="center")
ax.set_xlim(0, 56)
ax.set_title(f"The website brings in {num(share['Website'], 1)}% of 2025 revenue, "
             "ahead of the shop",
             loc="left", fontweight="bold", fontsize=10)
style.save(fig, "ch01-c-channels.png")
```
<!--output-->
```text
figure: ch01-c-channels.png
```

![Share of 2025 revenue by channel as sorted bars, the website in blue (46.6%), the shop (42.3%) and social media (11.0%) in gray. Figure built with matplotlib (simulated data).](figures/ch01-c-channels.png)

**Your turn.** Rewrite the question so that it becomes a **change over time** ("how does the website's share change from month to month?"): which form do you choose? (Answer: a line, with the shares on the vertical axis and the months on the horizontal axis.)

### Application 1.2 — Pie chart versus bars: measuring what the eye loses (section 1.1.2)

**Goal.** Put numbers on the difficulty of reading neighboring angles.

For the six sorted categories, we compute the gap between one share and the next: in percentage points, in degrees of angle (100% = 360 degrees), and in relative terms.

```python
cat = O.category_revenue()
share = cat / cat.sum() * 100
upper, lower = share.iloc[:-1], share.iloc[1:].values                 # each share and the next one
gap = pd.DataFrame({"points": upper - lower, "degrees": (upper - lower) * 3.6,
                    "relative %": (upper / lower - 1) * 100})
print(gap.round(1).to_string())
```
<!--output-->
```text
          points  degrees  relative %
category                             
Garden       3.7     13.4        16.2
Home         3.5     12.5        17.7
Décor        1.9      6.9        10.9
Cookware     8.7     31.5        98.5
Bath         4.6     16.5       107.5
```

**Your turn.** Which pair of neighboring categories would be the hardest to separate on a pie chart? What would you see on bars? (Hint: look for the smallest gap in degrees.)

### Application 1.3 — Redrawing in five moves (section 1.2)

**Goal.** Follow the path from the draft to the final chart again on a new dataset: the share of late deliveries by carrier.

```python
late = deliv.groupby("carrier")["late"].mean().mul(100).sort_values()       # % of late deliveries
fig, (before, after) = plt.subplots(1, 2, figsize=(10, 3.2))
before.bar(late.index, late.values, color=["red", "green", "blue"])   # the draft
before.set_title("Chart 2")
after.barh(late.index, late.values, color=[O.GRAY, O.GRAY, O.RED])
after.grid(False); after.set_xticks([])
for i, v in enumerate(late.values):
    after.text(v + 1, i, num(v, 1) + "%", va="center")
after.set_xlim(0, 62)
for side in ("top", "right", "bottom"):
    after.spines[side].set_visible(False)
after.set_title("One parcel in two arrives late with Carrier C,\none in six with Carrier A",
                loc="left", fontweight="bold", fontsize=10)
after.text(0, -0.95, "Deliveries that arrived after the promised time, 2023-2025. Source: deliveries.",
           fontsize=8, color=O.INK2)
fig.tight_layout(w_pad=3)
style.save(fig, "ch01-c-redraw.png")
print(late.round(1).to_string())
```
<!--output-->
```text
figure: ch01-c-redraw.png
carrier
Carrier A    16.0
Carrier B    26.6
Carrier C    51.0
```

![On the left, the draft (three bright colors, no informative title, an axis without a unit); on the right, the same chart redrawn: sorted horizontal bars, an accent on Carrier C, values written, a title that states the conclusion, and a source. Figure built with matplotlib (simulated data).](figures/ch01-c-redraw.png)

**Your turn.** List the five moves applied (put in order, one accent color, label, title, reread) and what you would still remove. Check the sentence in the title: does "one in six" match 16.0%?

### Application 1.4 — Three titles for the same line, and an annotation (section 1.2.3)

**Goal.** Write a descriptive title, a headline title, and a title to avoid, letting the code compute the numbers.

```python
m = O.monthly_revenue(2025) / 1000                      # monthly revenue 2025, in $ thousand
dec24 = O.monthly_revenue(2024)[12] / 1000
titles = {
    "descriptive": "Monthly revenue 2025",
    "headline": f"December revenue (${num(m[12])} thousand) is "
                f"{num((m[12] / dec24 - 1) * 100)}% higher than in December 2024",
    "to avoid": "Sales explode at the end of the year",
}
for name, t in titles.items():
    print(f"{name:11s}: {t}")
fig, ax = plt.subplots(figsize=(8, 3.2))
ax.plot(m.index, m.values, color=O.BLUE)
ax.set_xticks(range(1, 13)); ax.set_xticklabels([k[:1].upper() for k in O.MONTHS])
ax.annotate(f"December: ${num(m[12])} thousand", (12, m[12]), (6.6, m[12] * 0.96),
            arrowprops=dict(arrowstyle="-", color=O.MUTED), fontsize=9)
ax.set_ylim(0, 200); ax.set_ylabel("$ thousand")
ax.set_title(titles["headline"], loc="left", fontweight="bold", fontsize=9.5)
style.save(fig, "ch01-c-title.png")
```
<!--output-->
```text
descriptive: Monthly revenue 2025
headline   : December revenue ($184 thousand) is 17% higher than in December 2024
to avoid   : Sales explode at the end of the year
figure: ch01-c-title.png
```

![Monthly revenue 2025 with the headline title and December annotated. Figure built with matplotlib (simulated data).](figures/ch01-c-title.png)

**Your turn.** Why is "explode" a word to avoid in a title? Rewrite it with a number and a comparison. Add a second annotation (for example, the February dip).

### Application 1.5 — Small multiples on a common scale (section 1.2.5)

**Goal.** Show the share of late deliveries, month by month, for each carrier, with the other two in gray.

```python
deliv["month"] = pd.to_datetime(deliv["order_date"]).dt.month
p = deliv.pivot_table(index="month", columns="carrier", values="late", aggfunc="mean") * 100
fig, axs = plt.subplots(1, 3, figsize=(10, 2.8), sharey=True)
for a, t in zip(axs, p.columns):
    for other in p.columns:
        a.plot(p.index, p[other], color=O.GRID, lw=1)
    a.plot(p.index, p[t], color=O.BLUE, lw=2); a.set_title(t, loc="left", fontsize=9)
    a.set_xticks([1, 6, 12]); a.set_xticklabels(["Jan.", "June", "Dec."])
axs[0].set_ylabel("% of deliveries late")
fig.suptitle("In December, all three carriers fall behind, Carrier C the most",
             x=0.01, ha="left", fontweight="bold", fontsize=10, y=1.08)
style.save(fig, "ch01-c-multiples.png")
print(p.loc[12].round(1).to_string())
```
<!--output-->
```text
figure: ch01-c-multiples.png
carrier
Carrier A    39.7
Carrier B    59.2
Carrier C    85.4
```

![Three small charts on a common scale: share of late deliveries by month, for each of the three carriers, with the other two in gray. Figure built with matplotlib (simulated data).](figures/ch01-c-multiples.png)

**Your turn.** What would happen with `sharey=False`? Which message would be lost? (See exercise 1.6.)

### Application 1.6 — Simulating color blindness on the three channels (section 1.3.3)

**Goal.** For the palette (blue, orange, aqua) of the Shop, Website, and Social channels, measure the closest pair of colors for each type of vision.

```python
cols = {"Shop": O.BLUE, "Website": O.ORANGE, "Social": O.AQUA}
dist = lambda a, b: float(np.linalg.norm((np.array(a) - np.array(b)) * 255))
views = ["Typical vision", "Protanopia", "Deuteranopia", "Tritanopia", "Grayscale"]
rows = []
for name in views:
    sim = {k: (matplotlib.colors.to_rgb(v) if name == "Typical vision" else O.simulate(v, name))
           for k, v in cols.items()}
    d = {f"{a}-{b}": dist(sim[a], sim[b]) for a, b in itertools.combinations(sim, 2)}
    worst = min(d, key=d.get)
    rows.append((name, worst, round(d[worst])))
print(pd.DataFrame(rows, columns=["vision", "closest pair", "distance"]).to_string(index=False))
```
<!--output-->
```text
        vision   closest pair  distance
Typical vision    Shop-Social       108
    Protanopia Website-Social        88
  Deuteranopia Website-Social        80
    Tritanopia    Shop-Social        33
     Grayscale Website-Social        20
```

**Your turn.** For which type of vision does the closest pair become the most problematic? What would you do to keep the chart readable? (Direct labels, different markers, solid and dashed lines.)

### Application 1.7 — The contrasts of the palette, and text that passes (section 1.3.4)

**Goal.** Compute the contrasts of the palette on a white background, then **darken** a color until it can be used to write body text.

```python
def darken(hexa, target=4.5, background="#ffffff"):
    v = np.array(matplotlib.colors.to_rgb(hexa))
    while O.contrast(tuple(v), background) < target:
        v = v * 0.97                                   # reduce each primary by 3%
    return matplotlib.colors.to_hex(v)
for name, h in (("blue", O.BLUE), ("orange", O.ORANGE), ("aqua", O.AQUA),
                ("violet", O.VIOLET), ("red", O.RED)):
    dark = darken(h)
    print(f"{name:7s} on white: {O.contrast(h, '#ffffff'):4.1f} "
          f"-> {dark}: {O.contrast(dark, '#ffffff'):4.1f}")
```
<!--output-->
```text
blue    on white:  4.4 -> #2974d0:  4.7
orange  on white:  3.2 -> #be542a:  4.7
aqua    on white:  2.8 -> #15855d:  4.6
violet  on white:  8.6 -> #4a3aa7:  8.6
red     on white:  4.0 -> #cf4342:  4.6
```

**Your turn.** Which colors of the palette pass **as they are** for body text (at least 4.5:1)? Which darkened color would you keep for writing in orange? Why not simply blacken all the colors?

### Application 1.8 — A truncated axis and a cherry-picked period, measured (sections 1.4.1 and 1.4.5)

**Goal.** Measure what a truncated axis and a three-month window allow someone to say.

```python
l = x.merge(c["ret"][["line_id"]].assign(r=1), on="line_id", how="left").fillna({"r": 0})
rate = l.groupby("category")["r"].mean().mul(100).sort_values()    # % of lines returned
print(rate.round(1).to_string())
app = (rate - 5) / (rate.min() - 5)                 # apparent heights if the axis starts at 5%
print("highest / lowest category: axis at 5% ->", num(app.max(), 1),
      "; axis at zero ->", num(rate.max() / rate.min(), 2))
m = O.monthly_revenue(2025)
var = {k: m[k + 2] / m[k] - 1 for k in range(1, 11)}    # three-month window starting in month k
print("largest rise: starting in month", max(var, key=var.get), "->",
      num(max(var.values()) * 100, 1) + "%")
print("largest fall: starting in month", min(var, key=var.get), "->",
      num(min(var.values()) * 100, 1) + "%")
```
<!--output-->
```text
category
Stationery    5.4
Home          5.9
Décor         6.0
Bath          6.1
Cookware      6.1
Garden        6.2
highest / lowest category: axis at 5% -> 2.7 ; axis at zero -> 1.13
largest rise: starting in month 10 -> 53.1%
largest fall: starting in month 6 -> -15.9%
```

**Your turn.** For each case, write the **misleading** sentence and the **honest** sentence.

### Application 1.9 — A funnel plot of small counts (section 1.4.6)

**Goal.** Apply the funnel plot to the return rates of **all** channels and compare with the book's case, social media alone.

```python
g = l.groupby("product_id")["r"].agg(["size", "sum"]).rename(columns={"size": "n", "sum": "r"})
g["rate"] = g["r"] / g["n"]
p0 = g["r"].sum() / g["n"].sum()
e = np.sqrt(p0 * (1 - p0) / g["n"])
for name, z in (("95%", 1.96), ("99.8%", 3.09)):
    above, below = int((g["rate"] > p0 + z * e).sum()), int((g["rate"] < p0 - z * e).sum())
    print(f"{name} limit: {above} products above, {below} below")
print("counts from", num(g["n"].min()), "to", num(g["n"].max()), "lines;",
      "average rate", num(p0 * 100, 1) + "%")
```
<!--output-->
```text
95% limit: 3 products above, 4 below
99.8% limit: 0 products above, 0 below
counts from 200 to 1,628 lines; average rate 6.0%
```

**Your turn.** Compare with the book (section 1.4.6): why are there fewer "suspect" products with counts of 200 to 1,600 lines than with counts of 17 to 174? What do you conclude from the number of products above the 95% limit, compared with the number expected by chance (three out of one hundred and twenty)?

## Exercises

### Exercise 1.1 ⭐ — Six questions, six forms (section 1.1.1)

For each of the owner's questions, name the **family** of charts and the **form**: (a) "Which products sell best?" (b) "Have orders been rising over the past year?" (c) "How are order values distributed?" (d) "Does the weather affect sales?" (e) "Where do we lose money between the gross margin and operating income?" (f) "How many visitors do we lose between the visit and the payment?"

### Exercise 1.2 ⭐ — Ranking the encodings (section 1.1.2)

(a) Rank from most to least precise: color, length, area, position on a common scale, angle. (b) Compute the angle of an 8.9% slice and that of a 4.3% slice (100% = 360 degrees), then their ratio: is "twice as much" easy to read on a pie chart?

### Exercise 1.3 ⭐⭐ — A waterfall from revenue to operating income (section 1.1.4)

From the 2025 income statement, build the **steps** of a waterfall going from revenue before tax to operating income (purchases, stock change, then the seven expenses), and check that the steps add up to operating income.

### Exercise 1.4 ⭐ — Critiquing without drawing (section 1.2.1)

A colleague sends you a 3D pie chart with nine brightly colored slices, a legend on the right, a gradient background, a drop shadow, and no title, showing sales by city. List **eight flaws**, then propose the chart you would make.

### Exercise 1.5 ⭐⭐ — Three titles for one result (section 1.2.3)

The share of late deliveries exceeds 55% in December. (a) Compute the share of late deliveries in December and outside December. (b) Write a descriptive title, a headline title, and an exaggerated title. (c) Say why the third one should be ruled out.

### Exercise 1.6 ⭐⭐⭐ — Common or free scale? (section 1.2.5)

For the three channels, draw the monthly revenue of 2025 as **small multiples** twice: one row on a common scale, one row on free scales. Write what each row lets you say, and what it hides.

### Exercise 1.7 ⭐ — One gray that passes, one gray that fails (section 1.3.4)

One colleague suggests text in gray `#767676` on white, another in `#777777`. Compute the contrast ratio of each. Which one meets the 4.5:1 recommendation for body text?

### Exercise 1.8 ⭐⭐ — Red, green, blue for three channels (section 1.3.3)

Someone suggests red `#d62728`, green `#2ca02c`, and blue `#1f77b4` for the shop, the website, and social media. For the three forms of color blindness, measure the distance between each pair of colors. Which pair is the most exposed? Propose two remedies that do not change the palette.

### Exercise 1.9 ⭐ — A cut axis on the budget (section 1.4.1)

Actual revenue in 2025 (\$1,325 thousand) is compared with the budget (\$1,279 thousand) on bars whose axis starts at \$1,250 thousand. Compute the apparent height of the actual bar relative to the budget bar, and the actual ratio. Write the two sentences (misleading, honest).

### Exercise 1.10 ⭐⭐ — The same window, another cycle (section 1.4.5)

Someone announces: "sales have grown by 53% in three months". For **2023, 2024, and 2025**, compute the change from October to December, and the change from June to August. What do you conclude about the choice of the window?

### Exercise 1.11 ⭐⭐ — Rates and counts side by side (section 1.4.6)

Compute the share of late deliveries for each pair (carrier, delivery mode), with the count and the half-width of the 95% interval. Can the cells be ranked here without fearing chance? Why does the situation differ from that of the products in the book?

### Exercise 1.12 ⭐⭐ — Correlation and season (section 1.4.7)

Compute the monthly correlation between ad spend and orders over the 36 months, then **after removing the average of each calendar month** (from each value, subtract the average of the three years for the same month). What happens to the correlation? Write the honest title of the scatter plot.

### Exercise 1.13 ⭐⭐ — Simpson, quarter by quarter (section 1.4.9)

Compare average revenue per day with and without a promotion: overall, then **within the same quarter**. Write the message the owner should remember.

### Exercise 1.14 ⭐⭐⭐ — Auditing a dashboard page (section 1.4)

A page contains: (1) bars of sales by category whose axis starts at 90% of the smallest one; (2) two lines (ad spend, orders) on two axes; (3) a twelve-slice pie chart; (4) a return rate by product without counts; (5) the change in revenue "since September". For each element, fill in: **who is misled, by what, with what consequence, what fix**.

## Solutions

### Solution 1.1

For each question, here are the family and the form:

| Question | Family | Form |
|---|---|---|
| (a) best-selling products | comparing quantities | sorted horizontal bars (the top ten) |
| (b) have orders been rising over the past year? | change over time | monthly line, at least one full cycle |
| (c) how order values are distributed | distribution | histogram (or a box plot by channel) |
| (d) does the weather affect sales? | relationship between two variables | scatter plot (temperature, sales of the day) |
| (e) where do we lose money? | going from one total to another | waterfall |
| (f) visitors lost between visit and payment | conversion step by step | funnel bars |

### Solution 1.2

(a) From most to least precise: **position** on a common scale, **length**, **angle**, **area**, **color**.

```python
shares = pd.Series({"Bath": 8.9, "Stationery": 4.3})
ang = shares * 3.6
print(ang.round(1).to_string())
print("ratio of the angles:", num(ang["Bath"] / ang["Stationery"], 2))
```
<!--output-->
```text
Bath          32.0
Stationery    15.5
ratio of the angles: 2.07
```

(b) The ratio is 2.07: "twice as much". The angles (32 and 15.5 degrees) are **small**, and comparing two small angles is imprecise; on bars, one length is visibly double the other, without any calculation.

### Solution 1.3

```python
inc = c["inc"]; d = inc[inc["month"].str[:4] == "2025"].sum(numeric_only=True) / 1000   # $ thousand
steps = [("Revenue before tax", d["revenue_before_tax"]), ("Purchases", -d["purchases"]),
         ("Stock change", d["stock_change"])]
steps += [(name, -d[k]) for name, k in (("Staff", "staff_costs"), ("Rent and utilities", "rent_utilities"),
                                        ("Marketing", "marketing"), ("Delivery", "delivery"),
                                        ("Bank fees", "bank_fees"),
                                        ("Depreciation", "depreciation"), ("Other costs", "other_costs"))]
running = np.cumsum([v for _, v in steps])
for (name, v), cu in zip(steps, running):
    print(f"{name:20s} {v:9,.0f}  running total {cu:8,.0f}")
print("operating income:", round(d["operating_income"]), "| sum of the steps:", round(running[-1]))
```
<!--output-->
```text
Revenue before tax       1,104  running total    1,104
Purchases                 -685  running total      419
Stock change                -2  running total      417
Staff                     -141  running total      276
Rent and utilities         -65  running total      211
Marketing                  -73  running total      138
Delivery                   -32  running total      107
Bank fees                  -20  running total       87
Depreciation               -23  running total       64
Other costs                -24  running total       40
operating income: 40 | sum of the steps: 40
```

The steps add up to operating income: this is the test a waterfall must always pass. (The stock change is added with its sign: here it takes away \$2 thousand. What matters for a waterfall is that the steps **add up** exactly to the result; if the total differs, a sign is wrong, as you can see by flipping that of the stock.)

### Solution 1.4

Eight flaws: (1) **3D** distorts the angles; (2) **nine slices**: unreadable; (3) **bright colors** with no meaning; (4) a **legend** on the right that forces the eye to go back and forth; (5) a **gradient background** that reduces contrast; (6) a **drop shadow** that adds nothing; (7) **no title**, hence no message; (8) **neither values nor source**. The chart to make: **sorted horizontal bars** of the first eight cities plus "other cities" in gray, values as percentages at the end of the bars, a title such as "Two cities bring in more than a quarter of revenue" (13.9% and 12.4%, that is, 26.3%), and a source. (See 1.4.8.)

### Solution 1.5

(a) We separate December from the other months:

```python
deliv["dec"] = pd.to_datetime(deliv["order_date"]).dt.month == 12
t = deliv.groupby("dec")["late"].mean().mul(100)
print("outside December:", num(t[False], 1) + "% | December:", num(t[True], 1) + "%")
```
<!--output-->
```text
outside December: 21.6% | December: 55.5%
```

(b) **Descriptive**: "Share of late deliveries, December and other months". **Headline**: "In December, more than one parcel in two arrives late, against about one in five the rest of the year". **Exaggerated**: "Logistics collapses at the end of the year". (c) The third one asserts a **cause** and a **severity** that the chart does not show; the second says what is measured and lets the owner judge.

### Solution 1.6

```python
p = O.monthly_revenue(2025, "channel") / 1000
fig, axs = plt.subplots(2, 3, figsize=(10, 4.4), sharex=True)
for k, name in enumerate(p.columns):
    for row, shared in enumerate((True, False)):
        a = axs[row, k]; a.plot(p.index, p[name], color=O.BLUE, lw=2)
        a.set_title(name + (": common scale" if shared else ": free scale"), loc="left", fontsize=9)
        a.set_ylim(0, p.values.max() * 1.05 if shared else p[name].max() * 1.1)
        a.set_xticks([1, 6, 12]); a.set_xticklabels(["Jan.", "June", "Dec."])
for a in axs[:, 0]:
    a.set_ylabel("$ thousand")
fig.suptitle("Common scale: the website weighs the most; free scale: all three channels peak in December",
             x=0.01, ha="left", fontweight="bold", fontsize=10)
fig.tight_layout()
style.save(fig, "ch01-c-scales.png")
print((p.max() / p.min()).round(1).to_string())
```
<!--output-->
```text
figure: ch01-c-scales.png
channel
Shop       2.2
Social     3.7
Website    2.6
```

![The monthly revenue of 2025 for the three channels as small multiples, on a common scale at the top, on free scales at the bottom. Figure built with matplotlib (simulated data).](figures/ch01-c-scales.png)

**Common scale** (top row): we compare the **levels** (the website and the shop dominate, social media stays small), but the shape of social media flattens. **Free scale** (bottom row): we compare the **shapes** (the same season at the end of the year, an August dip for the website and for social media but not for the shop), but we lose the relative weight of the channels. The output gives the maximum/minimum ratio of each channel over the year: ×2.2 for the shop, ×3.7 for social media, ×2.6 for the website.

### Solution 1.7

```python
for h in ("#767676", "#777777"):
    print(h, round(O.contrast(h, "#ffffff"), 2))
```
<!--output-->
```text
#767676 4.54
#777777 4.48
```

Gray `#767676` gives **4.54:1**, above 4.5: it is acceptable for body text. Gray `#777777`, almost identical to the eye, gives **4.48:1**: it falls below the threshold. One shade of gray is enough to change the conclusion: that is why we **compute** instead of judging by eye.

### Solution 1.8

```python
cols = {"red": "#d62728", "green": "#2ca02c", "blue": "#1f77b4"}
dist = lambda a, b: round(float(np.linalg.norm((np.array(a) - np.array(b)) * 255)))
pairs = list(itertools.combinations(cols, 2))
for name in ("Protanopia", "Deuteranopia", "Tritanopia"):
    sim = {k: O.simulate(v, name) for k, v in cols.items()}
    print(f"{name:14s}", {f"{a}-{b}": dist(sim[a], sim[b]) for a, b in pairs})
rgb = {k: matplotlib.colors.to_rgb(v) for k, v in cols.items()}
print("typical vision", {f"{a}-{b}": dist(rgb[a], rgb[b]) for a, b in pairs})
```
<!--output-->
```text
Protanopia     {'red-green': 89, 'red-blue': 149, 'green-blue': 176}
Deuteranopia   {'red-green': 30, 'red-blue': 165, 'green-blue': 150}
Tritanopia     {'red-green': 298, 'red-blue': 289, 'green-blue': 22}
typical vision {'red-green': 209, 'red-blue': 244, 'green-blue': 143}
```

The red-green pair collapses in deuteranopia (30, against 209 in typical vision) and stays weak in protanopia (89); in tritanopia, it is the green-blue pair that becomes the closest (22). Two remedies **without changing the palette**: (1) **label** the lines or bars **directly** with the name of the channel; (2) **back up** the color with a **marker** (circle, square, triangle) or a **line style** (solid, dashed). If the palette may be touched, you can also vary the **lightness** (a lighter green, a darker red).

### Solution 1.9

```python
actual, budget = 1324.76, 1278.70                                  # $ thousand
print("apparent height:", num((actual - 1250) / (budget - 1250), 1),
      "| actual ratio:", num(actual / budget, 3), f"(+{(actual / budget - 1) * 100:.1f}%)")
```
<!--output-->
```text
apparent height: 2.6 | actual ratio: 1.036 (+3.6%)
```

**Misleading**: "Actual revenue crushes the budget" (a bar 2.6 times as tall). **Honest**: "Revenue is 3.6% above budget (\$1,325 against \$1,279 thousand)", with an axis at zero.

### Solution 1.10

```python
for yr in (2023, 2024, 2025):
    m = O.monthly_revenue(yr)
    print(yr, "Oct->Dec:", num((m[12] / m[10] - 1) * 100, 1) + "%",
          "| June->Aug:", num((m[8] / m[6] - 1) * 100, 1) + "%")
```
<!--output-->
```text
2023 Oct->Dec: 53.0% | June->Aug: -13.8%
2024 Oct->Dec: 54.7% | June->Aug: -21.5%
2025 Oct->Dec: 53.1% | June->Aug: -15.9%
```

The rise from October to December (53% to 55%) comes back **every year**, and so does the fall from June to August (from −14% to −22%): these are **seasons**. Announcing either one without showing the previous years suggests an event where there is only a calendar. (We saw in 1.4.5 that you need a full cycle and a comparison with the same month of the previous year.)

### Solution 1.11

```python
t = deliv.groupby(["carrier", "delivery_mode"])["late"].agg(["size", "mean"])
t = t.rename(columns={"size": "n", "mean": "rate"})
t["± 95%"] = 1.96 * np.sqrt(t["rate"] * (1 - t["rate"]) / t["n"])
pct = t.assign(rate=t["rate"] * 100, **{"± 95%": t["± 95%"] * 100})
print(pct.sort_values("rate", ascending=False).round(1).to_string())
```
<!--output-->
```text
                            n  rate  ± 95%
carrier   delivery_mode                   
Carrier C Pickup point   1397  66.9    2.5
          Home delivery  2099  42.0    2.1
          Store pickup    275  38.9    5.8
Carrier B Pickup point   2571  38.0    1.9
Carrier A Pickup point   3342  23.5    1.4
Carrier B Home delivery  3873  20.2    1.3
          Store pickup    471  17.6    3.4
Carrier A Home delivery  4765  11.4    0.9
          Store pickup    627  10.8    2.4
```

Here, the nine cells have **several hundred to several thousand** deliveries; the half-widths range from 0.9 to 5.8 points, while the rates range from 10.8% to 66.9%: the ranking is **reliable** as a whole. The exceptions are a few neighboring ranks that involve store pickup, the cells with the smallest counts: 38.9% cannot be separated from 42.0% or from 38.0%, nor 17.6% from 20.2%, nor 10.8% from 11.4%. For the products in the book, the counts run from 17 to 174 lines and the rates are close to one another (6.7% on average): the gaps between products are of the same order as the intervals. The rule is the same; it is the **counts** and the **gaps** that decide.

### Solution 1.12

```python
j2 = j.assign(month=j["date"].dt.to_period("M"))
mo = j2.groupby("month").agg(ads=("ad_spend", "sum"), orders=("order_count", "sum"))
mo["mn"] = mo.index.month
res = mo[["ads", "orders"]] - mo.groupby("mn")[["ads", "orders"]].transform("mean")   # remove the season
print("raw correlation:", num(np.corrcoef(mo["ads"], mo["orders"])[0, 1], 2),
      "| after removing the season:", num(np.corrcoef(res["ads"], res["orders"])[0, 1], 2))
```
<!--output-->
```text
raw correlation: 0.81 | after removing the season: -0.11
```

The raw correlation (0.81) **disappears** once the season is removed (it becomes slightly negative: with 36 months, a value this small is of the order of noise). The honest title: "Ad spend and orders rise together at the end of the year; once the season is removed, no visible relationship remains".

### Solution 1.13

```python
j3 = j.assign(q=j["date"].dt.quarter)
overall = j3.groupby("promo_active")["revenue"].mean()
quarter = j3.groupby(["q", "promo_active"])["revenue"].mean().unstack()
print("overall:", overall.round(0).to_dict(), "->", num((overall[1] / overall[0] - 1) * 100, 1) + "%")
print(((quarter[1] / quarter[0] - 1) * 100).round(1).to_string())
```
<!--output-->
```text
overall: {0: 3339.0, 1: 3300.0} -> -1.2%
q
1     3.6
2     5.2
3     6.7
4    11.4
```

Overall, promotions seem to **lose** 1.2%; **within the same quarter**, they gain between 3.6% and 11.4% of revenue per day. The message: "The overall comparison is distorted by the calendar (promotions never fall in December, the best month); within the same season, a promotion day brings in more revenue." (The question of the **margin**, which the discounts eat into, is another story, covered in Volume III.)

### Solution 1.14

Here is the audit, element by element:

| Element | Who is misled | By what | Consequence | Fix |
|---|---|---|---|---|
| (1) bars with a cut axis | the owner | the length of the bars (1.4.1) | small gaps perceived as huge | axis at zero, values written |
| (2) dual axis | the management | two chosen scales (1.4.4) | "advertising sells" | two charts or a scatter plot, mention of the season |
| (3) twelve-slice pie chart | the area manager | neighboring angles (1.4.8) | wrong ranking | sorted bars, "other" in gray |
| (4) rate without counts | the purchasing manager | small counts (1.4.6) | product withdrawn by mistake | counts displayed, funnel plot |
| (5) "since September" | the lender | choice of endpoints (1.4.5) | seasonal slope extrapolated | at least one year, comparison with the same month |


---

# Chapter 2: Dashboards — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 2 of the book. It contains **eight guided applications** (star schema, measures, a Tableau-style worksheet, a page with a date parameter, contrast, DAX equivalents, row-level security, choosing a tool) and **twelve exercises** of increasing difficulty (⭐ think, ⭐⭐ think then compute, ⭐⭐⭐ a more open study), all with **solutions** at the end of the chapter. The data are **simulated**. Power BI, Tableau, Looker, Metabase, Superset, and Qlik are **not run**: everything that is checked here is checked with pandas and SQL. The file is **self-contained**: a single cell reloads everything.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch02 as O
d = O.load(os.environ["DATA"])
star = O.star_schema(d)
facts = star["fact_sales"]
sales = d["sales"]
v25 = sales[sales["year"] == 2025]
weekly = O.weekly_series(d)
print(len(facts), "fact rows |", len(weekly), "weeks |", f"2025 revenue: ${v25['amount'].sum():,.0f}")
```
<!--output-->
```text
83905 fact rows | 157 weeks | 2025 revenue: $1,324,764
```

## Applications

### Application 2.1 — The star schema and its check (section 2.1.2)

**Goal.** Check a star schema, see what happens when it breaks, and measure the effect of a key that is not unique.

**Step 1: the basic check.** The row counts, the uniqueness of the keys, and the orphan rows of each dimension.

```python
print(O.check_star(star).to_string(index=False))
```
<!--output-->
```text
   dimension  rows  unique_key  orphan_facts
    dim_date  1096        True             0
 dim_product   120        True             0
dim_customer  6000        True             0
 dim_channel     3        True             0
```

**Step 2: a dimension with missing rows.** We remove three products from the dimension (the top three by revenue in 2025: 86, 87, and 82) and look at what becomes of the check, then at what would be lost by a dashboard whose join **keeps only the matches**.

```python
dim_cut = star["dim_product"][~star["dim_product"]["product_id"].isin([86, 87, 82])]
star_2 = {**star, "dim_product": dim_cut}
print(O.check_star(star_2).query("dimension == 'dim_product'").to_string(index=False))
kept = facts.merge(dim_cut[["product_id"]], on="product_id", how="inner")
before, after = facts["amount"].sum(), kept["amount"].sum()
print(f"revenue before: ${before:,.0f} | after an inner join: ${after:,.0f}"
      f" | lost: ${before - after:,.0f}")
```
<!--output-->
```text
  dimension  rows  unique_key  orphan_facts
dim_product   117        True          3235
revenue before: $3,653,157 | after an inner join: $3,222,338 | lost: $430,819
```

**Step 3: the key that multiplies.** We link the facts to the dimension **by name** and check the total.

```python
dim_name = star["dim_product"][["product_id", "product_name"]]
by_name = (facts.merge(dim_name, on="product_id").drop(columns="product_id")
           .merge(dim_name.drop(columns="product_id"), on="product_name"))
print(len(facts), "->", len(by_name), "| revenue:",
      round(facts["amount"].sum()), "->", round(by_name["amount"].sum()))
print("names shared by more than one product:",
      int((dim_name.groupby("product_name").size() > 1).sum()),
      "out of", dim_name["product_name"].nunique())
```
<!--output-->
```text
83905 -> 167810 | revenue: 3653157 -> 7306315
names shared by more than one product: 60 out of 60
```

**Reading the result.** The three products removed leave **3,235 orphan rows**: an inner join would make them disappear, and the dashboard would lose **\$430,819** of revenue without any message. Conversely, joining by name **doubles** the total (\$3,653,157 becomes \$7,306,315) because each of the 60 names is shared by two products. Both mistakes have the same remedy: check the row counts and the uniqueness of the keys **before** you calculate.

**To conclude.** Write in two sentences what you would tell the owner if the total on the page did not match the total in the accounts: the first three questions to ask about the model.

### Application 2.2 — Measures, ratios, and totals (section 2.1.3)

**Goal.** Write a single "measure" function, apply it in several filter contexts, and check when a total is the sum of the rows.

**Step 1: one recipe, several contexts.** The function returns the revenue, the distinct orders, the average order value, and the margin rate **for the rows it is given**.

```python
def measures(t):
    rev, n = t["amount"].sum(), t["order_id"].nunique()
    return pd.Series({"revenue": rev, "orders": n, "order_value": rev / n,
                      "margin_rate": t["margin_before_tax"].sum() / (rev / 1.2)})
contexts = {"all": v25, "Website": v25[v25["channel"] == "Website"],
            "Garden": v25[v25["category"] == "Garden"],
            "Garden on the Website": v25[(v25["category"] == "Garden")
                                         & (v25["channel"] == "Website")]}
print(pd.DataFrame({k: measures(t) for k, t in contexts.items()}).T.round(4))
```
<!--output-->
```text
                          revenue   orders  order_value  margin_rate
all                    1324763.72  12946.0     102.3300       0.3796
Website                 617715.45   6078.0     101.6314       0.3788
Garden                  353954.64   4315.0      82.0289       0.3827
Garden on the Website   166201.16   1991.0      83.4762       0.3831
```

**Step 2: additive or not?** We compare the total with the **sum of the rows** of a pivot table, by channel and then by category.

```python
total = measures(v25)
for dim in ["channel", "category"]:
    tab = v25.groupby(dim).apply(measures)
    print(dim, "| orders: total", int(total["orders"]), "vs sum of the rows", int(tab["orders"].sum()),
          "| revenue: total", round(total["revenue"]), "vs sum", round(tab["revenue"].sum()))
```
<!--output-->
```text
channel | orders: total 12946 vs sum of the rows 12946 | revenue: total 1324764 vs sum 1324764
category | orders: total 12946 vs sum of the rows 25163 | revenue: total 1324764 vs sum 1324764
```

**Step 3: averaging a ratio.** We compare the **overall** margin rate with the **mean** of the category rates, then with the mean **weighted** by revenue.

```python
tab = v25.groupby("category").apply(measures)
print("overall:", round(measures(v25)["margin_rate"], 4),
      "| simple mean:", round(tab["margin_rate"].mean(), 4),
      "| mean weighted by revenue:",
      round(np.average(tab["margin_rate"], weights=tab["revenue"]), 4))
```
<!--output-->
```text
overall: 0.3796 | simple mean: 0.3753 | mean weighted by revenue: 0.3796
```

**Reading the result.** The order value for Garden (\$82.03) is lower than the shop's (\$102.33) because the measure divides the revenue **of Garden** by the orders that **contain** Garden products: a filter context changes the scope of the count, not only the sum. The number of orders is **additive over channels** (each order has a single channel: 12,946 on both sides) but **not over categories** (25,163 against 12,946). Finally, the mean of the margin rates weighted by revenue gives back exactly the overall rate (37.96%), while the simple mean strays from it (37.53%): "sum over sum" **is** a weighted mean.

**To conclude.** One of the two dimensions (channel or category) makes the count of orders additive, the other does not: which one, and why? What does that change for the total of a pivot table?

### Application 2.3 — A Tableau-style worksheet (section 2.2)

**Goal.** Reproduce table calculations and a level of detail expression in pandas.

**Step 1: shares of the row and of the total.** Revenue by category and by channel, then two "percents of total": within the category (each row sums to 100%) and within the whole.

```python
f = v25.pivot_table(index="category", columns="channel", values="amount", aggfunc="sum")
share_category = f.div(f.sum(axis=1), axis=0) * 100
share_whole = f / f.to_numpy().sum() * 100
print("share of each channel within the category (%)\n", share_category.round(1))
print("share of the whole (%), sum =", round(share_whole.to_numpy().sum(), 1),
      "\n", share_whole.round(1))
```
<!--output-->
```text
share of each channel within the category (%)
 channel     Shop  Social  Website
category                         
Bath        41.4    11.6     46.9
Cookware    42.2    10.8     47.0
Décor       43.2    10.8     45.9
Garden      42.1    10.9     47.0
Home        42.4    11.4     46.2
Stationery  41.8    10.3     47.9
share of the whole (%), sum = 100.0 
 channel     Shop  Social  Website
category                         
Bath         3.7     1.0      4.2
Cookware     7.4     1.9      8.3
Décor        8.4     2.1      9.0
Garden      11.3     2.9     12.5
Home         9.7     2.6     10.6
Stationery   1.8     0.4      2.0
```

**Step 2: rank and moving average.** The rank of the categories **within each channel**, then, for the Website channel, the four-week moving average.

```python
print(f.rank(ascending=False).astype(int))
web = sales[sales["channel"] == "Website"]
web = web.assign(wk=web["order_date"].dt.to_period("W-SUN").dt.start_time)
web_weekly = web.groupby("wk")["amount"].sum()
print(pd.DataFrame({"week": web_weekly.tail(4),
                    "moving average 4": web_weekly.rolling(4).mean().tail(4)}).round(0))
```
<!--output-->
```text
channel     Shop  Social  Website
category                         
Bath           5       5        5
Cookware       4       4        4
Décor          3       3        3
Garden         1       1        1
Home           2       2        2
Stationery     6       6        6
               week  moving average 4
wk                                   
2025-12-08  20293.0           18881.0
2025-12-15  20888.0           20545.0
2025-12-22  21582.0           21367.0
2025-12-29   4581.0           16836.0
```

**Step 3: a FIXED level of detail.** The total of each customer, then the number of customers who spend more than \$1,000, by the channel where they spent the most.

```python
cust_channel = v25.groupby(["customer_id", "channel"])["amount"].sum().reset_index()
cust_total = cust_channel.groupby("customer_id")["amount"].transform("sum")
main = (cust_channel.loc[cust_channel.groupby("customer_id")["amount"].idxmax()]
        .assign(total=lambda t: cust_total.loc[t.index]))
big = main[main["total"] > 1000]
print(len(big), "customers above $1,000 out of", len(main))
print(big["channel"].value_counts().to_string())
```
<!--output-->
```text
204 customers above $1,000 out of 3875
channel
Website    113
Shop        82
Social       9
```

**Reading the result.** The split between channels is almost the same in every category (the website accounts for 45.9% to 47.9% of each) and the **rank** of the categories is identical in the three channels: the channel does not explain the differences between categories. An absence of difference is a result: a chart broken down by channel would bring the owner nothing. Note also the last row of step 2: the week of December 29 is **incomplete** (three days), its moving average collapses, and an automatic page must **exclude** incomplete weeks. Finally, 204 customers out of 3,875 spent more than \$1,000 in 2025, mostly through the website (113) and the shop (82).

**To conclude.** For each calculation in steps 1 to 3, say whether it is a **table calculation** (depends on the displayed structure) or a **level of detail** expression (independent of it).

### Application 2.4 — The owner's page for any week (section 2.3.3)

**Goal.** Give the page a **parameter**: a function that returns the numbers of a given week and its alerts.

**Step 1: the function.** For each week: the revenue, its change on last year, and, for the two alert metrics, the value, the usual level, and the status.

```python
def cards(week):
    t = pd.Timestamp(week)
    k, _ = O.week_kpis(d, t)
    tw, ly = k["this_week"], k["last_year"]
    out = {"revenue ($ thousand)": tw["revenue"] / 1000,
           "revenue change": tw["revenue"] / ly["revenue"] - 1}
    for name, side in [("on_time", "low"), ("stockout", "high")]:
        m, low, high = O.limits(weekly[name], t)
        out[name] = tw[name]; out[name + " usual"] = m
        out[name + " alert"] = int(tw[name] < low if side == "low" else tw[name] > high)
    return pd.Series(out)
weeks = ["2025-06-23", "2025-09-01", "2025-11-24", "2025-12-01",
         "2025-12-08", "2025-12-15", "2025-12-22"]
print(pd.DataFrame({s: cards(s) for s in weeks}).round(3).to_string())
```
<!--output-->
```text
                      2025-06-23  2025-09-01  2025-11-24  2025-12-01  2025-12-08  2025-12-15  2025-12-22
revenue ($ thousand)      23.958      27.166      39.551      46.088      39.088      42.729      44.168
revenue change            -0.115       0.151       0.170       0.293       0.037       0.129       0.349
on_time                    0.738       0.804       0.784       0.749       0.490       0.462       0.445
on_time usual              0.748       0.782       0.783       0.783       0.786       0.775       0.763
on_time alert              0.000       0.000       0.000       0.000       1.000       1.000       1.000
stockout                   0.036       0.107       0.157       0.293       0.207       0.121       0.350
stockout usual             0.049       0.046       0.061       0.064       0.073       0.079       0.084
stockout alert             0.000       0.000       0.000       1.000       0.000       0.000       1.000
```

**Step 2: the sentences.** An alert is useful only if it is read: we turn it into a sentence.

```python
def sentence(s):
    c = cards(s)
    msgs = []
    if c["on_time alert"]:
        msgs.append(f"on-time deliveries: {c['on_time']:.0%} (usual {c['on_time usual']:.0%})")
    if c["stockout alert"]:
        msgs.append(f"stockouts: {c['stockout']:.0%} (usual {c['stockout usual']:.0%})")
    return f"week of {s}: " + ("; ".join(msgs) if msgs else "nothing to report")
for s in weeks:
    print(sentence(s))
```
<!--output-->
```text
week of 2025-06-23: nothing to report
week of 2025-09-01: nothing to report
week of 2025-11-24: nothing to report
week of 2025-12-01: stockouts: 29% (usual 6%)
week of 2025-12-08: on-time deliveries: 49% (usual 79%)
week of 2025-12-15: on-time deliveries: 46% (usual 77%)
week of 2025-12-22: on-time deliveries: 45% (usual 76%); stockouts: 35% (usual 8%)
```

**Reading the result.** The delivery alert goes off from the week of December 8 (49% against a usual 79%) and lasts at least three weeks. The stockout alert goes off earlier, in the week of December 1 (29% against 6%), goes quiet, then comes back in the week of December 22 (35% against 8%). In between, the 20.7% of the week of December 8 is no longer enough: the peak of December 1 has entered the 26 reference weeks and **widened the limits** (20.7% would have crossed the previous week's limit, 19.7%). A crisis that lasts ends up passing for the usual state of affairs. Conversely, the week of June 23 is **down** 11.5% on last year without any alert being raised: the page does not confuse a change in sales with something that is not working.

**To conclude.** Over these seven weeks, on what date does each alert go off? Which one could have warned the owner first, and how many weeks before the other?

### Application 2.5 — Contrast and readability (section 2.3.4)

**Goal.** Measure the contrast of a page's colors and correct those that fall short.

**Step 1: the measurement.** The contrast ratio between two colors; we apply it to the colors of the book's palette, on the white background of the cards and on the pink background of the alert area.

```python
def contrast(a, b="#ffffff"):
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted([lum(a), lum(b)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)
colors = {"blue": "#2a78d6", "orange": "#eb6834", "green": "#1baf7a", "red": "#e34948",
          "mid gray": "#898781", "text gray": "#52514e"}
tab = pd.DataFrame({"on white": {k: contrast(c) for k, c in colors.items()},
                    "on pink": {k: contrast(c, "#fdecec") for k, c in colors.items()}})
print(tab.round(2))
```
<!--output-->
```text
           on white  on pink
blue           4.42     3.87
orange         3.20     2.80
green          2.82     2.46
red            3.95     3.46
mid gray       3.59     3.14
text gray      7.94     6.95
```

**Step 2: the correction.** For the text colors below 4.5:1, we **darken** the color step by step until it reaches the threshold on the pink background.

```python
def darken(c, background, threshold=4.5):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    while contrast(f"#{r:02x}{g:02x}{b:02x}", background) < threshold:
        r, g, b = int(r * 0.97), int(g * 0.97), int(b * 0.97)
    return f"#{r:02x}{g:02x}{b:02x}"
for name in ["green", "red", "mid gray"]:
    new = darken(colors[name], "#fdecec")
    print(name, colors[name], "->", new, round(contrast(new, "#fdecec"), 2))
```
<!--output-->
```text
green #1baf7a -> #107953 4.74
red #e34948 -> #c13c3c 4.62
mid gray #898781 -> #6c6a65 4.73
```

**Reading the result.** On a white background, only the text gray (7.94:1) reaches 4.5:1; the blue comes very close (4.42) and is suitable for lines. On the pink background of the alert area, **all** the bright colors are below 4.5:1. The green (2.82) and the orange (3.20) are **unusable for text**: keep them for fills accompanied by a label. The corrected colors are #107953 for the green (4.74), #c13c3c for the red (4.62), and #6c6a65 for the gray (4.73); this dark green and this dark red are those of the texts on the owner's page.

**To conclude.** Write the color rule that you would give to a team: for which elements (text, line, fill) is the threshold 4.5:1, and for which is it 3:1?

### Application 2.6 — From DAX to pandas (section 2.4.1)

**Goal.** Check in pandas what time comparison measures should display.

**Step 1: "year to date" and "same period last year".** A function that computes the total from January 1 up to a given day, applied to the ends of the quarters.

```python
def year_to_date(year, month_day):
    end = pd.Timestamp(f"{year}-{month_day}")
    t = facts[(facts["date"] >= f"{year}-01-01") & (facts["date"] <= end)]
    return t["amount"].sum()
ends = ["03-31", "06-30", "09-30", "12-31"]
tab = pd.DataFrame({"2024": [year_to_date(2024, m) for m in ends],
                    "2025": [year_to_date(2025, m) for m in ends]}, index=ends)
tab["growth"] = tab["2025"] / tab["2024"] - 1
print(tab.round(3).to_string())
```
<!--output-->
```text
             2024        2025  growth
03-31   225969.34   251608.69   0.113
06-30   522363.05   562391.37   0.077
09-30   798738.15   876963.34   0.098
12-31  1189461.17  1324763.72   0.114
```

**Step 2: the period mistake.** We compare the total to the end of September 2025 with the **annual** total of 2024, then with its total over the **same period**.

```python
c25 = year_to_date(2025, "09-30")
print("against the whole of 2024:", round(c25 / year_to_date(2024, "12-31") - 1, 3))
print("against the end of September 2024:", round(c25 / year_to_date(2024, "09-30") - 1, 3))
```
<!--output-->
```text
against the whole of 2024: -0.263
against the end of September 2024: 0.098
```

**Step 3: the equivalent of DIVIDE.** We compute the monthly growth of each product in 2025; when the previous month is zero, the division gives infinity, which we replace with a missing value.

```python
m = v25.pivot_table(index="product_id", columns="month", values="amount", aggfunc="sum", fill_value=0)
growth = (m / m.shift(1, axis=1) - 1).iloc[:, 1:]
print("divisions by zero:", int(np.isinf(growth.to_numpy()).sum()), "out of", growth.size, "cells")
growth = growth.replace([np.inf, -np.inf], np.nan)
print("defined growth rates:", int(growth.notna().to_numpy().sum()),
      "| median:", round(float(np.nanmedian(growth.to_numpy())), 3))
```
<!--output-->
```text
divisions by zero: 2 out of 1320 cells
defined growth rates: 1318 | median: 0.057
```

**Reading the result.** Over like periods, the growth of the year to date stays between +7.7% and +11.4% depending on the cutoff date; compared with the whole of 2024, it becomes −26.3%, an absurdity caused by the period. In the product × month grid, 2 divisions out of 1,320 cells hit a zero denominator: without replacement, these infinities would distort a mean or a chart. The median of the defined monthly growth rates is +5.7%.

**To conclude.** Write down what your page will display when the growth rate is not defined, and why this choice is a decision about a definition.

### Application 2.7 — Row-level security (section 2.4.3)

**Goal.** Build views by role, write the check that proves they are complete, and watch it detect a badly classified piece of data.

**Step 1: the permissions table and the view.** A dynamic role: the table says who sees which region.

```python
permissions = pd.DataFrame({
    "user": ["management"] * 4 + ["mgr_1", "mgr_3", "mgr_12", "mgr_12"],
    "region": ["Region 1", "Region 2", "Region 3", "Region 4",
               "Region 1", "Region 3", "Region 1", "Region 2"]})
def rows_with_region(dim_customer):
    return (facts[facts["date"] >= "2025-01-01"]
            .merge(dim_customer[["customer_id", "region"]], on="customer_id", how="left"))
f25 = rows_with_region(star["dim_customer"])
view = lambda u, t=f25: t[t["region"].isin(permissions.loc[permissions["user"] == u, "region"])]
print({u: round(view(u)["amount"].sum())
       for u in ["management", "mgr_1", "mgr_3", "mgr_12", "unknown"]})
```
<!--output-->
```text
{'management': 1324764, 'mgr_1': 511532, 'mgr_3': 537175, 'mgr_12': 641872, 'unknown': 0}
```

**Step 2: the check.** Two tests: management's view equals the total, and no row is "invisible" (no row without a region).

```python
def check(t, permissions):
    allowed = permissions.loc[permissions["user"] == "management", "region"]
    full_view = t[t["region"].isin(allowed)]
    return {"management view = total": bool(np.isclose(full_view["amount"].sum(), t["amount"].sum())),
            "rows without a region": int(t["region"].isna().sum())}
print(check(f25, permissions))
```
<!--output-->
```text
{'management view = total': True, 'rows without a region': 0}
```

**Step 3: badly classified data.** We erase the region of 60 customers (an unknown city), run the check again, then correct with an "Unclassified" region **that only management sees**.

```python
damaged = star["dim_customer"].copy()
damaged.loc[damaged.sample(60, random_state=3).index, "region"] = np.nan
f_damaged = rows_with_region(damaged)
hidden = f_damaged.loc[f_damaged["region"].isna(), "amount"].sum()
print("damaged:", check(f_damaged, permissions), f"| invisible revenue: ${hidden:,.0f}")
f_fixed = f_damaged.assign(region=f_damaged["region"].fillna("Unclassified"))
extra = pd.DataFrame({"user": ["management"], "region": ["Unclassified"]})
permissions_c = pd.concat([permissions, extra], ignore_index=True)
unclassified = f_fixed.loc[f_fixed["region"] == "Unclassified", "amount"].sum()
print("fixed:", check(f_fixed, permissions_c) | {"Unclassified revenue": round(unclassified)})
```
<!--output-->
```text
damaged: {'management view = total': False, 'rows without a region': 282} | invisible revenue: $12,368
fixed: {'management view = total': True, 'rows without a region': 0, 'Unclassified revenue': 12368}
```

**Reading the result.** With 60 badly classified customers, 282 fact rows (\$12,368) disappear from the views of **all** the managers, without any message: only the "rows without a region" check reveals it. The "Unclassified" region restores completeness, but it must be visible only to management (otherwise a manager would see customers who are not theirs), and it creates a **task**: classify these customers.

**To conclude.** Why must the "Unclassified" region be visible only to management? What would happen without the "rows without a region" test?

### Application 2.8 — Choosing a tool (section 2.5)

**Goal.** Weight criteria, then test the **robustness** of the ranking when the weights change.

**Step 1: the score.** Three fictional options scored from 1 to 5 on four criteria.

```python
scores = pd.DataFrame({"cost": [5, 2, 4], "ease": [4, 3, 2], "governance": [2, 5, 3],
                       "flexibility": [2, 4, 5]}, index=["A", "B", "C"])
weights = pd.Series({"cost": 3, "ease": 3, "governance": 2, "flexibility": 2})
print((scores @ weights).sort_values(ascending=False))
```
<!--output-->
```text
A    35
C    34
B    33
dtype: int64
```

**Step 2: random weights.** We draw 2,000 sets of weights at random (summing to 1) and count how often each option wins.

```python
rng = np.random.default_rng(7)
draws = rng.dirichlet(np.ones(4), 2000)
results = draws @ scores.to_numpy().T
winners = (pd.Series(np.array(scores.index)[results.argmax(axis=1)])
           .value_counts(normalize=True).sort_index())
print((winners * 100).round(1).to_string())
```
<!--output-->
```text
A    32.6
B    40.2
C    27.2
```

**Step 3: the weight that tips the balance.** We vary the weight of governance from 0 to 6, keeping the others, and note the first weight at which B becomes better than A.

```python
for g in range(0, 7):
    s = scores @ weights.mask(weights.index == "governance", g)
    print(g, s.idxmax(), s.round(0).to_dict())
```
<!--output-->
```text
0 A {'A': 31, 'B': 23, 'C': 28}
1 A {'A': 33, 'B': 28, 'C': 31}
2 A {'A': 35, 'B': 33, 'C': 34}
3 B {'A': 37, 'B': 38, 'C': 37}
4 B {'A': 39, 'B': 43, 'C': 40}
5 B {'A': 41, 'B': 48, 'C': 43}
6 B {'A': 43, 'B': 53, 'C': 46}
```

**Reading the result.** With the starting weights, A wins by a single point (35 against 34 and 33). Over 2,000 random sets of weights, **B wins 40.2%** of the time, A 32.6%, and C 27.2%: no option dominates, and B overtakes A as soon as governance weighs 3. The honest recommendation is therefore "the choice depends on how much governance matters", rather than "A is the best".

**To conclude.** Write a recommendation in three sentences that **quotes** the robustness of the ranking and not only the ranking.

## Exercises

### Exercise 2.1 ⭐ — Fact or dimension? (section 2.1.2)

For each of the following columns, say whether it belongs to the **fact table** or to a **dimension** (and which one): `quantity`, `category`, `amount`, `region`, `month`, `type` (physical or online), `purchase_cost`, `discount_pct`. A column may be ambiguous: justify in one sentence.

### Exercise 2.2 ⭐⭐ — A dimension that contains duplicates (section 2.1.2)

Ten duplicate rows are added to the customer dimension (the first ten customers, copied). **Before computing**, predict the number of fact rows and the gap in revenue after joining the facts to this dimension. Then check with pandas, and write the (one-line) check that would have flagged the problem.

### Exercise 2.3 ⭐ — Measure or calculated column? (section 2.1.3)

Classify each need, with a justification, as a **calculated column** or a **measure**: (a) the margin of an order line; (b) the margin rate of a category; (c) the number of distinct customers in a month; (d) the year of a date; (e) the average order value of the selected channel; (f) a customer's age band.

### Exercise 2.4 ⭐⭐ — Shares and ranks by channel (section 2.2.2)

For each channel, compute the **share of each category** in the channel's revenue (a single statement with `transform`), then the **rank** of each category within the channel. Does a category change rank, or share, from one channel to another? What do you conclude for a dashboard: is the channel a good way to break down the numbers?

### Exercise 2.5 ⭐⭐ — A level of detail: customers by frequency (section 2.2.2)

For 2025, compute the **number of orders per customer** (the "customer" level), then the **average revenue per customer** by this frequency (1 order, 2, 3 or more). Would the mean of the lines have answered the same question?

### Exercise 2.6 ⭐ — The logistics manager's decision (section 2.3.1)

A (fictional) logistics manager wants a dashboard. Write, as in the table of 2.3.1, **four rows**: decision, question, metric (with a one-sentence definition), and action threshold. Say what you will **not put** on the page, and why.

### Exercise 2.7 ⭐⭐ — Which reference for which metric? (section 2.3.3)

For the week of December 22, 2025, compute for **website conversion**, **stockouts**, and **on-time deliveries**: the value, the usual level (the previous 26 weeks), the limits at three standard deviations, and the status (outside the limits or not). Which reference (the usual level or last year) do you choose for each, and why?

### Exercise 2.8 ⭐⭐ — A dictionary that tests itself (section 2.3.5)

Write the KPI dictionary of the owner's page as a `DataFrame` (name, definition, source, owner), then an **automatic test** that checks that each column of `weekly` used on the page has an entry, and that no entry is empty.

### Exercise 2.9 ⭐⭐⭐ — An acceptance test that finds the error (section 2.3.5)

You are given a "dashboard" whose numbers come from a table in which 200 fact rows were **duplicated by mistake**. Write an acceptance test that compares, for the week of December 22, 2025, the revenue, the orders, and the average order value computed by **two routes** (pandas, and SQL on a table deduplicated by `line_id`), then find the duplicated rows.

### Exercise 2.10 ⭐⭐ — Like periods (section 2.4.1)

A colleague claims that "revenue for 2025 to the end of June is down 53% on 2024". Find how they computed it, explain the mistake, and give the right number. Do the same for a quarter (the third) taken on its own.

### Exercise 2.11 ⭐⭐⭐ — Permissions: the case that slips through (section 2.4.3)

The permissions table contains a typo: "Region3" (without the space) instead of "Region 3" for `mgr_3`. Show what `mgr_3` sees, write a check that **detects** the regions of the permissions table that are absent from the model, and propose two protections (one in the data, one in the process).

### Exercise 2.12 ⭐⭐ — Weight your own criteria (section 2.5.2)

Choose **five criteria** and **three options** from your own context (real or imaginary), score the options from 1 to 5, compute the weighted score, then test the robustness of the ranking with 1,000 random sets of weights. Write a five-line recommendation.

## Solutions

### Solution 2.1

Here is where each column belongs.

| Column | Where | Why |
|-----------------|---------------------|------------------------------------|
| `quantity` | facts | a number measured for each event |
| `amount` | facts | same reason |
| `discount_pct` | facts | describes **this** line, not the product |
| `purchase_cost` | **product dimension** | a value of the product, which would be repeated on every line if it were in the facts |
| `category` | product dimension | attribute of the product |
| `region` | customer dimension | attribute of the customer (through their city) |
| `month` | date dimension | derived from the date, can be recomputed |
| `type` | channel dimension | attribute of the channel |

One ambiguous case: `purchase_cost` could appear in the facts (by keeping the cost there **at the time** of the sale); this is a sound choice if the purchase cost changes over time and you want to preserve the history. Here it is constant for each product: we keep it in the dimension, and the margin is computed with `RELATED` (2.4.1).

### Solution 2.2

```python
dim_cust = star["dim_customer"]
dup = pd.concat([dim_cust, dim_cust.head(10)], ignore_index=True)
j = facts.merge(dup, on="customer_id", how="left")
n_ten = int(facts["customer_id"].isin(dim_cust.head(10)["customer_id"]).sum())
print("fact rows of the ten customers:", n_ten, "| after the join:", len(j),
      f"({len(j) - len(facts)} more)")
print("revenue:", round(facts["amount"].sum()), "->", round(j["amount"].sum()),
      "| gap:", round(j["amount"].sum() - facts["amount"].sum(), 2))
print("check: unique key?", dup["customer_id"].is_unique)
```
<!--output-->
```text
fact rows of the ten customers: 280 | after the join: 84185 (280 more)
revenue: 3653157 -> 3664792 | gap: 11634.53
check: unique key? False
```

Prediction: each fact row of one of the ten customers is counted **twice**, so the gap in rows equals the number of rows of these ten customers, and the gap in revenue equals their revenue. The ten customers have 280 fact rows: the join gives 84,185 of them (+280) and a revenue of \$3,664,792 (+\$11,634.53). The one-line check is the test that the **key is unique**: `dup["customer_id"].is_unique`.

### Solution 2.3

(a) **Calculated column**: computed row by row, independent of the filter. (b) **Measure**: a ratio of sums, which depends on the context. (c) **Measure**: a count of distinct values, nonadditive. (d) **Calculated column** (or a column of the date dimension): derived from a single row. (e) **Measure**: depends on the selected channel. (f) **Calculated column**: an attribute of a customer, stable; it belongs in the dimension.

### Solution 2.4

```python
c = v25.groupby(["channel", "category"], as_index=False)["amount"].sum()
c["channel_share"] = c["amount"] / c.groupby("channel")["amount"].transform("sum") * 100
c["rank"] = c.groupby("channel")["amount"].rank(ascending=False).astype(int)
print(c.pivot(index="category", columns="channel", values="rank").to_string())
print(c.pivot(index="category", columns="channel", values="channel_share").round(1).to_string())
```
<!--output-->
```text
channel     Shop  Social  Website
category                         
Bath           5       5        5
Cookware       4       4        4
Décor          3       3        3
Garden         1       1        1
Home           2       2        2
Stationery     6       6        6
channel     Shop  Social  Website
category                         
Bath         8.7     9.4      8.9
Cookware    17.6    17.2     17.7
Décor       19.9    19.2     19.2
Garden      26.6    26.5     26.9
Home        23.0    23.8     22.8
Stationery   4.2     4.0      4.4
```

The first table gives the rank of each category within each channel; compare the columns to spot the categories that change places. `transform("sum")` is the equivalent of a "percent of column" table calculation: it keeps all the rows. Result: **no** category changes rank from one channel to another, and the shares are almost identical (Home: 23.0% in the shop, 23.8% on social media, 22.8% on the website). The channel is therefore not a good way to break down the categories: keep it as a **filter**, not as the dimension of one more chart.

### Solution 2.5

```python
cust = v25.groupby("customer_id").agg(n=("order_id", "nunique"), revenue=("amount", "sum"))
cust["class"] = pd.cut(cust["n"], [0, 1, 2, np.inf], labels=["1", "2", "3 or more"])
print(cust.groupby("class", observed=True)
      .agg(customers=("revenue", "size"), avg_revenue=("revenue", "mean")).round(1))
print(f"mean of the lines: ${v25['amount'].mean():.2f}")
```
<!--output-->
```text
           customers  avg_revenue
class                            
1               1221         99.0
2                806        201.8
3 or more       1848        563.4
mean of the lines: $44.41
```

The calculation has **two steps**: the "customer" level (number of orders, total), then the mean **by frequency class**. The mean of the lines (\$44.41) answers another question (the amount of an order line): it says nothing about a customer. The 1,848 customers who placed three or more orders spend \$563.40 on average, against \$99.00 for the 1,221 customers with a single order: **frequency** shapes a customer's value.

### Solution 2.6

Here is an example of an answer.

| Decision | Question | Metric (definition) | Action threshold |
|---|---|---|---|
| Change carrier for a route | What share of the parcels arrives late? | Late rate (parcels delivered late in the week ÷ parcels delivered) | above the upper limit of the usual range |
| Plan staff for shipping | How many parcels leave this week? | Parcels shipped per day (count) | above capacity |
| Chase a supplier | Do replenishments arrive on time? | Average replenishment lead time (days, from purchase order to receipt) | above the usual level + 3 standard deviations |
| Reopen a local warehouse | Are delivery times too long in one region? | Median delivery time by region | median above the target |

**What is left out**: the stock of each product (120 rows: that is an operational list, not a steering metric), the detail of each parcel (level 3), and revenue (no decision for this person). Each metric keeps its owner's **role** and its **written definition**.

### Solution 2.7

```python
t0 = pd.Timestamp("2025-12-22")
rows = {}
for name in ["conversion", "stockout", "on_time"]:
    m, low, high = O.limits(weekly[name], t0)
    v = weekly.loc[t0, name]
    rows[name] = {"value": v, "usual": m, "lower limit": low, "upper limit": high,
                  "outside limits": bool(v < low or v > high)}
print(pd.DataFrame(rows).T.round(3).to_string())
```
<!--output-->
```text
               value     usual lower limit upper limit outside limits
conversion  0.065031  0.049115    0.022735    0.075495          False
stockout        0.35  0.083516   -0.116381    0.283414           True
on_time     0.445255  0.763073    0.485427    1.040719           True
```

For **conversion**, the value is within the limits: no alert, and no comparison with last year is possible (the sessions exist only for 2025). For **stockouts** and **on-time deliveries**, the week is outside the limits. The reference is the **usual level** (the previous 26 weeks) for all three: these are operating metrics, for which you expect the same level all year round, and a comparison with last year can mislead (last December, deliveries were already in trouble). Note that the upper limit for deliveries exceeds 100% and the lower limit for stockouts is negative: **only the relevant limit counts** for each metric (a one-sided alert).

### Solution 2.8

```python
dictionary = pd.DataFrame([
    ("revenue", "sum of the week's amounts, tax included", "fact_sales", "the owner"),
    ("orders", "distinct orders in the week", "fact_sales", "the owner"),
    ("order_value", "revenue ÷ orders", "fact_sales", "the owner"),
    ("margin_rate", "margin before tax ÷ revenue before tax (20% sales tax)",
     "fact_sales, dim_product", "the finance manager"),
    ("on_time", "parcels delivered on time in the week ÷ parcels delivered",
     "deliveries", "the logistics manager"),
    ("conversion", "sessions with an order ÷ sessions", "web_sessions", "the website manager"),
    ("stockout", "product-days out of stock ÷ product-days (20 products)",
     "daily_stock", "the logistics manager")],
    columns=["name", "definition", "source", "owner"]).set_index("name")
page = ["revenue", "orders", "order_value", "margin_rate", "on_time", "conversion", "stockout"]
missing = [c for c in page if c not in dictionary.index or c not in weekly.columns]
empty = dictionary.index[(dictionary == "").any(axis=1)].tolist()
assert not missing and not empty, (missing, empty)
print("dictionary complete:", len(dictionary), "entries, none missing or empty")
```
<!--output-->
```text
dictionary complete: 7 entries, none missing or empty
```

The test fails **loudly** (through `assert`) if you add a column to the page without documenting it, or if an entry is left empty: run it at every change.

### Solution 2.9

```python
import sqlite3
damaged = pd.concat([facts, facts.sample(200, random_state=5)], ignore_index=True)
con = sqlite3.connect(":memory:")
damaged.to_sql("t", con, index=False)
q = """SELECT SUM(amount), COUNT(DISTINCT order_id)
       FROM (SELECT DISTINCT line_id, order_id, amount, date FROM t)
       WHERE date >= '2025-12-22' AND date < '2025-12-29'"""
rev_sql, n_sql = con.execute(q).fetchone()
s = damaged[(damaged["date"] >= "2025-12-22") & (damaged["date"] < "2025-12-29")]
n_pd = s["order_id"].nunique()
print("pandas on the damaged table:", round(s["amount"].sum(), 2), n_pd,
      round(s["amount"].sum() / n_pd, 2))
print("deduplicated SQL:", round(rev_sql, 2), n_sql, round(rev_sql / n_sql, 2))
print("duplicated rows:", int(damaged.duplicated("line_id").sum()), "| line keys concerned:",
      damaged.loc[damaged.duplicated("line_id", keep=False), "line_id"].nunique())
```
<!--output-->
```text
pandas on the damaged table: 44229.59 441 100.29
deduplicated SQL: 44167.99 441 100.15
duplicated rows: 200 | line keys concerned: 200
```

The revenue and the average order value differ between the two routes, **but the number of orders does not change** (a count of distinct values ignores duplicates): that is a clue. The signature of a duplicate is a **line key that is not unique**: `duplicated("line_id")`. The uniqueness test on the model's key would have been enough to stop the release.

### Solution 2.10

```python
a = year_to_date(2025, "06-30"); b = year_to_date(2024, "12-31"); b2 = year_to_date(2024, "06-30")
print("against the whole of 2024:", round(a / b - 1, 3), "| over like periods:", round(a / b2 - 1, 3))
q3 = lambda y: facts[(facts["date"] >= f"{y}-07-01") & (facts["date"] <= f"{y}-09-30")][
    "amount"].sum()
print("third quarter:", round(q3(2025)), "against", round(q3(2024)), "->", round(q3(2025) / q3(2024) - 1, 3))
```
<!--output-->
```text
against the whole of 2024: -0.527 | over like periods: 0.077
third quarter: 314572 against 276375 -> 0.138
```

The colleague compared six months of 2025 with the **twelve** months of 2024: the −53% gap comes from the **denominator**, not from sales. Over like periods (end of June against end of June), growth is **+7.7%**: the colleague found −52.7% by dividing by the total of 2024. The same principle applies to a quarter on its own: compare the quarter with the **same quarter** last year. The third quarter brings in \$314,572 against \$276,375 (+13.8%).

### Solution 2.11

```python
typo = permissions["region"].where(permissions["user"] != "mgr_3", "Region3")
permissions_t = permissions.assign(region=typo)
view_t = lambda u: f25[f25["region"].isin(permissions_t.loc[permissions_t["user"] == u, "region"])]
print(f"mgr_3 sees: {len(view_t('mgr_3'))} rows, ${view_t('mgr_3')['amount'].sum():,.0f}")
unknown = sorted(set(permissions_t["region"]) - set(star["dim_customer"]["region"].dropna()))
print("regions of the permissions table absent from the model:", unknown)
```
<!--output-->
```text
mgr_3 sees: 0 rows, $0
regions of the permissions table absent from the model: ['Region3']
```

`mgr_3` sees **nothing**, without any error message: denying by default is safe but **silent**. The check compares the set of regions in the permissions table with that of the model. **Two protections**: in the **data**, a **list of allowed values** for `region` in the permissions table (a foreign key or a drop-down list) rather than free typing; in the **process**, test each role ("view as") before release, and run this check **automatically** at every refresh.

### Solution 2.12

Here is an example for the choice of a dashboard tool in a small team, with five criteria (cost, ease, governance, integration with the existing database, available training) and three fictional options.

```python
scores = pd.DataFrame({"cost": [5, 2, 4], "ease": [4, 3, 2], "governance": [2, 5, 3],
                       "integration": [3, 4, 5], "training": [4, 3, 2]}, index=["X", "Y", "Z"])
weights = pd.Series({"cost": 3, "ease": 3, "governance": 2, "integration": 3, "training": 1})
base = (scores @ weights).sort_values(ascending=False)
dr = np.random.default_rng(11).dirichlet(np.ones(5), 1000)
wins = (pd.Series(np.array(scores.index)[(dr @ scores.to_numpy().T).argmax(axis=1)])
        .value_counts(normalize=True).sort_index())
print(base.to_dict()); print((wins * 100).round(1).to_dict())
```
<!--output-->
```text
{'X': 44, 'Z': 41, 'Y': 40}
{'X': 58.6, 'Y': 29.6, 'Z': 11.8}
```

The recommendation must quote **both** the ranking with your weights and the **percentage of weight sets** in which the option comes first: "X comes first with our priorities, and stays first in a majority of the 1,000 random weightings; it is therefore not a fragile choice. A two-day trial on the same page, measured by the acceptance test and the five-second test, will confirm or overturn this ranking before any commitment."

With the weights given, X comes first (44 points, against 41 and 40); over 1,000 random sets of weights, X wins 58.6% of the time, Y 29.6%, and Z 11.8%: the choice is **fairly solid, not certain**.


---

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

```python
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

```python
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


---

# Chapter 4: Storytelling and Report Writing — exercises and applications

> 🧭 This workbook chapter extends chapter 4: you **build** storyboards and titles that conclude, you **proofread** texts with a tool that checks the numbers, you **generate** summaries with code, you **measure** how sensitive a recommendation is, and you **test** the rules of an automatic report. The workbook stands alone: it reloads its data. The data are **simulated**; most of the answers are texts, which the code helps to check.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch04 as O
D = os.environ["DATA"]
d = O.load(D)
a = O.promo_analysis(d)
j, x, deliveries = d["days"], d["lines"], d["deliveries"]

def sig(v, n=2):
    return round(v, n - 1 - int(np.floor(np.log10(abs(v)))))

print("days:", len(j), "| order lines:", len(x), "| deliveries:", len(deliveries))
print(f"effect of the promotions: {a['e'] * 100:+.1f}% | margin increment: {O.usd(a['inc'])}")
```
<!--output-->
```text
days: 1096 | order lines: 83905 | deliveries: 19420
effect of the promotions: +19.2% | margin increment: −$17,884
```

## Applications

### Application 4.1 — The storyboard of the deliveries (section 4.1)

**Goal.** Go from numbers to a five-page storyboard in which every title is a conclusion, on a subject other than promotions: **late deliveries**.

**Step 1: the facts.** We first compute what will be said: the late rate of 2025, the season, the carriers.

```python
l = deliveries[deliveries["order_date"].dt.year == 2025]
l = l.assign(dec=l["order_date"].dt.month == 12)
g, h = l[l["dec"]]["late"].mean() * 100, l[~l["dec"]]["late"].mean() * 100   # December, rest
print(f"late in 2025: {l['late'].mean() * 100:.1f}% | "
      f"outside December: {h:.1f}% | December: {g:.1f}%")
t = l.groupby(["carrier", "dec"])["late"].mean().unstack().mul(100).round(0)
t.columns = ["outside December (%)", "December (%)"]
print(t.to_string())
```
<!--output-->
```text
late in 2025: 26.5% | outside December: 21.7% | December: 54.0%
           outside December (%)  December (%)
carrier                                      
Carrier A                  11.0          38.0
Carrier B                  21.0          56.0
Carrier C                  46.0          85.0
```

**Step 2: the storyboard.** A table: one row per page, a title that concludes, the evidence that backs it. The numbers in the titles come from the calculations above.

```python
rate_c = l[l["carrier"] == "Carrier C"]["late"].mean() * 100
titles = [f"More than one parcel in four arrives late ({l['late'].mean() * 100:.0f}%)",
          f"In December, the late rate more than doubles ({g:.0f}% versus {h:.0f}%)",
          "Every carrier gets worse in December",
          f"Carrier C is late one time in two ({rate_c:.0f}%)",
          "Plan for December and reduce carrier C's share"]
evidence = ["overall rate", "rate by month", "rate by carrier and season",
            "rate by carrier", "action plan"]
story = pd.DataFrame({"title": titles, "evidence": evidence}, index=range(1, 6))
print(story.to_string())
```
<!--output-->
```text
                                                           title                    evidence
1                More than one parcel in four arrives late (27%)                overall rate
2  In December, the late rate more than doubles (54% versus 22%)               rate by month
3                           Every carrier gets worse in December  rate by carrier and season
4                        Carrier C is late one time in two (52%)             rate by carrier
5                 Plan for December and reduce carrier C's share                 action plan
```

**Your turn.** Which part of the analysis would you place in the appendix? Which objection from the reader does page 3 forestall?

### Application 4.2 — Titles that conclude (section 4.1)

**Goal.** Compute the value a title asserts, then check that it is sourced.

**Step 1: the fact.** The share of November and December in each year's revenue.

```python
m = j.groupby(["year", "month"])["revenue"].sum().unstack(0)
share = m.loc[[11, 12]].sum() / m.sum() * 100
print(share.round(1).to_string())
```
<!--output-->
```text
year
2023    24.5
2024    24.3
2025    24.7
```

**Step 2: the title and its check.** The number check flags any figure that the calculation does not justify. The year is a number too: we declare it.

```python
for y in share.index:
    title = f"November and December bring in {share[y]:.0f}% of {y} revenue"
    print(title, "| without a source:", O.check_numbers(title, [share[y], y]))
wrong_title = "November and December bring in 35% of 2025 revenue"
print(wrong_title, "| without a source:", O.check_numbers(wrong_title, [share[2025], 2025]))
```
<!--output-->
```text
November and December bring in 25% of 2023 revenue | without a source: []
November and December bring in 24% of 2024 revenue | without a source: []
November and December bring in 25% of 2025 revenue | without a source: []
November and December bring in 35% of 2025 revenue | without a source: [35.0]
```

**Your turn.** Write a title that concludes on the **gap** between 2023 and 2025, then check it.

### Application 4.3 — Proofreading a draft (section 4.2)

**Goal.** Use the number check on a text that contains several mistakes, then correct it.

**Step 1: the computed values.** The pieces of the margin increment of the promotions.

```python
B = a["n_orders"] / (1 + a["e"])              # orders there would have been without promotions
without, gain = B * a["mo_reg"], (a["n_orders"] - B) * a["mo_reg"]
discounts = a["actual_margin"] - without - gain
print("without promotions:", O.usd(without), "| extra orders:", O.usd(gain, 0, True),
      "| discounts:", O.usd(discounts, 0, True), "| balance:", O.usd(gain + discounts, 0, True))
```
<!--output-->
```text
without promotions: $145,861 | extra orders: +$27,969 | discounts: −$45,854 | balance: −$17,884
```

**Step 2: the draft.** It contains two numbers that the calculation does not justify.

```python
draft = ("Over 153 promotion days, the extra orders bring in $28,000 of margin, "
         "but the discounts take away $47,000, for a balance of -$19,000. "
         "Each order earns $24 instead of $32.")
allowed = [a["days"], gain, discounts, gain + discounts, a["mo_promo"], a["mo_reg"]]
print("numbers without a source:", O.check_numbers(draft, allowed))
```
<!--output-->
```text
numbers without a source: [47000.0, 19000.0]
```

**Your turn.** Correct the two numbers, then add a sentence that quotes the interval of the effect (14% to 25%) and check it.

### Application 4.4 — One summary per edition (section 4.2)

**Goal.** Let the code produce one sentence per edition of the promotion, without copying a single number.

**Step 1: the margin per order of each edition.**

```python
editions = {1: "winter", 6: "summer", 7: "summer", 11: "late-November"}
pr = j[j["promo_active"] == 1].assign(edition=lambda t: t["month"].map(editions))
g = pr.groupby("edition", sort=False).agg(
    days=("date", "count"), margin=("margin", "sum"), orders=("order_count", "sum"))
g["margin_per_order"] = g["margin"] / g["orders"]
print(g.round(1).to_string())
```
<!--output-->
```text
               days   margin  orders  margin_per_order
edition                                               
winter           63  41116.8    1901              21.6
summer           63  53219.0    2033              26.2
late-November    27  33641.0    1484              22.7
```

**Step 2: the sentences, then the check.**

```python
sentences = [f"The {ed} edition runs for {int(r['days'])} days "
             f"and earns {O.usd(r['margin_per_order'])} of margin per order, "
             f"versus {O.usd(a['mo_reg'])} outside promotions." for ed, r in g.iterrows()]
print("\n".join(sentences))
allowed = list(g["days"]) + list(g["margin_per_order"]) + [a["mo_reg"]]
print("numbers without a source:", O.check_numbers(" ".join(sentences), allowed))
```
<!--output-->
```text
The winter edition runs for 63 days and earns $22 of margin per order, versus $32 outside promotions.
The summer edition runs for 63 days and earns $26 of margin per order, versus $32 outside promotions.
The late-November edition runs for 27 days and earns $23 of margin per order, versus $32 outside promotions.
numbers without a source: []
```

**Your turn.** Which edition is the least bad? What precaution should you take before drawing any conclusion?

### Application 4.5 — How sensitive is a recommendation? (section 4.3)

**Goal.** Answer "what if…?" with a table: the margin increment according to the effect on orders and the share of the current discount that we keep. This is a **scenario**, not a forecast: the effect is assumed to be independent of the discount.

```python
N, gap = a["n_orders"], a["mo_reg"] - a["mo_promo"]      # observed orders, gap in margin per order
def increment(effect, share):                         # margin obtained minus margin without promotions
    return N * (a["mo_reg"] - gap * share) - N / (1 + effect) * a["mo_reg"]
effects = {"low end": a["e_low"], "estimate": a["e"], "high end": a["e_high"]}
shares = {"100%": 1, "75%": 0.75, "50%": 0.5, "25%": 0.25}
t = pd.DataFrame({name: [increment(e, p) / 1000 for p in shares.values()] for name, e in effects.items()},
                 index=list(shares))
t.index.name = "discount kept"
print("margin increment, in thousands of dollars")
print(t.round(0).to_string())
```
<!--output-->
```text
margin increment, in thousands of dollars
               low end  estimate  high end
discount kept                             
100%             -25.0     -18.0     -11.0
75%              -14.0      -6.0       0.0
50%               -2.0       5.0      12.0
25%                9.0      17.0      23.0
```

**Your turn.** Which discount should be kept so that the increment is positive whatever the effect within the interval? Which hidden assumption makes this result fragile?

### Application 4.6 — A report that keeps quiet, for the average order value (section 4.4)

**Goal.** Apply the chapter's rule (comment only on what exceeds one and a half times the standard deviation of past changes) to another indicator: the **weekly average order value**.

```python
js = j.set_index("date")
weekly = js[["revenue", "order_count"]].resample("W-SUN").sum().iloc[1:-1]
order_value = weekly["revenue"] / weekly["order_count"]
v = (order_value / order_value.shift(52) - 1).dropna()       # change over one year
noise = v.shift(1).rolling(26).std()                         # standard deviation of the 26 previous changes
signal = (v.abs() >= 1.5 * noise)["2025-01-12":]
print("weeks of 2025:", len(signal), "| commented on by the cautious generator:", int(signal.sum()))
print(f"standard deviation of the yearly change in order value: {v.std() * 100:.1f}% | "
      f"median: {v.median() * 100:+.1f}%")
```
<!--output-->
```text
weeks of 2025: 51 | commented on by the cautious generator: 10
standard deviation of the yearly change in order value: 7.5% | median: +1.3%
```

**Your turn.** Are the flagged weeks up, down, or both? What should a human add to the report?

## Exercises

### Exercise 4.1 ⭐ — Logbook or story? (section 4.1.1)

Here are four openings of a report on deliveries. Classify them as "logbook" or "story", and rewrite the worst one in a single sentence that gives the answer. (a) "This report presents the results of the analysis of deliveries from 2023 to 2025." (b) "Late deliveries more than double in December: over one parcel in two arrives after the promised date." (c) "We began by cleaning the deliveries file, then we calculated the delivery times." (d) "Should we change carriers? Not because of December, which affects every carrier; but carrier C is late all year long."

### Exercise 4.2 ⭐ — Writing a title that concludes (section 4.1.4)

For each descriptive title, compute the fact, then write a headline title: (a) "Gross margin by category in 2025"; (b) "Late rate by month in 2025"; (c) "Late rate by carrier in 2025". Check your numbers with `O.check_numbers`.

### Exercise 4.3 ⭐⭐ — The verb test (section 4.1.7)

For each sentence, say what has been **established** and correct the verb: (a) "The new home page increased conversion by 12% compared with the previous month." (b) "A two-week randomized test shows that the free delivery message increases orders by 4% (interval from 1% to 7%)." (c) "Customers who receive the newsletter buy twice as much as the others." (d) "On comparable days, promotion days have 19% more orders."

### Exercise 4.4 ⭐⭐ — The January drop (section 4.1.7)

"Orders are collapsing in January!" For each of the winters 2023-2024 and 2024-2025, compute the change between the four weeks from November 25 to December 22 and the four weeks from January 8 to February 4 of the following year (weeks are assigned by their Sunday). What do you answer to the author of the sentence?

### Exercise 4.5 ⭐ — Writing numbers (section 4.2.3)

Write the following values for the owner, with the right rounding and unit: effect = 0.19175, low end = 0.13539, high end = 0.25091, margin lost = −\$17,884.35, tipping point = 0.35830, on-time deliveries = 77.7% (this week) and 80.9% (same week last year). For the deliveries, give the drop in **points** and in **relative terms**.

### Exercise 4.6 ⭐⭐ — Rewriting a paragraph (section 4.2.2)

Rewrite this paragraph in three sentences at most, with the answer first and no jargon, then compare the readability measures (`O.readability`): "Within the framework of the analysis of deliveries for the year 2025, a calculation was performed of the late rate, defined as the proportion of deliveries whose actual date exceeds the promised date, which stands at 26.5%, with a considerable disparity depending on the period of the year under consideration, the rate reaching 54.0% in December compared with 21.7% during the remainder of the year."

### Exercise 4.7 ⭐⭐ — Know, not know, settle (section 4.2.5)

For the conclusion "carrier C is late all year long", fill in the three-column table of section 4.2.5: what we know, what we do not know, what it would take to settle it. Name at least one limitation that **could change** the conclusion.

### Exercise 4.8 ⭐⭐⭐ — A generated summary for the deliveries (section 4.2.7)

Write a function `delivery_summary(deliveries, year)` that returns a two-sentence summary (the year's late rate, December's rate versus the rest) **produced entirely by the code**, then check with `O.check_numbers` that no number is an orphan. Call it for 2023, 2024, and 2025.

### Exercise 4.9 ⭐⭐ — The five-line summary on carrier C (section 4.3.1)

From the computed numbers, write the five-line summary (context, finding, why, recommendation, decision requested) that proposes reducing carrier C's share. Give an email subject line. Measure the readability of the summary.

### Exercise 4.10 ⭐⭐ — The break-even point of the discount (section 4.3.4)

If the effect on orders were independent of the level of the discount, what share of the current discount could we keep at most without the margin increment turning negative? Give the formula, then compute it for the estimated effect and for both ends of the interval. What do you think of the robustness of the assumption?

### Exercise 4.11 ⭐⭐ — A baseline that accounts for growth (section 4.4.3)

In the weekly report, the comparison with "the same week last year" flags almost only increases, because the shop is growing. Correct this bias: subtract from each yearly change the **median** of the yearly changes of the 26 previous weeks, then count the weeks of 2025 that are flagged. Are the flagged weeks the same as before?

### Exercise 4.12 ⭐⭐⭐ — An order-of-magnitude check (section 4.4.4)

Add a check before sending that detects a **unit** error: the week's revenue must stay between 0.3 and 3 times the median of the 26 previous weeks. Write the function `magnitude_check(d, monday)`, test it on the intact data, then on data where one day's revenue has been multiplied by 100 (an entry error).

## Solutions

### Solution 4.1

(a) **Logbook** (it announces the content without saying anything); (b) **story**: the answer is in the sentence; (c) **logbook** (the order of the work); (d) **story in pyramid form**: question, answer, nuance. The worst is (a): it takes up the first line and teaches nothing. Rewritten: "**More than one parcel in four arrives late, and in December it is one in two; carrier C is the worst offender.**"

### Solution 4.2

```python
lines_2025 = x[x["order_date"].dt.year == 2025]
l = deliveries[deliveries["order_date"].dt.year == 2025]
cat = lines_2025.groupby("category")["margin"].sum().sort_values(ascending=False)
cat_share = cat / cat.sum() * 100
month = l.groupby(l["order_date"].dt.month)["late"].mean() * 100
carrier = l.groupby("carrier")["late"].mean() * 100
t_a = (f"Two categories, {cat.index[0]} and {cat.index[1]}, "
       f"bring in {cat_share.iloc[:2].sum():.0f}% of the 2025 margin")
t_b = (f"The late rate goes from {month.drop(12).mean():.0f}% on average "
       f"to {month[12]:.0f}% in December")
t_c = (f"Carrier C is late {carrier['Carrier C']:.0f}% of the time, "
       f"versus {carrier['Carrier A']:.0f}% for carrier A")
for t_ in (t_a, t_b, t_c):
    print(t_)
allowed = [cat_share.iloc[:2].sum(), month.drop(12).mean(), month[12],
           carrier["Carrier C"], carrier["Carrier A"], 2025]
print("numbers without a source:", O.check_numbers(" ".join([t_a, t_b, t_c]), allowed))
```
<!--output-->
```text
Two categories, Garden and Home, bring in 50% of the 2025 margin
The late rate goes from 22% on average to 54% in December
Carrier C is late 52% of the time, versus 15% for carrier A
numbers without a source: []
```

Each title states a conclusion that can be checked on the corresponding figure. One trap: the average of the eleven months is an **average of monthly averages**, slightly different from the "outside December" rate of application 4.1 (weighted by the number of deliveries). For a title rounded to the nearest percent, the two are equivalent; for an appendix table, we would give the definition.

### Solution 4.3

(a) What has been established is a **before/after difference** (no control for the season or for other changes): "conversion has risen by 12% since the launch of the new home page"; do not write "thanks to". (b) A **randomized experiment**: we can write "increased", with the interval, and state the duration. (c) An **association** (customers who sign up are already more active): "customers who receive the newsletter buy twice as much, but they may already have been better customers". (d) A **comparison with all else equal** (regression with controls), which allows "on comparable days, we observe…" and does not allow "the promotion causes" without reservation.

### Solution 4.4

```python
s = j.set_index("date")["order_count"].resample("W-SUN").sum().iloc[1:-1]
for y in (2023, 2024):
    dec, jan = s[f"{y}-11-25":f"{y}-12-22"].mean(), s[f"{y + 1}-01-08":f"{y + 1}-02-04"].mean()
    print(f"winter {y}-{y + 1}: late November-December {dec:.0f} → January {jan:.0f} orders per week",
          f"({O.fmt((jan / dec - 1) * 100, 0, True)}%)")
```
<!--output-->
```text
winter 2023-2024: late November-December 351 → January 210 orders per week (−40%)
winter 2024-2025: late November-December 392 → January 215 orders per week (−45%)
```

The January "collapse" happens **every year**: it is the end of the holiday season. The sentence is accurate, but it says nothing unusual; the right comparison is **January versus January** of the previous year (the cherry-picking case, section 4.1.7).

### Solution 4.5

```python
print(f"effect: {sig(0.19175 * 100):.0f}% "
      f"(between {sig(0.13539 * 100):.0f}% and {sig(0.25091 * 100):.0f}%)")
print("margin lost:", O.usd(sig(-17884.35)),
      f"| tipping point: {sig(0.35830 * 100):.0f}% more orders")
pts, rel = 77.7 - 80.9, (77.7 / 80.9 - 1) * 100
print("on-time deliveries:", O.fmt(pts, 1, True), "points, that is,",
      O.fmt(rel, 0, True) + "% in relative terms")
```
<!--output-->
```text
effect: 19% (between 14% and 25%)
margin lost: −$18,000 | tipping point: 36% more orders
on-time deliveries: −3.2 points, that is, −4% in relative terms
```

We write: "about 19% more orders (between 14% and 25%), a loss of margin of about \$18,000, a tipping point of 36%; on-time deliveries fall by 3.2 points (4% in relative terms)". The extra decimals would only be false knowledge.

### Solution 4.6

One possible rewriting: "**One parcel in four arrived late in 2025 (26.5%). In December it was one in two (54%), versus one in five the rest of the year (22%).**" Let us measure both versions.

```python
before = ("Within the framework of the analysis of deliveries for the year 2025, "
          "a calculation was performed of the late rate, "
          "defined as the proportion of deliveries whose actual date exceeds the promised date, "
          "which stands at 26.5%, "
          "with a considerable disparity depending on the period of the year under consideration, "
          "the rate reaching 54.0% in December "
          "compared with 21.7% during the remainder of the year.")
after = ("One parcel in four arrived late in 2025 (26.5%). "
         "In December it was one in two (54%), versus one in five the rest of the year (22%).")
print(pd.DataFrame({"before": O.readability(before), "after": O.readability(after)}).to_string())
```
<!--output-->
```text
                    before  after
sentences              1.0    2.0
words                 65.0   27.0
words_per_sentence    65.0   13.5
technical_terms        0.0    0.0
numbers                4.0    4.0
```

The original sentence has 65 words, and its one idea is drowned; the rewrite says the same thing in 27 words and two short sentences, with the answer at the beginning and the three rates compared with one another. The details of the definition go into the "Data" section of the report.

### Solution 4.7

Here is one way to fill in the table.

| What we know | What we do not know | What it would take to settle it |
|---|---|---|
| Carrier C was late 52% of the time in 2025, versus 15% for carrier A; outside December, 46% versus 11%. | Whether the delays come from the carrier or from the **destinations** it is given (more distant areas, heavier parcels). | Compare at equal destination and weight, or send comparable parcels with both carriers. |
| The December delays affect all three carriers, and each one's share of the parcels is about the same as outside December. | Whether carrier C is cheaper, and whether the cost of a delay (complaints, refunds) exceeds the savings. | Put a number on the cost per parcel and the cost of a delay. |
| The mix of carriers does not explain the December increase. | Whether customers who receive a late parcel buy again less often. | Track repurchases according to lateness. |

The first limitation **could change the conclusion**: if carrier C serves the most difficult areas, replacing it would solve nothing. That is why the recommendation is a test, not an immediate switch.

### Solution 4.8

```python
def delivery_summary(deliveries, year):
    l = deliveries[deliveries["order_date"].dt.year == year]
    dec = l["order_date"].dt.month == 12
    t, td, tr = l["late"].mean() * 100, l[dec]["late"].mean() * 100, l[~dec]["late"].mean() * 100
    text = (f"In {year}, {t:.0f}% of deliveries arrived late. "
            f"In December, it was {td:.0f}% of deliveries, versus {tr:.0f}% the rest of the year.")
    return text, O.check_numbers(text, [year, t, td, tr])
for y in (2023, 2024, 2025):
    text, orphans = delivery_summary(deliveries, y)
    print(text, "| without a source:", orphans)
```
<!--output-->
```text
In 2023, 27% of deliveries arrived late. In December, it was 55% of deliveries, versus 22% the rest of the year. | without a source: []
In 2024, 26% of deliveries arrived late. In December, it was 58% of deliveries, versus 21% the rest of the year. | without a source: []
In 2025, 27% of deliveries arrived late. In December, it was 54% of deliveries, versus 22% the rest of the year. | without a source: []
```

A number is an orphan if it matches none of the values given to the check. Here, all of them are produced by the calculation: the list is empty, by construction.

### Solution 4.9

```python
lt = deliveries[deliveries["order_date"].dt.year == 2025]
is_c = lt["carrier"] == "Carrier C"
share_c = is_c.mean() * 100
late_c, late_ab = lt[is_c]["late"].mean() * 100, lt[~is_c]["late"].mean() * 100
five = [f"Context: carrier C delivers {share_c:.0f}% of the 2025 parcels.",
        f"Finding: it is late {late_c:.0f}% of the time, versus {late_ab:.0f}% for the other two.",
        "Why: the gap also exists outside December; it does not come from the season.",
        "Recommendation: give carrier C fewer parcels for three months and compare.",
        "Decision requested: approval of this test by November 15."]
print("Subject: Deliveries: carrier C late one time in two, test proposed")
print("\n".join(five)); print(O.readability(" ".join(five)))
```
<!--output-->
```text
Subject: Deliveries: carrier C late one time in two, test proposed
Context: carrier C delivers 20% of the 2025 parcels.
Finding: it is late 52% of the time, versus 20% for the other two.
Why: the gap also exists outside December; it does not come from the season.
Recommendation: give carrier C fewer parcels for three months and compare.
Decision requested: approval of this test by November 15.
{'sentences': 5, 'words': 57, 'words_per_sentence': 11.4, 'technical_terms': 0, 'numbers': 5}
```

### Solution 4.10

Take `N` orders observed during the promotion, an effect `x` (so `N / (1 + x)` orders without the promotion), and a margin per order `m₀` outside promotions. Let `Δ = m₀ − m₁` be the gap in margin per order (outside minus during promotions). If the discount is reduced to a share `p` of the current one, with the effect assumed unchanged, the promotion brings in `N (m₀ − p·Δ) − N m₀ / (1 + x)`. This is zero for

p* = m₀ · x / ((1 + x) · Δ).

```python
N, delta = a["n_orders"], a["mo_reg"] - a["mo_promo"]
for name, xx in {"low end": a["e_low"], "estimate": a["e"], "high end": a["e_high"]}.items():
    pstar = a["mo_reg"] * xx / ((1 + xx) * delta)
    inc100 = N * a["mo_promo"] - N / (1 + xx) * a["mo_reg"]
    print(f"{name:8s}: effect {xx * 100:+.1f}% → keep at most {pstar * 100:.0f}% of the discount; "
          f"increment at 100%: {O.usd(inc100 / 1000, 0, True)} thousand")
```
<!--output-->
```text
low end : effect +13.5% → keep at most 45% of the discount; increment at 100%: −$25 thousand
estimate: effect +19.2% → keep at most 61% of the discount; increment at 100%: −$18 thousand
high end: effect +25.1% → keep at most 76% of the discount; increment at 100%: −$11 thousand
```

Even at the low estimate, keeping less than half of the discount is enough to get back to break-even, if the effect holds. But the assumption is **fragile**: the smaller the discount, the fewer orders it attracts, and the effect is not the same at 100% and at 45% of the discount. Hence the recommended randomized test, which measures the effect at a given discount.

### Solution 4.11

```python
js = j.set_index("date")
revenue = js["revenue"].resample("W-SUN").sum().iloc[1:-1]
v = (revenue / revenue.shift(52) - 1).dropna()
growth = v.shift(1).rolling(26).median()               # overall growth over the 26 previous weeks
noise = (v - growth).shift(1).rolling(26).std()
before = (v.abs() >= 1.5 * v.shift(1).rolling(26).std())["2025-01-12":]
after = ((v - growth).abs() >= 1.5 * noise)["2025-01-12":]
print("weeks flagged before the correction:", int(before.sum()), "| after:", int(after.sum()),
      "| flagged in both cases:", int((before & after).sum()))
corrected = (v - growth)["2025-01-12":]
print("2025 changes corrected for growth:", O.fmt(corrected.min() * 100, 0, True) + "%",
      "to", O.fmt(corrected.max() * 100, 0, True) + "%")
```
<!--output-->
```text
weeks flagged before the correction: 10 | after: 5 | flagged in both cases: 5
2025 changes corrected for growth: −22% to +35%
```

The correction removes the overall growth and leaves the deviations from the trend. It halves the number of flagged weeks: the five that remain were already among the ten, and they are the most interesting ones. It adds some complexity (a second parameter, the 26-week window) that must be documented in the report's specification sheet.

### Solution 4.12

```python
def magnitude_check(d, monday):
    revenue = d["days"].set_index("date")["revenue"]
    weekly = revenue.resample("W-MON", label="left", closed="left").sum()       # weeks named by their Monday
    monday = pd.Timestamp(monday)
    ref = weekly[weekly.index < monday].tail(26).median()
    return 0.3 <= weekly.loc[monday] / ref <= 3

damaged = d["days"].copy(); damaged.loc[damaged["date"] == "2025-11-12", "revenue"] *= 100
for name, jj in {"intact data": d["days"], "one day × 100": damaged}.items():
    ok = magnitude_check({"days": jj}, "2025-11-10")
    print(name, "→ order-of-magnitude check:", "OK" if ok else "FAILED")
```
<!--output-->
```text
intact data → order-of-magnitude check: OK
one day × 100 → order-of-magnitude check: FAILED
```

The check catches the unit error that the completeness checks (days present, missing values) do not see: all the days are there and nothing is missing, but the week is worth nearly twenty times the usual amount. It must be tuned with care (a holiday week can double the revenue); the range from 0.3 to 3 is wide on purpose.

## Hints for the applications

Some hints for the "Your turn" questions of the applications.

**Application 4.1 (deliveries).** The definition of a late delivery (actual date later than the promised date) and the breakdown by delivery mode go into the appendix. Page 3 ("Every carrier gets worse in December") forestalls the objection "maybe it is just one carrier that falters in December": it shows that the decline is general, so the mix of carriers does not explain the December increase.

**Application 4.2 (titles).** For the gap between 2023 and 2025, we compute the change in annual revenue, then write it with its comparison.

```python
rev_y = j.groupby("year")["revenue"].sum()
growth_2y = (rev_y[2025] / rev_y[2023] - 1) * 100
title = (f"Revenue grew by {growth_2y:.0f}% in two years, "
         f"from {O.usd(rev_y[2023] / 1000)} thousand to {O.usd(rev_y[2025] / 1000)} thousand")
print(title, "| without a source:", O.check_numbers(title, [growth_2y, rev_y[2023], rev_y[2025]]))
```
<!--output-->
```text
Revenue grew by 16% in two years, from $1,139 thousand to $1,325 thousand | without a source: []
```

The tool reads "\$1,139 thousand" as 1,139,000: the allowed values are therefore given in dollars.

**Application 4.3 (draft).** The two orphans are "\$47,000" (the discounts are worth \$46 thousand) and "-\$19,000" (the balance is −\$18 thousand). To quote the interval: "the effect is 19%, between 14% and 25%"; these three numbers pass the check if they are in the list (`a["e"] * 100`, `a["e_low"] * 100`, `a["e_high"] * 100`).

**Application 4.4 (editions).** The summer edition is the least bad in margin per order, but each edition covers only a small number of days (63, 63, and 27): the difference may come from the season as much as from the discount. We conclude only after comparing with the margin per order **outside promotions in the same season**.

**Application 4.5 (sensitivity).** The increment is positive over the whole range of the interval as soon as we keep only 45% of the discount or less (the grid shows it at 25%). The hidden assumption is that the effect is independent of the discount.

**Application 4.6 (average order value).** Of the 10 flagged weeks, 8 are up (by 11% to 15%) and 2 are down (by 11% to 13%): both directions occur, because the average order value does not follow the growth in revenue. A human would add the reason when they know it (a large order, a new product range, a campaign) or "to be examined".


---

# Chapter 5: Presenting to Nontechnical Audiences — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 5 of the book: you will **prepare** a meeting (who decides, what to say to whom), **translate** numbers and jargon, **check** that your material is readable, and **write** a recommendation that can be carried out, a ten-minute plan, a scoping sheet, and a meeting recap. There is little calculation and a lot of **sentences**: really write them, and say them out loud if you can. The workbook stands alone: it reloads its data.


The code blocks use the dictionary `F` (the numbers of the analyses, already computed), the table `SIM` (the 5,000 simulated margin gaps), and the module `O` (the chapter's tools): all three come from the file `build/tools_ch05.py`, where `D` is the data folder.

```python
import tools_ch05 as O
F = O.facts(D)                        # the numbers of the analyses
SIM = O.incremental_simulation(F)     # 5,000 simulated margin gaps
```

## Applications

### Application 5.1 — One result, three audiences (section 5.1.3)

**Goal.** Start from the numbers of the promotion analysis and write the same conclusion for three people: the owner (the money), the logistics manager (the workload), the lender (the risk).

**Step 1: the facts.** We gather the numbers, **rounded**; you will round them further when you say them.

```python
facts = {"additional orders (%)": F["e"] * 100, "low end of the range (%)": F["e_low"] * 100,
         "high end of the range (%)": F["e_high"] * 100,
         "margin per order, no promotion ($)": F["mo_np"], "margin per order, promotion ($)": F["mo_p"],
         "margin lost in three years ($)": -F["incr"], "tipping point (%)": F["threshold"] * 100,
         "negative simulations (%)": (SIM < 0).mean() * 100}
print(pd.Series(facts).round(1).to_string())
```
<!--output-->
```text
additional orders (%)                    19.2
low end of the range (%)                 13.5
high end of the range (%)                25.1
margin per order, no promotion ($)       32.1
margin per order, promotion ($)          23.6
margin lost in three years ($)        17884.4
tipping point (%)                        35.8
negative simulations (%)                 99.0
```

**Step 2: three sentences.** Complete each one with **a single main number**.

| Audience | Their question | Your sentence (to write) |
|---|---|---|
| Owner | How much does this cost me? | "As they stand, our promotions have cost us about \$… of margin in three years." |
| Logistics manager | How many more parcels? | "Promotions add about …% more orders to prepare." |
| Lender | What is the risk? | "In …% of the simulations, …; it would take …% more orders." |

**Step 3: check.** Each sentence must take less than twenty seconds to say out loud and contain **no jargon** (p-value, confidence interval, log, residual).

**Your turn.** Write a fourth sentence for a new employee in the sales department, who has never heard of the analysis.

### Application 5.2 — Points, percent, and "out of 100" (sections 5.1.4 and 5.1.5)

**Goal.** Say the same gaps in three ways, then choose the most honest one.

**Step 1: the table of rates.** Conversion by traffic source.

```python
c = pd.Series(F["conv"]).mul(100).round(2).sort_values(ascending=False)
t = pd.DataFrame({"conversion (%)": c, "per 1,000 visits": (c * 10).round(0),
                  "one visit in": (100 / c).round(0)})
print(t.to_string())
```
<!--output-->
```text
          conversion (%)  per 1,000 visits  one visit in
email               8.68              87.0          12.0
direct              6.94              69.0          14.0
organic             4.02              40.0          25.0
referral            3.76              38.0          27.0
paid                3.01              30.0          33.0
social              2.16              22.0          46.0
```

**Step 2: points or percent?** Between the best source (email) and the weakest (social media), compute the gap **in percentage points** and the **ratio**.

```python
high, low = c.iloc[0], c.iloc[-1]
print("gap:", round(high - low, 1), "points | ratio:", round(high / low, 1), "times")
```
<!--output-->
```text
gap: 6.5 points | ratio: 4.0 times
```

**Step 3: the right sentence.** For the owner: "Email converts … times as well as social media; out of 1,000 visits, that makes … more orders." For a technical audit: "The gap is … percentage points."

**Your turn.** Do the same for the late delivery rate of the three carriers (`F["late_carrier"]`): write a sentence that gives **the basis for comparison**.

### Application 5.3 — Contrast and color blindness (section 5.1.6)

**Goal.** Check that your material is readable before you project it.

**Step 1: the contrast of the palette.** Contrast ratio of each color on a white background, with the verdict for body text (threshold 4.5) and for large elements (threshold 3).

```python
t = O.contrast_table()
t["body text (≥ 4.5)"] = np.where(t["on white"] >= 4.5, "yes", "no")
t["large elements (≥ 3)"] = np.where(t["on white"] >= 3, "yes", "no")
print(t.to_string(index=False))
```
<!--output-->
```text
     color  on white body text (≥ 4.5) large elements (≥ 3)
      blue       4.4                no                  yes
    orange       3.2                no                  yes
      aqua       2.8                no                   no
    violet       8.6               yes                  yes
       red       4.0                no                  yes
 text gray       7.9               yes                  yes
muted gray       3.6                no                  yes
```

**Step 2: a dark background.** Are the same colors easier to read on the midnight blue background `#14213d`?

```python
for name, c in {"orange": O.S.ORANGE, "aqua": O.S.AQUA, "white": "#ffffff", "muted gray": O.S.MUTED}.items():
    print(f"{name:10s} on #14213d: {O.contrast(c, '#14213d'):.1f}")
```
<!--output-->
```text
orange     on #14213d: 5.0
aqua       on #14213d: 5.7
white      on #14213d: 16.0
muted gray on #14213d: 4.4
```

**Step 3: decision.** For each color, write down **where to use it**: body text, title, line, background.

**Your turn.** Choose two colors to tell "Shop" and "Website" apart in a projected chart, so that they can also be told apart with protanopia (figure in section 5.1.6 of the book): which ones, and **which other sign** do you add (direct label, dashed line)?

### Application 5.4 — Stating the uncertainty, writing the recommendation (sections 5.2.3 and 5.2.4)

**Goal.** Go from the simulation to an honest sentence, then to a recommendation that can be carried out.

**Step 1: what the simulation says.** The direction (the sign) and the size (the range).

```python
low, med, high = np.percentile(SIM, [5, 50, 95])
print(f"share of negative simulations: {(SIM < 0).mean() * 100:.0f}%")
print(f"90% range: {low:,.0f} to {high:,.0f} dollars | median: {med:,.0f} dollars")
```
<!--output-->
```text
share of negative simulations: 99%
90% range: -32,456 to -3,416 dollars | median: -17,864 dollars
```

**Step 2: the sentence.** Complete it, rounding to the nearest hundred dollars: "We are sure of the …: …. We are less sure of the …: from … to … dollars over three years."

**Step 3: the recommendation in five fields.** Fill in the sheet for the decision "test a 10% discount".

| Field | Content |
|---|---|
| **Who** | … |
| **What** | … |
| **When** | … |
| **How much** (cost, maximum risk) | … |
| **How to measure** (metric, threshold, review date) | … |

**Your turn.** Imagine that the owner replies: "I cannot wait for the review." Which **short version** of the recommendation do you propose?

### Application 5.5 — A ten-minute plan, timed (sections 5.2.2 and 5.2.8)

**Goal.** Build the timing, then check that it holds. Here the questions are **included** in the ten minutes, so each piece of evidence is shorter than in the book's plan.

**Step 1: the plan.** We put it in a table with the length of each block.

```python
plan = pd.DataFrame({"block": ["Answer", "Evidence 1", "Evidence 2", "Evidence 3",
                               "Recommendation", "Decision requested", "Questions"],
                     "minutes": [1, 1.5, 1.5, 1.5, 1.5, 0.5, 2.5]})
print(plan.to_string(index=False), "\ntotal:", plan["minutes"].sum(), "minutes")
```
<!--output-->
```text
             block  minutes
            Answer      1.0
        Evidence 1      1.5
        Evidence 2      1.5
        Evidence 3      1.5
    Recommendation      1.5
Decision requested      0.5
         Questions      2.5 
total: 10.0 minutes
```

**Step 2: the word budget.** When we speak, we say about 120 to 140 words a minute. Compute the **maximum** number of words for the spoken part (without the questions).

```python
spoken = plan.loc[plan["block"] != "Questions", "minutes"].sum()
print("maximum words:", int(spoken * 120), "to", int(spoken * 140))
```
<!--output-->
```text
maximum words: 900 to 1050
```

**Step 3: your draft.** Write the text of the "Answer" (one minute), then count its words with `len(text.split())`.

**Your turn.** Add a safety margin of two minutes: which block do you cut first if the meeting is shortened, and why?

### Application 5.6 — A scoping sheet (section 5.3.5)

**Goal.** Turn a vague request ("deliveries are a problem in December") into a testable question.

**Step 1: what the data already say.** Before the interview, we take a look.

```python
t = pd.DataFrame({"late (%)": {"December": F["late_dec"] * 100, "other months": F["late_not_dec"] * 100,
                               "whole year": F["late"] * 100}}).round(1)
print(t.to_string())
```
<!--output-->
```text
              late (%)
December          55.5
other months      21.6
whole year        26.6
```

**Step 2: the carriers.** The late delivery rate by carrier, and the share of damaged parcels.

```python
tr = pd.DataFrame({"late (%)": F["late_carrier"],
                   "damaged parcels (%)": F["damaged_carrier"]}).mul(100).round(1)
print(tr.to_string())
```
<!--output-->
```text
           late (%)  damaged parcels (%)
Carrier A      16.0                  0.9
Carrier B      26.6                  1.4
Carrier C      51.0                  4.1
```

**Step 3: the sheet.** Fill it in, one sentence per field.

```python
sheet = {"original request": "…", "testable question": "…",
         "decision the answer informs": "…", "metric and definition": "…",
         "scope and period": "…", "data and limits": "…",
         "success criterion": "…", "deadline": "…", "approved by": "…"}
print(len(sheet), "fields to fill in")
```
<!--output-->
```text
9 fields to fill in
```

**Your turn.** Write the **six questions** of the interview with the logistics manager (open questions, none that suggests the answer).

### Application 5.7 — Recap and disagreement over numbers (sections 5.2.8 and 5.4.4)

**Goal.** Reconcile two revenue numbers, then write a five-line recap.

**Step 1: two numbers.** The owner talks about **gross** revenue, the accountant about revenue **net of returns**.

```python
orders = pd.read_csv(os.path.join(D, "orders.csv")); lines = pd.read_csv(os.path.join(D, "order_lines.csv"))
ret = pd.read_csv(os.path.join(D, "returns.csv"))
x = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id")
x = x[x["order_date"] >= "2025-01-01"]
x = x.merge(ret[["line_id", "refund_amount"]], on="line_id", how="left").fillna({"refund_amount": 0})
t = x.groupby("channel")[["amount", "refund_amount"]].sum()
t.loc["Total"] = t.sum(); t["net"] = t["amount"] - t["refund_amount"]
print(t.round(0).rename(columns={"amount": "gross", "refund_amount": "refunded"}).to_string())
```
<!--output-->
```text
             gross  refunded        net
channel                                
Shop      560974.0   18456.0   542518.0
Social    146074.0    9429.0   136645.0
Website   617715.0   56583.0   561132.0
Total    1324764.0   84469.0  1240295.0
```

**Step 2: the gap explained.** Check that "gross − refunded = net" holds on every row of the table, then write a sentence that names the two definitions.

**Step 3: the recap.** Five lines: **decision made**, **person responsible**, **deadline**, **metric to follow**, **open point**. Write it for Thursday's meeting.

**Your turn.** Write the **correction** message you would send if, the next day, you discovered that the gross number had been presented as if it were net.

## Exercises

### Exercise 5.1 ⭐ — Who decides? (section 5.1.1)

A meeting is about the decision to **open a second pickup point** in another city. Present are the owner, the accountant, the logistics manager, someone from marketing, and an outside adviser who does not like numbers. Put each of them in one of the four roles (decision maker, expert, user, skeptic) and say, for each one, **what they will want to know first**.

### Exercise 5.2 ⭐ — Points or percent? (section 5.1.5)

Over the year, the conversion rate goes from 4.8% to 5.3%. Write the change **in percentage points**, **in percent**, and **"out of 1,000"**, then say which one you choose for a presentation to the owner, and why.

### Exercise 5.3 ⭐⭐ — Translating jargon (section 5.1.4)

Translate each of these into one sentence for the owner, with no technical term:
1. "The coefficient of the promotion variable is 0.175, with a 95% confidence interval of [0.127, 0.224]." (The model explains the logarithm of the number of orders: a coefficient $b$ means a change of $e^b-1$.)
2. "The regression is adjusted for the season, the day of the week, and the trend."
3. "The test did not reject the null hypothesis, the p-value is 0.31."

### Exercise 5.4 ⭐⭐ — The right text on the right background (section 5.1.6)

A slide has a white background and three pieces of text: a title in orange, a caption in muted gray, a number in dark gray. Compute the contrast of each with `O.contrast` and correct what does not pass. Same question on a very light gray background, `#f2f2f2`.

### Exercise 5.5 ⭐ — The answer first (section 5.2.1)

Here is the opening of a presentation: "I am going to present the method, then the data, then the results." Rewrite it as **one sentence** that gives the answer, and add the sentence that announces what you are asking of the room.

### Exercise 5.6 ⭐⭐ — Titles that say something (section 5.2.2)

For each of the three figures, replace the label-title with a sentence-title that is **true** (check the number against the data):
1. "Late deliveries by carrier" (bars for the three carriers).
2. "Conversion by source" (bars for the six sources).
3. "Margin per order, promotion or not" (two bars).

### Exercise 5.7 ⭐⭐ — A sentence that states the uncertainty (section 5.2.3)

The effect of promotions on orders is estimated at +19%, with a range from 14% to 25%. Write three sentences: one for the owner, one for a critical auditor, and a **wrong** one (which promises a precision we do not have). Use `F` and `SIM` to compute the three numbers you need.

### Exercise 5.8 ⭐⭐ — Making a recommendation that can be carried out (section 5.2.4)

Someone suggests: "We should improve deliveries in December." Rewrite it in five fields (who, what, when, how much, how to measure), using the carriers and the month of December.

### Exercise 5.9 ⭐⭐⭐ — A mistake discovered during the meeting (sections 5.2.6 and 5.2.7)

During the meeting, the accountant asks: "This +19%, is that 19 more points of conversion?" You see that the sentence on your slide can be misread. 1) Compute what +19% would really give on a conversion rate of 4.78%. 2) Write the **spoken answer** (three sentences) and the **correction of the slide**.

### Exercise 5.10 ⭐ — A question that can be tested (section 5.3.1)

Turn each of these requests into a testable question, with the metric:
1. "I want a dashboard."
2. "We need to understand why we are losing customers."
3. "Can you look at whether the advertising works?"
4. "There are too many returns."

### Exercise 5.11 ⭐⭐ — Interview and stakeholder map (sections 5.3.2 and 5.3.3)

You have to scope an analysis of late deliveries. 1) Place on a power-interest grid: the owner, the logistics manager, Carrier C, customer service, the accountant. 2) Write five questions for the owner, including one that begins with "If you had the answer tomorrow, what would you do differently?".

### Exercise 5.12 ⭐⭐ — Negotiating a deadline (section 5.4.2)

One Monday, the owner asks: "Can you do me a full analysis of the late deliveries, with the causes, for Wednesday?" You need a week for the full analysis. Write your answer following the formula: **acknowledge, state the cost, offer, ask for a choice**, with two options.

### Exercise 5.13 ⭐⭐⭐ — Two conversion numbers (section 5.4.4)

One colleague announces a conversion rate of 4.8%, another one of 3.4%. Both used `web_sessions.csv`, and neither made a calculation error. Compute the conversion **by source**, recover the overall number as a **weighted average**, find which subset of sources gives 3.4%, and write the **reconciliation sentence** to send to both.

## Solutions

### Solution 5.1

A possible classification (another is acceptable if you can justify it):

| Person | Role | What they will want to know first |
|---|---|---|
| Owner | Decision maker | How much does it cost, and when does it pay off? |
| Accountant | Expert (numbers) | Where do the numbers come from, and on what assumptions? |
| Logistics manager | User | How will the pickup point be supplied, and by whom? |
| Marketing | User | Which customers, which communication? |
| Outside adviser | Skeptic | Why trust these numbers? What happens if they are wrong? |

A table will not convince the skeptic: you need **a concrete example**, and a word about what you do not know.

### Solution 5.2

```python
a, b = 4.8, 5.3
print(f"points: {b - a:.1f} | relative: {(b / a - 1) * 100:.1f}% | out of 1,000: {a * 10:.0f} → {b * 10:.0f}")
```
<!--output-->
```text
points: 0.5 | relative: 10.4% | out of 1,000: 48 → 53
```

Conversion rises by **0.5 percentage point**, that is **+10%** in relative terms, that is **5 more orders per 1,000 visits** (from 48 to 53). For the owner, choose "**five more orders per 1,000 visits**": concrete, with no ambiguity about the base. Avoid "+10%" on its own (people imagine a jump of ten points); "0.5 point" on its own looks tiny.

### Solution 5.3

1. "On promotion days, the shop receives about **19% more orders**; allowing for the margin of error, between 14% and 25%."
2. "We compared promotion days with **comparable** days (same season, same day of the week, same trend), not with the whole year."
3. "With these data, **we cannot claim** that there is a difference; that does not mean there is none, only that the test is not precise enough to tell."

The first one converts the coefficient: $e^{0.175}-1\approx 0.19$, and the bounds give $0.14$ and $0.25$. The third is the trickiest: "there is no difference" would be **wrong**.

### Solution 5.4

```python
for name, c in {"orange": O.S.ORANGE, "muted gray": O.S.MUTED, "dark gray": O.S.INK2}.items():
    print(f"{name:10s} on white: {O.contrast(c):.1f} | on #f2f2f2: {O.contrast(c, '#f2f2f2'):.1f}")
```
<!--output-->
```text
orange     on white: 3.2 | on #f2f2f2: 2.9
muted gray on white: 3.6 | on #f2f2f2: 3.2
dark gray  on white: 7.9 | on #f2f2f2: 7.1
```

Orange (3.2) does not pass for body text; for a large title it only just clears the threshold of 3, and it falls below it on light gray. Muted gray (3.6) is enough only for large text, which a caption rarely is. **Dark gray** passes everywhere. Correction: title in dark gray or dark blue, orange kept for a **line** or a **large highlighted number** on a white background, caption in dark gray. On light gray, every ratio falls: avoid putting gray on gray.

### Solution 5.5

"**As they stand, our promotions have cost us about \$18,000 of margin in three years; I propose to test a smaller discount at the next one.**" Then: "**I am asking you today to approve this test on half of the products.**" The first sentence gives the answer and the proposal, the second the decision you expect; the method will come **afterward**, if someone asks for it.

### Solution 5.6

```python
print({k: round(v * 100) for k, v in F["late_carrier"].items()})
print({k: round(v * 100, 1) for k, v in F["conv"].items()})
print(round(F["mo_np"], 1), round(F["mo_p"], 1), round((F["mo_p"] / F["mo_np"] - 1) * 100))
```
<!--output-->
```text
{'Carrier A': 16, 'Carrier B': 27, 'Carrier C': 51}
{'direct': 6.9, 'email': 8.7, 'organic': 4.0, 'paid': 3.0, 'referral': 3.8, 'social': 2.2}
32.1 23.6 -26
```

1. "**One in two parcels delivered by Carrier C arrives late**, against one in six for Carrier A." (51% against 16%.)
2. "**Email converts four times as well as social media**: 8.7% of visits against 2.2%."
3. "**During promotions, each order brings in \$24 of margin instead of \$32**" (a quarter less).

### Solution 5.7

```python
low, high = np.percentile(SIM, [5, 95])
print(f"direction: {(SIM < 0).mean() * 100:.0f}% losses | size: {low:,.0f} to {high:,.0f} dollars")
print(f"effect on orders: {F['e'] * 100:.0f}% ({F['e_low'] * 100:.0f}% to {F['e_high'] * 100:.0f}%)")
```
<!--output-->
```text
direction: 99% losses | size: -32,456 to -3,416 dollars
effect on orders: 19% (14% to 25%)
```

*For the owner*: "**We are sure of the direction**: promotions lose margin, in 99 simulations out of 100. **We are less sure of the size**: over three years, the loss is between \$3,400 and \$32,500, and our best estimate is about \$18,000."

*For the auditor*: "The estimated effect on orders is +19% (95% interval: 14% to 25%); the margin lost is \$18,000 (90% range: \$3,400 to \$32,500), and only 1% of the simulations show a gain. The effect comes from a regression, not from an experiment."

*The wrong sentence*: "Promotions bring in exactly **19.2%** more orders." (False precision: the number is an estimate, never exact.) The three numbers: 19%, the range from 14% to 25%, and the percentage of negative simulations.

### Solution 5.8

One possible version:

| Field | Content |
|---|---|
| **Who** | The logistics manager, with Carrier C and one other carrier. |
| **What** | For half of the parcels that would go to Carrier C, drawn at random, use another carrier instead. |
| **When** | Decision before October 15; trial from November 15 to December 31. |
| **How much** | Extra cost to be worked out before the decision; maximum risk: a month and a half of extra cost on half of these parcels. |
| **How to measure** | Late delivery rate (delivery after the promised date), compared with Carrier C over the same period; review on January 20, once the last parcels have arrived. |

Late deliveries in December (55.5%) are about two and a half times as frequent as in the rest of the year (21.6%), and Carrier C is the worst (51% over the whole period): the trial **checks** that the carrier really is the cause, rather than the month.

### Solution 5.9

```python
c = F["conv_overall"] * 100
print(f"conversion: {c:.2f}% → with +19%: {c * (1 + F['e']):.2f}% (+{c * F['e']:.2f} point)")
```
<!--output-->
```text
conversion: 4.78% → with +19%: 5.70% (+0.92 point)
```

"No, it is **19% more orders**, not 19 points of conversion: if the number of visits does not change, a conversion rate of about 4.8% would go up to 5.7%, **a little under one point** more. Your question is the right one: my slide is confusing. I am correcting it right now." Correction of the slide: "**+19% orders on promotion days, compared with similar days (119 orders instead of 100)**". Say thank you, correct it **in front of everyone**, and send the corrected version with the recap.

### Solution 5.10

1. "Which three decisions will the owner make every Monday, and which numbers do they need for each?" → start from the decisions, not from the dashboard. (Metric: one per decision, for example the number of products at risk of a stockout within 15 days.)
2. "Among the customers of 2024, what share did not order again in 2025, and does this rate vary with the acquisition channel?" (Metric: share of customers with no new order within twelve months.)
3. "In the same season, do the weeks with higher advertising spend have more orders?" (Metric: daily orders adjusted for the season. Only an experiment would prove that the advertising is the cause.)
4. "Is the return rate above the usual level of the category, and in which category?" (Metric: returns / lines sold, by category.)

### Solution 5.11

1\) The grid, for this question:

| | High power | Low power |
|---|---|---|
| **High interest** | Owner, logistics manager (involve closely) | Customer service (update regularly) |
| **Low interest** | Accountant (keep informed) | Carrier C (monitor, without inviting them into the room) |

The logistics manager moves up compared with the map in section 5.3.3: on deliveries, they make part of the decisions. A map is valid for **one** question.

2\) Questions for the owner: (1) "What made you ask the question?" (2) "Which decision depends on the answer?" (3) "What do you call a late delivery?" (4) "What would make you change carriers?" (5) "**If you had the answer tomorrow, what would you do differently?**" The last one is the most useful: it separates a curiosity from a decision.

### Solution 5.12

"I understand that you need this quickly. A full analysis of the causes takes **a week**, because I have to cross-check the deliveries, the carriers, and the months. I can offer you two things: **(a)** for Wednesday, a **first reading** of what we can already see (late deliveries in December, by carrier), without the causes; **(b)** the full analysis for next Monday. Which do you prefer, or would you like both?" The answer acknowledges, puts a number on the cost, **offers**, and asks for a **choice**. It does not say no, and it does not promise what you could not deliver.

### Solution 5.13

```python
sess = pd.read_csv(os.path.join(D, "web_sessions.csv"))
g = sess.groupby("source")["ordered"].agg(["mean", "size"])
t = g.assign(mean=(g["mean"] * 100).round(2)).rename(columns={"mean": "conversion (%)", "size": "sessions"})
print(t.to_string())
print(f"overall: {(g['mean'] * g['size']).sum() / g['size'].sum() * 100:.2f}%")
rest = sess[~sess["source"].isin(["direct", "email"])]
print(f"without direct and email: {rest['ordered'].mean() * 100:.2f}% of {len(rest):,} sessions")
```
<!--output-->
```text
          conversion (%)  sessions
source                            
direct              6.94     35566
email               8.68      8892
organic             4.02     43187
paid                3.01     17783
referral            3.76      6351
social              2.16     15243
overall: 4.78%
without direct and email: 3.44% of 82,564 sessions
```

Both numbers are **right**: the first is the conversion of **all** sessions (4.8%), the second that of the sessions that come neither from direct access nor from email (3.4%), that is, of traffic "to be won", less inclined to buy than people who already know the shop (email converts at 8.7%, direct access at 6.9%). Reconciliation sentence: "**Both our numbers are right**: 4.8% is the conversion of all visits; 3.4% is that of visits outside direct access and email. I suggest we write both definitions in the dictionary ("overall conversion" and "conversion excluding direct and email") and always say which one we are quoting." We are not looking for who is wrong: we are looking for **the definition**.

## Hints for the applications

A few hints for the "Your turn" parts of the applications.

**Application 5.1 (new employee).** One short sentence, with no technical word: "During a promotion we get about a fifth more orders, but each one brings in less: in the end, we earn less money."

**Application 5.2 (late deliveries by carrier).** "One parcel in six is late with Carrier A, about one in four with Carrier B, **one in two with Carrier C**." The basis: all the parcels delivered by each carrier over the three years.

**Application 5.3 (palette).** Blue and violet separate the two channels well and stay distinct with protanopia (violet is much darker); **add the direct label** at the end of each line rather than a legend, and a dashed line for one of the two.

**Application 5.4 (short version).** "If we cannot wait for the review: **go down to 10% on half of the products from the next promotion on**, which reduces the discounts we give away, and decide on the rest two weeks after it ends." Do not promise a verdict after the first few days: with so few sales, chance could decide.

**Application 5.5 (safety margin).** First cut **evidence 3** (the most technical: the threshold and the simulation), which stays in the appendix, because the first two pieces of evidence already support the decision. It frees a minute and a half; take the remaining thirty seconds from the questions.

**Application 5.6 (logistics interview).** (1) When did you notice the problem? (2) Which orders are affected? (3) What do you call a late delivery? (4) What have you already tried? (5) What would change for you if late deliveries were cut in half? (6) Who else should I talk to?

**Application 5.7 (correction).** "**Correction**: the number of \$1,324,764 presented yesterday was **gross** revenue. Net of returns, it is \$1,240,295. The gap (\$84,469) corresponds to the refunds. This does not change the recommendation. I am updating slide 4 and the dictionary."


---

# Volume project and self-assessment — exercises and applications

> 🧭 This chapter of the workbook closes Volume IV. It contains **the volume project**: starting from a vague request, design **a one-page dashboard** and **a short presentation** for a precise decision (what should we do about the carriers before December?); then the **self-assessment** (forty questions). It needs no new ideas: each step relies on a chapter of the book. All the charts are produced by the code; no dashboard or presentation software is run (the mock-ups are drawn with matplotlib).

## Volume project

### P.1 The request, and its translation into a question

The logistics manager writes to you: "*Customers are complaining about late deliveries, especially at the end of the year. Can you make me a dashboard? And the owner would like us to talk about it on Monday.*" This is a **vague** request: "dashboard" is a solution, not a need. You hold a short interview (book, 5.3) and turn it into a **scoping sheet**:

| Item | Answer |
|---|---|
| Who decides, and what? | The owner, with the logistics manager: should we **reduce the share of the carrier that is late most often, before next December**? |
| Which testable question? | If we move Carrier C's parcels to Carrier A, by **how much** does the share of late deliveries fall, and at what **cost**? |
| Who will read the dashboard, and when? | The logistics manager, **every Monday**, in less than **five seconds** to know whether the situation is normal. |
| Main metric | Share of deliveries **on time** (total delivery time no longer than the promised 6 days). |
| What we do not know | Whether Carrier A can absorb C's parcels (one parcel in five, which adds nearly half of A's own volume) **without getting worse**; the real cost per parcel. |

> ✅ **Key takeaways.** A deliverable is commissioned by a **decision**, not by a tool. Writing the question and the scoping sheet **before** you draw anything is what keeps you from producing a beautiful dashboard that nobody uses.

The rest follows eight steps, each relying on a chapter of the book:

| Step | Question | Chapter of the book |
|---|---|---|
| P.2 The numbers | Which metrics, calculated only once? | Volume III, 6 |
| P.3 Choosing the charts | Which chart for which question? | 1.1 |
| P.4 The dashboard | How do we organize it on one page? | 1.2, 2.3 |
| P.5 The checks | Is it readable, accessible, honest? | 1.3, 1.4 |
| P.6 The scenario | What happens if we move the parcels? | Volume III, 13 |
| P.7 The story | Which sequence, in five slides? | 4.1, 4.3 |
| P.8 The text | The five-line message and the expected questions | 4.2, 5.2 |
| P.9 The critique | What does this not say? | 5.2 |

> 📦 **The data.** `data/deliveries.csv` (19,420 delivered orders from the Website and Social channels, 2023–2025: carrier, dates, delays, damaged parcels). They are **simulated**; the costs used below are **assumptions**, labeled as such.

### P.2 Step 1: the numbers, calculated only once

We calculate all the metrics **once**, so that the dashboard, the text, and the presentation give the same numbers (Volume III, 6.1).

```python
import sys
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from style import setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK, INK2
setup()

dlv = pd.read_csv("data/deliveries.csv", parse_dates=["order_date", "delivery_date"])
dlv["year"], dlv["month"] = dlv["order_date"].dt.year, dlv["order_date"].dt.month
dlv["week"] = dlv["order_date"].dt.to_period("W-SUN").dt.start_time        # weeks run Monday to Sunday
dlv["days"] = (dlv["delivery_date"] - dlv["order_date"]).dt.days
d25 = dlv[dlv["year"] == 2025]

def wilson(k, n, z=1.96):                                                  # 95% interval of a proportion
    p = k / n
    c = (p + z ** 2 / (2 * n)) / (1 + z ** 2 / n)
    h = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / (1 + z ** 2 / n)
    return c - h, c + h

by_carrier = d25.groupby("carrier").agg(parcels=("late", "size"), late=("late", "sum"),
                                        damaged=("damaged", "sum"))
by_carrier["late_rate"] = by_carrier["late"] / by_carrier["parcels"]
by_carrier[["low", "high"]] = [wilson(k, n)
                                 for k, n in zip(by_carrier["late"], by_carrier["parcels"])]
print(by_carrier.round(3))
print(f"on time in 2025: {1 - d25['late'].mean():.1%}",
      f"| in December: {1 - d25[d25['month'] == 12]['late'].mean():.1%}")
```
<!--output-->
```text
           parcels  late  damaged  late_rate    low   high
carrier                                                   
Carrier A     3363   516       32      0.153  0.142  0.166
Carrier B     2663   704       41      0.264  0.248  0.281
Carrier C     1478   771       62      0.522  0.496  0.547
on time in 2025: 73.5% | in December: 46.0%
```

**Reading the result.** In 2025, 73.5% of deliveries arrive on time, but only 46.0% in December. Carrier C is late in 52% of cases (interval from 49.6% to 54.7%), B in 26%, and A in 15%: the intervals do not overlap, and the ranking is clear.

### P.3 Step 2: choosing the charts

You start from **the question**, not from the chart (book, 1.1): each question calls for a form.

| The manager's question | Form chosen | Why |
|---|---|---|
| Is this week normal? | **Key number** next to its baseline | Read in one second |
| Is the situation getting worse? | Weekly **line** with control limits | Change over time; the noise is shown |
| Which carrier is the problem? | Sorted **bars** with confidence intervals | Comparison of categories; the uncertainty is visible |
| Is it worse in December, for everyone? | **Small multiples** (carriers × months) | Comparison on a common scale |

A pie chart (each carrier's share of parcels) or a 3D heatmap would have answered **none** of these questions.

### P.4 Step 3: the one-page dashboard

We put the visuals together on **one page**, with the most important at the top left, a title that states the conclusion, direct labels, and the book's palette (book, 2.3).


The function that draws the page (about forty lines of matplotlib: five key numbers with their baselines, a line, bars with intervals, three small multiples) is in the workbook's code; calling it produces the figure.


![A one-page dashboard: key numbers with their baselines, weekly line of late deliveries, late deliveries by carrier with intervals, and small multiples by month.](figures/ch10-dashboard.png)

### P.5 Step 4: checking it

Before sending it, we put it through its paces (book, 1.3 and 1.4; five-second test): can the message be read in five seconds? Can a color-blind reader tell the colors apart? Does the text have enough contrast? A **calculation** is better than an impression.

```python
def luminance(hexa):
    r, g, b = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def contrast(a, b):
    la, lb = sorted([luminance(a), luminance(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)

for name, c in [("red (December)", RED), ("gray (other carriers)", MUTED), ("blue (line)", BLUE),
                ("ink (text)", INK2)]:
    print(f"{name:22s} contrast with a white background: {contrast(c, '#ffffff'):.1f}")
print(f"{'red against gray':22s} contrast with each other:         {contrast(RED, MUTED):.1f}")
```
<!--output-->
```text
red (December)         contrast with a white background: 4.0
gray (other carriers)  contrast with a white background: 3.6
blue (line)            contrast with a white background: 4.4
ink (text)             contrast with a white background: 7.9
red against gray       contrast with each other:         1.1
```

The usual threshold for text is 4.5; graphical elements and very large numbers need 3: the bars, the line, and the two red numbers pass, and the small text is written in ink. But the last row is a warning: the red and the gray have almost the **same lightness** (1.1). Printed in black and white, or seen by some color-blind readers, they blend together. The page stays readable because **no information rests on color alone**: December is **labeled** on the line and carries its number on the bars, and Carrier C is named, with its rate.

### P.6 Step 5: the scenario

The decision needs a **number**: by how much would the share of late deliveries fall if we moved Carrier C's parcels to A? We calculate it from the rates observed in December 2025 and from each carrier's share, with the **assumption** that A absorbs the extra parcels without getting worse (Volume III, 13.3). The uncertainty comes from the estimated rates: we propagate it by simulation.

```python
dec = d25[d25["month"] == 12].groupby("carrier")["late"].agg(["sum", "size"])
rng = np.random.default_rng(7)
def overall_rate(rates, p): return float((rates * p).sum())
current_dec = overall_rate(dec["sum"] / dec["size"], dec["size"] / dec["size"].sum())
new = dec["size"].copy(); new["Carrier A"] += new["Carrier C"]; new["Carrier C"] = 0
draws = []
for _ in range(4000):
    t = pd.Series({k: rng.beta(1 + dec.loc[k, "sum"], 1 + dec.loc[k, "size"] - dec.loc[k, "sum"])
                   for k in dec.index})
    draws.append(overall_rate(t, new / new.sum()))
low, mid, high = np.percentile(draws, [5, 50, 95])
print(f"share of late deliveries in December: current {current_dec:.1%}",
      f"| after the transfer (median) {mid:.1%} | 90% interval: {low:.1%} to {high:.1%}")
```
<!--output-->
```text
share of late deliveries in December: current 54.0% | after the transfer (median) 44.3% | 90% interval: 41.6% to 47.1%
```

**Reading the result.** In December, 54.0% of deliveries are late. If Carrier C's 233 parcels went through A (at its December rate), the share would fall to about 44% (90% interval: 42% to 47%): a gain of around ten points, not an end to the problem, because A itself is late 38% of the time in December.

The costs are **assumptions** to be confirmed with logistics: a parcel sent with Carrier A costs \$0.60 more than with C, and a late delivery costs \$4 (customer support, partial refunds). Does the transfer pay for itself?

```python
n_dec = len(d25[d25["month"] == 12]); n_c = int(dec.loc["Carrier C", "size"])
extra_cost = n_c * 0.60
late_avoided = (current_dec - np.median(draws)) * n_dec
print("parcels moved in December:", n_c,
      "| extra parcels for A:", f"{n_c / dec.loc['Carrier A', 'size']:.0%}")
print(f"extra cost: ${extra_cost:.0f} | late deliveries avoided: {late_avoided:.0f}",
      f"| gain at $4 per late delivery: ${late_avoided * 4:.0f}")
print(f"threshold: the transfer pays if a late delivery costs more than ${extra_cost / late_avoided:.2f}")
```
<!--output-->
```text
parcels moved in December: 233 | extra parcels for A: 46%
extra cost: $140 | late deliveries avoided: 109 | gain at $4 per late delivery: $435
threshold: the transfer pays if a late delivery costs more than $1.28
```

**Reading the result.** Under these assumptions, the transfer avoids about 109 late deliveries for \$140 of extra cost: it pays as soon as a late delivery costs more than \$1.28, which is likely (a single partial refund gets there). So the number to discuss is **the real cost of a late delivery**.

### P.7 Step 6: the story in five slides

The story follows the structure of the book (4.1 and 4.3): **the answer first**, the evidence, a recommendation, the decision requested. We turn it into a **storyboard**: the five headline titles and one figure per slide, drawn with matplotlib (no presentation software is run).

```python
slides = [("1. Our request", "Decide before December: reduce Carrier C's share"),
          ("2. The finding", "One parcel in four arrives late in 2025, more than half in December"),
          ("3. The cause", "Carrier C is late one time in two, A one time in seven"),
          ("4. The scenario", "Moving C's parcels to A would cut December's late share from 54% to about 44%"),
          ("5. The decision", "Approve a transfer trial in November, measured every week")]
for title, sentence in slides:
    print(f"{title:16s} {sentence}")
```
<!--output-->
```text
1. Our request   Decide before December: reduce Carrier C's share
2. The finding   One parcel in four arrives late in 2025, more than half in December
3. The cause     Carrier C is late one time in two, A one time in seven
4. The scenario  Moving C's parcels to A would cut December's late share from 54% to about 44%
5. The decision  Approve a transfer trial in November, measured every week
```


![Storyboard of the five-slide presentation: one headline title and one figure per slide. Mock-up drawn with matplotlib, not a screenshot of presentation software.](figures/ch10-storyboard.png)

### P.8 Step 7: the message and the expected questions

We write the five-line message **from the calculations**, so that the text and the figure say the same thing.

```python
late_c, late_a = by_carrier.loc["Carrier C", "late_rate"], by_carrier.loc["Carrier A", "late_rate"]
late_dec = d25[d25["month"] == 12]["late"].mean()
print(f"1) In 2025, {d25['late'].mean():.0%} of deliveries arrived late, and {late_dec:.0%} in December.")
print(f"2) Carrier C is late {late_c:.0%} of the time, against {late_a:.0%} for A.")
print(f"3) Moving its parcels to A would cut December's late share from {current_dec:.0%}"
      f" to about {mid:.0%} (90% interval: {low:.0%} to {high:.0%}).")
print(f"4) The estimated extra cost is ${extra_cost:.0f} for December; it is covered"
      f" if a late delivery costs more than ${extra_cost / late_avoided:.2f}.")
print("5) Decision requested: authorize a trial in November, with weekly tracking"
      " of the share of on-time deliveries.")
```
<!--output-->
```text
1) In 2025, 27% of deliveries arrived late, and 54% in December.
2) Carrier C is late 52% of the time, against 15% for A.
3) Moving its parcels to A would cut December's late share from 54% to about 44% (90% interval: 42% to 47%).
4) The estimated extra cost is $140 for December; it is covered if a late delivery costs more than $1.28.
5) Decision requested: authorize a trial in November, with weekly tracking of the share of on-time deliveries.
```

**The questions to expect** (book, 5.2) and the answers to prepare:

| Likely question | Prepared answer |
|---|---|
| "What if Carrier A cannot keep up?" | This is the scenario's weak assumption: we test it with a **gradual trial** (20%, then 50% of C's volume), using the weekly line as the alarm. |
| "Why not simply switch to another carrier?" | Carrier B is late one time in four as well; switching does not tell you which carrier is **better**: the data do. |
| "How much does it cost?" | An estimated extra cost of \$140 for December (233 parcels × \$0.60), under **assumptions** to be confirmed with logistics; the transfer pays for itself as soon as a late delivery costs more than \$1.28. |
| "Are you sure?" | Of the **direction**, yes (a very clear gap, intervals that do not overlap); of the **size**, less so: hence the interval and the trial. |

### P.9 Step 8: the critique, and the limits

Reread the work as if you were the owner: what does it not say? (book, 5.2).

- **Capacity assumption.** The scenario assumes that, in December, A handles 46% more parcels with the same quality; if A is already saturated in December, the gain disappears.
- **Assumed costs.** The \$0.60 and the \$4 are orders of magnitude; the break-even threshold (the cost of a late delivery above which the transfer pays) is the number to discuss.
- **Causation.** The carriers did not receive the same parcels (destinations, sizes): part of the gap may come from the mix of parcels, not from the carrier. Volume III (11.1) ruled this out for the delivery mode and for December, not for the destination or the size.
- **Satisfaction and returns not measured.** We assume that fewer late deliveries are good for customers; the link with returns or loyalty is not demonstrated here.
- **Simulated data.** The truth (a slower carrier, a December effect) is built in; reality is noisier.

> ✅ **Key takeaways.** A visualization and communication deliverable is judged by what it **allows people to decide**: the right chart, the right text, and the right level of confidence, **together**.

### P.10 Variant: the same thing for the promotions

The same path (question, metric, chart, scenario, story) applies to the decision on the promotions of Volume III. Here are the numbers for the **decision chart**: promotion days bring more orders and less margin, and your chart should show **both**. The raw gaps below still have to be corrected for the season, and given an interval (chapter 4, section 4.1).

```python
days = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
orders, lines = pd.read_csv("data/orders.csv"), pd.read_csv("data/order_lines.csv")
products = pd.read_csv("data/products.csv")
x = (lines.merge(orders[["order_id", "order_date"]], on="order_id")
          .merge(products[["product_id", "purchase_cost"]], on="product_id"))
x["margin"] = x["amount"] / 1.2 - x["quantity"] * x["purchase_cost"]
m = x.groupby("order_date")["margin"].sum().reset_index().rename(columns={"order_date": "date"})
m["date"] = pd.to_datetime(m["date"])
days = days.merge(m, on="date")
pr, npr = days[days["promo_active"] == 1], days[days["promo_active"] == 0]
print(f"orders per day: promotion {pr['order_count'].mean():.1f}",
      f"| outside promotions {npr['order_count'].mean():.1f}")
print(f"margin per day: promotion ${pr['margin'].mean():,.0f}",
      f"| outside promotions ${npr['margin'].mean():,.0f}")
```
<!--output-->
```text
orders per day: promotion 35.4 | outside promotions 32.8
margin per day: promotion $836 | outside promotions $1,054
```

## Self-assessment

**How to use it.** Answer aloud or in writing **before** you read the solution, in one or two sentences. The solution names the sections to reread. Thirty-five correct answers out of forty are the sign of a volume well absorbed; the questions on the optional sections (➕ 1.3, 1.4, 2.4, 2.5, 3.3, 3.4, 4.3, 4.4, 5.3, 5.4) count if you have read them.

### Visualization principles (chapter 1)

1. Which type of chart suits each of these questions: "how many per channel?", "how is revenue moving?", "are big orders rare?", "does price influence returns?", "where do we lose visitors?"
2. Rank these from the most to the least precise to read: area, position on a common axis, color, the length of a bar, angle.
3. A bar chart with a truncated axis starts at 90 to compare 100 and 108. How much taller does the bar for 108 look? What is the real gap?
4. Rewrite the title "Revenue by month" as a title that states the conclusion (in 2025, December's revenue is 2.1 times January's).
5. A gray text (#767676) on a white background: what is the contrast ratio, and does it reach the usual threshold for text?
6. Why should you never encode information with color alone? What do you do instead?
7. What are the two main flaws of a chart with two vertical axes?
8. A pie chart has nine slices. Which form of chart is a better replacement, and why?
9. How do you show Simpson's paradox in one figure (a group wins in every subgroup but loses overall)?
10. What is the use of a checklist before you publish a chart? Name four points.

### Dashboards (chapter 2)

11. In a star schema for the shop, which table is the fact table, and which tables are dimensions?
12. What is the difference between a calculated column and a measure?
13. What does a measure "revenue for the same period last year" do? How do you reproduce it in pandas?
14. What is the five-second test, and what should it show?
15. What are the three levels of a dashboard, and what does each one contain?
16. What is row-level security, and how do you reproduce it in pandas?

### Visualization with Python (chapter 3)

17. In matplotlib, what is the difference between a `Figure` and an `Axes`?
18. Why write a figure as a function that returns the figure?
19. What does the band around a line represent in a default seaborn chart?
20. For a printed report, is an interactive plotly figure a good choice? Why?
21. Sum up the execution model of Streamlit, Dash, and Shiny in one sentence.
22. On a proportional-circle map, one city sells four times as much as another. In what ratio should you choose the radii?
23. Why does a map colored by city or by region mislead about large areas, and what do you do about it?
24. Why does every flat map distort something?

### Storytelling and reports (chapter 4)

25. What is the Minto pyramid, and how does it differ from a chronological account?
26. Rewrite this title: "Results of the promotion analysis" (the result: more orders, less margin).
27. Weekly orders grow by 71% between October and December 2024, but by 12% from December 2023 to December 2024. What is the danger of presenting the first number?
28. Name the sections of an analysis report, in order.
29. The margin per order goes from \$32.08 to \$23.62. What relative change do you give, and how do you word \$17,884 of lost margin in a summary?
30. What is a five-line executive summary?
31. What is a "text that knows when to keep quiet" in an automated report, and which checks should you run before sending?
32. Why might an automated weekly report that compares with the previous week lead to the wrong conclusion? Which comparison is better?

### Presenting to nontechnical audiences (chapter 5)

33. Which three questions do you ask yourself before you prepare a presentation?
34. Translate "the effect is significant at the 5% level" into one sentence for the owner.
35. A rate goes from 6% to 8%. What is the change in points and in percent? What do you say to a nontechnical audience?
36. Give the structure of a ten-minute presentation.
37. How do you express uncertainty without losing the room? Give an example for an effect estimated at +19% (interval from 14% to 25%).
38. During a meeting, you discover a mistake in one of your numbers. What do you do?
39. What does a scoping sheet contain?
40. Two colleagues quote two different revenue figures. What approach do you follow?

## Solutions to the questions

For the numerical questions, let us **calculate** rather than trust our memory.

```python
import numpy as np

print("Q3  apparent height:", round((108 - 90) / (100 - 90), 2), "times",
      "| real gap:", round(108 / 100, 2), "times")
def luminance(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
la, lb = luminance("#ffffff"), luminance("#767676")
print("Q5  contrast of #767676 on white:", round((la + 0.05) / (lb + 0.05), 2))
print("Q22 ratio of the radii for areas in a ratio of 4:", round(np.sqrt(4), 1))
print("Q29 relative change in the margin per order:", f"{23.62 / 32.08 - 1:.1%}")
print("Q35 change:", 8 - 6, "points,", f"{8 / 6 - 1:.1%}")
```
<!--output-->
```text
Q3  apparent height: 1.8 times | real gap: 1.08 times
Q5  contrast of #767676 on white: 4.54
Q22 ratio of the radii for areas in a ratio of 4: 2.0
Q29 relative change in the margin per order: -26.4%
Q35 change: 2 points, 33.3%
```

**1.** Comparing categories: **bars**; change over time: **line chart**; distribution (order values): **histogram** or box plot; relationship between two numerical variables: **scatter plot** (with a straight line or a smoothed curve); loss of visitors step by step: **funnel** (horizontal bars that get shorter) (1.1.1, 1.1.4).

**2.** From the most to the least precise: **position on a common axis**, **length**, **angle**, **area**, **color** (hue or intensity). This is why bars and dots beat pie charts and bubbles (1.1.2).

**3.** The bar for 108 looks **1.8 times** as tall as the bar for 100, although the real gap is **8%** (code above): an axis that does not start at zero exaggerates the gaps (1.4.1).

**4.** For example: "In 2025, December brought in 2.1 times January's revenue". A good title states the **conclusion** the reader should remember, without claiming more than the data do: naming the cause (the season) would take several years of data (1.2.3).

**5.** The contrast ratio is **4.54** (code above): it just reaches the usual threshold of 4.5 for body text. The threshold for graphical elements is 3 (1.3.4).

**6.** Because some people have trouble telling colors apart (up to about one man in twelve, depending on the population), and because a document may be printed in black and white. Back up the color with **another mark**: a label, a shape, a pattern, a position, or a different lightness (1.3.3, 1.3.2).

**7.** (1) The two scales are **arbitrary**: by stretching them, you can make any two lines cross or stick together; (2) the reader does not know which line belongs to which axis, and the chart suggests a **correlation** where there may be none (1.4.4).

**8.** A **sorted bar chart**. Nine neighboring slices are hard to compare by angle and area, whereas a length on a common axis reads precisely and can be sorted (1.4.8, 1.1.5).

**9.** With a **chart by subgroup** (one color per subgroup, or small multiples) next to the overall average: you see that, within each group, the effect goes one way, and that the mix of group sizes reverses the overall trend (1.4.9).

**10.** It prevents oversights: an axis that starts at zero (or a note saying it does not), units, source, period, headline title, color that does not carry the information alone, counts displayed, log scale announced (1.4.11).

**11.** The **fact** table is the **order lines** table (one row = one measured event: quantity, amount). The **dimensions** are the products, the customers, the dates, and the channels (2.1.2).

**12.** A **calculated column** is evaluated **row by row** when the data are refreshed, and stored; a **measure** is evaluated **on demand**, in the context of the visual (filters, groupings). Total revenue is a measure; the before-tax amount of a line is a calculated column (2.1.3).

**13.** It calculates revenue for the same period shifted by one year, in the current filter context. In pandas: aggregate by month, shift by one year (`shift(12)` on complete months, or a join on the same month of the previous year), then compare (2.4.1).

**14.** You show the dashboard for five seconds to someone who has never seen it, then you hide it and ask what they remember: the **main message** should come through with no explanation (2.3.4).

**15.** **Overview** (the key numbers and their trend, readable in five seconds), **analysis** (compare, break down, find where the gap comes from), **detail** (the rows you need to check or to act) (2.3.2).

**16.** Each user sees only **the rows they are entitled to** (their region, for example). You reproduce it by filtering the table with a rule that depends on the user, before any calculation (2.4.3).

**17.** The `Figure` is the **whole page** (size, resolution, overall title); an `Axes` is **one chart** on that page (axes, lines, labels). A figure can hold several `Axes` (3.1.1).

**18.** For **reproducibility**: the function takes the data as input and returns the figure; you can call it again with other data, test it, and avoid a script's hidden state (3.1.8).

**19.** A **95% confidence interval** of the mean, estimated by resampling; it depends on the number of observations and assumes that they are independent, which is not always true for time series (3.1.7).

**20.** Not on its own: paper reproduces neither hovering nor zooming; the figure must **stand alone** as a still image (title, labels, annotations). Interactivity is for exploring on screen (3.2.3).

**21.** **Streamlit** reruns the whole script at every interaction; **Dash** calls callback functions that link inputs to outputs; **Shiny** builds a reactive graph in which only the parts concerned are recalculated (3.3.2 to 3.3.4).

**22.** The **area** must be proportional to the value, so the radius is proportional to its **square root**: for four times the sales, a radius **twice** as large (code above). A radius proportional to the value would exaggerate the gap (3.4.2).

**23.** Large areas take up a lot of surface and draw the eye whatever their population. Use rates (**per inhabitant**, per customer), add labels, or replace the map with a **table** or bars if geography adds nothing (3.4.4, 3.4.5).

**24.** Because a curved surface cannot be flattened without distorting **distances, areas, angles, or shapes**: you choose the projection that preserves what matters for the question (3.4.6).

**25.** You start with the **answer** (the conclusion and the recommendation), then you give the arguments that support it, from the most to the least important; a chronological account tells what you did, not what the reader should remember (4.1.3).

**26.** For example: "Promotions bring in 19% more orders, but they lose margin". The title is the **conclusion**, not the topic (4.1.4).

**27.** It is a choice of **period** that exaggerates: October to December is the climb into the high season. The **December-to-December** number (+12%) neutralizes the season: presenting the first one would be **cherry-picking**, and it would mislead the reader (4.1.7).

**28.** Summary (conclusion and recommendation), question, data, method, results, limits, recommendations, appendices (4.2.1).

**29.** Relative change: $23.62/32.08-1\approx-26.4\%$ (code above). In a summary, you round: "about \$18,000 of lost margin", with a basis for comparison ("over the 153 promotion days") (4.2.3).

**30.** Five lines, each with a role: the **context**, the **finding** (the answer), the **why** (the number that explains it), the **recommendation**, and the **decision requested**, with its date (4.3.1).

**31.** It is a generated text that **makes no comment** when the data do not support a conclusion (a change within the noise, outdated data). Checks before sending: **freshness** of the data, control **totals**, counts, missing values, consistency with the previous period (4.4.3, 4.4.4).

**32.** Because a comparison with the previous week mixes the **season**, **chance**, and the **underlying trend**: in November, almost everything goes up. Compare with the **same week of the previous year** (remembering that yearly growth adds increases of its own), and flag only what stands out from the noise (4.4.2, 4.4.3).

**33.** **Who decides, and what**; **what the person will do with the answer**; **how much time** you have, and at what level of detail (5.1.2).

**34.** For example: "If the promotions changed nothing, we would see a gap this large less than one time in twenty: so we are fairly sure that there is an effect". Avoid saying "there is a 95% chance that the effect exists" (5.1.4).

**35.** 2 **points** more; in relative terms, $8/6-1\approx33\%$ more (code above). Say "from 6% to 8%, that is 2 points more", and avoid "+33%" without stating the base, which is confusing (5.1.5).

**36.** The answer first, **three pieces of evidence**, the recommendation, the **decision requested**, the next steps; about one minute for the answer, two minutes per piece of evidence, and the questions afterward (5.2.1, 5.2.2).

**37.** By giving the **direction** with confidence and the **size** as a range: "The promotions add orders, around 19%, somewhere between 14% and 25%; we are sure of the direction, less so of the exact size" (5.2.3).

**38.** **Say so right away**, gauge its effect on the conclusion, correct it or offer to come back with the verified number, without improvising; hiding a mistake costs far more than admitting it (5.2.7).

**39.** The **question** you are answering, the **decision** and the person responsible for it, the **scope**, the **success criteria**, the **deadlines**, the **data** available and their limits, and the stakeholders' written approval (5.3.5).

**40.** You do not settle it by authority: compare the **definitions** (scope, period, sales tax included or not, cancellations), explain the **gap step by step** (the reconciliation method of Volume II), then have both people **agree** on a single definition (5.4.4).

## Your self-assessment grid

For each row: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Choose a chart according to the question | 1.1 |
| Simplify, annotate, and title a figure | 1.2 |
| Choose accessible colors | 1.3 |
| Spot and avoid misleading charts | 1.4 |
| Build a star schema and measures | 2.1, 2.2 |
| Design a dashboard for a decision maker | 2.3 |
| Know DAX, row-level security, and other tools | 2.4, 2.5 |
| Produce high-quality matplotlib and seaborn figures | 3.1 |
| Use plotly, and know when interactivity helps | 3.2 |
| Write a dashboard application | 3.3 |
| Show data on a map without misleading | 3.4 |
| Structure a data story | 4.1 |
| Write a clear report | 4.2 |
| Write a summary, a one-pager, a presentation | 4.3 |
| Automate a recurring report | 4.4 |
| Adapt your message to your audience | 5.1 |
| Present results and recommendations | 5.2 |
| Scope a request and interview stakeholders | 5.3 |
| Negotiate, collaborate, keep your integrity | 5.4 |
| Deliver a dashboard and a presentation for a decision | Volume project |
