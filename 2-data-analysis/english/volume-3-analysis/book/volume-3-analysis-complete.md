# Introduction: From the Business Question to the Right Method

> "A good analysis starts with a precise question, and ends with a sentence you can defend."

## One question, several ways to answer it

The first two volumes prepared the ground. Volume I gave you the tools (basic statistics, spreadsheets, SQL, Python and R, data collection); Volume II taught you to **make your data reliable**. What is left is the thing you were hired for: **answering questions**.

One Monday morning, the owner writes to you:

> "*Did the January promotion work? I have the feeling that revenue did not move, but the store was full.*"

This question hides several others. "Did we sell more?" asks for a **comparison**. "Was it the promotion that made people buy?" asks for an **explanation**. "Should we run one again in July?" asks for a **decision**. Each verb calls for a different method, and that is what this whole volume is about: **learning to connect the question you are asked to the method that answers it, and to say what the result allows you to conclude**.


## Five types of questions

Almost every business question belongs to one of these five types. Recognizing them is an analyst's first skill.

| Type of question | Example for the shop | What you do | Where in the volume |
|---|---|---|---|
| **Describe** | "What happened in 2025?" | summarize, explore, spot anomalies | chapter 1; 6 (metrics); 8 (Pareto) |
| **Compare** | "Is the new email subject line better?" | test a difference, and measure its uncertainty | chapter 2; ➕ 7, ➕ 8 |
| **Explain** | "What makes sales go up and down?" | isolate the effect of each factor | chapter 3; 4; ➕ 7, ➕ 10 |
| **Forecast** | "How much will we sell in December?" | extend a trend, with a margin of error | chapter 5; ➕ 13 |
| **Decide** | "Should we run the promotion again?" | put numbers on the options and their risks | chapter 6; ➕ 9, ➕ 13 |

Two remarks. First, **these types follow one another**: you describe to know what to compare, you compare before you explain, you explain before you forecast, and you forecast in order to decide. Second, **the type of question sets the level of proof required**: to describe, an exact calculation is enough; to compare, you have to measure uncertainty; to explain, you have to watch out for hidden causes; to decide, you have to put a number on what you stand to lose if you are wrong.

## The cycle of an analysis

A well-run analysis always follows the same thread, even when nobody writes it down.

| Step | Question to ask yourself | Typical pitfall |
|---|---|---|
| **1. The question** | What does this person want to know, and to decide what? | answering a different question from the one that was asked |
| **2. The hypothesis** | What, in my view, could explain the answer? | writing no hypothesis and looking for "whatever comes out" |
| **3. The data** | Do they have the right period, the right grain, the right definition? | data that do not measure what you think they measure |
| **4. The method** | What is the **simplest** method that answers the question? | a sophisticated method for a question that does not need one |
| **5. The result** | What does it say, and with how much uncertainty? | a number with no interval and no comparison |
| **6. The decision** | What do we conclude, and what can we not conclude? | claiming more than the data allow |

Step 4 deserves a word: **the simplest method that answers the question is almost always the right one**. A well-chosen average is worth more than an opaque model, and a readable chart is more convincing than a page of coefficients. Richer methods (regression, segmentation, simulation) are justified when the question demands them, not because we like them.

## A worked example: the promotion that "brings in nothing"

Let us take the owner's question back to the shop's data. The promotion is flagged, day by day, in `daily_activity.csv` (column `promo_active`). First approach, and the most natural one: **compare the average of the promotion days with the average of the other days**.

```python
raw = days.groupby("promo_active")[["order_count", "revenue"]].mean().round(1)
print(raw)
```
<!--output-->
```text
              order_count  revenue
promo_active                      
0                    32.8   3338.5
1                    35.4   3300.1
```

Promotion days bring in **about as much** as the others: average revenue is even slightly lower. The owner was right to wonder. But **should we conclude that the promotion is useless?** Not so fast. Three things are mixed together in this number.

1. **The price goes down.** A 20% discount reduces the amount of each order: the average order with the promotion code is lower than the others.
2. **The season plays a part.** The promotions take place in January, in late June and early July, and in late November: periods when the underlying activity is **low** (except November). Comparing these days with a yearly average compares slow days with ordinary ones.
3. **The day of the week and the weather** play a part too, but a smaller one.

```text
average order without the promotion: 101.91 | with the SALE code: 83.35 | difference: -18.2%
share of promotion days: January 0.68 | July 0.45 | March 0.0
average orders per day: January 28.3 | December 55.9
```

The numbers confirm the first two points: an order with the promotion code is worth **\$83.35** on average, against **\$101.91** (−18.2%), and the season is very uneven (28.3 orders per day on average in January, 55.9 in December), while **68% of the days in January** are promotion days, against none in March.

To **isolate** the effect of the promotion, we compare days that are **comparable**: same month, same day of the week, same trend. That is what a regression does (chapter 3); here, a model of the logarithm of the number of orders, with the month, the day of the week, the trend, and the rain as control variables.

```python
formula = "{} ~ promo_active + C(month) + C(weekday) + t + rain_mm"
for y in ["order_count", "revenue"]:
    m = smf.ols(formula.format(f"np.log({y})"), data=days).fit()
    lo, hi = np.exp(m.conf_int().loc["promo_active"]) - 1
    effect = np.exp(m.params["promo_active"]) - 1
    print(f"{y:12s} effect of the promotion: {effect:+.1%}  [{lo:+.1%}, {hi:+.1%}]")
```
<!--output-->
```text
order_count  effect of the promotion: +19.4%  [+14.7%, +24.2%]
revenue      effect of the promotion: +8.7%  [+3.2%, +14.6%]
```

Once the season is neutralized, **the promotion increases orders by about 19%** (95% confidence interval: 15% to 24%; chapter 3 widens it a little, by taking into account the links between consecutive days) and revenue by about 9%. Volume goes up, but the price goes down: the discount **wipes out more than half** of the gain, and the slow season hides the rest, which explains the owner's impression.


![Gap between promotion days and the other days: raw comparison (gray) and comparison at equal month, day of the week, trend, and rain (blue). The second one reveals a +19% effect on orders.](figures/ch00-promotion.png)

The **built-in truth** in these data (docstring of `shop_data_a1.py`) is an effect of **+18%** on the number of orders on promotion days: the adjusted analysis recovers it (+19%), while the raw comparison (+8%) recovers **less than half** of it and could make you believe that the promotion failed. Remember the lesson: **a raw number answers the question "what happened?", not the question "what caused it?"**.

## Correlation, causation, experiment

This example raises the central problem of analysis. Two quantities that vary together (the promotion and the sales) can do so for several reasons, and only the first one means that acting on A changes B.

- **A causes B**: the promotion brings customers in.
- **B causes A**: you launch a promotion because sales are falling.
- **A third factor causes both**: the season pushes sales down **and** decides when the promotions take place. This is **confounding**, the most frequent case.
- **Chance**: with few data, random variations look like a link.

To **establish** a cause, there are two routes. The first is the **experiment**: you decide yourself, **at random**, who receives the treatment (a promotion, a new subject line, a new checkout page), and you compare; randomness makes the groups comparable on everything else. This is the principle of the **A/B test** (chapter 2). The second is the **adjusted observation**: you did not choose, but you use calculation to neutralize the factors that blur the picture (regression, chapter 3). It gives useful estimates, never as solid as an experiment: there is always a factor you did not measure.

> 💡 **Intuition.** To observe is to look at what the world did. To experiment is to do something and look at what happens. In the first case, you never fully know why the groups differ; in the second, you do know, because you are the one who made them.

## Uncertainty and honesty

A number in an analysis almost always has **two parts**: an estimate ("+19%") and its **margin of uncertainty** ("from +15% to +24%"). Keeping quiet about the second one is the most common fault in analysis reports, and the most expensive: it turns a "probably" into a "certainly".

This volume follows a simple writing rule. For each result, the analyst writes:

1. **what was measured** (the precise definition, the period, the scope);
2. **how much** (the estimate and its interval);
3. **what this allows us to conclude**;
4. **what this does not allow us to conclude** (the possible cause nobody studied, the small sample, the short period).

The fourth line is the hardest to write, and the most valuable to the person who decides. An analysis that says "I cannot settle this with these data, here is what it would take" is **better** than an analysis that settles the matter without the right to do so. We will see examples with numbers: an A/B test whose real effect exists but cannot be detected (chapter 2), a correlation that almost vanishes once the season is taken into account (chapter 2), an unexplained pay gap to handle with care (chapter 12).

## How to read this volume

The volume has **six core chapters** and **seven supplementary chapters**. The first six form a path: explore (1), compare and test (2), explain with regression (3), segment customers and follow cohorts (4), analyze time series (5), and build the metrics that let you steer all of this (6). Chapters 7 to 13 apply these tools to specific **areas** (budget variances, Pareto and benchmarking, finance, marketing and web, operations, human resources, scenarios): read them as you need them, in any order.

Inside each chapter, the numbered sections form the **core path**; those marked ➕ are optional. Each chapter opens with one of **the owner's questions** and closes with a **summary**. The **workbook** extends each chapter with guided applications and exercises with solutions; the book points to it with 📒 lines.

> 🧭 **In practice.** If you are short of time, read chapter 1 (explore before you conclude), section 2.2 (A/B tests), and section 3.2 (reading coefficients without getting them wrong). These are the three places where analysis errors cost the most.

One last point of honesty. **All the data are simulated**, including the book's "real" results: they illustrate a method and say nothing about actual retail. Some datasets are small (human resources, for example), and the chapters say so when it changes the conclusions. Nothing in this volume is financial, legal, or personnel management advice.

> ✅ **Key takeaways.** An analysis connects a **question** to a **method**, calculates a **result with its uncertainty**, and says what it **allows** and **does not allow** you to conclude. A raw number describes; to explain, you have to compare what is comparable; to decide, you have to put a number on what a mistake would cost.


# The Volume's Map, Data, and Environment

This section opens the volume with four things: the **map of the chapters**, the **catalog of datasets** (with, for each one, what we know about it in advance), how to use the **truth files**, and the **environment** you need to redo all the calculations.

## The volume's map

Each chapter answers one of the owner's questions. Chapters 1 to 6 form the core path and are best read in order; the sections marked ➕ are optional, and chapters 7 to 13 are **entirely supplementary**: read them as you need them.

| Chapter | Question asked | Contents |
|---|---|---|
| **1. Exploratory Data Analysis** | "What do these data really contain?" | univariate, bivariate, and multivariate analysis, patterns and anomalies; ➕ EDA checklist |
| **2. Hypothesis Tests, A/B Tests, and Correlation** | "Does the new email work better?" | essential tests, designing and reading an A/B test, correlation; ➕ test catalog; ➕ power and sample size |
| **3. Regression for Business Questions** | "What makes my sales go up and down?" | linear regression, reading coefficients, ➕ logistic regression |
| **4. Segmentation and Cohort Analysis** | "What types of customers do I have, and do they stay?" | segmentation, cohorts; ➕ RFM, customer lifetime value, churn; ➕ funnels |
| **5. Time Series and Trend Analysis** | "How much will we sell in December?" | trend, seasonality, moving averages, simple forecasts; ➕ planning |
| **6. KPI Design and Metric Frameworks** | "Which numbers should I follow every week?" | a good metric, metric trees, targets and thresholds |
| **➕ 7. Variance and Root-Cause Analysis** | "Why did we miss the budget?" | budget versus actual, price-volume-mix, causes |
| **➕ 8. Pareto, ABC Analysis, and Benchmarking** | "Where should I focus my efforts?" | Pareto, ABC analysis, internal and external comparison |
| **➕ 9. Financial Analysis** | "Is the shop profitable?" | income statement, balance sheet, ratios, break-even point |
| **➕ 10. Marketing and Web Analytics** | "Where do my customers come from, and does my advertising money pay off?" | sessions, funnel, acquisition cost, attribution |
| **➕ 11. Operations and Supply Chain Analytics** | "Why are deliveries late?" | service level, inventory, suppliers |
| **➕ 12. HR Analytics** | "Why do people leave?" | turnover, pay and equity, predicting departures |
| **➕ 13. Sensitivity Analysis, Simulation, and Scenarios** | "What if our purchase prices went up by 5%?" | tornado chart, Monte Carlo, scenarios |
| **Volume project (workbook)** | "Answer a real question, from end to end" | one question, data, a method, a recommendation |

## The datasets

Everything is **simulated**, with fixed seeds, by the script `build/analysis_data_a3.py`: your results will be identical to the book's. The script starts from the shop's database of Volumes I and II (customers, orders, lines, returns, daily activity), taken over **unchanged**, and adds datasets made for analysis: A/B tests, web sessions, budget, accounts, logistics, human resources. These datasets are **already clean**: cleaning was the subject of Volume II; here we analyze. No data come from a real company.


Here is the catalog. The "Chapters" column lists the chapters of the book whose calculations read the file.

| File | Contents | Rows | Chapters | Truth known? |
|--------------------------------|------------------------------|---------|-------------|---------------|
| `customers.csv` | customers (signup, birth year, city, acquisition channel, loyalty card) | 6,000 | 1, 2, 4, 6, 8, 10 | yes (Volume I) |
| `products.csv` | catalog (category, price, purchase cost, supplier) | 120 | 1 to 4, 6 to 11, 13 | yes |
| `orders.csv` | one row per order (date, customer, channel, delivery, promo code) | 36,395 | 1 to 10, 13 | yes |
| `order_lines.csv` | one row per item in an order | 83,905 | 1 to 11, 13 | yes |
| `returns.csv` | returned lines | 5,002 | 1 to 4, 6, 8, 11, 13 | yes |
| `daily_activity.csv` | one row per day: orders, revenue, weather, promotion, advertising | 1,096 | 1, 2, 3, 5, 6, 7, 13 | yes (built-in effects) |
| `daily_incidents.csv` | the same series with **injected incidents** | 1,097 | 1, 5 | yes (see "The truth files") |
| `ab_email.csv` | test of an email subject line (A versus B) | 12,000 | 2 | yes (true effect known) |
| `ab_site.csv` | test of a new checkout page | 38,622 | 2 | yes (true effect known) |
| `web_sessions.csv` | website sessions in 2025: source, device, funnel | 127,022 | 2, 4, 6, 8, 10, 13 | partly |
| `campaigns.csv` | monthly advertising spend by source | 36 | 6, 9, 10, 13 | yes |
| `budget_actual_2025.csv` | budget and actuals by month, category, and channel | 216 | 6, 7 | yes |
| `industry_benchmark.csv` | **fictional** median and quartiles of an industry | 12 | 6, 8, 9 | by construction |
| `monthly_income_statement.csv` | monthly income statement (36 months) | 36 | 6, 8, 9, 13 | yes |
| `annual_balance_sheet.csv` | balance sheet 2023–2025 | 3 | 6, 8, 9 | yes |
| `deliveries.csv` | deliveries of the Website and Social orders | 19,420 | 1, 6, 8, 11, 13 | yes (carriers) |
| `purchase_orders.csv` | orders placed with suppliers, and lead times | 1,500 | 11 | yes (Supplier E) |
| `daily_stock.csv` | stock level of 20 products in 2025 | 7,300 | 6, 7, 8, 11 | yes |
| `employees.csv`, `employee_years.csv`, `departures.csv` | employees, employee-years, departures | 64; 245; 20 | 12 | yes (drivers of departures) |


### The shop's database

This is the database of the previous volumes. Here is a reminder of its columns.

| Table | Main columns |
|----------------|------------------------------------------------------------|
| `customers` | `customer_id`, `signup_date`, `birth_year`, `city`, `acquisition_channel`, `loyalty_card` (0/1), `valid_email`, `marketing_consent` |
| `products` | `product_id`, `product_name`, `category`, `selling_price`, `purchase_cost`, `supplier`, `launch_date` |
| `orders` | `order_id`, `order_date`, `order_time`, `customer_id`, `channel` (Shop, Website, Social), `delivery_mode`, `promo_code` |
| `order_lines` | `line_id`, `order_id`, `product_id`, `quantity`, `unit_price`, `discount_pct`, `amount` |
| `returns` | `return_id`, `line_id`, `return_date`, `reason`, `refund_amount` |
| `daily_activity` | `date`, `weekday`, `order_count`, `revenue`, `avg_temp`, `rain_mm`, `promo_active`, `ad_spend` |

> ⚠️ **A trap inherited from Volume I.** The catalog has 120 products but only **60 distinct names**: each name is carried by two products at different prices. In this volume, **we always identify a product by `product_id`**, never by its name.

The built-in truth of this database (docstring of `shop_data_a1.py`) is useful from chapter 1 on. **Orders** go up by 18% on promotion days and by 1.5% for every \$1,000 of weekly advertising spend; on rainy days they go down by 8% in the Shop channel and up by 5% in the Website channel. The trend is +6% a year; the season dips in January and February and in the summer, and peaks in November and December; Saturday weighs +40% and Sunday −35%. You will therefore be able to measure what your analyses recover.

```text
period of the orders: 2023-01-01 to 2025-12-31 | channels: {'Shop': 16975, 'Website': 15463, 'Social': 3957}
lines per order: 2.31 | return rate (lines): 6.0%
products: 120 | distinct names: 60
```

### The datasets made for analysis

Each added dataset has its own columns and its own built-in rule, summarized here.

| Dataset | Main columns | What was built into it |
|----------------------------|------------------------------------|------------------------------|
| `daily_incidents` | same as `daily_activity` | a website outage (3 days), a large order from a business (+\$4,200), an entry error (×10), a closure (2 days), a day recorded twice; `truth_incidents.csv` lists them |
| `ab_email` | `contact_id`, `group` (A/B), `send_hour`, `is_customer`, `opened`, `clicked`, `purchase_7d`, `amount_7d` | B is opened more often; the true effect on purchases is +0.4 points, **too small to be detected reliably** with this sample size |
| `ab_site` | `session_id`, `date`, `group`, `device`, `new_visitor`, `ordered`, `amount` | the effect exists **on mobile only**; the groups are not balanced (**SRM**, sample ratio mismatch) |
| `web_sessions` | `session_id`, `date`, `source`, `device`, `new_visitor`, `page_views`, `duration_s`, `add_to_cart`, `checkout_started`, `ordered`, `order_id` | conversion by source: email ≈ 9%, direct ≈ 7%, organic ≈ 4%, referral ≈ 3.5%, paid ≈ 3%, social ≈ 2% |
| `campaigns` | `month`, `source`, `spend`, `impressions`, `clicks` | three sources we pay for (paid, email, social), stronger in November and December |
| `budget_actual_2025` | `month`, `category`, `channel`, `revenue_budget`, `revenue_actual`, `quantity_*`, `avg_price_*`, `margin_*` | budget = actual 2024 × 1.08, with planning errors by category |
| `industry_benchmark` | `indicator`, `unit`, `industry_median`, `quartile_1`, `quartile_3` | **fictional** values for an "industry" |
| `monthly_income_statement` | `month`, `revenue_before_tax`, `purchases`, `gross_margin`, `staff_costs`, `rent_utilities`, `marketing`, `delivery`, … , `operating_income` | example sales tax of 20%; fixed and variable costs |
| `annual_balance_sheet` | `year`, `net_fixed_assets`, `inventory`, `receivables`, `cash`, `payables`, `other_liabilities`, `equity`, `loan`, … | a balance sheet that balances, three fiscal years |
| `deliveries` | `order_id`, `carrier`, `ship_date`, `delivery_date`, `promised_days`, `damaged`, `late` | Carrier C is slower and damages more parcels; December is a month of delays |
| `purchase_orders` | `supplier`, `product_id`, `promised_days`, `actual_days`, `ordered_quantity`, `received_quantity` | Supplier E is unreliable |
| `daily_stock` | `product_id`, `date`, `closing_stock`, `demand`, `stockout`, `reorder_point` | a restocking policy based on a reorder point, with random lead times |
| `employee_years` | `employee_id`, `year`, `job`, `site`, `gender`, `tenure`, `monthly_gross_salary`, `monthly_overtime_hours`, `absence_days`, `rating`, `promotion`, `left_during_year` | the risk of leaving rises with overtime and with a salary below the median for the job, and falls after a promotion; a 3% pay gap between women and men that the job does not explain |

```text
ab_email: {'A': 6000, 'B': 6000} | purchase rate of A and B: {'A': 0.0292, 'B': 0.0338}
ab_site: sessions per group {'A': 20048, 'B': 18574} | share of B: 0.481
web_sessions: orders 6078 | overall conversion: 4.78%
deliveries: share late 26.6% | by carrier (%): {'Carrier A': 16.0, 'Carrier B': 26.6, 'Carrier C': 51.0}
HR: employees 64 | employee-years 245 | departures 20
```

The numbers already show what the chapters will explore: a mailing list of 12,000 contacts cut into two equal groups, a 52/48 split in the website test (which does not look like a 50/50 random draw), 6,078 Website orders attached to sessions, and an HR dataset with only 20 departures, to be treated with caution.

> ⚠️ **Small samples.** `employee_years` contains only 20 departures, `annual_balance_sheet` only 3 rows, `campaigns` only 36: conclusions drawn from so few rows are fragile, and the chapters concerned say so. Knowing **when the data do not allow a conclusion** is part of the analysis.

> ⚠️ **Data about a group.** The employees in the HR dataset are those of a **group** the shop belongs to (warehouse and head office included): not all of them are paid through the shop's income statement. So the two datasets do not match, and we will not try to reconcile them.

## The truth files

Two sources act as an **answer key**: `truth_incidents.csv` (the five incidents injected into `daily_incidents.csv`, in 8 rows, one per affected day, with the date, the type, and the description) and, for the other datasets, the **docstring of `build/analysis_data_a3.py`**, which records the rule built into each one. You open them **after** you have done your analysis, to measure what you recovered and what you missed: never to decide what the analysis should contain.

```text
      date          type
2025-03-12   site_outage
2025-03-13   site_outage
2025-03-14   site_outage
2025-06-18     b2b_order
2025-09-09   entry_error
2025-04-28  shop_closure
2025-04-29  shop_closure
2025-10-20 duplicate_day
```

## Regenerating the data

The script runs in a few seconds and reproduces **exactly** the same files (fixed seeds). Run it from the volume's folder:

```bash
python build/analysis_data_a3.py        # rewrites data/*.csv
```

If you change the data, rerun the chapter's calculations too: several results we quote (for example, whether an A/B test detects an effect or not) depend on the **seed** and on the **draw**, and another draw would give other numbers, sometimes another conclusion.

## The environment

The volume uses the tools of the previous two volumes; here is what each one is for. The calculations are done in Python, to keep the focus on the methods; most of them can be redone in SQL, in R, or in a spreadsheet with the techniques of Volume I.

| Need | Tool | Chapters |
|---|---|---|
| Handle the data | **pandas** | all |
| Tests and probability distributions | **scipy.stats**, **statsmodels** | 1, 2, 3, 6, 11, 12, 13 |
| Regressions and time series | **statsmodels** (OLS, logit, decomposition, exponential smoothing) | 1, 3, 5, 9 to 13 |
| Segmentation and classification | **scikit-learn** (k-means, model evaluation) | 3, 4, 12 |
| Charts | **matplotlib** (the book's style) | all |
| Cross-checks in SQL | DuckDB, SQLite | workbook: how to use it, and chapter 6 |
| Cross-checks in R | **tidyverse** | workbook: how to use it |
| Web analytics and BI tools | Google Analytics and dashboard tools: **not run here** | 10 |

The volume needs **no** new library compared with the previous volumes. Versions used for this book:

```python
from importlib.metadata import version
print({p: version(p) for p in ["pandas", "numpy", "scipy", "statsmodels", "scikit-learn", "matplotlib"]})
```
<!--output-->
```text
{'pandas': '3.0.6', 'numpy': '2.5.3', 'scipy': '1.18.1', 'statsmodels': '0.15.0', 'scikit-learn': '1.9.1', 'matplotlib': '3.11.2'}
```

> 🧭 **Spreadsheets and commercial tools.** Excel is not installed on the machine that produces this book, and this volume shows neither spreadsheet formulas nor screenshots: every figure is drawn by the book's code. Commercial tools (Google Analytics, for example) are described, never run or reproduced.

## Conventions

- **Currency and names**: amounts are in dollars, the cities are called "City A" to "City T", and no one is named. Selling prices **include** an example sales tax of 20% (in the United States, sales tax is usually added on top of the displayed price); the accounts are before tax.
- **Dates**: we analyze the year 2025 (and 2023–2024 for trends), with the picture taken on December 31, 2025.
- **Seeds**: every simulation sets its seed, so that the results can be reproduced.
- **Order for reading a result**: estimate, uncertainty, what it allows you to conclude, what it does not allow you to conclude (see the introduction).
- **Built-in truth**: when there is one, it is revealed **after** the analysis.

> ✅ **Key takeaways.** The data are fictional, clean, and their truth is known: they are there to teach you to **choose a method** and to **measure what it recovers**. The volume has thirteen chapters, six of them core; each chapter answers one of the owner's questions, and each dataset says in advance what you should be able to find in it.


---

# Chapter 1: Exploratory Data Analysis

> "Before you look for why, look at what it looks like."

The owner puts her head around your office door, a cup of coffee in her hand:

"Before you tell me *why* sales move, tell me what they **look like**. I don't even know what a normal day is around here."

You were about to launch a model, a test, a regression. She is right to stop you: you do not choose a method of analysis before you have **looked** at the data. The previous volumes taught you to read data (Volume I), then to make them reliable (Volume II). This chapter opens Volume III with the step that every experienced analyst takes first, and never skips: **exploratory data analysis**, or *EDA*.

The purpose of exploration is not to **prove** anything. It serves four purposes, and only those:

1. **Understand the shape** of each variable (where the center is, how far the tail goes, how many categories there are), to know which summaries make sense;
2. **Spot the relationships** between variables, to form precise questions that the following chapters will test;
3. **Discover the surprises**: patterns you expected (the season, the weekend) and anomalies you did not (an outage, an entry error);
4. **Decide** what comes next: which method, on which data, with which precautions.

You recognize a successful exploration by a simple deliverable: one page on which you can write, for each important variable, **one sentence** that describes it and **one action** that follows from it.

## The path through this chapter

The **core path** has three sections, which go from the simplest question to the subtlest:

- **1.1 Univariate analysis**: *what does each variable look like on its own?* Histograms and their bins, the box plot, quantiles, the log scale; sorted bars for categories; the series over time. Three reading pitfalls.
- **1.2 Bivariate and multivariate analysis**: *how do two variables, then three, vary together?* Scatter plots and smoothing, group comparisons, cross-tabulations, the correlation matrix, and a phenomenon that frightens every analyst: **Simpson's paradox**, which we will meet in the shop's real data.
- **1.3 Spotting patterns and anomalies**: *what is regular, and what stands out?* Day of the week, season, change of level; then a simple and robust method to detect **incidents** in sales, evaluated against the built-in truth. An anomaly is not an error, and an error is not an event: the difference decides what you do about it.

An optional section (➕) completes the chapter: **1.4 A reusable EDA checklist**, with a function that automatically produces a first exploration report on any table.

> 🧭 **How to read this chapter.** Each section starts from a **question** of the owner's, looks at the shop's **data**, and ends with **what can be said** (and what cannot). The code is short: what matters is knowing **what to look at**, not knowing how to write the chart. The figures are produced by hidden code, which lives in `build/tools_ch01.py`. This chapter assumes Volume I (descriptive statistics: median, quartiles, standard deviation, section 1.1; correlation, section 1.4) and Volume II (clean data).

## The data of the chapter

> 📦 **The data.** The whole volume relies on the shop's **simulated** data (the generator is in `build/analysis_data_a3.py`):
>
> - `orders.csv` and `order_lines.csv`: 36,395 orders and 83,905 lines between January 2023 and December 2025;
> - `customers.csv`, `products.csv` (120 products, 6 categories), and `returns.csv`;
> - `daily_activity.csv`: one row per day (orders, revenue, temperature, rain, promotion, advertising spend);
> - `deliveries.csv`: the delivered orders (Website and Social), with the carrier and the dates;
> - `daily_incidents.csv`: the same days of activity, but with **injected incidents**, whose exact list is in `truth_incidents.csv`. We will open that last file only at the end of section 1.3, the way you open an answer key.
>
> Since the data are made up, we know the **truth** that generated them; we will reveal it when it is instructive.

We start by loading the tables. An order is made of one or more **lines**; its **order value** is the sum of its lines.

```python
import sys, warnings
sys.path.insert(0, "build")
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import tools_ch01 as O

data = O.load()
orders, lines, products = (data[k] for k in ["orders", "lines", "products"])
returns, days, customers = (data[k] for k in ["returns", "days", "customers"])
deliveries, days_inc, truth = (data[k] for k in ["deliveries", "days_inc", "truth"])
print(len(orders), "orders,", len(lines), "lines,", len(products), "products,",
      len(customers), "customers,", len(days), "days")
cols = ["order_id", "order_date", "channel", "delivery_mode", "promo_code", "order_value"]
print(orders[cols].head(3).to_string(index=False))
```
<!--output-->
```text
36395 orders, 83905 lines, 120 products, 6000 customers, 1096 days
 order_id order_date channel delivery_mode promo_code  order_value
        1 2023-01-01 Website Home delivery                    83.8
        2 2023-01-01    Shop  Store pickup                    80.7
        3 2023-01-01    Shop  Store pickup                    60.8
```

Before computing anything, we ask the question that every good analyst asks in front of a table: **what does a row represent, and what are the columns?** Here, a row of `orders` is an order, a row of `days` is a day, a row of `deliveries` is a delivery. As the chapter goes on, we will see that choosing the right table is already choosing the right question.


## 1.1 Univariate analysis

> **The owner's question.** "The average order value is \$100. But do *all* my orders look like that?"

**Univariate** analysis looks at **one variable at a time**. It is the first step of any exploration, and the one most often rushed: people jump to the relationships between variables before they have understood each of them. Yet a misunderstood variable distorts everything else. A mean computed on a very skewed distribution, a rare category treated like the others, a series whose season nobody looked at: you pay for these mistakes later, in the models.

The method is always the same and takes three moves: **summarize** with a few numbers, **draw** the distribution, **write one sentence** that says what you saw. The type of the variable decides the summary and the chart.

| Type of variable | Example in the shop | Summaries | Charts |
|---|---|---|---|
| Quantitative, continuous | value of an order (\$) | median, quartiles, mean, standard deviation, skewness | histogram, box plot |
| Quantitative, discrete | delivery time (days) | frequency of each value, median, percentiles | bar chart, one bar per value |
| Categorical | channel, promo code, reason for return | frequencies, share of the main category | sorted bars |
| Temporal | revenue by month | level, trend, season | line chart |

### 1.1.1 A quantitative variable: order value

Let us start with the value of the 36,395 orders. Volume I introduced the summaries (center, spread, shape); here we gather them in a single glance.

```python
x = orders["order_value"]
q = x.quantile([0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99])
print("quantiles ($):", q.round(1).to_dict())
print("mean", round(x.mean(), 1), "| standard deviation", round(x.std(), 1),
      "| skewness", round(x.skew(), 2), "| minimum", x.min(), "| maximum", x.max())
print("share of orders below the mean:", round((x < x.mean()).mean() * 100, 1), "%")
within = ((x - x.mean()).abs() < x.std()).mean()
print("share of orders within one standard deviation of the mean:", round(within * 100, 1), "%")
```
<!--output-->
```text
quantiles ($): {0.01: 4.0, 0.05: 13.9, 0.25: 42.9, 0.5: 79.8, 0.75: 135.4, 0.95: 254.5, 0.99: 383.7}
mean 100.4 | standard deviation 80.7 | skewness 1.85 | minimum 2.32 | maximum 987.9
share of orders below the mean: 60.8 %
share of orders within one standard deviation of the mean: 78.2 %
```

The median (\$79.8) is clearly below the mean (\$100.4): **six orders out of ten are worth less than the mean**. The 99th percentile is \$383.7, nearly four times the mean, and the maximum is \$987.9. The skewness of 1.85 confirms what these numbers suggested: a distribution stretched **to the right**, with many small orders and a few large ones. Let us draw it.


![The value of 36,395 orders: histogram on an ordinary scale (with mean and median), histogram on a log scale, box plot.](figures/ch01-order-value.png)

Three readings of the same order values, each of which answers a different question:

- **The ordinary histogram** (left) shows the shape: a peak around \$30 to \$60, then a long tail. The mean (solid line) is pulled to the right by the tail; the median (dashed line) stays closer to the peak.
- **The log scale** (middle) stretches the small amounts and compresses the large ones. From one tick to the next, the amount is multiplied (by 2 or 2.5) instead of growing by a fixed quantity. The shape becomes almost a bell: a sign that order values behave by **multiples** more than by **additions**. It also shows what the ordinary scale was hiding: a small block of orders worth a few dollars, on the left (orders for a single small item).
- **The box plot** (right) sums up the distribution in five numbers: the box goes from the first to the third quartile (\$42.9 to \$135.4), the orange line is the median, and the whiskers extend to the most distant values that are not considered extreme (the orders beyond them, numerous here, are not drawn, to keep the figure readable). It does not show the shape, but it makes it easy to **compare** several groups side by side, which we will do in 1.2.

```python
lx = np.log(x)
print("skewness of order value:", round(x.skew(), 2), "| skewness of its logarithm:", round(lx.skew(), 2))
print("ratio of the 99th percentile to the median:", round(x.quantile(0.99) / x.median(), 1))
```
<!--output-->
```text
skewness of order value: 1.85 | skewness of its logarithm: -0.71
ratio of the 99th percentile to the median: 4.8
```

> 💡 **When should you switch to logarithms?** When the variable is positive, strongly right-skewed, and when **relative differences** ("twice as much") make more sense than absolute ones ("\$50 more"). That is the case for amounts, durations, and sizes. The logarithm does not change the data, only the scale on which you read them. Here, it takes the skewness from 1.85 to −0.71: the long right tail is gone, replaced by a milder tail on the left (the small orders). The models of chapter 3 will make use of it.

> ⚠️ **Pitfall: the standard deviation of a skewed variable.** The standard deviation of order value (\$80.7) is 80% of its mean (\$100.4). For a bell curve, 68% of the values would lie within one standard deviation of the mean, that is, between \$20 and \$181. Here, 78.2% of the orders do: the rule does not hold, since the distribution is not bell-shaped. To describe the spread of a skewed variable, **prefer quartiles and percentiles**, which assume no shape at all.

### 1.1.2 Choosing the bins of a histogram

A histogram depends on a choice that many analysts make without thinking: the **number of bins**. Too few, and you flatten the shape; too many, and you draw noise.

```python
for rule in ["sturges", "fd"]:
    print(f"rule {rule}: {len(np.histogram_bin_edges(x, bins=rule)) - 1} bins")
```
<!--output-->
```text
rule sturges: 17 bins
rule fd: 177 bins
```

**Sturges'** rule (which depends only on the number of observations) suggests 17 bins. The **Freedman-Diaconis** rule (`fd`, which also takes the spread into account) suggests 177: it considers that, with 36,395 observations, you can afford a very fine drawing. Here are three choices side by side.


![The same order values with 5, 17, and 177 bins.](figures/ch01-bins.png)

With **5 bins**, the histogram is readable but misleading: the first bin (0 to \$200) holds almost everything, and the peak is gone. With **177 bins**, you see the peak and the tail, but also irregularities that teach you nothing about the shape: sampling noise, and a few catalog prices that come up often. The **17 bins** are a good compromise for a presentation, at the cost of one detail: the first bin becomes the tallest, and you can no longer see that very small orders are rarer. For an exploration, **try two or three values** and keep the drawing that shows the shape without the saw teeth. The rule is not sacred: it is there to keep you from starting with a bad choice.

> 🧭 **In practice.** When you use a small number of bins, choose **readable edges** (0, 50, 100, 150… rather than 0, 47.3, 94.6…). What is hard to read is not remembered.

### 1.1.3 A discrete variable: delivery time

Delivery time, counted from the order to the delivery, is measured in whole days: it is a **discrete** variable. We show it with a bar chart (one bar per value), not with a binned histogram.

```python
d = deliveries["delivery_days"]
print("delivered orders:", len(d), "| median", d.median(), "days | mean", round(d.mean(), 2),
      "| 90th percentile:", d.quantile(0.9), "days | maximum", d.max())
print("share delivered in 8 days or less:", round((d <= 8).mean() * 100, 1),
      "% | in 10 days or more:", round((d >= 10).mean() * 100, 2), "%")
```
<!--output-->
```text
delivered orders: 19420 | median 6.0 days | mean 5.71 | 90th percentile: 8.0 days | maximum 14
share delivered in 8 days or less: 96.2 % | in 10 days or more: 1.07 %
```


![Delivery times: a bar chart, with the median and the 90th percentile.](figures/ch01-delivery-times.png)

The median is 6 days and the 90th percentile 8 days. This gives the owner a useful sentence: "**more than 9 orders out of 10 (96.2%) are delivered in 8 days or less**." It says more than "the average delivery time is 5.71 days", because a customer does not experience an average: they experience **their own** wait. High percentiles (90, 95, 99) are the right summaries of a **service level**. Notice the tail on the right, too: a few orders take 10 days or more. In chapter 11, we will find out where they come from.

### 1.1.4 A categorical variable: frequencies and sorted bars

For a categorical variable, the summary is a **frequency table**: how many rows per category, as a count and as a percentage. The chart is **one horizontal bar per category**, **sorted by frequency**. A pie chart is almost always a bad idea: the eye is poor at comparing angles, and good at comparing aligned lengths.

```python
def shares(s):
    return s.value_counts(normalize=True).mul(100).round(1).to_dict()
print(shares(orders["promo_code"].replace("", "none")))
print(shares(returns["reason"]))
print(shares(orders["channel"]))
```
<!--output-->
```text
{'none': 84.2, 'SALE': 8.3, 'LOYALTY': 6.7, 'HELLO': 0.9}
{'Wrong item': 31.4, 'Changed mind': 30.3, 'Defect': 18.2, 'Late delivery': 12.1, 'Another reason': 8.0}
{'Shop': 46.6, 'Website': 42.5, 'Social': 10.9}
```


![Frequencies of three categorical variables: promo code of orders, reason for returns, category of lines sold.](figures/ch01-bars.png)

Three sentences can be read off right away. **Promo codes**: 84.2% of orders use no code; among the codes, `SALE` (8.3%) dominates. **Reasons for returns**: "wrong item" and "changed mind" together make up 61.7% of returns, while "defect" accounts for only 18.2%: going by the stated reason, most returns are not a product quality problem. **Categories**: the six categories range from 12.3% to 19.8% of the lines sold, with no crushing leader.

Two precautions concern **rare categories**. The code `HELLO` appears in only 0.9% of orders. A category that rare is **fragile**: any statistic computed on it (an average order value, a return rate) will rest on few rows. You can group it with others under "Other", provided you say so, or keep it and read its numbers with caution. And when a variable has **many categories**, draw only the most frequent ones and group the rest.

> ⚠️ **Pitfall: several categories that are really one.** A clean categorical variable does not contain `City A`, `CITY A`, and `Cty A`: that is the work of Volume II. But exploration is also the moment when you **notice**. If your frequency table shows 119 spellings for 20 cities, do not move on: clean.

### 1.1.5 A time variable: the monthly series

A variable measured over time is shown as a **line**, with time on the horizontal axis. Let us look at the monthly revenue of three years. (The shop's prices include sales tax, so this revenue is "with tax".)

```python
monthly = orders.groupby(orders["order_date"].dt.to_period("M"))["order_value"].sum()
yearly = orders.groupby(orders["order_date"].dt.year)["order_value"].sum()
print("annual revenue with tax ($ thousand):", (yearly / 1000).round(0).to_dict())
print("change from one year to the next (%):", (yearly.pct_change() * 100).round(1).dropna().to_dict())
print("lowest month:", monthly.idxmin(), round(monthly.min() / 1000, 1),
      "| highest month:", monthly.idxmax(), round(monthly.max() / 1000, 1), "($ thousand)")
ratio = {y: round(float(monthly[f"{y}-08"] / monthly[f"{y}-07"]), 2) for y in (2023, 2024, 2025)}
print("August / July:", ratio)
```
<!--output-->
```text
annual revenue with tax ($ thousand): {2023: 1139.0, 2024: 1189.0, 2025: 1325.0}
change from one year to the next (%): {2024: 4.4, 2025: 11.4}
lowest month: 2023-02 62.7 | highest month: 2025-12 183.8 ($ thousand)
August / July: {2023: 0.88, 2024: 0.87, 2025: 0.81}
```


![Monthly revenue with tax, January 2023 to December 2025.](figures/ch01-monthly-series.png)

The line tells three things that neither the mean nor the median would:

1. **A season**: every year, a low in January and February, a climb in spring, a peak in November and December. The lowest month is February 2023 (\$62.7 thousand), the highest December 2025 (\$183.8 thousand).
2. **A trend**: annual revenue goes from \$1,139 thousand (2023) to \$1,189 thousand (2024), then \$1,325 thousand (2025), that is, +4.4% then +11.4%. From one year to the next the season repeats, but the level rises.
3. **A summer dip**: August is lower than July every year (0.88, 0.87, then 0.81 of its level). This kind of detail is better measured with a decomposition tool (chapter 5) than by eye.

> 🧭 **A series is not a distribution.** A histogram of monthly revenue over three years would mix February with December, the season with the trend: it would say nothing. For a time variable, you look at **the order**. The test is simple: if shuffling the rows does not change the drawing, it is a distribution; if it does, it is a series.

### 1.1.6 Summing up in one sentence, and three reading pitfalls

Every univariate exploration should end with a sentence. It forces you to decide what you have really learned. Here is what we can write about our five variables.

| Variable | The sentence |
|------------|------------------------------------------------|
| Order value | "The typical order is worth \$80 (median); six orders out of ten are below the mean of \$100; one order in twenty exceeds about \$255." |
| Delivery time | "More than nine orders out of ten are delivered in 8 days or less." |
| Promo code | "More than eight orders out of ten use no code; `SALE` is the dominant code." |
| Reason for return | "Six returns out of ten come from a wrong item or a change of mind, not from a defect." |
| Revenue | "Seasonal (low in February, peak in December) and growing: +4.4% then +11.4%." |

Three pitfalls await the reader of these charts.

**The pitfall of the mean.** We have seen it: on a skewed distribution, the mean is not the "typical" order. Report both, or the median.

**The pitfall of the truncated axis.** A bar chart whose vertical axis does not start at zero exaggerates differences: the height of the bars is no longer proportional to the values.

```python
by_year = orders.groupby(orders["order_date"].dt.year)["order_value"].mean()
print("average order value by year:", by_year.round(1).to_dict(),
      "| rise from 2024 to 2025:", round((by_year[2025] / by_year[2024] - 1) * 100, 1), "%")
```
<!--output-->
```text
average order value by year: {2023: 99.7, 2024: 98.9, 2025: 102.3} | rise from 2024 to 2025: 3.5 %
```


![The same average order value by year, with an axis cut at \$97, then an axis from zero.](figures/ch01-truncated-axis.png)

On the left, the 2025 bar looks **almost three times** as tall as the 2024 bar; on the right, you see a rise of 3.5%. Both charts use the same numbers. The rule: **a bar chart starts at zero**. For a line, where you look at the shape and not at the height, you may tighten the axis, provided you say so.

**The pitfall of too many bins.** A histogram with 177 bins or a chart with 30 bars drowns the shape in noise. Group.

> ✅ **Key takeaways.** A variable is **summarized** (center, spread, shape), **drawn** (according to its type), and **told in one sentence**. The median, the quartiles, and the percentiles are the safest summaries of a skewed variable; the logarithm is the tool for amounts; a bar starts at zero; a series is read in order.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercises 1.1 to 1.4.


## 1.2 Bivariate and multivariate analysis

> **The owner's question.** "On the days I spend more on advertising, I sell more. And my website customers don't buy like the ones in the shop, do they?"

Once each variable is understood on its own, we look at them **two by two** (**bivariate** analysis), then **three or more at a time** (**multivariate** analysis). The goal is not yet to prove a cause, but to spot the **relationships** and to form precise questions. Once again, the method depends on the type of the two variables.

| Variable 1 | Variable 2 | Chart | Summary |
|---|---|---|---|
| Quantitative | Quantitative | scatter plot, smoothed curve | correlation (Pearson, Spearman) |
| Quantitative | Categorical | one box per group, means with intervals | mean and median per group |
| Categorical | Categorical | cross-tabulation, stacked bars | row profiles, rate per group |

### 1.2.1 Two quantitative variables: scatter plot and correlation

Let us take up the owner's remark: do the orders of the day depend on the advertising spend of the day? Each day is a point.

```python
for name, col in [("advertising", "ad_spend"), ("temperature", "avg_temp")]:
    pearson = days[col].corr(days["order_count"])
    spearman = days[col].corr(days["order_count"], method="spearman")
    print(f"correlation orders - {name}: {pearson:.2f} (Pearson), {spearman:.2f} (Spearman)")
```
<!--output-->
```text
correlation orders - advertising: 0.53 (Pearson), 0.38 (Spearman)
correlation orders - temperature: -0.21 (Pearson), -0.15 (Spearman)
```


![Orders of the day against the advertising spend of the day (left) and against temperature (right), with a smoothed curve.](figures/ch01-scatter.png)

On the left, the cloud slopes upward: Pearson's correlation is 0.53. The **smoothed curve** (a local regression, which follows the trend without imposing a straight line) shows that the relationship is not a perfect line: almost flat below \$200 of spend, then rising. On the right, the smoothed curve draws a "mountain": fewer orders, on average, when it is very cold or very hot, with a maximum around 10 °C (50 °F). The correlation is −0.21: a single number is a poor summary of a relationship that goes up and then comes back down.

> 💡 **Pearson, Spearman, and a picture.** **Pearson's** coefficient measures how closely the points line up along a **straight line**. **Spearman's** uses only the **ranks**: it measures whether the relationship is **monotonic** (always increasing or always decreasing), straight or not, and it is less sensitive to extreme values. When the two differ a lot (here 0.53 and 0.38 for advertising), it is a signal: the relationship is not a straight line, or a few extreme days weigh heavily. **Always draw the scatter plot before you believe a coefficient**: Volume I showed it with Anscombe's datasets.

Here is the most important point of this section. The correlation of 0.53 between advertising spend and orders **does not say** that advertising drives sales. Both variables may depend on a third one: **the season**. The owner spends more in November and December, and that is also when the shop sells the most. Let us check by comparing "within the same month": from each variable, we subtract the average of its month.

```python
days_m = days.assign(month=days["date"].dt.month)
for c in ["ad_spend", "order_count", "avg_temp"]:
    days_m[c + "_gap"] = days_m[c] - days_m.groupby("month")[c].transform("mean")
gap = days_m["order_count_gap"]
print("orders - advertising, within the same month:", round(days_m["ad_spend_gap"].corr(gap), 2))
print("orders - temperature, within the same month:", round(days_m["avg_temp_gap"].corr(gap), 2))
```
<!--output-->
```text
orders - advertising, within the same month: 0.1
orders - temperature, within the same month: -0.04
```

The correlation with advertising falls from 0.53 to 0.10, and the one with temperature goes from −0.21 to −0.04. **Most of the relationship came from the season.** A weak residual link (0.10) remains for advertising. Is it causal? Volume I raised the question; we will come back to it with the tools of chapter 3. Exploration has done its job: it has turned one question ("does advertising drive sales?") into another, more precise one ("**within the same season**, what is the effect of extra spending?").

### 1.2.2 A quantitative variable and a categorical variable: comparing groups

Comparing an amount across categories is the most common question an analyst gets: order value by channel, delivery time by carrier, spending by segment. We draw **one box per group**, side by side on the same axis, and we sum up with the **mean and its confidence interval**.

```python
def compare(df, group, value):
    g = df.groupby(group)[value].agg(["mean", "median", "std", "count"])
    g["half_width"] = 1.96 * g["std"] / np.sqrt(g["count"])
    return g.round(2).to_string()
print(compare(orders, "channel", "order_value"))
print(compare(deliveries, "carrier", "delivery_days"))
```
<!--output-->
```text
           mean  median    std  count  half_width
channel                                          
Shop     100.90   79.80  80.87  16975        1.22
Social   100.52   79.70  81.48   3957        2.54
Website   99.77   79.76  80.39  15463        1.27
           mean  median   std  count  half_width
carrier                                         
Carrier A  5.21     5.0  1.35   8734        0.03
Carrier B  5.82     6.0  1.32   6915        0.03
Carrier C  6.68     7.0  1.33   3771        0.04
```


![Order value by channel (left) and delivery time by carrier (right): two group comparisons.](figures/ch01-groups.png)

Two comparisons, two opposite conclusions.

- **Order value by channel.** The three boxes are almost identical. The means (\$100.9 in the shop, \$99.8 on the website, \$100.5 on social media) differ by less than \$1.2, and their intervals (±\$1.2, ±\$1.3, and ±\$2.5) **overlap widely**: we cannot say that the three channels have different order values. This does not prove that they are identical; but since the intervals are narrow, any gap between the shop and the website is hardly more than \$3 per order. That is a useful result: the owner can stop worrying that "website customers spend less".
- **Delivery time by carrier.** The means (5.2, 5.8, and 6.7 days) are more than half a day apart, and the intervals (±0.03 to ±0.04 day) do not overlap at all: the difference is **clear-cut**. Carrier C delivers on average a day and a half later than Carrier A, and 9.1% of its deliveries take more than 8 days, against 1.7% for A. Here is a real lead, which chapter 11 will follow.

> 🧭 **In practice: reading an interval.** When two confidence intervals **do not overlap**, the difference is probably real. When they overlap widely, you cannot claim anything (this is the logic of the tests in chapter 2). The case in between (a slight overlap) calls for a test: do not conclude by eye.

### 1.2.3 Two categorical variables: cross-tabulations and profiles

For two categorical variables, we build a **cross-tabulation**, then read it as **row percentages** (the profile of each group), not as raw counts. Counts depend on the size of the groups; profiles compare them on equal terms.

```python
t = pd.crosstab(orders["channel"], orders["delivery_mode"], normalize="index")
print((t * 100).round(1).to_string())
```
<!--output-->
```text
delivery_mode  Home delivery  Pickup point  Store pickup
channel                                                 
Shop                     0.0           0.0         100.0
Social                  54.7          38.4           6.9
Website                 55.4          37.5           7.1
```


![Delivery mode by channel, as a percentage of each channel's orders.](figures/ch01-profiles.png)

The contrast is sharp: **all** the shop's orders are store pickups (by definition of the channel), while the website and social media have nearly identical profiles (55% home delivery, 37 to 38% pickup point, 7% store pickup). This relationship is **structural**: it teaches us nothing new, it checks that the data follow a rule of the business. That, too, is a job of exploration.

Two other cross-tabulations are more instructive.

```python
lc = lines.merge(orders[["order_id", "channel"]], on="order_id")
lc["returned"] = lc["line_id"].isin(returns["line_id"])
print((lc.groupby("channel")["returned"].mean() * 100).round(1).to_dict())
t = pd.crosstab(orders["channel"], orders["promo_code"].replace("", "none"), normalize="index")
print((t * 100).round(1).to_string())
```
<!--output-->
```text
{'Shop': 3.1, 'Social': 6.7, 'Website': 9.0}
promo_code  HELLO  LOYALTY  SALE  none
channel                               
Shop          0.9      6.4   8.3  84.4
Social        0.7      6.6   8.8  83.9
Website       0.9      7.0   8.1  84.1
```

The **return rate** (share of lines sent back) depends strongly on the channel: 3.1% in the shop, 6.7% on social media, 9.0% on the website. **Promo codes**, on the other hand, are used the same way everywhere: about 84% of orders without a code in each channel, `SALE` between 8.1% and 8.8%. How can we say, without a test, whether a gap is "large"? We sum up the **strength** of the relationship between two categorical variables with a measure that goes from 0 (independence) to 1 (perfect association), *Cramér's V*, built from the **chi-square**:

```python
from scipy.stats import chi2_contingency
def cramer(t):
    chi2 = chi2_contingency(t)[0]
    return (chi2 / (t.values.sum() * (min(t.shape) - 1))) ** 0.5
print("channel and return:", round(cramer(pd.crosstab(lc["channel"], lc["returned"])), 3),
      "| channel and promo code:", round(cramer(pd.crosstab(orders["channel"], orders["promo_code"])), 3))
```
<!--output-->
```text
channel and return: 0.118 | channel and promo code: 0.01
```

The channel-return relationship (0.118) is **more than ten times** as strong as the channel-promo one (0.010): the channel matters for understanding returns, not for understanding the use of codes. The chi-square test, which tells whether a relationship is larger than chance would produce, is presented in chapter 2; for now, remember that **the larger the counts, the smaller the relationships the test detects**: to judge how **important** a relationship is, a measure of strength such as Cramér's V tells you more than the probability (the p-value) that the test returns.

### 1.2.4 Three variables or more

As soon as you cross three variables, two tools take over: **colors and facets** (small charts side by side, one per group) to **see**; the **correlation matrix** to **scan** many variables at once.

```python
cols = ["order_count", "revenue", "avg_temp", "rain_mm", "promo_active", "ad_spend"]
print(days[cols].corr().round(2).to_string())
```
<!--output-->
```text
              order_count  revenue  avg_temp  rain_mm  promo_active  ad_spend
order_count          1.00     0.92     -0.21    -0.03          0.07      0.53
revenue              0.92     1.00     -0.07    -0.04         -0.01      0.42
avg_temp            -0.21    -0.07      1.00    -0.03         -0.08     -0.36
rain_mm             -0.03    -0.04     -0.03     1.00          0.03      0.03
promo_active         0.07    -0.01     -0.08     0.03          1.00      0.14
ad_spend             0.53     0.42     -0.36     0.03          0.14      1.00
```


![Correlation matrix of the daily indicators.](figures/ch01-correlations.png)

You read the matrix by looking for the **dark** cells, and by distrusting each of them. Here:

- `order_count` and `revenue` are almost redundant (0.92): one explains the other, so there is no point in putting both in the same analysis.
- **Advertising** is related to orders (0.53) and to **temperature** (−0.36): the owner spends more when it is cold, that is, at the end of the year. This is the path of confounding: temperature does not act on advertising, it is the **season** that acts on both.
- **Rain** is related to nothing (from −0.04 to 0.03): at this scale (the day, all categories together), it does not show.
- The **promotion** seems unrelated to revenue (−0.01); the next section shows that this absence is deceptive.

> ⚠️ **Pitfall: a correlation matrix does not show nonlinear relationships.** A "mountain" relationship (temperature) can give a coefficient close to zero. A matrix **scans**, it does not **conclude**: every cell that interests you deserves its scatter plot.

### 1.2.5 Simpson's paradox in the real data

Here is the most disconcerting pitfall of bivariate analysis. Let us compare average daily revenue on days **with** and **without** a promotion.

```python
print("average revenue per day ($):", days.groupby("promo_active")["revenue"].mean().round(0).to_dict(),
      "| share of promotion days:", round(days["promo_active"].mean() * 100, 1), "%")
four = days_m[days_m["month"].isin([1, 6, 7, 11])]
m = four.groupby(["month", "promo_active"])["revenue"].mean().unstack().round(0)
m["gap ($)"] = m[1] - m[0]
print(m.rename(columns={0: "without promotion", 1: "with promotion"}).to_string())
```
<!--output-->
```text
average revenue per day ($): {0: 3339.0, 1: 3300.0} | share of promotion days: 14.0 %
promo_active  without promotion  with promotion  gap ($)
month                                                   
1                        2253.0          2601.0    348.0
6                        3338.0          3411.0     73.0
7                        3078.0          3283.0    205.0
11                       4224.0          4872.0    648.0
```


![Average daily revenue with and without a promotion: all days together (left), then within the same month (right).](figures/ch01-simpson.png)

All days together, promotion days bring in slightly **less** (\$3,300) than the others (\$3,339). It is tempting to conclude that the promotion **destroys** revenue. But look month by month: in **each** of the four months that contain both promotion days and days without one (January, June, July, November), promotion days bring in **more**: +\$348, +\$73, +\$205, and +\$648. Taken one by one, these gaps remain uncertain (the one in June may well be due to chance); it is the fact that they all point the same way that should catch your attention.

How can both readings be true at once? Because **promotions are not spread at random over the year**. They fall mostly in January and July (seasonal sales), two slow months: 105 of the 153 promotion days, against 21 in June and 27 in November. The days "without promotion" include December, the best month of the year, which has **no** promotion day at all. Comparing promotion days (mostly in low season) with days without a promotion (high season included) compares **different populations**. This is **Simpson's paradox**: a relationship observed on the whole reverses (or disappears) when you look at it **within each subgroup**.

> 💡 **Which number should you believe?** To answer "does the promotion drive sales?", you must compare **comparable** days: here, within the same month, because the season is the variable that weighs on everything else. The aggregate number is accurate, but it answers another question ("on average, are promotion days better?"), and it is a **bad** answer to the first one. The general rule: when a group is not formed at random, **look for the variable that determines both membership in the group and the outcome**. It is called a **confounder**.

The **built-in truth** of these data is that the promotion increases the number of orders on a given day by 18%. Over the four comparable months, exploration finds a rise in the same direction (for example, from 24 to 30 orders a day in January, from 44 to 55 in November), but not yet its exact size: isolating an effect takes a regression model, the subject of chapter 3.

### 1.2.6 What multivariate exploration allows, and what it does not

Three habits to keep from this section.

1. **A coefficient does not replace a picture.** Draw the scatter plot, the box, the profile.
2. **A relationship is not a cause.** Before you interpret, ask which third variable could act on both (the season, the channel, the size).
3. **Compare like with like.** When the groups are not formed at random, compare **at the same level of the confounder** (within the same month, within the same channel…), or adjust with a model.

> ✅ **Key takeaways.** The type of the two variables decides the chart and the summary: scatter plot and correlation (two quantitative), boxes and means with intervals (one of each), cross-tabulations and profiles (two categorical). Three variables: facets and a correlation matrix. The season explains most of the link between advertising and sales; Simpson's paradox shows that an aggregate number can say the opposite of every subgroup.

> 📒 **Practice.** Workbook, chapter 1: applications 1.3 and 1.4, exercises 1.5 to 1.8.


## 1.3 Spotting patterns and anomalies

> **The owner's question.** "There were some strange days last year: I remember a website outage, but I no longer know when. Can you find them, and tell me whether it's serious?"

A sales series is made of **regular patterns** (the season, the day of the week, the trend) and of **departures from the road** (an outage, an error, an event). Telling them apart is the heart of exploring a series: **you can only spot what is abnormal once you know what is normal**. This section therefore starts with the patterns, then looks for the anomalies, and ends with the question that decides what to do about an anomaly: what is it?

### 1.3.1 Regular patterns: the week and the year

Two rhythms overlap in sales: the **week** (a Saturday is not a Tuesday) and the **year** (December is not February). We measure them with a **profile**: the average by day of the week, or by month, divided by the overall average.

```python
jx = days.assign(wd=days["date"].dt.dayofweek, month=days["date"].dt.month)
avg = jx["order_count"].mean()
week = (jx.groupby("wd")["order_count"].mean() / avg).round(2)
year = (jx.groupby("month")["order_count"].mean() / avg).round(2)
print("daily average:", round(avg, 1), "orders")
print("index by day of the week (Mon to Sun):", week.tolist())
print("index by month (Jan to Dec):", year.tolist())
```
<!--output-->
```text
daily average: 33.2 orders
index by day of the week (Mon to Sun): [0.95, 0.9, 0.94, 0.99, 1.15, 1.39, 0.67]
index by month (Jan to Dec): [0.85, 0.74, 0.84, 0.91, 0.98, 0.93, 0.87, 0.71, 1.03, 1.03, 1.42, 1.68]
```


![Average orders by day of the week (left) and by month (right).](figures/ch01-seasonality.png)

The average is 33.2 orders a day, but there is **no such thing as a typical day**: a Saturday is worth 1.39 times the average, a Sunday 0.67 times; December is worth 1.68 times the average, February 0.74. These two rhythms have an immediate practical consequence for detecting anomalies: **comparing a Sunday in February with the overall average makes no sense**. The reference for a day must be a **similar** day.

### 1.3.2 A change of level

Another pattern is the **change of level**: from some date on, the series starts to run around another value. It can come from a decision (a price change), an event (a new channel opening), or an error (a change of unit, Volume II).

Has the monthly average order value changed level? Let us look at it bluntly first, then for the same products.

```python
cc = orders.assign(year=orders["order_date"].dt.year, month=orders["order_date"].dt.month)
pm = cc.groupby(["year", "month"])["order_value"].mean().unstack(0)
print("average order value 2025 / 2024, month by month:", (pm[2025] / pm[2024]).round(2).tolist())
l2 = lines.merge(orders[["order_id", "order_date"]], on="order_id")
l2 = l2.merge(products[["product_id", "selling_price"]], on="product_id")
index = (l2["unit_price"] / l2["selling_price"]).groupby(l2["order_date"].dt.year).mean()
print("price paid / catalog price, by year:", index.round(3).to_dict())
```
<!--output-->
```text
average order value 2025 / 2024, month by month: [1.08, 1.09, 1.05, 1.02, 1.01, 0.96, 1.08, 1.01, 1.01, 1.04, 1.02, 1.07]
price paid / catalog price, by year: {2023: 1.0, 2024: 1.0, 2025: 1.03}
```


![Monthly average order value (left), where the season hides everything, and price paid relative to the 2023-2024 catalog price (right), where a 3% step appears.](figures/ch01-price-break.png)

The **month-by-month** average order value swings between \$85 and \$117: the season (the mix of products changes through the year) completely hides a 3% price change. The ratio of 2025 to 2024, month by month, does not show it clearly either (from 0.96 to 1.09 depending on the month: the 3% rise blends into natural variation). But **for the same products** (the price paid divided by the catalog price, line by line), the step is perfectly clear: the index is 1.000 in 2023 and 2024, then 1.030 in 2025. This is the built-in truth: a 3% price increase on January 1, 2025.

> 💡 **Detecting a change of level.** An aggregate measure (the average order value) mixes **composition effects** (which products, which months) and **level effects** (the price). To isolate a change of level, compare **at constant composition**: same product, same month, same channel. It is the same logic as "within the same month" in 1.2.

### 1.3.3 Extreme values: a first method, and its limits

A classic way to spot extreme values is the **1.5 interquartile range** rule: flag any value above Q3 + 1.5 × IQR or below Q1 − 1.5 × IQR. Let us try it on **daily** revenue, in the series that contains injected incidents (`daily_incidents.csv`).

```python
ji1 = days_inc.drop_duplicates("date")
q1, q3 = ji1["revenue"].quantile([0.25, 0.75])
upper = q3 + 1.5 * (q3 - q1)
high = ji1[ji1["revenue"] > upper]
print("days of activity:", len(ji1), "| upper bound: $", round(upper), "| days flagged:", len(high))
month = high["date"].dt.month
print("share of these days in December:", round((month == 12).mean() * 100),
      "% | in November or December:", round(month.isin([11, 12]).mean() * 100), "%")
```
<!--output-->
```text
days of activity: 1096 | upper bound: $ 6535 | days flagged: 29
share of these days in December: 69 % | in November or December: 90 %
```

The rule flags 29 days, of which 69% fall in December and 90% in November or December: these are not anomalies, they are **the season**. The rule compares each day with **all** the days of three years, whereas the right reference is "similar days" (same day of the week, same time of year). It also misses anomalies on the **low** side: the lower bound, Q1 − 1.5 × IQR, is negative here (−\$68), and no day, not even one of total outage, can fall below it.

### 1.3.4 Detecting incidents: a simple and robust method

Here is a method that respects the season and the week, in three steps.

1. **Local reference.** For each day, we take the **median** of the days of the same kind (the same day of the week) in the weeks before and after, **excluding the day itself**: four weeks on each side for the day's average order value, only two for the number of orders, whose level changes quickly with the season.
2. **Relative gap.** We compare the day with its reference **in logarithms** (a gap of −50% and one of +100% are then symmetric).
3. **Robust z-score.** We subtract the median gap, then divide by a **robust standard deviation** computed with the *MAD* (the median absolute deviation: the median of the distances to the median, multiplied by 1.4826 to be comparable to a standard deviation). A day is flagged if its score goes beyond a **threshold**.

The advantage of the MAD over the standard deviation is that **the anomalies we are looking for do not inflate it**: one day multiplied by 10 barely changes the median.

We apply this method to **two signals**: the **number of orders** (an outage or a closure makes it drop) and the **day's average order value**, that is, revenue divided by the number of orders (a giant order or an entry error makes it jump). We add a **uniqueness** rule for duplicated dates.

```python
jz, duplicates = O.incident_days(days_inc)
print("duplicated dates:", sorted(d.strftime("%Y-%m-%d") for d in duplicates))
wd = jz["date"].dt.dayofweek.values
nb = jz["order_count"].astype(float)
_, mad = O.robust_z(nb, O.local_reference(nb, wd, 2))
print("orders: typical gap between a day and its reference (MAD, in logs):", round(mad, 2))
signals = O.flag(jz, duplicates, 4)
print("days flagged at threshold 4:", len(signals))
```
<!--output-->
```text
duplicated dates: ['2025-10-20']
orders: typical gap between a day and its reference (MAD, in logs): 0.22
days flagged at threshold 4: 11
```

We now evaluate the method against the truth (the file of injected incidents). We open it only now, like an answer key.

```python
true_dates = set(truth["date"])
print(truth[["date", "type"]].assign(date=truth["date"].dt.strftime("%Y-%m-%d")).to_string(index=False))
rows = []
for threshold in (3, 3.5, 4, 5):
    s = O.flag(jz, duplicates, threshold)
    p, r = O.precision_recall(s, true_dates)
    rows.append((threshold, len(s), len(s & true_dates), round(p * 100), round(r * 100)))
cols = ["threshold", "flagged", "real ones", "precision %", "recall %"]
print(pd.DataFrame(rows, columns=cols).to_string(index=False))
```
<!--output-->
```text
      date          type
2025-03-12   site_outage
2025-03-13   site_outage
2025-03-14   site_outage
2025-06-18     b2b_order
2025-09-09   entry_error
2025-04-28  shop_closure
2025-04-29  shop_closure
2025-10-20 duplicate_day
 threshold  flagged  real ones  precision %  recall %
       3.0       25          6           24        75
       3.5       13          6           46        75
       4.0       11          6           55        75
       5.0        4          3           75        38
```


![Daily revenue in 2025 (log scale): days flagged at threshold 4 and incidents actually injected.](figures/ch01-incidents.png)

Two measures, already met in Volume II (sections 1.2 and 2.5): **precision** is the share of flagged days that are real incidents ("when the alarm rings, is it right?"); **recall** is the share of real incidents that were flagged ("are all the incidents caught?"). No threshold gives 100% on both.

![Precision and recall of the method by z-score threshold.](figures/ch01-thresholds.png)

Let us read the results. **The entry error** (revenue × 10, on September 9) is spotted at every threshold: its average order value is ten times the usual one, and the score reaches 15. **The B2B order** (+\$4,200, on June 18) is flagged too, thanks to the day's average order value, up to a threshold of about 4.7 (its score is 4.75). **The outage days** (March 12 to 14) and **the closure days** (April 28 and 29), which cost about 55% and 45% of sales, are **harder**: the number of orders of an ordinary day already strays from its reference by 20 to 25% as a matter of course (the typical gap of 0.22 printed above), largely through the plain chance of a few dozen orders. A 45% drop is then only $\ln(0.55)/0.22\approx-2.7$: on average, such a day stays under the threshold. At threshold 4, we catch three of the five; at threshold 5, only one. **The duplicate** (October 20) is caught by the uniqueness rule, whatever the threshold.

The threshold is a **trade-off**: at 2.5, the method catches all eight incidents, but it flags 48 days, 40 of them ordinary; a high threshold flags almost nothing but real incidents, yet misses the more modest ones. The right setting depends on the **cost** of each mistake: a false alarm costs a few minutes of investigation; a missed incident can distort a budget. Read these percentages with caution, too: with only eight incidents, each one weighs 12.5 points of recall. And in real life there is no truth file: you form an opinion by checking a sample of the flagged days by hand.

### 1.3.5 Anomaly, error, event: three different things

The method flags **unusual days**; it does not say **why** they are unusual. Let us look at the flagged days that are not injected incidents.

```python
s4 = O.flag(jz, duplicates, 4)
false_alarms = sorted(d for d in s4 if d not in true_dates)
print("days flagged at threshold 4 that are not injected incidents:")
print([d.strftime("%Y-%m-%d") for d in false_alarms])
```
<!--output-->
```text
days flagged at threshold 4 that are not injected incidents:
['2023-01-29', '2024-01-01', '2024-01-02', '2024-01-05', '2024-01-07']
```

That does not make these days errors. **Four out of five** fall in the first week of **January 2024**, when the series plunges from the December peak to the January low. The local reference (the two weeks before and after) mixes two regimes there, which makes the day look "abnormally low" next to it. These are **real** days of low activity, with nothing to correct: a **regularity of the calendar** that the method did not know about. The fifth, January 29, 2023, is a quiet Sunday (15 orders) whose average order value is unusually **high** (\$152): with so few orders, a few large ones are enough. That is simply **chance**.

So we must **tell three things apart**, because we do not do the same thing with each:

| Nature | Example | What do we do? |
|---|---|---|
| **Data error** | revenue × 10 (typing), duplicated day | we **correct** or **exclude** it, and we document it (Volume II) |
| **Exceptional real event** | B2B order, website outage, closure | we **keep** the value, **annotate** it, and decide whether it should enter averages and forecasts |
| **Poorly known regularity** | low at the start of January, public holidays | we **improve the reference** (calendar of known events), we do not correct the data |

> ⚠️ **Pitfall: deleting an anomaly "because it gets in the way".** Removing a website outage from a series because it distorts the average amounts to saying that the shop never has outages. The decision (exclude, annotate, keep) depends on the **question asked**: to estimate "normal" demand, you can exclude the outage; to estimate **actual** revenue, you keep it.

The best long-term remedy is not a better algorithm but an up-to-date **calendar of events** (sales, closures, outages, campaigns, public holidays). With it, a flagged anomaly is checked at once against a known explanation; without it, you investigate all over again every time.

> ✅ **Key takeaways.** To spot an anomaly, **compare with a local reference** (a similar day, a nearby period), not with the overall average; measure the relative gap; scale it with a **robust score** (MAD); **set the threshold according to the cost of mistakes**; evaluate precision and recall when you have a truth. A flagged day is a **question**, not an answer: error, event, or poorly known regularity, each calls for a different response.

> 📒 **Practice.** Workbook, chapter 1: applications 1.5 and 1.6, exercises 1.9 to 1.12.


## 1.4 ➕ Going further: a reusable EDA checklist

> **The owner's question.** "Next time I open a new file, I want you to always run the same checks. Can you write them down for me?"

The three previous sections followed a path: look at each variable, then at the relationships, then at the patterns and anomalies. An experienced analyst does not rediscover it with each file: they follow it like a **checklist** (like a pilot before takeoff). It protects you from oversights, especially on busy days.

### 1.4.1 The list, in six steps

The order matters: there is no point in studying a relationship (step 5) between two columns with the wrong type (step 2).

| Step | Questions to ask | Reflexes | Warning to raise |
|----------|----------------|--------------|--------------|
| **1. The table** | What does a row represent (the **grain**)? Which column identifies it? How many rows, how many columns, what period? | `shape`, `info`, `head`, unique key | a key that repeats, a row that is not what you thought |
| **2. The types** | Does each column have the right type (number, date, category, text)? | `dtypes`, explicit conversions | dates as text, numbers as text, identifiers read as numbers |
| **3. Missing values** | What share of values is missing, and **where**? | `isna().mean()`, missing values by group | more than 5% missing, missing values concentrated in one group |
| **4. Each variable** | Center, spread, shape, categories? | quantiles, histogram, sorted bars | strong skewness, dominant category, rare categories, constant column |
| **5. Relationships** | Which variables vary together? Which third variable could explain everything? | correlation matrix, boxes by group, cross-tabulations, "within the same season" | very strong correlation (redundant variables), Simpson |
| **6. Time and anomalies** | What rhythms (week, season, trend)? Which days stand out, and are they errors, events, or poorly known regularities? | profiles, local reference, robust score, calendar of events | break in level, isolated value, duplicated date |

Each line takes a few minutes to check; **write down** what you find, even when all is well, because the absence of anomalies is information.

### 1.4.2 Automating the first round

Part of this list can be programmed. The chapter's `eda_report` function computes, for any table, the types, the missing values, a summary of the numeric and categorical variables, and the strong correlations, and raises **alerts** in plain language. Let us apply it to the customer file.

```python
r = O.eda_report(customers, key="customer_id")
print(r["rows"], "rows,", r["columns"], "columns")
print(r["types"].to_string())
print(*r["alerts"], sep="\n")
```
<!--output-->
```text
6000 rows, 8 columns
                      type  missing_pct  distinct
customer_id          int64          0.0      6000
signup_date            str          0.0      2541
birth_year           int64          0.0        68
city                   str          0.0        20
acquisition_channel    str          0.0         3
loyalty_card         int64          0.0         2
valid_email          int64          0.0         2
marketing_consent    int64          0.0         2
customer_id: a different value on every row (an identifier?)
signup_date: dates stored as text (convert them)
city: 2 rare category(ies) (under 1%)
```

The report raises three alerts. `customer_id` has a different value on every row: it is indeed an **identifier** (no duplicate-key alert), which is reassuring. `signup_date` is stored as **text**: it must be converted to a date before you compute a customer's tenure. `city` has two rare categories (under 1% of customers each): numbers about those cities will rest on few customers. Finally, the table shows 0% missing in every column: no cell is empty (which does not say that the values are right).

Let us try it on the daily data, which contain continuous measurements.

```python
r2 = O.eda_report(days, key="date")
print(r2["numeric"].to_string())
print(*r2["alerts"], sep="\n")
```
<!--output-->
```text
                min   median     mean      max  skewness
weekday         1.0     4.00     4.00     7.00      0.00
order_count     9.0    30.50    33.21    97.00      1.24
revenue       736.8  3100.66  3333.17  9982.99      0.96
avg_temp       -2.6    13.20    13.09    27.70     -0.01
rain_mm         0.0     0.00     1.72    27.00      2.70
promo_active    0.0     0.00     0.14     1.00       NaN
ad_spend       50.5   174.45   208.06   781.60      1.37
date: a different value on every row (an identifier?)
revenue: a different value on every row (an identifier?)
rain_mm: very skewed (2.70): look at the median and the log scale
order_count and revenue: strong correlation (0.92)
```

The alerts are different: the column `rain_mm` is **very skewed** (many days without rain, a few days of heavy rain), but the advice about the log scale does not apply as it stands, since zero has no logarithm; `order_count` and `revenue` are **redundant** (correlation of 0.92). The function also reports `date` and `revenue` as "a different value on every row": for `date`, that is what you expect of a key; for an amount, it is a false alarm, of no consequence. The skewness of `promo_active` is not computed (`NaN`): it is of no interest for a column of 0s and 1s.

> ⚠️ **Pitfall: believing an alert, or believing its absence.** An alert is a **question** (intended? unimportant? to be corrected?), never a conclusion. And the absence of an alert proves nothing: the function does not see that one day's revenue is ten times too high, nor that a category is misspelled, nor that December dominates everything. **An automatic report replaces the typing, not the looking.**

### 1.4.3 What the report does not do, and how to complete it

The function does not replace three things, which the analyst adds by hand:

1. **The charts.** A histogram, a scatter plot, or a series shows what a table of numbers hides. Draw them for the variables that the report has flagged.
2. **The business rules.** An amount must equal quantity × price, a delivery date comes after the order date: these rules are written as **checks** (Volume II, section 3.2) and added to the list.
3. **The calendar of events.** Sales, closures, outages, campaigns: without it, every anomaly is an investigation.

### 1.4.4 Writing up an exploration

An exploration ends with a **short written report**. Here is a reusable outline, which fits on one page.

> **File explored:** name, grain, period, number of rows, source.
>
> **Quality:** types corrected, missing values (where, how many), duplicates, useless columns.
>
> **What we learned about each variable** (one sentence per important variable).
>
> **Notable relationships**, with the third variable considered.
>
> **Rhythms** (week, season, trend) and **anomalies** (date, nature: error, event, regularity), with the action decided.
>
> **Open questions** and **proposed method** for what comes next (test, regression, segmentation, series).

This page is the **deliverable** of the exploration: it is what the owner will read, and it is what decides the next step.

> ✅ **Key takeaways.** An exploration always follows the same thread: table, types, missing values, variables, relationships, time and anomalies. Automate the first round, keep your eyes for the rest, and **write down** what you found, including that all is well.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercises 1.13 and 1.14.


## Chapter 1 summary

You can now:

- **explore** a single variable with the three-move method (summarize, draw, write one sentence): median, quartiles, and percentiles for a skewed variable, **log scale** for amounts, **one bar per value** for a discrete variable, **sorted bars** for a categorical one, a **line** for a series;
- **choose the bins** of a histogram (Sturges' and Freedman-Diaconis rules, trying two or three values) and avoid three reading pitfalls: the mean, the truncated axis, too many bins;
- **explore relationships** according to the type of the two variables (scatter plot and correlation, boxes and means with intervals, cross-tabulations and profiles, correlation matrix), and read a **measure of strength** such as Cramér's V;
- **recognize a confounder** (the season) by comparing "within the same season", and a **Simpson's paradox** (promotion days bring in less on average, but more within the same month);
- **measure regular patterns** (index by day of the week and by month) and a **change of level** at constant composition (the 3% price increase);
- **detect incidents** with a local reference, a relative gap, and a robust z-score (MAD), **evaluate** the method with precision and recall, and **tell apart** an error, an event, and a poorly known regularity;
- (optionally) **run through an exploration checklist**, automate its first round, and write the one-page report.

The following table sums up **what we measured** on the shop's data, with the **built-in truth** when it is known.

| Question | Measured result | What to remember |
|---|---|---|
| Order value: mean and median | \$100.4 and \$79.8; skewness 1.85 | six orders out of ten are below the mean; report the median |
| The "68%" rule on order value | 78.2% within one standard deviation | do not read the standard deviation as you would for a bell curve |
| Order value, in logarithms | skewness −0.71 | the log scale brings the shape closer to a bell |
| Bins of a histogram | 17 (Sturges) against 177 (Freedman-Diaconis) | try two or three values |
| Delivery times | median 6 days; 96.2% in 8 days or less | for a service level, use percentiles |
| Annual revenue | \$1,139, \$1,189, then \$1,325 thousand (+4.4% then +11.4%) | strong season (low in February, peak in December) and a trend |
| Correlation advertising - orders | 0.53 overall, 0.10 within the same month | the season explains most of the link |
| Order value by channel | \$100.9, \$99.8, \$100.5 (overlapping intervals) | no detectable difference between channels |
| Delivery time by carrier | 5.2, 5.8, 6.7 days (separate intervals) | Carrier C is clearly slower |
| Return rate by channel | 3.1%, 6.7%, 9.0% (Cramér's V 0.118) | the channel matters for returns, not for promo codes (0.010) |
| Promotion and revenue | \$3,300 against \$3,339 overall, but more in every comparable month | Simpson's paradox: compare within the same season |
| Weekly rhythm | Saturday 1.39 times the average, Sunday 0.67 | there is no "typical day" |
| The 2025 price increase | invisible in the monthly order value; index 1.000 then 1.030 for the same products | compare at constant composition |
| The 1.5 interquartile range rule on revenue | 29 days flagged, 90% in November or December | the season creates false alarms |
| Incident detection (threshold 4) | 11 days flagged, 6 real ones out of 8: precision 55%, recall 75% | a threshold is a trade-off between false alarms and missed incidents |

The thread running through the chapter fits in one sentence: **before you model, look, draw, and compare comparable things**. Each result of an exploration is a **better question**: *does advertising drive sales within the same season? Does Carrier C explain the late deliveries? By how much does the promotion increase orders?* The following chapters answer them with tools that measure uncertainty: tests and A/B tests (chapter 2), regression (chapter 3), segmentation (chapter 4), time series (chapter 5).

> 🧭 **In practice: a checklist before you move on.**
> 1. You know what **a row** represents and what identifies it (introduction, 1.4).
> 2. Each important variable has **its sentence** (1.1); amounts have been looked at on a log scale.
> 3. Group comparisons have **intervals**, and you have looked for the confounder (1.2).
> 4. The **rhythms** (week, season) are known, the anomalies dated and **qualified** (error, event, regularity) (1.3).
> 5. The **one-page report** is written (1.4).

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.7 (summarizing order value, choosing bins, scatter plots and season, comparing groups, weekly profiles and price index, detecting incidents, automatic report) and exercises 1.1 to 1.14.

Chapter 2 takes up the question that naturally follows exploration: **is this difference real, or due to chance?** That is the subject of hypothesis tests and A/B tests.


---

# Chapter 2: Hypothesis Tests, A/B Tests, and Correlation

> "An observed gap is a question, not an answer."

On Monday morning, the owner arrives with a feeling of victory.

"Last week's email, the one with the new subject line: **3.4% purchases against 2.9%** for the old one. We keep it for all our campaigns, right?"

You look at the numbers. 3.4 is larger than 2.9. But 12,000 people received the email, and each group has 6,000 contacts: out of 6,000 contacts, 2.9% makes 175 buyers, and 3.4% makes 203. The difference is **28 buyers**. Did the new subject line make them buy, or did the luck of the draw, from one group to the other, happen to place 28 more buyers on one side?

That is the question of this chapter, and it is the most frequent one in an analyst's whole life: **is an observed gap real, or is it noise?** We answer with three families of tools.

- **Hypothesis tests** (section 2.1) give a disciplined way of saying "this gap is hard to reconcile with chance" or "this gap could very well be chance", and of **not confusing** the two.
- **A/B tests** (section 2.2) are hypothesis tests applied to an **experiment**: we compare two versions (an email subject line, a checkout page) by showing them to groups drawn at random. It is the safest setting for talking about a **cause**.
- **Correlation** (section 2.3) measures the relationship between two observed variables. It is a tool for exploring; it says nothing about the cause, and we will see how a high figure can mislead.

Two optional sections complete the chapter: a **catalog of the classic tests** (2.4), and the **power** of a test, that is, the sample size you need to have a chance of seeing what you are looking for (2.5).

## The path through this chapter

- **2.1 Essential tests and when to use them**: null hypothesis, p-value (and the five ways to misunderstand it), type I and type II errors, confidence interval, and a decision tree for choosing your test.
- **2.2 A/B tests: design and reading the results**: prepare a test before launching it, read the email test (not significant… and why), check the split of the groups on the checkout page test, avoid the traps (peeking, comparing ten subgroups), decide, and report.
- **2.3 Correlation analysis**: Pearson, Spearman, Kendall, scatter plots, spurious correlation, time series, and the (cautious) step from correlation to cause.
- **➕ 2.4 Catalog of statistical tests**: a table for choosing, and one worked example for each classic test.
- **➕ 2.5 Power analysis and sample size**: how many people to survey or observe, how long to wait.

> 💡 **The thread of the chapter.** A test does not say "this effect is true" or "false". It answers a narrower question: *if nothing were going on, would we often see a gap this large?* The answer only makes sense if the experiment was well designed, large enough, and read only once.

## The data of this chapter

> 📦 **The data.** Everything is **simulated** (see the docstring of `build/analysis_data_a3.py`) and already clean, and the **built-in truth** is known; we will reveal it after each analysis, so that you can judge what the method recovers and what it misses.

- `ab_email.csv`: 12,000 contacts of a mailing list (half of them customers, half of them contacts who have never bought), split at random between subject line **A** (old) and **B** (new); for each one, the open, the click, the purchase within 7 days, and its amount.
- `ab_site.csv`: about 38,600 website sessions over three weeks in June, with the old checkout page (**A**) or the new one (**B**), the device used, and whether the session led to an order.
- `daily_activity.csv`: the shop's 1,096 days, with orders, revenue, temperature, rain, the day's promotion, and advertising spend.
- The shop's tables (`orders.csv`, `order_lines.csv`, `returns.csv`, `products.csv`) for the examples in the catalog of tests.


A reminder of the basics this chapter needs: the standard error, the confidence interval of a mean and of a proportion, and the difference between correlation and causation (Volume I, sections 1.3.3, 1.3.4, and 1.4).


## 2.1 Essential tests and when to use them

A hypothesis test is a **procedure** for deciding whether a gap observed in a sample is large enough for us to stop believing that it comes from chance alone. This section gives the logic (a single one, valid for all tests), the five mistakes people make most often when reading a p-value, then the four tests an analyst uses most, and the decision tree for choosing among them.

### 2.1.1 One question, two hypotheses

Let us go back to the owner's email. We compare the share of buyers in group A (old subject line) and group B (new subject line). A test starts by writing down **two hypotheses** that exclude each other.

- The **null hypothesis**, written $H_0$, says "nothing is going on": the new subject line does not change the probability of buying. The two groups have the same true purchase rate, and the observed gap is only the luck of the draw.
- The **alternative hypothesis**, written $H_1$, says "something is going on": the true rates are different (a **two-sided** test, the default choice), or the rate of B is higher than that of A (a **one-sided** test, used only if you had decided in advance that a decrease would not matter at all).

The logic is that of a **trial**. The accused is presumed innocent ($H_0$); they are declared guilty ($H_1$) only if the evidence would be **very hard to explain** were they innocent. And an acquittal does not prove innocence: it only says that the evidence is not sufficient. This is the key to the chapter: *"not significant" does not mean "no effect"*.

> 💡 **Intuition.** A test answers this: "*If nothing were going on, would we often see a gap as large as the one I observed?*" If we would see one often, the gap proves nothing. If we would see one rarely, we have a reason to doubt $H_0$.

### 2.1.2 The p-value, without jargon

The **p-value** is the probability in that question: *if $H_0$ were true, what would be the probability of observing a gap at least as large as ours?* The smaller it is, the more surprising the gap is under $H_0$.

We can **build it without a formula**, through a thought experiment that the computer carries out in a second. If the new subject line changes nothing, then the label "A" or "B" stuck on each contact is arbitrary: we can **shuffle** the labels at random without changing the world. So we shuffle the 12,000 labels, recompute the gap in purchase rates, and start again 10,000 times. The share of shuffles that give a gap **at least as large as the real gap** is the p-value.

```python
rng = np.random.default_rng(1)
bought = email["purchase_7d"].values
is_b = (email["group"] == "B").values
observed_gap = bought[is_b].mean() - bought[~is_b].mean()
shuffles = np.empty(10000)
for k in range(10000):
    m = rng.permutation(bought)                   # shuffle the results: the A/B labels no longer mean anything
    shuffles[k] = m[:6000].mean() - m[6000:].mean()
p_perm = np.mean(np.abs(shuffles) >= abs(observed_gap))
print("observed gap:", round(observed_gap * 100, 2), "points | p-value by shuffling:", round(p_perm, 3))
```
<!--output-->
```text
observed gap: 0.47 points | p-value by shuffling: 0.161
```


![Distribution of the gaps in purchase rates obtained by shuffling the labels A and B at random; the orange lines mark the gap actually observed and its opposite.](figures/ch02-shuffle.png)

The figure reads as follows: if the new subject line had no effect, gaps of the size of the observed one (the orange line) or larger would appear in about **16%** of the shuffles. That is not rare at all. The gap of 28 buyers is therefore **compatible with chance**, and the p-value is about 0.16.

We get a similar value with the **formula** of the test that compares two proportions (the $z$-test), which we will use from now on because it requires no simulation: we divide the observed gap by its standard error under $H_0$, which gives a statistic $z$; the p-value is then read from the normal distribution.

$$z=\frac{\hat p_B-\hat p_A}{\sqrt{\hat p\,(1-\hat p)\left(\frac1{n_A}+\frac1{n_B}\right)}},\qquad \hat p=\frac{x_A+x_B}{n_A+n_B}.$$

```python
res = O.two_proportions(175, 6000, 203, 6000)
print({k: round(float(v), 4) for k, v in res.items()})
```
<!--output-->
```text
{'pa': 0.0292, 'pb': 0.0338, 'gap': 0.0047, 'ci_low': -0.0016, 'ci_high': 0.0109, 'z': 1.4634, 'p': 0.1434}
```

The $z$-test gives $z=1.46$ and a p-value of **0.143**, close to the one from shuffling (0.16). The small difference is normal: shuffling approaches, by simulation, the **exact** calculation (that of Fisher's test, which gives 0.158), while the $z$-test replaces this calculation with a normal approximation. The gap is **0.47 points**, with a 95% confidence interval from **−0.16 to +1.09 points**: it contains zero.

> 📐 **Where does this formula come from?** Under $H_0$, both groups have the same rate $p$, which we estimate with the overall proportion $\hat p$ of buyers; the gap $\hat p_B-\hat p_A$ then has variance $p(1-p)(1/n_A+1/n_B)$ (the sum of the variances of two independent proportions). Divided by its standard deviation, it approximately follows a standard normal distribution (central limit theorem). The p-value is the probability that $|Z|$ exceeds the observed value.

### 2.1.3 The five misreadings of the p-value

The p-value is the most misunderstood object in statistics. Here are the five classic misreadings, to go over again before each report. Here, $p=0.143$.

1. **"There is a 14% chance that the subject line is useless."** False. The p-value is computed **assuming** that the subject line is useless: so it cannot give the probability of that hypothesis. It says: *if* the subject line is useless, *then* a gap at least this large happens in 14% of draws.
2. **"$p>0.05$, so there is no effect."** False, and it is the costliest mistake. A nonsignificant test says that the data **do not settle the question**. We will see in 2.2.2 that this experiment was **too small** to detect the real effect (which exists: it was built into the data).
3. **"$p<0.05$, so the effect is large."** False. With enough data, a tiny effect becomes "significant" (see below, 2.1.5). The p-value measures **surprise**, not **size**.
4. **"$p=0.049$ is a discovery, $p=0.051$ is not."** False. The 0.05 level is a convention; 0.049 and 0.051 say the same thing. Look at the gap and its confidence interval.
5. **"I tried ten tests and found one at 0.03: it is real."** Nothing allows you to say so. Out of twenty tests where nothing is going on, we expect **one**, on average, to be "significant" at 5%; this is the problem of **multiple comparisons**, covered in 2.2.5.

> ⚠️ **Pitfall.** In a report, never say "there is an x% chance that…" on the basis of a p-value. Say: "a gap at least this large would be observed in x% of cases if the two versions were equivalent" or, better, give the gap and its interval.

### 2.1.4 Type I and type II errors, significance level, and power

A test can be wrong in two ways, like a trial.

| | $H_0$ is true (nothing is going on) | $H_1$ is true (there is an effect) |
|---|---|---|
| **We reject $H_0$** | **Type I error** (false positive), probability $\alpha$ | Right decision (probability $1-\beta$: the **power**) |
| **We do not reject $H_0$** | Right decision | **Type II error** (false negative), probability $\beta$ |

The **significance level** $\alpha$ (very often 5%) is the probability of a false positive that we accept **in advance**: by setting $\alpha=5\%$, we commit to rejecting $H_0$ when the p-value is below 0.05. The **power** $1-\beta$ is the probability of detecting a real effect of a given size; the usual target is 80%. It depends on three things: the **size of the effect**, the **size of the sample**, and the level $\alpha$. The two errors pull against each other: for a given sample size, demanding fewer false positives (a smaller $\alpha$) costs power.


![Two bell curves: that of H0 (no effect) and that of H1 (real effect of 0.4 points); the two red areas, beyond the thresholds −1.96 and +1.96, form the type I error, and the orange area is the type II error.](figures/ch02-errors.png)

The figure shows our case: if the new subject line really brings 0.4 points of extra purchases (the blue curve), the great majority of this curve stays **between the two thresholds**: the experiment **misses** the effect in about three cases out of four, because 6,000 people per group, with a purchase rate of 3%, are not enough to tell such a small gap from noise. We will compute this power in 2.2.2.

### 2.1.5 The confidence interval rather than the p-value alone, and why "significant" is not "important"

A p-value only says whether the gap is easy or hard to explain by chance. A **confidence interval** answers the question the owner cares about: "*by how much?*" It gives **the size of the effect and its uncertainty**, and it lets you read at a glance the test (is zero inside the interval?) **and** the importance (are the values in the interval large or small for the business?).

The test on email opens shows the opposite of the purchase test: the gap is **clear**.

```python
opens = email.groupby("group")["opened"].agg(["sum", "size"])
res_open = O.two_proportions(opens.loc["A", "sum"], opens.loc["A", "size"], opens.loc["B", "sum"], opens.loc["B", "size"])
print(f"opens A {res_open['pa']:.1%} | B {res_open['pb']:.1%} | gap {res_open['gap']*100:.2f} pts, "
      f"CI [{res_open['ci_low']*100:.2f}, {res_open['ci_high']*100:.2f}], p = {res_open['p']:.1e}")
```
<!--output-->
```text
opens A 21.8% | B 26.1% | gap 4.27 pts, CI [2.74, 5.79], p = 4.4e-08
```

The new subject line raises the open rate by **4.27 points** (from 21.8% to 26.1%), with an interval from 2.74 to 5.79 points: the effect is clearly established, and even the low end is a sizable increase. The p-value is tiny, but it says nothing about that size.

Conversely, a **significant** effect can be **negligible**. If we sent the email to two million people (one million per group) and the purchase rate went from 3.00% to 3.05%, the test would be significant… for a gain of **five hundredths of a point**.

```python
big = O.two_proportions(30000, 1_000_000, 30500, 1_000_000)
print(f"gap {big['gap']*100:.3f} points, CI [{big['ci_low']*100:.3f}, {big['ci_high']*100:.3f}], p = {big['p']:.3f}")
```
<!--output-->
```text
gap 0.050 points, CI [0.003, 0.097], p = 0.039
```

The p-value is 0.04: "significant". But the effect is worth five hundredths of a point, and the interval runs from 0.003 to 0.097 points: for our list of 12,000 contacts, that would make **6 more purchases** per mailing, and 12 at best. Whether this gain is worth the trouble depends on the number of mailings and on the cost of the change, not on the p-value. **Significant** answers "*is chance enough to explain the gap?*"; **important** answers "*does it matter to the business?*" You always need both.

> ✅ **Key takeaways.** Report **the gap, its confidence interval, and the p-value**, in that order. If all the values in the interval lead to the same decision, the p-value does not change it; if they lead to opposite decisions, you need more data.

### 2.1.6 The four tests you will use most

Almost all of an analyst's questions come down to four situations.

#### Comparing two proportions

This is the case of the purchase rate, the conversion rate, the return rate. The $z$-test above is the simplest. Two variants give almost the same result: the **chi-square test** (which is the square of $z$; here $\chi^2=2.14=z^2$, same p-value 0.143, provided you turn off the continuity correction that `scipy` applies by default to 2 × 2 tables) and **Fisher's exact test** (p-value 0.158), preferable when the counts are very small (fewer than 5 expected in a cell).

```text
chi-square: 2.14 | p = 0.143 | Fisher p = 0.158
```

#### Comparing two means

This is the case of the average order value by channel. **Welch's $t$-test** compares two means **without assuming** that the two groups have the same variance: it is the default choice. For the 2025 average order value of the website (\$101.63) and of the shop (\$103.08), the gap is \$1.45; the $t$ statistic is −0.94 and the p-value 0.345: the data show no difference. The 95% interval of the gap website − shop, from −\$4.5 to +\$1.6, says what remains possible: if there is a difference, it hardly exceeds \$4 or \$5. Student's $t$-test (which assumes equal variances) gives 0.344 here: almost the same thing, but Welch costs nothing and avoids the error when the variances differ.

```text
average order Website 101.63 | Shop 103.08 | Welch t = -0.94 , p = 0.345 | Student p = 0.344 | Mann-Whitney p = 0.447
gap Website − Shop: -1.45 dollars | 95% CI (Welch): from -4.5 to 1.6
```

#### Comparing skewed distributions

Amounts are skewed (Volume I, section 1.1): a few large orders pull the mean up. There are two options. The **Mann-Whitney test** compares **ranks** rather than values: it asks whether a value drawn at random from one group tends to be larger than a value drawn from the other. The **bootstrap** recomputes the gap between means on thousands of resamples of the observed data, which gives an interval without any assumption about the shape of the distribution. For the website and shop orders, Mann-Whitney gives $p=0.447$, the same conclusion as Welch.

#### Comparing paired measurements

When the two series concern **the same units** (the same days, the same customers before and after), we do not compare two independent groups: we compute the **difference for each unit**, then test whether its mean is zero (**paired $t$-test**, or **Wilcoxon test**, which works on ranks, if a few differences are extreme; it does assume, however, that the differences are roughly symmetric). Example: the number of orders **on the website and in the shop, day by day** in 2025. The two series share the season and the day of the week; by comparing day by day, we neutralize these common effects.

```python
by_day = orders[orders["order_date"] >= "2025-01-01"].groupby(["order_date", "channel"]).size().unstack(fill_value=0)
t_pair = stats.ttest_rel(by_day["Website"], by_day["Shop"])
t_ind = stats.ttest_ind(by_day["Website"], by_day["Shop"], equal_var=False)
wil = stats.wilcoxon(by_day["Website"], by_day["Shop"])
print("mean per day: Website", round(by_day["Website"].mean(), 2), "| Shop", round(by_day["Shop"].mean(), 2))
print("unpaired t (for comparison):", round(t_ind.statistic, 2))
print("paired t:", round(t_pair.statistic, 2), "| p-value:", f"{t_pair.pvalue:.1e}", "| Wilcoxon:", f"{wil.pvalue:.1e}")
```
<!--output-->
```text
mean per day: Website 16.65 | Shop 14.91
unpaired t (for comparison): 3.55
paired t: 6.04 | p-value: 3.8e-09 | Wilcoxon: 2.5e-08
```

The website receives on average 1.74 more orders per day than the shop (16.65 against 14.91); the gap is highly significant (p of the order of $10^{-9}$). An unpaired test, which would ignore the fact that these are the same days, would be less powerful: here it gives $t=3.55$ instead of 6.04, because the variation due to the calendar is added to the noise. On a smaller sample, this loss could be enough to miss the gap.

### 2.1.7 A decision tree for choosing your test

Two questions are enough to find the right test: **which variable** are you measuring, and **on which groups**?

| What you compare | Groups | Default test | If the conditions are not met |
|---|---|---|---|
| A **proportion** (purchase, return, conversion) | 2 independent groups | $z$-test of two proportions (or chi-square) | Fisher if the counts are small |
| A proportion, **several categories** | 2 categorical variables | chi-square test of independence | Fisher, or merge the rare categories |
| A **mean** (order value, duration) | 2 independent groups | Welch's $t$ | Mann-Whitney or bootstrap if very skewed and a small sample |
| A mean | 3 groups or more | ANOVA | Kruskal-Wallis |
| A mean, **same units** (before/after, day by day) | 2 paired measurements | paired $t$ | Wilcoxon |
| The relationship between **two numeric variables** | a single population | correlation (section 2.3) | Spearman if nonlinear or with extreme values |

> 🧭 **In practice.** With more than a few hundred observations per group, Welch's test, the $z$-test, and the chi-square test most often give the same conclusion as their "robust" variants. Do not waste time hesitating between them: spend it on **checking that the test answers the right question** (who is compared with whom, on which unit, over what period?).

> 📒 **Practice.** Workbook, chapter 2: application 2.1, exercises 2.1 to 2.4.


## 2.2 A/B tests: design and reading the results

An A/B test is an **experiment**: we draw at random who sees version A and who sees version B, then we compare a measured result. The random draw is what gives an A/B test a strength that no correlation will ever have: since the two groups differ, on average, **only** in the version they saw, a gap that is not due to chance is **caused** by the version. This section explains how to prepare a test, how to read the shop's two tests (the email one, which does not conclude, and the checkout page one, whose split is suspicious), the traps that make tests lie, and how to decide.

### 2.2.1 Design before you launch

Most failed tests had failed **before** they were launched. Six decisions, to be written down **before** looking at any result, make up the **design sheet**.

| Decision | Question to settle | Example (email) |
|---|---|---|
| **The hypothesis** | What do we expect, and why? | A shorter subject line increases opens and purchases |
| **The unit** | Who is drawn at random? | The contact (one address), not the email or the session |
| **The primary metric** | A single deciding metric | Purchase within 7 days (not the open, which is only a means) |
| **The guardrail metrics** | What must not get worse | Unsubscribe rate, returns |
| **The size and the duration** | How many contacts, how long, fixed **in advance** | Computed in 2.5 for a minimum effect that matters |
| **The decision rule** | What do we do depending on the result? | Roll out if the confidence interval excludes zero **and** the effect exceeds 0.3 points |

Three principles govern them.

- **The random draw is the only real protection.** If you give version B "to loyal customers" and version A "to the others", you are no longer testing the version: you are comparing two populations. The draw must be made by a random process (a hash function applied to the identifier does the job very well), never "every other day" or "new customers against old ones".
- **One primary metric, chosen in advance.** If you look at ten metrics on which nothing is going on, you have about a 40% chance of seeing at least one come out significant by chance (if they are independent; 2.1.3, fifth misreading). The other metrics are there to **understand**, not to **conclude**.
- **The size is fixed before, not during.** Stopping a test "as soon as it is significant" is the surest way to produce false positives (2.2.6).

> ⚠️ **Pitfall.** An A/B test demonstrates a cause only for **the population that was drawn** and **during the test period**. A result obtained in June on June's visitors does not carry over to the January sales without some thought.

### 2.2.2 Reading the email test

The email was sent to 12,000 contacts drawn at random. Three metrics are available; the one that counts (the primary metric) is the 7-day purchase. We compute all three to see how the test reads.

```python
rows = []
for name, col in [("open", "opened"), ("click", "clicked"), ("7-day purchase", "purchase_7d")]:
    t = email.groupby("group")[col].agg(["sum", "size"])
    r = O.two_proportions(t.loc["A", "sum"], t.loc["A", "size"], t.loc["B", "sum"], t.loc["B", "size"])
    rows.append([name, f"{r['pa']:.2%}", f"{r['pb']:.2%}", f"{r['gap']*100:+.2f}",
                 f"[{r['ci_low']*100:+.2f}, {r['ci_high']*100:+.2f}]", f"{r['p']:.4f}"])
print(pd.DataFrame(rows, columns=["metric", "A", "B", "gap (pts)", "95% CI", "p"]).to_string(index=False))
```
<!--output-->
```text
        metric      A      B gap (pts)         95% CI      p
          open 21.82% 26.08%     +4.27 [+2.74, +5.79] 0.0000
         click  3.88%  4.88%     +1.00 [+0.27, +1.73] 0.0075
7-day purchase  2.92%  3.38%     +0.47 [-0.16, +1.09] 0.1434
```

We read it line by line, **starting with the primary metric**: **purchases** go from 2.92% to 3.38% (+0.47 points), but the confidence interval, from −0.16 to +1.09 points, **contains zero** and the p-value is 0.143: the test **does not conclude**. **Opens** and **clicks**, on the other hand, clearly increase (+4.27 and +1.00 points): the new subject line attracts more opens and clicks, but this has not been demonstrated for purchases. (A p-value displayed as 0.0000 is not zero: it is below 0.0001.)

> ⚠️ **Pitfall.** In real life, be wary of the **open** rate: some email programs load images automatically, which counts as opened messages that nobody has read. Clicks and purchases are safer measures.

> 💡 **Intuition.** "Not significant" reads: *I cannot say whether the subject line changes purchases*. It is neither "it changes nothing" nor "it changes a little". The useful question becomes: *could the experiment have seen the effect I care about?* That is the question of **power**.

#### Could this test have seen anything?

The data are simulated and the **built-in truth** is known: the new subject line really does raise the purchase rate, from **3.0% to 3.4%**, that is, by 0.4 points. Should an experiment with 6,000 contacts per group have seen it? We measure this by simulation: we replay the experiment 4,000 times with these two true rates, and count the share of experiments that conclude.

```python
rng = np.random.default_rng(1)
power = O.simulated_power(rng, 0.030, 0.034, 6000)
n_required = O.size_two_proportions(0.030, 0.034)
print("share of experiments that detect the real effect:", round(power, 3))
print("sample size per group for 80% power:", round(n_required))
```
<!--output-->
```text
share of experiments that detect the real effect: 0.236
sample size per group for 80% power: 30387
```

The **power** of this test is about **24%**: even if the new subject line does bring 0.4 points, three experiments out of four will not conclude. To have an 80% chance of seeing it, we would have needed about **30,400 contacts per group**, more than five times what the list allowed. So the test did not fail because the effect did not exist, but because the effect was **too small for this sample size**.

> ✅ **Key takeaways.** Before launching a test, compute the **size required** for the minimum effect that would matter to the business (2.5). If the list is too small, do not launch the test as it is: it would have little chance of concluding. And if a nonsignificant test is already behind you, compute the power **afterwards for an effect that matters** (not for the observed effect), to say what the test could have seen.

### 2.2.3 The amount: a heavy tail

The owner also asks: "And in dollars? Do the customers of the new subject line spend more?" The **purchase amount per contact** is a difficult measure: 97% of contacts do not buy, and those who do spend very unequal amounts.

```python
buyers = email[email["purchase_7d"] == 1]
print(email.groupby("group")["amount_7d"].agg(mean="mean", median="median").round(3).T.to_string())
print(buyers.groupby("group")["amount_7d"].agg(buyers="size", mean="mean", median="median").round(1).T.to_string())
```
<!--output-->
```text
group       A      B
mean    2.722  3.093
median  0.000  0.000
group       A      B
buyers  175.0  203.0
mean     93.3   91.4
median   69.3   71.6
```

Per contact, the **mean** is \$2.72 for A and \$3.09 for B; the **median** is zero in both groups (most contacts spend nothing). Among buyers only (175 and 203), the mean is \$93.3 and \$91.4: the observed order value **is not higher** with B. If the amount per contact seems higher, it is only because there are more buyers, and that difference has not been demonstrated. (A caution: the buyers of A and those of B were not drawn at random, since the subject line may change **who** buys; only the comparison per contact keeps the strength of the experiment.)

Three methods give the same conclusion, with different assumptions.

```python
a, b = (email.loc[email["group"] == g, "amount_7d"].values for g in ("A", "B"))
rng = np.random.default_rng(1)
boot = np.array([rng.choice(b, 6000).mean() - rng.choice(a, 6000).mean() for _ in range(3000)])
welch, mw = stats.ttest_ind(b, a, equal_var=False), stats.mannwhitneyu(b, a)
print("gap between means:", round(b.mean() - a.mean(), 2), "dollars")
print("Welch p =", round(welch.pvalue, 3), "| Mann-Whitney p =", round(mw.pvalue, 3))
print("bootstrap, 95% CI:", np.percentile(boot, [2.5, 97.5]).round(2))
```
<!--output-->
```text
gap between means: 0.37 dollars
Welch p = 0.324 | Mann-Whitney p = 0.141
bootstrap, 95% CI: [-0.39  1.09]
```

```text
share of the 120 largest amounts (1% of contacts) in the total: 0.595
```

The gap between means (+\$0.37 per contact) has a confidence interval from −\$0.39 to +\$1.09 and p-values of 0.32 (Welch) and 0.14 (Mann-Whitney): we can conclude nothing about the amount. (With 97% zeros, the Mann-Whitney test mostly compares the shares of buyers: its p-value is almost that of the test of proportions, 0.143.) The amount per contact is a **heavy-tailed** variable: with the two groups combined, **the 120 contacts who spend the most (1% of the sample) make up 60% of the dollars**. A few very large orders can tip a mean; that is why we first test the **proportion of buyers**, which is more stable, and treat the amount with caution (bootstrap, median among buyers, or capping of extreme values).

### 2.2.4 The checkout page test: check the split first

The second experiment is about the website's new checkout page, tested in June on about 38,600 sessions. The intended split was **50/50**. Before comparing conversions, a common-sense check: **is the observed split really 50/50?**

```python
counts = site["group"].value_counts().sort_index()
chi = stats.chisquare(counts.values)
print(counts.to_dict(), "| share of B:", round(counts["B"] / counts.sum(), 4))
print("chi-square against a 50/50 split:", round(chi.statistic, 1), "| p =", f"{chi.pvalue:.1e}")
```
<!--output-->
```text
{'A': 20048, 'B': 18574} | share of B: 0.4809
chi-square against a 50/50 split: 56.3 | p = 6.4e-14
```

We have 20,048 sessions for A and 18,574 for B: **48.1% of B** instead of 50%. The gap of 1,474 sessions is no accident: the chi-square test gives $\chi^2=56$ and a p-value of $6\times10^{-14}$. This is a **sample ratio mismatch** (SRM): somewhere in the chain, from the random draw to the recording, sessions of B were lost, and the groups we analyze are no longer those the draw had formed.

> ⚠️ **Pitfall.** A sample ratio mismatch makes the result suspect, whatever the observed conversion: the mechanism that made sessions of B "disappear" (here, as we will learn at the end, a filter) may just as well have removed sessions that convert badly or well. **Do not read the result before you have explained the mismatch.** In practice, check the split overall **and** by device, by day, by traffic source, to locate where the sessions are missing.

So we locate the mismatch. The breakdown of sessions by device differs between the groups:

```python
tab = pd.crosstab(site["device"], site["group"])
chi_dev = stats.chi2_contingency(tab)
print(tab.to_string())
print((tab / tab.sum()).round(3).to_string())
print("chi-square of independence, device × group:", round(chi_dev[0], 1), "| p =", f"{chi_dev[1]:.1e}")
```
<!--output-->
```text
group        A      B
device               
desktop   7195   5768
mobile   11688  11625
tablet    1165   1181
group        A      B
device               
desktop  0.359  0.311
mobile   0.583  0.626
tablet   0.058  0.064
chi-square of independence, device × group: 101.3 | p = 1.0e-22
```

**Desktop** sessions are missing in group B (5,768 against 7,195 in A, while on mobile the groups are almost equal). Desktops make up 31.1% of B's sessions against 35.9% of A's, so the groups no longer have the same composition. **The built-in truth**: a bot filter was applied to group B only and removed about 20% of its desktop sessions. In this simulation, the sessions removed were picked at random, so the conversion rate of the remaining desktop sessions is unchanged. (A real filter would mostly remove bots, which never buy, and would therefore inflate B's conversion.) But group B now contains **a larger share of mobile sessions**, which convert slightly better than desktop ones here: the overall comparison is distorted by the **mix**.

### 2.2.5 Overall effect, effect by device, multiple comparisons

Let us read the conversions all the same, knowing the limit of the test.

```python
t = site.groupby("group")["ordered"].agg(["sum", "size"])
g = O.two_proportions(t.loc["A", "sum"], t.loc["A", "size"], t.loc["B", "sum"], t.loc["B", "size"])
print(f"overall: A {g['pa']:.2%} | B {g['pb']:.2%} | gap {g['gap']*100:+.2f} pts, "
      f"CI [{g['ci_low']*100:+.2f}, {g['ci_high']*100:+.2f}], p = {g['p']:.3f}")
```
<!--output-->
```text
overall: A 3.53% | B 3.70% | gap +0.17 pts, CI [-0.21, +0.54], p = 0.379
```

Overall, B converts at 3.70% against 3.53% for A: +0.17 points, with an interval from −0.21 to +0.54 points and a p-value of 0.38: **nothing demonstrated**. The curious analyst then looks **by device** (and sees something appear).

```python
rows, pvals = [], []
for dev in ["mobile", "desktop", "tablet"]:
    x = site[site["device"] == dev].groupby("group")["ordered"].agg(["sum", "size"])
    r = O.two_proportions(x.loc["A", "sum"], x.loc["A", "size"], x.loc["B", "sum"], x.loc["B", "size"])
    rows.append([dev, int(x["size"].sum()), r["gap"] * 100, r["ci_low"] * 100, r["ci_high"] * 100, r["p"]])
    pvals.append(r["p"])
res = pd.DataFrame(rows, columns=["device", "sessions", "gap (pts)", "CI low", "CI high", "raw p"])
res["adjusted p (Holm)"] = O.holm(pvals)
print(res.round(3).to_string(index=False))
```
<!--output-->
```text
 device  sessions  gap (pts)  CI low  CI high  raw p  adjusted p (Holm)
 mobile     23313      0.570   0.072    1.069  0.025              0.075
desktop     12963     -0.509  -1.092    0.073  0.090              0.179
 tablet      2346     -0.908  -2.512    0.696  0.267              0.267
```

On **mobile**, the gap is +0.57 points, with an interval from 0.07 to 1.07 points and a raw p-value of **0.025**: "significant". But we ran **three tests** (three devices), and with three tests, the probability of finding at least one below 5% by pure chance is about 14%. **Holm's correction** (which keeps the overall risk of a false positive at 5% or less over the whole set of tests) adjusts the p-values: that of mobile becomes **0.075**, above the significance level. The result by device is therefore no longer significant.

```text
conversion of B reweighted to the device mix of A: 3.63 % | gap with A: 0.1 points
power on mobile for +0.75 points: level 5%: 0.85 | level 5% / 3: 0.73
six subgroups: raw p from 0.069 to 0.977 | adjusted p (Holm) from 0.41 to 0.98
```


![Gap in conversion between the new and the old checkout page for each device, with 95% confidence interval and p-values, raw and adjusted by Holm's method.](figures/ch02-devices.png)

The **built-in truth**: the new page really brings **+0.75 points on mobile** and **nothing on desktop or tablet**. The analysis by device therefore **guessed right** about the nature of the effect (on mobile, +0.57 points, with an interval that contains the true value), but it **did not demonstrate it**: the result passes the threshold before correction, not after. The number of sessions is not the only culprit: with about 23,000 mobile sessions, an effect of 0.75 points would be detected in about 85% of experiments if mobile had been the only comparison announced, and in about 73% with a significance level divided by three. Here, chance gave a gap slightly smaller than the real effect. Announcing mobile **in advance** would therefore have changed the conclusion. Notice also that the **intervals** are more instructive than the p-values: that of mobile barely excludes zero, that of desktop contains it, and that of tablet, three times as wide, teaches us almost nothing.

Two lessons, which hold well beyond this test.

- **Subgroups are a slippery slope.** Each additional split (device, new visitor, day of the week…) is one more test, so one more chance of finding a false positive. Six subgroups (device × new visitor) give, after Holm, adjusted p-values from 0.41 to 0.98: no effect stands out. Announce **in advance** the subgroups you will analyze, or present them as **leads** to be confirmed by a new test.
- **The composition of the groups matters.** With the sample ratio mismatch, B has a larger share of mobile sessions. If we **reweight** B so that it has the same device mix as A, B's conversion becomes 3.63% (instead of 3.70%): the overall gap is now only +0.10 points. Part of the apparent gap therefore came from the mix, not from the page.

> ✅ **Key takeaways.** The order for reading an A/B test: (1) is the split as planned? (2) the overall gap and its interval; (3) the guardrail metrics; (4) only then, the subgroups announced in advance, **corrected** for multiple comparisons.

### 2.2.6 Peeking: the trap of stopping early

The test's dashboard is opened every morning, and every morning the p-value is a little different. The temptation: stop as soon as it falls below 0.05. This is a serious mistake, and we can measure it by simulation. Imagine an **A/A** test: both groups receive **exactly the same version**; there is therefore no effect, and every "significant" conclusion is a false positive. We follow it for 21 days, with 900 sessions per day in each group, and compute the p-value **every day** on the cumulative data.

```python
rng = np.random.default_rng(7)
P = np.array([O.p_aa(rng) for _ in range(4000)])
weekly = [6, 13, 20]                              # days 7, 14, and 21
print("conclusion at 5% on day 21 only:", round((P[:, -1] < 0.05).mean(), 3))
print("conclusion at one of the three weekly checks (d7, d14, d21):", round((P[:, weekly] < 0.05).any(axis=1).mean(), 3))
print('"significant" on at least one of the 21 days:', round((P < 0.05).any(axis=1).mean(), 3))
```
<!--output-->
```text
conclusion at 5% on day 21 only: 0.052
conclusion at one of the three weekly checks (d7, d14, d21): 0.117
"significant" on at least one of the 21 days: 0.268
```

If we look only **once**, on day 21, we do get about 5% false positives. But by looking **every day** and stopping at the first p-value below 0.05, we are wrong in more than **one test out of four** (27% in this simulation): more than five times what the significance level promises. Even a weekly check (three looks) doubles the risk. The figure shows thirty A/A tests: eight of them fall below the threshold on at least one day, whereas only two are there on day 21.


![Thirty A/A tests (with no effect at all) followed for 21 days: p-value of each day on a logarithmic scale; eight curves fall below the 5% level on at least one day, and most of them climb back afterwards.](figures/ch02-peeking.png)

Three remedies, from the simplest to the most sophisticated: **fix the duration and the size in advance and conclude only at the end** (the golden rule); simply **look** at the dashboard without deciding, keeping the decision for the planned date; or, if you want to be able to stop earlier, use a **sequential** method designed for that purpose ("alpha spending" tests adjust the significance level at each look).

```text
smallest cumulative p-value over the 21 days of the checkout page test: 0.122
```

On the real checkout page test, the cumulative p-value never fell below 0.12 (the smallest is 0.122): the trap would not have caught us this time, but chance could have decided otherwise.

### 2.2.7 Novelty, interference, and duration

Three other sources of error are corrected by the design: novelty, interference, and duration.

#### The novelty effect

An unusual subject line first attracts curiosity, then the effect fades. Let us look at the gap in open rates between B and A by sending hour.

```text
gap in open rates B − A by sending-hour band (points): {'0-5 h': 4.2, '6-11 h': 5.9, '12-17 h': 3.7, '18-23 h': 3.3}
```

In our data, the gap in open rates between B and A is positive in each band of sending hours (between 3.3 and 5.9 points), and the built-in truth contains a novelty effect that fades as the sending goes on; but there is so much noise that this decline cannot be read in four bands. To detect a novelty effect, follow the effect **week by week** on a fairly long test, and be wary of very short tests.

#### Interference

We assume that the version seen by one person does not influence what another one does. This is false if users influence one another (a discount code that circulates, two members of the same household in different groups) or share a resource (a limited stock). In that case, draw **groups** at random (households, cities), not individuals.

#### Duration

Even if the required size is reached in two days, let the test run for **at least one full cycle** of the activity (here, one or two whole weeks, because Saturday is not Tuesday), so as not to measure just one particular day.

### 2.2.8 Deciding and reporting

At the end of the test, three decisions are possible, and **not significant** is not one of them.

| Result | Decision | Example |
|---|---|---|
| The interval excludes zero **and** the effect reaches the minimum that matters | **Roll out** | If opens had been the primary metric: +4.3 points (CI 2.7 to 5.8) |
| The interval contains zero **and** values that matter | **Wait, or run a larger test** | Purchases by email: CI −0.16 to +1.09 points, power of 24% |
| The interval contains only values too small to matter, or negative ones | **Drop it** (the effect, if there is one, is too small to matter or goes the wrong way) | — |

A test report fits on one page.

> **A/B test report: email subject line (6,000 contacts per group, 7 days).**
> 1. **Goal and hypothesis**: a shorter subject line increases 7-day purchases.
> 2. **Design**: random draw by contact, primary metric = 7-day purchase; 6,000 contacts per group, whereas about 30,400 would have been needed for an effect of 0.4 points.
> 3. **Checks**: 50/50 split as planned (6,000 against 6,000); the guardrail metrics (unsubscribes, returns) are not in this file: to be measured next time.
> 4. **Results**: purchases +0.47 points (CI −0.16 to +1.09), p = 0.14; opens +4.27 points; clicks +1.00 point.
> 5. **Interpretation**: the test **does not allow a conclusion** about purchases; its power for an effect of 0.4 points is about 24%.
> 6. **Proposed decision**: subject line B can be used provisionally (it costs nothing, and the interval rules out a drop of more than 0.16 points), without announcing any gain in purchases; to conclude, launch a **new** test, with a size fixed in advance (about 30,400 contacts per group), rather than extending this one.

> 📒 **Practice.** Workbook, chapter 2: applications 2.2 to 2.4, exercises 2.5 to 2.8.


## 2.3 Correlation analysis

An A/B test is not always possible: you cannot draw at random the weather, the season, or the customers who sign up in a given month. What remains is to **observe** and to measure **relationships** between variables: that is correlation. It is valuable for exploring, for forecasting, for forming hypotheses; it is dangerous as soon as it is read as a cause. This section gives the three coefficients, their limits, and three examples from the shop where a high correlation misleads.

### 2.3.1 Measuring a relationship: Pearson, Spearman, Kendall

The owner asks: "The more I spend on advertising, the more orders I get, right?" Let us take the shop's 1,096 days, with the daily advertising spend and the number of orders of the day. Three coefficients measure the relationship, each in its own way.

- **Pearson's** coefficient $r$ measures the **linear** relationship: it is +1 if the points lie exactly on a rising straight line, −1 on a falling one, 0 if there is no linear trend at all. It is sensitive to extreme values.
- **Spearman's** coefficient is Pearson's computed on the **ranks** (each value is replaced with its position in the ordering): it measures a **monotonic** relationship, not necessarily a linear one, and resists extreme values.
- **Kendall's** coefficient ($\tau$) compares **pairs** of observations: it is the difference between the share of pairs that go in the same direction (when spend goes up, orders go up) and the share of pairs that go in opposite directions. Its value is usually smaller than the other two, but it is more robust for small samples.

```python
x, y = days["ad_spend"], days["order_count"]
print("Pearson:", round(stats.pearsonr(x, y)[0], 3), "| Spearman:", round(stats.spearmanr(x, y)[0], 3),
      "| Kendall:", round(stats.kendalltau(x, y)[0], 3))
```
<!--output-->
```text
Pearson: 0.529 | Spearman: 0.384 | Kendall: 0.265
```

Pearson is 0.53, Spearman 0.38, and Kendall 0.27. All three are positive: days of high spend are, on average, days with more orders. The gap between Pearson and Spearman signals that the relationship is not a neat straight line: a few extreme days weigh on Pearson (the days at the end of the year, when spend and orders are both very high). Kendall's lower value does not indicate a weaker relationship: it simply follows a different scale (do not compare a $\tau$ with an $r$).

> 💡 **Intuition.** A correlation coefficient sums up a scatter plot in a single number. That number hides the shape of the cloud of points: **always look at the scatter plot** (Volume I, section 1.4.2).

### 2.3.2 Always look at the scatter plot, and beware of a single point

A single point can create a correlation. Let us take the first thirty days, where the relationship between spend and orders is weak, and add **one outlier day** (a spend of \$900 and 150 orders, for example a typing error).

```python
x30, y30 = days["ad_spend"].values[:30], days["order_count"].values[:30]
x31, y31 = np.r_[x30, 900], np.r_[y30, 150]
print("30 days: Pearson", round(np.corrcoef(x30, y30)[0, 1], 2),
      "| with the outlier day:", round(np.corrcoef(x31, y31)[0, 1], 2),
      "| Spearman:", round(stats.spearmanr(x31, y31)[0], 2))
```
<!--output-->
```text
30 days: Pearson 0.23 | with the outlier day: 0.89 | Spearman: 0.25
```

A single point takes Pearson from **0.23 to 0.89**; Spearman stays at **0.25**. That is why we compute both: a large gap between them is a warning sign.

### 2.3.3 Significance of a correlation, confidence interval

A coefficient computed on a sample is an **estimate**: it carries uncertainty, as a mean does. Two tools measure it.

- The **test of zero correlation** asks whether a correlation of this size could come from a population where the true correlation is zero. Its p-value depends on $r$, but also heavily on $n$: with 1,096 days, a correlation of **only 0.06** would be enough to fall below 0.05.
- The **confidence interval** is computed with the **Fisher transformation**: $z=\operatorname{arctanh}(r)$, which approximately follows a normal distribution with standard deviation $1/\sqrt{n-3}$; we compute the interval of $z$, then return to the scale of $r$ with $\tanh$.

```python
r, p = stats.pearsonr(x, y)
n = len(x)
z = np.arctanh(r); se = 1 / np.sqrt(n - 3)
ci = np.tanh([z - 1.96 * se, z + 1.96 * se])
r_min = np.tanh(1.96 * se)                                   # smallest correlation significant at 5% with this n
print("r =", round(r, 3), "| 95% CI:", ci.round(3), "| p =", f"{p:.0e}", "| smallest significant r:", round(r_min, 3))
```
<!--output-->
```text
r = 0.529 | 95% CI: [0.485 0.57 ] | p = 6e-80 | smallest significant r: 0.059
```

The correlation of 0.53 has a confidence interval from **0.49 to 0.57**: it is therefore **fairly well measured**, and chance alone does not explain it. (A little less well than the interval says: the formula assumes independent observations, but neighboring days look alike; the real interval is wider.) But *significant* does not mean *causal* or even *important*: as soon as $n$ is large, a tiny correlation is significant (here, from 0.06 up). The useful question is: "*what produces this relationship?*"

### 2.3.4 Correlation and confounding: advertising, season, temperature

The figure of 0.53 suggests that advertising sells. But advertising spend is **higher in November-December and in spring**, and November-December is also when customers order the most. The **season** pushes both variables in the same direction: it is a **confounder** (Volume I, section 1.4.3). To neutralize it, we compare days **of the same month**: from each day we subtract the mean of its month (36 months, from January 2023 to December 2025), for spend as well as for orders.

```python
month = days["month"]
dx = days["ad_spend"] - days.groupby("month")["ad_spend"].transform("mean")
dy = days["order_count"] - days.groupby("month")["order_count"].transform("mean")
print("raw correlation:", round(np.corrcoef(days["ad_spend"], days["order_count"])[0, 1], 2),
      "| within the same month:", round(np.corrcoef(dx, dy)[0, 1], 2))
```
<!--output-->
```text
raw correlation: 0.53 | within the same month: 0.11
```

Within the same month, the correlation falls from **0.53 to 0.11**. Much of the relationship came from the season. The figure shows the two scatter plots.


![Left: advertising spend and orders of each day, colored by month (correlation 0.53); right: the same days after subtracting the mean of their month (correlation 0.11).](figures/ch02-ad-month.png)

A little of the relationship remains: is it real? A **regression** lets us control for several factors at once (the month, the day of the week, the promotion) and read the effect of spend "all else being equal" (chapter 3 comes back to this in detail).

```python
import statsmodels.formula.api as smf
m = smf.ols("order_count ~ ad_spend + promo_active + C(month) + C(weekday)", data=days).fit()
b, s, pv = m.params["ad_spend"], m.bse["ad_spend"], m.pvalues["ad_spend"]
print("orders per dollar of daily spend:", round(b, 4),
      "| 95% CI:", (b - 1.96 * s).round(4), "to", (b + 1.96 * s).round(4), "| p =", round(pv, 3))
```
<!--output-->
```text
orders per dollar of daily spend: 0.006 | 95% CI: -0.0004 to 0.0124 | p = 0.067
```

With the month, the day of the week, and the promotion controlled for, each additional dollar of daily spend is associated with **0.006 more orders** per day, but the interval (from −0.0004 to +0.0124) contains zero (p = 0.067): we cannot conclude.

**The built-in truth**: the real effect of advertising is **+1.5% orders for an additional \$1,000 of weekly spend**, that is, about 0.0035 orders per day and per dollar of daily spend: a value **inside the interval**, which the analysis can neither confirm nor rule out. The effect is small, and the daily noise is large. The raw correlation of **0.53** was therefore out of all proportion to the real effect: it mostly measured the season.


A second example, even clearer: **temperature and garden sales**. On hot days, the shop sells many garden items; the correlation is strong.

```python
gar = (lines.merge(orders[["order_id", "order_date"]], on="order_id")
            .merge(products[["product_id", "category"]], on="product_id"))
per_day = gar.groupby("order_date").apply(lambda g: pd.Series({
    "garden": g.loc[g["category"] == "Garden", "quantity"].sum(), "total": g["quantity"].sum()}))
j2 = days.assign(key=days["date"].dt.strftime("%Y-%m-%d")).set_index("key").join(per_day).fillna(0)
j2["garden_share"] = j2["garden"] / j2["total"].replace(0, np.nan)
dt_ = j2["avg_temp"] - j2.groupby("month")["avg_temp"].transform("mean")
dp_ = j2["garden_share"] - j2.groupby("month")["garden_share"].transform("mean")
print("temperature × garden items sold:", round(j2[["avg_temp", "garden"]].corr().iloc[0, 1], 2),
      "| × garden share:", round(j2[["avg_temp", "garden_share"]].corr().iloc[0, 1], 2),
      "| within the same month:", round(np.corrcoef(dt_[dp_.notna()], dp_.dropna())[0, 1], 2))
```
<!--output-->
```text
temperature × garden items sold: 0.68 | × garden share: 0.83 | within the same month: 0.03
```

Temperature has a correlation of **0.68** with the number of garden items sold and of **0.83** with their share of sales; but **within the same month**, the correlation with the share falls to **0.03**. The **built-in truth**: the garden share depends on the **season** (on the average temperature of the month), not on the temperature of the day. The correlation of 0.83 was entirely due to the calendar.

> ⚠️ **Pitfall.** When two variables have a **common cause** (here, the season), they are correlated without one acting on the other. The four questions to ask in front of a correlation: *is there a third variable pushing both of them? A trend over time? A selection effect? Could the cause run the other way?*

### 2.3.5 Time series: the common trend

Correlations between **time series** are the most misleading of all, because two series that **drift** in the same direction (or in opposite directions) are correlated even if they have nothing to do with each other. A simulation is more convincing than an argument: we draw two independent **random walks** of 36 points (36 months, for example), that is, series obtained by accumulating noise terms that are unrelated to each other.

```python
def two_walks(seed):
    r = np.random.default_rng(seed).normal(size=(2, 36)).cumsum(axis=1)
    return np.corrcoef(r)[0, 1], np.corrcoef(np.diff(r))[0, 1]
pairs = np.array([two_walks(g) for g in range(2000)])
print("two independent series, 1st pair: r =", round(pairs[0, 0], 2), "| on the changes:", round(pairs[0, 1], 2))
print("pairs with |r| > 0.5: raw series", round((np.abs(pairs[:, 0]) > 0.5).mean(), 2),
      "| changes", round((np.abs(pairs[:, 1]) > 0.5).mean(), 3))
```
<!--output-->
```text
two independent series, 1st pair: r = -0.83 | on the changes: -0.08
pairs with |r| > 0.5: raw series 0.41 | changes 0.001
```

Out of 2,000 pairs of series **with no relationship at all**, **41%** have a correlation above 0.5 in absolute value (positive or negative): a figure that we would have taken for a result. If instead we correlate the **changes from one month to the next** (the differences), this percentage falls to almost nothing. That is the remedy: **difference** the series, or work with trend and seasonality removed (chapter 5).


![Left: two independent random walks of 36 months; right: their scatter plot, with a correlation of −0.72.](figures/ch02-walks.png)

A more modest example from the shop: the **cumulative number of customers signed up** and the **monthly orders** (2023 to 2025) both grow over time.

```python
om = orders.assign(m=pd.to_datetime(orders["order_date"]).dt.to_period("M")).groupby("m").size()
cu = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
cumul = (cu.assign(m=cu["signup_date"].dt.to_period("M")).groupby("m").size()
           .cumsum().reindex(om.index, method="ffill"))
print("correlation of the levels:", round(np.corrcoef(cumul.values, om.values)[0, 1], 2),
      "| of the monthly changes:", round(np.corrcoef(np.diff(cumul.values), np.diff(om.values))[0, 1], 2))
```
<!--output-->
```text
correlation of the levels: 0.41 | of the monthly changes: -0.11
```

The correlation of the levels (0.41) disappears (−0.11) when we look at the changes: both series rise, without sign-ups explaining orders month by month.

### 2.3.6 From correlation to causation

An observed correlation between A and B can have four explanations: **A causes B**, **B causes A**, a **third variable** causes both (the season), or **chance**. Telling these possibilities apart takes more than computing a coefficient. In increasing order of strength, you can:

1. **Control** for the known factors (compare within the same month, on the same day of the week, by regression): this is what we have just done, and it reduces confounding without eliminating it, because you can only control for what you have measured.
2. **Exploit a natural experiment**: an event that changes A without touching B directly (a website outage, a promotion decided for other reasons).
3. **Run an experiment** (an A/B test, section 2.2): the random draw is the only way to break all the common causes at once.

The promotion gives a last example. **The built-in truth**: on promotion days, the shop receives **18% more orders**. Yet the raw correlation between promotion and revenue is **−0.01**: almost zero. With the number of orders, it is only **0.07**. There are two reasons: promotions mostly take place in January and early summer, which are slack periods, and this hides the effect on orders; and the 20% discount reduces the value of the orders that use it, which weighs on revenue as well. Controlling for the month, the day of the week, and advertising:

```python
mp = smf.ols("np.log(order_count) ~ promo_active + ad_spend + C(month) + C(weekday)", data=days).fit()
print("raw correlation promotion × revenue:", round(days[["promo_active", "revenue"]].corr().iloc[0, 1], 2),
      "| promotion × orders:", round(days[["promo_active", "order_count"]].corr().iloc[0, 1], 2))
low, high = np.exp(mp.conf_int().loc["promo_active"]) - 1
print("estimated effect on orders:", f"{np.exp(mp.params['promo_active']) - 1:+.1%}",
      f"| 95% CI: {low:+.0%} to {high:+.0%}")
```
<!--output-->
```text
raw correlation promotion × revenue: -0.01 | promotion × orders: 0.07
estimated effect on orders: +18.7% | 95% CI: +14% to +24%
```

Once the calendar is controlled for, the estimated effect is **+19% orders** (interval from +14% to +24%; the built-in value is +18%), whereas the raw correlations were misleading. The regression recovered an effect that the correlation was hiding; but this worked only because **we knew what to control for**.

> ✅ **Key takeaways.** A correlation says that two variables vary together; it does not say why. Before giving it a meaning: look at the scatter plot, compare at equal trend and season, compute a confidence interval and, to decide whether to act, **test** (section 2.2). A strong correlation is a starting point for an experiment, not a finish line.

> 📒 **Practice.** Workbook, chapter 2: applications 2.5 and 2.6, exercises 2.9 to 2.11.


## 2.4 ➕ Going further: catalog of statistical tests

This section is a **pocket catalog**. For each classic test: the question it answers, its conditions of use, an example run on the shop's data, and the way to read the result. Section 2.1 presented four of them; here we add the chi-square test, the ANOVA with its post hoc test, and the normality tests, and we gather everything in a table for choosing.

### 2.4.1 The table for choosing

Each row gives a test, the question it asks, and what to turn to when its conditions are not met.

| Test | Question | Variable(s) | Main conditions | Robust alternative |
|---|---|---|---|---|
| Student's / Welch's $t$ | Do two means differ? | numeric, 2 independent groups | no extreme values, or $n$ large enough | Mann-Whitney, bootstrap |
| Paired $t$ | Is the mean of the differences zero? | numeric, paired measurements | no extreme differences, or $n$ large enough | Wilcoxon (roughly symmetric differences), bootstrap |
| $z$-test of two proportions | Do two rates differ? | binary, 2 groups | expected counts ≥ 5 per cell | Fisher |
| Chi-square test of independence | Are two categorical variables related? | 2 categorical | expected counts ≥ 5 per cell | Fisher, merge categories |
| Chi-square goodness-of-fit test | Does the observed breakdown follow a given one? | 1 categorical | expected counts ≥ 5 | exact test |
| One-way ANOVA | Do several means differ? | numeric, 3 groups or more | similar variances, roughly normal residuals | Kruskal-Wallis |
| Mann-Whitney | Does one group tend to have larger values? | numeric or ordinal, 2 groups | no condition on the shape (but it compares medians only if the two distributions have the same shape) | — |
| Shapiro-Wilk | Are the data compatible with a normal distribution? | numeric | moderate sample | quantile-quantile plot |

> ⚠️ **Pitfall.** All these tests assume **independent** observations (a person counts only once, a day does not depend on the one before); for paired tests, it is the **pairs** that must be independent. This condition matters more than the shape of the distribution, and it is the one most often violated: time series, customers who come back several times, sessions of the same visitor.

### 2.4.2 Student, Welch, and the normality test

In 2.1.6, we compared the average order value of the website and of the shop with Welch's $t$. The **Shapiro-Wilk** test checks the normality condition: its null hypothesis is that the data **are** normal. Here we apply it to 500 orders picked at random.

```python
values = orders.loc[orders["order_date"] >= "2025-01-01", ["channel", "order_value"]]
sample = values.loc[values["channel"] == "Website", "order_value"].sample(500, random_state=1)
w1, q1 = stats.shapiro(sample); w2, q2 = stats.shapiro(np.log(sample))
print(f"Shapiro, order values: W = {w1:.3f}, p = {q1:.0e} | logarithm of order values: W = {w2:.3f}, p = {q2:.0e}")
```
<!--output-->
```text
Shapiro, order values: W = 0.833, p = 2e-22 | logarithm of order values: W = 0.972, p = 3e-08
```

In both cases the p-value is tiny (of the order of $10^{-22}$ for the amounts, $10^{-8}$ for their logarithm): order values are **not** normal, nor even log-normal. Should we give up on the $t$-test? No: with thousands of observations per group, the **central limit theorem** makes the **mean** approximately normal even when the data are not. It is not the normality test that decides, but the **size of the sample** and the presence of extreme values. For small samples, look at a histogram and a quantile-quantile plot instead, and prefer a nonparametric test or a bootstrap.

> 💡 **Intuition.** A normality test on a large sample almost always rejects, because it detects tiny departures from the normal distribution. On a small sample, it detects almost nothing. It is a poor answer to the question we are really asking: "*is my $t$-test reliable?*"

### 2.4.3 The chi-square tests of independence and goodness of fit

The **chi-square test of independence** tests the relationship between two **categorical** variables: it compares the observed contingency table with the one we would get if the two variables were independent. Example: does the **return rate** depend on the sales channel?

```python
l25 = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id")
l25 = (l25[l25["order_date"] >= "2025-01-01"]
       .assign(returned=lambda t: t["line_id"].isin(returns["line_id"]).astype(int)))
table = pd.crosstab(l25["channel"], l25["returned"])
chi, p, dof, _ = stats.chi2_contingency(table)
print(table.assign(rate=(table[1] / table.sum(axis=1)).round(4)).to_string())
print("chi-square:", round(chi, 1), "| df:", dof, "| p =", f"{p:.0e}",
      "| Cramér's V:", round(np.sqrt(chi / table.values.sum()), 3))
```
<!--output-->
```text
returned      0     1    rate
channel                      
Shop      12192   419  0.0332
Social     3060   228  0.0693
Website   12699  1229  0.0882
chi-square: 342.5 | df: 2 | p = 4e-75 | Cramér's V: 0.107
```

The return rates are **3.3%** in the shop, **6.9%** on social media, and **8.8%** on the website. The chi-square (342.5, two degrees of freedom) rejects independence with a p-value of the order of $10^{-75}$. **Cramér's V** (0.11 here) measures the **strength** of the relationship, between 0 and 1: the relationship is clear, but of modest strength (the channel does not explain everything: product category, price, and season play a part too).

The **chi-square goodness-of-fit test** compares an **observed** breakdown with an **expected** one. Are the 2025 orders spread evenly over the seven days of the week?

```python
dates25 = pd.to_datetime(orders.loc[orders["order_date"] >= "2025-01-01", "order_date"])
per_day = dates25.dt.dayofweek.value_counts().sort_index()
fit = stats.chisquare(per_day.values)
print("orders per day (Monday → Sunday):", per_day.values.tolist(),
      "| chi-square:", round(fit.statistic, 1), "| p =", f"{fit.pvalue:.0e}")
```
<!--output-->
```text
orders per day (Monday → Sunday): [1765, 1692, 1788, 1805, 2077, 2607, 1212] | chi-square: 578.4 | p = 1e-121
```

The breakdown is obviously not even: Saturday (2,607 orders) weighs more than twice as much as Sunday (1,212). The **built-in truth** (Saturday +40%, Sunday −35%) can be read in the counts. Here the test teaches us nothing that the eye does not see: it becomes useful when the breakdown is subtler, or when you need to **quantify** the gap to a reference breakdown.

### 2.4.4 ANOVA and Tukey's post hoc test

**ANOVA** (analysis of variance) extends the $t$-test to **three groups or more**: it asks whether **at least one** mean differs from the others. It compares the variation **between** the groups with the variation **within** the groups: if the first is large relative to the second, the groups differ. Example: does the **amount of an order line** depend on the product category?

```python
cat = l25.merge(products[["product_id", "category"]], on="product_id")
groups = [g["amount"] for _, g in cat.groupby("category")]
f = stats.f_oneway(*groups)
print(cat.groupby("category")["amount"].agg(lines="size", mean="mean", median="median").round(1).to_string())
print("ANOVA: F =", round(f.statistic, 1), "| p =", f.pvalue, "| Kruskal-Wallis p =", stats.kruskal(*groups).pvalue)
gm = cat["amount"].mean()
between = sum(len(g) * (g.mean() - gm) ** 2 for g in groups)
print("share of variance explained (eta²):", round(between / ((cat["amount"] - gm) ** 2).sum(), 3))
```
<!--output-->
```text
            lines  mean  median
category                       
Bath         3675  32.0    26.7
Cookware     5141  45.4    40.1
Décor        5897  43.9    30.8
Garden       5393  65.6    55.1
Home         5300  57.5    50.4
Stationery   4421  12.8    10.2
ANOVA: F = 1096.0 | p = 0.0 | Kruskal-Wallis p = 0.0
share of variance explained (eta²): 0.155
```

The mean of a line ranges from **\$12.8** (stationery) to **\$65.6** (garden); the ANOVA gives $F=1{,}096$ and a p-value displayed as 0 (in reality, too small for the computer: below $10^{-300}$); the Kruskal-Wallis test, which works on ranks, reaches the same conclusion. About **16%** of the variance of the amounts is explained by the category (the $\eta^2$ of the ANOVA).

ANOVA says **that there is** a difference, not **between which groups**. To find out, we compare the groups **two by two**, but with a **correction**: with six categories, we make 15 comparisons, and without a correction we would have, even if all the means were equal, more than one chance in three of finding a "significant" one by luck. **Tukey's test** compares all the pairs while keeping an overall risk of 5%.

```python
from statsmodels.stats.multicomp import pairwise_tukeyhsd
tk = pairwise_tukeyhsd(cat["amount"], cat["category"])
tab = pd.DataFrame(tk._results_table.data[1:], columns=tk._results_table.data[0])
print("pairs compared:", len(tab), "| pairs different at 5%:", int(tab["reject"].sum()))
print(tab.loc[~tab["reject"], ["group1", "group2", "meandiff", "p-adj"]].to_string(index=False))
```
<!--output-->
```text
pairs compared: 15 | pairs different at 5%: 14
  group1 group2  meandiff  p-adj
Cookware  Décor   -1.5058  0.328
```

Out of 15 pairs, **14** differ; the only pair whose difference is not demonstrated is **cookware against décor** (a gap of \$1.5, p = 0.33).

> ⚠️ **Pitfall.** Tukey's test (like ANOVA) assumes that the groups have **similar** spreads. This is not the case here: the standard deviation ranges from \$10 (stationery) to \$62 (garden), and the common spread used by Tukey is too large for cookware and décor. If we compare the pairs with Welch tests corrected by Holm, **all 15 pairs** differ, this one included (p = 0.005). "Not demonstrated" therefore depended on the test chosen; and \$1.5 is still a small gap.

Conversely, the same ANOVA on the **order value by channel** (shop, website, social media) gives $F=0.45$ and $p=0.64$: no difference demonstrated between channels, and Tukey's test rejects no pair.

```text
standard deviation of the lines by category: {'Bath': 23.7, 'Cookware': 25.3, 'Décor': 31.4, 'Garden': 62.4, 'Home': 48.8, 'Stationery': 10.4}
pairwise Welch, adjusted p (Holm): pairs different at 5%: 15 out of 15 | largest adjusted p (cookware, décor): 0.005
order value across the three channels: F = 0.45 , p = 0.639 | pairs rejected by Tukey: 0
```

### 2.4.5 Mann-Whitney and Wilcoxon

The **Mann-Whitney** test (or Wilcoxon-Mann-Whitney) compares **two independent groups** without assuming any shape: it uses ranks. Example: does the number of orders per day differ between promotion days (153 days) and the others (943 days)?

```python
promo = days.loc[days["promo_active"] == 1, "order_count"]
normal = days.loc[days["promo_active"] == 0, "order_count"]
print("mean:", round(promo.mean(), 1), "against", round(normal.mean(), 1),
      "| median:", promo.median(), "against", normal.median(),
      "| Mann-Whitney p =", round(stats.mannwhitneyu(promo, normal).pvalue, 3))
```
<!--output-->
```text
mean: 35.4 against 32.8 | median: 31.0 against 30.0 | Mann-Whitney p = 0.029
```

Promotion days have 35.4 orders on average against 32.8 on the other days (medians 31 and 30), and the test gives $p=0.029$: significant, but the **raw gap** (+8%) is well below the real effect of the promotion (+18%), because promotions fall mostly in slack periods (section 2.3.6). This example is a reminder of the limit of any test that is **neither paired nor adjusted**: it compares days that also differ by season. The **Wilcoxon test** for paired samples (2.1.6) is its counterpart for measurements on the same units.

> ✅ **Key takeaways.** Choose the test from **three questions**: which variable (binary, numeric, categorical)? How many groups? Are the groups independent or paired? Then check the **independence** of the observations, the **size** of the counts, and the **extreme values**. Most "robust" tests give the same conclusion as their classic version on large samples: the real difficulty is asking the right question.

> 📒 **Practice.** Workbook, chapter 2: application 2.7, exercise 2.12.


## 2.5 ➕ Going further: power analysis and sample size

A nonsignificant test is ambiguous: is the effect absent, or was the test too small to see it? **Power** helps resolve the ambiguity. This section shows how to measure it, how to compute the sample size required **before** an experiment, and how long an A/B test really takes with the shop's traffic.

### 2.5.1 Power, measured by simulation

Power is the probability that a test **detects** a real effect of a given size. We measure it by replaying the experiment: we assume the two true rates, simulate thousands of experiments, and count those that conclude. For the email test (3.0% against 3.4%, 6,000 per group), this is what we did in 2.2.2. Let us vary the size of the groups.

```python
rng = np.random.default_rng(1)
sizes = [3000, 6000, 12000, 20000, 30000, 40000]
power = [O.simulated_power(rng, 0.030, 0.034, n) for n in sizes]
print(pd.DataFrame({"contacts per group": sizes, "power": np.round(power, 2)}).to_string(index=False))
```
<!--output-->
```text
 contacts per group  power
               3000   0.14
               6000   0.23
              12000   0.43
              20000   0.64
              30000   0.79
              40000   0.89
```

Power is about **14% with 3,000 contacts**, **23% with 6,000**, **43% with 12,000**, **64% with 20,000**, **79% with 30,000**, and **89% with 40,000** per group (the exact calculation gives 23.8% with 6,000). The curve, computed this time with the formula, has the classic shape: it rises quickly, then flattens; **doubling** the sample does not **double** the power.


![Power curves of a test comparing two proportions, by group size, for three effect sizes; the horizontal dashed line marks 80%; the vertical line marks the size of the email test.](figures/ch02-power.png)

### 2.5.2 The sample size formulas

Rather than simulating, we can **compute** the required size. Four quantities are linked: the **significance level** $\alpha$ (5%), the target **power** (80%), the **size of the effect**, and the **sample size**. Fix three of them, and the fourth follows.

To compare **two proportions** $p_1$ and $p_2$, with $z_{\alpha/2}=1.96$ and $z_\beta=0.84$ (power of 80%), the sample size per group is

$$n=\frac{(z_{\alpha/2}+z_\beta)^2\,\big[p_1(1-p_1)+p_2(1-p_2)\big]}{(p_2-p_1)^2}.$$

By hand, for 3.0% against 3.4%: $(1.96+0.84)^2\approx7.85$; $p_1(1-p_1)+p_2(1-p_2)=0.0291+0.0328=0.0619$; $(p_2-p_1)^2=0.004^2=1.6\times10^{-5}$; so $n\approx7.85\times0.0619/1.6\times10^{-5}\approx$ **30,400**. To compare two **means** with a common standard deviation $\sigma$ and an expected gap $\delta$:

$$n=\frac{2\,\sigma^2\,(z_{\alpha/2}+z_\beta)^2}{\delta^2}.$$

Order values have a standard deviation of about \$82.3; to detect an increase of **\$5** in the average order value, we need $2\times82.3^2\times7.85/25\approx$ **4,250 orders per group**; to detect **\$10**, four times fewer (the size varies as the **inverse of the square** of the effect).

```python
sigma = orders.loc[orders["order_date"] >= "2025-01-01", "order_value"].std()
print("standard deviation of the order value:", round(sigma, 1), "dollars")
print("per group: 3.0% → 3.4%:", round(O.size_two_proportions(0.030, 0.034)),
      "| 3.0% → 3.8%:", round(O.size_two_proportions(0.030, 0.038)))
print("average order +$5:", round(O.size_two_means(5, sigma)), "| +$10:", round(O.size_two_means(10, sigma)))
```
<!--output-->
```text
standard deviation of the order value: 82.3 dollars
per group: 3.0% → 3.4%: 30387 | 3.0% → 3.8%: 8052
average order +$5: 4256 | +$10: 1064
```

The formulas of `statsmodels` (`NormalIndPower`, `TTestIndPower`) give similar values (30,362 for the proportions, with the "arcsine" transformation; 4,257 for the means, with the $t$ distribution). This requirement has a consequence: **a small effect on a small proportion is very expensive**. Detecting a few tenths of a point on a rate of 3% takes tens of thousands of contacts per group.

> 📐 **Where does the formula come from?** The observed difference $\hat p_2-\hat p_1$ approximately follows a normal distribution centered on the real effect $\delta=p_2-p_1$, with standard deviation $\sqrt{[p_1(1-p_1)+p_2(1-p_2)]/n}$. The test rejects $H_0$ when this difference exceeds $z_{\alpha/2}$ standard deviations (under $H_0$); for it to do so with probability $1-\beta$ when the effect is real, the shift $\delta$ must be worth $z_{\alpha/2}+z_\beta$ standard deviations. Solving for $n$ gives the formula. We can read in it that $n$ **increases with the variance** and **decreases with the square of the effect**.

### 2.5.3 The minimum detectable effect

We can turn the question around: given the sample size **we have**, what is the **smallest effect** that we have an 80% chance of detecting? This is the **minimum detectable effect** (MDE). It is the right reflex before launching a test: if the MDE is larger than what you can reasonably hope for, the test is useless.

```python
from scipy.optimize import brentq
def mde(base, n, power=0.8):
    return brentq(lambda p2: O.size_two_proportions(base, p2, power=power) - n, base + 1e-6, 0.5) - base
print("email, 6,000 per group, baseline 3.0%:",
      f"+{mde(0.030, 6000)*100:.2f} points", f"(that is, +{mde(0.030, 6000)/0.030:.0%} in relative terms)")
print("checkout page, 19,000 per group, baseline 3.5%:",
      f"+{mde(0.035, 19000)*100:.2f} points", f"(that is, +{mde(0.035, 19000)/0.035:.0%} in relative terms)")
```
<!--output-->
```text
email, 6,000 per group, baseline 3.0%: +0.94 points (that is, +31% in relative terms)
checkout page, 19,000 per group, baseline 3.5%: +0.55 points (that is, +16% in relative terms)
```

The email test could only detect, with an 80% chance, an effect of **at least 0.94 points** on the purchase rate (+31% in relative terms): more than double the real 0.4 points. The checkout page test could detect **+0.55 points** (+16% in relative terms): the truth of **+0.75 points on mobile only** is diluted in the whole (0.75 points on about 60% of sessions, the mobile ones, makes an average effect of about **+0.45 points**, below the MDE).

### 2.5.4 How long does a test take? The real traffic

Sample size is above all a matter of **duration**: how many days must we wait to have enough people? The website sessions of 2025 give the real traffic: about **348 sessions per day**, with an overall conversion rate of **4.8%**. (This file and that of the checkout page test are two separate simulations: the second has far more sessions, about 1,840 per day.) Suppose we run an A/B test of a change seen by **all** sessions, a new banner for example, splitting this traffic in two, with a baseline conversion of 5%.

```python
sess = pd.read_csv("data/web_sessions.csv")
per_day = len(sess) / 365
rows = []
for rel in (0.05, 0.10, 0.20, 0.30):
    n = O.size_two_proportions(0.05, 0.05 * (1 + rel))
    rows.append([f"+{rel:.0%}", round(n), round(2 * n), round(2 * n / per_day), round(2 * n / per_day / 7, 1)])
print("sessions per day:", round(per_day), "| conversion 2025:", round(sess["ordered"].mean() * 100, 2), "%")
print(pd.DataFrame(rows, columns=["relative effect", "per group", "total", "days", "weeks"]).to_string(index=False))
```
<!--output-->
```text
sessions per day: 348 | conversion 2025: 4.78 %
relative effect  per group  total  days  weeks
            +5%     122121 244241   702  100.3
           +10%      31231  62461   179   25.6
           +20%       8155  16310    47    6.7
           +30%       3777   7554    22    3.1
```

To detect a **relative improvement of 10%** (from 5.0% to 5.5%), we need about **31,000 sessions per group**, or 62,000 in total: **about 180 days** at the 2025 traffic. For **+20%**, 8,200 per group are enough, hence **47 days** (almost seven weeks). For **+5%**, it would take nearly **two years** (702 days). The duration explodes when the effect shrinks: it is the inverse-square law. Two practical consequences: (1) a website with this traffic can only test **major changes**; (2) let the test **run for a whole number of weeks** (here, 7 at least) so that the day of the week does not bias the result.


![Duration of an A/B test (in days, logarithmic scale) by relative improvement to detect, at the website's 2025 traffic; small effects take months or years.](figures/ch02-test-duration.png)

### 2.5.5 When the sample is limited

If the calculation says "180 days" and you do not have six months, five options remain, none of them free.

1. **Aim for a larger effect**: test a more radical change (a complete redesign rather than a detail of color). This is often the best option.
2. **Change the metric**: a more frequent or less variable metric (the click rather than the purchase, adding to the cart rather than ordering) needs fewer people, but no longer measures exactly what you are after: it has to be **linked** to the final result.
3. **Reduce the variance**: compare measurements **before and after** on the same people, or adjust for known variables (the method called *CUPED* is one version of this), which reduces the noise without touching the effect.
4. **Accept a lower power** and say so: a test with 40% power misses the effect six times out of ten, and when it does conclude, the observed gap often exaggerates the real effect; but its confidence interval remains useful information to combine with other tests.
5. **Do not test**: if you cannot detect the effect, decide on other grounds (cost, risk, consistency with other tests), and do not dress up the decision with a test that has no power.

> ✅ **Key takeaways.** Compute **before** the experiment: the minimum effect that would matter to the business, and the size and duration that go with it. If you cannot reach them, do not launch the test. An undersized test is not "a slightly less precise test": it is a test that, most of the time, **does not answer**.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercises 2.13 and 2.14.


## Chapter 2 summary

You can now:

- **formulate a test**: a null hypothesis and an alternative, a statistic, a p-value read correctly (the probability of a gap at least this large **if nothing were going on**), a significance level fixed in advance, two possible errors (type I, type II), and a **confidence interval** to state the size of the effect;
- **avoid the five misreadings** of the p-value, and never confuse **significant** with **important**, or **not significant** with **absent**;
- **choose a test** according to the variable, the number of groups, and the independence of the observations: two proportions ($z$, chi-square, Fisher), two means (Welch), skewed distributions (Mann-Whitney, bootstrap), paired measurements (paired $t$, Wilcoxon), several groups (ANOVA, Tukey, Kruskal-Wallis), breakdowns (chi-square);
- **design an A/B test**: unit drawn at random, primary metric, guardrail metrics, size and duration fixed in advance, decision rule; and **read** a test starting with the **split** (sample ratio mismatch), then the overall gap and its interval, then the **corrected** subgroups (Holm);
- **spot the traps**: peeking (a test with no effect "wins" in one case out of four), comparing several subgroups, novelty effect, interference;
- **measure a correlation** (Pearson, Spearman, Kendall) and its interval (Fisher transformation), and **remove** the part that a season or a trend creates; do not conclude to a cause without an experiment;
- (optionally) **compute the power** of a test, the **sample size** required, the **minimum detectable effect**, and the **duration** of a test with the real traffic.

Here is what the chapter measured, with the **built-in truth** where there is one.

| Question | What the analysis gave | Built-in truth |
|---|---|---|
| Email: does subject line B increase purchases? | +0.47 points (CI −0.16 to +1.09), $p=0.14$: inconclusive | +0.4 points, real: **power of 24%**, 30,400 per group would have been needed |
| Email: opens, clicks | +4.27 and +1.00 points, highly significant | real effect on opens, passed on to clicks |
| Amount per contact | +\$0.37 (CI −\$0.39 to +\$1.09): no conclusion; 1% of contacts make up 60% of the dollars | no effect on the order value of buyers |
| Checkout page: 50/50 split? | 48.1% of B, $\chi^2=56$: **sample ratio mismatch** | bot filter applied to group B only (−20% of desktop sessions) |
| Checkout page: effect by device | mobile +0.57 pts, $p=0.025$, **0.075 after Holm** | +0.75 pts on mobile, 0 elsewhere: real effect, not demonstrated after correction |
| Looking at an A/A test every day | about 1 test in 4 "wins" on at least one day | no effect |
| Advertising × orders | correlation 0.53, **0.11 within the same month**; controlled coefficient 0.006 (CI −0.0004 to +0.0124) | +1.5% for \$1,000 a week, that is, 0.0035: inside the interval |
| Promotion × orders | raw correlation 0.07 (−0.01 with revenue); controlled effect +19% (CI +14% to +24%) | +18% |
| Independent time series | 41% of pairs with $|r|>0.5$; almost none on the changes | no relationship |

Four ideas go beyond this chapter. **A test is prepared before it is read**: the effect that matters, the size required, and the decision rule are written down before the launch. **The confidence interval is more informative than the p-value**: it gives the size and the uncertainty. **Looking often, comparing a lot, stopping early** all multiply false positives: fix the analysis plan in advance. **A correlation is a question**: season, trend, and selection create one easily; an experiment remains the best way to settle the matter. Chapter 3 extends this last idea: **regression** makes it possible to compare "all else being equal" when an experiment is impossible.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.8 (shuffling the labels, reading an email test, sample ratio mismatch and subgroups, stopping early, correlation within the same season, series with a trend, choosing a test, size and duration of a test) and exercises 2.1 to 2.14.


---

# Chapter 3: Regression for Business Questions

> "All else being equal: the most beautiful phrase in statistics, and the easiest to misuse."

One Tuesday morning in December, the owner puts a sheet of paper on your desk: the schedule for the January sale. She is hesitating between three weeks of promotion and two.

"When we run a promotion, we get more orders, anyone can see that. But in January we always sell little, and in December we always sell a lot. **How many orders a day does the promotion really bring us?** And the advertising: I spend more than \$1,000 a week, does it pay off?"

You already know half of the answer. In Volume I (section 1.4), you learned to measure a **correlation** and to be wary of it: advertising and sales rise together because **the season** makes them rise together. But "being wary" does not answer the owner's question. You need a tool that **separates the effects**: the share due to the promotion, the share due to the day of the week, the share due to the season, the share due to advertising. That tool is **regression**.

Regression is probably the most widely used statistical method in business, for two very different reasons. You can use it to **explain** ("the promotion increases orders by 19%") or to **estimate** and predict ("how many orders tomorrow?"). These two uses do not call for the same precautions, and this chapter teaches you not to confuse them.

## The path through this chapter

The **core path** has two sections:

- **3.1 Linear regression to explain and to estimate**: *how does a line, then a plane, then a model with several variables sum up a relationship?* Least squares by hand, reading a results table, categorical variables (days, months, channels), logarithms, interactions, the checks (residuals, collinearity, influential points), and the difference between explaining and predicting.
- **3.2 Interpreting coefficients for non-specialists**: *how do you say what the model says, without betraying it?* Model sentences, percentage effects, effect plots, what can and cannot be compared, and the wording mistakes that do the most damage.

An optional section (➕) completes the picture: **3.3 Logistic regression for business outcomes**, when the quantity to explain is no longer a number but a yes or a no (is an order line returned?), with odds, odds ratios, and the choice of a decision threshold.

> 🧭 **How to read this chapter.** The common thread is the owner's question. At each step, we compare what the model finds with what we know, since the shop's data are **simulated**: we know the **built-in** effect of the promotion, of advertising, of rain, of the days of the week. This "truth" is how we see when a regression keeps its promise, and when it cannot keep it (for example when the effect is too small to be measured).

## The chapter's data

> 📦 **The data.** Two sets of data from the shop, which you have known since Volume I.
>
> - `daily_activity.csv`: one row per day from January 2023 to December 2025 (1,096 days, of which 1,090 are usable here: the spend of the last seven days does not exist for the first six), with the day's number of orders and revenue, the temperature, the rain, a **promotion** indicator (winter and summer sales, "Black Friday" week), and the day's **ad spend**. We will add the spend of the **last seven days**, which is more telling than that of a single day.
> - `order_lines.csv`, `orders.csv`, `returns.csv`, and `products.csv`: the 83,905 order lines, with their channel, their category, and whether or not they were returned (section 3.3).
>
> The data are already clean (cleaning is the subject of Volume II). They are **simulated** by `build/shop_data_a1.py`.

```python
import pandas as pd
import statsmodels.formula.api as smf
import tools_ch03 as O

days = O.load_days()      # one day per row, with the spend of the last seven days in $ thousand
print(len(days), "days;", days["date"].min().date(), "->", days["date"].max().date())
print("orders per day: mean", round(days["order_count"].mean(), 1), "| promotion days:",
      int(days["promo_active"].sum()))
```
<!--output-->
```text
1090 days; 2023-01-07 -> 2025-12-31
orders per day: mean 33.3 | promotion days: 153
```


## 3.1 Linear regression to explain and to estimate

This section builds regression step by step: first a line through six points, calculated by hand, then a model with several variables on the shop's 1,090 days, with its precautions for use. The common thread is the owner's question: *what does the promotion do, what does advertising do, all else being equal?*

### 3.1.1 A line that passes "as well as possible" through the points

Let us go back to the six days of Volume I (section 1.4.1): the ad spend $x$ (in dollars) and the number of orders $y$ of six days in November 2025, starting on Monday the 3rd. The cloud of points is scattered; yet we want a **rule** that gives, for a level of spend, an **expected** number of orders. The simplest one is a straight line:

$$\hat y = a + b\,x .$$

There are infinitely many lines. Regression keeps the one that **is the least wrong**, in the following sense: for each day, we measure the vertical gap $e_i=y_i-\hat y_i$ between the point and the line (the **residual**), and we choose the $a$ and $b$ that minimize the sum of the **squares** of these gaps. This is the method of **least squares**. Why squares? Because they keep positive and negative gaps from canceling out, and because they punish large errors more. The solution is written with the same sums as the correlation:

$$b=\frac{\sum (x_i-\bar x)(y_i-\bar y)}{\sum (x_i-\bar x)^2}=\frac{S_{xy}}{S_{xx}},\qquad a=\bar y-b\,\bar x .$$

The line always passes through the mean point $(\bar x,\bar y)$, and its **slope** $b$ is the covariance divided by the variance of $x$. With the sums from Volume I ($S_{xy}=2{,}948.7$, $S_{xx}=74{,}298.8$, $\bar x=395.2$, and $\bar y=46.3$):

$$b=\frac{2{,}948.7}{74{,}298.8}\approx 0.0397\ \text{order per dollar},\qquad a=46.3-0.0397\times395.2\approx 30.7.$$

With the unrounded values, the forecast is 30.7 orders for zero spend, plus 4.0 orders for each hundred dollars spent. The following table gives the predicted value and the residual for each day.

```text
 x (ads, $)  y (orders)  predicted  residual e  e squared
        242          32       40.3        -8.3       68.1
        358          45       44.9         0.1        0.0
        374          32       45.5       -13.5      182.1
        583          41       53.8       -12.8      163.5
        325          58       43.5        14.5      208.8
        489          70       50.1        19.9      397.7
sum of squared residuals: 1020.3 | sum of residuals: -0.0
```


Two remarks. First, **the residuals cancel out** (their sum is zero): this is a property of the least squares line, not a coincidence. Second, the sum of squared residuals is 1,020.3, to be compared with the total variability of the orders around their mean, $\sum (y_i-\bar y)^2=1{,}137.3$. The ratio measures what the line has **explained**:

$$R^2=1-\frac{\sum e_i^2}{\sum (y_i-\bar y)^2}=1-\frac{1{,}020.3}{1{,}137.3}\approx 0.103 .$$

$R^2$ is the share of the variability of $y$ that the model reproduces. Here, 10%: ad spend explains **one tenth** of the differences between these six days, and that is exactly the square of the correlation found in Volume I (0.32). A positive slope, a modest $R^2$, six points: nothing can be concluded, and the next section teaches you to say so with numbers.

![Six days in November: ad spend and orders, least squares line, and residuals (vertical segments).](figures/ch03-least-squares.png)


The same calculation, done on the shop's 1,090 days, comes down to one library call. We regress the number of orders on the ad spend **of the day**.

```python
naive = smf.ols("order_count ~ ad_spend", data=days).fit()      # y ~ x: a straight line
print(naive.summary2().tables[1].round(3))
print("R2 =", round(naive.rsquared, 3), "| adjusted R2 =", round(naive.rsquared_adj, 3), "| n =",
      int(naive.nobs))
```
<!--output-->
```text
            Coef.  Std.Err.       t  P>|t|  [0.025  0.975]
Intercept  20.658     0.700  29.530    0.0  19.285  22.031
ad_spend    0.061     0.003  20.528    0.0   0.055   0.066
R2 = 0.279 | adjusted R2 = 0.279 | n = 1090
```


### 3.1.2 Reading a results table

The table above contains six numbers for each coefficient. Knowing them all, and knowing what they are for, is the first skill of an analyst who uses regression.

- **`Coef.`**: the estimate. The slope is 0.0605: on average, **one more dollar of advertising on the same day goes with 0.061 more orders**, that is, about 6 orders per \$100. The intercept (20.7) is the number of orders expected for zero spend.
- **`Std.Err.`**: the **standard error**, that is, the uncertainty of the estimate due to the sample (Volume I, section 1.3). The more days there are, the smaller it is; the more scattered the points, the larger it is. Here, 0.0029.
- **`t`**: the coefficient divided by its standard error (20.5). A useful rule of thumb: a $|t|$ above 2 signals a coefficient that sampling chance explains poorly.
- **`P>|t|`**: the **p-value**: the probability of getting a coefficient at least this far from zero **if** the real effect were zero. It is shown here as zero (in fact, it is below 0.0005). Careful: it says neither whether the effect is large nor whether it is causal.
- **`[0.025 ; 0.975]`**: the **95% confidence interval**: from 0.0547 to 0.0663. It is the most useful number to show the owner, because it says **how far off the estimate may be** through chance alone. It does not repair a model that lacks a variable: we are about to see this.

Below the table, two measures of overall quality. **$R^2$** (0.279) is the share of the variability of orders reproduced by the line. The **adjusted $R^2$** (0.279) corrects $R^2$ for the fact that adding a variable, even an absurd one, always makes it go up: a penalty is subtracted that depends on the number of variables $p$,

$$R^2_{\text{adjusted}}=1-(1-R^2)\,\frac{n-1}{n-p-1}.$$

With 1,090 days and a single variable, the correction is tiny; it becomes important when you add dozens of variables (we are going to do so).

> 💡 **Intuition.** A regression is a **summary**: it replaces a cloud of points with a rule and an order of magnitude of its errors. The standard error and the confidence interval answer "if I had observed other days, by how much would the coefficient have changed?". $R^2$ answers a different question: "by how much does the model reduce the uncertainty about the orders of a given day?". A coefficient can be very **precise** (small interval) and yet $R^2$ be **low**.

The line above claims that advertising brings in 6 orders per hundred dollars. Alas, this is the **same** trap as in section 1.4.3 of Volume I, and we are going to undo it by adding variables.

> 📒 **Practice.** Workbook, chapter 3: application 3.1 and exercises 3.1 to 3.3.

### 3.1.3 Moving to several variables: "all else being equal"

When you add explanatory variables, the line becomes a model with several inputs:

$$y = \beta_0+\beta_1x_1+\beta_2x_2+\dots+\beta_px_p+\varepsilon .$$

Each coefficient $\beta_k$ is then read **"all else being equal"**: it is the average change in $y$ when $x_k$ increases by one unit **and all the other variables in the model stay fixed**. This is the idea that answers the owner: compare days with and without a promotion **that are otherwise alike** (same day of the week, same month, same trend), instead of comparing January sale days with days in December.

We will use a variable that is more telling than the day's spend: the **spend of the last seven days**, `weekly_ads`, in thousands of dollars (an ad works for more than one day). We also take the **logarithm** of the orders as the quantity to explain, which will let us read the coefficients as percentages (section 3.1.5). Here is the full model; the "formula" syntax of `statsmodels` is written almost like the equation.

```python
f = "np.log(order_count) ~ promo_active + weekly_ads + rainy_day + C(weekday) + C(month) + t"
# cov_type="HAC": robust errors (section 3.1.7)
model = smf.ols(f, data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
key = ["promo_active", "weekly_ads", "rainy_day", "t"]
print(model.summary2().tables[1].loc[key, ["Coef.", "Std.Err.", "[0.025", "0.975]"]].round(3))
print("R2 =", round(model.rsquared, 3), "| adjusted R2 =", round(model.rsquared_adj, 3))
```
<!--output-->
```text
              Coef.  Std.Err.  [0.025  0.975]
promo_active  0.175     0.025   0.127   0.224
weekly_ads    0.001     0.027  -0.052   0.055
rainy_day    -0.017     0.011  -0.039   0.005
t             0.063     0.006   0.051   0.075
R2 = 0.777 | adjusted R2 = 0.772
```


The four rows shown are the **effects of interest**. The full table has 22 coefficients, because it also contains the days of the week and the months (section 3.1.4). Let us read them as percentages (we will see in 3.1.5 why $e^{\beta}-1$):

- **The promotion**: +19.2% orders on promotion days, with a confidence interval from +13.5% to +25.1%. The effect is clear: the interval is far from zero.
- **Advertising**: +0.14% orders for \$1,000 more spent over the week, with an interval from −5.1% to +5.7%. The interval **contains zero**: the model **does not detect** an effect of advertising. That is not the same as saying that there is none; we will come back to this.
- **Rain**: −1.7% orders on rainy days, with an interval from −3.8% to +0.5%: rather negative, but close to what chance can produce.
- **Time** (in years): +6.5% orders a year, all else being equal: the shop's underlying trend.

The model explains 78% of the variability of the logarithm of orders (the adjusted $R^2$ is 0.772). But let us look above all at what happened to advertising: the line of the previous section promised a strong increase, and the full model no longer finds anything. To understand why, let us build the model **one step at a time**.


```text
                             model  promo    ads    ads (95% CI)   R2
A. promotion and advertising alone  +2.4% +31.4% [+25.7 ; +37.4] 0.25
              B. + day of the week  +2.0% +31.5% [+25.9 ; +37.4] 0.57
                        C. + month +18.8%  -0.2%   [-6.5 ; +6.6] 0.76
  D. + rain and trend (full model) +19.2%  +0.1%   [-5.1 ; +5.7] 0.78
```

This is the central result of the section. In model A, which controls for nothing, **advertising seems to increase orders by 31% per thousand dollars** a week and **the promotion seems useless** (+2.4%). The additions do not all matter equally: the day of the week (B) changes almost nothing, but the **month** (C) turns everything around. Why? Because ad spend is **higher in November and December and in the spring**, when sales are already high for other reasons, and because promotions fall in the slack periods of January and summer: comparing them without taking the month into account means comparing seasons, not effects.

> ⚠️ **Pitfall.** A coefficient is never "the effect of the variable": it is the effect **conditional on the other variables in the model**. Change the list of variables, and the coefficient changes, sometimes even its sign. Choosing which variables to control for is an analyst's decision (you must control for what influences both the supposed cause and the outcome, such as the season, but not for a consequence of the cause, such as the website visits brought in by the ads), not a technical detail.

![Estimated effect of advertising (per thousand dollars a week) and of the promotion, depending on the control variables added.](figures/ch03-step-by-step.png)


### 3.1.4 Categorical variables: days, months, channels

The day of the week and the month are **categories**, not quantities: day "6" is not "twice" day "3". The formula `C(weekday)` asks `statsmodels` to create, for every category except one, a **dummy variable** equal to 1 if the day belongs to that category and 0 otherwise. The category left out is the **reference** (here Monday, day 1, and January): each coefficient is read **relative to it**.

| day | coefficient (log) | effect relative to Monday |
|---|---:|---:|
| Tuesday (2) | −0.057 | −5.6% |
| Saturday (6) | +0.375 | +45.5% |
| Sunday (7) | −0.366 | −30.7% |


A Saturday brings +45.5% orders compared with a Monday, a Sunday −30.7%, all else being equal; December +112.5% compared with January. The choice of the reference does **not** change the model (the predictions are identical); it only changes how the coefficients are read: take as the reference the most natural or the most frequent category.

There are two pitfalls. The first is the **dummy variable trap**: you cannot include all seven days **and** a constant, because the seven dummies always add up to the constant (the columns would be perfectly redundant); hence the day left out. The second is to believe that a "significant" month or day is a discovery: February and July have no significant coefficient relative to January, and it is the set of months that matters (an overall test, which `statsmodels` gives with `anova_lm`, answers "does the month play a role?").

The channel (Shop, Website, Social) is handled in the same way, and section 3.3 will give an example with returns.

### 3.1.5 Logarithms: percentage effects and elasticities

Why explain the **logarithm** of orders rather than orders? Because in business, effects are almost always **proportional**: a promotion does not bring "6 more orders" every day, it brings "19% more", that is, about 4 on a quiet day with 20 orders and 11 on a busy day with 60. In a model on the logarithm, a coefficient $\beta$ is read as a relative change:

$$\ln y=\beta_0+\beta_1x_1+\dots \;\Longrightarrow\; \text{when }x_1\text{ increases by one unit, }y\text{ is multiplied by }e^{\beta_1}.$$

The percentage effect is therefore $e^{\beta_1}-1$. For a small coefficient, this is almost $\beta_1$ itself (0.1753 for the promotion gives $e^{0.1753}-1=19.2\%$, and not 17.5%); for a larger coefficient, the gap shows (December: coefficient 0.754, effect +112.5%).

> 📐 **Why $e^{\beta}-1$.** If $\ln y$ increases by $\beta$, then $y$ is multiplied by $e^{\beta}$: the percentage change is $e^{\beta}-1$. For $\beta=0.1$: $e^{0.1}=1.105$, that is, $+10.5\%$ and not $+10\%$.

If you also take the logarithm of the explanatory variable, the coefficient becomes an **elasticity**: a 1% change in $x$ goes with a $\beta$% change in $y$. Let us apply this to advertising (replacing `weekly_ads` with its logarithm):

```python
f_log = f.replace("weekly_ads", "np.log(weekly_ads)")
model_log = smf.ols(f_log, data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
el, (lo, hi) = model_log.params["np.log(weekly_ads)"], model_log.conf_int().loc["np.log(weekly_ads)"]
print("advertising elasticity:", round(el, 3), "| 95% confidence interval:", round(lo, 3), "to",
      round(hi, 3))
```
<!--output-->
```text
advertising elasticity: -0.01 | 95% confidence interval: -0.088 to 0.067
```


The estimated elasticity is −0.010 (interval from −0.088 to +0.067): a 10% higher ad spend does not go with any detectable effect on orders. The interval runs from a slight decrease to a slight increase: the message is the same as before, **the data cannot settle the question**.

### 3.1.6 Interactions: does the effect depend on the context?

So far, the effect of the promotion has been assumed to be **the same** on every day of the week. Is that plausible? Perhaps a promotion "works" better on weekends. We test this hypothesis with an **interaction**: we add to the model the product of the promotion and the day of the week, and we look at whether this addition **improves** the model significantly.

```python
from statsmodels.stats.anova import anova_lm
model_int = smf.ols(f.replace("promo_active", "promo_active * C(weekday)"), data=days).fit()
test_int = anova_lm(ols, model_int)                  # F-test: does the interaction add anything?
print("p-value of the promotion x day interaction test:", round(test_int["Pr(>F)"].iloc[1], 3))
```
<!--output-->
```text
p-value of the promotion x day interaction test: 0.152
```


The p-value is 0.15: nothing allows us to say that the promotion acts differently depending on the day (this does not prove that the effect is identical). So we keep the simple model, and this is a rule of caution: **do not add an interaction because you find it interesting**, but because a business reason or a test calls for it. Each added interaction costs precision and multiplies the results that are "significant by chance" (if you test twenty interactions, on average one will be significant at the 5% level even if none exists).

### 3.1.7 Checking the model: residuals, robustness, collinearity, influential points

A regression model rests on assumptions. You do not "prove" them, you **inspect** them with four checks, in order of seriousness.

**1. Look at the residuals.** If the model fits, the residuals (gaps between actual and predicted) have **no structure**: no curve, no fan shape. The plot of residuals against predicted values is the most useful check.

![Left, residuals of the full model against predicted values; right, quantile-quantile plot of the residuals.](figures/ch03-diagnostics.png)


The residuals are centered on zero, with no curvature, but their spread is **larger for days with few orders** (left part of the cloud): this is normal for counts, whose relative variability decreases as the level rises. The quantile-quantile plot (right) compares the residuals with a normal distribution: the points follow the diagonal, with slight departures at the ends. A formal test (Breusch-Pagan) confirms that the variance is not constant (p-value of 0.0001, that is, practically zero).

**2. Correct the standard errors.** A variance that changes does not invalidate the coefficients, but it distorts their **standard errors** and therefore the intervals. Likewise, in a series of consecutive days, one day's residuals may resemble those of the day before (**autocorrelation**). The Durbin-Watson statistic is 1.99 (close to 2: no notable autocorrelation), but we take the precaution of using **robust** standard errors (of the "HAC" type, which take both phenomena into account): this is what the option `cov_type="HAC"` used above does. The effect is modest here: the standard error of the promotion goes from 0.0215 to 0.0248, that of advertising from 0.0234 to 0.0274. Remember the principle: **the coefficients do not move, the intervals change**. Most often they widen, but not always: those of rain and of the trend narrow slightly here (workbook, application 3.4).

**3. Look for collinearity.** When two explanatory variables vary almost together, the model cannot attribute the effect to each of them separately: the coefficients become **unstable** and their intervals very wide. The **variance inflation factor** (VIF) measures this redundancy: it is 1 for a variable unrelated to the others, and people start to worry above 5 to 10. Here, ad spend has a VIF of 8.7 (it is closely tied to the months), the promotion 1.9, and time 1.1. Advertising is therefore the variable that the model finds **hardest to isolate**, which partly explains the width of its interval.

**4. Spot the influential days.** A single day can pull the line toward itself. **Cook's distance** measures how much the coefficients would change if that day were removed. A common threshold is $4/n$, that is, 0.0037 here; 59 days exceed it. The most influential is January 1, 2024 (distance 0.034), a day with very few orders (14) at the very start of January; the second is January 2, 2024. Nothing alarming: we look at these days, we understand why, and we check that the conclusions do not rest on them alone.

> ✅ **Key takeaways.** Four checks: (1) **residuals** with no structure, (2) **robust standard errors** when working with consecutive days, (3) **collinearity** (VIF), (4) **influential days**. None of them "validates" a model; they let you rule out the gross defects, and say honestly how much trust the intervals deserve.

> 📒 **Practice.** Workbook, chapter 3: applications 3.2 to 3.4 and exercises 3.4 to 3.8.

### 3.1.8 Explain or predict?

The same model can serve two purposes, which do not call for the same precautions.

- **Explain**: estimate the effect of a variable (promotion, advertising). What matters: the **right choice of control variables** and the **precision** of the coefficients (intervals). $R^2$ matters little: a model that explains little variance can still estimate an effect reliably.
- **Predict**: announce tomorrow's orders. What matters: the **error on days the model has not seen**. The $R^2$ calculated on the data used for fitting is misleading, since the model was tuned to stick to them.

So a forecast is judged on data that were **set aside**: we fit the model on 2023 and 2024, then we predict each day of 2025. As baselines, two naive forecasts: "the same day of the week, 364 days earlier" and model A of section 3.1.3 (promotion and advertising only).

```python
train, test = days[days["year"] <= 2024], days[days["year"] == 2025]   # past, then future
m_train = smf.ols(f, data=train).fit()
predicted = np.exp(m_train.predict(test))               # back from logarithms to orders
mae = (test["order_count"] - predicted).abs().mean()
print("mean absolute error in 2025:", round(mae, 2), "orders a day (observed mean:",
      round(test["order_count"].mean(), 1), ")")
```
<!--output-->
```text
mean absolute error in 2025: 4.44 orders a day (observed mean: 35.5 )
```


![Mean orders per day, week by week, in 2025: observed, and predicted by a model fitted on 2023 and 2024.](figures/ch03-forecasts-2025.png)

The mean absolute error is 4.44 orders a day (12.9% on average), for a mean of 35.5 orders a day. Two comparisons put this in perspective: the forecast "same day, 364 days earlier" is off by 6.66 orders a day; model A, with no season, by 8.98. The full model therefore cuts the error of the naive baseline by about 33%. And the $R^2$ on the fitting data (0.76) does not tell you that: you have to measure **on days that were set aside**. One reservation: we gave the model the actual rain and ad spend of 2025. In real life, the calendar, the promotions, and the budget are known in advance, but not the rain; its effect is so small here that this changes almost nothing.

> ⚠️ **Pitfall.** A model can very well **explain** (reliable coefficients) and **predict** badly (a lot of noise around the mean), and the other way around. A good $R^2$ is neither necessary nor sufficient for estimating the effect of a promotion, and a "significant" coefficient does not guarantee a good forecast. Always say **which of the two uses** you are aiming for.

### 3.1.9 What the built-in truth said

Comparing with what was built into the data is the best way to know whether the method did its job. Here is what the full model recovered.

| Effect | Estimate (95% interval) | Built-in truth |
|---|---|---|
| Promotion | +19.2% (+13.5; +25.1) | +18% orders |
| Advertising, per \$1,000 a week | +0.1% (−5.1; +5.7) | +1.5% |
| Rain | −1.7% (−3.8; +0.5) | about −1.7% on average (−8% in the shop, +5% on the website, depending on the weight of each channel) |
| Saturday relative to Monday | +45.5% | +47% (1.40 against 0.95) |
| Trend per year | +6.5% | +6% |

The promotion is **recovered** (the built-in effect of +18% is inside the interval). So are the days of the week and the trend. Rain, whose effect is small and offset between channels, stays uncertain. As for advertising, **the built-in effect (+1.5%) is inside the interval, but the interval is too wide to measure it**: we cannot tell +1.5% from zero, nor from +5%. This is an important lesson: the absence of a detected effect is not proof of the absence of an effect. It would have taken many more days, or a deliberate experiment (varying the spend at random), to settle the question.

Finally, a word on **revenue**. If we redo the same model on revenue rather than on the number of orders, the effect of the promotion falls to +8.3%, instead of +19.2% on orders, with a wide interval, from +0.7% to +16.4%: the reason is that, on promotion days, a little more than half of the orders (55%) use the `SALE` code, which takes 20% off the price. The promotion **brings in** more orders, but each one **yields less**; the owner's question ("does it pay off?") does not come down to the number of orders.


> ✅ **Key takeaways.**
> - Regression fits the line (or the plane) that **minimizes the sum of the squared gaps**; the slope is the covariance divided by the variance of $x$.
> - A coefficient is read "**all else being equal**": it depends on the other variables in the model. Change the controls, and it changes.
> - Always read **the confidence interval**, not just the p-value: a wide interval that contains zero and a narrow interval around zero do not say the same thing.
> - On the logarithm of $y$, $e^{\beta}-1$ is the percentage effect; with a logarithm on each side, $\beta$ is an elasticity.
> - Four checks: residuals, robust standard errors, collinearity (VIF), influential points.
> - **Explaining** requires the right controls; **predicting** requires **data that were set aside**.

> 📒 **Practice.** Workbook, chapter 3: application 3.5 and exercises 3.9 and 3.10.


## 3.2 Interpreting coefficients for non-specialists

A model that stays in a notebook has been of no use to anyone. The owner does not read regression tables: she wants a sentence, an order of magnitude, and an idea of how reliable it is. This section teaches you to translate coefficients into accurate sentences, to show them, to compare variables without abuse, and to avoid the wordings that make the model say what it does not say.

### 3.2.1 One sentence, three ingredients

A good sentence of interpretation contains **three** ingredients: the **effect** (how much?), its **uncertainty** (between what and what?), and its **conditions** (relative to what, with what else held equal?). For the promotion:

> "All else being equal (same day of the week, same month, same level of advertising, same weather, same trend), a promotion day goes with about **19% more orders**, that is, **5.7 more orders** per promotion day, with an uncertainty of between **4.2 and 7.1** orders (95% confidence interval)."

Going from the percentage to the number of orders takes a base: promotion days have 35.4 orders on average, which corresponds to 29.7 without the promotion; the difference is 5.7. For advertising, the sentence is different, because the interval contains zero:

> "The model does not detect an effect of advertising on the number of orders: \$1,000 more in weekly spend corresponds to +0.1% orders, with an uncertainty of −5.1% to +5.7%. Our data do not let us say whether the effect is zero or a few percent."

This is an honest sentence, and it is **useful**: it tells the owner that these data can neither justify the ad spend **nor** show that it is useless.

| Coefficient | What you say | What you do not say |
|---|---|---|
| Promotion: +19% | "A promotion day brings about 19% more orders, all else being equal" | "The promotion causes 19% more sales everywhere and always" |
| Advertising: +0.1% (−5.1; +5.7) | "No effect detected; an effect of a few percent is not ruled out" | "Advertising does not work" |
| Rain: −1.7% (−3.8; +0.5) | "Rainy days may be a little quieter; the effect, if there is one, is small" | "Rain has no effect" |
| Saturday: +46% | "For the same month and comparable conditions, a Saturday brings nearly 46% more orders than a Monday" | "We should stay open longer on Saturdays" |


### 3.2.2 Points or percent? Relative effect, absolute effect, effect on revenue

Three confusions keep coming back.

**Relative or absolute.** "+19%" is a **relative** effect: it is worth 5.7 orders on a promotion day with 35 orders, but far less on a January day with 20 orders. Saying "+19%" requires stating the base; saying "+6 orders" requires stating which days you have in mind.

**Points or percent.** If the return rate goes from 6% to 8%, that is an increase of 2 percentage **points**, but of 33% **in relative terms** (Volume I, section 1.5.1). A regression coefficient on the logarithm is always relative; the coefficient of a linear regression on a rate is in points.

**Orders or revenue.** What the owner calls "paying off" is revenue, or even margin, not the number of orders. Let us redo the estimate on the day's revenue: there the promotion is worth +8.3%, instead of +19.2% for orders. Promotions bring customers in, but with discounts; in dollars, the effect of a promotion day is about **\$252** of extra revenue, with a very wide range, from \$23 to \$464 (leaving aside the effect on margin, which would have to be measured with the cost of the products: see chapter 9).


Here is the answer, in numbers, to the owner's decision (three weeks of promotion in January rather than two): **one more week of promotion**, that is, 7 days, represents about \$1,763 of extra revenue (from \$163 to \$3,251 according to the interval), **provided** that January days behave like the promotion days of the whole dataset (a strong assumption) and that the promotion does not merely bring forward purchases that would have taken place later, and before looking at margin. It is an order of magnitude, not a forecast.

### 3.2.3 Showing the effects

A table of coefficients is a poor medium. Two charts say what matters.

**The effect plot** shows, for each variable of interest, the estimate and its confidence interval, on the same scale (in percent), with a vertical line at zero. You see at a glance what is detected (the interval does not touch zero) and what is not. **The marginal effect plot** shows what the model predicts when **a single** variable changes, the others staying as they are: here, the average number of orders per day as a function of weekly ad spend.

![Left, estimated effects as a percentage of orders, with 95% confidence intervals (orange dot: the interval contains zero). Right, mean orders per day predicted by the model according to weekly ad spend, with the uncertainty band.](figures/ch03-effects.png)


On the right, the curve is almost **flat**: from \$0.7 thousand to \$3.7 thousand of weekly spend, mean orders go from 32.8 to 32.9 a day, and the uncertainty band at the right edge (29.2 to 37.2) covers an increase as well as a decrease. Showing this band to the owner is worth more than a long speech: the model has no answer about advertising.

> 💡 **Intuition.** Effect plots make visible something that tables hide: a "non-significant" effect is not a zero effect, it is an **interval that contains zero**, and its width matters. An interval running from −5% to +6% does not say "zero"; it says "we do not know". A narrow interval, like that of rain, says more: if there is an effect, it is small.

### 3.2.4 Comparing variables: standardization and importance

"Which variable matters most?" is a natural question. The trap is that coefficients **cannot** be compared directly, because the units differ: a coefficient for the promotion (0 or 1) and a coefficient for advertising (per thousand dollars) do not measure the same "step".

A first approach is to **standardize**: measure the effect of one standard deviation of the variable. Weekly ad spend has a standard deviation of \$0.68 thousand (between \$0.7 thousand and \$3.7 thousand); one standard deviation of advertising corresponds to +0.1% orders. This is no more telling than the coefficient per thousand dollars, but it allows a comparison with the standard deviation of another continuous variable.

A second approach measures the **contribution of each variable to the explained variance**: by how much does $R^2$ fall when the variable or the group of variables (day of the week, month, and so on) is removed from the model?

![Drop in the model's R2 when each group of variables is removed.](figures/ch03-importance.png)


The **day of the week** alone explains 32 points of $R^2$, the month 15, the trend 2, the promotion 1, advertising and rain almost nothing. Should we conclude that the promotion is "not very important"? No, and that is the lesson of this section: **importance for explaining variance is not a lever for action**. The day of the week explains a lot of the variation, but you cannot switch it on; the promotion explains little of it because it concerns only 153 days out of 1,090, but it is **the** variable that the owner can decide on. For a decision, look at the **effect of the variable you can control**, with its interval, not at its rank in a league table of importance.

> ⚠️ **Pitfall.** Rankings of importance depend on the **variability** of each variable in the data (a variable that hardly varies explains little) and on the **method** when variables are linked to one another (what advertising and the month explain in common is credited to neither of them here), and they say nothing about **causation**. Use them to understand the structure of the model, not to rank actions.

### 3.2.5 Wordings to avoid

Here are the sentences you will hear most often, and their corrected version.

| Faulty wording | Why it is faulty | Correct version |
|---|---|---|
| "The promotion **causes** 19% of orders." | A regression on observational data measures an association, adjusted for the variables included: forgotten factors may remain. | "On comparable days, promotion days have 19% more orders." |
| "The rain coefficient is small, **so rain does not matter**." | An interval that contains zero says "uncertain", not "zero". And the effect is offset between channels. | "No net effect of rain detected; it may be small." |
| "p < 0.05: **the effect is important**." | The p-value says whether the effect can be told apart from chance, not whether it is large. | "The effect is X%, with an interval from … to …." |
| "$R^2$ of 78%: **the model is excellent for predicting**." | $R^2$ is calculated on the data used for fitting; it says nothing about the error made on new days. | "On 2025, which the model has not seen, the average error is 4.4 orders a day." |
| "Every dollar of advertising brings in 0.06 orders." | This is the coefficient of the model with no controls (section 3.1.2), where the season hides inside advertising. | "After controlling for the season, we do not detect an effect of advertising." |
| "All else being equal, a promotion on a Sunday…" | If the combination does not exist in the data (or hardly), the model extrapolates. | Check that comparable days exist before projecting. |

### 3.2.6 Presenting the model to the owner in five lines

Here is what you can write to her, without a single technical term, with the numbers calculated above. Each of the five lines answers a question she is asking herself.

> **Subject: what 3 years of sales say about promotions and advertising.**
> 1. **Promotion**: on comparable days (same day of the week, same month, same trend), a promotion day brings about 19% more orders, that is, 6 a day, with a range of 4 to 7.
> 2. **Revenue**: because of the discounts, the effect on revenue is smaller (+8%), that is, about \$252 per promotion day, and poorly known (between \$23 and \$464); the margin remains to be checked.
> 3. **Advertising**: our data do not let us detect an effect; a deliberate experiment (changing the spend at random over a number of weeks) would be needed to settle the question.
> 4. **Calendar**: the day of the week and the month weigh far more than everything else; a Saturday brings nearly 46% more orders than a Monday.
> 5. **Reliability**: as a forecast, the model is off by 4.4 orders a day on average in 2025, that is, 13%; this is useful for planning, not for steering day by day.

> ✅ **Key takeaways.**
> - A sentence of interpretation contains the **effect**, its **uncertainty**, and its **conditions**.
> - An interval that contains zero says "**we do not know whether there is an effect**", not "zero"; its width says how large the effect could be.
> - Distinguish **relative from absolute**, **points from percent**, **orders from revenue**.
> - Show **effect plots** with their intervals rather than tables.
> - **Importance for the variance** is not a **lever for action**.
> - Avoid "causes", "does not matter", "significant, therefore important": a regression on observational data does not establish causation.

> 📒 **Practice.** Workbook, chapter 3: application 3.6 and exercises 3.11 and 3.12.


## 3.3 ➕ Going further: logistic regression for business outcomes

> 🧭 **Supplementary section.** It deals with the case where you no longer explain a number, but a **yes or no**: is an order line returned? Does a customer buy again? Is an email opened? It is not needed for the rest of the volume.

The owner has another worry: "Returns cost us a lot in shipping and handling. **Which lines come back the most?** Can we see it coming?" The quantity to explain is binary here (returned or not): an ordinary linear regression can predict "probabilities" that are negative or greater than 1. We use **logistic regression** instead.

### 3.3.1 Probabilities, odds, and odds ratios

Let us start with the simplest calculation, a table with two rows and two columns: the lines sold on the **Website** and in the **Shop**, returned or not.

```text
          kept  returned  total return rate
channel                                    
Website  32286      3186  35472        9.0%
Shop     38151      1211  39362        3.1%
```


There are three ways to compare the two channels:

- **Difference in probabilities**: 9.0% against 3.1%, a gap of 5.9 points.
- **Ratio of probabilities** (relative risk): 2.92: a Website line is about 2.9 times as likely to be returned.
- **Odds ratio**: the **odds** of an event with probability $p$ are $p/(1-p)$, the number of "yes" for one "no". Here, 0.0987 returns per line kept for the Website (about 1 to 10) and 0.0317 in the Shop (1 to 32). The odds ratio is 3.11.


Why bother with odds, which are less intuitive than probabilities? Because they have a property that probabilities lack: a probability is confined between 0 and 1, odds run from 0 to infinity, and the **logarithm of the odds** (the *logit*) runs from minus infinity to plus infinity, like any quantity you can model with a straight line. The logistic model is written:

$$\ln\frac{p}{1-p}=\beta_0+\beta_1x_1+\dots+\beta_px_p .$$

Each coefficient is therefore an effect on the **logarithm of the odds**, and $e^{\beta}$ is an **odds ratio**: the factor by which the odds are multiplied when $x$ increases by one unit, the other variables staying fixed. When the event is rare (less than 10%), the odds and the probability are almost equal, and the odds ratio resembles the ratio of probabilities (3.11 against 2.92 here); when the event is frequent, they move apart, and reading an odds ratio as "three times as likely" becomes wrong.

> ⚠️ **Pitfall.** "The odds ratio is 3" does not mean "three times as likely" unless the event is rare. To tell the owner something accurate, prefer the **difference in probabilities** (in points), or give both probabilities.

### 3.3.2 The logistic model

We explain the return of a line with several variables at once: the channel, the product's category, the price (as a logarithm), whether there is a discount, and the quantity. The formula is written as for linear regression, with `logit` in place of `ols`.

```python
fl = "returned ~ C(channel, Treatment('Shop')) + C(category) + np.log(unit_price) + promo + quantity"
mlog = smf.logit(fl, data=lg).fit(disp=0)
ratios = np.exp(pd.concat([mlog.params, mlog.conf_int()], axis=1))
ratios.columns = ["odds ratio", "low", "high"]
print(ratios.drop("Intercept").round(2))
```
<!--output-->
```text
                                          odds ratio   low  high
C(channel, Treatment('Shop'))[T.Social]         2.25  2.04  2.49
C(channel, Treatment('Shop'))[T.Website]        3.11  2.91  3.33
C(category)[T.Cookware]                         1.01  0.90  1.12
C(category)[T.Décor]                            0.99  0.89  1.10
C(category)[T.Garden]                           1.01  0.91  1.13
C(category)[T.Home]                             0.95  0.85  1.06
C(category)[T.Stationery]                       0.89  0.79  1.00
np.log(unit_price)                              1.01  0.96  1.05
promo                                           0.99  0.92  1.07
quantity                                        1.02  0.97  1.08
```


### 3.3.3 Reading odds ratios

Let us read the table, row by row.

- **Website**: odds ratio of 3.11 (95% interval from 2.91 to 3.33). For the same category, price, discount, and quantity, the odds of a return for a Website line are about **3.1 times** those of a Shop line. The interval is far from 1: the effect is clear.
- **Social**: 2.25 (2.04 to 2.49): a clear effect too, weaker than the Website's.
- **Discount**: 0.99 (p-value 0.82); **price**: 1.01 (0.76); **quantity**: 1.02 (0.49). An odds ratio of 1 means "no effect": for these three variables, no effect is detected, and the intervals are narrow.
- **Categories**: all the ratios are close to 1. Only one strays a little: stationery (0.89, p-value of 0.059), close to the usual 5% level. Should we see it as a category that comes back less often? Not without caution: with five comparisons, **a p-value of 6% is expected by chance** about one time in four. The overall test (does the category, **taken as a whole**, improve the model?) gives a p-value of 0.27: nothing suggests it does.

These intervals assume independent lines, whereas several lines may belong to the same order. We checked: standard errors grouped by order are almost identical here (0.035 in both cases for the Website). With your own data, run the same check.

Odds ratios are read on a **logarithmic** scale (3 times more and 3 times less are symmetric), and the following figure shows them with their intervals.

![Odds ratios for the return of a line, with 95% confidence intervals (logarithmic scale). The vertical line at 1 means "no effect".](figures/ch03-odds-ratios.png)


For the owner, an odds ratio is translated into **probabilities**. The **average marginal effects** directly give the average change in the probability when a variable changes: going from the Shop to the Website increases the probability of a return by about 5.9 points on average, all else being equal. To get it, we calculate two probabilities for **each** line, as if it came from the Website and then as if it came from the Shop, and we average the differences. It is also the raw gap (5.9 points), because the other variables play almost no role. And the probabilities predicted by the model are on average 3.1% in the Shop, 6.7% on Social, and 9.0% on the Website.


#### What the built-in truth said

In the data generator, the probability that a line is returned depends **only on the channel**: 9% on the Website, 7% for Social, 3% in the Shop. Neither the price, nor the category, nor the discount, nor the quantity plays any part. The model recovers this: a clear effect of the channel, and no detected effect of the other variables. This is a useful example: a logistic regression that **finds nothing** where there is nothing is a result in its own right, and the false alarm about stationery shows why you should be wary of a single isolated p-value.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.13.

### 3.3.4 Measuring quality: accuracy misleads

A classification model is judged on a simple question: can it **separate** the lines that come back from those that stay? The first reflex, accuracy (the share of right answers), is misleading when the event is rare. Here, 6.0% of the lines are returned: a "model" that always answers "kept" is right 94.0% of the time, without knowing anything.

It is better to look at what happens when you **trigger an action** for the lines whose predicted probability exceeds a threshold. The **confusion matrix** counts the four cases: returns detected (true positives), needless alerts (false positives), returns missed (false negatives), lines rightly ignored (true negatives).

```python
from sklearn.metrics import confusion_matrix, roc_auc_score
threshold = 0.08              # flag the lines whose predicted probability exceeds 8%
tn, fp, fn, tp = confusion_matrix(lg["returned"], (lg["p_hat"] >= threshold).astype(int)).ravel()
print("detected:", tp, "| needless alerts:", fp, "| missed:", fn, "| rightly ignored:", tn)
print("AUC:", round(roc_auc_score(lg["returned"], lg["p_hat"]), 3))
```
<!--output-->
```text
detected: 3186 | needless alerts: 32286 | missed: 1816 | rightly ignored: 46617
AUC: 0.636
```


At the 8% threshold, the model flags 35,472 lines (42% of the total), exactly those of the Website; among them, 3,186 are actually returned (**precision** of 9.0%, to be compared with the base rate of 6.0%), and it misses 1,816 (**recall** of 64%). Accuracy is 59.4%, **worse** than that of the model that does nothing (94.0%), even though the model brings real information. This is the flaw of accuracy for a rare event.

The **AUC** is the standard measure of separation: it is the probability that a returned line drawn at random has a higher predicted probability than a kept line drawn at random; 0.5 means "no information", 1 "perfect separation". Here, 0.636: the model separates a little, **only because it knows the channel**. It cannot sort the lines **within** a given channel, since nothing else sets them apart. An AUC of this order is typical of a model that has only one real signal. (This is measured on the data used for fitting; with the same model fitted on 2023-2024 and judged on 2025, the AUC is 0.62: same message.)

One last check is **calibration**: when the model announces 9%, do we observe 9%?

```text
         lines  predicted (%)  observed (%)
channel                                    
Shop     39362            3.1           3.1
Social    9071            6.7           6.7
Website  35472            9.0           9.0
```

Calibration is excellent, which is to be expected: a logistic model with the channel as a variable reproduces the average rate of each channel. But remember that good calibration **says nothing** about the ability to sort.

### 3.3.5 Choosing a threshold from the costs

Which threshold should you choose? There is **no** universally right threshold: the right one is the one that makes the action you trigger **profitable**. Suppose (assumptions for illustration) that a returned line costs the shop \$18 (two-way shipping, handling, loss on resale), that a check before shipping (inspecting the parcel, a message to the customer) costs \$0.50 per line, and that it prevents the return in 40% of the cases where it would have happened.


Flagging a line with probability $p$ costs \$0.50 and brings in, in expected value, $p\times q\times s$, where $q$ is the success rate and $s$ the cost of a return. With $c$ the cost of the action, it is profitable if $p\,q\,s\ge c$, that is, for a threshold of

$$p^{*}=\frac{c}{q\,s}=\frac{0.50}{0.4\times18}\approx 0.069 .$$

With these assumptions, the threshold is about 6.9%: you should flag the lines whose probability of return exceeds 6.9%. Here this comes down to flagging **the Website lines** (9.0%) but not those of the Shop (3.1%). Social (6.7% on average) is just below the threshold: about 8% of its lines exceed it, only because of the noise in the other variables; so we decide by channel. The following table gives the balance, by channel, over the three years.

```text
         lines  returns  action cost ($)  returns avoided ($)  net gain ($) flagged
channel                                                                            
Shop     39362     1211          19681.0               8719.0      -10962.0      no
Social    9071      605           4536.0               4356.0        -180.0      no
Website  35472     3186          17736.0              22939.0        5203.0     yes
```

The Website yields a positive net gain, Social is borderline, and the Shop would lose money. But the **number** depends entirely on the assumptions: if the action prevents the return in only 25% of cases, the threshold rises to 11.1% and nothing is profitable any more. This reasoning is the real conclusion: the threshold is derived **from a cost calculation**, which you show the owner with its assumptions, not from a "default" value of 0.5.

> ✅ **Key takeaways.**
> - Logistic regression explains a **yes/no**: it models the logarithm of the **odds**; $e^{\beta}$ is an **odds ratio**.
> - An odds ratio of 1 means "no effect"; for a **rare** event, it resembles the relative risk, otherwise **it exaggerates it**.
> - An isolated p-value among several comparisons may be due to chance: look at the **overall test**.
> - **Accuracy misleads** for a rare event; look at the confusion matrix, the AUC, and calibration.
> - The decision **threshold** is derived from a **cost calculation**, with its assumptions in writing.

> 📒 **Practice.** Workbook, chapter 3: application 3.7 and exercise 3.14.


## Chapter 3 summary

You can now:

- **fit a line by least squares** (the slope is the covariance divided by the variance of $x$, $R^2$ the share of variability explained), and **read a results table**: coefficient, standard error, $t$, p-value, confidence interval, adjusted $R^2$;
- **move to several variables** and read a coefficient "all else being equal", knowing that it **changes with the control variables** (advertising goes from +31% to +0.1% once the season is controlled for);
- **handle categories** with dummy variables and a reference, **read percentage effects** ($e^{\beta}-1$) and elasticities, and **test an interaction** rather than assume it;
- **inspect a model**: residuals, robust standard errors (HAC), collinearity (VIF), Cook's distance;
- **tell explaining from predicting**: a model judged on days that were set aside;
- **translate into plain language**: sentences with effect, uncertainty, and conditions; relative and absolute; orders and revenue; effect plots; warnings about relative importance;
- (optionally) **model a yes/no**: odds, odds ratios, marginal effects, confusion matrix, AUC, calibration, and a **threshold** derived from a cost calculation.

The following table sums up **what we measured**, with the built-in truth:

| Question | Result | Built-in truth |
|---|---|---|
| Effect of a promotion day on orders | +19.2% (+13.5; +25.1) | +18% |
| Effect on revenue | +8.3% (+0.7; +16.4) | (20% off on 55% of orders) |
| Effect of \$1,000 of weekly advertising | +0.1% (−5.1; +5.7): not detected | +1.5% |
| Rain | −1.7% | about −1.7% |
| 2025 forecast (average error per day) | 4.4 orders (13%) | naive baseline: 6.7 |
| Odds ratio of a return, Website versus Shop | 3.1 (2.9; 3.3) | ≈ 3.2 (9% against 3%) |
| Other variables (price, category, discount, quantity) | no effect detected | no effect |

The thread running through the chapter fits in one sentence: **a coefficient is not a fact of nature, it is a model's answer to a precise question, with an uncertainty.** The effect of the promotion stands out clearly because it is large and there are many promotion days; that of advertising does not, because it is small and drowned in the season. In both cases, the right conduct is the same: **control for what misleads, show the interval, and say what the data cannot say.**

Regression explains **average** effects over all the days or all the customers. Chapter 4 turns to the **differences between groups** of customers (segmentation) and to their **evolution over time** (cohorts); chapter 5 comes back to time in order to **forecast** with specialized methods.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.7 (the line by hand, reading a table, the promotion and advertising model, diagnostics, forecasting, presenting to the owner, returns) and exercises 3.1 to 3.14.


---

# Chapter 4: Segmentation and Cohort Analysis

> "An average describes a customer who does not exist. A segment describes a group you can talk to."


One Thursday, the owner of the shop asks two questions that sound like one: "**Which customers should I pamper? And our new customers, do they come back?**" She has set aside a few thousand dollars for the year-end holidays: a thank-you card, a promo code, a phone call. She cannot send it to everyone, and she senses that "the customers" are not one block: some drop by every month, others once a year, and others buy only during the sales.

In chapter 3, you learned to explain one number with other numbers. Here the method changes: instead of relating **one** variable to others, you will **group customers who are alike** (**segmentation**) and **follow groups over time** (**cohort analysis**). These two moves answer two different questions, and you need to be able to tell them apart.

> 💡 **Intuition.** A **segment** answers the question "**who are they?**": you take a snapshot of the customer base on a given date, and you sort customers by what they *do* (how often they order, how much they spend, which channel they use). A **cohort** answers the question "**what becomes of them?**": you take the customers who **came in together** (in the same quarter) and you watch what they do, quarter after quarter. The first is a photograph, the second a film.

## A vocabulary for this chapter

Eight words come back throughout the chapter; here they are, each with an example from the shop.

| Word | Meaning | Example from the shop |
|---|---|---|
| **Segment** | group of customers who are alike on chosen variables, and for whom you can reserve an action | "the steady buyers", "the deal hunters" |
| **Rule-based segmentation** | segments defined by hand, with business thresholds | "at least three orders in twelve months" |
| **Statistical segmentation** | segments discovered by an algorithm (k-means) | four groups computed from five variables |
| **Cohort** | customers who came in (signed up, or bought for the first time) during the same period | the 167 customers who signed up in the first quarter of 2023 |
| **Retention** | share of a cohort's customers who are still active at a given age | 36% of a cohort's customers order in the following quarter |
| **RFM** | segmentation based on **R**ecency, **F**requency, and **M**onetary value | "champions": recent and frequent |
| **Customer lifetime value** | revenue or margin a customer brings in during their life as a customer | what a new customer brings in over one year |
| **Funnel** | series of steps people go through to buy, with the loss at each step | session, cart, checkout, order |

## The path through this chapter

The core path answers the owner's two questions; the two optional sections give you tools in everyday use.

- **4.1 Customer and portfolio segmentation**: segments from business rules, then from k-means (one iteration computed by hand, choosing the number of segments, reading and naming them), and how to **check** that a segmentation is worth something (stability, predictive power) rather than take its word for it.
- **4.2 Cohort analysis**: define a cohort, build the **retention matrix**, read it, **separate the effects of age, period, and cohort**, avoid the two classic pitfalls (small counts, cut-off observation), measure retention in revenue, and finally answer "do my new customers come back?".
- **➕ 4.3 RFM analysis, customer lifetime value, churn analysis**: score customers by quintiles, estimate a customer lifetime value with a formula and with cohorts, and see why a silent customer is not a lost customer.
- **➕ 4.4 Funnel, retention, and cohort tables**: read the website's funnel (the 127,022 sessions of 2025), and present a cohort table to someone who has no time to decipher it.

As in the previous chapters, **every result is compared with the built-in truth** of the data when it is known, and the chapter insists on what these methods **do not prove**: a segment is not a cause, and a weaker cohort does not necessarily mean weaker customers.

> 🧪 **A warning right away.** These methods always produce a result: k-means returns groups even on a cloud of points with no structure, and a cohort matrix fills up even when the counts are tiny. So we will learn to *test* each result before using it.

## The chapter's data

> 📦 **The data.** The shop's tables from the previous volumes: `customers.csv` (6,000 customers), `orders.csv` (36,395 orders from 2023 to 2025), `order_lines.csv` (the lines and their amounts), `products.csv`, `returns.csv`, and, for section 4.4, `web_sessions.csv` (127,022 website sessions in 2025). They are **simulated**. Two special features shape the whole chapter.
>
> - **Only 4,806 customers placed an order** between 2023 and 2025; 1,194 are registered without any order. Of the 6,000 customers, **4,000 were already registered in January 2023** (so their first *observed* order is not their real first order) and **2,000 signed up between 2023 and 2025**: they are the only ones whose whole history we know, and they are the ones who make up our cohorts.
> - The observation date is **December 31, 2025**. Everything "recent" or "old" is measured from that date.

The first of these two facts is not a technical detail: it decides **which** cohort analyses are legitimate, and we will come back to it at the start of section 4.2.


## 4.1 Customer and portfolio segmentation

To segment is to give up the average in order to talk to groups. This section shows two ways of forming groups, with **rules** and then with **k-means**, takes the algorithm apart on six customers, teaches you to choose the number of segments and to name them, and above all to **check** that they are good for something. It relies on the 4,806 customers who have ordered at least once.


### 4.1.1 Why segment: a different action for each group

A segmentation is not judged by the beauty of its groups, but by **the decisions it makes possible**. The owner has a holiday budget: with a single group, she sends everyone the same message and spends as much on a customer who orders twelve times a year as on one who has bought nothing for two years. With segments, she can thank the first, win back the second, and avoid spending a dollar on those who would come back anyway.

There are two families of segmentation, and they complement each other.

- **Rule-based**: you set thresholds by hand ("at least three orders in twelve months"). Such segments are **readable**, **stable**, and easy to explain; their weakness is that the thresholds are arbitrary, and that you only see the structures you thought of beforehand.
- **Statistical** (clustering algorithms, here **k-means**): you let the data suggest groups from several variables at once. They uncover combinations you had not thought of; their weakness is that they always return a result, even when there is no structure, and that their groups must be **read, named, and checked**.

The right reflex is to start with the rules: they give you a baseline, and they already tell you a lot.

### 4.1.2 Segments from business rules

Let us take five segments, based on the last year and on the sign-up date: the **new** customers (signed up less than twelve months ago), the **regular** ones (at least three orders in twelve months), the **occasional** ones (one or two), the **inactive** ones (already customers, but no order in twelve months), and those who have **never ordered**. The code below builds these segments in one statement, `np.select`, which keeps the first rule that applies.

```python
start = O.END - pd.Timedelta(days=365)
last12 = (orders[orders["order_date"] > start].groupby("customer_id")
          .agg(n12=("order_id", "size"), rev12=("revenue", "sum")))
b = customers.set_index("customer_id").join(last12).join(g[["n"]].rename(columns={"n": "n_total"}))
b[["n12", "rev12", "n_total"]] = b[["n12", "rev12", "n_total"]].fillna(0)
b["segment"] = np.select([b["signup_date"] > start, b["n12"] >= 3, b["n12"] >= 1, b["n_total"] > 0],
                         ["New", "Regular", "Occasional", "Inactive"], "Never ordered")
t = b.groupby("segment").agg(customers=("n12", "size"), rev12=("rev12", "sum"))
t["customer_share"] = (t["customers"] / t["customers"].sum() * 100).round(1)
t["revenue_share"] = (t["rev12"] / t["rev12"].sum() * 100).round(1)
shown = t[["customers", "customer_share", "revenue_share"]]
print(shown.sort_values("revenue_share", ascending=False))
```
<!--output-->
```text
               customers  customer_share  revenue_share
segment                                                
Regular             1726            28.8           73.9
Occasional          1813            30.2           19.2
New                  634            10.6            6.9
Inactive             931            15.5            0.0
Never ordered        896            14.9            0.0
```

This simple table is already a result: **29% of customers bring in 74% of the revenue of the last twelve months**, while 30% of customers signed up more than a year ago and have **bought nothing for twelve months** (931 inactive ones, and 896 who have never ordered); to these, add 298 of the 634 new customers, who have not placed an order yet. The owner knows where the stakes are. Note one precaution in passing: the rules apply **in a given order** (a new customer is not also counted as "regular"), and that order is a decision you must write down.


### 4.1.3 K-means by hand, on six customers

For a statistical method to be more than a black box, let us work through it by hand. **K-means** looks for **k** groups such that each customer is close to the **center** of their group. The algorithm fits in four sentences:

1. choose k starting centers;
2. assign each customer to the **nearest center**;
3. recompute each center as the **mean** of its customers;
4. repeat steps 2 and 3 until the assignments no longer change.

Six customers, two variables: the number of orders and the average order value (in \$).

| Customer | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| Orders | 1 | 2 | 2 | 9 | 10 | 12 |
| Average order value | 60 | 80 | 70 | 95 | 110 | 100 |

The two variables are not on the same scale (a few units against tens of dollars), so we first **standardize** them: we subtract the mean and divide by the standard deviation. The means are 6 orders and \$85.83, the standard deviations 4.43 and 17.42. We get the following standardized values, then the Euclidean distances to the two starting centers (we take customers A and F, picked at random).

| Customer | Orders (z) | Order value (z) | Distance to A | Distance to F | Segment |
|---|---|---|---|---|---|
| A | −1.13 | −1.48 | 0.00 | 3.38 | 1 |
| B | −0.90 | −0.33 | 1.17 | 2.53 | 1 |
| C | −0.90 | −0.91 | 0.62 | 2.84 | 1 |
| D | 0.68 | 0.53 | 2.70 | 0.73 | 2 |
| E | 0.90 | 1.39 | 3.52 | 0.73 | 2 |
| F | 1.35 | 0.81 | 3.38 | 0.00 | 2 |

The distance from B to A is $\sqrt{(-0.90+1.13)^2+(-0.33+1.48)^2}\approx1.17$: it is the Pythagorean theorem applied to the standardized values. Each customer joins the nearest center: A, B, and C form segment 1; D, E, and F form segment 2. We then recompute the centers: that of segment 1 is $(-0.98, -0.91)$, that of segment 2 is $(0.98, 0.91)$. Once recomputed, the distances give **the same assignments**: the algorithm has converged after one iteration. The sum of the squared distances from each customer to their center, called the **inertia**, is about 1.3; this is the quantity the algorithm tries to make small. On less simple data, the result depends on the starting centers, so the algorithm is run several times (ten times in our calls, `n_init=10`) and the solution with the lowest inertia is kept.


### 4.1.4 Preparing the variables before grouping

K-means measures **distances**: anything that changes the scale of a variable changes the result. Three precautions are needed for our 4,806 customers.

- **Choose variables that describe behavior and have no mechanical link between them.** We keep five variables: the number of orders, the average order value, the recency (days since the last order), the share of orders placed on the website, and the share of orders with a promo code. We do not use total revenue, which is the product of the number of orders and the average order value.
- **Make very skewed variables more symmetric.** The number of orders goes from 1 to 88 and the recency from 0 to 1,094 days: we take their **logarithm**, otherwise a few big customers pull the centers toward them.
- **Standardize**, so that each variable carries the same weight.

```python
# log of the number of orders, order value, and recency; website and promo shares
X = O.kmeans_variables(g)
Z = StandardScaler().fit_transform(X)
km = KMeans(n_clusters=4, n_init=10, random_state=0).fit(Z)
g["segment"] = O.name_segments(g, km.labels_)
print(g["segment"].value_counts())
```
<!--output-->
```text
segment
Steady buyers        2295
Dormant (Shop)       1066
Dormant (Website)    1053
Deal hunters          392
Name: count, dtype: int64
```

What happens if we forget these precautions? The same five variables, in their natural units (orders, dollars, days, shares), give **very different** groups: the number of days since the last order, which varies over hundreds of units, crushes the shares, which vary between 0 and 1. The result agrees only weakly with the previous one (an adjusted Rand index of 0.35, where 1 means identical groups and 0 unrelated groups).

```text
segment sizes without transformation or standardization: [378, 641, 968, 2819] | agreement with the standardized version: 0.35
```

### 4.1.5 How many segments? The elbow and the silhouette

The algorithm asks for k in advance. Two tools help you choose it; neither settles the matter alone.

- The **elbow**: plot the inertia (the spread within the groups) against k. It always goes down as k grows (with as many groups as customers, it is zero); you look for a k after which the decrease becomes slow. On our data, the curve goes down steadily, **without a clear break**.
- The **silhouette** of each customer compares the average distance to the other members of their group (a) with the average distance to the members of the nearest neighboring group (b): $s=(b-a)/\max(a,b)$. It is close to 1 if the customer is well placed, 0 if they sit between two groups, and negative if they are badly placed. You then average over all customers (here, over a random sample of 3,000, to save time).

```python
sil = {k: silhouette_score(Z, KMeans(k, n_init=10, random_state=0).fit_predict(Z),
                           sample_size=3000, random_state=0) for k in range(2, 9)}
print({k: round(v, 3) for k, v in sil.items()})
```
<!--output-->
```text
{2: 0.23, 3: 0.264, 4: 0.276, 5: 0.213, 6: 0.224, 7: 0.224, 8: 0.206}
```


![Inertia and average silhouette against the number of segments: the silhouette peaks at four segments, but does not exceed 0.28.](figures/ch04-elbow-silhouette.png)

The maximum is at **k = 4**, with a silhouette of 0.276. Remember the order of magnitude more than the maximum: a silhouette above 0.5 is usually read as a clear structure, between 0.25 and 0.5 as a **weak** one, and below that as no structure at all. So our customer base does not form separate islands: it is a **continuous cloud** that the algorithm cuts into four useful pieces. This does not invalidate the segmentation, but it changes what you can say about it: the boundaries are convenient conventions, not facts.

> 💡 **Intuition.** Segmenting a continuous cloud is like dividing a country into regions: the borders are drawn to make management easier, not because people suddenly change from one side to the other. That is good enough for managing, as long as you remember it.

### 4.1.6 Reading and naming the segments

A segment exists for the owner only once it has a **name** and a **profile**. You read it in two ways: a table in natural units, and a heat map of the gaps from the overall mean (in standard deviations), which shows at a glance what sets each group apart.

```text
                   customers  orders  order_value  median_recency  website  promo  revenue_%
segment                                                                                     
Steady buyers           2295   12.84       101.85            29.0     0.42   0.16      81.62
Deal hunters             392    2.28        85.18           225.5     0.45   0.76       2.08
Dormant (Website)       1053    2.96        96.51           220.0     0.76   0.06       8.19
Dormant (Shop)          1066    2.75       105.59           290.0     0.10   0.06       8.11
```


![Gap of each segment from the overall mean for the five variables of the segmentation, in standard deviations: red above, blue below.](figures/ch04-segment-profiles.png)

Four profiles stand out.

- **The steady buyers** (2,295 customers, 48% of those who have ordered): nearly 13 orders in three years, and a last order 29 days old at the median. They bring in **82% of revenue**.
- **The deal hunters** (392 customers): only 2.3 orders on average, a smaller order value (\$85), and, on average, **76% of each one's orders use a promo code**. This is the easiest profile to recognize: the heat map points to it with the value +2.6 on the promo share.
- **The dormant website customers** (1,053) and **the dormant shop customers** (1,066): about three orders, the last of which is 220 and 290 days old at the median; what separates them is the **channel** (76% of orders on the website against 10%).

A name must **suggest the action**. "Steady buyers": you thank them. "Deal hunters": a label to **test** before you act (see the next section: it holds up badly over time). "Dormant": you try to win them back, through the channel they use. A name like "segment 3" says nothing to the owner, who will forget to use it.

### 4.1.7 Checking: stability and predictive power

A segmentation that has not been put to the test is a pretty picture. Two simple tests make it credible.

**Stability.** If you remove or replace a few customers, do you find the same groups again? We resample the customer base five times (with replacement), redo the segmentation, and compare its assignments with those of the reference segmentation, using the adjusted Rand index.

```text
agreement with the reference segmentation over five resamplings: [0.91, 0.99, 0.96, 0.94, 0.93]
```

The agreement goes from 0.91 to 0.99: the groups depend little on the sample, which is reassuring. (Stable does not mean natural: a continuous cloud, too, can be cut the same way every time.)

**Predictive power.** A useful segment predicts **something you did not use to build it**. We go back to June 30, 2025: we build the segments with only the data known on that date, then look at what the customers do in the **second half of the year**. Do the segments tell future behaviors apart?


```text
                   size  bought   rev2
segment                               
Steady buyers      2018    83.3  253.0
Deal hunters        431    49.2   91.4
Dormant (Website)   896    45.0   73.8
Dormant (Shop)     1064    43.5   76.6
overall: 4409 customers, 62.6 % ordered, 158.2 dollars per customer
```


![Share of customers who ordered in the second half of 2025, by segment built on June 30.](figures/ch04-segment-validation.png)

The segments do **predict**: 83% of the steady buyers order in the second half of the year and spend \$253 on average, against 44 to 49% and \$74 to \$91 for the other three groups; the overall average (63% and \$158) hides this gap. Note what the test **does not say**: the last three segments can hardly be told apart on this criterion (44% to 49%). If the owner wanted to treat them differently, the difference between them would have to show on *another* measure, for example sensitivity to promotions. Exercise 4.4 of the workbook runs exactly this test for the "deal hunters": in the second half of the year, **15.9%** of their orders use a promo code, against 12.5 to 14.1% for the other three segments, a gap that chance is enough to explain. Their label, based in June on an average of 74% of orders with a code, but on only two or three orders in all, was largely a **small-numbers effect**: the name promised more than the data deliver. The built-in truth confirms it: in these data, no customer has a particular taste for codes, which depend on sale days, on a recent sign-up, and on the loyalty card.

> ⚠️ **Pitfall: segments move.** A segmentation describes customers on **one date**. Between June 30 and December 31, **22.5%** of the customers present on both dates change segment (77.5% stay in theirs). Redoing the segmentation at regular intervals, with the same variables and the same naming rules, is a routine task; comparing it with the previous one turns it into a monitoring tool (who becomes a steady buyer? who stops being one?).


### 4.1.8 The pitfalls of segmentation

Four mistakes come up almost every time.

1. **Segmenting on what you then want to compare.** If you build the segments with revenue, it is obvious that they will differ in revenue: the reasoning is circular. The variables of the segmentation describe behavior; the validation criterion must come from **outside** (here, ordering in the following half-year).
2. **Too many segments.** With eight segments, the silhouette falls to 0.206: you are cutting up noise. A segment you can neither name nor treat differently has no reason to exist. The useful number is often that of the **distinct actions** at your disposal.
3. **Forgetting to standardize** (section 4.1.4): the algorithm then groups only on the variable with the largest units.
4. **Taking segments for causes.** Deal hunters buy with codes; this does not prove that the promotion makes them buy more than they would without it. A segment describes, it does not explain (see section 1.4 of Volume I and section 2.3 for the difference between correlation and causation, and chapter 3 for the tools that isolate an effect).

> ✅ **Key takeaways.** A segmentation is a **decision tool**, not a discovery. Start with readable rules; if you use k-means, transform and standardize the variables, choose k with the elbow **and** the silhouette **and** your capacity to act, give each segment a name that suggests the action, then **put the segments to the test** (stability, prediction of an outside criterion) and redo them regularly.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.3, exercises 4.1 to 4.4.


## 4.2 Cohort analysis

Segmentation takes a photograph of the customers; cohort analysis **follows** them. You take customers who came in at the same time, and you look at what they do, period after period. It is the tool for the question "do my new customers come back?", and it is also a risky one: it is easy to confuse the effect of a customer's **age**, of the **period** in which you observe them, and of the **cohort** they belong to. This section teaches you to build the matrix, to read it, and not to make it say what it does not say.


### 4.2.1 A cohort: who, and starting when?

A **cohort** is a group of customers who share an **entry event** that took place during the same period. Choosing this event is an analyst's decision, and it changes the question:

- **sign-up** (or the creation of the account) answers "what becomes of the customers we *recruit*?";
- the **first order** answers "what becomes of the customers who *buy*?": more relevant for revenue, but it ignores registered customers who never buy;
- a **first order of a certain kind** (with a welcome code, through a given channel) isolates the customers brought in by a campaign.

The period is chosen according to volume: the **month** gives a detailed curve but tiny groups, the **quarter** is a compromise, the **year** a rough outline. For the shop, we choose **sign-up** and the **quarter**.

It remains to decide **who** is allowed into a cohort. Of the 6,000 customers, 4,000 were already registered in January 2023, the first day of our data. We do not know what they did before then: their first *observed* order is not their first order, and placing them in a 2023 cohort would be a **left truncation** error. Only the **2,000 customers who signed up since 2023** form honest cohorts, and the whole section is about them.

### 4.2.2 An example by hand

Five customers sign up in the first quarter of 2024. For each of them, the table gives the quarters (0 = the sign-up quarter) in which they placed at least one order.

| Customer | Quarters with an order |
|---|---|
| 1 | 0, 1, 3 |
| 2 | 1 |
| 3 | none |
| 4 | 0, 2 |
| 5 | 1, 2, 3 |

**Retention** at age *k* is the share of the cohort's customers who are **active** at age *k*: here 2/5 = 40% at age 0 (customers 1 and 4), 3/5 = 60% at age 1 (customers 1, 2, and 5), 2/5 = 40% at age 2 (customers 4 and 5), and 2/5 = 40% at age 3 (customers 1 and 5). These percentages go into **one row** of the matrix; each cohort takes up a row, each age a column. Two remarks on vocabulary: "active" means "ordered during the period", not "is still a customer" (customer 2 is active at age 1 and absent at age 2, but could come back); and the matrix measures a **share of the initial size** of the cohort, never a share of the survivors.

### 4.2.3 The shop's retention matrix

The following call builds the matrix for the 12 quarterly cohorts from 2023 to 2025: the sizes, the activity rate by age, and the revenue per customer (we will come back to it). The first five rows, over the first six ages, set the tone.

```python
sizes, rates, revenue_per_customer = O.cohort_matrix(customers, orders, freq="Q")
t5 = (rates.iloc[:5, :6] * 100).round(0).astype(int)
t5.insert(0, "customers", sizes.iloc[:5].values)
print(t5)
```
<!--output-->
```text
age     customers   0   1   2   3   4   5
cohort                                   
2023Q1        167  22  40  40  50  31  31
2023Q2        180  26  36  42  38  41  36
2023Q3        168  24  36  32  29  34  38
2023Q4        185  39  30  33  32  41  31
2024Q1        177  24  37  33  44  35  36
```

The heat map below shows the whole matrix. The empty cells at the bottom right are not zeros: they are ages that the recent cohorts **have not lived through yet**.


![Quarterly retention matrix: share of each cohort's customers (row) who ordered in the quarter of the given age (column). The empty cells are ages not observed yet.](figures/ch04-cohort-retention.png)

### 4.2.4 Reading the matrix: columns, rows, diagonals

A cohort matrix can be read in three directions, which answer three questions.

- **A row** follows **one cohort** over time: how do its customers evolve?
- **A column** compares **cohorts at the same age**: do the customers recruited in 2024 behave like those of 2023?
- **A diagonal** compares cells from the **same calendar quarter**: did a shared event (the holidays, an outage, a campaign) affect everyone at the same moment?

What do we see here? First, **the first column is low** (27.5% on average): the sign-up quarter is a **partial** quarter (the customer signs up partway through), so there is less time to order. This is not weak engagement, it is geometry. Second, **from the very next quarter, the activity rate settles around 36% and stays there**: 36% at age 1, 36% at age 2, 38% at age 3, 37% at age 4, 35% at age 5… There is **no visible erosion**: a customer recruited two years ago orders as much as a customer recruited last quarter. This is an unusual result (in many businesses, the curve goes down), and it deserves to be checked before it is announced. Third, **the cells fluctuate**: from 26 to 50 depending on the cell (first column aside), with no obvious pattern at first glance. We need to know whether these are real variations or sampling noise, which is what comes next.

### 4.2.5 Age, period, cohort: three effects, a single matrix

In a cohort matrix, each cell is the meeting point of **three** notions: the customer's **age** (the column), the **calendar quarter** of observation (the diagonal), and their **cohort** (the row). We would like to attribute a variation to one of them, but the three are tied together (age = calendar quarter − cohort): they cannot be separated without an additional assumption. So we proceed by **targeted comparisons**.

- To isolate the **age** effect, look at the columns **on average**: the mean activity rate at each age.
- To isolate the **period**, look at the activity rate by **calendar quarter** (the diagonals), among customers who signed up before that quarter.
- To isolate the **cohort**, compare the rows at the **same ages**.


![Left, average activity rate by age; right, activity rate by calendar quarter, for the customers who signed up in an earlier quarter.](figures/ch04-age-period.png)

The chart on the left confirms that **age** has no effect after the first quarter. The chart on the right shows a strong **period** effect: every **fourth quarter** (the holidays) lifts the activity rate to 41–43%, against 32–34% in the other quarters of 2024 and 2025. This is the season, not a cohort's behavior.

Here is the trap: **the last point of the left-hand curve (44% at age 11) is an illusion**. Only **one cohort** is observed at that age (that of the first quarter of 2023, observed in the fourth quarter of 2025): it is a **fourth-quarter** cell, which benefits from the seasonal effect, and not an age effect. Anyone who read "retention climbs back to 44% after eleven quarters" would be wrong. Rule of thumb: never interpret the right-hand columns of a matrix, where only one or two cohorts are left.

That leaves the **cohort** effect. At the same age 1, the eleven cohorts observed give rates from 30% to 41%; with cohorts of 150 to 190 customers, this gap is of the same order as the noise (next section). Nothing forces us to see a difference in quality between cohorts.

> 🧪 **The built-in truth.** In the shop's data, each customer keeps a constant propensity to order (no disengagement is built in): the absence of an age effect is therefore **exact**, and the matrix recovers it. The total demand of a month (season, trend, promotions) is shared among the customers **registered on that date**: the fourth-quarter effect is therefore recovered too, but **each new registration dilutes the others**, which lowers the rates of the later periods a little (the activity rate in the quarters of 2023 is higher than in the same quarters of 2025). Exercise 4.6 of the workbook shows it on the older customers.

### 4.2.6 Two pitfalls: small counts and cut-off observation

**Small counts.** A cell of the matrix is a **proportion** computed on the size of the cohort. With 150 to 190 customers per quarterly cohort, the uncertainty is already noticeable; with **monthly cohorts**, it becomes overwhelming. The 36 monthly cohorts have between 42 and 66 customers, 57 at the median. For an activity rate of 16% (the typical value for a month) on 55 customers, the 95% confidence interval of the proportion goes from **9% to 28%**: a cohort "at 12%" and another "at 20%" **cannot be told apart**. Reading trends in a monthly matrix of 36 rows is reading tea leaves.


The remedy is to **group**: use quarterly or yearly cohorts; to **average** comparable cohorts; to give each number with its confidence interval (Volume I, section 1.3); and to keep only the **gaps that exceed the noise**.

**Cut-off observation** (statisticians speak of **right censoring**). A recent cohort has not had time to live through every period: the cohort of the last quarter of 2025 has only one cell, that of the first quarter of 2023 has twelve. Two consequences: the right-hand columns rest on **few cohorts** (we have just seen it), and any "overall" statistic that mixes cohorts of different ages is misleading. For example, the share of customers who have **never** placed a second order is mechanically larger for recent cohorts (they have not had the time): comparing this rate between cohorts without setting **the same observation time** for all of them is a classic mistake. We will do it properly in section 4.2.8.

### 4.2.7 Retention in revenue, and cumulative retention

The activity rate counts customers; **revenue per customer** counts what they bring in. Same matrix, another value: at each age, the revenue of the cohort divided by its **initial size**. This mixes how often customers order with how much they spend per order, which is often what you want.

```text
average revenue per customer, by age ($): {0: 37.9, 1: 62.2, 2: 60.6, 3: 64.7, 4: 57.2, 5: 60.0}
cumulative revenue per customer over the first 4 quarters, cohorts 2023Q1 to 2024Q4 ($): [263, 231, 209, 196, 206, 226, 185, 236] | average: 218.9
```

A registered customer brings in **\$38** in the sign-up quarter (a partial quarter), then **about \$60** per quarter: \$62 in the next quarter, then \$61, \$65, \$57, and \$60. Over the first four quarters, **a registered customer brings in \$219 of revenue on average**, with cohorts ranging from \$185 to \$263. This **cumulative curve** (the sum of the columns) is the raw material of customer lifetime value, in section 4.3. Mind the same precaution as above: you only add up over **cohorts observed** at all the ages concerned, here the eight cohorts of 2023 and 2024.

Two words on reading it. Cumulative revenue per customer **can only go up** (you are adding positive revenues), and the curve of a customer who does not come back is flat: it is the slope that informs you, not the level. And a high revenue per customer in a cohort can come from **a few big customers**: the shop has customers with 88 orders. Always look at the median next to the mean.

### 4.2.8 "Do my new customers come back?"

This is the owner's question, and it is often better asked **without** a matrix: among the new customers, what share places a **second order** within a given time? The precaution not to forget concerns the cut-off observation: to compare customers, we keep only those whose first order is **at least 180 days** older than the observation date, so that each of them has had the **same time** to come back.

```python
new_ids = customers.loc[customers["signup_date"] >= "2023-01-01", "customer_id"]
n = orders[orders["customer_id"].isin(new_ids)].sort_values("order_date")
two = n.groupby("customer_id")["order_date"].apply(lambda s: list(s.iloc[:2]))
first = two.map(lambda l: l[0]); second = two.map(lambda l: l[1] if len(l) > 1 else pd.NaT)
obs = pd.DataFrame({"first": first, "gap": (pd.to_datetime(second) - first).dt.days})
obs = obs.query("first <= '2025-07-04'")
print("new customers who ordered:", len(two), "of 2000 | observable for 180 days:", len(obs))
print("second order within 90 days:", round((obs["gap"] <= 90).mean() * 100, 1),
      "% | within 180 days:", round((obs["gap"] <= 180).mean() * 100, 1),
      "% | never:", round(obs["gap"].isna().mean() * 100, 1), "%")
obs_year = obs.assign(year=obs["first"].dt.year, r=obs["gap"] <= 180)
by_year = obs_year.groupby("year")["r"].agg(["size", "mean"])
print(by_year.assign(mean=(by_year["mean"] * 100).round(1)))
```
<!--output-->
```text
new customers who ordered: 1418 of 2000 | observable for 180 days: 1126
second order within 90 days: 46.0 % | within 180 days: 63.4 % | never: 14.3 %
      size  mean
year            
2023   375  70.4
2024   499  61.7
2025   252  56.3
```

Here is the answer, with its nuances. Of the 2,000 customers who signed up since 2023, **1,418 have ordered** (71%). Among the 1,126 whose first order is old enough, **46% place a second order in under 90 days and 63% in under 180 days**; 14% had still not placed a second order at the end of 2025.

The last table is the most instructive: **the share of customers who come back within 180 days falls with the year of the first order**, from 70% (2023) to 62% (2024), then 56% (2025). All three groups have had 180 days to come back: the cut-off does not explain the gap. With 252 to 499 customers per row, the difference between 70% and 56% is well above the noise (the interval of 56% on 252 customers goes from about 50% to 62%). It is tempting to conclude: "the new customers of 2025 are less loyal".

But the three rows are **not made up in the same way**. Our new customers sign up from 2023 on: so those who order for the first time in 2023 all signed up in that same year, whereas, among those of 2025, 54% had signed up in 2023 or 2024 and waited, often a long time, before buying. They are slow buyers, who are also slower to come back. Let us keep only the customers whose first order falls **in the year they signed up**:

```text
first order in the sign-up year, back within 180 days:
      size  mean
year            
2023   375  70.4
2024   355  69.3
2025   117  68.4
```

The fall **disappears**: 70%, 69%, 68%, a gap that noise easily explains. It came from the makeup of the groups (a **mix effect**, as in Simpson's paradox), not from the customers. This agrees with the built-in truth, in which a customer's propensity to order does not depend on their sign-up date. So we can answer the owner: yes, they come back, and no less than before; about seven in ten of the new customers who buy in the year they sign up order again within 180 days. Remember the method: a comparison **with equal observation time** is necessary, but not sufficient; you also need groups **made up in the same way**.


> ✅ **Key takeaways.** A cohort gathers customers who came in **at the same time**; you can honestly build cohorts only from those whose **entry you know**. Read the matrix in all three directions (row, column, diagonal) and **separate age, period, and cohort** with targeted comparisons. Beware of **small** (monthly) cohorts and of the right-hand columns (few cohorts, cut-off observation); always compare **with equal observation time**, between groups made up in the same way. Retention is measured as a share of the **initial size**, in number of customers or in revenue.

> 📒 **Practice.** Workbook, chapter 4: applications 4.4 and 4.5, exercises 4.5 to 4.8.


## 4.3 ➕ Going further: RFM analysis, customer lifetime value, churn analysis

> 🧭 **Supplementary section.** Three everyday tools of customer relations, which extend segments and cohorts: a simple score to rank customers (**RFM**), an estimate of what a customer brings in over their lifetime (**customer lifetime value**), and a serious way of talking about "lost" customers (**churn**). They are not needed for the rest of the volume.


### 4.3.1 The RFM score: recency, frequency, monetary value

**RFM** sums up a customer in three numbers: **recency** (how many days since the last order?), **frequency** (how many orders?), and **monetary value** (how much did they spend?). The idea is old and robust: the best customers are recent, frequent, and big spenders, and the three measures can be computed in one query.

The procedure takes three steps.

1. **Cut each measure into five groups of the same size** (the quintiles) and give a score from 1 (low) to 5 (high). For recency, the most **recent** customers get the 5.
2. **Combine** the scores into named segments: for example, customers with R ≥ 4 and F ≥ 4 are "champions", those with R ≤ 2 and F ≥ 4 are "big customers at risk" (they were good, and they have gone quiet). Monetary value, closely tied to frequency, plays no part in the names chosen here.
3. **Check** that the segments behave as their names say.

One technical precaution is often forgotten: frequency has many **ties** (17% of our customers have placed only one order). Cutting the raw values into quintiles would give groups of unequal sizes, or even fail. So we sort customers by **rank** before cutting, and ties are broken arbitrarily: you need to know this so as not to read too much into the difference between two customers with the same frequency.

```python
s = O.rfm(g)                                    # R, F, M scores from 1 to 5, by rank quintiles
s["segment"] = [O.rfm_segment_name(r, f) for r, f in zip(s["R"], s["F"])]
t = g.join(s).groupby("segment").agg(customers=("n", "size"), recency_med=("recency", "median"),
                                     orders=("n", "mean"), revenue=("revenue", "sum"))
t["customer_%"] = t["customers"] / t["customers"].sum() * 100
t["revenue_%"] = t["revenue"] / t["revenue"].sum() * 100
print(t.drop(columns="revenue").sort_values("revenue_%", ascending=False).round(1))
```
<!--output-->
```text
                         customers  recency_med  orders  customer_%  revenue_%
segment                                                                       
Champions                     1221         18.0    16.3        25.4       54.6
Loyal                          995         64.0     8.4        20.7       23.0
At risk (big customers)        257        209.0    10.1         5.3        7.3
To watch                       713        176.0     3.6        14.8        7.0
Lost                          1256        422.0     1.8        26.1        6.1
New or recent                  364         21.0     2.1         7.6        2.0
```


![Number of customers for each pair of scores (recency R, frequency F): the diagonal is dense, the other two corners are sparse.](figures/ch04-rfm.png)

The table speaks for itself: **25% of customers (the champions) make 55% of revenue**, while 26% (the lost ones) make 6%. The grid in the figure also shows a real structure: **recent and frequent** customers (top right) and **old and rare** ones (bottom left) are numerous, and the other two corners are sparse: customers who used to order often and have not been back for a long time are rare, but this group of "big customers at risk" (257 customers, 7% of revenue) deserves a close look.

**The check** is the same as in section 4.1: go back to June 30, 2025, score the customers with the data known on that date, and look at who orders in the second half of the year.

```text
                         customers  bought   rev2
segment                                          
Champions                     1102    89.9  305.4
At risk (big customers)        268    78.0  178.5
Loyal                          963    71.9  173.2
To watch                       567    51.5   90.5
New or recent                  325    47.7  104.0
Lost                          1184    35.5   51.7
```

The two ends are **ordered as announced**: 90% of the champions order again within six months (\$305 of revenue per customer), against 36% of the lost ones (\$52). One surprise: the "big customers at risk" order again in 78% of cases, **more than the "loyal" ones** (72%); most of them come back on their own, and their name calls for a check, not an alarm. Note the "Lost" row as well: **one in three customers labeled "lost" orders again within six months**. We come back to this in section 4.3.3.

> ⚠️ **Pitfall.** RFM is **simple, and therefore fragile**: the three scores carry the same weight for no good reason, rank quintiles are relative to the customer base of the moment (a recency of "5" does not mean the same thing after a slow month), and the names of the segments depend on arbitrary thresholds. Use it to **prioritize actions**, not to establish a truth. And do not confuse it with a statistical segmentation: RFM ranks on **three** variables fixed in advance.

### 4.3.2 Customer lifetime value

**Customer lifetime value** (CLV) is everything a customer brings in while they are a customer. It is used to decide how much you can spend to acquire one (a customer who brings in \$70 of margin justifies less advertising than one who brings in \$400) and to compare segments.

**The simple formula.** It assumes that the customer brings in the same **margin** every year and remains a customer with a constant probability $\rho$ from one year to the next:

$$\text{CLV}=m\sum_{t\ge0}\left(\frac{\rho}{1+i}\right)^t=\frac{m}{1-\rho/(1+i)},$$

where $m$ is the annual margin of an active customer, $\rho$ the **annual retention rate**, and $i$ a discount rate (a dollar in one year is worth less than a dollar today). Without discounting ($i=0$), it is simply $m$ multiplied by the **average lifetime** $1/(1-\rho)$.

With the figures of 2025: there are 3,875 active customers; the year's gross margin before tax is \$419,017 (returns not deducted), that is, **\$108 per active customer**; of the 3,479 customers active in 2024, 2,828 are still active in 2025, a retention rate of 81.3% (a loss of 18.7%), which gives a lifetime of 5.3 years. Without discounting, $\text{CLV}=108.13\times5.344\approx578$ dollars; with a made-up rate of 8%, \$437.

```text
active customers 2025: 3875 | gross margin before tax 2025: 419017 dollars | margin per active customer: 108.1 dollars
retention 2024 -> 2025: 2828 of 3479 = 81.3 % | lifetime: 5.34 years
CLV without discounting: 578 dollars | at 8%: 437 dollars
```

**The empirical version, with cohorts.** But these \$578 overestimate what a **new** customer brings in: the formula follows **active** customers, a group that is already filtered (a customer who has never ordered is not in it). Let us look instead at what **registered** customers bring in, thanks to the cohorts of section 4.2: over the first four quarters, a registered customer brings in **\$219** of revenue on average, or about **\$69** of gross margin before tax (the shop's prices include the sales tax, and the margin before tax of 2025 is 31.6% of that tax-included revenue); over the first eight quarters, \$446 of revenue, or about \$141 of margin.

Brought back to one year, the two measures do not contradict each other: \$69 is roughly **\$108 × 3,875 / 6,000** (\$70), that is, the margin per active customer, spread over **all** registered customers (in 2025, 3,875 of the 6,000 registered customers ordered, or 65%). The difference between \$108 and \$69 is a matter of **denominator** (the \$578 add a matter of horizon: five years instead of one), and this is the number one pitfall of customer lifetime value: *per customer of what kind?*

> ⚠️ **The pitfalls of customer lifetime value.**
> 1. **Revenue or margin?** A lifetime value in revenue is not a lifetime value in margin; only the second can be compared with an acquisition cost.
> 2. **The horizon.** Saying "\$578" assumes that customers last 5.3 years on average, whereas our data cover only three years of history: the rest is an **extrapolation**. Prefer a value over a stated horizon ("\$141 of margin over two years").
> 3. **The assumption of constant retention.** It is wrong if customers differ (and they do: section 4.3.3).
> 4. **The average.** The mean revenue of a customer over the period is \$760, the median \$474: the top 10% of customers make 36% of revenue, the top 20% make 55%. An average lifetime value hides this concentration; give the median and the share of the top customers.
> 5. **Discounting**: a rate of 8% is an example, not a truth; the value goes from \$578 to \$437 depending on whether you discount or not.


### 4.3.3 Churn: is a silent customer a lost customer?

**Churn** (or attrition) is the loss of customers. The word looks simple, but it hides a question of **definition**: in a shop, **where is the line between a "sleeping" customer and a "gone" one?** With a subscription, the answer is given (the customer cancels); with free purchases, it is not: there is no cancellation, only silence.

**First approach: an annual rate.** You count the customers active in one year and look at how many no longer are in the next: **18.7%** of the customers active in 2024 ordered nothing in 2025 (3,479 active, 2,828 still active), and 18.8% between 2023 and 2024. It is stable, and therefore usable. But it is a rate **of silence over twelve months**, not a departure rate: a customer silent in 2025 may order in 2026.

**Second approach: the probability of coming back.** Rather than decreeing someone "lost", let us ask the data how likely a customer is to order again **depending on the time elapsed since their last order**. We go back to June 30, 2025: for each customer already known, we note the number of days since their last order, then we look at whether they order again in the following six months.

```python
# recency on June 30, 2025, and an order within the next 184 days
r = O.repurchase(orders, "2025-06-30")
r["group"] = pd.cut(r["recency"], [-1, 30, 90, 180, 365, 2000],
                    labels=["0-30 d", "31-90 d", "91-180 d", "181-365 d", "over 365 d"])
tb = r.groupby("group").agg(n=("reordered", "size"), p=("reordered", "mean"))
tb["p"] = (tb["p"] * 100).round(1)
print(tb)
```
<!--output-->
```text
               n     p
group                 
0-30 d       847  77.6
31-90 d     1070  74.3
91-180 d     771  67.1
181-365 d    961  53.6
over 365 d   760  36.2
```


![Share of customers who order within the following six months, by number of days since their last order on June 30, 2025.](figures/ch04-repurchase.png)

The probability of coming back **falls steadily with silence**, but **never drops to zero**: **36% of the customers silent for more than a year order again within six months**. Decreeing "lost after twelve months" would have written off 760 customers, 275 of whom came back. Churn is a **probability**, not a state.

Two reference points help you choose a reasonable threshold. The **usual** time between two orders of the same customer is 47 days at the median, but 213 days at the 90th percentile and 306 days at the 95th (all intervals pooled, so frequent customers weigh more): a silence of 200 days is nothing special for part of the customer base. And past frequency changes everything: on June 30, among the customers who had ordered **only once**, 33% order again within six months; among those who had ordered **ten times or more**, 94% do. A silence threshold must therefore **depend on the customer's rhythm** (a big customer who stops for three months is more worrying than a once-a-year buyer who stops for eight).


### 4.3.4 From churn to action

A probability of coming back is there to **decide whom to contact**. The logic is that of a trade-off: a win-back message costs money (a promo code, a mailing), and pays off if the customer comes back *because of* it. Three practical consequences.

- **Do not chase those who will come back on their own.** Customers at 0–30 days come back in 78% of cases without your doing anything: offering them a discount is, for the most part, wasted money. Conversely, the 181–365 days group (54%) and the over 365 days group (36%) are where an action can change something, provided that the value of a recovered customer exceeds the cost of the action.
- **Predict with several variables.** To go beyond recency alone, you estimate the probability of ordering again with a **logistic regression** (recency, frequency, order value, channel, promo share…): this is exactly the tool of section 3.3. The gain over the recency grid is measured on data **that were not used** for the estimation (as above: you build on one date, and evaluate afterward).
- **Measure the real effect of the win-back action** with an A/B test (chapter 2, section 2.2), because the correlation "the customers we contacted come back more" does not prove that contacting them is the cause: they are often chosen because they are already more active.

> ✅ **Key takeaways.** **RFM** ranks customers on three simple measures (rank quintiles, named segments) and is checked by looking at what the segments do next. **Customer lifetime value** depends on the denominator (active or registered customers), the horizon, the margin, and the discounting: state it with these four details, and over a finite horizon. **Churn** is a probability that depends on the length of the silence and on the customer's rhythm: a silent customer is not a lost customer.

> 📒 **Practice.** Workbook, chapter 4: applications 4.6 and 4.7, exercises 4.9 and 4.10.


## 4.4 ➕ Going further: funnel, retention, and cohort tables

> 🧭 **Supplementary section.** Two tables found in almost every customer report: the **funnel**, which says *where you lose* a site's visitors before they buy, and the **cohort matrix**, which says *how many come back*. The section teaches you to read them on the shop's data, then to **present** them to someone who has no time to decipher them.


### 4.4.1 The website's conversion funnel

A **funnel** describes a series of steps people go through to buy, with, at each step, the share of those who move on to the next. For the shop's website, the 2025 data (`web_sessions`) record four steps: the **session** (a visit), **adding to the cart**, **starting the checkout**, and the **order**. Each row of the file is a session; the three step columns are 1 if the session reached the step.

```python
e = O.funnel(sessions)
print(e[["sessions", "add_to_cart", "checkout_started", "ordered"]].to_string(index=False))
step_rates = e[["cart_rate", "checkout_rate", "order_rate", "conversion"]] * 100
print(step_rates.round(1).to_string(index=False))
```
<!--output-->
```text
 sessions  add_to_cart  checkout_started  ordered
   127022        18116             10358     6078
 cart_rate  checkout_rate  order_rate  conversion
      14.3           57.2        58.7         4.8
```

You read the funnel in two stages. First the **counts**: out of 127,022 sessions, 18,116 add an item to the cart, 10,358 start the checkout, and 6,078 order. Then the **rates of passage between two consecutive steps**: 14.3% of sessions add to the cart, 57.2% of carts reach the checkout, and 58.7% of the checkouts started are completed. The **overall conversion** is the product of the three: 4.8% of sessions end in an order ($0.143\times0.572\times0.587\approx0.048$).

Where is the "bottleneck"? Two readings give two answers, and you need to tell them apart.

- In **proportion**, the biggest loss is at the first step: 85.7% of sessions add nothing to the cart. But many of these visitors did not mean to buy (they were browsing, comparing, looking up opening hours): losing a visitor who did not want to buy is not a loss.
- On the side of the **motivated customers**, you look at the steps where the **intention to buy has been shown**: 7,758 carts do not reach the checkout, and 4,280 checkouts started are not completed. These are customers who wanted to buy and gave up: **cart and checkout abandonment**. Recovering them often pays more than persuading a casual visitor to fill a cart.

> ⚠️ **A funnel counts sessions, not people.** Someone who fills a cart on their phone and pays the next day on their computer shows up as one abandoned session and one converted session without a cart. The step rates are therefore **approximate**, and should only be read **in comparison** (between sources, between devices, between weeks), never as absolute truths. Likewise, the funnel assumes an order that customers do not always follow (you can pay without seeing the cart if you use a direct link).

### 4.4.2 The funnel by source

The real power of a funnel appears when you **break it down**. Do the rates differ by source of the visit (direct, search engine, paid advertising, email, social media, referring site)?

```text
          sessions  ordered  cart %  checkout %  order %  conversion %
source                                                                
email         8892      772    17.8        68.6     71.0           8.7
direct       35566     2467    16.5        62.5     67.0           6.9
organic      43187     1736    13.4        55.0     54.4           4.0
referral      6351      239    12.6        56.1     53.2           3.8
paid         17783      535    12.6        49.8     48.0           3.0
social       15243      329    11.9        46.3     39.3           2.2
```


![Rate of passage at each step of the funnel, by source of the session; the overall conversion is shown next to the name of the source.](figures/ch04-funnel.png)

The contrast is sharp: a session that comes from an **email** turns into an order in **8.7%** of cases, a session that comes from **social media** in **2.2%**, four times less. These conversions carry an uncertainty: for social media, 329 orders out of 15,243 sessions give a confidence interval from 1.9% to 2.4%; for email, from 8.1% to 9.3%: the two intervals are very far apart, so the difference is not noise.

More interesting than the overall gap is the **profile**: visitors from social media stand out less at the first step (11.9% add to the cart, against 17.8% for email) than at the last two: **only 39%** of those who start the checkout complete it (against 71% for email). It is not the same problem: email reaches people who know the shop, while social media bring curious visitors who stop when it is time to take out their card. A conclusion of this kind triggers a **hypothesis** (shipping costs discovered late? a checkout poorly suited to mobile?) to be tested, not a certainty.

> 🧪 **A result that is not there.** You might think that **mobile** converts worse than desktop: it is a common assumption. Here, the three devices convert almost equally: 4.8% on mobile, 4.7% on desktop, 4.8% on tablet (with almost identical step rates). Finding no gap is a result: in these data, **conversion does not vary with the device**; it varies with the source.


> 🧪 **The built-in truth.** The data were made with conversions of 9% for email, 7% for direct, 4% for organic search, 3.5% for referring sites, 3% for paid advertising, and 2% for social media: the funnel recovers them to within a few tenths of a point (referring sites: 3.8% observed for 3.5% built in, an ordinary gap with 6,351 sessions). Only the overall conversion was set by source: sessions without an order behave the same way everywhere, and the gaps between steps follow mechanically. The checkout hypothesis suggested by the profile would therefore be a false trail here: one more reason to test. One limit to keep in mind: the visitors who come through email are almost all **already customers** (15% new visitors, against 55% for the other sources): in a real shop, their good conversion would partly reflect **who they are**, not only the channel.

### 4.4.3 Presenting a cohort table

The matrix of section 4.2 is a working tool; to **present** the result, you have to rework it. A few simple rules make it readable in ten seconds.

1. **A rectangle rather than a triangle.** Show only the cohorts and ages **observed for all**: here, eight cohorts (from 2023 to 2024) over five quarters, since the most recent one, that of the last quarter of 2024, has not lived through more. This removes the empty cells, and the right-hand columns that rest on one or two cohorts.
2. **A single color scale, starting at a reasonable value**, and **numbers in the cells**: the color gives the overall impression, the number lets the reader check.
3. **The size next to each cohort**: readers must be able to judge whether a cell rests on 40 customers or on 400.
4. **A row of averages**, which sums up what the matrix has to say.
5. **The sign-up column set apart**: the entry quarter is partial, so say so.
6. **A title that says what is measured** ("customers who ordered, in % of the cohort"), not "retention matrix".


![Presentable version of the retention matrix: eight cohorts signed up from 2023 to 2024, five quarters each, with the sizes and the average by quarter.](figures/ch04-cohorts-presentable.png)

### 4.4.4 What to write under the table

A table alone is a riddle; **the few sentences that go with it** are the analysis. They say what you see, what it means, and what it does not let you say. For the matrix above:

> *Over eight cohorts of 2023 and 2024 (149 to 188 customers each), the share of customers who order each quarter settles between 35 and 38% from the quarter after sign-up, and does not fall over the three quarters that follow. The sign-up quarter (27%) is partial. The gaps between cells, of the order of ten points, stay within the statistical noise expected for cohorts of 150 to 190 customers, and the fourth-quarter peak comes from the holiday season, not from an age effect. This table does not say why customers stay so active: it cannot separate the quality of the offer from the kind of customers recruited.*

These sentences follow a grammar you can reuse: **the fact** (with its numbers and sizes), **the reading** (what it means, once the known artifacts are set aside: partial quarter, season), **the limit** (what cannot be concluded). Note that the limit is the most important part: it is what keeps people from taking an observed correlation for an explanation.

Three presentation mistakes come up often: showing the **full triangle** without warning that the right-hand cells rest on few cohorts; presenting an **average of cohorts of different ages** as an overall retention rate; and concluding that there is a **trend** from cohorts of 40 people.

> ✅ **Key takeaways.** A **funnel** is read through counts, step rates, and **comparisons** (source, device, period): the losses that matter are those of customers who wanted to buy. A **cohort matrix** is presented as an observed rectangle, with sizes, averages, and three parts of text (the fact, the reading, the limit). In both cases, show the **uncertainty** and say what the table does not prove.

> 📒 **Practice.** Workbook, chapter 4: application 4.8, exercises 4.11 and 4.12.


## Chapter 4 summary

You can now:

- **tell apart** a segmentation ("who are they?", a snapshot on one date) and a cohort analysis ("what becomes of them?", a film), and choose the tool that fits the owner's question;
- **build** segments **from business rules** (readable, stable), then **with k-means**: variables chosen, transformed, and **standardized**, one iteration computed by hand, k chosen with the elbow, the silhouette, and your capacity to act, segments **named** to suggest the action;
- **put** a segmentation **to the test**: **stability** (resampling), **predictive power** on an outside criterion (the following half-year), and know that it **ages** (22.5% of customers change segment in six months);
- **build** an honest cohort matrix (only customers whose entry is known), **read** it in three directions (rows, columns, diagonals), **separate age, period, and cohort**, and avoid the pitfalls of **small counts** and **cut-off observation**;
- **measure** retention in number of customers, in revenue, and cumulatively, and compare new customers **with equal observation time** and between groups made up in the same way;
- (optionally) **score** customers with **RFM** and check the segments; estimate a **customer lifetime value** with the formula and with cohorts, stating the denominator, horizon, margin, and discounting; talk about **churn** as a probability that depends on the customer's silence and rhythm;
- (optionally) **read a funnel** (through counts, step rates, and comparisons) and **present** a cohort table (observed rectangle, sizes, averages, and three parts of text: the fact, the reading, the limit).

The following table sums up **what we measured** on the shop's data, with the built-in truth when it is known.

| Question | Measured result | What to remember |
|---|---|---|
| Regular customers (rule: ≥ 3 orders in 12 months) | 29% of customers, 74% of the year's revenue | the stakes are concentrated |
| K-means segmentation | 4 segments, silhouette 0.276; stability 0.91 to 0.99 | useful groups, but not separate islands |
| Prediction for the following half-year | 83% of steady buyers order again, 44 to 49% for the others | the segmentation predicts an outside criterion |
| "Deal hunters" label | 15.9% of their orders in the second half with a code, against 12.5 to 14.1% elsewhere | a name must be tested: it was a small-numbers effect |
| Segmenting without standardizing | agreement of only 0.35 with the correct version | the scale of the variables decides the result |
| Cohort retention | 36% of customers active per quarter, with no erosion with age | built-in truth: no disengagement |
| Period effect | 41–43% every fourth quarter, 32–34% otherwise (2024 and 2025) | the season, not a cohort effect |
| Right-hand column of the matrix (age 11) | 44%, but a single cohort, observed in Q4 | never read columns with a single cohort |
| Monthly cohorts | 42 to 66 customers; interval from 9% to 28% for a rate of 16% | group rather than read noise |
| New customers who come back within 180 days | 70% (2023), 62% (2024), 56% (2025); but 70, 69, and 68% among those who buy in the year they sign up | the fall came from the makeup of the groups |
| RFM | champions: 25% of customers, 55% of revenue, 90% order again; "at risk": 78% | the two ends are ordered as announced, the name "at risk" is misleading |
| Customer lifetime value | \$578 (without discounting) or \$437 (8%) per active customer; about \$69 of margin in the first year per registered customer | the denominator changes everything |
| Churn | 18.7% silent over one year; 36% back within six months after more than a year of silence | silence is not a departure |
| Website funnel | conversion 4.8%; email 8.7%, social media 2.2%; no gap by device | the source matters, the device does not |

The thread running through the chapter fits in one sentence: **a group is useful only if it changes a decision, and a table of groups is honest only if you say what it rests on**. A segmentation without a check is a pretty picture; a cohort matrix without sizes is a rumor; a retention figure without equal observation time is an artifact.

> ⚠️ **An honest reminder.** The customers, their orders, and their sessions are **simulated**. In particular, customer behavior does not change with age in these data (no disengagement was built in): do not look for a shop's "true" retention rate in these numbers. It is the **methods**, and their pitfalls, that apply to real data.

Chapter 5 moves from a view by customer to a view by **period**: **time series**, that is, how sales change over time, their trend and their seasonality, which we have already come across (the fourth-quarter effect) without measuring them.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.8 (rules and k-means, stability, cohorts, RFM, customer lifetime value, repurchase, funnel) and exercises 4.1 to 4.12.


---

# Chapter 5: Time Series and Trend Analysis

> "A rising curve is good news only if you know how much it would have risen without the season."

The owner comes in with two questions that look alike and have nothing in common. The first: "**Are my sales really growing, beyond the season?**" Every year, December is the best month and February the worst, so comparing the current month with the previous one teaches almost nothing. The second: "**How much are we going to sell next December?**" The owner has to order products, plan staff, and negotiate storage space: for all that, a number is needed, and above all an idea of **how far off that number can be**.

Both questions belong to the analysis of **time series**, that is, measurements repeated at regular intervals: the revenue of each day, each week, each month. What makes them special is that **order matters**: we cannot shuffle the rows as we would with customers, because neighboring values look alike (a Monday looks like the previous Monday, a December like the December before) and because the future resembles the past only in certain ways.

## The path through this chapter

- **5.1 Trends and seasonality**: we learn to **decompose** a series into a trend (where are we going?), a season (what repeats), and a residual (what is left), to compare honestly with the same period last year, to compute seasonal indices by hand, to take the calendar into account, and to spot breaks and incidents before they distort the analysis.
- **5.2 Moving averages and simple forecasts**: we smooth a series, build baseline forecasts (naive, seasonal, exponential smoothing), and above all learn to **evaluate them honestly**, on data the model has not seen, with error measures whose flaws we know.
- **5.3 ➕ Seasonality and forecasting for planning**: regression with indicator variables, the seasonal ARIMA model (in one page), forecasting by channel and for the total, the effect of the horizon, "with or without a promotion" scenarios, and turning a forecast into decisions about stock and staff.
- **Chapter summary**: what we answer the owner, with the numbers.

> 🧭 **Core path.** Sections 5.1 and 5.2 are enough to answer the first question and to produce a forecast you can defend. Section 5.3 (optional) deals with planning.

## The chapter's data

> 📦 **The data.** The chapter's series is `daily_activity.csv`: **1,096 days** (from January 1, 2023 to December 31, 2025) with the number of orders and the shop's **revenue with tax** (prices include sales tax, as everywhere in this series; the Shop, Website, and Social channels are added together), the temperature, the rain, a promotion indicator, and the day's advertising spend. A variant, `daily_incidents.csv`, contains the same days with **injected incidents** (a website outage, an entry error, a duplicated day…): we use it in 5.1.8. The data are **simulated** and the **built-in truth** is known: demand grows by 6% a year, the season follows a fixed monthly profile, Saturday sells more than Sunday, a promotion increases orders by 18%, and prices went up by 3% on January 1, 2025. We will reveal it as the chapter goes along, to measure what the analysis recovers and what it misses.


Before any calculation, **let us look at the series**. The three years of monthly revenue, overlaid, already tell most of the story.

![Monthly revenue of the three years, overlaid: the season repeats from one year to the next, and each year stands, overall, higher than the one before.](figures/ch05-years.png)

Annual revenue goes from \$1,138,932 in 2023 to \$1,189,461 in 2024 (**+4.4%**), then to \$1,324,764 in 2025 (**+11.4%**). But the year is made of twelve very unequal months, and the growth visible to the eye in the figure mixes three things: an underlying **trend**, a **season** that comes back every year, and **noise**. Untangling these three components is the whole purpose of the next section.

> ⚠️ **A pitfall to start with.** Two numbers look like an answer: "+11.4% in 2025" and "December: +19.4% compared with November" (in 2024). The first compares periods **of the same kind** (two full years); the second compares two months that the season alone is enough to set apart. Knowing which one is information and which one is an artifact of the calendar is the central skill of this chapter.


## 5.1 Trends and seasonality

The owner's first question asks us to **separate** what rises from what comes back. This section gives the tools to do it: a decomposition into components, an honest comparison with the previous year, seasonal indices that you can compute by hand, a way to account for the calendar, and good habits for dealing with breaks and incidents. Everything is done on the shop's revenue with tax.

### 5.1.1 Three components

A time series $y_t$ (the revenue of month $t$) can be read as the combination of three ingredients.

- The **trend** $T_t$: the underlying level, which changes slowly (the customer base grows, prices rise). This is what the owner calls "really growing".
- The **season** $S_t$: a pattern that **repeats at a fixed interval**, here every year (strong December, weak February) and every week (strong Saturday, weak Sunday).
- The **residual** $R_t$: everything else, that is, chance (the number of customers who walk through the door on a given Tuesday) and one-off events.

There are two ways to put them together. In the **additive model**, $y_t=T_t+S_t+R_t$: the season adds or removes a constant number **of dollars** ("December adds \$60,000"). In the **multiplicative model**, $y_t=T_t\times S_t\times R_t$: the season multiplies the level by a **coefficient** ("December is worth 1.58 times an average month"). The choice depends on the shape of the series: if the size of the swings **grows with the level**, the multiplicative model is the right one (we check this in 5.1.5).

> 💡 **Intuition.** Think of a kitchen thermometer in an oven whose temperature you are raising: the trend is the set temperature, the season is the rise and fall of each heating cycle, the residual is the trembling of the needle. You do not judge the setting by looking at the needle at one instant.

To **see** the trend, we replace each month with the average of the twelve months around it: over a full year, the season cancels out (each calendar month appears once), and what remains is the underlying level. This is the **centered moving average**, which we study in detail in 5.2.1.

![Monthly revenue (blue) and its trend (orange), computed with a moving average centered over twelve months. The gap between the two curves is the season and the residual.](figures/ch05-components.png)


The trend is smooth and rising: from July 2023 to June 2025, it goes from \$95,281 to \$109,291 a month. The centered moving average cannot be computed at either end (it needs six months before and after), which is a first pitfall that we will meet again (5.1.9).

### 5.1.2 Choosing the time step: day, week, or month

The same series exists at several **time steps**: 1,096 points by day, about 157 by week, 36 by month. The choice is not neutral.

- **By day**, the series is dominated by the **calendar** (Saturday sells more than Monday) and by chance: we mostly see noise and a jagged weekly pattern.
- **By week**, the jagged pattern disappears (each week contains each weekday once); what remains is the yearly season and the noise.
- **By month**, the series is readable, but it has only 36 points, and its months have **unequal lengths** (28 to 31 days) and unequal compositions (four or five Saturdays).


![The same revenue from September to December 2025, by day, by week, and by month.](figures/ch05-time-steps.png)

One example is enough to make us wary of raw months. February 2025 sold \$72,642 and January \$89,179: February is **18.5%** lower. But January has 31 days and February 28: **per day**, February sells \$2,594 against \$2,877 in January, which is only **9.8%** less. Nearly half of the apparent gap comes simply from the length of the month.

> 🧭 **In practice.** Choose the time step according to **the decision**. Weekly replenishment is managed by the week; an annual budget by the month. Always keep the series at the finest step: you can always aggregate, you can never disaggregate. And do not aggregate percentages (5.1.9): **add up** the amounts, then compute the percentage.

### 5.1.3 Comparing with the same period last year

The season makes it pointless to compare a month with the one before: December always beats November. The honest comparison sets a month against **the same month of the previous year**, when the season is the same: this is the **year-over-year change**.

$$\text{year-over-year change}_t=\frac{y_t}{y_{t-12}}-1.$$

It removes the season, but it stays **noisy** when it is computed month by month. We can see it in 2025: the monthly changes range from -1.2% to 18.5%, with a standard deviation of 6.2 percentage points, while the year as a whole grows by 11.4%. One isolated month that is "down 1%" does not disprove a growth of 11%.


To smooth out the noise without losing the comparison with last year, we use the **rolling twelve-month growth**: we add up the **last twelve months** and compare them with the sum of the twelve months one year earlier. This measure always covers a full year, and therefore the whole season. Its values tell the story of an acceleration: 4.4% at the end of 2024, 5.1% at the end of March 2025, 5.0% at the end of June, 7.4% at the end of September, and 11.4% at the end of 2025. Growth is therefore not spread evenly: compared with the same half of 2024, the first half of 2025 gains 7.7% and the second 14.3%. Keep in mind, however, that this measure **lags**: a rise that happened in January enters it only month after month, and counts in full only after a year.

> ⚠️ **Pitfall: comparing consecutive months.** From December 2024 to January 2025, revenue "collapses" by **43.3%**. Nobody will conclude that it is a disaster: January always comes right after December. Comparing two neighboring months of a seasonal series measures the season, not the trend. When you really must compare a month with the previous one, do it on the **deseasonalized** series (5.1.4 and 5.1.5).

### 5.1.4 Seasonal indices, computed by hand

A **seasonal index** tells how far a month departs from an average month **because of the season alone**. The classical method has three steps, which we first go through on **quarters** (twelve numbers, easy to handle by hand), then apply to months.

1. **Isolate the trend**: a moving average centered over a full cycle. With quarters, a cycle has four periods; for the average to be centered on one precise quarter, we take 0.5 times the oldest quarter, the three middle ones in full, and 0.5 times the most recent, all divided by 4.
2. **Ratio to the trend**: we divide the observed value by this average; a ratio of 1.3 means "30% above the underlying level".
3. **Average by position**: we average the ratios of the same quarter over the years, then **normalize** so that the mean of the indices is 1.


Here are steps 1 and 2, on the eight quarters for which the centered average exists (the first two and the last two quarters of the series have none).

```text
quarter revenue ($ thousand) trend ($ thousand) ratio
Q3 2023                267.0              286.9 0.930
Q4 2023                381.7              290.9 1.312
Q1 2024                226.0              293.9 0.769
Q2 2024                296.4              296.2 1.001
Q3 2024                276.4              300.6 0.920
Q4 2024                390.7              305.6 1.279
Q1 2025                251.6              312.1 0.806
Q2 2025                310.8              324.1 0.959
```

The ratios of the same quarter look alike from one year to the next: the fourth quarter is around 1.3 (1.295 on average), the first around 0.8 (0.787). We average by quarter, then we **normalize**: the four averages add up to 3.988, when they should add up to 4; so we divide each average by 3.988 / 4. The quarterly indices are:

| Quarter | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| Seasonal index | 0.790 | 0.983 | 0.928 | 1.299 |

The fourth quarter therefore sells about **30% more** than an average quarter, the first about **21% less**. For **months**, the method is the same, with an average centered over twelve months (in fact two twelve-month averages shifted by one month, so that the center falls on one precise month): we obtain twelve indices whose mean is 1.

```python
idx = O.seasonal_indices(m)      # ratio to the centered moving average, averaged by month, normalized
print(idx.round(3).to_dict())
```
<!--output-->
```text
{1: 0.821, 2: 0.677, 3: 0.87, 4: 0.906, 5: 1.032, 6: 1.014, 7: 0.945, 8: 0.819, 9: 1.015, 10: 1.036, 11: 1.281, 12: 1.583}
```


![Monthly seasonal indices of revenue: average month = 1.](figures/ch05-indices.png)

December is worth 1.583 times an average month, November 1.281, February only 0.677; the twelve indices add up to 12.000. To **deseasonalize** a series is to divide each month by its index: we obtain what the month "would have sold" had it been an average month, and the months can at last be compared with one another.

> 📐 **Why normalize?** A seasonal index only has a meaning in **relative** terms: if all the indices were multiplied by 2, the season would not change, but the deseasonalized series would be divided by 2 and its trend would be off by an arbitrary factor. Normalizing (mean 1) sets the scale: the deseasonalized series keeps **roughly the same average level** as the original series.

### 5.1.5 Decomposing: additive or multiplicative, `seasonal_decompose` and STL

Two tools of `statsmodels` do this calculation, and much more, in one line: `seasonal_decompose` (the hand method of the previous section) and **STL** (*Seasonal-Trend decomposition using Loess*), which is more flexible.

```python
from statsmodels.tsa.seasonal import seasonal_decompose, STL
dm = seasonal_decompose(m, model="multiplicative", period=12)   # observed = trend × season × residual
st = STL(np.log(m), period=12, robust=True).fit()               # same idea on the logarithm (sum = product)
stl_jan = np.exp(st.seasonal[st.seasonal.index.month == 1]).round(3).values
print("January, classical index:", round(dm.seasonal.iloc[0], 3), "| STL indices of the three Januaries:", stl_jan)
```
<!--output-->
```text
January, classical index: 0.821 | STL indices of the three Januaries: [0.735 0.8   0.871]
```


The two tools tell of the same season, with an instructive nuance. `seasonal_decompose` imposes a **single profile** on the whole period: January is worth 0.821, exactly the index found in 5.1.4. STL, more flexible, lets the profile **change slowly**: its January index is 0.735 in 2023, 0.800 in 2024, and 0.871 in 2025. A single profile cannot show a January that gains weight from one year to the next; but with only three years, the data do not say whether the season is really changing or whether this is noise (here, the built-in truth has a fixed profile: it is noise). With `robust=True`, STL is also little disturbed by an exceptional month.

![Multiplicative decomposition of monthly revenue: observed, trend, season, and residual.](figures/ch05-decomposition.png)

**Additive or multiplicative?** Let us look at the gap between December and February, each year. The December/February **ratio** is almost constant: 2.50 in 2023, 2.46 in 2024, 2.53 in 2025. The **difference** in dollars is not: \$94,306 in 2023, \$93,366 in 2024, \$111,202 in 2025, which is 18% more in two years, much like annual revenue (+16%). The season behaves like a **coefficient** applied to a rising level: this is the sign of a **multiplicative** model (a clue rather than a proof, with three years). In practice, when in doubt, take the logarithm of the series: a multiplicative model becomes additive, and all the additive tools can be used again.

The **residual** of the decomposition is an index around 1: it ranges from 0.941 to 1.052, with a standard deviation of 3.0% (the lowest value is that of January 2024, the month when the series strays furthest from "trend × season"). A residual that still had some structure (a run of consecutive months all on the same side of 1, for example) would tell us that the decomposition has missed something, such as a **break**.

### 5.1.6 Is the trend really rising?

The trend extracted by the decomposition is a series; we can ask it a question in numbers: **by how much does it grow per year, and can we tell this growth apart from chance?** We deseasonalize the series, then fit a straight line to the **logarithm**: the slope of a line fitted to a logarithm is a **growth rate** (a slope of 0.06 means about +6% a year).

```python
deseas = m / idx.reindex(m.index.month).values               # deseasonalized series
t = np.arange(len(m)) / 12                                   # time in years
reg = sm.OLS(np.log(deseas.values), sm.add_constant(t)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
growth, interval = (np.exp(reg.params[1]) - 1) * 100, (np.exp(reg.conf_int()[1]) - 1) * 100
print("annual growth:", round(growth, 1), "%; 95% interval:", np.round(interval, 1))
```
<!--output-->
```text
annual growth: 8.2 %; 95% interval: [ 6.4 10. ]
```


The estimated growth is **8.2% a year**, with a 95% interval of 6.4% to 10.0%. Zero is far from the interval (if the trend were zero, a slope this far from zero would appear less than once in a thousand times): **yes, sales are really growing, beyond the season**.

Two points of method call for caution. First, the errors of a time series are **correlated** from one month to the next; an ordinary regression, which assumes independent errors, would generally announce an interval that is **too narrow**. The option `cov_type="HAC"` (errors robust to autocorrelation) takes this into account, approximately with only 36 points. Second, the straight line assumes **steady** growth. Yet we know that 2025 is different (prices, see 5.1.8). Let us add to the regression a **jump** in level in January 2025: the trend is then **6.5% a year** (interval 3.6% to 9.6%) and the jump **3.5%** (interval -0.8% to 8.0%). The intervals are wide, because three years provide only 36 points, and that of the jump contains zero: these data alone are not enough to establish it, and it is the catalog (5.1.8) that proves it. Still, both estimates are close to what the **built-in truth** says: demand growing by **6% a year** and catalog prices raised by **3%** on January 1, 2025.

> 🧪 **Remark.** The +8.2% trend of the first regression is a **mixture**: underlying growth (6%) and a one-off price rise (3%) spread over the whole series. It describes the past well, and predicts the future badly: if prices stop rising, growth will be closer to 6% than to 8.2%. An estimated trend is never a law; it is a **summary of the past** whose ingredients you must know.

### 5.1.7 The calendar: weekdays, unequal months

By day, the calendar dominates everything. We measure it with a **weekday index**, obtained in the same spirit as the monthly indices: the average revenue of each weekday, divided by the overall average.

```python
dow = j["revenue"].groupby(j.index.dayofweek).mean()
print((dow / dow.mean()).round(3).to_dict())          # 0 = Monday ... 6 = Sunday
```
<!--output-->
```text
{0: 0.972, 1: 0.882, 2: 0.93, 3: 0.994, 4: 1.174, 5: 1.39, 6: 0.657}
```


![Weekday index of daily revenue: Saturday is the strong day, Sunday the weak one.](figures/ch05-weekdays.png)

Saturday sells 1.390 times an average day, Sunday 0.657: Saturday sells **2.1 times as much** as Sunday. This weekly pattern is almost as marked as the yearly season (December sells 2.3 times as much as February), and it comes back every week: this is why we never compare "yesterday" with "the day before yesterday".

By month, the calendar acts more discreetly: a month with five Saturdays instead of four is mechanically a little stronger. By weighting each day by its index, we obtain a **monthly calendar factor** (an average per day: it describes the composition of the month, not its length). Over our 36 months, it varies from 0.984 to 1.019, a gap of **3.5%** between the best-endowed and the worst-endowed month. The effect is modest, but it is enough to produce changes of a few percent from one month to the next. For a fine analysis, we **correct** the month by dividing it by this factor; for a rough one, it is enough to know that it exists and to compare **full months** with full months.

> 🧭 **In practice.** For shops open every day, "working days" do not matter; for a company that closes on weekends, we would compare **months with the same number of working days**. Moving holidays (Easter) and school vacations are other calendar effects of the same type: we handle them with indicator variables (5.3.1).

### 5.1.8 Breaks and incidents

A real series is not a pretty curve: it contains **breaks** (a lasting change of level) and **incidents** (an exceptional day). Both distort a decomposition; we deal with them **first**.

#### A break: the 2025 catalog prices

If sales move from one level to another on January 1, we look for **what changed on that day**. Here, it is the price: let us compare the catalog price of each product in 2025 and in 2024.


For the 120 products sold in both years, the ratio of the 2025 price to the 2024 price is **1.030** at the median (minimum 1.030, maximum 1.031): a **uniform rise of 3%**. The average price per line shows +3.7% (from \$36.51 to \$37.85) because the mix of products sold changes too; comparing product by product isolates the price effect. The consequence for the analysis: part of the 2025 growth is **not** demand. We separate it by **modeling the break** (as in 5.1.6) or by expressing the series in volumes (quantities) rather than in dollars.

#### Incidents: finding what stands out from the noise

The variant `daily_incidents.csv` contains abnormal days, without the file saying so. We look for them in two stages. First, the **exact checks**: a day that is present twice is found with a simple duplicate test on the date.

```python
ji = O.days(incidents=True)
print("duplicated dates:", ji.index[ji.index.duplicated()].strftime("%Y-%m-%d").tolist())
```
<!--output-->
```text
duplicated dates: ['2025-10-20']
```

Next, the **statistical** incidents: we fit a simple model of the day's revenue (weekday, month, promotion, trend), robust to extreme values, and we flag the days whose **residual** is very large. To compare gaps, we convert them to a **robust z-score**: the gap divided by its usual spread, measured with the **MAD** (median absolute deviation), which is not inflated by the incidents themselves.

```python
z = O.robust_residuals(ji)      # robust z-score of each day (model: weekday, month, promotion, trend)
flagged = z[z.abs() > 3.5]
print(len(flagged), "days flagged:")
print(flagged.round(1).to_string(header=False))
```
<!--output-->
```text
8 days flagged:
2023-02-12     3.8
2023-06-26    -3.6
2024-08-19    -4.2
2025-02-02    -3.5
2025-03-13    -6.2
2025-03-14    -3.7
2025-04-28    -4.0
2025-09-09    10.4
```


![Robust z-score of each day. The orange points are flagged at the threshold of 3.5; the red circles are the incidents that were really injected.](figures/ch05-incidents.png)

At the threshold of 3.5, 8 days are flagged, of which 4 are real statistical incidents and 4 are false alarms; if we lower the threshold to 3, 18 days are flagged, of which 7 are real incidents and 11 are false alarms. **Let us open the built-in truth**: it contains 8 incident days (a three-day website outage, a large \$4,200 order from a business, an entry error that multiplies one day's revenue by ten, two days of exceptional shop closure, and the duplicated day). The duplicate is found by the exact check; of the 7 statistical incidents, the rule finds **4** at the threshold of 3.5 and **7** at the threshold of 3, at the price of false alarms.

The lesson is the one of every detector: **you can only detect what stands out from the noise**. A day's revenue fluctuates by about ±24% without any incident (this is the model's reference spread, derived from the MAD); an outage that removes 55% of a day's sales does not always rise above this level. Very marked incidents (the ×10 error) are found by every threshold; modest ones can be told apart from chance only at the price of false alarms. The threshold is chosen according to the **cost** of a mistake: letting an incident through, or checking a normal day for nothing.

What should you do with an incident, once it is found? There are three treatments, from the most to the least cautious.

- **Flag it** and keep the value (a real incident is part of the story: a real outage did cost sales).
- **Correct it** when it is an **entry error**: replace the value with its expected value, or with the right value found at the source. The September error takes the month from \$113,453 to \$141,337, that is, **1.25 times** the right value: left as it is, it would distort the trend and the forecast for the end of the year.
- **Exclude it** from the fitting of a model while keeping it in the data, when it is not representative of the future (an exceptional order).

> ⚠️ **Pitfall.** Silently deleting the days that "get in the way" is the best way to obtain forecasts that are too good to be true. Every treatment is **documented** (chapter 4 of Volume II): which date, which rule, what effect on the total.

### 5.1.9 Five classic pitfalls

1. **Comparing consecutive months of a seasonal series** (5.1.3): this measures the season, not the trend.
2. **Averaging percentages.** Revenue growth from 2024 to 2025 is **11.4%** overall; by channel, it is 0.5% for the Shop, 13.4% for Social, and 22.9% for the Website. The simple average of these three percentages is 12.3%, which is **not** the overall rate: the channels have different weights. Add up the amounts, then compute the percentage.
3. **Forgetting the edges of the series.** A moving average centered over twelve months loses six months at the start and six at the end: out of 36 months, the trend covers only 24. A decomposition that "invents" the trend at the ends goes wrong exactly where we want to forecast.
4. **Concluding from too few cycles.** Three years give only three values per calendar month, and only two ratios to the trend (the edges are lost), to estimate each seasonal index: one exceptional month weighs a lot. You must say so through the intervals (5.1.6), and not overinterpret.
5. **Smoothing before testing or forecasting.** A moving average creates a **false regularity**: its neighboring values share data, so they are highly correlated. Computing a standard deviation or a correlation on a smoothed series gives an illusory precision. We smooth to **look**, not to estimate.


> ✅ **Key takeaways.**
> - A time series can be decomposed into **trend, season, and residual**; the model is **multiplicative** when the size of the season grows with the level.
> - We compare with the **same period last year** (year-over-year change) or, to smooth out the noise, with the **rolling twelve-month growth**; never two consecutive months of a seasonal series.
> - A **seasonal index** is the average ratio to the trend, normalized to equal 1 on average; to **deseasonalize** is to divide by it.
> - The trend is measured by the slope of a straight line fitted to the **logarithm** of the deseasonalized series, with errors **robust to autocorrelation**, and it is read with its interval.
> - The **calendar** (weekdays, length of the months) is a strong short-term effect; **breaks** and **incidents** are dealt with before decomposing, and the treatment is documented.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.4 and exercises 5.1 to 5.6.


## 5.2 Moving averages and simple forecasts

The owner's second question, "how much are we going to sell next December?", asks us to **forecast**. We start with the basic tool of all smoothing, the moving average, then build deliberately **simple** forecasts, and spend most of the section on what separates an analyst from a fortune-teller: **evaluating** a forecast honestly, on data the method has not seen, and saying how far off it can be.

### 5.2.1 Moving averages: smoothing in order to look

A **moving average** replaces each value with the average of its neighbors. Three versions are enough.

- The **simple moving average** ("trailing window") averages the last $w$ days, today included. It uses only the past: it is the version for **real-time monitoring**.
- The **centered moving average** averages the values around the day (for example three days before and three after). It follows the curve better, but it uses the future: it is the version for **looking back** (the one that extracts the trend in 5.1).
- The **exponential moving average** gives a weight that **decreases** with age: yesterday's value counts more than last month's. It is written recursively, $s_t=\alpha\,y_t+(1-\alpha)\,s_{t-1}$, with a parameter $\alpha$ between 0 and 1: the larger $\alpha$ is, the faster the curve reacts.

An example by hand, with $\alpha=0.5$ and three values 100, 110, and 90: we set $s_1=100$; then $s_2=0.5\times110+0.5\times100=105$; then $s_3=0.5\times90+0.5\times105=97.5$. The last smoothed value (97.5) takes all three points into account, with weights 0.5, 0.25, and 0.25 going back in time.


In pandas, each one takes a single line. (By default, `ewm` corrects the weights of the very first values; the option `adjust=False` applies exactly the formula above. After a few weeks, the two are indistinguishable.)

```python
d = j.loc["2025-09-01":"2025-12-31", "revenue"]      # daily revenue, September to December 2025
ma7 = d.rolling(7).mean()                            # simple 7-day moving average (trailing)
ma7c = d.rolling(7, center=True).mean()              # the same, centered
ewm = d.ewm(alpha=0.15).mean()                       # exponential average
```

![Daily revenue (gray) and three ways of smoothing it. The 7-day window erases the weekly pattern; the 28-day one is smoother but lags; the exponential average reacts quickly without forgetting the past.](figures/ch05-moving-averages.png)

The choice of window is a **compromise** between smoothness and lag. A window of $w$ days lags by $(w-1)/2$ days on average: 3 days for 7 days, about 14 days for 28 days (the figure shows it: the violet curve has not yet risen when December revenue is already strong). A window of **seven days** is the natural choice for daily revenue: it contains each weekday exactly once, so the weekly pattern disappears. For the exponential average, the "average age" of the data used is $(1-\alpha)/\alpha$: about 5.7 days for $\alpha=0.15$.

> ⚠️ **Pitfall: a smoothed series is no longer a series of observations.** Each value of a 7-day moving average shares six days with its neighbor: the standard deviation falls from \$1,570 (day) to \$978 (7-day average), and the correlation between two consecutive values goes from 0.32 to 0.98. This regularity is **manufactured by the smoothing**: computing a standard deviation, a correlation, or a test on a smoothed series gives an illusory precision. We smooth to **look**, and estimate on the raw data.

### 5.2.2 Baseline forecasts

To forecast is to choose a **model of the past** and extend it. Before using anything sophisticated, we build methods so simple that they can be explained in one sentence, and we make their error the **bar to clear**. A more complex method is justified only if it clearly beats the simplest of these baselines.

The protocol is that of a real forecast: we look **only at 2023 and 2024** (24 months), we forecast the twelve months of 2025, then we compare with what really happened. Six methods:

1. **Naive**: every month to come equals the last known month (December 2024). It ignores the season.
2. **Seasonal naive**: each month to come equals the same month of last year.
3. **Seasonal naive × growth**: the same month of last year, multiplied by the growth of the latest year (the ratio of the last twelve months to the twelve before).
4. **Mean of the last twelve months**: a flat value, the average of 2024.
5. **Linear trend × seasonal indices**: we deseasonalize the training series with the indices of 5.1.4 (computed on the training months only), fit a straight line, extend it, and multiply by the indices again.
6. **Holt-Winters exponential smoothing**: a model that updates a level, a slope, and seasonal coefficients every month, with weights that decrease with age (multiplicative version, with `statsmodels`).

```python
F, train, test = O.monthly_forecasts(m)         # training: 2023-2024; test: 2025; six methods
tab = O.error_table(F, train, test)             # MAE, RMSE, MAPE, MASE, and bias of each method
print(tab.round(1).to_string())
```
<!--output-->
```text
                                MAE     RMSE  MAPE %  MASE  bias %
method                                                            
naive (last month)          51330.5  54712.6    52.8  11.2    42.5
seasonal naive              11487.8  13381.1    10.2   2.5   -10.2
seasonal naive × growth      8148.3   9662.2     7.2   1.8    -6.2
mean of the last 12 months  20528.8  30337.0    16.7   4.5   -10.2
linear trend × indices       7792.3   8990.7     7.0   1.7    -6.2
Holt-Winters                 8019.8   9184.9     7.1   1.7    -6.3
```


(The measures MAE, RMSE, MAPE, and MASE are defined in 5.2.3; for now, read the MAPE column, the average error in percent, and the bias, the error on the year's total.)

![The forecasts for 2025 (dashed) against the actual values (thick dark gray line), for three methods.](figures/ch05-forecasts-2025.png)

The lessons can be read in the table and in the figure.

- The **naive** forecast is unusable (MAPE of 52.8%): it takes December, the best month, for the level of the whole following year. Yet it is the forecast of anyone who looks at "the latest number".
- The **mean of the last twelve months** (16.7%) does not know the season. As soon as a series is seasonal, a flat method is almost always beaten.
- The **seasonal naive** forecast (10.2%) is already a good starting point: it knows the season and costs nothing. **It is off** because it assumes that 2025 will be equal to 2024.
- The three methods that add some **growth** do better: 7.2% for the seasonal naive forecast multiplied by past growth (+4.4%), 7.0% for the linear trend with indices, 7.1% for Holt-Winters. These three numbers are **close**: with 24 months of history, sophistication buys almost nothing.

Let us also look at the **bias**: the three methods with growth all underestimate 2025, by about 6% (the linear trend forecasts \$1,242,249 for the year against \$1,324,764 actually achieved). The bias is **systematic**, not random: 2025 grew by 11.4%, far more than the +4.4% observed over the last training year, because prices rose by 3% and because the number of orders grew faster than in 2024 (+7.6% against +5.4%). **No model could know this** having seen only 2023 and 2024; this is what separates an error of method from a change of regime. It is also why every MASE in the table exceeds 1: 2025 moved further away from 2024 than 2024 had from 2023. Here, we therefore compare the MASE values **with one another**.

> 💡 **Intuition.** A simple forecast is a **continuity hypothesis**: "the future will look like the past, apart from the season and the trend". When continuity breaks (a price, a competitor, an outage), all the simple methods go wrong **together**, on the same side. The analyst's role is then to say so, not to keep changing models until the error shrinks.

### 5.2.3 Evaluating a forecast honestly

A table of errors is only worth as much as the protocol that produced it. Three rules.

**Rule 1: split in time, never at random.** For independent customers, a test set can be drawn at random (Volume I, section 1.3). For a time series, shuffling the months amounts to predicting February 2025 while knowing January and March 2025: this is **temporal data leakage**. The training data must come before the test data, and **nothing** that is used to build the forecast (indices, trend, parameters) may have seen the test data.

To measure the leakage, let us recompute the "trend × indices" forecast using all 36 months for the seasonal indices (so with 2025 mixed in) instead of the 24 training months alone.

```python
idx_all = O.seasonal_indices(m)                  # indices computed with 2025 included: CHEATING
idx_train = O.seasonal_indices(train).reindex(train.index.month).values
b = np.polyfit(np.arange(24), (train / idx_train).values, 1)
f_cheat = np.polyval(b, np.arange(24, 36)) * idx_all.reindex(test.index.month).values
honest = tab.loc["linear trend × indices", "MAPE %"]
print("honest MAPE:", round(honest, 1), "% | with leakage:", round(O.mape(test, f_cheat), 1), "%")
```
<!--output-->
```text
honest MAPE: 7.0 % | with leakage: 6.0 %
```


The error falls from 7.0% to 6.0%: the leakage improves the result **artificially** by letting the method see the seasons of 2025. In production, this gain would vanish.

**Rule 2: measure the error with the right ruler.** Here are four common measures, illustrated on three months with actual values $y=(100,\,120,\,80)$ and forecasts $f=(110,\,100,\,90)$: the errors (forecast minus actual) are $(+10,\,-20,\,+10)$, that is, 10, 20, and 10 in absolute value.

| Measure | Formula | Example | What it says |
|--------------------------|------------------------------|----------|------------------------------|
| **MAE** (mean absolute error) | mean of $\lvert y-f\rvert$ | 13.3 | the typical error, **in the unit** of the series (here dollars) |
| **RMSE** (root mean squared error) | $\sqrt{\text{mean of }(y-f)^2}$ | 14.1 | like the MAE, but it **punishes large errors**; always ≥ MAE |
| **MAPE** (mean absolute percentage error) | mean of $\lvert y-f\rvert/\lvert y\rvert$ | 13.1% | a **percentage**, comparable between series |
| **MASE** (mean absolute scaled error) | MAE divided by the error of a seasonal naive forecast on the training data | — | below 1: a smaller error than the baseline's on the training data |


The MAPE is the most widespread measure **and the most misleading**. It explodes when the actual value is small (dividing by a day of low revenue), and it is **asymmetric**: forecasting 150 when the actual value is 100 costs 50%, but forecasting 100 when the actual value is 150 costs only 33% (we divide by the actual value). A method that underestimates is therefore favored. For a daily series, prefer the **MAE**; to compare series of different orders of magnitude, the **MASE** is safer. And whatever the measure, **state it**: "a MAPE of 7%" means nothing without the time step (day? month?) and the horizon.

**Rule 3: compare with the seasonal naive baseline.** An error of 7% looks good or bad depending on what we would have obtained with no effort. Here, the seasonal naive forecast gives 10.2%: any model that does not do clearly better has no reason to exist.

### 5.2.4 Several origins: do not judge on a single test

A single split (the whole of 2025) is a **single draw**: a method can win it by luck. We judge on firmer ground by repeating the exercise at **several origin dates**: we "stand" at a date, forecast the next 28 days with what was known on that day, compare, then move forward by one week. Over 2025, this gives 48 origins.

This time, we forecast the **daily** series at a horizon of 28 days with five methods: the 7-day seasonal naive forecast (last week repeats itself), the mean of the last four same weekdays, the same day last year, the latter multiplied by the ratio of the recent level (last 28 days) to that of the previous year, and Holt-Winters with a weekly season.

```python
y = j["revenue"]
mae_o, tot_o = O.origins(y)                    # 48 weekly origins in 2025, horizon 28 days
print(mae_o.mean().round(0).to_string())       # average daily MAE, in dollars
```
<!--output-->
```text
seasonal naive (7 days)         891.0
mean of last 4 same weekdays    802.0
same day last year              872.0
last year × recent level        897.0
Holt-Winters (7 days)           718.0
```


On the total of the 28 days, here are the mean absolute error, the bias (the mean error), and the standard deviation of the error.

```text
                              MAE per day ($)  abs. error, 28 days (%)  bias, 28 days (%)  std of error (points)
seasonal naive (7 days)                 891.0                     10.4               -3.4                   12.8
mean of last 4 same weekdays            802.0                     11.7               -2.7                   16.0
same day last year                      872.0                      9.8               -9.6                    5.4
last year × recent level                897.0                      7.2                0.2                    9.0
Holt-Winters (7 days)                   718.0                     10.9               -4.4                   12.7
```

![Error on the total of the next 28 days, for each of the 48 origins (the box contains half of the origins; the red line is the median).](figures/ch05-origins.png)

The verdict depends on **what we forecast**. At the scale of the day, the best method is Holt-Winters with an MAE of \$718 a day (against \$891 for the 7-day naive forecast), for an average revenue of \$3,629: the daily error remains at about 20%, which is **huge**, and which no method will reduce by much (5.2.6 shows it). At the scale of the **28-day total**, the best method is "last year × recent level", which is off by 7.2% on average (against 10.9% for Holt-Winters), because **the yearly season matters more than the weekly structure** when we add up a month.

The figure also teaches a second lesson: two methods with the **same average error** do not have the same **spread**. A forecast whose error varies from −20% to +15% depending on the origin is riskier than a forecast that is always off by 8%, even if both have the same average gap.

> ⚠️ **A word of caution.** The 48 origins are not independent: two neighboring origins (seven days apart) share 21 of the 28 days of the forecast period. The effective sample is closer to twelve origins than to 48; a difference of a few tenths of a percentage point between two methods is therefore not established.

### 5.2.5 A forecast interval, not just a number

A forecast without an interval is a promise that nobody can keep. The simplest idea, and often the best, is to use the method's **past errors**: we look at the distribution of the ratio "actual over forecast" at earlier origins, and derive an interval from it.

We apply it to the "last year × recent level" method on the 28-day total. We **calibrate** the interval on the first half of the origins (the first 24 weeks of 2025), then **check** on the second half how often the actual value falls inside. (To be strict, we should leave four weeks between the two halves, because the forecast periods overlap at the boundary.)

```python
r = 1 / (1 + tot_o["last year × recent level"] / 100)        # actual / forecast at each origin
calib, test_o = r.iloc[:24], r.iloc[24:]
low, high = calib.quantile([0.10, 0.90])                     # "80%" interval
print("interval:", round(low, 2), "to", round(high, 2), "× the forecast")
print("coverage on the second half:", round(test_o.between(low, high).mean() * 100), "%")
```
<!--output-->
```text
interval: 0.89 to 1.1 × the forecast
coverage on the second half: 79 %
```


The "80%" interval is 0.89 to 1.10 times the forecast. The **actual coverage** on the next 24 origins is 79%, **close to the 80% we aimed for**: here, the interval holds. But let us not conclude too quickly: the actual value was on average 0.8% below the forecast over the first half, and is 1.9% above it over the second (growth was stronger toward the end of the year), and 24 origins, even independent ones, would estimate a coverage only to within some fifteen percentage points; ours overlap, so it is worse. The rule is therefore twofold: we **check** the coverage in this way, and we **widen** the interval if it is not sufficient, because the future holds regimes that the past has not known.

Exponential smoothing methods and ARIMA models also provide "theoretical" intervals, computed by formula or by simulation and based on the assumption of independent, symmetric errors. They are useful, and the same check is needed.

### 5.2.6 What no method can do: the floor set by chance

Before looking for a better method, let us ask: **what is the best possible error?** Even if we knew the expected revenue of each day perfectly, **chance** (who walks in that day, what they buy) would leave a gap that cannot be reduced. We can measure this floor: we simulate days whose average level we **know** exactly (35.5 orders on average, their number drawn from a Poisson distribution), and for each order we draw an order value at random among the real ones of 2025.

```python
o25 = orders.loc[orders["order_date"] >= "2025-01-01", "order_id"]
lines25 = lines[lines["order_id"].isin(o25)]
order_values = lines25.groupby("order_id")["amount"].sum().values       # one amount per 2025 order
rng = np.random.default_rng(0)
sim = np.array([rng.choice(order_values, rng.poisson(35.5)).sum() for _ in range(5000)])
print("spread of revenue on a day of known level:", round(sim.std() / sim.mean() * 100), "%")
print("floor MAE:", round(np.mean(np.abs(sim - sim.mean()))), "dollars")
```
<!--output-->
```text
spread of revenue on a day of known level: 22 %
floor MAE: 630 dollars
```


A day of known level fluctuates by **22%** around its expected value, which means a mean absolute error that **cannot be reduced** of about **\$630** a day, for an average revenue of \$3,627. Our best daily method (Holt-Winters, \$718 on average over the origins) is **very close to this floor** (less than a hundred dollars away): there is almost nothing to gain from refining it. At the scale of the month (1,000 orders in June 2025), the spread falls to 4.1%, and the floor of the mean absolute error to about **3.2%**. Our monthly forecasts are between 7.0% and 7.2%: the gap to the floor (around 4 percentage points) comes mostly from the **change of regime** of 2025 (higher prices, orders growing faster), which the 24 months of history could not anticipate.

> ✅ **Key takeaways.**
> - A **moving average** smooths in order to look; it lags by $(w-1)/2$ periods and is not suited to statistical estimation.
> - A good forecast starts with **simple baselines** (seasonal naive, seasonal naive × growth); a sophisticated method must **clearly beat** them.
> - We evaluate on data that come **after** the training data, without leakage, with a suitable measure (MAE first; MAPE with caution), and at **several origins** when possible.
> - A forecast is given with an **interval**, checked on origins that were not used to calibrate it.
> - Chance sets a **floor on the error**: by day, about 22%; by month, a few percent. A method that comes close to it is good enough.

> 📒 **Practice.** Workbook, chapter 5: applications 5.5 to 5.7 and exercises 5.7 to 5.10.


## 5.3 ➕ Going further: seasonality and forecasting for planning

> 🧭 **Supplementary section.** It extends 5.1 and 5.2 toward the use the owner makes of a forecast: planning. It presents regression with indicator variables (which can take promotions and calendars into account), the seasonal ARIMA model (in one page), forecasting by channel, the effect of the horizon, scenarios, and the translation of a forecast into stock and staff. Nothing that follows is needed for the rest of the volume.

The methods of 5.2 extend the past without understanding **why** sales vary. Yet the owner knows things about the future: the promotion calendar, the planned weeks of advertising, the public holidays. A forecast made for **planning** must use them, and put an order of magnitude on them.

### 5.3.1 Regression with indicator variables

The idea is that of chapter 3 (linear regression), applied to time: we explain each day's level of sales by a **calendar** (the month, the weekday), by **decisions** (promotion, advertising spend), and by a **trend**. The categorical variables (month, weekday) become **indicator variables**: for each category, a column equal to 1 if the day belongs to it, 0 otherwise. We take the **logarithm** of the explained variable, so that the coefficients can be read as **percentage** effects (a coefficient of 0.17 corresponds to a rise of about 19%: $e^{0.17}-1$).

We explain the **number of orders** rather than revenue: the number of orders is not affected by discounts and price rises, which would blur the effects we want to isolate. For advertising, we use the spend of the **last seven days** (in thousands of dollars), because the effect of one day of advertising spreads over the following days.

```python
dj = j.reset_index()
dj["month"], dj["dow"] = dj["date"].dt.month, dj["date"].dt.dayofweek
dj["t"] = (dj["date"] - dj["date"].min()).dt.days / 365.25
dj["ads7"] = dj["ad_spend"].rolling(7, min_periods=1).sum() / 1000     # spend of the last 7 days, $ thousand
tr5, te5 = dj[dj["date"] < "2025-01-01"], dj[dj["date"] >= "2025-01-01"]
formula = "np.log(order_count) ~ C(month) + C(dow) + promo_active + ads7 + t"
mod = smf.ols(formula, tr5).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
pct = lambda c: (np.exp(mod.params[c]) - 1) * 100
print({c: round(float(pct(c)), 1) for c in ("promo_active", "ads7", "t")})
```
<!--output-->
```text
{'promo_active': 21.7, 'ads7': -0.8, 't': 4.7}
```


![Effects estimated by the regression (blue points, with their 95% interval) and built-in values (red diamonds).](figures/ch05-regression-effects.png)

A **promotion day** increases orders by **21.7%** (interval 14.8% to 29.0%). The **built-in truth** is +18%: it falls inside the interval, and the analysis has recovered the order of magnitude. The **trend** is estimated at 4.7% a year (interval 2.2% to 7.3%) for a built-in 6%: same finding. For **advertising**, the estimate is -0.8% per thousand dollars spent over seven days, with an interval of -6.4% to 5.2%: **zero is well inside the interval**. The built-in truth is an effect of +1.5%, which does exist; the analysis cannot tell it apart from chance with two years of daily data, because an effect of 1.5% is drowned in the variations of the number of orders from one day to the next (about ±21%). This is not proof that advertising is ineffective: it is a lack of **power** (section 2.5), and only a deliberate experiment (testing advertising in some weeks only) could settle the matter.

The regression can also be used to **forecast**, provided the variables are known in advance: the calendar is known, the promotion program is decided, the advertising is planned. Let us forecast the orders of 2025 with the model fitted on 2023-2024, then convert them into revenue with the **average order value** of the training period.

```python
pred = np.exp(mod.predict(te5)) * np.exp(mod.mse_resid / 2)      # correction for undoing the logarithm
actual = te5.set_index("date")["order_count"]
by_month = pd.DataFrame({"actual": actual, "forecast": pred.values}).resample("MS").sum()
bias = (by_month["forecast"].sum() / by_month["actual"].sum() - 1) * 100
print("monthly MAPE on orders:", round(O.mape(by_month["actual"], by_month["forecast"]), 1), "% | bias:", round(bias, 1), "%")
```
<!--output-->
```text
monthly MAPE on orders: 4.4 % | bias: -2.9 %
```


On **orders**, the monthly error is 4.4% (bias of -2.9%), better than that of all the simple methods of 5.2 on revenue. The two are not quite comparable: here the regression benefits from **knowing the promotion calendar and the advertising spend of 2025**, and it is not affected by the price effect. If we convert to dollars with the average order value of 2023-2024 (\$99.3, while it is \$102.3 in 2025), the error on revenue is 6.6% (bias of -5.8%): the price rise of 2025, which the model has not seen, brings the error back to the level of the simple methods of 5.2 (7.0% for the best).

> 💡 **Intuition.** The regression does not predict better **because it is smarter**, but because it knows one more thing: the calendar. Its advantage disappears when what we think we know in advance is wrong or incomplete, as it is here for prices.

### 5.3.2 The seasonal ARIMA model, in one page

**ARIMA** models are the classical family of statistical forecasting. Their name describes their ingredients: an **autoregressive** part (AR: today's value depends on those of yesterday and the day before), an **integration** part (I: we work on the **changes** rather than on the levels, to remove the trend), and a **moving average** part (MA: we correct with the help of recent errors). The **seasonal** version applies the same ideas to the pattern that repeats (here, every 7 days). We write $(p,d,q)\times(P,D,Q)_s$ for the orders of each part and the period $s$; the model $(1,1,1)\times(0,1,1)_7$ is a classic for daily series.

In practice, `statsmodels` takes care of it: we supply the series (in logarithms, so that the season is multiplicative) and the orders, and we get forecasts with their intervals.

```python
import statsmodels.api as sm
recent = np.log(y[:"2025-09-30"].iloc[-180:])                     # the last 180 days known
fitted = sm.tsa.SARIMAX(recent, order=(1, 1, 1), seasonal_order=(0, 1, 1, 7)).fit(disp=False, maxiter=50)
fc = np.exp(fitted.forecast(28))                                  # the 28 days after September 30, 2025
print("October 1 to 28, 2025: forecast", round(fc.sum()), "dollars; actual", round(y["2025-10-01":"2025-10-28"].sum()), "dollars")
```
<!--output-->
```text
October 1 to 28, 2025: forecast 107991 dollars; actual 108802 dollars
```


For October 2025 (28 days), this model forecasts \$107,991 against \$108,802 achieved. One isolated fit proves nothing. So let us compare this model with Holt-Winters, as in 5.2.4, at 24 origins (one every two weeks in 2025), with a horizon of 28 days: the daily MAE is \$718 for the seasonal ARIMA model and \$690 for Holt-Winters; the error on the 28-day total is 12.4% against 10.0%. (Holt-Winters scored \$718 in 5.2.4: there it was fitted on 120 days instead of 180, and judged on 48 origins.) **The more learned model does no better**: at this time step and on this series, it finds the weekly structure that Holt-Winters already captures.

> ⚠️ **Caution with ARIMA.** These models require you to **choose orders** and to check that the series is stationary after differencing, and their parameters can become unstable when data are scarce: when we added explanatory variables to them on a series of 24 months, we obtained autoregressive coefficients stuck at 1 and very biased forecasts. ARIMA is worth its price when you have **many series to forecast** and the time to watch over them. For a shop, exponential smoothing and regression with a calendar are almost always enough.

### 5.3.3 Forecasting the total or forecasting by channel?

The owner wants one number for the whole, but the channels do not move alike: from 2024 to 2025, the Shop grows by 0.5%, Social by 13.4%, and the Website by 22.9%. Two strategies: forecast **the total directly**, or forecast **each channel** and add up (the "bottom-up" approach). A third one splits the forecast of the total according to the observed **shares** of each channel ("top-down").

```python
cc = O.revenue_by_channel()                                           # monthly revenue by channel
bu = sum(O.trend_index_forecast(cc[c], "2024-12-01") for c in cc)     # bottom-up: sum of the channel forecasts
direct = O.trend_index_forecast(cc.sum(axis=1), "2024-12-01")         # direct forecast of the total
actual = cc.sum(axis=1)["2025-01-01":]
print("MAPE of the total: direct", round(O.mape(actual, direct), 1), "% | bottom-up", round(O.mape(actual, bu), 1), "%")
```
<!--output-->
```text
MAPE of the total: direct 7.0 % | bottom-up 6.9 %
```


For the **total**, the two approaches are equivalent (6.99% for the direct forecast, 6.92% for the sum of the channels). The point of forecasting by channel lies elsewhere: it gives a forecast **for each channel**, useful for planning the website's stock and the shop's staff. And for that, starting from the total can be **bad**: splitting the total according to the shares of 2023-2024 gives an error of 19.5% for the Website, against 10.5% when the channel is forecast directly, because the Website's share is growing (and a fixed split does not know it). For the Shop, the two approaches are comparable (10.2% and 9.3%). For Social, the small channel, it is the other way around: splitting the total does a little better (12.2% against 14.4%), because its share hardly moves and its own series is very noisy.

> 🧭 **In practice.** Forecast at the level where you **decide**: the total for the budget, the channel for logistics, the category for purchasing. The further down you go, the more chance weighs (5.2.6): below a certain level of detail, an individual forecast is less reliable than a split of the total.

### 5.3.4 The effect of the horizon

Does a longer horizon give a worse forecast? For **levels**, yes; for **sums**, not necessarily. Let us compare two methods on the total of $h$ days, for $h$ from 7 to 84, at all the weekly origins from January to early October 2025: the first extends the **recent level** (the mean of the last 28 days), the second takes the **same day last year**, adjusted by the recent level. (Here that level is measured over the last 56 days instead of the 28 of 5.2.4, and there are fewer origins: the error at 28 days is therefore not exactly the same.)

```python
tab_h = O.error_by_horizon(y)                  # relative error (%) on the total of h days
print(tab_h.round(1).to_string())
```
<!--output-->
```text
    recent level (flat)  last year × recent level
7                  12.9                      12.5
14                 11.2                       8.8
28                 10.5                       6.5
56                 11.9                       4.6
84                 12.9                       4.5
```


![Relative error on the total of the next h days, by horizon, for a flat forecast and for a seasonal forecast.](figures/ch05-horizon.png)

The **seasonal** method improves with the horizon: the error goes from 12.5% for one week to 6.5% for 28 days and 4.5% for 84 days, because day-to-day chance **evens out** when we add up, while the season is known. The **flat** forecast does not benefit from this effect: it does not improve (12.9% at one week, 12.9% at 84 days) because it ignores the fact that the season **changes** the level. Two practical consequences: forecast **sums** rather than isolated days, and give a long-term forecast its season.

> ⚠️ **Pitfall.** A **relative** error that falls with the horizon does not mean that the long term is easy. It falls because we add up; but the **bias in level** (the change of regime of 2025) does not fade away, and it weighs more on horizons that cannot be corrected along the way.

### 5.3.5 Scenarios rather than one number

The owner asks "how much next December?". An honest answer is a **central number** accompanied by **scenarios** that say what would make it vary. December 2025 brought in \$183,845. For December 2026, the question is **growth**, and we have known since 5.2 that it is the main unknown. Three scenarios:

- **cautious**: the growth of 2024 (+4.4%), that is, without any price effect;
- **central**: the **underlying trend** estimated in 5.1.6 (+6.5% a year), without a new price rise;
- **with a price rise**: the underlying trend, plus a price increase of 3% as in 2025.

```python
dec25 = m["2025-12-01"]
scen = {"cautious": dec25 * (1 + 0.044), "central": dec25 * (1 + 0.065), "price rise": dec25 * 1.065 * 1.03}
print({k: round(v) for k, v in scen.items()})
```
<!--output-->
```text
{'cautious': 191934, 'central': 195795, 'price rise': 201669}
```


![Monthly revenue of the last three years and three scenarios for December 2026.](figures/ch05-scenarios.png)

The three scenarios give \$191,934, \$195,795, and \$201,669 for December 2026. By comparison, the "trend × indices" method fitted on all 36 months forecasts \$190,904, **just below the cautious scenario**: the straight line fitted on three years is a little more cautious than the central scenario, but it tells the same story. The gap between the cautious scenario and the one with a price rise is about **5%**, and it comes from our **assumptions** (growth, and above all the price), not from the model. It is not the whole uncertainty: even if one of the assumptions turned out to be exactly right, the chance of the month (5.2.6) would add a few percent one way or the other.

Scenarios also help to **weigh a decision**. For November, the regression of 5.3.1 gives the effect of a promotion: +21.7% orders on promotion days. "Black Friday" covers nine days of November; without it, the month's orders would fall by about **6.1%**, once the effect of the nine days is removed (assuming that these are genuinely extra purchases, not purchases brought forward or delayed by a few days).


> 🧭 **In practice.** Present three numbers and one sentence: "Between X and Z, with Y as the central number; the gap comes mostly from the pricing policy". This is better than one falsely precise number, and it tells the owner **what they can act on**.

### 5.3.6 From the forecast to decisions: stock and staff

A forecast is worth only the decisions it informs. Here are two worked examples for December 2026.

**Staff.** The central scenario forecasts \$195,795 of revenue in December. With an average order value of about \$100, this makes about 1,958 orders, or 63 a day on average. Days are not equal: Saturday weighs 1.390 times an average day (5.1.7), which makes about 88 orders on a December Saturday. If one employee prepares about **20 orders a day** (an illustrative assumption: checking, packing, shipping; to keep things simple, we count all orders, including those of the physical shop), 5 people are needed on peak Saturdays, against 4 on an average day: sizing the team on the average would leave it overwhelmed every Saturday. To cover the uncertainty, we check the result with 3% more orders (about 90 on a Saturday): the number of people does not change. Be careful: the "price rise" scenario does not bring these extra orders; it raises the amount of each order, not their number.

**Stock.** For a popular product, safety stock protects against the gap between forecast demand and actual demand during the replenishment lead time. A classic formula is

$$\text{safety stock}=z\times\sigma_d\times\sqrt{L},$$

where $\sigma_d$ is the standard deviation of **daily** demand, $L$ the lead time in days, and $z$ a coefficient tied to the target service level ($z=1.65$ for 95%, that is, 95 chances in 100 of not running out during this lead time, if demand roughly follows a normal distribution).


For the best-selling product of November and December 2025, demand is 3.69 units a day on average, with a standard deviation of 2.61. For a replenishment lead time of 14 days and a service level of 95%, the safety stock is about **16 units**; the stock needed at the moment of ordering is 52 units to cover the expected demand during the lead time, plus this safety stock, that is, **68 units**. A more demanding service level (99%; $z=2.33$) increases the safety stock by about 40%: **every point of service has a cost**, and the choice belongs to the owner.

### 5.3.7 When a simple model is enough

Let us sum up this chapter on the question that matters: **which tool for which situation?**

| Situation | Recommended tool | Why |
|------------------------------|------------------------------|------------------------------|
| Little history (less than three years), decision to within ±10% | Seasonal naive × growth | No further off than the others, explained in one sentence |
| Promotion or advertising calendar known in advance | Regression with indicator variables | Uses what we know of the future, gives effects in numbers |
| Short-term daily forecast | Holt-Winters (7-day season) | Almost reaches the floor set by chance |
| Forecast by channel or category | A simple method applied to each series, then a comparison with the total | Shares change; a fixed split can go badly wrong |
| Many series to follow, long data | Seasonal ARIMA or automatic methods | Only if you have the time to watch over them |
| Likely change of regime (price, new channel) | Scenarios | No model knows about it: we say what we assume |

> ✅ **Key takeaways.**
> - **Regression with indicator variables** (month, weekday, promotion, advertising, trend) forecasts well when the **known** part of the future is used; it gives effects in %, with their interval: the promotion is detected, an advertising effect of +1.5% stays in the noise.
> - An **ARIMA** model is not better by nature: on this series, it does no better than exponential smoothing, while asking for more care.
> - Forecast **at the level where you decide**; sums are easier to forecast than isolated days; the season helps all the more as the horizon is long.
> - A forecast made for planning is presented as **scenarios**, and translated into decisions (peak staff, safety stock) with a **chosen** service level.

> 📒 **Practice.** Workbook, chapter 5: applications 5.8 and 5.9 and exercises 5.11 and 5.12.


## Chapter 5 summary

You can now:

- **decompose** a series into **trend, season, and residual**, additive or multiplicative, and recognize that the season is multiplicative when its size grows with the level (the December/February ratio stays close to 2.5 while the difference in dollars increases);
- **compare honestly**: with the same period last year, or over a rolling twelve months, never consecutive months of a seasonal series; **add up** the amounts before computing a percentage;
- **compute seasonal indices** by hand (ratio to the centered moving average, averaged by position, normalized), **deseasonalize**, and use `seasonal_decompose` and STL;
- **measure a trend** by the slope of the logarithm of the deseasonalized series, with errors robust to autocorrelation, and read it with its interval; separate underlying growth from a **break** (the price rise of 2025);
- **take the calendar into account** (weekday, length and composition of the months) and **deal with incidents**: find them (exact checks, robust z-score), choose a threshold according to the cost of mistakes, correct or flag, and document it;
- **smooth** (simple, centered, exponential moving average) while knowing the lag and the false regularity;
- **forecast** with simple baselines, **evaluate** without temporal leakage, with a suitable measure and at several origins, **give an interval** and check it, and know the **floor** set by chance;
- (optionally) **regress** on calendar and decision indicators, **compare** with a seasonal ARIMA model, **forecast by channel**, measure the effect of the **horizon**, build **scenarios**, and derive decisions about staff and stock.

The chapter's numbers, which answer the owner:

| Question | What we measured |
|--------------------|----------------------------------------|
| Are sales really growing? | yes: 8.2% a year on average (interval 6.4% to 10.0%); with the 2025 price rise set apart, 6.5% of underlying growth (3.6% to 9.6%) and a 3.5% jump in level (-0.8% to 8.0%) |
| Comparison with last year | +4.4% in 2024, +11.4% in 2025; rolling twelve-month growth from 4.4% at the end of 2024 to 11.4% at the end of 2025 |
| Season | December 1.583 times an average month, February 0.677; Saturday 1.390 times an average day, Sunday 0.657 |
| Incidents | at the threshold of 3.5, 4 statistical incidents out of 7 found (and 4 false alarms); at the threshold of 3, 7 out of 7 (and 11 false alarms) |
| Forecasting 2025 from 2023-2024 | seasonal naive: MAPE 10.2%; with growth: 7.2%; trend × indices: 7.0%; Holt-Winters: 7.1%; these last three underestimate the year by about 6% (change of regime) |
| Forecasting 28 days, day by day | MAE of \$718 a day for Holt-Winters, floor set by chance of about \$630; on the 28-day total, the error is 7.2% for the best method |
| Next December | \$191,934 (cautious), \$195,795 (central), \$201,669 (with a price rise of 3%); model: \$190,904 |

**The thread running through the chapter fits in one sentence: a time series is read by separating what comes back from what changes, and a forecast is judged by its ability to beat a simple number, with the uncertainty written next to it.** The most costly errors are not errors of modeling; they are **changes of regime** (a price rise, a new competitor) that nobody could see in the history, and that we must name rather than let a model absorb them.

> 🧭 **In practice: checklist for a time series analysis.**
> 1. Is the time step that of the decision (day, week, month)? Are the months comparable (length, calendar)?
> 2. Have we looked for incidents and breaks before decomposing, and recorded what we did about them?
> 3. Is the comparison made with the same period last year (or over a rolling twelve months)?
> 4. Has a seasonal naive baseline been computed, and does the chosen method clearly beat it?
> 5. Is the evaluation done in time (without leakage), with a stated measure and, if possible, several origins?
> 6. Does every forecast come with an interval or scenarios, and with what would change them?

Chapter 6 deals with a subject that touches everything so far: how to **choose** the numbers we follow, that is, design **key performance indicators** (KPIs), connect them in a **tree**, and set **targets** and **thresholds** that keep us from reacting to noise.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.9 (components and comparisons, seasonal indices and decomposition, calendar, incidents, moving averages, forecasting 2025, several origins, regression with indicator variables, next December and planning) and exercises 5.1 to 5.12.


---

# Chapter 6: KPI Design and Metric Frameworks

> "What gets measured gets managed, provided you know what you are measuring, and why."


One Monday in January, the owner walks into your office with a stack of paper. "Every Monday, I get **forty numbers**: revenue by day, by channel, by category, the number of visits, the number of returns, the stock of every product, the delivery times… I spend an hour on them, I no longer know what matters, and last week I discovered a delivery problem **three weeks after** it had started. **Which ones should I follow?**"

It is one of the questions analysts hear most often, and one of the most badly framed: people think they are asking for a list, when they are asking for **a way to decide**. A number is a KPI only if it leads to action. The previous chapters of this volume taught you to **explore**, to **test**, to **explain**, and to **forecast**; this one teaches you to **choose what you look at, every week, and under what conditions you can trust it**.

## The path of this chapter

The chapter follows the owner's question, from the definition of a number to the reading of its changes.

- **6.1 What makes a good KPI.** A KPI (*key performance indicator*) is a number that is **tied to a decision**, **defined in writing**, and **hard to game**. We compute a dozen of the shop's indicators, with a single piece of code, and we flush out the calculation traps and the side effects: what happens when the number becomes a goal.
- **6.2 Metric trees and frameworks.** An overall number (revenue) **breaks down** into factors (traffic, conversion, order value): the tree tells you **where to look** when the number moves. We also compare the best-known frameworks (balanced scorecard, AARRR, OKR, North Star) with a critical eye.
- **6.3 Targets, baselines, and thresholds.** A number with nothing to compare it to says nothing. We see what a target is made of, which baselines to use (previous year, budget, industry), how to draw **alert thresholds** based on the real variability, and how to tell **noise from signal**.

The chapter ends with a **one-page dashboard** and a **KPI dictionary** that the owner can read in five minutes.

> 💡 **Intuition.** A dashboard is not a photo album of the data: it is an **instrument panel**. A pilot does not watch every dial all the time; they follow a few, whose normal values they know, and they know what they will do if one of them leaves its zone.

## The chapter's data

We go back to the shop of the previous chapters (Volume I, and Volume III, chapter 1). Everything is **simulated**, and the built-in truth is known (docstring of `build/analysis_data_a3.py`); we reveal it when it sheds light on an indicator.

> 📦 **The data.** `orders.csv` and `order_lines.csv` (2023 to 2025), `products.csv`, `returns.csv`, `customers.csv`, `daily_activity.csv`, `web_sessions.csv` (127,022 website sessions in 2025), `deliveries.csv`, `daily_stock.csv` (20 products in 2025), `budget_actual_2025.csv`, `monthly_income_statement.csv`, `annual_balance_sheet.csv`, and `industry_benchmark.csv` (**fictional** median and quartiles of the industry). As in Volume I, the shop's prices include sales tax (in the US, it is usually added at the register); the rate is set at 20% **for illustration**.

The data do not all cover the same periods: website sessions and stock levels are available only for **2025**, while orders go back to 2023. When an indicator exists only for 2025, we will say so; that is already a lesson of this chapter: **an indicator with no history cannot be compared with its own past**.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.6 and exercises 6.1 to 6.12; each one points to the section of the book that sheds light on it.


## 6.1 What makes a good KPI

An indicator is a **number in the service of a decision**. This section sets out the criteria of a good KPI, computes those of the shop, then turns to the traps: those of calculation (one word, several formulas) and those of use (an indicator that you target often stops being a good indicator).

### 6.1.1 One number, one decision

Take the owner's forty numbers again. For each of them, a single question: **"if this number leaves its normal zone, what do we do?"** There are three possible answers.

- **"We change something."** It is a steering indicator: the on-time delivery rate drops, we call the carrier; the stockout rate rises, we order earlier.
- **"Now we know, that's all."** It is a context number (the week's number of order lines): useful for interpreting the others, useless to follow on its own.
- **"We don't know."** It is a number to remove from the dashboard, or to tie to a decision before keeping it.

A KPI is therefore defined by a **trio**: a number, **a person who can act**, **a possible action**. Take away any of the three, and you have a statistic, not a KPI.

We also distinguish two families.

| Family | Question asked | Example for the shop | Weakness |
|---|---|---|---|
| **Outcome** (lagging) | What did we achieve? | revenue, margin, active customers | arrives **too late** to correct anything |
| **Steering** (leading) | Where are we heading, and what can we still change? | website visits, additions to cart, shipping time, stockouts | **speaks less** to senior management |

Outcome indicators tell you whether you have won; steering indicators tell you **why**, and **in time**. The owner needed a steering indicator: the on-time delivery rate would have flagged the problem in about a week, not in three.

#### From forty to ten: sorting in practice

To sort the owner's forty numbers, we put them through the three answers above, one at a time. Here is the result for twelve of them, which gives the **flavor** of the exercise.

| Number received on Monday | Decision tied to it? | Verdict |
|---|---|---|
| Revenue of the week | monthly review of the trajectory | **keep** (outcome) |
| On-time deliveries of the week | call the carrier | **keep** (steering) |
| Stockout rate of the 20 main products | order earlier | **keep** (steering) |
| Return rate of the week | correct a product page or a supplier problem | **keep** (steering) |
| Website conversion | review the buying path | **keep** (steering) |
| Number of order lines | none on its own | **remove** (the average order value gives the context) |
| Revenue on Tuesday, Wednesday, Thursday… | none: the daily noise is too strong | **group** by week |
| Stock of each product (120 rows) | replenishment order | **move out of the dashboard** into an operational report; keep only the stockout rate |
| Website page views | none on its own | **remove** |
| Number of registered customers | none on its own | **replace** with active customers |
| Ad spend | budget decisions | **keep**, with the cost per order (chapter 10) |
| Website share of revenue | channel strategy | **keep** (strategic context, quarterly) |

We go from forty to about ten, **without losing a single decision**. Notice that sorting is also a matter of **frequency**: the same indicator can be weekly for a manager and quarterly for the owner.

> ✅ **Key takeaways.** For each number: **which decision, who makes it, when**. A useful dashboard combines a few outcome indicators with, above all, steering indicators that announce them.

### 6.1.2 The written definition: the KPI sheet

Two people who talk about the "return rate" are not necessarily talking about the same thing: returns as a share of lines sold? of orders? of revenue? counted on the date of the sale or the date of the return? For the March number to be comparable with April's, and the shop's with the industry's, the definition must be **written down** once and for all. Here is the minimal sheet.

| Item | Example: "return rate" |
|---|---|
| **Name** | Return rate (lines) |
| **Decision tied to it** | Improve a product's quality or description, negotiate with a supplier |
| **Formula** | order lines returned ÷ order lines sold |
| **Scope** | all channels; sales of the period (even if the return comes later) |
| **Period and reference date** | week or month **of the sale** |
| **Source** | tables `order_lines` and `returns` |
| **Owner** | the purchasing manager |
| **Frequency** | weekly |
| **Favorable direction** | down |
| **Known limits** | returns on the latest sales arrive late: the value is **underestimated** for three weeks |

This sheet looks like paperwork; it is the first line of defense against arguments over numbers. We will build the definitions of the dashboard's KPIs in section 6.3.6.

### 6.1.3 The criteria of a good indicator

A short list is enough to test an indicator. It must be:

1. **tied to a decision**, as we have just seen;
2. **measurable** reliably, with data available at the frequency you want;
3. **comparable** over time (the same definition from one period to the next) and with a baseline (a budget, the previous year, the industry);
4. **understandable** by those who use it, without a manual;
5. **actionable**: a specific person can act on it;
6. **hard to game**: improving the number must mean improving reality (we come back to this in 6.1.6).

You may also know the acronym **SMART** (specific, measurable, achievable, realistic, time-bound); it mostly describes a **target** (section 6.3), not an indicator. Remember the six questions above instead.

Two points of vocabulary come up all the time.

**Rate or volume?** A **volume** (the number of orders) grows with the size of the business, the season, advertising; a **rate** (the share of sessions that end in an order, the return rate) **normalizes** it. To steer quality, we prefer a rate; to steer size, a volume. In both cases, always look at **the denominator**: a rate that rises because its denominator collapses does not signal an improvement.

**Absolute or relative value?** A 5% rise in revenue does not mean the same thing if the industry is growing by 10% or shrinking by 3%. Hence the need for baselines (section 6.3).

### 6.1.4 Computing the shop's indicators, once

Now for the data. The golden rule when you set up a dashboard: **each indicator is computed by a single function**, which everyone uses. Otherwise, one name covers two formulas and the numbers diverge. Our function `kpis` returns the shop's indicators for a given year (it is written in `build/tools_ch06.py`; its code is short, and each formula follows a sheet like the one in 6.1.2). Here, first, is the "core": the six indicators available for 2024 and 2025.

```python
core = ["Revenue with tax ($)", "Orders", "Average order value ($)", "Gross margin rate (before tax, %)",
        "Return rate (lines, %)", "Website share of revenue (%)"]
print(pd.DataFrame({"2024": pd.Series(k24), "2025": pd.Series(k25)}).loc[core].round(2).to_string())
```
<!--output-->
```text
                                         2024        2025
Revenue with tax ($)               1189461.17  1324763.72
Orders                               12031.00    12946.00
Average order value ($)                 98.87      102.33
Gross margin rate (before tax, %)       36.17       37.96
Return rate (lines, %)                   5.83        6.29
Website share of revenue (%)            42.25       46.63
```

Revenue grows by 11.4%; orders, by 7.6%; the average order value, by 3.5%; the margin rate gains 1.8 points. The **return rate**, for its part, rises by 0.5 points: growth does not come free. More than half of that rise (0.3 points) simply comes from the growing weight of the website, where customers return more. Seven other indicators are computed for 2025 only: for conversion and stockouts, the data go no further back; for the others, it is a choice made to save space.

```python
others = [c for c in k25 if c not in core]
print(pd.Series({c: k25[c] for c in others}).round(2).to_string())
```
<!--output-->
```text
Website conversion rate (%)              4.78
On-time deliveries (%)                  73.47
Stockout rate (%)                        7.36
Customers active over 12 months (%)     64.58
Customer acquisition cost ($)           98.58
Staff costs / revenue before tax (%)    12.78
Inventory turnover (per year)            4.23
```

A number on its own still says nothing: **73% of deliveries on time**, is that good? It depends on the baseline (section 6.3). Notice too that each row hides a definition: the "customers active over 12 months" are the customers with at least one order in 2025, divided by the 6,000 customers in the database; the "acquisition cost" divides the marketing spend of 2025 by the number of customers whose **first order** (in our files, which start in 2023) dates from 2025. With another definition (for example, the number of customers who signed up during the year), the number would change. **An indicator exists only with its sheet.**

> 🧪 **Remark.** Several of these numbers are **ratios of two sums** (margin over revenue, returns over lines). Always compute them as `sum(numerator) ÷ sum(denominator)` over the whole period, never by averaging rates that have already been computed: that is the first trap of the next section.

### 6.1.5 The calculation traps

These traps are **silent**: the number is wrong, but it looks reasonable.

#### The average of averages

An overall rate is not the average of the rates of its parts, unless the parts have the same size. An example worked by hand: two channels. The first has 100 orders and 10% of returns; the second, 900 orders and 2% of returns. The average of the two rates is $(10+2)/2=6\%$; the overall rate is $(100\times0.10+900\times0.02)/1{,}000=2.8\%$. Less than half. You must **weight** by the denominator, in other words go back to the sums. In our data, the three channels have return rates of 3.3%, 6.9%, and 8.8% for very different numbers of lines; their simple average (6.36%) is slightly off from the overall rate (6.29%).


#### One word, three formulas

"The return rate" can be computed in three ways. Let us compare them for 2025.

```python
order_ret = x25.groupby("order_id")["returned"].max()
in_dollars = x25.loc[x25["returned"], "amount"].sum() / x25["amount"].sum()
print("by lines:", round(x25["returned"].mean() * 100, 2), "%")
print("by orders (at least one return):", round(order_ret.mean() * 100, 2), "%")
print("in dollars (returned sales / sales):", round(in_dollars * 100, 2), "%")
```
<!--output-->
```text
by lines: 6.29 %
by orders (at least one return): 13.64 %
in dollars (returned sales / sales): 6.38 %
```

The first two numbers differ by a **factor of two** because the denominator changes (an order has several lines). None of the three definitions is wrong; only one must be **the** definition of the KPI, and the industry's must be the same for the comparison to mean anything.

#### Periods that do not line up

A return arrives a few days **after** the sale. If you divide the returns **recorded** in December by December's sales, you mix two populations. Of the lines sold in December 2025, 6.76% were returned (matching each return to its sale); the returns **recorded** in December, divided by the lines sold in December, give 6.46%. And 101 returns of 2025 sales are **dated 2026**: an indicator computed on December 31 is incomplete. Hence the note "underestimated for three weeks" in the sheet, and the rule: **date the indicator by the sale**, and let the period mature.


#### Small counts

A rate computed on few observations is **unstable**: a single row moves the number. By hand, for an on-time delivery rate of 78%, the uncertainty of one week (the standard deviation due to chance alone) is $\sqrt{0.78\times0.22/n}$: about 5.9 points for 50 orders, 3.6 points for 134, and 1.9 points for 500. A dashboard by **pickup point** or by **product** (a few dozen orders a week) therefore makes rates swing in ways that mean nothing. The remedy is to **group** (by month, by product family) or to display the **count** next to the rate; we will make this a rule when we get to thresholds (6.3.5).


#### The running total that hides the trend

An indicator **accumulated** since the start of the year (revenue from January to date) can only go up: it is always "positive" and never raises an alert. You read a trend on **separate periods** (the week, the month) or on a **rolling** window (the last 12 months). The running total is for comparing with an annual budget, not for detecting a problem.

> ⚠️ **Pitfall.** Before comparing two values of a KPI, check three things: **same formula**, **same denominator**, **same period**. Many spectacular "changes" come from a change of definition, like the website's switch to cents in Volume II.

### 6.1.6 When the KPI becomes the target: Goodhart's law

There is a more insidious trap: the **use** of the number. The economist Charles Goodhart stated, in a more technical form, an idea that is summed up today as follows: *when a measure becomes a target, it ceases to be a good measure.* As soon as a number is rewarded, people optimize the number, sometimes at the expense of what it was meant to represent. Here are three examples with our data.

**The number of orders and promotions.** The owner wants "more orders": so we run promotions. Compare the promotion days (seasonal sales and Black Friday) with the other days.

```python
daily = d["x"].groupby("order_date").agg(margin=("margin_bt", "sum"), n=("order_id", "nunique"))
j = d["days"].set_index("date").join(daily)
g = j.groupby("promo_active")[["n", "margin"]].mean().round(1)
print(g.rename(index={0: "other days", 1: "promotion days"},
               columns={"n": "orders/day", "margin": "margin before tax/day ($)"}))
```
<!--output-->
```text
                orders/day  margin before tax/day ($)
promo_active                                         
other days            32.8                     1053.9
promotion days        35.4                      836.4
```

On promotion days, there are **8% more orders** but **21% less margin**: the margin rate falls from 37.9% to 30.4%. If you reward the number of orders, you choose the promotion, and the business gets poorer. (These days are not ordinary days: they fall in January, in June and July, and in November. The comparison is descriptive; measuring the *causal* effect of a promotion takes the methods of chapter 2.)

**The average order value and a minimum order.** To "raise the average order value", you can refuse small orders (a \$40 minimum, for example): the indicator rises mechanically.

```python
op = x25.groupby("order_id")["amount"].sum()
large = op[op >= 40]
print("orders under $40:", round((op < 40).mean() * 100, 1), "% | average order value:", round(op.mean(), 2),
      "->", round(large.mean(), 2), "| revenue:", round((large.sum() / op.sum() - 1) * 100, 1), "%")
```
<!--output-->
```text
orders under $40: 22.3 % | average order value: 102.33 -> 125.02 | revenue: -5.1 %
```

The average order value **jumps by 22%**, revenue **drops by 5%**: you have won the indicator and lost sales. (The calculation assumes that every small order disappears; in reality, some customers would add to their cart, and the loss would be smaller.)

**Conversion and low-quality traffic.** Conversion measures the share of sessions that end in an order. If you buy a lot of "social" traffic (2.2% conversion), orders increase but conversion falls; if the team is judged on conversion, it will stop buying that traffic, even when it is profitable. Let us simulate 20,000 more "social" sessions, converting like that source's current sessions.

```python
s = d["sess"]; C, N = s["ordered"].sum(), len(s); cr = s.loc[s["source"] == "social", "ordered"].mean()
after = (C + 20000 * cr) / (N + 20000)
print("conversion:", round(C / N * 100, 2), "% ->", round(after * 100, 2), "% | orders:", C, "->",
      round(C + 20000 * cr))
```
<!--output-->
```text
conversion: 4.78 % -> 4.43 % | orders: 6078 -> 6510
```

Conversion **falls by 7%** while orders **rise by 7%**. Neither number, on its own, says whether that traffic was worth buying: for that, you need the **cost per order** and the margin (chapter 10).

![Three indicators that become goals: each time, one number (in blue) improves while another (in orange) gets worse; looking at only one of them misleads. Indices, 100 = baseline situation.](figures/ch06-goodhart.png)


What can you do about it? Three habits help.

1. **Pair each KPI with a counter-metric.** Orders with margin, average order value with revenue, conversion with the number of orders. The side effect shows as soon as the two diverge.
2. **Target an outcome, not a means.** "Increase total margin" rather than "the number of orders".
3. **Look at the distribution, not just the average.** An average order value that rises because the small orders disappear shows up in the histogram.

> ✅ **Key takeaways.** A good KPI is **defined in writing**, **comparable**, **actionable**, and **paired with a counter-metric**. The calculation traps (average of averages, denominator, period) make a number lie; the traps of use (Goodhart) make it lie **once it is targeted**. Section 6.2 teaches you to break a number down so that you know what to look at when it moves.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 and 6.2, exercises 6.1 to 6.5.


## 6.2 Metric trees and frameworks

An overall number (revenue, margin) moves for **several reasons at once**. A **metric tree** breaks it down into simpler factors: when the number changes, the tree shows **which branch to search**. This section builds the shop's trees, then reviews the best-known frameworks, which are ways of organizing several trees.

### 6.2.1 A multiplicative tree: sessions × conversion × order value

The first classic breakdown in e-commerce: website revenue is the **product** of three factors.

$$\text{website revenue}=\underbrace{\text{sessions}}_{\text{traffic}}\times\underbrace{\frac{\text{orders}}{\text{sessions}}}_{\text{conversion}}\times\underbrace{\frac{\text{revenue}}{\text{orders}}}_{\text{average order value}}.$$

It is an **identity**: cancel the fractions, and the product gives back revenue, to the dollar. Let us check it on the 2025 data.

```python
site = x25[x25["channel"] == "Website"]
sessions, orders, revenue = len(d["sess"]), site["order_id"].nunique(), site["amount"].sum()
conversion, order_value = orders / sessions, revenue / orders
print("sessions:", sessions, "| conversion:", round(conversion * 100, 3), "% | average order value: $",
      round(order_value, 2))
print("product: $", round(sessions * conversion * order_value, 2), "| website revenue: $",
      round(revenue, 2))
```
<!--output-->
```text
sessions: 127022 | conversion: 4.785 % | average order value: $ 101.63
product: $ 617715.45 | website revenue: $ 617715.45
```

The equality is exact, as it must be. Each factor corresponds to **a family of actions** and to **a team**: traffic is a matter of acquisition (advertising, search ranking, email), conversion of the website's usability and of the offer, and the average order value of the product range, prices, and add-on sales. When revenue falls, you no longer ask "why?" but **"which of the three factors fell?"**.

![The tree of website revenue in 2025: three factors whose product gives back revenue exactly. Traffic is itself a sum (an additive tree) of sources.](figures/ch06-revenue-tree.png)


The "sessions" factor breaks down in turn, but **additively**: total traffic is the sum of its sources (organic 34%, direct 28%, paid 14%, social 12%, email 7%, referral 5%). Trees therefore mix **products** (read as percentage changes) and **sums** (read as contributions in dollars).

### 6.2.2 Additive trees, and the margin tree

An **additive** tree cuts a total into parts that add up: revenue by channel, by category, by month. Its reading rule is simple: the change in the total is the **sum of the changes** in the branches. Here is the change from 2024 to 2025 by channel.

```python
x24 = d["x"][d["x"]["year"] == 2024]
t = pd.concat([x24.groupby("channel")["amount"].sum().rename("2024"),
               x25.groupby("channel")["amount"].sum().rename("2025")], axis=1)
t["change ($)"] = t["2025"] - t["2024"]
t["share of change"] = (t["change ($)"] / t["change ($)"].sum() * 100).round(0)
print(t.round(0).astype(int).to_string())
print("total: $", round(t["change ($)"].sum()))
```
<!--output-->
```text
           2024    2025  change ($)  share of change
channel                                             
Shop     558143  560974        2831                2
Social   128787  146074       17287               13
Website  502531  617715      115184               85
total: $ 135303
```

(The rows are rounded to the dollar, hence the one-dollar gap with the total. The table reads without any calculation: the **website** explains 85% of the rise in revenue, the shop almost none of it.)


By category, the rise comes mainly from **Garden** (+\$44,245) and **Home** (+\$36,014), then from Décor (+\$23,669), Cookware (+\$16,127), Bath (+\$10,193), and Stationery (+\$5,054).

The same exercise works for **margin**: a margin is a product of three factors, like revenue.

$$\text{gross margin}=\text{orders}\times\underbrace{\text{average order value before tax}}_{\text{items}\times\text{average price}}\times\text{margin rate}.$$

In 2025, the 12,946 orders, an average order value before tax of \$85.27, and a margin rate of 37.96% give back the gross margin of \$419,017 (an identity to check in the workbook, application 6.3). As with the website, we now know that margin can move because we sell **more often** (orders), **more each time** (order value), or **better** (margin rate: prices, purchase costs, discounts, and the **mix**, meaning how sales are spread across products).

Let us apply the same logic to the **change in margin** between 2024 and 2025. Three factors, three effects: we value each effect by replacing the factors one by one, from their 2024 value to their 2025 value, in order (orders, then order value before tax, then margin rate).

```python
m24, m25 = x24["margin_bt"].sum(), x25["margin_bt"].sum()
n24, n25 = x24["order_id"].nunique(), x25["order_id"].nunique()
h24, h25 = x24["amount"].sum() / 1.2 / n24, x25["amount"].sum() / 1.2 / n25
t24, t25 = m24 / (x24["amount"].sum() / 1.2), m25 / (x25["amount"].sum() / 1.2)
e_volume, e_value, e_rate = (n25 - n24) * h24 * t24, n25 * (h25 - h24) * t24, n25 * h25 * (t25 - t24)
print("change in margin: $", round(m25 - m24), "= volume", round(e_volume), "+ order value",
      round(e_value), "+ margin rate", round(e_rate))
```
<!--output-->
```text
change in margin: $ 60450 = volume 27270 + order value 13517 + margin rate 19662
```

Gross margin gains **\$60,450**: \$27,270 thanks to volume, \$13,517 thanks to order value, and **\$19,662 thanks to the margin rate** (from 36.2% to 38.0%). The last effect is the most interesting: is the shop selling better products, with fewer discounts? Check before you believe it. Catalog prices went up by 3% on January 1, 2025, and our table gives only one purchase cost per product, the same for both years. At 2024 prices, the margin rate of 2025 would have been 36.1%: the gain comes **from the price increase**, not from the mix or the discounts. The tree **located** the change; it took one more calculation to understand it, and chapter 7 gives the method.


### 6.2.3 Reading the tree to locate a change

When a number moves, the tree lets you **split the change** between the factors. For a product of two factors, $\text{revenue}=n\times p$, the change between two years splits as follows:

$$\Delta\text{revenue}=\underbrace{(n_{25}-n_{24})\,p_{24}}_{\text{volume effect}}+\underbrace{n_{25}\,(p_{25}-p_{24})}_{\text{order value effect}}.$$

(We chose to value the volume effect at the previous year's average order value, and the order value effect at the new year's volume: the sum gives back the change exactly, with nothing left over.)

```python
n24, n25 = x24["order_id"].nunique(), x25["order_id"].nunique()
p24, p25 = x24["amount"].sum() / n24, x25["amount"].sum() / n25
volume, value = (n25 - n24) * p24, n25 * (p25 - p24)
print("change in revenue: $", round(x25["amount"].sum() - x24["amount"].sum()), "= volume",
      round(volume), "+ order value", round(value))
```
<!--output-->
```text
change in revenue: $ 135303 = volume 90463 + order value 44840
```

Of the \$135,303 of growth, **two thirds** (\$90,463) come from more orders, **one third** (\$44,840) from larger orders. This is the starting point of a **variance analysis** (the subject of supplementary chapter 7): the tree tells you **where** the change is; it does not yet tell you **why**. For the *why*, you need hypotheses and tests (chapters 2 and 3).

> 🧪 **Remark.** There are several ways to split a change between two factors: valuing the volume effect at the new year's order value would give a slightly different split. What matters is to **choose a convention, write it down**, and stick to it; the tree is there to **locate**, not to attribute to the dollar.

### 6.2.4 The frameworks

A complete dashboard covers several trees: a framework helps you **forget nothing** and **balance** the points of view. Here are four widely used frameworks, summarized and then applied to the shop; none of them is "the right one": they are **lenses for reading** a business.

| Framework | Principle | Applied to the shop |
|---|---|---|
| **Balanced scorecard** | four points of view: finance, customers, internal processes, learning | margin; active customers; on-time deliveries, stockouts; training of the sales team |
| **AARRR** ("pirate metrics") | five stages of the customer journey: acquisition, activation, retention, revenue, referral | sessions; addition to cart; active customers; revenue; (referral: not measured in this volume's data) |
| **OKR** (objectives and key results) | one qualitative objective, 2 to 4 measurable results, over a quarter | "Deliver on time"; on-time deliveries from 73% to 85%… |
| **North Star** | a single metric that sums up the value delivered to customers | "orders delivered on time and with no return" |

#### The AARRR journey in our data

The AARRR framework reads well as a **funnel**: at each step, you count how many sessions continue. (The funnel of a single visit covers acquisition, activation, and revenue; retention is read in the cohorts of chapter 4.)

```python
s = d["sess"]
steps = {"sessions": len(s), "add to cart": s["add_to_cart"].sum(),
         "checkout started": s["checkout_started"].sum(), "order": s["ordered"].sum()}
funnel = pd.Series(steps).to_frame("n")
funnel["pct_of_sessions"] = (funnel["n"] / len(s) * 100).round(1)
print(funnel.to_string())
```
<!--output-->
```text
                       n  pct_of_sessions
sessions          127022            100.0
add to cart        18116             14.3
checkout started   10358              8.2
order               6078              4.8
```

Of 127,022 sessions, 14.3% add a product to the cart, 8.2% start the checkout, and 4.8% place an order: **12,038 sessions with a filled cart end without an order**. The right action depends on the step where you lose the most.

The same funnel, **by traffic source**, shows where to act: an "email" session converts at 8.7%, a "social" session at 2.2%.

```python
f = s.groupby("source")[["add_to_cart", "checkout_started", "ordered"]].mean().mul(100).round(1)
print(f.sort_values("ordered", ascending=False).to_string())
```
<!--output-->
```text
          add_to_cart  checkout_started  ordered
source                                          
email            17.8              12.2      8.7
direct           16.5              10.3      6.9
organic          13.4               7.4      4.0
referral         12.6               7.1      3.8
paid             12.6               6.3      3.0
social           11.9               5.5      2.2
```

The gaps between sources exist **at every step**: from the addition to the cart (17.8% for email, 11.9% for social) through to the completed payment. The share of started checkouts that end in an order runs from **71% for email to 40% for social**. "Social" traffic is therefore less ready to buy **all along** the journey: the action is not to improve one particular step, it is to **target** this traffic better (or to judge it on something other than immediate conversion).


#### An objective and its key results (OKR)

The OKR method separates the **qualitative** ("what is the objective?") from the **measurable** ("how will we see that it has been met?"). Here is an example for the shop, with starting values taken from the data:

> **Objective of the quarter: "Deliver on time, with no nasty surprises".**
> - Key result 1: on-time deliveries from **73.5%** to **85%**.
> - Key result 2: damaged parcels from **1.8%** to **1.0%**.
> - Key result 3: "late delivery" returns down by a third.

An OKR is a **target** with a measured starting point: we will see in 6.3 how to set the "85%" without being arbitrary.

#### The North Star: one number that sums up the value

The idea of the North Star is to choose **one metric that improves only if the customer is really well served**. For the shop, one candidate: the share of shipped orders (website and social media) delivered **on time and with no return**. It combines logistics (lateness) and quality (returns), two dimensions that separate indicators look at in isolation.

```python
l = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"].copy()
l["returned"] = l["order_id"].map(x25.groupby("order_id")["returned"].max()).fillna(False).astype(bool)
ok = (l["late"] == 0) & ~l["returned"]
print("delivered on time:", round((1 - l["late"].mean()) * 100, 1), "% | no return:",
      round((~l["returned"]).mean() * 100, 1), "% | both:", round(ok.mean() * 100, 1), "%")
```
<!--output-->
```text
delivered on time: 73.5 % | no return: 81.9 % | both: 59.9 %
```

Two indicators at 73% and 82% combine into **60%**: only six orders out of ten are delivered on time **and** kept in full. This number, lower and more telling, is the one you can share with the whole team.


### 6.2.5 The limits of a framework

No framework chooses for you. Three reservations.

- **A framework is a checklist, not an analysis.** It makes sure you do not forget a dimension (referral, for example, which we do not measure); it does not tell you exactly what to measure, or which value is good.
- **A framework can hide the context.** AARRR was designed for digital products; a business with a physical channel (42% of revenue in 2025) does not fit into it without some adaptation.
- **Too many indicators kill the indicator.** Every framework tempts you to add boxes; the practical rule is to **keep only what triggers a decision** (section 6.1.1) and to stay under about ten indicators per dashboard.

> ✅ **Key takeaways.** Break the overall number down into a **tree**: products (conversion, order value) give percentage changes, sums (channels, categories) give contributions in dollars. The tree **locates** a change without explaining it. Frameworks help you cover every angle, never to decide; keep the **smallest number of indicators** that still trigger an action.

> 📒 **Practice.** Workbook, chapter 6: applications 6.3 and 6.4, exercises 6.6 to 6.8.


## 6.3 Targets, baselines, and thresholds

An indicator with nothing to compare it to says nothing: 73% of deliveries on time, is that good or bad? This section answers three practical questions: **what to compare with** (baselines), **what to aim for** (targets), and **when to start worrying** (thresholds). The last one is the hardest, because it forces you to separate **noise**, which always moves, from **signal**, which deserves action.

### 6.3.1 What a target is made of

A target is not a wish; it is a **value, a deadline, and a starting point**. Always spell out three ingredients.

1. **The baseline**: which measured value are we starting from? ("73.5% today", not "much better".)
2. **The ambition**: how much progress do we want, and why this value?
3. **The horizon**: how long will it take, and with what resources?

A reasonable target is **anchored in what has already happened**. Here is the history of the shop's revenue before tax.

```python
rev_bt = d["inc"].assign(year=d["inc"]["month"].str[:4]).groupby("year")["revenue_before_tax"].sum()
print(pd.DataFrame({"revenue before tax ($)": rev_bt.round(0).astype(int),
                    "growth (%)": (rev_bt.pct_change() * 100).round(1)}).to_string())
```
<!--output-->
```text
      revenue before tax ($)  growth (%)
year                                    
2023                  949111         NaN
2024                  991218         4.4
2025                 1103969        11.4
```

Growth was **4.4%** in 2024, then **11.4%** in 2025. An 8% growth target for 2026 lies between the two past years; aiming for 15% would exceed the best year observed, and you would have to say **which levers** would get you there (traffic, conversion, order value: the tree of 6.2.1). A target that is not tied to any lever is just a number.

> 💡 **Intuition.** A good target is **achievable but demanding**: you can say, branch by branch of the tree, where the gain will come from. It is also **open to revision**: you correct it when the assumption it rests on changes (a new carrier, a new channel).

#### Tying the target to the levers: an example

Here is how to justify the "85% of deliveries on time" in the objective of 6.2.4. The 2025 deliveries are split among three carriers, one of which is clearly worse than the others; and December is bad for all of them.

```python
deliv25 = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"]
deliv25 = deliv25.assign(ok=lambda t: 1 - t["late"], dec=lambda t: t["order_date"].str[5:7] == "12")
tab = deliv25.groupby("carrier").agg(share=("ok", "size"), on_time=("ok", "mean"))
tab["share"] = tab["share"] / tab["share"].sum()
tab["excl. December"] = deliv25[~deliv25["dec"]].groupby("carrier")["ok"].mean()
tab["December"] = deliv25[deliv25["dec"]].groupby("carrier")["ok"].mean()
print((tab * 100).round(1).to_string())
```
<!--output-->
```text
           share  on_time  excl. December  December
carrier                                            
Carrier A   44.8     84.7            88.7      61.7
Carrier B   35.5     73.6            78.5      44.1
Carrier C   19.7     47.8            54.0      15.0
```

Carrier C delivers **less than half** of its parcels on time (47.8%), against 84.7% for A, and December is bad for **everyone**: even the best carrier drops to 61.7% that month. So there are two levers, and we can put a number on each: replace C with A, and bring December back to the level of the rest of the year.

```python
ok_excl = deliv25[~deliv25["dec"]].groupby("carrier")["ok"].mean()
share = deliv25["carrier"].value_counts(normalize=True)
current = deliv25["ok"].mean()
a_and_c, b_only = share["Carrier A"] + share["Carrier C"], share["Carrier B"]     # A takes over C's parcels
both = ok_excl["Carrier A"] * a_and_c + ok_excl["Carrier B"] * b_only
tab2 = deliv25.groupby("carrier")["ok"].mean()
c_to_a = tab2["Carrier A"] * a_and_c + tab2["Carrier B"] * b_only
print("current:", round(current * 100, 1), "% | C replaced with A:", round(c_to_a * 100, 1),
      "% | and December like the rest of the year:", round(both * 100, 1), "%")
```
<!--output-->
```text
current: 73.5 % | C replaced with A: 80.7 % | and December like the rest of the year: 85.1 %
```

Replacing C alone takes on-time deliveries from 73.5% to 80.7%; adding a December as good as the rest of the year takes them to 85.1%. The **85%** objective is therefore **just within reach, provided you act on both levers**; with only one, it is not (a normal December, without changing carriers, would give about 78%). That is what "anchoring a target in the levers" means: you can tell, line by line, where the points will come from. (These simulations assume that the new parcels behave like the same carrier's existing ones; an assumption to check along the way.)


### 6.3.2 Choosing a baseline

A number can be compared with **four baselines**, which answer four different questions.

| Baseline | Question | Advantage | Limit |
|---|---|---|---|
| **The previous period** (last month) | Are we doing better than yesterday? | always available | mixes season and trend |
| **The same period last year** | Are we doing better, season for season? | neutralizes the season | last year was not necessarily a good model |
| **The budget** or the target | Are we doing what we planned? | ties the indicator to the strategy | worth what the budget is worth (6.3.3) |
| **The industry** (benchmark) | Are we doing as well as others? | shows the level of play | definitions often differ; what others did is not necessarily what you should do |

For the fourth, we have a file of **fictional industry figures** (median, first and third quartiles). Let us compare the shop's 2025 indicators with the middle half of the industry: "better" means beyond the favorable quartile, "worse" means beyond the other quartile, on the wrong side.

```python
pos = O.industry_position(d)
print(pos[["indicator", "shop", "quartile_1", "median", "quartile_3", "position"]].to_string(index=False))
```
<!--output-->
```text
                           indicator   shop  quartile_1  median  quartile_3          position
   Gross margin rate (before tax, %)  37.96        33.0    38.0        42.0   within the norm
              Return rate (lines, %)   6.29         3.5     5.5         8.5   within the norm
             Average order value ($) 102.33        70.0    92.0       118.0   within the norm
         Website conversion rate (%)   4.78         1.8     2.6         3.8            better
        Website share of revenue (%)  46.63        20.0    35.0        50.0   within the norm
       Inventory turnover (per year)   4.23         3.0     4.2         5.8   within the norm
                   Stockout rate (%)   7.36         2.0     4.0         7.0             worse
              On-time deliveries (%)  73.47        86.0    92.0        96.0             worse
       Customer acquisition cost ($)  98.58        11.0    18.0        27.0             worse
 Customers active over 12 months (%)  64.58        30.0    42.0        55.0            better
Staff costs / revenue before tax (%)  12.78        19.0    24.0        29.0 to be interpreted
```

![The shop against the industry: one dot per indicator, the blue band being the zone between the industry's first and third quartiles (fictional values). For stockouts, acquisition cost, and the return rate, lower is better. A triangle marks a value very far from the band, brought back to the edge of the chart.](figures/ch06-benchmark.png)


Four lessons.

- **Website conversion (4.78%) and the share of active customers (64.6%) are above the industry's third quartile**: strengths, but to be checked before you celebrate. A website's conversion depends on the definition of a session and on the traffic; highly qualified traffic (email, direct) inflates it.
- **On-time deliveries (73.5%), stockouts (7.4%), and the customer acquisition cost (\$98.6)** are on the **wrong side**: the first two confirm the owner's concern; the gap on the last one (\$98.6 against a median of \$18) is so large that you must first **check the definition** (new customers or registered customers, which marketing expenses are included) before you see a commercial problem in it.
- **Staff costs relative to revenue (12.8%)** are far below the median: we cannot tell whether that is good news (efficiency) or a sign of understaffing. The indicator has **no single good direction**: it is "to be interpreted", and its sheet must say so.
- The indicators "within the norm" are not necessarily good: **the industry norm can be mediocre**.

> ⚠️ **Pitfall.** A benchmark is almost always computed with **other definitions, another scope, and other companies** than yours. Before comparing, check that the indicator is defined the same way; if not, compare **trends** rather than levels. And remember that the values in this file are **made up**.

### 6.3.3 The budget: how much precision can you expect?

The budget is the most widely used baseline, and the most misunderstood: people treat it as the truth, when it is a **forecast**, with its own error. Let us measure that error for 2025: the file `budget_actual_2025.csv` gives budget and actuals by month, category, and channel.

```python
b = d["budget"]; bm = b.groupby("month")[["revenue_budget", "revenue_actual"]].sum()
em = (bm["revenue_actual"] / bm["revenue_budget"] - 1) * 100
ec = (b["revenue_actual"] / b["revenue_budget"] - 1) * 100
print("year: budget", round(b["revenue_budget"].sum()), "| actual", round(b["revenue_actual"].sum()),
      "| variance", round((b["revenue_actual"].sum() / b["revenue_budget"].sum() - 1) * 100, 1), "%")
print("months: from", round(em.min(), 1), "% to", round(em.max(), 1), "% | standard deviation",
      round(em.std(), 1), "points | months off by more than 5%:", int((em.abs() > 5).sum()), "of 12")
print("cells (month x category x channel): median absolute variance", round(ec.abs().median(), 1),
      "% | cells off by more than 5%:", round((ec.abs() > 5).mean() * 100), "%")
```
<!--output-->
```text
year: budget 1278700 | actual 1324764 | variance 3.6 %
months: from -7.9 % to 11.0 % | standard deviation 6.0 points | months off by more than 5%: 7 of 12
cells (month x category x channel): median absolute variance 15.1 % | cells off by more than 5%: 82 %
```

Over the year, actual revenue exceeds the budget by 3.6%. By month, the variance runs from −7.9% to +11.0%, with a standard deviation of six points: **seven months out of twelve** fall outside a ±5% range. In detail (month × category × channel), the median absolute variance reaches 15%, and 82% of the cells are off by more than 5%. The practical conclusion: **an alert threshold narrower than the budget's usual error raises alerts all the time**. If the budget is off by ±6 points from one month to the next, a red light at ±5% will come on about every other month (seven times out of twelve in 2025), and nobody will look at it anymore.

> ✅ **Key takeaways.** A budget has a **precision**, which you measure on past years. A threshold on the variance from budget must be **wider than that precision**; otherwise you produce alerts that are not alerts.

### 6.3.4 Noise or signal?

Even without a budget, an indicator **always moves**. A return rate of 6.3% will not be 6.3% every week, simply because **chance** decides, each week, which order lines will be returned. The central question of a dashboard is: **is this change larger than what chance alone can produce?**

An example worked by hand. Each week, about 530 lines are sold, and each has a 5.9% chance of being returned, **with nothing changing**. The number of returns follows a binomial distribution, with a standard deviation of $\sqrt{530\times0.059\times0.941}\approx5.4$ returns, that is, $5.4/530\approx1.0$ point of the rate. A week at 6.9% instead of 5.9% is therefore **nothing unusual**. Let us check by simulation: 100,000 weeks drawn with a **constant** true value.

```python
rng = np.random.default_rng(6)
n, p = 530, 0.059
gap = (rng.binomial(n, p, 100000) / n - p) * 100
print("weeks more than 0.5 points from the true value:", round((abs(gap) >= 0.5).mean() * 100), "%")
print("weeks more than 1 point away:", round((abs(gap) >= 1).mean() * 100), "% | more than 1.5 points:",
      round((abs(gap) >= 1.5).mean() * 100), "%")
```
<!--output-->
```text
weeks more than 0.5 points from the true value: 65 %
weeks more than 1 point away: 31 % | more than 1.5 points: 14 %
```

![Gap between a weekly rate and its true value when nothing changes: nearly one week in three is off by at least one point (in orange).](figures/ch06-noise.png)


**Nearly two weeks in three** are at least half a point away from the true value, **nearly one in three** at least one point, and one in seven more than a point and a half, **without any cause at all**. If the owner reacts to every one-point change, she will be reacting to noise one week in three.

The shop's data confirm it: over 52 weeks of 2025, the standard deviation of the weekly return rate is 0.97 points, against the 1.04 points expected from sampling chance alone (a ratio of 0.93). **All the variability of the weekly return rate is compatible with pure noise**: there is no "good" or "bad" week to comment on.


### 6.3.5 Thresholds based on variability: control charts

Control charts, invented to monitor production lines, answer the previous question. You plot the indicator over time, with its **center value** and **limits** at ±3 standard deviations of the expected noise. For a **proportion** (return rate, on-time deliveries, conversion), the standard deviation of one week's noise is $\sqrt{\bar p(1-\bar p)/n}$, where $n$ is the week's count: the limits are wider when $n$ is small.

The reading rule is very simple: a point **outside the limits** is a **signal** (there is probably a cause); a point inside them **can be explained by noise** (you do not react, though you have not proven that nothing changed). We add an **orange** zone between 2 and 3 standard deviations on the unfavorable side, and we get three colors based on measurement, not on intuition. Chance alone turns on the orange light about one week a year for each indicator: an isolated orange is something to watch, a red is something to investigate. Let us apply this to on-time deliveries, computing the center value and the limits **before November 24** (the "normal" history), then judging every week with at least 100 deliveries.

```python
deliv = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"].assign(ok=lambda t: 1 - t["late"])
wl = O.weekly(deliv, "order_date", "ok"); wl = wl[wl["size"] >= 100]
base = wl[wl.index < "2025-11-24"]
pbar = base["sum"].sum() / base["size"].sum()
z = (wl["mean"] - pbar) / np.sqrt(pbar * (1 - pbar) / wl["size"])
status = np.where(z > -2, "green", np.where(z > -3, "orange", "red"))
print("center value:", round(pbar * 100, 1), "% | weeks:", len(wl), "|",
      pd.Series(status).value_counts().to_dict())
print(pd.DataFrame({"week": wl.index.strftime("%m/%d"), "on time (%)": (wl["mean"] * 100).round(1),
                    "z": z.round(1).values}).tail(5).to_string(index=False))
```
<!--output-->
```text
center value: 78.2 % | weeks: 48 | {'green': 44, 'red': 4}
 week  on time (%)     z
11/24         77.8  -0.1
12/01         46.1 -12.7
12/08         50.2 -10.7
12/15         43.5 -13.6
12/22         44.7 -13.2
```

Of 48 weeks, **44 are green and 4 are red**, and the four reds are **the four weeks of December**: 46% of deliveries on time in the week of December 1, more than twelve standard deviations below normal. A control chart would have raised the alert **from the very first week of December** (in practice a week later, once the promised six-day delivery time has run out); the owner, who was looking at forty numbers, saw it three weeks later.

The same chart applied to the return rate shows **no point outside the limits**: nothing suggests that the return rate changed during the year, and that is precisely what you want to know so that you do **not** spend time on it.

![Control charts for 2025. Left, the return rate stays within the limits (no signal). Right, on-time deliveries leave the limits in December (red dots): the signal appears from the first week.](figures/ch06-control-charts.png)


**Seasonal indicators.** A control chart on raw revenue would be useless: December is not "abnormal", it is seasonal. Instead, you compare **with the same period last year** and you monitor **growth**. The twelve monthly growth rates of 2025 have a mean of 11.4% and a standard deviation of 6.5 points; the only month that declined, **May (−1.2%)**, is 1.9 standard deviations from the mean: short of the alert limit of two standard deviations, and so **a month to watch, not to comment on**.


Four precautions for using these charts.

- **Compute the limits on a "normal" history**, not on the period you are judging: had we included December, the center value would have dropped from 78.2% to 73.5%. December is so bad that it would still have left the limits, but a milder deterioration could have gone unnoticed, and three good ordinary weeks would have been flagged by mistake.
- **Take the season into account** for a seasonal indicator: you do not judge December's revenue against the year's average, but against the previous December (chapter 5).
- **Ask whether the observations are independent**, because the formula for the standard deviation assumes it. A stockout often lasts several days: the 140 product-days of a week carry less information than 140 separate draws, the real noise is stronger, and the chart raises too many alerts.
- **Do not confuse signal and cause**: the chart tells you *when* something changed, not *what*. Here, the cause is to be sought in year-end logistics (carriers, volumes), which chapter 11 takes up.

### 6.3.6 The one-page dashboard and the KPI dictionary

Now we put everything together. A successful dashboard fits on **one page**, contains only indicators tied to a decision, shows for each one its **value**, its **comparison** (previous year or industry), and its **trend**, and colors its status **by a written rule**. Here is the shop's for 2025: the eight indicators we kept, with their monthly trend; the color of the frame is the **position against the industry** (6.3.2).

![The shop's dashboard for 2025: eight indicators, each with its annual value, its comparison (2024 or the industry), and its monthly trend. The frame is green when the indicator is better than the industry, blue within the norm, red when worse, gray with no benchmark.](figures/ch06-dashboard.png)


Two things stand out at once: **on-time deliveries collapse at the end of the year** (and stockouts rise over the same period), while revenue and orders grow. This is exactly the kind of message that forty numbers were drowning out.

That leaves the **KPI dictionary**: one sheet per indicator (6.1.2), gathered into a table. The alert thresholds come from the control charts of 6.3.5, for a week of typical size: they are computed before November 24 for deliveries, and over the whole year for the other three. This is a simplification: conversion and stockouts rise at the end of the year, which shifts their center value (the workbook redoes the calculation, application 6.6).

```python
th = O.weekly_thresholds(d)
print(pd.DataFrame({k: {"center (%)": round(v["p"], 1), "orange (%)": round(v["orange"], 1),
                        "red (%)": round(v["red"], 1), "typical n": round(v["n"])} for k, v in th.items()}).T.to_string())
```
<!--output-->
```text
                     center (%)  orange (%)  red (%)  typical n
Return rate (lines)         6.3         8.3      9.3      568.0
On-time deliveries         78.2        71.1     67.5      134.0
Website conversion          4.8         3.9      3.5     2397.0
Stockouts                   7.2        11.6     13.8      139.0
```

| KPI | Formula | Scope and period | Owner | Frequency | Orange / red alert |
|---|---|---|---|---|---|
| **On-time deliveries** | orders delivered within the promised time ÷ orders delivered | Website and Social; week of the **order** | logistics manager | weekly | below 71% / below 67.5% |
| **Return rate** | lines returned ÷ lines sold | all channels; week of the **sale**, **matured** for three weeks | purchasing manager | weekly | above 8.3% / above 9.3% |
| **Website conversion** | orders ÷ sessions | website; week | website manager | weekly | below 3.9% / below 3.5% |
| **Stockouts** | product-days out of stock ÷ product-days | 20 main products; week | purchasing manager | weekly | above 11.6% / above 13.8% |
| **Average order value** | revenue with tax ÷ distinct orders | all channels; month | shop owner | monthly | more than 4% below the same month last year |
| **Gross margin rate** | (revenue before tax − purchase cost) ÷ revenue before tax | all channels; month | shop owner | monthly | more than 1 point below the same month last year |


For the two monthly indicators, we compare with the **same month last year**, so as not to sound the alarm at every sales period. In 2025, the monthly growth of the average order value has a mean of 3.6% and a standard deviation of 3.9 points: −4% is two standard deviations away. The yearly change in the margin rate varies by only 0.4 points (standard deviation) from one month to the next: a 1-point drop would therefore be clearly out of the ordinary.

This dictionary is the dashboard's **memory**: the day a number moves, nobody has to wonder what it measures, who looks after it, and when to sound the alarm.

### 6.3.7 The review rhythm: who reads what, and when

A dashboard is worth only as much as the **ritual** that goes with it. Three rhythms complement one another.

- **Every week**, 15 minutes: the **steering** indicators (deliveries, returns, stockouts, conversion), read with their colors. A single question: **has anything left its zone?** If so, a person is put in charge and a date is set.
- **Every month**, one hour: the **outcome** indicators (revenue, margin, average order value) against last year and the budget; you split the change along the tree (6.2) and decide whether or not to investigate a cause (chapter 7).
- **Every quarter or every year**: the **targets** and the **thresholds** themselves. You remove the indicators that triggered no decision, correct the thresholds that have become too wide or too narrow, and rewrite the sheets if a definition has changed.

One piece of advice on method: **write down every decision made** while reading the dashboard. An indicator that has not triggered a single decision in a year does not deserve its place; an indicator that has triggered ten should be monitored more closely.

> ✅ **Key takeaways.** A target has a **baseline, an ambition, a horizon**; a baseline answers a specific question (yesterday, last year, the budget, the industry) and has its limits. An alert threshold must be **wider than the noise**: you set it with a **control chart** on a normal history. The one-page dashboard shows value, comparison, trend, and status, and it rests on a **dictionary**.

> 📒 **Practice.** Workbook, chapter 6: applications 6.5 and 6.6, exercises 6.9 to 6.12.


## Chapter 6 summary

You now know how to:

- **choose an indicator** by the decision it informs (a number, a person who can act, a possible action), and tell **outcome** from **steering**, **rate** from **volume**;
- **write a KPI sheet** (formula, scope, period, source, owner, frequency, favorable direction, limits) and **compute** all of a company's indicators with **a single function**;
- **spot the calculation traps**: the average of averages (2.8% for the overall rate against 6% for the simple average in the example worked by hand), one word and three formulas (6.3%, 13.6%, or 6.4% of "returns"), periods that do not line up (101 returns of 2025 sales dated 2026), the running total that masks the trend;
- **recognize Goodhart's law** and counter it with a **counter-metric**: the number of orders is 8% higher on promotion days while the margin is 21% lower, a \$40 minimum order raises the average order value by 22% and costs up to 5% of revenue, low-quality traffic lowers conversion by 7% while adding 7% to orders;
- **break a number down into a tree**: multiplicative (website revenue = 127,022 sessions × 4.785% × \$101.63 = \$617,715, to the dollar) and additive (channels, categories), and split a change between volume and order value (\$90,463 against \$44,840) to **locate** it without explaining it;
- **place** the frameworks (balanced scorecard, AARRR, OKR, North Star) and see their limits;
- **set a target** (baseline, ambition, horizon), **choose a baseline** (yesterday, last year, budget, industry) and know its limits, and **measure the precision of a budget** (monthly standard deviation of six points);
- **tell noise from signal** by simulation and with **control charts**: nearly one week in three is at least a point away from a rate that does not change, and yet the four weeks of December leave the limits for on-time deliveries, from the very first one;
- **put together a one-page dashboard** and its **KPI dictionary**.

The following table sums up what we measured on the shop in 2025.

| Question | Result |
|---|---|
| Growth 2024-2025: revenue, orders, average order value | +11.4%; +7.6%; +3.5% |
| Where does the growth come from? | Website channel: 85% of the change; volume: \$90,463 of \$135,303 |
| Indicators on the wrong side of the industry | on-time deliveries (73.5%), stockouts (7.4%), acquisition cost (\$98.6, definition to be checked) |
| Proposed "North Star" metric | orders delivered on time and with no return: 59.9% |
| Precision of the budget | monthly variance from −7.9% to +11.0%, 7 months out of 12 off by more than 5% |
| Alert threshold for on-time deliveries | orange below 71%, red below 67.5%; December: red four weeks in a row |

The thread of the chapter fits in one sentence: **an indicator is useful only if it is defined, compared with something, and read with the variability of chance in mind**. Three habits to remember:

> 🧭 **In practice: three habits.**
> 1. **One sheet per KPI and a single function to compute it.** It is the best insurance against arguments over numbers and against "spectacular" changes that come from a shifting definition.
> 2. **A counter-metric next to each goal.** When the targeted number rises and its counter-metric falls, people are optimizing the number and no longer the reality.
> 3. **Thresholds that are measured, never set by eye.** A red light that comes on one week in three by chance is worse than no light at all.

> ⚠️ **An honest reminder.** The data are **simulated**, the industry figures are **made up**, and the comparison of promotion days is **descriptive**: it does not measure the causal effect of a promotion (chapter 2). The thresholds are computed on a single year of data and should be revised with more history.

Chapter 7, which is supplementary, extends the breakdown of 6.2: it splits a **variance from budget** among its sources (price, volume, mix) and teaches you to go from "where" to "why".

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.6 (sheet and calculation of a KPI, definition traps, margin tree, funnel, baselines and budget, control charts and weekly status) and exercises 6.1 to 6.12.


---

# Chapter 7: ➕ Variance and Root-Cause Analysis

> "A variance is not an answer: it is a question that the budget puts to reality."

> 🧭 **Supplementary chapter.** It is optional: the rest of the volume does not assume it. It shows how to go from a number that "does not match the budget" to an explanation **in figures** (breaking the variance down), then to a **cause** you can defend (testing hypotheses), or to the honest admission that no conclusion is possible.

At the January meeting, the owner states the problem: "*Revenue for 2025 is 3.6% above budget and margin 8.6% above, and yet the Shop channel is below budget on both. What happened? And what do I change for 2026?*"

That is two questions in one. The first is **descriptive**: *where* are the variances, and *what* are they made of? The second is **causal**: *why*? They do not call for the same methods, and confusing the two is the classic mistake: a variance gets explained by the first plausible story, without anyone having checked it.

## The path through this chapter

- **7.1 Budget versus actual**: reading a variance (absolute, relative, favorable or unfavorable), building the variance table, deciding which variances deserve an explanation, and recognizing the pitfalls (offsetting variances, an unrealistic budget, periods that do not match).
- **7.2 Breaking down a variance (price, volume, mix)**: splitting the revenue variance, then the margin variance, into effects that **add up exactly** to the total variance.
- **7.3 Finding the causes**: the five whys, the fishbone diagram, **testable** hypotheses that we test with the data, and how to write an honest conclusion.

## The chapter's data

The file `budget_actual_2025.csv` gives, for each month of 2025, each category, and each channel, the budget and the actual figures (revenue, quantities, average price, margin). Revenue and prices include the 20% example sales tax, as everywhere in the shop's files; the margin is computed before tax. The budget was built from the **actual figures of 2024**, multiplied by a growth coefficient, with a few planning errors depending on the category: this is what most companies do. To test hypotheses, we also use the shop's database (`orders.csv`, `order_lines.csv`, `products.csv`), the daily activity (`daily_activity.csv`), and the stock of the twenty best-selling products (`daily_stock.csv`). All the data are **simulated**; the built-in truth is in the docstring of `build/analysis_data_a3.py`.

In this chapter, **Shop**, **Website**, and **Social** with a capital letter are the three sales channels; "the shop" is the whole business.


## 7.1 Budget versus actual

### 7.1.1 One variance, three readings

The budget is a **hypothesis in figures** about the coming year; the actual is what happened. The **variance** is the difference between them, and we read it in three ways.

- **Absolute**: actual minus budget, in dollars. This is what weighs on the operating income.
- **Relative**: the variance divided by the budget, as a percentage. This is what lets us compare a big line with a small one.
- **Favorable or unfavorable**: the **direction** matters as much as the sign. Revenue above budget is favorable; **costs** above budget are unfavorable. A variance table mixes the two: each line must be labeled.

> ⚠️ **Pitfall.** Writing "+3.6%" without saying "of revenue" or "compared with the budget" says nothing: a variance has meaning only with its **basis of comparison** and its **measure**.

Here is the shop's overall variance, for revenue and for gross margin.

```python
tot = bud[["revenue_budget", "revenue_actual", "margin_budget", "margin_actual"]].sum()
variance = pd.DataFrame({"budget": [tot["revenue_budget"], tot["margin_budget"]],
                         "actual": [tot["revenue_actual"], tot["margin_actual"]]},
                         index=["revenue", "gross margin"])
variance["variance"] = variance["actual"] - variance["budget"]
variance["variance %"] = (variance["variance"] / variance["budget"] * 100).round(1)
print(variance.round({"budget": 0, "actual": 0, "variance": 0, "variance %": 1}).to_string())
```
<!--output-->
```text
                 budget     actual  variance  variance %
revenue       1278700.0  1324764.0   46064.0         3.6
gross margin   385955.0   419017.0   33062.0         8.6
```

**Reading the result.** Revenue is \$46,064 above budget (+3.6%) and margin \$33,062 above (+8.6%): relative to the budget, margin is ahead by **more** than revenue, which will need explaining (7.2 and 7.3).

### 7.1.2 The variance table: where are they?

An overall variance does not say **where** to look. We split it along the dimensions of the budget: here, category and channel. The cross table of relative revenue variances gives a first map.

```python
cells = bud.groupby(["category", "channel"])[["revenue_budget", "revenue_actual"]].sum()
rel = ((cells["revenue_actual"] / cells["revenue_budget"] - 1) * 100).unstack().round(1)
print(rel.to_string())
```
<!--output-->
```text
channel     Shop  Social  Website
category                         
Bath        -7.6    14.2     20.8
Cookware    -7.3     3.8     16.0
Décor      -10.3    -2.5      2.7
Garden      -3.8    12.4     21.3
Home        -5.0     5.3     12.7
Stationery  -6.1    -4.7     19.9
```

**Reading the result.** The Shop column is negative for every category (from −3.8% to −10.3%); the Website column is positive for every category (from +2.7% to +21.3%). Décor and Stationery are behind on two channels out of three (Shop and Social). The variances therefore follow the **channel** far more than the category.

We read the map in two passes: first by **row** (a category ahead everywhere?), then by **column** (a channel behind everywhere?). A map in which a channel's column has the same sign from top to bottom suggests a **channel** cause; a uniform row suggests a **product** cause. Here, the variances by channel are clearer than the variances by category:

```python
by_channel = bud.groupby("channel")[["revenue_budget", "revenue_actual", "margin_budget",
                                     "margin_actual"]].sum()
by_channel["revenue var."] = by_channel["revenue_actual"] - by_channel["revenue_budget"]
by_channel["revenue var. %"] = (by_channel["revenue var."] / by_channel["revenue_budget"] * 100).round(1)
by_channel["margin var. %"] = ((by_channel["margin_actual"] / by_channel["margin_budget"] - 1) * 100).round(1)
print(by_channel[["revenue var.", "revenue var. %", "margin var. %"]].round(1).to_string())
```
<!--output-->
```text
         revenue var.  revenue var. %  margin var. %
channel                                             
Shop         -38812.9            -6.5           -2.2
Social         7613.7             5.5           11.8
Website       77262.9            14.3           19.8
```

**Reading the result.** The Shop is at −\$38,813 (−6.5%) in revenue and −2.2% in margin; the Website at +\$77,263 (+14.3%) and +19.8%; Social at +\$7,614 (+5.5%) and +11.8%. The total variance of +\$46,064 is the sum of a **shortfall** of \$38.8 thousand and a **surplus** of \$84.9 thousand: exactly the pitfall of variances that offset each other (7.1.4).

### 7.1.3 Materiality: not every variance deserves an explanation

Across 216 budget lines (twelve months, six categories, three channels), there will always be large relative variances in both directions: the lines are **small** (a few thousand dollars) and chance jostles them. Explaining each one would be exhausting and misleading: you would be inventing a story for noise. So we set a **materiality threshold**: we explain only the variances that are both **large in relative terms** and **large in dollars**, at the **right level of detail**.

```python
bud["rev_var"] = bud["revenue_actual"] - bud["revenue_budget"]
bud["rev_var_pct"] = bud["rev_var"] / bud["revenue_budget"] * 100
fine = bud[(bud["rev_var_pct"].abs() > 10) & (bud["rev_var"].abs() > 800)]
print("monthly grain:", len(bud), "lines;", len(fine), "exceed 10% and $800")
cel = bud.groupby(["category", "channel"])[["revenue_budget", "revenue_actual"]].sum()
cel["variance"] = cel["revenue_actual"] - cel["revenue_budget"]
cel["variance %"] = (cel["variance"] / cel["revenue_budget"] * 100).round(1)
mat = cel[(cel["variance %"].abs() > 5) & (cel["variance"].abs() > 3000)].sort_values("variance")
print("annual grain:", len(cel), "lines;", len(mat), "exceed 5% and $3,000:")
print(mat[["variance", "variance %"]].round(1).to_string())
```
<!--output-->
```text
monthly grain: 216 lines; 79 exceed 10% and $800
annual grain: 18 lines; 9 exceed 5% and $3,000:
                    variance  variance %
category   channel                      
Décor      Shop     -12833.4       -10.3
Cookware   Shop      -7730.7        -7.3
Bath       Shop      -4019.1        -7.6
Garden     Social     4280.3        12.4
Stationery Website    4501.3        19.9
Bath       Website    9479.2        20.8
Cookware   Website   15079.7        16.0
Home       Website   15912.4        12.7
Garden     Website   29138.6        21.3
```

The threshold is a **choice**, to be written down and justified. Too low, it drowns the analyst; too high, it lets a growing problem through. And the **grain** matters: at the monthly level, more than a third of the lines exceed 10% and \$800, and most of them have no story of their own to tell, whereas at the annual level nine lines out of eighteen remain, with a sign that is **consistent by channel** (every Shop line retained is behind, every Website line ahead).

### 7.1.4 Three pitfalls when reading variances

**Variances that offset each other.** A total variance close to zero can hide large variances of opposite signs. Here, the revenue variances of the Shop and of the Website go in opposite directions; the total (+3.6%) is the sum of a shortfall and a surplus. Looking only at the total, you would see nothing.

**An unrealistic budget.** An unfavorable variance can come from a **badly built** budget, not from poor performance. This budget was made by raising each line of 2024 by a growth coefficient that depends on the category but **not on the channel**. What were the channels doing before 2025? If the Website is rising and the Shop is already falling, the same coefficient for both is a **fragile** assumption.

```python
orders_year = orders.groupby(["year", "channel"]).size().unstack()
change = (orders_year.pct_change() * 100).round(1).loc[[2024, 2025]]
print("yearly change in the number of orders (%):")
print(change.to_string())
```
<!--output-->
```text
yearly change in the number of orders (%):
channel  Shop  Social  Website
year                          
2024     -5.1     5.8     19.7
2025     -3.1     9.6     18.9
```

**Reading the result.** The Shop's orders have been **falling** for two years (−5.1% in 2024, −3.1% in 2025), while the Website's are growing by almost 20% a year. A budget that applies the same growth to every channel is betting against this trend: we will check it in 7.3.

**Periods that do not match.** Comparing a budgeted month with an actual month assumes that both cover the same thing: the same number of days, of Saturdays, the same holidays. **Monthly** variances are far more volatile than the **cumulative** variance since January: a variance of +11% in July is not a signal, it is one month.

```python
monthly = bud.groupby("month")[["revenue_budget", "revenue_actual"]].sum()
monthly["variance %"] = ((monthly["revenue_actual"] / monthly["revenue_budget"] - 1) * 100).round(1)
running = monthly[["revenue_budget", "revenue_actual"]].cumsum()
monthly["cumulative %"] = ((running["revenue_actual"] / running["revenue_budget"] - 1) * 100).round(1)
print(monthly[["variance %", "cumulative %"]].T.to_string())
```
<!--output-->
```text
month          1    2    3    4    5    6     7    8    9    10   11   12
variance %    9.6  5.5 -3.5  6.0 -7.9 -3.3  11.0  3.7  4.6  9.9  1.4  7.5
cumulative %  9.6  7.7  3.4  4.1  1.1  0.2   1.9  2.1  2.4  3.2  3.0  3.6
```

**Reading the result.** The monthly variance ranges from −7.9% (May) to +11.0% (July), while the **cumulative** variance settles down: it goes from +9.6% in January to +0.2% in June, then climbs back toward +3.6% in December. A single month means almost nothing; the trajectory is what informs you.

> ✅ **Key takeaways.** A variance is read with its **measure**, its **basis**, and its **direction**; we split it by dimension to know where to look; we **set a threshold** so as not to explain noise; and we watch out for three things: offsetting variances, a fragile budget, and periods that cannot be compared.

> 📒 **Practice.** Workbook, chapter 7: application 7.1 and exercises 7.1 to 7.3.


## 7.2 Breaking down a variance: price, volume, mix

### 7.2.1 Three questions inside one variance

When revenue exceeds the budget, three things may have happened, and they do not call for the same decisions.

- We **sold more units** than planned: this is the **volume** effect.
- We sold them at a **different price** than planned (a price increase, promotions): this is the **price** effect.
- We sold **a different combination** of products or channels, for example more of what is expensive and less of what is cheap: this is the **mix** effect.

The price-volume-mix breakdown splits the variance **exactly** between these three effects, so that their sum gives back the total variance to the dollar. It is the most useful tool of variance analysis, and also the most misunderstood, because its formulas look arbitrary. They are not: each one answers a precise question.

### 7.2.2 An example worked by hand

Three products, a budget, an actual.

| Product | Budget quantity | Budget price | Budget revenue | Actual quantity | Actual price | Actual revenue |
|---|---|---|---|---|---|---|
| A | 100 | \$10 | \$1,000 | 90 | \$10.50 | \$945 |
| B | 50 | \$20 | \$1,000 | 80 | \$20 | \$1,600 |
| C | 50 | \$30 | \$1,500 | 40 | \$33 | \$1,320 |
| **Total** | **200** | **\$17.50 on average** | **\$3,500** | **210** | **\$18.40 on average** | **\$3,865** |

The variance is $3{,}865-3{,}500=+365$ dollars. Let us break it down in three steps.

**Volume.** We sold $210-200=10$ more units. At what price should we value them? At the **average budget price**, \$17.50: $10\times17.5=+175$ dollars. This is the effect the extra units would have had if the product combination and the prices had stayed those of the budget.

**Mix.** With 210 units and the budget's combination (50% of A, 25% of B, 25% of C), we would have sold 105 A, 52.5 B, and 52.5 C. We sold 90, 80, and 40: −15 A, +27.5 B, −12.5 C. Each is valued **at the budget price**: $-15\times10+27.5\times20-12.5\times30=-150+550-375=+25$ dollars. The mix is slightly favorable: we sold proportionally less of A (the cheapest) and more of B, which slightly more than makes up for the drop in C (the most expensive).

**Price.** What is left is the price variance, valued on the **actual quantities**: $90\times(10.5-10)+80\times0+40\times(33-30)=45+0+120=+165$ dollars.

Total: $175+25+165=365$ dollars. Here is the check with the chapter's function (written so that the book and the workbook use the same formulas):

```python
ex = pd.DataFrame({"product": list("ABC"), "quantity_budget": [100, 50, 50],
                   "quantity_actual": [90, 80, 40],
                   "revenue_budget": [1000, 1000, 1500], "revenue_actual": [945, 1600, 1320]})
r = O.pvm_revenue(ex, ["product"])
print({k: round(v, 2) for k, v in r.items()})
print("sum of the effects = total variance:",
      round(r["volume"] + r["mix"] + r["price"], 6) == round(r["variance"], 6))
```
<!--output-->
```text
{'volume': 175.0, 'mix': 25.0, 'price': 165.0, 'total': 365.0, 'variance': 365.0}
sum of the effects = total variance: True
```

> 📐 **The formulas.** Let $Q$ be the quantities, $P$ the prices, $b$ the budget, $a$ the actual, $i$ the product (or the budget line), and $P_b^{\text{avg}}=\sum_i Q_{b,i}P_{b,i}/\sum_i Q_{b,i}$ the average budget price. Then
>
> $$\underbrace{(Q_a-Q_b)\,P_b^{\text{avg}}}_{\text{volume}}\;+\;\underbrace{\sum_i\bigl(Q_{a,i}-Q_a\,s_{b,i}\bigr)P_{b,i}}_{\text{mix}}\;+\;\underbrace{\sum_i Q_{a,i}\,(P_{a,i}-P_{b,i})}_{\text{price}}\;=\;\sum_i Q_{a,i}P_{a,i}-\sum_i Q_{b,i}P_{b,i},$$
>
> where $s_{b,i}=Q_{b,i}/Q_b$ is the share of product $i$ in the budgeted quantities. The sum of the first two terms is $\sum_i Q_{a,i}P_{b,i}-\sum_i Q_{b,i}P_{b,i}$ (because $\sum_i s_{b,i}P_{b,i}=P_b^{\text{avg}}$); adding the third gives the revenue variance. The identity is **exact**: that is what makes it useful.

### 7.2.3 Applying it to the revenue variance

What are the "products" of the breakdown? The **lines** of the budget: here, a line is a *category × channel* pair. We apply the function to the 2025 budget.

```python
rev = O.pvm_revenue(bud, ["category", "channel"])
print({k: round(v) for k, v in rev.items()})
q_budget, q_actual = bud["quantity_budget"].sum(), bud["quantity_actual"].sum()
print("quantities: budget", int(q_budget), "| actual", int(q_actual), "| variance",
      round((q_actual / q_budget - 1) * 100, 1), "%")
```
<!--output-->
```text
{'volume': 40344, 'mix': 1180, 'price': 4540, 'total': 46064, 'variance': 46064}
quantities: budget 34706 | actual 35801 | variance 3.2 %
```

**Reading the result.** Of the \$46,064 revenue variance, **volume** accounts for \$40,344 (about 88%), **price** for \$4,540 (10%), and **mix** for \$1,180 (3%: because of rounding, the shares add up to 101%). The shop sold 3.2% more units than planned; the rest is modest.

Most of the revenue variance is a **volume effect**: more units were sold than planned, at roughly the expected price. The price effect is modest, the mix effect almost negligible.

We can also break the variance down **channel by channel**: we replace "category × channel" with "category" inside each channel. It turns out that the overall breakdown was hiding very different stories.

```python
pvm_by_channel = {channel: O.pvm_revenue(d, ["category"]) for channel, d in bud.groupby("channel")}
print(pd.DataFrame(pvm_by_channel).T.round(0).to_string())
```
<!--output-->
```text
          volume     mix   price    total  variance
Shop    -41306.0  1845.0   649.0 -38813.0  -38813.0
Social    5162.0   966.0  1486.0   7614.0    7614.0
Website  76454.0 -1596.0  2405.0  77263.0   77263.0
```

**Reading the result.** The Shop is \$38,813 short, including **\$41,306** of unfavorable volume effect (price and mix offset \$2,494 of it); the Website is \$77,263 ahead, including **\$76,454** of volume effect. In both channels, the variance is almost entirely a matter of **number of units**, not of price: what sets the channels apart is not the price list but the quantity sold.

Each channel's volume is valued here at **its own** average price, so the three volume effects add up to \$40,310 and not \$40,344: the missing −\$34 is the mix effect *between* channels (it comes back in 7.2.6). The total variances, on the other hand, do add up to \$46,064.

### 7.2.4 Applying it to the margin variance

Margin breaks down in the same way, with the price replaced by the **unit margin**: volume (more units at the same profit per unit), mix (a more or less profitable combination), and unit margin (each unit brings in more or less).

```python
mg = O.pvm_margin(bud, ["category", "channel"])
print({k: round(v) for k, v in mg.items()})
```
<!--output-->
```text
{'volume': 12177, 'mix': -173, 'unit_margin': 21058, 'total': 33062, 'variance': 33062}
```

The "unit margin" effect is the largest: each unit sold brings in more than planned. But it mixes two distinct things: a higher **price** (of which the margin, computed before tax, keeps $1/(1+\text{tax})$) and a lower **purchase cost**. Let us separate them, remembering that the margin is counted before tax: $\text{unit margin}=P/(1+\text{tax})-c$, where $c$ is the purchase cost per unit and "tax" the sales tax rate.

```python
# the price effect, before tax: all of it goes into the margin
price_margin = rev["price"] / (1 + SALES_TAX)
cost_margin = mg["unit_margin"] - price_margin       # the rest: a purchase cost lower than planned
print("price effect on the margin:", round(price_margin), "| cost effect:", round(cost_margin),
      "| per unit sold:", round(cost_margin / q_actual, 2), "dollars")
```
<!--output-->
```text
price effect on the margin: 3783 | cost effect: 17275 | per unit sold: 0.48 dollars
```

**Reading the result.** Of the \$33,062 margin variance, volume brings in \$12,177, mix takes away \$173, and the unit margin brings in \$21,058. The latter splits into \$3,783 from the **price** (before tax) and \$17,275 from a **purchase cost** lower than planned, or \$0.48 per unit sold. So more than half of the margin surplus (52%) comes from the purchase cost, not from the extra revenue.

### 7.2.5 The waterfall

A table of effects is easier to read as a **waterfall** (or *bridge*): we start from the budget, add each effect, and arrive at the actual.


![Revenue waterfall: the budget, the volume, mix, and price effects, then the actual. Green bars increase, red ones decrease. The axis is truncated so that the effects can be seen: do not compare the heights of the two end bars.](figures/ch07-revenue-waterfall.png)

![Gross margin waterfall: volume, mix, price, and purchase cost (truncated axis).](figures/ch07-margin-waterfall.png)

### 7.2.6 Conventions: what changes, what does not

The breakdown is not unique. There are several **valid** ways to split the variance, depending on the **order** in which the effects are brought in: volume valued at the budget price or at the actual price, the price variance valued on the budget quantities or on the actual ones. Each complete convention gives an exact sum, but different shares. Here is an example on our data.

```python
g = bud.groupby(["category", "channel"])[["quantity_budget", "quantity_actual", "revenue_budget",
                                          "revenue_actual"]].sum()
Pb, Pa = g["revenue_budget"] / g["quantity_budget"], g["revenue_actual"] / g["quantity_actual"]
# the chapter's convention: on the actual quantities
price_qa = (g["quantity_actual"] * (Pa - Pb)).sum()
price_qb = (g["quantity_budget"] * (Pa - Pb)).sum()       # variant: on the budget quantities
print("price effect: actual quantities", round(price_qa), "| budget quantities", round(price_qb),
      "| difference", round(price_qa - price_qb))
```
<!--output-->
```text
price effect: actual quantities 4540 | budget quantities 4049 | difference 491
```

The difference (the cross term "change in price × change in quantity") is about 11% of the price effect and 1% of the total variance. In the variant, it does not disappear: it has to go into the volume or the mix, or be shown on a line of its own, for the sum to stay exact. It is modest here, because the prices changed little, but it would not be negligible with a budget far from the actual. Remember the practical rule: **choose a convention, write it down, and keep it from one period to the next**. Comparing two breakdowns made with different conventions is a classic source of pointless arguments.

The **level of detail** matters more. The volume effect does not depend on it: it uses only the totals. What the level of detail changes is the split of the remainder between mix and price: a shift between two lines is mix if the breakdown sees both of them, and it ends up in the "price" if they are merged into one.

```python
for key in (["channel"], ["category"], ["category", "channel"], ["category", "channel", "month"]):
    r = O.pvm_revenue(bud, key)
    print(f"{' x '.join(key):28s} volume {r['volume']:9.0f} | mix {r['mix']:8.0f} | "
          f"price {r['price']:8.0f} | total {r['total']:9.0f}")
```
<!--output-->
```text
channel                      volume     40344 | mix      -34 | price     5753 | total     46064
category                     volume     40344 | mix     1099 | price     4621 | total     46064
category x channel           volume     40344 | mix     1180 | price     4540 | total     46064
category x channel x month   volume     40344 | mix     -190 | price     5910 | total     46064
```

**Reading the result.** The total never changes (\$46,064), nor does the volume effect (\$40,344), nor, therefore, the sum mix + price (about \$5,720). Mix goes from −\$34 (by channel) to +\$1,099 (by category), +\$1,180 (by category and channel), then −\$190 (at the monthly grain): its **value depends on how fine** the breakdown is, and even its sign can change.

> ⚠️ **Pitfall.** A price-volume-mix breakdown is **not a cause**. The "price" effect says that the average price moved, not **why** (a price increase, fewer promotions, a change of mix inside the line). A "mix" effect that is large at one grain and small at another warns you to look at the finest line before concluding.

> ✅ **Key takeaways.** Volume (more or fewer units, at the average budget price), mix (a different combination, at budget prices), and price (the price variance on the actual quantities) **add up to the total variance**. The convention and the level of detail change the split, not the total. The breakdown **locates** the variance; it does not **explain** it.

> 📒 **Practice.** Workbook, chapter 7: applications 7.2 to 7.4 and exercises 7.4 to 7.7.


## 7.3 Finding the causes

### 7.3.1 From "where" to "why"

The breakdown located the variance: a lot of **volume**, coming from the **Website**; a better **unit margin** than planned; a **Shop** channel lagging behind. It did not say why. Moving from one to the other is the moment when the analyst is most tempted to **tell a story** rather than to **demonstrate**: a plausible story ("it is the weather", "customers prefer the web") is always available, and it is often wrong.

A simple method avoids this trap:

1. **State the variance** precisely (what, where, by how much).
2. **List the possible causes** without judging them (the fishbone diagram, below).
3. **Turn each cause into a testable hypothesis**: a statement that can be **false**, with the test and the data that would make it possible to refute it.
4. **Test**, with the data available, and record the result as it is.
5. **Conclude with the right level of certainty**, and propose proportionate actions.

### 7.3.2 The five whys

The **five whys** technique consists in asking "why?" repeatedly, until you reach a cause you can **act** on or **test**. For the Shop, which is 6.5% below its revenue budget:

| Level | Question | Answer | Evidence |
|----|----------------|----------------|----------------|
| 1 | Why is the Shop's revenue below budget? | Fewer units sold than planned | breakdown: the volume effect dominates |
| 2 | Why fewer units? | Fewer orders: −3.1% compared with 2024 | count of orders (7.1.4); the budget gives no number of orders |
| 3 | Why fewer orders? | Hypotheses: weather, promotions, stockouts, shift to the Website | to be tested (7.3.4) |
| 4 | Why did the budget expect more? | It applied the same growth to every channel | rule used to build the budget, past trend |
| 5 | Why this rule? | It is simple and ignores the migration to the Website | to be documented, to be corrected |

Whys 1 and 2 can be checked in the figures. The third opens up **hypotheses**, which must be sorted out. The last two concern the **budgeting method**: a frequent root cause of a variance is that the budget itself rested on an assumption that turned out to be wrong.

> ⚠️ **Pitfall.** The five whys method is a **guiding thread**, not a proof: at each step, you are the one who chooses "the" answer. The rule is to back each step with **evidence** (a figure, a test), or to state that it is missing.

### 7.3.3 The fishbone diagram

The fishbone diagram (or Ishikawa diagram, after its inventor) arranges the possible causes by **family** around an effect, to make sure none is forgotten. It demonstrates nothing: it is a tool for **exploration**, which comes before the tests.


![Fishbone diagram of the "Shop below budget" variance: six families of possible causes.](figures/ch07-fishbone.png)

### 7.3.4 Hypotheses you can test

Each branch of the diagram becomes a **refutable statement**. Let us take the most plausible ones and test them with the shop's data. Since the budget starts from 2024, that is the year we compare with.

**H1. "Rain held the Shop back."** If it did, 2025 must have **more** rainy days than 2024. **H2. "There were fewer promotions."** Then the number of promotion days must have dropped.

```python
days["year"] = days["date"].dt.year
days["rainy"] = days["rain_mm"] > 1
table = days.groupby("year").agg(days=("date", "size"), rainy_days=("rainy", "sum"),
                                 promo_days=("promo_active", "sum"), temperature=("avg_temp", "mean"))
print(table.round(1).loc[[2024, 2025]].to_string())
```
<!--output-->
```text
      days  rainy_days  promo_days  temperature
year                                           
2024   366         111          51         12.9
2025   365          92          51         13.1
```

**Reading the result.** 2025 has **92** rainy days against **111** in 2024, 19 fewer, and **51** promotion days in both years; the average temperature is almost the same. **H1** and **H2** do not hold: if anything, the drier weather should have helped the Shop.

**H3. "Stockouts on the flagship products lost us sales."** We have the daily stock only for **2025** and for **twenty products**: we can measure the stockouts, not compare them with the previous year.

```python
out = stock.groupby(stock["date"].dt.month)["stockout"].mean().mul(100).round(1)
print("product-days out of stock by month (%):", out.to_dict())
print("over the year:", round(stock["stockout"].mean() * 100, 1), "% of the", len(stock),
      "product-days; products affected:",
      stock.loc[stock["stockout"] == 1, "product_id"].nunique(), "out of 20")
```
<!--output-->
```text
product-days out of stock by month (%): {1: 6.0, 2: 3.6, 3: 5.6, 4: 7.3, 5: 2.7, 6: 3.7, 7: 6.3, 8: 2.1, 9: 6.0, 10: 7.6, 11: 12.8, 12: 24.2}
over the year: 7.4 % of the 7300 product-days; products affected: 20 out of 20
```

**Reading the result.** 7.4% of the 7,300 product-days are out of stock, and all twenty products are affected at least once; the stockouts are concentrated in November (12.8%) and December (24.2%). This is a real problem, but the test cannot link these stockouts to the Shop's variance: 2024 is missing for a comparison, and **lost** sales are not observed. **H3 remains unproven.**

**H4. "The Shop's customers have moved to the Website."** If this is true, customers who buy in **both years** must have shifted part of their purchases from the Shop to the Website. For each customer present in both 2024 and 2025, we compare the share of their orders placed in the Shop, with a confidence interval obtained by resampling the customers.

```python
x = orders[orders["year"].isin([2024, 2025])]
both = x.groupby("customer_id")["year"].nunique()
ids = both[both == 2].index
y = x[x["customer_id"].isin(ids)].assign(shop=lambda d: (d["channel"] == "Shop").astype(int))
share = y.groupby(["customer_id", "year"])["shop"].mean().unstack()
diff = share[2025] - share[2024]
seeds = np.random.default_rng(0).integers(0, 10**6, 500)
boot = np.array([diff.sample(len(diff), replace=True, random_state=int(s)).mean() for s in seeds])
print(len(ids), "customers present in both years | Shop share: 2024",
      round(share[2024].mean() * 100, 1),
      "%; 2025", round(share[2025].mean() * 100, 1), "%")
print("change:", round(diff.mean() * 100, 1), "points | 95% CI:",
      np.round(np.percentile(boot, [2.5, 97.5]) * 100, 1))
```
<!--output-->
```text
2828 customers present in both years | Shop share: 2024 46.8 %; 2025 42.9 %
change: -3.9 points | 95% CI: [-5.7 -2. ]
```

**Reading the result.** Among the 2,828 customers present in both years, the average share of orders placed in the Shop falls from 46.8% to 42.9%: −3.9 percentage points, with a 95% interval from −5.7 to −2.0, which **excludes zero**. **H4** has survived a test that could have refuted it.

**H5. "The budget assumed growth for the Shop that its history did not justify."** We compare the growth **assumed** by the budget with the growth **observed** before 2025.

```python
ln = lines.merge(orders[["order_id", "year", "channel"]], on="order_id")
ln = ln.merge(prod[["product_id", "purchase_cost"]], on="product_id")
qty = ln.groupby(["year", "channel"])["quantity"].sum().unstack()
hist = ((qty.loc[2024] / qty.loc[2023] - 1) * 100).round(1)
assumed = ((bud.groupby("channel")["quantity_budget"].sum() / qty.loc[2024] - 1) * 100).round(1)
actual = ((qty.loc[2025] / qty.loc[2024] - 1) * 100).round(1)
print(pd.DataFrame({"2024 versus 2023": hist, "assumed by the budget": assumed,
                    "2025 actual": actual}).to_string())
```
<!--output-->
```text
         2024 versus 2023  assumed by the budget  2025 actual
channel                                                      
Shop                 -5.6                    4.1         -3.0
Social                8.1                    4.1          8.0
Website              19.2                    4.2         18.9
```

**Reading the result.** The budget assumed +4% in quantities for **every** channel. Yet the Shop had **lost** 5.6% in quantities in 2024 (and would lose 3.0% in 2025), while the Website was gaining 19.2% (and 18.9% in 2025). **H5** is established: the Shop's variance is, to a large extent, a budgeting error.

**H6. "The budget expected an increase in purchase costs that did not happen."** This would explain the "cost" effect on the margin. The unit purchase cost is known for 2024 and 2025; the one the budget assumes can be deduced from the budget itself (average price before tax minus unit margin).

```python
cu = ln.assign(c=ln["quantity"] * ln["purchase_cost"]).groupby("year").agg(c=("c", "sum"),
                                                                           q=("quantity", "sum"))
cu["unit_cost"] = cu["c"] / cu["q"]
budget_cost = (bud["revenue_budget"].sum() / q_budget / (1 + SALES_TAX)
               - bud["margin_budget"].sum() / q_budget)
print("purchase cost per unit: 2024", round(cu.loc[2024, "unit_cost"], 2),
      "| assumed by the budget", round(budget_cost, 2),
      "| actual 2025", round(cu.loc[2025, "unit_cost"], 2))
print("assumed increase:", round((budget_cost / cu.loc[2024, "unit_cost"] - 1) * 100, 1),
      "% | actual increase:",
      round((cu.loc[2025, "unit_cost"] / cu.loc[2024, "unit_cost"] - 1) * 100, 1), "%")
```
<!--output-->
```text
purchase cost per unit: 2024 18.99 | assumed by the budget 19.58 | actual 2025 19.13
assumed increase: 3.1 % | actual increase: 0.8 %
```

**Reading the result.** The purchase cost per unit went from \$18.99 to \$19.13 (+0.8%), whereas the budget assumed \$19.58 (+3.1%). **H6** is established: the gap of \$0.45 per unit explains almost all of the \$0.48 of the "cost" effect (the rest comes from the combination of products, which changed between budget and actual).

> ⚠️ **Pitfall.** The file `products.csv` holds **a single purchase cost per product**, with no date. The 0.8% increase therefore reflects only a change in the products sold: if a supplier had raised its prices during 2025, neither this calculation nor the margin in the file would show it. Before telling the owner that "costs did not go up", check the invoices.

**H7. "The price effect comes from a price increase on January 1."** If the price list changed, the list price **of a given product** must have increased from one year to the next, across the whole catalog.

```python
price_list = ln.groupby(["product_id", "year"])["unit_price"].median().unstack()
ratio = (price_list[2025] / price_list[2024]).dropna()
print("products sold in both years:", len(ratio), "| price ratio 2025 / 2024: median",
      round(ratio.median(), 3),
      "| min", round(ratio.min(), 3), "| max", round(ratio.max(), 3))
```
<!--output-->
```text
products sold in both years: 120 | price ratio 2025 / 2024: median 1.03 | min 1.03 | max 1.031
```

**Reading the result.** The 120 products sold in both years have a list price multiplied by 1.03 (from 1.030 to 1.031): the price increase is **across the board**. **H7** is established; it is also what the budget expected (about +3% on the average price), hence a modest price effect.

### 7.3.5 Correlation, cause: what these tests let us say

None of these tests is an **experiment**: nobody drew lots to decide which customers would move to the Website. Each test leaves its hypothesis at one of four levels (chapter 2 introduced the underlying distinction between correlation and causation):

- a hypothesis **rejected** by the data is set aside cleanly (its prediction did not come true);
- a **likely** hypothesis has survived a test that could have refuted it, but other explanations remain possible;
- an **established** hypothesis is a fact that can be read directly in the files (the growth assumed by the budget, the price list);
- a hypothesis that **cannot be tested with the available data** remains, honestly, **unproven**.

A test that cannot fail proves nothing. Test H4 could have shown that the Shop's share did **not** move among the same customers; it shows the opposite. It does not prove that the Website "takes" the Shop's customers (we have no control group), but it makes the hypothesis **likely**, and it shows that the decline is not only a matter of customers who left: even those who stayed place a smaller share of their orders there.

### 7.3.6 Five pitfalls of causal reasoning

Even with good tests, five mistakes keep coming back.

- **Confirmation bias.** You look for figures that support the story already chosen, and stop as soon as you find some. The remedy is to **state first** what would refute the hypothesis, as we did for H1 and H2.
- **"After this, therefore because of this."** The Website grew **at the same time** as the Shop declined: a coincidence in time does not prove that one caused the other. Both may share a common cause (a change in habits, a season).
- **Multiple causes.** A variance almost always has **several** causes, of different weights. Looking for "the" cause is a trap; look for **the main causes** and put a figure on their share when possible (that is the role of the breakdown).
- **The comforting single cause.** "It is the weather" is comfortable because it calls for no action. A cause nobody can do anything about is suspect: it must pass the same tests as the others.
- **Missing data.** Absence of evidence is not evidence of absence: for the stockouts, we did not conclude that "this is not the cause", we concluded that **the test is impossible** with the current data.

When you **can** act, the best evidence of causation is an **experiment**: an A/B test (chapter 2) assigns the customers or the stores at random, and removes selection bias in one stroke. An after-the-fact variance analysis cannot do that: it **informs** a decision, it does not **prove** it right.

### 7.3.7 Writing the conclusion

The conclusion of a variance analysis is presented as a **table of hypotheses**, with a **status** for each one, so that the reader sees what is established and what is not.

| Hypothesis | Test | Result | Status |
|---|---|---|---|
| H1 rain | rainy days, 2025 versus 2024 | fewer rainy days in 2025 | **rejected** (it would have worked the other way) |
| H2 promotions | promotion days | identical | **rejected** |
| H3 stockouts | stockout rate in 2025 | 7.4% of product-days; no comparison possible | **unproven** |
| H4 shift to the Website | Shop share among the same customers | −3.9 points, interval from −5.7 to −2.0 | **likely** |
| H5 unrealistic budget | assumed growth versus history | +4% assumed, −5.6% observed the year before | **established** (it is a fact about the budget) |
| H6 purchase cost | assumed versus actual increase | +3.1% assumed, +0.8% actual | **established** (with the costs in the file) |
| H7 price increase | price ratio for a given product | ratio of 1.03 for the whole catalog | **established** |

To this we add **what we do not know** and **what it would take to know it**: a history of stockouts for 2024, purchase costs with their dates, a breakdown of the shift (which customers, which products), a control group if an action is tested.

### 7.3.8 From finding to action

A variance analysis that leads to no decision was useless. We propose **actions proportionate to the level of certainty**: an established cause justifies a change of method; a likely cause, a test or some monitoring; an unproven cause, data collection.

| Action | Cause addressed | Metric to follow | When |
|---|---|---|---|
| Budget by channel, with a growth rate specific to each | H5 | each channel's variance from budget | next budget |
| Assume the previous year's purchase cost, unless a contract says otherwise | H6 | actual unit cost versus budget | next budget |
| Track the share of orders by channel and by customer | H4 | the Shop's share among repeat customers | every month |
| Keep a history of stockouts | H3 | stockout rate by product | starting now |

> ✅ **Key takeaways.** Going from "where" to "why" takes **refutable hypotheses** and **tests**, not stories. An honest conclusion classifies each hypothesis (rejected, likely, established, unproven), says what is missing, and proposes actions **proportionate** to the certainty. Often, the root cause of a variance lies in the **budget** itself.

> 📒 **Practice.** Workbook, chapter 7: applications 7.5 and 7.6, exercises 7.8 to 7.10.


## Chapter 7 summary

You can now:

- **read a variance** with its measure, its basis, and its direction (favorable or unfavorable), **split it** by category and by channel, set a **materiality threshold**, and recognize the pitfalls (offsetting variances, a fragile budget, periods that do not match);
- **break down** a revenue or margin variance into **volume, mix, and price** (or cost) effects that add up exactly to the total variance, **check** the identity, present it as a **waterfall**, and know how much the convention and the level of detail matter;
- **find the causes**: state the variance, list the causes (fishbone diagram, five whys), formulate **refutable hypotheses**, **test** them with the data, classify them (rejected, likely, established, unproven), conclude honestly, and propose proportionate actions.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.6 and exercises 7.1 to 7.10.

The thread running through the chapter fits in one sentence: **a variance is located by calculation, but it is explained only by tested hypotheses**, and the root cause is sometimes the budget itself. Chapter 8 changes the question: instead of explaining a variance, it asks **which items really matter** (Pareto and ABC analysis) and **how to see where you stand** compared with others (benchmarking).


---

# Chapter 8: ➕ Pareto, ABC Analysis, and Benchmarking

> "Counting everything is pointless: you need to know what counts, and compared with whom."

> 🧭 **Supplementary chapter.** It is optional: the rest of the volume does not rely on it. It presents two **prioritization** tools that are widely used in business: ranking what weighs the most (Pareto, ABC), and seeing where you stand relative to reference points (benchmarking).

The owner comes back with a two-headed question: "*Which products really matter to the shop, and where should I put my energy and my stock? And, deep down, am I doing well compared with the other shops in my industry?*"

The first question is a matter of **concentration**: do a few products, a few customers, make up most of the revenue? The second is a matter of **comparison**: a number is neither good nor bad in itself, only relative to a reference. Both have the same trap: giving a clear-cut, reassuring answer that is **simpler than what the data allow**.

## The path through this chapter

- **8.1 Pareto and ABC analysis**: draw a Pareto curve, test the "80/20" rule on products, customers, and returns, build classes A, B, and C, cross them with margin and with the regularity of demand, and avoid the pitfalls.
- **8.2 Internal and external benchmarking**: compare channels, categories, and months with one another, then the shop with its industry (with **fictitious** data), read a positioning, and decide what to do about a gap.

## The chapter's data

We use the shop's orders, order lines, products, returns, and customers (2023–2025), as well as the website's sessions, the income statement and the balance sheet, the deliveries, and the daily stock to calculate indicators. The file `industry_benchmark.csv` gives, for twelve indicators, a **median** and two **quartiles** for an industry: these numbers are **fictitious**, made up for the exercise, and describe no real industry. All the data are **simulated**; the built-in truth is in the docstring of `build/analysis_data_a3.py`.


## 8.1 Pareto and ABC analysis

### 8.1.1 An observation, not a law

At the end of the 19th century, the economist Vilfredo Pareto observed that about 80% of a country's land belonged to about 20% of its inhabitants. The **Pareto principle**, or "80/20 rule", has kept his name: *a small share of the causes produces the largest share of the effects*. In business, it comes in many versions: 20% of the products make 80% of the revenue, 20% of the customers 80% of the sales, 20% of the defects 80% of the complaints.

It is an **empirical observation**, not a law: the proportions 80 and 20 are an order of magnitude that is often met, and sometimes very far from reality. Serious analysis does not **assume** the rule, it **measures** it. That is the first job of this chapter.

### 8.1.2 Calculating a Pareto curve

The calculation takes three moves: **rank** the items from largest to smallest, **accumulate** their share of the total value, and **compare** it with the cumulative share of items. The chapter's `pareto` function does these three things. Let us apply it to 2025 revenue by product, by customer, and to the amounts refunded by product.

```python
product_rev = l25.groupby("product_id")["amount"].sum()
customer_rev = l25.groupby("customer_id")["amount"].sum()
returns_2025 = l25[l25["returned"]].merge(ret[["line_id", "refund_amount"]], on="line_id")
refunded = returns_2025.groupby("product_id")["refund_amount"].sum()
curves = {"products (revenue)": O.pareto(product_rev),
          "customers (revenue)": O.pareto(customer_rev), "products (refunds)": O.pareto(refunded)}
for name, d in curves.items():
    top20 = d.loc[d["item_share"] <= 20, "cum_share"].max()
    n80 = int((d["cum_share"] < 80).sum() + 1)
    print(f"{name:20s} {len(d):5d} items | the top 20% make {top20:5.1f}% | "
          f"for 80% of the value: {n80} items ({n80 / len(d) * 100:.0f}%)")
```
<!--output-->
```text
products (revenue)     120 items | the top 20% make  51.0% | for 80% of the value: 56 items (47%)
customers (revenue)   3875 items | the top 20% make  51.8% | for 80% of the value: 1753 items (45%)
products (refunds)     120 items | the top 20% make  53.2% | for 80% of the value: 54 items (45%)
```

**Reading the result.** None of the three curves follows the 80/20 rule. The 20% best-selling products make **51.0%** of revenue, the 20% of customers who spend the most **51.8%**, and the 20% most refunded products **53.2%** of refunds. To reach 80% of revenue, it takes 56 products out of 120 (47%) and 1,753 customers out of 3,875 (45%), counting only the customers who bought in 2025. Concentration exists, but it is closer to "50/20" than to "80/20": the customer base and the catalog are fairly balanced. Checking before believing is exactly the point.


![Pareto curves: products, customers, and refunds. The dashed diagonal would represent a perfectly equal distribution; the thin lines mark 20% of the items and 80% of the value.](figures/ch08-pareto.png)

### 8.1.3 ABC analysis

**ABC** analysis turns the curve into **classes for action**. You rank the items by decreasing value and draw two thresholds on the cumulative share, classically 80% and 95%:

- **A**: the items that, taken together, make the first 80 percent of the value;
- **B**: those that bring the next 15 percent;
- **C**: those that bring the last 5 percent.

The `abc_classes` function applies the rule: an item is in A as long as the cumulative share **before it** is below 80%, in B up to 95%, in C after that.

```python
abc = O.abc_classes(product_rev)
total_rev = product_rev.sum()
tab = pd.DataFrame({"products": abc.value_counts(),
                    "share of products %": (abc.value_counts() / len(abc) * 100).round(1),
                    "share of revenue %": (product_rev.groupby(abc).sum() / total_rev * 100).round(1)})
tab = tab.sort_index()
print(tab.to_string())
```
<!--output-->
```text
   products  share of products %  share of revenue %
A        56                 46.7                80.6
B        32                 26.7                14.6
C        32                 26.7                 4.8
```

**Reading the result.** Class A has 56 products (46.7% of the catalog) for 80.6% of revenue; class B, 32 products for 14.6%; class C, 32 products for 4.8%. Class A remains **large**: there is no handful of products to protect, but nearly half of the catalog.

> 💡 **Intuition.** The thresholds 80 and 95 are **conventions**, not constants of nature. What matters is the idea: separating what weighs a lot (to protect), what weighs a fair amount (to monitor), and what weighs little (to question). Changing them (70-90, 85-98) is legitimate, provided you say so.

### 8.1.4 What sets the classes apart

A class is only of interest if it **tells you something**: do its items differ from the others in margin, in returns, in category? (The prices include sales tax at an example rate of 20%: dividing by 1.2 brings revenue back to its value before tax.)

```python
a = l25.assign(abc=l25["product_id"].map(abc))
profile = a.groupby("abc").agg(revenue=("amount", "sum"), margin=("margin", "sum"),
                               lines=("line_id", "size"), returns=("returned", "sum"),
                               price=("unit_price", "mean"))
profile["margin rate %"] = (profile["margin"] / (profile["revenue"] / 1.2) * 100).round(1)
profile["return rate %"] = (profile["returns"] / profile["lines"] * 100).round(1)
profile["average price"] = profile["price"].round(1)
print(profile[["margin rate %", "return rate %", "average price"]].to_string())
print(pd.crosstab(a.drop_duplicates("product_id")["abc"],
                  a.drop_duplicates("product_id")["category"]).to_string())
```
<!--output-->
```text
     margin rate %  return rate %  average price
abc                                             
A             38.0            6.3           52.0
B             37.3            6.0           23.0
C             39.6            6.7           10.4
category  Bath  Cookware  Décor  Garden  Home  Stationery
abc                                                      
A            4        12     14      12    14           0
B            9         4      4       4     5           6
C            7         4      2       4     1          14
```

**Reading the result.** The classes **differ neither in margin** (38.0%, 37.3%, and 39.6%) **nor in returns** (6.3%, 6.0%, and 6.7%), but in **average price** (\$52, \$23, and \$10) and in **category**: Stationery supplies 14 of the 32 C products and no A product, whereas Décor and Home bring 14 A products each. The ranking by revenue mostly reflects the **price** of the product.

### 8.1.5 Rank on revenue or on margin?

Ranking by revenue is the default choice, but it is not the most **useful**: a product that makes a lot of revenue at a very low margin weighs less than it seems. We redo the analysis on **margin** and cross the two rankings.

```python
product_margin = l25.groupby("product_id")["margin"].sum()
abc_margin = O.abc_classes(product_margin)
crossed = pd.crosstab(abc.rename("revenue class"), abc_margin.rename("margin class"))
print(crossed.to_string())
change = abc[(abc != abc_margin.reindex(abc.index))]
print("products whose class changes:", len(change), "out of", len(abc))
```
<!--output-->
```text
margin class    A   B   C
revenue class            
A              50   6   0
B               4  26   2
C               0   2  30
products whose class changes: 14 out of 120
```

**Reading the result.** Fourteen products out of 120 change class when you go from revenue to margin: six products that are A in revenue are B in margin, four B are A, two B are C, and two C are B. A large majority stays in its class: here, the two criteria are close, because margin rates vary little from one product to another.

### 8.1.6 Adding the regularity of demand: ABC-XYZ

Two products in the same class A can sell very differently: one sells **steadily** every month, the other in bursts (a peak in December). For managing stock, **regularity** matters as much as volume. **XYZ** analysis classifies products by the **coefficient of variation** of their monthly sales (the standard deviation divided by the mean): X (regular demand), Y (variable), Z (irregular).

```python
monthly = l25.groupby(["product_id", "month"])["quantity"].sum().unstack(fill_value=0)
cv = monthly.std(axis=1) / monthly.mean(axis=1)
xyz = pd.cut(cv, [0, 0.45, 0.60, 10], labels=["X", "Y", "Z"], right=False)
print("coefficient of variation: median", round(cv.median(), 2), "| min", round(cv.min(), 2),
      "| max", round(cv.max(), 2))
print(pd.crosstab(abc.rename("ABC"), xyz.rename("XYZ")).to_string())
```
<!--output-->
```text
coefficient of variation: median 0.48 | min 0.25 | max 0.88
XYZ   X   Y   Z
ABC            
A    23  21  12
B    16   8   8
C    13  13   6
```

**Reading the result.** The monthly demand for the products is fairly regular: the coefficient of variation has a median of 0.48 (from 0.25 to 0.88). Among the 56 A products, 23 are X (regular), 21 Y, and 12 Z (irregular): these twelve products are the ones that need the most planning, whereas AX products are simpler to manage. Irregular does not mean unpredictable: nine of these twelve products peak in December. A known season is handled by ordering earlier; safety stock covers what remains unforeseen.

The thresholds of the coefficient of variation (here 0.45 and 0.60) are chosen **from the observed distribution**: the "classic" thresholds separate nothing when all the products share the same seasonality, as they do here. Crossing the two classifications gives **nine cells**, each calling for a policy: an AX product needs excellent **availability** and lean stock; an AZ product needs safety stock or fast replenishment; a CZ product is a candidate for being dropped or made to order.

### 8.1.7 The pitfalls of ABC analysis

**The period.** A class is a **snapshot**. A product launched during the year, or a seasonal one, is badly classified over twelve months. At the very least, you need to check the **stability** of the classes from one year to the next before deciding.

```python
abc_24 = O.abc_classes(lg[lg["year"] == 2024].groupby("product_id")["amount"].sum())
moves = pd.crosstab(abc_24.rename("2024 class"), abc.reindex(abc_24.index).rename("2025 class"))
print(moves.to_string())
still_a = abc_24[abc_24 == "A"].index.isin(abc[abc == "A"].index)
print(f"A products in 2024 still A in 2025: {still_a.mean():.1%}")
```
<!--output-->
```text
2025 class   A   B   C
2024 class            
A           54   1   0
B            2  30   1
C            0   1  31
A products in 2024 still A in 2025: 98.2%
```

**Reading the result.** Of the 55 A products of 2024, 54 were still A in 2025 (98.2%); two B products move up to A, and one A moves down to B.

Here, the classes are very stable, because the popularity of the products was built to be constant in the simulated data. In real life, changes of class are frequent, and **their number is information in itself** (a fast-moving product range, fashions).

**The thresholds.** The number of products in class A depends on the threshold, sometimes a great deal.

```python
for s in ((70, 90), (80, 95), (90, 98)):
    c = O.abc_classes(product_rev, thresholds=s)
    print("thresholds", s, "->", c.value_counts().sort_index().to_dict())
```
<!--output-->
```text
thresholds (70, 90) -> {'A': 43, 'B': 31, 'C': 46}
thresholds (80, 95) -> {'A': 56, 'B': 32, 'C': 32}
thresholds (90, 98) -> {'A': 74, 'B': 28, 'C': 18}
```

**Reading the result.** The number of products in class A goes from **43** (thresholds 70/90) to **74** (thresholds 90/98): the threshold is a **choice that changes the numbers**, not a detail.

**Products with no history, and ties.** A product with no sales does not appear in the ranking: add it explicitly to class C, unless it has just been launched (in that case, track it separately until it has a history). Two products of equal value on the border between two classes may be treated differently because of the sort order: know it, and write it down.

**Revenue is not value.** We saw it in 8.1.5: a class A in revenue is not always a class A in margin, and the **margin net of costs** (storage, returns, discounts) can change the ranking again. The right criterion depends on the decision to be made.

### 8.1.8 A single number for concentration: the Gini coefficient

Saying "the top 20% make 51%" is telling, but it depends on the 20% threshold. A single number sums up the **whole** curve: the **Gini coefficient**. It compares the cumulative curve with a perfectly equal distribution: it is 0 when all the items weigh the same, and gets closer to 1 when a single item weighs almost everything. (It is twice the area between the diagonal and the Lorenz curve, the "increasing" version of the Pareto curve.)

```python
print("Gini: products (revenue)", round(O.gini(product_rev), 2), "| customers (revenue)",
      round(O.gini(customer_rev), 2), "| products (refunds)", round(O.gini(refunded), 2))
print("landmark: 4 items weighing 1, 1, 1, 1 ->", round(O.gini([1, 1, 1, 1]), 2),
      "| weighing 0, 0, 0, 4 ->", round(O.gini([0, 0, 0, 4]), 2))
```
<!--output-->
```text
Gini: products (revenue) 0.48 | customers (revenue) 0.49 | products (refunds) 0.5
landmark: 4 items weighing 1, 1, 1, 1 -> 0.0 | weighing 0, 0, 0, 4 -> 0.75
```

**Reading the result.** The three concentrations are almost identical (Gini of 0.48, 0.49, and 0.50): moderate, far from the theoretical maximum ($1-1/n$, that is, 0.75 for four items of which only one weighs everything). The four-item landmark helps to read the scale: 0 for an equal distribution, 0.75 when a single item out of four weighs everything.

The Gini coefficient lets you **compare concentrations** between periods, categories, or companies without choosing a threshold. A Gini that climbs from one year to the next signals a growing dependence on a few products or a few customers: a **risk**, not just a statistic.

### 8.1.9 Who are the A customers?

The same analysis applies to customers. Once the classes are built, we look at what sets the A customers apart: purchase frequency, order value, channel.

```python
customer_abc = O.abc_classes(customer_rev)
cl = l25.assign(abc=l25["customer_id"].map(customer_abc))
o25 = orders[orders["year"] == 2025]
n_orders = o25.assign(abc=o25["customer_id"].map(customer_abc)).groupby("abc").size()
by_class = cl.groupby("abc").agg(customers=("customer_id", "nunique"), revenue=("amount", "sum"))
by_class["share of customers %"] = (by_class["customers"] / by_class["customers"].sum() * 100).round(1)
by_class["share of revenue %"] = (by_class["revenue"] / by_class["revenue"].sum() * 100).round(1)
by_class["orders per customer"] = (n_orders / by_class["customers"]).round(2)
by_class["average order value"] = (by_class["revenue"] / n_orders).round(1)
website = cl[cl["channel"] == "Website"].groupby("abc")["amount"].sum()
by_class["website share %"] = (website / by_class["revenue"] * 100).round(1)
print(by_class[["customers", "share of customers %", "share of revenue %"]].to_string())
print(by_class[["orders per customer", "average order value", "website share %"]].to_string())
```
<!--output-->
```text
     customers  share of customers %  share of revenue %
abc                                                     
A         1753                  45.2                80.0
B         1060                  27.4                15.0
C         1062                  27.4                 5.0
     orders per customer  average order value  website share %
abc                                                           
A                   5.38                112.3             46.3
B                   2.08                 90.3             48.7
C                   1.23                 50.5             45.0
```

**Reading the result.** The 1,753 class A customers (45.2% of customers) make 80.0% of revenue, with **5.4 orders per customer** against 2.1 for the B and 1.2 for the C, and an average order value of \$112 against \$90 and \$51. They hardly differ in **channel** (the Website's share ranges from 45% to 49% depending on the class): what makes an A customer is first of all **purchase frequency**, then order value. Building loyalty among those who already order often is therefore an idea to test before trying to draw them to a particular channel. It is not proof: the class is built on the year's spending, and an A customer of 2025 will not necessarily remain one.

### 8.1.10 The long tail: what is the bottom of the catalog worth?

Class C products make **5%** of revenue: should they be dropped? The answer is not in the class, it is in the **basket**. A C product may be bought **with** A products (it completes the order) or **alone**. If you drop a product that customers buy with others, you risk losing the other sales too.

```python
baskets = l25.assign(abc=l25["product_id"].map(abc)).groupby("order_id")["abc"].agg(lambda s: set(s))
with_c = baskets[baskets.map(lambda e: "C" in e)]
amounts = l25.groupby("order_id")["amount"].sum()
print(f"orders with at least one C product: {len(with_c)} out of {len(baskets)} "
      f"({len(with_c) / len(baskets):.1%})")
print(f"among them, also with an A product: {with_c.map(lambda e: 'A' in e).mean():.1%} | "
      f"revenue of these orders: {amounts[with_c.index].sum() / amounts.sum():.1%} of the total")
```
<!--output-->
```text
orders with at least one C product: 4425 out of 12946 (34.2%)
among them, also with an A product: 70.7% | revenue of these orders: 31.7% of the total
```

**Reading the result.** A third of the orders (34.2%) contain at least one C product, and 70.7% of those also contain an A product. These orders represent **31.7%** of total revenue, more than six times the 4.8% that C products weigh themselves: this is the **most** that would be put at stake by dropping the whole of class C, not a forecast, since many customers would still buy the rest. And 70.7% does not prove that C products attract A products: 81.2% of all orders contain an A product.


So a C product weighs little **in itself**, but the orders that contain it weigh much more: the decision criterion is not the product's revenue, it is what the shop **would lose** if it disappeared, which a basket analysis (or a test) can measure.

### 8.1.11 From classes to decisions

The following table links each decision to the classes, with the precaution it needs.

| Decision | What the classes say | Precaution |
|---|---|---|
| **Stock** | A: maximum availability, close monitoring; C: minimal stock | Cross with regularity (XYZ) and supplier lead times |
| **Product range** | C (especially CZ): candidates for being dropped | A C product may **attract** or **complete** A products (check the baskets) |
| **Sales effort** | A products and A customers: build loyalty, protect | Do not neglect the B, which can become A |
| **Quality** | Pareto of returns: deal first with the products that concentrate the refunds | Distinguish avoidable returns from returns of convenience |

> ✅ **Key takeaways.** Pareto is something you **measure**: here the 20% best-selling products do not make 80% of revenue. ABC analysis turns it into classes for action; you cross them with **margin** and **regularity**; you check their **stability**; and you do not drop a C product without having looked at what it brings to the basket.

> 📒 **Practice.** Workbook, chapter 8: applications 8.1 to 8.4 and exercises 8.1 to 8.6.


## 8.2 Internal and external benchmarking

### 8.2.1 Compare yourself, with whom?

An isolated number says almost nothing: is a return rate of 6.3% good? You only know **by comparing it**. *Benchmarking* means seeing where you stand relative to reference points. There are three kinds.

- **Internal**: compare parts of the company with one another (channels, categories, periods). The definitions are the same and the data are close at hand: it is the most **reliable** comparison.
- **External, by industry**: compare with industry statistics (median, quartiles). It places the company in its market, but the definitions and the scopes are rarely identical.
- **Competitive or functional**: compare with a specific competitor, or with the best practice for a function (logistics, for example), even outside the industry. It is richer and harder: the data are missing.

### 8.2.2 Internal benchmarking

Comparing the **channels** with one another reveals differences in behavior without any assumption about the outside world.

```python
a = l25.copy()
orders25 = orders[orders["year"] == 2025]
internal = a.groupby("channel").agg(revenue=("amount", "sum"), margin=("margin", "sum"),
                                    lines=("line_id", "size"), returns=("returned", "sum"))
internal["orders"] = orders25.groupby("channel").size()
internal["average order value"] = (internal["revenue"] / internal["orders"]).round(1)
internal["margin rate %"] = (internal["margin"] / (internal["revenue"] / 1.2) * 100).round(1)
internal["return rate %"] = (internal["returns"] / internal["lines"] * 100).round(1)
print(internal[["average order value", "margin rate %", "return rate %"]].to_string())
```
<!--output-->
```text
         average order value  margin rate %  return rate %
channel                                                   
Shop                   103.1           38.0            3.3
Social                 102.4           38.1            6.9
Website                101.6           37.9            8.8
```

**Reading the result.** The three channels have almost the same average order value (from \$101.6 to \$103.1) and the same margin rate (from 37.9% to 38.1%), but **very different return rates**: 3.3% in the Shop, 6.9% on Social, 8.8% on the Website. The internal comparison points straight to the place to look.

In the same way, you can compare **categories** (margin rate, return rate) or **months** (a seasonal index). The rule is to compare what is **comparable**: the average order value of one channel with another, yes; December's revenue with February's, not without correcting for seasonality (chapter 5).

```python
cat = a.groupby("category").agg(revenue=("amount", "sum"), margin=("margin", "sum"),
                                lines=("line_id", "size"), returns=("returned", "sum"))
cat["margin rate %"] = (cat["margin"] / (cat["revenue"] / 1.2) * 100).round(1)
cat["return rate %"] = (cat["returns"] / cat["lines"] * 100).round(1)
print(cat[["margin rate %", "return rate %"]].sort_values("return rate %").to_string())
```
<!--output-->
```text
            margin rate %  return rate %
category                                
Stationery           36.9            6.0
Cookware             37.3            6.2
Décor                39.7            6.3
Bath                 35.1            6.3
Home                 37.9            6.3
Garden               38.3            6.6
```

**Reading the result.** The margin rate varies from 35.1% (Bath) to 39.7% (Décor), whereas the return rates of the categories are almost identical (from 6.0% to 6.6%): the difference in returns comes from the **channel**, not from the category.

### 8.2.3 External benchmarking: the industry's numbers

The file `industry_benchmark.csv` gives, for twelve indicators, the industry **median** and its two **quartiles**: a quarter of the companies are below the first quartile, a quarter above the third, half in between. **These numbers are fictitious.** We calculate the shop's indicators for 2025 with the same definition as the file (the chapter's `shop_indicators` function), then we **position** them.

```python
ind = O.shop_indicators(D, 2025)
pos = O.position(ind, industry)
view = pos[["indicator", "value", "industry_median", "quartile_1", "quartile_3", "std_gap",
            "verdict"]].copy()
view[["value", "std_gap"]] = view[["value", "std_gap"]].round(2)
print(view.to_string(index=False))
```
<!--output-->
```text
                        indicator  value  industry_median  quartile_1  quartile_3  std_gap             verdict
   Gross margin rate (before tax)  37.96             38.0        33.0        42.0    -0.01 close to the median
              Return rate (lines)   6.29              5.5         3.5         8.5     0.21 close to the median
              Average order value 102.33             92.0        70.0       118.0     0.29           favorable
          Website conversion rate   4.78              2.6         1.8         3.8     1.47           favorable
         Website share of revenue  46.63             35.0        20.0        50.0     0.52             neutral
    Inventory turnover (per year)   4.23              4.2         3.0         5.8     0.01 close to the median
                    Stockout rate   7.36              4.0         2.0         7.0     0.91         unfavorable
               On-time deliveries  73.47             92.0        86.0        96.0    -2.50         unfavorable
        Customer acquisition cost 115.37             18.0        11.0        27.0     8.21         unfavorable
    Customers active at 12 months  64.58             42.0        30.0        55.0     1.22           favorable
Staff costs as a share of revenue  12.78             24.0        19.0        29.0    -1.51           favorable
```

**Reading the result.** Four indicators are favorable (average order value, website conversion, active customers, staff costs), three are close to the median (margin, returns, turnover), one is neutral (Website share), and three are unfavorable: the stockout rate, on-time deliveries, and the acquisition cost. The largest gaps are those of the **acquisition cost** (+8.2 standard deviations) and **on-time deliveries** (−2.5), then, tied, the **staff costs** (−1.5) and **conversion** (+1.5): values this extreme are suspicious before they are spectacular (8.2.5).

For each indicator, we read three things: **where** the shop stands (below the first quartile, within the range, above the third), **by how much** (the **standardized gap**: the gap to the median divided by a robust standard deviation, estimated by the interquartile range divided by 1.349; a gap of 1 means "one standard deviation above the median"), and **in which direction** it is good or bad. The direction is essential: a return rate **lower** than the median is favorable, a **lower** conversion is unfavorable, and the Website's share of revenue is a matter of **strategy**, neither good nor bad.

The missing indicator is the **email unsubscribe rate**: we have no data on unsubscribes, and this is a good example of a comparison that is **impossible** for want of a measurement. We do not make it up.

### 8.2.4 Reading a positioning

A table of a dozen rows is hard to read; a figure helps. The "radar" chart (spider web) is popular but misleading: the order of the axes changes the shape, and the areas have no meaning. We prefer an **interquartile band** per indicator, with the shop's value as a dot.


![Positioning of the shop relative to the industry: for each indicator, the blue band is the industry's interquartile range (from the first to the third quartile), the gray line is the median, and the dot is the shop's value, green if favorable, red if unfavorable, orange if neutral, blue if close to the median. The acquisition cost, far too large for the scale, is brought back to the edge of the figure: its real gap is given in the table.](figures/ch08-positioning.png)

### 8.2.5 Comparability: three "gaps" that are gaps in definition

Before concluding that the shop is "very good" or "very bad" on an indicator, you must check that you are **comparing the same thing**. Three indicators in the table above are suspicious.

- The **customer acquisition cost**: the shop calculated it by dividing the **whole** marketing budget (including loyalty actions and emails to existing customers) by the number of **new** customers who signed up during the year. The industry may calculate it by paid channel, or on the customers **actually acquired** through advertising. The numerator and the denominator are not the same. (Exercise 8.8 in the workbook shows that a narrower definition does not, for all that, bring the number closer to the median: a gap can be **both** partly artificial and partly real.)
- **On-time deliveries**: the proportion depends on the **promised time**. The shop promises six days; a competitor that promises ten days will be "on time" more often, without delivering any faster.
- **Staff costs as a share of revenue**: the shop's income statement contains only its own salaries, whereas an industry number generally includes all of a company's staff costs, warehouse and head office included.

```python
view2 = pos.set_index("indicator")[["value", "industry_median"]].round(1)
view2["ratio to the median"] = (view2["value"] / view2["industry_median"]).round(2)
print(view2.loc[["Customer acquisition cost", "On-time deliveries",
                 "Staff costs as a share of revenue"]].to_string())
```
<!--output-->
```text
                                   value  industry_median  ratio to the median
indicator                                                                     
Customer acquisition cost          115.4             18.0                 6.41
On-time deliveries                  73.5             92.0                 0.80
Staff costs as a share of revenue   12.8             24.0                 0.53
```

**Reading the result.** The acquisition cost is **6.4 times** the industry median, on-time deliveries 80% of the median, staff costs 53%. These are the three indicators furthest from it, and they are also three indicators whose **definition** differs: before concluding that there is a problem (or a feat), the definition has to be aligned.

Other checks are systematic: the **period** (twelve rolling months or a calendar year?), the **size** (a shop with a few hundred thousand dollars of revenue compares poorly with a chain), the **scope** (all channels or only the web?), and the **source** (who produced the industry's numbers, on which sample?).

### 8.2.6 What should you do about a gap with the industry?

A gap with the industry is a **question**, not a verdict. Three filters, in order.

1. **Is it comparable?** If the definition differs, correct the definition before worrying.
2. **Does it matter, and in which direction?** An unfavorable gap of a fraction of a standard deviation on a secondary indicator does not deserve an action. An unfavorable gap of more than one standard deviation on a central indicator does.
3. **Can you act on it?** Then move on to the tools of chapter 7: break down, form hypotheses, test.

```python
priority = pos[pos["verdict"] == "unfavorable"].assign(size=lambda d: d["std_gap"].abs())
priority = priority.sort_values("size", ascending=False)
print(priority[["indicator", "std_gap", "position"]].round(2).to_string(index=False))
```
<!--output-->
```text
                indicator  std_gap               position
Customer acquisition cost     8.21 above the 3rd quartile
       On-time deliveries    -2.50 below the 1st quartile
            Stockout rate     0.91 above the 3rd quartile
```

**Reading the result.** The three unfavorable gaps are the acquisition cost (8.21 standard deviations), on-time deliveries (−2.50), and the stockout rate (0.91). The first two are the ones whose definition is suspicious (8.2.5); the third, **7.4%** of product-days out of stock against a median of 4.0% and a third quartile of 7.0%, is the least suspicious (even though it is measured only on the twenty products whose stock is tracked), and it agrees with the finding of chapter 7 (stockouts concentrated in November and December). It is the natural candidate for a deeper analysis.

This list ranks the **unfavorable** gaps, but it does not take comparability into account: it is up to you to set aside those that come from a different definition (8.2.5) before turning them into an action plan.

> ⚠️ **Pitfall.** "Being at the median" is not a goal. A shop may have good strategic reasons to be **above** the industry on one indicator (faster delivery that costs more) and **below** it on another. Benchmarking **informs** choices, it does not **replace** them.

### 8.2.7 Comparing yourself with yourself over time

The most honest reference is still **yourself last year**: same definition, same scope. We compare the 2025 indicators with those of 2024 (when the data exist for both years).

```python
i24, i25 = O.shop_indicators(D, 2024), O.shop_indicators(D, 2025)
evo = i24.merge(i25, on=["indicator", "direction"], suffixes=(" 2024", " 2025")).dropna()
evo["change %"] = (evo["value 2025"] / evo["value 2024"] - 1).mul(100).round(1)
evo["reading"] = np.where(evo["direction"] == 0, "neutral",
                          np.where(np.sign(evo["change %"]) * evo["direction"] > 0, "favorable",
                                   "unfavorable"))
print(evo[["indicator", "value 2024", "value 2025", "change %",
           "reading"]].round(1).to_string(index=False))
```
<!--output-->
```text
                        indicator  value 2024  value 2025  change %     reading
   Gross margin rate (before tax)        36.2        38.0       4.9   favorable
              Return rate (lines)         5.8         6.3       7.8 unfavorable
              Average order value        98.9       102.3       3.5   favorable
         Website share of revenue        42.2        46.6      10.4     neutral
    Inventory turnover (per year)         4.3         4.2      -1.9 unfavorable
               On-time deliveries        73.6        73.5      -0.1 unfavorable
        Customer acquisition cost        90.1       115.4      28.1 unfavorable
    Customers active at 12 months        64.8        64.6      -0.4 unfavorable
Staff costs as a share of revenue        13.1        12.8      -2.4   favorable
```

**Reading the result.** The margin rate improves from 36.2% to 38.0% (+1.8 points, that is, +4.9% in relative terms) and the average order value from \$98.9 to \$102.3 (+3.5%); the Website's share gains more than four points. But the return rate **gets worse** (from 5.8% to 6.3%, and more than half of this rise comes from the growing weight of the Website, where returns are more frequent), the **acquisition cost** rises by 28% (from \$90 to \$115), and on-time deliveries **stagnate** (73.6%, then 73.5%). The table labels the slightest decline "unfavorable": changes of −0.1% or −0.4% are only noise. Unlike the gap with the industry, this rise in the acquisition cost is a comparison with **the same definition**: it is a signal to take seriously, far more than the difference in level with an industry median.


An indicator that **gets worse** while it is "good" relative to the industry calls for vigilance; an indicator that is "bad" but **improving** calls for monitoring rather than an emergency plan. Position (the industry) and trajectory (yourself) are read **together**.

### 8.2.8 A benchmark dashboard

A comparison that is never repeated is useless. Turn it into a simple **dashboard**, updated every quarter, with **five columns**: the indicator (and its written definition), the shop's value, the reference (industry, previous year), the verdict (favorable, unfavorable, close, neutral), and the **owner** of the indicator, the person who answers for it. Two rules keep it useful: **few** indicators (eight to twelve, as here) so that people really read them, and a periodic **review** of the definitions, because an indicator whose definition drifts silently makes every comparison wrong.

### 8.2.9 Best practices and limits

- **Write down the definitions** of each indicator (numerator, denominator, period, scope) before comparing.
- **Compare distributions**, not just averages: the median and the quartiles tell you where you stand among the others.
- **Keep the internal comparison** as the main reference: it is the most reliable and the most actionable.
- **Date** the external numbers and cite their source; when in doubt, ask for the definition.
- **Limits**: industry statistics lump together very different companies; a comparison at one point in time says nothing about the **trajectory**; and a "better" indicator is not always a **cause** of better results.

> ✅ **Key takeaways.** Compare **internally** first, then with the **industry** and its quartiles. Read the position, the **standardized gap**, and the **direction**. Before concluding, check that you are comparing the **same definition**, the same period, and the same scope: several "gaps" come from the definition, not from performance.

> 📒 **Practice.** Workbook, chapter 8: application 8.5 and exercises 8.7 to 8.9.


## Chapter 8 summary

You can now:

- **draw and read** a Pareto curve, and **test** the 80/20 rule on products, customers, and returns instead of assuming it;
- **build** an ABC analysis (classes at 80% and 95% of the value), characterize the classes, **cross** them with margin and with the regularity of demand (ABC-XYZ), and check their **stability** and their sensitivity to the thresholds;
- **link** the classes to decisions (stock, product range, sales effort, quality), knowing the precautions each one needs;
- **compare internally** (channels, categories, months), then **with the industry** (median, quartiles, standardized gap, favorable or unfavorable direction), and **check comparability** (definitions, promised time, scope) before concluding;
- **turn** a gap with the industry into a question, then into an action plan with the tools of chapter 7.

> 📒 **Practice.** Workbook, chapter 8: applications 8.1 to 8.5 and exercises 8.1 to 8.9.

The common thread fits in one sentence: **prioritizing means measuring concentration and knowing where you stand, but with definitions and thresholds that you write down**. A rule like "80/20" or an industry median is only worth something if you know what it measures.


---

# Chapter 9: ➕ Financial Analysis

> 🧭 **Supplementary chapter.** This chapter is entirely optional: the rest of the volume does not assume it. It shows how an analyst reads the company's accounts, measures its profitability, and separates the costs that follow activity from those that do not.

> "Revenue is vanity, profit is sanity, cash is reality."


The owner asks the question at the end of the January meeting, tapping the sales sheet: "We sold **11% more** in 2025, and yet I have the feeling that we earn nothing. Where does the money go?"

It is a very good question, and the right answer is not "into expenses": it is a **chain of linked numbers**. Revenue does not turn straight into profit: it first pays for the goods, then the staff, the rent, the advertising, the delivery, the bank, and what is left is the income. Let us see what the accounts say.

```python
print("revenue before tax ($):", {int(a): fmt(v) for a, v in ann["revenue_before_tax"].items()})
print("revenue growth:", {int(a): fmt(v * 100, 1) + "%" for a,
                          v in ann["revenue_before_tax"].pct_change().dropna().items()})
print("operating income ($):", {int(a): fmt(v) for a, v in ann["operating_income"].items()})
print("operating income as a share of 2025 revenue:",
      fmt(ann.loc[2025, "operating_income"] / ann.loc[2025, "revenue_before_tax"] * 100, 1) + "%")
```
<!--output-->
```text
revenue before tax ($): {2023: '949,111', 2024: '991,218', 2025: '1,103,969'}
revenue growth: {2024: '4.4%', 2025: '11.4%'}
operating income ($): {2023: '16,953', 2024: '17,599', 2025: '39,879'}
operating income as a share of 2025 revenue: 3.6%
```

Revenue before tax grew by 11.4% in 2025 (after 4.4% in 2024), and operating income **more than doubled** (from \$17,599 to \$39,879, or +127%). Yet it makes up only **3.6%** of revenue: out of every \$100 sold before tax, \$3.60 stays in the business. The owner's impression is therefore well founded, and it needs explaining: that is the program of this chapter.

> ⚠️ **Warning: simulated and simplified accounts.** The accounts in this chapter are **made up** from the shop's sales: an example sales tax of 20%, already included in the shop's prices (in the United States, it is added on top at the register); purchases equal to the quantities sold multiplied by the purchase cost; net income **approximated** at 70% of operating income (to allow, roughly, for income tax and interest); a balance sheet that **balances by construction**. The real rules (chart of accounts, treatment of inventory, sales tax, depreciation, income tax) depend on **your country** and your company. This chapter teaches you to **read and question** accounts, not to prepare them, and nothing in it replaces the advice of an accountant.

## The path through this chapter

- **9.1 Reading an income statement and a balance sheet**: what each line measures, how to check that the accounts agree with the sales in the database, how to read a year and a month.
- **9.2 Profitability and ratios**: margins, return on equity, inventory turnover, payment periods, working capital requirement, liquidity, debt; comparison over time and with a fictitious industry.
- **9.3 Cost analysis and the break-even point**: fixed and variable costs estimated by regression, break-even point, margin of safety, operating leverage, profitability by channel and allocation keys, effect of an increase in price or in volume.

## The data for this chapter

> 📦 **The data.** `monthly_income_statement.csv` (36 months of the shop's accounts) and `annual_balance_sheet.csv` (2023 to 2025), the sales in the database (`orders.csv`, `order_lines.csv`, `products.csv`) to cross-check the accounts, `campaigns.csv` (marketing spend in 2025), and `industry_benchmark.csv` (**fictitious** median and quartiles for an industry). Everything is **simulated**; the built-in truths are in `build/analysis_data_a3.py`.


## 9.1 Reading an income statement and a balance sheet

Two documents sum up a company. The **income statement** tells **what happened over a period** (we sold, we spent, we made or lost money); the **balance sheet** takes a **snapshot on a date** (what the company owns and what it owes). An analyst must know how to read both, and above all how to **check that they tell the same story as the sales**.

### 9.1.1 The income statement: a waterfall

The income statement reads from top to bottom like a **waterfall**: we start from revenue, take away the costs in a set order, and each subtotal answers a question.

- **Revenue before tax** is what customers paid, minus the sales tax, which does not belong to the company.
- **Purchases of goods** are what was bought during the period. We correct them for the **stock change** (closing inventory minus opening inventory), because buying is not selling: if inventory has grown, part of the purchases has not been sold yet, and we **remove** that increase from the cost; if it has shrunk, we add the decrease. The result, purchases minus stock change, is the **cost of goods sold**.
- **Gross margin** is revenue minus the cost of goods sold: it is what is left to pay for everything else.
- **Operating expenses** (staff, rent, marketing, delivery, bank fees, depreciation, other) are paid out of the gross margin. What is left is the **operating income**.

> 💡 **Intuition.** Think of a pie. Revenue is the whole pie; the goods take a big piece of it (62% here); the gross margin is the rest; each expense takes a slice; the income is the last crumb. A bigger pie is not enough: what matters is what is left once every slice has been served.

Here is the gross margin of the last three years, in dollars.

```text
year                   2023     2024       2025
Revenue before tax  949,111  991,218  1,103,969
Purchases of goods  604,855  632,650    684,952
Stock change          1,624    1,803     -1,888
Gross margin        345,879  360,369    417,129
```

Let us check the line: in 2025, $1{,}103{,}969-684{,}952-1{,}888=417{,}129$. Gross margin **increases** by \$56,760 between 2024 and 2025, or 50 cents for each additional dollar of revenue. It remains to be seen what expenses do with it.

```text
year                   2023     2024     2025
Staff               128,930  129,781  141,121
Rent and utilities   61,200   61,200   64,800
Marketing            51,199   59,975   73,145
Delivery             23,109   26,940   31,517
Bank fees            17,084   17,842   19,872
Depreciation         22,800   22,800   22,800
Other costs          24,604   24,232   23,995
Total expenses      328,926  342,770  377,250
Operating income     16,953   17,599   39,879
```

Total expenses go from \$342,770 to \$377,250, which is **\$34,480 more** in one year. Gross margin gained \$56,760, expenses \$34,480: the difference, \$22,280, is the increase in operating income. This is the answer to the first half of the owner's question: **out of each additional dollar of revenue, only 19.8 cents are left** (22,280 / 112,751), because 50.3 cents of gross margin are eaten into by 30.6 cents of new expenses, including 11.7 cents of marketing and 10.1 cents of staff costs.

> ⚠️ **Pitfall: the word "margin."** The **markup rate** (margin divided by the **purchase cost**) and the **margin rate** (margin divided by the **selling price**) are two different things, and the two are often confused in conversation. An item bought for \$60 and sold for \$100 before tax has a markup rate of 66.7% and a margin rate of 40%. In this chapter, "gross margin rate" means gross margin **divided by revenue** (the margin rate, then), because it is the most useful one for comparing years; always state the denominator to the person reading you.

### 9.1.2 The balance sheet: what we own, what we owe

The balance sheet has two sides that **always balance**: the **assets** (what the company owns: equipment and fixtures, inventory, money owed by customers, cash) and the **liabilities and equity** (how all this is financed: equity, loans, debts to suppliers, and other debts). The equation, $\text{assets}=\text{liabilities}+\text{equity}$, is not a property of the company: it is a property of **accounting**, which records every transaction twice.

```text
year                  2023     2024     2025
Net fixed assets    95,000   87,200   79,400
Inventory          137,467  146,660  161,898
Receivables         27,682   28,911   32,199
Cash               119,231  119,698  134,754
Equity             161,867  174,186  202,102
Loan                90,000   75,000   60,000
Payables            70,566   73,809   79,911
Other liabilities   56,947   59,473   66,238
```

The first four lines are the assets, the last four the liabilities and equity. Each line has a meaning that is useful to the analyst:

- **net fixed assets** are long-lived goods (fixtures, equipment) minus their wear as recorded in the accounts: they fall by \$7,800 a year, while depreciation is \$22,800, from which we deduce about \$15,000 of new investment each year;
- **inventory** is goods bought but not yet sold: it is money tied up;
- **receivables** are sales not yet collected (not much here, since people pay in the shop or online);
- **cash** is the money available;
- **equity** is the money brought in by the owners, plus the profits kept in the business;
- the **loan** decreases by \$15,000 a year;
- **payables** are goods received but not yet paid for.

> 🧭 **In practice.** A balance sheet is read with an **order of magnitude in mind**: here, inventory (\$161,898 in 2025) weighs almost as much as cash and receivables combined, and annual revenue is about 2.7 times the balance sheet total (\$408,251). A shop is an **inventory** business before it is an equipment business.

### 9.1.3 Checking consistency: do the accounts say the same thing as the sales?

Before analyzing accounts, we make sure that they are **consistent with what we know from elsewhere**. This is the habit from Volume II (reconciliation) applied to accounting, and it takes two forms.

**The revenue in the income statement must be found again in the sales of the database**, apart from sales tax. The sales in the database all include tax; we divide them by 1.2 (the chapter's example sales tax) and compare, month by month.

```python
sales = O.monthly_sales(orders, lines)      # revenue before tax by month, rebuilt from the database
gap = inc.set_index("month")["revenue_before_tax"] - sales
print("months compared:", len(gap), "| largest absolute gap: $" + fmt(gap.abs().max(), 2))
```
<!--output-->
```text
months compared: 36 | largest absolute gap: $0.49
```

The 36 months agree to within **50 cents** (the accounts are rounded to the dollar). Had the gap been several percent, we would have had to search: a promotion counted wrongly, sales from another channel left out, a different tax rate.

**The balance sheet must balance.** We compute assets minus liabilities and equity, year by year.

```python
assets = bs["net_fixed_assets"] + bs["inventory"] + bs["receivables"] + bs["cash"]
liab_equity = bs["equity"] + bs["loan"] + bs["payables"] + bs["other_liabilities"]
print("assets - liabilities and equity ($):", {int(a): int(v) for a, v in (assets - liab_equity).items()},
      "| 2025 total: $" + fmt(assets[2025]))
```
<!--output-->
```text
assets - liabilities and equity ($): {2023: 0, 2024: 1, 2025: 0} | 2025 total: $408,251
```

The gap is zero in 2023 and 2025 and **\$1** in 2024: each line of the balance sheet is rounded to the dollar, and these roundings do not always cancel out. A rounding gap of one dollar is normal; a thousand dollars would not be.

> ⚠️ **A cross-check that fails: the stock change.** The two documents also meet through inventory: the stock change in the income statement should equal the difference between two inventories on the balance sheet. Here, the balance sheet gives $161{,}898-146{,}660=+15{,}238$ dollars in 2025, and the income statement −\$1,888. This is a **limit of our simulated accounts**: purchases are already computed from the quantities sold, and the small stock change is drawn at random. In real accounts, such a gap would have to be explained before any analysis, because it changes the gross margin directly.

> ✅ **Key takeaways.** An income statement reads like a waterfall (revenue → gross margin → operating income), a balance sheet like an equality (assets = liabilities + equity). Before any analysis, **cross-check**: revenue against the sales, the balance sheet against its own balance. A gap of a few dollars can be put down to rounding; beyond that, look for the cause.

### 9.1.4 Reading a year and reading a month

The 2025 waterfall can be read at a glance in the next figure.


![From 2025 revenue (\$1,104 thousand before tax) to operating income (\$40 thousand): the cost of goods (purchases net of the stock change) takes away \$687 thousand, then seven expenses each take away \$20 to \$141 thousand.](figures/ch09-waterfall-2025.png)

Purchases take 62.0% of revenue; staff 12.8%, marketing 6.6%, rent 5.9%, delivery 2.9%, depreciation 2.1%, other costs 2.2%, bank fees 1.8%. That leaves 3.6%. The reading is immediate: a **small change in a big item** (two points of margin on the goods, or \$22,080) brings in more than **removing a small item altogether** (bank fees, \$19,872). To earn more, the first question is "how can we improve what we earn on each item?" before "how can we cut the small expenses?".

The same statement, read **month by month**, reveals something else: the **season**.

```text
months with a loss: {2023: 5, 2024: 5, 2025: 4}
operating income, January and February 2025 ($): -8,071
operating income, December 2025 ($): 19,344 or 48.5% of the year's income
operating income, November and December 2025 ($): 25,777 or 64.6% of the year's income
```

Four to five months a year show a **loss** (January to April in 2025): the company loses \$8,071 in January and February, then makes up for it from May on and above all at the end of the year. **December brings in \$19,344, or 48.5% of the year's income**, and November and December together \$25,777 (64.6%). This profile has two consequences for the analyst: never judge a year on one quarter, and compare **a month with the same month of the previous year**, not with the month before. Rent, salaries, and depreciation fall due every month, whatever the activity; this is what makes the January lull so costly. We will measure this rigidity in section 9.3.

> 📒 **Practice.** Workbook, chapter 9: application 9.1 and exercises 9.1 to 9.3.


## 9.2 Profitability and ratios

A number on its own says almost nothing: \$39,879 of operating income, is that a lot? **Ratios** relate one number to another (income to revenue, inventory to purchases) to obtain measures that are **comparable** from one year to the next, from one company to another, from one channel to another. This section presents four families of them: margins, profitability, the management of the operating cycle (inventory, customers, suppliers), and financial strength.

### 9.2.1 Margins: what we keep of each dollar sold

The **gross margin rate** is gross margin divided by revenue before tax; the **operating margin rate** is operating income divided by that same revenue. The first measures what we earn **on the goods**, the second what is left **after all expenses**.

```text
year                                   2023  2024  2025
Gross margin rate (%)                  36.4  36.4  37.8
Operating margin rate (%)               1.8   1.8   3.6
Staff costs as a share of revenue (%)  13.6  13.1  12.8
```

The gross margin rate is stable from 2023 to 2024 (36.4%), then gains 1.4 points in 2025 (37.8%). **This is the good news in the accounts**: the same waterfall, on \$1,104 thousand, brings in about \$15,800 more than at the 2024 rate. Where does it come from? Probably from a 3% price increase at the beginning of 2025 and a slightly different mix of sales; variance analysis (chapter 7) shows how to demonstrate it. The operating margin rate doubles, from 1.8% to 3.6%: gross margin contributes 1.4 points, and expenses, which grew more slowly than sales, another 0.4 point (they go from 34.6% to 34.2% of revenue).

> 📐 **For those who want the formula.** Operating income is written $R = \tau S - C$, where $S$ is revenue, $\tau$ the gross margin rate, and $C$ the total expenses. If revenue is multiplied by $(1+g)$ and expenses by $(1+h)$ with $h<g$, income increases by $\tau gS-hC$: we gain if the **additional gross margin** exceeds the **additional expenses**. Between 2024 and 2025: $0.5034\times112{,}751\approx56{,}760$ of gross margin (taking the margin on the **additional** revenue only) against $34{,}480$ of expenses. That 50.3% is far above the average rate (36 to 38%): the price increase applies to **all** sales, not only to the new ones.

### 9.2.2 Profitability: what does the money invested bring in?

A margin says what we keep of sales; **profitability** says what we earn relative to **the money invested** by the owners. The most common ratio is the **return on equity** (ROE): net income divided by equity.

Our accounts do not give net income; we **approximate** it as 70% of operating income (a simplifying assumption). The resulting return is 7.3% in 2023, 7.1% in 2024, and 13.8% in 2025.

```python
print("approximate net income ($):", {int(a): fmt(v) for a, v in rat["approx_net_income"].items()})
print("return on equity (%):", {int(a): fmt(v * 100, 1) for a, v in rat["return_on_equity"].items()})
```
<!--output-->
```text
approximate net income ($): {2023: '11,867', 2024: '12,319', 2025: '27,915'}
return on equity (%): {2023: '7.3', 2024: '7.1', 2025: '13.8'}
```

Return on equity almost doubled in 2025: income more than doubled, while equity grew by only 16%. **But** it also depends on the denominator: a company can show a handsome return because its equity is small (it is heavily in debt); so read it together with the debt ratios of section 9.2.4.

> ⚠️ **Pitfall: a return is not a performance.** A rate of 13.8% means nothing until you know **what** you are comparing it with: the rate of a risk-free investment, that of the industry, that of previous years. And it rests here on an **approximate** net income: never quote a rate from this chapter as that of a real company.

### 9.2.3 Inventory, customers, suppliers: the operating cycle

Between the moment we pay for goods and the moment we collect the money from their sale, cash is **tied up**. Three measures express this in days.

- **Inventory turnover** compares the year's purchases with the year-end inventory: 4.4 in 2023, 4.3 in 2024, and 4.2 in 2025, meaning that the inventory is renewed a little more than four times a year. In days, $365/4.23\approx86$ days of inventory in 2025, against 83 in 2023: **inventory is growing slightly faster than purchases**.
- The **customer payment period** divides receivables by revenue and multiplies by 365: 10.6 days (an average over all sales, including those paid on the spot).
- The **supplier payment period** divides payables by purchases: 42.6 days.

These last two periods are **identical** in all three years: this is not a constant of nature, it is a consequence of how the accounts were made up (receivables and payables proportional to sales and purchases). In real accounts, a drift in these periods would be a valuable signal.

The **working capital requirement** (WCR) sums up the cycle: what we must **finance** for the business to run. We define it here as $\text{inventory}+\text{receivables}-\text{payables}$.

```python
t = rat[["inventory_turnover", "inventory_days", "receivable_days", "payable_days", "wcr",
         "wcr_days_of_revenue"]].T
t.index = ["Inventory turnover (per year)", "Days of inventory", "Customer payment period (days)",
           "Supplier payment period (days)", "WCR ($)", "WCR in days of revenue"]
txt = t.astype(object).apply(lambda r: r.map(lambda v: fmt(v, 0 if r.name == "WCR ($)" else 1)), axis=1)
print(txt.to_string())
```
<!--output-->
```text
year                              2023     2024     2025
Inventory turnover (per year)      4.4      4.3      4.2
Days of inventory                 83.0     84.6     86.3
Customer payment period (days)    10.6     10.6     10.6
Supplier payment period (days)    42.6     42.6     42.6
WCR ($)                         94,583  101,762  114,186
WCR in days of revenue            36.4     37.5     37.8
```

The WCR goes from \$94,583 to \$114,186: the business needs **\$19,603 more financing** in two years, or more than a third of the combined operating income of 2024 and 2025 (\$57,478). In other words, **part of the income is not cash**: it is sitting in inventory. A positive income and falling cash are compatible, and this is a classic of growth.

> 💡 **Intuition.** Income says whether we are **profitable**; cash says whether we can **pay our bills**; the WCR links the two. A company that grows fast needs more inventory, hence more financing: it can run short of money while it is making money.

### 9.2.4 Liquidity and debt: is the company sound?

**Liquidity** measures the ability to pay short-term debts. We relate the assets that turn into money within the year (inventory, receivables, cash) to the debts due within the year (suppliers, other liabilities, and the part of the loan to be repaid, which we assume to be \$15,000 a year). The **current ratio** uses all these assets; the **cash ratio** uses cash alone.

The **debt ratio** used here compares the loan with equity, and the **equity ratio** is the share of equity in all the financing.

```text
year           2023  2024  2025
Current ratio  2.00  1.99  2.04
Cash ratio     0.84  0.81  0.84
Loan / equity  0.56  0.43  0.30
Equity ratio   0.43  0.46  0.50
```

The current ratio is stable, around 2.0: the company has two dollars of short-term assets for each dollar of short-term debt. The cash ratio is 0.84: cash alone does not cover **all** the debts due, but there are also receivables and an inventory that can be sold (in about 86 days). Above all, **debt is falling** (from 0.56 to 0.30) and the equity ratio is rising (from 0.43 to 0.50): the company is repaying its loan and keeping its profits. It is more and more solid, and this is another answer for the owner: profitability is low, but the **financial structure is improving**.

> 🧭 **In practice.** There is no universal threshold: an "acceptable" liquidity ratio depends on the industry, the season, and payment habits. Compare a company with **itself over time** and with **similar** companies, never with a magic value.

### 9.2.5 Horizontal and vertical analysis

Two very simple ways of reading accounts deserve a name.

- **Horizontal analysis** compares the same line **over time**: revenue grows by 11.4%, operating income by 126.6%, inventory by 10.4% (from \$146,660 to \$161,898), marketing by 22.0% (from \$59,975 to \$73,145).
- **Vertical analysis** expresses each line **as a percentage of a base** (revenue for the income statement, the total for the balance sheet): staff costs weigh 12.8% of revenue, inventory 39.7% of the balance sheet total.

```python
base = ann.loc[[2024, 2025], ["revenue_before_tax", "purchases", "staff_costs", "marketing", "delivery",
                              "operating_income"]]
print("change 2025 / 2024 (%):", {k: fmt(v, 1) for k,
                                  v in ((base.loc[2025] / base.loc[2024] - 1) * 100).items()})
print("inventory / balance sheet total 2025 (%):", fmt(bs.loc[2025, "inventory"] / assets[2025] * 100, 1))
```
<!--output-->
```text
change 2025 / 2024 (%): {'revenue_before_tax': '11.4', 'purchases': '8.3', 'staff_costs': '8.7', 'marketing': '22.0', 'delivery': '17.0', 'operating_income': '126.6'}
inventory / balance sheet total 2025 (%): 39.7
```

These changes point to the item to watch: **marketing is growing almost twice as fast as revenue** (+22.0% against +11.4%), delivery by 17.0%, staff costs by 8.7% (more slowly than sales), purchases by 8.3%. The differences between these rates, set against the size of each item, explain how the income is formed.

### 9.2.6 Comparing with an industry, without overinterpreting

An industry provides reference points: the median and quartiles of each indicator over a sample of companies. The values in `industry_benchmark.csv` are **fictitious**, but the reasoning is real.

```python
ref = bm.set_index("indicator")
row = lambda name, value: (name, fmt(value, 1),
                           fmt(ref.loc[name, "quartile_1"], 1) + " – " + fmt(ref.loc[name, "quartile_3"], 1))
print(*[row("Gross margin rate (before tax)", rat.loc[2025, "gross_margin_rate"] * 100),
        row("Inventory turnover (per year)", rat.loc[2025, "inventory_turnover"]),
        row("Staff costs as a share of revenue", rat.loc[2025, "staff_share"] * 100)], sep="\n")
```
<!--output-->
```text
('Gross margin rate (before tax)', '37.8', '33.0 – 42.0')
('Inventory turnover (per year)', '4.2', '3.0 – 5.8')
('Staff costs as a share of revenue', '12.8', '19.0 – 29.0')
```

The shop is **within the range** of the industry for gross margin (37.8% for a median of 38.0%) and for inventory turnover (4.2 for a median of 4.2); its share of staff costs (12.8%) is **well below the first quartile** (19%). Should we be pleased? No, not without looking into it: the shop employs few people relative to its revenue (it is a small business, and other tasks may be handled by the owner or by a parent group), or its staff costs are reported incorrectly. **A gap from the industry is a question, not an answer.**

> ⚠️ **Pitfalls of comparison.** (1) Definitions vary from one source to another (turnover computed on purchases or on the cost of goods sold; margin before or after discounts). (2) The companies in an "industry" are very mixed (size, mix of channels). (3) A ratio at the median is not good in itself, and a ratio outside the range is not bad in itself. (4) The industry values here are fictitious; real values go out of date and must be checked.

> ✅ **Key takeaways.** Ratios make accounts comparable: **margins** (what we keep of sales), **profitability** (what we earn on the money invested), **operating cycle** (inventory, payment periods, WCR), and **strength** (liquidity, debt). Read them **over time** and **with reference points**, keeping in mind that each ratio has a definition that must be written down.

> 📒 **Practice.** Workbook, chapter 9: application 9.2 and exercises 9.4 to 9.6.


## 9.3 Cost analysis and the break-even point

Why did \$112,751 of additional revenue leave only \$22,280 of income? Because **not all costs react to activity in the same way**: some follow sales, others fall due every month whatever happens. Separating the two is the central move of cost analysis, and it leads to three practical questions: from what revenue do we start making money? What is the margin of safety? Which channel really brings in money?

### 9.3.1 Fixed costs and variable costs

A **variable cost** increases when activity increases (goods, payment fees, delivery); a **fixed cost** does not depend on activity in the short term (rent, depreciation, most salaries). The border is often blurred: a salary can be fixed by contract and variable through overtime; advertising spend is fixed **once it is decided**, but it is chosen according to the season.

Rather than sorting by intuition, we can **measure**: for each cost line, we look at how the monthly spending varies with the month's revenue, using a linear regression on the 36 months:

$$\text{cost}_{\text{month}} = a + b\times \text{revenue}_{\text{month}}.$$

The slope $b$ is the **variable part** (the cents of cost per dollar of revenue), the constant $a$ the **fixed part per month**.

```python
r = reg[["slope", "constant", "r2", "ci_low", "ci_high"]].copy()
r.index = ["Purchases", "Staff", "Rent", "Marketing", "Delivery", "Bank fees", "Depreciation", "Other costs"]
print(r.drop(index="Depreciation").round(3).to_string())
```
<!--output-->
```text
             slope  constant     r2  ci_low  ci_high
Purchases    0.610  1832.130  0.989   0.587    0.633
Staff        0.046  7178.626  0.923   0.042    0.051
Rent         0.002  5070.676  0.057  -0.001    0.004
Marketing    0.043  1524.341  0.595   0.030    0.055
Delivery     0.033  -486.180  0.929   0.029    0.036
Bank fees    0.018    -0.246  1.000   0.018    0.018
Other costs  0.003  1771.860  0.118   0.000    0.006
```

Each line reads as follows: **purchases** follow revenue at \$0.610 per dollar (confidence interval from 0.587 to 0.633) with an $R^2$ of 0.99: these are **almost purely variable** costs. **Bank fees** are \$0.018 per dollar, with no noise at all ($R^2=1.00$): a proportional commission. **Delivery** is variable (\$0.033, $R^2=0.93$). **Staff costs** have a fixed part of \$7,179 a month and a variable part of \$0.046 per dollar (from 0.042 to 0.051), which can be read as bonuses or overtime. **Rent**, **other costs**, and **depreciation** have a zero or negligible slope: they are **fixed**.


**Marketing** calls for caution: its slope is \$0.043 per dollar, but its $R^2$ is only 0.60. This is not a mechanical link between sales and advertising: the spending is **decided according to the calendar** (higher in November, December, and the spring), precisely when sales are strong. Treating it as variable would amount to believing that sales **cause** the spending; we will therefore treat it as a **fixed** cost over the year (a budget decision), while keeping in mind that this is a modeling choice.

> ⚠️ **Pitfall: a slope is not a law.** The regression describes **what happened** over 36 months, with the roundings and the seasons. It assumes that the relationship is linear and stable; a new lease or a renegotiated commission would make it wrong. And, like any estimate, it has a confidence interval: that of staff costs goes from 0.042 to 0.051, a factor of 1.2 between the bounds. Finally, anything that changes **at the same time** as sales gets mixed in: staff costs and rent went up in January 2025, the year in which sales grew. If we isolate that step (with a variable equal to 1 in 2025), the slope of staff costs falls to 0.044 and that of rent to zero.

### 9.3.2 The contribution margin and the break-even point

With this separation, we obtain two quantities:

- the **variable costs** of 2025: purchases net of the stock change, delivery, bank fees, and the variable part of staff costs (\$0.046 per dollar of revenue), which add up to \$789,506, or **71.5%** of revenue;
- the **fixed costs** of 2025: everything else (rent, marketing, depreciation, other costs, and the fixed part of staff costs), or \$274,584.

The **contribution margin** is revenue minus variable costs: it is what is left **to pay the fixed costs**, and then to make the income. Its **rate** is $1-0.715=28.5\%$: out of each dollar sold, 28.5 cents contribute to the fixed costs.

The **break-even point** is the revenue at which the contribution margin exactly covers the fixed costs, in other words at which the income is zero:

$$\text{revenue}^{*}=\frac{\text{fixed costs}}{\text{contribution margin rate}}.$$

Why this formula? Write $S$ for revenue, $m$ for the contribution margin rate, and $F$ for the fixed costs. Operating income is $R=mS-F$. It is zero when $S=F/m$.

```python
x = ann.loc[2025]
staff_var = reg.loc["staff_costs", "slope"] * x["revenue_before_tax"]          # variable part of staff costs
vc = (x["purchases"] - x["stock_change"]) + x["delivery"] + x["bank_fees"] + staff_var
fc = x["total_expenses"] - x["delivery"] - x["bank_fees"] - staff_var
be = O.break_even(x["revenue_before_tax"], vc, fc)
vc_share, cm_pct = fmt(vc / x["revenue_before_tax"] * 100, 1), fmt(be["cm_rate"] * 100, 1)
print("variable costs: $" + fmt(vc), "(" + vc_share + "% of revenue) | fixed costs: $" + fmt(fc))
print("contribution margin rate:", cm_pct + "% | break-even point: $" + fmt(be["break_even"]),
      "| check, operating income: $" + fmt(x["revenue_before_tax"] - vc - fc))
```
<!--output-->
```text
variable costs: $789,506 (71.5% of revenue) | fixed costs: $274,584
contribution margin rate: 28.5% | break-even point: $963,968 | check, operating income: $39,879
```

The break-even point of 2025 is **\$963,968** of revenue, against \$1,103,969 achieved. The check does return the operating income (\$39,879). In orders: with an average order value of \$85.27 before tax (\$1,103,969 for 12,946 orders), the break-even point corresponds to about **11,304 orders**, against 12,946 achieved.


![Revenue line (blue) and total cost line (red) against annual revenue in 2025: they cross at the break-even point, at \$964 thousand; the shop achieved \$1,104 thousand, above that point. Fixed costs (dashed), \$275 thousand, are the same whatever the revenue.](figures/ch09-break-even-2025.png)

> 💡 **Intuition.** Below the break-even point, each dollar of revenue **reduces the loss** by 28.5 cents; above it, each dollar **increases the profit** by 28.5 cents. The total cost line is less steep than the revenue line because variable costs take only 71.5% of each dollar: the difference is the margin that builds the income.

### 9.3.3 Margin of safety and operating leverage

Two indicators complete the break-even point.

The **margin of safety** is the share of revenue that could disappear before we reach the break-even point: $(S-S^{*})/S$, where $S^{*}$ is the break-even revenue. In 2025, it is **12.7%**: if revenue falls by more than 12.7% because we sell **fewer items**, the company loses money (with lower selling prices, the break-even point would come much sooner, because purchases would not decrease).

The **operating leverage** (or degree of operating leverage) is the ratio of the contribution margin to operating income: it says **by what percentage income moves when revenue moves by 1%**. In 2025, it is 7.9: +1% of revenue gives about +7.9% of income (and −1% gives −7.9%). The heavier the fixed costs and the closer we are to the break-even point, the larger the effect, in both directions.

```python
comp = {}
for yr in (2023, 2024, 2025):
    y = ann.loc[yr]
    sv_ = reg.loc["staff_costs", "slope"] * y["revenue_before_tax"]
    vc_ = (y["purchases"] - y["stock_change"]) + y["delivery"] + y["bank_fees"] + sv_
    fc_ = y["total_expenses"] - y["delivery"] - y["bank_fees"] - sv_
    comp[yr] = O.break_even(y["revenue_before_tax"], vc_, fc_) | {"fixed_costs": fc_,
                                                                  "revenue": y["revenue_before_tax"]}
print(pd.DataFrame(comp).T[["revenue", "fixed_costs", "break_even", "margin_of_safety",
                            "leverage"]].round(3).to_string())
```
<!--output-->
```text
        revenue  fixed_costs  break_even  margin_of_safety  leverage
2023   949111.0   244648.722  887600.830             0.065    15.430
2024   991218.0   251947.937  926493.471             0.065    15.314
2025  1103969.0   274583.882  963967.803             0.127     7.885
```

The three years can be compared: the break-even point goes from \$887,601 to \$963,968 (+8.6%), fixed costs from \$244,649 to \$274,584 (+12.2%), but revenue grew faster, so that the margin of safety **almost doubles** (from 6.5% to 12.7%) and operating leverage **is halved** (from 15.4 to 7.9). This is the second answer to the owner, and it says more than the margin rate alone: **the company has moved away from the cliff edge**. In 2023 and 2024, a 6.5% fall in sales would have been enough to wipe out the income; in 2025, it would take nearly twice that. What looks like a small profit is in fact a **less fragile** profit.

> 🧭 **In practice.** Operating leverage is a **magnifying glass**: it amplifies the good years and the bad ones. A seasonal business with heavy fixed costs (rent, salaries) is very sensitive: a failed December weighs on the whole year, because December alone brings in nearly half of the income.

### 9.3.4 Profitability by channel: the trap of allocation keys

The owner wants to know which channel (the shop, the website, social media) makes money. For each one, we compute the gross margin (sales before tax minus the purchase cost of the goods sold), then we take away its costs.

- Some costs are **direct**: delivery (the website and social media only), bank fees (in proportion to sales), marketing (we assign paid advertising and email spending to the website, and social media spending to the `Social` channel: this is an **assumption** of the chapter).
- Others are **shared**: staff, rent, depreciation, other costs. To charge them to the channels, we need an **allocation key**, in other words a choice.

The **contribution** of a channel is its gross margin minus its direct costs: it is what the channel brings toward paying the shared costs. The **income** of a channel is its contribution minus its share of the shared costs, which depends on the key.

```python
g, tot = O.channel_profitability(orders, lines, prod, inc, camp)
t = g[["revenue_before_tax", "gross_margin", "contribution", "income_revenue_key",
       "income_orders_key"]].round(0).astype(int)
t.columns = ["Revenue", "Gross margin", "Contribution", "Income (revenue key)", "Income (orders key)"]
print(t.to_string())
```
<!--output-->
```text
         Revenue  Gross margin  Contribution  Income (revenue key)  Income (orders key)
channel                                                                                
Shop      467478        177622        169207                 62194                62975
Social    121729         46392         15683                -12183               -12154
Website   514763        195003        109595                 -8242                -9052
```


![Contribution and income by channel in 2025, with two allocation keys for the shared costs. The shop makes money in every case; the Social and Website channels show a loss with each key, while bringing in a positive contribution.](figures/ch09-channels.png)

The **shop** brings in \$169,207 of contribution and \$62,194 of income with the "revenue" key (\$62,975 with the "orders" key). **Social media** and the **website** each have a positive contribution (\$15,683 and \$109,595) but a **negative income** once their share of the shared costs is charged (−\$12,183 and −\$8,242 with the "revenue" key). The choice of key changes the numbers by a few hundred dollars (here, a loss of \$9,052 for the website with the "orders" key), but **not the conclusion**, because the two keys allocate the shared costs in almost the same way: the average order value is similar from one channel to the next (about \$85 before tax).

The question "should we close the social media channel?" shows the danger of reading income by channel: closing it **would remove its contribution of \$15,683**; the shared costs charged to it (\$27,866) would not disappear for all that (the rent stays the same). The company's income **would fall** by \$15,683 (less if some of these customers then bought through another channel), and would not rise by \$12,183. Conversely, if a reorganization makes it possible to remove a real part of the shared costs, the calculation changes. The practical rule: **to decide whether to keep or close a channel, look at the contribution (and what can really be saved), not at the income after allocation.**

The sum of the incomes by channel (\$41,769) differs from the company's operating income (\$39,879) by \$1,890: this is the **stock change** of −\$1,888, which is not assigned to any channel, plus \$2 of rounding.

> ⚠️ **Pitfall: allocation keys manufacture results.** Allocating by revenue amounts to saying that each dollar sold costs the same in staff and rent; allocating by orders says that each order costs the same. No key is "true." If two reasonable keys give opposite conclusions, the right question is not "which one should we choose?" but "**what does the contribution, which depends on no key, tell me?**".

### 9.3.5 A price increase or a volume increase?

The fixed cost / variable cost model lets us put numbers on two very different levers. A **1% price increase** at constant volume adds 1% to revenue **without adding** any purchases or deliveries; only the costs proportional to sales (bank fees, variable part of staff costs) increase. A **1% volume increase** adds 1% to revenue **and** 1% to all variable costs.

```python
rev25 = x["revenue_before_tax"]
tied_to_rev = x["bank_fees"] + reg.loc["staff_costs", "slope"] * rev25          # costs proportional to revenue
price = 0.01 * rev25 - 0.01 * tied_to_rev
volume = 0.01 * (rev25 - vc)
pct = lambda v: "(+" + fmt(v / x["operating_income"] * 100, 1) + "%)"
print("effect on operating income: +1% of price: $" + fmt(price), pct(price),
      "| +1% of volume: $" + fmt(volume), pct(volume))
```
<!--output-->
```text
effect on operating income: +1% of price: $10,328 (+25.9%) | +1% of volume: $3,145 (+7.9%)
```

**One point of price is worth three points of volume**: +1% of price brings in \$10,328 (+25.9% of income), +1% of volume \$3,145 (+7.9%), a ratio of 3.3. This is the most useful result of the chapter for a discussion with the owner: the 3% price increase made in 2025 probably contributed more to income than the rise in the number of orders. Be careful, though: a price increase **is not free**, because it can reduce volume; we then look for the fall in volume that cancels the gain, and that is the subject of sensitivity analysis (chapter 13).

> ✅ **Key takeaways.** Separating **fixed** and **variable** costs (by regression, with an interval) gives the **break-even point**, the **margin of safety**, and the **operating leverage**. To judge a channel or a product, look at its **contribution** rather than its income after an allocation key, and keep in mind that **one point of price is worth far more than one point of volume** when variable costs are high.

> 📒 **Practice.** Workbook, chapter 9: applications 9.3 to 9.5 and exercises 9.7 to 9.9.


## Chapter 9 summary

You can now:

- **read** an income statement as a waterfall (revenue, gross margin, expenses, operating income) and a balance sheet as an equality (assets = liabilities + equity), and **check** their consistency: the revenue in the accounts found again in the sales of the database to within 50 cents, a balance sheet that balances to within \$1 of rounding;
- **explain** a change by comparing two waterfalls: between 2024 and 2025, +\$112,751 of revenue, +\$56,760 of gross margin, +\$34,480 of expenses, hence +\$22,280 of operating income, or **19.8 cents** per additional dollar sold;
- **compute** and interpret the ratios of margin (gross margin rate from 36.4% to 37.8%, operating margin rate from 1.8% to 3.6%), of profitability (approximate return on equity from 7.1% to 13.8%), of the operating cycle (86 days of inventory, working capital requirement of \$114,186), and of strength (current ratio of 2.0, loan-to-equity from 0.56 to 0.30);
- **compare** with an industry without overinterpreting: a gap is a question, not an answer;
- **separate** fixed and variable costs by regression (purchases at \$0.610 per dollar of revenue, bank fees at \$0.018, staff costs with a fixed part and a variable part), and deduce the **break-even point** (\$963,968), the **margin of safety** (12.7%), and the **operating leverage** (7.9);
- **judge a channel** by its contribution rather than by an income that depends on the allocation key, and put a number on the effect of a price increase (+1%: \$10,328) against a volume increase (+1%: \$3,145).

The following table sums up the answer to the owner: "why do we earn so little?"

| Question | What we measured |
|---|---|
| How much is left of \$100 sold? | \$3.60 of operating income; \$62 goes to the goods |
| Why so little gain for 11% more sales? | Out of each additional dollar, 50.3 cents of gross margin and 30.6 cents of new expenses (including 11.7 of marketing and 10.1 of staff costs): 19.8 cents are left, apart from rounding |
| Is income growing all the same? | Yes: +127%; gross margin gains 1.4 points (price, mix) |
| Is the company more fragile or more solid? | More solid: margin of safety from 6.5% to 12.7%, leverage halved, loan-to-equity from 0.56 to 0.30 |
| Where is the money? | Part of it is sitting in inventory: the working capital requirement grew by \$19,603 in two years |
| Which lever counts most? | One point of price brings in 3.3 times as much as one point of volume |

Three ideas to take away. **First, income is a waterfall, not a number**: we explain it by comparing two waterfalls item by item. **Next, profitability, strength, and cash are three different questions**: a company can make money and run short of it (inventory), or make little and grow stronger. **Finally, not all costs respond to activity in the same way**: it is the separation between fixed and variable that explains operating leverage, the break-even point, and the direction of a decision (price, volume, channel).

> ⚠️ **An honest reminder.** The accounts in this chapter are **simulated and simplified** (example sales tax, approximate net income, balance sheet balanced by construction, constant payment periods, stock change unrelated to the balance sheet), the industry is fictitious, and the separation of costs is that of a **model**: a real accountant or financial controller has more information (detailed accounts, treatment of inventory, taxes) and rules specific to your country. Nothing here is accounting or tax advice.

The next chapters extend this reading: chapter 10 links marketing spend to sales (acquisition cost, return on investment), and chapter 13 takes sensitivity analysis further (for example, by how much volume can fall after a price increase).

> 📒 **Practice.** Workbook, chapter 9: applications 9.1 to 9.5 (cross-checking the accounts, ratios, fixed and variable costs, profitability by channel, price increase or volume increase) and exercises 9.1 to 9.9.


---

# Chapter 10: ➕ Marketing and Web Analytics (Google Analytics)

> "A click is not a visit, a visit is not an order, and an order is not necessarily due to the ad that came before it."

> 🧭 **Supplementary chapter.** It applies the methods of this volume (proportions and confidence intervals, funnels, regression, tests) to the shop's **marketing and web** activity. Nothing in it is needed for the rest of the volume.


The owner writes to you at the start of the week:

"*I spend about \$3,500 a month on paid advertising, plus campaigns on social media and by email. Is it profitable? And which channel should I develop?*"

The question looks simple. It actually contains **four** questions, each of which calls for a different method:

1. **Where do visitors come from, and which ones buy?** This is **traffic** and **conversion** analysis (section 10.1).
2. **How much does an order, or a customer, cost?** This is **acquisition cost** (section 10.2).
3. **Did this spending *cause* any orders?** This is a question of **attribution** and **incrementality**, much harder than the previous two (section 10.2).
4. **Can we trust the numbers of the web analytics tool?** This is **reconciliation** with the actual orders (section 10.3).

## The path through this chapter

- **10.1 Sessions, sources, and the conversion funnel**: the vocabulary (visitor, session, source, device), conversion by source with its confidence interval, the funnel and where people drop out, the season, and the "more traffic, lower conversion" trap.
- **10.2 Acquisition cost, return on investment, and attribution**: cost per click, per order, per new customer; ROAS and ROI in dollars of margin; the link between spend and orders; attribution models; the idea of a control group.
- **10.3 Reading a web analytics tool without being fooled**: how the vocabulary of a tool like Google Analytics matches our calculations, incomplete data (consent, blockers), sampling, and reconciliation with the order database.

> ⚠️ **Honesty about the tool.** Google Analytics is a commercial product whose interface, report names, and some calculations **change with the version**. This chapter **does not run it** and reproduces none of its screens: it describes its **concepts** (marked "not run here") and redoes **the same calculations** with pandas, on a session file that we control. For any precise menu or name: *to be checked in the documentation of your version*.

## The data for this chapter

> 📦 **The data.** They are **simulated** (built-in truth in the docstring of `build/analysis_data_a3.py`).
> - `web_sessions.csv`: 127,022 website sessions in 2025 (`source`, `device`, `new_visitor`, pages viewed, duration, funnel steps, `order_id` for the sessions that ordered).
> - `campaigns.csv`: monthly spend, impressions, and clicks of the three sources that **cost money** (`paid`, `email`, `social`).
> - `orders.csv`, `order_lines.csv`, `products.csv`: the shop's database, to link a session to an order, an amount, and a margin (the shop's prices include an example sales tax of 20%).

One point of method before we start. In `web_sessions.csv`, **each session has a single source** and **each order is linked to a single session**: this is a simplification that real life never offers (a customer often visits several times before buying). When a section needs journeys with several touchpoints, we **make them up**, and we say so.

The 6,078 orders of the `Website` channel in 2025 are all linked to a session: over these 127,022 sessions, the overall conversion rate is 4.78%.


## 10.1 Sessions, sources, and the conversion funnel

Before talking about money, we need to know **who comes to the website, by which path, and what they do there**. This section sets out the vocabulary, measures conversion by source with its uncertainty, follows the funnel step by step, then warns against a few classic traps.

### 10.1.1 The vocabulary: visitor, session, source, conversion

Web analytics tools share a small vocabulary, which you will find (under similar names) in Google Analytics and its competitors:

- A **visitor** (or *user*) is a browser identified by a small file (a *cookie*). It is **not** a person: the same person on a phone and on a computer makes two visitors, and two people in front of the same computer make only one.
- A **session** is a series of actions by one visitor, which ends after a period of inactivity (30 minutes in many tools). A loyal visitor produces **several** sessions.
- The **source** (or *channel*) says where the session comes from: `direct` (typed address, bookmark, or unknown origin), `organic` (search engine, excluding ads), `paid` (paid advertising), `email`, `social` (social media), `referral` (a link from another site).
- The **device**: mobile, desktop, tablet.
- A **new visitor** is a browser never seen before.
- A **conversion** is an action we have decided to count (here: an **order**). The **conversion rate** is the number of conversions divided by the number of sessions (or of visitors: you have to say which).

> ⚠️ **The denominator pitfall.** "Conversion rate" means nothing without its denominator. In this chapter, it is **orders ÷ sessions**. A tool may also compute it per user, and the two numbers differ: a visitor who comes three times before buying counts as three sessions and one conversion.

The chapter's file has one row per session. Let us see what it describes.

```python
print(s.head(4).to_string(index=False))
print(s.groupby("source").size().sort_values(ascending=False).to_string())
```
<!--output-->
```text
 session_id       date  source  device  new_visitor  page_views  duration_s  add_to_cart  checkout_started  ordered  order_id
          1 2025-01-01  social  tablet            0           3          73            0                 0        0       NaN
          2 2025-01-01 organic desktop            0           5          39            0                 0        0       NaN
          3 2025-01-01    paid  mobile            1           3          51            0                 0        0       NaN
          4 2025-01-01  social  mobile            1           3          26            0                 0        0       NaN
source
organic     43187
direct      35566
paid        17783
social      15243
email        8892
referral     6351
```

The website mainly receives **organic** and **direct** traffic; paid traffic makes up only about one seventh of the sessions.

### 10.1.2 Traffic and conversion by source

The first reading of a traffic report is a table: sessions, orders, conversion rate. It takes one statement to compute, but the rate alone is misleading if we forget that it is **estimated on a finite number of sessions**: we attach a **confidence interval** to it (Volume I, section 1.3). For a proportion, we use the Wilson interval here, more reliable than the normal approximation when the proportion is small.

```python
g = s.groupby("source").agg(sessions=("ordered", "size"), orders=("ordered", "sum"))
g["conversion_%"] = (g["orders"] / g["sessions"] * 100).round(2)
ci = [O.wilson(k, n) for k, n in zip(g["orders"], g["sessions"])]
g["ci_low_%"] = [round(a * 100, 2) for a, b in ci]
g["ci_high_%"] = [round(b * 100, 2) for a, b in ci]
print(g.sort_values("conversion_%", ascending=False).to_string())
```
<!--output-->
```text
          sessions  orders  conversion_%  ci_low_%  ci_high_%
source                                                       
email         8892     772          8.68      8.11       9.29
direct       35566    2467          6.94      6.68       7.21
organic      43187    1736          4.02      3.84       4.21
referral      6351     239          3.76      3.32       4.26
paid         17783     535          3.01      2.77       3.27
social       15243     329          2.16      1.94       2.40
```

Reading the result: conversion goes from **8.68% for email** to **2.16% for social media**, a ratio of four. The intervals of email, direct, and paid do not overlap: these differences are not noise. On the other hand, **referral** (from 3.32% to 4.26%) and **organic** (from 3.84% to 4.21%) do overlap: we cannot conclude that one converts better than the other (an overlap is not a test; the one in the workbook, application 10.1, confirms it). The smaller the source, the wider the interval: referral has only 6,351 sessions.

![Conversion rate by source, with the 95% confidence interval. Email and direct convert best; social and paid convert least.](figures/ch10-conversion-source.png)


> 💡 **A source is read with two numbers.** Its conversion (the rate) and its **volume** (the sessions). Email converts three times better than paid, but it brings in only 7% of sessions: developing it takes more than a click.

The device, for its part, changes almost nothing: we find **4.81%** on mobile, **4.73%** on desktop, and **4.84%** on tablet, with intervals that overlap widely (from 4.66% to 4.97% on mobile, from 4.54% to 4.93% on desktop). In these data, a "mobile first" website is neither better nor worse than another; on a real website, the difference is often large, and that is the reason to look.


### 10.1.3 The funnel: where do we lose visitors?

The overall conversion rate sums up a **path**: see a product, add it to the cart, start the checkout, order. At each step, some of the visitors leave. A **funnel** counts how many sessions get through each step, and the **pass-through rate** from one step to the next says where we lose the most.

```python
n = len(s)
steps = {"sessions": n, "add to cart": int(s["add_to_cart"].sum()),
         "checkout started": int(s["checkout_started"].sum()), "order": int(s["ordered"].sum())}
values = list(steps.values())
for (name, v), prev in zip(steps.items(), [None] + values[:-1]):
    print(f"{name:20s} {v:>7,d}", "" if prev is None
          else f"  pass-through from the previous step: {v / prev * 100:.1f}%")
```
<!--output-->
```text
sessions             127,022 
add to cart           18,116   pass-through from the previous step: 14.3%
checkout started      10,358   pass-through from the previous step: 57.2%
order                  6,078   pass-through from the previous step: 58.7%
```

Out of 127,022 sessions, **14.3%** add an item to the cart; of these, **57.2%** start the checkout; and of those, **58.7%** end up ordering. The most **massive** loss is the first one (85.7% of sessions add nothing), but the most **actionable** is often the last: a session that started the checkout showed an intention to buy, and 41.3% of them stop before the end.

Let us look at the same thing **by source**: one channel's funnel may break at a different place from another's.

```python
f = s.groupby("source")[["add_to_cart", "checkout_started", "ordered"]].sum()
f["sessions"] = s.groupby("source").size()
tab = pd.DataFrame({"cart_%": f["add_to_cart"] / f["sessions"] * 100,
                    "checkout_%": f["checkout_started"] / f["add_to_cart"] * 100,
                    "order_%": f["ordered"] / f["checkout_started"] * 100}).round(1)
print(tab.loc[["email", "direct", "organic", "referral", "paid", "social"]].to_string())
```
<!--output-->
```text
          cart_%  checkout_%  order_%
source                               
email       17.8        68.6     71.0
direct      16.5        62.5     67.0
organic     13.4        55.0     54.4
referral    12.6        56.1     53.2
paid        12.6        49.8     48.0
social      11.9        46.3     39.3
```

The three columns show that the weak sources lose people **at every step**: sessions from social media add to the cart less often (11.9% against 17.8% for email), start the checkout less often (46.3% against 68.6%), and finish it much less often (39.3% against 71.0%). The conversion gap is therefore not an accident at one step: this is probably a less determined audience, from start to finish.

![Funnel by source: share of sessions reaching each step. Social and paid lose more at each step than email and direct.](figures/ch10-funnel.png)


### 10.1.4 The season: traffic and conversion vary over the year

One month's numbers cannot be compared with another's without care. Website traffic goes from about 9,000 to 10,000 sessions a month from January to October, then to **14,524 in November and 14,838 in December** (+50%). Conversion varies too, but less clearly.

```python
monthly = s.assign(month=s["date"].dt.month).groupby("month").agg(sessions=("ordered", "size"),
                                                                  conversion=("ordered", "mean"))
monthly["conversion_%"] = (monthly["conversion"] * 100).round(2)
print(monthly[["sessions", "conversion_%"]].to_string())
```
<!--output-->
```text
       sessions  conversion_%
month                        
1          9903          4.55
2          9020          3.79
3          9886          4.03
4          9582          4.64
5          9775          4.95
6          9789          4.78
7         10159          4.51
8          9929          3.54
9          9627          5.46
10         9990          5.31
11        14524          4.92
12        14838          6.13
```

Conversion goes from **3.54% in August to 6.13% in December**, or 2.6 points between the lowest and the highest month; between two neighboring months, the difference is most often below one point. Two readings are called for. First, the **change from one month to the next mixes chance and season**: with 10,000 sessions and a conversion rate close to 5%, a confidence interval of ±0.4 point is normal, so a 0.5-point difference between two neighboring months proves nothing. Second, the relevant comparison is **with the same month of the previous year**, not with the month before: we do not compare December with November, we compare December 2025 with December 2024 (our file covers only 2025: we would have to ask for the 2024 sessions).


### 10.1.5 Traffic quality versus volume: the paradox

An owner who wants "more visitors" often gets **more traffic and a lower overall conversion rate**. This is not a paradox: it is a **mix** effect. The overall conversion rate is the **average of the conversion rates by source, weighted by the number of sessions** (Volume I, section 1.5.3). Adding sessions from a source that converts less than average brings the average down, even if orders increase.

Let us measure it. Imagine that the shop gets 10,000 additional sessions, either from social media (conversion 2.16%) or from email (8.68%), assuming that these sessions convert like those of their source.

```python
base = s["ordered"].sum() / len(s) * 100
for src in ["social", "email"]:
    cv = s.loc[s["source"] == src, "ordered"].mean()
    new = (s["ordered"].sum() + 10000 * cv) / (len(s) + 10000) * 100
    print(f"+10,000 {src:6s} sessions: +{10000 * cv:.0f} orders, overall conversion {base:.2f}% -> {new:.2f}%")
```
<!--output-->
```text
+10,000 social sessions: +216 orders, overall conversion 4.78% -> 4.59%
+10,000 email  sessions: +868 orders, overall conversion 4.78% -> 5.07%
```

The 10,000 social media sessions add **216 orders** and **lower** the overall conversion rate from 4.78% to 4.59%; the 10,000 email sessions add 868 orders and raise it to 5.07%. A dashboard that shows only the overall conversion rate therefore makes the social media campaign look like a deterioration, when in fact it adds sales. The reverse is also true: we can "improve" the overall conversion rate by **removing** weak traffic, while losing orders. The right measure of each source is its **contribution** (orders, margin) compared with its **cost** (section 10.2), not the overall conversion rate.

A second mix effect concerns **new visitors**. Overall, they convert less (4.55%) than known visitors (5.04%). But source by source, the gap becomes tiny or changes direction: 7.00% against 6.86% for direct, 3.95% against 4.11% for organic. The reason is that **email** mostly reaches known visitors (only 15% new, against 55% in the other sources) and converts a lot. The overall gap is therefore due to the **composition** by source, not to a "new visitor" effect: this is the mechanism of Simpson's paradox from Volume I, applied to the web.


### 10.1.6 Four pitfalls of traffic reports

Traffic reports are easy to produce and easy to misread. Here are four pitfalls you will meet all the time.

**"Direct" traffic is a catch-all.** Here it makes up **28%** of sessions and **40.6%** of orders. It is not an acquisition channel: these are sessions whose origin is **unknown or erased** (typed address, bookmark, messaging app, a link whose origin was lost…). Part of this traffic is **mislabeled** email or social media traffic. When you see direct converting at 7%, do not conclude "my customers type in my address": ask **how much of it comes from elsewhere**. The remedy is to label the links of every campaign systematically (campaign parameters in the addresses).

**A session is not a user.** A visitor who comes three times before buying generates three sessions, two of them without a purchase: conversion **per session** is lower than conversion **per user**. Only compare numbers computed in the same way.

**Bots and nonhuman traffic** inflate sessions and deflate conversion. Here, 10.5% of sessions see only one page (the same rate, between 10.4% and 10.8%, whatever the source): the absence of any difference by source shows that the simple "bounce" distinguishes nothing in these data, and that a metric is informative only if it varies.

**A conversion is not a person.** An order is linked to a session, but we do not know whether the customer was already known. In our database, 345 of the 6,078 orders of 2025 are the customer's **first observed order** (over our three years of data); the other 5,733 come from customers who had already ordered. This will matter for the acquisition cost (section 10.2).


> ✅ **Key takeaways.**
> - The **conversion rate** is a ratio: always say **what you divide by what**, and give it a **confidence interval**.
> - Conversion varies a lot from one source to another (from 2.2% to 8.7% here), and the **funnel** shows at which step we lose visitors.
> - Compare with the **same month** of the previous year, not with the month before.
> - The **overall** conversion rate is a weighted average: more weak traffic lowers the average while adding sales. Judge each source on its **contribution** and its **cost**.
> - "Direct" traffic is a catch-all, a session is not a user, and an order is not a new customer.

> 📒 **Practice.** Workbook, chapter 10: applications 10.1 and 10.2, exercises 10.1 to 10.4.


## 10.2 Acquisition cost, return on investment, and attribution

The owner asks whether the spending is **profitable**. To answer, we have to move from visits to **dollars**: how much an order costs, how much it brings in, and above all whether the advertising **caused** it. This section moves forward in three stages: measure (costs, return, margin), look at the link between spend and orders, then tackle the hardest question, **causality**.

### 10.2.1 From click to order: three costs

The file `campaigns.csv` gives, for each month and each source that costs money, the **spend**, the **impressions** (times shown), and the **clicks**. From it we draw three costs:

- the **cost per click** (CPC) $=\dfrac{\text{spend}}{\text{clicks}}$;
- the **cost per session**, when we set the spend against the sessions measured by the website;
- the **cost per order** $=\dfrac{\text{spend}}{\text{orders from the source}}$.

```python
cost = camp.groupby("source")[["spend", "impressions", "clicks"]].sum()
cost["sessions"] = s.groupby("source").size().reindex(cost.index)
cost["orders"] = s.groupby("source")["ordered"].sum().reindex(cost.index)
cost["cpc"] = cost["spend"] / cost["clicks"]
cost["cost_per_session"] = cost["spend"] / cost["sessions"]
cost["cost_per_order"] = cost["spend"] / cost["orders"]
print(cost[["spend", "clicks", "sessions", "orders"]].round(0).astype(int).to_string())
```
<!--output-->
```text
        spend  clicks  sessions  orders
source                                 
email    8240   55290      8892     772
paid    42374   68231     17783     535
social  22529   49193     15243     329
```

The second display gives the unit costs.

```python
print(cost[["cpc", "cost_per_session", "cost_per_order"]].round(2).to_string())
```
<!--output-->
```text
         cpc  cost_per_session  cost_per_order
source                                        
email   0.15              0.93           10.67
paid    0.62              2.38           79.20
social  0.46              1.48           68.48
```

An order costs on average **\$10.67** by email, **\$68.48** on social media, and **\$79.20** through paid advertising, while the gross margin of a website order is about \$32 in 2025 (computed in section 10.2.2). The comparison is brutal: at \$10.67, email is profitable; at more than \$68, the other two channels are not **if we count only this order**. Let us keep this idea in mind: we will discuss it without brushing it aside.

One detail catches the eye: the ad platforms report **68,231 clicks** for paid advertising, but the website measures only **17,783 sessions** from this source, about **26%**. These two numbers do not measure the same thing: the click is counted **by the platform** when the person clicks; the session is counted **by you** when the page loads and the tracking runs. In between, there are accidental clicks, bots, pages abandoned before loading, tracking refusals… (see section 10.3). The gap is **deliberately large** in the simulated data: on a real website, the two numbers are usually much closer, and a very low ratio should trigger a technical check before any conclusion.


### 10.2.2 ROAS, ROI: from revenue to margin

Two acronyms come up again and again:

- **ROAS** (*return on ad spend*) is the attributed revenue divided by the spend: $\text{ROAS}=\dfrac{\text{attributed revenue}}{\text{spend}}$;
- **ROI** (return on investment) relates the **net gain** to the spend: $\text{ROI}=\dfrac{\text{margin}-\text{spend}}{\text{spend}}$.

ROAS is easy to compute and **misleading**: it compares revenue, which contains the purchase cost of the products (and the sales tax, if we are not careful), with a spend. A ROAS of 3 does not say whether we are making or losing money: everything depends on the **margin**. The **break-even ROAS** is the inverse of the margin rate: with a gross margin of 38% of revenue before tax, we need a ROAS (before tax) above $1/0.38\approx2.6$ to cover the advertising, and that is before paying for staff, rent, and delivery.

Let us compute these measures by source, linking each order to its gross margin before tax (revenue before tax minus the purchase cost of the items, Volume I, section 1.5.4).

```python
w = s[s["order_id"].notna()].merge(m, on="order_id")
g = w.groupby("source").agg(orders=("revenue", "size"), revenue=("revenue", "sum"), margin=("margin", "sum"))
r = cost[["spend"]].join(g)
r["roas"] = r["revenue"] / r["spend"]                      # revenue before tax
r["roi_%"] = (r["margin"] - r["spend"]) / r["spend"] * 100
r["margin_after_ads"] = r["margin"] - r["spend"]
digits = {"spend": 0, "revenue": 0, "margin": 0, "roas": 2, "roi_%": 1, "margin_after_ads": 0}
print(r[list(digits)].round(digits).to_string())
```
<!--output-->
```text
          spend  revenue   margin  roas  roi_%  margin_after_ads
source                                                          
email    8240.0  61897.0  23090.0  7.51  180.2           14850.0
paid    42374.0  43859.0  16656.0  1.04  -60.7          -25718.0
social  22529.0  28913.0  11109.0  1.28  -50.7          -11419.0
```

Reading the result. Email has a ROAS of **7.5** and an ROI of **+180%**: \$8,240 spent for \$23,090 of margin, a net gain of about \$14,850. Paid advertising has a ROAS of **1.04** and an ROI of **−61%**: \$42,374 spent for \$16,656 of margin, a **loss** of about \$25,700. Social media is at **−51%**. A ROAS of 1.04 **looks** acceptable ("I get my spending back in revenue") while the channel destroys value: that is why ROAS alone is not enough.

![ROAS before tax by source (bars) and break-even ROAS (dashed line). Only email is above the break-even line; paid advertising and social media are below it.](figures/ch10-roi-source.png)


Two reservations nevertheless prevent us from concluding "paid advertising must be cut":

1. The calculation counts only the sale made **in the session** that came from this source. A customer acquired today may come back: this is **customer lifetime value**, studied in chapter 4 (section 4.3).
2. The ROI assumes that **all** these orders are due to the advertising. If the customer would have bought anyway, the advertising brought in nothing (sections 10.2.5 and 10.2.6).


### 10.2.3 The cost of acquiring a customer

An order is not a **new customer**. The **customer acquisition cost** (CAC) is the spend divided by the number of **new customers** obtained. In our data, an order belongs to a new customer when it is the first **observed** order of that customer.

```python
new = w.groupby("source")["first_order"].sum()
cac = (cost["spend"] / new.reindex(cost.index)).round(0)
# margin over 24 months of a customer who signed up in 2023 (computed in the workbook, application 10.3)
value = 149.1
print(pd.DataFrame({"new_customers": new.reindex(cost.index), "cac_dollars": cac}).to_string())
print("value of a customer over 24 months (gross margin): $" + str(value),
      "| new customers of the year, all sources:", int(new.sum()), "out of", len(w), "orders")
```
<!--output-->
```text
        new_customers  cac_dollars
source                            
email              42        196.0
paid               32       1324.0
social             23        980.0
value of a customer over 24 months (gross margin): $149.1 | new customers of the year, all sources: 345 out of 6078 orders
```

The numbers are **spectacular**: **\$1,324** per new customer for paid advertising (32 new customers), **\$980** for social media (23 new), **\$196** for email (42 new). Compare this with what a customer brings in: about **\$149** of gross margin over the first two years (detailed calculation in the workbook). At first glance, we are losing money everywhere.

This must be qualified, for two reasons. First, **only 345 orders out of 6,078** are first orders: the great majority of sales come from existing customers, whom the advertising also reaches, and which cannot be counted as acquisition. Second, these calculations charge all the spend to **new** customers, whereas part of the budget serves to **retain** existing ones. The cost per order (10.2.1, \$79 for paid) and the CAC (\$1,324) therefore answer two different questions, and **neither** says what the advertising caused: if some of these sales would have happened anyway, its true cost is higher; if it starts purchases that are completed through another source, it is lower. **Only a test** (10.2.6) could tell. What we can say without a test: at these levels, and with orders linked in this way, paid advertising does not pay for itself on a new customer's first order.


### 10.2.4 Spend and orders: average cost is not marginal cost

The cost per order is an **average** cost. To decide whether to increase or reduce the budget, what counts is the cost of the **additional order**: what the 1,001st order would cost if we spend a little more. The two can differ a lot (diminishing returns: the first dollars reach the easy audiences, the next ones audiences that are less and less receptive).

To measure it, we compare **month by month** the paid spend and the orders from that source.

![Paid advertising spend and orders from the paid source, by month in 2025. The higher the spend, the more orders there are, but November and December combine high spend and high season.](figures/ch10-spend-orders.png)


The relationship is clear (**correlation of 0.84** between spend and orders). A simple regression gives a slope of about **0.021 order per dollar**, in other words an apparent marginal cost of about **\$48** per additional order (1 ÷ 0.021), **less** than the average cost of \$79. It is tempting to conclude: "let us increase the budget."

But look at the November and December points: spend is high there **and** so is the season (total traffic goes from 10,000 to 14,500 sessions). **Spend is correlated with the season** (correlation of 0.94 between paid spend and the month's total traffic), exactly as in the advertising example of Volume I. To separate the two, we add the month's total traffic as a control variable.

```python
import statsmodels.formula.api as smf
naive = smf.ols("ord ~ spend", q).fit()
adjusted = smf.ols("ord ~ spend + total_traffic", q).fit()
for name, mod in [("no control", naive), ("with the month's traffic", adjusted)]:
    b, (lo, hi) = mod.params["spend"], mod.conf_int().loc["spend"]
    print(f"{name:24s} orders per $1,000: {1000 * b:5.1f}  (95% CI: {1000 * lo:5.1f} to {1000 * hi:5.1f})  "
          f"| p = {mod.pvalues['spend']:.3f}")
```
<!--output-->
```text
no control               orders per $1,000:  20.9  (95% CI:  11.3 to  30.4)  | p = 0.001
with the month's traffic orders per $1,000:   3.7  (95% CI: -21.8 to  29.2)  | p = 0.750
```

Without control, \$1,000 of spend seems to bring in **20.9 orders** (from 11.3 to 30.4: the interval is clear). With the month's traffic as a control, the effect falls to **3.7 orders** per \$1,000, with an interval that contains zero and goes from −21.8 to 29.2: **we know almost nothing anymore**, neither that the spend has no effect, nor that it has one. (Total traffic contains the paid sessions themselves; with the traffic from the other sources only, the result is the same: 4.2 orders, from −21.5 to 29.8.) Twelve months are enough to show that a link exists, but not to separate it from the season. This is the same lesson as in Volume I: a correlation between a spend and a result does not measure the effect of the spend when both follow the same season. To measure a **marginal cost**, we must make the spend **vary** independently of the season: that is a **test**.


### 10.2.5 Attribution: who gets the credit for an order?

In real life, a customer does not come just once. They see an ad on a social network, come back through a search engine three days later, click on an email, then type in the website's address to buy. **Which source should get the order?** This is the question of **attribution**, and the answers differ.

The most common models:

- **last click**: all the credit to the **last** source before the purchase;
- **first click**: all the credit to the **first**;
- **linear**: the credit is shared **equally** among all the touchpoints;
- **U-shaped** (position-based): 40% to the first touchpoint, 40% to the last, 20% shared among those in the middle.

Our sessions have only one source each: we therefore cannot compare these models on the real data. We will **make up 4,000 customer journeys**, of 1 to 5 touchpoints, arranging for social media and advertising to come rather at the **start** of the journeys, and direct and email rather at the **end** (which is common in practice). **These journeys are invented**; they serve only to show how the chosen model moves the credit around.

```python
journeys = O.made_up_journeys(4000)
print("examples:", journeys[:3])
models = ["last click", "first click", "linear", "U-shaped"]
cred = pd.DataFrame({mo: O.attribution(journeys, mo) for mo in models}).mul(100).round(1)
print(cred.loc[["direct", "email", "organic", "paid", "social", "referral"]].to_string())
```
<!--output-->
```text
examples: [['social', 'email', 'organic', 'paid', 'direct'], ['organic', 'social', 'social'], ['paid', 'paid', 'email', 'organic']]
          last click  first click  linear  U-shaped
direct          40.8         16.6    26.5      27.7
email           24.6         11.6    19.0      18.5
organic         17.8         25.5    22.6      22.0
paid             9.6         21.0    14.8      15.1
social           3.8         20.8    12.9      12.6
referral         3.4          4.6     4.3       4.1
```

The same population of 4,000 orders gives **different rankings**. With **last click**, direct receives 40.8% of the credit and email 24.6%, while paid advertising (9.6%) and social media (3.8%) look almost useless. With **first click**, the roles are reversed: social media goes up to **20.8%** and paid advertising to **21.0%**, while direct falls to 16.6%. The linear and U-shaped models lie in between.

![Share of the credit given to each source by attribution model, over 4,000 made-up journeys. Last click favors direct and email; first click favors social media and paid advertising.](figures/ch10-attribution.png)


No model is "the right one": each is a **convention**. (Your tool may not offer them all: Google Analytics 4 dropped first click, linear, time decay, and position-based in the fall of 2023, and kept only last click and a "data-driven" model; *not run here*.) Last click rewards the source that **closes** the sale (email, direct) and ignores those that **start** it (social media, advertising); first click does the opposite. A dashboard that shows only one model makes a decision for you. The good practice: **compare at least two models**, and act on a budget only if the conclusion **survives** the change of model. In our example, the only robust finding is that email and direct close more often than they start (65% of last touchpoints, 28% of first ones), and that paid and social do the opposite.


### 10.2.6 Incrementality: what the advertising really caused

Even a good attribution model shares out **the orders that took place**; it does not say how many **would not have taken place without the advertising**. The only way to find out is the same as for an A/B test (chapter 2): **compare** an exposed group with an unexposed **control group**, formed **at random**. What is added in the exposed group is called **incremental**.

We make up a test: 60,000 people, 20% of whom, drawn at random, do **not** see the ad. The baseline purchase rate is 3%, and the ad adds 0.3 point (**built-in truth**: in real life, we would not know it).

```python
t = O.holdout_test()
exp, ctl = t[t["exposed"] == 1], t[t["exposed"] == 0]
print(f"exposed: {len(exp):,} people, purchase rate {exp['purchase'].mean() * 100:.2f}% "
      f"| control: {len(ctl):,} people, {ctl['purchase'].mean() * 100:.2f}%")
incremental = exp["purchase"].sum() - ctl["purchase"].mean() * len(exp)
last_click = int(exp.loc[exp["clicked"] == 1, "purchase"].sum())
print(f"incremental purchases (estimated): {incremental:.0f} "
      f"| purchases attributed by last click: {last_click}")
```
<!--output-->
```text
exposed: 47,994 people, purchase rate 3.31% | control: 12,006 people, 2.95%
incremental purchases (estimated): 174 | purchases attributed by last click: 683
```

The 47,994 exposed people buy at **3.31%**, the 12,006 control people at **2.95%**: the difference is **0.36 point**. Over the exposed people, this represents about **174 incremental purchases**. Yet last click credits the advertising with **683 purchases** (those of exposed people who clicked before buying). The gap is **one to four**: according to this estimate, about three out of four purchases "attributed" to the advertising would have taken place without it. This is what the test reveals and what attribution cannot see.

Three precautions for a real test:

- The control group must be **drawn at random** (or, failing that, be a comparable geographic area or a control period), not chosen by hand.
- It must be **large enough**: here, the 0.36-point difference on 12,006 control people remains uncertain: its 95% interval goes from 0.02 to 0.70 point (workbook, application 10.4; see also section 2.5 on power).
- The test measures the effect of **this** advertising, on **this** population, **now**: it does not generalize blindly.


### 10.2.7 Four pitfalls of a profitability calculation

**Cannibalization between channels.** A person who receives an email from the shop is **already** a customer or interested: they might have bought by typing in the address ("direct"). Email shows a ROAS of 7.5, but this number **probably overstates** its effect, because its audience is already won over. Conversely, paid advertising targets a colder audience: it may bring fewer immediate sales and more **awareness**, which last click does not see.

**Every platform counts itself a winner.** Each ad platform often credits itself with the orders it touched: add up their reports, and the total exceeds the actual number of orders. The only reliable total is that of **your order database**.

**The attribution window.** Is an order placed 28 days after a click due to that click? Each tool sets its window (7, 30, 90 days); changing it changes the numbers. Set it **before** looking at the results.

**ROI on the first order.** We have seen it: counting only the first order understates the value of a loyal customer, but counting that value in full credits the advertising with sales it did not cause. No simple calculation settles the matter: one more reason to **test**.

> ✅ **Key takeaways.**
> - Three costs: **per click**, **per order**, **per new customer**. The last is the highest and the most honest about acquisition.
> - **ROAS** compares revenue with a spend and says nothing about the margin; **ROI in dollars of margin** is the right measure. The break-even ROAS is the inverse of the margin rate.
> - Spend and orders **follow the season**: a monthly correlation does not give the marginal cost. To know it, we must **vary** the spend.
> - **Attribution** models are **conventions**: compare at least two before acting.
> - **Incrementality** is measured with a **control group** drawn at random; it can divide by four the credit given by last click.

> 📒 **Practice.** Workbook, chapter 10: applications 10.3 and 10.4, exercises 10.5 to 10.8.


## 10.3 Reading a web analytics tool without being fooled

In a real company, we almost never analyze a "raw" session file like the one in this chapter: we read **reports** produced by a web analytics tool, the most widespread of which is **Google Analytics**. This section does not run that tool and reproduces none of its screens. It explains **how to read its reports**, what makes them incomplete, and how to **reconcile** them with the order database, which remains the reference.

> ⚠️ **Not run here, and to be checked.** The names of reports, metrics, and menus in a commercial tool **change from one version to another** and with the language. The terms below are general **concepts**; for any precise name, exact definition, or metric calculation, **consult the documentation of the version you use**.

### 10.3.1 A tool's vocabulary, and what is really computed

A tool's report is only a **calculation on events**. The table matches the common concepts with what we have computed in this chapter, with the pitfall of each.

| Concept in a tool (not run here) | What it is | Equivalent in this chapter | Pitfall |
|-------------|-----------------|---------------|-----------------|
| **User** | a browser or device recognized by an identifier | not in the file (one session per row) | a user is not a person (two devices = two users) |
| **Session** | a group of events by one user, ended by inactivity | one row of `web_sessions.csv` | the exact definition (length of inactivity, midnight) differs from one tool to another; in Google Analytics 4, 30 minutes of inactivity by default, adjustable |
| **Event** | a measured action (page view, click, add to cart, purchase) | the columns `add_to_cart`, `checkout_started`, `ordered` | a badly placed event fires twice or never (10.3.5) |
| **Conversion** (key event) | an event we declare important | `ordered` | we count events, not necessarily actual orders |
| **Channel group** | default grouping of sources | the `source` column | the grouping rules are the tool's, not yours |
| **Source / medium / campaign** | the precise origin of a session | `source` (a single value) | without campaign parameters in the links, a good part falls into "direct" |
| **Conversion rate** | conversions ÷ (sessions or users) | `ordered / sessions` | the denominator changes the number (10.1.1) |
| **Bounce / engagement rate** | share of sessions "without interaction" or "engaged" | `page_views == 1` here | the definition has changed: in Google Analytics 4, a bounce is a session that is not "engaged" (no more than 10 seconds, no key event, fewer than two pages) |
| **Funnel** | steps of a path | section 10.1.3 | an open funnel and a closed one do not count the same way |
| **Attribution model** | rule for sharing the credit | section 10.2.5 | the models available and the window depend on the tool (10.2.5) |

The principle for reading a report: **never accept a number whose definition you do not know**. Before comparing two reports, two periods, or two tools, check that they count the same thing.

### 10.3.2 Incomplete data: consent and blockers

A web analytics tool sees only the visitors whose **browser runs its tracking code**. People who **refuse** tracking (consent requested by a banner, according to the rules of your country) and those who use a tracking **blocker** are **invisible**, or replaced by an **estimate**: some tools model the behavior of those who refuse from that of the visitors who accept (with Google Analytics, this depends on how the website has set up its consent banner: in the "basic" setup, nothing at all is sent for a visitor who refuses). This is not a detail: on some websites, it is a quarter of the traffic or more, and the proportion varies with the source, the device, and the audience.

To measure the effect, we **make up** a "tool view": we assume that the proportion of visitors measured depends on the source (from 55% for social media to 95% for email, whose audience is already made up of customers). **These rates are invented**; in real life, they are known only by comparing with the order database.

```python
view = O.tool_view(s)
cmp_src = pd.DataFrame({"actual_sessions": s.groupby("source").size(),
                        "seen_sessions": view.groupby("source").size(),
                        "actual_orders": s.groupby("source")["ordered"].sum(),
                        "seen_orders": view.groupby("source")["ordered"].sum()})
cmp_src["actual_share_%"] = (cmp_src["actual_orders"] / cmp_src["actual_orders"].sum() * 100).round(1)
cmp_src["seen_share_%"] = (cmp_src["seen_orders"] / cmp_src["seen_orders"].sum() * 100).round(1)
n_seen = int(view["ordered"].sum())
print(f"sessions seen: {len(view):,} ({len(view) / len(s) * 100:.1f}%) "
      f"| orders seen: {n_seen:,} ({n_seen / s['ordered'].sum() * 100:.1f}%)")
print(cmp_src[["actual_orders", "seen_orders", "actual_share_%", "seen_share_%"]].to_string())
```
<!--output-->
```text
sessions seen: 95,496 (75.2%) | orders seen: 4,821 (79.3%)
          actual_orders  seen_orders  actual_share_%  seen_share_%
source                                                            
direct             2467         2084            40.6          43.2
email               772          736            12.7          15.3
organic            1736         1321            28.6          27.4
paid                535          330             8.8           6.8
referral            239          158             3.9           3.3
social              329          192             5.4           4.0
```

The made-up tool sees **75.2%** of sessions and **79.3%** of orders: a quarter of the sessions and a fifth of the orders are missing, and above all they are missing **unevenly**. Email's share of orders goes from 12.7% to **15.3%**, that of paid advertising from 8.8% to **6.8%**, that of social media from 5.4% to **4.0%**. This imbalance distorts decisions: let us compute the ROAS of each source with the orders **seen** instead of the actual orders.

```python
spend_s = camp.groupby("source")["spend"].sum()
wv = view[view["order_id"].notna()].merge(m, on="order_id")
roas = pd.DataFrame({"actual_roas": w.groupby("source")["revenue"].sum() / spend_s,
                     "tool_roas": wv.groupby("source")["revenue"].sum() / spend_s}).dropna().round(2)
print(roas.loc[["email", "social", "paid"]].to_string())
```
<!--output-->
```text
        actual_roas  tool_roas
source                        
email          7.51       7.14
social         1.28       0.74
paid           1.04       0.65
```

The ROAS of paid advertising goes from **1.04** to **0.65** and that of social media from **1.28** to **0.74**, while that of email hardly moves (from 7.51 to 7.14). A tool that undercounts the "cold" sources more makes them look **even less profitable** than they are. Without reconciliation with the database, we would be wrong by more than **a third** on the paid channel.

> 💡 **Missing data are not missing at random.** Refusing to be tracked depends on the audience and the source: it is the same problem as the "not at random" missing values of Volume II (section 1.1.3). It cannot be fixed by multiplying by a single coefficient.


### 10.3.3 Sampling, privacy thresholds, and delays

Three other properties of these tools change how a report should be read. They are described here without being run; the exact names and thresholds are **to be checked** in the documentation.

**Sampling.** To answer a complex question quickly on a lot of data, a tool may compute its report on only **part** of the sessions and **extrapolate**. The result is an **estimate with its uncertainty**, not a count: a visibly sampled report (some tools show it with an icon or a note) cannot be compared with an exact count. Let us measure the effect on our data by keeping only 10% of the sessions.

```python
smp = s.sample(frac=0.10, random_state=1)
rows = []
for src, gg in smp.groupby("source"):
    k, n = int(gg["ordered"].sum()), len(gg)
    lo, hi = O.wilson(k, n)
    rows.append((src, n, round(k / n * 100, 2), round(lo * 100, 2), round(hi * 100, 2)))
print(pd.DataFrame(rows, columns=["source", "sample_sessions", "conversion_%", "ci_low_%",
                                  "ci_high_%"]).to_string(index=False))
```
<!--output-->
```text
  source  sample_sessions  conversion_%  ci_low_%  ci_high_%
  direct             3524          6.13      5.38       6.97
   email              877          9.58      7.80      11.71
 organic             4327          4.09      3.54       4.72
    paid             1751          3.08      2.37       4.00
referral              621          3.54      2.35       5.31
  social             1602          2.43      1.79       3.31
```

On 10% of the sessions, email conversion is estimated at 9.58% with an interval from **7.80% to 11.71%**, whereas the exact calculation gives 8.68%; social media conversion is estimated at 2.43% for a true value of 2.16%. The small sources suffer most: referral has only 621 sessions in the sample, and its interval goes from 2.35% to 5.31%. Conclusion: a sampled report **is enough for a general trend**, not for comparing two small sources.

**Privacy thresholds.** To protect people, a tool may **hide** rows whose count is too small (for example in demographic reports on a small number of users). A report with missing rows therefore does not add up: the sum of the visible rows may be lower than the total shown. This is the idea of small counts from Volume II (chapter 5, section 5.4.2).

**Processing delays.** A tool's data are not always final when we read them: the last few days may be **incomplete** and fill in later (Google Analytics 4 announces 24 to 48 hours of processing, and some data arrive later still). A report read in the morning often shows yesterday too low. Never compare "yesterday" with a complete average without waiting for the processing delay.


### 10.3.4 Reconciling the tool and the order database

The web analytics tool and the **order database** do not tell the same story, and the database is the authority on revenue. The analyst's job is to **understand the gap**, following the three-step method of Volume II (section 3.3.2): compare the **counts**, compare the **totals**, **explain** the difference.

**Step 1: the counts.** In 2025, the database contains **12,946 orders**, of which **6,078** for the `Website` channel, 5,442 for `Shop`, and 1,426 for `Social` (selling through social media, not to be confused with the website's traffic *source* `social`). A web analytics tool, installed on the **website**, can only see orders **placed on the website**: at best 47% of the year's orders.

![From the orders in the database to those seen by the web analytics tool. Sales in the shop and through social media do not go through it; among those of the website, part escapes tracking (made-up tool view).](figures/ch10-reconciliation.png)


**Step 2: the totals, month by month.** Within the scope of the website, we compare the number of orders **per month** between the database and the session file.

```python
db_site = ord25[ord25["channel"] == "Website"].groupby(ord25["order_date"].dt.month).size()
web = s.groupby(s["date"].dt.month)["ordered"].sum()
seen = view.groupby(view["date"].dt.month)["ordered"].sum()
rec = pd.DataFrame({"database": db_site, "web_sessions": web, "made_up_tool": seen})
rec["web_gap"] = rec["web_sessions"] - rec["database"]
rec["tool_coverage_%"] = (rec["made_up_tool"] / rec["database"] * 100).round(1)
print(rec.loc[[1, 6, 11, 12]].to_string())
print("total gap, web sessions - database:", int(rec["web_gap"].abs().sum()),
      "| yearly coverage of the made-up tool:",
      f"{rec['made_up_tool'].sum() / rec['database'].sum() * 100:.1f}%")
```
<!--output-->
```text
    database  web_sessions  made_up_tool  web_gap  tool_coverage_%
1        451           451           362        0             80.3
6        468           468           381        0             81.4
11       715           715           558        0             78.0
12       910           910           719        0             79.0
total gap, web sessions - database: 0 | yearly coverage of the made-up tool: 79.3%
```

The session file matches the database **exactly** (zero gap, because the simulated data link every order to a session). The made-up tool, for its part, covers **79.3%** of orders over the year, with a monthly coverage that stays close to that level. In a real situation, we read this coverage as an **indicator of tracking quality**: we compute it every month, and a **sudden drop** (for example after a change to the consent banner or an update of the website) is the sign of a technical problem, not of a fall in sales.

**Step 3: explain.** The possible causes of a coverage gap fall into a few families: the **scope** (sales outside the website), **consent and blockers**, **implementation errors** (code missing from a page), **duplicate events** (next section), and processing **delays**. We test them one by one, as we did for the register and the website in Volume II.


### 10.3.5 The reliability of events: a purchase counted twice

Tools count **events** triggered by code placed in the pages. If this code is badly placed, it fires **twice** (for example when the visitor reloads the confirmation page) or **never** (a page without the code, a loading error, a browser that blocks it). In both cases, the number of conversions moves away from the number of orders.

Let us make up the first case: for 3% of orders, the "purchase" event is sent twice.

```python
ev = O.duplicate_events(s)
print(f"purchase events received: {len(ev):,} | distinct orders: {ev['order_id'].nunique():,} "
      f"| surplus: {(len(ev) / ev['order_id'].nunique() - 1) * 100:.1f}%")
deduplicated = ev.drop_duplicates("order_id")
print(f"after removing duplicates on the order identifier: {len(deduplicated):,}")
```
<!--output-->
```text
purchase events received: 6,262 | distinct orders: 6,078 | surplus: 3.0%
after removing duplicates on the order identifier: 6,078
```

The tool would record **6,262** purchases for **6,078** actual orders, a surplus of **3.0%**: the tool's revenue would be inflated by about as much. The remedy is to **give each purchase a unique identifier** (the order number) and to **remove duplicates**: it is the equivalent, for an event, of the unique key of Volume II (section 2.2.2). Google Analytics 4, for example, provides a parameter for this, `transaction_id`, which its documentation asks you to send with every purchase precisely to avoid duplicates (*not run here*). A tool's revenue that is systematically higher than the database's is a classic sign of duplicates (or of a tax, shipping fees, or canceled orders counted on one side only); revenue that is lower suggests missing events.


### 10.3.6 A checklist before believing a report

Before making a decision based on a web analytics report, ask these questions:

1. **What is the definition** of each metric (session, conversion, rate), for **this version** of the tool?
2. **Is the report sampled?** Are small rows hidden?
3. **Are the data complete** for the period (processing delay)?
4. **What share of the traffic is invisible** (consent, blockers), and **is it the same for every source**?
5. **Are conversions free of duplicates** and aligned with the order database?
6. **Does the scope** match the question (sales in the shop, sales by phone, marketplace)?
7. **Is a comparison** made over the **same period** and with the **same settings**?
8. **Could a test** say whether the spend **caused** the orders (10.2.6)?

> ✅ **Key takeaways.**
> - A tool's report is a **calculation on events**: demand its **definition** before reading it.
> - A tool's data are **incomplete** (consent, blockers, delays), and **unevenly** so depending on the source: this can reverse a budget decision.
> - The **order database** remains the reference: **reconcile** every month (counts, totals, explanation) and track the tool's **coverage**.
> - **Events** can be counted twice or never: **remove duplicates** on the order identifier.
> - The menus and names of a commercial tool change: **check the documentation** of your version.

> 📒 **Practice.** Workbook, chapter 10: application 10.5, exercises 10.9 and 10.10.


## Chapter 10 summary

You can now:

- **speak the language of the web** (visitor, session, source, conversion) and always state the **denominator** of a conversion rate;
- **measure conversion by source** with its **confidence interval**, follow a **funnel** step by step, compare with the **same month** of the previous year;
- **explain** why more traffic can lower the overall conversion rate (mix effect) and recognize the pitfalls of "direct" traffic, of the session, and of the first order;
- **compute** three costs (per click, per order, per new customer), tell **ROAS** from **ROI in dollars of margin**, and know the **break-even** ROAS;
- **recognize** that a monthly correlation between spend and orders follows the **season** and does not give the marginal cost;
- **compare** **attribution** models (last click, first click, linear, U-shaped) and **measure what is incremental** with a control group;
- **read a web analytics tool**: demand the definitions, anticipate incomplete data (consent, blockers), sampling, thresholds, and delays, **reconcile** with the order database, and **remove duplicate** events.

The chapter has put numbers on ideas that often remain convictions:

| Question | What we measured |
|---|---|
| Conversion of sessions | 4.78% on average; from 2.16% (social) to 8.68% (email) |
| Funnel | 14.3% of sessions add to the cart; 57.2% of these start the checkout; 58.7% of those order |
| Adding 10,000 social media sessions | +216 orders, but the overall conversion rate falls from 4.78% to 4.59% |
| ROAS before tax | email 7.51; social 1.28; paid advertising 1.04 (break-even ≈ 2.6) |
| ROI on margin | email +180%; social −51%; paid advertising −61% |
| Spend and orders | 20.9 orders per \$1,000 without control; 3.7 (from −21.8 to 29.2) with the month's traffic |
| Attribution (made-up journeys) | paid advertising receives 9.6% of the credit with last click and 21.0% with first click |
| Incremental (made-up test) | 174 incremental purchases against 683 attributed by last click |
| Tool view (made up) | 79.3% of orders seen; the ROAS of paid advertising falls from 1.04 to 0.65 |

The thread running through the chapter fits in one sentence: **a marketing number makes sense only when related to its definition, its cost, and what would have happened without it**. Conversion describes, ROI puts a number on it, and only the comparison with a control group establishes the cause; and the tool that produces the numbers must itself be **reconciled** with the order database.

> ⚠️ **An honest reminder.** The journeys with several touchpoints, the control group, the tool view, and the duplicate events are **made up** to illustrate a mechanism: they do not describe the real shop. Google Analytics was not run; its concepts are described, and are **to be checked** in the documentation of your version.

This chapter was **supplementary**: the rest of the volume does not assume it. Chapter 11 moves to new ground: **operations** and the **supply chain** (deliveries, inventory, suppliers).

> 📒 **Practice.** Workbook, chapter 10: applications 10.1 to 10.5 (conversion by source, funnel, profitability by source, attribution and control group, reconciliation of a web tool) and exercises 10.1 to 10.10.


---

# Chapter 11: ➕ Operations and Supply Chain Analytics

> "A customer does not judge your warehouse: they judge the day the parcel arrives."

> 🧭 **Supplementary chapter.** It is entirely optional: the rest of the volume does not rely on it. It applies the tools of chapters 1 and 2 (distributions, confidence intervals, comparing proportions) to questions of **operations**: delivering on time, not running out of stock, choosing reliable suppliers.

The owner of the shop writes to you one Tuesday, sounding a little weary: "*Several customers are complaining about late deliveries, and on my side I keep running out of products that sell well. I don't know whether the problem comes from the carriers, from my suppliers, or from the way I order. Can you take a look?*"

It is a question for an analyst, and it has a peculiarity: **three problems hide behind a single complaint**. A late parcel may come from preparation (the shop), from transit (the carrier), or from a period of high demand (December). A stockout may come from a slow supplier, from a reorder point set too low, or from demand that has risen. These causes blur together in an average, and separating them is precisely the analyst's job.

The chapter follows the chain starting from the end, the one the customer sees: first what the customer experienced (the delivery, section 11.1), then what the shop controls the most (its inventory, section 11.2), and finally what it controls the least (its suppliers, section 11.3). Three ideas organize it. The first is that **a delay is described by its distribution, not by its average**: the customer who waits eight days is not comforted by an average of six. The second is that inventory is a **trade-off you can put a number on**, between the service provided and the money tied up: each point of stockouts avoided has a price. The third is that a comparison between suppliers or between carriers only makes sense with its **uncertainty**: over a few dozen orders, everyone looks good or bad depending on the week.

> ⚠️ **What this chapter is not.** It is not a logistics course: we do not optimize delivery routes, size a warehouse, or model networks. We measure what the shop's data allow us to measure, with simple formulas and honesty about their limits.

## The path through this chapter

Each section answers one question from the owner.

| Section | Question | Central idea |
|---|------|------------|
| 11.1 | Are deliveries late, and because of whom? | Time per step, percentiles rather than the mean, comparing carriers with intervals, the December effect |
| 11.2 | Why are there stockouts, and how can we reduce them? | Turnover and days of cover, reorder point and safety stock, economic order quantity, service/stock trade-off replayed on the data |
| 11.3 | Which suppliers are reliable? | Promised versus actual lead time, fill rate, scorecard with intervals, impact on stockouts |

## The chapter's data

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generator `build/analysis_data_a3.py`): the shop is fictional. We therefore know the **built-in truth**, and we will reveal it at the end of each study, so that you can see what the analysis recovers and what it misses.

- `deliveries.csv`: one row per order sent (Website and Social channels, 2023 to 2025), with the carrier, the ship and delivery dates, the time promised to the customer (six days), a late flag, and a damaged-parcel flag (section 11.1).
- `daily_stock.csv`: the stock level, the demand, and any stockout of **twenty products**, **every day of 2025**, with the reorder point in force (section 11.2).
- `purchase_orders.csv`: **1,500 purchase orders** from 2023 to 2025, with the supplier, the promised and actual lead times, and the quantities ordered and received (section 11.3).
- `products.csv`, `order_lines.csv`, `returns.csv`: the price and cost of the products, the order lines, and the returns, to link a late delivery to a cost (sections 11.1 and 11.2).

The deliveries file also contains "Store pickup" orders: the customer comes to collect the parcel, and yet a carrier appears in the file (a transfer from warehouse to store, or a default entry). A pickup is not a delivery in the customer's sense: we set these orders aside from the start, and that is our first analyst's decision to document.


In the raw file, 1,373 of the 19,420 rows are store pickups; that leaves **18,047 deliveries** to analyze.


## 11.1 Deliveries and service level

The owner's first question is the customer's: *does it arrive on time?* This section breaks a delivery time down into steps, describes it by its distribution rather than by its mean, compares carriers while taking uncertainty into account, untangles the December effect, and then puts a figure on what a damaged parcel and a late delivery cost. It ends with a comparison with the built-in truth.

### 11.1.1 One delivery, two steps and a total

From the customer's click to their door, two things happen: the shop **prepares** the order (from order to shipment), then the carrier **transports** it (from shipment to delivery). Together they make up the **total** time the customer experienced. Each step has a different person in charge, so each step must be measured separately: a total time of six days does not say who lost time.

The file contains all three dates; we only have to subtract them. Times are counted in **whole days** (the file does not give the time of day), which makes the percentiles move in steps: we will come back to this.

```python
steps = deliv[["preparation", "transit", "total"]]
summary = steps.describe(percentiles=[0.5, 0.9, 0.95]).loc[["mean", "50%", "90%", "95%", "max"]]
print(summary.round(2))
```
<!--output-->
```text
      preparation  transit  total
mean         1.61     4.13   5.74
50%          1.00     4.00   6.00
90%          3.00     6.00   8.00
95%          3.00     6.00   8.00
max          8.00    10.00  14.00
```


Preparation takes 1.61 days on average (median 1 day), transit 4.13 days (median 4 days): **transit accounts for about 72% of the total time**. The mean total is 5.74 days, the median 6 days, and the slowest 10% of deliveries take 8 days or more. The longest time observed is 14 days.

> 💡 **Intuition.** To find the step that costs the most time, compare the **means per step** (they are what adds up). To find out what the customer experiences, look at the **distribution of the total**.

### 11.1.2 The mean, the median, and the percentiles

A delivery time is a **skewed** variable: it is bounded below (here, nothing is delivered in less than two days) and can stretch out at the top (a lost parcel, a weekend, an overloaded carrier). For such a variable, the mean hides the tail, which is precisely what customers complain about. The right summary is a small set of **percentiles**: the median (at least half the customers wait that long or less), the 90th percentile (nine customers out of ten wait that long or less), and the 95th.

But a percentile alone says little to the owner, who **promised six days**. The quantity that speaks to the customer is the **on-time delivery rate**: the share of orders delivered within the promised time. Logisticians speak of OTIF (*on time, in full*) when they add completeness to it; here we only have the timing.


Over the whole period, **72.8% of orders arrive within the promised six days** and **27.2% arrive late**. One detail shows how fragile the promise is: 25.8% of orders arrive **on the last day allowed**, and the slightest hitch would tip them over to join the 27.2% of late ones. A promise set at the median, as here, is broken more than one time in four: that is a choice, not a fatality.


![Distribution of total delivery times: the blue bars keep the six-day promise, the orange bars break it.](figures/ch11-delivery-times.png)

> ⚠️ **Pitfall.** Times in whole days give percentiles that jump (here the 90th and 95th percentiles are the same number). Do not compare the percentiles of two periods to within one day without looking at the histogram.

> 📒 **Practice.** Workbook, chapter 11: application 11.1, exercises 11.1 and 11.2.

### 11.1.3 Who is late? Comparing carriers

Three carriers share the shipments. The owner's question becomes: *do their late rates really differ, or is it chance?* The answer relies on what you learned in Volume I (section 1.3): a rate computed on a sample comes with a **sampling error**, measured by a confidence interval. For a proportion, the **Wilson** interval is more reliable than the basic formula when the proportion is close to 0 or 1; the `wilson` function in `build/tools_ch11.py` computes it.

```python
rows = []
for name, g in deliv.groupby("carrier"):
    p, low, high = O.wilson(g["late"].sum(), len(g))
    rows.append((name, len(g), round(p * 100, 1), round(low * 100, 1), round(high * 100, 1)))
cols = ["carrier", "shipments", "late %", "lower bound", "upper bound"]
print(pd.DataFrame(rows, columns=cols).to_string(index=False))
```
<!--output-->
```text
  carrier  shipments  late %  lower bound  upper bound
Carrier A       8107    16.4         15.6         17.2
Carrier B       6444    27.3         26.2         28.4
Carrier C       3496    51.9         50.3         53.6
```


Carrier A is late on **16.4%** of its 8,107 shipments (interval from 15.6% to 17.2%), B on **27.3%** (26.2% to 28.4%), and C on **51.9%** (50.3% to 53.6%). The intervals **do not overlap**: the gap is not a sampling accident. The classic test comparing two proportions (the one in section 2.1) confirms it for A versus B: the $z$ statistic is 16.0, very far from the values chance produces (beyond about 2, equality is already rejected at the 5% level). Carrier C, which handles 19% of the shipments, is late **one time in two**.

Another factor slips into the data: the **delivery mode**. A pickup point adds time to the journey, and we expect more late parcels than with home delivery.


Home deliveries are late in 20.6% of cases, pickup-point deliveries in **36.9%**. Should we worry that the difference between carriers comes from their split between home and pickup point? No: pickup points make up 41% of carrier A's shipments and 40% of C's, practically the same thing. When another factor is **spread in the same way** across the groups being compared, it does not distort the simple comparison; it is when its spread differs that you must stratify, as in the next subsection.

> 📒 **Practice.** Workbook, chapter 11: application 11.2, exercise 11.3.

### 11.1.4 December: stratify before concluding

The late rate is not stable over the year. A curve by month shows it immediately: the base level is close to 22%, and **December explodes**.


![Share of orders delivered late by month of the order: between a fifth and a quarter from January to November, more than half in December.](figures/ch11-late-by-month.png)

In December, **56.7%** of orders are late, against 22.1% the rest of the year. Both steps get worse: preparation goes from 1.54 to 2.04 days on average, transit from 4.01 to 4.80 days. December orders are only 14.7% of shipments, but they weigh heavily on the overall rate.

The practical question is: *does the ranking of the carriers hold in December and outside December?* This is **stratification**: you compute the same measure within subgroups where the troublesome factor is constant, then you compare.

```python
strata = deliv.assign(period=np.where(deliv["month"] == 12, "December", "other months"))
rates = strata.pivot_table(index="carrier", columns="period", values="late", aggfunc="mean")
print((rates[["other months", "December"]] * 100).round(1))
```
<!--output-->
```text
period     other months  December
carrier                          
Carrier A          12.1      41.0
Carrier B          21.9      59.9
Carrier C          45.7      87.0
```


Outside December, the rates are 12.1% (A), 21.9% (B), and 45.7% (C); in December, 41.0%, 59.9%, and 87.0%. The **ranking is the same** in both strata (A, then B, then C). Nor does the gap between carriers come from how their shipments are spread over the year: each carrier's share of the month's shipments varies by at most 4.0 points between its lowest month and its highest. On the other hand, **December makes things worse for everyone**: even the best carrier sees its late rate more than triple.

> 🧪 **Remark.** Here stratification confirms the simple comparison, which is not always the case. If carrier C had handled half of December's shipments and almost none the rest of the year, its bad grade would have been partly December's: a classic "Simpson's paradox" (Volume I, section 1.1). Computing by stratum is the **safe reflex**, even when it does not change the conclusion.

> 📒 **Practice.** Workbook, chapter 11: application 11.2, exercise 11.4.

### 11.1.5 Damaged parcels and the cost of a late delivery

A damaged parcel is another, rarer, service failure. The method is the same: a rate per carrier, with an interval.


Carrier A damages 0.9% of its parcels (interval from 0.7% to 1.1%), B 1.4%, and C **4.2%** (3.6% to 4.9%): between four and five times the best carrier's rate. In raw numbers, carrier C damaged 147 parcels; at carrier A's rate, it would have damaged about 116 fewer. If we assume that a damaged parcel costs the value of an average order (\$100 here, a full refund; this is an assumption to check with the owner), carrier C's excess damage comes to about **\$11,600** over three years, not counting the dissatisfaction.

What about **late** deliveries? Putting a figure on them is trickier, because the direct cost is not visible in the deliveries. One analyst's reflex is to look for a signal in the **returns**: if customers who were served late return more, that is a measurable cost; if they say they are returning "because of a late delivery", that is a clue. The returns file contains a "Late delivery" reason: let us see what it is worth.


Among orders delivered on time, 18.2% lead to a return; among orders delivered late, 18.0%. **We detect no link between lateness and returns**: the 95% interval of the difference runs from −1.5 to +1.1 points, so a large effect is ruled out, a small one is not. Yet the "Late delivery" reason does exist: 605 returns (12.1% of all returns) for \$26,941 refunded over three years. But among the returns of this type that we can link to an online delivery (424), **73% concern an order delivered on time**, exactly the share of on-time deliveries among all orders: the stated reason tells us nothing about the actual delay.

> ⚠️ **Pitfall.** A return reason is a **statement**, not an observation. It may hide another reason (people blame the delivery rather than say "I changed my mind"), reflect a data entry error, or come from a perception ("six days is long"). Before putting a figure on "the cost of late deliveries" from the reasons, compare them with the measured reality, as we do here. These data therefore show **no measurable cost in refunds**; the real cost may lie elsewhere (reputation, repurchase), and it is measured with other data (satisfaction survey, repurchase rate).

> 📒 **Practice.** Workbook, chapter 11: application 11.3, exercise 11.5.

### 11.1.6 What the built-in truth says

The data were built with known parameters. Here is what our analysis recovers.


| Quantity | Built-in truth | Observed |
|------|----|----|
| Transit of B relative to A | +0.6 days | +0.62 days |
| Transit of C relative to A | +1.4 days | +1.45 days |
| Pickup point relative to home delivery | +0.8 days | +0.77 days |
| Damaged parcels (A, B, C) | 1.0%, 1.4%, 3.5% | 0.9%, 1.4%, 4.2% |
| December: preparation, transit | +0.5 days, +0.8 days | +0.50 days, +0.79 days |

The differences in time are recovered to within a few hundredths of a day. Carrier C's damage rate (4.2%) is a little above the built-in rate (3.5%), and the interval from 3.6% to 4.9% narrowly misses the built-in value. This is not a contradiction: a 95% interval misses the true value about one time in twenty, and we have computed several of them in this section. **Even with 3,496 shipments, a damage rate is known only to within a few tenths of a point**.


> ✅ **Key takeaways.**
> - A delivery time is measured **step by step** (preparation, transit) and summarized by a **median and percentiles**, never by the mean alone.
> - The **on-time delivery rate** is the customer's metric: it depends on the promise you chose.
> - A comparison of rates between carriers comes with **confidence intervals**; **stratification** (by month, by mode) checks that it does not come from another factor.
> - A **stated reason** is not a measurement: check it against the facts before drawing a cost from it.


## 11.2 Inventory: turnover, stockouts, reorder point

This section deals with what the shop controls most directly: how much it keeps in stock and when it orders. It first measures **turnover** and **days of cover**, then **stockouts** and their cost, establishes the **reorder point** rule with its **safety stock**, **replays** the year under another rule to put figures on the trade-off between service and money tied up, and ends with the **economic order quantity**, whose limits it also shows.

### 11.2.1 Turnover and days of cover

Inventory has two faces. For the manager, it is money tied up; for the customer, it is the guarantee of finding the product. Two metrics connect them. **Days of cover** is the number of days of sales the stock can cover:

$$\text{days of cover}=\frac{\text{average stock}}{\text{average demand per day}}.$$

**Turnover** is its annualized inverse, that is, how many times a year the stock "renews itself":

$$\text{turnover}=\frac{\text{annual sales}}{\text{average stock}}\approx\frac{365}{\text{days of cover}}.$$

An example by hand: a product sells 1.5 units a day and the shop keeps 24 on average. Cover is 24 / 1.5 = 16 days, and turnover is 365 / 16 ≈ 22.8 times a year. The shorter the cover, the less money is tied up, but the more exposed you are to a stockout.

The file `daily_stock.csv` gives, for twenty products that sell well, the closing stock and the demand of each day of 2025.

```python
by_product = stk.groupby("product_id").agg(
    demand_d=("demand", "mean"), avg_stock=("closing_stock", "mean"), stockout=("stockout", "mean"))
by_product["cover_d"] = by_product["avg_stock"] / by_product["demand_d"]
by_product["turnover"] = 365 / by_product["cover_d"]
print(by_product.round(2).head(4))
```
<!--output-->
```text
            demand_d  avg_stock  stockout  cover_d  turnover
product_id                                                  
1               1.63      25.86      0.08    15.84     23.04
2               1.41      22.87      0.05    16.21     22.52
3               1.55      24.70      0.08    15.96     22.88
4               1.31      22.34      0.05    17.09     21.35
```


Over these twenty products, average demand is 1.54 units per day and per product. Cover ranges from 15.1 to 17.3 days, with a mean of **16.1 days** (a turnover of about 22.7 times a year). Computed on all units together (total stock divided by total demand), cover is also 16.1 days.

> ⚠️ **Pitfall.** This turnover is that of twenty **flagship products**, much higher than that of the full range, where some products sit for a long time. Do not compare it with an industry average turnover (see section 8.2 on benchmarking) without comparing identical scopes.

### 11.2.2 Stockouts

A **stockout** is a day when demand could not be fully served. The file marks it with a flag; the mean of that flag is the **stockout rate** (the share of product-days with a stockout: one product on one day counts as one product-day).


**7.4% of product-days have a stockout**, from 4.7% to 10.4% depending on the product: the problem is not confined to one badly managed product, it is **general**. Stockouts come in **episodes**: 186 episodes over the year for 537 stockout days, or 2.9 days per episode on average (38% of episodes last only one day, the longest lasts 15 days). An episode is the sign that an order to a supplier arrived too late. Beware of the count, though: a day without any demand is never flagged, even when the shelf is empty, so a single empty shelf can be cut into several episodes. Counted by restocking cycle (from one arrival of goods to the next), the 186 episodes come from 120 cycles.

**How much does a stockout cost?** The file does not say how many units were **lost**: on a stockout day, we know that demand was not fully served, not by how much. We therefore bracket the loss between two bounds. At the least, **one unit** per stockout day; at the most, **the whole day's demand** (if the stock was already at zero in the morning). Each lost unit is valued at its **unit margin before tax** (selling price before tax minus purchase cost; the shop's prices include sales tax at our example rate of 20%, hence the division by 1.2).

```python
p = prod.set_index("product_id")
unit_margin = p["selling_price"] / 1.2 - p["purchase_cost"]
stk["unit_margin"] = stk["product_id"].map(unit_margin)
out_days = stk[stk["stockout"] == 1]
low_bound = (out_days["unit_margin"] * 1).sum()
high_bound = (out_days["unit_margin"] * out_days["demand"]).sum()
print(round(low_bound), round(high_bound))
```
<!--output-->
```text
5723 17333
```


The average unit margin of these products is \$10.4 before tax. The margin lost to stockouts therefore lies between **\$5,723** and **\$17,333** for 2025, or at most 15.0% of the margin these twenty products would have brought in if all the demand had been served (\$115,874). The range is wide, and that is normal: **it says honestly what the file does not know**. We do not give the owner a single "precise" figure that would hide this gap in measurement; instead, we suggest **measuring** lost sales (for example, by recording unserved demand at the checkout and on the website).

![Share of days with a stockout by product: almost all exceed the 5% target set for the illustration.](figures/ch11-stockouts.png)

> 📒 **Practice.** Workbook, chapter 11: application 11.4, exercise 11.6.

### 11.2.3 The reorder point and the safety stock

Why the stockouts? To understand, we must look at the **rule** that triggers orders. Many small retailers use a **reorder point**: as soon as the stock falls to level $R$, they order a quantity $Q$. What remains is to choose $R$. The right reasoning is this: between the moment you order and the moment the goods arrive, customers keep buying. The reorder point must therefore cover **demand during the lead time** (the time between the order and its arrival), plus a cushion for the unexpected, the **safety stock**:

$$R=\underbrace{\bar d\,\bar L}_{\text{expected demand during the lead time}}+\underbrace{z\,\sigma_{DL}}_{\text{safety stock}},$$

$$\sigma_{DL}=\sqrt{\bar L\,\sigma_d^{2}+\bar d^{2}\,\sigma_L^{2}}.$$

Here $\bar d$ and $\sigma_d$ are the mean and standard deviation of **daily** demand, $\bar L$ and $\sigma_L$ the mean and standard deviation of the **lead time** (in days), and $z$ the coefficient of the desired service level (1.645 for 95% of restocking cycles without a stockout). The term under the root adds two sources of uncertainty: demand, which varies from one day to the next during the $L$ days, and the lead time itself, which also varies and lengthens or shortens the whole period to be covered.

> 📐 **Where does the formula come from?** During a lead time of $L$ days, total demand is the sum of $L$ independent daily demands with variance $\sigma_d^2$: its variance is $L\,\sigma_d^2$ if $L$ is known. If $L$ is itself random, the law of total variance adds the term $\bar d^{\,2}\sigma_L^{2}$ (the variance of the lead time, multiplied by the square of mean demand). If this demand during the lead time is roughly normal, its quantile for the chosen service level lies $z$ standard deviations above its mean: that quantile is the reorder point, and the distance $z\,\sigma_{DL}$ is the safety stock.

An example by hand: $\bar d=1.5$, $\sigma_d=1.7$, $\bar L=11$ days, $\sigma_L=3.7$ days. Expected demand during the lead time is $1.5\times 11=16.5$ units. The standard deviation is $\sqrt{11\times 1.7^2+1.5^2\times 3.7^2}=\sqrt{31.8+30.8}\approx 7.9$. For 95% service, the safety stock is $1.645\times 7.9\approx 13$, and $R\approx 30$ units. **The variability of the lead time weighs as much as that of demand**: this is why an unreliable supplier (section 11.3) is expensive in stock.

These quantities still have to be estimated. Demand can be read in the file. The restocking lead time is not in `daily_stock.csv`, but we can **reconstruct** it: an arrival of goods shows up as a sudden rise in stock, and the order was triggered on the day the stock crossed the reorder point. The number of days between the two is the observed lead time.

```python
lead_times = O.reconstructed_lead_times(stk)
dstats = stk.groupby("product_id")["demand"].agg(["mean", "std"])
d_mean, d_std = dstats["mean"].mean(), dstats["std"].mean()
L_mean, L_std = lead_times.mean(), lead_times.std(ddof=1)
print(len(lead_times), round(L_mean, 1), round(L_std, 1), round(d_mean, 2), round(d_std, 2))
```
<!--output-->
```text
186 11.1 3.7 1.54 1.68
```


Over 186 reconstructed restockings (the same number as the episodes above, by pure coincidence), the mean lead time is **11.1 days** with a standard deviation of **3.7 days**: 89% of lead times are exactly 7, 10, or 14 days (the suppliers' usual times) and the rest form a **tail of late deliveries** reaching 23 days. Mean daily demand is 1.54 units, with a standard deviation of 1.68: larger than the mean, because some days sell nothing and others several units.

![Distribution of restocking lead times reconstructed from the rises in stock: three usual values and some late ones.](figures/ch11-restocking-times.png)

```python
z = 1.645
sigma_dl = np.sqrt(L_mean * dstats["std"] ** 2 + dstats["mean"] ** 2 * L_std ** 2)
rop_formula = np.ceil(dstats["mean"] * L_mean + z * sigma_dl)
rop_current = stk.groupby("product_id")["reorder_point"].first()
print(round(rop_current.mean(), 1), round(rop_formula.mean(), 1))
```
<!--output-->
```text
13.3 30.6
```


The reorder point **currently applied** is 13.3 units on average, or about **8.6 days of demand**. Yet the mean lead time is 11.1 days: the shop places its orders **too late, before we even talk about variability**. The formula's safety stock would be 13.1 units on average (on top of 17.1 units of expected demand during the lead time), and the recommended reorder point **30.6 units**, more than double the current rule. Moreover, 71% of lead times exceed 9 days, roughly the cover the current rule provides. That is a direct explanation of the stockouts.

> 📒 **Practice.** Workbook, chapter 11: application 11.4, exercise 11.7.

### 11.2.4 Replaying history: the trade-off between service and stock

A formula says what should be done; the analyst must also say **what it would cost**. We can do that by **replaying** the year 2025: we take each product's actual demand day by day, apply an ordering rule, with lead times drawn from the observed distribution, and measure the resulting stockout rate and average stock. The `replay` function in `build/tools_ch11.py` does this; the quantity ordered is the shop's own (about 30 days of demand).

```python
Q = {p: int(dstats.loc[p, "mean"] * 30) + 5 for p in dstats.index}
current = O.replay(stk, rop_current.to_dict(), Q, lead_times)
proposed = O.replay(stk, rop_formula.to_dict(), Q, lead_times)
# share of days with a stockout, average stock (days of demand), orders per product and per year
print([round(float(x), 3) for x in current], [round(float(x), 3) for x in proposed])
```
<!--output-->
```text
[0.07, 16.147, 9.857] [0.013, 26.032, 11.012]
```


First check: **does the model reproduce reality?** With the current rule, the replay gives 7.0% of days with a stockout, against 7.4% observed: a gap of about 0.3 points (before rounding). We can trust the replay to compare rules. With the formula's reorder point, the stockout rate falls to **1.3%** (our target was around 5%, but the formula aims at 95% service **per cycle**, hence far fewer days with a stockout). The price to pay is cover that goes from 16.1 to **26.0 days** of demand: **61% more stock**.

We can travel along the whole trade-off by multiplying the current reorder point by a coefficient, from 0.5 to 2.5.


![Trade-off between average stock and stockout rate, replayed on 2025: the curve goes down as the reorder point is raised; the two rules compared are marked.](figures/ch11-tradeoff.png)

The curve has the usual shape: **the first days of stock added avoid many stockouts, the last ones almost none**. Doubling the current reorder point brings the stockout rate to 1.9% for a cover of 23.4 days. Choosing a level on this curve is not a statistical question, it is a **management decision**: how many days of stock will the owner agree to finance to gain one point of service?

To put it to her usefully, we must translate it into dollars. Suppose that money tied up costs 20% a year (financing, insurance, aging): this is an **assumption**, which the owner must confirm.

```python
unit_cost = prod.set_index("product_id")["purchase_cost"]
extra_units = dstats["mean"] * (proposed[1] - current[1])        # extra units tied up, by product
extra_value = (extra_units * unit_cost.loc[dstats.index]).sum()
print(round(extra_units.sum()), round(extra_value), round(0.20 * extra_value))
```
<!--output-->
```text
304 4937 987
```


The extra stock is about **304 units**, or \$4,937 at purchase cost, and a holding cost of **\$987 a year**. On the other side, the margin saved by avoiding stockouts lies (using the two bounds of section 11.2.2) between **\$4,641** and **\$14,055** a year. Even with the lower bound, the margin saved is **4.7 times** the holding cost. The replay also places about 23 more orders a year over the twenty products, since it serves more sales; at \$25 an order (the assumption of the next subsection), that adds about \$580, and the ratio is still 3.0. The decision holds **at both ends of the range of lost sales**, which is precisely what we want from a recommendation made with an incomplete measurement. Measuring lost sales, rather than bracketing them, remains the first improvement to make to the data: it would help choose the **level** of the rule, not its principle.

> ⚠️ **Pitfall.** A replay is a **model**: demand is assumed unchanged when the policy changes, which is reasonable here, but we also assume that past stockouts did not "hide" any demand. It does not replace a test in real conditions on a few products.

> 📒 **Practice.** Workbook, chapter 11: application 11.5, exercise 11.7.

### 11.2.5 The economic order quantity

There remains the second half of the rule: **how much** to order? Ordering often costs fixed fees (preparing the order, transport); ordering a lot ties up stock. The **economic order quantity** (EOQ, or Wilson's formula) minimizes the sum of the two costs:

$$Q^{*}=\sqrt{\frac{2\,D\,S}{H}},\qquad \text{annual cost}(Q)=\frac{D}{Q}\,S+\frac{Q}{2}\,H,$$

where $D$ is annual demand, $S$ the cost of placing one order, and $H$ the cost of holding one unit for a year.

> 📐 **Where does the formula come from?** The first term is the number of orders per year multiplied by their fixed cost; it decreases with $Q$. The second is the average stock ($Q/2$, because the stock goes down from $Q$ to 0) multiplied by the holding cost; it increases with $Q$. The sum is smallest when the two terms are equal, that is, for $Q^{*}=\sqrt{2DS/H}$, and the minimum cost is then $\sqrt{2DSH}$.

An example by hand: a product sells $D=560$ units a year and costs \$12 to buy; we assume fees of \$25 per order and a holding cost of 20%, so $H=0.20\times 12=2.40$ dollars per unit per year. Then $Q^{*}=\sqrt{2\times 560\times 25/2.40}\approx 108$ units, or 70 days of demand. Ordering 51 units instead (the current practice, about 33 days of demand) costs $560/51\times 25+51/2\times 2.4\approx 336$ dollars, against $560/108\times 25+108/2\times 2.4\approx 259$ dollars at the optimum: 30% more for a quantity half as large, but only \$77 a year.


Over our twenty products, the mean economic quantity is 119 units (79 days of demand), against 51 units (33 days) in practice. The annual cost of ordering and holding would be \$5,651 at the optimum against \$7,176, a saving of **\$1,525** (21%). Two lessons. The gain is **modest** next to what a better reorder point would bring. And the cost is **flat near** the optimum: a quantity 25% too large costs only 2.5% more, 25% too small 4.2% more; it only climbs far from the optimum (twice the optimal quantity: 25% more; three times: 67%). The precision of the calculation therefore matters little; the order of magnitude is enough.

> ⚠️ **Limits of the formula.** It assumes **steady** demand, **known** costs $S$ and $H$ (in practice, very uncertain: the "\$25" above is an assumption), no quantity discount, no space or expiry constraint, and a **known lead time**. It gives the size of the order, not its trigger; and it is silent on what matters most here, the **reliability of the suppliers**: that is the subject of the next section.

> 📒 **Practice.** Workbook, chapter 11: application 11.5, exercise 11.8.

### 11.2.6 What the built-in truth says

The shop's policy was programmed as follows: a reorder point equal to **9 days** of average demand, an order quantity of **30 days** of demand plus 5 units, lead times of **7, 10, or 14 days** with, in 15% of cases, an extra delay of 3 to 9 days. Our analysis recovers these parameters without knowing them: the reorder point of 8.6 days is read in the file, the lead times of 7, 10, and 14 days are reconstructed (89% of cases), and their mean of 11.1 days is consistent with the 10.3 days of the three base lead times plus the effect of the 15% of late ones (about 11.2 days on average). The replay lands within about 0.3 points of the observed stockout rate: this is the best sign that the model is good enough to compare rules.

> ✅ **Key takeaways.**
> - **Days of cover** = average stock / demand per day; **turnover** = 365 / days of cover. Compare identical scopes.
> - A **stockout** is measured by the demand that was not served; when you do not know how much that is, **bracket** the loss between two bounds rather than invent a figure.
> - **Reorder point** = demand during the lead time + safety stock; the variability of the **lead time** weighs as much as that of demand.
> - A **replay** of history puts figures on the service/stock trade-off; it must first reproduce the observed reality.
> - The **economic order quantity** gives an order of magnitude for the size of an order; the cost is flat around the optimum.


## 11.3 Suppliers: reliability and lead times

Well-tuned inventory assumes that the supplier delivers when they said they would. This section measures the **reliability** of the shop's eight suppliers on two fronts, **time** (promised versus actual) and **quantity** (ordered versus received), compares them with confidence intervals, sums them up in a **scorecard**, and then estimates by simulation what an unreliable supplier costs in stockouts.

### 11.3.1 Promised versus actual: two ways to measure lateness

Each purchase order carries a **promised lead time** (7, 10, 14, or 21 days) and an **actual lead time**. The **gap** is the difference: positive, the supplier is late; zero or negative, they are on time or early. But how should we count the "late" ones? One day late does not mean the same thing as one week late. Two conventions complement each other: the **strict late rate** (any order with a positive gap) and the **significant late rate**, with a tolerance set **before** looking at the results, here **3 days or more**.

```python
purch["late_3d"] = (purch["gap_days"] >= 3).astype(int)
print(purch[["gap_days"]].describe().loc[["mean", "50%", "max"]].round(2).T)
print("strictly late:", round(purch["is_late"].mean() * 100, 1),
      "% | 3 days late or more:", round(purch["late_3d"].mean() * 100, 1), "%")
```
<!--output-->
```text
          mean  50%   max
gap_days  1.34  0.0  18.0
strictly late: 41.2 % | 3 days late or more: 18.1 %
```


Over 1,500 orders, the mean gap is 1.34 days (median 0, maximum 18): 30.1% of orders arrive on the promised day, 28.7% early. Strict lateness affects 41.2% of orders, but lateness of **3 days or more** only 18.1%. The distance between the two numbers is a reminder: **the definition of "late" is a decision**, to be settled with the people who place the orders (three days late on an everyday product: is that serious?).

### 11.3.2 Received versus ordered: the fill rate

A supplier can be punctual and still deliver less than expected. The **fill rate** is the ratio of the quantity received to the quantity ordered (what is missing is the complement); an order is **complete** if at least 98% of the quantity ordered was received (a tolerance set in advance).


Across all suppliers, the mean fill rate is **96.2%**, and 54.3% of orders are received **complete** (to within 2%). An overall figure hides two things: the differences between suppliers and the differences between orders. That is what the scorecard shows.

### 11.3.3 The scorecard, with its intervals

For each supplier, we compute the three measures **and their uncertainty**: the rate of orders 3 days late or more with a Wilson interval (section 11.1.3), and the mean gap and fill rate with a confidence interval of the mean (Volume I, section 1.3.3).

```python
def mean_ci(x):
    low, high = stats.t.interval(0.95, len(x) - 1, x.mean(), stats.sem(x))
    return [x.mean(), low, high]

rows = []
for name, g in purch.groupby("supplier"):
    late = [100 * v for v in O.wilson(g["late_3d"].sum(), len(g))]
    fill = [100 * v for v in mean_ci(g["fill_rate"])]
    rows.append([name[-1], len(g)] + late + mean_ci(g["gap_days"]) + fill)
card = pd.DataFrame(rows, columns=["s", "n", "late3", "l_low", "l_high",
                                   "gap", "g_low", "g_high", "fill", "f_low", "f_high"])
print(card[["s", "n", "late3", "gap", "fill"]].round(1).to_string(index=False))
```
<!--output-->
```text
s   n  late3  gap  fill
A 174   14.4  0.7  98.1
B 170   12.4  1.1  97.9
C 191   13.6  1.1  97.9
D 200   15.0  1.1  97.9
E 205   45.9  3.9  85.1
F 188   15.4  1.3  98.1
G 190   10.5  0.5  97.9
H 182   14.3  0.9  98.0
```


![Scorecard of the eight suppliers with 95% confidence intervals: orders three days late or more, mean lead-time gap, and fill rate. Supplier E clearly stands apart.](figures/ch11-suppliers.png)

Supplier **E** stands apart on all three measures: 45.9% of orders 3 days late or more (interval from 39.2% to 52.7%), a mean gap of 3.89 days, and a fill rate of 85.1%. The other seven are **bunched together**: their late rates range from 10.5% to 15.4% and their fill rates from 97.9% to 98.1%. Among them, the intervals overlap widely: with 170 to 205 orders each, **we cannot say** that supplier G is better than A, or that H is worse than B. Even the pair furthest apart on the mean gap (F and G) gives a p-value of 0.03 only, which is nothing remarkable once you have looked at 21 possible pairs (multiple comparisons, section 2.2.5). Ranking eight suppliers by the raw value of a measure invents ranks that the data do not support.

> 🧪 **Remark.** Student's t-test on the mean gap (E against the others) is overwhelming, but it adds nothing to the figure: when intervals are this far apart, the analyst can skip the test and **show the picture**. The test is useful for borderline cases, such as a possible difference between H and G.

### 11.3.4 A multi-criteria score, and its fragility

The owner asks for "one score per supplier". We can build it by combining the criteria with **weights**. A simple method: rescale each criterion between 0 (worst supplier) and 1 (best), then compute a weighted average, for example 40% for punctuality, 40% for quantity, and 20% for regularity (standard deviation of the lead time). Here are the suppliers' ranks under four sets of weights.

```python
reg = purch.groupby("supplier")["actual_days"].std()
crit = pd.DataFrame({"punctuality": -card["late3"].values, "quantity": card["fill"].values,
                     "regularity": -reg.values}, index=card["s"])
norm = (crit - crit.min()) / (crit.max() - crit.min())
weights = {"40/40/20": [0.4, 0.4, 0.2], "60/20/20": [0.6, 0.2, 0.2],
           "20/60/20": [0.2, 0.6, 0.2], "34/33/33": [0.34, 0.33, 0.33]}
ranks = pd.DataFrame({k: (norm @ pd.Series(w, index=norm.columns)).rank(ascending=False).astype(int)
                      for k, w in weights.items()})
print(ranks.T)
```
<!--output-->
```text
s         A  B  C  D  E  F  G  H
40/40/20  3  6  4  7  8  5  1  2
60/20/20  3  5  4  7  8  6  1  2
20/60/20  3  6  5  7  8  4  1  2
34/33/33  3  6  4  7  8  5  1  2
```


Supplier E is **last (rank 8) whatever the weights**. For the other seven, the ranks move little, but they do move: supplier F, for example, goes from **4th to 6th** depending on the weights, a difference of 2 places, while its intervals overlap those of its neighbors. The choice of the measure counts as much as the weights: the standard deviation of the actual lead time also mixes in the promised times (from 7 to 21 days), which are not a matter of regularity. Computed on the gap instead, regularity sends F down to 7th and lifts A to 2nd, whatever the weights; E stays last and G first. The multi-criteria score is therefore useful for **spotting extreme cases** (E last, G on top), not for deciding between neighboring suppliers: the same lesson as with the intervals.

> ⚠️ **Pitfall.** A single score gives an impression of precision that the data do not have. If you must publish a ranking, also publish its **sensitivity to the weights** and the intervals: the owner will choose the weights that match her priorities (punctuality, completeness, regularity), not the analyst.

> 📒 **Practice.** Workbook, chapter 11: application 11.6, exercises 11.9 and 11.10.

### 11.3.5 What an unreliable supplier costs: a replay

To link suppliers and stockouts, we reuse the replay of section 11.2.4, but with lead times drawn from **each supplier's purchase orders** (limited to orders with a promised lead time of 7, 10, or 14 days, like those in the stock file). We compare what would happen if restocking came **entirely** from E or entirely from a reliable supplier such as G, first with the current ordering rule, then with the formula's rule recomputed for each supplier.

```python
def supplier_lead_times(s):
    g = purch[(purch["supplier"] == s) & purch["promised_days"].isin([7, 10, 14])]
    return g["actual_days"].values

def reorder_points(lt):
    m, v = dstats["mean"], dstats["std"] ** 2
    sigma = np.sqrt(lt.mean() * v + m ** 2 * lt.std(ddof=1) ** 2)
    return np.ceil(m * lt.mean() + 1.645 * sigma).astype(int).to_dict()

res = {}
for s in ("Supplier E", "Supplier G"):
    lt = supplier_lead_times(s)
    res[s] = (lt.mean(), lt.std(ddof=1), O.replay(stk, rop_current.to_dict(), Q, lt, n_rep=10),
              O.replay(stk, reorder_points(lt), Q, lt, n_rep=10))
for s, (m, sd, a, b) in res.items():
    print(s, "| lead time: mean", round(m, 1), "std", round(sd, 1))
    print("   current rule:", round(a[0] * 100, 1), "% stockouts, cover", round(a[1], 1),
          "| adapted rule:", round(b[0] * 100, 1), "%, cover", round(b[1], 1))
```
<!--output-->
```text
Supplier E | lead time: mean 14.0 std 5.8
   current rule: 10.9 % stockouts, cover 14.9 | adapted rule: 1.7 %, cover 28.8
Supplier G | lead time: mean 11.2 std 4.0
   current rule: 7.2 % stockouts, cover 16.1 | adapted rule: 1.2 %, cover 26.4
```


With the current ordering rule, sourcing from G (mean lead time 11.2 days, standard deviation 4.0) would give 7.2% of days with a stockout, and sourcing from E (mean lead time 14.0 days, standard deviation 5.8) 10.9%. To keep a reasonable service with E, the **rule must be adapted**: average stock then rises to 28.8 days of demand (for 1.7% of stockouts), against 26.4 days with G (1.2% of stockouts). **The unreliable supplier costs 9% more stock for a service that is comparable, if slightly lower**: that is part of its true price, the part that does not appear on the invoice. And the replay counts only the lead times: it assumes that every order arrives complete, whereas E delivers on average only 85% of what was ordered.

### 11.3.6 Pitfalls when comparing suppliers

Four pitfalls lie in wait for the analyst.

**Small samples.** Eight suppliers with 170 to 205 orders each: enough to spot E, not to rank the other seven. As soon as you cross supplier with product, the cells fall to one or two orders and nothing is readable anymore.

**Mixing products and promised lead times.** A supplier who delivers products at 21 days will tend to have larger gaps in days than one who delivers at 7 days, without being less reliable. When promised lead times differ, compare the **relative gap** (gap divided by promised lead time) or stratify by promised lead time.

**Selection.** The owner may entrust her most difficult products to one particular supplier: their performance then also reflects how difficult the products are, not just how dependable the supplier is. Here the assignment is random in the data, which is almost never the case in reality.

**Time.** A supplier may have gotten worse (or better) during the period: an average over three years hides the trend. A monthly chart of the late rate is a cheap check.

### 11.3.7 What the built-in truth says

The data were built with known parameters: for supplier E, a 45% probability of an extra delay (3 to 14 days) and a fill rate drawn between 70% and 100% (mean 85%); for all the others, a 10% probability of the same extra delay and a fill rate between 96% and 100% (mean 98%). A small random noise is added to every lead time.

| Quantity | Built-in truth | Observed |
|------|------|----|
| E's fill rate | about 85% | 85.1% |
| Fill rate of the other suppliers | about 98% | from 97.9% to 98.1% |
| 3 days late or more: E | far more often than the others | 45.9% |
| 3 days late or more: others | about a tenth of orders, plus a few late because of the noise | from 10.5% to 15.4% |

The analysis recovers **the only supplier that is truly different** and does not separate the other seven, which matches the truth exactly: there is nothing to separate them.

> ✅ **Key takeaways.**
> - **Late** is defined with a tolerance set in advance; the **quantity** received is measured too.
> - A **scorecard** gives each supplier's measures **and their intervals**: it spots extreme cases, not gaps of a few points.
> - A **multi-criteria score** depends on its weights and on the measures chosen; publish its sensitivity.
> - The **true cost** of an unreliable supplier includes the extra stock it requires for the same service; a **replay** puts a figure on it.


## Chapter 11 summary

You can now:

- **break down** a delivery time into steps (preparation, transit), **describe** it by its median and percentiles, and **measure** the on-time delivery rate against the promise made to the customer;
- **compare** carriers with **confidence intervals**, **stratify** by month and by delivery mode to check that a gap does not come from elsewhere, and **put a figure** on the damage;
- **check** a stated return reason against the measured reality before attaching a cost to it;
- **compute** days of cover, turnover, and the stockout rate, **bracket** lost sales when they are not measured, and **set** a reorder point with its safety stock from demand and the reconstructed **lead time**;
- **replay** history with another ordering rule to put figures on the trade-off between service and stock, and **place** the economic order quantity with its limits;
- **evaluate** suppliers on time and quantity, with a scorecard that is honest about its uncertainty, a multi-criteria score whose fragility you know, and a replay that translates their reliability into stock.

The table below sums up what we **measured** on the shop's data.


| Question | Measurement |
|-----|---------|
| On-time deliveries (6-day promise) | 72.8%; **16.4%, 27.3%, and 51.9%** late for carriers A, B, and C |
| December effect | 56.7% late against 22.1% the rest of the year, for all carriers |
| Damaged parcels (A, B, C) | 0.9%, 1.4%, 4.2% |
| Do late deliveries cause more returns? | no detectable link: 18.0% of returns after a late delivery, 18.2% otherwise |
| Days with a stockout | 7.4% of product-days; margin lost between \$5,723 and \$17,333 |
| Reorder point | current: 13.3 units; recommended: 30.6 units |
| Replayed trade-off | stockouts from 7.0% to 1.3% for 61% more stock |
| Supplier E | 3 days late or more: 45.9%; fill rate: 85.1%; extra stock for a comparable service: 9% |

The thread running through the chapter fits in one sentence: **in operations, the customer's single complaint covers several causes that only a breakdown can separate, and every comparison deserves its interval**. Transit, December, and pickup points each play their part in late deliveries; the ordering rule, more than chance, explains the stockouts; and only one supplier in eight is truly at fault.

> 🧭 **In practice: reading an operations dashboard.**
> 1. Is it a **rate** (on time, complete, out of stock) with its base and its period?
> 2. Do the comparisons have **intervals**? Are the gaps larger than they are?
> 3. Did someone **stratify** (month, mode, product) before blaming anyone?
> 4. Are the **definitions** (late, stockout, complete) written down?
> 5. Does the figure in dollars come from a **measurement**, a **range**, or an **assumption**?

Chapter 12 leaves goods for **people**: headcount, pay, and departures, with a question that operations do not raise, that of what we are **allowed** to compute.

> 📒 **Practice.** Workbook, chapter 11: applications 11.1 to 11.6 (delivery times and service, carriers and December, returns and cost, stockouts and reorder point, replay and economic order quantity, suppliers) and exercises 11.1 to 11.10.


---

# Chapter 12: ➕ HR Analytics

> "Behind every row of this table, there is someone who might read it."

> 🧭 **Supplementary chapter.** It is entirely optional: the rest of the volume does not rely on it. It applies the tools of chapters 1 to 3 (confidence intervals, comparisons, regression) to questions about **people**, with one peculiarity: being allowed to compute something says nothing about being **entitled to conclude from it**, or to share it.

The owner of the shop writes to you after the departure of a shop assistant who had been there for seven years: "*I have been losing employees for a few years. Is it a matter of pay, of overtime, or something else? And while we are at it: are my teams paid fairly?*"

These are the questions where an analyst has the most power and the most responsibility. Power, because figures on departures or salaries influence decisions that affect people. Responsibility, because these figures are **fragile** (the headcounts are small), **sensitive** (pay, gender, health), and **easy to misuse** (a "departure risk score" can become a surveillance tool). This chapter therefore does two things at once: it gives you the tools of HR analytics (turnover rate, absenteeism, survival curves, pay gaps, departure models), and it teaches you to **say what these tools do not allow you to conclude**.

Three ideas organize it. The first is that **uncertainty is the rule**: with about fifty people and about twenty departures in five years, a turnover rate is surrounded by a wide interval, and comparing two teams almost always means comparing noise. The second is that **an adjusted gap is not an explanation**: for the same job and the same tenure, a pay gap between women and men may remain; it signals a question, it neither proves nor disproves discrimination. The third is that **predicting is not deciding**: a departure model built on twenty events predicts nothing useful, and even with more data, using it on people raises ethical questions before it raises technical ones.

> ⚠️ **What this chapter is not.** It is neither legal advice nor a course in human resources management. The rules on employee data (what may be collected, kept, and published, and what people may ask for) depend on the country and the sector: we talk about **common principles** and refer you, for your own case, to the people in charge (the legal department, the data protection officer, the employee representatives).

## The path through this chapter

Each section answers part of the owner's message.

| Section | Question | Central idea |
|---|------|------------|
| 12.1 | How many people leave, how much absence is there, and how long do people stay? | Turnover rate with an exact interval, absenteeism, survival curve; caution with small headcounts |
| 12.2 | Are salaries fair? | Raw gap and adjusted gap, compa-ratio; what you can and cannot conclude; do not publish small groups |
| 12.3 | Can departures be predicted? Should they be? | A logistic model, its honest performance, the missing power; the ethical limits |

## The chapter's data

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generator `build/analysis_data_a3.py`): the shop, its employees, and their departures are fictional. No identifier refers to a real person, and we know the **built-in truth**, which we will reveal along the way (sections 12.2.4 and 12.3.4).

- `employee_years.csv`: **245 employee-year rows** (2021 to 2025) with the job, site, gender, tenure, monthly gross salary, overtime hours per month, absence days, annual rating, a promotion flag, and a flag for leaving during the year.
- `departures.csv`: the **20 departures** (date and reason).
- `employees.csv`: the **64 employees** (job, site, gender).

A word of honesty: these employees are those of a **group** to which the shop belongs (warehouse and head office included), not just the people paid through the shop's income statement in chapter 9. Above all, the headcounts are **small** (47 to 52 people a year): this is the dominant feature of the whole chapter, and understanding it matters more than any formula.


The file has 245 rows for 64 employees and **20 departures** over five years; the number of people present during a year ranges from 47 to 52.


## 12.1 Headcount, turnover, and absenteeism

This section sets up the basic metrics of an HR dashboard: **headcount**, **turnover rate**, **absenteeism**, and **length of stay**. For each one, it gives the formula, the calculation on the shop's data, and above all the **interval of uncertainty**, which small headcounts make wide.

### 12.1.1 Counting people

Before any rate, we must know what we are talking about: who is "in the headcount"? Does someone who left in March count for the year? Someone hired in November? Conventions differ; what matters is to choose **one**, write it down (Volume II, section 4.2), and stick to it. Here, a year's headcount is the number of employees present **at some point** in the year: one row of the file per person and per year.

```python
hc = ey.groupby("year").agg(headcount=("employee_id", "size"), departures=("left_during_year", "sum"))
hc["turnover_%"] = (hc["departures"] / hc["headcount"] * 100).round(1)
print(hc.T)
```
<!--output-->
```text
year        2021  2022  2023  2024  2025
headcount   47.0  48.0  50.0  52.0  48.0
departures   5.0   5.0   2.0   4.0   4.0
turnover_%  10.6  10.4   4.0   7.7   8.3
```


The annual **turnover rate** is the ratio of the year's departures to the year's headcount (many companies divide by the **average** headcount; here the number of people present during the year stands in for it, which gives a slightly lower rate):

$$\text{turnover}=\frac{\text{departures in the year}}{\text{headcount of the year}}.$$

It is 10.6% in 2021, 10.4% in 2022, **4.0% in 2023**, 7.7% in 2024, and 8.3% in 2025, or 8.2% overall. A hasty reading would say: "turnover was more than halved in 2023, the situation improved, then got worse again." We will see that this is a story **the data do not support**.

### 12.1.2 A rate with its interval: the Poisson distribution

A number of departures is a **count** of rare events: it is naturally modeled by a **Poisson distribution** (Volume I, section 1.2.2) whose parameter is the departure rate per person-year. If $k$ departures are observed for an exposure of $E$ person-years, the estimated rate is $k/E$, and its **exact interval** (known as Garwood's) comes from the chi-square distribution: the `poisson_ci` function in `build/tools_ch12.py` computes it. We count each row of the file as one person-year, a simplification for people who arrived or left during the year.

```python
for year in (2021, 2023, 2025):
    k, E = int(hc.loc[year, "departures"]), int(hc.loc[year, "headcount"])
    t, low, high = O.poisson_ci(k, E)
    print(year, k, "departures for", E, "people:",
          round(t * 100, 1), "% [", round(low * 100, 1), ";", round(high * 100, 1), "]")
```
<!--output-->
```text
2021 5 departures for 47 people: 10.6 % [ 3.5 ; 24.8 ]
2023 2 departures for 50 people: 4.0 % [ 0.5 ; 14.4 ]
2025 4 departures for 48 people: 8.3 % [ 2.3 ; 21.3 ]
```


In 2021, 10.6% with an interval from 3.5% to 24.8%; in 2023, 4.0% with an interval from **0.5% to 14.4%**; in 2025, 8.3%, from 2.3% to 21.3%. These intervals **all overlap**, widely: the drop of 2023 cannot be told apart from chance (Fisher's exact test between 2021 and 2023 confirms it, with a p-value of 0.26). Over five years, the overall rate of 8.2% is estimated between 5.0% and 12.6%.


![Annual turnover rate with its exact 95% confidence interval: all the intervals overlap and contain the five-year average rate (dotted line).](figures/ch12-turnover.png)

> 💡 **Intuition.** With about fifty people, one departure more or less changes the rate by two points. The "noise" comes from the **small size** of the team, not from how it is managed. Before explaining a variation, ask: *how many departures are we talking about?*

> ⚠️ **Pitfall.** Comparing monthly or quarterly turnover rates is even worse: with twenty departures in sixty months, most months have **no** departure at all. With headcounts like these, **a year is the shortest readable period**.

### 12.1.3 Voluntary turnover, by reason

Not all departures are equal. A retirement or the end of a fixed-term contract is predictable and rarely a signal; a **resignation** is the departure a company wants to understand. The departures file gives the reason.

```python
reasons = dep["reason"].value_counts()
print(reasons.to_frame("departures").assign(share_pct=(reasons / reasons.sum() * 100).round(0)))
```
<!--output-->
```text
                 departures  share_pct
reason                                
resignation              14       70.0
end of contract           3       15.0
retirement                2       10.0
dismissal                 1        5.0
```


**14 of the 20 departures (70%) are resignations.** The **voluntary turnover** rate (resignations only) is 5.7% (3.1% to 9.6%). It is the one that matters to the owner, more than the overall rate: the other reasons mostly have to do with contract end dates, retirement age, or a decision by the employer.

> 📒 **Practice.** Workbook, chapter 12: application 12.1, exercises 12.1 and 12.2.

### 12.1.4 Comparing teams: caution

The owner naturally asks: *where is the problem, in which job, at which site?* The temptation is to compute the turnover rate by job and point at the highest. Let us do it, but **with the intervals**.

```python
by_job = ey.groupby("job").agg(person_years=("employee_id", "size"), departures=("left_during_year", "sum"))
rows = []
for job, r in by_job.iterrows():
    k, E = int(r["departures"]), int(r["person_years"])
    rows.append([job, E, k] + [round(100 * v, 1) for v in O.poisson_ci(k, E)])
cols = ["job", "person-years", "departures", "rate %", "low", "high"]
print(pd.DataFrame(rows, columns=cols).to_string(index=False))
```
<!--output-->
```text
           job  person-years  departures  rate %  low  high
Administrative             2           1    50.0  1.3 278.6
       Cashier            45           5    11.1  3.6  25.9
     Logistics            60           4     6.7  1.8  17.1
       Manager            14           0     0.0  0.0  26.3
 Service agent            28           3    10.7  2.2  31.3
Shop assistant            96           7     7.3  2.9  15.0
```


The highest apparent rate is that of the "Administrative" job (**50.0%**), but it rests on **2 person-years** and 1 departure: its interval covers the whole scale and beyond (when the exposure is tiny, the exact interval of a rate per person-year runs past 100%, which simply says that we know nothing). Among the jobs with at least twenty person-years, the rates go from 6.7% to 11.1%, with intervals that overlap widely. By site, the Shop is at 7.7% (4.0% to 13.5%), the Warehouse at 6.7% (1.8% to 17.1%), and the Head office at 13.3% (3.6% to 34.1%): **no difference can be demonstrated**.

> 🧭 **In practice.** For small headcounts, do not publish rates by team without an interval, **and** leave out teams of fewer than ten people or so (the rate is meaningless, and the person who leaves can be identified: section 12.2.6). Combine (similar jobs, two years) to gain precision. We keep the "Administrative" row here, and in the next table, because the data are fictional and the row teaches something; in a real report it would be hidden or merged, since it describes **a single person**, their departure, and their absences.

### 12.1.5 Absenteeism

**Absenteeism** measures lost working time. Two common metrics: the average number of **absence days** per person per year, and the **absenteeism rate**, the ratio of absence days to the days that should in theory have been worked. The file gives the absence days per employee and per year; for the illustration, we assume **218 scheduled days** a year (a reference value for a full-time job, to be adjusted to the real contracts).

```python
SCHEDULED_DAYS = 218
ab = ey.groupby("job")["absence_days"].agg(["mean", "median", "std", "count"])
ab["rate_%"] = (ab["mean"] / SCHEDULED_DAYS * 100).round(1)
print(ab.round(1))
```
<!--output-->
```text
                mean  median  std  count  rate_%
job                                             
Administrative   8.5     8.5  0.7      2     3.9
Cashier          7.5     7.0  2.5     45     3.4
Logistics        8.8     9.0  3.8     60     4.0
Manager          9.0     9.0  4.2     14     4.1
Service agent    7.8     9.0  3.1     28     3.6
Shop assistant   8.1     8.0  3.1     96     3.7
```


An employee is absent on average **8.2 days a year** (median 8; interval from 7.8 to 8.6 days, computed as if the 245 rows were independent), or an **absenteeism rate of 3.7%**. The averages by job are close to one another; a single link stands out in these data: employees who work more **overtime** are absent more often. The correlation is 0.43, and the regression line shows about **0.47 more absence days a year for each monthly overtime hour**: ten more hours a month go with about five more absence days a year.

> ⚠️ **Pitfall.** Correlation is not causation (Volume I, section 1.4). Overtime may **tire people out** (and cause absences), but employees who are often absent may also work **fewer** hours, or understaffed teams may combine both. Here the relationship was programmed from hours to absences; in real life, we would not know.

### 12.1.6 Length of stay: the survival curve

How long does an employee stay? Computing "the average tenure of the people who left" is a classic trap: it only takes into account the people who have **left**, and ignores those who are still there. The right method is that of **survival analysis**: the **Kaplan-Meier** curve estimates, for each duration $t$, the probability of **staying longer than $t$ years**, using both the people who left and those who are still present (they are said to be "censored").

> 📐 **The principle, on five people.** Suppose we observe these lengths of stay (in years): 1 (left), 2 (left), 2.5 (still there), 3 (left), 4 (still there). At $t=1$, 5 people are at risk and 1 leaves: the probability of staying becomes $4/5=0.8$. At $t=2$, 4 are at risk, 1 leaves: we multiply by $3/4$, which gives $0.6$. The person at 2.5 years, still present, **drops out of the calculation** without counting as a departure. At $t=3$, 2 are at risk (those at 3 and 4 years), 1 leaves: we multiply by $1/2$, which gives $0.3$. The curve is the product of the "probabilities of staying at each departure", where $d_i$ is the number of departures at time $t_i$ and $n_i$ the number of people at risk just before:
> $$\hat S(t)=\prod_{t_i\le t}\Bigl(1-\frac{d_i}{n_i}\Bigr).$$

Our file only observes employees from 2021 onward: those hired earlier were already in the company at that date (this is **left truncation**), and the method takes it into account by counting them at risk only **from their tenure on entering the observation**. The `lifelines` library does this with the `entry` argument. The durations are approximate: the file gives tenure on January 1, not the hiring date. All reasons for leaving are combined.

```python
from lifelines import KaplanMeierFitter
du = O.durations(ey, dep)
km = KaplanMeierFitter().fit(du["end"], du["left"], entry=du["entry"])
for t in (1, 3, 5, 8):
    s = km.survival_function_at_times([t]).iloc[0]
    print("still there after", t, "year(s):", round(s * 100), "%")
```
<!--output-->
```text
still there after 1 year(s): 90 %
still there after 3 year(s): 73 %
still there after 5 year(s): 53 %
still there after 8 year(s): 44 %
```


![Kaplan-Meier survival curve of the 64 employees: the probability of staying decreases with tenure; the shaded band is the 95% confidence interval.](figures/ch12-survival.png)

According to the curve, **90% of employees stay at least one year, 73% three years, 53% five years, and 44% eight years**. The uncertainty is large everywhere: at five years, the confidence interval runs from 35% to 68%, and at the end of the observation (maximum tenure 10.8 years) from 28% to 59%, because few people have such a long tenure. The curve provides a result **useful to the owner** (about one employee in two stays five years or more, one in ten is lost in the first year) that the turnover rate alone does not give.

> ✅ **Key takeaways.**
> - A **turnover rate** = departures / headcount; with 50 people, it is known only to within **several points** (exact Poisson interval).
> - **Do not explain** a variation before looking at its interval; do not rank teams of a few people.
> - Separate **resignations** from other departures.
> - Read **absenteeism** by job with caution; a link with overtime is a correlation, not proof.
> - The **survival curve** (Kaplan-Meier) measures length of stay while taking into account the people who are still there.

> 📒 **Practice.** Workbook, chapter 12: applications 12.2 and 12.3, exercises 12.3 and 12.4.


## 12.2 Pay and equity

This section deals with the most delicate question of the chapter: are salaries fair? It first describes salaries by job and what explains them (the job, tenure), then measures the **raw gap** and the **adjusted gap** between women and men, introduces the **compa-ratio**, and ends with the **precautions** to take when handling pay data.

### 12.2.1 Salaries by job, and the small-group rule

Pay is the most sensitive variable in the file. Let us start with the simplest of descriptions: the monthly gross salary by job for the latest year, 2025. When a group is very small, the summary **identifies** the person: if only one employee holds a job, its median is their salary. This is why we **do not display** groups of fewer than five people.

```python
d25 = ey[ey["year"] == 2025]
t = d25.groupby("job")["monthly_gross_salary"].agg(["count", "median", "min", "max"]).round(0)
t.loc[t["count"] < 5, ["median", "min", "max"]] = np.nan          # small groups: not published
print(t)
```
<!--output-->
```text
                count  median     min     max
job                                          
Cashier             7  2096.0  2021.0  2261.0
Logistics          13  2295.0  2072.0  2571.0
Manager             3     NaN     NaN     NaN
Service agent       6  2313.0  2260.0  2609.0
Shop assistant     19  2256.0  2013.0  2540.0
```


In 2025, 48 employees are present. The median salary of a shop assistant is \$2,256 gross per month. Of the 5 jobs present, **1 has fewer than five people** ("Manager": 3 people): its salaries are hidden (`NaN`). This is not squeamishness, it is protection for the people concerned, and a direct application of the principles of section 5.4.2 of Volume II. Beware of the minimum and the maximum too: even in a group of seven, each of them is **one person's salary**. We show them because the data are fictional; in a report meant to circulate, keep the median or, in groups large enough, the quartiles.

### 12.2.2 What explains a salary: the job and tenure

Two factors explain most of the salary differences in a small company: the **job** (a manager is paid more than a cashier) and **tenure** (raises accumulate). A regression of the **logarithm** of salary on these two variables and the year (chapter 3) gives coefficients that read as **percentages**: a coefficient of 0.01 means about +1%.

```python
m0 = smf.ols("np.log(monthly_gross_salary) ~ C(job) + tenure + C(year)", data=ey).fit()
print(round(m0.params["tenure"] * 100, 2), "% of salary per year of tenure | R²:", round(m0.rsquared, 2))
```
<!--output-->
```text
1.13 % of salary per year of tenure | R²: 0.93
```


Each year of tenure goes with a salary about **1.13%** higher, for the same job and the same year; job, tenure, and year explain 93% of the variance of log salary (an R² of 0.93: the rest is individual "noise"). The coefficient of the year 2025 relative to 2021 corresponds to a general increase of about 9.2% over four years.

### 12.2.3 The raw gap between women and men

The **raw gap** is the difference in average salary between two groups, taking nothing else into account. It is the figure you find in the press, and the one the owner would compute first.

```python
raw = d25.groupby("gender")["monthly_gross_salary"].agg(["count", "mean"]).round(0)
raw_gap = raw.loc["F", "mean"] / raw.loc["M", "mean"] - 1
print(raw)
print("raw gap, women relative to men:", round(raw_gap * 100, 1), "%")
```
<!--output-->
```text
        count    mean
gender               
F          25  2300.0
M          23  2368.0
raw gap, women relative to men: -2.9 %
```


In 2025, the 25 women earn on average \$2,300 gross per month and the 23 men \$2,368: a **raw gap of 2.9%** to the disadvantage of women (over all five years: 3.9%). But is the comparison fair? Part of the gap could come from a **different distribution across jobs**: if women held more of the lower-paid jobs, the raw gap would measure that, not a difference "for the same job".

The table of headcounts by job and gender also shows the difficulty: of 12 cells (job × gender), **5 have fewer than five people**. A job-by-job comparison is therefore not workable; we need a model that **adjusts** overall.

### 12.2.4 The adjusted gap: "all else being equal"

The **adjusted gap** compares people who are **comparable**: same job, same tenure, same year. We estimate it with the regression of log salary, adding a gender variable to the previous ones. Since the rows of one employee are usually correlated from one year to the next, we compute the standard errors **grouped by employee** (cluster-robust errors): without this, the interval would generally be too narrow.

```python
formula = "np.log(monthly_gross_salary) ~ C(gender, Treatment('M')) + C(job) + tenure + C(year)"
m1 = smf.ols(formula, data=ey).fit(cov_type="cluster", cov_kwds={"groups": ey["employee_id"]})
key = "C(gender, Treatment('M'))[T.F]"
b = m1.params[key]
low, high = m1.conf_int().loc[key]
gap, g_low, g_high = [round((np.exp(v) - 1) * 100, 1) for v in (b, low, high)]
print(gap, "% [", g_low, ";", g_high, "]")
```
<!--output-->
```text
-3.8 % [ -4.5 ; -3.0 ]
```


For the same job, tenure, and year, women earn on average **3.8%** less than men, with a 95% interval from 3.0% to 4.5%. The adjusted gap is **of the same order as the raw gap** over the whole period (3.9%): the distribution across jobs therefore does not explain the difference. In dollars, it amounts to about \$89 gross per month for an average male salary.

> ⚠️ **What this figure says, and does not say.** It says that **a difference in pay remains** between women and men once job, tenure, and year are taken into account. It does not say **why**: neither that it results from discrimination (that requires another kind of investigation), nor that it does not. Other factors that are not in our data could produce it: part-time work, negotiation at hiring, the actual responsibilities behind the same job title, previous career. The annual rating is in the file, but we did not include it: a rating can itself be biased. In the other direction, adjusting for the job **hides** any unequal access to the better-paid jobs. The word "unexplained" refers to what **our variables** do not explain, not to what **the world** does not explain.

> 🧪 **Remark: the built-in truth.** In these simulated data, women's salaries were programmed 3% lower for the same job, tenure, and year. The analysis finds 3.8%, with an interval whose lower end (3.0%) just reaches that value: the sign and the order of magnitude are right, the decimal is not. Here we know where the gap comes from because we wrote it; with real data, the same result would leave the cause open.

> 💡 **Intuition.** The raw gap answers "how much less do women as a whole earn than men as a whole?"; the adjusted gap answers "how much less does a woman earn than a **comparable** man?". Both questions are legitimate, but they are not the same, and they must not be confused when you communicate.

### 12.2.5 The compa-ratio

A metric widely used in compensation is the **compa-ratio**: a person's salary divided by a **reference salary for their job**. The usual reference is the **midpoint of the job's pay range**. Our shop has no pay ranges, so we divide by the **median salary of the job** (in the same year), which some companies also do: always say which reference you used. It is 1 for a median salary, 0.9 for a salary 10% lower. It lets you compare different jobs on the same scale and spot salaries well below the internal reference.


Eight employee-years in ten have a compa-ratio between 0.94 (10% of salaries are below it) and 1.07 (10% are above it); 14% have a compa-ratio **below 0.95**. The average is 0.985 for women and 1.024 for men; the share of salaries below 0.95 times the median is 22% for women against 5% for men.

![Distribution of the compa-ratio by gender: the distributions overlap widely, with a slight shift to the left for women.](figures/ch12-compa-ratio.png)

> 🧪 **Remark.** A person's compa-ratio depends on the reference group (their job and the year): for a job held by two people, the compa-ratio means nothing. As always in HR, a metric is readable only if the group is **large enough**.

> 📒 **Practice.** Workbook, chapter 12: application 12.4, exercises 12.5 and 12.6.

### 12.2.6 Precautions to take

A pay gap is a figure that can change someone's life, for better or for worse. Six precautions are required of the analyst.

**State the definition.** Gross or net? With or without bonuses? Full-time equivalent or actual? Any comparison assumes salaries defined in the same way (Volume II, section 4.2).

**Give the uncertainty.** The 3.8% gap is known to lie between 3.0% and 4.5% (at the 95% level): communicate the range, and the size of the sample (here 64 people over five years).

**Name what is missing.** Say explicitly that part-time work, individual ratings, negotiation at hiring, and the actual content of the jobs are not controlled for.

**Protect small groups.** Never publish a salary, a gap, or a rate for a group of fewer than five people (section 12.2.1; Volume II, section 5.4.2). In a small company, results by department or by team often identify people. Also check that a hidden cell cannot be recovered by subtraction from a published total.

**Limit access.** Individual pay data are shared only within the planned framework (management, the person in charge of payroll); whenever possible, the analyst works on **pseudonymized** data (Volume II, section 5.2).

**Do not conclude in place of the people in charge.** An adjusted gap is a starting point for an **investigation** (a review of hiring, promotion, and negotiation policies), not a verdict. The legal or disciplinary conclusion does not belong to the analyst.

> ✅ **Key takeaways.**
> - **Job** and **tenure** explain most of the salaries; the coefficients of a regression of **log salary** read as percentages.
> - The **raw gap** compares groups; the **adjusted gap** compares comparable people, with standard errors **grouped by person**.
> - An adjusted gap **signals** a question; it neither proves nor disproves discrimination.
> - The **compa-ratio** (salary / median of the job) compares different jobs, provided the groups are large enough.
> - **Protect**: written definitions, interval communicated, small groups hidden, limited access.


## 12.3 Predicting departures, and what we are entitled to do with it

This section asks the question that comes up in every management team: *can we predict who will leave?* It builds a logistic model on our data, measures its performance honestly, explains why a model built on twenty departures can say almost nothing, **simulates** what would have been detected with more data, and then turns to the questions to ask before using such a model on people.

### 12.3.1 Setting up the problem

The unit of analysis is the **employee-year row** (245 rows), and the target is the flag "leaves during the year" (20 departures). The explanatory variables are those we can reasonably expect to play a part: **overtime hours** per month, the **compa-ratio** (salary relative to the median of the job, section 12.2.5), a **promotion** in the last three years, the year's **rating**, and **tenure**.

Before fitting anything, a common-sense calculation: we have **20 events** for **5 variables**, that is, **4 events per variable**. A rule of thumb from medical statistics, often quoted and much debated, asks for at least ten events per variable for a logistic regression to be stable. We are far below it: the coefficients will be imprecise, and a model that is too complex will learn noise.


### 12.3.2 A logistic model

Logistic regression (section 3.3) models the **logarithm of the odds** of leaving as a linear combination of the variables. We read the coefficients as **odds ratios**: an odds ratio of 1.10 means that the odds of leaving are multiplied by 1.10 when the variable increases by one unit, all else being equal.

```python
ey["compa_10"] = (ey["compa_ratio"] - 1) * 10          # one unit = 10 points of compa-ratio
X = ey[["monthly_overtime_hours", "compa_10", "promo_3y", "rating", "tenure"]]
y = ey["left_during_year"]
res = sm.Logit(y, sm.add_constant(X)).fit(disp=0)
ci = np.exp(res.conf_int())
tab = pd.DataFrame({"odds ratio": np.exp(res.params), "low": ci[0], "high": ci[1],
                    "p": res.pvalues}).drop("const")
print(tab.round(3))
```
<!--output-->
```text
                        odds ratio    low   high      p
monthly_overtime_hours       0.963  0.822  1.129  0.644
compa_10                     0.338  0.096  1.187  0.090
promo_3y                     1.257  0.260  6.069  0.776
rating                       0.765  0.397  1.474  0.423
tenure                       0.964  0.782  1.188  0.731
```


**None of the five variables is significant** (0 out of 5; the smallest p-value is 0.09). The odds ratio for overtime, per monthly hour, is 0.96 with an interval from 0.82 to 1.13: it contains 1 (no effect), but also values that would matter. For relative salary (per 10 points of compa-ratio), the odds ratio of 0.34 runs from 0.10 to 1.19: the direction is plausible (a lower salary goes with more departures), but the interval contains 1. For a recent promotion, the odds ratio of 1.26 comes with an interval from 0.26 to 6.07, **extremely wide** because only 27 rows follow a recent promotion, with 2 departures among them. An interval this wide says: "**we do not know**".

### 12.3.3 Performance measured honestly

A prediction model is judged by its performance **on cases it has not seen**. Since data are scarce, we use **repeated cross-validation** (the data are cut into five pieces, twenty times over, each time keeping the proportion of departures; to go further, see Series 1, Volume III, section 1.2). The metric is the **AUC** (Series 1, Volume III, section 5.1): the probability that the model gives a higher risk to a case that ends in a departure than to one that does not (0.5 = chance, 1 = perfect).

```python
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
model = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=1000))
folds = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=0)
auc = cross_val_score(model, X, y, cv=folds, scoring="roc_auc")
print(round(auc.mean(), 2), round(auc.std(), 2), np.percentile(auc, [2.5, 97.5]).round(2))
```
<!--output-->
```text
0.53 0.11 [0.3  0.73]
```


The mean cross-validated AUC is **0.53**, very close to chance (0.5). From one split to another it varies a great deal (standard deviation 0.11; 95% of the values lie between 0.30 and 0.73), because each test piece contains only four departures. To find out whether this score can be told apart from chance, we compare it with what we would get with departures **shuffled at random** (a permutation test): the mean under chance is 0.49, and 33% of the random draws do at least as well as our model. **Nothing shows that this model predicts better than chance**. One more check: the same employee can have rows on both sides of a split; keeping all of a person's rows together gives an AUC of 0.54, hence the same conclusion.

> 🧭 **In practice.** This result is not a failure on the analyst's part: it is **useful information for management**. It tells them that, with these data, an individual "departure risk score" would be a **lottery dressed up as statistics**. Not building it is an analyst's decision.

### 12.3.4 What the built-in truth says: the missing power

The departures were generated by a known rule: the **risk increases** with overtime (a coefficient of 0.07 per monthly hour, that is, an odds ratio of 1.07), **decreases** after a recent promotion (a coefficient of −0.8), decreases with a better rating and with tenure, and decreases when the relative salary is higher. These effects **exist**, and our analysis does not see them. Why? Because with 20 events, statistical **power** is too low. We can measure it: we simulate a hundred other companies of the same size, with the same rule, and look at how many times the analysis would detect the effect of overtime.

```python
import analysis_data_a3 as G

def prepare(panel):
    panel = panel.sort_values(["employee_id", "year"])
    median = panel.groupby(["job", "year"])["monthly_gross_salary"].transform("median")
    panel["compa_10"] = (panel["monthly_gross_salary"] / median - 1) * 10
    promo = panel.groupby("employee_id")["promotion"]
    panel["promo_3y"] = promo.transform(lambda s: s.rolling(3, min_periods=1).max())
    return panel

ot, detected, coefs = "monthly_overtime_hours", 0, []
for seed in range(100):
    panel = prepare(G.hr(seed=9000 + seed)[1])
    r = sm.Logit(panel["left_during_year"], sm.add_constant(panel[X.columns])).fit(disp=0)
    coefs.append(r.params[ot])
    detected += int(r.pvalues[ot] < 0.05 and r.params[ot] > 0)
print(detected, "detections out of 100 | mean coefficient:", round(np.mean(coefs), 3))
```
<!--output-->
```text
18 detections out of 100 | mean coefficient: 0.068
```


![Distribution of the estimated overtime coefficient in one hundred simulated companies of the same size: the mean is close to the truth (0.07), but the spread is such that most draws do not detect the effect.](figures/ch12-power.png)

The analysis detects the effect of overtime in only **18 draws out of 100**. The estimated coefficient averages **0.068**, very close to the truth (0.07): the estimator has practically no **bias**, but it is **so spread out** (a standard deviation of 0.094 from one draw to another, more than the effect itself) that a single sample drowns it. (If you run this code, about twenty fits warn that they did not converge: in those small companies, nobody left after a recent promotion, so the promotion coefficient cannot be estimated. The overtime coefficient is not affected.) The **power** is low: it is the same phenomenon as for the A/B test in section 2.5, applied to regression.

Look at what happens with much more data. Stacking 40 simulated companies (9,839 employee-years, 707 departures), the effect of overtime is estimated at **0.066** (p-value below 0.001), a recent promotion at −0.69, the rating at −0.37, and tenure at −0.055: the programmed effects reappear, with the right signs. The method was suitable, then; what was missing was **data**.

> ⚠️ **Pitfall.** A regression that finds "nothing" has not shown that **nothing** exists. When headcounts are small, "not significant" means "cannot be settled", not "zero". The only honest way to put it to the owner is: *with fifty people, we cannot identify what makes people leave; at most, we can rule out very large effects.*

> 📒 **Practice.** Workbook, chapter 12: application 12.5, exercises 12.7 and 12.8.

### 12.3.5 The ethical limits of a departure score

Suppose we had **much** more data and a model that works. Should we use it on people for all that? Five questions must come before any use.

**What exactly will it be used for?** A departure risk score can guide positive actions (offering a conversation, reviewing a workload or a salary) or negative ones (passing someone over for promotion "because they are going to leave", watching them more closely). The same statistic serves two opposite policies: **building the score is never neutral, and its use must be decided, and limited, before it is computed**.

**What does the person know?** Data protection frameworks generally require that people be **informed** of the processing that concerns them, its purpose, and their rights (Volume II, section 5.1), and several of them also limit decisions made by an algorithm alone (in the European Union, Article 22 of the General Data Protection Regulation, with some exceptions). A score computed in secret is hard to justify.

**Is the model fair?** Even without using gender or age, a model can **reconstruct** them through related variables (job, overtime, part-time work) and produce scores that are systematically higher for one group. The score must be **audited** by group, as we do below. This check is necessary, not sufficient.

**What do we do about an error?** With modest performance, most of the people at "high risk" will not leave, and some of the people at "low risk" will. Treating the former as "future leavers" is an injustice to individuals, which only transparency and **non-punitive** action can avoid.

**Is there a less intrusive alternative?** Almost always: an anonymous **engagement survey**, **exit interviews** and mid-career interviews, **team statistics** (never individual ones, and with the same small-group rule): they answer the owner's question ("why do they leave?") without scoring anyone.


To make this concrete, here is a quick **audit** of the fitted model. The mean predicted risk is 8.2%; it is 9.2% for women and 6.9% for men, and ranges from 7.5% to 8.4% depending on the job. Among the 10% of rows with the highest score (24 employee-years), the actual departure rate is **16.7%**, against 8.2% overall: that is **twice** the overall rate, but it rests on only 4 departures, and it is measured on the very data used to fit the model, which flatters it. Such a result is too fragile to guide a decision.

One point deserves attention: the model does not use gender, and yet the predicted risk is higher for women. The likely reason is their **lower compa-ratio** (section 12.2.5): without this variable, the predicted risk is 8.1% for women and 8.2% for men. A score based on relative salary therefore **reproduces** the pay gap. Above all, remember the principle: **audit by group, look at the actual gap between score and outcome, and do not stop at the AUC**.

> ✅ **Key takeaways.**
> - With **20 events**, a logistic model can only identify enormous effects; look at the **interval** of the coefficients and the **cross-validated AUC**.
> - "Not significant" means "cannot be settled" when **power** is low; a simulation puts a figure on that power.
> - An **individual departure score** raises questions of **use**, of **informing** people, of **fairness**, and of **error** before any technical question.
> - The **alternatives** (engagement survey, interviews, team statistics) answer the real question better, without scoring anyone.
> - The **built-in truth** (real but small effects) shows what a sample that is too small misses.


## Chapter 12 summary

You can now:

- **count** turnover, relate it to headcount, attach an **exact Poisson interval** to it, and resist the temptation to comment on variations that are just noise;
- **separate** resignations from other departures, **compute** an absenteeism rate, and **estimate** length of stay with a **survival curve** that takes into account the people who are still there;
- **measure** a raw and then an adjusted pay gap (regression of log salary, errors grouped by person), **read** a compa-ratio, and **say** what an adjusted gap means and does not mean;
- **protect** people: written definitions, intervals communicated, groups of fewer than five people hidden;
- **fit** a departure model, **measure** its performance by cross-validation, **put a figure** on the missing power by simulation, and **ask** the ethical questions before using a score on people.

The following table sums up what we **measured** on the shop's data.

| Question | Measurement |
|-----|---------|
| Annual turnover | 8.2% (5.0% to 12.6%); from 4.0% in 2023 to 10.6% in 2021, all intervals overlapping |
| Resignations | 14 departures out of 20 (70%) |
| Absenteeism | 8.2 days a year (a rate of 3.7%); about 0.47 more days per monthly overtime hour |
| Length of stay | 90% stay one year, 53% five years (35% to 68%) |
| Pay gap between women and men | raw 2.9% in 2025, 3.9% over five years; adjusted 3.8% (3.0% to 4.5%) over five years; always to the disadvantage of women |
| Departure model | cross-validated AUC of 0.53 (0.30 to 0.73 depending on the split): cannot be told apart from chance |
| Power | the effect of overtime is detected in 18 draws out of 100 |

The thread running through the chapter fits in one sentence: **in HR, headcounts are small, the stakes are high, and caution is an analyst's skill**. A wide interval is not a weakness of the analysis, it is its message; an adjusted gap is not a verdict; an individual score is not a decision.

> 🧭 **In practice: before publishing an HR figure.**
> 1. What is the **number of events** behind this rate, and what is its **interval**?
> 2. Does the **group** have at least five people?
> 3. Is the **definition** (headcount, departure, salary) written down and the same from one year to the next?
> 4. Do we say what we **did not control for**?
> 5. Could a reader **recognize someone** in the table?
> 6. Who **decides**, and on what basis, in place of the analyst?

Chapter 13 closes the volume with another kind of question, turned toward the future: *what would happen if…?* Sensitivity analysis, simulations, and scenarios.

> 📒 **Practice.** Workbook, chapter 12: applications 12.1 to 12.5 (turnover and intervals, absenteeism, survival, adjusted gap, power of a departure model) and exercises 12.1 to 12.9.


---

# Chapter 13: ➕ Sensitivity Analysis, Simulation, and Scenarios

> "Every forecast is wrong; the only question is by how much, and in which direction."

> 🧭 **Supplementary chapter.** It is entirely optional: the rest of the volume does not assume it. It brings together the tools you take out when the owner asks **what would happen if**. It assumes chapter 3 (regression, to read an elasticity) and chapter 6 (metrics, to know which result we are looking at), and it builds on the shop's accounts from chapter 9, summarized here.

The shop's owner writes to you one Friday evening, before closing next year's budget. "*Suppliers are announcing increases, online advertising is getting more expensive, and I am wondering whether I should cut my prices by 5% to bring people in. If I cut my prices by 5%, or if advertising gets more expensive, or if returns go up, what happens to my operating income? I do not need an exact forecast, just to know what really matters and what can go wrong.*"

The request is typical: it is not about the past (the previous chapters described, tested, explained) but about an **uncertain future**. Three tools let us answer it honestly, from the simplest to the richest.

- **Sensitivity analysis** (section 13.1) varies **one parameter at a time** around the known situation and measures the effect on operating income: it says **what matters**.
- **Monte Carlo simulation** (section 13.2) varies **all the parameters together**, each following a plausible distribution: it says **how far the result can go**, and with what probability.
- **Scenarios** (section 13.3) tell **a few coherent futures** and set them against the possible decisions: they say **what to do**, and from what threshold we would change our minds.

One thread runs through these three sections: an income model is a **factory of conditional answers**. It never says "operating income will be \$X", it says "*if* the assumptions are these, operating income is \$X". The analyst's whole job is to make these "ifs" **visible, quantified, and open to discussion**.

> ⚠️ **What this chapter is not.** It is not a forecasting course (chapter 5 gives the basics) nor a tool that makes the decision in the owner's place. The model is **small on purpose**; it simplifies the shop the way a city map simplifies a city: useful for finding your way, misleading if you take it for the territory.

## The path through this chapter

Each section answers one question.

| Section | Question | Central idea |
|----|----------------|----------------------------|
| 13.1 | What weighs most on operating income? | A small model, calibrated and **checked**; the tornado chart; the ranges you choose decide the ranking; two parameters at a time |
| 13.2 | How far can operating income vary? | We draw the parameters from distributions justified by the data (or declared as assumptions); probability of a loss; number of simulations; dependence |
| 13.3 | What should we do, and when would we change our minds? | Scenarios that are stories, quantified what-ifs, options compared under uncertainty, tipping points, one page for the owner |

## The chapter's data

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generators `build/shop_data_a1.py` and `build/analysis_data_a3.py`): the shop is fictional, and the **sales tax is set at 20% for illustration** and included in the displayed prices. The model's parameters are estimated on **the year 2025**; the assumptions that do not come from the data are flagged as such.

- `monthly_income_statement.csv`: the accounts for 36 months (revenue before tax, purchases, costs), to calibrate and **check** the model (section 13.1).
- `orders.csv`, `order_lines.csv`, `products.csv`, `returns.csv`: the sales of 2025 by channel, the order values, the purchase costs, and the refunds.
- `web_sessions.csv` and `campaigns.csv`: the website's traffic by source, the conversion, the advertising spend (the cost of a paid session).
- `deliveries.csv` and `daily_activity.csv`: the carriers (section 13.3) and the effect of a promotion on daily orders.


## 13.1 Sensitivity analysis

This section answers the first half of the owner's question: **what really matters?** We build a model of annual operating income, **calibrate** it on 2025, **check** that it reproduces the accounts, then move the parameters one by one to see which ones shift the result.

### 13.1.1 A model small enough to be understood

A model that is useful for a decision fits on one page. The shop's model follows the chain the owner has in mind:

$$\underbrace{\text{sessions}\times\text{conversion}}_{\text{website orders}}\;\longrightarrow\;\text{orders}\times\text{order value}=\text{revenue}\;\longrightarrow\;\text{margin}\;\longrightarrow\;\text{income}$$

Each link depends on parameters we can **name**:

- **traffic** (number of sessions) and **conversion** (share of sessions that end in an order) for the website, **footfall** for the physical shop;
- the **order size** (number of items per order) and the selling **price**;
- the **purchase cost** of the products, which sets the margin per item;
- the **costs**: fixed (rent, base staff, depreciation), proportional to revenue (part of the staff costs, bank fees), proportional to the number of parcels (delivery), and **marketing**;
- the **returns**, that is, the refunds.

Two parameters need an explanation. The first is the **cost of a paid session**: advertising pays for visits, and a visit costs about \$2; if the cost goes up with a constant budget, we buy fewer visits. The second is the **price elasticity** of demand: if we raise the price by 1%, by what percentage do orders fall? The data do not tell us (the price changed only once, in January 2025, at the same time as many other things); we will set it to **1.2** by default and vary it: it is an **assumption**, and the chapter treats it as one.

> 💡 **Intuition.** A model of this kind is not an equation of the shop, it is a way of **putting what we know in order**: which quantities multiply, which add up, which are fixed. Even when it is wrong, it forces us to write the assumptions down, and those are what we will discuss with the owner.

### 13.1.2 Calibrate, then check

We **calibrate** by estimating each baseline parameter from the 2025 data: sessions and conversions come from the website's log, order values from the order lines, the average purchase cost of an item from the purchases divided by the items sold. For the costs that are not constants, we fit a regression on the 36 months of accounts: staff cost a fixed amount per month plus a share of revenue. The code takes two lines; the details are in the script `build/tools_ch13.py` and in application 13.1 of the workbook.

```python
b = O.calibrate(T)                          # baseline parameters, estimated on 2025
d = O.income(b, detail=True)                # the model, with no change at all: the situation of 2025
```

```text
                                    Parameter 2025 value
                             Website sessions    127,022
                   Conversion (paid sessions)      2.62%
                  Conversion (other sessions)      5.55%
       Average website order value (with tax)    $101.63
                  Orders in the physical shop      5,442
                              Items per order       2.77
Average purchase cost of an item (before tax)     $19.13
                   Staff: fixed part per year    $92,604
 Staff: variable part (of revenue before tax)      4.39%
                    Delivery cost of a parcel      $4.20
                       Cost of a paid session      $1.97
          Refunds (share of revenue with tax)      6.38%
```

A calibrated model **is not** a checked model. Checking means asking it to **reproduce a known figure that it was not given directly**: here, the operating income in the 2025 accounts. If the model cannot find it, something has been left out.

```text
operating income in the 2025 accounts :    39,879 dollars
operating income of the model         :    41,769 dollars (before returns)
gap                                   :     1,890 dollars (4.7%)
stock change ignored by the model     :    -1,888 dollars
```

The model finds the operating income of the accounts to within **4.7%**, or \$1,890. There is nothing mysterious about the gap: to within \$2, it equals the **stock change** of the year (−\$1,888), which the model deliberately ignores. An explained gap is the best evidence of a sound calibration; an unexplained gap of the same size would have been a warning sign. Do not ask more of this check than it can give: since the costs come from the same accounts, it shows that the model **forgets no item** of 2025, not that it can predict another year.

One important point remains, which the check revealed in passing. The simulated income statement records **gross sales**: it does not deduct the **refunds** on returns. The model adds them: the refunds of 2025 amount to 6.38% of revenue with tax, and each dollar refunded costs the shop its lost margin, plus the purchase cost of the items that cannot be put back on sale (we assume that **85%** of the returned items can be sold again: another assumption).

```text
operating income before returns:    41,769 dollars
net cost of returns            :    33,268 dollars
operating income after returns :     8,501 dollars
```

> ⚠️ **Pitfall.** Ignoring returns would suggest an operating income of **\$41,769** instead of **\$8,501**. A model that forgets a cost item is not off by a few percent: it changes the conclusion. That is why the **operating income after returns** (\$8,501) is the reference figure for the rest of the chapter, and why we **check** before varying anything.

### 13.1.3 One parameter at a time: the tornado chart

The method could not be simpler: start from the baseline, **vary a single parameter** downward then upward, note the effect on operating income, and start again for each parameter. Then rank the parameters by decreasing **amplitude**: the resulting chart is called a **tornado** (it looks like a tornado seen from the side, wide at the top, narrow at the bottom).

```python
ranges = O.UNIFORM_RANGES                   # ±10% traffic, ±5% price, ±2 points of returns...
tor, ref = O.tornado(b, ranges)             # effect of each parameter on operating income, in $
```


![Tornado chart of the shop's operating income: effect of each parameter, varied on its own downward or upward, around the situation of 2025. The parameters are ranked by amplitude. The ranges (±10%, ±5%...) are choices, not measurements.](figures/ch13-tornado.png)

```text
                        Parameter     Range  Low effect ($)  High effect ($)
                    Selling price       ±5%          -33176            29260
        Purchase cost of products       ±5%           32391           -32391
                  Items per order       ±5%          -15868            15868
    Footfall in the physical shop      ±10%          -13639            13639
       Website traffic (sessions)      ±10%          -12038            12038
          Website conversion rate      ±10%          -12038            12038
             Return rate (points) ±2 points           10435           -10435
Fixed costs (rent, base staff...)       ±5%           10210           -10210
         Delivery cost per parcel      ±20%            6304            -6304
           Cost of a paid session      ±20%            4278            -2852
```

One warning about units first: except for returns, every percentage is **relative**. "±10% on conversion" means that the overall rate goes from 4.8% to 5.3% (or 4.3%), not that it gains 10 percentage points.

Three readings. **Price and purchase cost dominate**: ±5% on either one shifts operating income by about \$30,000, far more than operating income itself (\$8,501). **Traffic and conversion weigh exactly the same**: website orders are their product, so +10% of one is worth +10% of the other. **The cost of advertising matters very little with a constant budget**, which is surprising: when a session costs 20% more, we buy 17% fewer of them, but these paid sessions convert poorly (2.6% against 5.5% for the others), so the loss of orders is modest. This last result depends entirely on that lower conversion: a surprising result is something to verify in the data, not to take on trust.

> ✅ **Key takeaways.** A tornado chart ranks the parameters **for given ranges**. It does not say which one *will* vary the most, only which one *would have* the largest effect if it were varied by that amount.

### 13.1.4 What is 1% worth? Elasticities and thresholds

The tornado compares arbitrary ranges. To compare the parameters **on equal terms**, we compute the effect of a **1%** change (or of one point of returns) in each, in dollars: this is the local sensitivity, which you can give the owner in one sentence.

```text
                        Parameter Effect of +1% (or +1 point) on income, in $
                    Selling price                                      +6,145
        Purchase cost of products                                      -6,478
                  Items per order                                      +3,174
    Footfall in the physical shop                                      +1,364
       Website traffic (sessions)                                      +1,204
          Website conversion rate                                      +1,204
Fixed costs (rent, base staff...)                                      -2,042
         Delivery cost per parcel                                        -315
           Cost of a paid session                                        -169
             Return rate (points)                                      -5,218
```


We read: **1% more on purchase costs takes away \$6,478; 1% more on prices brings in \$6,145**. The two effects look almost symmetrical, but this is a coincidence due to the elasticity chosen: with no loss of orders, 1% on prices would bring in \$9,652; the 1.2% of orders lost cancel more than a third of the gain. **One more point of returns costs \$5,218**, almost as much as 1% of purchase cost: this is not a detail of after-sales service, it is a line of the income statement. By contrast, 1% of traffic or conversion is worth only \$1,204, and 1% of delivery cost \$315.

There is one parameter that the data cannot bracket: the price **elasticity** of demand. The owner's question (cutting prices by 5%) depends entirely on it. So we treat it through a **threshold**: from what elasticity would the price cut stop hurting operating income?

```python
# same income as today
threshold_elasticity = brentq(lambda e: R(price=-0.05, elasticity=e) - base, 0.1, 15)
```


![Operating income as a function of the elasticity of demand, for a 5% price cut. The dashed line is the income without a cut. The threshold (in red) is the elasticity from which the cut stops hurting operating income.](figures/ch13-elasticity-threshold.png)

```text
threshold elasticity: 3.61
elasticity 0.6: effect of the 5% cut =   -40,834 dollars
elasticity 1.2: effect of the 5% cut =   -33,176 dollars
elasticity 1.8: effect of the 5% cut =   -25,279 dollars
elasticity 3.0: effect of the 5% cut =    -8,737 dollars
```

**Each 1% price cut would have to bring in more than 3.6% extra orders** for the cut to stop damaging operating income. In retail, elasticities of this size exist for heavily compared, traffic-building products; for decorative items that are rarely bought by comparison, a value around 1 seems more plausible (a judgment, not a measurement). The conclusion is not "do not cut your prices": it is "**the cut is justified only if you have good reasons to believe in an elasticity above 3.6**". We have turned a disagreement of opinions into a value that can be tested (for example with an A/B test on a few products, chapter 2).

### 13.1.5 Two parameters at a time

One parameter at a time does not show **interactions**: a price cut and a rise in volume offset each other, and it is their **combination** that counts. The cross table is the tool for this: one parameter in rows, another in columns, operating income in the cells. Here we separate the two effects: we set the elasticity to zero (the price does not change the volume by itself) and vary the **volume** independently, to read "what rise in volume would offset what price cut".

```text
            volume -10%  volume -5%  volume +0%  volume +5%  volume +10%
price -10%         -107         -97         -88         -79          -69
price -5%           -64         -52         -40         -28          -16
price +0%           -20          -6           9          23           37
price +5%            23          40          57          73           90
price +10%           67          86         105         124          143
```

*Operating income in thousands of dollars; the central cell (price +0%, volume +0%) is the current situation, about \$9 thousand once rounded.*

The table reads like a map. The **central column** (volume unchanged) is the pure effect of the price: −5% on prices costs more than \$48,000 if volume does not move (operating income goes from \$8,501 to −\$39,758). Moving along the "price −5%" row to the right, we see that even **+10% in volume** leaves an income of about −\$16,000: the extra volume that would exactly restore the current income is **20.3%**. No reasonable combination of a 5% price cut and a rise in volume makes it profitable; it is the same story as the elasticity, told differently (+20.3% in volume for −5% on prices is exactly the threshold elasticity of 3.6: the two calculations say the same thing).

### 13.1.6 Three pitfalls of sensitivity analysis

> ⚠️ **Pitfall 1: arbitrary ranges.** The tornado above gives the same range (±10%) to traffic and conversion, and ±5% to price and purchase cost: these are the analyst's choices. If we take more **realistic** ranges, drawn from the observed variability when we have it and otherwise from declared assumptions (section 13.2.2), the ranking changes.

```text
                        Parameter       Range  Amplitude ($)
                    Selling price         ±5%          33176
        Purchase cost of products         ±3%          19435
       Website traffic (sessions)         ±6%           7223
                  Items per order       ±2.1%           6665
    Footfall in the physical shop         ±4%           5456
          Website conversion rate       ±4.4%           5297
             Return rate (points) ±0.4 points           2087
Fixed costs (rent, base staff...)         ±1%           2042
           Cost of a paid session        ±10%           1901
         Delivery cost per parcel         ±5%           1576
```

With these realistic ranges, the **purchase cost** (±3%) comes far ahead of traffic, conversion, and order size, and the costs of advertising, delivery, and the fixed costs become almost negligible. Price stays at the top, but it is a **decision** (the owner chooses the price), not an uncertainty. The moral: **always ask where the range comes from**. A tornado with uniform ranges ranks *potential* importance; a tornado with realistic ranges ranks **risk**.

> ⚠️ **Pitfall 2: assuming linearity.** "+1% on prices is worth \$X" is a local slope. For large changes, the response is not proportional: −5% on prices costs \$33,176, but +5% brings in only \$29,260, because a cut applies to orders that have become more numerous, whereas an increase benefits only from the orders that remain. The slope changes with the level.

> ⚠️ **Pitfall 3: parameters that are not independent.** The tornado varies them **separately**, whereas in reality they move together: a rise in paid traffic often dilutes conversion, a rise in prices often comes with a rise in costs. Ignoring these links can underestimate or overestimate the risk. Section 13.2 handles them with simulation.

> ✅ **Key takeaways.** (1) A model is **calibrated**, then **checked** against a figure it was not given: the gap must be **explained**. (2) The tornado ranks the parameters for given ranges; **the ranges decide the ranking**. (3) Never compare parameters without saying how much each one varies; express the effect in dollars for 1% (or one point). (4) A parameter that the data do not give (the elasticity) is handled through a **threshold**, not through a value you assert.

> 📒 **Practice.** Workbook, chapter 13: applications 13.1 and 13.2, exercises 13.1 to 13.4.


## 13.2 Monte Carlo simulation

The tornado varies **one parameter at a time** and does not say **how far operating income can go** when everything varies at once. Monte Carlo simulation answers this second question: we **draw** the uncertain parameters at random from plausible distributions, compute the operating income for each draw, and look at the **distribution** of the results. The name comes from the casinos; there is nothing mysterious about the method: it is repetition.

### 13.2.1 From the tornado to the distribution

The principle takes four steps: (1) choose a **distribution** (mean and spread) for each uncertain parameter; (2) draw, say, 10,000 sets of parameters; (3) compute the operating income of each set with **the same model** as in section 13.1; (4) read the distribution (median, interval, probability of a loss). The model does not change: only the way we feed it does. We no longer simulate the year 2025 repeated as it was, but **next year**, with its uncertainties: prices indexed by 3% (raised in line with expected costs), costs that go up, traffic that grows a little.

### 13.2.2 The distributions of the parameters: where do they come from?

This is the delicate part, and the one to show the owner: **every distribution must have a justification**, drawn from the data or declared as an **assumption**. We keep the two apart.

```text
website conversion : relative variation from month to month 15.4%, of the annual average 4.4%
website order value: relative variation from month to month 7.2%, of the annual average 2.1%
return rate        : standard deviation of one month 0.38 point, of the annual average 0.11 point
```

Three parameters rest on **data**: conversion, order value (used here as a stand-in for the number of items per order), and returns can be measured month by month in 2025. The standard deviation of one **month** overstates the uncertainty of a **year** (the variations offset each other); an average of 12 independent months varies by the monthly standard deviation divided by $\sqrt{12}$. For conversion, this gives an annual uncertainty of **4.4%**; for order value, **2.1%**. These two values assume that next year's level will be that of 2025, apart from monthly ups and downs: a lasting change would add to them. For returns, we deliberately keep the standard deviation **of one month** (0.38 point, rounded to 0.4) rather than that of an annual average (0.11 point), because the level of returns can shift durably from one year to the next (a new carrier, a new product range): this is a choice of **caution**, declared as such.

The other six distributions are **assumptions**, and we have to say so. Here are all nine:

| Parameter | Mean | Standard deviation | Justification |
|----------------|------|---------|--------------------------------|
| Website traffic | +4% | 6% | assumption: growth in orders over the last three years (+5% to +8% a year); the standard deviation is a choice |
| Conversion | 0% | 4.4% | **data**: monthly variability of 2025, scaled to the year |
| Items per order | +1% | 2.1% | **data** (same method); mean: assumption |
| Footfall in the physical shop | +2% | 4% | assumption, rather optimistic: orders in the shop fell by 3.1% in 2025 (monthly footfall varies by 25%, but mostly with the season) |
| Purchase cost of products | +2% | 3% | assumption: suppliers' announcements |
| Cost of a paid session | +5% | 10% | assumption: rising cost of online advertising |
| Return rate (points) | 0 | 0.4 | **data** (months), caution |
| Delivery cost per parcel | 0% | 5% | assumption: carriers' contracts |
| Fixed costs | +3% | 1% | assumption: indexation of rent and wages |

Two parameters are **handled separately**: the **price**, which is a **decision** of the owner (we set it, we do not draw it), and the **elasticity**, drawn uniformly between 0.6 and 1.8 (a range that contains the default value 1.2 and expresses our ignorance).

> ⚠️ **Pitfall.** A "reasonable" distribution is not a "measured" distribution. In this table, **six rows out of nine** are assumptions. The result of the simulation inherits this: it is worth no more than its weakest assumptions. Write them in the report.

### 13.2.3 Next year's operating income, as a distribution

We simulate next year with a **price indexation of 3%** (the current policy). The code simply adjusts the means, then evaluates the model on 10,000 draws.

```python
P = dict(O.PARAMS_MC)                                            # then the means for next year:
P.update(traffic=(0.04, 0.06), order_size=(0.01, 0.021), footfall=(0.02, 0.04))
sims = O.draws(10000, seed=1, params=P)                          # 10,000 sets of parameters
res = O.income_fast(b, sims, price=0.03)                         # operating income for each set
```


![Distribution of next year's operating income over 10,000 draws, with the 10th percentile, the median, and the 90th percentile. The dashed red line marks the loss threshold.](figures/ch13-monte-carlo.png)

```text
median                     :    17,834 dollars
80% interval (10% to 90%)  :   -11,755 dollars to 49,067 dollars
mean                       :    18,213 dollars
probability of a loss      :     22.6%
standard deviation         :    23,926 dollars
```

The **median** operating income is **\$17,834**, but the **80% interval** runs from **−\$11,755 to \$49,067**: a span of \$60,000, more than three times the median. In the model, the probability of ending the year **with a loss** is **22.6%** (the share of draws below zero): a little more than one chance in five. These three figures (median, interval, probability of a loss) say much more than the "central" income of \$17,979 that a single calculation with the average values would have given: they show that next year's operating income is **fragile**. Section 13.2.6 will show where this fragility comes from: above all, the purchase cost.

> 💡 **Intuition.** The median of the simulation (\$17,834) is very close to the "central" calculation (\$17,979) because the model is almost linear around this point. When the model is strongly nonlinear (thresholds, stocks, saturation effects), the two diverge: this is one of the cases where the simulation really teaches you something that the central calculation does not say.

### 13.2.4 How many simulations?

Each simulation is a random draw: redoing the calculation with **another seed** gives slightly different figures. How many draws does it take for the uncertainty **of the simulation itself** to become negligible? We measure it: we repeat the calculation with 20 different seeds for five sizes, from 100 to 10,000 draws, and look at the spread (largest minus smallest) of the percentiles obtained.


![Median operating income as a function of the number of draws, for 20 different seeds. The more draws there are, the closer the medians get to the stable value (dashed line).](figures/ch13-convergence.png)

```text
 Draws  Median: spread ($)  10th percentile: spread ($)  90th percentile: spread ($)
   100                7912                        12702                        13641
   300                6330                        11579                         7113
  1000                3090                         4714                         5385
  3000                1489                         2865                         3351
 10000                1205                         1850                         1362
```

With **100 draws**, the median varies by more than \$7,000 from one seed to another: useless for a decision. With **10,000 draws**, the spread of the median is below \$1,300 (and that of the 10th and 90th percentiles below \$1,900): negligible next to the width of the 80% interval (\$60,000). For extreme percentiles (the worst 1%), you need many more. Two practical rules: **fix the seed** (so that the report is reproducible) and **check the stability** by redoing the calculation with another seed; if the figures behind the decision change, increase the number of draws.

> ⚠️ **Pitfall.** More draws do not make the future more certain. With a million draws, the 80% interval would still be about \$60,000 wide: only its bounds would be known more precisely. The number of draws reduces the error **of the calculation**; only better information about the parameters (a signed supplier contract, for example) narrows the interval.

### 13.2.5 When parameters move together

Draws in which each parameter varies **independently** are convenient, but wrong when the parameters are linked. A natural example: when we increase traffic by buying visits, the extra visitors are less qualified and **conversion falls**. The two parameters are **negatively correlated**. What is the effect on the risk? The simplest copula (the Gaussian one: we correlate the two normal draws) lets us test a correlation $\rho$ between traffic and conversion without changing their individual distributions.

```text
 Correlation  Std deviation ($)  10th percentile ($)  90th percentile ($)  P(loss) (%)
        -0.5              23018               -10987                47665         22.1
         0.0              23926               -11755                49067         22.6
         0.5              24816               -12644                50491         23.1
```

The effect exists but remains **modest**: the standard deviation of operating income goes from **\$23,018** (correlation −0.5) to **\$23,926** (independence), then **\$24,816** (correlation +0.5), about 4% more at each step. The reason is simple: here the result is dominated by the **purchase cost**, which is not linked to traffic. Remember the direction of the effect all the same: a **negative correlation** between two parameters that push the result the same way **reduces** the risk (one offsets the other), a positive correlation **increases** it. Ignoring the dependence therefore underestimates the risk when it is positive.

### 13.2.6 An honest reading, and back to the tornado

The simulation gives an impression of precision that we do not have. Three precautions.

> ⚠️ **Precaution 1: the model is not the shop.** The distribution is that of the **model's** results, under the model's assumptions. It does not contain what the model ignores: a website outage, a strike, a competitor moving in, a mild winter. An 80% interval from the simulation does not promise that the real result has 8 chances in 10 of falling inside it; take it as a **minimum** of uncertainty.


> ⚠️ **Precaution 2: do not decide on "22.6%".** Decide knowing that the probability depends on assumptions, two thirds of which are an analyst's estimates. With a standard deviation of 5% instead of 3% for the purchase cost, the probability of a loss goes up to 30.6%; with 1%, it drops to 11.6%. Redo the calculation and give the range.

> ⚠️ **Precaution 3: do not forget the levers.** A simulation of the uncertainties alone does not show what the owner **can do** (the price, advertising): that is the subject of section 13.3.

How does the simulation compare with the tornado? We can measure **what share of the variance of operating income** comes from each parameter, by regressing the (standardized) income on the (standardized) drawn parameters: since they are drawn independently, the square of each coefficient is its share.

```text
Purchase cost of products            66.4
Website traffic (sessions)            9.6
Items per order                       8.2
Website conversion rate               5.5
Footfall in the physical shop         5.3
Return rate (points)                  0.8
Fixed costs (rent, base staff...)     0.8
Cost of a paid session                0.5
Delivery cost per parcel              0.4
```

**The purchase cost explains two thirds of the uncertainty** (66.4%), far ahead of traffic (9.6%) and items per order (8.2%); returns, fixed costs, paid sessions, and delivery weigh less than 1% each. The total is about 97.5%: the rest comes mainly from the elasticity, which is not in this regression, and from what is not linear in the model. The tornado of section 13.1 (with realistic ranges) already gave almost the same hierarchy; the simulation **quantifies** it and confirms it with all the uncertainties at once. The two tools complement each other: the tornado is **easy to explain** (one parameter, one effect), the simulation is **closer to the real risk** (everything varies, sometimes together). The practical advice for the owner is the same: **securing the purchase cost** (a contract, a negotiated price) reduces the uncertainty more than acting on any other parameter in this table.

> ✅ **Key takeaways.** (1) Monte Carlo = draw the parameters, recompute the same model, read the distribution. (2) **Justify each distribution**: data or declared assumption. (3) Report the **median, the interval, and the probability of a loss**, not a single value. (4) **Fix the seed and check the stability**: 100 draws are not enough; here, 10,000 are. (5) **Dependence** between parameters changes the risk, in a direction that depends on the sign of the correlation. (6) The distribution is that of the **model**, not of the world: it is a minimum of uncertainty, and more draws do not shrink it.

> 📒 **Practice.** Workbook, chapter 13: applications 13.3 and 13.4, exercises 13.5 to 13.7.


## 13.3 Scenarios and decisions

Sensitivity says what matters, simulation says how far the result can go. The owner's question remains: **what should I do?** This section tells coherent futures (the scenarios), puts figures on the owner's what-ifs, compares options under uncertainty, looks for the **thresholds** at which we would change our minds, and ends with the page to hand over.

### 13.3.1 A scenario is a story, not a multiplication

A common mistake is to manufacture scenarios by multiplying the central result by 0.8 and by 1.2. That says nothing. A **scenario** is a **coherent story** about the future, translated into quantified assumptions **that go together**: a tightening market brings traffic down **and** the cost of advertising up **and** returns up, all at the same time. We use three of them, with the same model as in the previous sections and prices indexed by 3% in each.

| Assumption | Central: "growth continues" | Pessimistic: "a tightening market" | Optimistic: "the shop makes its mark" |
|---|---|---|---|
| Website traffic | +4% | −8% | +12% |
| Website conversion | unchanged | −6% | +4% |
| Items per order | +1% | −2% | +3% |
| Footfall in the physical shop | +2% | −8% | +5% |
| Purchase cost of products | +2% | +5% | unchanged |
| Cost of a paid session | +5% | +20% | unchanged |
| Return rate | unchanged | +1.5 points | −0.5 point |
| Fixed costs | +3% | +4% | +2% |

```python
scen = O.SCENARIOS  # three sets of parameters: central, pessimistic, optimistic
results = {name: O.income(b, detail=True, **p) for name, p in scen.items()}
```

```text
                           central  pessimistic  optimistic
Orders                       12793        11161       13724
Revenue before tax ($)     1134860       961002     1241183
Income before returns ($)    52547       -18278      100478
Net cost of returns ($)      34568        35009       35578
Income after returns ($)     17979       -53287       64901
position in the simulation (percentile): {'central': 50.2, 'pessimistic': 0.1, 'optimistic': 97.1}
```

The **central** scenario gives an operating income of **\$17,979**, the **pessimistic** one a loss of **\$53,287**, the **optimistic** one a profit of **\$64,901**. The gap between the pessimistic and the optimistic (\$118,000) is almost **fourteen times** the operating income of 2025.

The percentiles on the last line carry a lesson that is often forgotten: the pessimistic scenario sits at the **0.1th percentile** of the simulated distribution, the optimistic one at the **97th**. In other words, this "pessimistic" case is **far rarer** in the model than the worst year in ten: it brings together all the bad news **at the same time**. It is a **crisis scenario** (a stress test), not an "ordinary unfavorable case". It is useful for knowing whether the shop would survive it (the loss of \$53,000 is more than six years of operating income at today's level), but it must not be presented as "what can go wrong" in the usual sense. For that, read the 80% interval of the simulation instead. (Part of this rarity comes from our assumption of independence: if bad news tends to arrive together, the crisis is less rare than the simulation says.)

> 💡 **Intuition.** Scenarios and simulation do not answer the same question. The simulation says "among all the futures the model considers plausible, here is their distribution". The scenarios say "here are three stories we can tell, and what we would do in each". Use the simulation to **measure** the risk, the scenarios to **prepare** decisions and talk about them.

### 13.3.2 The owner's what-ifs

The owner asked precise questions. For each one, we start from the central scenario and **change only what changes**; the effect is the difference in operating income from the central scenario (\$17,979). Seven rows, two of which are variants.

```text
                                                         What if... Effect on income ($)
         5% price cut instead of the 3% indexation (elasticity 1.2)              -54,203
                              The same cut if the elasticity is 1.8              -46,475
    Advertising +20% per session, budget unchanged (fewer sessions)               -2,929
Advertising +20% per session, same number of sessions (budget +20%)              -12,981
                                                 Returns: +2 points              -10,843
    Loss of Carrier C (replacement cost +8%, fewer damaged parcels)               +3,563
                             One more week of promotion in February                 -929
```

We read three things here. **The price cut is the worst option**: even with an elasticity of 1.8 it costs \$46,475, and more than \$54,000 with the default value. **More expensive advertising hurts less than feared** if we accept **not to compensate**: \$2,929 with a constant budget (we lose sessions that convert poorly) against \$12,981 if we raise the budget to keep the same number of visits. **Returns are expensive**: two more points amount to \$10,843.

The last two rows deserve some detail, because they rest on **calculations drawn from the data**, not on the model.

**Carrier C.** It delivers 1,478 parcels (19.7% of deliveries), with 4.2% of parcels damaged against 1.0% for Carrier A. If we part ways with it, and if the replacements cost 8% more and damage no more parcels than Carrier A (two assumptions), the extra cost is **\$497**; but we avoid about **48 damaged parcels**, whose refunds cost **\$4,060**, under the (declared) assumption that each damaged parcel is refunded in full with no recovery of the purchase cost. All in all, losing this carrier is a **gain** of \$3,563. An apparent risk is therefore more of an opportunity, if the assumptions hold: they must be verified before acting.

**The longer promotion.** We first estimate the effect of a promotion on daily orders with a regression (with month, weekday, and year effects): **+19.4%** orders on promotion days, with a confidence interval from **+14.8% to +24.2%**. But a promotion does not only create orders: it **lowers the margin on those that would have taken place anyway**. Orders placed with the `SALE` code (55.5% of the orders during promotions) bring in **\$15.74** of margin before tax, against **\$32.54** without a code. For the 193 usual orders of that week, the promotion brings 19.4% more orders but destroys **\$929** of margin overall. The promotion would have to raise orders by **40.2%** (the tipping point) to break even; the confidence interval of the measured effect (14.8% to 24.2%) stays far below. A customer attracted by the promotion may come back: this future effect is **not** in the calculation, and it is precisely what the owner should discuss.

### 13.3.3 Comparing options under uncertainty

A decision compares **options**, not scenarios. Here are five: four pricing policies, and one combination with advertising. To compare them **fairly**, we evaluate them on **the same 10,000 draws** (these are called **common random numbers**): the differences then come from the options and not from the luck of the draw.

```python
options = O.OPTIONS  # price unchanged, +3%, +5%, −5%, +3% with advertising +20%
sim = {name: O.income_fast(b, sims, **opt) for name, opt in options.items()}     # same draws for all
```


![Distribution of next year's operating income for five options of pricing and advertising policy, on the same 10,000 draws. The box shows the quartiles, the whiskers the 10th and 90th percentiles, the red line the loss threshold.](figures/ch13-options.png)

```text
                                    Mean ($)  10th pct. ($)  P(loss) (%)  Gap ($)  Better (%)
Price unchanged                         -860         -30828         52.1   -19072         0.0
3% indexation                          18213         -11755         22.6        0         0.0
5% increase                            30190           -473         10.4    11977       100.0
5% cut                                -35965         -66985         92.8   -54178         0.0
3% indexation and +20% advertising      8782         -21649         36.7    -9431         0.0
```

*P(loss): probability of a loss. Gap: average difference from the 3% indexation. Better: share of the draws in which the option beats that indexation.*

The reading is clear on four points. **Not indexing prices** leaves the mean income at −\$860 with a **52.1% probability of a loss**: with rising costs, a frozen price means a loss in one draw out of two. **Indexing by 3%** gives \$18,213 on average and a **22.6%** risk of a loss. **Cutting by 5%** does worse than indexation in 100% of the draws: a mean income of −\$35,965, a **92.8%** risk of a loss. **Adding 20% more advertising** to the indexation cuts the mean income by half (−\$9,431 on average) and makes a loss more likely (36.7%): in 2025, an order won through paid sessions cost about \$75 in advertising, while one more website order brings in only about \$20 (the model counts neither these customers' later purchases nor any sales made in the other channels).

The **"5% increase"** option, for its part, beats indexation in **100%** of the draws, by almost \$12,000 on average, with a risk of a loss of only **10.4%**. Should prices go up by 5%? Not on this basis alone, and this is where an **honest reading** is needed: the model knows only one thing about the customers, that demand falls by 1.2% (between 0.6% and 1.8% in the draws) when the price rises by 1%. This assumption is **constant and has no memory**: it contains neither the loss of loyal customers, nor a competitor's reaction, nor the shop's price image. As long as the elasticity is below about **3.2**, the model will always say "raise prices": it is a mechanical consequence of the assumption, not knowledge about the customers. The right answer to the owner is: "the **direction** (indexing rather than freezing) is robust; the **size** (+5% rather than +3%) is something to **test** (for example with an A/B test on a few products)".

> 💡 **Intuition.** A model recommends what its assumptions allow. When an option **wins in 100% of the draws**, it is rarely a triumph of the model: it is a sign that one assumption (here, the elasticity) locks in the answer. So look for **the value of the assumption that would change the recommendation**: that is the tipping point, and that is what you put up for discussion.

A **regret table** is often added. For each scenario, we compare each option with the **best** option in that scenario; the difference is the regret of not having chosen the best. We then choose the option whose **largest regret** is the smallest (the "minimax regret" criterion).

```text
                                    central  pessimistic  optimistic  Largest regret
Price unchanged                       31007        26906       33237           33237
3% indexation                         11949        10371       12807           12807
5% increase                               0            0           0               0
5% cut                                66152        57384       70924           70924
3% indexation and +20% advertising    21415        21133       21314           21415
```

*Regret in dollars: gap from the best option in the scenario.*

The largest regret is smallest for the **5% increase** (zero regret: it wins in all three scenarios), then for the **3% indexation** (\$12,807 at most), the combination with advertising (\$21,415), the unchanged price (\$33,237), and the 5% cut (\$70,924). But all three scenarios keep the same elasticity of 1.2: even with this precaution, the ranking of the first two options depends on that value, and this is what the next section makes precise.

### 13.3.4 Tipping points

A **tipping point** is the value of a parameter at which the decision changes. It is often the most useful way to present a risk: instead of "the probability of a loss is 22.6%", we say "**the 2025 operating income disappears if the purchase cost goes up by 1.3%**". The calculation is a simple root search: we look for the value of the parameter at which the gap is zero.

```python
# rise that cancels the 2025 income
threshold_purchase = brentq(lambda x: R(purchase_cost=x), -0.05, 0.2)
```

```text
                                                                Threshold        Value
                       Rise in purchase cost that cancels the 2025 income       +1.31%
                  Price cut that cancels the 2025 income (elasticity 1.2)       -1.34%
                     Rise in the return rate that cancels the 2025 income +1.63 points
                       Elasticity from which a 5% cut stops being a loser         3.61
                    Elasticity from which +5% on prices stops beating +3%         3.22
Elasticity from which the 3% indexation stops beating the unchanged price         3.41
```

These six lines can be read without a formula. **The safety margin is thin**: the 2025 operating income would vanish with a rise of only **1.31%** in the purchase cost, a price cut of **1.34%**, or **1.63 more points** of returns. Suppliers are announcing increases: the owner now knows that a 2% rise **with no** price correction is enough to wipe out the income. And for the pricing policies, the threshold elasticities (**3.2** for +5% against +3%, **3.4** for indexation against the unchanged price, **3.6** for the 5% cut) all say the same thing: **as long as demand is not extremely sensitive to price, the increase beats the cut**. It is this value, not the probability of a loss, that should be discussed with the sales team.

### 13.3.5 Presenting to the owner

All this work must fit on **one page**. There are three levels of reading: the answer (one sentence), the evidence (a table), the caveats (a few lines).

```text
                                                                     Main assumptions Income ($)
Central                                     Price +3%, purchase cost +2%, traffic +4%     17,979
Pessimistic (crisis)  Traffic −8%, conversion −6%, purchase cost +5%, returns +1.5 pt    -53,287
Optimistic                      Traffic +12%, conversion +4%, purchase cost unchanged     64,901

Simulation (10,000 draws): median 17,834 dollars; 80% interval from -11,755 dollars to 49,067 dollars; probability of a loss 22.6%
```

> **Subject: what if... (next year's operating income).**
> 1. **The answer.** With prices indexed by 3%, next year's expected operating income is about **\$18,000**; under our assumptions, it can reasonably range from **−\$12,000 to +\$49,000** (80% of the simulated cases), with **a little more than one chance in five of losing money**.
> 2. **What matters most.** The purchase cost (two thirds of the uncertainty): a rise of **1.3%** not passed on to prices is enough to wipe out the 2025 operating income. Traffic and order size come next.
> 3. **Your questions.** *Cutting prices by 5%*: to be avoided; it would be justified only if a 1% cut brought in more than 3.6% extra orders. *More expensive advertising*: the effect is modest (−\$3,000) if the budget is not increased. *Returns*: two more points cost about \$11,000. *A longer promotion in February*: about −\$900 of margin per week, unless it attracts customers who come back.
> 4. **What I recommend.** Index prices rather than freeze them, **test** a larger increase on a few products (an A/B test) before extending it, and secure the purchase cost with the suppliers.
> 5. **Caveats.** The model is simple: it ignores customer loyalty, competition, and the unexpected. Six of the nine distributions in the simulation are estimates. The figures are orders of magnitude, not forecasts.

Four limits to keep in mind, and to write in the report: (1) the **model is small** (it assumes identical order values within a channel, a constant elasticity, simple costs); (2) the **assumptions that were not measured** weigh on the result as much as the measured ones; (3) the data cover only **one year** of sessions, which makes it impossible to measure a trend in traffic; (4) a **scenario is not a forecast**: it is a way of **preparing** a decision and talking about it.

> ✅ **Key takeaways.** (1) A scenario is a **coherent story**; three scenarios are worth more than ten multiplications. (2) A "pessimistic" scenario that brings together all the bad news is a **stress test**, not an ordinary unfavorable case. (3) Compare **options** on the same draws and look at the mean, the risk, and the **regret**. (4) When one option wins everywhere, look for **the assumption that locks it in** and its **tipping point**. (5) One page, one answer, the evidence, the caveats.

> 📒 **Practice.** Workbook, chapter 13: applications 13.5 and 13.6, exercises 13.8 to 13.10.


## Chapter 13 summary

You can now:

- **build a small income model** (sessions, conversion, order size, price, purchase cost, other costs, marketing, returns), **calibrate** it on one year of data, and **check** it against a figure it was not given (a 4.7% gap with the accounts, explained to within \$2 by the stock change);
- **read a tornado chart** and know that it ranks the parameters **for given ranges**: with realistic ranges, the purchase cost comes far ahead of traffic, conversion, and order size;
- **express sensitivity in dollars** (1% more on purchase cost: −\$6,478; 1% more on prices: +\$6,145; one more point of returns: −\$5,218), and handle a parameter that the data do not give, the **elasticity**, through a **threshold** (3.6 for the 5% price cut);
- **cross two parameters** (price × volume), and recognize three pitfalls: arbitrary ranges, assumed linearity, parameters assumed to be independent;
- **simulate** with Monte Carlo: choose and **justify** each distribution (data or declared assumption), report the median, the interval, and the probability of a loss, **fix the seed** and check the stability, measure the effect of a **dependence** between parameters;
- **build scenarios** as coherent stories, put figures on what-ifs (some drawn from the data: carrier, promotion), **compare options** on the same draws, read a **regret**, and find the **tipping points**;
- **present** it all on one page: an answer, the evidence, the caveats.

The following table sums up **what we measured** on the shop's simulated accounts (operating income after returns; example sales tax of 20%).

| Question | Measured result |
|----------------------------------------|--------------------------------|
| 2025 operating income according to the accounts, to the model before returns, after returns | \$39,879, \$41,769, **\$8,501** (returns are not in the simulated income statement) |
| Parameter that weighs most (ranges of the tornado) | price (−\$33,176 to +\$29,260 for ±5%), then purchase cost (±\$32,391) |
| Share of next year's variance due to the purchase cost | 66.4% |
| Next year with prices indexed by 3%: median, 80% interval, probability of a loss | \$17,834, from −\$11,755 to \$49,067, 22.6% |
| Stability of the median by number of draws (spread over 20 seeds) | \$7,912 (100 draws), \$1,205 (10,000 draws) |
| Three scenarios (central, pessimistic, optimistic) | \$17,979, −\$53,287, \$64,901 |
| 5% price cut (elasticity 1.2): effect compared with the indexation | −\$54,203; threshold elasticity 3.6 (compared with 2025 prices) |
| Advertising +20% per session: constant budget, sessions maintained | −\$2,929; −\$12,981 |
| One more week of promotion: margin | −\$929 (it would take +40.2% orders to offset it; the measured effect is +19.4%) |
| Rise in the purchase cost that cancels the 2025 operating income | +1.31% |

The thread running through the chapter fits in one sentence: **a model does not give an answer, it gives a conditional answer, and the analyst's job is to make the conditions visible, quantified, and open to discussion**. Three habits follow: **check** the model before varying it; **justify** each assumption (and say which ones are not measured); **look for the threshold** at which the decision would change, rather than hammering home a probability.

> ⚠️ **An honest reminder.** The model is small and the accounts are **simulated**. Six of the nine distributions in the simulation are an analyst's assumptions; the elasticity of demand was not measured; the simulated income statement does not contain the refunds, which the model adds. The figures illustrate a **method**, not a future.

> 📒 **Practice.** Workbook, chapter 13: applications 13.1 to 13.6 (building and checking the model, tornado and threshold elasticity, distributions of the simulation, stability and dependence between parameters, scenarios and what-ifs, options, regret, and thresholds) and exercises 13.1 to 13.10.

This supplementary chapter extends others in this volume: chapter 3 (regression) for estimating an elasticity from data, chapter 6 for choosing the result to look at, chapter 2 for **testing** a hypothesis before deciding (an A/B test on a few products). Chapter 9 (financial analysis) reads these same accounts from another angle: ratios, profitability, and the break-even point.


---

# Key Points

> "An analysis is not finished when you have a result, but when you know what it allows you to conclude."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (answer the question "do our promotions make us money?" from end to end) and a forty-question **self-assessment** are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: seven steps, from exploration to a recommendation backed by numbers, a variant on an email test, then forty questions with solutions.

## The key points, chapter by chapter

Each row sums up one chapter; the symbol ⊕ marks the supplementary chapters.

| Chapter | What you should take away |
|--------------|------------------------------------------------------|
| **1. Exploration** | Look before you model: each variable alone (distribution, skewness: **median** rather than mean), then in twos and threes (scatter plots, groups, crosstabs). **Simpson's paradox** exists in real data: compare within the same period. An **anomaly** is not the same thing as an **error** or an **event**; a global rule mistakes the season for an anomaly, a **local baseline** does not. ➕ A reusable checklist. |
| **2. Tests, A/B, correlation** | The **p-value** is neither the probability that the hypothesis is true nor the size of the effect; prefer the **confidence interval**. An A/B test is designed **beforehand**: random assignment, metric, duration; check the **sample ratio** first, and be wary of subgroups, multiple comparisons, and early stopping (27% false positives if you look every day). A correlation is not a cause: the season explains most of the one between advertising and orders. ➕ **Power**: detecting an effect of 0.4 points takes tens of thousands of people. |
| **3. Regression** | "All else being equal": multiple regression **separates** the effects that a raw comparison confuses; the logarithm gives effects in **percent**. Diagnose (residuals, autocorrelation, collinearity) and tell **explaining** from **predicting**. For a non-specialist, a coefficient becomes one sentence with its interval, never a "cause". ➕ Logistic regression: **odds ratios**, a decision threshold that depends on the costs. |
| **4. Segmentation and cohorts** | A segment is useful if you act **differently** on it; start with business rules, which are readable and stable; k-means needs standardized variables and has to be validated (stability, behavior). Read a **cohort** at **equal age**; observation is **right-censored**, and small counts mislead. ➕ RFM, customer lifetime value (a range, not a number), churn, funnels. |
| **5. Time series** | Trend, **season**, residual; compare with the **same month last year**; seasonal indexes can be calculated by hand. Judge a forecast **out of sample** against the **seasonal naive baseline**, with an interval, and remember that there is a floor of randomness that no model gets below. ➕ Regression with dummy variables, seasonal ARIMA, scenarios, stock and staffing. |
| **6. KPIs** | A good KPI informs **one decision**, has a **written definition**, and is calculated **only once**. The **metric tree** (sessions × conversion × order value) locates a gap. A target needs a baseline; **noise or signal?** is judged by variability (control charts). A KPI that becomes a target gets distorted (**Goodhart's law**). |
| **➕ 7. Variances and causes** | Budget versus actual: break the variance down into **volume, price, mix** (the effects add up to the variance); work back to the causes with **testable hypotheses**, and write "likely cause" when you have not proved it. |
| **➕ 8. Pareto, ABC, benchmarking** | The 80/20 rule is an order of magnitude (here, 51%); ABC analysis helps you manage each class differently; a gap with the industry is first of all a **question of definition**. |
| **➕ 9. Financial analysis** | Income statement and balance sheet (consistent with the database), ratios, **break-even point**: each extra dollar of revenue brings in only a fraction of a dollar of operating income. |
| **➕ 10. Marketing and web** | Conversion by **source** (the mix changes the overall conversion), **CAC**, **ROAS**, and margin: a ROAS below the break-even level loses money; a web analytics tool sees only part of the orders (consent). |
| **➕ 11. Operations** | Lead times and delays by **percentile** and by carrier, safety stock and reorder point, supplier **reliability** with intervals. |
| **➕ 12. HR** | Turnover and absenteeism with wide intervals, **raw and adjusted pay gap** handled with care, predicting departures and **not monitoring** individuals. |
| **➕ 13. Sensitivity and scenarios** | A simple calibrated model, a **tornado chart**, a **Monte Carlo** simulation (median, interval, probability of a loss), **scenarios**, and a **tipping point**: you compare options under uncertainty. |
| **Project (workbook)** | Rephrase ("making money" is not "selling more") → explore → regression with controls (+19% orders) → **margin** counterfactual (a loss) → uncertainty → **tipping point** (+36% needed) → measurement plan → recommendation and limits. |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **The question before the method.** "Making money" is not "selling more": rephrase it as a testable question before you calculate anything.
> 2. **Like with like.** Season, day, trend, channel: almost every error comes from comparing things that are not comparable.
> 3. **A number without an interval is a number without humility.** Write an estimate with its uncertainty; a test that is not significant does not prove that there is no effect.
> 4. **The counterfactual cannot be observed.** When you cannot experiment, you estimate it and you say so; when you can, you experiment.
> 5. **A metric is defined, calculated once, and read with its noise.** Without a definition, two people give two numbers; without the noise, you react to chance.
> 6. **Deciding also means knowing the threshold.** The tipping point, the pessimistic scenario, and the probability of a loss serve a decision better than an average does.

## What now?

You can now **explore, test, model, segment, forecast, measure, and simulate**, and above all say **what can be concluded**. **Volume IV** is devoted to **visualization and communication**: choosing a chart, building a dashboard, telling the story of an analysis, and presenting it. To practice until then, redo the project with the summer sales only, or with Black Friday.

> ✅ **Key takeaways, quite simply.** A good analyst does not deliver a result: they deliver a **conditional answer** ("here is what the data show, here is the uncertainty, here is what it would take to settle the question").
