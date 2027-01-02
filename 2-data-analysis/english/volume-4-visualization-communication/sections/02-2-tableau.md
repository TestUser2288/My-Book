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

```python hide
O.fig_marks(d)
```
<!--output-->
```text
figure: ch02-marks.png
```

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
