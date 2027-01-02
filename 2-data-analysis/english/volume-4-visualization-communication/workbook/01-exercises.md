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
