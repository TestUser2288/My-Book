# Chapter 2: Dashboards

> "A dashboard is not there to show everything: it is there to tell you what to do on Monday morning."

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch02 as O
D = os.environ["DATA"]
d = O.load(D)
star = O.star_schema(d)
sales = d["sales"]
weekly = O.weekly_series(d)
print(len(sales), len(star["fact_sales"]), len(weekly))
```
<!--output-->
```text
83905 83905 157
```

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
