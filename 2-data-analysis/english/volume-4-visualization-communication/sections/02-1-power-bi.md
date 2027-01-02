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

```python hide
O.fig_flow()
```
<!--output-->
```text
figure: ch02-bi-flow.png
```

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

```python hide
O.fig_star(star)
```
<!--output-->
```text
figure: ch02-star-schema.png
```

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

```python hide
toy_facts = pd.DataFrame({"line_id": range(1, 7), "product_name": ["Vase", "Candle", "Vase", "Candle", "Vase", "Throw"], "amount": [20, 30, 20, 30, 10, 50]})
toy_dim = pd.DataFrame({"product_id": ["P1", "P2", "P3", "P4"], "product_name": ["Vase", "Candle", "Vase", "Throw"]})
toy_join = toy_facts.merge(toy_dim, on="product_name")
assert toy_facts["amount"].sum() == 160 and len(toy_join) == 9 and toy_join["amount"].sum() == 210
```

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

```python hide
v25 = sales[sales["year"] == 2025]
rev_2025 = v25["amount"].sum()
rev_garden = v25.loc[v25["category"] == "Garden", "amount"].sum()
rev_garden_web = v25.loc[(v25["category"] == "Garden") & (v25["channel"] == "Website"), "amount"].sum()
print(round(rev_2025), round(rev_garden), round(rev_garden_web))
assert (round(rev_2025), round(rev_garden), round(rev_garden_web)) == (1324764, 353955, 166201)
```
<!--output-->
```text
1324764 353955 166201
```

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

```python hide
O.fig_visuals(d)
```
<!--output-->
```text
figure: ch02-visuals.png
```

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
