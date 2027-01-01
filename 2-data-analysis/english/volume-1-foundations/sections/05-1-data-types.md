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

```python hide
fig, ax = plt.subplots(figsize=(6.2, 3.3))
p = s.value_counts(normalize=True).sort_index() * 100
ax.bar(p.index, p.values, color=[RED, ORANGE, MUTED, AQUA, BLUE], width=0.7)
for k, v in p.items():
    ax.text(k, v + 0.7, f"{v:.1f}%", ha="center", fontsize=9, color=INK2, bbox=dict(fc="#fcfcfb", ec="none", pad=0.8))
ax.axvline(s.mean(), color=VIOLET, lw=1.4, ls="--"); ax.text(s.mean() - 0.05, p.max() * 1.27, f"mean {s.mean():.2f}", color=VIOLET, fontsize=8.5, ha="right")
ax.axvline(s.median(), color=INK2, lw=1.2, ls=":"); ax.text(s.median() + 0.05, p.max() * 1.27, f"median {s.median():.0f}", color=INK2, fontsize=8.5, ha="left")
ax.set_xlabel("overall satisfaction (1 = very dissatisfied, 5 = very satisfied)"); ax.set_ylabel("share of responses (%)"); ax.set_ylim(0, p.max() * 1.38); ax.grid(axis="x", visible=False)
fig.tight_layout(); fig.savefig("figures/ch05-likert.png", dpi=200, bbox_inches="tight"); plt.close(fig)
kelvin = (20 + 273.15) / (10 + 273.15)
print("NUM kelvin_ratio", round(kelvin, 4)); print("NUM mean_id", round(float(cust["customer_id"].mean()), 2))
A = np.array([3] * 10); B = np.array([1] * 4 + [4] * 6); B2 = np.where(B == 4, 10, B)
assert A.mean() == 3 and np.median(A) == 3 and np.median(B) == 4
print("NUM mean_B", round(float(B.mean()), 4)); print("NUM mean_B2", round(float(B2.mean()), 4))
for k in range(1, 6):
    print(f"NUM p_sat{k}", round(float((s == k).mean()), 4))
print("NUM med_sat", float(s.median())); print("NUM top2", round(float((s >= 4).mean()), 4))
```
<!--output-->
```text
NUM kelvin_ratio 1.0353
NUM mean_id 3000.5
NUM mean_B 2.8
NUM mean_B2 6.4
NUM p_sat1 0.0282
NUM p_sat2 0.142
NUM p_sat3 0.2777
NUM p_sat4 0.2672
NUM p_sat5 0.285
NUM med_sat 4.0
NUM top2 0.5522
```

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

```python hide
fig, ax = plt.subplots(figsize=(8.2, 2.7)); ax.axis("off"); ax.set_xlim(0, 10.6); ax.set_ylim(0, 3.2)
boxes = [(0.1, "customers", "1 row = 1 customer", f"{len(cust):,} rows", BLUE), (3.75, "orders", "1 row = 1 order", f"{len(orders):,} rows", AQUA),
         (7.4, "order lines", "1 row = 1 product ordered", f"{len(lines):,} rows", ORANGE)]
for x, name, g, n, col in boxes:
    ax.add_patch(plt.Rectangle((x, 0.8), 3.1, 1.7, fc="white", ec=col, lw=2))
    ax.text(x + 1.55, 2.15, name, ha="center", fontsize=10, weight="bold", color=col); ax.text(x + 1.55, 1.65, g, ha="center", fontsize=8.2, color=INK2); ax.text(x + 1.55, 1.2, n, ha="center", fontsize=8.2, color=MUTED)
for x1, x2 in [(3.25, 3.7), (6.9, 7.35)]:
    ax.annotate("", xy=(x2, 1.65), xytext=(x1, 1.65), arrowprops=dict(arrowstyle="->", color=INK2, lw=1.4))
ax.text(3.475, 1.85, "1→n", ha="center", fontsize=8, color=INK2); ax.text(7.125, 1.85, "1→n", ha="center", fontsize=8, color=INK2)
ax.text(5.3, 0.3, "the finer the grain, the more rows: a customer has several orders, an order has several lines", ha="center", fontsize=8.5, color=INK2)
fig.savefig("figures/ch05-grain.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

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

```python hide
print("NUM code_read", int(d1["code"].iloc[0]))
print("NUM pc_promo_na", round(float(orders["promo_code"].isna().mean()), 4))
outside = survey["channel"] != "Shop"
print("NUM pc_advice_outside", round(float(survey.loc[outside, "advice_satisfaction"].isna().mean()), 4)); print("NUM pc_advice_shop", round(float(survey.loc[~outside, "advice_satisfaction"].isna().mean()), 4))
print("NUM pc_anon", round(float(survey["customer_id"].isna().mean()), 4))
print("NUM line_amount", round(float(m["amount"].mean()), 4)); print("NUM order_value", round(float(m.groupby("order_id")["amount"].sum().mean()), 4))
```
<!--output-->
```text
NUM code_read 1200
NUM pc_promo_na 0.8422
NUM pc_advice_outside 1.0
NUM pc_advice_shop 0.0
NUM pc_anon 0.2035
NUM line_amount 43.5392
NUM order_value 100.3753
```
