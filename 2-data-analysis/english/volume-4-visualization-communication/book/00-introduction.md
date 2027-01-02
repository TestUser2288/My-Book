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
