# Introduction: A Finding That Nobody Understands Has No Value

> "A correct analysis that nobody understands is a wasted analysis."

## One correct result, three presentations

The three previous volumes taught you to **find** answers: reading data, preparing them, analyzing them. One step is left, the one that many people forget and that decides everything: **making people understand**. A result has no effect until the person who has to decide has understood it, remembers it, and believes it.

One Friday, the owner writes to you:

> "*On Monday I decide whether we run the January promotion again exactly as it is. What do I need to know? I will only have ten minutes.*"

You did the analysis in Volume III: on the 153 promotion days of these three years, the promotion raised orders but lowered the margin. What is left is to **show** this result. Here are the four numbers you have in hand.


```python
cols = ["order_count", "revenue", "margin"]
table = pd.DataFrame({"ordinary days": normal[cols].mean(),
                      "promotion days": promo[cols].mean()}).round(1)
table.loc["margin per order"] = [round(order_margin["normal"], 1), round(order_margin["promo"], 1)]
print(table)
```
<!--output-->
```text
                  ordinary days  promotion days
order_count                32.8            35.4
revenue                  3338.5          3300.1
margin                   1053.9           836.4
margin per order           32.1            23.6
```

These four lines say everything, but they **say nothing to someone who has ten minutes**. The reader has to compare them in their head, guess which ones matter, and guess that the gap in orders (32.8 against 35.4) is **underestimated** by the raw comparison (promotions run in slow seasons: see Volume III, chapter 3). This is the **first presentation**: the raw table. The result is exact, and it helps nobody.

Second presentation: you make a chart, quickly, in the first format that comes along.

Third presentation: you start from the **decision** ("run it again or not?") and from what the owner needs to remember ("more orders, but less margin"), and you build the chart and the sentence for that purpose.


![Two presentations of the same result. On the left, bars whose axis starts at 32 orders: the promotion seems to quadruple sales. On the right, the same analysis presented from the decision, with a title that states the conclusion.](figures/ch00-three-versions.png)

Look at what each presentation leads the owner to do.

| Presentation | What she takes away | What she decides |
|---|---|---|
| **1. The raw table** | nothing precise: "the numbers are close" | run it again like every year, for lack of a signal |
| **2. The chart with a truncated axis** | the promotion bar is **4 times as tall** as the other one, although the real gap is only 7.8% | extend the promotion: it "quadruples sales" |
| **3. The chart built for deciding** | "more orders, but less margin" | run the promotion again **with smaller discounts**, or test it |

The result is the **same** in all three cases; the decision is not. The chart on the left is not just clumsy: an axis that starts at 32 instead of 0 **manufactures** an impression (a promotion that quadruples sales) that the data do not support. The chart on the right uses no tricks: a zero in the middle, bars that start from that zero, colors that give the sign of the gap, a title that states the conclusion, values written out. The only thing missing is the uncertainty (the effect on orders is estimated at between 14% and 25%): chapter 4 adds it. This is the whole point of this volume: **a visualization is an argument, and an argument is built for a reader**.

## Exploring or explaining

We make charts for two very different reasons, and the same chart almost never serves both.

| | **Explore** | **Explain** |
|---|---|---|
| **For whom?** | you | someone else |
| **Question** | "What is in these data?" | "What should I remember, and what should I decide?" |
| **Quantity** | dozens of charts, made quickly | one or two, polished at length |
| **Care** | none: default settings, automatic axes | headline title, chosen colors, annotations |
| **Lifetime** | a few minutes | a report, a meeting, a dashboard |

The previous volumes (above all Volume III, chapter 1) taught **exploration**. This volume teaches **explanation**: choosing, **simplifying**, **laying out**, then **telling the story**. The most important move in explaining is to **remove**: remove the charts that do not serve the decision, the elements that clutter, the numbers that nobody will read.

## The reader and the decision first

Before drawing anything, you answer three questions, in this order.

1. **Who is reading?** The owner does not have the same time, the same statistical background, or the same worries as the logistics manager or an accountant.
2. **Which decision should this inform?** "Run the promotion again?", "change carriers?", "hire someone?". A chart with no decision in sight is decoration.
3. **What is the one thing to remember?** If it does not fit in one sentence, you have **two** charts, or none.

The answers to these three questions settle almost everything else: the type of chart (chapter 1), the tool, static or interactive (chapters 2 and 3), the structure of the story (chapter 4), and the way you present it (chapter 5).

> 💡 **Intuition.** A good chart is a sentence you can see. If you cannot say the sentence, you do not know yet what the chart should show.

## From analysis to decision: five links

An analyst's work is a chain. One weak link is enough to lose the result.


![The chain from analysis to decision: analysis, chart, story, presentation, decision. The previous volumes cover the first link; this volume covers the next four.](figures/ch00-chain.png)

You prepare the first three links alone, in front of a screen. The fourth one, the **presentation**, involves other people: that is where you find out that the question asked was not quite the one you thought. Hence the importance, upstream, of **gathering requirements** (chapter 5, section ➕ 5.3): many analyses fail not because of a calculation error, but because they answer a question that nobody asked.

## Do not mislead

Visualization has a special power: **people believe a chart**. A table of numbers invites reading; a chart gives an impression before anyone has read it. This power calls for three rules, which this volume applies to every figure.

1. **Show what the data say, not what you would like them to say.** A truncated axis, a scale chosen to make a line climb, a title that claims more than the figure shows: these are **choices**, and choices that mislead (chapter 1, section ➕ 1.4).
2. **Show the uncertainty.** A number with no interval and no context suggests a precision that does not exist; Volume III said so again and again, and now you have to **draw** it (error bars, bands, ranges).
3. **Say what you do not know.** A note such as "outside promotion periods" or "incomplete data before March" is more useful than a beautiful line with nothing written on it.

These rules are not only moral: they are **practical**. A decision maker who has been misled once no longer trusts the analyst, and trust is the capital of this profession.

## How to read this volume

The volume has five chapters, all built around the same idea: **start from the reader and the decision**.

| Chapter | Underlying question | What you will be able to do |
|---|---|---|
| **1. Visualization Principles** | "Which chart, and how do I make it readable?" | choose a type of chart, simplify, lay out; ➕ color and accessibility, misleading charts |
| **2. Dashboards** | "How do I follow the business without drowning?" | design a dashboard for its users; know where Power BI, Tableau, and their equivalents fit |
| **3. Visualization with Python** | "How do I produce these figures in a reproducible way?" | matplotlib, seaborn, plotly; ➕ Dash, Streamlit, and Shiny dashboards; ➕ maps |
| **4. Storytelling and Report Writing** | "How do I tell the story of an analysis?" | structure a story, write a report; ➕ one-pagers, automated reports |
| **5. Presenting to Nontechnical Audiences** | "How do I get a recommendation adopted?" | know your audience, present; ➕ gathering requirements, cross-cutting skills |

The chapters are read in order; the ➕ sections are optional. Each chapter opens with a situation the owner faces and closes with a summary; the exercises and the volume project (a **dashboard** and a **short presentation** for a decision maker) are in the **workbook**.

> 🧭 **A note on tools.** This volume does not ask you to master every tool it mentions. The principles (chapters 1, 4, and 5) hold for any of them; the tools of chapter 3 are the ones the book runs. Commercial dashboard tools are **described, not run** (see "The Volume's Map, Data, and Environment").

> ✅ **Key takeaways.** An analysis has value only if it is **understood** and **used**. You start from the **reader** and the **decision**, you build **one** message, you choose the form that carries it, and you never mislead: not with the scale, not with the title, not by staying silent about the uncertainty.


# The Volume's Map, Data, and Environment

This section opens the volume with five things: the **map of the chapters**, the **catalog of datasets**, the **environment** you need to redo the figures, the **screenshot policy**, and the book's **visual style**. It takes ten minutes to read, and then serves as a reference.

## The volume's map

Each chapter answers a situation the owner faces. The five chapters form the core path and are read in order; the sections marked ➕ are optional.

| Chapter | Starting situation | Contents |
|---|---|---|
| **1. Visualization Principles** | "This chart tells me nothing: do it again." | choosing the right chart, clarity and layout; ➕ color, accessibility, design systems; ➕ common mistakes and misleading charts |
| **2. Dashboards** | "I want to see the essentials of the week on a single page." | Power BI, Tableau (described, not run), design based on what users need; ➕ advanced Power BI; ➕ Looker, Metabase, Superset, Qlik |
| **3. Visualization with Python** | "Every Monday I want the same figures, without redoing them by hand." | matplotlib and seaborn, plotly and interactive charts; ➕ Dash, Streamlit, Shiny; ➕ maps |
| **4. Storytelling and Report Writing** | "Tell me the story of the year in two pages." | structuring a story, writing a report; ➕ executive summaries, presentations; ➕ automated reports |
| **5. Presenting to Nontechnical Audiences** | "You are presenting this to the committee on Thursday." | knowing your audience, presenting results and recommendations; ➕ gathering requirements; ➕ cross-cutting skills |
| **Volume project (workbook)** | "A dashboard and ten minutes to convince" | a dashboard and a short presentation for a decision maker |

## The datasets

Everything is **simulated**, with fixed seeds. The volume takes over the datasets of Volume III **unchanged** (`build/analysis_data_a3.py`, itself built on the shop's database of Volumes I and II) and adds a single file, `cities.csv`, produced by `build/visual_data_a4.py`. So the analyses are **already done**: here, we **show** them. The docstring of `analysis_data_a3.py` gives the built-in truth of each dataset.


The last column lists the chapters whose calculations (book or workbook) read the file.

| File | Contents | Rows | Chapters |
|--------------------------------|------------------------------------|------------|----------------------|
| `customers.csv` | customers (signup, birth year, city, acquisition channel, loyalty card) | 6,000 | 1, 2, 3 |
| `products.csv` | catalog (category, price, purchase cost, supplier) | 120 | 1 to 5 |
| `orders.csv` | one row per order (date, customer, channel, delivery, promo code) | 36,395 | 1 to 5 |
| `order_lines.csv` | one row per item in an order | 83,905 | 1 to 5 |
| `returns.csv` | returned lines | 5,002 | 1, 5 |
| `daily_activity.csv` | one row per day: orders, revenue, weather, promotion, advertising | 1,096 | 1 to 5 (time series, promotion) |
| `daily_incidents.csv` | the same series with injected incidents | 1,097 | 1 (annotating an anomaly) |
| `ab_email.csv`, `ab_site.csv` | two A/B tests | 12,000; 38,622 | none |
| `web_sessions.csv` | website sessions in 2025: source, device, funnel | 127,022 | 1, 2, 5 |
| `campaigns.csv` | monthly advertising spend by source | 36 | workbook, how to use it |
| `budget_actual_2025.csv` | budget and actuals by month, category, and channel | 216 | 1, 5 |
| `industry_benchmark.csv` | **fictional** median and quartiles of an industry | 12 | none |
| `monthly_income_statement.csv` | the shop's income statement | 36 | 1 (waterfall) |
| `annual_balance_sheet.csv` | the shop's balance sheet | 3 | none |
| `deliveries.csv` | deliveries of the Website and Social orders | 19,420 | 1 to 5, project |
| `daily_stock.csv` | stock level of 20 products in 2025 | 7,300 | 2 (stockouts) |
| `purchase_orders.csv` | orders placed with suppliers | 1,500 | none |
| `employees.csv`, `employee_years.csv`, `departures.csv` | human resources (small samples) | 64; 245; 20 | none |
| `cities.csv` | **new**: 20 fictional cities, coordinates on a fictional map, fictional region, population | 20 | 1, 2 (regions), 3 (maps) |

The files marked "none" are not used in any calculation of this volume: they are provided so that you can practice showing other analyses from Volume III (an A/B test that is not significant, a balance sheet, small samples).


### The cities file

`cities.csv` is the only new dataset. It is used for the maps of section ➕ 3.4, **with no real geography at all**: the cities are placed on a **fictional map** 120 km by 90 km (about 75 by 56 miles), measured by two coordinates, `x_km` and `y_km`.

```python
print(tables["cities"].head(4).to_string(index=False))
```
<!--output-->
```text
  city  x_km  y_km   region  population
City A  10.1   4.6 Region 1       43700
City B  32.5  20.3 Region 1      170000
City C  57.9   7.7 Region 3       11300
City D  84.5   7.3 Region 3       17000
```

The populations and the regions are invented; the cities are the same as those in the customers' `city` column. There is **no real-world base map, and no downloaded map tiles**: here, a map is a scatter of points, proportional circles, and calculated polygons (section ➕ 3.4).

## The truth files

The datasets of Volume III carry their built-in truth in the docstring of `analysis_data_a3.py` and, for the incidents, in `truth_incidents.csv`. This volume uses it in a particular way: **a chart can be judged against what it should have shown**. When an example compares a good chart and a bad chart of the same data, the truth tells you which one is faithful.

## Regenerating the data

The data can be regenerated in a few seconds (`python build/visual_data_a4.py`) and come out identical every time (fixed seeds). Run the script from the volume's folder.

```bash
python build/visual_data_a4.py        # rewrites data/*.csv (datasets of Volume III + cities.csv)
```

## The environment

The volume uses the tools of the previous volumes, plus the visualization tools. Here is what each one is for.

| Need | Tool | Chapters |
|---|---|---|
| Handle the data | **pandas** | all |
| Cross-check a number in SQL | SQLite | 2 |
| Estimate an effect with its interval | **statsmodels** | introduction, 4, 5 |
| Static figures | **matplotlib** (the book's style) | all |
| Statistical charts | **seaborn** | 3 |
| Interactive figures | **plotly** (HTML), photographed with a headless browser | 3 |
| Dashboards written in code | **Dash**, **Streamlit** (Python), **Shiny** (R) | 3 |
| Charts in R | **ggplot2** (`r` blocks, when useful) | 3 |
| Automated reports | **nbformat**, **nbclient** (parameterized notebook), headless browser (screenshot of the report) | 4 |
| Commercial BI tools | Power BI, Tableau, Looker, Qlik: **described, not run** | 2 |
| Open-source BI tools | Metabase, Superset: **described, not run** | 2 |

```python
from importlib.metadata import version
print({p: version(p) for p in ["pandas", "matplotlib", "seaborn", "plotly", "dash", "streamlit"]})
```
<!--output-->
```text
{'pandas': '3.0.6', 'matplotlib': '3.11.2', 'seaborn': '0.13.2', 'plotly': '7.1.0', 'dash': '4.4.1', 'streamlit': '1.65.0'}
```

```r
cat(R.version.string, "| ggplot2", as.character(packageVersion("ggplot2")),
    "| shiny", as.character(packageVersion("shiny")), "\n")
```
<!--output-->
```text
R version 4.4.3 (2025-02-28) | ggplot2 3.5.1 | shiny 1.10.0 
```

The exact versions matter little: they are given so that the book's numbers and figures can be reproduced.

## Screenshots: what this book shows, and what it does not show

This book talks about tools, but it **reproduces no commercial product's interface**. Here is the rule we follow, because it matters for how far you can trust the figures.

- **The charts** are produced by the book's code: they are real results, and you can reproduce them.
- **The open-source tools we run here** (Dash, Streamlit, Shiny, plotly) are photographed for real, with a headless browser (a browser without a window, driven by a program): these are **real screenshots** of what they display.
- **The commercial tools** (Power BI, Tableau, Looker, Qlik) are **not installed** on the machine that produces the book, and their screens are protected: we **describe** them, we explain their concepts (data model, visual, filter, publishing) with the label "not run here", and we show **drawn mock-ups** (generic rectangles, with no logo and no product identity) to locate the areas of a dashboard. Their menus change from one version to the next: *check the documentation of your version*.
- **Images from the internet** are used only if their license allows reuse, with credit and source in the caption; this volume uses none in this section.

> 🧭 **Why not simply copy a screenshot?** Because the screens of a commercial product cannot be freely redistributed, and because a screenshot ages fast. An honest mock-up and an explanation of the **concepts** last longer than the look of an interface.

## The book's visual style

All the figures in the book share one style, defined in `build/style.py`. It follows four choices, which are **the principles of chapter 1 put into practice**.

1. **A light, neutral background** and **quiet grid lines**: the content comes before the decoration.
2. **A short palette, in a fixed order** (blue, orange, aqua, violet, red): the same color stands for the same thing from one chart to the next; we **never use more colors than we can name**.
3. **Labels written on the data** rather than a legend to decode, whenever possible.
4. **A sans serif font** (DejaVu Sans), readable at every size.

Contrast can be measured: the **contrast ratio** between a color and its background is calculated (with the relative luminance formula of the web accessibility guidelines), and the guidelines ask for at least **4.5:1** for body text and **3:1** for graphical elements.


![The colors of the book's palette with their contrast ratio, calculated against the background. Only aqua fails to reach the 3:1 threshold recommended for graphical elements.](figures/ch00-palette.png)

The result is **honest**: blue (4.3:1), orange (3.1:1), and red (3.9:1) pass the 3:1 threshold for graphical elements, violet and ink pass it easily, and the **secondary gray** (3.5:1) is fine for elements, **not for body text**. **Aqua** (2.7:1) **does not reach** the threshold: the palette uses it for filled areas and thick lines, **always backed up by a label or a shape**, never alone. The rule that accessibility depends on (chapter 1, section ➕ 1.3) is exactly this one: **never let color alone carry the information**.

## Conventions

- **Currency and names**: amounts are in dollars, the cities are called "City A" to "City T", the regions "Region 1" to "Region 4", and no one is named (we speak of "the owner", "the logistics manager", by their role). Selling prices **include** an example sales tax of 20% (in the United States, sales tax is usually added on top of the displayed price).
- **Dates**: we analyze the year 2025 (and 2023–2024 for trends), with the picture taken on December 31, 2025. In the weekly figures, a week runs from **Monday to Sunday**.
- **Seeds**: every simulation sets its seed, so that the results can be reproduced.
- **Figures**: every figure in the book has a caption that says **what to read in it**; that caption also serves as alternative text, because it states the message.
- **Built-in truth**: when there is one, it is revealed **after** the analysis.

> ✅ **Key takeaways.** The data are fictional, clean, and their truth is known: they are there to teach you to **show** an analysis, not to do one. The book shows only what it runs or what it draws honestly, and it applies to its own figures the principles it teaches.


---

# Chapter 1: Visualization Principles

> "A chart is not an illustration of the analysis: it is the analysis, as the other person is going to read it."


One Monday, the owner sends you a one-line message, with a screenshot attached: "**I got your chart, and I don't understand what I'm supposed to conclude from it.**" The chart in question is the one you sent on Friday, with some pride: the website's conversion rate by traffic source, six bars in six colors, a black grid, a legend, a title that says "Chart 1". Every number is correct. And yet an attentive reader, who knows her business better than you do, gets nothing out of it.

This is not a data problem: it is a **translation** problem. Between the table of numbers in front of you and the decision the owner has to make, there is a person, and that person has a few seconds. The chart is what crosses that gap. If it is badly chosen, badly ordered, overloaded, or misleading without meaning to be, all the analysis of the three previous volumes is lost at the last step.

![Before and after: the same table of six conversion rates by source, on the left as the tool produces it with careless settings, on the right after a few simple moves (sorting, one color, direct labels, a title that states the conclusion). Figure built with matplotlib from the website's 2025 sessions (simulated data).](figures/ch01-before-after.png)


The figure above is the program of this chapter. On the left, the draft; on the right, the same data after half an hour of work. Nothing was added that is not already in the table: we **sorted**, **removed**, **named**, and **stated**. The message itself does not change: email converts about **four times** as well as social media (8.7% against 2.2%). But on the right, the owner **reads** it in three seconds.

This chapter sets out the principles that make this possible. It does not talk about any tool yet: dashboard tools come in chapter 2, programming charts in chapter 3. The principles hold for all of them.

## The path through this chapter

- **1.1 Choosing the right chart.** We start from the **question** the reader is asking, not from the type of chart we know how to make. A decision tree, the **hierarchy of visual encodings** (position, length, angle, area, color), the same data told in four ways, the catalog (bars, lines, scatter plots, histograms, waterfalls, heatmaps), and what is better avoided (crowded pie charts, dual axes, radar charts, 3D).
- **1.2 Clarity, simplicity, and layout.** Removing what says nothing, ordering, labeling directly, writing a **title that states the conclusion**, taking care of axes and units, comparing with **small multiples**, thinking about the meeting room, and **redrawing** a chart in five moves, before and after.
- **1.3 ➕ Color theory, accessibility, design systems.** Three families of palettes, color that has one meaning and only one, **color blindness** simulated by computation, **contrast** computed with a public formula, and the **design page** that makes all of a company's dashboards consistent.
- **1.4 ➕ Common mistakes and misleading charts.** Ten pitfalls, each with the chart that misleads and its corrected version: truncated axis, areas and 3D, different scales, dual axis, cherry-picked period, percentages without counts, suggested correlation, nine-slice pie chart, Simpson's paradox in pictures, log scale that is not flagged. For each one: **who is misled, by what, with what consequence**.

> 💡 **Intuition.** A chart is an **argument**. Like any argument, it has a thesis (what to conclude), evidence (the data), and a form (what makes it convincing, or misleading). Choosing a chart means choosing the most **honest** form, and the **fastest to read**, for a thesis you can defend.

> ⚠️ **Pitfall.** "That's how my tool made it" is not a justification. The default settings of a piece of software know neither your reader, nor your question, nor the decision that follows: they produce a **possible** chart, not a **good** one.

## The data of the chapter

The examples come from the simulated **shop** of the previous volumes: orders and order lines for 2023–2025 (revenue, sales tax included, of \$1,139, \$1,189, then \$1,325 thousand), daily activity (advertising, promotions, weather), the website's sessions in 2025 (conversion by source), the income statement, returns, **cities** (twenty fictional cities, from "City A" to "City T", on an invented map), and the series "with incidents" (a website outage, an exceptional closure) from Volume III. Everything is **simulated**; the built-in truth acts as the judge here: a chart is "faithful" if it lets the reader see what really happened in the data.

People are referred to **by their role**: the owner, the logistics manager, the lender. The numbers in the prose are computed by executed blocks; the figures are all drawn with matplotlib (the code is stored in `build/tools_ch01.py` so as not to clutter the text). No screenshot of a commercial product appears in this chapter.


## 1.1 Choosing the right chart

Before drawing anything, you need to know **what the reader is looking for**: comparing, following a change, seeing a distribution, spotting a relationship, locating a gap. This section gives a method for going from the question to the chart, explains why some forms are easier to read than others (it is a matter of perception, not of taste), shows the same data told in four ways, then reviews the charts you should know and those better avoided.

### 1.1.1 Start from the question, not from the chart

A beginner opens their tool, picks "chart" from the menu, then looks at what the tool suggests. An experienced analyst does the opposite: they first write, in one sentence, **the question the chart must answer**. The type of chart almost always follows.

![Decision tree: each question you ask about the data calls for a family of charts. Diagram drawn with matplotlib.](figures/ch01-decision-tree.png)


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


- **Grouped bars**: "*which channel is the strongest, month by month?*" We compare neighboring heights. In December, the website sells \$90 thousand, the shop \$73 thousand, and social media \$20 thousand. Thirty-six bars is a lot: a month is easy to read, a trend is not.
- **Lines**: "*how does each channel change?*" We follow a shape over time; the website is ahead of the shop almost every month (except in April and August), and its August dip is more pronounced. The lines are **labeled directly** (the name at the end of the line): no legend needed.
- **Stacked areas**: "*what is the total, and what is it made of?*" December's total (\$184 thousand) is read at once. On the other hand, only the bottom layer (the shop) starts from zero: the shape of the middle layer mixes its own changes with those of the layer underneath. This is not the chart for comparing the channels.
- **Heatmap**: "*when are the strong months of each channel?*" It lets you spot them very quickly (December, darker), but gives **no precise number**.

Over the whole year, the website accounts for 46.6% of revenue (\$618 thousand out of \$1,325 thousand), the shop for 42.3%, and social media for 11.0%. None of the four charts says this straight away: it is a **fifth question** (the composition of the year), which calls for yet another form (a single 100% bar, or three sorted bars).

> ⚠️ **Pitfall.** Making **a single** chart that answers every question. There is no such thing: a chart is good for **one** question, and a report contains several. Section 1.2 comes back to this with the requirement of one message per figure.

### 1.1.4 The catalog: eight charts to know

Here are the charts used most often, each introduced by its question, all drawn with the shop's data.

![Eight questions, eight charts: compare, follow over time, show a composition, see a distribution, relate two variables, compare with a target, follow a funnel, locate places. Figure built with matplotlib (simulated data).](figures/ch01-gallery.png)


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


Without any calculation, we read that staff (\$141 thousand), marketing (\$73 thousand), and rent and utilities (\$65 thousand) together absorb **67%** of the gross margin, and that operating income keeps only 9.6% of it. (If you add up the rounded labels, you get 39 rather than 40: it is a rounding effect, not a mistake.) A table would give the same numbers; the waterfall also gives **their relative weight** and **the order in which they follow one another**. As for its title, it states the conclusion ("absorb two-thirds of the gross margin"), which we will learn to do in 1.2.3.

**The heatmap** crosses two categories, here the day of the week and the month, and represents the number of orders by a color intensity. (Throughout the book, weeks run from Monday to Sunday.)

![Heatmap of the orders of 2025: the day of the week in rows, the month in columns, the number of orders written in each cell. Figure built with matplotlib (simulated data).](figures/ch01-heatmap.png)


Of the 12,946 orders of 2025, Saturdays account for 2,607 (20.1%) and Sundays for 1,212 (9.4%). Two patterns appear at a glance: two **columns** (November and December, 26% of the year's orders) and one **row** (Saturday). The darkest cell (Saturdays in December, 341 orders) is worth **5.4 times** the lightest (Sundays in February, 63). Writing the values in the cells makes up for the low precision of color (1.1.2).

> 🧭 **In practice.** For a heatmap, a **sequential** ramp (from light to dark, a single hue) suits counts; a **diverging** ramp (two hues on either side of a neutral center) suits gaps to a reference (budget, average). Section 1.3.1 shows both.

### 1.1.5 What is better avoided, and why

Some charts are so common that they seem neutral. They all have an alternative that is easier to read.

**The pie chart.** It suits **two or three slices**, one of which is close to a quarter, a half, or three-quarters (angles the eye recognizes), and whose **sum is a whole**. As soon as neighboring slices have to be compared, bars win.

![Pie chart and sorted bars for the same six shares of 2025 revenue by category (Garden 26.7%, Home 23.0%, Décor 19.5%, Cookware 17.6%, Bath 8.9%, Stationery 4.3%). Figure built with matplotlib (simulated data).](figures/ch01-pie.png)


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


## 1.2 Clarity, simplicity, and layout

The right type of chart is not enough: a chart can be correct and unreadable. This section gives the moves that turn a "correct" chart into a **clear** one: removing, ordering, naming, titling, aligning, comparing, adapting to the room. It ends with a complete redesign, step by step, of the chart the owner did not understand.

### 1.2.1 Removing what says nothing

Every element of a chart asks the eye for a small effort: a line, a color, a legend, a grid. When the element **carries information**, the effort is worth it. When it carries none, it merely competes with the elements that matter. This is sometimes called the **data-ink ratio**: the share of the ink (of the pixels) that draws data, out of all the ink used.

Let us look at the starting chart, the one you sent without reworking it, on the website's conversion rate by traffic source:

![Five states of the same chart: the draft, then sorting, one accent color, direct labels with neither grid nor axis, and finally the title that states the conclusion. Figure built with matplotlib from the 2025 web sessions (simulated data).](figures/ch01-steps.png)


The first panel ("the draft") piles up common flaws that we can count:

- **Six bright colors** for six categories that have no reason to be told apart by color (the axis already names them).
- A **legend** that repeats what the axis says, and that overlaps the grid.
- A **black grid**, more visible than the data.
- A vertical axis called "value", with no unit; a title, "Chart 1", that says nothing.
- Names **tilted** at 45 degrees, which you have to tilt your head to read, and raw names from the database ("referral", "organic") instead of plain language.

To decide what to remove, here is a simple test: **if I hide this element, does the reader lose anything?** If not, remove it. The test sounds brutal; it almost always gives a better chart. The only exception is whatever is needed to **avoid a misreading**: the unit, the period, the source, a zero.

> 💡 **Intuition.** A clear chart is not an **empty** chart: it is a chart in which everything that remains has a reason to be there. The grid, for example, is not forbidden; keep it **very light** (it helps to read a value) or replace it with the values written on the bars.

### 1.2.2 Ordering and labeling directly

**Ordering.** The categories of a database are often in alphabetical order, or in the order in which they appeared: that order has **no meaning** for the reader. You should sort:

- by **decreasing value** (or increasing) for a comparison of categories: the largest at the top of a horizontal chart;
- by **natural order** when there is one: months in calendar order, age bands from youngest to oldest, the steps of a funnel in the order of the journey;
- and only as a last resort, in alphabetical order (when the reader is looking for a specific name in a long list).

In the second panel of the previous figure, sorting alone makes the ranking appear immediately: email (8.7%), direct (6.9%), organic search (4.0%), partner sites (3.8%), paid ads (3.0%), social media (2.2%). We also turned the bars **horizontal**, because the names are long: a name written horizontally is read effortlessly.

**Labeling directly.** A legend forces the eye to go back and forth between the bar and the color key. When you can write the name **on** or **next to** the element, the legend goes away:

- for bars, the name is already on the axis, and the **value** is written at the end of the bar (panel 3);
- for lines, the name is written **at the end of the line** (as we did for the lines of section 1.1.3);
- for a scatter plot, label the few points that matter and leave the others anonymous.

With the values written, the horizontal axis and the grid become useless: we remove them. The table below sums up the logic of these first three moves.

| Move | What you remove | What you gain |
|---|---|---|
| Sort | the arbitrary order of the database | a ranking read effortlessly |
| Label directly | the legend and the value axis | less going back and forth |
| Rename | raw names ("referral") | language the reader understands |

### 1.2.3 The title that states the conclusion

The title is the **first thing read**, and very often the only one. There are two ways to use it:

- the **descriptive** title says what the chart is about: "Monthly revenue 2025";
- the **headline** title says **what to conclude from it**: "Monthly revenue is multiplied by 2.5 between February and December: November and December bring in 25% of the year."

![Same line, two titles: on the left the descriptive title, on the right the headline title, with two annotated points (February and December) and the November-December zone highlighted. Figure built with matplotlib from the monthly revenue of 2025 (simulated data).](figures/ch01-title.png)


The two lines are identical. But on the left, the reader has to hunt for the information: where is the bump? How big is it? Why show it? On the right, she is told: from \$73 thousand in February to \$184 thousand in December, that is, **2.5 times** as much, and the last two months make up a quarter of the year (24.7%). She may disagree, but she knows **what you are claiming**.

A recipe for a headline title: **a subject, a verb, a number, a comparison**. "Monthly revenue (subject) is multiplied (verb) by 2.5 (number) between February and December (comparison)." Put the secondary information (period, unit, method) in a smaller **subtitle**, in gray, and the **source** at the foot of the chart.

> ⚠️ **Pitfall.** A headline title is a **commitment**: it must be true, and the chart must show it. "Sales collapse" above a two percent drop is a lie; "Sales fall by 2%" is information. The title is not the place to exaggerate.

**Annotating what you know.** A chart can also carry **annotations**: a short phrase, in the right place, that explains a dip or a bump. Here is the shop's daily revenue over eleven weeks of 2025, without and then with annotations.

![Daily revenue from March 1 to May 15, 2025: on the left without annotation, with unexplained dips; on the right with the two known events (a three-day website outage, a two-day exceptional closure). Figure built with matplotlib from the series "with incidents" (simulated data).](figures/ch01-annotation.png)


On the left, the two deepest dips raise questions: a measurement error, a real drop? On the right, a simple band explains them: the three-day **website outage** (\$1.18 thousand a day on average, or 39% of an ordinary day, whose median is \$3.04 thousand) and the two-day **exceptional closure** (\$1.33 thousand, or 44%). The reader no longer wonders what happened; she can move on to the next question. To annotate is to do in her place the detective work you have already done. And only that work: the isolated dip of April 22 (\$1.43 thousand) has no known cause, so we leave it without a label rather than invent one.

### 1.2.4 Axes, units, alignment, and visual hierarchy

Here are a few short rules that prevent most misreadings.

**Axes.**

- A **bar** **always** starts at zero (the length is the measurement). A **line** may start elsewhere, provided that the axis is **readable** and that you are not trying to suggest a disaster or a miracle (1.4.1).
- The **unit** is written: "\$ thousand", "%", "orders per day". An axis without a unit forces the reader to guess.
- **Tick marks** are few and round (0, 50, 100, 150), in the reader's own number format: here, a comma for thousands and a point for decimals.
- Avoid **breaking** an axis in the middle (the "zigzags" that skip values); if one value dwarfs the others, move it to a second chart.

**Numbers.** Round to what the decision requires: "\$1,325 thousand", not "\$1,324,763.72". Keep the **same number of decimals** throughout a series (8.7%, 6.9%, 4.0%: not 8.7%, 6.9%, and 4%). A number with neither unit nor period is not a result.

**Alignment and space.** Align titles, subtitles, and notes on the **left**, along the same vertical line (the edge of the axis); leave **white** space between blocks rather than lines; group what belongs together (a title and its subtitle) and separate what is different.

**Visual hierarchy.** In a chart, not everything is equally important. Say so through **size** (the title larger than the tick labels), **weight** (the title in bold), **color** (a single bright hue, the rest in gray), and **position** (the message at the top left, the source at the bottom). A useful rule: you should be able to **blur** the figure and still make out the title, the highlighted element, and the rest.

> 🧭 **In practice.** Keep a **single accent color** per chart (the book's blue) and put all the context in gray. The eye goes straight to what is colored, so what is colored must be what you want to say.

### 1.2.5 Small multiples

When there are **several series to compare over time**, it is tempting to draw everything on a single chart. With three lines, it works; with six, it turns into a plate of spaghetti. **Small multiples** offer an alternative: **one small chart per series, all on the same scale, side by side**.

![On the left, six lines of monthly revenue by category on a single chart; on the right, the same lines as small multiples, one category per panel, with the other five in gray for reference. Figure built with matplotlib from 2025 sales (simulated data).](figures/ch01-small-multiples.png)


On the left, it is hard to tell which line is which, and several lines merge. On the right, each panel tells a simple story:

- **Garden** peaks in July (\$56.7 thousand) and comes back down;
- **Décor** stays between \$13 and \$28 thousand from January to November, then **more than doubles** between November and December (\$60.9 thousand, or 2.2 times November);
- **Home**, **Cookware**, **Bath**, and **Stationery** rise at the end of the year, with Stationery staying below \$8 thousand a month.

Three rules for successful small multiples: the **same scale** in every panel (otherwise you compare slopes that do not have the same unit, see 1.4.3); a meaningful **order** of the panels (by value, by season, not at random: here, by annual revenue); and the **other series in gray** in each panel, so that the reader sees where each one stands relative to the others.

### 1.2.6 Thinking about the room: legibility on a projection screen

A chart designed on an office screen is often unreadable once projected in a meeting room or shrunk to fit on a slide. There are two reasons: **distance** (people read from afar) and **shrinking** (the size of the characters decreases with that of the figure).

![The same chart with 6.5-point fonts (left) and 12-point fonts (right): from the back of a room, the left-hand version is lost; the right-hand one holds up better, but it still falls short of the 18 points recommended for a slide. Figure built with matplotlib from the website's conversion rate by source (simulated data).](figures/ch01-projection.png)


The guidelines used in this book are the following:

- **at least 18 points** for any projected text, **24 points or more** for titles;
- a figure inserted in a slide gets **shrunk**: a 10-point font in a figure 11 inches wide, brought down to 6 inches, becomes a **5.5-point** font. So draw the figure **at the size** at which it will be seen, or make the fonts larger;
- **few elements**: six bars can be read from ten feet away, sixty cannot;
- **thick lines** (at least 2 points) and **large markers**;
- **strong contrast** with the background (section 1.3.4); a light, plain background is easier to read on than a gradient or a photograph.

> ⚠️ **Pitfall.** Testing your chart **on screen, up close**. Step back ten feet, or shrink it to the size of a postage stamp: if all you see is gray, you need to simplify.

### 1.2.7 A single message: redrawing in five moves

The path from the draft of section 1.2.1 to the final chart takes five moves, which you can apply to almost any chart:

1. **Put in order**: sort, turn horizontal if the names are long, rename.
2. **One color, one accent**: everything in gray except the element of the message (here, email).
3. **Label directly**: values at the end of the bars; remove the legend, the grid, and the axis that is no longer needed.
4. **Title with the conclusion**: a title that states the message, a source at the foot.
5. **Reread**: the blur test, the "nothing left to remove" test, a reading by someone else.

Here is the core of the final state, in about ten lines: quality comes from the **choice of elements**, not from the amount of code.

```python
import matplotlib.pyplot as plt
s = F["conv"].sort_values()                         # the website's conversion rate by source, in %
fig, ax = plt.subplots(figsize=(6, 3))
ax.barh(s.index, s.values, color=["#b9b8b0"] * 5 + ["#2a78d6"])   # gray, except email
for i, v in enumerate(s.values):
    ax.text(v + 0.1, i, f"{v:.1f}%", va="center")
ax.set_title("Email converts 4 times as well as social media", loc="left", fontweight="bold")
ax.set_xticks([]); ax.grid(False)
for side in ("top", "right", "bottom", "left"):
    ax.spines[side].set_visible(False)
print(len(ax.patches), "bars; title:", ax.get_title(loc="left"))
plt.close(fig)
```
<!--output-->
```text
6 bars; title: Email converts 4 times as well as social media
```

To turn it into the final chart, only the readable names and the source line are missing. The **checklist** below, which guides the rereading, deserves to be pinned above your desk:

| Question before sending | Expected answer |
|---|---|
| Do I have **one single idea**? | Yes, and I can say it in one sentence. |
| Does the **title** state the conclusion? | Yes, with a number. |
| Are the bars **sorted**? | Yes, or the order is natural. |
| Do the **colors** mean something? | Yes, one accent color, the rest in gray. |
| Can I **remove** anything? | No: everything that remains is useful. |
| Are the **unit**, the **period**, and the **source** there? | Yes, in small type, but legible. |

> ✅ **Key takeaways.** Clarity is not an artistic talent: it is a **procedure**. Put in order, accent, label, title, reread. A clear chart is one in which the reader has nothing to guess.

> 📒 **Practice.** Workbook, chapter 1: applications 1.3 to 1.5, exercises 1.4 to 1.6.


## 1.3 ➕ Color theory, accessibility, and design systems for dashboards

Color is the most powerful and the most misused tool in visualization: it catches the eye before anything else, and it is not read in the same way by everyone. This section presents three families of palettes, the rule "one color, one meaning", the **simulation of color blindness**, and the **calculation of contrast**, then shows how to gather these decisions in a **design page** that applies to all of a company's dashboards. The section is optional if you only want to make a decent chart, but essential if you build dashboards that other people will read every day.

### 1.3.1 Three families of palettes

You do not use the same palette for **categories**, for **ordered quantities**, and for **gaps around a center**.

![Three families of palettes: qualitative (unordered categories), sequential (from low to high, here 2025 revenue by category and by month in \$ thousand), and diverging (a variance from a budget, centered on zero: blue is above budget, red below). Figure built with matplotlib (simulated data).](figures/ch01-palettes.png)


- **Qualitative** (left panel): **clearly distinct** hues, with no order among them, for **categories**. Six hues at most: beyond that, the eye can no longer tell them apart and the reader has to check the legend (group categories instead, or switch to small multiples, section 1.2.5). Here the bars are already named by the axis: the colors are only there to show the palette, and in a report a single hue would do (1.2.1).
- **Sequential** (middle): **one hue**, from light to dark, for an **ordered quantity** (from low to high). The values here range from \$2.9 thousand (Stationery in July) to \$60.9 thousand (Décor in December). Dark means "a lot", without exception.
- **Diverging** (right): two hues on either side of a **neutral center**, for a **gap to a reference**. The reference here is the budget: out of seventy-two cells (six categories, twelve months), twenty-two are **below** budget (in red), the others above (in blue). Three cells, including the most extreme (+32.4%, Garden in October), exceed the scale's ±25% limit: beyond it, every cell has the same shade, which is what the pointed end of the color bar signals.

Here are three classic mistakes to avoid:

- Using a **qualitative** palette (a rainbow) for a quantity: the eye reads **categories** where there is a continuum, and believes it sees sharp boundaries where there are none.
- Using a **sequential** palette for a gap: the center ("on budget") becomes an arbitrary color in the middle of the scale.
- Placing the **center** of a diverging palette anywhere other than on the neutral value: zero must be light gray, not pale blue.

> 💡 **Intuition.** Choosing a palette means answering the question: "*what should the color say?*" Distinct categories? An intensity? One side of a threshold? The answer decides the family.

### 1.3.2 One color, one meaning (and only one)

Within a set of charts, a color must always **mean the same thing**: if blue stands for the "Shop" channel in one chart, it does not stand for "budget" in the next. Without this discipline, the reader has to reread the legend of every figure, which is exactly what the colors were supposed to spare them.

A few simple conventions:

- one **main color** (here, blue) for the element of the message; **gray** for the context;
- one **alert color** (red) reserved for what is unfavorable, and one **success color** (aqua) for what is favorable. Use them **sparingly**: a dashboard where everything is red or green no longer signals anything;
- never a supposedly universal **cultural meaning**: red is "bad" only in contexts where that has been agreed, and the same goes for green being "good";
- the **same color** for the same category **throughout the document** (the shop is always blue, the website always orange).

> ⚠️ **Pitfall.** "Red for losses, green for gains" seems obvious. It is not readable by everyone (1.3.3), nor always right: a drop in returns is **good** news. Saying in words what the color means ("below budget", "above") is better than assuming it will be understood.

### 1.3.3 Color blindness: simulate instead of assuming

"Color blindness" refers to a family of differences in color vision. The most common form is a difficulty in telling **red** from **green** (among people of Northern European ancestry, about one man in twelve and one woman in two hundred; it is less common in most other populations). Its two main types, in their complete form, are **protanopia** (no sensitivity to red) and **deuteranopia** (no sensitivity to green); much rarer, **tritanopia** concerns blue and yellow.

There is no need to guess what these people see: you can **compute** it. Each type of vision corresponds to a **3 × 3 matrix** that transforms the original colors into perceived colors. The matrices used here were published in 2009 by Machado and his colleagues; we first convert the sRGB color into linear light intensities, multiply by the matrix, then go back to sRGB.

```python
import numpy as np
from matplotlib.colors import to_rgb
M_DEUT = np.array([[0.367322, 0.860646, -0.227968],        # deuteranopia (severity 1.0)
                   [0.280085, 0.672501, 0.047413],
                   [-0.011820, 0.042940, 0.968881]])
def deut_view(color):
    v = np.array(to_rgb(color))
    lin = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)    # sRGB -> linear
    o = np.clip(M_DEUT @ lin, 0, 1)
    return np.where(o <= 0.0031308, 12.92 * o, 1.055 * o ** (1 / 2.4) - 0.055)
red, green = "#d62728", "#2ca02c"
dist = lambda a, b: round(float(np.linalg.norm((np.array(a) - np.array(b)) * 255)))
print("red-green distance, typical vision:", dist(to_rgb(red), to_rgb(green)))
print("red-green distance, deuteranopia  :", dist(deut_view(red), deut_view(green)))
```
<!--output-->
```text
red-green distance, typical vision: 209
red-green distance, deuteranopia  : 30
```

The "distance" here is the length of the segment between two colors in red-green-blue space (from 0 to 442): it is only a rough guide, but the order of magnitude speaks for itself. The classic red and green, which are **209** apart for typical vision, drop to **30** in deuteranopia: they become two browns that are almost impossible to tell apart.

![The same bars seen by different people. Top row: the classic "red-green" palette; bottom row: the book's palette. Columns: typical vision, protanopia, deuteranopia, tritanopia, grayscale (black-and-white printing). Simulation computed with matplotlib.](figures/ch01-color-blindness.png)


The top row shows the result: in protanopia and deuteranopia, the first four bars of the "red-green" palette are reduced to shades of olive and brown. In grayscale, which is also what happens to a page printed in black and white, red and green have almost the same **lightness** (a ratio of only 1.48): they can hardly be told apart either. The book's palette, at the bottom, does better on hues: blue stays blue, and orange becomes an ocher that is quite distinct from it in protanopia and deuteranopia. It is not perfect for all that: orange and red, already close for typical vision (distance 38), become even closer in deuteranopia (31), and in grayscale blue and red (lightness ratio of 1.12), like orange and aqua (1.14), are almost identical. **This is why the palette is never enough**: bars carry their names, and series their labels.

The rules that follow from this are simple:

1. **Never let color alone carry the information.** Back up the color with a **label** (the name of the channel at the end of the line), a **symbol** (▲ ▼), a marker **shape**, or a **pattern** (hatching, solid and dashed lines).
2. **Vary the lightness**, not just the hue: a light color and a dark one can be told apart in every form of vision.
3. **Avoid the red-green pair** for opposing categories. If the convention of the trade imposes it (favorable/unfavorable), add the sign (+ and −) or a word.
4. **Test**: simulate the three forms before publishing a chart or a dashboard, just as you check the spelling.

> ✅ **Key takeaways.** A chart must remain readable **without color** (in black and white, or for a person who confuses red and green). Color reinforces the information; it is not its only carrier.

### 1.3.4 Contrast can be computed

Light gray text on a white background tires the eye and becomes unreadable on a projection screen. Rather than judging "by eye", we measure the **contrast ratio** between two colors, with the formula published in the Web Content Accessibility Guidelines (WCAG). It starts from the **relative luminance** of a color, which measures how much light it gives off, with a different weight for each primary (the eye is more sensitive to green than to blue):

$$L = 0.2126\,R + 0.7152\,G + 0.0722\,B \qquad\text{(after conversion to linear intensities)}$$

The contrast ratio between two colors with luminances $L_1 \ge L_2$ is then $(L_1 + 0.05)\,/\,(L_2 + 0.05)$. It ranges from **1** (two identical colors) to **21** (black on white). The guidelines ask for at least **4.5:1** for body text, and **3:1** for large text (18 points, or 14 points in bold) and for the graphical elements needed to understand the content (bars, lines, icons).

```python
def rel_lum(c):
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
def contrast_ratio(c1, c2):
    a, b = sorted([rel_lum(c1), rel_lum(c2)], reverse=True)
    return (a + 0.05) / (b + 0.05)
print("black on white:", round(contrast_ratio((0, 0, 0), (1, 1, 1)), 1))
print("the book's blue on white:", round(contrast_ratio(to_rgb("#2a78d6"), (1, 1, 1)), 1))
```
<!--output-->
```text
black on white: 21.0
the book's blue on white: 4.4
```

Black on white reaches the maximum (21:1), as expected. The book's blue on white gives 4.4:1, **just below** the 4.5 threshold for body text. You can use it for large titles, lines, and bars, not for a paragraph in small type.

![Contrast ratio of eight color combinations, computed with the formula of the accessibility guidelines: only the dark texts reach 4.5:1; aqua (2.7:1) and a gray that is too light (1.7:1) are insufficient. Figure built with matplotlib.](figures/ch01-contrast.png)


The figure applies the formula to the book's colors, on its light background. The main text (19.2:1) and the secondary text (7.7:1) pass easily. The gray of the tick labels (3.5:1) is suitable only for large elements: this is a deliberate choice, because we want tick labels to be **barely noticed**. Blue (4.3:1) and orange (3.1:1) are suitable for lines and large titles, not for body text. Aqua (2.7:1) is **insufficient** for writing, and even falls short of the 3:1 asked of graphical elements: we keep it for surfaces (a bar, an area), always **backed up by a label**. That is why the colored titles and labels in this chapter's charts use darkened versions of the palette (5.2:1 for the dark aqua, 4.9:1 for the dark red), obtained as in application 1.7. Finally, a very light gray on white (1.7:1) is a classic of the "discreet text" that nobody reads.

> 🧭 **In practice.** Important numbers are written in **ink** (black or very dark gray), never in a light color. Color is there to point to an element, not to write in. And for text written **on** a color (a number inside a bar), compute the contrast of that pair too: white on the book's blue gives 4.4:1, acceptable for large text only.

### 1.3.5 One design page for all the dashboards

When a company produces dozens of dashboards, each one may end up with its own colors, its own fonts, its own way of naming "revenue" (before tax? with tax?). Readers who go from one to another have to **relearn** how to read every time. The answer fits on one page: the **design system** (or "data style guide"), which settles the choices of this section once and for all.

![One page of rules for the shop's dashboards: palette (with the meaning of each color), typography, grid, components (a KPI card, a chart card), and conventions. Mock-up drawn with matplotlib; it does not reproduce the interface of any tool.](figures/ch01-design-system.png)


The page in the figure has five headings:

1. **Palette**: five colors plus a gray, each with its **role** (main, to watch, favorable, secondary, unfavorable, context).
2. **Typography**: three or four sizes, with their use (page title, chart title that states the conclusion, text, source).
3. **Grid and spacing**: a margin, a gutter, a number of columns, a maximum number of visuals per page (six, here).
4. **Components**: the form of a KPI card (above: "Revenue with tax, 2025: \$1,325 thousand, +11.4% on 2024") and that of a chart card.
5. **Conventions**: "one title = one conclusion", "always the period, the unit, the source", "never color alone", unambiguous **names** ("revenue before tax" or "revenue with tax", never "revenue" alone), the format of numbers.

There are three benefits, from the most obvious to the most underrated: **consistency** (readers recognize at once what they are looking at), **speed** (colors are not debated again for every new dashboard), and **quality** (accessibility decisions are made **once**, by someone who has time to test them, rather than ten times, by someone in a hurry).

> 🧭 **In practice.** Keep the design page **next to the code or the file of the dashboard**, with a version number, and reread it before every new dashboard. Dashboard tools (chapter 2) let you save a palette and a theme to reuse them; the menus change from one version to the next: check your tool's documentation.

> ✅ **Key takeaways.** Three families of palettes for three uses; one color, one meaning; color is **never** alone; contrast can be **computed**; and all of this goes into a **design page** that you apply everywhere.

> 📒 **Practice.** Workbook, chapter 1: applications 1.6 and 1.7, exercises 1.7 and 1.8.


## 1.4 ➕ Common mistakes and misleading charts

A chart can mislead without a single number being false. All it takes is an axis that does not start at zero, a well-chosen period, or two adjusted scales for the reader to draw a conclusion that the data do not support. This section presents **ten pitfalls**. Each is shown by a chart that misleads, then by its corrected version; and for each one we answer three questions, because that is how you measure how serious a mistake is: **who is misled, by what, with what consequence**.

One clarification before we start: most of these pitfalls are **unintentional**. We fall into them because the tool suggests it by default, because the chart "looked better" that way, or because we did not see what the reader would see. But the effect is the same, and so is the responsibility of the person who publishes.

> ⚠️ **The honesty rule.** If you like a chart **because it supports your message**, reread it as if you were trying to contradict it. The three questions of this section (who, what, what consequence) are there for that.

### 1.4.1 The truncated axis

**The pitfall.** A bar represents a value by its **length**. If the axis does not start at zero, the length no longer represents the value: it represents the **gap** to the value where the axis was cut. Revenue for 2023, 2024, and 2025 (\$1,139, \$1,189, and \$1,325 thousand) gives an example.

![On the left, the three annual revenue figures on bars whose axis is cut at \$1,100 thousand: 2025 looks almost six times as tall as 2023. On the right, the same bars with an axis at zero: +16% in two years. Figure built with matplotlib (simulated data).](figures/ch01-truncated-axis.png)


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


The same goes for **3D charts**: a bar in perspective can no longer be read against a grid, its height depends on the viewing angle, and the bars at the back are partly hidden. There is **no case** in which the 3D effect helps to read a number.

**Who is misled, by what, with what consequence?** *Any reader*, by the **area** and the **perspective**, which amplify large values. *Consequence:* gaps that are overestimated or ranked wrongly (the bar in front looks larger than the one behind, even when it is smaller).

**The fix.** Represent values by **length** (flat bars); if you absolutely must use circles (on a map), make the **area** proportional to the value, and add **number labels**. No 3D.

### 1.4.3 Different scales that make things look comparable when they are not

**The pitfall.** When you place two charts side by side, each with **its own axis**, they look equally large, even if one represents almost four times as much as the other. The monthly revenue of the shop and of social media in 2025 shows it.

![At the top, two lines (shop, social media), each with its own axis: the two variations seem to have the same magnitude. At the bottom, the same lines on the same axis from \$0 to \$85 thousand: the actual scale appears. Figure built with matplotlib (simulated data).](figures/ch01-scales.png)


At the top, the shop's line and the social media line both climb spectacularly, and you could believe they carry comparable weight. At the bottom, with a common axis, the shop reaches \$73.4 thousand in December and social media \$20.4 thousand: social media accounts for only **11.0%** of the year's revenue. We also see that, in relative terms, social media grows **more** from February to December (×3.7) than the shop (×2.2), but from a much lower level: both readings are true, and it is the common axis that allows us to hold them together.

**Who is misled, by what, with what consequence?** *A manager who compares channels*, by the **apparent equality** of charts with free axes. *Consequence:* an advertising budget split as if the two channels carried the same weight.

**The fix.** When you **compare**, put the series on **the same axis** (small multiples with a common scale, section 1.2.5). When you want to show the **shape** of a small-scale series, you may leave its axis free, but **say so** ("each chart has its own axis") and avoid placing the charts side by side as if they were comparable.

### 1.4.4 The dual axis

**The pitfall.** Two lines on a single chart, one read on the left (in \$ thousand), the other on the right (in number of orders): you can choose the two scales so that the lines **match** or, on the contrary, so that they diverge. With the monthly advertising spend and orders of 2025, here is what a "good" choice of scales gives.

![On the left, monthly ad spend (left axis, from \$0 to \$14 thousand) and the number of orders (right axis, from 0 to 2,000) in 2025: the two lines seem to move together, because the two scales were chosen for that. On the right, the scatter plot of the same twelve months: the relationship shows without any choice of scale. Figure built with matplotlib (simulated data).](figures/ch01-dual-axis.png)


The correlation between the two series over these twelve months is 0.80: it really exists. But the chart on the left **does not prove it**: the apparent agreement of the lines is the result of the scales chosen on the right (0 to 2,000) and on the left (0 to 14). With 0 to 3,000 on the right, the line for orders would be much flatter and would no longer look like the one for ad spend. The scatter plot on the right involves **no adjustment of one series to the other**: one point per month, ad spend on the horizontal axis, orders on the vertical axis.

**Who is misled, by what, with what consequence?** *Managers who read "advertising sells"*, by the **manufactured match** of two scales. *Consequence:* an advertising budget increased on the strength of a resemblance between lines that could have been obtained with many other pairs of series.

**The fix.** Two charts **one above the other** on the same time axis (one per series), or a scatter plot. If you use a dual axis in spite of everything, **color** each axis like its line and write the units; avoid adjusting the scales so that the lines touch. But correlation, even when real, is **not a cause**: see 1.4.7.

### 1.4.5 The cherry-picked period

**The pitfall.** "Sales have grown by 53% in three months." The sentence is based on **correct** numbers: monthly revenue goes from \$120 thousand in October to \$184 thousand in December 2025 (three months shown, two months apart). But on its own, it suggests that growth is accelerating.

![On the left, a line over three months only (October to December 2025), titled "Sales have grown by 53% in three months". On the right, three full years: the same rise happens again at the end of every year (orange zone); it is a season. Figure built with matplotlib (simulated data).](figures/ch01-cherry-picking.png)


Over three full years, the same rise from October to December is found every time: +53.0% in 2023, +54.7% in 2024, +53.1% in 2025. This is not an acceleration, it is the **season**. And by choosing other endpoints, you can also tell the opposite story: from January to February 2025, revenue falls by 19%, yet nobody would say that the shop is collapsing.

**Who is misled, by what, with what consequence?** *The lender or the owner*, by the **choice of endpoints**. *Consequence:* a forecast extrapolated from a seasonal slope (too much stock ordered for January, staff hired in December for a demand that will not last).

**The fix.** Show **at least one full cycle** (one more year than what you want to talk about), compare with the **same month of the previous year**, and say why you chose the period. An honest sentence is better than a flattering period: "December revenue is 17% higher than in December 2024."

### 1.4.6 Percentages without counts

**The pitfall.** A ranking of **rates** ("the most returned products") puts at the top products with **few sales**, because a small count makes a rate jump around. Take the returns on the lines sold through social media: 120 products, with an average return rate of 6.7%.

![On the left, the ranking of the six products with the highest return rate (from 19% to 14%), without their counts. On the right, the rate of each product against the number of lines sold, with the average (solid line) and the 95% limits (dashed lines): small counts spread out like a funnel. Figure built with matplotlib (simulated data).](figures/ch01-sample-sizes.png)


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


Six products exceed the 95% limit, against **three** expected by pure chance out of 120 products (about four with an exact calculation, because for small counts chance more easily produces high rates); none exceeds the 99.8% limit. So the right message is neither "these products are bad" nor "all is well": it is "**to watch**, with counts too small to conclude".

**Who is misled, by what, with what consequence?** *The purchasing manager*, by a **ranking of rates without counts**. *Consequence:* a product withdrawn from the catalog, or a supplier blamed, on the strength of five returns.

**The fix.** Always **give the count** next to the rate ("18.5% of 27 lines"), rank only the products with a minimum count, or draw a **funnel plot** that shows where chance is enough to explain the gap (intervals and small counts are covered in Volume III, chapters 2 and 4).

### 1.4.7 The suggested correlation

**The pitfall.** Two lines that rise together do not necessarily **cause** each other. Here are the shop's advertising spend and orders, month by month, over three years.

![On the left, the scatter plot of monthly ad spend and monthly orders over 36 months, titled "correlation 0.81". On the right, the same points with November-December in orange, March-May in blue, and the other months in gray: the season drives both advertising and sales. Figure built with matplotlib (simulated data).](figures/ch01-correlation.png)


Over 36 months, the correlation is **0.81**: strong. The figure on the right explains why it proves nothing: in November and December, the shop spends on average **\$12,214** a month on advertising, against **\$5,158** in the other months (2.4 times as much), and records **1,574** orders against **898** (1.8 times as many). The season pushes both up. If we remove November and December, the correlation drops to **0.16**: almost nothing. (This pitfall and the way to untangle it are covered in Volume III, chapters 2 and 3: here, remember that the **chart** must not suggest a cause that the analysis has not established.)

**Who is misled, by what, with what consequence?** *The owner*, by a **scatter plot or a title that mentions a correlation without putting it in perspective**. *Consequence:* doubling the advertising budget while counting on an effect that the season alone explained.

**The fix.** Color or separate by the hidden variable (the season), **compare within the same season**, and write the title with caution: "Ad spend and orders rise together at the end of the year, but the season is enough to explain it."

### 1.4.8 The nine-slice pie chart

**The pitfall.** Beyond four or five slices, a pie chart can no longer be read: the colors blur together, a legend, if there is one, forces the eye to go back and forth, and neighboring slices cannot be told apart. The 2025 revenue by city (20 fictional cities) is a textbook case.

![On the left, a nine-slice pie chart (the first eight cities and "other cities"): neighboring colors and angles blur together. On the right, the same shares as sorted bars, with "other cities" (30.4%) in gray. Figure built with matplotlib (simulated data).](figures/ch01-nine-slice-pie.png)


Two slices, City F (6.2%) and City G (6.0%), differ by only 0.2 points, or **0.8 degrees** of angle: nobody can separate them on a pie chart. On the bars, the order and the values are immediate. And the largest "slice" is that of the **other cities** (30.4%), which is a catch-all: we put it in gray, at the bottom, so that it is not mistaken for a city.

**Who is misled, by what, with what consequence?** *An area manager*, by too many colors and angles that are too close. *Consequence:* a wrong ranking of the cities, hence a misplaced sales priority.

**The fix.** Sorted bars, number labels, small categories grouped into a discreet "other", or a chart limited to the first eight.

### 1.4.9 Simpson's paradox in pictures

**The pitfall.** An overall average can say the opposite of every subgroup (this is Simpson's paradox, seen in Volume III, chapter 1). A chart that shows only the overall average misleads all the more because it is "simple". Average revenue per day, with and without a promotion, is an example.

![On the left, average revenue per day on days without a promotion (\$3,339) and on promotion days (\$3,300): promotions "bring in less". On the right, the same comparison month by month (January, June, July, November, the only months with promotions): promotions bring in more, every time. Figure built with matplotlib (simulated data).](figures/ch01-simpson.png)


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


## Chapter 1 summary

You can now:

- **start from the reader's question** to choose the chart (compare, follow, break down, show a distribution, relate, explain a path, cross) rather than from the tool;
- **rank the encodings** by reading precision (position, length, angle, area, color) and make up for it with number labels every time you leave position or length;
- **tell the same data in four ways** and know which question each one answers;
- **avoid** crowded pie charts, dual axes, radar charts, 3D, and gauges, and replace them with bars, two charts one above the other, or a scatter plot;
- **remove, order, name, title, reread**: redraw a chart in five moves, with a **title that states the conclusion**, a single accent color, and direct labels;
- **compare with small multiples** on a common scale, and **annotate** what you know about the dips and the bumps;
- **adapt** the figure to the room (at least 18 points, few elements, thick lines);
- (optionally) **choose a palette** according to what the color has to say (categories, intensity, gap), never let color alone carry the information, **simulate color blindness**, and **compute contrast**;
- (optionally) **set it all down in a design page** that applies to every dashboard;
- (optionally) **recognize ten pitfalls** (truncated axis, areas and 3D, different scales, dual axis, cherry-picked period, percentages without counts, suggested correlation, nine-slice pie chart, Simpson in pictures, log scale that is not flagged) and ask of each one: *who is misled, by what, with what consequence?*

The following table sums up the chapter in six questions, to go through **before sending a chart**.

| Question | The answer we expect |
|---|---|
| **What question does the chart answer?** | One sentence, with the decision that follows. |
| **Which form?** | The one that answers this question with a position or a length (bars, line, scatter plot). |
| **What can be removed?** | Everything that says nothing: redundant legend, heavy grid, meaningless colors. |
| **What does the title say?** | The conclusion, with a number; the unit, the period, and the source at the foot. |
| **Who will not see it well?** | A color-blind person, an audience facing a projection screen, someone with a black-and-white printout: the chart stays readable. |
| **Who could be misled?** | Nobody: axis at zero, full period, visible counts, like-for-like comparison. |

The thread running through the chapter fits in one sentence: **a chart is an argument, and the reader must be able to read it, believe it, and challenge it**. What remains, in this volume, is to see **where to make** these charts: dashboard tools (chapter 2), programming in Python (chapter 3), then how to arrange them into a story (chapter 4) and how to present them (chapter 5).

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.9 (choosing a form, pie chart versus bars, redrawing in five moves, titles and annotations, small multiples, simulating color blindness, contrasts of a palette, truncated axis and cherry-picked period, funnel plot of small counts) and exercises 1.1 to 1.14.


---

# Chapter 2: Dashboards

> "A dashboard is not there to show everything: it is there to tell you what to do on Monday morning."


One Monday morning, the owner stops at your desk. "Every week you send me a file. I open it, I look for what interests me, I can't find it, I call you back. **I want to see every Monday where we stand, without asking you for a file.** And I want it to tell me on its own when something is wrong."

The request sounds technical ("make me a dashboard"), but it contains three very different demands. The first is **technical**: the data must update by themselves, organized so that the numbers are always computed the same way. The second is **visual**: the page must be readable in a few seconds, without instructions. The third is **human**: the owner must really use it, and on the day the dashboard flags a problem, must know what to decide. A successful dashboard is a **decision tool**; a failed one is a pretty picture that people open for two weeks, then never again.

The previous chapter gave you the principles: choose the right chart, take care of the layout, do not mislead. This chapter puts them to work in **dashboard tools**, the ones you are most likely to meet in a company, and above all it shows what they have in common, because menus change from one version to the next while ideas last.

> ⚠️ **What this chapter does not do, and why.** Power BI, Tableau, Looker, Metabase, Superset, and Qlik are products that **we did not run** to write this book. So we show **no screenshot of them**, and we do not claim to describe their menus: these change from one version to the next, and what we say about them is to be **checked in the documentation of your version**. The figures in this chapter are **mock-ups drawn** with matplotlib (generic rectangles, no product's identity), or charts computed on the shop's data. What can be **verified** is: the data model, the measures, the security filters, and the numbers on the final page are recomputed here with pandas and SQL, and every number in the text comes from a calculation that was run.

## The path through this chapter

The chapter follows the owner's request, from the data to the screen, then from a first tool to the choice of a tool.

- **2.1 Power BI: model, visuals, publishing.** Before drawing anything, you organize the data in a **star** (one fact table, several dimensions), you define **measures** that recalculate according to the filters, you choose **visuals**, then you **publish** and schedule the refresh. Power BI serves as the example of the "model first" approach.
- **2.2 Tableau: worksheets, dashboards, sharing.** Tableau illustrates the opposite, more **exploratory** approach: you compose *worksheets* by dragging fields onto **marks** (position, color, size), you add **table calculations** and **level of detail** expressions, then you assemble the worksheets into a dashboard. The two approaches meet in the end.
- **2.3 Designing a dashboard around user needs.** The most important section: **start from the decision**, choose few metrics, arrange them in three levels (overview, analysis, detail), test in five seconds, **validate the numbers**, and plan for **adoption**. We build the owner's complete page.
- **2.4 ➕ Advanced Power BI.** The language of measures (DAX), data preparation (Power Query), **row-level security**, and deployment, with pandas equivalents that let you **check** every result.
- **2.5 ➕ Looker, Metabase, Superset, Qlik.** Four other families of tools, what sets them apart, and a method for **choosing** without being led by the brand.

The chapter ends with a summary, and the **workbook** offers eight applications (star schema, measures, table calculations, a page for any week, contrast, security, choosing a tool…) and twelve exercises.

> 💡 **Intuition.** A dashboard tool is an **assembly line**: raw data go in on the left, a correct and readable number comes out on the right, and something can go wrong at every station. The quality of a dashboard is decided **upstream** (the model, the definitions) as much as downstream (the colors and the layout).

## The data for this chapter

We use the same shop as in the previous volumes: the orders of 2023 to 2025, the customers, the products, the deliveries, the website's sessions, the stock. All the data are **simulated**. We use one additional file, `cities.csv`, which assigns each fictional city to a **fictional region** (four regions, on an invented map): it serves to illustrate security by region, without any real geography.

> 📦 **The data.** `orders.csv`, `order_lines.csv` (83,905 rows, 2023 to 2025), `products.csv`, `customers.csv`, `cities.csv`, `deliveries.csv`, `web_sessions.csv`, `daily_stock.csv`, `daily_activity.csv`. The script `build/tools_ch02.py` contains the loading, the star schema, and the drawing of the mock-ups; the definitions of the metrics are those of Volume III, chapter 6 (KPIs). Weeks run from **Monday to Sunday**.

Two reminders from the previous volumes will be useful often. First, **the 120 products share only 60 names**: tables are always joined on the product's **identifier**, never on its name (Volume II, section 2.2.5). Second, the shop's revenue is in **dollars with sales tax included** (in the US, the tax would be added on top), while the margin is computed **before tax**, with a sales tax rate set at 20% **for illustration** (Volume III, chapter 6).

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.8 and exercises 2.1 to 2.12; each one points to the section of the book that sheds light on it.


## 2.1 Power BI: model, visuals, publishing

Before you open a dashboard tool, you need to understand **what it does between your data and the screen**. This section describes the whole chain, with Power BI as the example of a "**model first**" approach: you organize the data, you define the calculations once, then you draw. We reproduce each step in pandas, so that you can **check** what the tool displays.

> 🧭 **A word of caution.** Power BI is a commercial product that we have **not run**. The concepts (model, measures, visuals, publishing) are stable; menu names, the limits of the free version, sharing licenses, and the exact features **change**: check them in the documentation of your version. The figures are drawn mock-ups, not screenshots.

### 2.1.1 What a dashboard tool does

A dashboard tool takes tables as input and produces an interactive page as output. Between the two, the same flow is found everywhere, whatever the product.

1. **Connect to the sources**: files, databases, online services.
2. **Prepare** the data: filter, fix the types, merge, group (this is the job of Power Query in Power BI).
3. **Model**: link the tables together, say which one holds the events (the facts) and which ones describe them (the dimensions).
4. **Define measures**: the calculations (revenue, margin rate, average order value) written **once** and reused everywhere.
5. **Draw** the visuals: charts, cards, tables.
6. **Compose the report**: arrange the visuals on a page, set the filters and the interactions.
7. **Publish and share**: send the result to a server, choose who is allowed to see it.
8. **Refresh**: update the data automatically, at a set time.

![The flow of a dashboard tool, step by step: what the tool does (middle) and its equivalent by hand (bottom). Drawn mock-up, not a screenshot.](figures/ch02-bi-flow.png)


The figure pairs each step with its equivalent **by hand** in Python. This is not a teaching detour: **it is the analyst's method of control**. A dashboard displays a number; if you cannot recompute it another way, you have no answer on the day the owner asks, "Why isn't this number the same as the one in the accounts?"

> 💡 **Intuition.** A dashboard tool **invents no calculation**: it automates joins, filters, groupings, and sums. Everything it displays can be reproduced with a spreadsheet, SQL, or pandas. That is what makes the **cross-check** possible (see 2.3.5).

Two connection modes exist almost everywhere. In **import** mode, the tool copies the data into its memory: the visuals respond instantly, but the data are only as fresh as the last refresh. In **direct query** mode, it queries the database at every click: the data are fresh, but each visual depends on the speed of the database. For a weekly dashboard of the shop, import is plenty; direct query is justified for near-real-time monitoring, with a database designed for it.

### 2.1.2 The star schema

The shop's order lines (who bought what, when, through which channel) are **events**. The products, the customers, the days, and the channels are **descriptions**. Separating the two gives the **star schema**: in the center, a **fact table** (one row per event, with numbers: quantity, amount, margin); around it, **dimension tables** (one row per product, per customer, per day, per channel, with attributes: category, region, month, type of channel).

Each relationship is **one to many**: a product appears in many fact rows, but each fact row concerns a single product. The key of a dimension must therefore be **unique**, and every fact row must have a match. This is exactly the row-count check of Volume II (section 2.2.2), applied to the whole model.

```python
facts = star["fact_sales"]
check = O.check_star(star)
print(check.to_string(index=False))
print("fact rows:", len(facts), "| revenue 2023-2025:", round(facts["amount"].sum()))
```
<!--output-->
```text
   dimension  rows  unique_key  orphan_facts
    dim_date  1096        True             0
 dim_product   120        True             0
dim_customer  6000        True             0
 dim_channel     3        True             0
fact rows: 83905 | revenue 2023-2025: 3653157
```

The four dimensions have unique keys (1,096 days, 120 products, 6,000 customers, 3 channels) and **no fact row is an orphan**: each of the 83,905 rows finds its day, its product, its customer, and its channel. The model is sound, and the total revenue for the period, \$3,653,157, is the one you get by summing the rows without any join.

![The shop's star schema, computed by pandas: one fact table in the center, four dimensions around it. Each relationship links a unique key (1) to many fact rows (n). Mock-up drawn with the real row counts.](figures/ch02-star-schema.png)


The **date** dimension deserves a remark: you build it **explicitly**, with one row per day over the whole period (even the days without sales), and useful columns (year, quarter, month, start of the week, day of the week, promotion day). Time comparisons ("same period last year", "year to date", see 2.4.1) **need** a complete and continuous calendar: dates deduced from the sales alone would have gaps.

#### The key that multiplies rows

Linking tables on a key that is not unique is the most common mistake, and the quietest: the tool reports nothing, the numbers are simply wrong. A tiny example is enough. In this toy shop, two different products, P1 and P3, have the same name, "Vase":

| line_id | product_name | amount |
|---|---|---|
| 1 | Vase | 20 |
| 2 | Candle | 30 |
| 3 | Vase | 20 |
| 4 | Candle | 30 |
| 5 | Vase | 10 |
| 6 | Throw | 50 |

The six rows add up to \$160. If you link them to the product dimension **by name**, each "Vase" row finds **two** matches (P1 and P3): it is counted twice. You get nine rows and \$210 instead of \$160, the extra \$50 being the three vases counted twice. In the shop, **every product name is shared by two products**: this is the trap of Volume II. Let us try it.


```python
dim_prod = star["dim_product"][["product_id", "product_name"]]
by_name = (facts.merge(dim_prod, on="product_id").drop(columns="product_id")
           .merge(dim_prod.drop(columns="product_id"), on="product_name"))
print(len(facts), "->", len(by_name), "rows | revenue:",
      round(facts["amount"].sum()), "->", round(by_name["amount"].sum()))
```
<!--output-->
```text
83905 -> 167810 rows | revenue: 3653157 -> 7306315
```

Revenue is **doubled** (\$7.31 million instead of \$3.65 million) without any error appearing. In a dashboard tool, the model's **relationships** play the role of this join: if you declare one on a column that is not unique, the tool sometimes refuses (it asks for a "many-to-many" relationship), sometimes accepts and computes wrong results. The rule: **link on unique identifiers, never on labels**, and check the row counts after each relationship.

> ⚠️ **Pitfall.** A "many-to-many" relationship is almost always the **symptom** of a badly built dimension, not a feature to use. Before accepting it, look for the column that makes the key unique (here, `product_id`).

### 2.1.3 Measures and calculated columns

A dashboard tool offers two ways to calculate.

A **calculated column** adds a column to a table: for **each row**, a value is computed (the margin of the line, for example). It is computed **at refresh time** and **stored**: it takes up memory, and its value depends on no filter.

A **measure** is not stored. It is a **recipe**: "sum of the amounts", "sum of the margins divided by sum of the revenue before tax". It is computed **at display time**, **for the current filter context**: if you filter on the Garden category, the measure is recalculated for the rows of that category only. That is why **the same measure** gives different values in each cell of a pivot table.


The "revenue" measure is worth \$1,324,764 over the whole of 2025, \$353,955 in the context "Garden category", and \$166,201 in the context "Garden category **and** Website channel": one recipe, three contexts.

This distinction has practical consequences, which three rules illustrate.

**Rule 1: a ratio is a measure, never a column that you average.** The margin rate of a set of rows is the **sum of the margins divided by the sum of the revenue**, not the mean of the rates. If you compute one rate per category and then average them, you give the small Stationery category as much weight as Garden:

```python
by_cat = v25.groupby("category").agg(revenue=("amount", "sum"), margin=("margin_before_tax", "sum"))
by_cat["rate"] = by_cat["margin"] / (by_cat["revenue"] / 1.2)
overall = v25["margin_before_tax"].sum() / (v25["amount"].sum() / 1.2)
print(f"overall rate {overall:.1%} | mean of the category rates {by_cat['rate'].mean():.1%}")
```
<!--output-->
```text
overall rate 38.0% | mean of the category rates 37.5%
```

The gap is modest here (38.0% against 37.5%), because the categories' margin rates are close; it would be considerable if sizes and rates differed more. The principle is not up for debate: **the right rate is the one given by the "sum over sum" recipe**, defined once in a measure.

**Rule 2: some measures do not add up.** The number of **orders** is a count of **distinct** values: an order that contains a vase and a notebook counts as one order, but it appears in two categories (Décor and Stationery).

```python
n_total = v25["order_id"].nunique()
n_cat = v25.groupby("category")["order_id"].nunique()
print("orders in 2025:", n_total, "| sum of the categories:", n_cat.sum())
print(n_cat.to_string())
```
<!--output-->
```text
orders in 2025: 12946 | sum of the categories: 25163
category
Bath          3224
Cookware      4381
Décor         4912
Garden        4315
Home          4487
Stationery    3844
```

The six rows of a pivot table by category add up to **25,163 orders**, while the shop received only **12,946**: the total of a dashboard must **never** be the sum of the rows of a nonadditive measure. Serious tools compute the total **by running the measure again on the whole set** (that is what happens in a well-written measure); but a calculated column or an already aggregated table freezes the error.

**Rule 3: a measure is defined in the model, not in each visual.** If two visuals each recompute "average order value" in their own way, one day there will be two different numbers on the same page. The definitions of Volume III (chapter 6, section 6.1.2) therefore become **named measures**, written once, documented, and used by everyone.

> 📐 **For those who want the formula.** For a fact table $T$ and a filter context $C$ (the set of rows kept), a measure is a function $m(T_C)$ of the filtered set. The sum and the row count are additive ($m(A\cup B)=m(A)+m(B)$ if $A$ and $B$ are disjoint); the count of distinct values, the ratio, and the median are not. A **calculated column** gives **one value per row, frozen at refresh time**: it does not see $C$, so it can neither recompute a ratio for the reader's filters nor count distinct values within them.

### 2.1.4 Visuals

The choice of a visual follows the principles of chapter 1 (section 1.1): the **question** decides the chart. Dashboard tools offer a few families, and it helps to know them by **what they let you read**.

![The families of visuals in a dashboard tool, redrawn with the shop's data: each visual answers a different question. Drawn mock-up, not a screenshot.](figures/ch02-visuals.png)


- **The card** (one number): read at a glance, with a point of comparison (last year, the target).
- **Bars**: compare categories; sorting in descending order is the most useful setting.
- **The line chart**: follow a trend; overlay the reference period on it.
- **The table**: look up an exact value, or a **matrix** (pivot table) to cross two dimensions, with conditional formatting.
- **The scatter plot**: see a relationship between two measures; to be used sparingly in an executive dashboard.
- **100% bars**: compare shares, with few categories.
- **Slicers** (filters): let the reader choose a period, a channel, a category.

Two features change the nature of a visual. **Cross-filtering**: clicking on a bar filters (or highlights) all the other visuals on the page. It is powerful, and it is also a source of misreading: a reader who has clicked without remembering it reads filtered numbers as if they were overall numbers. So **show clearly** which filters are active, provide a reset button, and decide **visual by visual** whether it reacts or not (cards with an overall number, for example, should not). **Tooltips** add detail on hover without cluttering the page; they do not exist on paper and are hard to find on a phone, where nothing hovers (you have to press and hold): **never hide essential information in them**.

> ⚠️ **Pitfall.** A visual that is there only because it is offered by default: a pie chart with ten categories, a dual axis, a 3D effect. The tools propose them, the page accepts them, but the principles of chapter 1 (sections 1.1, 1.2, and 1.4) apply **here as everywhere else**.

### 2.1.5 Publish, share, refresh

A report on the analyst's computer is not a dashboard: it is a draft. **Publishing** sends the report (and its data model) to an online **workspace**, where other people can view it in a browser. Four decisions always come with publishing.

**Who sees what?** You grant access to **groups** ("management", "regional managers"), not to individuals, and you choose between sharing the **report** (read only) and the **dataset** (which Power BI calls a "semantic model"; it lets others build their own reports on the same model). Viewing by other people may require paid **licenses**: in Power BI, each reader generally needs one too, unless the company pays for a large enough dedicated capacity. Find out **before** you promise to share with the whole team.

> ⚠️ **Security pitfall.** Some tools offer a **publish to web** option, which makes the report readable **by anyone on the internet, without signing in**. It is suitable only for data that are **already public**. Never use it for the shop's numbers, and check in the documentation what each sharing option does **before** you click.

**When are the data up to date?** You schedule a **refresh** (every night, for example). If the data come from a file or a database **on a local computer or network**, you generally need a **gateway** (a small program that connects the online server to your data). A refresh can also **stop** without the readers noticing: Power BI, for example, turns off the schedule after four failures in a row, and pauses it after two months without any visit. So turn on failure notifications, and **display the date of the data on the page** ("data refreshed on December 31, 2025"), as the owner's page does in 2.3.

**How big?** The response time of a dashboard depends on the volume of data loaded. A classic technique is **aggregation**: you keep the fine-grained table for detail and an **aggregated table** for the overviews. Let us simulate it:

```python
week = sales["order_date"].dt.to_period("W-SUN").dt.start_time
aggregated = (sales.assign(week=week).groupby(["week", "channel", "category"], as_index=False)
              .agg(revenue=("amount", "sum"), orders=("order_id", "nunique")))
print(len(sales), "->", len(aggregated), "rows | same revenue:",
      np.isclose(sales["amount"].sum(), aggregated["revenue"].sum()))
print("distinct orders:", sales["order_id"].nunique(),
      "| sum of the aggregated table:", aggregated["orders"].sum())
```
<!--output-->
```text
83905 -> 2830 rows | same revenue: True
distinct orders: 36395 | sum of the aggregated table: 70758
```

The aggregated table is **thirty times smaller** (2,830 rows instead of 83,905), and the revenue is identical. But the **sum of the orders** is 70,758 instead of 36,395: the trap of rule 2 is back. **Aggregate only additive measures**, and keep computing the nonadditive ones on the fine-grained table. A good tool knows how to pick the aggregated table when the question allows it and the fine-grained table otherwise; you must check that it does not make a mistake.

**Who is responsible?** A published dashboard has an **owner** (the name of the person to contact), a **version**, and **documentation** (the KPI dictionary, 2.3.5). Without them, nobody fixes it, and it goes on displaying a wrong number for months.

> ✅ **Key takeaways.**
> - A dashboard tool chains **connection, preparation, model, measures, visuals, report, publishing, refresh**; each step can be reproduced by hand and **checked**.
> - The **star schema** (one fact table, dimensions with a unique key) is the foundation; check the row counts and the orphan rows; link on **identifiers**, never on labels.
> - A **measure** is a recipe recalculated in each filter context; a **ratio** is a sum over a sum; a measure such as the number of orders **does not add up**.
> - Define the measures **once**, in the model; **schedule** the refresh, **display the date of the data**, share by **groups**, and never publish internal data to the web.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 and 2.2, exercises 2.1 to 2.3.


## 2.2 Tableau: worksheets, dashboards, sharing

Tableau is a visualization tool born of **exploration**: you drag fields onto a worksheet, the chart draws itself, you change it, you try another. The approach mirrors that of section 2.1: instead of **building the model and then drawing**, you **draw in order to understand**, and the model follows. This section presents Tableau's ideas (**marks** and their channels, **table calculations**, **level of detail** expressions, dashboards and sharing), with the same reflex as before: reproduce each result in pandas to check it.

> 🧭 **The same caution.** Tableau is a commercial product **not run** here: we describe its **concepts**, not its menus, which change from one version to the next and are to be checked in the documentation of yours. The figures are mock-ups computed or drawn with matplotlib, never screenshots.

### 2.2.1 Worksheets, marks, and visual channels

A **worksheet** is one chart. You build it by dropping **fields** onto **shelves**. There are two families of fields:

- **dimensions**, which **split** (category, channel, month, region);
- **measures**, which **count** (revenue, quantity, margin).

The fields dropped on the *Columns* and *Rows* shelves set the **structure** of the worksheet; those dropped on the **Marks** card set the **appearance** of each mark (a point, a bar, a line, a square). The channels of the Marks card are the ones you know: **color**, **size**, a **label**, **detail** (which multiplies the marks without coloring them), and the **tooltip**; **position** comes from the two shelves. This is exactly the grammar of graphics of chapter 1 (section 1.1): you **encode** a variable of the table with a visual channel, and you choose the channel according to how precisely the eye reads it (position is read most precisely, size and color much less so).

| Field dropped… | …on | Effect in the worksheet |
|---|---|---|
| `category` (dimension) | Rows | one row of marks per category |
| `channel` (dimension) | Columns | one column of marks per channel |
| `amount` (measure, sum) | Color | the intensity of each cell depends on revenue |
| `amount` (measure, sum) | Size | the area of each circle depends on revenue |
| `order_id` (dimension) | Detail | one mark per order, without additional color |

The "worksheet" described by the first three rows of this table is, in pandas, a **pivot table**: one dimension in rows, one in columns, an aggregated measure in the cells.

```python
sheet = v25.pivot_table(index="category", columns="channel", values="amount", aggfunc="sum")
print((sheet / 1000).round(0).to_string())
```
<!--output-->
```text
channel      Shop  Social  Website
category                          
Bath         49.0    14.0     55.0
Cookware     99.0    25.0    110.0
Décor       112.0    28.0    119.0
Garden      149.0    39.0    166.0
Home        129.0    35.0    141.0
Stationery   24.0     6.0     27.0
```

The same worksheet, projected onto three different visual channels, gives three readings.

![The same worksheet (2025 revenue by category and by channel) encoded in three ways: position, color, and size. Mock-up drawn with matplotlib, not a screenshot of Tableau.](figures/ch02-marks.png)


Position (bars) lets you **compare precisely**; color (the heatmap) shows the **overall pattern** but cannot be read to the nearest number, which is why the values are written in the cells; size (proportional circles) is the most approximate. The analyst's task is to choose **the channel that fits the question**, not the one the tool offers by default. Here, the owner's question ("what sells the most?") is a comparison question: use position, sort, and keep color for one thing only (for example, to highlight the category that has a problem).

> 💡 **Intuition.** In a tool like Tableau, **building a worksheet comes down to answering three questions**: what am I splitting by (dimensions), what am I counting (measures), and through which visual channel am I showing each variable. Drag-and-drop does not spare you from asking them.

The fields of a worksheet can also be **discrete** or **continuous**: a discrete field gives separate categories (one header per value); a continuous one (a date, a number) gives a continuous axis. A date can be used **both ways**: discrete ("each month, all years combined") or continuous (a timeline). The wrong choice gives either a line with no meaning or an axis with no landmarks; always check which granularity you expect.

### 2.2.2 Table calculations and level of detail

Basic fields are not enough: we want shares, running totals, moving averages, ranks. Tableau offers two mechanisms, often confused because their results look alike, although **their logic is different**.

#### Table calculations: on the displayed result

A **table calculation** applies **to what is already displayed**, to the aggregated table that the worksheet has just computed: "percent of total", "running total", "moving average", "rank", "difference from the previous row". It therefore depends on the **structure** of the worksheet: change the dimensions, and it is computed differently. Here are three of them on the shop's categories.

```python
t = v25.groupby("category")["amount"].sum().sort_values(ascending=False).to_frame("revenue")
t["pct_total"] = t["revenue"] / t["revenue"].sum() * 100
t["running_pct"] = t["pct_total"].cumsum()
t["rank"] = t["revenue"].rank(ascending=False).astype(int)
print(t.round(1).to_string())
```
<!--output-->
```text
             revenue  pct_total  running_pct  rank
category                                          
Garden      353954.6       26.7         26.7     1
Home        304614.0       23.0         49.7     2
Décor       258742.3       19.5         69.2     3
Cookware    233312.6       17.6         86.9     4
Bath        117510.8        8.9         95.7     5
Stationery   56629.3        4.3        100.0     6
```

You see at once that **Garden makes up 26.7%** of 2025 revenue, that **the top three categories account for 69.2%**, and that Stationery, with 4.3%, comes last. Each column is a different table calculation; note that the **running total** makes sense only if the order is that of the sort (otherwise it adds up in an arbitrary order), and that the **rank** depends on the sort direction chosen. These are the dependencies to check whenever you add a table calculation: *along which dimension is it computed, and in which order?*

The **moving average** is the most useful table calculation for a noisy weekly line: the mean of the last four weeks.

```python
ma4 = weekly["revenue"].rolling(4).mean()
print(f"last week: ${weekly['revenue'].iloc[-1]:,.0f} | 4-week moving average: ${ma4.iloc[-1]:,.0f}")
```
<!--output-->
```text
last week: $44,168 | 4-week moving average: $43,018
```

The week of December 22 brought in \$44,168, but the average of the last four weeks is \$43,018: the moving average **smooths** the noise, at the price of a **lag** (it takes a few weeks to react to a change). Showing **both** lines is often the right answer.

#### Level of detail: at a granularity you choose

A **level of detail** expression (LOD) computes a value **at a granularity that you choose**, **independently of the structure of the worksheet**. There are three variants: **FIXED** (you set the granularity: "the total per customer"), **INCLUDE** (you add a dimension to those of the worksheet for the calculation), and **EXCLUDE** (you remove one). The typical use case is the **two-step calculation**: aggregate at a fine level, then aggregate again at a coarser level.

An example. "What is the average revenue per customer?" is a two-step question: first compute the **total of each customer**, then **average those totals**. Averaging the order lines directly would answer another question (the average amount of a line).

```python
rev_customer = v25.groupby("customer_id")["amount"].sum()
print(f"{len(rev_customer)} active customers in 2025 | mean ${rev_customer.mean():.2f}"
      f" | median ${rev_customer.median():.2f}")
print(f"average amount of a line: ${v25['amount'].mean():.2f}")
```
<!--output-->
```text
3875 active customers in 2025 | mean $341.87 | median $233.21
average amount of a line: $44.41
```

The **3,875 active customers** spent **\$342** on average in 2025, and the median is **\$233** (a few big customers pull the mean up, as in Volume III, section 1.1); an order line, for its part, is worth \$44 on average. The **average order value** of \$102 is yet another thing: the total of an **order**. **Three legitimate "averages", three granularities**, and the shop needs all three. This is exactly what level of detail expressions let you name properly in the tool.

> 💡 **Intuition.** A table calculation answers "**what does the table in front of me say?**" (share, running total, rank); a level of detail expression answers "**what do the data say at level X, whatever I display?**" When a number changes because you removed a column from the worksheet, it is a table calculation; when it does not move, it is a level of detail expression.

One last point of method: filters do not all act **at the same moment**. Tableau applies its operations in a **fixed order** (the documentation calls it the *order of operations*): for example, a worksheet's dimension filters apply **after** a FIXED level of detail expression, which can be surprising (a filter on the category does not change the "total per customer" computed with FIXED, unless it is set as a context filter). The pandas equivalent is to ask whether you **filter before or after** the `groupby`:

```python
everything = v25.groupby("customer_id")["amount"].sum()
garden = v25[v25["category"] == "Garden"].groupby("customer_id")["amount"].sum()
print(len(garden), "Garden customers")
print(f"spend in Garden: ${garden.mean():.2f} | total spend: ${everything[garden.index].mean():.2f}")
```
<!--output-->
```text
2402 Garden customers
spend in Garden: $147.36 | total spend: $457.93
```

Depending on whether you filter the category **before** or **after** the first grouping, you are not answering the same question: "how much does a Garden customer spend **in total**?" or "how much does that customer spend **in** the Garden category?" The 2,402 customers who bought something in Garden spent **\$457.93** on average across the whole shop in 2025, but **\$147.36** in the Garden category alone: a factor of three. The first number is that of a FIXED expression (the customer's total, whatever the worksheet filters); the second, that of a calculation on the filtered worksheet. **Both are right, but only one of them is the one you were expecting**; check in the tool which one is displayed.

> ⚠️ **Pitfall.** A table calculation or a level of detail expression that **gives a plausible result** does not necessarily give the result you wanted. After each calculation, ask yourself three questions: at which granularity? with which filters? in which order? And reproduce the number in one cell with pandas.

### 2.2.3 From worksheets to the dashboard

Worksheets are bricks; the **dashboard** assembles them on a page. Tableau organizes it with **containers** (horizontal or vertical) that share out the space, and offers the choice between a **fixed size** (the page has the dimensions you set and is identical on every screen, with scroll bars if the screen is too small) and an **automatic** size (it stretches, but the layout may suffer). For a dashboard read **on a desktop screen**, a fixed size and a careful reading order (section 2.3.4) give the most predictable results; for display **on a phone**, prepare a **dedicated layout**, narrower and simpler, rather than shrinking the desktop version.

What sets a dashboard apart from a collection of charts is its **actions**: clicking on a bar to **filter** the other worksheets, **highlighting** related points, opening a detail page or an external document, changing a **parameter** (the alert threshold, for example). Each action is a small contract with the reader: "if you click here, this happens". You must **say so** (one sentence of instruction, a visible cursor, a "clear filters" button); for most readers, a hidden interaction does not exist.

The **connection** to the data is the same choice as in section 2.1.1: a **live** connection queries the source at every action; an **extract** is a compressed copy, faster, refreshed at set times. For a weekly dashboard, the extract is the reasonable choice.

**Sharing** takes three main forms. A **server** or an **online service** from the vendor, with accounts, groups, and permissions: this is the normal route in a company. **Public publishing** (there is a free offer that publishes to a site open to everyone): what you publish there is meant to be **public**, data included, and the shop's data never go there. Finally, the exported **file** (image, PDF, workbook): handy for a meeting, but frozen, never refreshed, and easy to pass on beyond any control. Check in the documentation of your version exactly what each form allows, and under which license terms.

**Stories** chain several worksheets or dashboards into a commented sequence: they are a presentation tool, studied in chapter 4 (section 4.3).

### 2.2.4 Two philosophies, one path

The approaches of Power BI and Tableau differ in their **starting point**, and converge very quickly. An analyst who knows one learns the other in a few weeks, **provided the underlying concepts are understood**.

| Concept | "Model first" approach (Power BI, 2.1) | "Exploration first" approach (Tableau, 2.2) |
|---|---|---|
| Starting point | the data model, linked in a star | a worksheet, then the links between sources |
| Reusable calculation | a **measure** written in the model | a **calculated field**, a table calculation, or a level of detail expression |
| Granularity | the filter context of each visual | the worksheet's dimensions, level of detail expressions |
| Strength | consistent definitions across reports | speed of exploration, visual flexibility |
| Risk | a model that is heavy to change | calculations scattered across workbooks |

This comparison is deliberately **schematic**: the two products have evolved so much that each has borrowed from the other. Remember the essential point: **in both cases, the hard work is the same**: a correct data model, clear definitions, verified numbers. The rest (colors, layout, interaction) is a matter of design, which we turn to in 2.3.

> ✅ **Key takeaways.**
> - A **worksheet** encodes fields through **channels** (position, color, size, detail); choose the channel according to the **question** and to how precisely it is read.
> - A **table calculation** works on the **displayed table** (share, running total, moving average, rank) and depends on the structure of the worksheet; a **level of detail** expression works at a **chosen granularity**, independently of it.
> - A plausible number is not necessarily **the number you wanted**: ask at which granularity, with which filters, in which order, and **recompute one cell of the worksheet in pandas**.
> - A dashboard assembles worksheets with **actions** that must be **announced**; share by groups, and remember that **public** publishing is never suitable for internal data.

> 📒 **Practice.** Workbook, chapter 2: application 2.3, exercises 2.4 and 2.5.


## 2.3 Designing a dashboard around user needs

The previous sections showed **how** a tool makes a dashboard. This one answers the question that decides its success: **for whom, and for what**? A dashboard designed from the available data ("let's show everything we have") is almost always abandoned; a dashboard designed from the **decisions** of the person who reads it becomes a Monday morning ritual. We follow the method from end to end and build the owner's page, with every number recomputed here.

### 2.3.1 Start from the decision, not from the data

The first mistake is to start from the data: "we have sales, stock, deliveries, let's make a chart of each". The reverse method is a chain of questions that you ask **the owner before opening the tool**:

1. Which **decisions** do you make regularly? (reorder, chase a carrier, start or stop a promotion…)
2. Which **question** does each of these decisions raise? ("Are we going to run out of products?")
3. Which **metric** answers it, with which definition, and compared with which reference?
4. From what value do you **act**?
5. How **often** do you look, and on which screen?

For the shop, a half-hour interview with the owner gives the following table.

| Decision | Question | Metric | Act if… |
|---|---|---|---|
| Chase the carrier | Do customers receive their orders on time? | On-time deliveries (%) | below the **lower limit** of the usual range |
| Reorder stock | Are we going to run out of products? | Stockouts on the 20 tracked products (%) | above the **upper limit** of the usual range |
| Adjust the sales effort | Are sales keeping up? | Revenue, orders | below last year for several weeks |
| Correct the range or the prices | Are we still making money? | Gross margin rate, average order value | clearly declining |
| Work on the website | Does the website convert? | Conversion rate | outside the usual range |

Notice what the table does not contain: no metric "because we can compute it". Each row is **tied to a decision**, which is the rule of Volume III (section 6.1.1); each metric has a written definition (6.1.2) and, for the two alerts, a threshold based on the observed variability (6.3.5). What we add here is a **screen**: alerts are useful only if the owner sees them at the moment of deciding.

![The process of designing a dashboard: interview, sketch, prototype, test in five seconds, publish, measure usage; go back as long as the user does not understand. Drawn mock-up.](figures/ch02-process.png)


The process is **iterative**: you interview, you **sketch** the page on paper (five minutes, no tool), you build a **prototype** with real data, you have it **tested** (show the page for five seconds to someone who does not know it, then ask what they remember), you publish, then you **measure usage** and correct. The five-second test is deliberately harsh: if the person does not say "deliveries are not going well", the page has not done its job, however good it looks.

> 💡 **Intuition.** To find out what a dashboard should contain, ask its reader **what they will do on Monday morning** depending on what they see. A number that changes no decision is decoration.

### 2.3.2 Three levels: overview, analysis, detail

A user does not always have the same need: sometimes to **know whether all is well**, sometimes to **understand why** something is not, sometimes to **find a particular row**. A dashboard that tries to do everything on one page is unreadable; the classic structure spreads these three needs over **three levels**, connected by navigation links.

![The three levels of a dashboard: an overview (a few numbers and alerts), analysis pages (compare, break down, filter), a detail level (table of rows). Each level answers a finer question than the one before. Drawn mock-up.](figures/ch02-levels.png)


- **Level 1, the overview**: five to eight numbers, a few charts, an alert area. It is read in **five seconds** and requires no click. This is the owner's page.
- **Level 2, analysis**: pages by theme (sales, deliveries, stock), with filters (period, channel, category) and comparisons. It answers "**where** and **why**?" The metric trees of Volume III (section 6.2) are its blueprint: if revenue falls, you go down to traffic, conversion, or order value.
- **Level 3, detail**: the **table of rows** (the late orders, the products out of stock), which can be exported. It answers "**which ones**?" and serves to act (call the carrier about these twelve parcels).

The rule of navigation is to **drill down by clicking** (from the card to the analysis, from the analysis to the detail) and to be able to **go back up** in one click. Each page has a title that says **what it shows** and the date of the data; the active filters are written out in full, so that no reader takes a filtered number for an overall one (see 2.1.4).

### 2.3.3 The owner's page

Let us now build the level 1 page. It presents six numbers, a trend chart, a breakdown by channel, a control chart, and an alert area. First the numbers: the week of December 22 to 28, 2025, compared with the **same week a year earlier** (364 days before, so as to compare a Monday with a Monday).

```python
k, _ = O.week_kpis(d, "2025-12-22")
tw, ly = k["this_week"], k["last_year"]
print(f"revenue ${tw['revenue']:,.0f} ({tw['revenue'] / ly['revenue'] - 1:+.1%})"
      f" | orders {tw['orders']:.0f} ({tw['orders'] / ly['orders'] - 1:+.1%})")
print(f"average order ${tw['order_value']:.2f} ({tw['order_value'] / ly['order_value'] - 1:+.1%})"
      f" | margin {tw['margin_rate']:.1%} ({(tw['margin_rate'] - ly['margin_rate']) * 100:+.1f} points)")
```
<!--output-->
```text
revenue $44,168 (+34.9%) | orders 441 (+19.2%)
average order $100.15 (+13.2%) | margin 39.4% (+2.2 points)
```

On these four numbers, the week is **excellent**: \$44,168 in revenue (+34.9% on last year), 441 orders (+19.2%), an average order value of \$100.15 (+13.2%), and a gross margin rate of 39.4% (+2.2 points). It is the **second-best week of 2025**. But the owner asked to be told **when something is wrong**, and two metrics are not doing well at all. The alerts use the rule of 6.3.5: compare the week with the **mean of the previous 26 weeks**, with a **limit at three standard deviations**.

```python
t0 = pd.Timestamp("2025-12-22")
mean, low, _ = O.limits(weekly["on_time"], t0)
mean_s, _, high_s = O.limits(weekly["stockout"], t0)
print(f"on-time deliveries: {tw['on_time']:.1%} | usual {mean:.1%} | lower limit {low:.1%}")
print(f"stockouts: {tw['stockout']:.1%} | usual {mean_s:.1%} | upper limit {high_s:.1%}")
```
<!--output-->
```text
on-time deliveries: 44.5% | usual 76.3% | lower limit 48.5%
stockouts: 35.0% | usual 8.4% | upper limit 28.3%
```

**On-time deliveries** are at **44.5%** while the usual level is **76.3%** (the lower limit is 48.5%): the week is **below the limit**. **Stockouts** affect **35.0%** of the tracked products, against 8.4% usually (upper limit: 28.3%): they are **above the limit**. The two alerts point the same way, which is consistent with the story of Volume III: in December, demand rises, stock runs down, and deliveries slow down with every carrier.

One detail deserves attention. The on-time rate for **the same week, a year ago**, was 40.2%: the metric is therefore **up 4.3 points** on last year, even though it is **32 points below its usual level**. If the page showed only the comparison with last year, it would display a small +4.3 in green: **last year is not always the right reference**. For deliveries, it is the **usual** level; for seasonal sales, it is the same period last year. So the page displays, for each card, **the reference that suits its decision**, and says which one it is.


![One week's page for the owner: six numbers with their reference, the revenue trend against last year, the breakdown by channel, the control chart of deliveries, and the alert area. Simulated data; mock-up computed with matplotlib, not a screenshot of a dashboard tool.](figures/ch02-dashboard.png)

The page follows the four rules of chapter 1: **one message per chart** (the title says what you are looking at), **a single alert color** (red is used only for the two alerts), **the same color for the same thing** (gray is always the reference, last year or the usual level, and blue is always "this year"), and **visible references** ("usual: 76%", "vs last year"). The numbers on the cards come from this chapter's functions, and those of the trend chart are the same as in section 2.1: the **same model** feeds them all.

### 2.3.4 Layout and reading: the five-second test

A reader does not **read** a page: they **scan** it. On a page in English, or in any language read from left to right, the eye starts at the top left corner, runs along the first line, comes back down diagonally to the left, then scans the next line: this is the **Z-shaped path**. So place there, in order, what matters most: the title and the context, the **key numbers**, the **trend**, then the **detail** or the alerts.

![The "Z" reading path: title and context at the top left, key numbers on the first line, trend and breakdown in the middle, alerts and notes at the bottom. Drawn mock-up.](figures/ch02-layout.png)


**Density** matters as much as order. The following mock-ups deal with the **same subject**: on the left, fourteen items and nine colors; on the right, six numbers, three charts, and a single alert color.

![The same subject, cluttered then ordered: on the left, a dashboard that shows everything; on the right, the essentials, arranged by importance. Mock-ups drawn to compare how they read.](figures/ch02-cluttered-ordered.png)


A practical rule: **between five and eight numbers** on the main page, and no more than three charts. Beyond that, you have a document, not a dashboard. If the owner needs more, the answer is a second page (level 2), not a more crowded one.

#### The checklist, applied to our own page

A checklist is a tool for rereading, not a recitation. Let us go through our page with five questions.

1. **The five-second test.** What do you read in five seconds? The large numbers, then the red area "To look at this week". That is the goal.
2. **Does every number have its reference?** Yes, except the website's conversion: there is no comparison with last year, because the sessions exist only for 2025 (Volume III, section 6.1.4). The page **says so** ("no history before 2025") instead of leaving a blank.
3. **Does color carry the message alone?** No: the direction of each change is written out ("+34.9%", "usual: 76%"), and red is never the only information. A color-blind reader understands the same thing.
4. **Are the texts readable?** This is the point people forget most. The contrast of a text can be measured: the ratio between the luminance of the text and that of the background must reach **4.5:1** for small text (3:1 for large text or graphical elements), according to the usual accessibility guidelines. Let us compute it for the colors of the book's palette on a white background.

```python
def contrast(a, b="#ffffff"):
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted([lum(a), lum(b)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)
palette = {"blue": "#2a78d6", "green": "#1baf7a", "red": "#e34948",
           "mid gray": "#898781", "text gray": "#52514e"}
for name, c in palette.items():
    print(f"{name:<11} {contrast(c):.2f}:1")
```
<!--output-->
```text
blue        4.42:1
green       2.82:1
red         3.95:1
mid gray    3.59:1
text gray   7.94:1
```

The **blue** (4.42:1) is used for lines and bars: that is enough for graphical elements (3:1). The **text gray** (7.94:1) suits every text. But the **green** (2.82:1), the **red** (3.95:1), and the **mid gray** (3.59:1) are **below the 4.5:1 threshold** for small text. So our page does not write with them: the changes and the alerts are in a **darkened** green and red (application 2.5 of the workbook computes them), the axes are in text gray, and the original red and gray are used only for fills and lines. A check like this takes a minute and keeps the page from being unreadable on a meeting room screen.

5. **Will the dashboard survive next week?** In other words: does the page **recalculate by itself**, with the date as a parameter, and does it stay readable when the numbers change (a seven-digit value, a target of zero, a week without data)? This is the question of automation, which chapter 4 deals with (section 4.4).

> ⚠️ **Reading traps to look for.** Green or red cards **without** text; an axis that does not start at zero for bars; colors that change meaning from one chart to the next; a comparison period that is not stated; an active filter that nobody can see. Each of these defects is in the list of chapter 1 (section 1.4): look for them **on your own page**.

### 2.3.5 Validate, document, get it adopted

A page that is pretty and wrong is more dangerous than a page that is ugly and right. Three actions protect the owner.

**Acceptance testing: the same number by two routes.** Before going live, recompute the key numbers **independently of the tool** and compare. For the shop, two checks are enough: the total of a year computed in SQL and in pandas, and the week on the page recomputed directly from the fact table.

```python
import sqlite3
con = sqlite3.connect(":memory:")
facts.to_sql("fact_sales", con, index=False)
sql = "SELECT ROUND(SUM(amount), 2) FROM fact_sales WHERE date >= '2025-01-01'"
print("2025 revenue: SQL", con.execute(sql).fetchone()[0], "| pandas", round(v25["amount"].sum(), 2))
wk = facts[(facts["date"] >= "2025-12-22") & (facts["date"] <= "2025-12-28")]
print("week of 12/22: fact table", round(wk["amount"].sum(), 2),
      "| page", round(weekly.loc["2025-12-22", "revenue"], 2))
```
<!--output-->
```text
2025 revenue: SQL 1324763.72 | pandas 1324763.72
week of 12/22: fact table 44167.99 | page 44167.99
```

The two calculations of 2025 revenue give **\$1,324,763.72** (SQL and pandas), and the week of December 22 gives **\$44,167.99** both ways: the page does display what the table contains. Add a **reconciliation with an independent source** when there is one (the accounts, the cash register records), and **explain** the gap to the cent, as in Volume II (section 3.3).

> 🧭 **In practice.** Keep a small **acceptance workbook**: one page per metric, with the value displayed by the dashboard, the value recomputed separately, the gap, the date, and the person who checked. Use it at **every** change to the model or to a measure.

**The KPI dictionary.** Each number on the page has an entry: name, one-sentence definition, formula, source, refresh frequency, owner (designated by their **role**). Here is the one for the owner's page.

| Metric | Definition | Source | Refresh |
|----------------|----------------------------------|--------------|------------|
| Revenue | sum of the amounts, tax included, of the week's order lines (Monday to Sunday) | fact table | every night |
| Orders | number of **distinct** orders in the week | fact table | every night |
| Average order value | revenue ÷ orders | measure | every night |
| Gross margin rate | margin before tax ÷ revenue before tax (sales tax of 20% for illustration) | measure | every night |
| On-time deliveries | share of the parcels **delivered** in the week that were not late | deliveries | every night |
| Stockouts | share of product-days out of stock, on 20 tracked products | daily stock | every night |
| Website conversion | share of the website's sessions that lead to an order | web sessions | every night |

The important definitions are discussed **beforehand**: "on-time deliveries" is computed on the parcels **delivered** this week (you know that a parcel is late only once it is delivered); another definition (parcels **ordered** this week) would give another number, and the dictionary says which one is used.

**Adoption.** A dashboard wins its place through use, not through the decision to deploy it. Four habits help: a **standing appointment** (five minutes on Monday, with the page on the screen), a named **owner** who answers questions, a **measurement of usage** (the tools say who opens what: a visual that nobody looks at is removed), and a **change log** ("the definition of on-time deliveries changed on…"). Five things kill a dashboard: too many numbers, numbers that contradict those of another document, data that are no longer up to date, no action that follows from it, and a slow page.

> ✅ **Key takeaways.**
> - Start from the user's **decisions**: decision, question, metric, action threshold, frequency. A number that changes no decision is decoration.
> - **Three levels**: overview (five to eight numbers, readable in five seconds), analysis (where, why), detail (which ones). **Drill down by clicking**, and be able to go back up.
> - Each number carries the **reference that suits its decision** (the usual level for deliveries, last year for sales); alerts come from **limits based on variability**.
> - The five-second test, the Z-shaped path, and the checklist (references, colors, contrast, readability) apply **to your own page**; contrast can be **computed**.
> - **Validate** by two independent routes, **document** in a dictionary, **track usage**, and keep a change log.

> 📒 **Practice.** Workbook, chapter 2: applications 2.4 and 2.5, exercises 2.6 to 2.9.


## 2.4 ➕ Going further: advanced Power BI, DAX, Power Query, row-level security, deployment

> 🧭 **Optional section.** It is for those who will build data models for other people. It assumes the concepts of 2.1 (star, measures, filter context). As before, **Power BI is not run**: the DAX and M code in this section is given **for information**, in blocks marked "not run"; **what is verified is the pandas equivalent**, whose numbers are recomputed here. The exact syntax and the available functions are to be checked in the documentation of your version.

Four skills separate a demo dashboard from a production model: the language of measures (**DAX**), data preparation (**Power Query**), **row-level security**, and **deployment**. Each has an equivalent that you already know, which gives a method: write the pandas equivalent, **make it talk**, then compare it with the tool's number.

### 2.4.1 DAX: the language of measures

DAX is Power BI's language for measures. It looks like a spreadsheet formula, but it behaves like a **query language on a model**: every expression is evaluated **in a filter context**. Two concepts do most of the work.

The **row context**: "for this row of the table", used in a calculated column or in an iterator function (`SUMX`). The **filter context**: "on these rows", built by the page, the slicers, and the cells of the visual. The central function, `CALCULATE`, **modifies** the filter context before evaluating an expression: it adds a filter, replaces one, or removes one (`ALL`).

A few of the shop's measures, written in DAX:

```text
-- DAX: for information, not run
Revenue           = SUM ( fact_sales[amount] )
Margin before tax = SUMX ( fact_sales,
                      fact_sales[amount] / 1.2
                      - fact_sales[quantity] * RELATED ( dim_product[purchase_cost] ) )
Revenue last year = CALCULATE ( [Revenue], SAMEPERIODLASTYEAR ( dim_date[date] ) )
Growth            = DIVIDE ( [Revenue] - [Revenue last year], [Revenue last year] )
Revenue YTD       = TOTALYTD ( [Revenue], dim_date[date] )
Channel share     = DIVIDE ( [Revenue], CALCULATE ( [Revenue], ALL ( dim_channel ) ) )
```

Let us read them. `Margin before tax` iterates over each fact row (row context) and fetches the product's purchase cost through the relationship (`RELATED`). `Revenue last year` asks `CALCULATE` to **shift the date context by one year**: this is the time comparison function, which **requires a continuous date dimension** (section 2.1.2). `DIVIDE` is a division that returns a blank result, instead of an error, when the denominator is zero. `Channel share` removes the channel filter from the denominator (`ALL`) to get the reference total.

Each one has a pandas equivalent, which we run to check the numbers that the tool should display. First, the time comparisons.

```python
months = O.revenue_by_month(d)
dec25, dec24 = months.loc[12, 2025], months.loc[12, 2024]
print(f"December: ${dec25:,.0f} against ${dec24:,.0f} ({dec25 / dec24 - 1:+.1%})")
ytd = months.cumsum()
c25, c24 = ytd.loc[9, 2025], ytd.loc[9, 2024]
print(f"year to date, end of September: ${c25:,.0f} against ${c24:,.0f} ({c25 / c24 - 1:+.1%})")
print(f"... compared with the whole of 2024: {c25 / ytd.loc[12, 2024] - 1:+.1%}")
```
<!--output-->
```text
December: $183,845 against $157,304 (+16.9%)
year to date, end of September: $876,963 against $798,738 (+9.8%)
... compared with the whole of 2024: -26.3%
```

December 2025 brought in \$183,845 against \$157,304 in December 2024 (+16.9%), and the total since January is \$876,963 at the end of September against \$798,738 a year earlier (+9.8%). The last line recalls the **classic trap**: comparing nine months of 2025 with the **twelve** months of 2024 gives −26.3%, an absurd result because the periods have different lengths. The "same period last year" function exists to avoid this: **compare like periods with like**.

![The two time comparisons: the monthly revenue of 2025 against that of 2024 (same period last year), and the total since the start of the year.](figures/ch02-dax-last-year.png)


Next, the change of context and the protected ratio.

```python
rev_web = v25.loc[v25["channel"] == "Website", "amount"].sum()
garden_25 = v25[v25["category"] == "Garden"]
share_garden = (garden_25.loc[garden_25["channel"] == "Website", "amount"].sum()
                / garden_25["amount"].sum())
print(f"Website share: {rev_web / v25['amount'].sum():.1%} (all categories)"
      f" | {share_garden:.1%} (within Garden)")
```
<!--output-->
```text
Website share: 46.6% (all categories) | 47.0% (within Garden)
```

The same "channel share" measure gives **46.6%** for the whole shop and **47.0%** in the context "Garden category": the recipe does not change, the **context** does. This is what `CALCULATE` and `ALL` control: `ALL(dim_channel)` removes the channel filter from the denominator but **keeps** the category filter, which makes the measure a share **within the category**. If you wanted the share of **all** revenue, you would have to remove the category filter as well: **each `ALL` is a decision about a definition**. Finally, `DIVIDE` protects the division: in pandas, a division by zero gives infinity, which you replace with a missing value. The important thing is to **decide** what the page displays (a blank, a zero, a dash) when the denominator is zero.


> ⚠️ **Pitfall.** The classic time comparison functions assume a **date table marked as such**, without duplicates or gaps, and covering **full years**; otherwise the tool rejects it or, worse, displays a wrong result without an error message. Check the dimension (row count, uniqueness) as in 2.1.2, and always compare a result with its pandas equivalent.

### 2.4.2 Power Query: preparation, step by step

In Power BI, data preparation takes place in a dedicated editor, **Power Query**, where each transformation is a **named step**: read the source, promote the headers, change the types, filter, merge two tables, group. The list of steps (called "applied steps") is **replayed at every refresh**; behind the scenes it is written in a scripting language, **M**. This is exactly the **reproducible cleaning pipeline** of Volume II: a script that starts from the raw data and can be replayed.

```text
-- M: for information, not run
let
    Source = Csv.Document ( File.Contents ( "C:\data\order_lines.csv" ),
                            [Delimiter = ",", Encoding = 65001] ),
    Headers = Table.PromoteHeaders ( Source, [PromoteAllScalars = true] ),
    Types = Table.TransformColumnTypes ( Headers,
                {{"product_id", Int64.Type}, {"amount", type number}}, "en-US" ),
    Merged = Table.NestedJoin ( Types, {"product_id"}, products, {"product_id"},
                                "product", JoinKind.LeftOuter ),
    Result = Table.ExpandTableColumn ( Merged, "product", {"category"} )
in
    Result
```

Three details matter: `File.Contents` wants a **full path**; the two keys of the merge must have the **same type** (otherwise, the documentation warns, the merge may give wrong results); and `"en-US"` says that the file writes its numbers with a decimal point. The same path in pandas, with two more steps (the filter on 2025 and the grouping) and the **row count at each step** (the golden rule of Volume II):

```python
t = d["lines"].merge(d["orders"][["order_id", "order_date"]], on="order_id")
steps = [("read + dates", len(t))]
t = t[t["order_date"] >= "2025-01-01"]
steps.append(("filter on 2025", len(t)))
t = t.merge(d["products"][["product_id", "category"]], on="product_id", how="left", validate="m:1")
steps.append(("merge with products", len(t)))
steps.append(("group by category", t["category"].nunique()))
print(pd.DataFrame(steps, columns=["step", "rows"]).to_string(index=False))
```
<!--output-->
```text
               step  rows
       read + dates 83905
     filter on 2025 29827
merge with products 29827
  group by category     6
```

The count goes from 83,905 rows to 29,827 with the filter on 2025, **stays at 29,827** after the merge (no row multiplied, none lost), and the grouping gives the six categories. The `validate="m:1"` parameter asks pandas to **verify that the key on the right-hand side is unique**: if it were not, the merge would fail instead of silently multiplying the rows (section 2.1.2). In Power Query, the same reflex is to **look at the row count after each merge** and to check the cardinality of the relationship.

A word on performance: when the source is a database, Power Query tries to **delegate** the steps to the database (this is called *query folding*): the filter becomes a `WHERE` clause in the SQL that is sent, and only the useful rows come back. A filter placed **early** in the list of steps, before a transformation that the database cannot perform, is therefore much more efficient than the same filter placed late. The rule of good practice is the same as in SQL: **filter and aggregate as close to the source as possible**.

### 2.4.3 Row-level security

The same dashboard is often read by people who **are not allowed to see the same data**: management sees all the regions, a regional manager sees their own. Rather than publishing one report per person, you apply **row-level security** (RLS): a **filter**, attached to a role, removes from the user's view the rows they are not allowed to see, **before** any measure is computed. The filter is set on a dimension (here, the customer's region) and **propagates** to the fact table through the star's relationship.

The pandas equivalent is a simple filter, applied from a **permissions table**: who is allowed to see which region? Our `view` function returns the authorized fact rows; a user who is absent from the table sees **none** (deny by default).

```python
permissions = pd.DataFrame({
    "user": ["management"] * 4 + ["mgr_1", "mgr_3", "mgr_12", "mgr_12"],
    "region": ["Region 1", "Region 2", "Region 3", "Region 4",
               "Region 1", "Region 3", "Region 1", "Region 2"]})
f25 = (facts[facts["date"] >= "2025-01-01"]
       .merge(star["dim_customer"][["customer_id", "region"]], on="customer_id"))
view = lambda u: f25[f25["region"].isin(permissions.loc[permissions["user"] == u, "region"])]
for u in ["management", "mgr_1", "mgr_3", "mgr_12", "intern"]:
    amount = f"${view(u)['amount'].sum():,.0f}"
    print(f"{u:<10} {amount:>11}")
```
<!--output-->
```text
management  $1,324,764
mgr_1         $511,532
mgr_3         $537,175
mgr_12        $641,872
intern              $0
```

The manager of Region 1 sees \$511,532 (out of \$1,324,764 for the whole shop), the manager of Region 3 sees \$537,175, the person entitled to Regions 1 and 2 sees \$641,872, and an intern who is absent from the permissions table sees **zero**. The four fictional regions, added together, give back exactly management's total: **no row is lost or counted twice**. This is the **security check**: the sum of the regions' views must equal the full view, and the number of rows that **nobody** sees must be zero.

![The same measure (2025 revenue by fictional region) seen by management and by the manager of Region 1: the row filter removes the other regions before the calculation.](figures/ch02-row-security.png)


Most tools offer two ways of doing this. **Static** roles: one role per region, with a fixed filter (`region = "Region 1"`), and you place people in the roles. Simple, but heavy to manage when the rules change. **Dynamic** roles: a single role, whose filter looks up a **permissions table** with the **identity of the signed-in user**; access is then managed in a table (as in our `permissions`), not in the tool.

> ⚠️ **What row-level security does not do.**
> - It **does not protect** against people who are allowed to **modify** the model or read the source: administrators and authors see everything (in Power BI, it applies only to the workspace's Viewer role, not to the Admin, Member, and Contributor roles), so never confuse a reading role with an editing role.
> - It settles neither **exports** nor **extracts**: a user who can download the authorized data then shares them as they please.
> - It does not make data **anonymous** (see Volume II, chapter 5): a small count in a region remains identifiable.
> - It must be **tested**: view the report "as" each role and compare with the expected numbers, as above, **before** every release.

### 2.4.4 Deployment

A dashboard that matters to the company is not modified directly in production. Teams that manage several of them adopt the practices of software development, adapted to business intelligence (BI).

- **Several environments**: development, test, production, with separate data and permissions. You modify in the first, test in the second, publish in the last. Some plans offer **deployment pipelines** that promote content from one environment to the next while keeping the settings specific to each (in Power BI, this requires a paid capacity, not just individual licenses).
- **Version control**: a report file is often a **binary file**, ill suited to version control tools such as Git; some tools offer a **project format made of text files** that suits them better (Power BI's PBIP format, for example, which left its preview phase in 2026). Failing that, **name** the versions and keep a change log.
- **Certified datasets**: a single reference model, maintained by one team and reused by every report, rather than a different model in each report. This is the surest way to have **a single revenue figure** across the company.
- **Incremental refresh**: instead of reloading three years of orders every night, reload only **the last few days** and keep the rest. You save time and load; in return, a correction made to old data **does not appear** until you force a full reload.
- **Monitoring**: alerts on failed refreshes, tracking of loading times, a review of permissions at regular intervals (people change jobs).

This list boils down to a **release checklist** to tick before every publication: table row counts and keys checked (2.1.2); key numbers recomputed by another route (2.3.5); definitions up to date in the dictionary; row-level security tested with each role; refresh scheduled, failure notifications on; date of the data displayed; owner and change log filled in.

> ✅ **Key takeaways.**
> - A DAX measure is evaluated in a **filter context**; `CALCULATE` modifies it, `ALL` removes part of it: **each `ALL` is a decision about a definition**. Time comparisons require a continuous date dimension and are made **over like periods**.
> - Power Query chains **named steps** replayed at every refresh: **count the rows** after each merge and check the cardinality.
> - **Row-level security** filters before the calculation; **test** it (the sum of the regions' views equals the full view, an unknown user sees nothing) and know its limits (administrators, exports, small counts).
> - Deployment follows the practices of software development: environments, versions, a **certified dataset**, incremental refresh, monitoring, and a release checklist.

> 📒 **Practice.** Workbook, chapter 2: applications 2.6 and 2.7, exercises 2.10 and 2.11.


## 2.5 ➕ Going further: Looker, Metabase, Superset, Qlik

> 🧭 **Optional section.** It places Power BI and Tableau in a wider landscape and offers a method for **choosing a tool**. None of the products mentioned here was run for this book: the descriptions come from the **public documentation** as we know it, they change fast (features, licenses, plans), and **everything is to be checked** in the current documentation before you decide anything. The figures are drawn mock-ups, without any product's identity.

Dashboard tools resemble one another more than they claim: all of them assemble the **same four building blocks**, with the emphasis on one or another. Understanding these blocks lets you **read** any sales brochure and ask the right questions.

![The four building blocks found, in different proportions, in every dashboard tool: a semantic model, queries on the source, visuals, governance.](figures/ch02-bi-blocks.png)


- The **semantic model**: the definitions (measures, relationships, dimensions) written **once** for the whole company. This is the block we built in 2.1.
- The **queries**: the way the data are **fetched** from the source (SQL sent to a database, copy in memory).
- The **visuals and dashboards**: the visible part, the most impressive in a sales demo, and the least decisive in the long run.
- **Governance**: permissions, versions, audit, certification, refresh, monitoring. This is what separates a team tool from a company tool.

### 2.5.1 Four families of tools

**Looker** (according to the public documentation) is centered on the **semantic model written as code**: measures and relationships are described in a modeling language, versioned like code, and **each visual generates a SQL query** sent to the data warehouse. There is no prior import: the data stay in the warehouse (only recent results are kept in a cache for a while). Not to be confused with Data Studio, a lighter reporting tool from the same vendor, which was called Looker Studio from 2022 to 2026. Strength: definitions that are **unique and reviewed** like code, and strong governance. Watch out for: it takes modeling and SQL skills, and the warehouse must respond fast.

**Metabase** is an **open source** tool (there is also a hosted offer) designed so that **people without SQL** can ask questions of a database: you build a "question" through menus (filter, group, summarize), or you write SQL, then you place the questions in a dashboard. Strength: a very quick start and an easy learning curve. Watch out for: lighter semantic modeling; in large organizations, the definitions need organizing so that people do not each create their own version of "revenue".

**Superset** is an **open source** project of the Apache foundation: a SQL editor (SQL Lab), a wide variety of charts, "datasets" that carry columns and metrics, dashboards, and a system of roles. Strength: flexibility, no license fee, integration with many databases. Watch out for: you have to **install, configure, and administer it** (or pay for a hosted offer), which takes technical know-how.

**Qlik** relies on an in-memory **associative** engine: when you select a value (a category), the tool shows not only the data linked to it but also the data that are **not** (their color tells them apart). The data are loaded by a load **script**. Strength: very free exploration, without an imposed path. Watch out for: an engine and a scripting language of its own to learn, and governance to organize.

These four descriptions are **shortcuts**, useful for finding your bearings, and not measurements: products change, borrow from one another, and the same feature may exist under another name. The following figure places the tools relative to one another **for guidance only**.

![Indicative positioning of six tools along two axes: way of working (through code and modeling, or through clicks and drag-and-drop) and setting (free use by analysts, or governed use in a company). It shows a tendency drawn from the public documentation, to be checked, not a measurement.](figures/ch02-bi-positioning.png)


> ⚠️ **Pitfall.** A positioning map, even an honest one, **hides the trade-offs**: an "open source" tool is not free of cost (you pay for its administration), a "governed" tool is not heavy if the organization is ready for it, and a "simple" tool becomes complex as soon as a hundred dashboards need governing. It helps you ask questions; it does not answer for your situation.

### 2.5.2 Choosing without being led by the brand

You choose a tool the way you choose a supplier: from **criteria tied to your situation**, not from the impression left by a demo. Seven questions are almost always enough.

1. **Where are the data?** In a company database accessible through SQL, in files, in online services? A tool that connects badly to the source costs more than its license.
2. **Who builds, who reads?** Analysts who write SQL, business users who want to click, a few readers (the owner) or hundreds?
3. **How much governance do you need?** A single revenue figure for the whole company requires a shared and reviewed model; a team's own monitoring gets by with less.
4. **What is the real cost?** Licenses per person, hosting, **administration time**, training, and the cost of leaving if you change tools.
5. **Which skills already exist?** A well-suited tool that nobody can use serves no purpose.
6. **Which integrations?** Email delivery, embedding in an application, row-level security, **data security** (where the data are stored, who has access).
7. **Can you leave?** Are the definitions (measures, relationships) **exportable**, or locked inside the tool?

To decide, **weight** the criteria and **score** each option. This simple method has an important property: it makes **preferences visible** and open to discussion. Take three fictional options, A, B, and C, scored from 1 to 5 on four criteria, with a first set of weights, then a second one in which governance weighs more.

```python
scores = pd.DataFrame({"cost": [5, 2, 4], "ease": [4, 3, 2], "governance": [2, 5, 3],
                       "flexibility": [2, 4, 5]}, index=["A", "B", "C"])
weights_1 = pd.Series({"cost": 3, "ease": 3, "governance": 2, "flexibility": 2})
weights_2 = weights_1.mask(weights_1.index == "governance", 4)
print(pd.DataFrame({"weights 1": scores @ weights_1, "weights 2": scores @ weights_2}))
```
<!--output-->
```text
   weights 1  weights 2
A         35         39
B         33         43
C         34         40
```

With the first set of weights, **A** comes first (35 points, ahead of C with 34 and B with 33); when the weight of governance doubles (from 2 to 4), **B** wins (43 points, ahead of C with 40 and A with 39). No ranking is "the true one": **it depends on what matters to you**, and the discussion about the weights is precisely the useful discussion. These scores are fictional; yours would come from a trial.

The **trial** is the best evidence: take **the same page** (three of the owner's questions, one week of data) and build it in two tools, noting the **time** spent, the **accuracy** of the numbers (acceptance testing, 2.3.5), the result of the **five-second test**, and the **maintenance effort** to expect. Two days of trial are worth more than two weeks of brochures.

> 💡 **Intuition.** The tool is the **last** choice to make: before it come the decisions, the metrics, the definitions, and the model. A clean model and a clear dictionary can be **carried** from one tool to another; a dashboard drawn without them falls apart as soon as you change tools.

### 2.5.3 What the tools do not do for you

No tool **chooses the metrics**, **defines** "active customer", **checks** that a join does not multiply rows, **decides** on the right comparison period, or **knows** whether a number is noise or a signal. It makes beautiful charts of everything you give it, including wrong numbers. What remains for the analyst is the **groundwork** of this chapter: a correct model (2.1), calculations you understand (2.2 and 2.4), a design that starts from the decision (2.3), and acceptance testing that compares two routes. When the tool changes, that work remains.

> ✅ **Key takeaways.**
> - All the tools assemble **four building blocks**: a semantic model, queries, visuals, governance; they differ in the emphasis they put on each.
> - **Looker** (model as code, SQL on the warehouse), **Metabase** (open source, questions through menus), **Superset** (open source, SQL and administration), and **Qlik** (in-memory associative engine): shortcuts to be **checked** in the documentation.
> - Choose with **seven questions** (data, people, governance, real cost, skills, integrations, exit), with **weighted criteria** whose weights are discussed, then a **trial** on the same page in two tools.
> - The tool is the last choice: a clean model, written definitions, and acceptance tests **can be carried** from one tool to another.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercise 2.12.


## Chapter 2 summary

The owner wanted to see every Monday where the shop stands, without asking for a file. The owner now has a **page**, six numbers with their reference, a control chart, and two alerts (on-time deliveries at 44.5% against a usual 76.3%, stockouts at 35.0% against a usual 8.4%); and you have a **model** (a fact table of 83,905 rows, four dimensions with unique keys, no orphan row) in which every number can be recomputed by another route.

Here is what to take away from each section.

| Section | What to take away |
|---------------|---------------------------------------------------------|
| **2.1 Power BI** | A dashboard tool chains **connection, preparation, model, measures, visuals, report, publishing, refresh**, and each step can be reproduced by hand. The **star schema** links on **unique identifiers** (linking by name doubles the revenue). A **measure** is recalculated in each filter context; a **ratio** is a sum over a sum; the number of orders **does not add up** (25,163 against 12,946). Schedule the refresh, display the date of the data, never publish internal data to the web. |
| **2.2 Tableau** | A **worksheet** encodes fields through channels (position, color, size); choose the channel according to the question. A **table calculation** works on the displayed table; a **level of detail** expression works at a chosen granularity. A plausible number is not necessarily the one you wanted: recompute one cell in pandas. |
| **2.3 Design** | Start from the **decisions**, not the data; **three levels** (overview, analysis, detail); each number has **the reference that suits it** (the usual level for deliveries, last year for sales); the **five-second** test, the **Z**-shaped path, **computed** contrast (4.5:1 for small text). **Validate** by two routes, **document** in a dictionary, measure **usage**. |
| **➕ 2.4 Advanced Power BI** | **DAX**: filter context, `CALCULATE`, comparisons **over like periods** (nine months against twelve: −26.3%, absurd). **Power Query**: named steps, row counts after each merge. **Row-level security**: the sum of the regions' views equals the full view, an unknown user sees nothing; limits (administrators, exports, small counts). **Deployment**: environments, certified dataset, incremental refresh. |
| **➕ 2.5 Other tools** | Four common building blocks (model, queries, visuals, governance); Looker, Metabase, Superset, Qlik as **families** to check in the documentation; seven questions for choosing, **weighted** criteria (the ranking changes with the weights), then a **trial** on the same page. The tool is the last choice. |

> 💡 **Three ideas to remember from the whole chapter.**
> 1. **A dashboard is a decision tool.** Start from what the person will decide, not from what you know how to compute.
> 2. **The work is done before the screen.** A correct model, written definitions, and acceptance testing that compares two routes matter more than the choice of colors or tool.
> 3. **A number without a reference, a date, and a definition is decoration.** Each card says what it is compared with, when it was updated, and how it is computed.

You can now **design, model, and validate** a dashboard. Chapter 3 shows how to **build visualizations with code** (matplotlib, seaborn, plotly), which gives you full control over every detail and makes it possible to **automate**; chapter 4 explains how to **tell the story** of what the dashboard shows, and how to run a report **every week without touching it**.

> ✅ **Key takeaway, quite simply.** When the owner looks at the page on Monday, five seconds must be enough to know **whether all is well** and, if it is not, **what to do**. The rest is technique in the service of that sentence.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.8 and exercises 2.1 to 2.12, with their solutions.


---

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



---

# Chapter 4: Storytelling and Report Writing

> "An analysis is worth something only from the day someone knows what to do with it."


One Tuesday morning, the owner puts back on your desk the report you gave her the week before: twelve pages, seventeen figures, a regression table in the appendix. She has read it. She smiles politely, then asks the question every analyst ends up hearing: "This is very thorough. **So, what do I do?**"

In the previous chapters, you did the hardest part: ask the question, clean the data, estimate an effect, measure its uncertainty. You know that promotions add about 19% more orders and that, in spite of this, they lose margin. But that knowledge is **in your head and in your notebook**. Until it is **in the owner's head**, in a form that lets her **decide**, it has produced no value. That is the subject of this chapter: turning an analysis into a **story** (4.1), into a **report** (4.2), into a **one-page summary** (4.3), and into a **report that writes itself** every week (4.4).

> 💡 **Intuition.** An analysis answers a question; a story answers a question **for someone who has to act**. The story does not add a number: it **selects**, **orders**, and **concludes**. So it is part of the analysis, not its packaging.

This chapter is above all a chapter about **writing**. You will see little code and a lot of text: paragraphs **before** and **after** rewriting, with comments, because we learn to write by comparing. The numbers quoted come from the calculation, as everywhere in this book: an honest story is one in which every number can be traced.

## The path through this chapter

The chapter follows the owner's question, from the raw analysis to the automation of a report.

- **4.1 Structuring a data story.** A story has an **arc** (context, tension, evidence, resolution), starts with the **answer** (Minto's pyramid), and carries **one message per figure and per title**. We build the five-page storyboard of the promotion analysis, we decide what goes into the **appendix**, and we see how a story can become **dishonest** (cherry-picking, implied causality).
- **4.2 Writing clear analysis reports.** The **structure** of a report (summary, question, data, method, results, limitations, recommendations, appendices), the art of writing for a **busy reader**, **numbers** (rounded, compared, with their unit), **tables** and **captions**, a **proofreading checklist**, and the **reproducibility** of the report itself.
- **4.3 ➕ Executive summaries, one-pagers, presentations.** The five-line summary, the single page, and the eight-slide presentation: what we keep and what we cut.
- **4.4 ➕ Automated recurring reports.** A script that produces the week's report every Monday, with **checks before sending** and generated text **that does not dare to conclude when the data do not allow it**.

## The chapter's data

> 📦 **The data.** The shop's files from the previous volumes, **simulated** and clean: `daily_activity.csv` (1,096 days: orders, revenue, weather, promotion, advertising), `orders.csv`, `order_lines.csv`, `products.csv`, and `deliveries.csv`. The analysis we tell is that of the **Volume III project**: the effect of promotions on orders and on margin. The numbers in this chapter are recomputed here by `build/tools_ch04.py`, and we know the **built-in truth**: the promotion increases orders by **18%**.

A word on what we do not do: no presentation or word-processing software is run in this chapter. The mock-ups of pages and slides are **drawn with matplotlib**; the tools (PowerPoint, Keynote, Word, LibreOffice Impress, and so on) are mentioned without reproducing their screens.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.6 and exercises 4.1 to 4.12; each one points to the section of the book that sheds light on it.


## 4.1 Structuring a data story

A data story is not a fairy tale: it is a **sequence of statements ordered so that the reader arrives at the right decision**, each one backed by evidence. This section gives the framework (the arc, the pyramid, the headline title), applies it to the promotion analysis, then shows where a story stops being honest.

### 4.1.1 The report we wrote, and the one we should write

An analyst's reflex is to write in the order of the **work**: the data, the cleaning, the exploration, the model, the result, and at the end, perhaps, a recommendation. This is the order of the **logbook**. It is natural, it is honest, and it is almost unusable for a reader who did not take part in the work: they have to cross ten pages before they learn what is wanted of them.

The order of the **story** is the reverse: we start from what the reader needs (a decision to make), we give the answer, and only then the reasons to believe it. Not everything you did deserves the same space: past effort is not a reason to show it.

| | Logbook | Data story |
|---|---|---|
| **Order** | that of the work | that of the reader's need |
| **Beginning** | the data | the answer |
| **End** | the result, sometimes the recommendation | the recommendation and what comes next |
| **Content** | everything that was done | what proves the answer, the rest in an appendix |
| **Ideal reader** | a colleague redoing the work | a person who decides |

> 💡 **Intuition.** The logbook speaks to **the person who checks**; the story, to **the person who decides**. You need both, but not in the same document or in the same order: the logbook goes into the appendices, the notebook, and the code repository.

### 4.1.2 The arc: context, tension, evidence, resolution

Stories that work, from the novel to the office memo, share the same four-part skeleton.

1. **The context**: what the reader already knows and agrees with. "The shop runs three promotions a year."
2. **The tension**: the awkward question, the gap between what we believe and what is. "Sales go up during promotions: but are we making money?"
3. **The evidence**: the numbers that settle it, in the order in which they remove the reader's doubts.
4. **The resolution**: what we do, who does it, and by when.


![The four parts of a data story: we start from what we know, we ask the awkward question, we bring the evidence, and we end with the action.](figures/ch04-arc.png)

In an analysis, the tension is almost always the same: **the obvious number is misleading**. If the obvious number answered the question, the owner would not need you. In our example, the obvious number is the raw comparison (we sell more on promotion days), and the job of the analysis is to show what hides behind it.

> ⚠️ **Pitfall.** A story with no tension is an **inventory** ("here are our numbers"). A story whose tension is fake ("disaster!") is a **show**. The right tension is the one already in the reader's mind: a question they are asking, or should be asking.

### 4.1.3 Starting with the answer: the pyramid

The principle, made popular under the name of **Minto's pyramid**, is simple: write **the answer first**, then the two or three arguments that support it, then the evidence for each argument. Readers can stop at any level and know enough for the degree of detail they need.


![The pyramid: the answer at the top, three arguments in the middle, the evidence at the bottom. Each level sums up the one below it.](figures/ch04-pyramid.png)

Here is the same analysis told in two ways. First, in the order of the work.

> "We first explored the data from 2023 to 2025, and we then found that promotion days have on average 7.8% more orders than the other days. We then built a regression with month and day-of-week effects, a trend, the rain, and the advertising spend of the last seven days, with standard errors that are robust to autocorrelation. The coefficient of the promotion corresponds to an effect of 19.2%, with a confidence interval from 13.5% to 25.1%. Finally, we calculated the counterfactual margin. It turns out that the margin is \$17,884 lower than it would have been without the promotions."

Then in the order of the pyramid.

> "Promotions lose money: about \$18,000 of margin over the 153 promotion days. They do add orders (about 19%), but each order earns \$24 instead of \$32, and the gain in volume does not make up for the discounts. We would need 36% more orders to break even. We recommend cutting the discount and testing the next promotion on some of the days."

Both texts say the same thing, but not to the same reader. Let us measure it, without claiming that these measures replace judgment.


```python
t = pd.DataFrame({"logbook": O.readability(before), "pyramid": O.readability(after)})
print(t.to_string())
print("the answer comes at word no.", O.words(before).index("lower") + 1,
      "versus", O.words(after).index("lose") + 1)
```
<!--output-->
```text
                    logbook  pyramid
sentences               5.0      4.0
words                  99.0     62.0
words_per_sentence     19.8     15.5
technical_terms         5.0      0.0
numbers                 7.0      6.0
the answer comes at word no. 91 versus 2
```

The second text is shorter by more than a third, contains no technical term, and gives the answer from the **second word**, instead of the 91st. This is not a matter of style: it is the order in which the owner needs the information.

> 🧭 **In practice: the elevator test.** You meet the owner in the elevator and you have thirty seconds. What do you say? The answer, the main reason, what you propose. Keep the rest for the meeting.

The pyramid text quotes numbers: let us check that none of them was typed from memory. Section 4.2.6 will build the tool that does this systematically; here is the idea.

```python
allowed = [a["inc"], a["e"] * 100, a["mo_reg"], a["mo_promo"], a["tipping"] * 100, a["days"]]
print("numbers without a source:", O.check_numbers(after, allowed))
```
<!--output-->
```text
numbers without a source: []
```

The list is empty: every number in the text is the rounding of a computed value (18,000 for 17,884, 36 for 35.8).

### 4.1.4 One message per figure, a title that concludes

A well-made figure with a title that describes ("Revenue by month in 2025") forces the reader to **search** for the message. A title that **concludes**, a headline title, hands it over; the figure then serves as evidence, not as a riddle.


![The same chart, with two titles. On the left, the title describes what we see; on the right, it states the conclusion that the figure must let us check. The share of November and December is computed from the data.](figures/ch04-titles.png)

Three rules follow.

1. **One message per figure.** If you need two sentences to say what the figure shows, you need two figures.
2. **The title is a full sentence with a verb**, which states the message and not the variable. "Discounts eat up the gain in volume" rather than "Margin by promotion status".
3. **The figure must prove the title unaided.** Color and annotations guide the eye toward what matters (in orange on the figure: the two months named in the title), and everything else fades into the background.

This last rule is a **design** rule: it is covered in detail in chapter 1 (choosing and building a chart) and chapter 3 (doing it with matplotlib and plotly). Here, let us simply remember that **the title is the first text of the story**, and often the only one the reader reads.

> 💡 **Intuition.** Read only the titles of your figures, in order. If they form a coherent story that leads to the recommendation, the story holds. If they look like a list of variable names, a story is missing.

### 4.1.5 The promotion analysis told in four figures

Let us apply all this to the analysis of Volume III. The starting point: the owner asks whether the shop's promotions "work". The answer fits in four figures, each with a single message. The calculation is that of the previous volume, gathered in the function `promo_analysis` (regression of orders with season, day of the week, trend, rain, and advertising, robust standard errors; counterfactual margin; tipping point).


#### First figure: the obvious number

![The obvious number: on promotion days, the shop takes slightly more orders per day than on the other days.](figures/ch04-story-1-raw.png)

This is the **tension**: on average, +7.8% orders on promotion days, yet revenue per day **falls** slightly (−1.2%). This raises a first doubt for the owner: "we sell more and take in less?" This number misleads for a reason you know: promotions fall in particular **seasons** (January, July, late November), and the raw comparison mixes the effect of the promotion with that of the period.

```python
print("orders per day:", O.fmt(a["raw_orders"] * 100, 1, True) + "%",
      "| revenue per day:", O.fmt(a["raw_revenue"] * 100, 1, True) + "%")
```
<!--output-->
```text
orders per day: +7.8% | revenue per day: −1.2%
```

#### Second figure: the real effect

![The real effect of promotions on orders, once the season, the day of the week, the trend, the rain, and the advertising are taken into account, with its confidence interval.](figures/ch04-story-2-effect.png)

On comparable days, the promotion adds about **19%** more orders (confidence interval from 14% to 25%). The effect is **stronger** than the obvious number. The story first reassures: yes, promotions do work at attracting orders. We place this good news **before** the bad: it is more honest, and more convincing.

#### Third figure: the cost

![The margin of the 153 promotion days. Without promotions, it would have been \$146 thousand; the extra orders bring in \$28 thousand, but the discounts granted on all orders take away \$46 thousand.](figures/ch04-story-3-margin.png)

Each order sold outside promotions earns **\$32** of gross margin; during a promotion, **\$24**. The extra orders do not make up for the discount granted on **all** orders, including those that would have taken place anyway. The waterfall chart above breaks this down, and we check that its pieces do add up.

```python
without, gain, discounts = wf["without"], wf["gain"], wf["discounts"]
print("margin without promotions:", O.usd(without), "| extra orders:", O.usd(gain, 0, True),
      "| discounts:", O.usd(discounts, 0, True))
print("sum:", O.usd(without + gain + discounts), "= actual margin:", O.usd(a["actual_margin"]),
      "| increment:", O.usd(a["inc"]))
```
<!--output-->
```text
margin without promotions: $145,861 | extra orders: +$27,969 | discounts: −$45,854
sum: $127,977 = actual margin: $127,977 | increment: −$17,884
```

#### Fourth figure: the tipping point

![Margin increment of the promotions according to the real effect on orders. The curve crosses zero at the tipping point, well beyond the confidence interval of the estimated effect.](figures/ch04-story-4-tipping.png)

A skeptical reader asks: "what if the effect were larger than you say?" The fourth figure answers **in advance**: even at the high end of the interval (25%), the promotions lose margin; it would take **over 35% more orders** for them to pay off. This is a stronger argument than a point estimate, because it survives the uncertainty.

```python
print("margin increment: high end of the effect", O.usd(a["inc_if_high"]),
      "| estimate", O.usd(a["inc"]), "| low end", O.usd(a["inc_if_low"]))
print("tipping point:", O.fmt(a["tipping"] * 100, 1, True) + "% orders")
```
<!--output-->
```text
margin increment: high end of the effect −$10,986 | estimate −$17,884 | low end −$25,125
tipping point: +35.8% orders
```

These four figures are not yet a story: the **resolution** is missing. The fifth page is the recommendation, and it also appears in the summary at the top of the report.

> ✅ **Key takeaways.** A good data story often puts **the good news before the bad**, **the obvious number before the true number**, and **the reader's objection before they raise it**. Each figure answers the question that the previous one brought up.

### 4.1.6 The storyboard: deciding before drawing

Before producing a single final figure, we sketch the story on a sheet of paper: **one box per page, one headline title per box, and the evidence we will put in it**. This is the **storyboard**, borrowed from the movies. It is quicker to change than a finished report, and it lets you get feedback ("does this sequence of messages convince you?") before investing hours.


![The storyboard of the promotion analysis: five pages, one message per page, the recommendation last.](figures/ch04-storyboard.png)

Written as a table, it becomes a checklist for the story.

| Page | Headline title | Evidence | Reader's question it answers |
|---|---|---|---|
| 1 | Three promotions a year, 153 days, and sales go up | calendar of the promotions | "What are we talking about?" |
| 2 | In the raw comparison, +8% orders but flat revenue | figure 1 | "Why ask the question?" |
| 3 | On comparable days, +19% orders | figure 2 and its interval | "Do promotions work?" |
| 4 | But each order earns \$8 less: \$18 thousand of margin lost | figure 3 | "What about the money?" |
| 5 | Cut the discount, target it, test it | tipping point (figure 4) and measurement plan | "What do we do?" |

#### What goes into the story, what goes into the appendix

You did many more calculations than the story shows: this is normal, and desirable. To sort them, ask of each result: **"if I remove it, does the reader change their conclusion or their confidence?"**

| Result of the analysis | In the story? | Why |
|---|---|---|
| Effect of the promotion and its interval | yes | it is the answer |
| Margin per order with and without a promotion | yes | it is the argument |
| Tipping point | yes | it answers the objection |
| The choice of control variables | appendix | useful to anyone redoing the work |
| The model diagnostics (residuals, autocorrelation) | appendix | gives confidence, does not give the message |
| The other models tried | appendix, briefly | honesty requires mentioning them |
| The details of the data cleaning | appendix or repository | already covered (Volume II) |
| An interesting correlation that is off topic | no | it distracts from the message |

> ⚠️ **Pitfall.** "The appendix" must not become **the place where we hide what is awkward**. A result that weakens the conclusion (an alternative model that gives a different effect) should not be banished to the appendix: it is stated in the limitations. The appendix contains detail, not surprises.

### 4.1.7 When a story becomes dishonest

A story **selects**, and that is precisely what makes it dangerous: each choice can steer the reader without their knowing. Four lapses come up again and again.

#### Cherry-picking

We choose the time window, the segment, or the indicator that gives the best picture. Here is how "one could" write that orders are skyrocketing.


![On the left, a well-chosen window, from October to late December: orders seem to skyrocket. On the right, the same series over three years: the year-end rise comes back every year.](figures/ch04-cherry.png)

```python
for y in (2023, 2024, 2025):
    print(f"{y}: orders per week, October {c[y]['october']:.0f} → "
          f"late November-December {c[y]['december']:.0f} ({c[y]['rise'] * 100:+.0f}%)")
print(f"December 2024 versus December 2023: {c['dec_over_dec_2024'] * 100:+.1f}%")
```
<!--output-->
```text
2023: orders per week, October 238 → late November-December 351 (+48%)
2024: orders per week, October 230 → late November-December 392 (+71%)
2025: orders per week, October 259 → late November-December 424 (+64%)
December 2024 versus December 2023: +11.7%
```

Between October and December 2024, weekly orders rise by 71%: an alarming headline ("Orders up 71% in two months!") would be **accurate**. But it is the **season**: the same rise, more or less strong, comes back every year, and the real comparison (December 2024 versus December 2023) gives **+12%** (weeks do not fall on the same dates from one year to the next: if we shift 2023 by one week, we find +8%, and the message is the same). Cherry-picking is not a lie about the numbers; it is a lie through the **choice of comparison**.

> 🧭 **In practice: the antidote.** Before writing about a change, ask yourself: "compared with what, and who chose it?" Comparing with the **same time last year**, or with a period fixed **before** seeing the data, keeps you from fooling yourself.

#### Implied causality

"Since the launch of the new home page, conversion has risen by 12%." The sentence does not say that the page is the cause; readers work that out on their own. To stay in control of what readers understand, choose your verbs from a scale.

| What you have established | Honest verbs and phrases | To avoid |
|---|---|---|
| Two things vary together | "goes with", "is associated with" | "caused", "thanks to" |
| A difference that persists when all else is equal (regression) | "on comparable days, we observe…" | "proves that" |
| A plausible explanation, not tested | "is probably due to", "likely cause" | "is due to" |
| A randomized experiment (A/B test) | "caused", "increased by … (interval)" | (you may assert it) |

Our promotion analysis is a **regression with controls**: it allows "on comparable days, promotion days have about 19% more orders", and it does not allow "the promotion causes 19% more orders" without reservation. In the note to the owner, the shortcut "promotions add about 19% more orders" remains acceptable if the limitation is written next to it (section 4.2.5). Volume III (chapters 2 and 3) explained why in detail.

#### Removing the uncertainty

A confidence interval gets in the way of a punchy title. The temptation is to keep only the estimate ("+19%"). This is an acceptable simplification **if** the interval is stated somewhere and if using it does not change the conclusion. In our case, it does not: the whole interval gives a loss of margin (figure 4). But if the conclusion changed from one end to the other, leaving the interval out would be wrong.

#### The chart that exaggerates

A truncated axis, different scales on two charts side by side, an area whose size does not match the value: these are the **design** errors of chapter 1. In a story, they have a particular effect: readers rarely notice them, and they remember the impression.

> ⚠️ **Pitfall: the honesty rule.** Ask yourself this question before sending: **"if the owner saw all the calculations I did, would she agree with my sentence?"** If not, it is the sentence that needs fixing, not the reader who needs convincing.

> ✅ **Key takeaways.** A good story **simplifies without distorting**: it chooses what it shows, but it does not choose what is true. The safeguards (appendix, limitations, intervals) are there precisely to make those choices visible.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 and 4.2, exercises 4.1 to 4.4.


## 4.2 Writing clear analysis reports

The story sets the order of the messages; the report is the **document** that carries them. Writing a clear report is a craft in its own right: this section gives its structure, the rules of writing for a busy reader, those for numbers and tables, a proofreading checklist, and the way to make the report **reproducible**.

### 4.2.1 The structure of an analysis report

An analysis report has eight parts, in an order that serves two readers at once: the decision maker, who reads the beginning, and the colleague who checks, who reads the middle and the end.


![The eight parts of an analysis report. The decision maker reads the summary and the recommendations (in green); the colleague redoing the work reads the data, the method, and the appendices (data and method in blue, appendices in gray).](figures/ch04-structure.png)

| Part | Role | Typical length | Content |
|---|---|---|---|
| **Summary** | the answer and the recommendation | 5 to 8 lines | what we found, what we propose; **written last** |
| **Question** | why this analysis | 3 to 5 lines | the decision to make, the precise question, the scope |
| **Data** | what we rely on | half a page | sources, period, volume, known limitations |
| **Method** | how we answered | half a page | in plain language; technical detail goes into an appendix |
| **Results** | what we found | 1 to 3 pages | figures and tables, one message each (section 4.1) |
| **Limitations** | what the analysis does not say | a quarter of a page | assumptions, possible biases, what is not measured |
| **Recommendations** | what we do | half a page | action, owner, deadline, indicator to track |
| **Appendices** | the detail for whoever checks | no limit | code, diagnostics, full tables, data dictionary |

Two pieces of advice on structure.

1. **The summary is written last**, once we know what the report says, but it is **read first**. It must make sense on its own, even when copied into an email.
2. **Recommendations are not hidden in the results.** A result describes what we observe; a recommendation says **who does what**. Mixing the two leaves the reader to guess the action.

> 💡 **Intuition.** The report is a **funnel of attention**: the first page is read by everyone, the third by half, the appendices by one person. Place the information according to how many people need it.

### 4.2.2 Writing for a busy reader

Your readers read between two meetings, on a screen, and do not know your methods. They have no time to guess. Here are the rules that matter most, and their effect.

| Rule | Before | After |
|---|---|---|
| **Short sentences**, one idea each | "It emerges from the analysis, which covered three years of data, and taking into account the control variables selected, that a positive effect is observed." | "Over three years, promotions add about 19% more orders." |
| **Active verbs**, a clear subject | "A reduction in margin was observed." | "Promotions reduce margin by \$18,000." |
| **One term for one thing** | "effect", "impact", "influence", "coefficient" for the same quantity | "effect" everywhere |
| **Jargon defined once or avoided** | "The coefficient in the log-linear regression is significant." | "On comparable days, promotion days have 19% more orders." |
| **The number with its comparison** | "The margin is \$24." | "The margin is \$24 per order during a promotion, versus \$32 otherwise." |
| **The conclusion before the evidence** | "We calculated… As a result, it appears that…" | "Promotions lose money. Here is why." |

Sentences that are too long can be spotted mechanically: beyond about 25 words, a sentence usually needs to be cut. The first text of section 4.1.3 has some.

```python
for s in O.sentences(before):
    n = len(O.words(s))
    if n > 25:
        print(n, "words:", s[:70], "…")
```
<!--output-->
```text
26 words: We first explored the data from 2023 to 2025, and we then found that p …
31 words: We then built a regression with month and day-of-week effects, a trend …
```

This check does not replace proofreading, but it is objective and quick. The readability measures of section 4.1.3 (words per sentence, technical terms, numbers) work the same way: they tell you **where to look**, not whether the text is good.

#### Jargon: who is the reader?

A technical term is not bad in itself: it is **bad for this particular reader**. "Confidence interval" is a working term for an analyst, and noise for the owner. The rule: **translate for management, keep the exact term for the colleague** (appendix, notes). For the same idea:

| Fellow analyst | Owner |
|---|---|
| "Estimated effect of 19.2% (95% CI: 13.5% to 25.1%)" | "About 19% more orders; the estimate is good to within a few points: between 14% and 25%." |
| "The effect is significant at the 5% level" | "A gap this clear would be very surprising if the promotion changed nothing." |
| "Estimate robust to autocorrelation" | (not mentioned; in the appendix) |

> ⚠️ **Pitfall: false simplicity.** Simplifying does not mean asserting what we do not know. "Between 14% and 25%" is just as simple as "exactly 19%", and far more honest. Jargon gets translated; uncertainty does not get removed.

### 4.2.3 Numbers: round, compare, name

A badly written number costs the reader time and trust. Five habits settle most of it.

1. **Round to the precision you actually have.** An effect estimated at 19.17538% with an interval of about ±6 points becomes "about 19%". The extra decimals are **false knowledge**, and they suggest an accuracy that does not exist.
2. **Write the unit** and do not change it along the way (dollars, thousands of dollars, %, points).
3. **Give a comparison**: without a reference (last year, outside promotions, the budget), a number does not say whether it is good or bad.
4. **Tell percent from percentage points.** Going from 80.9% to 77.7% of deliveries on time is a drop of **3.2 points**, or 4% in relative terms: both can be said, but not one in place of the other.
5. **Follow your readers' conventions.** In American English: a comma between thousands (17,884), a period for decimals (19.2), the dollar sign before the amount and the percent sign right after the number, with no space (\$18,000, 19%), and a true minus sign rather than a hyphen (−18).

One function is enough to round to a chosen number of **significant digits**.

```python
def sig(x, n=2):
    return round(x, n - 1 - int(np.floor(np.log10(abs(x)))))

print("margin lost:", O.usd(a["inc"]), "→", O.usd(sig(a["inc"])),
      "| with advertising:", O.usd(a["inc_ads"]), "→", O.usd(sig(a["inc_ads"])))
pct = lambda v, digits=0: O.fmt(v, digits) + "%"
print("effect:", pct(a["e"] * 100, 2), "→", pct(sig(a["e"] * 100)),
      "| interval:", pct(a["e_low"] * 100, 1), "to", pct(a["e_high"] * 100, 1),
      "→", pct(sig(a["e_low"] * 100)), "to", pct(sig(a["e_high"] * 100)))
```
<!--output-->
```text
margin lost: −$17,884 → −$18,000 | with advertising: −$25,016 → −$25,000
effect: 19.18% → 19% | interval: 13.5% to 25.1% → 14% to 25%
```

For a number to present to the owner, "\$18,000" is better than "\$17,884": the second suggests an accuracy that the model does not have. The opposite is true in an **appendix table**, where the exact number makes checking possible. So we adapt the precision **to the role of the number**.

#### Absolute and relative, together

A percentage alone can hide a trifle (+50% of something tiny); an amount alone can hide a proportion (\$18,000: is that a lot?). Give both.

```python
gap = a["mo_promo"] - a["mo_reg"]
print("margin per order:", O.usd(a["mo_reg"], 2), "outside promotions,",
      O.usd(a["mo_promo"], 2), "during promotions")
print("gap:", O.usd(gap, 2, True), "per order, that is,",
      O.fmt(gap / a["mo_reg"] * 100, 0, True) + "%")
```
<!--output-->
```text
margin per order: $32.08 outside promotions, $23.62 during promotions
gap: −$8.46 per order, that is, −26%
```

The resulting sentence fits on one line: "each order earns \$8 less during a promotion, that is, 26% less".

### 4.2.4 Tables, figures, and captions

A table, like a figure, carries **one message**. If it carries three, it needs to be split. Some rules for easy reading:

- **fewer than seven rows** in the body of the report (the full table goes into an appendix);
- **numeric columns aligned on the right**, with the same number of decimals within a column;
- **the unit in the header**, not in every cell;
- **an order that means something** (by value, by date), not alphabetical order by default;
- **the row that matters highlighted** (bold, or a color **and** a mark, for readers who cannot tell the colors apart).

Here is the table that goes with figure 3: it sets promotion days against the others.

```python
j = d["days"]
g = j.groupby("promo_active")
t = g.agg(days=("date", "count"), orders_day=("order_count", "mean"),
          revenue_day=("revenue", "mean"), margin_day=("margin", "mean"))
t["margin_per_order"] = g["margin"].sum() / g["order_count"].sum()
t.index = ["no promotion", "promotion"]
print(t.round(1).to_string())
```
<!--output-->
```text
              days  orders_day  revenue_day  margin_day  margin_per_order
no promotion   943        32.8       3338.5      1053.9              32.1
promotion      153        35.4       3300.1       836.4              23.6
```

In the report, we would prefer a cleaner version: three rows (orders per day, margin per order, margin per day), the two columns, and the **difference** in the last column. The other numbers are in the appendix.

#### The caption: describe or conclude

Under a figure or a table, the caption answers three questions: **what it is** (variable, period, unit), **how to read it** (what the color or the band means), and **where it comes from** (source, date). It can add the message if the title has not stated it.

> 🧭 **In practice: the minimal caption.** "*Gross margin of the 153 promotion days, in thousands of dollars (2023-2025). Extra orders bring in \$28 thousand, discounts take away \$46 thousand. Source: the shop's order lines, 20% sales tax removed.*" One sentence for the variable and the period, one for how to read it, one for the source.

### 4.2.5 Stating uncertainty and limitations without losing the reader

This is the hardest part of the report: being **honest** about what we do not know without drowning the message. Three principles help.

1. **Sort the limitations**, separating those that **could change the conclusion** from those that change nothing. Detail the first; list the second in an appendix.
2. **Write limitations in the present tense and in positive terms**: what we know, what we do not know, what it would take to settle it.
3. **Do not hide behind them**: a page of precautions is not honesty, it is fear. One precise limitation ("the long-term value of the customers attracted by the promotion is not counted") is worth more than ten vague ones ("the results should be interpreted with caution").

For the promotions, this three-step formula gives a paragraph of limitations that the owner can use.

| What we know | What we do not know | What it would take to settle it |
|---|---|---|
| On comparable days, promotions add about 19% more orders (14% to 25%). | Whether the customers attracted come back afterward: their long-term value is not counted. | Follow the customers gained during promotions for twelve months (cohorts, Volume III, chapter 4). |
| Each order earns \$24 versus \$32, discounts included. | Whether some of the purchases are simply **brought forward**: sales after the promotions are not studied. | Compare the weeks that follow the promotions with a baseline. |
| Even at the high end of the effect, margin falls. | Whether the estimated effect is biased: the analysis is not an experiment. | Test the next edition on half of the days, drawn at random. |

The last cell describes a test on **days**: half of the days of the edition with the promotion, half without, which measures the effect of the promotion itself. Chapter 5 (section 5.2) proposes another test, on **products**: a smaller discount on half of them, drawn at random, which measures the effect of the **depth** of the discount. Both are valid; choose according to the question the owner wants to settle.

Words change the message. "The effect may be different" says nothing; "the estimated effect is 19%, and we cannot rule out that it is 14% or 25%" says precisely what we do not know.

> ✅ **Key takeaways.** A useful limitation is **precise**, **stated once**, and followed by **what we would do to remove it**. It gives the reader a way to act, not only a reason to doubt.

### 4.2.6 Proofreading: a checklist and a tool

Before sending, we proofread with a list, not with an impression. Here are the checks that catch most problems.

| Check | Question |
|---|---|
| **Answer** | Does the answer appear in the first three lines? |
| **Decision** | Does the reader know what they are asked to decide, and by when? |
| **Titles** | Do the figure titles, read on their own, tell the story? |
| **Numbers** | Does every number come from a calculation, with the right unit and the right precision? |
| **Comparisons** | Is every number compared with something? |
| **Uncertainty** | Do the estimates have their intervals, or are they said to be approximate? |
| **Limitations** | Are the limitations that could change the conclusion stated? |
| **Jargon** | Does a nontechnical reader understand every sentence of the summary? |
| **Length** | Does the summary fit in half a page? |
| **Reproduction** | Can a colleague trace every number from the appendix? |

Some checks can be automated. The one on **numbers** is the most valuable: it compares the numbers written in the text with those the code computed, and flags the orphans. Let us take a draft into which a mistake has slipped.

```python
draft = ("Promotions add about 22% more orders and lose $18,000 of margin over 153 days. "
         "Each order earns $24 versus $32. We would need 36% more orders to break even.")
allowed = [a["e"] * 100, a["e_low"] * 100, a["e_high"] * 100, -a["inc"],
           a["days"], a["mo_promo"], a["mo_reg"], a["tipping"] * 100]
print("numbers without a source:", O.check_numbers(draft, allowed))
```
<!--output-->
```text
numbers without a source: [22.0]
```

The "22%" is flagged: it matches no computed value (the effect is 19%, and its high end 25%). We have caught a copying mistake that no quick read would have noticed. The check accepts the roundings of a computed number ("\$18,000" for 17,884, "\$24" for 23.62) but not a value that is the rounding of none of them. It does not say whether the text is **true**, only whether it is **sourced**; that is already a lot.

> ⚠️ **Pitfall.** A number that passes the check can be misused (a low end presented as the estimate, for example). And a number spelled out in words ("one in four", "twice as many") is not checked at all. The tool rules out copying mistakes, not mistakes in reasoning.

### 4.2.7 A reproducible report

The surest way to avoid copying mistakes is to **never copy**: the text of the report is produced by the same code as the numbers. We write a sentence with blanks, and the code fills them in.

```python
summary = (f"Promotions lose about {O.usd(sig(-a['inc'], 2))} of margin over {a['days']} days: "
           f"they add {O.fmt(a['e'] * 100, 0)}% more orders, "
           f"but each order earns {O.usd(a['mo_promo'])} instead of {O.usd(a['mo_reg'])}. "
           f"We would need {O.fmt(a['tipping'] * 100, 0)}% more orders to break even.")
print(summary)
print("numbers without a source:", O.check_numbers(summary, allowed))
```
<!--output-->
```text
Promotions lose about $18,000 of margin over 153 days: they add 19% more orders, but each order earns $24 instead of $32. We would need 36% more orders to break even.
numbers without a source: []
```

If the data or the method change, **the text changes with them**, and the check on the numbers keeps passing. This is the principle of any reproducible report, whether it is written with a notebook (Jupyter), a document with embedded code (Quarto, R Markdown), or a simple script that fills in a template.

Four habits complete the setup.

1. **A single command** to rebuild the report from the raw data.
2. **The date, the code version, and the identity of the data** written on the report (a fingerprint of the file is enough, as in Volume II).
3. **Random seeds fixed** whenever a simulation is involved.
4. **The report and its code kept together**, in a versioned repository, with the decisions made about the method.

```python
import hashlib
content = open(os.path.join(D, "daily_activity.csv"), "rb").read()
fingerprint = hashlib.sha256(content).hexdigest()[:12]
print("report produced on 2025-12-31 from daily_activity.csv, fingerprint", fingerprint)
```
<!--output-->
```text
report produced on 2025-12-31 from daily_activity.csv, fingerprint 80aa9da40143
```

> 🧭 **In practice.** A report that cannot be rebuilt in six months is not a report: it is a snapshot. If your reader asks "what if we took out December?", you should be able to answer in ten minutes, not in two days.

> 📒 **Practice.** Workbook, chapter 4: applications 4.3 and 4.4, exercises 4.5 to 4.8.


## 4.3 ➕ Going further: executive summaries, one-pagers, and presentations

The full report is a reference document; most decisions are made with **less**: five lines in an email, one printed page, ten minutes in front of a team. This section shows how to cut down without betraying the content, with the same analysis (the promotions) as a common thread.

### 4.3.1 The five-line executive summary

When you only have five lines, each one must play a part. Here is a reliable structure, taken from the pyramid:

| Line | Role | For the promotions |
|---|---|---|
| 1. **Context** | what the reader already knows | The shop runs three promotions a year (153 days). |
| 2. **Finding** | the answer | They add orders but lose margin. |
| 3. **Why** | the number that explains it | Each order earns \$8 less; the gain in volume does not make up for it. |
| 4. **Recommendation** | what we propose | Cut the discount and test the next promotion on some of the days. |
| 5. **Decision requested** | what we expect from the reader, and by when | Approval of the test by November 15. |

We can produce these lines from the computed numbers, which guarantees that they agree with the report.

```python
five = [f"Context: the shop runs three promotions a year, "
        f"that is, {a['days']} days in three years.",
        f"Finding: they add {O.fmt(a['e'] * 100, 0)}% more orders "
        f"but lose about {O.usd(sig(-a['inc'], 2))} of margin.",
        f"Why: each order earns {O.usd(a['mo_promo'])} instead of {O.usd(a['mo_reg'])}; "
        f"it would take {O.fmt(a['tipping'] * 100, 0)}% more orders.",
        "Recommendation: cut the discount and test the next promotion on some of the days.",
        "Decision requested: approval of the test by November 15."]
print("\n".join(five))
```
<!--output-->
```text
Context: the shop runs three promotions a year, that is, 153 days in three years.
Finding: they add 19% more orders but lose about $18,000 of margin.
Why: each order earns $24 instead of $32; it would take 36% more orders.
Recommendation: cut the discount and test the next promotion on some of the days.
Decision requested: approval of the test by November 15.
```

One last check: does the text fit in an email window, and does every number have a source?

```python
text = " ".join(five)
print(O.readability(text))
print("numbers without a source:", O.check_numbers(text, allowed + [15]))
```
<!--output-->
```text
{'sentences': 5, 'words': 64, 'words_per_sentence': 12.8, 'technical_terms': 0, 'numbers': 7}
numbers without a source: []
```

> 🧭 **In practice: the email subject line is the first summary.** "Promotions: \$18,000 of margin lost, test proposed, decision by November 15" says more than "Promotion analysis". Readers who do not open the message already know the essentials.

### 4.3.2 The single page

The **one-page** note is one of the most powerful formats, and one of the hardest: the constraint forces you to choose. It follows an almost universal template.


![A one-page note (drawn mock-up): the title states the message, the recommendation is at the top in a box, three numbers to remember, one figure that proves the title, and the limitations at the bottom of the page.](figures/ch04-one-pager.png)

The layout reads from top to bottom, in order of importance, and follows these rules.

1. **The title is a conclusion.** "Promotions: selling more, earning less."
2. **The recommendation is at the top**, in a box: a reader who stops there already has the essentials.
3. **Three numbers, not ten.** Each with its comparison. Beyond that, the reader remembers none of them.
4. **A single figure**, which proves the title. If two figures are needed, the note has two messages.
5. **The limitations at the bottom of the page**, brief, mentioning what is not measured.
6. **No jargon**, no detail on the method: a pointer to the full report is enough.

How do you make one? The tool hardly matters, as long as the page is **reproducible**: a word processor or document editor (Word, LibreOffice Writer) for a one-time document; an HTML or Markdown template converted to PDF for a recurring document (section 4.4); or a composed figure, like the one above, for a very short note. Whatever the tool, **keep the source** (the table and the code that produced the numbers).

> 💡 **Intuition.** The one-page constraint is an **exercise in deciding**: for each element, "if I remove it, does the reader change their conclusion?" Whatever changes nothing goes, and the note is stronger for it.

### 4.3.3 The eight-slide presentation

For a ten-minute meeting, count **one to two minutes per slide**, that is, seven or eight slides plus the appendices. The story of section 4.1 carries over almost directly.


![Eight slides for ten minutes (drawn mock-up). Each title is a conclusion; the figures prove, the bullets sum up, and the method is in the appendix.](figures/ch04-slides.png)

| Slide | Content | Time |
|---|---|---|
| 1 | **Headline title** and the decision expected | 30 s |
| 2 | The obvious number, which misleads (tension) | 1 min |
| 3 | The real effect, with its interval | 1 min 30 s |
| 4 | The cost: why each order earns less | 1 min 30 s |
| 5 | The result: \$18 thousand of margin lost | 1 min |
| 6 | Robustness: even in the best case, margin falls | 1 min |
| 7 | **The recommendation**: what we do, who, when | 2 min |
| 8 | Appendix: method and limitations (**not presented**, for questions) | |

Some practical rules:

- **one message per slide**, stated in the title (the rule of 4.1.4);
- **three bullets at most**, each under ten words; if a slide needs a long explanation, it belongs in the report;
- **the figure fills the space**: one readable figure is worth more than three bullets;
- **do not read the slide's text aloud**: the audience reads faster than you speak;
- **the speaker notes** hold what you say in addition, not what you display;
- **the recommendation comes second to last**, never buried: the last slide of the presentation is usually the one for questions and appendices.

The common presentation programs (PowerPoint, Keynote, LibreOffice Impress, Google Slides) are all suitable; what counts is **command of the template** (one grid, two fonts, one palette), not the tool. For recurring presentations whose numbers change, you can also write the slides as text and produce them with a tool such as Marp or Quarto. Here is what the beginning of a presentation looks like in Marp, not run here.

```markdown
---
marp: true
---
# Promotions: selling more, earning less
Decision expected: approve a test of the next edition by November 15

---
# On comparable days, promotions add 19% more orders
![w:700](figures/ch04-story-2-effect.png)
```

> ⚠️ **Pitfall: the slide that doubles as a document.** A slide sent by email without a presentation must make sense on its own; a slide on a screen must be understood in five seconds. These two demands are incompatible: choose, or make two documents (the one-page note is the right one to send).

### 4.3.4 Anticipating questions

A presentation is often won or lost in the **questions**. The most frequent ones can be prepared, with numbers already computed, on a sheet of paper or an appendix slide.

| Likely question | Prepared answer |
|---|---|
| "What if the effect were stronger than you say?" | Even at the high end of the interval (+25%), margin falls by \$11 thousand. |
| "Did you count the advertising?" | On promotion days, advertising spend is higher by about \$7 thousand in total: the loss rises to \$25 thousand. |
| "How many more orders would it take?" | Over 35%: nearly twice the estimated effect. |
| "What if we halved the discount?" | See below: if the effect on orders held, margin would turn positive again once the discount was cut by about 40%. That is an assumption, hence the test. |
| "What about the customers it attracts?" | Not measured: it is the first limitation in the report. |

The fourth answer is a **scenario**, not a result: we make an assumption (the effect on orders stays the same with a smaller discount) and look at what it implies. We calculate it without presenting it as a forecast.

```python
N, gap = a["n_orders"], a["mo_reg"] - a["mo_promo"]
without = N / (1 + a["e"]) * a["mo_reg"]
for share in (1.0, 0.75, 0.5, 0.25):
    margin = N * (a["mo_reg"] - gap * share)
    print(f"discount at {share * 100:3.0f}% of the current one: "
          f"margin {O.usd(margin / 1000)} thousand, "
          f"increment {O.usd((margin - without) / 1000, 0, True)} thousand")
```
<!--output-->
```text
discount at 100% of the current one: margin $128 thousand, increment −$18 thousand
discount at  75% of the current one: margin $139 thousand, increment −$6 thousand
discount at  50% of the current one: margin $151 thousand, increment +$5 thousand
discount at  25% of the current one: margin $162 thousand, increment +$17 thousand
```

The output shows that the **break-even point** is at around 60% of the current discount (that is, a discount cut by about 40%), and it must be read with the assumption that makes it possible: the smaller the discount, the less likely the effect on orders is to stay at 19%. This is precisely what the proposed test will measure.

> ✅ **Key takeaways.** Preparing for questions means **continuing the analysis after the report**. Each answer has a status: a result (drawn from the data), a scenario (a named assumption), or an unknown (to be admitted frankly). Not confusing them is half of honesty.

### 4.3.5 Choosing the format for the reader and the moment

The same analysis takes a different form depending on who reads it, and when.

| Reader and moment | Format | Length |
|---|---|---|
| The owner, between two appointments | five-line email | 100 words |
| The owner, before a decision | one-page note | 1 page + report attached |
| The team, in a meeting | presentation | 7 to 8 slides + appendices |
| A fellow analyst taking over | full report and notebook | as long as necessary |
| A future reader (archives) | full dated report, with the fingerprint of the data | same |

Chapter 5 returns to **knowing your audience**: how to gather their needs, adapt the level of detail, and prepare the oral presentation. Let us remember here that **the same content changes form with the situation**, and that the analyst's job is to have the three short forms ready.

> 📒 **Practice.** Workbook, chapter 4: application 4.5, exercises 4.9 and 4.10.


## 4.4 ➕ Going further: automated recurring reports

Every Monday, the owner wants the same numbers for the past week. Calculating them by hand takes an hour, invites copying mistakes, and nobody feels like doing it on the forty-seventh Monday. This section shows how to **have a program produce the report**, while watching out for two dangers: an automatic report that **sends out errors without warning**, and generated text that **describes chance as if it were an event**.

### 4.4.1 When to automate, and when not to

Automating costs time (writing, testing, maintaining) and pays off only if certain conditions are met.

| Condition | Why |
|---|---|
| The report is **recurring** (weekly, monthly) | the gain repeats, the cost is paid once |
| The **definitions are stable** and written down | a program does not understand that we have changed our minds |
| The **format is stable** | we do not spend our time patching the program |
| The **data arrive clean** (Volume II) | a program quickly passes on the errors of a dirty source |
| **Someone is responsible** for it | a program without an owner breaks in silence |

If one of them is missing, start with a notebook that you rerun by hand: it is already a reproducible report (section 4.2.7). Automation comes when the notebook no longer changes.

> ⚠️ **Pitfall: automating an analysis you do not yet understand.** An automated report freezes choices of method. If those choices are not settled, you automate mistakes, and you give them the authority of the machine as a bonus.

### 4.4.2 The weekly report

Our weekly report fits on one page: the five indicators the owner follows (revenue, orders, average order value, margin, on-time deliveries), each compared with the **previous week** and with the **same week last year**, a one-sentence summary, and the ordinary variation at the bottom of the page. The shop's weeks run from Monday to Sunday. The whole chain is in one function: load the data, calculate, write.

```python
md, k, noise = O.report_md(d, "2025-11-10")
lines = [l for l in md.splitlines() if l.strip()]
print("\n".join(lines))
```
<!--output-->
```text
# Weekly report: Monday, November 10, 2025, to Sunday, November 16, 2025
**In one sentence.** Revenue of $31,312: no unusual change from the same week last year (+14.6%, within the ordinary variation of ±21%).
| Indicator | This week | Previous week | Same week last year |
|---|---:|---:|---:|
| Revenue ($) | 31,312 | 30,240 | 27,320 |
| Orders | 332 | 312 | 286 |
| Average order value ($) | 94.3 | 96.9 | 95.5 |
| Gross margin before tax ($) | 10,216 | 9,815 | 8,583 |
| On-time deliveries (%) | 77.7 | 77.6 | 80.9 |
**Reading the result.** Week-over-week revenue: no unusual change from the previous week (+3.5%, within the ordinary variation of ±20%).
*Ordinary variation = 1.5 times the standard deviation of the last 26 changes: ±20% from week to week, ±21% from year to year.*
```


We can turn it into a document that anyone can read: here, the Markdown is converted into an HTML page (with the free tool pandoc) and opened in a browser.

![The weekly report for the week of November 10, 2025, produced by the program: one sentence, a table of five indicators, and the ordinary variation at the bottom of the page. Real screenshot of an HTML page generated locally.](figures/ch04-weekly-report.png)

The conversion takes one command, which can also be launched from a program.

```bash
pandoc report.md --from gfm --to html --standalone --output report.html
```

### 4.4.3 Text that knows when to keep quiet

The delicate part of an automatic report is the **sentence**: "revenue is up 3.5%". A naive program writes it every week, for any change at all, and readers learn to stop reading: what they are told changes every week without ever meaning anything.

Recall the principle (Volume III, chapter 6): a change is a signal only if it **goes beyond the ordinary variation**. Our generator applies a simple rule: it comments on a change only if it exceeds **one and a half times** the standard deviation of past changes (the last 26 weeks); otherwise, the sentence says "no unusual change" and gives the number in parentheses. It does not say "stable": +14.6% is not nothing, it is only too little to stand out from the usual ups and downs. Let us compare the two generators over the 51 complete weeks of 2025.

```python
res = []
for monday in pd.date_range("2025-01-06", "2025-12-22", freq="7D"):
    s = O.week_kpis(d, monday)
    v = s["cur"]["revenue"] / s["year"]["revenue"] - 1
    res.append((monday.date(), v, abs(v) >= 1.5 * O.weekly_noise(d, monday, yearly=True)))
r = pd.DataFrame(res, columns=["monday", "change", "commented"])
print("weeks:", len(r), "| commented on by the naive generator:", len(r),
      "| by the cautious generator:", int(r["commented"].sum()))
print(f"median yearly change: {r['change'].median() * 100:+.1f}% | "
      f"range: {O.fmt(r['change'].min() * 100, 0, True)}% to {O.fmt(r['change'].max() * 100, 0, True)}%")
```
<!--output-->
```text
weeks: 51 | commented on by the naive generator: 51 | by the cautious generator: 10
median yearly change: +12.0% | range: −14% to +44%
```

Over 51 weeks, the naive generator would have issued 51 comments, the cautious one **ten**. Here are its two sentences, for an ordinary week and then for a week worth examining.

```python
for monday in ("2025-11-10", "2025-12-01"):
    sentence = O.report_md(d, monday)[0].splitlines()[2]
    print(monday + ":", sentence.replace("**In one sentence.** ", ""))
```
<!--output-->
```text
2025-11-10: Revenue of $31,312: no unusual change from the same week last year (+14.6%, within the ordinary variation of ±21%).
2025-12-01: Revenue of $46,088: up 29.3% from the same week last year (beyond the ordinary variation of ±20%).
```

Two remarks on these results, which show the limits of a text generator.

1. **The ten weeks flagged are all up**, while the median yearly change over the 51 weeks is +12%: the shop grows from one year to the next, so the baseline "same week last year" is on average lower. A finer version would remove this overall growth (exercise 4.11). Even so, the report now says **few things, and mostly the right ones**.
2. **The text says what happened, never why.** The week of December 1 is flagged (+29%), but the program cannot explain it. A reader will think of the late-November promotion; yet last year too, it ended on November 30, just before the week used as the baseline: so that is not the reason. The explanation is left to the reader or to the analyst, who can add a two-line comment. A good setup therefore combines **automatic numbers and a human word when something is flagged**.

> 💡 **Intuition.** An automatic report that comments on everything is a report people stop reading. A report that **keeps quiet** when there is nothing to say makes every sentence count.

The text here covers only revenue, but the table shows something else: in the week of December 1, on-time deliveries fall to 46%, versus 78% the week before. An attentive reader gets worried. The "Same week last year" column is reassuring: last year, it was 40%. The table **gives the context** that the text leaves out, which is why it matters to keep the comparison with the previous year next to each indicator.


### 4.4.4 Checks before sending

A manual report has a safeguard: the person who prepares it sees when something is off ("hold on, Tuesday is missing"). An automatic report has **none**, except those we give it. Before sending, the program checks that the data are complete, fresh, and consistent; at the slightest doubt, it **does not send**, and it raises the alarm.

```python
for name, ok in O.checks_before_sending(d, "2025-11-10").items():
    print("OK    " if ok else "FAILED", name)
```
<!--output-->
```text
OK     seven days present
OK     latest date in the data covers the week
OK     daily file revenue = order lines revenue (within $1)
OK     daily file orders = distinct orders
OK     no missing value in the week
```

Let us put these checks to the test by damaging the data: a day missing from the daily file, then a file that stops too early.

```python
def send(d, monday):
    failures = [name for name, ok in O.checks_before_sending(d, monday).items() if not ok]
    if failures:
        raise RuntimeError("report NOT sent, failed checks: " + "; ".join(failures))
    return "report sent"

j = d["days"]
cases = {"intact data": d,
         "one missing day": {**d, "days": j[j["date"] != "2025-11-12"]},
         "file stopped on November 14": {**d, "days": j[j["date"] <= "2025-11-14"]}}
for name, dd in cases.items():
    try:
        print(name, "→", send(dd, "2025-11-10"))
    except RuntimeError as e:
        print(name, "→", e)
```
<!--output-->
```text
intact data → report sent
one missing day → report NOT sent, failed checks: seven days present; daily file revenue = order lines revenue (within $1); daily file orders = distinct orders
file stopped on November 14 → report NOT sent, failed checks: seven days present; latest date in the data covers the week; daily file revenue = order lines revenue (within $1); daily file orders = distinct orders
```

With the damaged data, the program refuses to send and says why. A single missing day makes three checks fail at once: it is the **accumulation** of different checks (completeness, freshness, matching totals) that makes the error hard to miss.

> 🧭 **In practice: some useful checks.** All seven days of the week are present; the latest date in the data covers the week; the totals of two sources match (revenue in the daily file and in the order lines); there are no missing values; no number changes by more than a factor of ten (probably a unit error). The same ideas are developed in Volume II, chapter 3.

### 4.4.5 Parameterized notebooks

A simple way to automate is to write a **notebook** whose first cell contains the parameters (here, the Monday of the week), then to run it for each value. Specialized tools (papermill, Quarto) do this; the mechanics are in any case available through the libraries `nbformat` and `nbclient`, which we use here on a notebook built on the fly.

```python
import nbformat, nbclient
def run(start):
    nb = nbformat.v4.new_notebook()
    code = ("import sys, os; sys.path.insert(0, 'build'); import tools_ch04 as O\n"
            "d = O.load(os.environ['DATA'])\n"
            "print(O.report_md(d, start)[0].splitlines()[2])")
    nb.cells = [nbformat.v4.new_code_cell(f'start = "{start}"'), nbformat.v4.new_code_cell(code)]
    nbclient.NotebookClient(nb, timeout=120, resources={"metadata": {"path": "."}}).execute()
    return nb.cells[1].outputs[0].text.strip().replace("**In one sentence.** ", "")
for monday in ("2025-11-10", "2025-12-01"):
    print(monday + ":", run(monday))
```
<!--output-->
```text
2025-11-10: Revenue of $31,312: no unusual change from the same week last year (+14.6%, within the ordinary variation of ±21%).
2025-12-01: Revenue of $46,088: up 29.3% from the same week last year (beyond the ordinary variation of ±20%).
```

The notebook produces the same text as the direct function: that is the point. Its advantage is that it **keeps the outputs** (figures, tables) and can be turned into an HTML page or a PDF; its drawback is that it is harder to test than a function. In practice, we choose **a tested function** for the calculation, and a notebook (or a template) for the formatting.

### 4.4.6 Scheduling the run

A program that must run every Monday at seven o'clock is not launched by a person. On Linux, this is the job of **cron** (or of a systemd timer); there are equivalents on Windows (Task Scheduler) and in data tools (the schedulers of business intelligence platforms, the scheduled jobs of a code repository). The principle is the same: one line that says **when** and **what**.

```bash
# crontab -e: every Monday at 7:00 a.m., produce the report and keep a record of the run
0 7 * * 1  cd /srv/reports && ./make_report.sh >> run.log 2>&1
```

The script itself must behave properly: stop at the first error, never send a report if a check fails, and **say so** when it fails.

```bash
#!/usr/bin/env bash
set -euo pipefail                         # stop at the first error
# the Monday of the last complete week, whatever day we rerun the script
monday=$(date -d "last sunday - 6 days" +%F)
python make_report.py --monday "$monday" --output "reports/$monday.html"
python send.py "reports/$monday.html"     # reached only if the checks passed
echo "$(date -Is) report $monday sent"
```

That leaves the opposite problem: a program that **crashes in silence** is worse than a program that does not exist, because nobody knows they should look at it. Two safeguards.

1. **Warn on failure**: the scheduler or the script sends a message to the person in charge when it ends badly.
2. **Warn on silence**: a "heartbeat check" verifies every Monday that the report did arrive; its absence is itself an alert.

Here is what to expect over the life of such a report.

| What can go wrong | Safeguard |
|---|---|
| The data arrive late | freshness check, retry later, alert |
| A source changes format | checks on columns and totals (Volume II) |
| The definition of an indicator changes | versioned KPI sheet; the program reads the sheet |
| Sending fails | log, alert to the person in charge |
| The generated text becomes absurd | cautious rules (4.4.3), quarterly review |
| The person in charge leaves | documentation, named owner, shared repository |
| Nobody reads it anymore | a question to the owner: "is this report still useful to you?" |

### 4.4.7 What an automatic report does not replace

An automatic report gives **the week's numbers**; it gives neither the decision nor the analysis of a new problem. Three habits keep it from becoming a blind routine.

1. **A field for a human comment**, optional, filled in when a change is flagged: "week of December 1: the late-November promotion explains nothing (same dates last year); cause under review".
2. **A quarterly review**: are the indicators still the right ones, the thresholds still fair, the layout still clear?
3. **A way to say "stop"**: any reader must be able to ask for a report to end, change, or be extended.

> ✅ **Key takeaways.** Automating a report means **writing its rules once and for all**: which numbers, which comparison, which threshold for commenting, which checks before sending. The rules are the real deliverable; the run is only a repetition.

> 📒 **Practice.** Workbook, chapter 4: application 4.6, exercises 4.11 and 4.12.


## Chapter 4 summary


You can now:

- **tell the logbook from the story**: the first follows the order of the work and speaks to the person who checks, the second follows the order of the reader's need and speaks to the person who decides;
- **structure a story in four parts** (context, tension, evidence, resolution), **start with the answer** (Minto's pyramid), and **give one message per figure** with a title that concludes;
- **tell the promotion analysis in four figures and a storyboard**: the obvious number (+7.8% orders, flat revenue), the real effect (+19%, interval from 14% to 25%), the cost (\$24 of margin per order instead of \$32, that is, \$18 thousand lost over 153 days), the tipping point (+36% orders), then the recommendation;
- **sort what goes into the story and what goes into the appendix** (the question to ask: "if I remove it, does the reader change their conclusion?");
- **recognize a dishonest story**: cherry-picking (+71% orders between October and December 2024, but +12% from December to December), implied causality, uncertainty removed, a chart that exaggerates; and **choose your verbs** according to what is established;
- **structure a report in eight parts** and **write for a busy reader** (short sentences, active verbs, one term for one thing, jargon translated, the answer at word 2 and not at word 91);
- **write numbers**: round to the precision you have, name the unit, compare, tell percent from points, follow your readers' conventions;
- **state uncertainty and limitations** without losing the reader (what we know, what we do not know, what it would take to settle it);
- **proofread with a checklist and a tool** that compares the numbers in the text with the computed numbers, and **let the code produce the text** so that the two cannot diverge;
- ➕ **cut down without betraying**: five-line summary, one-page note, eight-slide presentation, anticipated questions (even at the high end of the effect, \$11 thousand lost; with advertising, \$25 thousand);
- ➕ **automate a recurring report** with text that keeps quiet when the change stays within the ordinary (10 weeks commented on out of 51 instead of 51), **checks before sending** that block a report built on damaged data, a parameterized notebook, and a schedule that warns you when it fails.

The following table sums up what we measured in this chapter.

| Question | Result |
|---|---|
| Effect of promotions on orders (raw, then on comparable days) | +7.8%, then +19% (interval from 14% to 25%) |
| Margin per order, outside and during promotions | \$32 and \$24 (−26%) |
| Margin increment of the 153 promotion days | −\$18 thousand (−\$11 thousand at the high end of the effect, −\$25 thousand with advertising) |
| Effect needed not to lose margin | +36% orders |
| Rise from October to December 2024, then December versus December | +71%, then +12% |
| "Story" summary versus "logbook" summary | 62 words versus 99, 0 technical terms versus 5, answer at word 2 versus word 91 |
| Weeks of 2025 flagged by the automatic report | 10 out of 51 (all up) |

The thread running through the chapter fits in one sentence: **an analysis is worth only what its reader understands and does with it**, and this can be prepared: we choose what we show, in the order the reader needs it, with numbers that can be traced. Three habits to remember:

> 🧭 **In practice: three habits.**
> 1. **The answer first, the evidence next, the detail in the appendix.** Each level of the document must make sense on its own.
> 2. **Never a number copied by hand.** The text is produced by the code, or checked against it.
> 3. **An automatic report must know when to keep quiet and when to stop.** Keep quiet when the change is ordinary, stop when the data are doubtful.

> ⚠️ **An honest reminder.** The data are **simulated**: the "built-in truth" (+18% orders) is known only because we wrote the simulator. In real life, the effect of promotions is **estimated**, and the analysis is not an experiment: this is exactly what section 4.2.5 teaches you to say. The mock-ups of pages and slides are drawn; no presentation software was run.

Chapter 5 deals with **presenting to decision makers**: understanding your audience, gathering their needs, presenting results and recommendations. There you will find again, from the angle of speaking and relationships, what this chapter set out from the angle of writing.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.6 (arc and storyboard, titles and figures, checking the numbers, reproducible report, one-page note, automatic report) and exercises 4.1 to 4.12.


---

# Chapter 5: Presenting to Nontechnical Audiences

> "What we found matters less than what the other person understood and decided."


One Tuesday morning, the owner puts their head around your office door. "The management meeting is **Thursday of next week**. I have put the promotions on the agenda. **You have ten minutes.** The logistics manager will be there, the accountant, and the representative of the bank that handles our account. Tell them what you found, and tell them what we should do."

You have done the hardest part: the analysis is finished, checked by several methods, and you are proud of it. It fills forty pages of results, with a regression, a margin counterfactual, a simulation, and a tipping point. And this is where many analysts **lose** what they have gained: they present **what they did** instead of what **the other person should take away**, they talk about the method when they are asked for a decision, or they mumble "there is some uncertainty" when people expect "here is what to do, and here is the margin of error".

This chapter contains almost no calculation: it is about **speaking**, **listening**, and **preparing**. The first two sections follow your week of preparation; the last two, which are optional, look upstream (understanding what you are being asked) and more widely (negotiating, collaborating, staying honest).

## The path through this chapter

- **5.1 Know your audience.** Who is in the room, what each person knows, wants, and fears; how to say **the same result** to three different people; how to translate jargon into plain sentences; how to make your material readable (color blindness, projection); what changes when you present remotely.
- **5.2 Presenting results and recommendations.** A ten-minute presentation: the **answer first**, three pieces of evidence, a recommendation that can be carried out, the decision you are asking for; how to talk about **uncertainty** without losing the room; how to handle questions, objections, the unwelcome number, and the mistake discovered during the meeting; the five-line meeting recap.
- **5.3 ➕ Gathering requirements, stakeholder interviews, framing the business question.** From "I want a dashboard" to a question you can test; the structured interview; the scoping sheet.
- **5.4 ➕ Cross-cutting skills.** Telling a story, negotiating (saying no without closing the door), collaborating with business teams, handling a disagreement over a number, professional ethics, feedback, career development.

> 💡 **Intuition.** Presenting is **translating**: from your language (the method, the uncertainty, the assumptions) into the other person's (the decision, the risk, the money, the time). A good translation loses nothing important, but it keeps only what is needed to decide.

## The chapter's data

This chapter does not produce a new analysis: it **presents** those of the previous volumes. The numbers used as examples come from the simulated shop (Volume III): the effect of promotions on orders and on margin (Volume III, volume project), late deliveries by carrier and by month (Volume III, chapter 11), website conversion by source (Volume III, chapter 10), and the 2025 budget (Volume III, chapter 7). Everything is **simulated**; the built-in truth is that of Volume III's generators. Every number quoted is recomputed by a block that is run, often a hidden one.

The "promotions" are the three the shop runs every year: the winter sales, the summer sales, and Black Friday week. The data cover three years, 2023 to 2025, that is nine promotions and 153 days.

In the dialogues and scenarios, people are referred to **by their role** (the owner, the logistics manager, the accountant, the lender, who is the bank's representative): no name and no real company appears.


## 5.1 Know your audience

Before you prepare a single slide, you need to know **who** you are talking to. The same analysis is not presented in the same way to the owner, to the logistics manager, or to a banker, because they do not decide the same things, do not speak the same language, and do not fear the same mistakes. This section gives a simple method: ask yourself three questions, prepare **one sentence per person**, translate the jargon, and take care of readability.

### 5.1.1 Who is in the room?

In almost every meeting you find four roles. One person can hold two of them, but it helps to tell them apart.

![Four roles in a room: the decision maker wants a decision and an order of magnitude, the expert the method and its limits, the user what changes in their work, the skeptic what could be wrong. Diagram drawn with matplotlib.](figures/ch05-room.png)

The following table spells out, for each role, what the person knows, expects, and fears. It fits Thursday's meeting: the owner decides, the logistics manager will use the results, the accountant is the expert on the numbers, and the bank's representative is the skeptic.

| Role | What they know | What they expect | What they fear |
|---|---|---|---|
| **Decision maker** (the owner) | the business, not statistics | an answer, an order of magnitude, an action to decide on | deciding on a shaky number |
| **Expert** (the accountant) | the company's numbers, sometimes the method | the definitions, the sources, agreement with their own numbers | a number that contradicts their books with no explanation |
| **User** (the logistics manager) | their day-to-day operations | what it changes for them, starting tomorrow | an instruction that is unrealistic or has no numbers |
| **Skeptic** (the bank's representative) | few details, many other cases | evidence, how solid the result is, the risk | being sold a good result that does not hold up |

> ⚠️ **Pitfall.** Preparing the presentation **for yourself** (or for your best fellow analyst). You put in everything you learned, in the order in which you learned it. But the order of discovery is almost never the order of understanding.

### 5.1.2 Three questions before you prepare anything

Ask yourself, and ask the person who invites you, these three questions:

1. **Who decides, and what?** A presentation with no decision to make is only information; a presentation with a decision has a direction.
2. **What will the person do with your answer?** If the owner has to sign off on next year's promotion plan, you need a number on the margin and a recommendation; if the logistics manager is planning the staff, you need a number of orders per day.
3. **How much time, and what level of detail?** Ten minutes with questions leaves no room for a walk through a regression.

A short conversation with the owner, before you prepare, changes everything:

> **The analyst.** For Thursday, what exactly do you expect from me?
>
> **The owner.** I want to know whether I should run the promotions again the way we did this year.
>
> **The analyst.** And if the answer is "not the way they are", do you want an alternative or only the diagnosis?
>
> **The owner.** An alternative. But if I have to cut the discounts, I need to know by how much.
>
> **The analyst.** Understood. And the bank's representative, what do they expect?
>
> **The owner.** That I am not losing money on something I presented to them as a success.

In three minutes you have learned that the **decision** is "repeat or not, and with how deep a discount", that the room includes a **skeptic** with something at stake, and that the sensitive subject is the **margin**: the presentation will be built around that, not around the regression.

### 5.1.3 One result, three audiences

Here is the result of the promotion analysis, as the previous volumes give it: on comparable days, promotions add about **19%** more orders (plausible range: 14% to 25%), but the margin per order falls from **\$32.1** to **\$23.6** because of the discounts; in total, over three years, the margin of the promotion days is about **\$17,900** lower than it would have been without the promotions; it would have taken about **36%** more orders to lose nothing, and in 99% of the simulations the promotions lose margin.

That is a single result. Yet we say it in **three different ways**.

![The same result told to the owner (the margin lost), to the logistics manager (the rise in the number of orders), and to the lender (the share of negative simulations and the break-even point). Diagram drawn with matplotlib.](figures/ch05-three-audiences.png)

- **To the owner**: "Promotions sell more, but they do not earn more: in three years, they cost us about \$18,000 of margin. We need to rethink them." This is a **decision** and an **amount**.
- **To the logistics manager**: "On promotion days, orders go up by about 19%: plan for the staff and the parcels." This is an **operational consequence**; the margin does not matter for what they have to do.
- **To the lender**: "The effect of promotions on the margin is negative in 99% of the simulations; it would take 36% more orders not to lose money." This is a **measure of risk** and a **threshold**.

None of these sentences lies, and none is complete. The art lies in choosing **the one that answers the question the person is asking**, while keeping the others in reserve for the questions.


### 5.1.4 Jargon, translated

An analyst's jargon is a shortcut between peers; in front of a nontechnical audience, it is a wall. The following table offers **translations** that you can adapt. The general rule: say **what it means for the decision**, not the name of the method.

| Jargon | Plain sentence |
|---|---|
| "The p-value is 0.02." | "If promotions had no effect, we would see a gap this large in only about 2 cases out of 100: chance alone is a poor explanation." |
| "95% confidence interval from 14% to 25%." | "We are almost certain that the effect is between 14% and 25%; our best estimate is 19%." |
| "Correlation of 0.53." | "When advertising goes up, orders go up too, but mostly because both rise at the end of the year: this does not prove that advertising makes them rise." |
| "All else being equal." | "Comparing days in the same season, on the same day of the week." |
| "Regression." | "A calculation that separates the effect of each factor (promotion, season, weather), so that we do not credit promotions with what comes from the season." |
| "Standard deviation." | "The usual gap between one day and an average day." |
| "Median." | "The middle value: half of the orders are below it, half above." |
| "Significant." | "Clear enough that we do not put it down to chance" (and, separately: "large enough to matter?"). |
| "Counterfactual." | "What would have happened without the promotions; we cannot observe it, we estimate it." |
| "Cohort." | "The customers who joined us in the same month." |
| "Conversion rate of 4.8%." | "About 5 visits out of 100 end with an order." |
| "Seasonality." | "The same highs and lows that come back every year (the January slump, the December peak)." |
| "80% prediction interval." | "A range in which we expect sales to fall, 4 times out of 5." |

> 💡 **Intuition.** A good translation does not replace rigor, it **moves** it: instead of announcing the method, you stand behind the sentence. Keep the exact definition within reach (a slide in the appendix) for the expert who asks for it.

### 5.1.5 Number sense: points, percent, per thousand

The most frequent trap is not jargon, it is the **number** itself: a percentage without a base, a change without a starting point, a probability misread. A few rules.

**Points or percent?** Between email (8.7% conversion) and social media (2.2%), the gap is **6.5 percentage points**; in relative terms, email converts **four times as well**. Both sentences are exact, they do not say the same thing, and an audience that hears "6.5%" believes the difference is small.

**Small rates are best said "out of 100" or "out of 1,000".** An overall conversion rate of 4.78% is "about 48 orders per 1,000 visits", or "one visit in twenty-one". A late delivery rate of 26.6% is "about one parcel in four". The mind remembers **one in four** better than a percentage.

**Always give the basis for comparison.** "55.5% of the parcels are late" says nothing; "in December, more than one parcel in two is late, against a little over one in five the rest of the year" says **what changed**.

**Round, but in the right place.** A management presentation does not need \$17,884: "about \$18,000" is enough, and says in passing that the number is an estimate. On the other hand, do not mix different roundings in the same sentence.

**An order of magnitude is better than false precision.** "19.2%" promises a precision that the interval (from 13.5% to 25.1%) contradicts; "about a fifth" or "between 14% and 25%" is more honest.


### 5.1.6 Making your material readable: color blindness, contrast, projection

A result that people cannot **see** is a result they will not remember. Three practical constraints.

**Color blindness.** Up to about one man in twelve, depending on the population (and far fewer women), confuses certain colors, above all red and green, but also, depending on the case, orange, red, and olive green. This is how the book's palette behaves for three forms of color blindness.

![The five colors of the book's palette as seen with normal vision, then with protanopia, deuteranopia, and tritanopia (simulation). Diagram computed with matplotlib.](figures/ch05-color-blindness.png)

You can see that orange, red, and aqua move closer together in the first two forms: if your chart tells series apart by these colors alone, part of the room cannot tell them apart. **Remedy**: back up the color with a **direct label** (the name of the series written at the end of the line), a **shape**, or a **pattern**.

**Contrast.** Light text on a light background is hard to read, especially when projected. The **contrast ratio** between two colors (from 1 to 21) can be computed; the usual accessibility guidelines (WCAG 2.2, level AA) ask for at least 4.5 for body text, and 3 for large text (18 points, or 14 points in bold) and for graphical elements. For the book's palette on a white background:

```text
     color  on white
      blue       4.4
    orange       3.2
      aqua       2.8
    violet       8.6
       red       4.0
 text gray       7.9
muted gray       3.6
```

Blue (4.4) is just below the threshold for body text: keep it for titles, lines, and large labels. Orange and aqua (3.2 and 2.8) are **never** used to write small text on a white background; aqua even falls below 3, so an aqua line needs a label beside it. **Body text** is written in dark gray (7.9) or in black.

**Projection.** A room, a shared screen, and tired eyes: **18 points at least** for text, **24 or more** for titles; no more than **one idea per slide**; one figure per slide, with a **title that is a sentence** ("Promotions cost us \$18,000 of margin in three years", not "Margin, promotions, 2023-2025"). Print in black and white to check that it still reads without the color.

### 5.1.7 Presenting remotely

Video meetings change three things. Attention is more **fragile**: announce the outline and the length at the start, split your talk into three-minute blocks, ask a question halfway through. **Visual feedback** disappears: you no longer see the faces, so ask explicitly "is this clear so far?" and leave a silence. **Screen sharing** is deceptive: the quality varies, small fonts vanish, and a figure with ten elements becomes unreadable: cut, enlarge, and send the material **before** the meeting. Finally, plan a **second route** (the material sent by message) in case the picture or the sound drops.

> ✅ **Key takeaways.** Before you present, ask three questions (who decides, what will they do with the answer, how much time do we have); prepare **one sentence per person**; translate the jargon; always give a basis for comparison; check readability (colors backed up, contrast, 18 points at least).

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.3, exercises 5.1 to 5.4.


## 5.2 Presenting results and recommendations

You know who you are talking to; what remains is to build ten minutes that **serve** the decision. This section follows the preparation of Thursday's meeting: the order of ideas, the way to talk about uncertainty, the writing of a recommendation that can be carried out, then everything that happens **during** the meeting (questions, objections, bad news, a mistake discovered on the spot) and **after** it (the recap).

### 5.2.1 The answer first

In an analysis, you start from the data, test, and conclude. In a presentation, you **reverse** the order: you begin with the conclusion, then give the evidence, as in a newspaper article. The reason is simple: a person who has ten minutes and three other matters on their mind will not follow you to the end if the answer comes at the end.

Compare two openings for the same meeting:

> **The analyst's opening (order of discovery).** "I started by looking at the order data, I noticed a strong seasonality, so I built a regression model with month and day-of-week variables…"

> **The answer-first opening.** "As they stand, our promotions have cost us about \$18,000 of margin in three years. Here is why in three numbers, then what I propose."

The second hides nothing (the method is in the appendix), but it puts the decision at the center and **makes people want to hear the rest**. A good test: if your audience leaves after the first sentence, do they still have the answer?

> 💡 **Intuition.** The **title of each slide is a sentence that states the conclusion** of the slide, not its topic. "Margin, promotions, 2023-2025" is a topic; "Promotions cost us \$18,000 of margin in three years" is a conclusion. Reading only the titles, you should find the whole story.

### 5.2.2 Ten minutes, three pieces of evidence

Ten minutes are not divided up at random. Here is a proven plan, in seven blocks.

![A ten-minute presentation in seven blocks: answer (1 minute), three pieces of evidence (2 minutes each), proposed action (1.2 minutes), decision requested (1 minute), and next steps (0.8 minute). Diagram drawn with matplotlib.](figures/ch05-structure-10min.png)

This plan puts the questions after the ten minutes. If they have to fit **within** the ten minutes, cut each piece of evidence to a minute and a half (workbook, application 5.5).

For the promotions example, here is the **skeleton** you would present, with one sentence-title per block:

1. **Answer**: "As they stand, our promotions have cost us about \$18,000 of margin in three years."
2. **Evidence 1**: "On comparable days, promotions add about 19% more orders." *(the apparent success: we acknowledge it)*
3. **Evidence 2**: "But each order brings in over a quarter less margin." *(\$32.1 against \$23.6: the discounts)*
4. **Evidence 3**: "It would take 36% more orders to lose nothing, and the loss is confirmed in 99% of the simulations." *(the threshold and the robustness)*
5. **Proposed action**: "Reduce the depth of the discounts, narrow the promotion, test the next one."
6. **Decision requested**: "I am asking you to approve the test of the next promotion before November 15."
7. **Next steps**: "The test lasts the nine days of Black Friday week; I will give you the results two weeks after it ends."

Three ideas to remember. **Three pieces of evidence, not ten**: people remember three points, not seven; choose the three that answer the skeptic. **One idea per block**, each resting on **a single chart** that can be read in five seconds. And **an explicit request for a decision**: "for information" is a meeting phrase that leads nowhere.

Here is the **central evidence**, as you would show it on screen: two bars, one gap, one amount.

![The gross margin before tax of the 153 promotion days (\$128,000, actual) compared with the one they would have made without promotions (\$146,000, estimated): a loss of about \$18,000. Matplotlib chart.](figures/ch05-recommendation-chart.png)

The chart shows **only one** message, its title says it, the loss is marked in red, and the word "estimated" is an honest reminder that the counterfactual is not observed.


> ⚠️ **Pitfall.** Making the **method** your first piece of evidence. The method is not evidence for a decision maker; it is a **guarantee** that you keep in the appendix for the expert and the skeptic. Say "I compared days in the same season and on the same day of the week" in one sentence, not in one slide.

### 5.2.3 Talking about uncertainty without losing the room

Stating the uncertainty is a duty of honesty; stating it badly makes people think you know nothing. Two principles.

**Separate what you know from what you do not.** A useful phrase: "**we are sure of the direction, less sure of the size**". Here: promotions lose margin (the direction: 99% of the simulations), by an amount between \$3,400 and \$32,500 over the three years (the size: a wide range, which holds 90% of the simulations). That gives the audience enough to decide ("we should not repeat them as they are") without making them believe in an exact number.

**Choose the representation that suits the room.** The same effect of promotions on orders, shown in three ways:

![Three ways to show the effect of promotions on orders: a single number (19%), a range (from 14% to 25%), a range compared with the break-even point (36%). Matplotlib chart.](figures/ch05-uncertainty.png)

- **A single number** (19%) is clear but promises a precision we do not have.
- **A range** (from 14% to 25%) expresses caution without drowning people.
- **A range set against a threshold** (36%) is the most useful to a decision maker: it answers the real question, "is it enough?". Even the top of the range (25%) is far below the threshold: the conclusion does not depend on this uncertainty.

Some **phrasings** to avoid, and what to say instead:

| Avoid | Say |
|---|---|
| "There is some uncertainty." (vague, worrying) | "Our best estimate is 19%, and it is very probably between 14% and 25%." |
| "The result is significant." (jargon) | "The gap is clear enough that we do not put it down to chance." |
| "We cannot conclude anything." (overstated) | "We cannot tell whether it is +1% or +5%; we know it is less than 10%." |
| "It is 99% certain." (confuses the two) | "In 99 simulations out of 100, the result is a loss; the estimate is still uncertain about its size." |

Finally, **announce what you have not measured**: here, the long-term value of the customers acquired during the promotions. Say, too, that the promotion days were not drawn at random: the simulations count only the uncertainty we modeled. Honesty about the limits **strengthens** trust in the rest.


### 5.2.4 A recommendation that can be carried out

A recommendation such as "we should review our promotion policy" makes nobody do anything. A good recommendation answers **five questions**: **who** acts, **what** they do, **when**, **how much** (cost, expected effect), and **how we will know** whether it worked.

| Question | Answer for the promotions |
|---|---|
| **Who?** | The owner decides; the purchasing manager chooses the products; you measure. |
| **What?** | For the next promotion, a 10% discount instead of 20% on half of the products (drawn at random), 20% on the other half, to measure the real effect of the depth of the discount. |
| **When?** | Decision before November 15, for Black Friday; results two weeks after the promotion ends. |
| **How much?** | Cost of the experiment: a few sales lost on the products with the smaller discount; the risk is limited to half of the products. |
| **How will we know?** | Total margin and quantities sold, one group of products against the other, over the whole promotion; criterion set in advance: we keep the smaller discount if its total margin is not lower. |

This proposal is not arbitrary: it follows from the fact that **the effect of promotions was estimated without randomization** (by comparing days); an experiment will give firmer evidence. Its length can be worked out too: to detect +10% orders by comparing days, you need about 57 days per group (Volume III, section 2.5), which is long; by randomizing by **product** rather than by day, you get many more comparisons in a single promotion. One reservation to announce: some customers may switch from a product at −10% to a similar one at −20%, which exaggerates the gap between the two groups.


> ⚠️ **Pitfall.** A recommendation that **you** cannot carry out is not yours to impose. Say so: "this needs a decision from the owner", "this depends on the logistics manager". A recommendation without an owner is an opinion.

### 5.2.5 Questions and objections

Questions are **the most useful part** of the meeting: they show what the audience did not understand, or does not believe. Prepare for them as you prepare the presentation. Here are the most likely objections after the talk on promotions, with **model answers**.

| Objection | Model answer |
|---|---|
| "Promotions attract new customers who will come back." | "That is possible, and it is not measured here: my number only counts the margin of the promotion days. I can measure how many of the customers acquired during promotions buy again within six months." |
| "What if the effect on orders were stronger than you say?" | "Even at the top of the range (+25%), promotions still lose about \$11,000; it would take +36% to lose nothing." |
| "The accountant has a different number." | "I will check the definitions with them: before or with tax, discounts deducted or not, same period. I will come back to you tomorrow with the reconciliation." |
| "We have always run promotions." | "I am not saying stop, I am saying **change the depth** of the discount and test it; today, an order placed during a promotion brings in a quarter less margin than an ordinary one." |
| "I do not understand your method." | "I compared promotion days with days without a promotion **in the same season and on the same day of the week**, so as not to confuse the promotion with the season." |
| "Why not simply compare with last year?" | "Last year, the promotions fell on the same dates: comparing the two years measures the growth of the shop, not the effect of the promotions. I controlled for the trend and the season." |

Two rules. **A short answer** (two sentences), then stop: silence is a tool. And **"I don't know, I will check"** is a **professional** answer: "I don't know, I will check and get back to you tomorrow" is better than an improvisation you will have to correct. Write down the question, the date, and who asked it.

### 5.2.6 The unwelcome number

The owner believed the promotions were a success; the number says the opposite. A few principles.

- **Do not make it personal.** "Promotions lose margin" is about an **operation**, not about the owner's decision. Never write "you were wrong".
- **Acknowledge what is true in the other point of view.** Promotions **did** raise orders by 19%, as people believed: it is the margin that is the problem.
- **Always offer a way out.** A bad number with no option is an accusation; with a test to run, it is a plan.
- **Do not hide, do not dramatize.** The same tone for good and bad news, the same numbers in the same place.

For logistics, the exercise is the same, with numbers that are less pleasant for the logistics manager: more than one parcel in two is late in December (55.5%), against a little over one in five the rest of the year (21.6%); and over the three years, one carrier concentrates the problem, with 51% late parcels (against 16% for the most reliable) and 4.1% damaged parcels (against 0.9%). Say it without looking for a culprit: "Carrier C is late three times as often; here are three options, with their cost."


### 5.2.7 The mistake discovered during the meeting

It happens: in the middle of the meeting, the accountant points out that the margin you quote is **before tax**, while the revenue on the screen includes tax. Or you notice yourself that you have shown the wrong figure. Four moves.

1. **Stop and say so simply**: "You are right, this line mixes amounts before tax and with tax."
2. **Assess the impact without making anything up**: "Let me check whether it changes the conclusion." If you can do it on the spot (a simple calculation), do it; otherwise say when you will answer.
3. **Do not over-apologize**: one sentence, then move on. Three apologies do more harm than the mistake.
4. **Correct it in writing after the meeting**: send the corrected number, what changed, and what did **not** change (often, the conclusion).

Trust is lost when you **hide** a mistake, not when you correct it cleanly. An analyst who announces their own mistakes is an analyst people believe the rest of the time.

### 5.2.8 Materials, rehearsal, timing, follow-up

**Which format?** It depends on the situation:

| Format | When | Precaution |
|---|---|---|
| **One page** (executive summary) | decision to make, busy readers, written record | title that gives the answer, three numbers, one figure, the decision requested; see section 4.3 |
| **A few slides** | meeting, live discussion | one idea per slide, sentence-titles, appendix for the method |
| **Demonstration** (a dashboard, a tool) | users who are going to use it | frozen script and demo data, plan B if it crashes |

**Rehearse, and time yourself.** A ten-minute presentation has to be spoken in ten **real** minutes. We speak at about 130 words a minute (it varies from person to person): a text of 1,300 words roughly fits. A short script lets you check.

```python
script = " ".join(["word"] * 1150)           # replace with your own text
minutes = len(script.split()) / 130
print(f"{len(script.split())} words: about {minutes:.1f} minutes")
```
<!--output-->
```text
1150 words: about 8.8 minutes
```

Rehearse out loud in front of someone who does not know the subject: if they cannot repeat your conclusion, the presentation needs reworking. Allow **two minutes of slack** for the unexpected, which means a text of about 1,000 words.

**After the meeting: the five-line recap.** Send a short message the same day: the **decision** made, **who** does **what**, **by when**, how we will **measure**, and what is still **open**. Example:

> **Subject: promotions, decisions made on Thursday**
>
> 1. Decision: we will not repeat the promotions as they are; we will test a 10% discount on half of the products.
> 2. Responsible: the owner approves the list of products by November 15.
> 3. Measure: total margin and quantities sold, one group of products against the other; criterion set before the promotion.
> 4. Results: presented two weeks after the promotion ends.
> 5. Open: long-term value of the customers acquired during promotions (to be measured at six months).

> ✅ **Key takeaways.** Start with the answer; three pieces of evidence, not ten; one idea and one chart per block; state uncertainty by separating the direction from the size and by comparing it with a threshold; a recommendation answers who, what, when, how much, how to measure; "I don't know, I will check" is a good answer; a mistake admitted is better than a mistake hidden; finish with a five-line recap.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5, exercises 5.5 to 5.9.


## 5.3 ➕ Going further: gathering requirements, stakeholder interviews, framing the business question

> 🧭 **Supplementary section.** It goes **upstream** of the presentation: before presenting an answer, you must have understood the **question**. This is where many analysis projects fail: they answer very well a question that nobody had really asked.

Most requests arrive in the form of **solutions** ("I want a dashboard", "make me a segmentation", "I need a model") or **symptoms** ("sales are falling"). Your first job is to work back to the **need**, then to the **decision**, then to **a question that data can handle**.

### 5.3.1 From "I want a dashboard" to a question

Here is a typical request from the owner: "*I would like a dashboard for my stock.*" If you take it literally, you will deliver charts that nobody looks at. If you ask three questions, you will find out what really needed doing.

![From the vague request to the question: a request ("a dashboard"), a need (restocking every Monday), a decision (order or not, by product), and a testable question (which products risk running out within 15 days?). Diagram drawn with matplotlib.](figures/ch05-vague-request.png)

A short conversation is enough:

> **The analyst.** Why do you want this dashboard?
>
> **The owner.** Because I sometimes run out of a product that was selling well.
>
> **The analyst.** What would you do with it, if you saw it in time?
>
> **The owner.** I would order earlier. Every Monday, I decide what to restock.
>
> **The analyst.** And how will we know it worked?
>
> **The owner.** If I never run out of my twenty best-selling products again.

The three questions to remember are **"Why?"** (the need), **"What would you do with it?"** (the decision), and **"How will we know it worked?"** (the success criterion). They turn a request for a tool into a **question**: "*which products risk running out within the next fifteen days?*". The answer may not even be a dashboard: a message on Monday morning with five products to order may be enough.

### 5.3.2 The structured interview

A scoping interview lasts thirty to forty-five minutes; you prepare for it as you would for a meeting. Here is an outline, with what each question is looking for.

| Question to ask | What it is looking for |
|---|---|
| "Tell me about the last time this problem came up." | a **concrete case**, more reliable than a general description |
| "What made you ask for this now?" | the **trigger**, and so the real urgency |
| "What will you do with the answer? Which decision changes depending on the result?" | the **decision**: without a decision, no useful analysis |
| "What would a good result be? A bad one?" | the **success criteria** and the thresholds |
| "Who else will use this result, or challenge it?" | the **stakeholders** |
| "What data do you already have? What are its limits?" | the **feasibility** (Volume II) |
| "When do you need it? What happens if it is late?" | the real **deadline**, not the stated one |
| "What is off topic?" | the **scope** |

Some rules for listening. **Ask open questions** ("how", "why", "tell me about") rather than closed ones ("do you want a chart?"). **Leave silences**: people often add the most important thing after a pause. **Rephrase** ("if I understand correctly, you want…") to check, and **ask for examples with numbers** ("how many products? how many stockouts a month?"). **Do not suggest the solution during the interview**: listen first.

> 💡 **Intuition.** The best sign of a good interview is when the person says "that's true, I had not thought of it that way": you have added clarity, not just collected a request.

### 5.3.3 Mapping the stakeholders

An analysis project affects more people than the one who asks for it. A **power-interest map** sorts them along two axes: their **decision power** and their **interest in the topic**.

![Stakeholder map for the question "should we repeat the promotions?": the owner (high power, high interest) to be involved closely; the accountant and the bank (high power, lower interest) to be kept informed; the logistics manager and the shop assistants (high interest, lower power) to be updated regularly; the delivery provider to be monitored. Diagram drawn with matplotlib.](figures/ch05-power-interest.png)

It leads to a communication strategy: **involve closely** those with high power and high interest (they approve the scoping and receive the drafts); **keep informed** those who have power but little interest (a short summary, in advance); **update regularly** those who are very concerned but decide little (they know the field, and they will give you the counterexamples); **monitor** the others. This map is a **preparation** tool, never a document to show.

### 5.3.4 Success criteria, scope, deadlines, data

Scoping ends with four checks, which you write down.

- **Success criteria**: how will we know the analysis was useful? For example, "the decision is made on Thursday" or "the number of stockouts goes down".
- **Scope**: what is in (the twenty best-selling products, 2025) and what is **out** (seasonal products, the other channels). A scope that is not written down always grows.
- **Deadlines**: a real date, and the date of a **meeting** that justifies it.
- **Data**: where are they, are they reliable, complete, accessible? Honest scoping says "this question cannot be answered with the current data" when that is the case.

### 5.3.5 The scoping sheet

The scoping sheet fits on one page; it is the **contract** between the analyst and the person making the request. Here is the one for a request about logistics: customers are complaining about late deliveries in December.

| Item | Content |
|---|---|
| **Original request** | "Customers are complaining about late deliveries in December. Do something." |
| **Decision to inform** | Should we change carriers, add one, or move up the order deadlines before the holidays? |
| **Testable question** | What share of December's late deliveries is due to the carrier, and what share to the year-end workload? |
| **Success criterion** | A recommendation with numbers before the September meeting; the following December, fewer than one parcel in three late. |
| **Scope** | Website and Social orders, 2023 to 2025; sales made in the shop are excluded. |
| **Data** | `deliveries` (one row per parcel: dates, carrier, mode, late or not); limits: the promised time is fixed (6 days). |
| **Stakeholders** | The owner (decides), the logistics manager (carries out), the accountant (costs), the carrier (informed afterward). |
| **Deadline** | Results at the September management meeting; progress review in three weeks. |
| **Deliverable** | One page: answer, three numbers, one recommendation; methodological appendix. |
| **Out of scope** | Parcel returns, supplier lead times (another analysis). |

Before you sign such a sheet, check that the **data exist** and have the form you announced. A check of a few lines is enough.

```python
deliv = pd.read_csv(os.path.join(D, "deliveries.csv"))
print(len(deliv), "deliveries from", deliv["order_date"].min(), "to", deliv["order_date"].max())
print(sorted(deliv["channel"].unique()), "| carriers:", deliv["carrier"].nunique(),
      "| promised days:", deliv["promised_days"].unique().tolist())
```
<!--output-->
```text
19420 deliveries from 2023-01-01 to 2025-12-31
['Social', 'Website'] | carriers: 3 | promised days: [6]
```

The sheet says "2023 to 2025, shop sales excluded, fixed promised time": the data confirm it. **Have the sheet approved in writing** (a four-line message is enough: "here is what I understood; if it is correct, I will start"). That approval is your best protection against the final "this is not what I wanted".

### 5.3.6 Three pitfalls in gathering requirements

**The request that hides another request.** "Can you make me a chart of sales by city?" Behind it: "I want to decide where to open a pickup point." The first request takes an hour; the second calls for an analysis. Always ask "what is it for?".

**The solution disguised as a need.** "I want a forecasting model." But what the owner mostly wants to know is how much to order in November; last year's figure plus 10% may be enough. Do not build a tool you have not justified: see Volume III, section 5.2, on baseline forecasts.

**Conflicting needs.** The accountant wants revenue **before tax**; the sales manager wants it **with tax**, as customers pay it (the shop's prices include the tax, at our example rate of 20%); the owner says "just one number". Do not settle it alone: offer **both**, clearly labeled, explain the difference (here, a factor of 1.2), and ask the owner to name **the reference number**, which will go into the dictionary.

> ✅ **Key takeaways.** A request is a symptom; the need is behind it, and the decision is behind the need. Three questions (why, what will you do with it, how will we know it worked), a stakeholder map, a one-page scoping sheet **approved in writing**: that is proper scoping. If the data cannot answer the question, say so before you start.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercises 5.10 and 5.11.


## 5.4 ➕ Going further: cross-cutting skills

> 🧭 **Supplementary section.** What separates an analyst who is technically very good from one who is **useful** is rarely the tools: it is the skills of communication and collaboration, often called soft skills. This section brings together six of them: telling a story, negotiating, collaborating, handling a disagreement over a number, staying honest, and improving.

### 5.4.1 Telling a story

A data story (chapter 4 of this volume) is not only for written reports: when you speak, **a story in three sentences** is enough to make a result stick.

- **Situation**: "Promotions raise our orders every year."
- **Complication**: "But what we measured is that each order brings in less, and that overall we lose margin."
- **Resolution**: "I propose to reduce the discount and to test the next promotion."

This pattern (situation, complication, resolution) works for a ten-minute meeting as well as for a five-line message: it gives the context everyone shares, the **tension** that justifies their attention, and the **way out**. Practice saying it **with no slides**: if you cannot, you have not yet found your message.

### 5.4.2 Negotiating: priorities, deadlines, scope

Requests for analysis always exceed the time available. Negotiating is not saying no: it is **choosing together what to give up**. There are three levers, which can be drawn as a triangle.

![The triangle of scope, deadline, and reliability: you can keep two, rarely all three. Diagram drawn with matplotlib.](figures/ch05-negotiation.png)

If you are asked for **more** (a wider scope) **sooner** (a shorter deadline), **reliability** suffers. Your role is to **make that trade-off visible**. Here is how to **say no without closing the door**:

| Situation | Answer that keeps the relationship |
|---|---|
| An unrealistic deadline: "for tomorrow" | "For tomorrow, I can give you an order of magnitude based on last year's numbers; the full analysis, with the ranges, will be ready on Thursday. Which do you prefer?" |
| One more request: "add the other channels too" | "I can do it; it pushes delivery back by a week, or I drop the seasonal comparison. Which matters more?" |
| A hoped-for result: "I would like it to show that the promotions work" | "I will look at what the data say; if they do not show that, I will tell you, along with what could change the result." |
| A request outside your role | "It is not my place to settle between the two options; here are the numbers for each so that you can decide." |

The formula is always the same: **acknowledge the request, state the cost, offer an alternative, ask for a choice**. An analyst who says "yes" to everything delivers late and half right; one who says "yes, if…" delivers what they promised.

### 5.4.3 Collaborating with business teams

Your work depends on people who know the field better than you do. Three practices make collaboration easier.

![A short feedback loop: understand the need, show a draft, collect feedback, correct and deliver, then start again. Diagram drawn with matplotlib.](figures/ch05-loop.png)

**A common language.** Keep a shared **glossary** of ambiguous terms: "active customer", "order", "late", "revenue". The dictionaries of Volume II (section 4.2) are made for this. When two people use the same word for two things, a disagreement over the numbers is guaranteed.

**A short feedback loop.** Show a **draft** early: a raw table and a chart are better than a perfect report delivered a month later. Users discover what they want by seeing what they did not ask for.

**Light rituals.** A ten-minute meeting each week, a message channel for questions, a list of the decisions made: this keeps decisions from getting lost in conversations.

### 5.4.4 When two numbers disagree

The most common situation in a company: two people quote two numbers for the same thing. The **method** does not change; it follows the one for reconciliation in Volume II (section 3.3): (1) **same definitions?** (2) **same periods?** (3) **same data?** (4) **explain the gap** down to zero. Here is an example from the shop.


Revenue of **\$1,324,764** for the owner, of **\$1,240,295** for the accountant: the gap of **\$84,469** (6.4%) is exactly the amount of the refunds. Nobody made a mistake: there are **two definitions** of "revenue" (gross, or net of returns). The solution is to **name** both ("gross revenue", "revenue net of returns"), to say which one is the reference for which decision, and to write it in the dictionary. The same mechanism explains many other disagreements: is a parcel "late" when it arrives after the promised date, or when it ships after the announced shipping date? Do "orders" include canceled orders?

> ⚠️ **Pitfall.** Never say "your number is the wrong one". Say "our numbers differ; let us find out why". A disagreement treated as a shared problem is settled in an hour; treated as a trial, it lasts for weeks.

### 5.4.5 Professional ethics

Analysts have a quiet power: they choose **what they show**. A few principles, which are not optional.

- **Do not embellish.** The owner hopes that the promotions work; if the data say the opposite, you say so (tactfully: section 5.2.6). Choosing the scale, the period, or the chart to suit the message is professional misconduct, not a detail of style (see chapter 1, on misleading charts).
- **Disclose conflicts of interest.** If you have a personal stake in the result (your bonus depends on sales going up, for example), say so, and have someone review your work.
- **Respect confidentiality.** Data on customers or employees (Volume II, chapter 5) do not leave the framework of the analysis; small groups are not published; employee data call for even more caution (Volume III, chapter 12).
- **Say what you do not know**, and what you did not measure: it is a duty, and it is also what makes you credible.
- **Do not let a wrong number circulate.** If you discover a mistake after the meeting, correct it in writing, even if nobody noticed.

### 5.4.6 Giving and receiving feedback

Useful feedback is about a **specific fact**, not about the person: "the chart on slide 3 mixes amounts before tax and with tax" rather than "you are careless". Giving feedback: describe, explain the effect, suggest. Receiving feedback: listen without defending yourself, rephrase, say thank you, then decide what to do with it. Ask for it: after each presentation, two questions to someone you trust ("what was clear? where did I lose you?") are worth hours of training.

### 5.4.7 Your development, on one page

A development plan fits on one page. Three columns are enough: **technical** (a tool or a method to deepen this quarter), **business** (an area to understand better: logistics, finance), **communication** (a skill to work on: speaking in public, writing a one-pager). For each: a **measurable goal**, a **means** (a course, a project, a mentor), and a **deadline**. Keep a **portfolio**: each project, with the question, the method, the result, and what it changed. Reread this plan every three months.

> ✅ **Key takeaways.** A story in three sentences (situation, complication, resolution); negotiating means choosing together what to give up; a shared glossary and a short feedback loop prevent disagreements; two numbers that disagree almost always have two definitions; never embellish; feedback is about a fact; a development plan fits on one page.

> 📒 **Practice.** Workbook, chapter 5: application 5.7, exercises 5.12 and 5.13.


## Chapter 5 summary

You can now:

- **identify** the roles in a room (decision maker, expert, user, skeptic) and ask the **three questions** that steer a presentation: who decides, what will they do with the answer, how much time do we have;
- **say the same result** to three audiences, **translate jargon** into plain sentences, **handle points, percentages, and "out of 100"** with a basis for comparison;
- **make your material readable**: colors backed up (color blindness), contrast computed, 18 points at least, a title that is a sentence;
- **build ten minutes**: the answer first, three pieces of evidence, an action, a decision requested, next steps;
- **talk about uncertainty** without losing the room (the direction, then the size, set against a threshold);
- **write a recommendation that can be carried out** (who, what, when, how much, how to measure);
- **answer questions and objections**, announce **an unwelcome number**, correct **a mistake discovered during the meeting**, close with a **five-line recap**;
- (optionally) **work back from a vague request to a testable question** with a structured interview, a stakeholder map, and a scoping sheet approved in writing;
- (optionally) **tell a story, negotiate, collaborate**, settle a disagreement over a number with the reconciliation method, stay honest, and keep improving.

The following table sums up the **preparation of a meeting** in five questions that you can copy.

| Question | Your answer for Thursday's meeting |
|---|---|
| **Who decides, and what?** | The owner: whether to repeat the promotions, and with how deep a discount. |
| **Which sentence for each person?** | Owner: \$18,000 of margin lost in three years; logistics: 19% more orders; lender: 99% of simulations negative, 36% needed. |
| **What is my answer in one sentence?** | "As they stand, our promotions have cost us about \$18,000 of margin in three years." |
| **Which three pieces of evidence?** | +19% orders; margin per order down by over a quarter; threshold of 36%. |
| **Which decision am I asking for, and how will we measure it?** | Approve, before November 15, a test of a 10% discount on half of the products; compare the total margin of the two groups. |

The thread running through the chapter fits in one sentence: **what counts is not what you found, but what the other person understood and decided**. One step remains in the volume, putting it all together: the volume project (workbook) combines a dashboard and a presentation for a decision maker.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.7 (one result in three readings, points and percent, contrast and color blindness, an honest recommendation, a timed plan, a scoping sheet, a recap and a disagreement over numbers) and exercises 5.1 to 5.13.


---

# Key Points

> "A chart is an argument: it is good when the reader draws the right decision from it, not when it is beautiful."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (a one-page dashboard and a short presentation to decide the future of a carrier) and a forty-question **self-assessment** are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: a scoping sheet, then eight steps, from numbers calculated once to a critique of the work, a variant on the promotions, then forty questions with solutions.

## The key points, chapter by chapter

Each row sums up one chapter.

| Chapter | What you should take away |
|--------------|------------------------------------------------------|
| **1. Visualization Principles** | Start from the **question**, not from the chart: compare, follow over time, break down, show a distribution, relate, explain a path, cross two dimensions. The eye reads a **position** or a **length** better than an angle, an area, or a color. A good chart removes what says nothing, puts things **in order**, **labels directly**, and carries a **headline title**. ➕ Palettes and **accessibility** (contrast is calculated, color blindness is simulated, never color alone); **misleading charts**: truncated axis, dual axis, chosen period, percentages without counts, nine-slice pie chart. |
| **2. Dashboards** | A dashboard is a **decision tool**: you start from the **decision** and the user, you choose five to eight metrics, you organize three levels (overview, analysis, detail), and you validate with the **five-second test**. Power BI and Tableau rest on a **star schema** and **measures**; the same calculations can be reproduced in pandas. ➕ DAX, row-level security, deployment; other tools (none of them is run here). |
| **3. Visualization with Python** | matplotlib (figure, axes, three layers), seaborn (statistics), plotly (interactive, which does not replace a printable figure). A figure is a **function** (reproducible). ➕ Dash, Streamlit, and Shiny: three execution models for the same dashboard; **maps** (on a fictional map): proportional circles (radius as a square root), values per inhabitant, a table sometimes better than a map. |
| **4. Storytelling and Report Writing** | A data story has an **arc** (context, tension, evidence, resolution) and starts with the **answer** (pyramid). One message per figure, headline titles, a structured report, numbers rounded and compared, limits stated. ➕ A five-line executive summary, a one-pager, eight slides, **automated reports** (a text that knows when to keep quiet, checks before sending). |
| **5. Presenting to Nontechnical Audiences** | Understand the audience (who they are, what they know, what they want to decide), translate the jargon, **ten minutes, three pieces of evidence**, a recommendation people can carry out, uncertainty given as a range, questions and the unwelcome number prepared, the mistake discovered in the meeting admitted. ➕ Gathering requirements (from "I want a dashboard" to a question), scoping sheet; negotiating, collaborating, keeping your integrity, reconciling two numbers that disagree. |
| **Project (workbook)** | Scoping sheet → metrics calculated **once** → charts chosen by question → one-page dashboard → checks (contrast, five seconds) → scenario with numbers, uncertainty, and cost → five-slide storyboard → five-line message and expected questions → limits. |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **The reader and the decision first.** Every choice (chart, color, order, title, text) is justified by the person who reads and by what they have to decide.
> 2. **The answer before the evidence.** A chart, a page, a presentation starts with what people should remember.
> 3. **Show the uncertainty, do not hide it.** Intervals, ranges, what the analysis does not say: your credibility depends on them.
> 4. **Do not mislead, even without meaning to.** Axis, period, scale, counts: check what a reader in a hurry would understand.
> 5. **Accessibility is not optional.** Contrast, color blindness, projection: if half the room cannot read it, the message does not exist.
> 6. **One number, one calculation.** The dashboard, the report, and the presentation rest on the same values, calculated once.

## What now?

You can now **choose and build a visualization, design a dashboard, tell the story of an analysis, and present it** to people who decide. **Volume V** goes further, toward **advanced analytics and automation**: data warehouses, ETL, automation, an introduction to predictive analytics, risk reporting. To practice until then, redo the project with another decision (the promotions, the stockouts) and build the one-page dashboard again.

> ✅ **Key takeaways, quite simply.** A finding that nobody understands has no value: the analyst's work is done when **someone else** has understood and can decide.
