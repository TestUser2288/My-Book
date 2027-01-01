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
