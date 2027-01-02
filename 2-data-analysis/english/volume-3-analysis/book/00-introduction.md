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
