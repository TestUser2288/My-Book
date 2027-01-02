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
