# Introduction to the Series and How to Use It

> "A number is not an answer: it is the start of a conversation between a question and a decision."

## Welcome

This five-volume series teaches you a profession: that of the **data analyst**. The job fits in one sentence: **help someone make a better decision, using data that you have made reliable and that you know how to explain**. It is neither a pure math job nor a pure computing job. It is a job of **translation**: you receive a question asked in the words of the business ("Is the website taking customers away from the shop?"), you turn it into a question that data can shed light on, you do the calculations, and then you translate the result into an answer the person can use ("Yes, a little, but not for the reason you think, and here is what I would do").

By the end of the five volumes, you will know how to **collect and clean** data, **explore and test** it, **show** it in charts and dashboards, **automate** your reports, and **present** your work. This first volume lays the **foundations**: statistics, to read numbers without fooling yourself; three tools that every analyst meets (the **spreadsheet**, the query language **SQL**, and the programming languages **Python** and **R**); and the basics of **data collection** and surveys.

This series is **independent of Series 1** ("Data Science"), which trains you in predictive modeling. You do not need to have read any other book: if an idea is useful, we explain it here. In this series, the same tools serve a different job, closer to the business, and more concerned with **clarity** than with sophistication.

## The data analyst's job: question, data, insight, decision

### The owner and her questions

One setting runs through the whole series: **the shop**, a small home and decoration retailer. It sells through three **channels** (in the physical `Shop`, on the `Website`, and through `Social` media), and you have just been hired as its analyst. **The owner**, who founded the business, is not a statistician; she knows her customers, her products, her suppliers, and her team. She welcomes you one Monday morning with three questions, which this volume will teach you to handle:

1. **"Is the website taking customers away from the shop?"**
2. **"How much do returns cost us?"**
3. **"One customer in four answered our satisfaction survey: can we believe it?"**

To answer them, you have three years of data (2023 to 2025). Here is what that means, in numbers.

```python hide
import os, sqlite3
import numpy as np
import pandas as pd

def load(name, **kw):
    return pd.read_csv(f"data/{name}.csv", **kw)

customers = load("customers", parse_dates=["signup_date"])
products = load("products")
orders = load("orders", parse_dates=["order_date"])
lines = load("order_lines")
returns = load("returns")
survey = load("satisfaction_survey")
orders["year"] = orders["order_date"].dt.year
lo = lines.merge(orders[["order_id", "year", "channel", "promo_code"]], on="order_id")
revenue = lo.groupby("year")["amount"].sum()
print("customers", len(customers), "| products", len(products), "| categories", products["category"].nunique(), "| orders", len(orders), "| lines", len(lines))
print("revenue by year:", revenue.round(0).astype(int).to_dict())
print("total revenue:", round(float(revenue.sum())), "| average order value:", round(float(lines["amount"].sum() / len(orders)), 1))
print("returns:", len(returns), "| share of lines:", round(len(returns) / len(lines), 4), "| refunded:", round(float(returns["refund_amount"].sum())))
print("active customers 2025:", int(orders.loc[orders["year"] == 2025, "customer_id"].nunique()), "| survey responses:", len(survey))
```
<!--output-->
```text
customers 6000 | products 120 | categories 6 | orders 36395 | lines 83905
revenue by year: {2023: 1138932, 2024: 1189461, 2025: 1324764}
total revenue: 3653157 | average order value: 100.4
returns: 5002 | share of lines: 0.0596 | refunded: 221010
active customers 2025: 3875 | survey responses: 958
```

The shop has **6,000 customers** signed up and **120 products** in six categories, and it recorded **36,395 orders** in three years, which makes almost **84,000 order lines** and about **3.65 million dollars** in revenue. The **average order value** (the average amount of an order) is about \$100. Sales are growing: 1.14 million dollars in 2023, 1.19 in 2024, 1.32 in 2025. A little under 6% of the lines were returned, for \$221,000 in refunds. Finally, the satisfaction survey, sent to the 3,875 customers who had ordered in 2025, collected 958 responses (931 once the duplicates are removed).

> 📦 **The data are simulated.** None of these data are real: they were made by a program, with a known mechanism and fixed seeds (the next section describes them). This is a teaching advantage: we will be able to compare what the analysis finds with what we built in. In real life, you never know the truth, and that is what makes the job both difficult and fascinating.

### From question to decision: the analysis loop

An analysis always follows the same four-step loop, and this volume will take you around it several times.

```python hide
import sys
sys.path.insert(0, "build")
import style
style.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(9.2, 3.0))
ax.set_xlim(0, 10); ax.set_ylim(-0.5, 3.2); ax.axis("off")
steps = [("1. The question", "restate it in\nmeasurable terms", style.BLUE),
         ("2. The data", "find, read, clean,\ncheck the source", style.AQUA),
         ("3. The analysis", "describe, compare,\ntest, visualize", style.VIOLET),
         ("4. The decision", "recommend,\nexplain the limits", style.ORANGE)]
xs = [0.2, 2.8, 5.4, 8.0]
for (t, s, col), x in zip(steps, xs):
    ax.add_patch(FancyBboxPatch((x, 1.15), 1.9, 1.35, boxstyle="round,pad=0.04,rounding_size=0.12", fc="white", ec=col, lw=2))
    ax.text(x + 0.95, 2.18, t, ha="center", va="center", fontsize=10.5, color=col, weight="bold")
    ax.text(x + 0.95, 1.62, s, ha="center", va="center", fontsize=8.3, color=style.INK2)
for x in xs[:-1]:
    ax.add_patch(FancyArrowPatch((x + 2.0, 1.82), (x + 2.7, 1.82), arrowstyle="-|>", mutation_scale=14, color=style.MUTED, lw=1.5))
ax.add_patch(FancyArrowPatch((8.95, 1.05), (1.15, 1.05), connectionstyle="arc3,rad=-0.16", arrowstyle="-|>", mutation_scale=14, color=style.MUTED, lw=1.3, linestyle="--"))
ax.text(5.05, -0.32, "every answer raises new questions: the loop starts again", ha="center", fontsize=8.5, color=style.MUTED, style="italic")
style.save(fig, "ch00-loop.png")
```
<!--output-->
```text
figure: ch00-loop.png
```

![The four steps of an analysis: you start from a business question, you find and prepare the data, you analyze them, then you recommend a decision and state its limits; the decision raises new questions.](figures/ch00-loop.png)

Let us take the owner's first question to see the loop at work.

#### Step 1: make the question precise

"Is the website taking customers away from the shop?" is a business question, not yet a data question. The analyst starts by **making it precise**. What does "taking away" mean? Fewer orders in the shop? Fewer distinct customers? Less revenue? Compared with when? And "the website": its existence, or its recent growth? Talking it over with the owner, you agree on a first version, deliberately simple: **did the number of orders placed in the shop fall while the number placed on the website rose?**

#### Step 2: find and check the data

For each order, the orders table holds a date and a **channel** (`Shop`, `Website`, `Social`). You have to check that it can be used: no duplicate identifiers, consistent dates, known channels. This checking step is often the longest part of an analysis; Volume II of the series is entirely devoted to it.

#### Step 3: analyze

We count the orders by year and by channel.

```python hide-code
t = pd.crosstab(orders["year"], orders["channel"])
t["Total"] = t.sum(axis=1)
print(t.to_string())
v = (t.loc[2025] / t.loc[2023] - 1) * 100
print("change 2023 -> 2025 (%):", v.round(1).to_dict())
share = (t.div(t["Total"], axis=0) * 100).round(1)
print("share of the website (%):", share["Website"].to_dict())
```
<!--output-->
```text
channel  Shop  Social  Website  Total
year                                 
2023     5916    1230     4272  11418
2024     5617    1301     5113  12031
2025     5442    1426     6078  12946
change 2023 -> 2025 (%): {'Shop': -8.0, 'Social': 15.9, 'Website': 42.3, 'Total': 13.4}
share of the website (%): {2023: 37.4, 2024: 42.5, 2025: 46.9}
```

The change comes from a calculation you will master in chapter 1 (section 1.5): for the shop, $(5{,}442-5{,}916)/5{,}916\approx-8.0\%$; for the website, $(6{,}078-4{,}272)/4{,}272\approx+42.3\%$. In two years, orders in the shop fell by 8% and orders on the website rose by 42%, so that the website accounts for 46.9% of orders in 2025, up from 37.4% in 2023.

![Number of orders by year and by channel: the shop declines steadily, the website grows a lot, and social media grows too but stays small.](figures/ch00-orders-by-channel.png)

```python hide
fig, ax = plt.subplots(figsize=(6.4, 3.4))
channels = ["Shop", "Website", "Social"]
cols = [style.BLUE, style.ORANGE, style.AQUA]
base = np.zeros(3)
for c, col in zip(channels, cols):
    vals = t.loc[[2023, 2024, 2025], c].values
    ax.bar(["2023", "2024", "2025"], vals, bottom=base, color=col, width=0.6, label=c)
    for i, v_ in enumerate(vals):
        ax.text(i, base[i] + v_ / 2, f"{v_:,}", ha="center", va="center", color="white", fontsize=8.5)
    base += vals
ax.set_ylabel("orders")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v):,}"))
ax.grid(axis="x", visible=False); ax.set_axisbelow(True)
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.12))
style.save(fig, "ch00-orders-by-channel.png")
```
<!--output-->
```text
figure: ch00-orders-by-channel.png
```

#### Step 4: decide, and say what the number does not say

What remains is the part people forget most often: **the answer to the owner**. An honest answer would be: "Orders in the shop fell by 8% in two years while orders on the website rose by 42%. This *looks like* part of the shop's customers moving to the website. But this number does not prove that the website *caused* the drop: foot traffic in the shop may have fallen for other reasons, and the website has also attracted new customers. To settle the matter, we would have to follow the same customers from one channel to the other."

That last sentence is what separates an analysis from a mere report of figures. It also opens the next question: **did this person replace purchases in the shop with purchases on the website?** You will know how to answer it by the end of the series.

> 💡 **Intuition.** An analysis is not a calculation: it is a chain of decisions (which question, which data, which comparison, which result to highlight). Every link can introduce an error; the goal of this volume is to give you the tools to make **every link solid and verifiable**.

### What an analyst does, and does not do

Here, concretely, are the things an analyst does, from the most frequent to the rarest.

- **Ask**: clarify the request, restate it, propose a measurable version.
- **Collect and prepare**: find the right sources, read the files, clean them, connect the tables.
- **Describe**: averages, proportions, trends, summary tables.
- **Compare and test**: one group against another, one period against another, with an idea of the uncertainty.
- **Visualize**: a chart or a dashboard that can be read in a few seconds.
- **Recommend and explain**: turn a result into a possible decision, with its limits.
- **Document and automate**: so that someone else (or you, six months from now) can redo the calculation.

There are also things an analyst **does not do** alone, or should not claim to do:

- **decide in the organization's place**: the analyst informs the decision, and does not make it;
- **prove causation** from simple observations: an analyst can suggest it, and say which experiment would prove it (section 1.4 and, later, Volume III);
- **build production systems** (warehouses, robust data flows) or **complex predictive models** alone: those are other, neighboring professions, with which the analyst works.

### Analyst, data scientist, data engineer

The three professions overlap, and their boundaries vary from one organization to another. This table gives you a reference point.

| | **Data analyst** | **Data scientist** | **Data engineer** |
|---|---|---|---|
| Typical question | "What happened, why, and what should we do?" | "Can we predict or automate this?" | "How do we deliver the data, quickly and reliably?" |
| Output | analyses, reports, dashboards, recommendations | predictive models, experiments, algorithms | pipelines, databases, data warehouses |
| Core tools | spreadsheet, SQL, visualization tool, some Python or R | Python or R, statistics, machine learning | SQL, Python, orchestration, databases |
| Closest to | the business and its decision makers | research and product | IT |

All three share tools (SQL, Python) and standards (reproducibility, honesty). An analyst who can read a data scientist's model and talk with a data engineer becomes much more effective.

### The analyst's three skill sets

We can distinguish three families of skills. None of them is enough on its own.

- **Technical skills**: handle data (spreadsheet, SQL, Python or R), calculate correctly, check. This is the main subject of this volume and the next.
- **Statistical skills**: know what a number measures, what it does not measure, and how much confidence it deserves. This is chapter 1, and the thread of Volume III.
- **Business and communication skills**: understand the work of the person asking the question, choose the right metric, tell the story of the result clearly. You will practice these throughout the series, and especially in Volume IV.

Experience shows that an analyst with average technical skills who understands the business and can explain is more useful than a coding virtuoso who does not communicate. This does not mean that technique is secondary: one calculation error ruins all the trust. It means that you have to work on both.

### Honesty and ethics

An analyst has real power: the numbers steer decisions, sometimes about people. Three simple rules follow, and we will repeat them.

1. **Reproducible**: another person must be able to redo your calculation from the same data and get the same result. Hence the fixed seeds, the saved queries, the documented notebooks.
2. **Sourced**: every number carries its origin (which file, which date, which exclusions). A number without a source is only an opinion.
3. **Bounded**: every result says what it does not know (period, population, uncertainty, causation not established). Choosing the period or the group that gives the prettiest chart without saying so is **deception**, even if the calculations are right.

To these we add **respect for people**: customer data are personal data; you do not share them, you report only what is necessary, and you aggregate or anonymize them when possible (Volume II has a supplementary chapter on the subject).

> ⚠️ **Pitfall.** The most common temptation is not to falsify a number, but to **show only the ones people like**. The defense is simple: write down the question and the way to measure it in advance, then report the result whatever it is.

## How to read the series

### Core path and ➕ Going further

Every chapter has **two levels**. The **core path** gathers the main ideas: it is enough to understand the subject and use it in practice, and a reader who wants the big picture can follow it alone. The sections marked **➕ Going further** are optional: more precise methods, related tools, neighboring subjects. The rest of the book never assumes them. A chapter that is entirely optional is marked **➕ Supplementary chapter**.

### The five volumes

| Volume | Title | What you learn |
|---|---|---|
| **I** | Foundations | essential statistics, Excel, SQL, Python and R, data collection and surveys |
| **II** | Data Preparation | clean, transform, merge, check quality, reconcile, document |
| **III** | Analysis | explore data, hypothesis tests and A/B tests, regression, segmentation, time series, metrics |
| **IV** | Visualization and Communication | choose and build a chart, dashboards, data storytelling, presenting |
| **V** | Advanced Analytics and Automation | data warehouses, loading pipelines, automation, introduction to predictive work, risk reporting |

The order follows the life of an analysis: you **learn the tools** (I), you **prepare** the data (II), you **analyze** them (III), you **show** the result (IV), then you **automate and scale** (V).

### The book and its workbook

Each volume comes as **two books**. The **book** you are reading explains: intuition, examples worked by hand, pitfalls, a summary of each chapter. It contains **neither exercises nor solutions**. The **exercises and applications workbook** is its companion: guided applications (small studies on the shop's data), exercises sorted by difficulty with their solutions, and, at the end of the volume, a complete project and a self-assessment.

The book points to the workbook with a line like this one:

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.

Read the section, then do the matching application: **you understand by reading, you remember by calculating**.

### This series and Series 1

Series 1 ("Data Science") uses the same tools but has another goal: building rigorous predictive models. Series 2, the one you are reading, is for people who want to **analyze, explain, and communicate**. The two are independent; if you feel like digging into a subject, a box sometimes tells you where Series 1 goes deeper.

## How to use this volume

### What the volume assumes

Almost nothing. It assumes that you can work with simple proportions and calculate a percentage, that you have some idea of what a table of numbers is, and that you are ready to type a few lines in a programming language. You do **not** need to have programmed before, nor to own Excel (chapter 2 can be read without it, and its formulas are also checked with another spreadsheet). The statistics are taught from the ground up in chapter 1.

| If you… | Then… |
|---|---|
| are new to all of this | read in order, and do the applications in the workbook |
| already know one tool (Excel, SQL…) | skim the matching chapter, then do its ⭐⭐ and ⭐⭐⭐ exercises |
| only want the big picture | follow the core path, read the ✅ **Key takeaways** boxes and the chapter summaries |
| are preparing for an interview or a certification | do the volume project and the self-assessment, then reread the sections the solutions point to |

### A habit to build: the cross-check

Throughout the volume, we will obtain **the same number by two different routes** several times: a spreadsheet, a SQL query, a Python program, an R program. This is not excess zeal: it is the best way to detect an error, because two independent methods almost never go wrong in the same way. Here is the first cross-check. Revenue for 2025 is found by adding up the amounts of the 2025 order lines.

```python
import sqlite3
import pandas as pd

lines = pd.read_csv("data/order_lines.csv")
orders = pd.read_csv("data/orders.csv")
l25 = lines.merge(orders[["order_id", "order_date"]], on="order_id").query("order_date >= '2025-01-01'")
print("pandas:", round(l25["amount"].sum(), 2))

con = sqlite3.connect("data/shop.db")
print("SQL   :", con.execute("SELECT ROUND(SUM(l.amount), 2) FROM order_lines l JOIN orders o USING (order_id) WHERE o.order_date >= '2025-01-01'").fetchone()[0])
```
<!--output-->
```text
pandas: 1324763.72
SQL   : 1324763.72
```

Both routes give the same revenue, **\$1,324,763.72**. And if we turn to the `daily_activity` table, which holds the daily totals, we again find the same sum as the order lines over the three years (\$3,653,157.28): a third route, which confirms.

```python hide
d = load("daily_activity")
print("daily_activity, total revenue:", round(float(d["revenue"].sum()), 2), "| order lines:", round(float(lines["amount"].sum()), 2))
print("orders in daily_activity:", int(d["order_count"].sum()), "| orders:", len(orders))
```
<!--output-->
```text
daily_activity, total revenue: 3653157.28 | order lines: 3653157.28
orders in daily_activity: 36395 | orders: 36395
```

> ✅ **Key takeaways.** An analyst translates a **business question** into a measurable one, finds and checks the **data**, **analyzes** them, then **recommends**, stating the **limits**. The numbers are **reproducible, sourced, and bounded**, and they are checked by **two routes**. The owner's three questions (the website against the shop, the cost of returns, the reliability of the survey) will guide the chapters of this volume; the next section describes the data and the environment.

> 📒 **Practice.** Workbook, "How to use this workbook": an eight-question mini-diagnostic (percentages, averages, filters, joins, reading tables, critical thinking), with solutions, so that you know where to go back to before starting.
