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
