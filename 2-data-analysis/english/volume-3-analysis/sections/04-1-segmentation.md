## 4.1 Customer and portfolio segmentation

To segment is to give up the average in order to talk to groups. This section shows two ways of forming groups, with **rules** and then with **k-means**, takes the algorithm apart on six customers, teaches you to choose the number of segments and to name them, and above all to **check** that they are good for something. It relies on the 4,806 customers who have ordered at least once.

```python hide
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_ch04 as O
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, adjusted_rand_score
T = O.load()
customers, orders, lines, sessions = T["customers"], T["orders"], T["lines"], T["sessions"]
g = O.customer_table(orders, lines)
```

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

```python hide
assert [int(x) for x in t.loc[["Regular", "Occasional", "New", "Inactive", "Never ordered"], "customers"]] == [1726, 1813, 634, 931, 896]
assert round(t.loc["Regular", "revenue_share"], 1) == 73.9
assert int(((b["segment"] == "New") & (b["n12"] == 0)).sum()) == 298
```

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

```python hide
pts = pd.DataFrame({"orders": [1, 2, 2, 9, 10, 12], "order_value": [60, 80, 70, 95, 110, 100]}, index=list("ABCDEF"))
m, sd = pts.mean(), pts.std(ddof=0)
z = (pts - m) / sd
assert (round(m["orders"], 2), round(m["order_value"], 2), round(sd["orders"], 2), round(sd["order_value"], 2)) == (6.0, 85.83, 4.43, 17.42)
assert np.allclose(z.values, [[-1.13, -1.48], [-0.9, -0.33], [-0.9, -0.91], [0.68, 0.53], [0.9, 1.39], [1.35, 0.81]], atol=0.006)
dA = np.sqrt(((z.values - z.values[0]) ** 2).sum(1)); dF = np.sqrt(((z.values - z.values[5]) ** 2).sum(1))
assert np.allclose(dA, [0.0, 1.17, 0.62, 2.7, 3.52, 3.38], atol=0.0051) and np.allclose(dF, [3.38, 2.53, 2.84, 0.73, 0.73, 0.0], atol=0.0051)   # table rounded to two decimals
lab = (dF < dA).astype(int)
assert lab.tolist() == [0, 0, 0, 1, 1, 1]
c1, c2 = z.values[lab == 0].mean(0), z.values[lab == 1].mean(0)
assert np.allclose(c1, [-0.98, -0.91], atol=0.015) and np.allclose(c2, [0.98, 0.91], atol=0.015)
lab2 = (np.linalg.norm(z.values - c2, axis=1) < np.linalg.norm(z.values - c1, axis=1)).astype(int)
assert lab2.tolist() == lab.tolist()
inertia = ((z.values[lab == 0] - c1) ** 2).sum() + ((z.values[lab == 1] - c2) ** 2).sum()
assert 1.25 < inertia < 1.35, inertia
```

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

```python hide-code
Xr = pd.DataFrame({"n": g["n"], "order_value": g["order_value"], "recency": g["recency"], "website": g["website"], "promo": g["promo"]})
kr = KMeans(4, n_init=10, random_state=0).fit(Xr.values)
print("segment sizes without transformation or standardization:", sorted(int(x) for x in np.bincount(kr.labels_)), "| agreement with the standardized version:", round(adjusted_rand_score(km.labels_, kr.labels_), 2))
assert sorted(int(x) for x in np.bincount(kr.labels_)) == [378, 641, 968, 2819] and round(adjusted_rand_score(km.labels_, kr.labels_), 2) == 0.35
```
<!--output-->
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

```python hide
ine = [KMeans(k, n_init=10, random_state=0).fit(Z).inertia_ for k in range(2, 9)]
O.fig_elbow(ine, [sil[k] for k in range(2, 9)], list(range(2, 9)))
assert max(sil, key=sil.get) == 4
```
<!--output-->
```text
figure: ch04-elbow-silhouette.png
```

![Inertia and average silhouette against the number of segments: the silhouette peaks at four segments, but does not exceed 0.28.](figures/ch04-elbow-silhouette.png)

The maximum is at **k = 4**, with a silhouette of 0.276. Remember the order of magnitude more than the maximum: a silhouette above 0.5 is usually read as a clear structure, between 0.25 and 0.5 as a **weak** one, and below that as no structure at all. So our customer base does not form separate islands: it is a **continuous cloud** that the algorithm cuts into four useful pieces. This does not invalidate the segmentation, but it changes what you can say about it: the boundaries are convenient conventions, not facts.

> 💡 **Intuition.** Segmenting a continuous cloud is like dividing a country into regions: the borders are drawn to make management easier, not because people suddenly change from one side to the other. That is good enough for managing, as long as you remember it.

### 4.1.6 Reading and naming the segments

A segment exists for the owner only once it has a **name** and a **profile**. You read it in two ways: a table in natural units, and a heat map of the gaps from the overall mean (in standard deviations), which shows at a glance what sets each group apart.

```python hide-code
prof = g.groupby("segment").agg(customers=("n", "size"), orders=("n", "mean"), order_value=("order_value", "mean"), median_recency=("recency", "median"),
                                website=("website", "mean"), promo=("promo", "mean"), revenue=("revenue", "sum"))
prof["revenue_%"] = prof["revenue"] / prof["revenue"].sum() * 100
ranking = ["Steady buyers", "Deal hunters", "Dormant (Website)", "Dormant (Shop)"]
print(prof.loc[ranking].drop(columns="revenue").round(2).to_string())
assert int(prof.loc["Steady buyers", "customers"]) == 2295 and round(prof.loc["Steady buyers", "revenue_%"], 1) == 81.6
```
<!--output-->
```text
                   customers  orders  order_value  median_recency  website  promo  revenue_%
segment                                                                                     
Steady buyers           2295   12.84       101.85            29.0     0.42   0.16      81.62
Deal hunters             392    2.28        85.18           225.5     0.45   0.76       2.08
Dormant (Website)       1053    2.96        96.51           220.0     0.76   0.06       8.19
Dormant (Shop)          1066    2.75       105.59           290.0     0.10   0.06       8.11
```

```python hide
zs = pd.DataFrame(Z, index=X.index, columns=["Orders", "Order value", "Recency", "Website share", "Promo share"]).assign(segment=g["segment"]).groupby("segment").mean().loc[ranking]
O.fig_profiles(zs, g["segment"].value_counts().to_dict())
```
<!--output-->
```text
figure: ch04-segment-profiles.png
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

```python hide-code
aris = []
for s in range(1, 6):
    idx = np.random.default_rng(s).choice(len(Z), len(Z), replace=True)
    k2 = KMeans(4, n_init=10, random_state=s).fit(Z[idx])
    aris.append(adjusted_rand_score(km.labels_, k2.predict(Z)))
print("agreement with the reference segmentation over five resamplings:", [round(a, 2) for a in aris])
assert round(min(aris), 2) == 0.91 and round(max(aris), 2) == 0.99
```
<!--output-->
```text
agreement with the reference segmentation over five resamplings: [0.91, 0.99, 0.96, 0.94, 0.93]
```

The agreement goes from 0.91 to 0.99: the groups depend little on the sample, which is reassuring. (Stable does not mean natural: a continuous cloud, too, can be cut the same way every time.)

**Predictive power.** A useful segment predicts **something you did not use to build it**. We go back to June 30, 2025: we build the segments with only the data known on that date, then look at what the customers do in the **second half of the year**. Do the segments tell future behaviors apart?

```python hide
t0 = pd.Timestamp("2025-06-30")
c0 = orders[orders["order_date"] <= t0]
g0 = O.customer_table(c0, lines[lines["order_id"].isin(c0["order_id"])], t0)
Z0 = StandardScaler().fit_transform(O.kmeans_variables(g0))
g0["segment"] = O.name_segments(g0, KMeans(4, n_init=10, random_state=0).fit(Z0).labels_)
h2 = orders[orders["order_date"] > t0].groupby("customer_id").agg(n2=("order_id", "size"), rev2=("revenue", "sum"))
g0 = g0.join(h2)
g0[["n2", "rev2"]] = g0[["n2", "rev2"]].fillna(0)
```

```python hide-code
val = g0.groupby("segment").agg(size=("n", "size"), bought=("n2", lambda s: (s > 0).mean() * 100), rev2=("rev2", "mean")).loc[ranking]
val.attrs["overall"] = (g0["n2"] > 0).mean() * 100
print(val.round(1).to_string())
print("overall:", len(g0), "customers,", round(val.attrs["overall"], 1), "% ordered,", round(g0["rev2"].mean(), 1), "dollars per customer")
assert [int(x) for x in val["size"]] == [2018, 431, 896, 1064] and round(val.loc["Steady buyers", "bought"], 1) == 83.3
```
<!--output-->
```text
                   size  bought   rev2
segment                               
Steady buyers      2018    83.3  253.0
Deal hunters        431    49.2   91.4
Dormant (Website)   896    45.0   73.8
Dormant (Shop)     1064    43.5   76.6
overall: 4409 customers, 62.6 % ordered, 158.2 dollars per customer
```

```python hide
O.fig_validation(val)
```
<!--output-->
```text
figure: ch04-segment-validation.png
```

![Share of customers who ordered in the second half of 2025, by segment built on June 30.](figures/ch04-segment-validation.png)

The segments do **predict**: 83% of the steady buyers order in the second half of the year and spend \$253 on average, against 44 to 49% and \$74 to \$91 for the other three groups; the overall average (63% and \$158) hides this gap. Note what the test **does not say**: the last three segments can hardly be told apart on this criterion (44% to 49%). If the owner wanted to treat them differently, the difference between them would have to show on *another* measure, for example sensitivity to promotions. Exercise 4.4 of the workbook runs exactly this test for the "deal hunters": in the second half of the year, **15.9%** of their orders use a promo code, against 12.5 to 14.1% for the other three segments, a gap that chance is enough to explain. Their label, based in June on an average of 74% of orders with a code, but on only two or three orders in all, was largely a **small-numbers effect**: the name promised more than the data deliver. The built-in truth confirms it: in these data, no customer has a particular taste for codes, which depend on sale days, on a recent sign-up, and on the loyalty card.

> ⚠️ **Pitfall: segments move.** A segmentation describes customers on **one date**. Between June 30 and December 31, **22.5%** of the customers present on both dates change segment (77.5% stay in theirs). Redoing the segmentation at regular intervals, with the same variables and the same naming rules, is a routine task; comparing it with the previous one turns it into a monitoring tool (who becomes a steady buyer? who stops being one?).

```python hide
com = g0.index.intersection(g.index)
ct = pd.crosstab(g0.loc[com, "segment"], g.loc[com, "segment"])
stay = np.trace(ct.reindex(index=ct.columns, columns=ct.columns).fillna(0).values) / ct.values.sum() * 100
assert round(stay, 1) == 77.5
```

### 4.1.8 The pitfalls of segmentation

Four mistakes come up almost every time.

1. **Segmenting on what you then want to compare.** If you build the segments with revenue, it is obvious that they will differ in revenue: the reasoning is circular. The variables of the segmentation describe behavior; the validation criterion must come from **outside** (here, ordering in the following half-year).
2. **Too many segments.** With eight segments, the silhouette falls to 0.206: you are cutting up noise. A segment you can neither name nor treat differently has no reason to exist. The useful number is often that of the **distinct actions** at your disposal.
3. **Forgetting to standardize** (section 4.1.4): the algorithm then groups only on the variable with the largest units.
4. **Taking segments for causes.** Deal hunters buy with codes; this does not prove that the promotion makes them buy more than they would without it. A segment describes, it does not explain (see section 1.4 of Volume I and section 2.3 for the difference between correlation and causation, and chapter 3 for the tools that isolate an effect).

> ✅ **Key takeaways.** A segmentation is a **decision tool**, not a discovery. Start with readable rules; if you use k-means, transform and standardize the variables, choose k with the elbow **and** the silhouette **and** your capacity to act, give each segment a name that suggests the action, then **put the segments to the test** (stability, prediction of an outside criterion) and redo them regularly.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.3, exercises 4.1 to 4.4.
