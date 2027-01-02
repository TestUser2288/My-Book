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


---

# Chapter 1: Statistics Essentials

> "A number without context is an opinion passing itself off as a fact."

It is your second week at the shop. The owner puts their head around your office door, holding a handwritten table:

"Our average order value is **\$100**. Is that a good number?"

You open your mouth to say "yes" or "no", and you stop. Good **compared with what**? With last year, with what the competition does, with what it would take to cover the costs? And above all: is this "\$100" an amount that **many customers really spend**, or the result of a few large orders that pull the average up? Both situations give the same number, and yet they call for very different decisions.

This chapter gives you the **vocabulary** to answer this kind of question. The statistics you will meet here is not "heavy mathematics": it is a small number of ideas that come back in every analysis, and that you need to have **at your fingertips** before you open Excel, write an SQL query, or start a notebook.

## The path through this chapter

The **core path** has four sections, each of which answers one of the owner's questions:

- **1.1 Descriptive statistics**: *how do we sum up thousands of orders in a few honest numbers?* The center (mean, median), the spread (standard deviation, quartiles), the shape (skewness, outliers), and the averages that mislead.
- **1.2 Distributions and the normal curve**: *what shape do the things we observe take?* Counting returns and orders, measuring ages and amounts: a few "distributions" are enough to describe most situations.
- **1.3 Sampling and sampling error**: *if I observe only some of the customers, how far off can my number be?* The confidence interval, the sample size, and the biases that no sample size can fix.
- **1.4 Correlation and causation**: *sales go up when advertising goes up: is it advertising that makes them go up?* Measuring a relationship, then learning not to jump to a conclusion.

An optional section (➕) completes the chapter: **1.5 Everyday business math**, with percentages, growth rates, weighted averages, margins, and rounding, that is, the calculations you will do **every day**.

> 🧭 **How to read this chapter.** Every idea follows the same rhythm: a concrete **question**, a **small example worked by hand** (on a few rows, so that you can see what is going on), the **formula** explained, then the **application to the shop's data**. Code is kept to the bare minimum: what matters is understanding what you are computing. The exercises and the applications to redo yourself are in the **workbook**, pointed to by the 📒 symbol at the end of each section.

## The chapter's data

> 📦 **The data.** The whole volume relies on the **simulated** data of the shop (the generator is in `build/shop_data_a1.py`): a small home and decoration retailer, with **6 categories** and **120 products**, three sales channels (`Shop`, `Website`, `Social`), and customers spread over twenty fictional cities ("City A" to "City T"). In this chapter, we use:
>
> - `orders.csv` and `order_lines.csv`: 36,395 orders and 83,905 order lines between January 2023 and December 2025;
> - `customers.csv`: 6,000 registered customers;
> - `returns.csv`: the lines that customers sent back;
> - `daily_activity.csv`: one row per day (orders, revenue, weather, promotion, advertising spend).
>
> Because the data are made up, we know the **truth** that generated them, and we will reveal it along the way: it is the only way to **check** that a statistical method really answers the question asked, something reality almost never allows.

An order is made of one or more **lines** (a product, a quantity, a price). The **order value** is the sum of the amounts of its lines: averaged over all orders, it gives what the owner calls the "average order value". Let us load the data and compute this first number.

```python
import pandas as pd
orders = pd.read_csv("data/orders.csv")
lines = pd.read_csv("data/order_lines.csv")
order_value = lines.groupby("order_id")["amount"].sum()     # one order = one or more lines
print(len(orders), "orders,", len(lines), "lines")
print("average order value:", round(order_value.mean(), 2), "$")
```
<!--output-->
```text
36395 orders, 83905 lines
average order value: 100.38 $
```


This average is correct, but it does not answer the owner's question yet. The four sections that follow explain why, and what you need to compute **on top of it**.


## 1.1 Descriptive statistics: center, spread, shape

Describing a dataset means answering three questions: **around which value** do the observations lie (the center), **how far** are they from one another (the spread), and **what does** their distribution **look like** (the shape: symmetric or stretched, with or without extreme values). These three families of numbers are the **descriptive statistics**. They prove nothing: they **summarize**. But a good summary prevents half of all analysis mistakes, and a bad one (an average on its own, for example) creates plenty of them.

### 1.1.1 Summarizing order values: the center

To keep the calculations readable, let us start with **just nine orders**: the first nine recorded in the physical shop on April 15, 2025. Their values, in dollars, in the order in which they came in:

$$9.69,\;\; 207.56,\;\; 132.37,\;\; 258.83,\;\; 66.75,\;\; 22.56,\;\; 50.27,\;\; 48.74,\;\; 128.25.$$

**The mean** (or average) is the total divided by the number of observations:

$$\bar x=\frac{1}{n}\sum_{i=1}^{n}x_i=\frac{925.02}{9}=102.78\text{ dollars}.$$

It is the amount each order would have if we **shared the total out equally**. It is also the balance point: if we placed the nine amounts along a ruler, the ruler would balance at \$102.78.

**The median** is the middle value once the observations are sorted in increasing order: half of the orders are below it, half above. Let us sort them:

$$9.69,\;\; 22.56,\;\; 48.74,\;\; 50.27,\;\; \mathbf{66.75},\;\; 128.25,\;\; 132.37,\;\; 207.56,\;\; 258.83.$$

With nine values, it is the fifth one: **\$66.75**. (With an even number of values, we average the two middle ones.)

The two summaries differ by **\$36**, and this gap is a piece of information: a few large orders (\$207.56 and \$258.83) **pull the mean up** without touching the median. If we removed the \$258.83 order, the mean would drop to \$83.3 and the median to \$58.5; if we replaced it with \$2,588.30 (a misplaced decimal point), the mean would shoot up to \$361.6, while the median would not move. The median is **robust** to extreme values; the mean is not.

> 💡 **Mean and median in one picture.** The mean is the **center of gravity** of the distribution: it takes into account how far away each value is. The median is the **center of position**: it only looks at the order of the values. When the distribution is stretched to one side, the mean lets itself be dragged to that side; the median stays in the middle of the observations.

Two other summaries of the center are often useful. **The mode** is the most frequent value: it makes sense for a variable that takes few values (the number of lines per order), not for a dollar amount where almost every value is different (we then use the **modal class** of a histogram instead). **The trimmed mean** removes a percentage of the values at each end before averaging: it is a compromise between the mean (sensitive to extremes) and the median (which ignores them all).

Let us look at these four summaries over the shop's 36,395 orders.

```python
from scipy.stats import trim_mean
print(order_value.agg(["mean", "median"]).round(2).to_dict())
print("trimmed mean (5% removed at each end):", round(trim_mean(order_value, 0.05), 2))
print("mode of the number of lines per order:", lines.groupby("order_id").size().mode()[0])
```
<!--output-->
```text
{'mean': 100.38, 'median': 79.8}
trimmed mean (5% removed at each end): 92.44
mode of the number of lines per order: 2
```


The gap between mean and median shows up again at full scale: **\$100.38** against **\$79.80**, that is, a \$21 difference. The trimmed mean (\$92.44) falls between the two. And the most telling fact is that **61% of orders are below the mean**: most of the orders the owner sees go by are smaller than the shop's "average order". As for the number of lines per order, it is most often **2** (this is the mode, reached by 35% of orders).

#### Which summary should you report?

No summary is good in itself: a summary is suited to the **question asked**.

| Question | Suitable summary | Why |
|---------------------------|----------------|---------------------------|
| How much does an order bring in **on average**, to forecast a month's revenue? | the **mean** | total = mean × number of orders; the mean preserves the total |
| What does a **typical** customer spend per order? | the **median** | it is not pulled up by the large orders |
| Above what amount is an order "large"? | a **percentile** (for example the 95th: \$254) | we want a threshold, not a center |
| What is the most common number of lines per order? | the **mode** | a variable with few values |

For the owner, the honest answer is therefore: "the average order value is \$100; **but** one order in two is below \$80, and the largest 10% of orders make up **28%** of revenue all by themselves". The mean is for forecasting, the median for describing. The two together say something that neither says alone.

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercise 1.1.

### 1.1.2 Measuring spread

Two shops can have the same average order value of \$100: one with orders all between \$90 and \$110, the other with orders from \$5 to \$900. The center does not tell them apart. **Spread** measures how far the observations are from one another.

**The range** is the difference between the largest and the smallest value: $258.83-9.69=249.14$ dollars for our nine orders. Simple, but fragile: it depends on only two observations.

**The quartiles** cut the sorted observations into four equal parts. The first quartile $Q_1$ leaves 25% of the values below it, the third quartile $Q_3$ leaves 75%. With $n$ sorted values, the most common method (the one used by Excel's `QUARTILE.INC`, and by R and pandas by default) looks for the value at position $1+p\,(n-1)$, interpolating between two neighboring observations when the position is not a whole number. For $n=9$: $Q_1$ is at position $1+0.25\times8=3$, which gives **\$48.74**, and $Q_3$ at position $1+0.75\times8=7$, which gives **\$132.37**. **The interquartile range** (IQR) is $Q_3-Q_1=83.63$ dollars: it is the range of the middle 50% of values, unaffected by extremes.

**The variance and the standard deviation** measure the **typical** distance from the observations to the mean. We start from the deviations $x_i-\bar x$, square them (so that positive and negative deviations do not cancel out), add them up, and divide by $n-1$:

$$s^2=\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar x)^2,\qquad s=\sqrt{s^2}.$$

The calculation on our nine orders, with a mean of \$102.78:

| Order $x_i$ | Deviation $x_i-\bar x$ | Squared deviation |
|---:|---:|---:|
| 9.69 | −93.09 | 8,665.7 |
| 22.56 | −80.22 | 6,435.2 |
| 48.74 | −54.04 | 2,920.3 |
| 50.27 | −52.51 | 2,757.3 |
| 66.75 | −36.03 | 1,298.2 |
| 128.25 | 25.47 | 648.7 |
| 132.37 | 29.59 | 875.6 |
| 207.56 | 104.78 | 10,978.8 |
| 258.83 | 156.05 | 24,351.6 |
| **Sum** | 0 | **58,931.5** |

The deviations add up to 0 by construction (this is what defines the mean). The variance is $58{,}931.5/8\approx7{,}366.4$ (in squared dollars) and the standard deviation is $s=\sqrt{7{,}366.4}\approx\mathbf{85.83}$ dollars. The standard deviation is expressed in **the same unit** as the data, which makes it easy to interpret: an order is typically \$86 away from the mean.

> 💡 **Why divide by $n-1$ and not by $n$?** The deviations are measured from the mean **of the sample**, which is precisely the value that makes the sum of squared deviations as small as possible: they are automatically a little smaller than the deviations from the true (unknown) mean. Dividing by $n-1$ corrects this bias in the variance. We also say that, once the mean is known, **only $n-1$ deviations are free**: the last one follows from the others, since they add up to zero. With thousands of observations, the difference between $n$ and $n-1$ vanishes; with nine observations, it matters.

Finally, **the coefficient of variation** $\text{CV}=s/\bar x$ expresses the spread **relative** to the center. It lets you compare quantities with different units (order values in dollars and delivery times in days), provided they are positive and measured from a true zero: here, $85.83/102.78\approx0.84$.

Over all the orders:

```python
q1, q3 = order_value.quantile([0.25, 0.75])
print("quartiles:", round(q1, 2), round(q3, 2), "| interquartile range:", round(q3 - q1, 2))
print("standard deviation:", round(order_value.std(), 2), "| coefficient of variation:", round(order_value.std() / order_value.mean(), 2))
print("min and max:", order_value.min(), order_value.max())
```
<!--output-->
```text
quartiles: 42.9 135.4 | interquartile range: 92.5
standard deviation: 80.73 | coefficient of variation: 0.8
min and max: 2.32 987.9
```


The shop's order values have a standard deviation of **\$81** for a mean of \$100: a coefficient of variation of **0.80**, which is very high. The middle 50% of orders go from \$43 to \$135 (an IQR of \$92.50), while the smallest is worth \$2.32 and the largest \$988. There is a bit of everything, and that is why **the mean alone is a poor portrait** of the orders.

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercise 1.2.

### 1.1.3 Shape: skewness, tails, and outliers

The third aspect of a distribution is its **shape**. Let us draw the order values.


![The values of the shop's orders. Left, the histogram (classes of \$20): the distribution is stretched to the right, and the mean (orange) is larger than the median (violet). Right, the box plot: the box goes from the first to the third quartile, the line inside it is the median, and the points above the whisker are the values that the 1.5 interquartile range rule calls "outliers".](figures/ch01-order-values.png)

The histogram has the typical look of amounts: a **peak on the left** (many small orders) and a **long tail on the right** (a few very large orders). We say that the distribution is **right-skewed**. The **box plot** sums up the same information: the box contains the middle half of the orders ($Q_1$ to $Q_3$), the thick line is the median, the whiskers extend to the farthest values that are not considered extreme, and the isolated points are the extremes.

We measure asymmetry with the **coefficient of skewness**, the average of the standardized deviations raised to the third power:

$$g_1=\frac{1}{n}\sum_{i=1}^{n}\left(\frac{x_i-\bar x}{s}\right)^3.$$

(In this basic version, $s$ is computed by dividing by $n$.) It is 0 for a symmetric distribution, positive when the tail is on the right, and negative when it is on the left. The **kurtosis** (here the "excess" kurtosis: 0 for a normal curve) measures the weight of the **tails**: it is large when there are more extreme values than a normal curve would predict. Excel (`SKEW`, `KURT`) and pandas use the same version, corrected for small samples.

```python
print("skewness:", round(order_value.skew(), 2), "| kurtosis (excess):", round(order_value.kurt(), 2))
```
<!--output-->
```text
skewness: 1.85 | kurtosis (excess): 5.8
```

#### Outliers: a rule, not a verdict

When is a value an "outlier"? **Tukey's** rule (the one that draws the whiskers) calls extreme any value lying more than **1.5 interquartile ranges** beyond the quartiles:

$$x<Q_1-1.5\times\text{IQR}\qquad\text{or}\qquad x>Q_3+1.5\times\text{IQR}.$$

For our nine orders, the upper bound is $132.37+1.5\times83.63\approx257.8$ dollars: the \$258.83 order exceeds it **by one dollar**. For all the orders together, the lower bound is negative (no order can be "too small") and the upper bound is:


135.40 + 1.5 × 92.50 = **\$274.15**. Beyond it, the rule flags **1,400 orders**, or 3.8% of the total; the skewness is **1.85** and the kurtosis **5.8**, which confirms a heavy right tail.

> ⚠️ **"Outlier" does not mean "wrong".** Tukey's rule flags **unusual** values, not errors. A \$700 order from a customer who is furnishing a living room is perfectly valid; a \$2,588.30 order because the decimal point slipped is a typing error. Faced with an extreme value, ask yourself **three questions, in this order**: is it an *error* (to be corrected or removed)? Is it a *legitimate but rare* case (to be kept, knowingly)? Or is it a case of **another kind** (a business order, a reseller) that deserves a separate analysis? We **never delete** a value just because it is large, and we always say what we did.

The **five-number summary** (minimum, $Q_1$, median, $Q_3$, maximum) is the most economical portrait of a distribution: 2.32, 42.90, 79.80, 135.40, 987.90. It shows the skewness at a glance: the median is closer to $Q_1$ than to $Q_3$, and the maximum is very far from $Q_3$.

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercise 1.3.

### 1.1.4 When averages lie

An average is a simple calculation, which is what makes it dangerous: we compute it without thinking about **what it is averaging**. Two pitfalls come back again and again.

#### The average of averages

The owner asks: "What is the shop's return rate?" You have the rate of each of the three channels, computed on the lines sold in 2023-2025:

| Channel | Lines sold | Lines returned | Return rate |
|---|---:|---:|---:|
| Shop | 39,362 | 1,211 | 3.08% |
| Social | 9,071 | 605 | 6.67% |
| Website | 35,472 | 3,186 | 8.98% |

Averaging the three rates gives 6.24%. But the rate of **the whole business** is the total number of returns divided by the total number of lines: 5,002 / 83,905 = **5.96%**. The gap (0.28 percentage points) comes from the fact that the simple average treats the three channels **as equals**, although they do not carry the same weight: the `Shop` channel sells nearly half of the lines, and its rate is the lowest. **An average of percentages must be weighted** by the size of each group (this is the weighted average, detailed in section 1.5.3). The practical rule: **always go back to the totals** (returns and lines), never to the ratios.


#### Simpson's paradox

The second pitfall is more unsettling: **a pattern seen in the whole can be reversed in every subgroup**. Here is an example that is deliberately made up (the numbers do not come from the shop's data). The shop tested two email campaigns, A and B, on 1,500 customers each. We count the customers who bought something within the week, separating loyal customers (who hold a loyalty card) from new ones:

| | Campaign A | | Campaign B | |
|---|---:|---:|---:|---:|
| | sent | purchases | sent | purchases |
| Loyal customers | 1,200 | 240 (20%) | 300 | 66 (22%) |
| New customers | 300 | 15 (5%) | 1,200 | 78 (6.5%) |
| **Overall** | 1,500 | 255 (**17.0%**) | 1,500 | 144 (**9.6%**) |

In **each** group, campaign B converts better (22% against 20% for loyal customers, 6.5% against 5% for new ones). And yet, **overall**, A wins by a wide margin (17.0% against 9.6%). There is no calculation error: campaign B was sent mostly to new customers, who by nature buy much less. The **type of customer** is a **confounder**: it is linked both to the campaign received and to the result. To compare the campaigns fairly, let us give both the same mix, half loyal and half new: A would reach $(20+5)/2=12.5\%$ and B $(22+6.5)/2=14.25\%$. B is ahead, as in each group. (Whether such small gaps could be due to chance is another question, for section 1.3.)


The lesson is not "you should always split the data" (you can split forever and find anything you like), but: **before comparing groups, ask yourself whether they are comparable**. Sections 1.3 and 1.4 will come back to this question, which is at the heart of data analysis.

> ✅ **Key takeaways.** (1) The mean and the median answer different questions: the mean preserves the total, the median describes the typical case. (2) A center without a spread is not a summary. (3) An extreme value is a question, not an error. (4) An average of ratios is computed from the totals; a comparison of groups requires comparable groups.

> 📒 **Practice.** Workbook, chapter 1: application 1.2, exercises 1.4 and 1.5.

### 1.1.5 The same numbers in Excel and in R

A number that comes out of a single tool is a number that still needs checking. Let us see how to get the same summaries in **Excel** and in **R**, and why they agree.

In Excel, we type the nine order values in a column, and each summary is then a formula. Here is the sheet with its formulas; they were **checked by having LibreOffice Calc compute them**, and the drawing is a mock-up (it is not a screenshot of Excel).


![Mock-up of an Excel sheet: the nine order values in column A, and the summaries computed by formulas (columns C to E). The mock-up is drawn from the values computed by LibreOffice Calc: it is not a screenshot of Excel.](figures/ch01-excel-summary.png)

The results agree with the calculation by hand: \$102.78, \$66.75, \$48.74, \$132.37, \$85.83. Three remarks on reading them:

- `QUARTILE.INC` uses the "inclusive" interpolation seen above (position $1+p(n-1)$); there is also `QUARTILE.EXC` (position $p(n+1)$), which gives **other quartiles** on small datasets. Always state which version you are using.
- `STDEV.S` divides by $n-1$ (standard deviation of a sample); `STDEV.P` divides by $n$. On a sample, the first one is the one you need.
- `TRIMMEAN(range, proportion)` removes the stated proportion **in total** (half on each side) and rounds the number of removed values down to an even number: with 9 values and 0.25, we remove 2.25 → 2 values (the smallest and the largest); the trimmed mean in the sheet is therefore computed on 7 values.

In R, the same summaries take a few lines. Let us compute them on the orders of **the year 2025** (the same file, another tool):

```r
orders <- read.csv("data/orders.csv"); lines <- read.csv("data/order_lines.csv")
order_value <- tapply(lines$amount, lines$order_id, sum)
v25 <- order_value[as.character(orders$order_id[substr(orders$order_date, 1, 4) == "2025"])]
c(mean = mean(v25), median = median(v25), std_dev = sd(v25))
quantile(v25, c(0.25, 0.75))      # type 7: same method as pandas and QUARTILE.INC
```
<!--output-->
```text
     mean    median   std_dev 
102.32996  81.61500  82.32644 
   25%    75% 
 44.09 137.72 
```


In pandas, on the same 12,946 orders of 2025: mean **102.33**, median **81.62**, standard deviation **82.33**, quartiles 44.09 and 137.72. These are the numbers R has just printed (up to rounding in the display). That the three tools agree is not a formality: it is the first **cross-check**, which this book practices as often as it can. When two tools give two results, the difference is almost always a **convention** (inclusive or exclusive quartiles, $n$ or $n-1$) or **different data** (filtered rows, empty values), and you have to find it before you publish.

> 🧭 **In practice.** Excel to explore and share, SQL to query large volumes, Python or R to automate and reproduce: chapter 2 covers Excel, chapter 3 SQL, and chapter 4 Python and R. This volume teaches you to **move from one to another** while finding the same numbers.

> 📒 **Practice.** Workbook, chapter 1: application 1.3.


## 1.2 Distributions and the normal curve

Saying that the average order value is \$100 does not tell us **what share** of orders exceeds \$200. To answer this kind of question, we need to know how the values are spread out, that is, their **distribution**. This section presents the few distributions that are enough to describe most of what you meet in business: **counts** (returns, orders), **measurements** (ages), and **amounts**. It also teaches you to recognize when none of these models fits, which happens more often than people think.

### 1.2.1 What is a distribution?

A **distribution** describes **how often** each value (or each interval of values) appears. There are two large families:

- a **discrete** variable only takes isolated values (the number of lines in an order: 1, 2, 3…); its distribution is the list of the probabilities $P(X=k)$;
- a **continuous** variable takes every value in an interval (an order value in dollars, a temperature); we no longer speak of the probability of one exact value (it is zero) but of the probability of falling **within an interval**, which is the **area** under a curve called the **density**.

A histogram is the **observed** picture of a distribution; a theoretical distribution (binomial, Poisson, normal…) is a **model** of it, that is, a formula with one or two parameters that reproduces the shape. The model is handy: it lets us compute probabilities that cannot be read directly from the data (the probability of a rare event, for example), provided that **its assumptions hold**.

The simplest distribution is the **uniform** one: every value has the same probability. The minute at which an order is placed (from 0 to 59) is a good example: nothing sets 5:03 p.m. apart from 5:48 p.m. Orders fall in the first fifteen minutes of the hour with a frequency of 25.0%, very close to the 25% predicted by the uniform distribution ($15/60$).


### 1.2.2 Counting: the binomial and Poisson distributions

#### The binomial distribution: how many returns out of $n$ lines?

The owner wants to know whether a batch of **50 lines sold on the website** can contain 10 returns or more, which would be a warning sign. The website's return rate is 8.98%. Each line is returned or not (two outcomes), independently of the others, with the same probability $p$: this is the setup of the **binomial** distribution with parameters $n=50$ and $p=0.0898$.

The probability of getting exactly $k$ returns is

$$P(K=k)=\binom{n}{k}\,p^k\,(1-p)^{n-k},\qquad E(K)=np,\qquad \text{Var}(K)=np(1-p).$$

The coefficient $\binom nk=\frac{n!}{k!\,(n-k)!}$ counts the ways of choosing which lines are returned. Let us work out the two simplest cases by hand: **no return** ($k=0$), $P(K=0)=(1-p)^{50}=0.9102^{50}$, which is about 0.0091, or 0.9%; and the **expected** number of returns, $np=50\times0.0898=4.49$, with a standard deviation $\sqrt{np(1-p)}$ of 2.02. Getting 10 returns or more therefore means being more than two standard deviations away from the mean: a possible but rare event.

```python
from scipy.stats import binom
print("P(0 returns):", round(binom.pmf(0, 50, 0.0898), 4))
print("P(10 returns or more):", round(binom.sf(9, 50, 0.0898), 4))      # sf(9) = P(K > 9)
```
<!--output-->
```text
P(0 returns): 0.0091
P(10 returns or more): 0.0123
```

To **check** that the model describes the data well, we draw 50 website lines at random from the shop's data, 20,000 times, and count the returns. The left-hand chart below compares the observed frequencies with the probabilities of the model: they match almost perfectly. The observed frequency of "10 returns or more" is 1.24%, against 1.23% expected.


#### The Poisson distribution: how many extra lines in an order?

When we **count events in an interval** (a day, an order, an hour) and these events occur **independently** and at a constant average rate $\lambda$, we get the **Poisson** distribution:

$$P(N=k)=e^{-\lambda}\,\frac{\lambda^k}{k!},\qquad E(N)=\text{Var}(N)=\lambda.$$

Its signature is that **the variance equals the mean**. Let us check this on a simple case: the number of lines **beyond the first one** in an order (number of lines minus one). Its mean is 1.31 and its variance 1.31: two nearly equal numbers, which is a good sign. By hand, with $\lambda=1.3$: $P(N=0)=e^{-1.3}\approx0.273$, $P(N=1)=1.3\,e^{-1.3}\approx0.354$, $P(N=2)=\frac{1.3^2}{2}e^{-1.3}\approx0.230$. The right-hand chart compares the observed frequencies with the Poisson distribution: the agreement is excellent.


![Two counting distributions against the shop's data. Left: the number of returns in a batch of 50 website lines (blue bars: 20,000 draws from the data; orange dots: binomial distribution). Right: the number of extra lines in an order (bars: observed frequencies; dots: Poisson distribution with the same mean).](figures/ch01-counts.png)

#### When the Poisson distribution no longer fits

Let us now apply the same distribution to a related quantity, the **number of orders per day**. The mean is 33.2 orders, but the variance is 169: **5.1 times** the mean. This is no longer Poisson. The reason is that the days are not comparable: a Saturday in December, just before the holidays, has nothing in common with a Tuesday in August. The Poisson distribution assumes a **constant rate**; here, the rate changes every day, and mixing different rates **inflates the variance**.

If we restrict ourselves to **comparable** days (the Tuesdays without promotion in September and October, over three years), the variance/mean ratio falls to 1.3, much closer to 1 (it stays a little above, because business grows from year to year; and with only 27 days, the estimate itself is noisy). The lesson is a general one: **a model is valid only where its assumptions hold**, and comparing the variance with the mean is a quick test for the Poisson distribution.


### 1.2.3 The normal curve

The **normal** distribution (or Gaussian distribution, the "bell curve") is the most famous of all. It is described by two parameters: the **mean** $\mu$ (the center of the bell) and the **standard deviation** $\sigma$ (its width). Its density is

$$f(x)=\frac{1}{\sigma\sqrt{2\pi}}\exp\!\left(-\frac{(x-\mu)^2}{2\sigma^2}\right).$$

There is no need to memorize the formula. What you should remember is **three properties**: the curve is **symmetric** around $\mu$; it is **entirely determined** by $\mu$ and $\sigma$; and it follows the **68-95-99.7** rule:

- about **68%** of the values lie within **1 standard deviation** of the mean;
- about **95%** within **2 standard deviations**;
- about **99.7%** within **3 standard deviations**.

The age of the shop's customers is an example. Over the 6,000 customers, the mean age is 43.3 years and the standard deviation 13.7 years. The rule predicts 68% of customers between 30 and 57 years old; we observe **66.3%**. Within two standard deviations (from 16 to 71) we observe **97.4%** (predicted: 95%), and within three, **99.8%** (predicted: 99.7%). The agreement is good: age is roughly normal here. (The isolated peak at age 18, visible in the figure, is an artifact of the simulation: "younger" customers were brought up to 18. In real data, such a peak signals a **cutoff** or a default value, and deserves a check.)


![The age of customers (histogram, gray outline) and the normal curve with the same mean and the same standard deviation (orange). The three blue areas correspond to ±1, ±2, and ±3 standard deviations: under the normal curve, they contain about 68%, 95%, and 99.7% of the values.](figures/ch01-normal.png)

#### The $z$-score: measuring in standard deviations

How can we say that a 70-year-old customer is "very old" for this customer base? By placing them **relative to the mean, in number of standard deviations**. This is the **$z$-score**:

$$z=\frac{x-\mu}{\sigma}.$$

For age 70: z = (70 − 43.3) / 13.7 ≈ 1.95.

A score of 1.95 means that the customer is almost two standard deviations **above** the mean. Normal distribution tables (or the Excel formula `=NORM.S.DIST(1.95,TRUE)`, where `TRUE` asks for the cumulative probability) give the probability of being below a given $z$-score: for $z=1.95$, **97.4%** (this is the customer's **percentile**). About **2.5%** of customers should therefore be 70 or older if age were exactly normal; we observe **3.1%**. The $z$-score has a precious advantage: it lets us **compare quantities with different units** (an order of \$250 and an age of 70) by bringing them to the same scale.

> 💡 **Why is the normal curve everywhere?** When we **add up** (or average) many small independent influences, the result is approximately normal, even if each influence is not. This is what the **central limit theorem** establishes, and section 1.3 illustrates it. That is why repeated measurement errors, or the heights of adults of the same sex, often follow a bell curve, and why the **means** of large enough samples are approximately normal, almost whatever the shape of the original data. (The ages of our customers form a bell because the simulation was built that way; in a real population, ages often do not.)

### 1.2.4 When the normal curve does not fit

Order values, on the other hand, are **not** normal: as we saw, their histogram is stretched to the right (skewness 1.85). A normal model fitted to these orders would predict **negative** order values. How can we **check** this other than "by eye"? With a **quantile-quantile plot** (Q-Q plot). We compare each quantile of the data with the corresponding quantile of the normal distribution: if the data are normal, the points line up along a straight line; a bend reveals the departure.


![Quantile-quantile plots. Left, the order values: the points clearly leave the line (the right tail is much longer than that of a normal distribution). Right, their logarithm: the alignment is much better, but not perfect (at both ends the points fall below the line: there are more very small orders, and fewer very large ones, than a normal distribution of the logarithm predicts).](figures/ch01-qq.png)

The order values form a very clear curve (correlation with the line of 0.925); their **logarithm** lines up much better (0.986). When the logarithm of a variable is roughly normal, the variable is called **log-normal**: this is the typical case of amounts, incomes, and company sizes, which result from **multiplying** effects (a price times a quantity, times a discount…) rather than adding them. The normal model would predict 11% of negative orders, which is absurd; the log-normal model cannot. Yet the plot shows that the log-normal is itself **only an approximation** (remaining skewness of −0.71): very small orders are more numerous than the model predicts (1.2% of orders are below \$5, against 0.1% predicted), and very large ones less numerous.

What should you do with a variable that is not normal? Three approaches are common. You can **transform** it (the logarithm) to get back to a bell. You can **change the summary**: median and percentiles instead of mean and standard deviation, which assumes no particular shape. Or you can **assume nothing** and let the data speak (simulation, so-called "nonparametric" methods). What matters is **not to apply** a 68-95-99.7 rule **by reflex** to a variable that is not bell-shaped.

#### Which distribution for which phenomenon?

| Phenomenon in the shop | Plausible distribution | Parameters | What to check |
|------------------|------------------------|------------------------|------------------|
| Minute of an order | uniform | none | equal frequencies |
| Returns among $n$ lines | binomial | $n$, $p$ (9.0% for the website) | independence, constant $p$ |
| Extra lines per order | Poisson | $\lambda$ (1.3) | variance ≈ mean |
| Orders per day | Poisson **within a homogeneous group of days** | a varying $\lambda$ | variance ≈ mean within the group |
| Age of customers | normal | $\mu$ (43 years), $\sigma$ (14 years) | Q-Q plot, symmetry |
| Value of an order | skewed; log-normal as a first approximation | mean and standard deviation of the logarithm | Q-Q plot of the logarithm |

> ✅ **Key takeaways.** (1) A theoretical distribution is a model of the shape of the data; it lets you compute probabilities, **if its assumptions hold**. (2) Binomial to count successes out of $n$ trials, Poisson to count events in an interval (variance = mean). (3) The normal curve is described by $\mu$ and $\sigma$; the $z$-score measures in standard deviations; the 68-95-99.7 rule only makes sense for a bell-shaped variable. (4) Amounts are skewed: take the logarithm, or summarize with the median and percentiles; check with a Q-Q plot.

> 📒 **Practice.** Workbook, chapter 1: application 1.4, exercises 1.6 and 1.7.


## 1.3 Sampling and sampling error

Almost every analysis rests on a **sample**: some of the customers, some of the orders, some of the answers to a survey, from which we want to draw a conclusion about **the whole**. The owner asks: "You looked at 100 orders and found an average of \$98: could the real number be \$110?" To answer, we need to know how far a number computed on a part can be from the "true" number. That is the subject of this section: **quantifying the error due to the luck of the draw**, then recognizing the errors that chance does not explain.

### 1.3.1 Population, sample, parameter, statistic

Four words are enough for everything that follows.

- The **population** is the whole we want to draw conclusions about (all the orders of 2025, all the shop's customers).
- The **sample** is the part actually observed, of size $n$.
- A **parameter** is a characteristic of the population (the mean $\mu$ of the 2025 order values), fixed but generally unknown.
- A **statistic** is a characteristic of the sample (the mean $\bar x$ of the 100 orders observed), known, but **which changes from one sample to the next**.

We use the statistic $\bar x$ to **estimate** the parameter $\mu$. The **sampling error** is the gap $\bar x-\mu$ due solely to the fact that we have not seen the whole population: another draw of 100 orders would have given another $\bar x$.

This shop has a luxury you will rarely have: all 12,946 orders of 2025 are in the file, and their average value is **\$102.33**. Here, for a question about 2025, there is therefore no sampling to do. We will nevertheless **pretend** that we can only see 100 orders, because it is the best way to watch the method at work: we know the exact answer, so we can judge the estimate. Two important remarks before we start:

- **A census is not the end of uncertainty.** The orders of 2025 are a complete population for describing 2025; they are **a sample** of what 2026 will be. As soon as we generalize to the future ("the average order value will be…"), we are back in a sampling situation.
- **"Population" is a choice made by the analyst**, not a given: if the question is about active customers, people who signed up years ago and never came back are not part of the population.

### 1.3.2 Sampling error in action

Let us simulate the work of an analyst who only sees 100 orders. We draw 100 orders of 2025 at random, compute their mean, and **start again 1,000 times**.

```python
import numpy as np
rng = np.random.default_rng(1)
ids25 = orders.loc[orders["order_date"] >= "2025-01-01", "order_id"]
pop = order_value.loc[ids25].values                 # the population: all the order values of 2025
means = [rng.choice(pop, 100, replace=False).mean() for _ in range(1000)]
print("mean of the means:", round(np.mean(means), 2), "| true mean:", round(pop.mean(), 2))
print("standard deviation of the means:", round(np.std(means), 2), "| σ/√n:", round(pop.std() / 10, 2))
```
<!--output-->
```text
mean of the means: 102.17 | true mean: 102.33
standard deviation of the means: 8.11 | σ/√n: 8.23
```


Three observations. First, **the 1,000 means are all over the place**: from \$79.5 to \$132.1, while the true mean is \$102.3. Second, they are **centered on the true value** (their mean is \$102.17): drawing at random creates no bias. Finally, their spread, called the **standard error**, is \$8.11: very close to $\sigma/\sqrt n$ (\$8.23). This is the central formula of this section:

$$\text{standard error of }\bar x=\frac{\sigma}{\sqrt n}.$$

The standard error tells us **how far the mean of a sample typically is from the true mean**. It decreases with the **square root** of $n$: to halve the error, you must **quadruple** the sample; to divide it by 10, you must multiply the sample by 100. Returns diminish fast. Here are the observed error and the predicted error for four sample sizes:

| Size $n$ | Observed standard error (1,000 draws) | $\sigma/\sqrt n$ |
|---:|---:|---:|
| 10 | \$25.4 | \$26.0 |
| 30 | \$14.8 | \$15.0 |
| 100 | \$8.3 | \$8.2 |
| 400 | \$4.1 | \$4.1 |


> 💡 **The law of large numbers.** As $n$ grows, $\bar x$ gets closer to $\mu$. This is what the standard error says: it tends to zero. In practice: the mean of 10 orders drawn at random is \$68.3, that of 100 orders \$98.1, that of 1,000 orders \$97.2, and that of all 12,946 orders \$102.3 (the approach is not steady: an occasional step back is normal). But the law does not say **how fast**: that is the job of the standard error. And it assumes a **random draw**: the *first* 1,000 orders of the year (in January, during the winter sales) have an average value of \$92.6, far from the truth. That is not a sample, it is a slice of the calendar.


#### The shape of the distribution of means: the central limit theorem

Order values themselves have a very skewed distribution. But let us look at the distribution of the **means** of several orders.


![The central limit theorem on the order values of 2025. Left, the distribution of a single order (very skewed). Then the distribution of the mean of 5, 30, and 200 orders, over 2,000 draws each: it becomes more and more symmetric and gets closer to the normal curve (orange) with mean μ and standard deviation σ/√n.](figures/ch01-clt.png)

With 5 orders, the distribution of the mean is still stretched to the right (skewness 0.88); with 30, it is already much less so (0.43); with 200, it hugs the normal curve (0.04). This is the **central limit theorem**: **the mean of a large number of independent observations approximately follows a normal distribution, whatever the shape of the original data**, with mean $\mu$ and standard deviation $\sigma/\sqrt n$. It is what justifies most of the confidence intervals and tests in the chapters that follow. In return, it requires $n$ to be large enough: the more skewed the original distribution, the more observations you need (a few dozen already give a decent approximation here; for amounts concentrated on a few big customers, you would need many more).

> 📒 **Practice.** Workbook, chapter 1: application 1.5, exercise 1.8.

### 1.3.3 The confidence interval of a mean

A mean alone is a **point** estimate: we cannot tell whether it is precise. A **confidence interval** (CI) adds a range to it. Since $\bar x$ is approximately normal, centered on $\mu$ with standard deviation $\sigma/\sqrt n$, 95% of samples give a mean within about **two standard errors** of the true value. Hence the interval:

$$\bar x\;\pm\;t\,\frac{s}{\sqrt n},$$

where $s$ is the standard deviation of the sample (we do not know $\sigma$) and $t$ is a coefficient (1.96 for a large $n$; a little more for a small $n$, from **Student's $t$ distribution**: 2.306 for $n=9$).

**By hand, on our nine orders** (mean \$102.78, standard deviation \$85.83): the standard error is $85.83/\sqrt9=28.61$ dollars and the margin of error $2.306\times28.61\approx65.97$ dollars, hence the interval **[\$36.8, \$168.8]**. It is **huge**, and that is as it should be: with nine widely spread orders, we know almost nothing about the true average order value. (With so few observations, and skewed ones at that, even the 95% level is only approximate.)

With a sample of **100 orders** of 2025, drawn at random:

```python
from tools_ch01 import mean_ci
sample = np.random.default_rng(12).choice(pop, 100, replace=False)
low, high = mean_ci(sample)
print("mean:", round(sample.mean(), 2), "| 95% CI: [", round(low, 1), ",", round(high, 1), "]")
```
<!--output-->
```text
mean: 110.94 | 95% CI: [ 92.9 , 129.0 ]
```


We found \$110.9 with a standard deviation of \$91.1; the 95% interval is [\$92.9, \$129.0], with a **half-width of \$18.1**. The true mean (\$102.3) is indeed inside the interval. So the owner can be told: with 100 orders, the average order value is known to within about **plus or minus \$18**, or 16%. With an observed average of \$98 and the same precision, "\$110" would therefore not be ruled out: it would lie inside the interval.

#### What does "95%" mean?

The "95%" does **not** describe the probability that $\mu$ is in *this* interval (once the interval is computed, $\mu$ is in it or it is not). It describes the **method**: if we repeated the sampling a great many times, **95% of the intervals built this way would contain** the true value. Let us check: we build 1,000 intervals from 1,000 samples of 100 orders.


![Forty 95% confidence intervals, each built on a different sample of 100 orders. The vertical line is the true mean; the blue intervals contain it, the red ones miss it.](figures/ch01-ci.png)

Of the 1,000 intervals, **94.2%** contain the true mean: 58 miss it, slightly more than the 50 expected. With 1,000 draws, a gap of this size can come from chance alone; the skewness of order values may also play a part, since the central limit theorem is only an approximation. Among the first 40, shown in the figure, the ones in red miss it: that is the **price** of a confidence level of 95% and not 100%. To aim for 99%, we widen the interval (coefficient 2.58 instead of 1.96); to get a narrower interval, we pay with a lower confidence level, or with a larger sample.

> ⚠️ **Three wrong readings to avoid.** (1) "There is a 95% chance that $\mu$ is in the interval": the randomness is in the sample, not in $\mu$. (2) "95% of orders are in the interval": the interval is about the **mean**, not about individual orders, which range from \$2 to \$988. (3) "Two overlapping intervals prove that there is no difference": it is subtler than that, and it is the subject of the tests in Volume III.

### 1.3.4 The confidence interval of a proportion

Many business questions are about a **proportion**: the return rate, the share of satisfied customers, the open rate of an email. The owner asks: "Out of 400 website lines, 36 were returned: is the rate 9%?" The observed figure is $\hat p=36/400=9.0\%$. Its standard error is

$$\text{standard error}(\hat p)=\sqrt{\frac{\hat p\,(1-\hat p)}{n}}=\sqrt{\frac{0.09\times0.91}{400}}\approx0.0143,$$

and the 95% interval is $\hat p\pm1.96\times0.0143$, that is, 9.0% ± 2.8 percentage points: **[6.2%, 11.8%]**. Even with 400 lines, the return rate is known only to within nearly three percentage points, which is a lot for a rate of 9%. Let us see what a draw of 400 lines from the data gives.

```python
from tools_ch01 import proportion_ci
web = lines.merge(orders[["order_id", "channel"]], on="order_id").query("channel == 'Website'")
returned = web["line_id"].isin(pd.read_csv("data/returns.csv")["line_id"]).values
draw = np.random.default_rng(8).choice(returned, 400, replace=False)
print("observed rate:", round(draw.mean(), 4), "| Wald CI:", np.round(proportion_ci(draw.sum(), 400), 4))
```
<!--output-->
```text
observed rate: 0.0975 | Wald CI: [0.0684 0.1266]
```


Of these 400 lines, 39 were returned: 9.75%, with an interval of [6.8%, 12.7%]. The return rate of the website as a whole is 8.98%. When the proportion is **close to 0 or 1**, or the sample is small, the "Wald" interval above (symmetric around $\hat p$) becomes unreliable (it can even drop below 0%); the **Wilson** interval, which is slightly asymmetric, gives [7.2%, 13.1%] here, and it is the one to prefer. Above all, remember the **order of magnitude**: for a proportion near 50%, the margin is about $1/\sqrt n$ (3 percentage points for $n=1{,}000$, 5 for $n=400$).


### 1.3.5 How many observations do you need?

Before a survey, one question dominates: **what sample size** do we need to reach a given precision? We turn the formulas around. For a **mean** and a desired margin of error $e$:

$$n=\left(\frac{1.96\,\sigma}{e}\right)^2.$$

We always round up to the next whole number. To know the average order value to within plus or minus \$5, with a standard deviation of \$82.3, we need $n=(1.96\times82.3/5)^2$, that is, **1,041 orders**. At ±\$10, we need a quarter of that: 261. For a **proportion** $p$ and a margin $e$:

$$n=\frac{1.96^2\;p\,(1-p)}{e^2}.$$

For a return rate of about 9%, known to within ±2 percentage points, we need $n=1.96^2\times0.09\times0.91/0.02^2$, that is, **787 lines**; within ±1 point, **3,147**. If we know nothing about $p$, we take the worst case, $p=0.5$ (where the product $p(1-p)$ is largest): ±3 points then require 1,068 respondents (1,067.1 before rounding up), the classic figure of opinion polls.


Two points of method. First, **these formulas assume a sample drawn at random from a population much larger** than the sample itself. When the sample is a sizable fraction of the population (say more than 5%), the error is smaller: we multiply it by the **finite population correction** $\sqrt{(N-n)/(N-1)}$. For 400 orders drawn from 12,946, it is 0.984 (negligible); for 5,000 orders, 0.78. Second, **precision has a cost that grows very fast**: going from ±\$10 to ±\$5 takes four times as many orders, and from ±\$5 to ±\$2.50 four times as many again. It often pays more to **draw a small sample well** than to enlarge a bad one, which brings us to the last question.


### 1.3.6 Biases, which size does not fix

Everything so far in this section measures the error due **to chance**. It disappears as $n$ grows. There is another kind of error, **bias**, which **never** disappears with size: it comes from the **way** the sample was put together, and a large biased sample simply gives a wrong answer **with great confidence**.

Here is an example from the shop. The owner wants to know: "**On average, how many orders does a customer place in three years?**" There are two ways to question the data:

- **Method A**: draw 300 customers at random from the list of the 6,000 registered customers and count their orders.
- **Method B**: draw 300 *orders* at random ("the customers we meet at the checkout") and count, for each one, the orders of its customer.

Method B seems natural ("we take people who buy"); but a customer who orders 40 times is **40 times as likely** to be met as a customer who orders only once. Loyal customers are overrepresented.


![Two ways of estimating the average number of orders per customer, with 1,000 samples of 300 each. Method A (blue), which draws customers from the list, is centered on the truth (black line). Method B (orange), which draws orders, is centered far above it: the bias does not depend on the size of the sample.](figures/ch01-bias.png)

The truth is **6.07 orders per customer** (counting the 1,194 registered customers who never ordered). Method A gives 6.06 on average, with a standard error of 0.44: no bias. Method B gives **15.88** on average, more than two and a half times the truth. And it is not a matter of size: with 3,000 orders drawn by method B, the 95% confidence interval becomes [15.6, 16.5], **very narrow and very wrong**. It is the perfect picture of being "precisely wrong".

The same mechanism is at work everywhere: the survey of customers who **agreed** to answer (the unhappy and the enthusiastic respond more than the indifferent), the analysis of customers who are **still active** (those who left are forgotten), the study of **success stories** only. Section 5.3 comes back to it in the context of surveys.

> ⚠️ **Sampling error, bias, measurement error: three different things.** **Sampling error** comes from the luck of the draw; it decreases as $1/\sqrt n$ and is quantified by the confidence interval. **Selection bias** comes from the way the sample is put together; it does not decrease with $n$ and does **not** show in the confidence interval. **Measurement error** comes from the way we observe (a typing error, a badly worded question, a faulty sensor); when it always pushes in the same direction, it too persists as $n$ grows. A narrow interval only guarantees that little is left to chance, **never** that there is no error.

> ✅ **Key takeaways.** (1) A sample statistic varies from one draw to the next; its standard deviation is the standard error, $\sigma/\sqrt n$ for a mean (to halve it, quadruple $n$). (2) The central limit theorem makes the mean approximately normal, hence the interval $\bar x\pm t\,s/\sqrt n$; "95%" describes the method, not a probability about $\mu$. (3) A proportion has standard error $\sqrt{\hat p(1-\hat p)/n}$; $n$ is found by turning the formula around. (4) No sample size fixes a selection bias: always ask "**how did these observations get into my file?**".

> 📒 **Practice.** Workbook, chapter 1: applications 1.5 and 1.6, exercises 1.9 and 1.10.


## 1.4 Correlation and causation

Here is the question that comes up in every company: "On days when we spend more on advertising, we sell more. So advertising works, right?" The first half of the sentence is an observation about the data (a **correlation**); the second is a **claim about the world** (a **causation**). We move from one to the other far faster than we should. This section teaches you to measure a relationship, to read it correctly, and then to ask what produces it.

### 1.4.1 Measuring a relationship: covariance and correlation

For two quantities measured on the same days (advertising spend $x$ and the number of orders $y$), the **covariance** averages the products of the deviations from the mean:

$$\text{cov}(x,y)=\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar x)(y_i-\bar y).$$

It is positive when $x$ and $y$ tend to be above or below their means **together**, negative when one is high while the other is low. But its scale depends on the units (dollars × orders). So we divide it by the two standard deviations to get **Pearson's correlation coefficient**, which has no unit and lies between $-1$ and $+1$:

$$r=\frac{\text{cov}(x,y)}{s_x\,s_y}=\frac{\sum(x_i-\bar x)(y_i-\bar y)}{\sqrt{\sum(x_i-\bar x)^2\;\sum(y_i-\bar y)^2}}.$$

$r=+1$: the points lie exactly on an increasing straight line; $r=-1$: on a decreasing one; $r=0$: no **linear relationship**. The square $r^2$ can be read as the share of the variation of $y$ that is "shared" with that of $x$ along the line.

**By hand on six days.** Let us take six days of November 2025, starting on Monday the 3rd: advertising spend (rounded to the dollar) and number of orders.

| Day | $x$ (ads, \$) | $y$ (orders) | $x-\bar x$ | $y-\bar y$ | product |
|---|---:|---:|---:|---:|---:|
| 1 | 242 | 32 | −153.2 | −14.3 | 2,195.4 |
| 2 | 358 | 45 | −37.2 | −1.3 | 49.6 |
| 3 | 374 | 32 | −21.2 | −14.3 | 303.4 |
| 4 | 583 | 41 | 187.8 | −5.3 | −1,001.8 |
| 5 | 325 | 58 | −70.2 | 11.7 | −818.6 |
| 6 | 489 | 70 | 93.8 | 23.7 | 2,220.7 |
| **Sum** | | | 0 | 0 | **2,948.7** |

(The products are computed before the deviations are rounded.) With $\bar x=395.2$ dollars, $\bar y=46.3$, $\sum(x-\bar x)^2=74{,}298.8$, and $\sum(y-\bar y)^2=1{,}137.3$:

$$r=\frac{2{,}948.7}{\sqrt{74{,}298.8\times1{,}137.3}}=\frac{2{,}948.7}{9{,}192.4}\approx0.32.$$

A moderate positive correlation. But **six days is very little**. Over four six-day periods of 2025 (this one included), we get coefficients of −0.81, −0.24, 0.32, and 0.45: from strongly negative to moderately positive, for the **same** underlying relationship. A correlation coefficient computed on few observations is **very unstable**; the idea of a confidence interval, from section 1.3, applies to $r$ too (with another formula).


Pearson's coefficient measures a **linear** relationship. When the relationship is monotonic (always increasing, or always decreasing) without being linear, or when there are extreme values, we prefer **Spearman's** coefficient, which is simply Pearson's coefficient computed on the **ranks** (each value is replaced by its position in increasing order): it depends only on the order, not on the scale, and it resists outliers.

> 📒 **Practice.** Workbook, chapter 1: exercise 1.11.

### 1.4.2 Always look at the scatter plot

A single number cannot sum up a relationship. The classic example comes from the statistician Francis Anscombe (1973): **four sets of eleven points** that have practically the same means, the same variances, and **the same correlation coefficient** ($r=0.816$), but very different shapes.


![Anscombe's four datasets: same means, same standard deviations, same regression line, and same correlation (0.816). A: a genuine linear relationship. B: a curved relationship, which the line describes poorly. C: a perfectly linear relationship, distorted by one isolated point. D: no relationship, except for one extreme point that creates the correlation all by itself.](figures/ch01-anscombe.png)

In set B, the relationship is **perfect but curved**; in C, a single isolated point lowers a perfect alignment; in D, there is **no** relationship, apart from one extreme point that manufactures the correlation on its own. The coefficient $r$ is **blind** to these differences. The rules that follow from this:

- **Always draw** the scatter plot before computing $r$.
- An $r$ close to 0 does not imply the **absence** of a relationship, only the absence of a *linear* one (a U-shaped relationship gives $r\approx0$).
- A high $r$ can be the work of a **single point**: remove it to see.
- The $r$ computed on **averages** (by month, by city) is generally stronger than the one computed on individuals, because averaging smooths out the noise: drawing conclusions about individuals from it is called the **ecological fallacy**.

### 1.4.3 Advertising and sales: a misleading correlation

Back to the owner. Over the shop's 1,096 days, the Pearson correlation between **the day's advertising spend** and **the day's revenue** is **0.42** (Spearman: 0.29). That is a clear positive relationship. Let us look at the scatter plot.


![Left, each point is a day: advertising spend (horizontal) and revenue (vertical), colored by time of year. The November-December points (orange) are at the top right: high spend and high sales. Right, the same data after subtracting each month's average: within the same month, the relationship almost disappears.](figures/ch01-advertising.png)

The cloud on the left has a structure: the days of **November-December** (orange) have both the highest spend (\$400 a day on average, against \$141 in the other months outside spring) and the highest sales (\$4,895 a day against \$3,006). The **season** pushes up the spend (the shop advertises more before the holidays) and the sales (customers buy more before the holidays) **at the same time**. Advertising and sales are correlated because they **have a common cause**, the season.

To test this explanation, we compare days **of the same month**: from each day we subtract the average of its month, for spend and for revenue, and we look at the correlation between the **deviations**. It falls from 0.42 to **0.05** (right-hand chart): within a given month, a high-spend day is not noticeably better than a low-spend day. The initial coefficient was mostly measuring the **effect of the calendar**.

> 💡 **The confounder.** When a third quantity $Z$ (here the season) influences both $X$ (the spend) and $Y$ (the sales), $X$ and $Y$ are correlated **even if $X$ has no effect on $Y$**. We say that $Z$ is a **confounder** (or confounding factor). This is the fundamental reason why an observed correlation does not prove causation.

Can we go further, and put a number on the **true** effect of advertising? We compare days that differ only by their spend, holding constant at the same time the month, the day of the week, the promotion, the rain, and the trend (a **multiple regression**, covered in detail in Volume III of this series). Here is the result for the spend accumulated over the last seven days, in thousands of dollars, and the relative change in the number of orders:

| Effect of \$1,000 of weekly spend on the number of orders | Estimate | 95% interval |
|---|---:|---:|
| **Naive**: nothing held constant | +32% | from +28% to +36% |
| **Adjusted**: same month, day, promotion, rain, and trend | +0.7% | from −3.7% to +5.4% |
| **Built-in truth** | +1.5% | |

The naive estimate claims that an extra \$1,000 a week increases orders by **32%**: a huge result, which is an artifact of the season. Its interval is narrow and far from the truth: an interval says nothing about a confounder. The adjusted estimate is around **0.7%**, with an interval that contains both **zero** and the truth (+1.5%). Honestly: with three years of data and such a small effect, we **cannot tell** useful advertising from useless advertising. It is a modest conclusion, and it is the right one: to settle the matter, we would have to **vary the spend on purpose** (an experiment), not wait for the calendar to vary it for us.


> 📒 **Practice.** Workbook, chapter 1: application 1.7.

### 1.4.4 Temperature and garden sales

A second, subtler example. In its `Garden` category, the shop sells watering cans, parasols, and deck chairs. Over the 1,096 days, the number of `Garden` lines sold in the day is correlated with the average temperature of the day (correlation coefficient of 0.69). Does the day's heat or cold drive garden purchases?

We repeat the previous test: comparing days **of the same month**. Within the same month, the correlation between the temperature deviation and the deviation in `Garden` lines is **0.00** to two decimals: nothing. Once again, it is **the season** that produces the relationship: in summer it is hot *and* people buy deck chairs; but a July day cooler than average does not sell fewer of them. (In this simulation, temperature affects the *choice of categories* through the typical climate of the month, never through the day's weather. In reality, the day's weather may have a real effect: the only way to know would be to measure it within the same season, as we have just done.)


### 1.4.5 Spurious correlations

Third pitfall: if you search long enough, you **find**. With 100 variables, there are $100\times99/2=4{,}950$ pairs. If each is tested at the usual 5% risk level, we expect to see about 5% of the pairs "significantly" correlated **by pure chance**, that is, some 250. Let us check with 100 series of 30 numbers drawn at random, **independent** by construction.

```python
import numpy as np
rng = np.random.default_rng(7)
series = rng.normal(size=(30, 100))                   # 100 unrelated variables, 30 observations
r = np.corrcoef(series.T)[np.triu_indices(100, 1)]    # the 4,950 correlations
print("pairs:", len(r), "| |r| > 0.36:", int((abs(r) > 0.36).sum()), "| largest |r|:", round(abs(r).max(), 2))
```
<!--output-->
```text
pairs: 4950 | |r| > 0.36: 271 | largest |r|: 0.63
```


With 30 observations, a coefficient exceeds 0.36 in absolute value in about 5% of cases **when the variables are independent**; here we find **271 out of 4,950** (5.5%), and the largest reaches **0.63**, a number that would make a lovely chart in a presentation. None of these relationships is real. The lesson is that of **data dredging** (*p-hacking*): the more relationships you test, the surer you are to find a "remarkable" one. The remedy is to **state the hypothesis before** looking at the data, to **correct** for the number of comparisons (Volume III comes back to this), and above all to **check on new data**: a real relationship survives, a spurious one disappears.

### 1.4.6 From correlation to causation

When we observe that $X$ and $Y$ are correlated, there are **four** possible explanations:

1. **$X$ causes $Y$** (advertising sells).
2. **$Y$ causes $X$**: **reverse causation**. The owner sets the December budget according to the sales they expect: sales "cause" the spend.
3. **A third factor $Z$ causes both**: the **confounder** (the season).
4. **Chance**: a spurious correlation, especially when you went looking for one or when $n$ is small.

These explanations can combine, and the data alone do not say which is the right one. Drawing the situation helps: one arrow per supposed influence.


![The confounder diagram for the shop. The season strongly influences both advertising spend and sales (gray arrows); the direct effect of spend on sales (dashed red arrow) is small. The observed correlation between spend and sales mixes the two paths.](figures/ch01-confounder.png)

How can we establish that a relationship is **causal**? The most solid method is the **randomized experiment**: we **decide at random** which customers (or which days) receive the "treatment" (the advertising, the promotion, the email) and we compare the groups. The random draw ensures that all confounders, known or unknown, are spread evenly between the groups on average; a difference larger than what chance can explain can then only come from the treatment. This is the **A/B test**, covered in detail in Volume III. When an experiment is impossible (we cannot draw the season at random), we **adjust** for measured factors, as we did; but the adjustment only neutralizes what we **thought** of measuring.

Because the shop's data are simulated, they allow a rare check: comparing what we estimate with what was **really** built in.

| Effect | Naive estimate | Adjusted estimate | Built-in truth |
|------------------------|---------:|------------------:|---------:|
| Promotion on the day's number of orders | +8% | +19% (from +14 to +24%) | +18% |
| Weekly spend (+\$1,000) on orders | +32% | +0.7% (from −3.7 to +5.4%) | +1.5% |
| Yearly trend in orders | | +6.5% | +6% |

For the **promotion**, the naive comparison (average number of orders on promotion days and on other days) gives +8%: most promotion days fall **in a seasonal dip** (the January and summer sales), which shrinks the apparent gap. Comparing at the same month, day of the week, and trend, we find +19%, very close to the +18% built in. Same method as for advertising, same confounder (the calendar), but **here** the effect is large enough to emerge from the noise, and **there** it is not. Adjusting for the measured factors therefore **recovered the effect of the promotion** and **deflated the effect of advertising**, without managing to measure it: two honest conclusions from the same tools.


> ⚠️ **Words matter.** "Advertising **increases** sales" is a causal claim; "sales are **higher** on days of heavy advertising" is an observation. In a report, write the observation, unless your method (experiment, careful adjustment, argument about the mechanism) justifies the claim, and **say which method it is**.

> ✅ **Key takeaways.** (1) $r$ measures a **linear** relationship, between −1 and +1; it is unstable on few data and blind to shape (Anscombe): **draw**. (2) A correlation has four explanations: cause, reverse cause, confounder, chance. (3) Comparing **within the same season** often makes a correlation disappear: the season, the calendar, and the size of customers are the usual confounders. (4) If you search long enough, you find: state the hypothesis first, check on new data. (5) The most solid causal evidence is the randomized experiment; failing that, adjust honestly and say what you could not measure.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercises 1.11 and 1.12.


## 1.5 ➕ Going further: everyday business math

> 🧭 **Supplementary section.** It requires no statistics, only calculations that **every analyst does every week** and yet regularly gets wrong: percentages, growth rates, weighted averages, margins, rounding. Each calculation is first done by hand on a short example, then checked on the shop's data. You can read this section at any time, or come back to it when a number "does not add up".

### 1.5.1 Percentages: share, change, points

A **percentage** is a fraction expressed out of one hundred. It is used for two very different things that you must be able to tell apart:

- a **share**: "the website accounts for 47% of orders" (a part compared with a whole);
- a **change**: "revenue increased by 11%" (a change compared with the starting value), $\dfrac{\text{final value}-\text{initial value}}{\text{initial value}}$.

The classic confusion is between **percentage points** and **percent**. The share of orders placed on the website went from 37.4% in 2023 to 46.9% in 2025. We can say:

- "the website's share rose by **9.5 percentage points**": this is the difference between two percentages;
- "the website's share rose by **25%**": this is the **relative** change ((46.9 − 37.4) / 37.4).

Both are correct, and they do not say the same thing. In a report, always write **the unit** ("percentage points" or "%"): writing "+9.5%" for 9.5 points is one of the most common dashboard mistakes.

Three calculation pitfalls come back again and again.

- **Changes do not add up.** A 10% increase followed by a 10% decrease does not bring you back to where you started: $100\times1.10\times0.90=99$, that is, **−1%**. Likewise, to get back to the starting point after a 20% decrease, you need a **25%** increase ($0.80\times1.25=1$), not 20%.
- **A discount is not undone with the same percentage.** A \$60 price reduced by 20% becomes \$48; to get back to \$60, you add \$12 to \$48, that is, 25%.
- **To recover the base, divide; do not subtract.** A price of \$120 with tax, with a sales tax of 20% (an example rate), corresponds to a price before tax of $120/1.20=100$ dollars, **not** $120-0.20\times120=96$ dollars. The percentage applies to the **base**, that is, to the price before tax, not to the price with tax.


### 1.5.2 Growth rates

The shop's revenue was **\$1,138,932** in 2023, **\$1,189,461** in 2024, and **\$1,324,764** in 2025. How can we sum up this change?

**The growth rate** between two periods is the relative change: +4.4% from 2023 to 2024 and +11.4% from 2024 to 2025. But over two years, the total increase is **not** the sum of the two rates. Rates **compound** (we multiply them):

$$(1+g_{24})\,(1+g_{25})=1+g_{23\to25}.$$

Here, the product of the two factors is 1.1632, that is, **+16.3%** over two years.

To compare periods of different lengths, we use the **compound annual growth rate** (CAGR): the constant rate that would produce the same total growth.

$$\text{CAGR}=\left(\frac{\text{final value}}{\text{initial value}}\right)^{1/\text{number of years}}-1.$$

**By hand.** A figure that goes from 100 to 121 in two years has a CAGR of $\sqrt{1.21}-1=10\%$ a year (and not 21/2 = 10.5%): $100\times1.10\times1.10=121$. For the shop: (1,324,764 / 1,138,932)^(1/2) − 1 = **7.85%** a year, while the arithmetic mean of the two yearly rates is 7.91%. The two are close here (the yearly rates are not far apart); they diverge when the rates are very different.

An **index** (base 100) makes reading easier: we set the starting value to 100. With 2023 as base 100, revenue is 104.4 in 2024 and 116.3 in 2025: we read the percentage changes since 2023 directly.

#### Comparing with the right month

Can we say "December sales are up 28%: an excellent month"? Only compared with November, and that is misleading: because of **seasonality**, December beats November every year. The figure shows the monthly revenue of each year (left), then, for 2025, the change **from the previous month** (blue bars) and **from the same month of the previous year** (orange bars).


![Left, the monthly revenue of each year: the season (summer dip, November-December peak) is the same from one year to the next, with a level that rises. Right, for 2025, the change from the previous month (blue) swings widely because of the season; the change from the same month of the previous year (orange) stays within a narrower range, around the yearly growth.](figures/ch01-growth.png)

The changes "from the previous month" go from −19% to +28%: they describe the **calendar**, not the health of the business. The changes "from the same month of 2024" go from −1% to +19%, a range less than half as wide, around the yearly growth of 11%: this is the comparison that **neutralizes the season**, and the one to prefer in a monthly report. December 2025, for example, is **16.9%** above December 2024.

### 1.5.3 Weighted averages and price-volume breakdown

#### The weighted average

When we average groups of **different sizes**, each group must count in proportion to its size. The **weighted average** is

$$\bar x_w=\frac{\sum_i w_i\,x_i}{\sum_i w_i},$$

where $w_i$ is the weight of group $i$ (the number of orders, the revenue…). **By hand.** Two channels: the website, with 300 orders averaging \$90, and the physical shop, with 100 orders averaging \$130. The simple average of the two is \$110, but the **weighted** average is $(300\times90+100\times130)/400=100$ dollars. That is the average order value of the whole.

In the shop's data for 2025, the three channels have the following average order values:

| Channel | Orders in 2025 | Average order value |
|---|---:|---:|
| Shop | 5,442 | \$103.08 |
| Social | 1,426 | \$102.44 |
| Website | 6,078 | \$101.63 |

The simple average of the three is \$102.38; the average weighted by the number of orders is **\$102.33**, which is exactly the average order value of 2025. The gap is tiny here because the three averages are almost equal, but the general rule stands: **to rebuild a total, weight**, and choose the **right** weight (here, the number of orders).


#### Price, volume, mix: why did revenue increase?

The owner asks: "Revenue for 2025 is up 11.4%: is it because we **sold more**, or because we **raised prices**?" Revenue is a **product**: $\text{revenue}=\text{units sold}\times\text{average revenue per unit}$. Its change therefore breaks down into two factors that **multiply**:

$$1+g_{\text{revenue}}=\underbrace{(1+g_{\text{volume}})}_{\text{units sold}}\times\underbrace{(1+g_{\text{price-mix}})}_{\text{average revenue per unit}}.$$

In 2025, the number of units sold rose by **7.4%** (from 33,323 to 35,801 units), and the average revenue per unit by **3.7%** (from \$35.69 to \$37.00). Check: 1.0744 × 1.0367 = 1.1138, which is indeed 1 + 11.4%. Catalog prices did go up by **3%** on January 1, 2025; the gap with the observed 3.7% comes from the **mix** (the share of each product in sales) and from **discounts** (the share of sales made under promotion). The moral: measured in logarithms, which turn the product into a sum, about **67%** of the growth of 2025 comes from **volume** and the rest from price and mix: a breakdown that neither number reveals on its own.


### 1.5.4 Margin, markup, and sales tax

In our shop, the price on the tag is **with tax**; accounting revenue, on the other hand, is **before tax**, because the sales tax is handed over to the government. To talk about profitability, we must therefore first go back to amounts before tax: price before tax = price with tax / (1 + tax rate). In this book, the sales tax is **20%**: this is an example rate; the real one depends on the country and the product.

Three ideas look alike and must not be confused:

- the **gross margin** (in dollars): selling price before tax − purchase cost before tax;
- the **margin rate**: gross margin / **selling price before tax** (the share of the price that remains);
- the **markup rate**: gross margin / **purchase cost** (the percentage added to the cost).

**By hand.** A product sold for \$30.00 with tax, bought for \$15.00 before tax. Price before tax: $30/1.2=25.00$ dollars. Gross margin: $25-15=10$ dollars. Margin rate: $10/25=\mathbf{40\%}$. Markup rate: $10/15\approx\mathbf{66.7\%}$. The two are linked by:

$$\text{margin rate}=\frac{\text{markup rate}}{1+\text{markup rate}}\qquad\Longleftrightarrow\qquad\text{markup rate}=\frac{\text{margin rate}}{1-\text{margin rate}}.$$

> ⚠️ **The markup mistake.** You want a margin rate of 40% on a product bought for \$15 before tax. Applying "+40%" to the cost gives a price before tax of $15\times1.4=21$ dollars, hence a margin rate of only $6/21\approx28.6\%$. The right price before tax is $15/(1-0.40)=25$ dollars. **Always specify** which rate you are quoting: depending on the company and the country, "margin" and "markup" are used for one another.

On the shop's data, let us compute the margin rate for 2025, by category (revenue before tax = amount / 1.2; cost = quantity × purchase cost before tax).

```python
ln25 = lines.merge(orders[["order_id", "order_date"]], on="order_id").query("order_date >= '2025-01-01'")
products = pd.read_csv("data/products.csv")
ln25 = ln25.merge(products[["product_id", "category", "purchase_cost"]], on="product_id")
ln25["revenue_bt"] = ln25["amount"] / 1.2                         # before tax
ln25["cost"] = ln25["quantity"] * ln25["purchase_cost"]
cat = ln25.groupby("category")[["revenue_bt", "cost"]].sum()
cat["margin_rate_%"] = ((cat["revenue_bt"] - cat["cost"]) / cat["revenue_bt"] * 100).round(1)
print(cat["margin_rate_%"].to_dict())
print("overall:", round((cat["revenue_bt"].sum() - cat["cost"].sum()) / cat["revenue_bt"].sum() * 100, 1), "%")
```
<!--output-->
```text
{'Bath': 35.1, 'Cookware': 37.3, 'Décor': 39.7, 'Garden': 38.3, 'Home': 37.9, 'Stationery': 36.9}
overall: 38.0 %
```


Margin rates go from **35.1%** (`Bath`) to **39.7%** (`Décor`); the **overall** rate is **38.0%** (that is, a markup rate of 61%), on revenue before tax of \$1,103,970. The **simple** average of the category rates (37.5%) does not match the overall rate: once again, it is an average of ratios, which must be weighted by revenue. (This margin is "gross": it ignores refunded returns, shipping, staff, and rent.)

### 1.5.5 Rounding: where and when

Rounding seems harmless, until a total does not add up. There are two difficulties.

**The sum of the rounded values is not the rounded sum.** Take an order of three items at \$1.04 before tax each. If we compute the sales tax line by line, each line gives $1.04\times0.20=0.208$ dollars, rounded to **\$0.21**, or **\$0.63** in total; if we compute it on the total, $3.12\times0.20=0.624$, rounded to **\$0.62**. A one-cent gap. Over many different lines, the gaps largely cancel out; but when the rounding always goes the same way (one very common price, for example), they can reach **thousands of dollars** over a few million lines. The rule: **round as late as possible** (when displaying), keep the decimals in the calculations, and when an accounting rule requires rounding line by line, **write it in the documentation**.

**Tools do not all round the same way.** Excel rounds ties (a 5 exactly) **away from zero** (2.5 → 3; −2.5 → −3). Python (the `round` function) and pandas round ties **to the nearest even digit** (2.5 → 2; 3.5 → 4), and on top of that comes the binary representation of decimal numbers (2.675 cannot be represented exactly). Let us compare, with formulas checked by LibreOffice Calc:


| Case | Excel (`ROUND`) | Python (`round`) |
|---|---:|---:|
| 2.5 to 0 decimals | 3 | 2 |
| 3.5 to 0 decimals | 4 | 4 |
| −2.5 to 0 decimals | −3 | −2 |
| 0.125 to 2 decimals | 0.13 | 0.12 |
| 2.675 to 2 decimals | 2.68 | 2.67 |

On the "0.125 to 2 decimals" row, Excel returns 0.13 ("commercial" rounding, away from zero); Python returns 0.12 because 0.125 can be represented exactly in binary and the tie is broken **to even**. For 2.675, Excel returns 2.68 (it reasons on the decimal number as you typed it) and Python 2.67 (the binary value actually stored is slightly below 2.675). The sales tax computed line by line or on the total can also be checked with formulas: `=SUMPRODUCT(ROUND(A9:A11*0.2,2))` gives **0.63** and `=ROUND(SUM(A9:A11)*0.2,2)` gives **0.62**.

> ⚠️ **Two tools, two roundings.** When an Excel total and a Python total differ by a cent, look for **the rounding rule** before you look for an error in the data. In a financial report, the rule (away from zero, to even, by line, on the total) is part of the method.

> ✅ **Key takeaways.** (1) Tell **percentage points** from **percent**, and a **share** from a **change**; recover a base by **dividing**. (2) Changes **multiply**; the CAGR is the $n$-th root of the final-to-initial ratio, minus 1; compare with the **same month** of last year. (3) To rebuild a total, **weight**; revenue = units × average revenue per unit, and growth breaks down into volume and price-mix. (4) Margin (on the price) and markup (on the cost) are not interchangeable: say which one you are quoting; go back to amounts before tax before talking about profitability. (5) Round as late as possible and write down the rule.

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercises 1.13 and 1.14.


## Chapter 1 summary

You can now:

- **summarize** a variable by its **center** (mean, median, mode, trimmed mean), its **spread** (range, quartiles, interquartile range, standard deviation, coefficient of variation), and its **shape** (skewness, kurtosis, outliers by the 1.5 interquartile range rule), and **choose** the summary that answers the question asked;
- **avoid** two pitfalls of averages: the unweighted average of ratios (go back to the totals) and **Simpson's paradox** (compare comparable groups);
- **find the same summaries** in Excel, in R, and in pandas, knowing the conventions that set them apart (inclusive or exclusive quartiles, $n$ or $n-1$);
- **recognize** the distribution that describes a phenomenon: **binomial** for successes out of $n$ trials, **Poisson** for events in an interval (variance = mean, valid within a homogeneous group), **normal** for a bell-shaped quantity (68-95-99.7 rule, $z$-score), **log-normal** as a first approximation for amounts; and **check it** with a quantile-quantile plot;
- **measure sampling error**: standard error $\sigma/\sqrt n$, central limit theorem, **confidence interval** of a mean and of a proportion, required **sample size**; and tell apart the error due to chance, **selection bias** (which no size can fix), and measurement error;
- **measure a relationship** (Pearson's and Spearman's correlation), **draw** before computing (Anscombe's datasets), spot a **confounder** by comparing "within the same season", be wary of spurious correlations, and state the four explanations of a correlation (cause, reverse cause, confounding, chance);
- (optionally) do the **everyday calculations**: percentage points and percent, compounding changes, compound annual growth rate, comparison with the same month, weighted averages, price-volume breakdown, margin, markup, and sales tax, rounding.

The following table sums up **what we measured** on the shop's data, with the **built-in truth** when it is known:

| Question | Measured result | What to remember |
|------------------------|------------------------|------------------------|
| Mean and median order value | \$100.4 and \$79.8 | 61% of orders are below the mean: report both |
| Spread of order values | standard deviation \$81, CV 0.80; skewness 1.85 | the mean alone is a poor portrait |
| Return rate: average of the channels or overall rate | 6.24% against 5.96% | go back to the totals |
| Age of customers and the 68-95-99.7 rule | 66%, 97%, 99.8% | age is roughly normal; order values are not |
| Standard error of the mean of 100 orders | \$8.1 (formula: \$8.2) | quadrupling $n$ halves the error |
| 95% interval: actual coverage | 94.2% of the 1,000 intervals contain the truth | "95%" describes the method |
| Orders per customer: drawing customers or orders | 6.1 against 15.9 (truth: 6.1) | size does not fix a selection bias |
| Correlation between advertising spend and revenue | 0.42 overall, 0.05 within the same month | the season is a confounder |
| Effect of advertising spend (per \$1,000 a week) | +32% naive, +0.7% adjusted (truth +1.5%) | the effect is too small to be measured with these data |
| Effect of the promotion on orders | +8% naive, +19% adjusted (truth +18%) | adjusting for the calendar recovers the truth |
| Revenue growth 2023-2025 | CAGR 7.85% a year; in 2025, 67% driven by volume | separate price from volume |

The thread running through the chapter fits in one sentence: **a number is worth something only if you know what it summarizes, what it ignores, and how far off it can be**. An average without a spread, a percentage without a base, a correlation without an explanation or an interval are half-truths; fixing them is the most ordinary, and the most useful, part of the analyst's job.

> 🧭 **In practice: five questions before you publish a number.**
> 1. **Which summary?** (mean, median, percentile: which one answers the question?)
> 2. **What spread?** (standard deviation, quartiles: is the number representative?)
> 3. **What base?** (population, sample: how did the observations get into my file?)
> 4. **What precision?** (confidence interval, sample size)
> 5. **What explanation?** (correlation or causation: which confounders have I ruled out?)

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (summarizing order values, averages that mislead, Excel versus pandas, which distribution for what, simulating sampling, confidence intervals and bias, correlation and confounding, everyday math) and exercises 1.1 to 1.14.

Chapter 2 takes up the first everyday tool of the analyst: **Excel**. There you will find the summaries of this chapter again (averages, quartiles, percentages) in the form of formulas, then pivot tables and Power Query to import and transform data.


---

# Chapter 2: Excel

> "The spreadsheet is the first tool most analysts use, and the last one they distrust."

Every Monday morning, the owner of the shop opens an Excel workbook. She pastes in the week's sales export, recalculates the totals by category by hand, compares them with last month's, then copies the figures into a table that she sends to her business partner. Today she asks you the question that everyone who works this way ends up asking:

> "Can you tell me, **by category and by month, what we sold in 2025**, without my having to redo the calculation by hand every Monday? And can you make it so that I can **trust** the numbers?"

The second sentence matters as much as the first. A spreadsheet is a remarkably fast tool: in a few minutes you have a table, a chart, a number. It is also a tool without guardrails: a formula copied over a range that is too short, a number stored as text, a merged cell, a total that ignores the last rows, and nobody notices. This chapter teaches you both **to work fast** (formulas, pivot tables, Power Query) and **to check** (controls, cross-checks, good habits of structure).

> ⚠️ **Honesty about the tools.** This book was produced on a machine **without Excel**. Here is what that changes for you:
> - **The formulas are checked**, but with **LibreOffice Calc**, a free spreadsheet program that reads Excel files (`.xlsx`) and computes the same functions. Every numerical result in the chapter was computed this way, then **cross-checked with a second tool** (pandas or SQL). LibreOffice and Excel may differ on recent functions or display details: the known cases are pointed out.
> - **The formulas are written as in the US English version of Excel** (`SUMIFS`, comma separator, decimal point). If one day you open a workbook on an Excel set to another language, section 2.1.10 shows what changes, with a table of the French names as an example.
> - **The "screenshots" are mock-ups drawn** with a plotting program: they show what you will see on screen, with values that were really computed, but they are **not captures of Excel**. Menus, labels and icons vary with the **version** of Excel and its **language**: treat our descriptions of menus as landmarks, **to be checked** on your own computer.
> - **What could not be run**: real pivot tables, Power Query, Power Pivot and the DAX language, VBA, Office Scripts, Google Sheets and Data Studio (formerly Looker Studio). These blocks are marked "not run"; whenever possible, the same result is **recomputed with pandas or SQL** so that you can check what the tool should give.

## The path of this chapter

| Section | Question | Main idea |
|---|---|---|
| 2.1 | How do we calculate, look up and clean with formulas? | References, conditional functions, lookups, dates, text, errors |
| 2.2 | How do we summarize 30,000 rows in one table? | The pivot table, and why it must be cross-checked |
| 2.3 | How do we import and clean a messy export? | Power Query: recorded steps that can be replayed |
| 2.4 | How do we avoid mistakes? | Structure, clean data, controls, famous errors |
| ➕ 2.5 | What can Excel do beyond the spreadsheet? | Data model, DAX, macros, and when to move to SQL or Python |
| ➕ 2.6 | And in the cloud? | Google Sheets, Data Studio, equivalences |

## The data of the chapter

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generator `build/shop_data_a1.py`): the shop, its customers and its sales do not exist. The simulator's "built-in truth" is documented at the top of the generator; we do not need it here, but it lets us know that the totals are exact.

- **`sales_2025.xlsx`**, the owner's workbook, contains three sheets: `Lines` (one row per item sold in 2025), `Products` (the catalog) and `Customers`.
- **`register_export_raw.csv`** is an export from the cash register of the physical shop, just as the register delivers it: messy, with a title, a total, and European formats (the register was set up with European settings). It is used in section 2.3.
- The other files of the volume (`orders.csv`, `shop.db`...) are used in the following chapters; here we use them to **cross-check** the results.


The owner's workbook has **29,827 rows** of sales, spread over 12,946 orders placed by 3,875 customers, from January 1 to December 31, 2025, for a total amount of **\$1,324,763.72**. The next figure shows what the owner sees when she opens the `Lines` sheet.


![The `Lines` sheet of `sales_2025.xlsx`: one row per item sold, one column per characteristic (columns D, G, K and L are hidden to keep the figure readable). Mock-up drawn with matplotlib, not a capture of Excel.](figures/ch02-workbook.png)

Notice three things already, which every analyst checks when opening an unknown workbook. **A single header row**, with no merged cells. **One row = one observation** (here, one item sold). **Homogeneous columns**: a date column contains only dates, an amount column only amounts. This is the shape that analysis tools expect, and we will come back to it in section 2.4.2. The empty cells in the `promo_code` column are not an error: they mean "no promo code" (25,221 rows out of 29,827).

> 📒 **Practice.** Workbook, chapter 2: application 2.1 (explore and check the workbook).


## 2.1 Formulas and functions

An Excel formula is a **small program** written in a cell: it starts with `=`, it reads other cells, and it displays a result that **updates by itself** when those cells change. This section presents the families of functions an analyst uses every day: aggregating under conditions, deciding, looking up, cleaning text, handling dates, and understanding errors. All the results quoted were computed on the workbook `sales_2025.xlsx` and **cross-checked with pandas**: the next block (hidden in the book) does it once and for all, and we will come back to it only to quote the numbers.


### 2.1.1 Anatomy of a workbook and a formula

A **workbook** (the `.xlsx` file) contains **sheets**; a sheet is a grid of **cells** identified by a letter (the column) and a number (the row): `M2` is the cell in column M, row 2. A **range** is a rectangle of cells: `M2:M29828` is the column of amounts, from row 2 to row 29828. To refer to a cell on another sheet, add a prefix: `Lines!M2`.

A cell contains either a **value** (a number, a text, a date) or a **formula**. To compute the amount of a sales line, the formula is `=J2*K2*(1-L2/100)`: the quantity, times the unit price, times one minus the discount expressed as a percentage. Excel applies the order of operations of arithmetic: first parentheses, then percentages and powers, then multiplications and divisions, then additions and subtractions, then text concatenation (`&`), and finally comparisons (`=`, `<>`, `<`, `>=`...). One surprise: a minus sign in front of a number comes before the power, so `=-2^2` gives 4, not −4. **When in doubt, add parentheses**: they cost nothing and read better.

When you change a cell, Excel **recalculates** all the formulas that depend on it (automatic calculation is the default mode; the `F9` key forces a recalculation in manual mode). This is the strength of a spreadsheet, and also what makes it dangerous: a forgotten change spreads without a sound.

Let us do the calculation for the whole year. If we recompute each line as `quantity × price × (1 − discount)` and add them up, we find a total **slightly different** from the sum of the `amount` column:

```text
=SUM(Lines!M2:M29828)  →  1,324,763.7200
=SUMPRODUCT(Lines!J2:J29828,Lines!K2:K29828,1-Lines!L2:L29828/100)  →  1,324,763.6395
gap: 0.0805 $ over 29,827 lines
```

The gap is **8 cents** over 29,827 lines: the `amount` column is rounded to the cent **line by line** (this is what a cash register does), whereas the recalculation adds up unrounded products. It is not an error, but it is a first lesson in rigor: **a sum of rounded values is not the rounded sum**. We will meet this phenomenon again in section 2.4.5.

> 💡 **Intuition.** A formula does not "contain" its result: it contains a **recipe**. If you copy the recipe to another row, Excel adapts the ingredients to the new row. This is the subject of the next subsection.

### 2.1.2 Relative, absolute and mixed references

When you copy the formula `=J2*K2` from row 2 to row 3, Excel writes `=J3*K3`: the reference is **relative**, it moves with the formula. To keep a reference **in place**, you lock it with dollar signs: `$A$1` is **absolute** (neither the column nor the row changes), `$A1` is **mixed** (the column is locked, the row moves) and `A$1` is mixed the other way around. The `F4` key cycles through these four variants.

| Written as | Copied one row down | Copied one column to the right |
|---|---|---|
| `B2` (relative) | `B3` | `C2` |
| `$B$2` (absolute) | `$B$2` | `$B$2` |
| `$B2` (column locked) | `$B3` | `$B2` |
| `B$2` (row locked) | `B$2` | `C$2` |

Take an example where mixed references are essential: a multiplication table, with the factors 1, 2, 3 in row 1 and in column A. The formula in cell `B2` is `=B$1*$A2`. It locks the **row** of the factor at the top (`B$1`) and the **column** of the factor on the left (`$A2`): copied everywhere, it always multiplies the column header by the row header.


![A multiplication table with a single copied formula: `=B$1*$A2`. Along columns and rows, the headers (highlighted) stay locked. Mock-up drawn with matplotlib, values computed by LibreOffice.](figures/ch02-references.png)

⚠️ **Pitfall.** The most common cause of wrong results in a spreadsheet is a **reference that should have been locked and was not**: for example a discount-rate cell `B1` used in `=J2*B1`, which becomes `=J3*B2` on the next row, and multiplies by an empty cell. Rule: any parameter cell (a rate, a threshold) is referenced with **dollar signs** or, better, by a **name** (next subsection).

> 📒 **Practice.** Workbook, chapter 2: exercise 2.1.

### 2.1.3 Named ranges and Excel tables

Writing `Lines!$M$2:$M$29828` is exact but unreadable, and fragile: if you add a row at the bottom, the range does not extend. Two mechanisms solve the problem.

A **named range** gives a name to a range (*Formulas → Name Manager*, or the Name Box to the left of the formula bar): once column M has been named `Amount`, the formula becomes `=SUM(Amount)`. The name reads like a sentence, and it stays put when the formula is copied.

An **Excel table** (*Insert → Table*, or `Ctrl+T`) turns the data range into an object: it gets a name (here `Sales`), its columns are cited by their header (`Sales[amount]`), and above all **it grows by itself** when you add rows below it. All the formulas, pivot tables and queries that refer to it follow.

```text
=SUM(Lines!M2:M29828)  →  1,324,763.72
=SUM(Amount)  →  1,324,763.72
=SUM(Sales[amount])  →  1,324,763.72
three ways of writing it, one total: True
```

All three give the same total, **\$1,324,763.72**. The difference lies elsewhere: it shows on the day the workbook changes. Excel tables are the first of the good practices in section 2.4.

### 2.1.4 Aggregating under conditions: SUMIFS, COUNTIFS, AVERAGEIFS

Most of an analyst's questions start with "how much ... **for** ...?". Three functions answer them, in their version with multiple conditions (the final `S` marks the plural, "ifs"):

| Question | Function | Syntax |
|---|---|---|
| How many dollars? | `SUMIFS` | `(sum_range, criteria_range1, criteria1, …)` |
| How many rows? | `COUNTIFS` | `(criteria_range1, criteria1, …)` |
| What average? | `AVERAGEIFS` | `(average_range, criteria_range1, criteria1, …)` |

⚠️ The **range to sum comes first** in `SUMIFS`, whereas it comes **last** in the older `SUMIF(range, criteria, sum_range)`. This reversal is a classic source of mistakes.

The criteria are texts or numbers, possibly preceded by an operator written **inside quotation marks**: `"Website"`, `">0"`, `"<>"` (not empty). To compare with a date or a cell, you **concatenate**: `">="&DATE(2025,3,1)`. The wildcards `*` (any sequence of characters) and `?` (one character) work in text criteria.

Here are the answers to some of the owner's questions, computed by LibreOffice:

```text
=SUMIFS(Lines!M2:M29828,Lines!E2:E29828,"Website")  →  617,715.45
=SUMIFS(Lines!M2:M29828,Lines!E2:E29828,"Shop")  →  560,973.91
=SUMIFS(Lines!M2:M29828,Lines!E2:E29828,"Social")  →  146,074.36
=COUNTIFS(Lines!L2:L29828,">0")  →  4,606
=AVERAGEIFS(Lines!M2:M29828,Lines!I2:I29828,"Garden")  →  65.63
=SUMIFS(Lines!M2:M29828,Lines!I2:I29828,"Garden",Lines!C2:C29828,">="&DATE(2025,3,1),
      Lines!C2:C29828,"<"&DATE(2025,4,1))  →  14,788.58
=SUMIF(Lines!H2:H29828,"Candle*",Lines!M2:M29828)  →  36,833.11
=COUNTIFS(Lines!E2:E29828,"Website",Lines!I2:I29828,"Décor",Lines!C2:C29828,
      ">="&DATE(2025,11,1))  →  971
=COUNTIFS(Lines!M2:M29828,">=100")  →  2,482
```

Let us read them: the **Website** channel brought in \$617,715.45, the **Shop** \$560,973.91 and **Social** \$146,074.36 (these three amounts do add up to \$1,324,763.72: this is the first **consistency check** to make, always). Out of 29,827 lines, 4,606 carry a discount; a line in the Garden category averages \$65.63; Garden sales in March 2025 are worth \$14,788.58; the products whose name starts with "Candle", \$36,833.11; the Website has sold 971 lines of Décor items since November 1; and 2,482 lines are worth \$100 or more.

Each of these numbers was cross-checked with pandas (`groupby`, `sum`, `mean`): the largest gap is zero, to the cent. This is the habit to acquire: **a number obtained by two independent paths is a number you can trust**.

#### The pitfalls of conditional aggregation

- **The ranges must have exactly the same size.** If you write `=SUMIFS(M2:M29828, E2:E29818, "Website")` (ten rows fewer for the criterion), Excel returns `#VALUE!`; LibreOffice confirmed it here (`#VALUE!`). This is a good sign: the error is **visible**.
- **A range that is too short, on the contrary, says nothing.** `=SUM(M2:M29028)` forgets the last 800 rows and returns \$1,291,124.89 instead of \$1,324,763.72: **\$33,638.83 gone** without a single message. This is the most common error in real workbooks, and the reason we prefer Excel tables.
- **Criteria are sensitive to details**: `"Website"` does not find `"website "` (with a space at the end). We will see how to clean this up in 2.1.7.
- **Dates must be real dates**: a date stored as text (`"03/11/2025"`) is not compared as a date (2.1.8).

> 📒 **Practice.** Workbook, chapter 2: application 2.2, exercise 2.2.

### 2.1.5 Deciding: IF, IFS, AND, OR, IFERROR

The function `IF(test, value_if_true, value_if_false)` returns one value or another depending on a test. To sort an order value into a size — "small" below \$40, "medium" from \$40 up to \$100, "large" from \$100 — we nest two `IF`s:

```text
=IF(A2>=100, "large", IF(A2>=40, "medium", "small"))
```

The function `IFS` (Excel 2019 and later, and Microsoft 365) avoids the nesting: `=IFS(A2>=100, "large", A2>=40, "medium", TRUE, "small")`. The last pair, `TRUE, "small"`, acts as the default value: without it, an amount that meets no condition produces `#N/A`.

```text
order value of $12      → small
order value of $45      → medium
order value of $99.90   → medium
order value of $150     → large
IFS on $99.90 → medium | AND(99.90 ≥ 40, 99.90 < 100) → TRUE | OR(12 ≥ 100, 150 ≥ 100) → TRUE
```

The functions `AND(…)`, `OR(…)` and `NOT(…)` combine tests: they return `TRUE` or `FALSE`, and go inside an `IF`. The classic mistake is to write `=IF(40<=A2<100, …)`, which is **not** an interval test in Excel: you need `=IF(AND(A2>=40, A2<100), …)`.

`IFERROR(formula, replacement_value)` replaces any error with a value: `=IFERROR(A6/B6, 0)` returns 0 when the denominator is zero. Use it **sparingly**: it **hides every error**, including those that reveal a real problem (a broken reference, a misspelled name). If you only care about the "not found" error, prefer `IFNA(…)`, which handles `#N/A` alone.

> ⚠️ **Pitfall.** An `IFERROR` that returns 0 turns **missing** data into data **equal to zero**. In an average or a sum, this silently distorts the result. Prefer an explicit message (`"to check"`) or an empty cell, then count the errors.

### 2.1.6 Looking up: VLOOKUP, INDEX+MATCH, XLOOKUP

Almost every analysis crosses two tables: here, the sales lines contain the identifier and name of the product, but its purchase cost is in the `Products` sheet. Retrieving information from a table using a key is called a **lookup** (in databases, a **join**, chapter 3).

**`VLOOKUP(key, table, column_number, FALSE)`** searches for the key in the **first column** of the table and returns the value in column number n. Its fourth argument is the main trap: `FALSE` (or 0) asks for an **exact** match; `TRUE` (or omitted!) asks for an **approximate** match, which assumes the first column is **sorted** and returns the largest value less than or equal to the key.

```text
=VLOOKUP(7,Products!A2:F121,2,FALSE)  →  Cake pan matte
=VLOOKUP(5,Ref!A2:B5,2,FALSE)  →  Frame modern
=VLOOKUP(5,Ref!A2:B5,2,TRUE)  →  #N/A
=VLOOKUP(Ref!G2,Ref!E2:F5,2,FALSE)  →  #N/A
=VLOOKUP(TRIM(Ref!G2),Ref!E2:F5,2,FALSE)  →  3
=VLOOKUP(4,Tiers!A2:B4,2,TRUE)  →  0.05
```

Let us read these results. Key 7 is found exactly (`Cake pan matte`). With an **unsorted** table (identifiers 7, 3, 12, 5), searching for key 5 with an exact match does give `Frame modern`, but **the same search in approximate mode fails** (`#N/A`); in Excel, depending on the order of the data, the result can even be **wrong without any error**: this is why you must **never forget the `FALSE`**. A key typed with one space too many (`"Bowl modern "`) is not found (`#N/A`) until you clean it with `TRIM`. Finally, the approximate match has one **good use**: reading a sorted **scale of tiers**, such as a discount by quantity (1 → 0%, 3 → 5%, 10 → 10%); here, a quantity of 4 gives 5%.

`VLOOKUP` has three other limits: it **only looks to the right** of the key column; the **column number** is hard-coded, so **inserting a column breaks the formula without warning**; and a numeric key (`7`) does not match the same key written as text (`"7"`) in Excel (the error is `#N/A`; LibreOffice, more lenient, converts silently: **the behavior differs**, so we cannot show it here and you should test it in your own Excel).

**`INDEX` and `MATCH`** combine to do better: `MATCH(key, key_column, 0)` returns the **position** of the key, and `INDEX(result_column, position)` returns the value at that position. The result column can be **anywhere** (on the left too), and nothing breaks if you insert a column.

**`XLOOKUP(key, key_column, result_column, if_not_found)`** (Excel 2021 and later, and Microsoft 365; absent from Excel 2016 and 2019) combines the advantages: exact match by default, built-in replacement value, search in both directions.

```text
=INDEX(Products!B2:B121,MATCH(7,Products!A2:A121,0))  →  Cake pan matte
=XLOOKUP(7,Products!A2:A121,Products!B2:B121,"missing")  →  Cake pan matte
=XLOOKUP(999,Products!A2:A121,Products!B2:B121,"missing")  →  missing
=XLOOKUP("Bowl modern",Products!B2:B121,Products!A2:A121,"missing")  →  3
```

The last line illustrates the "reverse" lookup: finding the identifier (3) of a product from its name, which `VLOOKUP` cannot do.

⚠️ **But beware: a name is not a key.** The lookup above returns identifier **3**, the **first** match, without warning that there are others. Let us check whether the names in the catalog are unique:

```text
catalog: 120 products, 60 distinct names, 120 products whose name is shared
```

The catalog has **120 products but only 60 distinct names**: each name is carried by two products (usually with different prices). A lookup by name therefore returns one of the two, silently. A **lookup key must be unique**: here, the product identifier. We will meet this anomaly again, with its consequences for a join, in section 2.3.5.

#### Enriching the lines: purchase cost and margin

Let us add to each sales line the **unit purchase cost** of the product, with `=XLOOKUP(G2, Products!A:A, Products!E:E)` (the product identifier is in column G), copied over the 29,827 rows in a new column N. We then obtain the year's **margin**: the revenue minus the sum of the quantities multiplied by the unit cost.


![A column added by lookup: the unit purchase cost of each line, retrieved from the `Products` sheet using the product identifier. Extract: only some columns of the sheet are shown. Mock-up drawn with matplotlib, values from the workbook.](figures/ch02-lookup.png)

```text
margin for the year: $639,810.88 (revenue $1,324,763.72)
of which Garden category: $171,875.43
```

The **2025 margin** comes to **\$639,810.88**, of which **\$171,875.43** for the Garden category alone; both numbers are cross-checked with pandas (merge the tables, then sum). The margin is computed here on the selling price as it stands, sales tax included: this simplification, which overstates the margin, is kept throughout the chapter (section 1.5 shows the calculation before tax).

> 📒 **Practice.** Workbook, chapter 2: application 2.3, exercises 2.3 and 2.4.

### 2.1.7 Cleaning text

Real data are dirty: extra spaces, inconsistent capitals, numbers written as text. A few text functions are enough to fix most of it.

| Need | Function | Example (cell `B2` = `" cUSHION rustic  "`) |
|---|---|---|
| Remove extra spaces | `TRIM` | `TRIM(B2)` |
| Standardize case | `UPPER`, `LOWER`, `PROPER` | `PROPER(TRIM(B2))` |
| Extract a piece | `LEFT`, `RIGHT`, `MID` | `LEFT(A2, 1)` |
| Measure, locate | `LEN`, `FIND`, `SEARCH` | `FIND("-", F2)` |
| Replace | `SUBSTITUTE` | `SUBSTITUTE(E2, ",", ".")` |
| Assemble | `CONCAT`, `TEXTJOIN`, operator `&` | `CONCAT(A2, "-", D2)` |
| Convert to a number | `VALUE`, `NUMBERVALUE` | `NUMBERVALUE(E2, ",", ".")` |

```text
=PROPER(TRIM(Text!B2))  →  Cushion Rustic
=LEFT(Text!A2,1)  →  T
=VALUE(RIGHT(Text!A2,LEN(Text!A2)-1))  →  33,133
=LEN(Text!B2)  →  17
=MID(Text!C2,1,3)  →  abc
=CONCAT(Text!A2,"-",Text!D2)  →  T33133-77
=TEXTJOIN(" | ",TRUE,TRIM(Text!B2),TRIM(Text!B3),
      TRIM(Text!B4))  →  cUSHION rustic | cake pan MATTE | Throw NORDIC
=FIND("-",Text!F2)  →  2
=VALUE(Text!E2)  →  #VALUE!
=NUMBERVALUE(Text!E2,",",".")  →  12.50
```

The most common example is the **ticket number** of the register export: `T33133`, a code that starts with a letter. To get the number alone, remove the first character and convert: `=VALUE(RIGHT(A2, LEN(A2)-1))` gives 33,133. Likewise, the item name ` cUSHION rustic  ` becomes `Cushion Rustic` with `PROPER(TRIM(…))`: the leading and trailing spaces disappear, as would double spaces between words, and the case is consistent. `FIND` is case-sensitive and returns `#VALUE!` if the text does not exist; `SEARCH` is not, and accepts wildcards.

⚠️ **Pitfall.** `TRIM` does not remove the **non-breaking space** (code 160) that you get when you copy data from a web page or a PDF. You then need `SUBSTITUTE(A2, CHAR(160), " ")` first. Decimals set another trap: `"12,5"` is the number twelve and a half in a French or German Excel, but in a US Excel, where the decimal separator is the point, it is a text that **does not convert** (the `#VALUE!` above). `NUMBERVALUE` solves the problem: you tell it which character is the decimal separator and which one separates thousands, and it gives 12.50 whatever the settings of the computer. When you exchange files between languages, **test**.

### 2.1.8 Handling dates

For Excel, a date is a **serial number**: the number of days counted from January 1, 1900 (the default system on Windows, in which January 1, 1900 is day 1). January 1, 2025 is **45,658**; the cell displays a date only thanks to its **format**. This choice makes calculations trivial (the difference between two dates is a number of days) but hides two traps: a number may be displayed instead of a date (if the format is "General"), and conversely a number may be displayed as a date.

> 🧪 **A historical legacy.** Excel wrongly treats 1900 as a leap year (to stay compatible with an old spreadsheet program): serial numbers before March 1, 1900 are off by one day. This has no consequence for recent data; keep it in mind if you work with old dates. Macs used to have a different system (starting in 1904): a workbook option still allows it.

| Need | Function | Result |
|---|---|---|
| Extract the year, month, day | `YEAR`, `MONTH`, `DAY` | `YEAR` of 11/03/2025 = 2025 |
| Build a date | `DATE(year, month, day)` | `DATE(2025, 1, 1)` = 45,658 |
| Last day of the month | `EOMONTH(date, 0)` | from 02/10/2025: 02/28/2025 |
| Shift by n months | `EDATE(date, n)` | from 01/31/2025, `n` = 1: 02/28/2025 |
| Day of the week | `WEEKDAY(date, 2)` | Monday = 1 |
| Gap | `DATEDIF(start, end, "M")` | full months elapsed |
| Working days | `NETWORKDAYS(start, end, holidays)` | excludes Saturdays and Sundays, and the holidays only if you list them |
| Display | `TEXT(date, "mmmm")` | "March" |

```text
=DATE(2025,1,1)*1  →  45,658
=EOMONTH(DATE(2025,2,10),0)  →  45,716
=EDATE(DATE(2025,1,31),1)  →  45,716
=WEEKDAY(DATE(2025,11,3),2)  →  1
=TEXT(DATE(2025,11,3),"dddd")  →  Monday
=DATEDIF(DATE(2025,1,15),DATE(2025,11,3),"M")  →  9
=DATEDIF(DATE(2025,1,15),DATE(2025,11,3),"D")  →  292
=NETWORKDAYS(DATE(2025,11,3),DATE(2025,11,9))  →  5
=TEXT(DATE(2025,3,15),"mmmm")  →  March
```

The date results are serial numbers, which you format as dates to read them (`EOMONTH` gives 45,716, that is, February 28, 2025); November 3, 2025 is a **Monday** (`WEEKDAY(…, 2)` returns 1), there are **9 full months** and **292 days** between January 15 and November 3, and the week of November 3 to 9 has **5 working days**. The serial numbers are cross-checked with pandas (date differences).

`DATEDIF` comes from an old spreadsheet program: Excel does not suggest it when you type it, and Microsoft's help warns that it can be wrong in some cases. Avoid its `"MD"` argument in particular, whose results are unreliable.

#### Dates as text: the trap of the regional format

When an export writes dates as `03/11/2025`, Excel recognizes them as dates **according to the regional settings of the computer**: month/day/year in the United States; day/month/year in most of Europe. So the string `03/11/2025`, written by a European cash register on **November 3**, silently becomes **March 11** in a US Excel. Worse, `13/11/2025` (November 13) cannot be a US date, since there is no month 13: it stays **text**. The same column then mixes wrong dates and text. If Excel does not convert a cell, a `SUM` of such cells is 0, but `DATEVALUE` converts those that it can read.

```text
sum of two dates stored as text: 0
sum after DATEVALUE (03/11/2025 + 11/03/2025): 91,691 = 45,727 + 45,964
03/11/2025 read with US settings: 45,727 (March 11, 2025)
13/11/2025 read with US settings: #VALUE! (not a date: the cell stays text)
```

Our spreadsheet has US settings: `03/11/2025` gives 45,727, March 11. **Always check** a few known dates (a 25th, a 31st: these cannot be months) after an import: it is the fastest test to detect a day/month inversion. To read a European file correctly, import it with its own regional settings (section 2.3.2).

⚠️ **Pitfall.** The format codes in `TEXT` depend on the **language**: in English, the year is written `yyyy` and the day `dddd`; in French, `aaaa` and `jjjj`. A workbook shared between a US computer and a French one may therefore display `#VALUE!` or an unexpected format. In this book, we use the code that is valid in both languages (`mmmm` for the month) whenever we can.

> 📒 **Practice.** Workbook, chapter 2: application 2.4, exercise 2.5.

### 2.1.9 Formulas with several results: FILTER, SORT, UNIQUE, LET

In Excel 2021 and Microsoft 365, some functions return **several values** that *spill* into the neighboring cells: `UNIQUE(range)` lists the distinct values, `SORT(range)` puts them in order, `FILTER(range, condition)` extracts the rows that meet a condition, `SEQUENCE(n)` generates a series of numbers. Before these functions, you needed tricks (array formulas, `Ctrl+Shift+Enter`). Microsoft 365 also has `GROUPBY` and `PIVOTBY`, which build a whole summary table with one formula; the next section does it with a pivot table, which exists in every version.

The function `LET` gives a **name** to an intermediate result inside a formula, which makes it readable and avoids computing the same thing twice: `=LET(total, SUM(Amount), n, COUNTA(A:A)-1, total/n)` computes the average amount per line.

```text
=COUNTA(UNIQUE(Lines!I2:I29828))  →  6
=SUM(FILTER(Lines!M2:M29828,Lines!E2:E29828="Website"))  →  617,715.45
=LET(a,SUM(Lines!M2:M29828),b,COUNTA(Lines!A2:A29828),ROUND(a/b,2))  →  44.41
```

The single-value results were checked: there are **6 distinct categories**, the total of the **Website** lines is \$617,715.45 (the same as `SUMIFS`, found by another path), and the **average amount of a line** is **\$44.41**. However, **the spill itself** (the list displayed over several cells) cannot be checked with our tool: we cross-checked it with pandas (`unique`, `sort_values`, Boolean filter), which gives the same rows. These functions are missing from old versions of Excel: a workbook that uses them **does not recalculate** on the computer of a colleague who has one (⚠️ to be checked before sharing).

### 2.1.10 Errors, and Excel in another language

Excel signals an impossible formula with an error code starting with `#`. Recognizing them will save you a great deal of time.

```text
=1/0  →  #DIV/0!
=VLOOKUP("zz",Products!A2:B121,2,FALSE)  →  #N/A
="a"+1  →  #VALUE!
=INDEX(Products!A:A,2000000)  →  #REF!
=UNKNOWNNAME(1)  →  #NAME?
=IFERROR(1/0,"n/a")  →  n/a
```

| Code | Meaning | Typical cause |
|---|---|---|
| `#DIV/0!` | division by zero | empty or zero denominator |
| `#N/A` | value not available | lookup with no result |
| `#VALUE!` | wrong type of argument | text instead of a number, ranges of different sizes |
| `#REF!` | invalid reference | deleted row or column, `INDEX` outside the range |
| `#NAME?` | unknown name | typo in a function or a name |
| `#NUM!` | impossible numerical value | square root of a negative number |
| `#NULL!` | empty intersection | space used instead of `,` or `:` |
| `#SPILL!` | result that spills onto occupied cells | blocked formula with several results |
| `#####` | column too narrow | not a calculation error: widen the column |

The block above produced five of these errors with LibreOffice (division by zero, lookup with no result, text plus a number, reference outside the range, unknown name): `#DIV/0!`, `#N/A`, `#VALUE!`, `#REF!` and `#NAME?`. One known **difference**: the square root of a negative number returns `#NUM!` in Excel and `#VALUE!` in LibreOffice; the list above follows Excel and could not be entirely checked. The codes are translated too: a French Excel displays `#NOM?` for `#NAME?` and `#VALEUR!` for `#VALUE!`.

To **find** the errors in a workbook: `ISERROR(cell)` returns `TRUE` or `FALSE`; the count `=SUMPRODUCT(--ISERROR(range))` gives the number of errors in a range; the *Formula Auditing* tools (*Formulas* tab) trace the precedents of a cell. A clean workbook displays **no errors**: an `#N/A` left in place is an alarm that someone has switched off.

#### If your Excel speaks another language

An `.xlsx` file stores the **English names** of the functions and the `,` separator; Excel displays them in the user's language. The file you send therefore opens correctly on a French or a Spanish computer, but a formula copied from a web page or an email does not: in a French Excel, the separator is `;`, the decimal is a comma, and the functions have French names. `=SUMIFS(M2:M9,E2:E9,"Website")` becomes `=SOMME.SI.ENS(M2:M9;E2:E9;"Website")`. Here, as an example, are the French equivalents of the functions of this chapter.

| English | French | English | French |
|---|---|---|---|
| `SUM`, `SUMIFS`, `SUMIF` | `SOMME`, `SOMME.SI.ENS`, `SOMME.SI` | `LEFT`, `RIGHT`, `MID` | `GAUCHE`, `DROITE`, `STXT` |
| `COUNTIFS`, `COUNTBLANK` | `NB.SI.ENS`, `NB.VIDE` | `TRIM`, `PROPER`, `LEN` | `SUPPRESPACE`, `NOMPROPRE`, `NBCAR` |
| `AVERAGEIFS` | `MOYENNE.SI.ENS` | `FIND`, `SUBSTITUTE`, `VALUE` | `TROUVE`, `SUBSTITUE`, `CNUM` |
| `IF`, `IFS`, `IFERROR` | `SI`, `SI.CONDITIONS`, `SIERREUR` | `CONCAT`, `TEXTJOIN`, `TEXT` | `CONCAT`, `JOINDRE.TEXTE`, `TEXTE` |
| `AND`, `OR`, `NOT` | `ET`, `OU`, `NON` | `YEAR`, `MONTH`, `EOMONTH` | `ANNEE`, `MOIS`, `FIN.MOIS` |
| `VLOOKUP`, `XLOOKUP` | `RECHERCHEV`, `RECHERCHEX` | `EDATE`, `WEEKDAY`, `NETWORKDAYS` | `MOIS.DECALER`, `JOURSEM`, `NB.JOURS.OUVRES` |
| `INDEX`, `MATCH` | `INDEX`, `EQUIV` | `FILTER`, `SORT`, `UNIQUE` | `FILTRE`, `TRIER`, `UNIQUE` |
| `SUMPRODUCT`, `LET` | `SOMMEPROD`, `LET` | `TRUE`, `FALSE` | `VRAI`, `FAUX` |

> ✅ **Key takeaways.**
> - A formula is a **recipe**: relative references move, absolute references (`$`) and **names** stay put; an Excel table **grows** by itself.
> - `SUMIFS`: the range to sum **comes first**; the ranges must have **the same size**; a range that is too short signals **nothing**.
> - `VLOOKUP`: always `FALSE` for an exact match; it looks to the right and breaks if you insert a column; prefer `INDEX+MATCH` or `XLOOKUP`.
> - `IFERROR` hides **every** error: use it sparingly.
> - A date is a **serial number**; check the day/month order after an import.
> - **Every important number is cross-checked by a second path** (here pandas): on the workbook, 29,827 lines, \$1,324,763.72, a zero gap on all the formulas checked.

> 📒 **Practice.** Workbook, chapter 2: applications 2.2 to 2.4, exercises 2.1 to 2.5.


## 2.2 Pivot tables and pivot charts

The **pivot table** (Excel writes *PivotTable*) is Excel's most powerful tool for an analyst: it summarizes thousands of rows in a table of a few rows and columns, **without writing a single formula**, and it can be rearranged in two clicks of the mouse. It is what answers the owner's question: "by category and by month, what did we sell?". This section explains how it reasons, how to build it, and above all how **not to take what it displays on trust**.

> ⚠️ **What is checked, and what is not.** The pivot table is an object specific to Excel, which our checking tool cannot build. For each pivot table in this section, we therefore give **three things**: a description of the steps, the **result the pivot table should display** (computed in pandas with `pivot_table`), and a **cross-check with `SUMIFS` formulas** computed by LibreOffice. If your pivot table displays something else, the pivot table (or its source) is at fault.


### 2.2.1 The principle: rows, columns, values, filters

A pivot table takes a **data table** (one row per observation, one column per variable) and groups it according to **four areas** that you fill by dragging fields:

- **Rows**: the fields whose distinct values each become a row of the table (for example `category`);
- **Columns**: the fields whose distinct values each become a column (for example `channel`);
- **Values**: the field to aggregate (for example `amount`) and the **way** to aggregate it: sum, count, average, minimum, maximum...;
- **Filters**: fields that restrict the rows taken into account (for example `promo_code`), without appearing in the table.

For each combination (row, column), the pivot table takes the rows of the data that have these values and applies the aggregation to them. This is exactly the operation that `SUMIFS` performs cell by cell; the pivot table does it **for all the cells at once**.


![The field pane of a pivot table: you drag the fields of the data into the four areas. Diagram drawn with matplotlib, not a capture of Excel (the labels vary with the version and the language).](figures/ch02-pivot-fields.png)

#### A pivot table by hand on eight rows

Take eight sales lines (category, channel, amount):

| # | Category | Channel | Amount |
|---|---|---|---|
| 1 | Cookware | Shop | 40 |
| 2 | Cookware | Website | 25 |
| 3 | Garden | Shop | 80 |
| 4 | Garden | Website | 60 |
| 5 | Cookware | Shop | 10 |
| 6 | Garden | Website | 30 |
| 7 | Cookware | Website | 15 |
| 8 | Garden | Shop | 20 |

With `category` in rows, `channel` in columns and the **sum** of the amount in values, each cell groups the rows concerned: Cookware × Shop = 40 + 10 = 50; Cookware × Website = 25 + 15 = 40; Garden × Shop = 80 + 20 = 100; Garden × Website = 60 + 30 = 90. The row and column totals are obtained by adding (Cookware = 90, Garden = 190, Shop = 150, Website = 130), and the grand total is **280**, which must equal the sum of the eight amounts: 40 + 25 + 80 + 60 + 10 + 30 + 15 + 20 = 280. This **control** (total of the pivot table = total of the source) is the most important one in the whole section.

### 2.2.2 Building a pivot table step by step

On the owner's workbook, here is the procedure (menu names vary with the version: **to be checked** on your computer):

1. Click a cell in the data; if it is not already an Excel table, press `Ctrl+T` to make it one (this is what will let the pivot table follow the new rows).
2. On the *Insert* tab, click *PivotTable*; choose a **new worksheet** as the destination.
3. In the field pane, drag `category` to *Rows*, `channel` to *Columns* and `amount` to *Values*.
4. By default, Excel displays **Sum of amount** (if the column contains only numbers); clicking the field lets you choose another aggregation and the **format** of the numbers (thousands separator, two decimals).

The expected result, computed by pandas:

```python
pt = L.pivot_table(index="category", columns="channel", values="amount", aggfunc="sum", margins=True, margins_name="Total")
print(pt.round(2).to_string())
```
<!--output-->
```text
channel          Shop     Social    Website       Total
category                                               
Bath         48682.72   13670.69   55157.43   117510.84
Cookware     98565.17   25137.50  109609.91   233312.58
Décor       111898.40   28008.19  118835.74   258742.33
Garden      149067.30   38686.18  166201.16   353954.64
Home        129080.56   34744.95  140788.49   304614.00
Stationery   23679.76    5826.85   27122.72    56629.33
Total       560973.91  146074.36  617715.45  1324763.72
```

The question that matters: **can we trust this table?** Let us cross-check it with 18 `SUMIFS` formulas (one per cell), computed by LibreOffice:

```text
18 SUMIFS cells against the pivot table: largest gap 0.0 $
sum of the 18 cells: 1,324,763.72 | total of the source: 1,324,763.72
```

The 18 cells are identical to the cent, and their sum matches the total of the source, **\$1,324,763.72**. The table is easy to read: Garden is the top category (\$353,954.64), ahead of Home (\$304,614.00) and Décor (\$258,742.33); the Website accounts for \$617,715.45, ahead of the Shop (\$560,973.91).


![The expected pivot table: categories in rows, channels in columns, sum of the amount, grand totals. Mock-up drawn with matplotlib from computed values (not a capture of Excel).](figures/ch02-pivot-table.png)

Finally, notice what the table does not show: **proportions**. Section 2.2.4 comes back to them.

### 2.2.3 Grouping dates: by month, by quarter, by year

The owner wanted a table **by month**. Putting `order_date` in rows produces 365 rows, one per day. Excel (in its recent versions) often groups dates automatically into months, quarters and years; otherwise, right-click a date, then *Group* lets you choose the levels (seconds, minutes, hours, days, **months**, **quarters**, **years**). The dates must be **real dates** (2.1.8): a column that contains text cannot be grouped.

```python
mp = L.assign(month=L["order_date"].dt.to_period("M")).pivot_table(index="month", columns="category", values="amount", aggfunc="sum", margins=True, margins_name="Total")
print(mp.round(0).astype(int).iloc[[0, 1, 5, 6, 10, 11, 12]].to_string())
```
<!--output-->
```text
category    Bath  Cookware   Décor  Garden    Home  Stationery    Total
month                                                                  
2025-01    10816     19475   19653    7455   27648        4132    89179
2025-02     7990     15519   16774    7649   20964        3746    72642
2025-06     6972     14775   13858   48204   19339        3782   106930
2025-07     6597     13837   13555   56711   17619        2902   111221
2025-11    15088     30688   27247   25807   38046        7016   143892
2025-12    17997     33689   60891   18763   44688        7817   183845
Total     117511    233313  258742  353955  304614       56629  1324764
```

The table (an extract: seven rows out of thirteen) tells three stories. The **Garden** category is seasonal: \$7,455 in January, \$56,711 in July, then \$18,763 in December. **Décor** peaks in December (\$60,891, more than double the \$27,247 of November). And the **total** reaches its maximum in December at \$183,845, more than double that of February (\$72,642).

```text
72 SUMIFS cells (6 categories × 12 months) against the pivot table: largest gap 0.0 $
sum of the 72 cells: 1,324,763.72
```

The 72 formulas (one per cell, with date bounds `">="&DATE(…)` and `"<"&DATE(…)`) give the same values as the grouping. If you want a summary by quarter: \$251,609 in the first quarter, \$310,783 in the second, \$314,572 in the third and \$447,800 in the fourth.

```text
by quarter: {1: 251609, 2: 310783, 3: 314572, 4: 447800}
share of the Shop by category: from 41.4 to 43.2 % | of the Website: from 45.9 to 47.9 %
```


![A pivot chart: 2025 revenue by month and by category (stacked). The same table as above, with all twelve months, drawn with matplotlib.](figures/ch02-pivot-chart.png)

A **pivot chart** is simply the chart of a pivot table: it follows its rows, columns and filters, and updates with it. It is a good exploration tool, less good for the final presentation (Volume IV of the series, Visualization and Communication).

> 📒 **Practice.** Workbook, chapter 2: application 2.5, exercise 2.6.

### 2.2.4 Showing proportions, calculating in a pivot table

For a field in the *Values* area, the *Show Values As* menu replaces the amounts with **proportions**: % of grand total, % of column total, % of row total, difference from a previous period, running total... They are computed from the same cells.

```text
% of grand total (Garden × Website): 12.5 %  | Website (column): 46.6 %
% of row total, Garden: {'Shop': 42.1, 'Social': 10.9, 'Website': 47.0}
% of row total, all categories: {'Shop': 42.3, 'Social': 11.0, 'Website': 46.6}
```

This changes everything in the reading. As a **% of grand total**, the Garden × Website cell is worth 12.5%: it is the largest cell, but this number mixes the size of the category with that of the channel. As a **% of row total**, we see that **all the categories are split between channels in roughly the same way** (from 41% to 43% for the Shop, from 46% to 48% for the Website): the channels do not specialize by category. The Website accounts for 46.6% of the total, the Shop 42.3%, Social 11.0%. Which proportion to choose depends on the question asked: **the right proportion is the one whose denominator matches the question**.

#### Calculated fields: beware of the ratio of sums

A **calculated field** adds to the pivot table a column defined by a formula on the other fields (for example `= margin / amount`). But the pivot table **sums first, then calculates**: a calculated field `margin / amount` gives the **ratio of the sums**, not the **average of the ratios** line by line. The two do not coincide:

```text
            average of line rates  ratio of sums
category                                        
Bath                         46.3           45.9
Cookware                     47.6           47.8
Décor                        48.6           49.8
Garden                       49.0           48.6
Home                         48.8           48.2
Stationery                   48.2           47.4
```

For **Décor**, the average margin rate per line is 48.6%; the ratio of sums (what a calculated field computes) is 49.8%. The difference arises because expensive lines have a higher relative margin in this category, and weigh more in the ratio of sums than in the simple average. **Neither is "wrong"**: they answer different questions ("the margin rate of a typical line" or "the margin rate of the category"). You need to know which one you are showing.

Another limit: a calculated field cannot count **distinct values** (the number of different customers, for example). For that you need the Power Pivot data model (section 2.5) or another tool.

### 2.2.5 Slicers, timelines and pitfalls

**Slicers** are filter buttons placed next to the pivot table (one button per channel, for example); the **timeline** is a date slider. They make a pivot table usable by someone who does not know it: this is the simplest way to build a small interactive dashboard.

The most frequent errors with a pivot table do not come from the pivot table, but from its **source**:

- **Do not count on the pivot table to refresh by itself.** If the data change, you must click *Refresh* (`Alt+F5`); last week's pivot table on this week's data is a great classic. You can ask for a refresh when the file is opened. (Microsoft is introducing an automatic refresh in Microsoft 365, for data in the same workbook: **to be checked** in your version.)
- **A source given as a fixed range** does not include the new rows; an **Excel table** (2.1.3) solves the problem.
- **Duplicates inflate the totals silently.** If 500 rows are copied twice in the source, the total goes from \$1,324,763.72 to \$1,345,630.05 (+\$20,866.33) and nobody gets a message. Checking the **number of rows** (29,827 expected) and the **uniqueness** of the line identifier detects them.
- **Empty cells** in the source show up as "(blank)" in the rows and columns, and distort averages if they are mistaken for zeros.
- **Numbers stored as text** do not add up: a pivot table will then display **Count of** instead of **Sum of**, which should alert you.

```text
duplicates: total of the source 1,324,763.72 → with 500 duplicated rows 1,345,630.05 | duplicated rows detected: 500
numbers stored as text (12.5, 30, 7): SUM = 0 | COUNTA = 3 | SUM after VALUE = 49.50
```

The last line reproduces this trap: three values written as text (`12.5`, `30`, `7`) give a sum of **0** and a count of 3; after conversion with `VALUE`, the sum is **49.5**, as it should be. Any zero sum over a column you believed to be filled deserves a look at the **type** of the cells.

> ✅ **Key takeaways.**
> - A pivot table **groups** a data table by fields in rows, columns and filters, and **aggregates** a field of values; each cell is a `SUMIFS`.
> - Always check: **total of the pivot table = total of the source**, and the expected **number of rows**; on our data, 18 cells and 72 cells cross-checked, zero gap, total \$1,324,763.72.
> - A **proportion** only makes sense with the right denominator; a **calculated field** gives a ratio of sums, not an average of ratios.
> - The pitfalls come from the **source**: forgotten refresh, fixed range, duplicates, blanks, numbers stored as text.

> 📒 **Practice.** Workbook, chapter 2: application 2.5, exercises 2.6 and 2.7.


## 2.3 Power Query for importing and transforming data

Every Monday, the owner receives the register export, opens it, deletes the title rows by hand, removes the total row, fixes the capitals, converts the commas into points... then starts all over again the following week. **Power Query** is the Excel tool that replaces these gestures with a **recorded recipe**: you build it once, and replay it in one click on each new export. This section explains its principle, shows the recipe on the register export, and checks each step with pandas.

> ⚠️ **What is checked, and what is not.** Power Query is a component of Excel (and of Power BI) that we could not run. The **scripts in the M language** in this section are therefore **not run** and their syntax is **to be checked** in your version. However, **each step is reproduced in pandas** on the real file `register_export_raw.csv`, with the number of rows at each step and a final control: these are the results your query should give.

### 2.3.1 The idea: a recipe of recorded steps

Power Query (*Data → Get Data*) opens an editor in which each transformation (removing rows, changing a type, splitting a column, merging two tables...) becomes an **applied step**, listed in a pane on the right. The set of steps is the **query**. Three properties set it apart from cleaning by hand:

- **it can be replayed**: on the next file, one click on *Refresh* redoes all the steps in the same order;
- **it can be read**: the steps have names, and you can see where a piece of data changed; the query is also a **document** of the processing (section 2.4);
- **it does not touch the source**: the original file stays intact, and the result is loaded into a sheet or into the data model.

Behind the interface, each step is a line of code in a functional language called **M**. You can ignore it at first (you click), and read it later to understand or correct a query.


### 2.3.2 Importing: formats, encoding, regional settings

Power Query can read Excel workbooks, text and CSV files, **entire folders** (all the files in a directory, stacked), databases, and web pages. For a text file, **three settings** decide everything, and this is where most import errors are born:

- the **delimiter** (comma, semicolon, tab): our export uses the semicolon because, with the register's European settings, the comma is the decimal separator;
- the **encoding**: old Windows exports are in `cp1252` (ANSI), modern files in UTF-8;
- the **regional settings** (*locale*): they define the decimal comma (`52,43`) and the order of dates (`03/11/2025` = day/month/year).

Let us look at the file as the register delivers it. We read it **without interpreting anything**: everything as text, without a header, keeping the blank rows.

```python
raw = pd.read_csv("data/register_export_raw.csv", sep=";", encoding="cp1252", header=None, dtype=str, skip_blank_lines=False)
print(raw.shape)
print(raw.iloc[:6, :4].fillna("").to_string(header=False))
```
<!--output-->
```text
(289, 8)
0            Register export - Shop                               
1  Period: 03/11/2025 to 09/11/2025                               
2                                                                 
3                        Ticket no.        Date   Time        Item
4                            T33133  03/11/2025  09:00  BOX RUSTIC
5                            T33137  03/11/2025  10:35  Rug nordic
```

The file has **289 rows** and 8 columns. We see a **title**, a **period** row, an **empty** row, then the real header (`Ticket no.`, `Date`, …) on the fourth row. An automatic import, which assumed a header on the first row, would put this title in the column names and turn every column into **text**.

```text
unreadable characters if we decode as UTF-8 instead of cp1252: 80
dates 03/11/2025 read the American way: ['March 11, 2025', 'March 11, 2025', 'March 11, 2025']
```

Two import errors illustrate the settings. With the **wrong encoding**, 80 accented characters are unreadable (`é` becomes `�`): a `Décor` no longer matches anything. With the **wrong regional settings**, November 3 (`03/11/2025`) is read as **March 11**, and this is what a US computer does by default. Since every date in this week has a day below 10 and the month 11, **all** the rows would be shifted by several months, without the slightest error message.

### 2.3.3 The cleaning steps, one by one

Here is the recipe for the register export. For each step, we give the Power Query operation (its name in the interface, **to be checked** for your version) and the pandas equivalent, with the **number of rows** after the step.

| # | Power Query step | pandas equivalent | Rows after |
|---|--------------------------|-------------------------------|---------|
| 1 | Remove Top Rows (3) | `.iloc[3:]` | 286 |
| 2 | Use First Row as Headers | `.columns = …` | 285 |
| 3 | Remove the repeated header rows (filter `Ticket no.` ≠ `Ticket no.`) | `[t["Ticket no."] != "Ticket no."]` | 281 |
| 4 | Remove the total row (filter out the empty `Qty`) | `[t["Qty"].notna()]` | 280 |
| 5 | Change Type, Using Locale (a locale with decimal commas and day-first dates, such as `fr-FR`) | `to_datetime(format=…)`, `astype` | 280 |
| 6 | Clean the text (spaces, capitals) | `.str.strip().str.capitalize()` | 280 |
| 7 | Add a column: corrected amount | `fillna(Qty × Price)` | 280 |

```python
t = raw.iloc[3:].reset_index(drop=True)
t.columns = t.iloc[0]; t = t.iloc[1:].reset_index(drop=True)
n_after_header = len(t)
t = t[t["Ticket no."] != "Ticket no."]; n_no_repeats = len(t)
t = t[t["Qty"].notna()].copy(); n_no_total = len(t)
print(len(raw), "→", n_after_header, "→", n_no_repeats, "→", n_no_total, "rows")
```
<!--output-->
```text
289 → 285 → 281 → 280 rows
```

We go from 289 rows to **280 sales rows**, by removing three rows at the top, the real header, four repeated headers (the export reproduced them on each "page") and one total row. The total row is precious: we keep it aside, and it will serve as a **control total**.

Next come the types and the text:

```python
for c in ["Unit price", "Amount"]:
    t[c] = t[c].str.replace(",", ".").astype(float)          # decimal comma -> point
t["Qty"] = t["Qty"].astype(int)
t["Date"] = pd.to_datetime(t["Date"], format="%d/%m/%Y")
t["Item"] = t["Item"].str.strip().str.capitalize()           # "BOX RUSTIC" -> "Box rustic"
t["Category"] = t["Category"].str.strip().str.capitalize()   # "home" -> "Home"
print(t["Category"].value_counts().to_dict())
print("missing amounts:", int(t["Amount"].isna().sum()))
```
<!--output-->
```text
{'Décor': 68, 'Home': 52, 'Cookware': 50, 'Stationery': 40, 'Bath': 38, 'Garden': 32}
missing amounts: 8
```

Two choices deserve attention. First the **case**: Power Query's "Capitalize Each Word" function (`Text.Proper`) would give `Bath Oil Matte` and `Bowl Modern`, which no longer match the catalog (`Bath oil matte`, `Bowl modern`); the right transformation is **one initial capital, the rest in lowercase** (`Text.Upper` of the first character, `Text.Lower` of the rest). Then the **8 missing amounts**: what should we put there?

#### Filling in the missing amounts, and checking ourselves

A natural solution is to recompute `Qty × Unit price`. But the total row of the file lets us **check** this repair: it announces \$11,561.47.

```text
total announced by the export: 11,561.47 | sum after repair: 11,564.09 | gap: 2.62
```

The repaired sum is **\$11,564.09** against **\$11,561.47**: a gap of **\$2.62**. The repair is therefore **a little too generous**: one of the eight rows had a **discount** (a 5% promo code on a \$52.43 box), and `Qty × Price` ignores it. We know this because we have the source; the control itself does not say *which* row is wrong, but it **proves** that there is a gap, something a silent repair would never have revealed. Two attitudes are defensible: report the gap and leave an "estimated amount" flag in a column, or go and find the discount in the source (here, the orders table). **Never repair without checking.**

Here is the complete query in the M language (not run); replace the path with your own, because Power Query requires the complete path of the file.

```text
let
    Source = Csv.Document(File.Contents("C:\data\register_export_raw.csv"), [Delimiter=";", Columns=8, Encoding=1252]),
    NoTitle = Table.Skip(Source, 3),
    Headers = Table.PromoteHeaders(NoTitle, [PromoteAllScalars=true]),
    NoRepeats = Table.SelectRows(Headers, each [#"Ticket no."] <> "Ticket no."),
    NoTotal = Table.SelectRows(NoRepeats, each [Qty] <> null and [Qty] <> ""),
    Types = Table.TransformColumnTypes(NoTotal, {{"Date", type date}, {"Qty", Int64.Type},
             {"Unit price", type number}, {"Amount", type number}}, "fr-FR"),
    CleanText = Table.TransformColumns(Types, {{"Item", each Text.Upper(Text.Start(Text.Trim(_), 1)) & Text.Lower(Text.Middle(Text.Trim(_), 1))},
             {"Category", each Text.Upper(Text.Start(Text.Trim(_), 1)) & Text.Lower(Text.Middle(Text.Trim(_), 1))}}),
    Corrected = Table.AddColumn(CleanText, "Corrected amount", each if [Amount] = null then [Qty] * [Unit price] else [Amount], type number)
in
    Corrected
```

*Syntax to be checked in your version of Power Query, in particular the column names between `#"…"` and the treatment of the empty `Qty` column.*


![The Power Query editor: on one side the applied steps (each of which can be replayed), on the other the preview of the result. Diagram drawn with matplotlib, with the real values of the export, not a screenshot.](figures/ch02-power-query.png)

> 📒 **Practice.** Workbook, chapter 2: application 2.6, exercise 2.8.

### 2.3.4 Splitting, merging columns, unpivoting

Three transformations of shape come back again and again.

**Splitting a column.** The ticket number `T33133` mixes a letter and a number. *Split Column → By Number of Characters* gives `T` and `33133`, which pandas does with `t["Ticket no."].str[0]` and `.str[1:]`. You can also split `First Last` by delimiter (the space), or an address by comma.

**Merging columns.** The reverse: `Date` and `Time` (two text columns) become a single timestamp that can be used for sorting or grouping.

**Unpivoting.** Many reporting tables are **wide**: one row per category, one column per month. For a pivot table, a chart or a join, you need the **long** format: one row per pair (category, month). The *Unpivot Columns* operation makes this change; the reverse is *Pivot Column*. Take the wide table of 2025 revenue by category and by month: 6 rows and 12 month columns.

```python
wide = L.assign(month=L["order_date"].dt.to_period("M").astype(str)).pivot_table(index="category", columns="month", values="amount", aggfunc="sum")
long = wide.reset_index().melt(id_vars="category", var_name="month", value_name="amount")
print(wide.shape, "→", long.shape, "| total preserved:", round(long["amount"].sum(), 2))
```
<!--output-->
```text
(6, 12) → (72, 3) | total preserved: 1324763.72
```

The 6 × 12 cells become **72 rows**, and the total (\$1,324,763.72) is **preserved**: this is the control for any reshaping. The long format is the one analysis tools expect (chapter 4 of this volume): one column per variable, one row per observation.

### 2.3.5 Merging and appending queries

**Appending** queries stacks tables with the same structure: the exports of each week of the year, for example. With the **From Folder** option, Power Query reads all the files in a directory and stacks them: dropping next week's file into the folder is enough, and one click on *Refresh* updates everything. The files must have **the same column names**, because Power Query matches columns by name, not by position. If a column has been renamed in one file, the query fails as soon as a step mentions that column, which is **a good sign** (the error is visible); but if no step mentions it, the column may silently disappear or be half filled with `null` values: after stacking, count the rows and the empty cells.

**Merging** queries is a **join**: each row of one table receives columns from another, using a common key. Power Query's join types have their equivalents in pandas and SQL (chapter 3):

| Power Query | pandas | What we keep |
|---|---|---|
| Left Outer | `how="left"` | all the rows of the left table |
| Inner | `how="inner"` | only the rows that have a match |
| Left Anti | `how="left"` then filter on the missing values | the rows **without** a match |

Let us attach to the register export the **purchase cost** from the catalog, to compute the week's margin. The export does not contain the product identifier, only the **item name**: the join key will be the name.

```python
key = lambda s: s.str.lower()
prod = P.assign(key=key(P["product_name"]))
t["key"] = key(t["Item"])
m1 = t.merge(prod[["key", "purchase_cost"]], on="key", how="left")
print(len(t), "rows before,", len(m1), "after the join on the name alone | total", T.fmt(m1["Corrected amount"].sum()))
```
<!--output-->
```text
280 rows before, 560 after the join on the name alone | total 23,128.18
```

**The number of rows has doubled** (280 → 560) and so has the total (\$23,128.18 instead of \$11,564.09): the item name **is not a key**. The catalog has 120 products but only **60 distinct names**: each name refers to two products, usually at different prices. The join attaches each sales row to **each** of the two products, and nobody gets an error message. This is the most costly merge error: **always check the number of rows before and after a join**.

To remove the ambiguity, let us add the **price** to the key: the register price in November 2025 is the catalog price plus 3% (the increase of January 1, 2025, rounded to the cent).

```python
prod["register_price"] = (prod["selling_price"] * 1.03).round(2)
m2 = t.merge(prod[["key", "register_price", "purchase_cost"]], left_on=["key", "Unit price"], right_on=["key", "register_price"], how="left")
print(len(t), "→", len(m2), "rows | without a match:", int(m2["register_price"].isna().sum()))
catalog_dups = prod[prod.duplicated(["key", "register_price"], keep=False)][["product_id", "product_name", "selling_price", "purchase_cost"]]
print(catalog_dups.to_string(index=False))
```
<!--output-->
```text
280 → 285 rows | without a match: 0
 product_id  product_name  selling_price  purchase_cost
         62 Notepad matte            2.9           1.53
         72 Notepad matte            2.9           1.53
```

The result has 285 rows where 280 are expected: **five rows are still duplicated**, because the catalog itself contains **two identical products** (`Notepad matte`, identifiers 62 and 72, same price, same cost). This is an anomaly of the **catalog**, to be reported to its owner; in the meantime, we **remove the duplicates from the catalog** before merging (Power Query's *Remove Duplicates* step).

```text
after removing the catalog duplicates: 280 rows | without a match: 0
margin for the week: $5,715.57 on $11,564.09 of sales
cross-check with the database: lines 280 | amount 11,561.47 | control total of the file 11,561.47
```

After the duplicates are removed, the join does return **280 rows**, all matched. The margin for the week is **\$5,715.57** on \$11,564.09 of sales (with the repaired amount); and the cross-check with the sales database confirms the **control total**: 280 lines, \$11,561.47, exactly the value of the export's total row. The \$2.62 repair gap is therefore indeed the discount (5% of \$52.43) that `Qty × Price` ignored.

Here is the merge in the M language (not run); `Catalog` is a query on the `Products` sheet, to which a `RegisterPrice` column has been added:

```text
Merged = Table.NestedJoin(Corrected, {"Item", "Unit price"}, Catalog, {"product_name", "RegisterPrice"}, "Cat", JoinKind.LeftOuter),
Columns = Table.ExpandTableColumn(Merged, "Cat", {"purchase_cost"})
```

### 2.3.6 Power Query, formulas or Python?

| | Excel formulas | Power Query | Python / SQL |
|---|---|---|---|
| Strength | immediate, visible | replayable without code | very large volumes, reproducible, version control |
| Weakness | hard to replay cleanly | specific to the Microsoft ecosystem | requires learning a language |
| Choose it for | one-off calculations, small tables | **recurring import and cleaning of files** | heavy processing, or work to share within a team |

> 🧭 **In practice.** If you do the same file manipulation twice, **make it a query**. If the file exceeds a million rows, or if the processing has to run with nobody there, move to SQL or Python (chapters 3 and 4).

> ✅ **Key takeaways.**
> - A Power Query query is a **list of replayable steps**; it does not modify the source.
> - Three import settings decide everything: **delimiter, encoding, regional settings** (on our export: 80 unreadable characters with the wrong encoding; all the dates shifted with the wrong settings).
> - **Count the rows at each step** (289 → 280 on the export) and **check a total** (\$11,561.47): the \$2.62 gap revealed that the repair ignored a discount.
> - A join on a **non-unique** key multiplies the rows (280 → 560) without any error: check that the keys are unique and count the rows before and after.
> - Unpivoting preserves the total (72 rows, \$1,324,763.72): reshaping is checked like everything else.

> 📒 **Practice.** Workbook, chapter 2: application 2.6, exercises 2.8 and 2.9.


## 2.4 Good spreadsheet practices

A workbook is not just a calculation: it is a **document that someone else will open**, often months later, and often the person who wrote it and no longer remembers anything. Spreadsheet errors almost never come from a misunderstood formula; they come from a **structure** that hides them. This section gathers the practices that make a workbook **readable, verifiable and durable**.


### 2.4.1 A layered structure

The golden rule is to **separate what goes in, what is calculated and what is shown**. A good workbook has at least four types of sheets:

| Sheet | Content | Rule |
|---|---|---|
| `README` | what the workbook is for, who made it, when, where the data come from, how to refresh it | written **first**, read first |
| `Data` (or several) | one table per sheet, raw or cleaned | **no decorative formatting, no summary formulas** |
| `Calculations` | the formulas and pivot tables that read the data | nothing typed by hand, except the **assumptions** |
| `Presentation` | the numbers and charts meant for the readers | contains only **links** to the calculations |

This separation has three advantages. When the data change (a new week, a new export), you **replace the data sheet** and everything recalculates. When you wonder where a number comes from, you trace it back from the presentation to the calculations, then to the data. And when you give the workbook to someone else, they know **where they may touch** and where they must not.

The opposite is the "all-in-one" workbook: a dashboard that mixes pasted data, intermediate calculations in scattered cells, and retyped numbers. It works on the day it is made, then never again.

### 2.4.2 Clean data: one row, one observation

Analysis tools (pivot tables, Power Query, pandas, SQL) expect **tidy** data:

1. **one row = one observation** (here, one item sold);
2. **one column = one variable**, with **a single type** (only dates, only amounts);
3. **a single header row**, with short names and **no merged cells**;
4. **no rows or columns of totals, titles or blanks** in the middle of the data;
5. **one piece of information per cell** (not "Shop / City A" in the same cell);
6. **categories always written the same way** (a list of allowed values).

Let us compare two ways of presenting the same sales. First the presentation "to be read", which a human likes; then the presentation "to be analyzed".


![To avoid: a title on the first row, a blank row, a total column and, above all, a subtotal row in the middle of the data. Pleasant to read, impossible to analyze. Mock-up drawn with matplotlib.](figures/ch02-untidy.png)

![To do: one header row, one row per item sold, one column per variable, no totals. Mock-up drawn with matplotlib.](figures/ch02-tidy.png)

With the first form, a pivot table would take "Subtotal Q1" for a month, the title row for a header, and the `Total` column for a category. With the second, everything works: you group by whatever you want. When you **receive** data in the first form (this is frequent), putting it back into shape is precisely what Power Query (section 2.3) does.

⚠️ **Two details that matter.** First, **identifiers**: a code such as `007` or `00512` loses its zeros if Excel takes it for a number; store it as **text** (text format *before* typing). Then, **merged cells**: they break sorting, filtering and pivot tables; to center a title over several columns, use the *Center Across Selection* alignment, which merges nothing.

### 2.4.3 Separating assumptions from formulas

A formula that contains a **hard-coded number** is a time bomb: `=B2*1.03` does not say what 1.03 stands for, and nobody thinks of changing it when the rate changes. The rule is simple: **every parameter lives in a labeled cell**, and the formulas refer to it (by an absolute reference or a name, 2.1.2 and 2.1.3).

Let us illustrate it with a simple forecast for 2026. The assumptions are placed in a sheet called `Hyp`: volume +5%, price +3%, purchase cost inflation +2%. Revenue in 2026 is the 2025 figure multiplied by `(1 + volume) × (1 + price)`; the purchase cost is that of 2025 multiplied by `(1 + volume) × (1 + inflation)`; the margin is the difference.

```text
2025 revenue: 1,324,763.72 | 2025 purchase costs: 684,952.84 | 2025 margin: 639,810.88
2026 margin (volume +5%): 699,147.47 | 2026 revenue: 1,432,731.96 | cross-check in Python: 699,147.47
2026 margin if the volume stays stable: 665,854.73
2026 margin compared with 2025: 9.3 % (volume +5%) and 4.1 % (stable volume)
```

Under these assumptions, the margin goes from **\$639,810.88** to **\$699,147.47** (+9.3%); if the volume stays stable, it comes to **\$665,854.73** (+4.1%). **Changing a single cell** (the volume) is enough to go from one to the other: this is called a **sensitivity analysis**, and it is possible only because the assumption is written **in just one place**.

> 🧭 **In practice.** Give the input cells a **color** (for example a pale yellow background) and **only one** color: everything else is calculated and must not be edited. Add a "source" or "comment" column next to each assumption: where does this 3% come from?

### 2.4.4 Checking yourself: validation, conditional formatting, control sheet

You can only fix what you can see. Three Excel tools help to **make errors visible**:

- **data validation** (*Data → Data Validation*) restricts what a cell accepts: a list of values (the three channels), a number between two bounds, a date within the period. Typing `Websit` instead of `Website` is refused at entry rather than detected in a wrong total. One caution: validation controls typing, not pasting; values pasted over the cells get through;
- **conditional formatting** colors the cells that meet a condition (negative values, duplicates, gaps above a threshold);
- a **control sheet** gathers formulas that answer the question "is this workbook intact?".

Here is our control sheet, computed by LibreOffice on the owner's data, then on a copy where **500 rows are counted twice** (a copy-and-paste accident, the error of section 2.2.5). The controls are: number of rows, number of duplicates (rows minus distinct values of the identifier), empty cells in a key column, date range, zero or negative amounts, total, and a verdict that compares the number of rows and the total with their **expected values**.

```text
control                           sound data  with 500 duplicates
number of rows                        29,827               30,327
duplicate identifiers                      0                  500
empty channels                             0                    0
earliest date                     01/01/2025           01/01/2025
latest date                       12/31/2025           12/31/2025
amounts ≤ 0                                0                    0
total of the amounts            1,324,763.72         1,345,630.05
verdict                                   OK                  GAP
```

The sound workbook passes every control (29,827 rows, no duplicates, no missing channel, dates from 01/01/2025 to 12/31/2025, no negative amount, verdict **OK**). The damaged copy is detected immediately: 30,327 rows, **500 duplicates**, a total of \$1,345,630.05 instead of \$1,324,763.72, and a verdict of **GAP**. **The expected values** (29,827 rows, \$1,324,763.72) come from a **source other** than the workbook (for example the accounts, or the database): this is what makes the control useful, because a control that compares the workbook with itself proves nothing.

### 2.4.5 The spreadsheet errors everyone makes

Spectacular spreadsheet errors have simple, recurring **mechanisms**. Recognizing them is worth more than memorizing anecdotes.

**1. Automatic conversion.** Excel interprets what you type or import: `1-2` becomes a date, `007` becomes 7, a name that looks like a date becomes a date. Genetics researchers learned this the hard way: gene names such as `SEPT2` or `MARCH1` were converted into dates in published lists, to the point that the nomenclature committee ended up **renaming** the genes (they are now `SEPTIN2` and `MARCHF1`). To avoid the conversion, import as **text** (Power Query, section 2.3) or set the column to text format **before** pasting; recent versions of Excel also let you turn off some conversions (*File → Options → Data*).

**2. Rounding and precision.** A spreadsheet displays a rounded number but calculates with the full number. Illustrations on our data and on a few famous numbers:

```text
sum of the amounts rounded to one decimal, first 29 rows: 1,281.90 | rounded sum: 1,281.70
ROUND(2.675, 2) in the spreadsheet: 2.68 | round(2.675, 2) in Python: 2.67
(0.1 + 0.2) − 0.3 in the spreadsheet: 0 | in Python: 5.551115123125783e-17
12345678901234567 in the spreadsheet: 12,345,678,901,234,600
```

- **The sum of the rounded values is not the rounded sum**: \$1,281.90 against \$1,281.70 over only 29 rows.
- **Different tools, different rounding**: the spreadsheet rounds 2.675 to 2.68 (the "5 goes up" convention applied to the decimal number), whereas Python gives 2.67, because 2.675 **cannot be represented exactly** in binary (it is stored slightly below); likewise, `(0.1 + 0.2) − 0.3` is 0 in the spreadsheet and 5.55 × 10⁻¹⁷ in Python: the spreadsheet "cleans up" some small residues, which can hide a precision problem.
- **Precision is limited to 15 significant digits**: a 17-digit identifier (`12345678901234567`) loses its last digits (LibreOffice displays 12,345,678,901,234,600 here). **Long identifiers (card numbers, account numbers) must be stored as text.**

For amounts, the rule is to **choose where you round** (at the line? at the total?) and stick to it: a gap of a few cents between two documents is almost always a matter of rounding, not a calculation error.

**3. The forgotten range.** `=SUM(M2:M29028)` forgets the last 800 rows (\$33,638.83 less, section 2.1.4). A much-cited economics paper suffered an error of this type, revealed in 2013: an average whose range left out five countries. Against this: Excel tables, a control of the total.

**4. The limits of the format.** An `.xlsx` file is limited to **1,048,576 rows** and 16,384 columns; the old `.xls` format stopped at **65,536 rows**. In 2020, a public health agency lost track for several days of nearly 16,000 reported cases, because a results file was saved in the old format (according to widely published reports). Data beyond a million rows **have no place in a spreadsheet grid**: database, SQL, Python.

**5. Links and frozen values.** A workbook that reads another workbook through an external link displays the old value if the source file has moved; a "paste special, values" freezes a number that will never update again. Both are legitimate, **provided you document them**.

### 2.4.6 Documenting, protecting, versioning, sharing

**Documenting.** The `README` sheet answers in ten lines: *what is this workbook for? who produced it, when, for whom? what are the data sources and their dates? how do I refresh it? what are the assumptions? what are the known limits?* Cell comments are for exceptions ("value corrected by hand on March 12, see the supplier's email").

**Naming and versioning.** A file is called `sales_2025_v03_2025-12-31.xlsx` rather than `sales_final_really_final.xlsx`: a version number, an ISO date (year-month-day, which sorts correctly in alphabetical order). If the workbook is shared in an online space, the **version history** lets you go back; if the work is important, a **change log** (one more sheet) records who changed what.

**Protecting.** Protecting a sheet or cells locks the formulas and leaves the input cells free: this is a **guardrail against slips**, not a security measure (the passwords that protect a sheet are easy to bypass). For confidential data, access control happens at the level of the **folder or the file**, not the sheet. Workbooks that contain **personal data** (names, addresses, phone numbers of customers) are subject to confidentiality rules, and email is a poor way to circulate them: Volume II devotes a supplementary chapter to this.

**Sharing.** To circulate a number, a **PDF** or a read-only presentation sheet is better than the working file; to exchange data, a **CSV** (simple, universal) is better than a workbook full of formulas and links.

> 🧭 **Checklist for a reliable workbook.**
> 1. A `README` sheet: purpose, author, date, sources, assumptions.
> 2. Data and calculations **separated**; data in an **Excel table**, one row per observation.
> 3. **No hard-coded numbers** in formulas: labeled assumption cells.
> 4. A **control sheet** comparing with an independent source.
> 5. **No errors** displayed (`#N/A`, `#REF!`...), no merged cells.
> 6. A **versioned** and dated file name.

> ✅ **Key takeaways.**
> - Separate what **goes in** (data, assumptions), what is **calculated** and what is **shown**.
> - **Tidy** data (one row, one observation) make every tool work; a table made "for the eye" defeats them.
> - A hard-coded parameter is a future error: one cell, one name, one sensitivity analysis (here: a 2026 margin of \$699,147.47 or \$665,854.73 depending on the volume).
> - **Check**: rows, duplicates, blanks, dates, total compared with an **independent source** (500 duplicates detected, verdict GAP).
> - The famous errors have simple mechanisms: automatic conversion, rounding, forgotten range, limits of the format, links and frozen values.

> 📒 **Practice.** Workbook, chapter 2: application 2.7, exercises 2.10 and 2.11.


## 2.5 ➕ Going further: advanced Excel

> 🧭 **Supplementary section.** It presents what Excel can do beyond the spreadsheet: a linked **data model** (Power Pivot), a language of **measures** (DAX), **automation** (VBA macros, Office Scripts), then it answers the question that ends every Excel course: **when should you leave it?** None of the components in this section could be run on the machine that produced the book: the DAX, VBA and Office Scripts code is **not run** and its syntax is **to be checked**; each time, we give the **expected result**, computed with pandas or SQL.


### 2.5.1 Power Pivot and the data model

A classic pivot table works on **a single table**. But a company's data are spread over several tables: the sales lines (the **facts**, numerous events), the product catalog and the customer list (the **dimensions**, objects described once). Instead of adding columns to the sales table with `XLOOKUP` (2.1.6), Excel lets you **declare relationships** between tables in a **data model** (the component is called *Power Pivot*), then build a pivot table that draws on several tables at once.

A relationship links a column of the fact table to the **key** of a dimension: `Lines[product_id]` to `Products[product_id]`. It is of the **many-to-one** type (many sales lines for one product). For it to work, the key on the "one" side must be **unique**: this is what section 2.3.5 taught us to check (a product's name is not unique, its identifier is).

```text
relationship Lines → Products : unique identifiers in the catalog: True | lines without a known product: 0
relationship Lines → Customers: unique customer identifiers: True | lines without a known customer: 0
sales lines: 29,827 | products: 120 | customers: 6,000
```

Both relationships are **sound**: the identifiers on the "one" side are unique, and no sales line refers to an unknown product or customer (no "orphan" rows). This is the **integrity check** to make before declaring a relationship: Excel refuses a relationship whose key is duplicated on both sides, but orphan rows give no message, and their sales are filed under "(blank)".


![A star-shaped data model: in the center the fact table (`Lines`), around it the dimensions (`Products`, `Customers`, `Calendar`). Each arrow is a relationship (∞ on the fact side, 1 on the dimension side) and shows the direction in which filters travel: from the dimension to the facts. Diagram drawn with matplotlib.](figures/ch02-model.png)

This drawing is called a **star schema**. It has four decisive advantages over a single table with pasted columns: the **catalog is stored only once** (you correct a name or a category in a single place); the model handles **far more rows** than the Excel grid, because it stores them in memory in compressed form; it can **count distinct values** (the number of different customers), which a pivot table's calculated field cannot do (2.2.4); and it prepares the ground for the **measures** of the next subsection. The `Calendar` table is a special dimension: one row per day, with the month, the quarter and the year, indispensable for comparing periods.

### 2.5.2 DAX measures

**DAX** (*Data Analysis Expressions*) is the formula language of the data model. It looks like Excel formulas, but works differently: instead of calculating a cell, you define a **measure**, a calculation that is **re-evaluated in each cell of the pivot table**, according to the filters of that cell. The same measure gives the revenue of the whole year in the grand total and that of a category in the row of that category.

This is the difference from a **calculated column**, which is evaluated **row by row** when it is created (like a column of formulas) and stored. A simple rule: a calculated column is for **describing** a row (the unit cost of a sale); a measure is for **aggregating** (a sum, a ratio, a comparison).

Here are the measures the owner needs, in DAX (not run, syntax to be checked for your version):

```text
Revenue := SUM ( Lines[amount] )
Website Revenue := CALCULATE ( [Revenue], Lines[channel] = "Website" )
Margin := SUMX ( Lines, Lines[amount] - Lines[quantity] * RELATED ( Products[purchase_cost] ) )
Margin % := DIVIDE ( [Margin], [Revenue] )
Distinct Customers := DISTINCTCOUNT ( Lines[customer_id] )
Average Order Value := DIVIDE ( [Revenue], DISTINCTCOUNT ( Lines[order_id] ) )
Revenue LY := CALCULATE ( [Revenue], SAMEPERIODLASTYEAR ( 'Calendar'[date] ) )
Growth := DIVIDE ( [Revenue] - [Revenue LY], [Revenue LY] )
```

A few lines deserve an explanation. `CALCULATE` **modifies the filter context** before evaluating its first expression: `CALCULATE ( [Revenue], Lines[channel] = "Website" )` computes the revenue **as if** the table were filtered on the Website, whatever the cell where you put it. `SUMX` **iterates** over each row of the table, computes an expression (`RELATED` fetches the cost from the `Products` table through the relationship), then adds up: it is the calculation of the margin in section 2.1.6, without the additional column. `DIVIDE` returns a blank result, instead of an error, when the denominator is zero. `SAMEPERIODLASTYEAR` shifts the date context by one year ("LY" stands for *last year*): it is one of the **time intelligence** functions, which require a complete `Calendar` table, without gaps, and of course the sales of both years in the model.

The expected results, computed with pandas on the same workbook (and on all years for the comparison with 2024):

```text
Revenue            : 1,324,763.72
Website Revenue    : 617,715.45
Margin             : 639,810.88
Margin %           : 48.30%
Distinct Customers : 3,875
Average Order Value: 102.33 $ (12,946 orders)
Revenue LY (2024)  : 1,189,461.17
Growth             : 11.38%
```

We read: a revenue of \$1,324,763.72, of which \$617,715.45 on the Website; a margin of \$639,810.88, or **48.30%** of revenue; **3,875** distinct customers; an **average order value of \$102.33** over 12,946 orders; and a **growth of 11.4%** compared with 2024 (\$1,189,461.17). Notice that `Margin %` is a **ratio of sums**, by construction (2.2.4): this is the intended behavior of a measure, and it is what sets it apart from an average of ratios. Each measure then adapts **to the context of the table**: placed in a pivot table by category, `Margin %` gives the rate of each category, with a single definition.

> ⚠️ **Pitfall.** The filter context is the most difficult notion in DAX, and the source of errors: a measure that gives a good result in the total may give a wrong one in a cell, because a filter from another table spreads to it (or does not). **Test each measure on a case you can calculate by hand**, as we did here with pandas.

### 2.5.3 VBA macros and Office Scripts

A **macro** records a series of actions (formatting, copying, sorting...) and replays it on demand. Excel can record it while you work, and translates it into **VBA** code (*Visual Basic for Applications*). A workbook that contains macros must be saved in the `.xlsm` format, which email systems and security policies treat with suspicion, and rightly so: macros can do anything on your computer.

Here is a minimal macro (not run) that refreshes all the data connections, then exports the presentation sheet as a PDF:

```text
Sub PublishReport()
    ThisWorkbook.RefreshAll                         ' refreshes queries and pivot tables
    Application.CalculateUntilAsyncQueriesDone      ' waits for the queries to finish
    Sheets("Presentation").ExportAsFixedFormat Type:=xlTypePDF, _
        Filename:=ThisWorkbook.Path & "\report_" & Format(Date, "yyyy-mm-dd") & ".pdf"
End Sub
```

**Office Scripts** (Excel for the web, and recent desktop versions, with a Microsoft 365 business or education subscription; they can be triggered by Power Automate) play the same role with a different language, TypeScript:

```text
function main(workbook: ExcelScript.Workbook) {
    const sheet = workbook.getWorksheet("Data");
    const range = sheet.getUsedRange();
    console.log("rows:", range.getRowCount());
}
```

The first script (VBA) runs on the computer; the second is stored online and can run without your computer. Remember three principles. **A macro does not replace a formula**: whatever a formula does, it does in a visible way that can be recalculated; a macro does not. **Every macro must be documented**, because nothing in the sheet shows what it does. And **do not trust the macros you receive**: keep them disabled by default.

Microsoft 365 (business subscriptions) also lets you write **Python** in a cell, with `=PY(…)`: the calculation runs on Microsoft's servers, not on your computer, so check what your organization allows before sending it customer data.

### 2.5.4 When to leave Excel: SQL or Python?

Excel is the right tool in many situations, and the wrong one in others. The signals that say "it is time to change tools" are fairly clear:

| Signal | Why Excel struggles | Alternative |
|---|---|---|
| More than a million rows (or more than a few hundred thousand with formulas) | limit of the grid, slowness, huge file | database and SQL (chapter 3) |
| The same operation every week, with several steps | manual gestures, errors | Power Query, or a Python script |
| Several people edit at the same time | version conflicts | shared database, code repository |
| You must be able to **prove** and **replay** the analysis | scattered formulas, no history | versioned script, notebook (chapter 4) |
| Advanced statistical calculations (models, simulations) | limited functions | Python or R |

One last illustration, to **triangulate**: the Website's revenue in 2025, computed three times, with three independent tools (the spreadsheet formula, a SQL query on the database, pandas).

```python
con = sqlite3.connect("data/shop.db")
sql = """SELECT ROUND(SUM(l.amount), 2) FROM order_lines l JOIN orders o ON o.order_id = l.order_id
         WHERE o.channel = 'Website' AND o.order_date >= '2025-01-01'"""
print("SQL:", con.execute(sql).fetchone()[0])
print("pandas:", round(L.loc[L["channel"] == "Website", "amount"].sum(), 2))
```
<!--output-->
```text
SQL: 617715.45
pandas: 617715.45
```

Both give **\$617,715.45**, exactly the result of `SUMIFS` in section 2.1.4. Three tools, a single number: this is what makes it trustworthy. The next chapter teaches you to write this SQL query from scratch.

> ✅ **Key takeaways.**
> - A **data model** links tables through keys that are **unique** on the "one" side; check the integrity (unique keys, no orphan rows) before declaring a relationship.
> - A **DAX measure** is evaluated in each cell according to its filter context; a calculated column is evaluated row by row. `CALCULATE` modifies the context; a ratio of measures is a **ratio of sums**.
> - A **macro** automates but cannot be read like a formula: document it, and beware of those sent to you.
> - **Change tools** when the data exceed the grid, when the processing must be replayed with nobody there, or when you must prove it: SQL, Python, Power Query.
> - **Triangulate**: the same number obtained with three tools (here \$617,715.45) is a reliable number.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercise 2.12.


## 2.6 ➕ Going further: Google Sheets and Data Studio (formerly Looker Studio)

> 🧭 **Supplementary section.** Many teams work in the cloud rather than in a file: **Google Sheets** for the spreadsheet, **Data Studio** for dashboards (the tool was called Looker Studio from 2022 to 2026, and you will still meet that name). This section presents their spirit, their functions that do not exist in Excel, and the equivalences with what you have learned. **Nothing here could be run** (we have no account and no access to these services): all the examples of formulas are **not run** and to be checked in your environment; we recompute with SQL or pandas the results they should give.


### 2.6.1 Google Sheets: what is similar, what is different

Google Sheets takes up most of Excel's vocabulary: cells, ranges, relative and absolute references, pivot tables, most of the functions of section 2.1 (`SUM`, `SUMIFS`, `IF`, `VLOOKUP`, `XLOOKUP`, `FILTER`, `SORT`, `UNIQUE`...). An Excel workbook can be imported, and a Sheets document exported in `.xlsx` format, with possible differences in the functions specific to each and in the formatting. As in Excel, function names and separators can change with the language and the locale of the document (the details are to be checked in the settings).

The differences that matter for an analyst:

- **Real-time collaboration** is built in: several people edit the same document, with comments, suggestions and version history. This is the great advantage, and the risk (uncontrolled changes: section 2.4).
- **Formulas over a whole column** are written with `ARRAYFORMULA`: `=ARRAYFORMULA(J2:J * K2:K * (1 - L2:L / 100))` applies the calculation to each row without copying the formula.
- **`QUERY`** queries a range with a language close to SQL (see below): it is the most powerful function in Sheets, and it has no direct equivalent in Excel.
- **`IMPORTRANGE`** reads a range from **another** Sheets **document**: `=IMPORTRANGE("address", "Lines!A1:M")`, once access has been granted. Practical, but fragile (the source document can be moved, deleted, or its access withdrawn).
- Other useful functions: `SPLIT` (cut up a text) and `GOOGLEFINANCE` (stock prices), specific to Sheets; `REGEXEXTRACT` (regular expressions) and `IMAGE`, which now also exist in Excel for Microsoft 365.
- **Computing power is limited**: a Sheets document accepts a maximum number of cells (20 million since 2026, 10 million before), and becomes slow well before that. For large volumes, the same conclusion as with Excel applies (2.5.4).
- Automation is done with **Google Apps Script**, a language based on JavaScript, comparable to VBA macros (not run here).

#### QUERY: SQL in a cell

The function `QUERY(data, query, headers)` takes a range and a query written in a small language inspired by SQL. The columns are designated by their **letter** (`Col1`, `Col2`... if the range is a formula). To list the Website's revenue by category, from largest to smallest:

```text
=QUERY(Lines!A1:M, "select I, sum(M) where E = 'Website' group by I order by sum(M) desc label sum(M) 'revenue'", 1)
```

(Not run; `I` is the `category` column, `M` the `amount` column, `E` the `channel` column.) This query is exactly a SQL grouping query: `SELECT`, `WHERE`, `GROUP BY`, `ORDER BY`. We can therefore **check the expected result** in SQL, with SQLite, on the same data.

```python
con = sqlite3.connect(":memory:")
L.to_sql("lines", con, index=False)
req = "SELECT category, ROUND(SUM(amount), 2) AS revenue FROM lines WHERE channel = 'Website' GROUP BY category ORDER BY revenue DESC"
res_sql = pd.read_sql(req, con)
print(res_sql.head(4).to_string(index=False))
```
<!--output-->
```text
category   revenue
  Garden 166201.16
    Home 140788.49
   Décor 118835.74
Cookware 109609.91
```

```text
largest gap between the SQL query and the "Website" column of the pivot table in section 2.2: 0.0
total of the six categories: 617,715.45
```

The SQL query, and therefore the `QUERY` function that mirrors it, puts **Garden first (\$166,201.16)**, ahead of Home (\$140,788.49), Décor (\$118,835.74) and Cookware (\$109,609.91). It matches exactly the "Website" column of the pivot table in section 2.2, and the total of the six categories (\$617,715.45) is the Website's revenue. Learning SQL (chapter 3) is therefore also the best way to learn `QUERY`.

### 2.6.2 Data Studio: dashboards connected to sources

**Data Studio** is an online dashboard tool (its first name; it then became "Looker Studio", and took back its original name in 2026). It does not store your data itself, apart from a cache or an extract: it **connects** to sources (Google Sheets, CSV files, databases, web analytics services...) and displays charts, tables and indicators that update when the source changes. Three notions are enough to get started:

- a **dimension** is a field that describes (category, channel, month); a **metric** is a field that is aggregated (amount, quantity). It is the distinction between "rows and columns" and "values" in a pivot table;
- a **calculated field** is defined by a formula on the fields of the source: `SUM(amount) / COUNT_DISTINCT(order_id)` gives the **average order value**, a ratio of sums (2.2.4), whose expected value we computed in 2.5.2: \$102.33;
- **filters** and **controls** (drop-down list, date selector) let readers explore the dashboard on their own.

The points to watch are those of any dashboard connected to live data. **Freshness**: the dashboard may display cached data (a manual or scheduled refresh may be needed). **Access**: does a person who sees the dashboard see the data of the source? The connection credentials and the permissions have to be set. **Responsibility**: if the source changes (a renamed column), the dashboard breaks, and the reader does not always know it. **Confidentiality**: connecting customers' personal data to an online service requires knowing where they are hosted and who has access to them (Volume II, supplementary chapter on confidentiality). Volume IV of the series (Visualization and Communication) will return to dashboard design.

### 2.6.3 Table of equivalences

This table gathers the operations of the chapter in the four tools you will meet. Use it as a **cheat sheet** when you move from one to another.

| Operation | Excel | Google Sheets | SQL | pandas |
|---|---|---|---|---|
| Conditional sum | `SUMIFS` | `SUMIFS` | `SELECT SUM(…) … WHERE …` | `df.loc[cond, "col"].sum()` |
| Count under a condition | `COUNTIFS` | `COUNTIFS` | `SELECT COUNT(*) … WHERE …` | `(cond).sum()` |
| Lookup | `XLOOKUP` | `XLOOKUP`, `VLOOKUP` | `JOIN` | `merge` |
| Distinct values | `UNIQUE` | `UNIQUE` | `SELECT DISTINCT` | `drop_duplicates`, `unique` |
| Filter | `FILTER` | `FILTER` | `WHERE` | Boolean mask |
| Sort | `SORT` | `SORT` | `ORDER BY` | `sort_values` |
| Group and aggregate | pivot table | pivot table, `QUERY` | `GROUP BY` | `groupby`, `pivot_table` |
| Query in a cell | — | `QUERY` | — | — |
| Split a text | `TEXTSPLIT`, wizard | `SPLIT` | `SUBSTR`, `INSTR` | `str.split` |
| Unpivot | Power Query | formulas (`FLATTEN`, `SPLIT`) | `UNION ALL` | `melt` |
| Calculation over a whole column | copied formula, dynamic arrays | `ARRAYFORMULA` | expression in `SELECT` | vectorization |

> ✅ **Key takeaways.**
> - **Google Sheets** resembles Excel for functions and pivot tables; it stands out for **collaboration**, `QUERY`, `IMPORTRANGE` and `ARRAYFORMULA`. Like Excel, it is not made for large volumes: its limit counts cells, not rows.
> - **`QUERY` is a cousin of SQL**: the expected result is checked with a SQL query (here, \$617,715.45 spread over 6 categories, Garden first).
> - **Data Studio** (formerly Looker Studio) connects dashboards to live sources: think **freshness, access rights, confidentiality**.
> - A **table of equivalences** between Excel, Sheets, SQL and pandas saves you from relearning each time.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercise 2.12.


## Chapter 2 summary

You can now:

- **write and read formulas**: relative, absolute and mixed references, named ranges, Excel tables that grow by themselves;
- **aggregate under conditions** (`SUMIFS`, `COUNTIFS`, `AVERAGEIFS`) and **decide** (`IF`, `IFS`, `AND`, `OR`, `IFERROR`, knowing that the last one hides every error);
- **look up** a value in another table (`VLOOKUP` and its pitfalls, `INDEX+MATCH`, `XLOOKUP`), checking that the key is **unique**;
- **clean text** and **handle dates** (serial numbers, `EOMONTH`, `DATEDIF`, working days), and spot a **day/month inversion**;
- **recognize Excel's errors** (`#N/A`, `#REF!`, `#DIV/0!`, `#VALUE!`...) and find your way in an Excel set to another language;
- **build a pivot table**, group dates, show proportions, understand that a calculated field gives a **ratio of sums**, and **cross-check** the table by another path;
- **import and clean a messy export** with Power Query (replayable steps), setting the delimiter, the **encoding** and the **regional settings**, counting the rows at each step and **checking a total**;
- **structure a workbook** (README, data, calculations, presentation), keep **tidy data**, separate the **assumptions** from the formulas, maintain a **control sheet** and recognize the classic spreadsheet errors;
- (optionally) describe a star-shaped **data model**, write **DAX measures**, place **macros** and **Office Scripts**, decide **when to leave Excel**; place **Google Sheets** (`QUERY`, `IMPORTRANGE`, `ARRAYFORMULA`) and **Data Studio** (formerly Looker Studio).

The chapter has put numbers on habits that often remain slogans. All these numbers were **cross-checked with a second tool** (pandas or SQL).

| What we measured | Result |
|---|---|
| The owner's workbook | 29,827 rows, 12,946 orders, 3,875 customers, **\$1,324,763.72** |
| 25 checked formulas (LibreOffice) against pandas | largest gap zero to the cent |
| Row-by-row recalculation against the `amount` column | a gap of **8 cents** (rounding at the line) |
| `SUM` over a range 800 rows too short | **\$33,638.83** gone, no message |
| 2025 gross margin | \$639,810.88 (**48.30%** of revenue) |
| Pivot table: 18 cells (category × channel), 72 cells (category × month) | zero gap against `SUMIFS` |
| 500 rows copied twice | total inflated by **\$20,866.33**, duplicates detected by the controls |
| Register export: 289 raw rows → sales rows | **280** (3 at the top, 1 header, 4 repeated headers, 1 total removed) |
| Repair of the missing amounts against the export's total | a gap of **\$2.62**: an ignored discount |
| Join on the item name (not unique) | 280 rows → **560**, total doubled |
| 2026 margin depending on the volume assumption | \$699,147.47 (+5%) or \$665,854.73 (stable) |
| Website revenue, three tools (formula, SQL, pandas) | **\$617,715.45** everywhere |

The thread running through the chapter fits in one sentence: **a spreadsheet number is reliable only if it can be cross-checked**. Cross-checking takes several forms: a total compared with an independent source, the number of rows before and after each transformation, the same query in two tools, a control sheet. Whatever functions you master, the discipline stays the same.

> ⚠️ **What this chapter could not check.** Excel was not installed: the formulas were computed with LibreOffice, which may differ from Excel (in one case, the square root of a negative number gives `#VALUE!` instead of `#NUM!`, and a numeric key is compared with text more leniently). The format codes of `TEXT` depend on Excel's language. **Real pivot tables**, **Power Query**, **Power Pivot and DAX**, **VBA**, **Office Scripts**, **Google Sheets** and **Data Studio** were not run: the corresponding scripts are marked "not run", with the expected result recomputed with pandas or SQL. The menus and labels of the "screenshots" (drawn mock-ups) are **to be checked** in your version.

Chapter 3 teaches **SQL**, the language of databases. There you will find most of the questions of this chapter again ("how much, for which category, in which month?"), written this time in a language that handles millions of rows without difficulty, that **replays** exactly and that depends on no menu.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.8 (explore and check the workbook, aggregate under conditions, enrich by lookup, clean text and dates, cross-check a pivot table, replay a Power Query chain, audit a workbook, triangulate Excel, SQL and pandas) and exercises 2.1 to 2.12.


---

# Chapter 3: SQL

> "One well-asked question to a database is worth more than ten tables copied by hand."


The owner of the shop stops you in the hallway: "I'm preparing my review of the year. **Who are our ten best customers of 2025, and how much of our revenue do they bring in?**" The question fits in one sentence. The answer, however, is hidden in two tables of tens of thousands of rows: the list of orders, and the details of each one. You could open a workbook, copy, sort and add things up by hand; it would take you the whole morning, and tomorrow nobody would know how you got your number.

This chapter teaches you to put the question **to the database itself**, in the language made for it: **SQL** (*Structured Query Language*, pronounced "ess-cue-ell" or "sequel"). By the end of the chapter, you will answer the owner's question with a query of a few lines, **you will check the answer with another tool**, and you will be able to run it again next year by changing one date.

## Why an analyst needs SQL

Much of a company's data does not live in files but in **relational databases**: the cash register, the website, accounting and logistics write to them all day long. To read them, we do not copy the tables into a spreadsheet: we **query** the database. Three reasons make this skill central for an analyst.

- **Scale.** A spreadsheet starts to crawl at a few hundred thousand rows; a database answers questions about millions of rows in moments, because it can **filter, join and aggregate close to the data**, without moving them.
- **A single source.** When everyone queries the same database, everyone is talking about the same revenue. A copied workbook quickly becomes one more number.
- **Reproducibility.** A query is a text: you can reread it, have it reviewed, run it again next month, put it under version control. A click in a spreadsheet leaves no trace.

> 💡 **Intuition.** A SQL query does not say **how** to compute (which loops, in what order), but **what you want**: which columns, from which tables, under which conditions, grouped how. The database engine chooses the method. We call this a **declarative** language. It is what makes SQL both short and demanding: you must be able to **describe the result you expect precisely**, including what one row of the final table stands for: "an order", "a customer" or "a month".

## The path through this chapter

The core path follows the four ideas that make up 90% of an analyst's daily work.

- **3.1 SELECT, filtering, sorting, aggregation**: read a table, keep the rows that matter, sort them, group them and summarize them; understand the order in which the engine runs a query, and the missing value (`NULL`).
- **3.2 Joins**: put tables back together (customers, orders, products), keep or drop the rows without a match, and avoid the most expensive trap of the trade: **the silent multiplication of rows**.
- **3.3 Window functions**: compute a ranking, a running total, a moving average or a month-over-month change **without losing the detail** of the rows.
- **3.4 CTEs and structuring complex queries**: cut a long query into named steps, build it methodically, and **check** it with a second tool.

Two optional sections extend this path: **➕ 3.5 Advanced SQL** (subqueries, indexes, views, transactions, triggers, security) and **➕ 3.6 Differences between PostgreSQL, MySQL, SQL Server and Oracle** (the dialects you will meet at work).

## The data of the chapter

> 📦 **The `shop.db` database.** The whole chapter works on a small **SQLite** database (a single file, no server to install) that describes **three years of the shop's activity** (2023 to 2025): the customers, the products, the orders and their lines, the returns, and a daily activity table. **The data are simulated**, with fixed seeds: no real customer, no real product. Section 3.1.1 draws the schema.

The queries in this chapter are **really run**: the tables you will see under each block are the results produced by SQLite (version 3.46) when the book was built, not imagined ones. Two things to keep in mind as you read:

- the chapter works on a **throwaway copy** of the database, which lets us create indexes or views without damaging anything;
- SQL is a standardized language, but **every product has its own dialect**. What you will read here is everyday SQL, most of which works as is on most databases; what is specific to SQLite is pointed out, and section 3.6 lists the differences.

> 🧭 **In practice: read results with an analyst's eye.** After each query, always ask yourself three questions: *how many rows was I expecting? what does one row of the result mean? is this number plausible?* The chapter trains you to do so by systematically comparing the results with known orders of magnitude (36,395 orders, annual revenue of around one million dollars...) and, where possible, with a second tool.

The guided applications and the exercises of this chapter are in the workbook: you will find there a ready-to-use database and some thirty queries to write, with solutions.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 and exercises 3.1 to 3.14 (each one points to the section of the book that it puts into practice).


## 3.1 SELECT, filtering, sorting, aggregation

This first section lays the foundations: read a table, keep only the useful rows, put them in order, compute new columns, then **summarize** (count, add up, average) by group. Almost every analysis query, even the longest, is a variation on these moves. We apply them straight away to the shop's data, keeping the owner's question in mind: *who are our best customers, and do they weigh heavily in our revenue?*

### 3.1.1 A database, tables, keys

A relational database is a set of **tables**. A table looks like a spreadsheet, with two essential differences: **each column has a type** (integer, decimal, text, date...), and **each row describes one thing of the same kind**. This last idea is the most important one in the chapter: the **grain** of a table is what **one row** stands for.

| Table | One row = | Key of the table |
|---|---|---|
| `customers` | a customer | `customer_id` |
| `products` | an item in the catalog | `product_id` |
| `orders` | an order (a visit to the cash register, a cart on the website) | `order_id` |
| `order_lines` | a product in an order | `line_id` |
| `returns` | a returned order line | `return_id` |
| `daily_activity` | one day of the shop's activity | `date` |

A **primary key** identifies each row uniquely. A **foreign key** is a column that contains the primary key of another table: `orders.customer_id` points to a customer, `order_lines.order_id` points to the order that the line belongs to. These links are what makes the database "relational"; the next figure draws them.


![The six tables of the shop.db database and their links: a customer places several orders, an order has several lines, a line refers to one product and may lead to a return.](figures/ch03-schema.png)

Let us ask the database what it contains. The query below counts the rows of each table; it is also a chance to meet `UNION ALL`, which stacks results of the same shape.

```sql
SELECT 'customers' AS table_, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_lines', COUNT(*) FROM order_lines
UNION ALL SELECT 'returns', COUNT(*) FROM returns
UNION ALL SELECT 'daily_activity', COUNT(*) FROM daily_activity
```
<!--output-->
```text
        table_  row_count
     customers       6000
      products        120
        orders      36395
   order_lines      83905
       returns       5002
daily_activity       1096
```

So the shop has **6,000 customers**, **36,395 orders** and **83,905 order lines** over three years, a little more than two lines per order, and **1,096 days** of activity (three years, one of them a leap year). Two things stand out. First, the relationship between the tables: there are more lines than orders, **because one order contains several lines**; we will come back to this in 3.2.6, because it is the source of most revenue errors. Second, the type of the columns. Let us query the database's catalog for the `orders` table:

```sql
SELECT name AS column_, type AS type FROM pragma_table_info('orders')
```
<!--output-->
```text
      column_    type
     order_id INTEGER
   order_date    TEXT
   order_time    TEXT
  customer_id INTEGER
      channel    TEXT
delivery_mode    TEXT
   promo_code    TEXT
```

The dates are stored as **text**, in the ISO format `YYYY-MM-DD`. This is not a detail: the format has the pleasant property that **alphabetical order is chronological order**, which lets us compare and sort dates as text. In other databases (PostgreSQL, SQL Server...) dates have a real `DATE` type, but the queries of this chapter are written in almost the same way.

> ⚠️ **Pitfall: the shop's database does not declare its keys.** The six tables were created from files, without constraints: in this database, nothing prevents anyone from inserting an order for a customer who does not exist. In a well-designed database, the keys are **declared** so that the database itself refuses inconsistencies. Here is a minimal example, with two demonstration tables:

```sql
CREATE TABLE demo_customers (customer_id INTEGER PRIMARY KEY, city TEXT NOT NULL);
CREATE TABLE demo_orders (
  order_id    INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES demo_customers(customer_id),
  amount      REAL CHECK (amount >= 0));
PRAGMA foreign_keys = ON;
INSERT INTO demo_customers VALUES (1, 'City A'), (2, 'City B');
INSERT INTO demo_orders VALUES (10, 1, 25.0);
```

The `REFERENCES` clause declares the foreign key, `CHECK` enforces a rule on the value, `NOT NULL` forbids a missing one. (`PRAGMA foreign_keys = ON` is specific to SQLite, which checks foreign keys only if you ask it to.) Let us now try to insert two inconsistent rows:

```python
for query in ("INSERT INTO demo_orders VALUES (11, 99, 10.0)", "INSERT INTO demo_orders VALUES (12, 1, -5.0)"):
    try:
        con.execute(query)
    except sqlite3.IntegrityError as error:
        print("refused:", error)
```
<!--output-->
```text
refused: FOREIGN KEY constraint failed
refused: CHECK constraint failed: amount >= 0
```

The database refuses both, naming the rule that was broken. This is the point of a declared model: **data entry errors are stopped at the door**, not discovered six months later in a report. We remove our demonstration tables before going on.


### 3.1.2 SELECT and FROM: choosing columns

All reading starts with `SELECT` (which columns?) and `FROM` (in which table?). The simplest form displays the first rows of a table:

```sql
SELECT order_id, order_date, channel
FROM orders
LIMIT 5
```
<!--output-->
```text
 order_id order_date channel
        1 2023-01-01 Website
        2 2023-01-01    Shop
        3 2023-01-01    Shop
        4 2023-01-01    Shop
        5 2023-01-01    Shop
```

`LIMIT 5` caps the number of rows returned: it is the right reflex for **looking at** a table without displaying tens of thousands of rows. You can write `SELECT *` to get all the columns; this is handy when exploring, but should be avoided in a query you keep: if the table gains a column tomorrow, the result changes without your knowing, and the database carries data around for nothing.

A query can do more than **copy** columns: it can **compute** them. We then name the result with `AS` (an **alias**). A product's margin is the difference between its selling price and its purchase cost; the margin rate divides it by the price:

```sql
SELECT product_name, selling_price, purchase_cost,
       ROUND(selling_price - purchase_cost, 2) AS margin,
       ROUND(100 * (selling_price - purchase_cost) / selling_price, 1) AS margin_rate
FROM products
ORDER BY margin_rate DESC
LIMIT 5
```
<!--output-->
```text
     product_name  selling_price  purchase_cost  margin  margin_rate
   Folder compact            7.9           3.16    4.74         60.0
Deck chair nordic           11.9           4.76    7.14         60.0
    Apron compact           29.9          12.01   17.89         59.8
   Curtain modern           31.9          12.84   19.06         59.7
  Garland compact           54.9          22.17   32.73         59.6
```

We added `ORDER BY` (section 3.1.4) to display the five products with the highest margin rate: they are all around **60%**, which is consistent with the way the shop's purchase costs were set (between 40 and 65% of the price). This is a simplified calculation, on the price with tax; the real margin rate, before tax (section 1.5), is lower. **Every calculation in a `SELECT` is done row by row**: each product's margin is computed independently of the others. We will see in 3.1.6 how to compute at the level of **groups** of rows.

### 3.1.3 WHERE: keeping only the useful rows

`WHERE` filters rows **before** any group calculation. Its condition combines comparisons with `AND`, `OR` and `NOT`. Here are the operators an analyst uses every day:

| Need | How to write it | Example |
|---|---|---|
| equal, different | `=`, `<>` (or `!=`) | `channel = 'Website'` |
| comparison | `<`, `<=`, `>`, `>=` | `selling_price >= 50` |
| interval (bounds **included**) | `BETWEEN a AND b` | `order_date BETWEEN '2025-11-24' AND '2025-11-30'` |
| member of a list | `IN (…)` | `category IN ('Garden', 'Cookware')` |
| text pattern | `LIKE` (`%` = any sequence, `_` = one character) | `product_name LIKE 'Candle%'` |
| missing value | `IS NULL`, `IS NOT NULL` | `return_date IS NULL` |

Text is written between **single quotes** (`'Website'`); double quotes are for the names of columns or tables. To isolate the orders placed on the website with a promo code during Black Friday week of 2025:

```sql
SELECT order_id, order_date, order_time, channel, promo_code
FROM orders
WHERE channel = 'Website'
  AND promo_code <> ''
  AND order_date BETWEEN '2025-11-24' AND '2025-11-30'
ORDER BY order_date, order_time
LIMIT 6
```
<!--output-->
```text
 order_id order_date order_time channel promo_code
    34177 2025-11-24      12:02 Website       SALE
    34176 2025-11-24      12:28 Website       SALE
    34138 2025-11-24      12:42 Website       SALE
    34141 2025-11-24      12:57 Website       SALE
    34167 2025-11-24      13:32 Website       SALE
    34147 2025-11-24      13:52 Website       SALE
```

We see the first six of these orders, all with the `SALE` code. Notice `promo_code <> ''`: in this database, the absence of a promo code is recorded as an **empty text** `''`, not as a missing value (`NULL`); we will return to this difference in 3.1.8.

For text patterns and lists, here are the candles in the "Décor" and "Bath" categories:

```sql
SELECT product_id, product_name, category, selling_price
FROM products
WHERE product_name LIKE 'Candle%' AND category IN ('Décor', 'Bath')
ORDER BY selling_price
```
<!--output-->
```text
 product_id           product_name category  selling_price
         51          Candle nordic    Décor           16.9
        109 Candle scented compact     Bath           27.9
         41          Candle nordic    Décor           28.9
        119 Candle scented compact     Bath           56.9
```

The result has four rows, and one detail should catch your eye: **"Candle nordic" appears twice** (and so does "Candle scented compact"), with two identifiers and two different prices. In this database, **a product's name is not a key**; `product_id` is. Grouping by name in an analysis would wrongly merge two distinct items. An analyst is always wary of columns that "look like" a key. (Another caution: in SQLite, `LIKE` ignores the case of unaccented letters, so `'candle%'` would find the same rows; in PostgreSQL or DuckDB it would find nothing: see 3.6.)

> ⚠️ **Pitfall: `AND` comes before `OR`.** Just as multiplication comes before addition in arithmetic, `AND` is evaluated **before** `OR`. The condition `channel = 'Website' OR channel = 'Social' AND promo_code = 'SALE'` means "all the website orders, **plus** the social media ones with a `SALE` code". Always write **parentheses** to say what you mean: `(channel = 'Website' OR channel = 'Social') AND promo_code = 'SALE'`. On the shop's data, the first reading returns 15,810 orders, the second 1,593: the same text, written without parentheses, changes the result by a factor of ten.

The two numbers in the box come from the following two queries, which we run so that you can check them:

```sql
SELECT COUNT(*) AS without_parentheses FROM orders
WHERE channel = 'Website' OR channel = 'Social' AND promo_code = 'SALE';

SELECT COUNT(*) AS with_parentheses FROM orders
WHERE (channel = 'Website' OR channel = 'Social') AND promo_code = 'SALE'
```
<!--output-->
```text
 without_parentheses
               15810

 with_parentheses
             1593
```

### 3.1.4 ORDER BY, LIMIT, DISTINCT

`ORDER BY` sorts the result, in ascending (`ASC`, the default) or descending (`DESC`) order, on one or more columns; the second column breaks the ties of the first. `LIMIT n` keeps only the first `n` rows **of the sorted result**: it is the combination `ORDER BY … DESC LIMIT n` that answers "the top n..." questions. The five most expensive items in the catalog:

```sql
SELECT product_name, category, selling_price
FROM products
ORDER BY selling_price DESC
LIMIT 5
```
<!--output-->
```text
     product_name category  selling_price
Deck chair nordic   Garden          152.9
      Lamp modern     Home          126.9
    Lantern matte   Garden          117.9
  Étagère compact     Home          105.9
     Basket matte     Home          104.9
```

> ⚠️ **Pitfall: `LIMIT` without `ORDER BY`.** Without a sort, "the first five rows" means nothing: the order in which a database returns its rows **is not guaranteed**, and it can change from one day to the next (after an index is created, for example). Any `LIMIT` that matters must come with an `ORDER BY`, and with a tie-breaker if ties are possible.

`DISTINCT` removes duplicates from the result. Which sales channels appear in the orders?

```sql
SELECT DISTINCT channel FROM orders
```
<!--output-->
```text
channel
Website
   Shop
 Social
```

The result lists the **three channels** `Shop`, `Website` and `Social`. `DISTINCT` is an excellent way to **explore** a qualitative column; we will also meet it inside a count, `COUNT(DISTINCT …)`, to count **different** elements.

### 3.1.5 Computing columns: expressions, CASE and dates

A computed column can combine columns, constants, functions (`ROUND`, `LENGTH`, `UPPER`, `SUBSTR`...) and conditions. The `CASE` expression is SQL's "if... then... else": it puts each row into a category. Let us sort the products into three price ranges and count them:

```sql
SELECT CASE WHEN selling_price < 20 THEN 'low price'
            WHEN selling_price < 60 THEN 'mid-range'
            ELSE 'high-end' END AS price_range,
       COUNT(*) AS product_count
FROM products
GROUP BY price_range
ORDER BY MIN(selling_price)
```
<!--output-->
```text
price_range  product_count
  low price             43
  mid-range             56
   high-end             21
```

The catalog has 43 "low price" products, 56 "mid-range" and 21 "high-end": the conditions of the `CASE` are evaluated **in order**, the first one that is true wins, and the `ELSE` picks up everything left. (We used `GROUP BY` before introducing it: the principle is explained in 3.1.6.)

**Dates** deserve special attention, because a sales analysis is almost always an analysis **over time**. In SQLite, the function `strftime(format, date)` extracts part of a date: `'%Y'` the year, `'%m'` the month, `'%Y-%m'` the full month, `'%w'` the day of the week (0 for Sunday). Let us count the orders per month over the end of 2025:

```sql
SELECT strftime('%Y-%m', order_date) AS month, COUNT(*) AS order_count
FROM orders
WHERE order_date >= '2025-07-01'
GROUP BY month
ORDER BY month
```
<!--output-->
```text
  month  order_count
2025-07          963
2025-08          788
2025-09         1097
2025-10         1150
2025-11         1509
2025-12         1853
```

The volume goes from 963 orders in July to 788 in August (the summer dip), then climbs to **1,853 in December**, nearly twice July's level: the year-end seasonality is strong. The same mechanism gives the profile of the week:

```sql
SELECT strftime('%w', order_date) AS weekday, COUNT(*) AS order_count
FROM orders
GROUP BY weekday
ORDER BY weekday
```
<!--output-->
```text
weekday  order_count
      0         3496
      1         4976
      2         4706
      3         4893
      4         5122
      5         5979
      6         7223
```

With `0` for Sunday and `6` for Saturday, we read that **Saturday is the busiest day** (7,223 orders over three years) and Sunday the quietest (3,496). An answer like this translates directly into a decision: the owner will know when to strengthen the team.

> 🧭 **In practice: store dates as dates.** In databases that have a real `DATE` type, we write `order_date >= DATE '2025-07-01'` and have extraction functions at hand (`EXTRACT(YEAR FROM …)`, `DATE_TRUNC('month', …)`). The principle is the same; only the function names change (see 3.6).

### 3.1.6 Aggregating: COUNT, SUM, AVG, MIN, MAX and GROUP BY

Until now, each row of the result matched one row of the table. **Aggregation** changes the grain: it **summarizes** several rows into one. The basic aggregate functions are:

| Function | Role |
|---|---|
| `COUNT(*)` | number of rows |
| `COUNT(column)` | number of rows where the column **is not missing** |
| `COUNT(DISTINCT column)` | number of **different** values (missing ones not counted) |
| `SUM(column)`, `AVG(column)` | sum, mean |
| `MIN(column)`, `MAX(column)` | smallest, largest value |

Without `GROUP BY`, the aggregate covers **the whole table** and the query returns a single row. Here are the overall figures for the order lines:

```sql
SELECT COUNT(*) AS line_count,
       ROUND(SUM(amount), 2) AS revenue,
       ROUND(AVG(amount), 2) AS average_amount_per_line,
       COUNT(DISTINCT order_id) AS order_count,
       ROUND(SUM(amount) / COUNT(DISTINCT order_id), 2) AS average_order
FROM order_lines
```
<!--output-->
```text
 line_count    revenue  average_amount_per_line  order_count  average_order
      83905 3653157.28                    43.54        36395         100.38
```

Total revenue over the three years is **\$3,653,157.28**. Notice the difference between two averages that are often confused: the **average amount per line** (\$43.54) and the **average order value** (\$100.38), that is, the average amount **per order**. The average order value is computed by dividing the sum by the number of **distinct orders**; `AVG(amount)` averages **lines**. Both are correct, they answer different questions, and it is up to you to choose the one the owner is asking.

With `GROUP BY`, the table is first split into **groups** (one per value of the grouping column), then each aggregate is computed **group by group**. The result has one row per group. The catalog statistics by category:

```sql
SELECT category, COUNT(*) AS product_count,
       ROUND(AVG(selling_price), 2) AS average_price,
       MIN(selling_price) AS min_price, MAX(selling_price) AS max_price
FROM products
GROUP BY category
```
<!--output-->
```text
  category  product_count  average_price  min_price  max_price
      Bath             20          27.50        9.9       68.9
  Cookware             20          34.75        9.9       57.9
     Décor             20          38.05       11.9       96.9
    Garden             20          51.75        7.9      152.9
      Home             20          51.85       12.9      126.9
Stationery             20          11.35        2.9       21.9
```

Each category has 20 products; stationery has the lowest average price (\$11.35), home (\$51.85) and garden (\$51.75) the highest. We can group by **several** columns: one group per combination. Orders by year and by channel:

```sql
SELECT strftime('%Y', order_date) AS year, channel, COUNT(*) AS order_count
FROM orders
GROUP BY year, channel
ORDER BY year, channel
```
<!--output-->
```text
year channel  order_count
2023    Shop         5916
2023  Social         1230
2023 Website         4272
2024    Shop         5617
2024  Social         1301
2024 Website         5113
2025    Shop         5442
2025  Social         1426
2025 Website         6078
```

Two trends can be read at the same time: the **Website** grows every year (4,272, 5,113, then 6,078 orders) while the **Shop** declines (5,916, 5,617, then 5,442). This feeds a question the owner has long been asking: *is the website taking customers away from the shop?* The table proves nothing (are the website's customers the same people?), but it points the analysis in a direction, and that is what we expect from a first look.

> 💡 **The golden rule of `GROUP BY`.** In a `SELECT` that groups, each column is either **in the `GROUP BY`** or **inside an aggregate function**. There is no reasonable third option: if you displayed another column, the database would not know which row of the group to pick. (SQLite tolerates the lapse and picks an arbitrary row; most other databases refuse the query. Never rely on it.)

### 3.1.7 HAVING and the logical order of execution

`WHERE` filters **rows** before grouping. To filter on the **result of an aggregate** ("the customers who placed at least fifteen orders"), we need a condition **after** the grouping: that is the role of `HAVING`.

```sql
SELECT customer_id, COUNT(*) AS order_count
FROM orders
WHERE order_date >= '2025-01-01'
GROUP BY customer_id
HAVING COUNT(*) >= 15
ORDER BY order_count DESC, customer_id
LIMIT 5
```
<!--output-->
```text
 customer_id  order_count
        1360           25
        2987           23
        2997           21
        4782           20
          90           19
```

Customer number 1360 placed 25 orders in 2025, number 2987 placed 23. (Customer 3737 also has 19 orders, like customer 90: the second sort criterion, `customer_id`, decides which one is displayed.) The two conditions are not interchangeable: `WHERE order_date >= …` acts on each order **before** they are counted; `HAVING COUNT(*) >= 15` acts on the count **once the groups are formed**. To get this right, you need to know the order in which the engine **runs** a query, which is **not** the order in which we write it:


![The order in which a SQL query is written (top) is not the order in which it is run (bottom): the engine starts with FROM and the joins, filters, groups, filters the groups, and only then computes the columns of the SELECT, sorts and limits.](figures/ch03-execution-order.png)

This order explains many error messages and surprising behaviors:

- You cannot use the result of an aggregate in the `WHERE`, since the groups do not exist yet at step 2: that is the job of `HAVING`.
- The aliases defined in the `SELECT` (step 5) do not exist yet when the `WHERE` runs (step 2). Many databases therefore refuse `WHERE margin > 10` if `margin` is an alias; **SQLite accepts it out of tolerance**, PostgreSQL refuses it. To stay portable, we repeat the expression or go through an intermediate step (3.4).
- `ORDER BY`, on the other hand, runs after the `SELECT`: we can sort on an alias.

A last example combines an aggregate, a subquery and a percentage. The share of each channel in all the orders:

```sql
SELECT channel, COUNT(*) AS order_count,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders), 1) AS share_pct
FROM orders
GROUP BY channel
ORDER BY order_count DESC
```
<!--output-->
```text
channel  order_count  share_pct
   Shop        16975       46.6
Website        15463       42.5
 Social         3957       10.9
```

The physical shop takes 46.6% of the orders, the website 42.5%, social media 10.9%. The subquery `(SELECT COUNT(*) FROM orders)` returns a single number, used as the denominator; we will see these subqueries again in 3.5.

### 3.1.8 NULL: the missing value

In SQL, a cell can contain a **missing** value: `NULL`. It is neither zero nor an empty text: it means "we don't know" (a return date for an item that was never returned, an age not filled in). This idea has consequences, because **any operation with an unknown value gives an unknown result**. A few pure experiments:

```sql
SELECT NULL = NULL AS equal, NULL IS NULL AS is_null,
       1 + NULL AS sum_, COALESCE(NULL, 0) AS with_default
```
<!--output-->
```text
equal  is_null sum_  with_default
 None        1 None             0
```

(pandas, which displays the tables of this chapter, writes a `NULL` as `None` or `NaN`, depending on the column, and a true condition as `1`.) The result speaks for itself: `NULL = NULL` is **not true** (we cannot claim that two unknowns are equal: the result is itself unknown), so we must write `IS NULL`; `1 + NULL` gives `NULL`; and `COALESCE(x, y)` returns the first value that is not missing, which lets us **replace** an absence with a default value. SQL is said to have **three-valued logic**: true, false, unknown. A `WHERE` condition keeps only the rows that are **true**: rows whose condition is "unknown" are eliminated just like the false ones.

Aggregate functions **ignore** missing values, which causes silent errors if we are not careful. Take a small table with three rows, `1`, `NULL` and `3`:

```sql
WITH t(x) AS (VALUES (1), (NULL), (3))
SELECT COUNT(*) AS row_count, COUNT(x) AS value_count, SUM(x) AS sum_, AVG(x) AS mean
FROM t
```
<!--output-->
```text
 row_count  value_count  sum_  mean
         3            2     4   2.0
```

`COUNT(*)` counts the **3 rows**, `COUNT(x)` only the **2 values present**, and the mean is 2 (= 4/2), not 1.33 (= 4/3): an absence is not counted as a zero. (`WITH t(x) AS (VALUES …)` is a way to set up a mini-table without creating it; we cover it in 3.4.) Likewise, `WHERE x <> 1` **eliminates** the `NULL` row: it is neither equal to 1 nor different from 1, it is unknown.

That leaves the shop's case, where the absence of a promo code is an **empty text**. Let us compare three ways of counting:

```sql
SELECT COUNT(*) AS all_orders,
       COUNT(promo_code) AS not_null,
       COUNT(NULLIF(promo_code, '')) AS with_code
FROM orders
```
<!--output-->
```text
 all_orders  not_null  with_code
      36395     36395       5743
```

`COUNT(promo_code)` returns 36,395, that is, **all** the orders: no value is `NULL`, since the absence is coded as `''`. The function `NULLIF(x, '')` turns the empty text into `NULL`, and the count drops to **5,743 orders with a real promo code**. Remember this: **values that "look empty" (`NULL`, `''`, `0`, `'N/A'`) are not the same kind of absence**, and every database has its conventions. It is the analyst's job to discover them before computing.

### 3.1.9 Four classic traps

We have already come across several traps; here are four more that every analyst meets one day.

**1. Integer division.** In several databases (SQLite, PostgreSQL, SQL Server), dividing an integer by an integer returns an **integer**: `7 / 2` gives 3. To compute a share, we force a decimal division by multiplying by `100.0` or dividing by `2.0`. Here is the share of lines sold with a discount, computed naively and then correctly:

```sql
SELECT SUM(CASE WHEN discount_pct > 0 THEN 1 ELSE 0 END) / COUNT(*) AS naive_share,
       ROUND(100.0 * SUM(CASE WHEN discount_pct > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS share_pct
FROM order_lines
```
<!--output-->
```text
 naive_share  share_pct
           0       15.8
```

The naive version gives **0**; the right one, 15.8%. This trap is vicious because **no error is displayed**: we would read "0% discounts" without raising an eyebrow.

**2. The average of averages.** The average of two averages is the overall average only if the groups have **the same size**. Take two fictional channels: A, with 2 orders and an average order value of \$100, and B, with 8 orders and an average order value of \$50:

```sql
WITH channels(channel, order_count, average_order) AS (VALUES ('A', 2, 100.0), ('B', 8, 50.0))
SELECT ROUND(AVG(average_order), 1) AS average_of_averages,
       ROUND(SUM(order_count * average_order) / SUM(order_count), 1) AS weighted_average
FROM channels
```
<!--output-->
```text
 average_of_averages  weighted_average
                75.0              60.0
```

The naive average gives \$75, the right one (weighted by the number of orders) **\$60**. On the shop's three real channels the gap is tiny (we will see it in 3.4), because their order values are very similar; but the rule does not change: **always aggregate from the detail**, never from summaries.

**3. `BETWEEN` and times.** `BETWEEN '2025-11-01' AND '2025-11-30'` includes November 30 **if the column contains only dates**. If it also contains the time, `'2025-11-30 14:20'` is greater than `'2025-11-30'` and the last day disappears. Let us rebuild a timestamp by gluing the date and the time together:

```sql
SELECT COUNT(*) AS with_between_on_timestamp
FROM orders
WHERE order_date || ' ' || order_time BETWEEN '2025-11-01' AND '2025-11-30'
```
<!--output-->
```text
 with_between_on_timestamp
                      1461
```

We get **1,461** orders instead of the 1,509 of November seen above: **48 orders have disappeared**, all those of the 30th. The remedy is to set the **upper bound with a strict inequality**: `>= '2025-11-01' AND < '2025-12-01'`, which works whether there is a time or not.

**4. `NULL` in a comparison.** We saw it in 3.1.8: `WHERE channel <> 'Website'` does **not** include the rows where `channel` is `NULL`. When a column can be missing, **always ask yourself what happens to the missing row**.

> ✅ **Key takeaways.**
> - A table has a **grain**: always know what one row stands for.
> - `WHERE` filters **rows**, `HAVING` filters **groups**; the order of execution is `FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT`.
> - In a `SELECT` that groups, each column is in the `GROUP BY` or inside an aggregate.
> - `NULL` is not zero: `= NULL` does not work, aggregates ignore missing values, `COALESCE` and `NULLIF` are your tools.
> - Beware of integer divisions, averages of averages, date bounds, and `LIMIT` without `ORDER BY`.

> 📒 **Practice.** Workbook, chapter 3: application 3.1 (getting to know the database), application 3.2 (sales by channel and by year), exercises 3.1 to 3.4.


## 3.2 Joins

A company's data are **spread** over several tables: customers on one side, orders on the other, products elsewhere. This organization avoids repeating a customer's address a hundred times, once in each of their orders; in return, almost every useful question ("how much does each category bring in?", "which customers have never ordered?") forces us to **put the pieces back together**. That is the role of **joins**. They are also the main source of wrong numbers in the trade: this section teaches you to write them, and above all to **check** them.

### 3.2.1 Why join

Let us go back to order 34177, placed on the website during Black Friday week. In the `order_lines` table, it appears as numbers: `product_id`, `quantity`, `amount`. To know **which product** it is, we have to fetch the name from `products`. We write the match in an `ON` clause:

```sql
SELECT o.order_id, o.channel, p.product_name, l.quantity,
       l.unit_price, l.discount_pct, l.amount
FROM orders o
JOIN order_lines l ON l.order_id = o.order_id
JOIN products p ON p.product_id = l.product_id
WHERE o.order_id = 34177
```
<!--output-->
```text
 order_id channel  product_name  quantity  unit_price  discount_pct  amount
    34177 Website Lantern matte         2      121.44            20  194.30
    34177 Website Lantern matte         1      121.44            20   97.15
```

The order contains two lines of the same item, a lantern sold at \$121.44 apiece with a 20% discount: \$194.30 for two, \$97.15 for one. Three tables, two joins, a single `SELECT`. A few reading conventions:

- `orders o` gives the table a **short alias** (`o`) so that we do not have to write its full name; `o.order_id` reads "the `order_id` column of `o`".
- **Prefixing each column with its alias** avoids ambiguity (two tables have an `order_id` column) and makes the query readable: we see where each piece of information comes from.
- `JOIN … ON a = b` says how to match: the rows whose two values are equal. When both columns have the same name, `USING (order_id)` is a shortcut.

### 3.2.2 INNER JOIN: keeping only the matches

`JOIN` alone is short for **`INNER JOIN`**: we keep only the rows that have a match **on both sides**. To see what this implies, let us use tiny made-up tables, three customers (Ana, Bao, Chloe) and four orders:

```sql
WITH mini_customers(id, name) AS (VALUES (1, 'Ana'), (2, 'Bao'), (3, 'Chloe')),
     mini_orders(order_id, customer_id, amount) AS
       (VALUES (10, 1, 30.0), (11, 1, 20.0), (12, 3, 50.0), (13, 4, 10.0))
SELECT c.name, m.order_id, m.amount
FROM mini_customers c
JOIN mini_orders m ON m.customer_id = c.id
```
<!--output-->
```text
 name  order_id  amount
  Ana        10    30.0
  Ana        11    20.0
Chloe        12    50.0
```

The result has three rows: Ana with two orders, Chloe with one. **Bao has disappeared** (no order was placed under that name) and **so has order 13** (its customer, number 4, does not exist in the customer table). That is the effect of an inner join: any row without a partner is dropped, silently. The figure below sums up the four main joins on two tables of three rows.


![Two tables of three rows joined on their key: the inner join keeps the matches, the left join keeps all the rows of the first table, the right join all those of the second, the full join both; rows without a match are filled in with missing values.](figures/ch03-joins.png)

Let us move on to the real data. How much revenue did each product category bring in during 2025? We have to put **three tables** together: the lines (which carry the amount), the orders (which carry the date) and the products (which carry the category).

```sql
SELECT p.category, COUNT(*) AS line_count, ROUND(SUM(l.amount), 0) AS revenue
FROM order_lines l
JOIN orders o ON o.order_id = l.order_id
JOIN products p ON p.product_id = l.product_id
WHERE o.order_date >= '2025-01-01'
GROUP BY p.category
ORDER BY revenue DESC
```
<!--output-->
```text
  category  line_count  revenue
    Garden        5393 353955.0
      Home        5300 304614.0
     Décor        5897 258742.0
  Cookware        5141 233313.0
      Bath        3675 117511.0
Stationery        4421  56629.0
```

**Garden** comes first (\$353,955), ahead of home (\$304,614) and décor (\$258,742); stationery comes last (\$56,629). To check the result, add up the six revenues: you get **\$1,324,764**, the total revenue of 2025 that we will obtain independently in 3.4. When a join neither loses nor duplicates rows, **the subtotals add up to the total**. Making this check is an analyst's reflex.

### 3.2.3 LEFT JOIN: keeping everyone

The left join (`LEFT JOIN`) keeps **all the rows of the left table**, whether or not they have a match on the right; the columns of the right table are then filled with `NULL`. It is the tool for questions such as "which ones do not have...?". How many registered customers have **never** ordered, and where do they come from?

```sql
SELECT c.acquisition_channel, COUNT(*) AS customers_without_order
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
GROUP BY c.acquisition_channel
```
<!--output-->
```text
acquisition_channel  customers_without_order
               Shop                      580
             Social                      157
            Website                      457
```

The pattern is always the same: we join on the left, then keep the rows where a column **of the right table** (ideally its key) is `NULL`. This is called an **anti-join**. The result shows 580 customers from the shop, 457 from the website and 157 from social media, or **1,194 customers** (one in five) who have not bought anything yet: a natural audience for a first-order campaign. There is another way to write it, often more readable, with `NOT EXISTS`:

```sql
SELECT COUNT(*) AS customers_without_order
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)
```
<!--output-->
```text
 customers_without_order
                    1194
```

It does return the same 1,194 customers. The two versions are equivalent; choose the one that reads best (we cover `EXISTS` in 3.5).

> ⚠️ **Pitfall: the filter on the right table, in the `WHERE`.** How many customers did **not** order in 2025? The natural way to write it seems to be: `LEFT JOIN orders o ON … WHERE o.order_date >= '2025-01-01' AND o.order_id IS NULL`. Let us run it:

```sql
SELECT COUNT(*) AS customers_without_order_2025_wrong
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_date >= '2025-01-01' AND o.order_id IS NULL
```
<!--output-->
```text
 customers_without_order_2025_wrong
                                  0
```

It counts **0 customers**, which is absurd: the condition `o.order_date >= …` is unknown, and therefore not true, when `o` is missing (`NULL`), so the `WHERE` **eliminates** precisely the rows that the `LEFT JOIN` was meant to keep, and the left join behaves like an inner join. The right way puts the filter **in the `ON`**:

```sql
SELECT COUNT(*) AS customers_without_order_2025
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id AND o.order_date >= '2025-01-01'
WHERE o.order_id IS NULL
```
<!--output-->
```text
 customers_without_order_2025
                         2125
```

We get **2,125 customers** with no order in 2025 (6,000 customers in total, of whom 3,875 were active in 2025, as we will see in 3.2.7: 6,000 − 3,875 = 2,125). The rule: **a condition that describes *which right-hand rows can match* goes in the `ON`; a condition that describes *which final rows we keep* goes in the `WHERE`.**

Anti-joins are also used to **check the integrity** of a database whose keys are not declared, like ours. How many order lines refer to a product that does not exist, how many orders have no line, how many orders have an unknown customer?

```sql
SELECT 'lines without product' AS check_, COUNT(*) AS n
FROM order_lines l LEFT JOIN products p ON p.product_id = l.product_id WHERE p.product_id IS NULL
UNION ALL
SELECT 'orders without line', COUNT(*)
FROM orders o LEFT JOIN order_lines l ON l.order_id = o.order_id WHERE l.line_id IS NULL
UNION ALL
SELECT 'orders from unknown customer', COUNT(*)
FROM orders o LEFT JOIN customers c ON c.customer_id = o.customer_id WHERE c.customer_id IS NULL
```
<!--output-->
```text
                      check_  n
       lines without product  0
         orders without line  0
orders from unknown customer  0
```

All three checks return **0**: the database is consistent. On a real system, this kind of query is run every time data are loaded; a nonzero result is a message for the team that supplies the data.

### 3.2.4 RIGHT JOIN and FULL JOIN

The right join (`RIGHT JOIN`) is the mirror image of the left join: it keeps all the rows of the right table. In practice, **we avoid it**: swapping the tables and using `LEFT JOIN` says the same thing and reads better. The full join (`FULL JOIN`) keeps **both** sides: it is used to **compare two sources** and to spot at once what is missing on either side.

```sql
WITH a(k, v) AS (VALUES ('A', 'a1'), ('B', 'b1'), ('C', 'c1')),
     b(k, w) AS (VALUES ('B', 'b2'), ('C', 'c2'), ('D', 'd2'))
SELECT a.k AS k_a, b.k AS k_b, v, w
FROM a FULL JOIN b ON a.k = b.k
```
<!--output-->
```text
k_a k_b   v   w
  A NaN  a1 NaN
  B   B  b1  b2
  C   C  c1  c2
NaN   D NaN  d2
```

Keys `B` and `C` are shared; `A` exists only in the first table (the columns of `b` are missing), `D` only in the second. Recent versions of SQLite (from 3.39 on), PostgreSQL, SQL Server and Oracle can do a `FULL JOIN`. **MySQL does not have it**: we then emulate it by stacking two left joins, the second limited to the rows that have no partner:

```sql
SELECT a.k AS k_a, b.k AS k_b, v, w FROM a LEFT JOIN b ON a.k = b.k
UNION ALL
SELECT a.k, b.k, v, w FROM b LEFT JOIN a ON a.k = b.k WHERE a.k IS NULL
```

We do not run it here (the tables `a` and `b` exist only for the duration of the previous query, and SQLite can do the `FULL JOIN`); it is a pattern to remember for engines that lack it.

### 3.2.5 CROSS JOIN and self-join

The **`CROSS JOIN`** pairs **each row** of the first table with **each row** of the second, without looking at any key: three rows by three rows give nine rows. It is a valuable tool for building a **complete grid** of combinations, including those that do not exist in the data. Which channel × delivery mode combinations does the shop see?

```sql
WITH channels(channel) AS (VALUES ('Shop'), ('Website'), ('Social')),
     modes(delivery_mode) AS (VALUES ('Home delivery'), ('Pickup point'), ('Store pickup'))
SELECT k.channel, m.delivery_mode, COUNT(o.order_id) AS order_count
FROM channels k CROSS JOIN modes m
LEFT JOIN orders o ON o.channel = k.channel AND o.delivery_mode = m.delivery_mode
GROUP BY k.channel, m.delivery_mode
ORDER BY k.channel, m.delivery_mode
```
<!--output-->
```text
channel delivery_mode  order_count
   Shop Home delivery            0
   Shop  Pickup point            0
   Shop  Store pickup        16975
 Social Home delivery         2164
 Social  Pickup point         1519
 Social  Store pickup          274
Website Home delivery         8573
Website  Pickup point         5791
Website  Store pickup         1099
```

Without the grid, a simple `GROUP BY channel, delivery_mode` would have returned only seven rows and **would never have shown** that no shop order used home delivery or a pickup point (two rows at 0). With it, the missing combinations appear explicitly. Notice the `COUNT(o.order_id)`, not `COUNT(*)`: it counts the orders **really present** (zero for the filled-in rows), whereas `COUNT(*)` would count the row of the grid itself and give 1.

A **self-join** joins a table **with itself**, under two different aliases. It is used to compare rows with one another. Did a customer place two orders on the same day (a duplicate entry, or something forgotten and added later)?

```sql
SELECT a.customer_id, a.order_date, a.order_id AS order_1, b.order_id AS order_2
FROM orders a
JOIN orders b ON a.customer_id = b.customer_id
             AND a.order_date = b.order_date
             AND a.order_id < b.order_id
WHERE a.order_date >= '2025-12-01'
ORDER BY a.order_date, a.order_id
LIMIT 5
```
<!--output-->
```text
 customer_id order_date  order_1  order_2
        3330 2025-12-03    34699    34701
         487 2025-12-08    34988    35000
        3737 2025-12-09    35071    35085
        3937 2025-12-11    35192    35209
        2723 2025-12-16    35464    35483
```

The condition `a.order_id < b.order_id` is the standard trick: it keeps each **pair** only once (without it, the pair (1, 2) would also appear as (2, 1), and each order would be compared with itself). The same query, without the December filter or the limit, gives the total over the three years:

```text
 pairs_over_three_years
                    321
```

There are **321 pairs** of this kind: to be studied before concluding that they are errors, because a customer may well place two orders in a day.

### 3.2.6 The trap of row multiplication

This is **the** source of wrong numbers in the trade. Recall the rule: a "one-to-many" join **copies** each row of the "one" side as many times as it has matches on the "many" side (this is also called *fan-out*). The columns of the "one" side end up **multiplied**, and any sum over those columns is wrong.

A concrete example with the advertising budget. The `daily_activity` table contains the advertising spend of each **day**; the `orders` table contains several orders per day. If we join the two on the date, a day's spend is copied **once per order** of that day:


![One day of \$150 advertising spend joined with that day's three orders: the spend appears three times in the result, and the sum goes from \$150 to \$450.](figures/ch03-multiplication.png)

Let us see the effect on the real data. The advertising spend of 2025, summed directly, then after the join:

```sql
SELECT ROUND(SUM(ad_spend), 0) AS ad_spend_2025
FROM daily_activity WHERE date >= '2025-01-01';

SELECT ROUND(SUM(d.ad_spend), 0) AS ad_spend_after_join
FROM daily_activity d
JOIN orders o ON o.order_date = d.date
WHERE d.date >= '2025-01-01'
```
<!--output-->
```text
 ad_spend_2025
       75995.0

 ad_spend_after_join
           2991731.0
```

The real budget is **\$75,995**. The join displays **\$2,991,731**, nearly **forty times too much**: each day was counted as many times as it had orders (about 35 on average in 2025, and more on the days with high spend). This kind of error happens **without any error message**, and nothing in the result points to the culprit: a marketing director who read three million dollars of advertising, more than twice the revenue, would first doubt the data, not the query.

The same phenomenon, more discreet, with a simple count. How many orders are there after a join with their lines?

```sql
SELECT COUNT(*) AS joined_rows, COUNT(DISTINCT o.order_id) AS order_count
FROM orders o
JOIN order_lines l ON l.order_id = o.order_id
```
<!--output-->
```text
 joined_rows  order_count
       83905        36395
```

`COUNT(*)` returns **83,905** (the number of order lines), whereas the database has **36,395 orders**; only `COUNT(DISTINCT order_id)` gives the right answer. So the rule is to **always know the grain of a join's result**: after joining orders and lines, one row is an **order line**, not an order.

Three remedies, in order of preference:

1. **Aggregate before joining.** Bring the "many" side to the grain of the "one" side (for example, a number of orders **per day**), then join. The join becomes "one-to-one" and nothing is copied any more:

```sql
SELECT ROUND(SUM(d.ad_spend), 0) AS ad_spend_2025
FROM daily_activity d
LEFT JOIN (SELECT order_date, COUNT(*) AS n FROM orders GROUP BY order_date) o
       ON o.order_date = d.date
WHERE d.date >= '2025-01-01'
```
<!--output-->
```text
 ad_spend_2025
       75995.0
```

We are back to **\$75,995**: a join with a single partner per day multiplies nothing.

2. **Count distinct elements** (`COUNT(DISTINCT …)`) when the join cannot be avoided.
3. **Check**, before and after each join, **the number of rows** and **a known sum**. If `SUM(amount)` changes, or if the number of rows exceeds that of the "one" table, a multiplication has taken place.

> 🧭 **In practice: the three-count test.** Before delivering a number that comes from a join, compare: (1) the number of rows of the starting table, (2) the number of rows after the join, (3) a reference total computed without a join. You will catch 90% of join errors this way in less than a minute.

### 3.2.7 Stacking and comparing sets

A join makes a table **wider**; set operations **stack** or **compare** results of the same shape (same number of columns, compatible types).

| Operator | Result |
|---|---|
| `UNION ALL` | all the rows of both results, duplicates included |
| `UNION` | all the rows, **without duplicates** (more costly: the database has to look for the duplicates) |
| `INTERSECT` | the rows present **in both** |
| `EXCEPT` | the rows of the first result **absent from the second** |

`INTERSECT` and `EXCEPT` give elegant answers to questions about **customer retention**. Among the active customers, how many are loyal (already customers before 2025), how many are new, and how many have we lost?

```sql
SELECT 'loyal (before and in 2025)' AS group_, COUNT(*) AS customer_count FROM (
  SELECT customer_id FROM orders WHERE order_date >= '2025-01-01'
  INTERSECT SELECT customer_id FROM orders WHERE order_date < '2025-01-01')
UNION ALL SELECT 'new in 2025', COUNT(*) FROM (
  SELECT customer_id FROM orders WHERE order_date >= '2025-01-01'
  EXCEPT SELECT customer_id FROM orders WHERE order_date < '2025-01-01')
UNION ALL SELECT 'lost (before, not in 2025)', COUNT(*) FROM (
  SELECT customer_id FROM orders WHERE order_date < '2025-01-01'
  EXCEPT SELECT customer_id FROM orders WHERE order_date >= '2025-01-01')
```
<!--output-->
```text
                    group_  customer_count
loyal (before and in 2025)            3133
               new in 2025             742
lost (before, not in 2025)             931
```

There are **3,133 loyal customers**, **742 new ones** and **931 lost ones**. The first two make **3,875** customers active in 2025, the number used in section 3.2.3: the groups add up, the query is consistent. Note, finally, that `INTERSECT` and `EXCEPT` **remove duplicates** by themselves, so there is no need to write `DISTINCT`: a customer is counted once, whether they placed one order or twenty.

> ⚠️ **Pitfall: `UNION` or `UNION ALL`?** `UNION` removes duplicates, which can **erase legitimate rows** (two identical sales on the same day). If you are stacking two periods that do not overlap, use `UNION ALL`: it is faster and loses nothing.

### 3.2.8 Joining on several columns

Sometimes a table's key is **composite**: a row of targets is identified by a pair (year, channel). We then join on **all** the columns of the key, linked by `AND`. Let us compare management's revenue targets (made-up values) with reality:

```sql
WITH targets(year, channel, target) AS (VALUES
       ('2024', 'Shop', 600000), ('2024', 'Website', 500000),
       ('2025', 'Shop', 580000), ('2025', 'Website', 650000)),
     actual AS (SELECT strftime('%Y', o.order_date) AS year, o.channel, SUM(l.amount) AS revenue
                FROM orders o JOIN order_lines l USING (order_id) GROUP BY 1, 2)
SELECT t.year, t.channel, t.target, ROUND(a.revenue, 0) AS actual,
       ROUND(100.0 * a.revenue / t.target, 1) AS achieved_pct
FROM targets t JOIN actual a ON a.year = t.year AND a.channel = t.channel
ORDER BY 1, 2
```
<!--output-->
```text
year channel  target   actual  achieved_pct
2024    Shop  600000 558143.0          93.0
2024 Website  500000 502531.0         100.5
2025    Shop  580000 560974.0          96.7
2025 Website  650000 617715.0          95.0
```

(`GROUP BY 1, 2` and `ORDER BY 1, 2` refer to the first and second columns of the `SELECT`, by their position.) The website just beats its 2024 target (100.5%) but misses the 2025 one by five points (95.0%); the shop stays below its targets (93.0% in 2024, 96.7% in 2025). Forgetting **one** of the two columns of the key (joining only on `channel`) would have matched each target with the figures of **every** year, and multiplied the rows (back to the previous trap). So a join on a composite key is also checked by the **number of rows**: here, four rows in, four rows out.

> ✅ **Key takeaways.**
> - A join puts tables back together on a **key**; `INNER` keeps the matches, `LEFT` keeps the whole left side, `FULL` keeps both, `CROSS` makes all the combinations.
> - An anti-join (`LEFT JOIN … WHERE right.key IS NULL`, or `NOT EXISTS`) answers "who does not have..." questions. The filter that defines the possible matches goes in the `ON`.
> - **The grain of the result is that of the "many" table**: after a one-to-many join, any sum over a column of the "one" side is multiplied. Aggregate before joining, or count distinct elements.
> - Always check the **number of rows** and **a known total** before and after a join.
> - `UNION ALL` stacks, `INTERSECT` and `EXCEPT` compare sets.

> 📒 **Practice.** Workbook, chapter 3: application 3.3 (the best customers), application 3.4 (average order value and double counting), exercises 3.5 to 3.8.


## 3.3 Window functions

`GROUP BY` flattens the rows: one row per group, and the detail is lost. Yet many analysis questions ask for **both at once**: keep each row **and** place it relative to its group (its share of the customer's total, its rank in its category, the gap with the previous month, the running total since January). **Window functions** answer exactly this need. They are the most powerful tool you will learn in this chapter: once mastered, they replace dozens of lines of spreadsheet formulas or code.

### 3.3.1 Aggregating without losing the detail

Here is a simple example. For a given customer (number 2), we want to display each of their purchase lines of 2025 **and** the share it represents in their purchases of the year:

```sql
SELECT o.order_id, o.customer_id, ROUND(l.amount, 2) AS amount,
       ROUND(SUM(l.amount) OVER (PARTITION BY o.customer_id), 2) AS customer_total,
       ROUND(100 * l.amount / SUM(l.amount) OVER (PARTITION BY o.customer_id), 1) AS share_pct
FROM orders o
JOIN order_lines l USING (order_id)
WHERE o.customer_id = 2 AND o.order_date >= '2025-01-01'
ORDER BY o.order_id
LIMIT 5
```
<!--output-->
```text
 order_id  customer_id  amount  customer_total  share_pct
    29212            2   24.62          211.18       11.7
    30003            2   24.52          211.18       11.6
    30003            2   28.74          211.18       13.6
    30003            2   22.56          211.18       10.7
    35090            2   21.43          211.18       10.1
```

Each purchase line is kept, and two new columns appear: the **customer's total** (\$211.18, repeated on every row) and the line's **share** of this total (from 10.1% to 13.6% here). The expression `SUM(l.amount) OVER (PARTITION BY o.customer_id)` reads: "*the sum of `amount`, computed over the window formed by all the rows of the same customer*". The sum is **not** a `GROUP BY`: no row was collapsed. With a `GROUP BY customer_id`, the result would have had a single row per customer, and the share of each line would have been impossible to compute.

> 💡 **Intuition.** A window function does two things. For **each row**, it looks at a set of related rows (the **window**) and computes a result over that set, then it **attaches** this result to the row. The window is defined by the `OVER (…)` clause.

### 3.3.2 Anatomy of a window function

A window function always has the same form: `function(…) OVER (PARTITION BY … ORDER BY … frame)`. Each element inside the parentheses is optional.

| Element | Role | Example |
|---|---|---|
| `PARTITION BY` | splits the rows into independent **groups**, like `GROUP BY` but without collapsing them | `PARTITION BY customer_id` |
| `ORDER BY` | **orders** the rows within the group (essential for a ranking or a running total) | `ORDER BY order_date` |
| **frame** | specifies **which rows** around the current row enter the calculation | `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` |

Three families of functions are used before `OVER`: the **aggregate** functions seen in 3.1 (`SUM`, `AVG`, `COUNT`, `MIN`, `MAX`), the **ranking** functions (`ROW_NUMBER`, `RANK`, `DENSE_RANK`, `NTILE`) and the **offset** functions (`LAG`, `LEAD`, `FIRST_VALUE`, `LAST_VALUE`).

One technical point decides whether your queries are correct: **window functions are computed after `WHERE`, `GROUP BY` and `HAVING`**, at the `SELECT` step (the figure in section 3.1.7). Consequence: a `WHERE` **removes rows before** the window sees them. Take the monthly change in revenue, computed with `LAG`, which returns the value of the previous row. If we filter on 2025 at the same query level as the `LAG`, the month of December 2024 no longer exists and January has no "previous month":

```sql
WITH monthly AS (
  SELECT strftime('%Y-%m', o.order_date) AS month, ROUND(SUM(l.amount), 0) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  GROUP BY month)
SELECT month, revenue, LAG(revenue) OVER (ORDER BY month) AS previous_revenue
FROM monthly
WHERE month >= '2025-01'
ORDER BY month
LIMIT 3
```
<!--output-->
```text
  month  revenue  previous_revenue
2025-01  89179.0               NaN
2025-02  72642.0           89179.0
2025-03  89787.0           72642.0
```

The revenue of January 2025 (\$89,179) has no previous month (`NaN`, a missing value), even though December 2024 does exist. **The filter was applied before the window.** The remedy is to compute the window in one step, then filter in the next (here, two levels with `WITH`):

```sql
WITH monthly AS (
  SELECT strftime('%Y-%m', o.order_date) AS month, ROUND(SUM(l.amount), 0) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  GROUP BY month),
changes AS (SELECT month, revenue, LAG(revenue) OVER (ORDER BY month) AS previous_revenue FROM monthly)
SELECT month, revenue, previous_revenue,
       ROUND(100.0 * (revenue - previous_revenue) / previous_revenue, 1) AS change_pct
FROM changes
WHERE month >= '2025-07'
ORDER BY month
```
<!--output-->
```text
  month  revenue  previous_revenue  change_pct
2025-07 111221.0          106930.0         4.0
2025-08  89898.0          111221.0       -19.2
2025-09 113453.0           89898.0        26.2
2025-10 120064.0          113453.0         5.8
2025-11 143892.0          120064.0        19.8
2025-12 183845.0          143892.0        27.8
```

(`WITH name AS (query)` sets a query aside under a name; we cover it in 3.4.) The table is precious for an analyst: August loses **19.2%** (the summer dip), September regains 26.2%, and the end of the year accelerates (+19.8% in November, **+27.8% in December**). The question "does revenue fall in August?" is settled by an offset, without copying a single cell.

### 3.3.3 Ranking: ROW_NUMBER, RANK, DENSE_RANK

The three ranking functions number the rows in a given order. They differ **on ties**:

| Function | Ties | Example of numbering (values 506, 506, 493, 467) |
|---|---|---|
| `ROW_NUMBER()` | numbers **all different** (one of the tied rows goes before the other, arbitrarily) | 1, 2, 3, 4 |
| `RANK()` | **same rank**, then a "gap" | 1, 1, 3, 4 |
| `DENSE_RANK()` | same rank, **no gap** | 1, 1, 2, 3 |

Let us see it on the five best-selling stationery products of 2025 (in quantity), where two items are tied:

```sql
WITH sales AS (
  SELECT p.product_name, SUM(l.quantity) AS qty
  FROM order_lines l JOIN orders o USING (order_id) JOIN products p USING (product_id)
  WHERE o.order_date >= '2025-01-01' AND p.category = 'Stationery'
  GROUP BY p.product_id)
SELECT product_name, qty,
       ROW_NUMBER() OVER (ORDER BY qty DESC) AS rn,
       RANK() OVER (ORDER BY qty DESC) AS rnk,
       DENSE_RANK() OVER (ORDER BY qty DESC) AS dense_rnk
FROM sales ORDER BY qty DESC LIMIT 5
```
<!--output-->
```text
   product_name  qty  rn  rnk  dense_rnk
Notebook nordic  506   1    1          1
     Pen modern  506   2    1          1
  Notepad matte  493   3    3          2
Planner compact  467   4    4          3
  Binder rustic  402   5    5          4
```

"Notebook nordic" and "Pen modern" sold **506** units each: `ROW_NUMBER` separates them arbitrarily (1 then 2), `RANK` gives both of them rank 1 then jumps to rank 3, `DENSE_RANK` moves on to rank 2 without a gap. The choice depends on the question: to **keep exactly the first n**, use `ROW_NUMBER` (and an explicit tie-breaker); to **keep all the winners**, `RANK`.

(We group by `product_id`, the real key, and display the name, which is unique for each identifier: here the golden rule of 3.1.6 is bent safely. SQL Server and Oracle would insist on `GROUP BY p.product_id, p.product_name`, which gives the same result; this is the version to write if your query has to travel.)

The most frequent use is the **top N per group**: "*the best-selling product of each category*". `PARTITION BY` restarts the ranking for each category. Since we cannot filter directly on the result of a window function (it is computed after the `WHERE`), we filter in an outer query:

```sql
SELECT category, product_name, qty FROM (
  SELECT p.category, p.product_name, SUM(l.quantity) AS qty,
         RANK() OVER (PARTITION BY p.category ORDER BY SUM(l.quantity) DESC) AS rnk
  FROM order_lines l JOIN orders o USING (order_id) JOIN products p USING (product_id)
  WHERE o.order_date >= '2025-01-01'
  GROUP BY p.product_id)
WHERE rnk = 1
ORDER BY category
```
<!--output-->
```text
  category        product_name  qty
      Bath         Soap nordic  447
  Cookware     Saucepan nordic  596
     Décor          Vase matte  698
    Garden Watering can nordic  675
      Home        Throw nordic  659
Stationery     Notebook nordic  506
Stationery          Pen modern  506
```

"Saucepan nordic" leads cookware (596 units), "Vase matte" leads décor (698), "Watering can nordic" leads garden (675). In stationery, **two** products come out, since `RANK` keeps ties: the result has seven rows for six categories. Note also that a window function can be applied **to an aggregate** (`SUM(l.quantity)` inside `RANK() OVER`): the `GROUP BY` runs first, then the window ranks the groups.

### 3.3.4 Comparing with the previous row: LAG and LEAD

`LAG(column)` returns the value of the **previous** row in the order of the window, `LEAD(column)` that of the **next** row; a second argument sets the number of rows (`LAG(x, 2)`). They are used to compute **gaps**, **changes** (as above) and **durations between events**. How much time goes by between two successive orders from the same customer?

```sql
SELECT customer_id, order_date,
       LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS previous_order,
       CAST(julianday(order_date) - julianday(LAG(order_date)
            OVER (PARTITION BY customer_id ORDER BY order_date, order_id)) AS INTEGER) AS gap_days
FROM orders
WHERE customer_id = 2
ORDER BY order_date
```
<!--output-->
```text
 customer_id order_date previous_order  gap_days
           2 2023-01-18            NaN       NaN
           2 2023-04-11     2023-01-18      83.0
           2 2023-09-27     2023-04-11     169.0
           2 2024-08-05     2023-09-27     313.0
           2 2024-10-05     2024-08-05      61.0
           2 2025-07-05     2024-10-05     273.0
           2 2025-08-01     2025-07-05      27.0
           2 2025-12-09     2025-08-01     130.0
           2 2025-12-16     2025-12-09       7.0
```

For customer 2, the successive gaps are 83, 169, 313, 61, 273, 27, 130 and 7 days: a very irregular rhythm. (`julianday` is a SQLite function that turns a date into a number of days, so that two dates can be subtracted.) The first order has no previous one (missing value). Notice `PARTITION BY customer_id`: without it, `LAG` would compare a customer's order with that of **another customer**. Let us now extend the calculation to **all** the customers, to summarize these gaps:

```sql
WITH gaps AS (
  SELECT julianday(order_date) - julianday(LAG(order_date)
         OVER (PARTITION BY customer_id ORDER BY order_date, order_id)) AS days
  FROM orders)
SELECT COUNT(days) AS gap_count, ROUND(AVG(days), 1) AS mean, MIN(days) AS minimum, MAX(days) AS maximum
FROM gaps
```
<!--output-->
```text
 gap_count  mean  minimum  maximum
     31589  86.4      0.0   1014.0
```

We have **31,589 gaps**, with a mean of **86.4 days** (about three months between two orders), a minimum of 0 (two orders on the same day, which we spotted in 3.2.5) and a maximum of more than a thousand days. `COUNT(days)` ignores missing values (each customer's first order), which is exactly what we want. One caution: this is a mean **over gaps**, not over customers; those who order often supply most of the gaps, and pull the mean down.

### 3.3.5 Running totals, moving averages and frames

When we add an `ORDER BY` to a windowed aggregate function, it becomes **cumulative**: `SUM(revenue) OVER (ORDER BY month)` adds up the current month and all the previous ones, that is, the **running total since the beginning**. For a **moving average**, we specify the **frame**: `AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` averages the current row and the two before it, so three rolling months. Finally `SUM(revenue) OVER ()`, with nothing in the parentheses, is the grand total, useful for computing shares.

Here are these indicators for the second half of 2025. The windows are computed over **the whole year**; the filter on the half-year only comes in on the outside (the trap of section 3.3.2):

```sql
WITH monthly AS (
  SELECT strftime('%Y-%m', o.order_date) AS month, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY month),
calc AS (
  SELECT month, revenue, SUM(revenue) OVER (ORDER BY month) AS running_total,
         AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS avg3,
         100.0 * revenue / SUM(revenue) OVER () AS share
  FROM monthly)
SELECT month, ROUND(revenue) AS revenue, ROUND(running_total) AS running_total,
       ROUND(avg3) AS moving_avg_3_months, ROUND(share, 1) AS share_of_year_pct
FROM calc WHERE month >= '2025-07'
ORDER BY month
```
<!--output-->
```text
  month  revenue  running_total  moving_avg_3_months  share_of_year_pct
2025-07 111221.0       673612.0             107808.0                8.4
2025-08  89898.0       763511.0             102683.0                6.8
2025-09 113453.0       876963.0             104857.0                8.6
2025-10 120064.0       997027.0             107805.0                9.1
2025-11 143892.0      1140919.0             125803.0               10.9
2025-12 183845.0      1324764.0             149267.0               13.9
```

December's running total (**\$1,324,764**) is the revenue of the year 2025: exactly the total of section 3.2.2. The moving average smooths out the bumps: in August, revenue falls to \$89,898, but the average of the last three months only goes down from \$107,808 to \$102,683. Finally, December alone accounts for **13.9%** of the year. The figure shows these results over the whole year.


![Monthly revenue of 2025 with its three-month moving average (left) and running total since January (right): the moving average softens the August dip; the running total ends at 1.32 million dollars.](figures/ch03-windows.png)

> ⚠️ **Pitfall: the first rows of a moving average.** For January, there are no two previous months: the three-month moving average rests on **one** value (then two in February). The first points are not comparable with the following ones; in practice, we remove or flag the incomplete months.

> 🧪 **Note: `ROWS` or `RANGE`?** The `ROWS` frame counts **rows**; the `RANGE` frame reasons on **values** (all the rows whose sort value equals that of the current row, its *peers*, enter or leave the frame together). When `ORDER BY` is present and no frame is specified, the default frame is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`: ties are added up **together**, which is surprising. For a running total, specify `ROWS` as soon as your order may contain ties.

### 3.3.6 Cutting into slices and measuring concentration: NTILE

`NTILE(n)` splits the ordered rows into **n slices of nearly equal size**: `NTILE(10)` gives deciles, `NTILE(4)` quartiles. Combined with a `GROUP BY`, it measures the **concentration** of revenue, a classic of customer analysis: *what share of revenue do the best customers represent?* We answer it here by customer decile (from the biggest spenders to the smallest):

```sql
WITH customer_revenue AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01' GROUP BY o.customer_id),
deciles AS (SELECT customer_id, revenue, NTILE(10) OVER (ORDER BY revenue DESC) AS decile FROM customer_revenue)
SELECT decile, COUNT(*) AS customer_count, ROUND(SUM(revenue)) AS revenue,
       ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1) AS revenue_share
FROM deciles GROUP BY decile ORDER BY decile
```
<!--output-->
```text
 decile  customer_count  revenue  revenue_share
      1             388 435870.0           32.9
      2             388 251185.0           19.0
      3             388 181434.0           13.7
      4             388 134516.0           10.2
      5             388 103459.0            7.8
      6             387  79489.0            6.0
      7             387  60268.0            4.5
      8             387  42040.0            3.2
      9             387  26058.0            2.0
     10             387  10446.0            0.8
```

The 3,875 customers active in 2025 are split into ten slices of 387 or 388 customers (3,875 is not divisible by ten: the first slices get one extra customer). The 10% of customers who spend the most bring in **32.9%** of revenue, the top 20% **51.9%** (32.9 + 19.0); the lower-spending half (deciles 6 to 10) contributes only **16.5%**. So the customer base is **concentrated, but not dramatically so**: we are far from the "80/20" rule that people often quote. Notice the expression `SUM(SUM(revenue)) OVER ()`: the inner `SUM(revenue)` is the aggregate of the group, the outer `SUM(…) OVER ()` adds up these aggregates to get the total.


![Share of 2025 revenue brought in by each customer decile: the 10% of customers who spend the most bring in a third of revenue, the lower-spending half less than a fifth.](figures/ch03-deciles.png)

### 3.3.7 The customers who no longer come back

One last example brings several ideas together. The owner wants to know how many customers **placed their last order before 2025** (and have therefore been inactive for a year or more at the end of 2025). Each customer's **last** order is the one with rank 1 when their orders are ranked from the most recent to the oldest:

```sql
WITH latest AS (
  SELECT customer_id, order_date,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC, order_id DESC) AS rn
  FROM orders)
SELECT COUNT(*) AS customers_inactive_since_2025
FROM latest
WHERE rn = 1 AND order_date < '2025-01-01'
```
<!--output-->
```text
 customers_inactive_since_2025
                           931
```

**931 customers** have not ordered since the end of 2024. This number is not new: in 3.2.7, the `EXCEPT` query for the "lost customers" (customers from before 2025 absent in 2025) also returned **931**. **Two very different methods, the same result**: a set operation on one side, a window function on the other. This is the best of checks: when two independent ways of writing a query agree, it is unlikely that both are wrong in the same way. Make a habit of it for the numbers you deliver.

> ✅ **Key takeaways.**
> - A window function computes a result **over a group of rows** but **keeps each row**; `PARTITION BY` defines the groups, `ORDER BY` the order, the **frame** the neighboring rows that count.
> - They are computed **after** `WHERE`, `GROUP BY` and `HAVING`: to filter on their result, or to keep a `WHERE` from depriving the window of its neighbors, we go through two levels (`WITH` or a subquery).
> - `ROW_NUMBER` numbers without ties, `RANK` leaves gaps, `DENSE_RANK` leaves none; `LAG` and `LEAD` compare with the previous or next row; `SUM … OVER (ORDER BY …)` gives a running total; `NTILE` cuts into slices.
> - Always check a window result against a known total or with a second method.

> 📒 **Practice.** Workbook, chapter 3: application 3.6 (monthly change, running total and comparison with last year), application 3.8 (an RFM segmentation in SQL), exercises 3.9 to 3.11.


## 3.4 CTEs and structuring complex queries

A real analysis query almost never fits in a single `SELECT`: we must first compute each customer's revenue, then rank the customers, then compare the top ten with the total. These steps can be stacked as nested subqueries, but the result reads like a Russian doll, from the inside out. **Common Table Expressions** (**CTEs**) offer a far more readable alternative: we **name** each step, and chain them from top to bottom like a recipe. This is also the section where we finally answer the owner's question.

### 3.4.1 Naming your steps with WITH

A CTE is declared with `WITH name AS (query)`, **before** the main query. It then behaves like a temporary table that we can query as many times as we like, **only for the duration of the query** (nothing is stored). Several can be declared, separated by commas; each one can use those that come before it.


![The query that answers the owner, seen as a chain of steps: the source tables, each customer's revenue in 2025, the top ten, then the final calculation of their share of the total.](figures/ch03-cte.png)

Here is the query that answers the question asked in the introduction: *who are our ten best customers of 2025, and how much of our revenue do they bring in?* It follows the figure exactly: a CTE `customer_revenue` (one row per customer, with their 2025 revenue), a CTE `top10` (the first ten), then the final calculation.

```sql
WITH customer_revenue AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01'
  GROUP BY o.customer_id),
top10 AS (SELECT customer_id, revenue FROM customer_revenue ORDER BY revenue DESC LIMIT 10)
SELECT (SELECT COUNT(*) FROM customer_revenue) AS customer_count,
       ROUND((SELECT SUM(revenue) FROM top10), 0) AS top10_revenue,
       ROUND((SELECT SUM(revenue) FROM customer_revenue), 0) AS total_revenue,
       ROUND(100.0 * (SELECT SUM(revenue) FROM top10) / (SELECT SUM(revenue) FROM customer_revenue), 2) AS share_pct
```
<!--output-->
```text
 customer_count  top10_revenue  total_revenue  share_pct
           3875        24886.0      1324764.0       1.88
```

**The answer:** among **3,875 active customers** in 2025, the top ten spent **\$24,886** out of total revenue of **\$1,324,764**, or **1.88%**. So the shop's ten best customers do not even account for 2% of its business. This is useful information for the owner: the shop **does not depend on a few big customers** (losing ten of them would be painless), but on a broad customer base. This result is consistent with what we saw in 3.3.6: ten customers are 0.26% of the customer base, far from the first decile, which accounts for 32.9%. Let us now look at the ten customers themselves, reusing the same CTE:

```sql
WITH customer_revenue AS (
  SELECT o.customer_id, SUM(l.amount) AS revenue
  FROM orders o JOIN order_lines l USING (order_id)
  WHERE o.order_date >= '2025-01-01'
  GROUP BY o.customer_id)
SELECT customer_id, ROUND(revenue, 2) AS revenue_2025,
       ROUND(100.0 * revenue / (SELECT SUM(revenue) FROM customer_revenue), 2) AS share_pct
FROM customer_revenue
ORDER BY revenue DESC
LIMIT 10
```
<!--output-->
```text
 customer_id  revenue_2025  share_pct
        1360       3382.33       0.26
        2987       2898.79       0.22
        1395       2675.71       0.20
        3126       2531.71       0.19
        3802       2402.11       0.18
        3737       2332.84       0.18
          68       2230.69       0.17
        4409       2226.18       0.17
        2953       2140.43       0.16
        5095       2065.63       0.16
```

The best customer (number 1360) spent \$3,382 in 2025, or 0.26% of revenue; the tenth, \$2,066. The gap between the first and the tenth is modest: there is **no "super-customer"** in this customer base. Note a property of the CTE: in the first query, `customer_revenue` is used **four times** (in `top10`, then in three subqueries of the final `SELECT`), yet we wrote it only once. With nested subqueries, we would have had to copy the same text again and again (five times here, since `top10` itself is used twice).

> 💡 **Intuition.** In principle, a CTE is neither faster nor slower than a subquery: it is **the same query, better written**. Its role is to make the reading linear, step after step, and to **give a name to each idea** (`customer_revenue`, `top10`). A query you understand is a query you can check.

### 3.4.2 Checking with another tool

A number is truly settled only when **a second, independent tool confirms it**. Let us recompute the answer with pandas, Python's analysis library (which you will discover in chapter 4): we load the two raw tables, join them, add up by customer, and compare.

```python
ord_ = pd.read_sql_query("SELECT order_id, customer_id FROM orders WHERE order_date >= '2025-01-01'", con)
lin = pd.read_sql_query("SELECT order_id, amount FROM order_lines", con)
rev = ord_.merge(lin, on="order_id").groupby("customer_id")["amount"].sum().sort_values(ascending=False)
print(len(rev), round(rev.head(10).sum()), round(rev.sum()), round(100 * rev.head(10).sum() / rev.sum(), 2))
```
<!--output-->
```text
3875 24886 1324764 1.88
```

pandas returns **3,875 customers, \$24,886, \$1,324,764 and 1.88%**: exactly the same numbers. So the result comes from two independent implementations (a SQL engine, a Python library), and the join neither lost nor duplicated any rows. In chapter 2, you obtained the same revenue with a pivot table; the idea is the same: **an important number is computed at least twice, by two routes**.

### 3.4.3 Chaining several steps: the return rate

Let us take a richer question: *are returns expensive, and where do they come from?* The return rate (the number of lines returned divided by the number of lines sold) and the amount refunded are computed by channel. This takes three steps: isolate the lines sold in 2025, summarize the returns **per line**, then put the two together with a left join (a line sold does not necessarily have a return).

```sql
WITH lines25 AS (
  SELECT l.line_id, o.channel, l.amount
  FROM order_lines l JOIN orders o USING (order_id)
  WHERE o.order_date >= '2025-01-01'),
returned AS (
  SELECT line_id, SUM(refund_amount) AS refunded FROM returns GROUP BY line_id)
SELECT l.channel, COUNT(*) AS line_count, COUNT(r.line_id) AS return_count,
       ROUND(100.0 * COUNT(r.line_id) / COUNT(*), 1) AS return_rate_pct,
       ROUND(COALESCE(SUM(r.refunded), 0), 0) AS refunded
FROM lines25 l LEFT JOIN returned r ON r.line_id = l.line_id
GROUP BY l.channel
ORDER BY return_rate_pct DESC
```
<!--output-->
```text
channel  line_count  return_count  return_rate_pct  refunded
Website       13928          1229              8.8   56583.0
 Social        3288           228              6.9    9429.0
   Shop       12611           419              3.3   18456.0
```

Returns are concentrated on the **website**: 8.8% of its lines are returned, against 6.9% for social media and only **3.3% in the shop**, and the website refunds nearly **\$56,600** against \$18,500 in the shop. Several design choices deserve attention, because they illustrate ideas from the chapter:

- The CTE `returned` **aggregates before joining**: we bring the returns table to the grain "one row per line sold" (`GROUP BY line_id`). Otherwise, if a line had been returned in two parts, the join would have duplicated the line sold, and the amounts with it (the trap of section 3.2.6).
- The join is a **left** join: without it, the lines without a return would disappear and the rate would be 100%.
- `COUNT(r.line_id)` counts the **real** returns (missing values do not count), whereas `COUNT(*)` counts all the lines sold: the ratio of the two is the return rate.
- `COALESCE(SUM(r.refunded), 0)` replaces with zero the sum of a group with no return at all.

This table starts a real management discussion: the website sells more, but **its return rate is nearly three times that of the shop**. Should the product pages, the dimensions given, the delivery times be reviewed? The reasons for returns (the `returns` table) will let us go further; they are the subject of an application in the workbook.

### 3.4.4 A method for building a complex query

Faced with a complicated question, the temptation is to write a fifty-line query in one go, then to look for why it does not work. A simple method avoids most errors. It has six steps, applied **in order**.

1. **Rephrase the question** in one precise sentence, with the period and the measure ("revenue with tax, net of discounts, 2025").
2. **Set the grain of the result**: what will one row of the final table stand for? A customer? A month? A channel × category pair? This is the most important decision: it determines the `GROUP BY`.
3. **Find the source tables** and the column that carries the measure (the amount is in `order_lines`, the date in `orders`, the category in `products`).
4. **Write the joins one by one**, checking the number of rows each time (the three-count test of section 3.2.6).
5. **Add the filters, then the aggregates**, naming them in CTEs if there are many.
6. **Check**: a known total, an order of magnitude, a second tool. If the result is too good or too bad, doubt it first.

Let us apply it to a question whose answer may seem obvious: *what is the average order value, channel by channel, and what is the average of these three averages?* We saw in 3.1.9, on a made-up example, that the average of averages differs from the true average when the groups are not the same size. Let us see what reality gives:

```sql
WITH per_order AS (
  SELECT o.order_id, o.channel, SUM(l.amount) AS order_value
  FROM orders o JOIN order_lines l USING (order_id)
  GROUP BY o.order_id, o.channel),
per_channel AS (
  SELECT channel, COUNT(*) AS n, AVG(order_value) AS average_order FROM per_order GROUP BY channel)
SELECT ROUND((SELECT AVG(order_value) FROM per_order), 2) AS overall_average_order,
       ROUND(AVG(average_order), 2) AS average_of_averages
FROM per_channel
```
<!--output-->
```text
 overall_average_order  average_of_averages
                100.38               100.39
```

The **overall average order value** is \$100.38; the **average of the three channel averages** is \$100.39. The gap is tiny because the three channels have almost identical order values (around \$100); it would be considerable if a small group had a very different one. The rule does not change for all that: **always aggregate from the detail**, never from summaries. Notice also the grain of `per_order`: **one row per order**, which makes the average order value a true average **per order** and not per line (the confusion of 3.1.6).

### 3.4.5 Recursive CTEs: building a calendar

A CTE can **call itself**: we declare it with `WITH RECURSIVE`, give a starting row, then a rule that produces the next row from the previous one, until a stopping condition. The most common use for an analyst is to **build a calendar**, that is, a list of all the days of a period, including those when nothing happened:

```sql
WITH RECURSIVE days(d) AS (
  SELECT '2025-01-01'
  UNION ALL
  SELECT date(d, '+1 day') FROM days WHERE d < '2025-01-10'),
social AS (
  SELECT order_date AS d, COUNT(*) AS n FROM orders WHERE channel = 'Social' GROUP BY order_date)
SELECT days.d, COALESCE(social.n, 0) AS social_orders
FROM days LEFT JOIN social ON social.d = days.d
ORDER BY days.d
```
<!--output-->
```text
         d  social_orders
2025-01-01              3
2025-01-02              1
2025-01-03              3
2025-01-04              8
2025-01-05              3
2025-01-06              3
2025-01-07              1
2025-01-08              3
2025-01-09              4
2025-01-10              5
```

The first row of `days` is January 1; at each round, the recursive part adds the next day, as long as the date is earlier than January 10. By joining this calendar **on the left** with the social media orders, we get one row per day, and a day without orders would show up with a 0 (there is none in these ten days). Extended to the whole year, the same calendar reveals:

```sql
WITH RECURSIVE days(d) AS (
  SELECT '2025-01-01' UNION ALL SELECT date(d, '+1 day') FROM days WHERE d < '2025-12-31'),
social AS (SELECT order_date AS d, COUNT(*) AS n FROM orders WHERE channel = 'Social' GROUP BY order_date)
SELECT COUNT(*) AS total_days, SUM(social.n IS NULL) AS days_without_order
FROM days LEFT JOIN social ON social.d = days.d
```
<!--output-->
```text
 total_days  days_without_order
        365                  13
```

**13 days out of 365** had no social media order at all in 2025. (`SUM(condition)` counts the rows where the condition is true, in SQLite and in MySQL; elsewhere, write `SUM(CASE WHEN … THEN 1 ELSE 0 END)`.) Without a calendar, these days would simply not exist in the result of a `GROUP BY`: a daily average computed only over the days "present" would be **too high**. This is one of the most frequent errors in time series analysis: the zeros that are missing.

Recursive CTEs are also used to walk through **hierarchies** (an organization chart where each row names its manager, categories with several levels). The starting row is the **root** (the person without a manager); at each round, the recursive part adds the people whose manager has just been found, incrementing a level counter. The workbook has you write it on a team of six people (exercise 3.12). A recursion stops when the recursive part no longer produces a new row; **if you forget the stopping condition, the query may run forever**, which makes the recursive CTE one of the rare places where SQL can "freeze" your session. Some systems set a limit: by default, SQL Server stops with an error after 100 rounds and MySQL after 1,000, so a 365-day calendar requires raising the limit in SQL Server (`OPTION (MAXRECURSION 366)`).

### 3.4.6 Writing queries that people can reread

A query is read far more often than it is written: by you in six months, by a colleague, by the person who will take over the analysis. A few habits make queries easy to reread:

- **One clause per line**, keywords in capitals, indentation that shows the structure; **meaningful** aliases (`customer_revenue`, not `t1`).
- **Comments** that say **why** (`-- internal returns are excluded`), not what the code does. In SQL, a line comment starts with `--`.
- **Test each CTE separately**: select it alone, check its number of rows and a total, then move on to the next.
- **Name the columns** of the result (`AS revenue_2025`) and round **at the end**, not in the intermediate steps.
- **Keep queries under version control** (Git) next to the results: this is what makes the analysis reproducible.
- **Avoid `SELECT *`** and "magic" numbers (a sales tax rate, a date) repeated in the query: put them in a `parameters` CTE or in a comment.

> ⚠️ **Pitfall: a CTE is not always a cache.** Depending on the database, a CTE referenced several times may be **recomputed** at each reference (SQL Server does this) or computed once and kept for the duration of the query (recent versions of SQLite and PostgreSQL do, as with `customer_revenue` in the first query of this section). If a step is expensive and used several times, you can store it in a temporary table. For the analyst, the practical rule is to **measure** before worrying: on the shop's volumes, none of this is visible; on hundreds of millions of rows, it shows at once (section 3.5 gives the tools).

> ✅ **Key takeaways.**
> - A **CTE** (`WITH name AS (…)`) gives a step a name; we chain the steps from top to bottom, each one able to use the previous ones.
> - For a complex query: **question → grain of the result → source tables → joins one by one → filters and aggregates → check**.
> - **An important number is checked with a second tool**: here, SQL and pandas both give \$24,886 for the ten best customers, or 1.88% of \$1,324,764.
> - A **recursive CTE** builds a calendar (so as not to forget the empty days) or walks through a hierarchy.
> - Always aggregate **from the detail**; comment, name, test step by step.

> 📒 **Practice.** Workbook, chapter 3: application 3.5 (returns), application 3.7 (loyalty and cohorts), exercise 3.12 (an organization chart with a recursive CTE).


## 3.5 ➕ Going further: advanced SQL

> 🧭 **Supplementary section.** It extends the core path with the notions you meet as soon as you work on a real company database: subqueries, indexes and optimization, views, transactions, triggers and security. Nothing here is needed for the rest of the volume.

### 3.5.1 Subqueries: a query inside a query

A **subquery** is a `SELECT` placed in parentheses inside another one. We have already come across some (the denominator of a percentage in 3.1.7). They have three main uses, depending on what the subquery returns.

**A single value** (a *scalar* subquery), used like a constant in a comparison or a calculation. Which products are more expensive than the catalog's average price?

```sql
SELECT COUNT(*) AS products_above_average,
       (SELECT ROUND(AVG(selling_price), 2) FROM products) AS average_price
FROM products
WHERE selling_price > (SELECT AVG(selling_price) FROM products)
```
<!--output-->
```text
 products_above_average  average_price
                     47          35.88
```

The subquery `(SELECT AVG(selling_price) FROM products)` is evaluated once and replaced with its result: **47 products out of 120** exceed the average price of \$35.88. We could not write `WHERE selling_price > AVG(selling_price)`: an aggregate is not allowed in the `WHERE` (the order of execution of section 3.1.7).

**A list of values** (a list subquery), with `IN`. How many products have led to at least one refund of more than \$100?

```sql
SELECT COUNT(*) AS products_concerned
FROM products
WHERE product_id IN (SELECT l.product_id
                     FROM order_lines l JOIN returns r USING (line_id)
                     WHERE r.refund_amount > 100)
```
<!--output-->
```text
 products_concerned
                 55
```

The subquery returns the list of identifiers of the products concerned, and the outer query keeps only those products: **55 products** (nearly half the catalog) have already had a refund of more than \$100, which is an invitation to look closely at the expensive items.

**A correlated subquery** is a subquery that **depends on the current row** of the outer query: it is "re-evaluated" for each row. It is used for comparisons with the row's group. Which product is the most expensive in each category?

```sql
SELECT p.category, p.product_name, p.selling_price
FROM products p
WHERE p.selling_price = (SELECT MAX(q.selling_price) FROM products q WHERE q.category = p.category)
ORDER BY p.category
```
<!--output-->
```text
  category      product_name  selling_price
      Bath Herbal tea nordic           68.9
  Cookware   Saucepan nordic           57.9
     Décor      Clock nordic           96.9
    Garden Deck chair nordic          152.9
      Home       Lamp modern          126.9
Stationery Pencil case matte           21.9
```

For each product `p`, the subquery looks for the highest price among the products `q` **of the same category** (`q.category = p.category`), and the condition keeps only the products that reach this maximum. The result has six rows, one per category, from the deck chair at \$152.90 for garden to the pencil case at \$21.90 for stationery. This way of writing is correct, but a **ranking with a window function** (section 3.3.3) does the same thing more readably and, on large volumes, often much faster: correlated subqueries are **candidates for rewriting**.

Finally, `EXISTS (subquery)` does not ask **what**, only **whether** there is at least one row. It is the preferred form for presence tests: it stops at the first match found. How many customers have already returned something?

```sql
SELECT COUNT(*) AS customers_with_return
FROM customers c
WHERE EXISTS (SELECT 1
              FROM orders o
              JOIN order_lines l USING (order_id)
              JOIN returns r USING (line_id)
              WHERE o.customer_id = c.customer_id)
```
<!--output-->
```text
 customers_with_return
                  2443
```

**2,443 customers** (out of 6,000) have already sent an item back: about two in five, and even one in two among the 4,806 who have ordered at least once. This proportion will weigh on the returns policy. The `SELECT 1` of the subquery has no importance: only the existence of a row matters. `NOT EXISTS` is its opposite, and it is an anti-join (section 3.2.3).

> ⚠️ **Pitfall: `NOT IN` and missing values.** As soon as the list contains a missing value (`NULL`), `x NOT IN (list)` is never true (its result is false or **unknown**), and the query therefore returns **no rows**. The same query written with `NOT EXISTS` does not have this flaw. When in doubt, prefer `NOT EXISTS`.

### 3.5.2 Indexes and execution plans

When we ask the database for a customer's orders, it can read the table **row by row** to the end (a **full scan**), or consult an **index**, like a reader who looks up a word in the index of a book instead of rereading the whole thing. An index is a sorted structure, maintained by the database, that lets it **find rows without reading everything**. In return, it takes up space and slows writing down a little, since it has to be kept up to date.

The database offers to **explain** the plan it has chosen: `EXPLAIN QUERY PLAN` in SQLite, `EXPLAIN` in PostgreSQL and MySQL. The word `SCAN` signals a full read, `SEARCH` a lookup through an index. Let us write a small function that returns a query's plan, and examine four queries:

```python
def plan(query):
    return [row[3] for row in con.execute("EXPLAIN QUERY PLAN " + query)]

print(plan("SELECT COUNT(*) FROM orders WHERE channel = 'Website'"))
print(plan("SELECT COUNT(*) FROM orders WHERE customer_id = 2"))
print(plan("SELECT COUNT(*) FROM orders WHERE strftime('%Y', order_date) = '2025'"))
print(plan("SELECT COUNT(*) FROM orders WHERE order_date >= '2025-01-01' AND order_date < '2026-01-01'"))
```
<!--output-->
```text
['SCAN orders']
['SEARCH orders USING COVERING INDEX idx_ord_customer (customer_id=?)']
['SCAN orders USING COVERING INDEX idx_ord_date']
['SEARCH orders USING COVERING INDEX idx_ord_date (order_date>? AND order_date<?)']
```

The four plans are instructive. There is no index on `channel`: the first query does a **full scan** of `orders`. The second uses the index on `customer_id` (`SEARCH … INDEX`; the word `COVERING` means that the index alone is enough, without reading the table). The third and the fourth are about the date, which is indexed, **but not in the same way**: when we apply a **function** to the column (`strftime('%Y', order_date)`), the database can no longer make use of the order of the index and has to **go through all of it** (`SCAN`); when we express the same condition as an **interval** (`>= … AND < …`), it does a direct **lookup** (`SEARCH`). Both versions give the same result, but **not with the same effort**. Let us now create an index on `channel` to see the plan change:

```python
con.execute("CREATE INDEX idx_ord_channel ON orders(channel)")
print(plan("SELECT COUNT(*) FROM orders WHERE channel = 'Website'"))
```
<!--output-->
```text
['SEARCH orders USING COVERING INDEX idx_ord_channel (channel=?)']
```

The plan goes from `SCAN` to `SEARCH`, through the new index `idx_ord_channel`. Yet an index is **not always useful**: here, the column contains only three values, and an index really helps only if the condition **isolates few rows** (we say that it is *selective*). Looking for the orders of a single customer out of 6,000 (selective) benefits greatly from it; looking for "all the website orders" (42% of the table), much less.

### 3.5.3 A few optimization rules

On the shop's volumes, all the queries in this chapter answer almost instantly. On millions of rows, a few rules make the difference:

- **Filter early**: put the `WHERE` conditions as close to the tables as possible, to reduce the number of rows before the joins and the aggregates.
- **Select only the useful columns**: avoid `SELECT *`, which carries useless columns around and rules out some fast index access.
- **Do not apply a function to an indexed column** in a `WHERE` (the plan of 3.5.2): express the condition on the raw column.
- **Aggregate before joining** when you can: it is faster **and** it avoids the multiplication of rows (section 3.2.6).
- **Avoid `LIKE '%word'`** (a wildcard at the start): an ordinary index cannot look up "ends with". `LIKE 'word%'`, on the other hand, can use one, depending on the database and its settings (by default, SQLite does not: see application 3.9 in the workbook).
- **Read the plan** before blaming the database: a `SCAN` on a large table in a slow query often points to the missing index.

> 🧭 **In practice.** An analyst does not, as a rule, create the indexes of a production database: that is the role of the team that runs it. But knowing how to **read a plan** lets you make a precise request ("query X reads the whole `orders` table; an index on `channel, order_date` would speed it up"), which database administrators appreciate.

### 3.5.4 Views: giving a query a name

A **view** is a query saved under a name: it behaves like a table, but holds no data of its own; it is recomputed each time it is used. Views are used to **share** a piece of logic ("this is what revenue means") so that all reports compute the same thing, and to **simplify** queries. Let us create a view that puts together the lines, their orders and their products, that is, the join we wrote in 3.2.2:

```sql
CREATE VIEW v_sales AS
SELECT l.line_id, o.order_id, o.order_date, o.channel, o.customer_id,
       p.category, p.product_name, l.quantity, l.amount
FROM order_lines l
JOIN orders o ON o.order_id = l.order_id
JOIN products p ON p.product_id = l.product_id
```

It can then be queried like any table, without rewriting the joins:

```sql
SELECT channel, ROUND(SUM(amount), 0) AS revenue_2025, COUNT(DISTINCT customer_id) AS customers
FROM v_sales
WHERE order_date >= '2025-01-01'
GROUP BY channel
ORDER BY revenue_2025 DESC
```
<!--output-->
```text
channel  revenue_2025  customers
Website      617715.0       2844
   Shop      560974.0       2731
 Social      146074.0       1139
```

The **website** brings in \$617,715 of revenue in 2025, ahead of the **shop** (\$560,974) and **social media** (\$146,074); the three amounts add up to \$1,324,763, that is, the \$1,324,764 of section 3.3 up to rounding. The numbers of customers (2,844, 2,731 and 1,139) **cannot be added up**: the same customer can buy through several channels, and `COUNT(DISTINCT customer_id)` counts each one only once **per channel**. The benefit of the view is **organizational**: if we decide tomorrow to exclude test orders, we correct **the view**, and all the reports are corrected at once. In some databases (PostgreSQL, Oracle), a **materialized view** stores the result and refreshes it on demand: we gain speed, we lose freshness.

> ⚠️ **Pitfall: a view freezes a grain.** `v_sales` has the grain "one order line": counting orders from it requires `COUNT(DISTINCT order_id)`, just as the example counts customers with `COUNT(DISTINCT customer_id)`. Document the grain of each view in a comment.

### 3.5.5 Transactions: all or nothing

A **transaction** groups several operations into an indivisible block: either **all** of them succeed (`COMMIT`), or **none** is applied (`ROLLBACK`). This is the guarantee that prevents, for example, reducing the stock without recording the corresponding order if the machine stops between the two. The properties of a transaction are summed up by the acronym **ACID**: atomicity (all or nothing), consistency (the rules of the database are respected), isolation (two simultaneous transactions do not see each other half done), durability (what has been committed survives a failure). A demonstration on a small stock table:

```python
con.execute("CREATE TABLE demo_stock (product_id INTEGER PRIMARY KEY, quantity INTEGER)")
con.execute("INSERT INTO demo_stock VALUES (1, 10), (2, 5)")
con.commit()
con.execute("UPDATE demo_stock SET quantity = quantity - 3 WHERE product_id = 1")
print("during the transaction:", con.execute("SELECT quantity FROM demo_stock WHERE product_id = 1").fetchone()[0])
con.rollback()
print("after the rollback    :", con.execute("SELECT quantity FROM demo_stock WHERE product_id = 1").fetchone()[0])
```
<!--output-->
```text
during the transaction: 7
after the rollback    : 10
```

During the transaction, the quantity is 7; after the `ROLLBACK`, it is back to 10: the operation never took place. An analyst, who mostly **reads**, rarely meets transactions, but should know that they exist: a number read **in the middle** of a data load can be inconsistent if the database does not isolate reads properly, hence the value of reading the data **after** the nightly jobs have finished.

### 3.5.6 Triggers and stored procedures

A **trigger** is a piece of SQL that the database runs **automatically** when an event occurs (insert, update, delete). It is used to keep an **audit log**: who changed which price, and when. A minimal example: each time a price is changed, a row is added to a log.

```python
con.executescript("""
CREATE TABLE demo_prices (product_id INTEGER PRIMARY KEY, price REAL);
CREATE TABLE demo_log (product_id INTEGER, old_price REAL, new_price REAL);
CREATE TRIGGER trg_price AFTER UPDATE OF price ON demo_prices
BEGIN INSERT INTO demo_log VALUES (OLD.product_id, OLD.price, NEW.price); END;
INSERT INTO demo_prices VALUES (1, 20.0);
UPDATE demo_prices SET price = 22.0 WHERE product_id = 1;""")
print(con.execute("SELECT * FROM demo_log").fetchall())
```
<!--output-->
```text
[(1, 20.0, 22.0)]
```

The log contains one row: product 1, the old price 20, the new one 22. `OLD` and `NEW` refer to the values before and after the change. Triggers have a cost: they make the behavior of the database **less visible** (a change sets off effects that cannot be seen in the query), and they are best kept for auditing and integrity rules.

A **stored procedure** is a program saved **inside** the database, called by its name with parameters. SQLite has none; PostgreSQL, SQL Server, MySQL and Oracle do, each with its own language. Here, as an illustration, is the form of a PostgreSQL function that returns the revenue of a year:

```sql
-- PostgreSQL: not run (SQLite has no stored procedures)
CREATE FUNCTION revenue_for(target_year integer) RETURNS numeric AS $$
  SELECT SUM(l.amount)
  FROM order_lines l JOIN orders o USING (order_id)
  WHERE EXTRACT(YEAR FROM o.order_date) = target_year;
$$ LANGUAGE sql;
-- call: SELECT revenue_for(2025);
```

For an analyst, the benefit is to **reuse** approved logic without copying it; the drawback is that it lives in the database and not in your code repository: make sure it is **documented and versioned**.

### 3.5.7 Security: SQL injection

When an application or a script builds a query **by pasting in text typed by a user**, someone with bad intentions can slip SQL into it. This is **SQL injection**, one of the most widespread and most costly vulnerabilities. Suppose that a form asks "which channel?" and that the script pastes the answer into the query:

```python
user_input = "Website' OR '1'='1"
dangerous = f"SELECT COUNT(*) FROM orders WHERE channel = '{user_input}'"
careful = "SELECT COUNT(*) FROM orders WHERE channel = ?"
print("pasted into the text:", con.execute(dangerous).fetchone()[0])
print("as a parameter      :", con.execute(careful, (user_input,)).fetchone()[0])
```
<!--output-->
```text
pasted into the text: 36395
as a parameter      : 0
```

The booby-trapped input turns the condition into `channel = 'Website' OR '1'='1'`, which is **always true**: the query counts **all** the orders (36,395), although the channel requested does not exist. With a **parameter** (`?`), the database treats the input as a **value** and not as SQL, and finds 0 orders, which is the right answer. The rule is absolute: **never build a query by concatenating external data**; use parameterized queries. In the same spirit, analysts are given a **read-only** account limited to the tables they need (the principle of least privilege): a typo must not be able to erase a table.


> ✅ **Key takeaways.**
> - A **subquery** returns a value, a list, or is used to test existence (`EXISTS`); correlated subqueries can often be rewritten with a window function. Prefer `NOT EXISTS` to `NOT IN`.
> - An **index** speeds up **selective** lookups; a function applied to an indexed column keeps it from being used. `EXPLAIN` shows the plan: `SCAN` (read everything) or `SEARCH` (through an index).
> - A **view** names a query so that everyone computes the same thing; a **transaction** is an all-or-nothing block; a **trigger** reacts automatically to an event.
> - **Never paste** user input into a query: use **parameters**.

> 📒 **Practice.** Workbook, chapter 3: application 3.9 (indexes and execution plans), exercise 3.14.


## 3.6 ➕ Going further: PostgreSQL, MySQL, SQL Server, Oracle

> 🧭 **Supplementary section.** The SQL you have learned is a **standardized** language, but every vendor has added its own habits. An analyst often changes company, project or data warehouse: this section gives you a map of the main differences, so that you know what to check before copying a query from one system to another.
>
> **Honesty.** Only SQLite (and DuckDB, an engine close to PostgreSQL) is installed on the machine that produced this book. **The PostgreSQL, MySQL, SQL Server and Oracle examples are therefore not run**, and flagged as such. We compared them with the vendors' documentation in January 2027; the details vary with the version, so **always check the documentation of your product.**

### 3.6.1 One standard, several dialects

The SQL language has been standardized since 1986 (by ANSI, then by ISO in 1987), and the standard has grown in stages (explicit joins, recursive queries, window functions, temporal types...). In practice, each system follows the standard **in its own way**: it never implements all of it, and it adds its own functions. What you have learned in this chapter (`SELECT … FROM … WHERE … GROUP BY`, joins, `CASE`, `COALESCE`, window functions, CTEs) works, **apart from a few details**, in all four systems; what differs is mostly everything that touches **dates**, **text**, **limiting rows** and **types**.

| System | Where you meet it | Features to know |
|----------|----------------|------------------------------|
| **PostgreSQL** | free database, very widely used for analysis and warehouses | close to the standard; rich types (dates, arrays, JSON); `ILIKE`; `DISTINCT ON`; `GENERATE_SERIES` |
| **MySQL** (and MariaDB) | websites, applications | window functions and CTEs only since version 8 (10.2 for MariaDB); no `FULL JOIN`; historically permissive behavior |
| **SQL Server** | companies using the Microsoft ecosystem | **T-SQL** dialect: `TOP n`, square brackets around names, `+` to concatenate, `GETDATE()`, `DATEADD` |
| **Oracle** | large companies, banks, insurers | `FETCH FIRST`, dummy table `DUAL` (optional since 23ai, now called 26ai), `NVL`, `SYSDATE`; an empty string is treated as `NULL` |
| **SQLite** | embedded applications, working files (this chapter) | flexible typing; no stored procedures; only one write at a time |

### 3.6.2 The correspondence table

Here are the differences an analyst meets most often, one row per need. Outside the SQLite column, they come from the **documentation**, not from a run: test them on your version.

| Need | SQLite | PostgreSQL | MySQL | SQL Server | Oracle |
|------------|----------------|----------------------|-----------------|------------------|----------------|
| Limit to n rows | `LIMIT n` | `LIMIT n` | `LIMIT n` | `SELECT TOP n …` | `FETCH FIRST n ROWS ONLY` |
| Concatenate text | `a \|\| b` | `a \|\| b` | `CONCAT(a, b)` | `a + b` or `CONCAT` (`\|\|` since 2025) | `a \|\| b` |
| Today's date | `date('now')` | `CURRENT_DATE` | `CURDATE()` | `CAST(GETDATE() AS date)` | `TRUNC(SYSDATE)` |
| Year of a date | `strftime('%Y', d)` (text) | `EXTRACT(YEAR FROM d)` | `YEAR(d)` | `YEAR(d)` | `EXTRACT(YEAR FROM d)` |
| First day of the month | `strftime('%Y-%m-01', d)` | `DATE_TRUNC('month', d)` | `DATE_FORMAT(d, '%Y-%m-01')` | `DATETRUNC(month, d)` (since 2022) | `TRUNC(d, 'MM')` |
| Add 7 days | `date(d, '+7 day')` | `d + INTERVAL '7 days'` | `DATE_ADD(d, INTERVAL 7 DAY)` | `DATEADD(day, 7, d)` | `d + 7` |
| Case-insensitive text | `LIKE` (ignores case for ASCII) | `ILIKE` | `LIKE` (by default; depends on the collation) | `LIKE` (depends on the collation) | `LOWER(a) LIKE …` (`LIKE` is case-sensitive) |
| Quoted name | `"name"` | `"name"` | `` `name` `` | `[name]` or `"name"` | `"name"` |
| `7 / 2` | `3` | `3` | `3.5` | `3` | `3.5` |
| `FULL JOIN` | yes (≥ 3.39) | yes | **no** | yes | yes |
| `JOIN … USING` | yes | yes | yes | **no** (write `ON`) | yes (without an alias in front of the column) |
| `EXCEPT` | yes | yes | yes (≥ 8.0.31) | yes | `MINUS` (`EXCEPT` since 21c) |
| Recursive CTE | `WITH RECURSIVE` | `WITH RECURSIVE` | `WITH RECURSIVE` | `WITH` alone | `WITH` alone |
| Series of numbers or dates | recursive CTE | `GENERATE_SERIES` | recursive CTE | recursive CTE (`GENERATE_SERIES` since 2022, numbers only) | `CONNECT BY LEVEL` |
| Column neither grouped nor aggregated | tolerated | refused (unless it depends on a declared primary key) | refused by default | refused | refused |

(The *collation* is the setting that decides how a database compares and sorts text.) Four points deserve a comment. **Integer division** first: the same `7 / 2` is 3 or 3.5 depending on the system, which is exactly the trap of section 3.1.9, with one more reason to **force the decimal type** (`7 / 2.0`) to be portable. Next, Oracle's **empty string**, which it treats as `NULL`: `promo_code = ''` is never true there, and the difference between "empty" and "missing" that we saw in 3.1.8 disappears. Then, in PostgreSQL, `DATE_TRUNC` and `d + INTERVAL '7 days'` return a **date with a time** (midnight), even when `d` is a plain date: add `::date` to get a date back. Finally, **subqueries in the `FROM`** (sections 3.2.7 and 3.3.3): SQLite and Oracle accept them without a name, but MySQL, SQL Server and PostgreSQL before version 16 require an alias after the parenthesis, `FROM (SELECT …) AS t`.

### 3.6.3 The same queries, elsewhere

Let us take two queries from this chapter and write them in other dialects. The **five most expensive items** (section 3.1.4):

```sql
-- SQL Server: not run
SELECT TOP 5 product_name, category, selling_price FROM products ORDER BY selling_price DESC;

-- Oracle: not run
SELECT product_name, category, selling_price FROM products ORDER BY selling_price DESC FETCH FIRST 5 ROWS ONLY;

-- MySQL and PostgreSQL: same as SQLite (LIMIT 5)
```

The **number of orders per month** (section 3.1.5), where the difference in the handling of dates shows:

```sql
-- PostgreSQL: not run
SELECT DATE_TRUNC('month', order_date) AS month, COUNT(*) AS order_count
FROM orders WHERE order_date >= DATE '2025-07-01' GROUP BY 1 ORDER BY 1;
```

In SQL Server, we would have to replace `DATE_TRUNC` with `DATEFROMPARTS(YEAR(order_date), MONTH(order_date), 1)` (or, since the 2022 version, with `DATETRUNC(month, order_date)`) and **repeat this expression** in the `GROUP BY`: this system does not accept the alias there, a consequence of the order of execution studied in 3.1.7 (the alias does not exist yet at the grouping step); PostgreSQL and MySQL, and Oracle since 23ai, accept it out of tolerance. Finally, the logic of a **left join that looks for what is missing** is written identically in all four systems: it is the portable core of the language.

### 3.6.4 DuckDB: a dialect close to PostgreSQL, that we can run

Since we do not have a PostgreSQL server at hand, we use **DuckDB** to show a few constructions of this dialect. DuckDB is an analytical engine that runs inside your session, like SQLite, but whose syntax is very close to that of PostgreSQL; it can read **CSV files directly**. Let us connect it to our files:

```python
import duckdb
DATA_DIR = os.environ["DATA"]
dk = duckdb.connect()
dk.sql(f"CREATE VIEW orders AS SELECT * FROM read_csv('{DATA_DIR}/orders.csv', header=true)")
dk.sql(f"CREATE VIEW products AS SELECT * FROM read_csv('{DATA_DIR}/products.csv')")
print(dk.sql("SELECT channel, COUNT(*) AS n FROM orders GROUP BY channel ORDER BY n DESC").df().to_string(index=False))
```
<!--output-->
```text
channel     n
   Shop 16975
Website 15463
 Social  3957
```

The count by channel is identical to the one obtained with SQLite (16,975, 15,463 and 3,957 orders): the **same result**, from another engine, and from the original files rather than the database. One more check. Let us look at three functions of the PostgreSQL dialect: `DATE_TRUNC` (start of a period), `ILIKE` (case-insensitive search) and `GENERATE_SERIES` (a series of dates).

```python
print(dk.sql("SELECT date_trunc('month', order_date) AS month, COUNT(*) AS n FROM orders WHERE order_date >= DATE '2025-11-01' GROUP BY 1 ORDER BY 1").df().to_string(index=False))
print(dk.sql("SELECT product_name, selling_price FROM products WHERE product_name ILIKE 'candle%' ORDER BY selling_price LIMIT 3").df().to_string(index=False))
print(dk.sql("SELECT * FROM generate_series(DATE '2025-01-01', DATE '2025-01-03', INTERVAL 1 DAY) AS t(day)").df().to_string(index=False))
```
<!--output-->
```text
     month    n
2025-11-01 1509
2025-12-01 1853
          product_name  selling_price
         Candle nordic           16.9
Candle scented compact           27.9
         Candle nordic           28.9
       day
2025-01-01
2025-01-02
2025-01-03
```

`DATE_TRUNC('month', …)` brings each date back to the first day of its month (we find again 1,509 orders in November and 1,853 in December); `ILIKE` finds the candles **whatever the case** (whereas `LIKE 'candle%'`, without the capital letter, would find nothing in PostgreSQL or in DuckDB); `GENERATE_SERIES` produces in one line the calendar we built with a recursive CTE in 3.4.5. DuckDB even offers shortcuts that PostgreSQL does not have, such as `QUALIFY`, which filters on the result of a window function without going through an outer query:

```python
print(dk.sql("""SELECT category, product_name, selling_price FROM products
                QUALIFY ROW_NUMBER() OVER (PARTITION BY category ORDER BY selling_price DESC) = 1
                ORDER BY category""").df().to_string(index=False))
print(dk.sql("SELECT 7 / 2 AS division, 7 // 2 AS integer_division").df().to_string(index=False))
```
<!--output-->
```text
  category      product_name  selling_price
      Bath Herbal tea nordic           68.9
  Cookware   Saucepan nordic           57.9
     Décor      Clock nordic           96.9
    Garden Deck chair nordic          152.9
      Home       Lamp modern          126.9
Stationery Pencil case matte           21.9
 division  integer_division
      3.5                 3
```

The first result gives the most expensive product of each category again, as in 3.5.1 but in **a single query** without a subquery. The second illustrates the difference in division: DuckDB returns **3.5** for `7 / 2` (it reserves `//` for integer division), whereas SQLite returns 3. One SQL text, two results: exactly the kind of trap this chapter protects you from.

### 3.6.5 Writing portable SQL

If your query has to run on several systems, or if you will be changing databases within a year, a few rules limit the damage:

- **Stay in the core of the language**: `CASE`, `COALESCE`, `CAST`, explicit joins, `GROUP BY`, CTEs, window functions. These constructions are everywhere.
- **Isolate the dialect functions** (dates, text) in **a single step** (a CTE or a view): the day you change systems, you correct only one place.
- **Force the types**: `CAST(x AS DECIMAL(12, 2))`, `100.0 * a / b`, so that divisions give the same result everywhere.
- **Write dates in ISO format** `YYYY-MM-DD`, the least ambiguous one, with the `DATE` keyword where it exists (PostgreSQL, MySQL, Oracle); SQL Server does not have it: write `CAST('2025-07-01' AS date)`.
- **Test on the target system** with a known dataset, then compare the totals with those of the old system before trusting the result.

> ✅ **Key takeaways.**
> - SQL is a standard, but each product has its own dialect; the differences mostly concern **dates**, **text**, **limiting the number of rows** (`LIMIT`, `TOP`, `FETCH FIRST`) and **types** (division!).
> - The core (joins, aggregates, `CASE`, CTEs, window functions) is portable; isolate the rest.
> - **This chapter ran only SQLite and DuckDB**: the PostgreSQL, MySQL, SQL Server and Oracle examples are to be **checked in the documentation** of your version.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.13 (translating queries from one dialect to another).


## Chapter 3 summary

You can now:

- **read a relational database**: tables, grain (what one row stands for), primary and foreign keys, types, and why a well-designed database **declares** its keys;
- **query a table** with `SELECT`, `WHERE` (comparisons, `IN`, `LIKE`, `BETWEEN`, precedence of `AND` and `OR`), `ORDER BY`, `LIMIT` and `DISTINCT`, and compute columns with `CASE` and date functions;
- **aggregate** with `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `GROUP BY` and `HAVING`, knowing the **logical order of execution** (`FROM`, `WHERE`, `GROUP BY`, `HAVING`, `SELECT`, `ORDER BY`, `LIMIT`) and the golden rule of grouping;
- **handle missing values** (`NULL`, three-valued logic, `COALESCE`, `NULLIF`) and avoid four silent traps: integer division, the average of averages, `BETWEEN` on timestamps, `LIMIT` without `ORDER BY`;
- **join tables** (`INNER`, `LEFT`, `FULL`, `CROSS`, self-join), write an **anti-join** to find what is missing, put a filter in the right place (`ON` or `WHERE`), join on a composite key, and **stack or compare sets** (`UNION ALL`, `INTERSECT`, `EXCEPT`);
- **spot the multiplication of rows** after a one-to-many join and avoid it (aggregate before joining, count distinct elements, apply the three-count test);
- **compute without losing the detail** with window functions: shares, rankings (`ROW_NUMBER`, `RANK`, `DENSE_RANK`), comparisons with the previous row (`LAG`, `LEAD`), running totals, moving averages, slices (`NTILE`);
- **structure a complex query** as named CTEs, with a six-step method (question, grain, sources, joins, filters and aggregates, check), build a calendar with a recursive CTE, and **check a result with a second tool**;
- (optionally) **use subqueries, indexes, views, transactions and triggers**, read an execution plan, protect yourself from SQL injection, and **find your way among the dialects** of PostgreSQL, MySQL, SQL Server and Oracle.

The chapter has put numbers on the questions the owner asked in passing in the hallway. They all come from queries really run on the shop's database:

| Question | Measured result |
|---|---|
| What was our revenue in 2025? | \$1,324,764 (found by four routes: sum by category, running total of a window, CTE, pandas) |
| How much do our ten best customers weigh? | \$24,886, or **1.88%** of 2025 revenue |
| Is the customer base concentrated? | the 10% of customers who spend the most: 32.9% of revenue; the top 20%: 51.9% |
| How many customers have never ordered? | 1,194 out of 6,000 (one in five) |
| Loyalty in 2025 | 3,133 loyal customers, 742 new, 931 lost (no order in 2025) |
| What is the typical gap between two orders of a customer? | 86.4 days on average, over all the gaps |
| Where do returns come from? (2025) | website: 8.8% of lines; shop: 3.3% |
| When do we sell the most? | December (+27.8% on November); Saturdays |
| What does a badly written join cost? | the advertising budget of \$75,995 becomes \$2,991,731 after a join on the date: nearly **forty times** too much |

The common thread of the chapter fits in one sentence: **a query is a precise description of the table we want, and precision starts with the grain**. Most of the serious errors seen here (double counting, customers filtered out by mistake, averages of averages, missing days) are errors of grain: we thought we were counting orders, we were counting lines; we thought we were keeping all the customers, we were filtering them; we thought we were averaging orders, we were averaging averages. Before each query, write in one sentence what **one row of the result** will stand for; after each query, **check a total** by another route.

Chapter 4 takes up these same questions with two other languages for analysis, **Python (pandas)** and **R (tidyverse)**. You will find there, in another form, the filters, groupings, joins and windows of this chapter; SQL remains the tool of choice for **extracting and summarizing** data at the source, and pandas or R take over to **explore, model and draw**.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 (getting to know the database, sales by channel, best customers, order values and double counting, returns, monthly change, loyalty and cohorts, RFM segmentation, indexes and execution plans) and exercises 3.1 to 3.14, all with solutions.



---

# Chapter 4: Python and R for Analysis

> "A calculation you can redo in one click is worth more than a perfect calculation you will never redo."

One Monday morning, the owner stops you in the hallway:

> "Every Monday I want the same table: the week's sales by channel, compared with the same week last year. Until now, a colleague (who has since left the shop) rebuilt it by hand in a workbook. It took an hour, with a one-in-three chance of picking up the wrong row. Can you automate it?"

You already have two tools to answer with: the spreadsheet (chapter 2) and the SQL language (chapter 3). This chapter adds the third, the one that saves the most time when an analysis **repeats** or **grows**: a programming language designed for data. Analysts commonly use two of them: **Python**, with the **pandas** library, and **R**, with the set of packages called the **tidyverse**. We learn both side by side, on the same problem, and end up with the same numbers.

## The path through this chapter

- **4.1 pandas fundamentals**: a data table in Python (the *DataFrame*), how to read it, select from it, filter it, and add to it.
- **4.2 tidyverse fundamentals**: the same operations in R, with the `dplyr` verbs and the `|>` pipe.
- **4.3 Read, filter, group, reshape**: a messy register export put back in order, aggregates, joins, cross-tabulations, and finally the owner's **Monday table**.
- **4.4 Analysis notebooks**: a document that mixes text, code, and results, and the precautions that make it reproducible.
- **4.5 ➕ R: ggplot2 and Shiny**: the grammar of graphics and an interactive application.
- **4.6 ➕ Python: NumPy, polars, reports with Jupyter**: the computing engine under pandas, a faster alternative, and automatic reports.

> 🧭 **Core path.** Sections 4.1 to 4.4 are enough for the rest of the volume. Sections 4.5 and 4.6, marked ➕, widen the toolbox: read them when the need arises.

## Why a language, when Excel and SQL exist?

A spreadsheet is excellent for looking at data, trying out an idea, or producing a table that someone else will edit. SQL is excellent for querying **large volumes** stored in a database. A programming language brings three more things.

- **Effortless repetition.** A program is a written recipe: you run it again the following Monday, or on another file, without redoing the steps. A mistake corrected in the recipe is corrected for good.
- **Traceability.** The program **says** what was done, line by line: which file was read, which rows were dropped, which columns were computed. A colleague, or you in six months, can reread it and challenge it. A click in a menu leaves no trace.
- **Range.** Cleaning text, fitting a model, drawing a hundred charts, reading ten files at once: what is tedious in a spreadsheet takes a few lines.

The price is a first step up: you have to learn a syntax. This chapter makes that step as gentle as possible, by teaching only the part of the language that an analyst uses to **work with tables**. It does not replace a programming course, and does not try to.

## Python or R?

The question always comes up, and the honest answer is: **both do the job very well**, and the difference has more to do with the habits of the people around you than with what the languages can do.

| | Python (pandas) | R (tidyverse) |
|---|---|---|
| Origin | a general-purpose language that became a data language | a language designed by statisticians |
| Strengths | one language for analysis, automation, the web, and machine learning | statistics, charts (`ggplot2`), reports, very readable chains of steps |
| Syntax for working with a table | **methods** chained with dots: `table.query(...).groupby(...)` | **verbs** linked by a pipe: `filter(...)`, `group_by(...)`, `summarise(...)` |
| Where you will meet it | data teams, IT, industry | research, health, surveys, official statistics |

In an analyst job, you will meet both. Being able to read one while you write the other is a real advantage, and the concepts are the same: **select, filter, compute, group, join, reshape**. You will see that once you understand an operation in one language, you find it again in the other within minutes.

## How to read the code blocks in this chapter

Each idea is shown **twice**: a Python block (with pandas), then an R block (with the tidyverse). The two blocks answer the same question, and **their results agree**: this is the **cross-check**, an analyst's reflex that we practice throughout the volume. When two independent tools give the same number, you have a good reason to trust it; when they differ, you have found something to understand. So that this comparison is more than a claim, a hidden block really makes it, and the book prints the verdict: "identical to the pandas result: TRUE".

Here is a first illustration, before we go into detail: the 2025 revenue, computed by each language. Python reads two files, links them by order number, and adds up the year's amounts.


```python
lines = pd.read_csv("data/order_lines.csv")
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
sales = lines.merge(orders, on="order_id")
revenue_2025 = sales.loc[sales["order_date"].dt.year == 2025, "amount"].sum()
print(round(revenue_2025, 2))
```
<!--output-->
```text
1324763.72
```

R does the same thing, with a `|>` pipe that reads "and then": read the two files, link them, keep 2025, add up.

```r
sales <- read_csv("data/order_lines.csv", show_col_types = FALSE) |>
  left_join(read_csv("data/orders.csv", show_col_types = FALSE), by = "order_id")
revenue <- sales |> filter(year(order_date) == 2025) |> summarise(revenue = sum(amount)) |> pull(revenue)
cat(sprintf("%.2f", revenue), "\n")
```
<!--output-->
```text
1324763.72 
```


```text
identical to the pandas result: TRUE 
```

Both languages give the same revenue for 2025, to the cent. This small program already contains the essence of the chapter: read, link, filter, add up. What remains is to **understand each step** and to know how to chain them.

> 📦 **The data for this chapter.** They come from the shop, which is **simulated** (the data are fictional, generated with fixed seeds): `customers.csv` (6,000 customers), `products.csv` (120 products), `orders.csv` (36,395 orders from 2023 to 2025), `order_lines.csv` (one row per product ordered, with the quantity, the price, and the discount), `returns.csv`, `daily_activity.csv` (one row per day: orders, revenue, weather, promotion), and `register_export_raw.csv`, a **messy** cash register export that we will put back in order in 4.3. The files are in the `data/` folder; the full description is at the beginning of the volume.


## 4.1 pandas fundamentals

**pandas** is the Python library that works with tables: reading a file, sorting, filtering, computing new columns, grouping. This section covers its basic operations, one by one, on the shop's orders. It starts with a few words of Python, just enough to read the examples without getting lost.

### 4.1.1 Python in ten minutes

Python is a language in which you **give names to values** (*variables*), then compute with those names. The `=` sign is not a mathematical equality: it stores a value under a name. Everything after a `#` is a comment, which the computer ignores.

```python
price = 19.9                # a decimal number
quantity = 3                # a whole number
total = price * quantity
print(total)
print(round(total, 2))
```
<!--output-->
```text
59.699999999999996
59.7
```

The first result is surprising: the computer calculates in binary, and most decimal numbers cannot be written exactly in binary, hence a tiny residue. To **display** an amount, we round it with `round`. This detail explains why, throughout the chapter, our amounts are rounded to two decimals before they are displayed or compared.

Two structures come up all the time. A **list** holds items in order, between square brackets; you pick one by its position, **starting from zero**. A **dictionary** holds "key: value" pairs between curly braces; you look up a value by its key. A **function** is a recipe with a name: `def` defines it, `return` sends back the result, and the indentation (four spaces) marks off its body.

```python
channels = ["Shop", "Website", "Social"]
discounts = {"SALE": 0.20, "HELLO": 0.10, "LOYALTY": 0.05}

def discounted_price(price, code):
    return price * (1 - discounts.get(code, 0))     # no known code: discount 0

print(channels[0], len(channels), discounts["SALE"])
print(round(discounted_price(49.9, "LOYALTY"), 2), round(discounted_price(49.9, "NONE"), 2))
```
<!--output-->
```text
Shop 3 0.2
47.4 49.9
```

Finally, Python starts out knowing only a small part of what it can do: for the rest, you **import** libraries. The line `import pandas as pd` loads pandas and gives it the nickname `pd`, which everyone uses. Each function in the library is then called as `pd.function_name`.

> 🧭 **In practice.** You do not need to master any more Python than this for what follows: we mostly use pandas, and you learn its operations by practicing them. When an error message appears, read its **last line**: it almost always says what is wrong (a misspelled name, a missing parenthesis).

### 4.1.2 The DataFrame and the Series

In pandas, a table is called a **DataFrame**: rows (the observations), columns (the variables), and each column has **a single type**. A column taken on its own is a **Series**. Reading always follows the same pattern: `pd.read_csv("file.csv")` returns a DataFrame.

```python
orders = pd.read_csv("data/orders.csv")
print(orders.shape)
print(orders.head(3))
```
<!--output-->
```text
(36395, 7)
   order_id  order_date order_time  customer_id  channel  delivery_mode promo_code
0         1  2023-01-01      15:35         2637  Website  Home delivery        NaN
1         2  2023-01-01      16:32           96     Shop   Store pickup        NaN
2         3  2023-01-01      18:07         3490     Shop   Store pickup        NaN
```

`shape` gives the number of rows and columns; `head(3)` shows the first three rows (five if you give no argument). Always look at your data after reading them: this quick glance catches half of the problems. The **type** of each column is given by `dtypes`.

```python
print(orders.dtypes)
```
<!--output-->
```text
order_id         int64
order_date         str
order_time         str
customer_id      int64
channel            str
delivery_mode      str
promo_code         str
dtype: object
```

Numeric columns have type `int64` (whole numbers) or `float64` (decimals). Text has type `str`, since version 3 of pandas; in older versions you would see `object`, and code written for one almost always works with the other. Notice that `order_date` is read as **text**: pandas does not guess that these are dates. We are going to tell it.

### 4.1.3 Reading a file: the arguments that matter

`read_csv` accepts dozens of arguments. A handful is almost always enough.

| Argument | What it is for | Example |
|---|---|---|
| `sep` | the column separator | `sep=";"` (files made with European settings) |
| `decimal` | the decimal mark | `decimal=","` |
| `encoding` | how accented characters are encoded | `encoding="cp1252"` (old Windows files) |
| `parse_dates` | the columns to read as dates | `parse_dates=["order_date"]` |
| `dtype` | force a column's type | `dtype={"customer_id": "str"}` |
| `usecols`, `nrows` | read only some columns, or only the first rows | `usecols=["line_id", "amount"]`, `nrows=1000` |
| `na_values` | the texts to treat as "missing" | `na_values=["n/a", "-"]` |

So we give dates the right type as soon as we read them. Here is the code that loads all the tables we will need in this chapter.

```python
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
lines = pd.read_csv("data/order_lines.csv")
products = pd.read_csv("data/products.csv")
customers = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
returns = pd.read_csv("data/returns.csv", parse_dates=["return_date"])
days = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
print({name: len(t) for name, t in [("orders", orders), ("lines", lines), ("customers", customers), ("returns", returns)]})
print(orders["order_date"].dtype)
```
<!--output-->
```text
{'orders': 36395, 'lines': 83905, 'customers': 6000, 'returns': 5002}
datetime64[us]
```

The type shown for the date, `datetime64`, is the type for **dates and times**: we can now extract the year, the month, or the day of the week, or compare dates. A well-chosen type at reading time saves hours of work later.

> ⚠️ **Pitfall: an identifier is not a number.** A customer number or an order number is read as a whole number, but you do not add it up or average it: "the average customer number" makes no sense. When an identifier starts with zeros (`00123`), reading it as a whole number removes them: in that case, force `dtype="str"`. Section 5.1 will come back to this distinction between data types.

### 4.1.4 Selecting: columns, rows, cells

There are three ways to point to part of a table. **Square brackets** select **columns**: one name gives a Series, a list of names gives a DataFrame.

```python
channel = orders["channel"]                    # one column: a Series
extract = orders[["order_id", "channel"]]      # two columns: a DataFrame
print(type(channel).__name__, extract.shape)
```
<!--output-->
```text
Series (36395, 2)
```

`.loc` selects by **label** (the names of the rows and columns); `.iloc` selects by **position** (the rank, starting from zero). The two look alike but behave **differently** on one point: with `.loc`, the end bound is **included**; with `.iloc`, it is **excluded**.

```python
print(orders.loc[0:2, ["order_id", "channel"]])
print(orders.iloc[0:2, [0, 4]])
```
<!--output-->
```text
   order_id  channel
0         1  Website
1         2     Shop
2         3     Shop
   order_id  channel
0         1  Website
1         2     Shop
```

The first command returns three rows (labels 0, 1, and 2), the second returns two (positions 0 and 1). This is one of the most common sources of beginners' errors: when in doubt, count the rows you get.

### 4.1.5 Filtering: keeping the rows that meet a condition

Filtering means keeping the rows for which a condition is true. You write the condition as a calculation, which produces a column of true and false values, and you pass it between square brackets. To combine several conditions, use `&` (and), `|` (or), and `~` (not), **with parentheses around each condition** when you write them in a single expression.

How many orders were placed on the website in 2025 with the code `SALE`?

```python
is_website = orders["channel"] == "Website"
in_2025 = orders["order_date"].dt.year == 2025
with_sale = orders["promo_code"] == "SALE"
print(len(orders[is_website & in_2025 & with_sale]))
```
<!--output-->
```text
495
```

Three conditions, each with its own name, are easier to reread than one endless line. The `query` method lets you write the same filter as text, which is often more readable; `isin` tests whether a value belongs to a list; `between` tests whether it falls in an interval (bounds included).

```python
n_query = len(orders.query("channel == 'Website' and order_date >= '2025-01-01' and promo_code == 'SALE'"))
n_isin = orders["channel"].isin(["Shop", "Social"]).sum()
n_nov = orders["order_date"].between("2025-11-01", "2025-11-30").sum()
print(n_query, n_isin, n_nov)
```
<!--output-->
```text
495 20932 1509
```

We find the 495 orders of the first filter again (written another way), then 20,932 orders placed in the shop or on social media, and 1,509 orders in November 2025. Section 4.2 makes the same counts in R.

### 4.1.6 Computed columns and sorting

To create a column, you give it a name and a calculation on other columns, row by row. The `assign` method does this without changing the original table: it returns a **new** table. On the order lines, let us compute the amount before discount and the discount in dollars, then check that the file is consistent.

```python
l2 = lines.assign(
    gross=lambda d: d["quantity"] * d["unit_price"],
    discount_usd=lambda d: d["gross"] * d["discount_pct"] / 100,
)
print((l2["gross"] - l2["discount_usd"] - l2["amount"]).abs().max().round(2))
```
<!--output-->
```text
0.01
```

The notation `lambda d: …` reads "for a table `d`, compute …": it lets the second column use the first one, which has only just been created. The largest gap is no more than one cent (in fact half a cent, shown as `0.01` after rounding): `amount = quantity × price × (1 − discount)` holds for **every** row, up to the rounding of the amount to the cent. The file is consistent, and we can rely on `amount`.

To sort, use `sort_values` and specify the column and the direction. The five most expensive lines:

```python
print(l2.sort_values("amount", ascending=False).head(5)[["line_id", "quantity", "unit_price", "discount_pct", "amount"]])
```
<!--output-->
```text
       line_id  quantity  unit_price  discount_pct  amount
68711    68712         4      157.49             0  629.96
78316    78317         4      157.49             0  629.96
70637    70638         4      157.49             0  629.96
64160    64161         4      157.49             0  629.96
23327    23328         4      152.90             0  611.60
```

### 4.1.7 Missing values and counts

An empty cell is read as **`NaN`** ("not a number"), the pandas missing value. `isna()` detects it, and the sum of the true values gives the number of missing values per column.

```python
print(orders.isna().sum())
```
<!--output-->
```text
order_id             0
order_date           0
order_time           0
customer_id          0
channel              0
delivery_mode        0
promo_code       30652
dtype: int64
```

Only `promo_code` has missing values, for a **business** reason: an empty cell means "no promo code". It is not a lost piece of data. To count cleanly, we say so explicitly with `fillna`, then `value_counts` gives the frequency of each value; with `normalize=True`, it gives proportions.

```python
codes = orders["promo_code"].fillna("none")
print((codes.value_counts(normalize=True) * 100).round(1))
```
<!--output-->
```text
promo_code
none       84.2
SALE        8.3
LOYALTY     6.7
HELLO       0.9
Name: proportion, dtype: float64
```

> ⚠️ **Pitfall: `NaN` is equal to nothing, not even to itself.** `orders["promo_code"] == np.nan` returns only false values: to test for a missing value, always use `isna()` (or `notna()`). Also, most calculations (sum, mean) **ignore** `NaN`: a mean on a half-empty column is a mean over half of the rows, and nothing tells you so. Always ask how many values are missing **before** you calculate.

### 4.1.8 Method chaining

Each pandas method returns a table, to which you can apply the next method: so you can **chain** the steps, one per line, inside parentheses. The result reads from top to bottom like a recipe. For each channel, what share of the 2025 orders was placed with a promo code?

```python
promo_share = (
    orders
    .loc[orders["order_date"].dt.year == 2025]
    .assign(with_code=lambda d: d["promo_code"].notna())
    .groupby("channel")["with_code"].mean()
    .mul(100).round(1)
)
print(promo_share)
```
<!--output-->
```text
channel
Shop       15.1
Social     15.0
Website    15.8
Name: with_code, dtype: float64
```

The share is about 15% in all three channels: promo codes do not belong to any channel in particular. Each line of the program is a step: keep 2025, add a "has a code" indicator, group by channel, take the mean of the indicator (the mean of true and false values is the proportion of true ones), express it as a percentage. This is precisely the style that the tidyverse makes even more natural, as we will see in 4.2.

One last property is worth knowing: in pandas 3, an extract from a table always behaves as **an independent copy**. Changing the extract never touches the original table, which removes a whole class of errors that haunted earlier versions.

```python
extract = orders.loc[orders["channel"] == "Website"]      # no need for .copy() with pandas 3
extract["channel"] = "X"
print(orders["channel"].unique().tolist())
```
<!--output-->
```text
['Website', 'Shop', 'Social']
```

> ✅ **Key takeaways.** A pandas table is a *DataFrame*. You **read** it by specifying the separator, decimal mark, encoding, and date columns; you **select** with `[]`, `.loc` (labels, end included), and `.iloc` (positions, end excluded); you **filter** with conditions combined by `&`, `|`, `~`; you **compute** with `assign`; you **count** with `value_counts`; you **chain** the steps inside parentheses. A missing value is detected with `isna()`, never with `==`.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 and 4.2, exercises 4.1 to 4.5.


## 4.2 tidyverse fundamentals

The **tidyverse** is a set of R packages that share one philosophy: tidy tables (one row per observation, one column per variable) and simple **verbs**, which read like sentences and are linked by a **pipe**. This section repeats, in R, the operations of section 4.1, on the same data and with the same results.

### 4.2.1 R, packages, and the pipe

Like Python, R is a language in which you store values under names. Two differences stand out right away: assignment is written with an arrow `<-` (`x <- 5`), and positions **start at 1** (the first item of a list is number 1, not number 0). The basic structures are **vectors** (`c(...)`, whose elements can have names) and **functions**.

```r
channels <- c("Shop", "Website", "Social")
discounts <- c(SALE = 0.20, HELLO = 0.10, LOYALTY = 0.05)
discounted_price <- function(price, code) price * (1 - ifelse(code %in% names(discounts), discounts[code], 0))
cat(channels[1], length(channels), discounts["SALE"], "\n")
cat(round(discounted_price(49.9, "LOYALTY"), 2), round(discounted_price(49.9, "NONE"), 2), "\n")
```
<!--output-->
```text
Shop 3 0.2 
47.4 49.9 
```

We get exactly the values of the Python program in 4.1.1 (the `ifelse` function plays the part of `get` with a default value). For the rest, R comes with **packages** that you install once (`install.packages("tidyverse")`) and load in each session with `library`. The `tidyverse` package loads several at once: `readr` to read files, `dplyr` to work with tables, `tidyr` to reshape them, `ggplot2` for charts, `stringr` for text, `lubridate` for dates, `forcats` for categories.

```r
library(tidyverse)
orders <- read_csv("data/orders.csv", show_col_types = FALSE)
orders |> head(3)
```
<!--output-->
```text
# A tibble: 3 × 7
  order_id order_date order_time customer_id channel delivery_mode promo_code
     <dbl> <date>     <time>           <dbl> <chr>   <chr>         <chr>     
1        1 2023-01-01 15:35             2637 Website Home delivery <NA>      
2        2 2023-01-01 16:32               96 Shop    Store pickup  <NA>      
3        3 2023-01-01 18:07             3490 Shop    Store pickup  <NA>      
```

(This book does not reproduce the messages printed when packages load.) An R table is called a **tibble**: a data frame with a more readable display, which shows the type of each column under its name (`<dbl>` for a decimal number, `<chr>` for text, `<date>` for a date) and prints only what fits on the screen. Two remarks on this result. First, **`readr` recognizes dates in ISO format** (`2023-01-01`) as it reads them, whereas pandas needs `parse_dates`. Second, the row numbers of a tibble are only a display: the table has no "index" like the pandas one.

The **pipe** `|>` is R's central tool for analysis. It takes what is on its left and passes it as the first argument to the function on its right: `orders |> head(3)` is equivalent to `head(orders, 3)`. A chain of verbs then reads from top to bottom, **"and then"**: "take the orders, **and then** keep those of 2025, **and then** group by channel…".

### 4.2.2 Reading with readr

`read_csv` reads a file separated by commas; `read_csv2` reads a file made with European settings (semicolon separator, decimal comma). For finer control, the `locale` argument sets the decimal mark and the encoding, and `col_types` forces the column types. Let us load all the tables of the chapter, then take a look with `glimpse`, the equivalent of `dtypes` plus a few values.

```r
lines <- read_csv("data/order_lines.csv", show_col_types = FALSE)
products <- read_csv("data/products.csv", show_col_types = FALSE)
customers <- read_csv("data/customers.csv", show_col_types = FALSE)
returns <- read_csv("data/returns.csv", show_col_types = FALSE)
days <- read_csv("data/daily_activity.csv", show_col_types = FALSE)
cat(nrow(orders), nrow(lines), nrow(customers), nrow(returns), "\n")
glimpse(orders)
```
<!--output-->
```text
36395 83905 6000 5002 
Rows: 36,395
Columns: 7
$ order_id      <dbl> 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 2…
$ order_date    <date> 2023-01-01, 2023-01-01, 2023-01-01, 2023-01-01, 2023-01-01, 2023-01-01, 202…
$ order_time    <time> 15:35:00, 16:32:00, 18:07:00, 17:10:00, 12:00:00, 19:32:00, 18:10:00, 15:52…
$ customer_id   <dbl> 2637, 96, 3490, 743, 2931, 3017, 1418, 1038, 2689, 995, 3722, 4054, 495, 654…
$ channel       <chr> "Website", "Shop", "Shop", "Shop", "Shop", "Shop", "Shop", "Shop", "Website"…
$ delivery_mode <chr> "Home delivery", "Store pickup", "Store pickup", "Store pickup", "Store pick…
$ promo_code    <chr> NA, NA, NA, NA, NA, NA, "LOYALTY", NA, "LOYALTY", NA, NA, "SALE", NA, NA, NA…
```

The four row counts are the ones pandas gave in 4.1.3. The `glimpse` summary lists each column with its type and its first values: this is the "look at your data" reflex that comes before anything else.


```text
identical to the pandas result: TRUE 
```

### 4.2.3 The dplyr verbs

Five verbs cover most of the daily work on a table, plus `count` and `left_join`.

| Verb | Role | pandas equivalent |
|---|---|---|
| `select()` | choose columns | `df[["a", "b"]]` |
| `filter()` | keep rows | `df[condition]`, `df.query()` |
| `mutate()` | create or change columns | `df.assign()` |
| `arrange()` | sort | `df.sort_values()` |
| `summarise()` with `group_by()` | summarize, by group | `df.groupby().agg()` |
| `count()` | count the rows for each value | `df.value_counts()` |
| `left_join()` | link two tables | `df.merge(how="left")` |

Let us start with `filter`. Conditions separated by a comma must **all** be met (an "and"); `%in%` tests whether a value belongs to a vector, and `between` whether it falls in an interval. Here are the three counts of 4.1.5.

```r
n1 <- orders |> filter(channel == "Website", year(order_date) == 2025, promo_code == "SALE") |> nrow()
n2 <- orders |> filter(channel %in% c("Shop", "Social")) |> nrow()
n3 <- orders |> filter(between(order_date, as.Date("2025-11-01"), as.Date("2025-11-30"))) |> nrow()
cat(n1, n2, n3, "\n")
```
<!--output-->
```text
495 20932 1509 
```

```text
identical to the pandas result: TRUE 
```

Three numbers identical to those of pandas (495, 20,932, and 1,509). Note two differences in the writing. R knows that a missing value in a condition gives neither true nor false, and **drops** the row, while pandas treats `NaN == "SALE"` as false: the result is the same. And `mutate` lets a column use the one just created **immediately**, without the `lambda` notation of pandas.

```r
l2 <- lines |> mutate(gross = quantity * unit_price, discount_usd = gross * discount_pct / 100)
cat(round(max(abs(l2$gross - l2$discount_usd - l2$amount)), 2), "\n")
l2 |> arrange(desc(amount)) |> select(line_id, quantity, unit_price, discount_pct, amount) |> head(5)
```
<!--output-->
```text
0.01 
# A tibble: 5 × 5
  line_id quantity unit_price discount_pct amount
    <dbl>    <dbl>      <dbl>        <dbl>  <dbl>
1   64161        4       157.            0   630.
2   68712        4       157.            0   630.
3   70638        4       157.            0   630.
4   78317        4       157.            0   630.
5   10446        4       153.            0   612.
```

A descending sort is written `desc()`, and `select` chooses the columns to display. We find the amounts of 4.1.6 again, but not exactly the same lines: four lines are **tied** at \$629.96 and three at \$611.60, and each tool orders them in its own way, so there is nothing unique about fifth place. (The tibble displays only three significant digits, hence `157.` for 157.49: the **display** is rounded, not the value.) That leaves the pair `group_by` and `summarise`, which reproduces the grouping of 4.1.8: the share of 2025 orders placed with a promo code, by channel.

```r
promo_share_r <- orders |>
  filter(year(order_date) == 2025) |>
  group_by(channel) |>
  summarise(promo_share = round(100 * mean(!is.na(promo_code)), 1))
promo_share_r
```
<!--output-->
```text
# A tibble: 3 × 2
  channel promo_share
  <chr>         <dbl>
1 Shop           15.1
2 Social         15  
3 Website        15.8
```

```text
identical to the pandas result: TRUE 
```

The `!` means "not": `!is.na(promo_code)` is true when a code exists, and the mean of true and false values is the proportion of true ones, as in Python. Finally, the verb `count` counts the rows for each value; it is the short version of `group_by` followed by `summarise(n = n())`.

```r
orders |> count(channel, sort = TRUE)
```
<!--output-->
```text
# A tibble: 3 × 2
  channel     n
  <chr>   <int>
1 Shop    16975
2 Website 15463
3 Social   3957
```

### 4.2.4 Dates, text, and categories: lubridate, stringr, forcats

Three tidyverse packages make common operations on dates, text, and categories more pleasant. **lubridate** extracts the parts of a date (`year`, `month`, `isoweek`) and rounds a date down to the start of its month (`floor_date`). **stringr** works on text (`str_to_title`, `str_detect`, `str_replace`). **forcats** orders and groups categories (`fct_infreq` ranks them by frequency).

```r
orders |> mutate(month = floor_date(order_date, "month")) |> count(month) |> head(3)
str_to_title(c("ÉTAGÈRE RUSTIC", "rug nordic"))
levels(fct_infreq(orders$promo_code))
```
<!--output-->
```text
# A tibble: 3 × 2
  month          n
  <date>     <int>
1 2023-01-01   785
2 2023-02-01   642
3 2023-03-01   801
[1] "Étagère Rustic" "Rug Nordic"    
[1] "SALE"    "LOYALTY" "HELLO"  
```

The first result gives the number of orders in the first three months; the second restores capital initials (and handles accented letters correctly); the third lists the promo codes from the most to the least frequent. In Python, the same operations are `dt.to_period("M")`, `str.title()`, and `value_counts()`: the logic is the same, only the syntax differs.

### 4.2.5 pandas and tidyverse equivalents

Once you understand the logic, moving from one language to the other is a matter of translation. The following table serves as a cheat sheet.

| Operation | pandas (Python) | tidyverse (R) |
|---|---|---|
| Read a CSV | `pd.read_csv("f.csv")` | `read_csv("f.csv")` |
| See the structure | `df.dtypes`, `df.head()` | `glimpse(df)`, `head(df)` |
| Choose columns | `df[["a", "b"]]` | `select(df, a, b)` |
| Filter | `df[df["a"] > 3]`, `df.query("a > 3")` | `filter(df, a > 3)` |
| Create a column | `df.assign(c=lambda d: d.a * 2)` | `mutate(df, c = a * 2)` |
| Sort | `df.sort_values("a", ascending=False)` | `arrange(df, desc(a))` |
| Summarize by group | `df.groupby("g").agg(m=("a", "mean"))` | `group_by(df, g)` then `summarise(m = mean(a))` |
| Count | `df["g"].value_counts()` | `count(df, g)` |
| Join | `df.merge(t, on="k", how="left")` | `left_join(df, t, by = "k")` |
| Missing? | `df["a"].isna()` | `is.na(df$a)` |
| Wide to long | `df.melt(...)` | `pivot_longer(df, ...)` |
| Long to wide | `df.pivot_table(...)` | `pivot_wider(df, ...)` |

### 4.2.6 What surprises you when you switch from one to the other

Three differences cause most translation errors. The first, which we have already seen: Python counts positions **from zero**, R **from one**. The second: **assignment** is written `=` in Python and `<-` in R, where `=` is mostly used to name the arguments of a function; the **equality** test, on the other hand, is written `==` in both languages. The third is sneakier: the **default** treatment of missing values.

```python
x = pd.Series([1.0, 2.0, np.nan])
print(x.sum(), x.mean())
```
<!--output-->
```text
3.0 1.5
```

```r
x <- c(1, 2, NA)
sum(x); mean(x); mean(x, na.rm = TRUE)
```
<!--output-->
```text
[1] NA
[1] NA
[1] 1.5
```

Python (pandas) **ignores** missing values and returns 3 for the sum and 1.5 for the mean. R **propagates** the missing value: the sum of a vector that contains an `NA` is `NA`, so you have to write `na.rm = TRUE` to ignore it. Neither choice is wrong, but they lead to opposite bugs: in pandas, you forget that a calculation left out some rows; in R, you notice right away that an `NA` is lying around. The lesson applies everywhere: **always count your missing values before you calculate**.

> ✅ **Key takeaways.** The tidyverse organizes its verbs by function: `select` (columns), `filter` (rows), `mutate` (calculations), `arrange` (sorting), `group_by` + `summarise` (summaries), `count`, `left_join`; the `|>` pipe links them, like the dots of pandas method chaining. The results are those of pandas, only the syntax changes; the pitfalls are indexing (from 1) and missing values (propagated by default).

> 📒 **Practice.** Workbook, chapter 4: application 4.3, exercise 4.6.


## 4.3 Read, filter, group, reshape

The previous sections laid down the basic operations. This one puts them to work on an analyst's cases: putting a messy export back in order, summarizing by group, linking tables, changing the shape of a table, computing moving averages, and comparing weeks from one year to the next. It ends with the answer to the owner: **the Monday table**.

### 4.3.1 Reading a messy export

The file `register_export_raw.csv` is an export from the cash register of the physical shop for the week of November 3 to 9, 2025. The register was set up with European settings, and the file looks like what a lot of management software produces: made to be **read by a human**, not by a program. Before reading it with pandas, let us look at it as it is, line by line.

```python
with open("data/register_export_raw.csv", encoding="cp1252") as f:
    raw_lines = f.read().splitlines()
print("\n".join(raw_lines[:6]))
print("...")
print(raw_lines[-1])
```
<!--output-->
```text
Register export - Shop;;;;;;;
Period: 03/11/2025 to 09/11/2025;;;;;;;
;;;;;;;
Ticket no.;Date;Time;Item;Category;Qty;Unit price;Amount
T33133;03/11/2025;09:00;BOX RUSTIC;Home;2;52,43;104,86
T33137;03/11/2025;10:35;Rug nordic;Home;1;64,79;64,79
...
;;;;;;Total;11561,47
```

We can see five typical defects. Three **title** lines come before the column headers. The separator is the **semicolon**, and decimals are written with a **comma** (`52,43`). Dates are in **day/month/year** format: `03/11/2025` is November 3, not March 11. The last line is a **total**, which is not a sale. And, as we will see, the header **is repeated** in several places (the software prints it again on each "page"). A sixth defect is invisible: the file is encoded in `cp1252`, the old encoding of Windows files, and not in UTF-8. Read with the wrong encoding, it produces an error or garbled accents (here, those of `Décor`).

```python
try:
    pd.read_csv("data/register_export_raw.csv", sep=";")
except UnicodeDecodeError as e:
    print(type(e).__name__, "-", e.reason)
```
<!--output-->
```text
UnicodeDecodeError - invalid continuation byte
```

With the right arguments, the file can be read. We skip the three title lines with `skiprows=3`.

```python
raw = pd.read_csv("data/register_export_raw.csv", sep=";", encoding="cp1252", skiprows=3)
print(raw.shape)
print(raw["Qty"].dtype, raw["Amount"].dtype)
```
<!--output-->
```text
(285, 8)
str str
```

There are 285 rows, but the result is disappointing: even the quantity is read as **text**. The reason is that the column contains words (the repeated header line): a single non-numeric cell is enough for the whole column to be read as text. Prices and amounts also have their decimal comma, and the word "Total" has slipped into the price column. So we must remove these stray lines **before** converting. We keep the rows whose ticket number is filled in and is not the text "Ticket no.", then we convert the dates (in `%d/%m/%Y` format) and the numbers (replacing the decimal comma with a point).

```python
register = raw[raw["Ticket no."].notna() & (raw["Ticket no."] != "Ticket no.")].copy()
print(len(raw) - len(register), "rows removed:", raw["Ticket no."].isna().sum(), "total,", (raw["Ticket no."] == "Ticket no.").sum(), "repeated headers")
file_total = float(raw.iloc[-1]["Amount"].replace(",", "."))
register["Date"] = pd.to_datetime(register["Date"], format="%d/%m/%Y")
for col in ["Qty", "Unit price", "Amount"]:
    register[col] = pd.to_numeric(register[col].str.replace(",", "."))
print(register[["Date", "Qty", "Unit price", "Amount"]].dtypes)
```
<!--output-->
```text
5 rows removed: 1 total, 4 repeated headers
Date          datetime64[us]
Qty                    int64
Unit price           float64
Amount               float64
dtype: object
```

That leaves the **missing values**: eight rows have no amount. We can **rebuild** it (quantity × unit price), but before doing so, let us check that this calculation is legitimate and measure its effect by comparing it with the total that the file itself announces. This comparison is a reflex: **every transformation must be reconciled with a known figure**.

```python
print(register["Amount"].isna().sum())
missing = register[register["Amount"].isna()]
tickets = missing["Ticket no."].str[1:].astype(int)
print(orders.loc[orders["order_id"].isin(tickets), ["order_id", "promo_code"]].dropna())
print(missing.loc[missing["Ticket no."] == "T33353", ["Item", "Qty", "Unit price"]])
register["Amount"] = register["Amount"].fillna((register["Qty"] * register["Unit price"]).round(2))
print(round(register["Amount"].sum(), 2), file_total, round(register["Amount"].sum() - file_total, 2))
```
<!--output-->
```text
8
       order_id promo_code
33352     33353    LOYALTY
           Item  Qty  Unit price
205  Box rustic    1       52.43
11564.09 11561.47 2.62
```

The rebuilt total is \$11,564.09, and the file announces \$11,561.47: **a gap of \$2.62**. Where does it come from? A ticket's number is the order's number in our tables (ticket `T33353` is order 33353), which is how we were able to look up the promo codes. One of the eight tickets without an amount (number 33353) was paid with the code `LOYALTY`, which gives a 5% discount, and the calculation "quantity × price" ignores discounts. Five percent of \$52.43, the price of the line concerned, is \$2.62. The gap is explained to the cent: we **know** that the remaining 280 rows are reliable, and that the rebuilt total is too high by one discount that the register does not give us. In practice, we would keep the rebuilt values and document them (chapter 4 of Volume II deals with documenting transformations).

The last defect is the **text**. Some items are in capitals (`BOX RUSTIC`) and some categories in lowercase (`home`), which creates false duplicates: for pandas, `Home` and `home` are two categories.

```python
print(register["Category"].nunique(), register["Item"].nunique())
register["Category"] = register["Category"].str.capitalize()
register["Item"] = register["Item"].str.capitalize()
print(register["Category"].nunique(), register["Item"].nunique())
```
<!--output-->
```text
10 71
6 58
```

A consistent format brings the 10 apparent categories down to 6, which are the real ones, and the 71 apparent items down to 58. Let us do the same work in R. The `readr` package reads everything as text with `col_types = cols(.default = col_character())`, then `dmy` converts day-month-year dates and `parse_number` converts the numbers, with the decimal comma declared in `locale` (it describes **the file**, not your own computer's settings). The function `coalesce` replaces a missing value with another value, and `str_to_sentence` capitalizes the first letter.

```r
raw <- read_delim("data/register_export_raw.csv", delim = ";", skip = 3, col_types = cols(.default = col_character()),
                  locale = locale(encoding = "cp1252", decimal_mark = ","))
number <- function(x) parse_number(x, locale = locale(decimal_mark = ","))
register_r <- raw |>
  filter(!is.na(`Ticket no.`), `Ticket no.` != "Ticket no.") |>
  mutate(Date = dmy(Date), across(c(Qty, `Unit price`, Amount), number)) |>
  mutate(Amount = coalesce(Amount, round(Qty * `Unit price`, 2)),
         across(c(Category, Item), str_to_sentence))
cat(nrow(register_r), round(sum(register_r$Amount), 2), n_distinct(register_r$Category), n_distinct(register_r$Item), "\n")
```
<!--output-->
```text
280 11564.09 6 58 
```


```text
identical to the pandas result: TRUE 
```

Same number of rows (280), same total, same counts of categories and items. Notice how the R program, with its verbs, reads almost like the list of defects we have just gone through: that is the point of the "and then" style.

> 🧭 **In practice: the routine for an unfamiliar file.** (1) Look at the raw text before reading. (2) Read **everything as text** if you have any doubt about the types. (3) Remove the stray lines (titles, totals, repeated headers). (4) Convert types, dates, and numbers. (5) Handle the missing values, knowing why they are missing. (6) Standardize the text. (7) **Reconcile** with a known total. Volume II devotes a whole chapter to these tasks; remember from now on that each step must be written down in code, not done by hand.

### 4.3.2 Grouping: a question, a group, a calculation

Almost every analysis question comes down to: "how much, **by** what?" Grouping (*split-apply-combine*) cuts the table into groups, computes a summary in each one, then puts the results together. To get started, we need a **sales** table that links, row by row, the order (date, channel), the product (category, cost), and the amount. This is the job of a **join**, whose mechanism section 4.3.3 will explain in detail; let us take it for granted for now.

```python
sales = (lines.merge(orders, on="order_id")
              .merge(products[["product_id", "category", "purchase_cost"]], on="product_id", validate="m:1")
              .assign(year=lambda d: d["order_date"].dt.year))
summary = (sales.groupby("channel")
           .agg(revenue=("amount", "sum"), orders=("order_id", "nunique"), average_line=("amount", "mean"))
           .assign(average_order=lambda d: d["revenue"] / d["orders"]).round(1))
print(summary)
```
<!--output-->
```text
           revenue  orders  average_line  average_order
channel                                                
Shop     1712728.8   16975          43.5          100.9
Social    397741.7    3957          43.8          100.5
Website  1542686.8   15463          43.5           99.8
```

`groupby("channel")` splits by channel; `agg` computes **several** summaries at once, each with the name of its result column (`revenue=("amount", "sum")` reads "`revenue` is the sum of `amount`"). `nunique` counts **distinct** values: an order has several lines, so each order number must be counted once. This small table holds an important lesson: the owner asked for the "average order value", but the average **of what**? The average amount **of a line** is about \$43.50 in all three channels; the average amount **of an order** is about \$100. Both are correct, they answer two different questions, and mistaking one for the other leads to the wrong decision. Here the average order value is \$100.90 in the shop, \$100.50 on social media, and \$99.80 on the website: almost identical, despite very different revenues.

Grouping is also used to compute **shares**. The `transform` method returns, for each row, the result of the group it belongs to (here, the total revenue of the year): we can then compute each channel's share without losing the detail of the rows.

```python
revenue_year_channel = sales.groupby(["year", "channel"], as_index=False)["amount"].sum()
year_total = revenue_year_channel.groupby("year")["amount"].transform("sum")
revenue_year_channel["share_pct"] = (revenue_year_channel["amount"] / year_total * 100).round(1)
print(revenue_year_channel.pivot(index="year", columns="channel", values="share_pct"))
```
<!--output-->
```text
channel  Shop  Social  Website
year                          
2023     52.1    10.8     37.1
2024     46.9    10.8     42.2
2025     42.3    11.0     46.6
```

The table is easy to read: in 2023, the shop brings in 52.1% of revenue and the website 37.1%; in 2025, the website (46.6%) has overtaken the shop (42.3%), while social media stays stable, around 11%. The owner was asking whether the website is "taking customers away from the shop": the question is subtler than that (the shop's revenue fell from 2023 to 2024, then leveled off), but the underlying **trend** is there, and it comes from this first grouping. A falling share does not prove, though, that customers moved from one channel to another: for that, we would have to follow the customers themselves.

Here is the same work in R. `group_by` followed by `summarise` computes the summaries; `n_distinct` is the equivalent of `nunique`.

```r
sales_r <- lines |>
  left_join(orders, by = "order_id") |>
  left_join(select(products, product_id, category, purchase_cost), by = "product_id") |>
  mutate(year = year(order_date))
summary_r <- sales_r |> group_by(channel) |>
  summarise(revenue = sum(amount), orders = n_distinct(order_id), average_line = mean(amount)) |>
  mutate(average_order = revenue / orders, across(where(is.numeric), \(x) round(x, 1)))
summary_r
```
<!--output-->
```text
# A tibble: 3 × 5
  channel  revenue orders average_line average_order
  <chr>      <dbl>  <dbl>        <dbl>         <dbl>
1 Shop    1712729.  16975         43.5         101. 
2 Social   397742.   3957         43.8         100. 
3 Website 1542687.  15463         43.5          99.8
```


```text
identical to the pandas result: TRUE 
```

For the share by year, `mutate` applied to a **grouped** table plays the part of `transform`: the sum inside `mutate` is computed within each group.

```r
sales_r |> group_by(year, channel) |> summarise(revenue = sum(amount), .groups = "drop_last") |>
  mutate(share_pct = round(100 * revenue / sum(revenue), 1)) |> select(-revenue) |> pivot_wider(names_from = channel, values_from = share_pct)
```
<!--output-->
```text
# A tibble: 3 × 4
# Groups:   year [3]
   year  Shop Social Website
  <dbl> <dbl>  <dbl>   <dbl>
1  2023  52.1   10.8    37.1
2  2024  46.9   10.8    42.2
3  2025  42.3   11      46.6
```

The shares are those of pandas (and, here again, the display of a tibble is rounded: `101.` for an average order value of \$100.90 in the previous table, while the stored value really is 100.9). The result is printed with a note, "Groups: year": the table stayed **grouped** by year after `summarise`, which changes the behavior of the verbs that follow. The argument `.groups = "drop"` or the function `ungroup()` removes this grouping: it is a classic dplyr pitfall, which explains some surprising results when you forget to ungroup.

### 4.3.3 Joining: linking two tables with a key

A **join** links the rows of two tables that share a value, the **key**: the order number links `lines` to `orders`, the product number links `lines` to `products`. Three variants cover most cases.

| Join | Rows kept | pandas | dplyr |
|---|---|---|---|
| **left** | all the rows of the left table; the columns from the right are missing when there is no match | `how="left"` | `left_join` |
| **inner** | only the rows that have a match on both sides | `how="inner"` | `inner_join` |
| **full** | all the rows of both tables | `how="outer"` | `full_join` |

Without a `how` argument, `merge` makes an **inner** join: that is what we have done so far, without losing anything, because every line has its order and its product. The **left** join is the most useful: you start from the table you care about (the sales lines) and **add** information to it, without losing any rows. The main danger is **row multiplication**: if the key is not unique in the right table, each left row is duplicated as many times as it has matches, and all the totals are wrong **without any error appearing**. Let us simulate this by adding a duplicate of product number 1 to the product catalog.

```python
duplicated = pd.concat([products, products.head(1)])
print(len(lines.merge(products, on="product_id")), len(lines.merge(duplicated, on="product_id")))
try:
    lines.merge(duplicated, on="product_id", validate="m:1")
except Exception as e:
    print(type(e).__name__, "-", str(e).split(";")[0])
```
<!--output-->
```text
83905 85345
MergeError - Merge keys are not unique in right dataset
```

With the correct catalog, the join keeps the 83,905 rows; with the duplicate, it produces 85,345, which is 1,440 more: the number of order lines for product 1, **counted twice**. The revenue of this product would be doubled with no warning. The argument `validate="m:1"` ("many to one") tells pandas what we expect: several rows on the left for a single one on the right. If this is not the case, pandas **refuses** and raises an error. It is insurance that costs a few characters: get into the habit of writing it.

In dplyr, the equivalent argument is `relationship = "many-to-one"`.

```r
duplicated_r <- bind_rows(products, head(products, 1))
cat(nrow(suppressWarnings(left_join(lines, products, by = "product_id"))),
    nrow(suppressWarnings(left_join(lines, duplicated_r, by = "product_id"))), "\n")
tryCatch(left_join(lines, duplicated_r, by = "product_id", relationship = "many-to-one"),
         error = function(e) cat("error:", conditionMessage(e) |> str_split_1("\n") |> head(1), "\n"))
```
<!--output-->
```text
83905 85345 
error: Each row in `x` must match at most 1 row in `y`. 
```

Same numbers, same refusal. (By default, dplyr only gives a **warning** when it detects a "many-to-many" relationship; we have hidden it here, but in real life never ignore it.) Now let us use our joins. Two questions the owner has had for a long time: what is the **margin** by category, and what share of the lines is **returned**? We recognize a return by the presence of the line in `returns`.

```python
returned = lines[["line_id"]].assign(returned=lines["line_id"].isin(returns["line_id"]))
return_rate = (sales.merge(returned, on="line_id").groupby("category")["returned"].mean() * 100).round(1)
margin = sales.assign(margin=lambda d: d["amount"] - d["quantity"] * d["purchase_cost"]).groupby("category")[["margin", "amount"]].sum()
cat_table = pd.DataFrame({"return_rate_pct": return_rate, "margin_rate_pct": (margin["margin"] / margin["amount"] * 100).round(1)})
print(cat_table)
```
<!--output-->
```text
            return_rate_pct  margin_rate_pct
category                                    
Bath                    6.1             45.0
Cookware                6.1             46.9
Décor                   6.0             49.0
Garden                  6.2             47.5
Home                    5.9             47.4
Stationery              5.4             46.3
```

Return rates are almost identical from one category to another (between 5.4% and 6.2%), and the margin rate (margin divided by the selling price, see 1.5) ranges from 45.0% for bath products to 49.0% for décor. Be careful: this quick rate compares an amount with tax to a cost before tax, so it is flattering; the before-tax calculation of section 1.5 gives lower rates, but the same category comes first and the same one last. Here is the same calculation in R.

```r
returned_r <- lines |> mutate(returned = line_id %in% returns$line_id) |> select(line_id, returned)
cat_table_r <- sales_r |> left_join(returned_r, by = "line_id") |> group_by(category) |>
  summarise(return_rate_pct = round(100 * mean(returned), 1),
            margin_rate_pct = round(100 * sum(amount - quantity * purchase_cost) / sum(amount), 1))
cat_table_r
```
<!--output-->
```text
# A tibble: 6 × 3
  category   return_rate_pct margin_rate_pct
  <chr>                <dbl>           <dbl>
1 Bath                   6.1            45  
2 Cookware               6.1            46.9
3 Décor                  6              49  
4 Garden                 6.2            47.5
5 Home                   5.9            47.4
6 Stationery             5.4            46.3
```


```text
identical to the pandas result: TRUE 
```

The return rate, almost uniform **by category**, is anything but uniform **by channel**. Changing the grouping changes the story: this is what analysis is for.

```python
rate_by_channel = sales.merge(returned, on="line_id").groupby("channel")["returned"].mean().mul(100).round(1)
print(rate_by_channel.to_dict(), f"| refunded: ${returns['refund_amount'].sum():,.0f}")
```
<!--output-->
```text
{'Shop': 3.1, 'Social': 6.7, 'Website': 9.0} | refunded: $221,010
```

One line in 11 sold on the website is returned (9.0%), against one in 32 in the shop (3.1%) and 6.7% on social media. The total amount refunded over three years is \$221,010, or 6.05% of revenue: this is a first answer to the question "how much do returns cost us?" (the amount **refunded**; the full cost would also take into account the items put back on the shelf and the handling time), and a sign that the **channel**, much more than the category, is the lever to look into.

### 4.3.4 Reshaping: wide format and long format

The same table can be written in two ways. The **wide format** has one column per category value: a `Shop` column, a `Social` column, a `Website` column. It is the format for reading, that of a summary table. The **long format** has one row per observation: one row per (year, channel) pair, with a `channel` column and a `revenue` column. It is the format for computing, the one that charts, models, and groupings prefer.


![The same table in wide format (left) and in long format (right): the column names `Shop`, `Social`, `Website` become values of a `channel` column. Revenue in thousands of dollars.](figures/ch04-wide-long.png)

Two operations take you from one to the other: **pivoting** to wide (`pivot_table` in pandas, `pivot_wider` in tidyr) and **unpivoting** to long (`melt` in pandas, `pivot_longer` in tidyr).

```python
wide = revenue_year_channel.pivot_table(index="year", columns="channel", values="amount", aggfunc="sum").round(0)
long = wide.reset_index().melt(id_vars="year", var_name="channel", value_name="revenue")
print(wide)
print(long.head(4))
```
<!--output-->
```text
channel      Shop    Social   Website
year                                 
2023     593612.0  122880.0  422440.0
2024     558143.0  128787.0  502531.0
2025     560974.0  146074.0  617715.0
   year channel   revenue
0  2023    Shop  593612.0
1  2024    Shop  558143.0
2  2025    Shop  560974.0
3  2023  Social  122880.0
```

The first result is the summary table you would put in a report; the second is the same information, arranged so that a chart or a calculation can use it (one column for the axis, one for the color, one for the value). The same round trip in R:

```r
wide_r <- sales_r |> group_by(year, channel) |> summarise(revenue = round(sum(amount)), .groups = "drop") |>
  pivot_wider(names_from = channel, values_from = revenue)
long_r <- wide_r |> pivot_longer(-year, names_to = "channel", values_to = "revenue")
wide_r
head(long_r, 3)
```
<!--output-->
```text
# A tibble: 3 × 4
   year   Shop Social Website
  <dbl>  <dbl>  <dbl>   <dbl>
1  2023 593612 122880  422440
2  2024 558143 128787  502531
3  2025 560974 146074  617715
# A tibble: 3 × 3
   year channel revenue
  <dbl> <chr>     <dbl>
1  2023 Shop     593612
2  2023 Social   122880
3  2023 Website  422440
```

> 💡 **Intuition.** If the column headers are **values** (channels, months, years), the table is wide; if they are **names of variables** (the channel, the month, the amount), it is long. A chart almost always wants a long table; a human reader almost always prefers a wide one.

### 4.3.5 Moving windows and comparisons over time

A daily figure is noisy: a rainy Saturday, a sale day. To see the trend, we **smooth** it with a **moving average**: for each day, the average of the last seven days. In pandas, `rolling(7).mean()` computes it; with `center=True`, the window is centered on the day instead of ending on that day.

```python
days = days.assign(revenue_7d=days["revenue"].rolling(7).mean(),
                   revenue_7d_centered=days["revenue"].rolling(7, center=True).mean())
print(days.iloc[5:9][["revenue", "revenue_7d", "revenue_7d_centered"]].round(0).assign(date=days["date"].dt.date))
print(pd.Timestamp("2025-12-31").isocalendar())
```
<!--output-->
```text
   revenue  revenue_7d  revenue_7d_centered        date
5   2691.0         NaN               2431.0  2023-01-06
6   2391.0      2027.0               2328.0  2023-01-07
7   1732.0      2162.0               2169.0  2023-01-08
8   3091.0      2431.0               2172.0  2023-01-09
datetime.IsoCalendarDate(year=2026, week=1, weekday=3)
```

The first six days have **no** moving average: it takes seven days of history to compute one (hence the `NaN` on January 6). The centered version exists from the fourth day on, but it needs three days of **future**, which rules it out for forecasting. On January 7, 2023, the day's revenue was \$2,391, while the average of the last seven days was \$2,027: smoothing changes the reading.

To compare a week with the same week last year, we need a definition of "week". We use the **ISO week**: it starts on Monday and belongs to the year that contains its Thursday. The consequence is surprising: **December 31, 2025** belongs to **week 1 of 2026**. For this reason, a year-over-year comparison must use **the ISO year** (and not the calendar year); otherwise the first and last days of the year would be filed in the wrong week. Let us compute revenue by ISO week and by channel.

```python
iso = sales["order_date"].dt.isocalendar()
sales = sales.assign(iso_year=iso["year"].astype(int), week=iso["week"].astype(int))
weekly = sales.groupby(["iso_year", "week", "channel"], as_index=False)["amount"].sum()
print(weekly[(weekly["week"] == 45) & (weekly["iso_year"] >= 2024)])
```
<!--output-->
```text
     iso_year  week  channel    amount
290      2024    45     Shop  12783.90
291      2024    45   Social   2856.28
292      2024    45  Website  12089.19
446      2025    45     Shop  11561.47
447      2025    45   Social   4581.86
448      2025    45  Website  14096.67
```

Two rows per channel for week 45: the one for 2024 and the one for 2025. We have the ingredients of the Monday table.

> ⚠️ **Pitfall: shifting by 52 weeks.** For "the same week last year", you could shift the weekly series by 52 rows. But some ISO years have **53** weeks: the shift then drifts by one week. Joining on the pair (ISO year minus one, week number), as we are about to do, is safer. A week 53 (there is one in 2026) will simply have no counterpart in the previous year: you will have to say so, not invent a figure.

### 4.3.6 The Monday table

We can now answer the owner. We write a **function** that takes a week number and a year, and returns the table: sales by channel for that week, for the same week a year earlier, and the percentage change. A function is a reusable recipe: it is what takes us from a **one-off** calculation to **automation**.

```python
def monday_table(week, year):
    cur = weekly[(weekly.iso_year == year) & (weekly.week == week)].set_index("channel")["amount"]
    pre = weekly[(weekly.iso_year == year - 1) & (weekly.week == week)].set_index("channel")["amount"]
    t = pd.DataFrame({"this_week": cur, "same_week_last_year": pre})
    t.loc["Total"] = t.sum()
    t["change_pct"] = (t["this_week"] / t["same_week_last_year"] - 1) * 100
    return t.round(1)

monday = monday_table(45, 2025)
print(monday)
```
<!--output-->
```text
         this_week  same_week_last_year  change_pct
channel                                            
Shop       11561.5              12783.9        -9.6
Social      4581.9               2856.3        60.4
Website    14096.7              12089.2        16.6
Total      30240.0              27729.4         9.1
```

The week of November 3 to 9, 2025 brought in \$30,240.00 in total, against \$27,729.40 for the corresponding week of 2024: **+9.1%**. But the total hides opposite movements: the shop is down 9.6% (\$11,561.50 against \$12,783.90), the website is up 16.6%, and social media is up 60.4%. This last figure is impressive, but it starts from a **small base** (\$2,856.30 last year): an extra \$1,725.60 is enough, which means 14 more orders (39 against 25). An analyst never delivers a percentage without the amount behind it. Let us write the same function in R.

```r
weekly_r <- sales_r |> mutate(iso_year = isoyear(order_date), week = isoweek(order_date)) |>
  group_by(iso_year, week, channel) |> summarise(amount = sum(amount), .groups = "drop")
weekly_r <- bind_rows(weekly_r, weekly_r |> group_by(iso_year, week) |> summarise(amount = sum(amount), channel = "Total", .groups = "drop"))
monday_table_r <- function(w, y) {
  weekly_r |> filter(week == w, iso_year %in% c(y, y - 1)) |>
    mutate(period = if_else(iso_year == y, "this_week", "same_week_last_year")) |>
    select(channel, period, amount) |> pivot_wider(names_from = period, values_from = amount) |>
    relocate(this_week, .after = channel) |>
    mutate(change_pct = (this_week / same_week_last_year - 1) * 100, across(where(is.numeric), \(x) round(x, 1)))
}
monday_r <- monday_table_r(45, 2025)
monday_r
```
<!--output-->
```text
# A tibble: 4 × 4
  channel this_week same_week_last_year change_pct
  <chr>       <dbl>               <dbl>      <dbl>
1 Shop       11562.              12784.       -9.6
2 Social      4582.               2856.       60.4
3 Website    14097.              12089.       16.6
4 Total      30240               27729.        9.1
```


```text
identical to the pandas result: TRUE 
```

Both languages produce the same table. One last cross-check, of a different kind: the shop's revenue in week 45 of 2025 is **\$11,561.47** in the `weekly` table, and this is **exactly** the total announced by the register export of section 4.3.1. The messy file, put back in order step by step, and the data in the database tell the same story: the figures are reliable.


![Total weekly revenue (in thousands of dollars) by ISO week, 2025 against 2024. The orange dot is week 45, the one in the Monday table.](figures/ch04-weeks.png)

It remains to "automate": to make the function able to produce, on its own, the table for the **week that has just ended**. From today's date, `isocalendar()` gives the year and the number of the ISO week; we go back one week to get the **completed** week, then we call the function. The whole program fits in a script file, which the computer runs by itself every Monday morning thanks to a task scheduler (`cron` on Linux, Task Scheduler on Windows).

```bash
# crontab: every Monday at 7 a.m., run the script that writes the table to the shared folder
0 7 * * 1  cd /path/to/the/project && python monday_table.py
```

> ✅ **Key takeaways.** You read an unfamiliar file in three steps: **look**, **read with the right arguments**, **clean**; and every transformation is **reconciled** with a known figure. Grouping means answering "how much, **by** what?": `groupby` + `agg` (pandas), `group_by` + `summarise` (dplyr), `transform` or `mutate` for shares. A left join **adds** information; check with `validate` / `relationship` that it does not **multiply** the rows. The wide format is for reading, the long format is for computing. To compare weeks, use **ISO weeks** and the **ISO year**, and never deliver a percentage without the amount behind it.

> 📒 **Practice.** Workbook, chapter 4: applications 4.4 to 4.7, exercises 4.7 to 4.10 and 4.12.


## 4.4 Analysis notebooks

So far, we have written pieces of programs. Now we need to **put them somewhere**, with their explanation and their results, so that a colleague (or you in six months) can reread them, run them again, and get the same number. The most widespread tool for this is the **notebook**. This section explains how it works, its main pitfall, and the habits that make a notebook reliable.

### 4.4.1 What is a notebook?

A **notebook** is a document made of a series of **cells**. A **text** cell (in Markdown) holds an explanation, a heading, a conclusion. A **code** cell holds a few lines of a program; when you run it, its **result** (a number, a table, a chart) appears just below and is kept in the document. Together, the cells tell a story: question, method, result, comment. The **Jupyter** notebook is the standard format for Python (it can also run R); **R Markdown** and **Quarto** are the equivalents on the R side, with text documents that are "knitted" into a report (we will see them in 4.4.4).

Behind a Jupyter notebook there is a **kernel**: a Python program that stays on and **keeps the variables in memory** from one cell to the next. This is what makes the tool so pleasant for exploring (you load the data once and query them ten times); it is also the source of its main pitfall.

### 4.4.2 The hidden state pitfall

The kernel remembers what you ran, **in the order in which you ran it**, not in the order in which the cells are written. Nothing stops you from running cell 5, then cell 2, then editing cell 3 without running it again. In the end, the screen shows results that no longer match the code on display: this is called **hidden state**. The notebook seems to work, but a colleague who runs it from top to bottom gets another result, or an error.

To show this without exaggerating, let us build notebooks **with a program** and really run them in a fresh kernel, with the libraries `nbformat` (which builds the file) and `nbclient` (which runs it). A helper function does this work; it takes a list of cells and returns the executed notebook.

```python
cells = [
    ("md", "# Revenue 2025"),
    ("code", "import pandas as pd\nl = pd.read_csv('data/order_lines.csv')\no = pd.read_csv('data/orders.csv', parse_dates=['order_date'])"),
    ("code", "s = l.merge(o, on='order_id')\nrevenue = s.loc[s['order_date'].dt.year == 2025, 'amount'].sum()"),
    ("code", "print(round(revenue, 2))"),
]
nb, error = T.run_notebook(cells, os.getcwd())
print(T.text_outputs(nb)[-1], error)
```
<!--output-->
```text
1324763.72 None
```

Run **from top to bottom** in a fresh kernel, the notebook gives the 2025 revenue we computed at the start of the chapter, to the cent: this is the basic reproducibility test. Now let us see what the order of execution does. Three cells: A sets a 10% discount, B computes the price after discount, C changes the discount to 20%.

```python
A, B, C = ("code", "discount = 0.10"), ("code", "print(round(100 * (1 - discount), 2))"), ("code", "discount = 0.20")
nb1, _ = T.run_notebook([A, B, C], os.getcwd())
nb2, _ = T.run_notebook([A, C, B], os.getcwd())
print("order A, B, C:", T.text_outputs(nb1)[1], "| order A, C, B:", T.text_outputs(nb2)[2])
```
<!--output-->
```text
order A, B, C: 90.0 | order A, C, B: 80.0
```

Same code, two orders of execution, two results: 90 and 80. If you ran C before B without thinking about it, the screen shows 80, while the document, read again from top to bottom, gives 90. Another common scenario is the **vanished variable**: you delete the cell that defined it, but the kernel keeps it in memory, and everything keeps working… until the day someone else opens the file.

```python
nb3, error = T.run_notebook([("code", "print(tax_rate)"), ("code", "tax_rate = 0.2")], os.getcwd())
print(error)
```
<!--output-->
```text
NameError: name 'tax_rate' is not defined
```

> ⚠️ **Pitfall: a notebook is reproducible only if it runs from top to bottom, in a fresh kernel.** This is the only test that counts. Before you share or use a notebook, always choose **"Restart Kernel and Run All Cells"** (its name in JupyterLab). If an error appears, or if a number changes, some hidden state was concealing a defect from you.

### 4.4.3 The habits of a reliable notebook

A few simple rules prevent most of the trouble. They apply to scripts too, but a notebook is more flexible, so you have to impose them on yourself.

| Do | Avoid |
|---|---|
| **One question per notebook**, stated at the top, with the conclusion written in plain words | A catch-all notebook where three years of explorations have piled up |
| Data as **input** (a relative path, `data/sales.csv`) and results as **output** (a file that is written) | An absolute path that exists only on your computer (`C:\Users\...`) |
| **Import** all the libraries and read all the data **at the top** | An `import` hidden in the middle, which crashes for anyone who does not have the library |
| Fix the random **seeds** and note the library **versions** | A result that changes with every run, and nobody knows why |
| Move **reusable** functions to a `.py` file that the notebook imports | Copying and pasting the same function into ten notebooks |
| **No secrets** in a notebook (password, access key): use environment variables | A password typed in a cell, then shared by email |
| **Clear the outputs** before sharing if they contain sensitive data | Sending a notebook whose outputs show customers' names |

One last practical point: under the hood, a notebook is a JSON file, a mixture of code and results. Two versions of the same notebook are **hard to compare** with a version control tool such as Git. A good practice is to archive only the version with its outputs cleared, or to use a tool that keeps the notebook in sync with a text script (for example Jupytext, not installed here: check what your environment offers).

### 4.4.4 R Markdown and Quarto: writing the report like a program

On the R side, the tradition is different: you write a **text document** (Markdown) in which you insert pieces of R code, and a program (`knitr`, or Quarto, which generalizes it) **runs** the document and produces the final report: the code is executed, and its results are included. Launched with RStudio's *Knit* button or with the command `quarto render`, the document is run from top to bottom in a fresh session: the hidden state pitfall disappears. Here is what such a document looks like (the text between braces, `{r}`, opens a block of R code):

    ---
    title: "Sales 2025"
    ---
    Revenue in 2025 was $`r sprintf("%.2f", revenue)`.

    ```{r}
    sales |> filter(year(order_date) == 2025) |> count(channel)
    ```

(A first block, left out here, reads the data and computes `revenue`; `sprintf` keeps R from writing this large number in scientific notation.) We can have `knitr` produce such a report. The next block builds the document in a temporary folder, has it "knitted", and shows us the resulting text.


```text
Revenue in 2025 was $1324763.72.
## # A tibble: 3 × 2
##   channel     n
##   <chr>   <int>
## 1 Shop    12611
## 2 Social   3288
## 3 Website 13928
```

The text has become a report (we show only the useful lines: the formatting of the code and tables has been removed): the opening sentence contains the **computed** revenue, \$1,324,763.72, and the table of 2025 order **lines** by channel is the one the code produces (12,611 lines in the shop, 3,288 on social media, 13,928 on the website; `count` counts the rows of the table, and an order has several). If the data change, just run it again: the report updates itself, without copying a single number. This is the most complete form of **reproducibility**: the report **is** the program. **Quarto** (`quarto render report.qmd`) offers the same principle for Python, R, and other languages, with HTML, PDF, or Word output; it is not installed on the machine that produced this book, so the command is not run here.

```bash
quarto render report.qmd --to html      # not run here: Quarto is not installed
```

### 4.4.5 When should you leave the notebook?

The notebook is the right tool to **explore** an analysis and to **tell its story**. It is not as good for **automating**: a task that must run every Monday with nobody in front of the screen is better written as a **script** (a `.py` or `.R` file) called by a scheduler, as in 4.3.6. The classic approach: explore in a notebook, **extract** the stable parts into functions (a code file), then keep the notebook for the narrative. This separation avoids both traps: the unreadable script and the fragile notebook.

> ✅ **Key takeaways.** A notebook mixes text, code, and results; its kernel keeps the variables **in the order of execution**, not in the order of writing: this is **hidden state**. The only reliability test is **"restart and run all"**. A good notebook answers **one** question, reads its input data through a relative path, contains no secrets, and moves its reusable functions out. On the R side, R Markdown and Quarto run the document **from top to bottom** and make the report the program itself.

> 📒 **Practice.** Workbook, chapter 4: application 4.8, exercise 4.11.


## 4.5 ➕ R: ggplot2 and Shiny

> 🧭 **Supplementary section.** It presents the two R packages that have earned the language its reputation for communication: **ggplot2** for charts and **Shiny** for interactive applications. Nothing here is needed for the rest of the volume. Volume IV of this series is devoted to visualization and communication; this section gives a foretaste on the R side.

### 4.5.1 The grammar of graphics

`ggplot2` rests on one idea: a chart is not a "type" to pick from a menu (histogram, line, pie), it is an **assembly of layers**, described with the same building blocks every time.

| Building block | Role | Example |
|---|---|---|
| **Data** | the table to draw (ideally in **long** format, see 4.3.4) | `ggplot(monthly, ...)` |
| **Aesthetics** (`aes`) | link columns to visual properties: position, color, size | `aes(x = month, y = revenue, color = channel)` |
| **Geometries** (`geom_*`) | the shape drawn: line, bar, point | `geom_line()`, `geom_col()` |
| **Scales** (`scale_*`) | how to translate a value into a color or a position | `scale_color_manual(values = ...)` |
| **Facets** (`facet_*`) | split into small charts, one per category value | `facet_wrap(~category)` |
| **Theme** (`theme_*`) | the dressing: background, grid, font | `theme_minimal()` |

The layers are put together with the `+` sign. Let us draw the monthly revenue of each channel. The data are in long format (one row per month and per channel), and color is linked to the `channel` column.

```r
monthly <- sales_r |> mutate(month = floor_date(order_date, "month")) |>
  group_by(month, channel) |> summarise(revenue = sum(amount) / 1000, .groups = "drop")
palette <- c(Shop = "#2a78d6", Social = "#4a3aa7", Website = "#eb6834")
g <- ggplot(monthly, aes(x = month, y = revenue, color = channel)) +
  geom_line(linewidth = 1) +
  scale_color_manual(values = palette) +
  labs(x = NULL, y = "revenue ($ thousand)", color = NULL) +
  theme_minimal(base_size = 11) + theme(legend.position = "top")
ggsave("figures/ch04-ggplot-monthly.png", g, width = 8, height = 3.6, dpi = 200)
```

![Monthly revenue (in thousands of dollars) by channel, from 2023 to 2025, drawn with ggplot2. The year-end peak is visible every year; the website catches up with the shop, then overtakes it.](figures/ch04-ggplot-monthly.png)

Each line of the code is a decision you can read: `aes` links the month to the horizontal axis, the revenue to the vertical axis, and the channel to the color; `geom_line` draws lines; `scale_color_manual` imposes our palette; `labs` names the axes; `theme_minimal` lightens the background. The chart reads in a few seconds: a very marked season, with a peak at the end of every year, and a website that catches up with the shop. Let us check this last point by calculation rather than by eye: in which month did the website overtake the shop for the first time, and in how many months out of 36 is it ahead?

```r
ahead <- monthly |> pivot_wider(names_from = channel, values_from = revenue) |> filter(Website > Shop)
cat(format(ahead$month[1], "%Y-%m"), nrow(ahead), "\n")
```
<!--output-->
```text
2024-09 13 
```

The website moves ahead for the first time in September 2024, and it leads in 13 months out of 36. A chart does not replace the number: it **points** to the one you should check.

### 4.5.2 Facets: several small charts

When you want to compare several groups, rather than piling six lines onto the same chart, you split them into **small multiples**: one facet per category, all on the same scale. The code hardly changes: one `facet_wrap` layer is enough. Here we draw the revenue of each category in 2025, month by month.

```r
by_cat <- sales_r |> filter(year == 2025) |> mutate(month = month(order_date)) |>
  group_by(category, month) |> summarise(revenue = sum(amount) / 1000, .groups = "drop")
g2 <- ggplot(by_cat, aes(x = month, y = revenue)) +
  geom_col(fill = "#2a78d6", width = 0.8) +
  facet_wrap(~category, ncol = 3) +
  scale_x_continuous(breaks = c(1, 4, 7, 10)) +
  labs(x = "month of 2025", y = "$ thousand") +
  theme_minimal(base_size = 10)
ggsave("figures/ch04-ggplot-facets.png", g2, width = 8, height = 4.2, dpi = 200)
```

![Monthly revenue in 2025 by category (in thousands of dollars), one facet per category, drawn with ggplot2.](figures/ch04-ggplot-facets.png)

Different profiles appear at a glance: garden products peak in summer (July), all the other categories peak in December, and décor has a particularly sharp peak. This comparison with small multiples is one of the most useful techniques in visualization: it keeps the same scale everywhere, and spares the eye from comparing colors.

> 💡 **Intuition.** The grammar of graphics is like the grammar of a language: once you have learned the building blocks (data, aesthetics, geometries, scales, facets, theme), you can say new things without learning new words. This is the strength of `ggplot2`, and the reason why equivalents have been written in Python (`plotnine`, `altair`). In Python, the usual route goes through `matplotlib` and `seaborn`, which work in a more **imperative** way (you draw step by step).

### 4.5.3 Shiny: an interactive application

A fixed chart answers one question. An **application** lets users ask their own questions: choose a channel, a period, a category, and see the result change. **Shiny** lets you build such applications in R, without knowing web development. A Shiny application has two parts: a **user interface** (`ui`), which describes what the user sees (a drop-down list, some text), and a **server** (`server`), which describes how the results are computed from what the user chooses. Between the two, **reactivity**: when the user changes a choice, only the results that depend on it are recomputed.

```r
library(shiny)
app <- shinyApp(
  ui = fluidPage(selectInput("channel", "Channel", c("Shop", "Website", "Social")), textOutput("revenue")),
  server = function(input, output, session) {
    revenue <- reactive(sum(sales_r$amount[sales_r$channel == input$channel & sales_r$year == 2025]))
    output$revenue <- renderText(paste0("2025 revenue: $", format(round(revenue()), big.mark = ",")))
  })
class(app)
```
<!--output-->
```text
[1] "shiny.appobj"
```

The last line confirms that we have built an "application" object, which is not running. The interface declares a drop-down list `channel` and a text area `revenue`. The server declares a **reactive** calculation (`revenue`, which depends on `input$channel`) and an output (`output$revenue`) that displays it. The command `runApp(app)` would start a local server and open the application in a browser; we do not do that here. But the **logic** of the application can be tested without a browser, with `testServer`, which plays the part of the user: it chooses a channel, then reads what is displayed.

```r
testServer(app, {
  session$setInputs(channel = "Website"); cat(output$revenue, "\n")
  session$setInputs(channel = "Shop");    cat(output$revenue, "\n")
})
```
<!--output-->
```text
2025 revenue: $617,715 
2025 revenue: $560,974 
```

Both figures are those of 4.3.4: \$617,715 for the website and \$560,974 for the shop. Testing an application's logic without opening it is a good habit: you check the **calculations**, which are the core of the analyst's responsibility. This test does not see how the application **looks** or how fast it feels; those you judge by eye.

> 🧭 **In practice.** To share a Shiny application, you must host it on a server (a paid service or a company server: check what your organization allows). If you only need to **show** results, an HTML report (section 4.4.4) or a dashboard (Volume IV) is often enough. For an application in Python, tools such as Streamlit play the same role; Volume IV of Series 1 (chapter 7) explains in detail how it works.

> ✅ **Key takeaways.** `ggplot2` describes a chart as an **assembly of layers** (data, aesthetics, geometries, scales, facets, theme) linked by `+`; the data should be in **long format**. **Facets** compare groups on the same scale. Shiny separates the **user interface** from the **server** and recomputes only what depends on a user's choice; the logic can be tested without a browser with `testServer`. A chart **points** to a number, but does not replace it.

> 📒 **Practice.** Workbook, chapter 4: application 4.9.


## 4.6 ➕ Python: NumPy, polars, reports with Jupyter

> 🧭 **Supplementary section.** It looks under the hood of pandas (NumPy, the computing engine), presents a faster alternative (polars), and shows how a notebook becomes an automatic report. Nothing here is needed for the rest of the volume.

### 4.6.1 NumPy: arrays and vectorization

Each numeric column of a pandas DataFrame rests on a **NumPy array**: a sequence of numbers of the same type, stored compactly in memory. NumPy is the basic library for scientific computing in Python, and you use it directly for purely numerical calculations. Its key idea is **vectorization**: an operation applies to **the whole array at once**, without writing a loop.

```python
q = lines["quantity"].to_numpy()
p = lines["unit_price"].to_numpy()
r = lines["discount_pct"].to_numpy()
amounts = q * p * (1 - r / 100)
print(amounts.shape, round(amounts.sum(), 2), round(lines["amount"].sum(), 2))
```
<!--output-->
```text
(83905,) 3653161.35 3653157.28
```

The three columns are multiplied **row by row** in a single expression, and the result is a new array of 83,905 values. The sum we get (\$3,653,161.35) matches that of the amounts in the file (\$3,653,157.28) to within \$4, about one part in a million: the cumulative effect of rounding each amount in the file to the cent. Why does vectorization matter? Because a Python loop handles the numbers **one by one**, while a vectorized operation hands the work to compiled code, which is much faster. Let us compare, on a million numbers, a loop and its vectorized equivalent; we do not quote any durations (they depend on the machine), only a test.

```python
import time
x = np.random.default_rng(0).random(1_000_000)
def best_time(f, n=3):
    trials = []
    for _ in range(n):
        t = time.perf_counter(); f(); trials.append(time.perf_counter() - t)
    return min(trials)
loop_sum, vector_sum = sum(v * 2 for v in x), (x * 2).sum()
print(np.isclose(loop_sum, vector_sum), best_time(lambda: sum(v * 2 for v in x)) > 5 * best_time(lambda: (x * 2).sum()))
```
<!--output-->
```text
True True
```

The two sums are equal, and the vectorized version is more than five times faster (in practice, on the order of twenty to a hundred times). The practical message is simple: **when you write a loop over the rows of a table, look for the equivalent vectorized operation**. pandas and NumPy have one for almost every need.

NumPy also provides direct statistical functions (`mean`, `std`, `percentile`, `corrcoef`) and `where`, which is the vectorized "if". Let us use it to spot the **exceptional days**: those whose revenue exceeds the mean by more than one standard deviation.

```python
revenue = days["revenue"].to_numpy()
threshold = revenue.mean() + revenue.std()
strong = np.where(revenue > threshold, "strong", "normal")
print(round(revenue.mean(), 1), round(revenue.std(), 1), round(threshold, 1), (strong == "strong").sum())
print(round(days.loc[strong == "strong", "date"].dt.month.isin([11, 12]).mean() * 100))
```
<!--output-->
```text
3333.2 1329.2 4662.4 172
58
```

The average revenue of a day is \$3,333.20, with a standard deviation of \$1,329.20; 172 days out of 1,096 exceed \$4,662.40. More than half of them (58%) fall in November and December: this is the year-end season that the weekly curve of section 4.3.6 already showed. (The next volume of this series, on data preparation, takes up the question again: is an "exceptional" day an **error** or an **event**?)

> ⚠️ **Pitfall: `random` without a seed.** Any calculation that draws random numbers must fix a **seed** (`np.random.default_rng(0)`) if you want to get the same result the next time you run it. Without a seed, two runs of the same notebook would give two different numbers, and nobody would know which one to believe.

### 4.6.2 polars: a fast alternative to pandas

**polars** is a more recent library than pandas, written for speed: it uses all the processor's cores, and can optimize a calculation **before** running it. It stands out for a syntax based on **expressions**: you describe what you want to compute with `pl.col("name")`, and polars decides how to run it. Here is the calculation of revenue by year and by channel, the same as in 4.3.2.

```python
import polars as pl
pl.Config.set_tbl_formatting("MARKDOWN")
pl.Config.set_tbl_hide_dataframe_shape(True)
lines_pl = pl.read_csv("data/order_lines.csv")
orders_pl = pl.read_csv("data/orders.csv", try_parse_dates=True)
res_pl = (lines_pl.join(orders_pl, on="order_id")
          .with_columns(year=pl.col("order_date").dt.year())
          .group_by("year", "channel").agg(revenue=pl.col("amount").sum().round(0))
          .sort("year", "channel"))
print(res_pl.head(4))
```
<!--output-->
```text
| year | channel | revenue  |
| ---  | ---     | ---      |
| i32  | str     | f64      |
|------|---------|----------|
| 2023 | Shop    | 593612.0 |
| 2023 | Social  | 122880.0 |
| 2023 | Website | 422440.0 |
| 2024 | Shop    | 558143.0 |
```

You can recognize each step: join (`join`), computed column (`with_columns`), grouping (`group_by` then `agg`), sort (`sort`). Unlike pandas, polars has **no row index**, and it shows the **type** of each column under its name. The figures are those of pandas, which we can check rather than take on trust:

```python
pd_revenue = wide.reset_index().melt(id_vars="year", var_name="channel", value_name="revenue").sort_values(["year", "channel"])
print(np.allclose(res_pl["revenue"].to_numpy(), pd_revenue["revenue"].to_numpy()))
```
<!--output-->
```text
True
```

The great strength of polars is its **lazy** mode. Instead of reading the file and computing right away, `scan_csv` only **describes** the calculation: nothing runs before the call to `collect`. Polars can then look at the whole plan, read only the useful columns, and remove the unnecessary steps. On a file of several gigabytes, this optimization makes the difference between a calculation that fits in memory and one that does not.

```python
plan = (pl.scan_csv("data/order_lines.csv")
        .group_by("product_id").agg(revenue=pl.col("amount").sum().round(2))
        .sort("revenue", descending=True).head(3))
print(plan.collect())
```
<!--output-->
```text
| product_id | revenue   |
| ---        | ---       |
| i64        | f64       |
|------------|-----------|
| 86         | 175236.24 |
| 87         | 128420.16 |
| 82         | 127162.57 |
```

The three products that bring in the most revenue (numbers 86, 87, and 82) are obtained without loading the columns that the calculation does not need. Both libraries have their place: pandas is everywhere, very well documented, and sufficient for the vast majority of analyses; polars shines on **large volumes** or when speed matters. Being able to read both is an advantage.

| Operation | pandas | polars |
|---|---|---|
| Read | `pd.read_csv("f.csv")` | `pl.read_csv("f.csv")`, `pl.scan_csv` (lazy) |
| Filter | `df[df["a"] > 3]` | `df.filter(pl.col("a") > 3)` |
| Create a column | `df.assign(c=...)` | `df.with_columns(c=...)` |
| Group | `df.groupby("g").agg(...)` | `df.group_by("g").agg(...)` |
| Sort | `df.sort_values("a")` | `df.sort("a")` |
| Run a lazy plan | (not applicable) | `.collect()` |

### 4.6.3 Reports with Jupyter

An executed notebook already contains the text, the code, and the results: you only have to **convert** it to get a report that can be read by someone who has neither Python nor Jupyter. The `nbconvert` library turns a notebook into an HTML page. Let us take the notebook of 4.4.2, run it, and build its report.

```python
from nbconvert import HTMLExporter
nb_report, _ = T.run_notebook(cells, os.getcwd())
html, _ = HTMLExporter().from_notebook_node(nb_report)
print(len(html) > 10_000, "Revenue 2025" in html, "1324763.72" in html)
```
<!--output-->
```text
True True True
```

The HTML page contains the notebook's title and the number computed by the code cell. On the command line, the same operation takes one line, which runs the notebook **and then** converts it. Combined with a task scheduler (see 4.3.6), it produces an up-to-date report every Monday without anyone opening Jupyter.

```bash
jupyter nbconvert --to html --execute report.ipynb      # not run here: the file is written outside the book
```

For a single notebook to serve several weeks or several channels, you give it **parameters**: a cell at the top sets the week and the year, which a tool (for example `papermill`, not installed here: check what your environment offers) replaces before running it. This is the principle of the Monday table: a single recipe, parameters that change, reports that build themselves.

> ✅ **Key takeaways.** NumPy is the computing engine of pandas: a **vectorized** operation applies to a whole array at once, much faster than a loop; always fix a **seed** for random draws. polars is a fast alternative, based on **expressions** and on a **lazy** mode that optimizes the calculation before running it. `nbconvert` turns an executed notebook into an HTML report, and this can be automated.

> 📒 **Practice.** Workbook, chapter 4: application 4.10, exercise 4.13.


## Chapter 4 summary

You can now:

- **read** a file with the right separator, decimal mark, encoding, and dates, in Python (`read_csv`) as well as in R (`read_csv`, `read_delim`); **put back in order** a messy export (titles, total, repeated headers, missing values, text) and **reconcile** the result with a known total;
- **select**, **filter**, **compute**, **sort**, and **count** with pandas (`[]`, `.loc`, `.iloc`, `query`, `assign`, `value_counts`) and with the tidyverse (`select`, `filter`, `mutate`, `arrange`, `count`), and translate one language into the other;
- **group** (`groupby` and `agg`, `group_by` and `summarise`, `transform` for shares), **join** without multiplying the rows (`validate`, `relationship`), and **reshape** between wide and long format (`pivot_table`, `melt`, `pivot_wider`, `pivot_longer`);
- **compare** periods with moving averages and ISO weeks, and **write a function** that produces the Monday table;
- **organize** an analysis in a **reproducible** notebook (hidden state, "run all"), produce a report with R Markdown or Quarto, and recognize when it is time to move from the notebook to a script;
- (optionally) **draw** with `ggplot2` (layers, facets), test the logic of a Shiny application, **vectorize** a calculation with NumPy, read a file with polars, convert a notebook into an HTML report.

The chapter put numbers on the shop, and the main ones were **obtained in two ways**:

| Question | What we measured |
|----------|----------------------------------------|
| 2025 revenue | \$1,324,763.72, identical in pandas and in R |
| Register export | 285 rows read, 280 sales kept, 8 amounts to rebuild; a gap of \$2.62 with the total, explained by a 5% discount |
| Average order value by channel | \$100.90 (shop), \$100.50 (social media), \$99.80 (website); the average amount **of a line** is about \$43.50 |
| The website's share of revenue | from 37.1% in 2023 to 46.6% in 2025; the website moves ahead of the shop in September 2024 |
| Return rate by channel | 3.1% (shop), 6.7% (social media), 9.0% (website); \$221,010 refunded, or 6.05% of revenue |
| Monday table, week 45 of 2025 | \$30,240.00 against \$27,729.40 (+9.1%); shop −9.6%, website +16.6%, social media +60.4% on a small base |
| Notebook | the same code gives 90 or 80 depending on the order in which the cells are run |

Three ideas go beyond this chapter. **First, writing an analysis as a program makes it repeatable**: the owner gets the table every Monday, you save an hour, and the colleague's wrong-row mistake disappears. **Second, the cross-check is a reflex**: a number obtained with two independent tools (pandas and R, the database and the register export) deserves trust; a gap is a piece of information. **Finally, a percentage without the amount behind it, or an average that does not say what is being averaged, is misleading**: the average of a line is not that of an order, and +60% on a small base is not a trend.

> 🧭 **In practice: a checklist before you deliver a number.**
> 1. The data were **read with the right arguments**, and you **looked at them** (`head`, `dtypes`, `glimpse`).
> 2. The **missing values** were counted, and you know why they are missing.
> 3. Each **join** was validated (`validate`, `relationship`): the number of rows did not change without a reason.
> 4. A **known total** was found again (an export, a dashboard, another tool).
> 5. The calculation was **redone** in a second tool, or by a second method.
> 6. The notebook or script runs **from top to bottom** in a fresh session.
> 7. The number comes with **what it measures** (average of what, over which period, on what base).

Chapter 5 closes this volume by going back to the source: **where do data come from**? It describes the types of data and their levels of measurement, the main families of sources, and the design of a survey, from the shop's satisfaction survey to its biases.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.10 (first contact with pandas, filters, translation into the tidyverse, register export, joins and margin, reshaping, Monday table, reproducible notebook, ggplot2, polars and NumPy) and exercises 4.1 to 4.13.


---

# Chapter 5: Data Types, Data Collection, and Survey Design

> "Before you ask what the data say, ask what they measure, where they come from, and who decided that they should exist."

The shop's owner hands you a sheet of paper. In 2025, the team invited every customer who had ordered during the year to answer a satisfaction survey. About one customer in four responded, and the average rating is **3.64 out of 5**. "That's a nice number," the owner says. "Can I believe it? Can I show it to my banker?"

This is not a statistics question in the sense of the earlier chapters: the point is not to compute a mean or draw a curve, but to know **what this number stands for**. What does "satisfied" mean when you answer by ticking a box from 1 to 5? Can you average ticked boxes? Do the customers who responded resemble those who did not? Who filled in the form twice, and who ticked "5" everywhere in eight seconds to get it over with? How should the questions have been asked, and to whom?

Everything else in this volume assumes that you can answer these questions. The chapters on statistics, Excel, SQL, and programming give you tools to **compute**; this chapter teaches you to **look at what you are computing**. It is deliberately the last one of the volume: you now have enough practice for worked examples, taken from the shop's tables, to shed light on each idea.

> 🧭 **What this chapter assumes.** The ideas of mean, median, standard deviation, and sample (chapter 1) and the use of pandas (chapter 4). Nothing else is needed; the supplementary sections (➕) use a little more code.

## The path through this chapter

| Section | Question | Main idea |
|--------|------------------------------|----------------------------------------|
| 5.1 | What does a column contain, and what can we compute from it? | A statistical type is not a computer type; a table has a **grain** |
| 5.2 | Where do the data come from, and what are they worth? | Every source has a population, a freshness, an owner, rights… and a bias |
| 5.3 | Can we believe a survey? | The number depends on who responds: nonresponse can be measured, partly corrected, and bounded |
| ➕ 5.4 | How do we ask the questions, choose the people, avoid the biases? | Wording, sampling designs, sample size, survey biases |
| ➕ 5.5 | How do we collect data through an API or by scraping pages? | Open data, paginated and rate-limited APIs, polite (and fragile) *scraping* |

## The data of this chapter

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generator `build/shop_data_a1.py`): the shop is fictional, and so are its customers. Because we wrote the simulator, we know the **built-in truth**, and we reveal it when it sheds light on an analysis: a luxury that real life never offers.

- `customers.csv`: 6,000 customers, with their city, birth year, acquisition channel, and loyalty card (sections 5.1 to 5.5).
- `orders.csv` and `order_lines.csv`: 36,395 orders and 83,905 order lines from 2023 to 2025 (sections 5.1 to 5.4).
- `products.csv`: the catalog of 120 products (sections 5.2 and 5.5).
- `returns.csv`: the order lines that were returned (sections 5.2 and 5.4).
- `satisfaction_survey.csv`: the **958 responses** received to the 2025 survey (sections 5.1 to 5.3). The survey was sent to **3,875 invited customers**, that is, everyone who had ordered in 2025.
- For section 5.5, a **local mini-server** (written in `build/tools_ch05.py`) plays the part of a website and an API: no outside network access is needed, and nothing that is collected leaves your machine.


## 5.1 Data types and levels of measurement

A **column** in a table is not just a string of numbers or words: it is the trace of a **measurement**, made in a certain way, on a certain unit. This section sets out the vocabulary that separates what you can compute from what you should not compute, then what makes a table "tidy": one row, one observation, and a **grain** that you know.

### 5.1.1 What a column contains

We start with the main families of variables, whose names should become familiar to you.

- A **qualitative** (or *categorical*) variable takes categories as its values. It is **nominal** when the categories have no order (the city, the sales channel, the category of a product) and **ordinal** when they are ordered but the distance between two categories is not defined (a satisfaction rating from "very dissatisfied" to "very satisfied", an age band).
- A **quantitative** variable is a number that measures a quantity. It is **discrete** when it counts (the number of lines in an order, the quantity bought) and **continuous** when it can take in-between values (an amount, a duration, a temperature).
- A **binary** variable has only two categories (yes/no, 0/1): the loyalty card, a valid email. It is a special case of a qualitative variable, treated as a category **and** as a number (its mean is a proportion).
- A **date** or a **time** is a point in time: it is not an ordinary number (you subtract two dates to get a duration; you do not add two dates).
- **Free text** (a comment) has no fixed categories; it needs its own treatment.
- An **identifier** (a customer or order number) is a name written with digits. It measures nothing.

Here is the customers table, read by pandas, with the technical type of each column.

```python
print(cust.dtypes)
```
<!--output-->
```text
customer_id                     int64
signup_date            datetime64[us]
birth_year                      int64
city                              str
acquisition_channel               str
loyalty_card                    int64
valid_email                     int64
marketing_consent               int64
dtype: object
```

The following table sorts some of the shop's columns into these families. The last column is the level of measurement, which we define in 5.1.2.

| Column | Example | Family | Level of measurement |
|------------------------------|-------------------|-------------------------|----------------------|
| `customers.customer_id` | 2482 | identifier | nominal (a name) |
| `customers.city` | "City K" | nominal qualitative | nominal |
| `customers.birth_year` | 1992 | discrete quantitative (date) | interval |
| `customers.loyalty_card` | 1 | binary | nominal |
| `customers.signup_date` | 2018-01-02 | date | interval |
| `orders.channel` | "Website" | nominal qualitative | nominal |
| `orders.order_time` | "15:35" | time | interval |
| `order_lines.quantity` | 2 | discrete quantitative | ratio |
| `order_lines.amount` | 37.90 | continuous quantitative | ratio |
| `survey.overall_satisfaction` | 4 | ordinal qualitative | ordinal |
| `survey.recommend_0_10` | 8 | ordinal qualitative (or discrete) | ordinal |
| `survey.response_time_s` | 70 | continuous quantitative | ratio |
| `survey.comment` | "Carefully packed." | free text | — |

> 💡 **Intuition.** To classify a variable, ask yourself three questions: *can the values be ordered?* *does the distance between two values mean something?* *does zero mean "nothing"?* The answers (no/no/no, yes/no/no, yes/yes/no, yes/yes/yes) give the four levels of measurement that we turn to now.

### 5.1.2 Four levels of measurement, and what you are allowed to compute

In the middle of the twentieth century, the psychologist Stanley Stevens proposed sorting variables into **four levels of measurement**. Each level allows operations that the previous one does not.

| Level | What it allows | Examples | Legitimate summaries |
|---|---|---|---|
| **Nominal** | equal or different | city, channel, identifier | counts, frequencies, mode |
| **Ordinal** | larger or smaller | satisfaction, age band | + median, quantiles |
| **Interval** | differences (but an arbitrary zero) | temperature in °C, year, date | + mean, standard deviation |
| **Ratio** | differences and ratios (absolute zero) | amount, duration, quantity | + ratios, coefficient of variation |

What separates the last two levels is the zero. A temperature of 20 °C is not "twice as hot" as a temperature of 10 °C: in kelvins, these temperatures are 293.15 K and 283.15 K, and their ratio is 1.035. The zero of the Celsius scale is a convention. In the same way, the year 2024 is not "twice" the year 1012. By contrast, \$60 really is twice \$30, because zero dollars means that there is no amount at all.

A common mistake is to compute a mean where it makes no sense. The mean of the shop's customer numbers is 3000.5: the calculation is correct, and the result means nothing, because an identifier is a name. In the same spirit, the mean of the postal codes in a customer file is not a postal code.

#### The mean of a satisfaction scale

The case that divides practitioners is the **opinion scale** (known as a **Likert** scale): a customer picks a number from 1 to 5. The variable is certainly ordinal; does it also have equal intervals? Nothing guarantees that the distance between "2" and "3" feels the same as the distance between "4" and "5". Computing a mean assumes that it does.

An example worked by hand shows the danger. Two groups of ten customers answer on the 1 to 5 scale. In group A, everyone answers 3. In group B, four answer 1 and six answer 4.

- The **mean** of group A is 3, and that of group B is $(4\times1+6\times4)/10=2.8$: A "wins".
- The **median** of group A is 3, and that of group B is 4: B "wins".

The two summaries contradict each other, and neither is wrong: the mean depends on the distance between the categories, the median only on their order. If we recode category 4 as 10 (which preserves the order), the mean of B rises to 6.4 and B now wins on the mean as well. **A conclusion that changes under a recoding that respects the order is not a conclusion about the customers; it is a conclusion about the recoding.**

So what should you do? Analysts first show the **distribution** (the share of each answer), then a summary they can defend: the median, or the **share of favorable answers** ("4 or 5", known as the *top-2 box*). The mean remains useful for **tracking a change** over time on the same scale, provided you say what it is.

```python
s = survey["overall_satisfaction"]
print(s.value_counts(normalize=True).sort_index().round(3).to_string())
print("mean", round(s.mean(), 2), "| median", s.median(), "| share of 4 or 5:", round((s >= 4).mean(), 3))
```
<!--output-->
```text
overall_satisfaction
1    0.028
2    0.142
3    0.278
4    0.267
5    0.285
mean 3.64 | median 4.0 | share of 4 or 5: 0.552
```

Over the 958 raw responses, the distribution leans toward the favorable ratings: 2.8% of answers are "1", 14.2% are "2", 27.8% are "3", 26.7% are "4", and 28.5% are "5". The mean (3.64), the median (4), and the share of favorable answers (55.2%) tell the same story from three angles. The following figure shows the distribution.


![Distribution of overall satisfaction (958 raw responses). The mean falls between two possible answers, the median on one of them.](figures/ch05-likert.png)

> ⚠️ **Pitfall.** Two very different distributions can have the same mean: everyone at 3, or half at 1 and half at 5. Never summarize an opinion scale by its mean alone.

> 📒 **Practice.** Workbook, chapter 5: exercises 5.1 and 5.2.

### 5.1.3 Technical types and statistical types

Software has its own types: integer, decimal, character string, boolean, date. These **technical types** describe how the value is stored, not what it measures. An integer may be an identifier (nominal), a number of items (ratio), or a year (interval). An analyst's first job is to **check that the technical type matches the statistical type**, and not simply to trust the automatic reading.

The most common traps when reading a file are well known. Here is a small file of the kind you will receive one day: a postal code with a leading zero, an amount written the European way with a space for the thousands and a decimal comma, a day/month/year date, and a boolean written "yes" or "no".

```python
import io
raw = "code;amount;date;active\n01200;1 234,50;03/11/2025;yes\n07000;890,00;04/11/2025;no\n"
d1 = pd.read_csv(io.StringIO(raw), sep=";")
print(d1.dtypes.to_string()); print([str(x) for x in d1.iloc[0]])
```
<!--output-->
```text
code      int64
amount      str
date        str
active      str
['1200', '1 234,50', '03/11/2025', 'yes']
```

Read carelessly, the table loses almost everything: the postal code has become the integer 1200 (the leading zero is gone, and the code no longer points to the same town), the amount has stayed text (because of the space and the comma), so has the date, and the `active` column is text instead of a boolean. You have to tell `read_csv` what you know.

```python
d2 = pd.read_csv(io.StringIO(raw), sep=";", dtype={"code": "string"}, decimal=",", thousands=" ",
                 parse_dates=["date"], date_format="%d/%m/%Y", true_values=["yes"], false_values=["no"])
print(d2.dtypes.to_string()); print([str(x) for x in d2.iloc[0]])
```
<!--output-->
```text
code              string
amount           float64
date      datetime64[us]
active              bool
['01200', '1234.5', '2025-11-03 00:00:00', 'True']
```

Three practical rules follow.

1. **Read identifiers as text**, even when they contain only digits. You never add them up; you compare them, you join on them, and you do not want to lose a zero.
2. **Declare dates** with their format (day/month or month/day?): `03/11/2025` is March 11 for an American reader and November 3 for a European one, and the software cannot guess when the day is 12 or less.
3. **Read numbers with their convention** (decimal separator, thousands separator) and their **unit**: an amount in dollars, in cents, or in thousands of dollars is not read the same way.

> 🧭 **In practice.** After every read, print the types, the minimum and maximum of each numeric column, and the number of distinct values of each text column. It takes three lines and prevents half of all analysis errors.

#### An empty cell is not always a missing value

The shop's tables contain empty cells. They do not all mean the same thing, and the nuance changes the treatment.

- In `orders.promo_code`, **84.2% of the cells are empty**. These orders simply did not use a code: the cell is not missing, it means "no code". Replace it with an explicit category ("NO CODE") before analyzing, otherwise you will lose these orders in the first count.
- In `survey.advice_satisfaction`, the cell is empty for **100.0% of the customers outside the Shop channel** and **never for the customers of the Shop channel**: the question is asked only of customers who received advice in the store. The cell is **not applicable**. Filling it with a mean would be a mistake.
- In `survey.customer_id`, **20.3% of the responses have no identifier**: these are anonymous responses. The value exists but we do not know it, and the gap is deliberate.
- An empty cell can also be a genuine gap: a piece of information that we should have received. This is the only case where we speak of a **missing** value in the strict sense, and it is the one the next volume deals with.

Statisticians distinguish three mechanisms behind genuine gaps. Data are **missing completely at random** when the probability that a value is missing depends on nothing; **missing at random** when it depends only on other variables, which are observed (young people fill in the "income" field less often); **missing not at random** when it depends on the value itself (people with high incomes refuse to report them). The third case is the most dangerous: no information in the file can reveal it, and all you can do is **reason about the collection process**. Volume II covers the subject in detail.

### 5.1.4 A tidy table, and its grain

A table is called **tidy** when each **variable** forms a column, each **observation** forms a row, and each **type of observed unit** forms a table. The shop's tables follow this rule. But the same information can be written in two ways.

The survey table is **wide**: one row per response, one column per satisfaction rating (we keep three of them here). To draw a figure that compares the three ratings, it is more convenient to have a **long** table: one row per pair (response, topic).

```python
wide = survey[["response_id", "overall_satisfaction", "delivery_satisfaction", "price_satisfaction"]].head(2)
long = wide.melt(id_vars="response_id", var_name="topic", value_name="rating").sort_values("response_id", kind="stable")
print(long.to_string(index=False))
```
<!--output-->
```text
 response_id                 topic  rating
           1  overall_satisfaction       3
           1 delivery_satisfaction       3
           1    price_satisfaction       2
           2  overall_satisfaction       4
           2 delivery_satisfaction       1
           2    price_satisfaction       3
```

Neither form is the right one: the long format suits grouped charts and calculations by topic, the wide format suits calculations between columns (the difference between delivery satisfaction and price satisfaction). You can go from one to the other in both directions; chapter 4 gives the tools.

#### The grain of a table

The **grain** of a table is what one row represents. It is the most important property of a table, and the one most often forgotten. The shop provides three examples, shown in the following figure.

- `customers`: one row per **customer**.
- `orders`: one row per **order**.
- `order_lines`: one row per **product in an order**. (Occasionally, the same product takes up two lines of one order: the key is `line_id`, not the order-product pair.)


![The three grains of the shop's tables: a customer has several orders, an order has several lines. Read the arrow as "one … has several …".](figures/ch05-grain.png)

The trap is **double counting**. When you join a fine-grained table to a coarser-grained one, the information in the coarse table is **repeated** on every row of the fine table. Counting or adding up afterward without thinking gives inflated results. Here are two calculations that look harmless, on the lines table joined to the orders.

```python
m = lines.merge(orders[["order_id", "channel"]], on="order_id")
print("rows:", len(m), "| distinct orders:", m["order_id"].nunique())
print("mean amount of a line:", round(m["amount"].mean(), 2), "| average order value:", round(m.groupby("order_id")["amount"].sum().mean(), 2))
```
<!--output-->
```text
rows: 83905 | distinct orders: 36395
mean amount of a line: 43.54 | average order value: 100.38
```

A `count` on the joined table returns 83,905, the number of **lines**, when the question was about **orders** (36,395). And the "mean amount" of \$43.54 is that of a line, not that of an order: the shop's **average order value** is \$100.38, more than twice as much. Neither calculation is wrong; one of them answers a different question from the one we thought we were asking.

> ✅ **Key takeaways.**
> - Place each column in a **family** (nominal, ordinal, quantitative, binary, date, text, identifier) and a **level of measurement**: they determine the legitimate summaries.
> - Do not average an identifier, a postal code, or (without caution) an opinion scale: show the **distribution** first.
> - The technical type read by the software is not the statistical type: **check** the types, read identifiers as text, declare dates and number formats.
> - An empty cell may be **not applicable**, **deliberate**, or **missing**: replacing it without telling these apart is a mistake.
> - Before you count or add up, ask yourself: **what is the grain** of this table, and does my calculation respect it?

> 📒 **Practice.** Workbook, chapter 5: applications 5.2 and 5.3, exercises 5.3 and 5.4.


## 5.2 Data sources

Data do not fall from the sky: someone **recorded** them, for a reason, at a given time, on a given population. This section teaches you to ask any source the questions that decide its value: who is in it, who is not, up to what date, who owns it, and what are we allowed to do with it.

### 5.2.1 The sources of a business

We sort sources by their **origin** and by the **way they are produced**.

- **Internal sources** are produced by the activity of the business: the **cash register** system and the online store (the *transactions*), the customer file (the *CRM*, for *customer relationship management*), returns, customer service, website logs. Their advantage is that they are **complete for what they record**, and free; their drawback is that they record only what the business thought worth recording.
- **External sources** come from elsewhere: **open** data published by government agencies or statistics offices, data from **partners** (a carrier, a platform), data **bought** from a specialized provider. They bring context that the business cannot produce (the population of a city, the weather), but their quality, license, and updates are beyond your control.
- **"Wild" spreadsheets** deserve a special mention: Excel files kept by hand in a department, with no rules, which often contain **the** number you need and appear in no inventory. They are precious and fragile, and their owner does not sleep the night before an IT migration.

We also contrast **primary** data, collected **to answer your question** (a survey that you design), and **secondary** data, collected for another purpose and reused (orders serve first to deliver, then to analyze). Secondary data are cheap and often exhaustive, but they do not necessarily measure what you need. Finally, collection is **passive** when it records behavior without stepping in (a click, a purchase) and **active** when it asks something of a person (a survey, an interview). Behavior lies less than statements do, but it does not say why.

Here are the files of this volume sorted in this way.

| File | Origin | Mode | The question it answers best |
|-------------------------|--------------------|----------------|------------------------------|
| `orders`, `order_lines` | internal, transactional | passive, secondary | what do we sell, when, to whom, through which channel? |
| `customers` | internal, CRM | passive (signup) | who are our customers? |
| `returns` | internal | passive | what gets returned, and why? |
| `daily_activity` | internal + weather | passive | how do sales vary with time and promotions? |
| `satisfaction_survey` | internal, **primary** | **active** | what do customers think? |
| `register_export_raw.csv` | internal, register export | passive | what do we sell in the store, receipt by receipt? |
| `sales_2025.xlsx` | internal, spreadsheet | passive | (same question, as a workbook, for chapter 2) |
| a table of cities (section 5.5) | **external**, open data | passive | how many people live around each city? |

### 5.2.2 The identity card of a source

Before you analyze a source, draw up its **identity card**: how many rows, what grain, what key, what period, what share of empty cells, what relationships with the other tables. This check takes a few lines; it is the best investment you can make at the start of a project.

```python
def card(name, d, key, date=None):
    return {"table": name, "rows": len(d), "columns": d.shape[1], "unique key": bool(d[key].is_unique),
            "empty (%)": round(100 * d.isna().mean().mean(), 1), "from": d[date].min().date() if date else "", "to": d[date].max().date() if date else ""}
cards = [card("customers", cust, "customer_id", "signup_date"), card("orders", orders, "order_id", "order_date"),
         card("lines", lines, "line_id"), card("returns", ret, "return_id", "return_date"), card("products", prod, "product_id"), card("survey", survey, "response_id", "response_date")]
print(pd.DataFrame(cards).to_string(index=False))
```
<!--output-->
```text
    table  rows  columns  unique key  empty (%)       from         to
customers  6000        8        True        0.0 2018-01-01 2025-12-30
   orders 36395        7        True       12.0 2023-01-01 2025-12-31
    lines 83905        7        True        0.0                      
  returns  5002        5        True        0.0 2023-01-06 2026-01-19
 products   120        7        True        0.0                      
   survey   958       12        True       11.3 2025-01-06 2026-01-14
```

This table tells us that each table has a unique key (which does not rule out duplicates: a form sent twice gets two numbers, see 5.3.5), that `orders` covers three full years, that `returns` runs on for a few days after the last orders (a return takes place after the purchase), and that the customers table starts in 2018 whereas the orders start only in 2023: the shop has customers who signed up **before** the period covered by the orders. A customer without an order is not an error: it is a dormant customer, or someone who signed up and never bought anything. Remember this last point: **the population of a file is not always the one its name suggests**.

Next, we check the **relationships** between the tables: each line must belong to an order, each order to a known customer.

```python
print("lines without an order:", int((~lines["order_id"].isin(orders["order_id"])).sum()))
print("orders from an unknown customer:", int((~orders["customer_id"].isin(cust["customer_id"])).sum()))
print("returns without a line:", int((~ret["line_id"].isin(lines["line_id"])).sum()))
chk = orders.merge(cust[["customer_id", "signup_date"]], on="customer_id")
print("orders placed before the customer signed up:", int((chk["order_date"] < chk["signup_date"]).sum()))
```
<!--output-->
```text
lines without an order: 0
orders from an unknown customer: 0
returns without a line: 0
orders placed before the customer signed up: 0
```

No anomalies: these tables were built without relationship errors. In a real business this is almost never the case, and this check of the **foreign keys** often reveals orders whose customer has been deleted, returns whose line cannot be found, or inconsistent dates. Volume II devotes a chapter to these quality checks.

### 5.2.3 Rights, licenses, and privacy

Being able to read a piece of data does not give you the right to use it. Four questions must be asked before you use a source, and the answers, **in writing**, are part of the analysis. What follows is deliberately general: the exact rules depend on the country and the industry, and should be checked with the right person in the business.

1. **Who owns the data?** Data collected by a partner are not yours; purchased data are governed by a contract.
2. **Under what license?** Open data are published under a license that sets out what you may do with them (reuse them, modify them, use them commercially) and what you must mention (the source, the date). Data without a license are not free to use by default.
3. **Are they personal data?** A customer file contains some: name, email address, purchase history. In many countries, a data protection law then requires a **purpose** (data are collected for a specific use), **minimization** (only what is necessary is kept), a limited **retention period**, and, depending on the case, the person's **consent**.
4. **What do we do with sensitive information?** Health, opinions, and origin call for stronger precautions.

The shop's file gives a concrete example of consent: `marketing_consent` is 1 for only 60.5% of the customers, and 92% of the customers have a valid address. The set of customers who are **reachable** for a campaign is therefore the intersection of the two: 3,353 customers out of 6,000, or 56%. A survey sent by email reaches only these customers: we will come back to this fact in 5.3.

#### Pseudonymizing is not anonymizing

Replacing a customer's name with their number (`customer_id`) is **pseudonymization**: the person no longer appears in plain sight, but they can still be identified by cross-checking, and the data generally remain personal data. An **anonymized** table no longer makes it possible to find a person, even with other information. The difference matters, because the law often treats the two differently.

An example shows it. For the shop's 6,000 customers, let us remove the names and keep four perfectly routine pieces of information: the city, the birth year, the acquisition channel, and the loyalty card.

```python
for cols in (["city"], ["city", "birth_year"], ["city", "birth_year", "acquisition_channel", "loyalty_card"]):
    size = cust.groupby(cols)["customer_id"].transform("size")
    print(f"{len(cols)} variable(s): {100 * (size == 1).mean():.1f}% of customers are unique; smallest group: {size.min()}")
```
<!--output-->
```text
1 variable(s): 0.0% of customers are unique; smallest group: 50
2 variable(s): 3.4% of customers are unique; smallest group: 1
4 variable(s): 26.4% of customers are unique; smallest group: 1
```

With the city alone, no customer is unique. With the city and the birth year, 3.4% of the customers are alone in their group; with four variables, 26.4% are, which is **about one customer in four**. For these people, anyone who knows their city, birth year, channel, and card can find their row, and their purchase history. These variables are called **quasi-identifiers**. The classic defense is ***k*-anonymity**: allow publication only if each combination of quasi-identifiers covers at least *k* people (five, for example), even if this means grouping ages into bands.

> ⚠️ **Pitfall.** "There are no names in the file" does not mean "the file is anonymous". Before you share a dataset outside the team, count the unique combinations of its descriptive columns.

### 5.2.4 The bias of the source

Every source observes a **part** of the world, and that part is not chosen at random. The resulting bias, called **selection bias**, cannot be seen in the data themselves: a file does not tell you what it does not contain. Four situations come up again and again.

- **The customers who speak up.** The reviews left on a site come from people who have a reason to write one, very happy or very unhappy: their average rating is not that of all customers.
- **The survivors.** An analysis of "current" customers says nothing about those who left: this is **survivorship bias**, which leads you to study the traits of the winners while forgetting that the losers had them too.
- **The channels observed.** A web analytics tool sees only the visitors of the website; the cash register system sees only the customers of the store.
- **The reachable customers.** A contact file contains only the people who gave their email address and their consent.

Here is an example with numbers from the shop: suppose the team estimates the business's **return rate** from the website's system alone, because that is where returns are easiest to record and track.

```python
l_ret = lines.merge(orders[["order_id", "channel"]], on="order_id").assign(returned=lambda d: d["line_id"].isin(ret["line_id"]))
rates = l_ret.groupby("channel")["returned"].agg(lines="size", returned="sum", rate="mean")
print(rates.assign(rate=(100 * rates["rate"]).round(1)).to_string())
print(f"return rate, all channels: {100 * l_ret['returned'].mean():.1f}%")
```
<!--output-->
```text
         lines  returned  rate
channel                       
Shop     39362      1211   3.1
Social    9071       605   6.7
Website  35472      3186   9.0
return rate, all channels: 6.0%
```

The Website channel accounts for 42% of orders, and its return rate is **9.0%**, against 3.1% for the Shop channel and 6.0% for all lines together. Estimating the business's return rate from the website alone **overestimates** it by 3.0 percentage points, or 51% in relative terms: an error that could prove costly in a decision (revising the returns policy, renegotiating with a supplier).

The same reasoning applied to the **average order value** produces almost no bias: it is \$99.77 on the Website, \$100.90 in the Shop, and \$100.38 over all orders, because order values are very similar from one channel to the next. The lesson is important: **selection distorts a number only if it is linked to what you are measuring**. The only way to know is to **compare with a more complete source** when you have one, and to **say which population the source observes** when you do not.

### 5.2.5 Choosing a source

The right source depends on the question. The following table sums up the reasoning; the last column is the one people forget.

| Question | Suitable source | Alternative | The trap to avoid |
|---|---|---|---|
| How much did we sell last quarter? | transactions (register, website) | accounting dashboard | confusing order, line, and revenue **net** of returns |
| Who are our best customers? | transactions + CRM | survey | a "good customer" depends on the period and the definition |
| Are customers satisfied? | survey (primary) | online reviews, customer service | nonresponse, and only some customers speak up |
| Why did a customer leave? | interviews, targeted survey | purchase history (the "when", not the "why") | confusing behavior and motivation |
| Is our store well located? | open data (population, income) + customers | purchased data | the administrative area is not the trade area |
| What are competitors' prices? | manual checks, automated collection (5.5) | purchased data | terms of use of the sites collected |

> ✅ **Key takeaways.**
> - Sort every source by its **origin** (internal or external), its **mode** (passive or active, primary or secondary), and its **population**: who is observed, and who is not?
> - Draw up an **identity card** (rows, grain, key, period, empty cells) and check the **relationships** between tables before any analysis.
> - Document the **rights**: ownership, license, personal data, consent, purpose.
> - **Pseudonymizing is not anonymizing**: count the unique combinations of quasi-identifiers.
> - A source is never neutral: the **selection** of what it observes can distort a number, and only a comparison with another source, or reasoning about how the data were collected, lets you see it.

> 📒 **Practice.** Workbook, chapter 5: application 5.1 (a table's identity card), exercises 5.5 and 5.6.


## 5.3 The basics of survey design

When business data do not answer the question (what do customers think? why do they buy?), you have to **ask**. A survey is an active measurement, and therefore a delicate one: the answer depends on the question asked, on the person questioned, and on that person's own decision to respond. This section follows the steps of a survey, then opens the shop's survey to give the owner an answer.

### 5.3.1 From the objective to the questionnaire

A serious survey unfolds in this order, and the order matters: each step sets what you will be able to say at the next one.

1. **The objective**: which decision should the survey inform? A survey "to get to know our customers better" produces nothing usable; a survey "to decide whether to keep or stop the store pickup service" does.
2. **The research questions**: what you want to know, written as sentences ("are customers with home delivery less satisfied than those who pick up in the store?").
3. **The target population**: who are we talking about? Here, the customers who ordered in 2025.
4. **The sampling frame**: the list you have for reaching the target population. The gap between the target population and the sampling frame is a first source of bias: it is called **coverage error** (in an email survey, a customer without a valid address is never invited).
5. **The sample**: every customer in the frame, or a part of them drawn according to a design (section 5.4).
6. **The questionnaire**: the questions and their order (5.3.2).
7. **The pilot test**: have ten or twenty people fill in the questionnaire while you listen to them. You spot ambiguous words, questions that have no possible answer, and the real completion time. A pilot almost always prevents a disaster.
8. **The fieldwork** and the tracking of responses (reminders, response rate).
9. **The analysis**, which starts with **cleaning** (5.3.5) and **measuring nonresponse** (5.3.3).

For the shop, the objective was to measure the satisfaction of the 2025 customers and to find out whether it differs by channel. The target population has **3,875 customers**, and the survey was offered to all of them: by email when the address was usable, otherwise through a note slipped into the parcel or handed over at the register. Each person invited is therefore known through their orders and their customer record: this is what will allow us, in 5.3.3, to **compare those who responded with those who did not**, a luxury you do not have when the sampling frame is anonymous.

### 5.3.2 Types of questions

A questionnaire combines a few types of questions, which are not analyzed in the same way.

- **Closed** questions offer predefined answers: single choice ("through which channel did you order?"), multiple choice, or an ordered **scale**. They are easy to code and analyze, but they lock respondents into the answers you thought of.
- **Likert-scale** questions ask for a degree of agreement or satisfaction (from 1 to 5, for example). The shop's survey has four of them: `overall_satisfaction`, `delivery_satisfaction`, `price_satisfaction`, and `advice_satisfaction` (this last one is reserved for customers of the Shop channel, hence its "not applicable" empty cells, see 5.1.3).
- The **recommendation** question (`recommend_0_10`): "On a scale from 0 to 10, how likely are you to recommend us to a friend or relative?" It gives the **Net Promoter Score** (NPS): answers of 9 and 10 are the **promoters**, answers from 0 to 6 the **detractors**, answers of 7 and 8 the **passives**, and the NPS is the **share of promoters minus the share of detractors**, in points (from −100 to +100).
- **Open** questions let respondents write (`comment`). They give you reasons you had not thought of, but they have to be processed by hand or with text analysis, and few people fill them in: in our survey, **44%** of the responses have a comment.

```python
reco = survey_u["recommend_0_10"]
cat = pd.cut(reco, [-1, 6, 8, 10], labels=["detractor (0-6)", "passive (7-8)", "promoter (9-10)"])
print(cat.value_counts(normalize=True).round(3).to_string())
print("NPS:", round(100 * ((reco >= 9).mean() - (reco <= 6).mean()), 1), "points")
```
<!--output-->
```text
recommend_0_10
detractor (0-6)    0.469
passive (7-8)      0.275
promoter (9-10)    0.256
NPS: -21.4 points
```

Among the 931 distinct responses, there are 46.9% detractors, 27.5% passives, and 25.6% promoters: the NPS is **−21.4** points. A negative NPS does not mean that customers are unhappy (the mean satisfaction is 3.64 out of 5), but that the detractors, who answer from 0 to 6 on a scale where 6 is still a middling score, outnumber the promoters, who have to give a 9 or a 10. The NPS is a **harsh**, conventional indicator: you track it over time, you compare it with your competitors' if they publish theirs, but you do not read it as a satisfaction rate.

> ⚠️ **Pitfall.** The NPS is a difference between two proportions, so it is **uncertain**, like any other estimate. Announcing that "the NPS has gone from −21 to −19" without a confidence interval is announcing noise: we will compute the interval in 5.3.6.

### 5.3.3 The response rate and nonresponse

The **response rate** is the number of responses divided by the number of invitations: here, 931 distinct responses for 3,875 people invited, or **24.0%**. A response rate is neither good nor bad in itself; what matters is whether the **76% who did not respond resemble those who did**. If they do not, the mean observed among respondents is not that of the population: this is **nonresponse bias**.

By definition, we do not know the opinion of the nonrespondents. However, **we do know their characteristics** (channel, age, loyalty card, time since their last order), because they are customers of the shop. So we can compare the two groups on what we know about them. Only the identified responses (those whose `customer_id` is known) can be linked to the people invited; the 20% of anonymous responses can be compared only on the channel and the age band, which they state.

```python
resp = survey_u.dropna(subset=["customer_id"]).astype({"customer_id": int}).merge(inv[["customer_id", "loyalty_card", "days_since"]], on="customer_id")
comp = pd.DataFrame({"invited": [inv["loyalty_card"].mean(), (inv["days_since"] <= 60).mean(), (inv["channel"] == "Website").mean()],
                     "respondents": [resp["loyalty_card"].mean(), (resp["days_since"] <= 60).mean(), (survey_u["channel"] == "Website").mean()]},
                    index=["with a loyalty card", "last order ≤ 60 days ago", "last order on the Website"])
print((100 * comp).round(1).to_string())
```
<!--output-->
```text
                           invited  respondents
with a loyalty card           35.6         39.8
last order ≤ 60 days ago      54.0         59.0
last order on the Website     47.3         46.2
```

The identified respondents (741 out of 931) include more customers with a card (39.8%, against 35.6% of the people invited) and more recent customers (59.0% against 54.0%). Respondents are spread across channels in much the same way as the people invited (the Website accounts for 46.2% of respondents and 47.3% of those invited). The standard error of a share like these (chapter 1) is about 1.8 points: the gaps on the card (4.2 points) and on recency (5.0 points) exceed two standard errors, and chance alone explains them poorly; the gap on the Website (1.1 points) stays within the noise. The following figure shows the three comparisons.


![What we know about the customers invited to the survey and about those who responded: respondents are slightly more often recent customers and customers with a card.](figures/ch05-respondents-invited.png)

A different **composition** does not necessarily lead to a **bias** in the number you measure. For there to be a bias, whatever makes respondents different must be **linked to what you are measuring**: if customers with a card respond more often and do not have the same satisfaction as the others, the respondents' mean is distorted; otherwise it is not. This is why practitioners speak of a **response mechanism**.

> 💡 **Intuition.** Imagine that only the customers whose parcel arrived on a rainy day respond. The composition of the respondents is very peculiar, but if rain has nothing to do with satisfaction, the mean is still right. Bias comes from the **link** between the decision to respond and the quantity being measured.

### 5.3.4 Can nonresponse be corrected?

You can try to correct the composition by **weighting**. The idea is simple: a cell (for example, "Website customers aged 25 to 34") that is overrepresented among respondents receives a weight below 1, and an underrepresented cell a weight above 1, so that the weighting restores the composition of the invited population. This procedure is called **post-stratification**. It requires you to know the composition of the population on the weighting variables, which is the case here for the channel and the age band.

Here is an example worked by hand with two cells. Among the people invited, 60% are from the Website and 40% from the Shop; among respondents, 50% are from the Website and 50% from the Shop. The weight for the Website is $0.60/0.50=1.2$ and the weight for the Shop is $0.40/0.50=0.8$. If the Website respondents give 3.4 on average and the Shop respondents 3.9, the raw mean is $0.5\times3.4+0.5\times3.9=3.65$ and the weighted mean $0.6\times3.4+0.4\times3.9=3.60$.

```python
cell_inv = inv.groupby(["channel", "age_band"]).size() / len(inv)
cell_resp = survey_u.groupby(["channel", "age_band"]).size() / len(survey_u)
weights = (cell_inv / cell_resp).rename("weight")
w_resp = survey_u.join(weights, on=["channel", "age_band"])["weight"]
print("raw mean:", round(survey_u["overall_satisfaction"].mean(), 3))
print("weighted mean (channel × age):", round(np.average(survey_u["overall_satisfaction"], weights=w_resp), 3))
```
<!--output-->
```text
raw mean: 3.636
weighted mean (channel × age): 3.633
```

Weighting moves the mean from 3.636 to 3.633: almost nothing. This result is not a failure; it is information: **channel and age are not what separates respondents from nonrespondents**, or else the difference has no link with satisfaction. Keep the limit of the procedure in mind: you correct only the part of the difference **that is explained by the variables you know**. And very unequal weights, or cells with only a few respondents, make the weighted mean unstable: in that case, cells are merged.

And the truth? Since the data are simulated, we programmed the satisfaction of **all** the people invited, respondents or not, and we can recompute it.

```python
v = O.satisfaction_truth(inv, repetitions=200)
print({k: round(x, 3) for k, x in v.items()})
```
<!--output-->
```text
{'sat_population': 3.607, 'sat_respondents': 3.615, 'nps_population': -19.701, 'nps_respondents': -17.859, 'response_rate': 0.243}
```

If **everyone** invited had responded, the expected mean satisfaction would be **3.607**. Respondents alone would give **3.615** on average: the built-in nonresponse bias is about **0.01** point, which is negligible. The mean observed in the file, 3.636, is 0.029 away from the truth, which is on the order of the sampling error (the standard error of the mean is about 0.037). In other words: **in this survey, the answer to the owner is "yes, you can believe this number, to within a tenth of a point"**. The NPS, which is more sensitive to extreme answers, is affected a little more: its built-in bias is 1.8 points (−17.9 against −19.7), well below the margin of error of about 5 points that we will compute in 5.3.6.

Why is the bias so small? Because, in the mechanism we programmed, the probability of responding increases with **recency** and with **loyalty** (which have no link with satisfaction) and with being **very** satisfied **or very** dissatisfied (two effects that almost cancel out). On the day when only the unhappy or only the happy respond, the bias is large: we will simulate this in 5.4.4.

#### What can be said with no assumption at all

One last approach brackets the truth **without assuming anything** about the nonrespondents. Let $r$ be the response rate and $\bar y_r$ the mean of the respondents. The mean of the population is $r\bar y_r+(1-r)\bar y_n$, where $\bar y_n$ is the unknown mean of the nonrespondents. That mean must lie between 1 and 5: by taking the extreme cases (all nonrespondents at 1, all at 5), we get **worst-case bounds** that depend on no assumption.

```python
r_, m_ = len(survey_u) / len(inv), survey_u["overall_satisfaction"].mean()
print("assumption-free bounds:", round(r_ * m_ + (1 - r_) * 1, 2), "to", round(r_ * m_ + (1 - r_) * 5, 2))
```
<!--output-->
```text
assumption-free bounds: 1.63 to 4.67
```

The bounds run from 1.63 to 4.67: **unusable**. This result is instructive: with 24% of responses, **no** conclusion about the satisfaction of the population is possible without an **assumption about the nonrespondents**. Nonresponse analysis consists in making this assumption explicit (nonrespondents resemble respondents with the same channel, age, and loyalty) and in **testing it on what we know**, as we have just done.

More generally, the gap between the respondents' mean and the population mean is $(1-r)\,(\bar y_r-\bar y_n)$: it grows with the **share of nonrespondents** and with the **difference of opinion** between the two groups. Reducing the first term (reminders, short questionnaires) is the only action within your control.

### 5.3.5 Cleaning the survey before computing

A raw survey contains responses that must be set aside. Write the cleaning rules **before** you look at their effect on the results: otherwise, you will be tempted to keep the ones that suit you.

- **Duplicates**: a form sent twice (double click, page reload) creates two rows that are identical except for the response number.
- **Straight-lining**: the respondent ticks the same answer everywhere, without reading, to finish quickly. Here: three ratings of 5 in less than 25 seconds (the median response time is 70 seconds).
- **Anonymous** responses are not removed: they are valid, but cannot be linked to a customer.

```python
clean = survey_u[~straight]
summary = pd.DataFrame({"responses": [len(survey), len(survey_u), len(clean)],
                        "mean satisfaction": [survey["overall_satisfaction"].mean(), survey_u["overall_satisfaction"].mean(), clean["overall_satisfaction"].mean()],
                        "NPS": [O.nps(d["recommend_0_10"])[0] for d in (survey, survey_u, clean)]},
                       index=["raw", "without duplicates", "without duplicates or straight-lining"]).round(2)
print(summary.to_string())
```
<!--output-->
```text
                                       responses  mean satisfaction    NPS
raw                                          958               3.64 -21.71
without duplicates                           931               3.64 -21.37
without duplicates or straight-lining        897               3.58 -21.07
```

We remove 27 duplicates (2.8% of the rows), then 34 straight-lined responses. The effect on the numbers is **small**: satisfaction goes from 3.64 to 3.58 and the NPS from −21.7 to −21.1. Cleaning did not change the conclusion; it changed how much **trust** we can place in the file (a duplicate or a straight-lined response measures nothing), and it would have mattered more if these responses had been more numerous or more extreme. The straight-lined responses are all 5s: they were pulling the mean up, and this is why the mean **drops** slightly after cleaning.

> 🧭 **In practice.** Write down in the report what was removed and why: "27 exact duplicates and 34 fast straight-lined responses set aside (6% of the file)". A reader must be able to redo your cleaning, and to challenge it.

### 5.3.6 The NPS and its confidence interval

We still have to give a **range** for the NPS. Let $p$ be the proportion of promoters, $d$ that of detractors, and $n$ the number of responses. The NPS is $p-d$; each respondent counts as $+1$ (promoter), $-1$ (detractor), or $0$ (passive); the variance of one response is $p+d-(p-d)^2$, hence the standard error of the estimate

$$\text{SE}(p-d)=\sqrt{\frac{p+d-(p-d)^2}{n}},\qquad \text{95\% CI}\approx (p-d)\pm1.96\,\text{SE}.$$

Let us check by hand on a small sample. Out of $n=50$ responses, with 10 promoters, 25 detractors, and 15 passives, $p=0.20$, $d=0.50$, the NPS is $-30$ points, the variance of one response is $0.20+0.50-0.09=0.61$, the standard error is $\sqrt{0.61/50}\approx0.110$, or 11 points, and the 95% interval is $-30\pm21.6$ points. With 50 responses, you cannot tell an NPS of −30 from an NPS of −10: this is why you need a few hundred responses.

```python
rows = []
for name, d in [("overall", clean)] + [(c, clean[clean["channel"] == c]) for c in ["Shop", "Website", "Social"]]:
    n_, (value, margin) = len(d), O.nps(d["recommend_0_10"])
    rows.append((name, n_, round(value, 1), round(value - margin, 1), round(value + margin, 1)))
print(pd.DataFrame(rows, columns=["group", "n", "NPS", "lower bound", "upper bound"]).to_string(index=False))
```
<!--output-->
```text
  group   n   NPS  lower bound  upper bound
overall 897 -21.1        -26.5        -15.7
   Shop 369  -0.5         -9.0          7.9
Website 416 -38.7        -46.2        -31.2
 Social 112 -23.2        -38.1         -8.4
```

Overall, the NPS is **−21.1**, with an interval from −26.5 to −15.7. The intervals of the Shop (−0.5) and the Website (−38.7) **do not overlap**: the gap of nearly forty points is real, and the Shop is in a much better position. The interval for Social (−23.2, on only 112 responses) overlaps the other two, but **overlapping does not prove that there is no difference**: you need the interval of the difference, whose half-width is the square root of the sum of the squares of the two half-widths. Against the Shop, the gap is 22.7 ± 17.1 points: it is real. Against the Website, it is 15.5 ± 16.6 points: zero is inside the interval, and we cannot conclude. A wide interval is not bad news: it is the number that says **how much we know**.


![The shop's NPS, overall and by channel, after cleaning, with 95% confidence intervals. The Social channel has few responses: its interval is wide.](figures/ch05-nps.png)

> ✅ **Key takeaways.**
> - A survey follows a sequence: **objective, research questions, target population, sampling frame, sample, questionnaire, pilot, fieldwork, analysis**. A flaw at one step is paid for at all the following ones.
> - **Nonresponse** can be **measured** (by comparing respondents with the people invited on what we know), **corrected** a little (by weighting), and **bounded** (without assumptions, the bounds are too wide to conclude).
> - A difference in **composition** produces a **bias** only if what sets respondents apart is linked to the **quantity measured**.
> - **Clean** according to rules written **before** you see the results, and **document** what you remove.
> - An **NPS** (or any mean) comes with its **confidence interval**; on a few dozen responses, it is unusable.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5, exercises 5.7 to 5.9.


## 5.4 ➕ Going further: questionnaires, sampling designs, and survey biases

> 🧭 **Optional section.** It takes section 5.3 further: how to word the questions, how to choose the people to interview and how many, and which biases lie in wait for a survey. It contains simulations; their truth is known because we programmed it.

### 5.4.1 Asking a question well

A badly asked question produces an answer that cannot be interpreted, even with ten thousand respondents. The flaws always belong to a few families.

| Flaw | Poor wording | Better wording |
|---|---|---|
| **Leading question** | "Like many of our customers, you find our delivery fast, don't you?" | "How would you rate the speed of delivery?" (from "very slow" to "very fast") |
| **Double-barreled question** | "Is the staff friendly and competent?" | two separate questions: friendliness, competence |
| **Vague word** | "Do you often buy from us?" | "How many orders have you placed in the last 12 months?" |
| **Unbalanced scale** | "excellent, very good, good, fairly good, poor" (four favorable options for one unfavorable) | "very dissatisfied, dissatisfied, neither, satisfied, very satisfied" |
| **Impossible answer** | a question about in-store advice put to a website customer | a filter question, or a "not applicable" option |
| **Period too long** | "How much have you spent with us over the last three years?" | "How much did you spend last month?" (or, better, read the purchase history) |
| **Sensitive topic** | "Have you ever returned an item claiming that it was defective?" | indirect wording, or business data instead |

The **order** of the questions matters too: a general question asked **after** a series of detailed questions is influenced by them ("Overall, are you satisfied?" right after three questions about delivery pulls the answer toward satisfaction with delivery). So you ask the most general question first, then the specific ones, and you put personal questions at the end.

The surest way to know whether a wording changes the answers is to **test it**, with a **split-ballot** experiment: draw half of the respondents at random to receive wording A, give wording B to the other half, and compare. Let us simulate an experiment in which the leading wording raises the mean rating by 0.25 point (which is what we program, and what the analyst does not know).

```python
rng = np.random.default_rng(3)
def rating(n, effect):                               # 1-5 scale, mean 3.5 + effect of the wording
    return np.clip(np.round(rng.normal(3.5 + effect, 1.0, n)), 1, 5)
a_, b_ = rating(400, 0.0), rating(400, 0.25)
diff = b_.mean() - a_.mean(); se = np.sqrt(a_.var(ddof=1) / 400 + b_.var(ddof=1) / 400)
print(f"difference B - A: {diff:.2f} point, 95% interval: [{diff - 1.96 * se:.2f}, {diff + 1.96 * se:.2f}]")
```
<!--output-->
```text
difference B - A: 0.27 point, 95% interval: [0.14, 0.41]
```

With 400 respondents per version, the observed difference is 0.27 point, and the confidence interval, from 0.14 to 0.41, excludes zero: the effect is detected. But power depends on the sample size. If we repeat the experiment a thousand times, we detect an effect of 0.25 point in **91%** of cases with 400 respondents per version, and in only **40%** with 100. A small pilot test will therefore miss a slightly leading wording more than half the time: observing no difference does not prove that there is no effect.

### 5.4.2 Sampling designs: whom to interview?

When you cannot (or do not want to) interview everyone, you **draw a sample**. The way you draw it, or **sampling design**, determines both the **precision** of the estimate and its possible bias. There are four main kinds.

- **Simple random sampling**: you draw at random from the list; all samples of the same size have the same chance of being drawn, and so does each person. This is the benchmark.
- **Stratified** sampling: you first divide the population into **strata** (for example, by the previous year's purchases) and draw from each stratum, in proportion to its size. It improves precision **if the strata differ from one another on the quantity measured**.
- **Cluster** sampling: you draw groups (a city, a store) and interview the whole group, which costs less in the field, at the price of precision that is often lower when the members of a group resemble one another.
- **Quota** and **convenience** samples: you interview the people who are easiest to reach until the quotas are filled (as many men as women, for example). There is no random draw: **you cannot compute an honest margin of error**.

Let us compare these designs on the shop. The quantity to estimate is the **mean 2025 spending** of the 3,875 active customers, which we know here (this is the truth: \$341.90). We draw samples of 300 customers under each design, 500 times, and look at the mean and the spread of the estimates. The convenience sample takes the most active customers of 2024, among those we can reach (valid address and consent).

```python
pop = O.spending_2025(orders, lines, cust)
sim = O.simulate_designs(pop, n=300, repetitions=500)
results = pd.DataFrame({"mean of the estimates": sim.mean(), "standard deviation": sim.std(), "bias": sim.mean() - pop["spend_2025"].mean()}).round(1)
print(results.to_string())
```
<!--output-->
```text
               mean of the estimates  standard deviation   bias
simple_random                  342.2                19.3    0.3
stratified                     341.0                16.9   -0.9
cluster                        344.5                20.6    2.6
convenience                    488.3                19.4  146.5
```

Simple random sampling is **unbiased** (its mean is within a dollar of the truth), with a spread of \$19.30. Sampling **stratified** by 2024 spending is also unbiased and a little more precise (\$16.90, or 13% less): past spending predicts the year's spending only moderately, so the strata do not separate the big customers from the small ones very much. **Cluster** sampling (four cities drawn with the same probability, then up to 300 of their customers) is a little more spread out (\$20.60) and **slightly biased** (\$2.60 above the truth, less than 1%): giving a small city the same chance as a large one favors the customers of the small cities, who spend a little more in this file. Drawing cities with probability proportional to their size would correct this flaw; in practice, real clusters are more alike inside, and the loss of precision is greater. Finally, the **convenience** sample is **massively biased**: it estimates \$488 instead of \$342, because it keeps only active, reachable customers, and its spread is the same as that of simple random sampling: nothing in its results signals the error. **It is wrong with great confidence**.


![Four sampling designs compared by simulation: the three random designs bracket the truth; the convenience sample is far from it and does not know it.](figures/ch05-sampling-designs.png)

> 💡 **Intuition.** A convenience sample answers the question "what are the people I have at hand like?", not the question "what are my customers like?". A large biased sample only gives a wrong estimate **more precisely**.

### 5.4.3 How many people should you interview?

To estimate a **proportion** $p$ with a margin of error $e$ (the half-width of the 95% confidence interval), you need

$$n_0=\frac{z^2\,p(1-p)}{e^2},\qquad z=1.96.$$

The product $p(1-p)$ is largest at $p=0.5$, which gives the conservative formula $n_0\approx 0.96/e^2$. For a margin of ±5 points, you need 385 responses; for ±3 points, 1,068; for ±2 points, 2,401; for ±1 point, 9,604. (Always round up to the next whole number: 1,067.1 becomes 1,068, because anything less would not quite meet the margin.) The sample size grows as **the inverse of the square** of the margin: halving the margin takes four times as many responses.

When the population has a known size $N$ and the sample is a sizable part of it, you apply a **correction**: $n=n_0/(1+(n_0-1)/N)$, the **finite population** correction (put the unrounded $n_0$ into it, and round at the end, always up). For the shop's 3,875 customers, a margin of ±3 points takes 837 responses instead of 1,068, and a margin of ±5 points takes 350. With a response rate of 24%, you would have to **invite** 3,484 customers for the first margin (almost the entire population) and 1,457 for the second.

Let us check the formula: we draw 2,000 samples of 837 customers and look at how often the confidence interval contains the true share of customers with a loyalty card (35.6%).

```python
rng = np.random.default_rng(4)
N, n, true_share = len(inv), int(np.ceil(O.n_corr(0.03, len(inv)))), inv["loyalty_card"].mean()
covered = 0
for _ in range(2000):
    ph = inv["loyalty_card"].values[rng.choice(N, n, replace=False)].mean()
    covered += abs(ph - true_share) <= 1.96 * np.sqrt(ph * (1 - ph) / n * (1 - n / N))
print("coverage of the interval:", covered / 2000)
```
<!--output-->
```text
coverage of the interval: 0.947
```

The interval contains the truth in **94.7%** of cases, very close to the advertised 95%: the formula holds, **provided that the draw is random and that everyone invited responds**. If only 24% respond, the formula gives the **statistical** precision but says nothing about nonresponse **bias** (5.3.3).


![Number of responses needed for a proportion, by desired margin of error: halving the margin costs four times as many responses.](figures/ch05-sample-size.png)

### 5.4.4 Survey biases

A **bias** is an error that does not go away when you increase the sample size: it always pulls in the same direction. Here are the main ones, and what can be done about them.

| Bias | Mechanism | Symptom in the data | Remedy |
|---|---|---|---|
| **Selection** | the sample is not drawn at random from the population | the sample differs from the known population | random sampling design, comparison with a reference file |
| **Coverage** | some people are missing from the sampling frame | target population ≠ sampling frame | extend the frame, or say so |
| **Nonresponse** | responding depends on what is being measured | respondents differ from the people invited | reminders, weighting, bounds |
| **Social desirability** | people give the answer that makes them look good | underreporting of frowned-upon behavior | indirect questions, business data |
| **Recall** | people remember badly, especially over long periods | rounding, omissions, telescoping of dates | short period, memory aids, business data |
| **Wording** and **order** | the question steers the answer | difference between two versions tested | split-ballot, pilot |

Two simulations show how large the effect can be.

#### When the response mechanism depends on opinion

In 5.3.4, responding depended little on satisfaction and the bias was negligible. Let us change the mechanism: **unhappy** customers (rating 1 or 2) respond three times as often as the others (45% against 15%), because they have something to say. The population is simulated as in the rest of the chapter; the only change is the probability of responding.

```python
rng = np.random.default_rng(11)
nn = len(inv)
lat = rng.normal(3.6, 0.9, nn) + 0.3 * (inv["channel"] == "Shop").values - 0.25 * (inv["delivery_mode"] == "Pickup point").values
sat = np.clip(np.round(lat + rng.normal(0, 0.7, nn)), 1, 5)
responds = rng.random(nn) < np.where(sat <= 2, 0.45, 0.15)
r = responds.mean()
print(f"response rate {r:.2f} | population mean {sat.mean():.2f} | respondents {sat[responds].mean():.2f} | nonrespondents {sat[~responds].mean():.2f}")
print("observed bias:", round(sat[responds].mean() - sat.mean(), 2), "| (1 - r) × (respondents - nonrespondents gap):", round((1 - r) * (sat[responds].mean() - sat[~responds].mean()), 2))
```
<!--output-->
```text
response rate 0.20 | population mean 3.62 | respondents 3.24 | nonrespondents 3.72
observed bias: -0.39 | (1 - r) × (respondents - nonrespondents gap): -0.39
```

The response rate is only 20%, on the same order as in the real survey, but the respondents' mean (3.24) is **0.39 point below** that of the population (3.62; the gap is computed before rounding): the bias is about 52 times that of section 5.3. The second line checks the formula $(1-r)(\bar y_r-\bar y_n)$ given in 5.3.4, which recovers the bias exactly. The response rate, similar in the two situations, does not tell them apart: **it is the mechanism that matters, not the rate**.

#### Social desirability

Take the question "Have you returned an item that you bought in 2025?". The truth can be read in the returns file: 34.0% of active customers returned at least one. Suppose that **one person in three** who returned an item answers "no" out of embarrassment or forgetfulness (this is a parameter of the simulation, not a measurement).

```python
l25 = lines.merge(orders[["order_id", "customer_id", "order_date"]], on="order_id").query("order_date >= '2025-01-01'")
true_ret = l25.assign(ret=l25["line_id"].isin(ret["line_id"])).groupby("customer_id")["ret"].any()
samp = true_ret.sample(800, random_state=5)
says_yes = samp & (np.random.default_rng(5).random(800) > 1 / 3)
print("true share:", round(true_ret.mean(), 3), "| in the sample:", round(samp.mean(), 3), "| reported:", round(says_yes.mean(), 3))
```
<!--output-->
```text
true share: 0.34 | in the sample: 0.336 | reported: 0.226
```

The true share is 34.0%; the sample of 800 contains 33.6%, and **22.6%** report it. The survey **underestimates** by a third a behavior that is sitting in the shop's own files. The lesson is not to give up on surveys, but to **keep surveys for what business data do not give** (opinions, reasons) and to read behavior in the business files.

> ✅ **Key takeaways.**
> - Ask questions that are **neutral, simple, with a single idea and a balanced scale**; test two wordings with a **split-ballot** when the stakes justify it, with enough people for the test to have power.
> - **Random sampling** (simple, stratified) lets you compute a margin of error; **quotas and convenience do not**. Stratifying helps only if the strata separate the quantity measured.
> - Margin of error of a proportion: $e\approx1.96\sqrt{p(1-p)/n}$; **halving the margin costs four times as many responses**; correct for a finite population.
> - A **bias** does not shrink when the sample grows. The **response mechanism** matters more than the response rate.
> - When **business** data exist, they beat a statement for measuring behavior; surveys are for **opinions**.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercises 5.10 and 5.11.


## 5.5 ➕ Going further: open sources, APIs, and web scraping

> 🧭 **Optional section.** It shows how to **collect** data that are not in your files: an open dataset, an API, a web page. Everything that is "collected" here comes from a **local mini-server** (`build/tools_ch05.py`, address `127.0.0.1`) that plays the part of a website: no outside network access is needed and nothing leaves your machine. The tools are the ones you would use on a real site; the rules of politeness and law apply in the same way.


### 5.5.1 Open data

**Open data** are datasets published, usually by a government agency, a statistics office, or a local authority, **that anyone may reuse**, under a license that says how. They usefully complete a business's own files: city populations, incomes, weather, calendars of public holidays, maps. Three precautions are in order before you use them.

1. **Read the description** of the dataset: who produced it, when it was last updated, on which population and period, under which **license**.
2. **Check the definition** of the variables: a "median income" may be before or after tax, per household or per person.
3. **Cite the source** and the download date in your report, as you would for any reference.

The demonstration server publishes a fictional dataset on the region's twenty cities, with its metadata, in three formats.

```python
meta = requests.get(url + "/open/cities.meta.json").json()
print(meta["license"], "|", meta["source"], "| last updated:", meta["last_updated"])
csv_ = pd.read_csv(url + "/open/cities.csv")
json_ = pd.DataFrame(requests.get(url + "/open/cities.json").json())
print(csv_.head(3).to_string(index=False)); print("same content in CSV and in JSON:", csv_.equals(json_))
```
<!--output-->
```text
Fictional open license v1 | Fictional statistics office | last updated: 2025-06-30
  city  population  median_income
City A       84500          19500
City B       82500          23000
City C       59600          21300
same content in CSV and in JSON: True
```

The three common formats differ as follows.

- **CSV** (values separated by commas or semicolons) is the simplest: one row per observation, readable by a spreadsheet. It carries neither the types nor any nested structure.
- **JSON** is a text format for **structured** data (objects, lists), very common in APIs; it lets you nest lists inside objects.
- **XML** is an older, wordier format based on tags, still common in public administration.

The same content can be read in all three ways, and the result must be identical; checking this equality is a good habit.

```python
import xml.etree.ElementTree as ET
root = ET.fromstring(requests.get(url + "/open/cities.xml").text)
xml_ = pd.DataFrame([{"city": e.get("name"), "population": int(e.findtext("population")), "median_income": int(e.findtext("median_income"))} for e in root])
print("same content in XML:", xml_.equals(csv_))
```
<!--output-->
```text
same content in XML: True
```

Now let us enrich the shop's customers with these data: how many customers does the shop have per thousand inhabitants in each city?

```python
by_city = cust.groupby("city").size().rename("customers").reset_index().merge(csv_, on="city")
by_city["customers_per_1000"] = (1000 * by_city["customers"] / by_city["population"]).round(1)
print(by_city.sort_values("customers_per_1000", ascending=False).iloc[[0, 1, 2, -3, -2, -1]][["city", "customers", "population", "customers_per_1000"]].to_string(index=False))
```
<!--output-->
```text
  city  customers  population  customers_per_1000
City E        483       36100                13.4
City D        557       45400                12.3
City F        381       32600                11.7
City R         71       11300                 6.3
City T         50        8000                 6.2
City S         59       10600                 5.6
```

The shop has between 5.6 and 13.4 customers per thousand inhabitants, depending on the city: its **penetration** varies by a factor of 2.4 between the best city and the worst. This is a piece of information that neither the sales nor the population gave on their own; it tells you where the shop is well established, where it is less so, and therefore where a campaign may have potential. The join is made on the **name of the city**: in practice, you have to check that both files write the names in the same way (accents, capitals, hyphens), a problem that Volume II covers in detail.

### 5.5.2 Querying an API

An **API** (*application programming interface*) is an entrance **designed for programs**: instead of laying out a page for a human, a site exposes data in a regular format. A **REST** API rests on a few conventions.

- Each **resource** (products, orders) has an **address** (URL), for example `/api/v1/products`.
- You read it with the **GET** method. **Parameters** can be added at the end of the address: `?page=2&per_page=25`.
- The response is a **status code** and a **body**, usually JSON.
- The codes to know: **200** (success), **400** (malformed request), **401** (unauthorized: missing or invalid key), **404** (resource not found), **429** (too many requests), **500** (server error).
- An **API key**, sent in a header, identifies the caller; a **rate limit** protects the server by refusing requests that come too often; **pagination** cuts large results into pages.

The following figure sums up the conversation we are about to have.


![The conversation with the API: a request without a key is refused (401), a valid request returns a page of results, and a request that comes too fast receives a 429 and has to wait.](figures/ch05-api.png)

Let us start with a manual call, without a key, then with one.

```python
r1 = requests.get(url + "/api/v1/products")
print(r1.status_code, r1.json())
key = {"X-API-Key": "demo-key-123"}
r2 = requests.get(url + "/api/v1/products", headers=key, params={"page": 1, "per_page": 25})
body = r2.json()
print(r2.status_code, {k: body[k] for k in ("page", "per_page", "total", "pages", "next")}); print(body["data"][0])
```
<!--output-->
```text
401 {'error': 'missing or invalid API key'}
200 {'page': 1, 'per_page': 25, 'total': 120, 'pages': 5, 'next': '/api/v1/products?page=2&per_page=25'}
{'product_id': 1, 'name': 'Saucepan nordic', 'category': 'Cookware', 'selling_price': 42.9}
```

Without a key, the server answers **401** and an error message in JSON; with the key, **200** and a body that contains the first page: 25 products out of 120 in total, spread over 5 pages, with the address of the next page. To get everything, you have to **go through the pages**. The server limits the rate: it accepts three requests per second, then answers **429** with the `Retry-After` header (here, the number of seconds to wait; some servers put a date in it). A well-behaved client **obeys**; a client that insists or works around the limit risks being banned.

```python
def all_pages(path, headers, per_page=25):
    api_products, page, tries_429 = [], 1, 0
    while page:
        r = requests.get(url + path, headers=headers, params={"page": page, "per_page": per_page})
        if r.status_code == 429:
            tries_429 += 1; time.sleep(int(r.headers["Retry-After"])); continue
        r.raise_for_status()
        body = r.json(); api_products += body["data"]
        page = page + 1 if body["next"] else None
    return pd.DataFrame(api_products), tries_429
before = len(server.log)
df_api, n429 = all_pages("/api/v1/products", key, per_page=10)
print(len(df_api), "products in", Counter(s for _, s in server.log[before:])[200], "successful requests; at least one 429 refusal met:", n429 > 0)
```
<!--output-->
```text
120 products in 12 successful requests; at least one 429 refusal met: True
```

With ten products per page, it takes 12 successful requests to retrieve the 120 products, and the server gave us **at least one 429 refusal** along the way (the exact number depends on when you start, since the limit is measured in seconds): at each refusal, the program waited for the time announced, then resumed at the same page. The loop also does two important things: it **stops** the pagination when the `next` field is empty, and it **raises an error** (`raise_for_status`) for any unexpected code, instead of carrying on silently with incomplete data.

We still have to **check** what we received. An unchecked collection is a source of invisible errors: we check the number of rows, the uniqueness of the key, and, here, the agreement with the catalog the business already has.

```python
check = df_api.merge(prod[["product_id", "selling_price"]], on="product_id", suffixes=("_api", "_file"))
print("rows:", len(df_api), "| unique identifiers:", df_api["product_id"].is_unique, "| prices identical to the file:", bool((check["selling_price_api"] == check["selling_price_file"]).all()))
```
<!--output-->
```text
rows: 120 | unique identifiers: True | prices identical to the file: True
```

> 🧭 **In practice.** Four habits prevent most incidents: **read the documentation** of the API (limits, authentication, versions); **never write the key in shared code** (read it from an environment variable); **record the date and version** of what you collected; **keep the raw responses** before transforming them, so that you can redo the analysis if the API changes.

### 5.5.3 Web scraping

When there is neither an API nor a file to download, you can sometimes **read the web page** that a human would see: this is **web scraping**. You download the page's **HTML** code, then locate the tags that hold the information you want. It is powerful, but fragile and subject to rules: before you write a line of code, you must ask whether you **have the right** to do it and whether you **can do it politely**.

#### The rules of the game

In a `robots.txt` file at its root, a site publishes the rules it asks robots to follow: the disallowed paths, and sometimes a minimum delay between two requests. This file is not a law, but it is the **convention**: ignoring it is impolite, and sometimes opens the door to a dispute. Python's `urllib.robotparser` module reads it.

```python
from urllib.robotparser import RobotFileParser
rp = RobotFileParser(url + "/robots.txt"); rp.read()
print("catalog allowed:", rp.can_fetch("*", url + "/catalog"), "| internal stock allowed:", rp.can_fetch("*", url + "/private/stock"), "| requested delay:", rp.crawl_delay("*"), "s")
```
<!--output-->
```text
catalog allowed: True | internal stock allowed: False | requested delay: 1 s
```

The catalog is allowed, the `/private/stock` path is disallowed, and the site asks for one second between two requests. We will follow these rules. A site's **terms of use** (which cannot be read in `robots.txt`) may forbid automated collection or commercial reuse: read them **beforehand**, and keep a record that you did.

#### Reading a page

Here is the code of one product card in the demonstration catalog, as returned by `requests`.

```python
html = requests.get(url + "/catalog?page=1").text
print(html.split("\n")[2])
```
<!--output-->
```text
<div class="product" data-id="1"><h2 class="name">Saucepan nordic</h2><span class="category">Cookware</span><span class="price">$42.90</span></div>
```

The **BeautifulSoup** library parses the HTML and lets you look up tags by their name or their **class**. Extracting the page takes a few lines.

```python
from bs4 import BeautifulSoup
def read_page(html):
    soup = BeautifulSoup(html, "html.parser")
    return [{"product_id": int(c["data-id"]), "name": c.select_one(".name").text, "category": c.select_one(".category").text,
             "selling_price": float(c.select_one(".price").text.replace("$", "").replace(",", "").strip())} for c in soup.select("div.product")]
print(read_page(html)[:2])
```
<!--output-->
```text
[{'product_id': 1, 'name': 'Saucepan nordic', 'category': 'Cookware', 'selling_price': 42.9}, {'product_id': 2, 'name': 'Skillet matte', 'category': 'Cookware', 'selling_price': 38.9}]
```

Next, we go through the pages **while identifying ourselves and respecting the requested delay**, then check the result against the API.

```python
who = {"User-Agent": "shop-analysis-bot (contact: data@shop.example)"}      # says who is asking, and how to reach you
def scrape(path, pages=12, delay=1.0):
    rows_ = []
    for p in range(1, pages + 1):
        rows_ += read_page(requests.get(url + path, params={"page": p}, headers=who).text); time.sleep(delay)
    return pd.DataFrame(rows_)
df_web = scrape("/catalog")
print(len(df_web), "products read from the pages |", "identical to the API:", bool(df_web.sort_values("product_id").reset_index(drop=True)[["product_id", "selling_price"]].equals(df_api.sort_values("product_id").reset_index(drop=True)[["product_id", "selling_price"]])))
```
<!--output-->
```text
120 products read from the pages | identical to the API: True
```

The 120 products read from the pages are identical to those of the API (same identifiers, same prices): the collection is **verified**. In this example, the API is simpler, faster, and more stable than reading the pages: **when an API exists, it is the one to use**.

#### Fragility

A scraper depends on the **structure** of the page, which a webmaster can change at any time, without warning. The demonstration server publishes a second version of the catalog, `catalog-v2`, which contains the same products with different tags.

```python
v2 = requests.get(url + "/catalog-v2", params={"page": 1}).text
print("products found by the same code on the new version:", len(read_page(v2)))
```
<!--output-->
```text
products found by the same code on the new version: 0
```

The program does not crash: it finds **0 products** and carries on. This is the worst case, a **silent** failure: an analysis built on this result would be empty, and nobody would notice. Hence the golden rule: **all scraping comes with checks** (expected number of rows, plausible values, comparison with the previous collection) that stop the program when something has changed.

```python
def read_page_safely(html, expected=10):
    rows_ = read_page(html)
    if len(rows_) != expected:
        raise ValueError(f"page structure changed? {len(rows_)} products found, {expected} expected")
    return rows_
try:
    read_page_safely(v2)
except ValueError as e:
    print("Alert:", e)
```
<!--output-->
```text
Alert: page structure changed? 0 products found, 10 expected
```

### 5.5.4 Ethics and law

Automated collection raises questions that code does not settle, and that you deal with **before** coding. The principles below are general; the exact rules depend on the country and the applicable law, and should be checked by the right person in the business.

- **Respect the terms of use and `robots.txt`.** An explicit ban on automated collection or commercial reuse is to be respected, even if you **can** technically get around it.
- **Do not overload** the server: a delay between requests, off-peak hours, no uncontrolled parallel collection. A robot that is too fast looks like an attack.
- **Avoid personal data.** Collecting names, signed reviews, or profiles falls under data protection rules, even if this information is public: it keeps its original purpose.
- **Identify yourself.** An honest robot says who it is (an explicit `User-Agent` header with a contact); the terms may require a key.
- **Cite the source and the date**, and do not redistribute data protected by copyright or by a database right.
- **Prefer the official route**: an API, an open file, a partnership. It is more stable, faster, and legitimate.

> ✅ **Key takeaways.**
> - Read **open data** along with their **description** (producer, date, license, definitions), and cite them; the same content can be read as **CSV, JSON, or XML**.
> - An **API** is called with a **key**, **parameters**, and **pagination**; handle the codes **200, 401, 404, 429, 500** explicitly; **obey** `Retry-After`.
> - **Check** every collection (number of rows, unique keys, agreement with another source) and keep the **raw response**.
> - **Scraping** is the last resort: read `robots.txt` and the terms of use, space out your requests, and add **checks** that stop the program when the page changes.
> - **Always prefer the official route** (API, open file) to scraping pages.

> 📒 **Practice.** Workbook, chapter 5: applications 5.7 and 5.8, exercise 5.12.


## Chapter 5 summary

You can now:

- **classify** a variable (nominal, ordinal, discrete or continuous quantitative, binary, date, text, identifier), give it a **level of measurement** (nominal, ordinal, interval, ratio), and deduce its **legitimate summaries**; explain why the mean of an identifier makes no sense and why that of an opinion scale calls for caution;
- **check** that a technical type matches the statistical type, read a file without losing a zero or a date, and tell apart a cell that is **not applicable**, **deliberately empty**, or **missing**;
- recognize the **grain** of a table and avoid **double counting** (a number of lines is not a number of orders);
- sort a source by its **origin**, its **mode of production**, and its **population**, draw up its **identity card** and check the relationships between tables, **document the rights** (ownership, license, personal data, consent), and be wary of a pseudonymization that could be mistaken for anonymization;
- follow the **steps of a survey** (objective, population, sampling frame, sample, questionnaire, pilot, fieldwork, analysis) and tell apart the **types of questions**;
- **measure** nonresponse by comparing respondents with the people invited, **correct** it by weighting, **bound** it without assumptions, **clean** a survey (duplicates, straight-lining), and give an NPS its **confidence interval**;
- (optional) **word** neutral questions and **test** a wording with a split-ballot, **compare** sampling designs, **size** a sample, name the **survey biases** and measure how large they are;
- (optional) **read** open data along with their description, **query an API** that is paginated and rate-limited, **scrape** a web page **politely**, and check it against another source.

The chapter put numbers on ideas that people like to repeat without measuring them:

| Question | What we measured |
|----------------------|--------------------------------------|
| Mean satisfaction, 958 raw responses | 3.64 out of 5; after cleaning, 3.58 |
| Response rate | 24.0% (931 distinct responses for 3,875 people invited) |
| **Built-in** nonresponse bias | about 0.01 point (truth: 3.607; expected among respondents: 3.615) |
| Bounds on satisfaction **without assumptions** | from 1.63 to 4.67: unusable |
| NPS after cleaning | −21.1 points, interval from −26.5 to −15.7 |
| Customers who are unique on city + birth year | 3.4%: pseudonymization is not anonymization |
| Convenience sample against the truth | \$488 estimated instead of \$342 |
| Responses for a margin of ±3 points (population of 3,875) | 837 |
| Reported share of customers who returned an item, with one third underreporting | 22.6% against a true 34.0% |

The idea of the chapter fits in one sentence: **a number is worth only what produced it**: the measurement (type, level, grain), the source (population, rights), the collection (who responded, how the question was asked). The owner has an answer: yes, the 3.64 rating can be trusted **here**, because we were able to compare the respondents with the people invited, and because we know the built-in truth. Without that comparison, nobody could have said so. In real life, you will not have the truth: you will be left with the comparison with what you know about the nonrespondents, weighting, bounds, and honesty about the limits.

> 🧭 **In practice: five questions before you believe a number.**
> 1. **What does it measure**, on what scale, and does this calculation make sense at this level of measurement?
> 2. **What is the grain** of the table I computed it from, and did I count anything twice?
> 3. **Where do the data come from**, who is not in them, and am I allowed to use them?
> 4. **Who responded** (or was observed), and how do the absent differ?
> 5. **How uncertain is it**: confidence interval, possible bias, and written assumptions?

This chapter completes the foundations. Volume II, *Data Preparation*, takes these data as they arrive, imperfect, and teaches you to **clean, transform, and make them reliable** before the analysis.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.8 (a table's identity card, types at reading, the grain trap, cleaning the survey and the NPS, respondents against people invited, sampling designs, a paginated API, polite scraping) and exercises 5.1 to 5.12.


---

# Key Points

> "A number without its source is an opinion."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (a first analysis, from the raw file to the summary table) and a forty-question **self-assessment** are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: eight steps, from reading a messy export to the message for the owner, a variant on the satisfaction survey, then forty questions with solutions.

## The key points, chapter by chapter

| Chapter | What you should take away |
|---|---|
| **1. Statistics Essentials** | A summary covers the **center**, the **spread**, and the **shape**; for skewed amounts, the **median** and the quartiles say more than the mean. The normal distribution is a tool, not a law of nature. A **sample** gives an estimate surrounded by an **error** (standard error, confidence interval) that size reduces, but size never removes **bias**. A **correlation** is not a cause: the season explains most of the link between advertising and sales. ➕ Percentages and points, growth rates, weighted averages, margin, sales tax, rounding. |
| **2. Excel** | A spreadsheet is a **reliable calculation tool** if it is structured: tidy data (one row, one observation), separate calculations, assumptions kept apart, checks. Master references (`$`), conditional functions, `XLOOKUP`/`INDEX`+`MATCH`, text, and dates; the **pivot table** summarizes in a few clicks but must be **refreshed**; **Power Query** records a cleaning job that you can **replay**. ➕ Power Pivot and DAX, VBA, Google Sheets. The formulas in this volume are checked with LibreOffice, not with Excel. |
| **3. SQL** | A query is read in its **logical order**: `FROM`, `WHERE`, `GROUP BY`, `HAVING`, `SELECT`, `ORDER BY`. The **grain** of a table governs everything; a one-to-many **join** followed by a sum **counts things more than once**. **Window functions** rank, compare, and accumulate without losing the detail; **CTEs** name the steps. Every important query is **cross-checked** with a second tool. ➕ Indexes, execution plans, SQL injection; dialects (PostgreSQL, MySQL, SQL Server, Oracle). |
| **4. Python and R** | An analyst **describes a calculation** rather than redoing it by hand: read (types, separators, encoding), filter, group, join, reshape (wide/long). pandas and the tidyverse say the same thing with a different syntax; a **notebook** is reliable only if it reruns from top to bottom. ➕ ggplot2, Shiny, NumPy, polars, Jupyter. |
| **5. Data Types, Collection, Surveys** | A column has a **type** and a **level of measurement** that decide what you may calculate; a tidy table has a **grain**. Every source has an identity card (freshness, rights, **bias**). A survey is **designed** (objective, population, questions, pilot); the **response rate** and the nonresponse **mechanism** matter more than the number of responses; an **NPS** comes with an interval. ➕ Sampling designs, sample size, APIs and web scraping within the rules. |
| **Project (workbook)** | Understand the tables → read a raw file → **reconcile** → calculate the summary with three tools → metrics (average order value, returns, margin) → verifiable workbook → chart → five-line **message** with its limits. |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **A question before a tool.** Excel, SQL, Python, and R answer the same question; you choose according to the size of the data, how often the work is repeated, and the audience.
> 2. **The grain first.** Knowing what one row represents prevents double counting, the most frequent and most silent error.
> 3. **Two tools are better than one.** A total cross-checked with SQL and pandas (or with a spreadsheet) is worth more than a single total, even a correct one: a discrepancy is a signal.
> 4. **An average has to be justified.** Median, weighting, average of averages, order value on the total: each summary answers a specific question.
> 5. **What you observed is not what happened.** Sampling bias, nonresponse, partial source: always ask *who* is in the data.
> 6. **Redo, document, doubt.** A result that cannot be redone is worth nothing; a result without its limits is a slogan.

## What now?

You can now **read data, query them with four tools, summarize and measure uncertainty, collect properly, and deliver a first verified analysis**. **Volume II** is devoted to what comes before any serious analysis: **preparing the data** (missing values, outliers, duplicates, merges, quality, reconciliation, documentation). To practice until then, redo the volume project with another quarter or another channel.

> ✅ **Key takeaways, quite simply.** An analyst sells **trust** as much as numbers: knowing where the number comes from, what it measures, how it was cross-checked, and what it does not say.
