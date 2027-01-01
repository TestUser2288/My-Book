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


The shop has **6,000 customers** signed up and **120 products** in six categories, and it recorded **36,395 orders** in three years, which makes almost **84,000 order lines** and about **3.65 million dollars** in revenue. The **average order value** (the average amount of an order) is about \$100. Sales are growing: 1.14 million dollars in 2023, 1.19 in 2024, 1.32 in 2025. A little under 6% of the lines were returned, for \$221,000 in refunds. Finally, the satisfaction survey, sent to the 3,875 customers who had ordered in 2025, collected 958 responses (931 once the duplicates are removed).

> 📦 **The data are simulated.** None of these data are real: they were made by a program, with a known mechanism and fixed seeds (the next section describes them). This is a teaching advantage: we will be able to compare what the analysis finds with what we built in. In real life, you never know the truth, and that is what makes the job both difficult and fascinating.

### From question to decision: the analysis loop

An analysis always follows the same four-step loop, and this volume will take you around it several times.


![The four steps of an analysis: you start from a business question, you find and prepare the data, you analyze them, then you recommend a decision and state its limits; the decision raises new questions.](figures/ch00-loop.png)

Let us take the owner's first question to see the loop at work.

#### Step 1: make the question precise

"Is the website taking customers away from the shop?" is a business question, not yet a data question. The analyst starts by **making it precise**. What does "taking away" mean? Fewer orders in the shop? Fewer distinct customers? Less revenue? Compared with when? And "the website": its existence, or its recent growth? Talking it over with the owner, you agree on a first version, deliberately simple: **did the number of orders placed in the shop fall while the number placed on the website rose?**

#### Step 2: find and check the data

For each order, the orders table holds a date and a **channel** (`Shop`, `Website`, `Social`). You have to check that it can be used: no duplicate identifiers, consistent dates, known channels. This checking step is often the longest part of an analysis; Volume II of the series is entirely devoted to it.

#### Step 3: analyze

We count the orders by year and by channel.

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


> ✅ **Key takeaways.** An analyst translates a **business question** into a measurable one, finds and checks the **data**, **analyzes** them, then **recommends**, stating the **limits**. The numbers are **reproducible, sourced, and bounded**, and they are checked by **two routes**. The owner's three questions (the website against the shop, the cost of returns, the reliability of the survey) will guide the chapters of this volume; the next section describes the data and the environment.

> 📒 **Practice.** Workbook, "How to use this workbook": an eight-question mini-diagnostic (percentages, averages, filters, joins, reading tables, critical thinking), with solutions, so that you know where to go back to before starting.


# The Volume's Map, Data, and Environment

This section opens the volume with three things: the **map of the chapters**, the **catalog of datasets** (with, for each one, what it contains and what we "built into" it), and the **environment** you need to redo all the calculations.

## The volume's map

Each chapter answers one of the owner's questions, or a question that comes up along the way. The chapters can be read in order, but you can also take them separately; the sections marked ➕ are optional.

| Chapter | Question asked | Contents |
|---|---|---|
| **1. Statistics Essentials** | How do you summarize 36,000 orders? Can you believe a sample? Is this link a cause? | descriptive statistics, distributions and the normal curve, sampling, correlation and causation; ➕ percentages, growth rates, weighted averages |
| **2. Excel** | How do you build a sales tracker that others understand? | formulas and functions, pivot tables, Power Query, good practices; ➕ Power Pivot and DAX, macros, Google Sheets and Data Studio |
| **3. SQL** | How do you query the shop's database? | `SELECT`, joins, window functions, structured queries (CTEs); ➕ optimization, differences between engines |
| **4. Python and R for Analysis** | How do you automate and reproduce a calculation? | pandas, tidyverse, reading and reshaping, notebooks; ➕ ggplot2 and Shiny, NumPy, polars |
| **5. Data Types, Data Collection, and Survey Design** | Where do data come from, and how do you produce reliable ones? | types and levels of measurement, sources, survey design; ➕ questionnaires, sampling designs, APIs and web scraping |
| **Volume project (workbook)** | A first analysis from end to end | from the raw file to the summary table, with three tools |

## The volume's datasets

Everything is **simulated**, with fixed seeds, by the script `build/shop_data_a1.py`. Each dataset follows a mechanism that the script describes at the top of the file: this is the **built-in truth**. We will reveal it in the chapters where it teaches something, and the workbook lets you find it again. No data come from a real company.

Let us load the seven main tables and look at their shape.

```text
customers                6000 rows   8 columns      0 missing
products                  120 rows   7 columns      0 missing
orders                  36395 rows   7 columns  30652 missing
order_lines             83905 rows   7 columns      0 missing
returns                  5002 rows   5 columns      0 missing
daily_activity           1096 rows   8 columns      0 missing
satisfaction_survey       958 rows  12 columns   1295 missing
```

The missing values are **intentional**: an absent promo code means "no promotion" (30,652 orders out of 36,395), and the survey has unanswered questions (advice concerns only the shop, some customers stay anonymous, many leave no comment).

| Dataset | Contents | Nature | Chapters |
|--------------------|---------------------------------|-----------|----------|
| `customers.csv` | 6,000 customers: city, acquisition channel, loyalty card | simulated | all |
| `products.csv` | 120 products: category, selling price, purchase cost, supplier | simulated | all |
| `orders.csv` | 36,395 orders (2023-2025): date, time, customer, channel, delivery, promo code | simulated | all |
| `order_lines.csv` | 83,905 lines: product, quantity, unit price, discount, amount | simulated | all |
| `returns.csv` | 5,002 returns: line, date, reason, amount refunded | simulated | 1, 3, 4, 5, project |
| `daily_activity.csv` | 1,096 days: orders, revenue, weather, promotion, advertising | simulated | 1, 3, 4 |
| `satisfaction_survey.csv` | 958 responses to a satisfaction survey | simulated | 5, project |
| `sales_2025.xlsx` | Excel workbook for 2025: sheets `Lines`, `Products`, `Customers` | simulated | 2 |
| `register_export_raw.csv` | messy cash register export (one week, physical shop) | simulated | 2, 4, project |
| `shop.db` | SQLite database holding the first six tables | simulated | 2, 3, project |

### Customers and products

The `customers` table describes the shop's 6,000 customers; the `products` table describes the catalog.

| Column | Meaning |
|---|---|
| `customer_id` | unique identifier of the customer |
| `signup_date` | signup date (from 2018 to 2025) |
| `birth_year` | year of birth |
| `city` | one of the 20 cities ("City A" to "City T") |
| `acquisition_channel` | channel through which the customer arrived: `Shop`, `Website`, `Social` |
| `loyalty_card` | 1 if the customer has the loyalty card |
| `valid_email`, `marketing_consent` | 1 if the address is valid; 1 if the customer accepts marketing messages |

| Column | Meaning |
|---|---|
| `product_id`, `product_name` | identifier and name ("Candle nordic", "Throw nordic"…) |
| `category` | `Cookware`, `Home`, `Décor`, `Stationery`, `Garden`, `Bath` (20 products each) |
| `selling_price`, `purchase_cost` | selling price with tax and purchase cost, in \$ (2023-2024 catalog prices; the 2025 lines are charged 3% more) |
| `supplier` | one of the eight suppliers ("Supplier A" to "Supplier H") |
| `launch_date` | date the product entered the catalog; not used in this volume: 1,831 order lines are dated before it, the kind of inconsistency that a data check must catch (Volume II) |

```text
customers: signed up before 2023: 4000 | since: 2000
  mean age in 2025: 43.3 | most common city: City A 0.144
  acquisition channel: {'Shop': 0.493, 'Website': 0.388, 'Social': 0.119}
  loyalty card: 0.351 | valid email: 0.921 | consent: 0.605
products: price from 2.9 to 152.9 $ | mean margin 0.478 | from 0.352 to 0.6
  mean price by category: {'Bath': 27.5, 'Cookware': 34.8, 'Décor': 38.0, 'Garden': 51.8, 'Home': 51.8, 'Stationery': 11.4}
```

Two-thirds of the customers (4,000 out of 6,000) had already signed up by January 1, 2023; the other 2,000 signed up during the period. The mean age is about 43, and the most common city, City A, is home to 14% of the customers. Almost half (49%) came through the shop, 39% through the website, and 12% through social media. About one customer in three (35%) has the loyalty card. The products' mean margin is 48% of the selling price with tax (from 35% to 60%); it is lower once the tax is taken out (section 1.5). As for the price, it ranges from \$2.90 to \$152.90: the `Garden` and `Home` categories hold the most expensive items (a mean price of \$51.80 each, against \$11.40 for stationery).

### Orders, lines, and returns

An **order** is a purchase by one customer, on one date and through one channel; it contains one or more **lines** (one line = one product in a certain quantity); a line may lead to a **return**.

| Table | Main columns |
|------------|----------------------------------------|
| `orders` | `order_id`, `order_date` (the day, as `yyyy-mm-dd` text), `order_time`, `customer_id`, `channel`, `delivery_mode` (`Home delivery`, `Pickup point`, `Store pickup`), `promo_code` (`SALE`, `HELLO`, `LOYALTY`, or empty) |
| `order_lines` | `line_id`, `order_id`, `product_id`, `quantity`, `unit_price` (\$), `discount_pct` (0, 5, 10, or 20), `amount` = quantity × unit price × (1 − discount) |
| `returns` | `return_id`, `line_id`, `return_date`, `reason`, `refund_amount` |

```text
orders from 2023-01-01 to 2025-12-31
  by channel: {'Shop': 16975, 'Website': 15463, 'Social': 3957}
  by delivery mode: {'Store pickup': 18348, 'Home delivery': 10737, 'Pickup point': 7310}
  promo codes: {'(none)': 30652, 'SALE': 3006, 'LOYALTY': 2423, 'HELLO': 314}
lines per order: mean 2.31 | maximum 8 | quantities: {1: 71218, 2: 9288, 3: 2552, 4: 847}
  discounts: {0: 70611, 5: 5603, 10: 751, 20: 6940} | share of discounted lines: 0.158
returns by channel (share of lines): {'Shop': 0.031, 'Social': 0.067, 'Website': 0.09}
  reasons: {'Wrong item': 0.314, 'Changed mind': 0.303, 'Defect': 0.182, 'Late delivery': 0.121, 'Another reason': 0.08}
  refunded: 221010.01 | revenue: 3653157.28
```

The orders run from January 1, 2023 to December 31, 2025. They are split between the shop (16,975), the website (15,463), and social media (3,957). An order has 2.3 lines on average (up to 8), and the quantity is almost always 1 (85% of the lines). Discounts appear on 16% of the lines; they come from the promo codes: 20% with `SALE` (promotion periods), 10% with `HELLO` (orders placed within 30 days of signup, whether the first one or a later one), 5% with `LOYALTY` (customers who have the card). **Returns** affect 3.1% of the shop's lines, 6.7% of those sold through social media, and 9.0% of the website's; the most frequent reasons are "wrong item" (31%) and "changed mind" (30%), far ahead of a product defect (18%). The total refunded (\$221,010) is a little over 6% of three years of revenue (\$3,653,157.28).

### Daily activity

The `daily_activity` table summarizes each day: the number of orders and the revenue, **calculated from the orders**, plus some outside variables (temperature and rain where the shop is located, promotion day, advertising spend).

| Column | Meaning |
|---|---|
| `date`, `weekday` | date and day of the week (1 = Monday … 7 = Sunday) |
| `order_count`, `revenue` | the day's orders and revenue (\$) |
| `avg_temp`, `rain_mm` | mean temperature (°C) and rain (mm) |
| `promo_active` | 1 on sale days and "Black Friday" days (153 days in all) |
| `ad_spend` | the day's advertising spend (\$) |

```text
days: 1096 | promotion days: 153 | rainy days (> 1 mm): 290
  mean temperature: 13.1 | mean advertising spend: 208.1
  mean revenue by month: {1: 2488, 2: 2345, 3: 2747, 4: 3031, 5: 3378, 6: 3355, 7: 3171, 8: 2689, 9: 3477, 10: 3488, 11: 4418, 12: 5357}
  mean revenue by weekday: {1: 3241, 2: 2941, 3: 3102, 4: 3317, 5: 3917, 6: 4634, 7: 2192}
  correlation revenue / advertising spend: 0.42 | revenue / promotion day: -0.01
  sum of orders: 36395 | sum of revenue: 3653157.28
```

The mean revenue of a day goes from \$2,488 in January to \$5,357 in December: the **seasonality** is strong. Saturday is the best day (\$4,634 on average) and Sunday the weakest (\$2,192). The sums of this table match those of the orders exactly (36,395 orders, \$3,653,157.28), which is a good check. The correlation of 0.42 between revenue and advertising spend is a trap that chapter 1 (section 1.4) will take apart.

### The satisfaction survey

The survey was sent to every customer who had ordered in 2025, after their last order of the year: 3,875 invitations and 958 responses in the file, that is, 931 distinct responses once the duplicates are removed (a response rate of 24.0%). Each row is one response.

| Column | Meaning |
|---|---|
| `response_id`, `response_date` | identifier and date of the response |
| `customer_id` | customer (empty for an **anonymous** response) |
| `channel`, `age_band` | channel of the last order; age band of the respondent |
| `overall_satisfaction`, `delivery_satisfaction`, `price_satisfaction` | ratings from 1 to 5 |
| `advice_satisfaction` | rating from 1 to 5 (empty outside the shop: nobody gives advice online) |
| `recommend_0_10` | "would you recommend the shop?" from 0 to 10 |
| `comment`, `response_time_s` | free comment (often empty); response time in seconds |

```text
responses: 958 | invitations (customers who ordered in 2025): 3875
  anonymous: 0.204 | exact duplicates: 27 | empty comments: 538
  overall satisfaction: {1: 27, 2: 136, 3: 266, 4: 256, 5: 273} | mean: 3.64 | ratings 4 or 5: 0.552
  5-5-5 responses in under 20 s: 35 | median response time: 70.0 s
  response rate by loyalty card: {0: 0.179, 1: 0.214}
  response rate by whether the last order dates from October-December: {False: 0.167, True: 0.205}
```

Three-quarters of the customers do not respond, and those who do **do not look like** those who do not: customers with the card respond more (21% against 18%), and so do those whose last order is recent (21% against 17%). These rates count only the identified responses, since an anonymous response cannot be linked to a customer: they are therefore all a little underestimated. The file also contains **duplicates** (27 identical responses in all), "5-5-5" responses filled in within seconds, and one-fifth of anonymous responses. These flaws are **built in**: they are there to teach you to be wary of a survey (sections 1.3 and 5.3).

### The "office" files: a workbook and a register export

Two files imitate what you receive in real life.

- **`sales_2025.xlsx`** is an Excel workbook for the year 2025 with three sheets: `Lines` (one order line per row, with the date, the customer, the channel, the product, the category, the quantity, the price, the discount, and the amount), `Products` (the catalog), and `Customers`. Chapter 2 is based on it.
- **`register_export_raw.csv`** is an export from the shop's cash register for the week of November 3 to 9, 2025, **deliberately messy**. The register was set up with European settings: semicolon as separator, decimal comma, `dd/mm/yyyy` dates, Windows encoding (`cp1252`). The file also has two title lines and an empty line, a header repeated on every "page", a few missing amounts, inconsistent capitals, and a total line at the bottom. You will use it to learn how to read a file as it arrives (chapters 2 and 4, then the project).

```text
sales_2025.xlsx: {'Lines': (29827, 13), 'Products': (120, 6), 'Customers': (6000, 5)} | sum of amounts: 1324763.72
raw export: 289 lines | 5 headers | empty amounts: 8
```

The workbook has 29,827 order lines for the year 2025 and a total amount of \$1,324,763.72, the one we obtained in the introduction by two other routes. The export contains 289 lines, of which 5 are headers (the first one and four repeats), and 8 missing amounts.

### The `shop.db` database

The first six tables also exist in a SQLite **database**, a single file that you query in SQL (chapter 3). The tables are connected by identifiers: this is the database **schema**.


![Schema of the shop's database: a customer places several orders, each order contains several lines, each line refers to one product and may lead to a return; the daily activity table summarizes the activity by date. Mock-up drawn with matplotlib.](figures/ch00-database-schema.png)

The links read "a customer places **several** orders, an order contains **several** lines, a line refers to **one** product and leads to **zero or one** return". These shared identifiers (`customer_id`, `order_id`, `product_id`, `line_id`) are what lets you **join** the tables, the theme of chapter 3.

```text
tables : ['customers', 'daily_activity', 'order_lines', 'orders', 'products', 'returns']
indexes: ['idx_line_order', 'idx_line_product', 'idx_ord_customer', 'idx_ord_date']
rows   : {'customers': 6000, 'products': 120, 'orders': 36395, 'order_lines': 83905, 'returns': 5002, 'daily_activity': 1096}
```

The four **indexes** speed up searches by customer, by date, by order, and by product (section 3.5).

### The built-in truth

The script that makes the data wrote known mechanisms into them. Here they are in summary: we will meet them one by one, and you will see that the analysis finds them (or does not, and why).

| What is built in | What we observe | Where we meet it |
|------------------|------------------|----------|
| trend of +6% a year | 11,418 orders in 2023, 12,946 in 2025 (+13.4%) | 1.5 |
| season (dip in January-February and in summer, peak in November-December) | mean daily revenue of \$2,488 in January, \$5,357 in December | 1.5, 2.2 |
| day of the week (Saturday +40%, Sunday −35%) | \$4,634 on Saturdays, \$2,192 on Sundays | 3.1 |
| share of the website: from 35% to 48% in three years | 37.4% in 2023, 46.9% in 2025 | introduction, 1.5 |
| returns: website 9%, social media 7%, shop 3% | 9.0%, 6.7%, 3.1% | 1.2, 3.4, 4.3 |
| advertising spend tied to the season, with a small real effect | correlation of 0.42 with revenue | 1.4 |
| promotions: +18% orders on promotion days | masked by the season and the discount (raw correlation of −0.01 with revenue) | 1.4, Volume III |
| survey: response bias, duplicates, anonymous responses, "5-5-5" | 24.0% distinct responses, 27 duplicates, 20% anonymous | 1.3, 5.3 |

Here is an example of a trap: the raw correlation between promotion day and revenue is **almost zero** (−0.01), even though the promotion does increase orders by 18%. Most promotion days fall in January and early summer, periods when sales are weaker (the nine days at the end of November are the exception), and the discount reduces the amount of the orders that use it: the effects mask each other. This is exactly the kind of situation an analyst must be wary of, and we will meet it again in chapter 1 and in Volume III.

## The working environment

### Python, R, and SQL

The book's calculations are done in **Python** (the pandas, NumPy, SciPy, matplotlib… libraries), in **R** (tidyverse), and in **SQL** (SQLite and DuckDB). Here are the versions used to write this volume; yours may differ, as long as everything runs.

```text
python 3.13.3 | pandas 3.0.6, numpy 2.5.3, scipy 1.18.1, statsmodels 0.15.0, matplotlib 3.11.2, openpyxl 3.1.5, XlsxWriter 3.2.9, polars 2.0.0, duckdb 1.5.6
SQLite 3.46.1
R version 4.4.3 (2025-02-28)
```

**SQL**: the queries of chapter 3 are run with **SQLite** (a light engine, with no server), which accepts joins, window functions, and CTEs. The differences with PostgreSQL, MySQL, SQL Server, and Oracle are described in section 3.6, but **those engines are not run here**: we say so each time.

### The spreadsheet: Excel, LibreOffice, and our mock-ups

A point of honesty. **Excel is not installed** on the machine that produced this book, but **LibreOffice Calc**, a free spreadsheet that reads Excel files, is. The formulas of chapter 2 were therefore **written into workbooks, recalculated by LibreOffice, and compared with the results from pandas**: every result quoted is calculated, not copied. Three limits to keep in mind:

- the **screenshots** are **mock-ups drawn** with matplotlib, not captures of Excel;
- the names of menus and functions vary with the **version** and the **language** of Excel: we write formulas with their English names (`SUMIFS`); the same workbook opened in Excel set to another language shows translated names (`SOMME.SI.ENS` in French), and a correspondence table gives the main ones; check in your version;
- what cannot be run here (real pivot tables, Power Query, Power Pivot, macros, Google Sheets, Data Studio) is marked **"not run here"**, with a calculated equivalent when possible.

### Regenerating the data and redoing the calculations

The whole `data/` folder is regenerated identically by one script, and the book's calculations are replayed by `make check` (which verifies that every output is unchanged).

```bash
python build/shop_data_a1.py      # regenerates data/ (a few seconds, fixed seeds)
make check                        # reruns every code block and reports any difference
make pdf                          # rebuilds the book and the workbook as PDFs
```

## Conventions of the volume

- **Currency and cities**: amounts in **\$**; cities "City A" to "City T"; channels `Shop`, `Website`, `Social` (written like this, in code font, when they are data values).
- **Numbers**: we write them the American way (comma for thousands, decimal point) in the text, and program outputs use the decimal point too. Only the register export uses the European way (decimal comma).
- **Dates**: `yyyy-mm-dd` in the data and the queries (unambiguous); `mm/dd/yyyy` in the spreadsheets; `dd/mm/yyyy` in the European-style register export.
- **Randomness**: every simulation sets its **seed** (`np.random.default_rng(42)`, for example), so your results are identical to ours.
- **Anonymity**: no real names, whether of shops, people, or places. The names of tools and libraries, on the other hand, are real.
- **Boxes**: 💡 intuition · 📐 for those who want the formula · 🧪 experiment · ⚠️ pitfall · ✅ key takeaways · 🧭 signpost or optional section · 📒 practice · 📦 data.

> ✅ **Key takeaways.** The shop's data are **simulated**: 36,395 orders, 83,905 lines, 6,000 customers, 120 products, three years, plus a survey, an Excel workbook, a messy register export, and a SQLite database. The **built-in truth** lets you judge what the analysis recovers. The Excel formulas are checked with LibreOffice, the screenshots are mock-ups, and everything is regenerated by a script.
