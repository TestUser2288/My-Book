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

```python hide
O.fig_dax(d)
```
<!--output-->
```text
figure: ch02-dax-last-year.png
```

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

```python hide
cost = star["dim_product"].set_index("product_id")["purchase_cost"]
margin_dax = (facts["amount"] / 1.2 - facts["quantity"] * facts["product_id"].map(cost)).sum()
assert np.isclose(margin_dax, facts["margin_before_tax"].sum())
assert (round(dec25), round(dec24), round(dec25 / dec24 * 100 - 100, 1)) == (183845, 157304, 16.9)
assert (round(c25), round(c24), round((c25 / c24 - 1) * 100, 1), round((c25 / ytd.loc[12, 2024] - 1) * 100, 1)) == (876963, 798738, 9.8, -26.3)
assert (round(rev_web / v25["amount"].sum() * 100, 1), round(share_garden * 100, 1)) == (46.6, 47.0)
```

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

```python hide
O.fig_rls(d)
assert star["dim_customer"]["region"].isna().sum() == 0
regions = sorted(permissions.loc[permissions["user"] == "management", "region"])
assert np.isclose(sum(view_r["amount"].sum() for view_r in [f25[f25["region"] == r] for r in regions]), view("management")["amount"].sum())
assert (round(view("mgr_1")["amount"].sum()), round(view("mgr_3")["amount"].sum()), round(view("mgr_12")["amount"].sum()), len(view("intern"))) == (511532, 537175, 641872, 0)
```
<!--output-->
```text
figure: ch02-row-security.png
```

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
