# Chapter 4: Segmentation and Cohort Analysis — exercises and applications

> 🧭 This workbook chapter goes with chapter 4 of the book. The **applications** are small guided studies on the shop's customers: each one states a goal, moves forward in short steps (at most twenty-five lines per block), and ends with a reading and an invitation to go further. The **exercises** go from ⭐ (direct application) to ⭐⭐⭐ (to think about); each one points to the section of the book that sheds light on it. The **solutions** show a calculation by hand when it is short, then the code. The data are **simulated**.

A single cell loads the libraries and the tables; the other cells depend on it.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_ch04 as O          # the book's functions, gathered (see build/tools_ch04.py)
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, adjusted_rand_score
T = O.load()
customers, orders, lines = T["customers"], T["orders"], T["lines"]
products, sessions = T["products"], T["sessions"]
g = O.customer_table(orders, lines)     # one row per customer who has ordered (4,806), as of 2025-12-31
print(len(customers), "customers |", len(g), "have ordered |",
      len(orders), "orders |", len(sessions), "sessions")
```
<!--output-->
```text
6000 customers | 4806 have ordered | 36395 orders | 127022 sessions
```

## Applications

### Application 4.1 — Segments by channel and loyalty card (section 4.1)

**Goal.** Build rule-based segments from the main channel and the loyalty card, then compare their revenue per customer, without concluding too fast.

**Step 1: the main channel.** A customer is "Website" if at least 70% of their orders go through the website, "Shop" if at most 30% do, and "Split" otherwise.

```python
g["main_channel"] = np.select([g["website"] >= 0.7, g["website"] <= 0.3], ["Website", "Shop"], "Split")
g["loyalty_card"] = g.index.map(customers.set_index("customer_id")["loyalty_card"])
print(g["main_channel"].value_counts().to_dict())
```
<!--output-->
```text
{'Split': 2603, 'Shop': 1499, 'Website': 704}
```

**Step 2: compare.** The average revenue per customer and the number of customers, by main channel and card.

```python
t = g.groupby(["main_channel", "loyalty_card"]).agg(
    customers=("n", "size"), orders=("n", "mean"), revenue=("revenue", "mean"))
print(t.round(1))
```
<!--output-->
```text
                           customers  orders  revenue
main_channel loyalty_card                            
Shop         0                   969     5.0    510.9
             1                   530     4.9    487.7
Split        0                  1676    10.3   1029.6
             1                   927    10.5   1050.3
Website      0                   462     2.9    280.8
             1                   242     3.0    292.0
```

**Your turn.** Does the loyalty card go along with more orders? Can you say that the card **makes** customers order? (Hint: the card is offered to customers who are not chosen at random.)

### Application 4.2 — Choosing k, one step further (section 4.1)

**Goal.** Compare several numbers of segments not only on the silhouette, but also on the **size of the smallest segment** and the **agreement** between neighboring solutions.

```python
X = O.kmeans_variables(g)
Z = StandardScaler().fit_transform(X)
sol = {k: KMeans(k, n_init=10, random_state=0).fit(Z) for k in range(3, 7)}
for k, m in sol.items():
    print(k, "| silhouette", round(silhouette_score(Z, m.labels_, sample_size=3000, random_state=0), 3),
          "| smallest segment:", int(np.bincount(m.labels_).min()))
```
<!--output-->
```text
3 | silhouette 0.264 | smallest segment: 1189
4 | silhouette 0.276 | smallest segment: 392
5 | silhouette 0.213 | smallest segment: 343
6 | silhouette 0.224 | smallest segment: 318
```

```python
print("agreement k=4 / k=5:", round(adjusted_rand_score(sol[4].labels_, sol[5].labels_), 2),
      "| k=4 / k=3:", round(adjusted_rand_score(sol[4].labels_, sol[3].labels_), 2))
```
<!--output-->
```text
agreement k=4 / k=5: 0.5 | k=4 / k=3: 0.82
```

**Your turn.** Which k would you choose if the owner can carry out only three distinct actions? What do you gain, and what do you lose, with k = 3?

### Application 4.3 — Rules versus k-means: which predicts better? (section 4.1)

**Goal.** Go back to June 30, 2025 and compare the **predictive power** of the rule-based segments (regular, occasional, inactive) and of the k-means segments for orders in the second half of the year.

**Step 1: the two segmentations on June 30.**

```python
t0 = pd.Timestamp("2025-06-30")
c0 = orders[orders["order_date"] <= t0]
g0 = O.customer_table(c0, lines[lines["order_id"].isin(c0["order_id"])], t0)
Z0 = StandardScaler().fit_transform(O.kmeans_variables(g0))
g0["k4"] = O.name_segments(g0, KMeans(4, n_init=10, random_state=0).fit(Z0).labels_)
n12 = c0[c0["order_date"] > t0 - pd.Timedelta(days=365)].groupby("customer_id").size()
g0["n12"] = n12.reindex(g0.index).fillna(0)
g0["rule"] = np.select([g0["n12"] >= 3, g0["n12"] >= 1], ["Regular", "Occasional"], "Inactive")
```

**Step 2: orders in the following half-year.**

```python
h2 = set(orders.loc[orders["order_date"] > t0, "customer_id"])
g0["bought_h2"] = g0.index.isin(h2).astype(int)
for col in ["rule", "k4"]:
    print(g0.groupby(col)["bought_h2"].agg(["size", "mean"]).round(3), "\n")
```
<!--output-->
```text
            size   mean
rule                   
Inactive     763  0.362
Occasional  1897  0.521
Regular     1749  0.854 

                   size   mean
k4                            
Deal hunters        431  0.492
Dormant (Shop)     1064  0.435
Dormant (Website)   896  0.450
Steady buyers      2018  0.833 
```

**Your turn.** Which segmentation best separates the customers who order again from those who do not? Measure this by the **difference between the best and the worst segment**.

### Application 4.4 — Monthly versus quarterly cohorts (section 4.2)

**Goal.** See the noise of a monthly matrix, and reduce it by grouping.

```python
sizes_m, rates_m, _ = O.cohort_matrix(customers, orders, freq="M")
sizes_q, rates_q, _ = O.cohort_matrix(customers, orders, freq="Q")
print("size of the monthly cohorts:", int(sizes_m.min()), "to", int(sizes_m.max()),
      "| quarterly:", int(sizes_q.min()), "to", int(sizes_q.max()))
```
<!--output-->
```text
size of the monthly cohorts: 42 to 66 | quarterly: 147 to 188
```

```python
age1m = rates_m[1].dropna() * 100
age1q = rates_q[1].dropna() * 100
print("activity rate at age 1: monthly, from", round(age1m.min()), "% to", round(age1m.max()),
      "% | quarterly, from", round(age1q.min()), "% to", round(age1q.max()), "%")
print("standard deviation between cohorts: monthly", round(age1m.std(), 1),
      "| quarterly", round(age1q.std(), 1))
```
<!--output-->
```text
activity rate at age 1: monthly, from 5 % to 33 % | quarterly, from 30 % to 41 %
standard deviation between cohorts: monthly 7.2 | quarterly 3.6
```

**Your turn.** The monthly cohorts vary much more than the quarterly ones: is it a real difference in behavior? Compute the standard deviation expected **from pure chance** for a proportion: that of a monthly cohort at age 1 (about 16%, 57 customers), then that of a quarterly cohort (about 36%, 170 customers). Do the variations observed exceed this noise?

### Application 4.5 — Revenue per customer and concentration (section 4.2)

**Goal.** Measure the revenue per customer of the yearly cohorts, and look at the **median** next to the mean.

```python
new = customers[customers["signup_date"] >= "2023-01-01"].set_index("customer_id")
c = orders[orders["customer_id"].isin(new.index)].copy()
c["age_d"] = (c["order_date"] - c["customer_id"].map(new["signup_date"])).dt.days
rev12 = c[c["age_d"] < 365].groupby("customer_id")["revenue"].sum()
base = new[new["signup_date"] <= "2024-12-31"].copy()           # observed for at least 12 months
base["rev12"] = rev12.reindex(base.index).fillna(0.0)
base["year"] = base["signup_date"].dt.year
print(base.groupby("year")["rev12"].agg(["size", "mean", "median"]).round(1))
```
<!--output-->
```text
      size   mean  median
year                     
2023   700  252.0   129.9
2024   666  240.2   125.9
```

```python
srt = base["rev12"].sort_values(ascending=False)
print("revenue share of the top 10%:", round(srt.head(int(0.1 * len(srt))).sum() / srt.sum() * 100, 1),
      "% | customers at zero:", round((base["rev12"] == 0).mean() * 100, 1), "%")
```
<!--output-->
```text
revenue share of the top 10%: 40.3 % | customers at zero: 31.3 %
```

**Your turn.** Is the 12-month average a good summary of the "typical" customer? What would you say to the owner if she wanted to set an acquisition budget from this average?

### Application 4.6 — RFM: the trap of ties (section 4.3)

**Goal.** See why frequency is sorted by **rank**, and look at the customers at risk.

```python
print("customers who ordered only once:", round((g["n"] == 1).mean() * 100, 1), "%")
raw = pd.qcut(g["n"], 5, duplicates="drop")
print("quintiles on the raw values:", raw.value_counts().sort_index().tolist())
rank = pd.qcut(g["n"].rank(method="first"), 5, labels=False)
print("quintiles on the ranks     :", pd.Series(rank).value_counts().sort_index().tolist())
```
<!--output-->
```text
customers who ordered only once: 17.3 %
quintiles on the raw values: [1410, 881, 596, 1035, 884]
quintiles on the ranks     : [962, 961, 961, 961, 961]
```

```python
s = O.rfm(g)
at_risk = g[(s["R"] <= 2) & (s["F"] >= 4)]
print("customers at risk (R ≤ 2, F ≥ 4):", len(at_risk), 
      "| their total revenue:", round(at_risk["revenue"].sum()),
      "dollars, or", round(at_risk["revenue"].sum() / g["revenue"].sum() * 100, 1), "% of the total")
top = at_risk.sort_values("revenue", ascending=False).head(5)
print(top[["n", "revenue", "recency"]].round(0).astype(int))
```
<!--output-->
```text
customers at risk (R ≤ 2, F ≥ 4): 257 | their total revenue: 268151 dollars, or 7.3 % of the total
              n  revenue  recency
customer_id                      
4154         35     4162      181
12           32     3131      156
798          22     2690      164
3900         24     2519      147
2377         14     2494      418
```

**Your turn.** Which of the customers at risk would you call first? What information is missing to decide?

### Application 4.7 — Customer lifetime value by segment (section 4.3)

**Goal.** Apply the customer lifetime value formula to the k-means segments, with a made-up discount rate of 8%. A trap to avoid: the segments must be built **before** the period over which you measure retention. Segmented with the data of 2025, the "steady buyers" would have a 2024-2025 retention close to 100% by construction (they are steady buyers *because* their last order is recent): the reasoning would be circular.

**Step 1: segments on December 31, 2024.**

```python
t1 = pd.Timestamp("2024-12-31")
c1 = orders[orders["order_date"] <= t1]
g1 = O.customer_table(c1, lines[lines["order_id"].isin(c1["order_id"])], t1)
Z1 = StandardScaler().fit_transform(O.kmeans_variables(g1))
g1["segment"] = O.name_segments(g1, KMeans(4, n_init=10, random_state=0).fit(Z1).labels_)
x = (lines.merge(orders[["order_id", "order_date", "customer_id"]], on="order_id")
     .merge(products[["product_id", "purchase_cost"]], on="product_id"))
x["margin"] = x["amount"] / 1.2 - x["quantity"] * x["purchase_cost"]
x["year"] = x["order_date"].dt.year
m25 = x[x["year"] == 2025].groupby("customer_id")["margin"].sum()
a24 = set(x.loc[x["year"] == 2024, "customer_id"]); a25 = set(x.loc[x["year"] == 2025, "customer_id"])
print(g1["segment"].value_counts().to_dict())
```
<!--output-->
```text
{'Steady buyers': 1813, 'Dormant (Shop)': 981, 'Dormant (Website)': 832, 'Deal hunters': 438}
```

**Step 2: retention, margin per active customer, and lifetime value, by segment.**

```python
rows = []
for seg, d in g1.groupby("segment"):
    act24 = a24 & set(d.index)
    rho = len(act24 & a25) / len(act24)
    m = m25.reindex(list(act24 & a25)).mean()
    rows.append((seg, len(act24), round(rho, 3), round(m, 1), round(m / (1 - rho / 1.08))))
cols = ["segment", "active_2024", "retention", "margin_per_active", "CLV_8pct"]
print(pd.DataFrame(rows, columns=cols).to_string(index=False))
```
<!--output-->
```text
          segment  active_2024  retention  margin_per_active  CLV_8pct
     Deal hunters          345      0.713               80.0       235
   Dormant (Shop)          692      0.675               75.0       200
Dormant (Website)          630      0.678               73.9       198
    Steady buyers         1812      0.932              156.9      1142
```

**Your turn.** Which segment has the highest lifetime value, and how sensitive is the value of a segment whose retention is close to 100% to a small error in that retention? (Hint: compute the lifetime value with a retention of 0.92 and of 0.95.)

### Application 4.8 — The funnel, source by device (section 4.4)

**Goal.** Cross source and device, then count, by source, the **abandonments** at the two steps where the intention to buy has been shown.

```python
fun = O.funnel(sessions, ["source", "device"])
print((fun["conversion"] * 100).round(1).unstack())
```
<!--output-->
```text
device    desktop  mobile  tablet
source                           
direct        6.7     7.1     7.0
email         8.8     8.7     7.3
organic       4.1     4.0     3.9
paid          2.7     3.0     4.3
referral      4.0     3.7     3.2
social        2.2     2.1     2.3
```

```python
src = O.funnel(sessions, "source")
src["carts_lost"] = src["add_to_cart"] - src["checkout_started"]
src["checkouts_lost"] = src["checkout_started"] - src["ordered"]
shown = src[["sessions", "ordered", "carts_lost", "checkouts_lost"]]
print(shown.sort_values("checkouts_lost", ascending=False))
```
<!--output-->
```text
          sessions  ordered  carts_lost  checkouts_lost
source                                                 
organic      43187     1736        2611            1455
direct       35566     2467        2205            1213
paid         17783      535        1121             579
social       15243      329         971             508
email         8892      772         498             315
referral      6351      239         352             210
```

**Your turn.** For which source does cart abandonment cost the most in number? In proportion? Are the two rankings the same?

## Exercises

### Exercise 4.1 ⭐ — One more threshold (section 4.1.2)

Take the rule-based segments of section 4.1.2 again, but call "regular" the customers with **at least two** orders in twelve months (here we do not take out the newly registered customers, so the counts differ a little from those of the book). What share of customers, and of the revenue of the last twelve months, do they represent? Compare with the "at least three" rule.

### Exercise 4.2 ⭐⭐ — One iteration by hand, other customers (section 4.1.3)

Six customers: orders 1, 3, 4, 10, 12, 15; average order value 50, 70, 55, 90, 120, 105. Standardize, take customers **B** and **E** as starting centers, compute the distances, the assignments, and the new centers. Has the algorithm converged after one iteration? Check with `KMeans`.

### Exercise 4.3 ⭐⭐ — To standardize or not (section 4.1.4)

With only two variables, the recency (in days) and the number of orders, compare the segments for k = 3 with and without standardization. What is the adjusted Rand index between the two solutions? Which variable dominates without standardization?

### Exercise 4.4 ⭐⭐⭐ — An outside criterion for the "deal hunters" (section 4.1.7)

On June 30, 2025, rebuild the k-means segments. Are the "deal hunters" really more sensitive to promotions **after** that date? Measure, for each segment, the share of orders in the second half of the year placed with a promo code. What do you conclude, and with what reservation?

### Exercise 4.5 ⭐ — Retention by hand (section 4.2.2)

A cohort of six customers: the quarters with an order are (1) 0, 1; (2) 1, 2, 3; (3) none; (4) 0, 3; (5) 2; (6) 0, 1, 2, 3. Compute the retention at ages 0 to 3, then the share of customers who never ordered. Check with Python.

### Exercise 4.6 ⭐⭐ — The older customers and the period (section 4.2.5)

Compute the activity rate **by calendar quarter** of the 4,000 customers who signed up **before 2023** (the customers we leave out of the cohorts) and compare it with that of the customers who signed up since 2023. What does the comparison say about the effect of the season?

### Exercise 4.7 ⭐⭐ — Which cells are significant? (section 4.2.6)

For the quarterly cohort of 2023Q1 (167 customers), compute the 95% confidence interval (Wilson) of the cell at age 3 (50%) and of the cell at age 8 (26%). Do the two intervals overlap? What do you deduce about reading isolated cells?

### Exercise 4.8 ⭐⭐⭐ — Does a code on the first order retain customers? (section 4.2.8)

Among the 2,000 customers who signed up since 2023, take those observable for 180 days, and compare the share who order again within 180 days depending on whether their **first order** used a promo code or not. What is the difference, with its interval? Can you say that the code makes customers come back?

### Exercise 4.9 ⭐⭐ — The big customers at risk (section 4.3.1)

On December 31, 2025, list the 10 customers of the RFM segment "At risk (big customers)" with the highest revenue, along with their recency. How many dollars of average annual revenue (over the three years) do they represent together? What would you do with them?

### Exercise 4.10 ⭐⭐⭐ — A threshold for win-back messages (section 4.3.3)

A win-back message costs \$3, and a customer who comes back brings in \$30 of margin on average. (1) By how many **percentage points** must the message raise the probability of coming back to be profitable? (2) From the table "recency on June 30 → probability of ordering again" of section 4.3.3, what is the **maximum possible gain** (1 − p) for each recency group? (3) Can you say, from these data alone, which groups to contact? What would you add in order to decide?

### Exercise 4.11 ⭐⭐ — Where is the most money lost? (section 4.4.2)

For each source, estimate the value of the abandoned carts as the average order value of that source multiplied by the number of carts that do not become an order. Rank the sources by this **lost value**. Is the ranking the same as that of the abandonment rates?

### Exercise 4.12 ⭐ — Three sentences under the table (section 4.4.4)

Compute the share of customers active in the quarter after sign-up (age 1) for each sign-up year (2023, 2024, 2025, for the cohorts observed at that age). Write the **three sentences** (the fact, the reading, the limit) that would go with this small table.

## Solutions

### Solution 4.1

We rebuild the table of the last twelve months, with two thresholds.

```python
start = O.END - pd.Timedelta(days=365)
last12 = (orders[orders["order_date"] > start].groupby("customer_id")
          .agg(n12=("order_id", "size"), rev12=("revenue", "sum")))
for threshold in (2, 3):
    r = last12[last12["n12"] >= threshold]
    print(f"at least {threshold} orders:", len(r), "customers",
          round(len(r) / len(customers) * 100, 1), "% of the 6,000 |",
          round(r["rev12"].sum() / last12["rev12"].sum() * 100, 1), "% of the 12-month revenue")
```
<!--output-->
```text
at least 2 orders: 2654 customers 44.2 % of the 6,000 | 90.9 % of the 12-month revenue
at least 3 orders: 1848 customers 30.8 % of the 6,000 | 78.6 % of the 12-month revenue
```

**Reading the result.** With "at least two orders", the group has 2,654 customers (44.2% of the 6,000) and brings in 90.9% of the twelve-month revenue; with "at least three", 1,848 customers (30.8%) and 78.6%. Lowering the threshold adds 800 customers for 12 percentage points of revenue: the threshold is a **decision** (who gets the "regular customer" treatment?), not a truth. The counts differ from those of the book (1,726 regular customers) because the newly registered customers are not taken out here.

### Solution 4.2

Means 7.5 and 81.67; standard deviations 5.12 and 25.60. After standardization, the distances to centers B and E give the assignments; we check with the code (the calculations by hand are written as in section 4.1.3).

```python
P = pd.DataFrame({"orders": [1, 3, 4, 10, 12, 15], "order_value": [50, 70, 55, 90, 120, 105]},
                 index=list("ABCDEF"))
Zp = ((P - P.mean()) / P.std(ddof=0)).values
cen = Zp[[1, 4]]
print("distances to B and to E:", np.linalg.norm(Zp[:, None, :] - cen[None], axis=2).round(2).tolist())
for it in range(3):
    lab = np.linalg.norm(Zp[:, None, :] - cen[None], axis=2).argmin(1)
    cen_new = np.array([Zp[lab == k].mean(0) for k in range(2)])
    print("iteration", it + 1, "| assignments", lab.tolist(), "| centers", cen_new.round(2).tolist())
    if np.allclose(cen, cen_new):
        break
    cen = cen_new
print("KMeans:", KMeans(2, n_init=10, random_state=0).fit(Zp).labels_.tolist())
```
<!--output-->
```text
distances to B and to E: [[0.87, 3.48], [0.0, 2.63], [0.62, 2.98], [1.57, 1.24], [2.63, 0.0], [2.71, 0.83]]
iteration 1 | assignments [0, 0, 0, 1, 1, 1] | centers [[-0.94, -0.91], [0.94, 0.91]]
iteration 2 | assignments [0, 0, 0, 1, 1, 1] | centers [[-0.94, -0.91], [0.94, 0.91]]
KMeans: [1, 1, 1, 0, 0, 0]
```

**Reading the result.** From the first iteration, the assignments are {A, B, C} and {D, E, F}; the second iteration gives the same centers again, $(-0.94, -0.91)$ and $(0.94, 0.91)$: the algorithm has **converged after one iteration**. `KMeans` finds the same groups (the numbers are swapped, which does not matter).

### Solution 4.3

```python
d = pd.DataFrame({"recency": g["recency"], "n": g["n"]})
Zs = StandardScaler().fit_transform(d)
a = KMeans(3, n_init=10, random_state=0).fit(Zs).labels_
b = KMeans(3, n_init=10, random_state=0).fit(d.values).labels_
print("agreement (adjusted Rand index):", round(adjusted_rand_score(a, b), 2))
print("standard deviations without standardization:", d.std().round(1).to_dict())
print("mean recency and number of orders by segment, without standardization:")
print(d.assign(s=b).groupby("s").mean().round(1))
```
<!--output-->
```text
agreement (adjusted Rand index): 0.35
standard deviations without standardization: {'recency': 238.1, 'n': 7.9}
mean recency and number of orders by segment, without standardization:
   recency    n
s              
0    780.8  1.6
1     57.5  9.7
2    342.7  3.6
```

**Reading the result.** The agreement is only 0.35. Without standardization, **recency dominates**: its standard deviation is 238 days against 7.9 for the number of orders; the three groups are therefore slices of recency (781, 58, and 343 days on average), and the number of orders merely follows (1.6, 9.7, 3.6).

### Solution 4.4

```python
t0 = pd.Timestamp("2025-06-30")
c0 = orders[orders["order_date"] <= t0]
g0 = O.customer_table(c0, lines[lines["order_id"].isin(c0["order_id"])], t0)
Z0 = StandardScaler().fit_transform(O.kmeans_variables(g0))
g0["seg"] = O.name_segments(g0, KMeans(4, n_init=10, random_state=0).fit(Z0).labels_)
h2 = orders[orders["order_date"] > t0]
sh = h2.groupby("customer_id").agg(n=("order_id", "size"), promo=("promo", "sum"))
j = g0[["seg"]].join(sh).dropna()
tot = j.groupby("seg")[["promo", "n"]].sum()
print((tot["promo"] / tot["n"] * 100).round(1).sort_values(ascending=False))
```
<!--output-->
```text
seg
Deal hunters         15.9
Steady buyers        14.1
Dormant (Website)    13.3
Dormant (Shop)       12.5
dtype: float64
```

**Reading the result.** June's "deal hunters" place **15.9%** of their orders in the second half of the year with a code, against 14.1% for the steady buyers, and 13.3% and 12.5% for the dormant customers: the gap is 2 to 3 percentage points, very far from the 74% (on average per customer) that had earned them their name in June. It cannot even be told apart from chance: with 62 codes out of 389 orders, the 95% interval goes from 13% to 20%. The label holds up badly: it rested on two or three orders per customer, and among thousands of small customers, a few hundred are bound to have a high share of codes by chance (one or two orders during the **sales** are enough). Reservation: the share of orders with a code also depends on the **calendar** (the sales) and on the loyalty card (reserved code), not only on the customer's taste for discounts.

### Solution 4.5

At age 0, three customers out of six order (1, 4, 6): 50%; at age 1, three (1, 2, 6): 50%; at age 2, three (2, 5, 6): 50%; at age 3, three (2, 4, 6): 50%. Customer 3 has never ordered: 1/6, or 17%.

```python
quarters = {1: [0, 1], 2: [1, 2, 3], 3: [], 4: [0, 3], 5: [2], 6: [0, 1, 2, 3]}
ret = [sum(a in v for v in quarters.values()) / len(quarters) for a in range(4)]
never = sum(len(v) == 0 for v in quarters.values()) / len(quarters)
print("retention at ages 0 to 3:", [round(x * 100) for x in ret],
      "| never ordered:", round(never * 100), "%")
```
<!--output-->
```text
retention at ages 0 to 3: [50, 50, 50, 50] | never ordered: 17 %
```

**Reading the result.** Each age has three active customers out of six, or 50%; customer 3 has never ordered (1 out of 6, or 17%). Note that retention is constant at 50% although the customers are **different** from one age to the next: the matrix gives a share, not people who stay.

### Solution 4.6

```python
old = customers[customers["signup_date"] < "2023-01-01"]["customer_id"]
oq = orders.assign(period=orders["order_date"].dt.to_period("Q"))
active_old = oq[oq["customer_id"].isin(set(old))].groupby("period")["customer_id"].nunique()
res = {"older (before 2023)": active_old / len(old)}
print((pd.DataFrame(res) * 100).round(1).T.to_string())
print("new, age ≥ 1:", (O.activity_by_period(customers, orders) * 100).round(1).values.tolist())
```
<!--output-->
```text
period               2023Q1  2023Q2  2023Q3  2023Q4  2024Q1  2024Q2  2024Q3  2024Q4  2025Q1  2025Q2  2025Q3  2025Q4
older (before 2023)    34.4    37.1    35.0    44.7    32.6    34.5    32.6    42.2    30.6    33.8    30.9    41.8
new, age ≥ 1: [39.5, 38.0, 42.7, 32.7, 34.0, 32.5, 41.8, 31.8, 34.4, 33.9, 40.7]
```

**Reading the result.** The older customers show the **same seasonality**: 42 to 45% active every fourth quarter against 31 to 37% in the other quarters, like the new ones. The period effect is therefore not specific to new customers: it is the season. Note also that the levels are higher in 2023 than in 2025 (for example 37.1% in the second quarter of 2023 against 33.8% in 2025): this is the dilution described in section 4.2.5.

### Solution 4.7

```python
sizes, rates, _ = O.cohort_matrix(customers, orders, freq="Q")
n = int(sizes.iloc[0])
for age in (3, 8):
    p = rates.iloc[0][age]
    lo, hi = O.proportion_ci(p * n, n)
    print(f"age {age}: {p * 100:.0f}%, 95% interval from {lo * 100:.0f}% to {hi * 100:.0f}%")
```
<!--output-->
```text
age 3: 50%, 95% interval from 42% to 57%
age 8: 26%, 95% interval from 20% to 34%
```

**Reading the result.** The two intervals (42 to 57% and 20 to 34%) do not overlap: the difference is probably real. But age 3 of this cohort falls in the fourth quarter of 2023 (the high season) and age 8 in the first quarter of 2025 (the low season): this is a **period** effect, not an age effect. An isolated cell is never read alone, even when it is "significant".

### Solution 4.8

```python
new = customers[customers["signup_date"] >= "2023-01-01"]
n = orders[orders["customer_id"].isin(new["customer_id"])].sort_values("order_date")
f = n.groupby("customer_id").nth(0).set_index("customer_id")
s = n.groupby("customer_id").nth(1).set_index("customer_id")
d = pd.DataFrame({"first": f["order_date"], "promo1": f["promo"], "second": s["order_date"]})
d = d.query("first <= '2025-07-04'").copy()
d["back"] = ((d["second"] - d["first"]).dt.days <= 180).fillna(False)
t = d.groupby("promo1")["back"].agg(["size", "sum", "mean"])
print(t.round(3))
p1, p0 = t.loc[True, "mean"], t.loc[False, "mean"]
se = np.sqrt(p1 * (1 - p1) / t.loc[True, "size"] + p0 * (1 - p0) / t.loc[False, "size"])
print("gap:", round((p1 - p0) * 100, 1), "points, 95% interval from",
      round((p1 - p0 - 1.96 * se) * 100, 1), "to", round((p1 - p0 + 1.96 * se) * 100, 1))
```
<!--output-->
```text
        size  sum   mean
promo1                  
False    794  484  0.610
True     332  230  0.693
gap: 8.3 points, 95% interval from 2.3 to 14.3
```

**Reading the result.** 69.3% of the new customers whose first order used a code come back within 180 days, against 61.0% of the others: a gap of 8.3 percentage points, with an interval from 2.3 to 14.3 (it excludes zero). But you cannot say that the code makes customers come back: codes are not handed out at random (sales, welcome, loyalty), and the customers who use one are not like the others: the welcome code, for example, is given only in the 30 days after sign-up, and therefore to customers in a hurry to buy. You would need an A/B test: give the code at random to half of the new customers.

### Solution 4.9

```python
s = O.rfm(g)
s["seg"] = [O.rfm_segment_name(r, f) for r, f in zip(s["R"], s["F"])]
r = g.join(s).query("seg == 'At risk (big customers)'")
r = r.sort_values("revenue", ascending=False).head(10)
print(r[["n", "revenue", "recency"]].round(0).astype(int))
print("average annual revenue of these 10 customers (over 3 years):", round(r["revenue"].sum() / 3), "dollars")
```
<!--output-->
```text
              n  revenue  recency
customer_id                      
4154         35     4162      181
12           32     3131      156
798          22     2690      164
3900         24     2519      147
2377         14     2494      418
2882         24     2484      187
1735         20     2334      156
3113         15     2254      404
1900         20     2151      161
3393         17     2067      266
average annual revenue of these 10 customers (over 3 years): 8762 dollars
```

**Reading the result.** These ten customers have placed 14 to 35 orders, for revenue of \$2,067 to \$4,162 each, and their last order is 147 to 418 days old: together, \$8,762 a year. At this level, a personal call is justified, above all to understand their silence: according to section 4.3.1, most customers in this segment come back on their own (78% in six months), so a discount would often be unnecessary. Before calling, look at each customer's **usual rhythm** (customer 2377 has been silent for 418 days, whereas customer 4154 has been silent for 181 days after 35 orders) and check their **consent** to be contacted.

### Solution 4.10

(1) The message is profitable when $\Delta p\times30-3>0$, that is, $\Delta p>3/30=10$ percentage points, **whatever** the group. (2) A message cannot gain more than $1-p$: 22 points for the recent customers, 64 points for the most silent ones. (3) No: these data say **how many** customers come back, not **how many come back because of the message**. Recent customers already come back in 78% of cases: the possible gain is small, and the threshold of 10 points is hard to reach; the silent ones have more room, but nothing guarantees that a message brings them back. You need an **A/B test** (chapter 2, section 2.2): contact a random sample in each group, compare with the customers not contacted, and measure the gain in points with its interval.

```python
rr = O.repurchase(orders, "2025-06-30")
rr["group"] = pd.cut(rr["recency"], [-1, 30, 90, 180, 365, 2000],
                     labels=["0-30 d", "31-90 d", "91-180 d", "181-365 d", "over 365 d"])
p = rr.groupby("group")["reordered"].mean()
print("break-even threshold:", 3 / 30 * 100, "points")
print(pd.DataFrame({"p_no_message_%": (p * 100).round(1),
                    "maximum_gain_points": ((1 - p) * 100).round(1)}))
```
<!--output-->
```text
break-even threshold: 10.0 points
            p_no_message_%  maximum_gain_points
group                                          
0-30 d                77.6                 22.4
31-90 d               74.3                 25.7
91-180 d              67.1                 32.9
181-365 d             53.6                 46.4
over 365 d            36.2                 63.8
```

### Solution 4.11

```python
src = O.funnel(sessions, "source")
site = orders[orders["channel"] == "Website"]
source_of = sessions.loc[sessions["ordered"] == 1].set_index("order_id")["source"]
src["avg_order"] = site.groupby(source_of.reindex(site["order_id"]).values)["revenue"].mean()
src["lost"] = (src["add_to_cart"] - src["ordered"]) * src["avg_order"]
src["abandonment"] = 1 - src["ordered"] / src["add_to_cart"]
shown = src[["add_to_cart", "avg_order", "abandonment", "lost"]].round(2)
print(shown.sort_values("lost", ascending=False))
```
<!--output-->
```text
          add_to_cart  avg_order  abandonment       lost
source                                                  
organic          5802     106.03         0.70  431126.44
direct           5885     100.74         0.58  344332.55
paid             2235      98.38         0.76  167239.45
social           1808     105.46         0.82  155971.61
email            1585      96.21         0.51   78221.42
referral          801      98.38         0.70   55288.64
```

**Reading the result.** The highest lost value is that of the **organic** source (4,066 carts not converted, \$431,126 of carts), ahead of direct and paid advertising; the highest abandonment rate is that of **social media** (82%), the lowest that of email (51%). The two rankings are not the same: volume weighs as much as the rate. A precaution: these amounts are **carts**, not missed sales (many carts would never have become orders).

### Solution 4.12

```python
sizes, rates, _ = O.cohort_matrix(customers, orders, freq="Q")
t1 = rates[1].dropna() * 100
year = pd.Series([str(c)[:4] for c in t1.index], index=t1.index)
by_year = pd.DataFrame({"cohort": t1.round(0), "year": year}).groupby("year")["cohort"]
print(by_year.agg(["size", "mean"]).round(1))
```
<!--output-->
```text
      size  mean
year            
2023     4  35.5
2024     4  35.2
2025     3  37.3
```

**Reading the result.** The three sentences could be: *For the cohorts of 2023 (4 cohorts), 2024 (4), and 2025 (3 observed), 35.5%, 35.2%, and 37.3% of customers order in the quarter after they sign up.* *The level is stable from one year to the next; the gaps are of the same order as the noise expected for cohorts of 150 to 190 customers.* *This table says nothing about later behavior or about the season: the cohorts of 2025 are observed in different calendar quarters from those of 2023 (they lack a first quarter, the low season).*

```python hide
P = pd.DataFrame({"orders": [1, 3, 4, 10, 12, 15], "order_value": [50, 70, 55, 90, 120, 105]})
assert (P["orders"].mean(), round(P["orders"].std(ddof=0), 2), round(P["order_value"].mean(), 2), round(P["order_value"].std(ddof=0), 2)) == (7.5, 5.12, 81.67, 25.6)
```

## Hints for the applications

The "Your turn" questions of the applications have no detailed solution: here is a hint for each one, with the orders of magnitude to find.

- **Application 4.1.** The loyalty card does not go along with more orders: 5.0 against 4.9 (Shop customers), 10.3 against 10.5 (split), 2.9 against 3.0 (Website). And even if it did, you could not conclude that the card **makes** customers order: it is not handed out at random. Note also that the "Split" category (10 orders) is mechanically that of the big buyers: a customer who has placed only one order cannot be split.
- **Application 4.2.** With three actions, k = 3 is suitable: silhouette 0.264 (against 0.276 for k = 4), smallest segment of 1,189 customers, agreement of 0.82 with k = 4. You lose the separation of a small group (392 customers) whose label, as we saw, is fragile. k = 5 is not as good (0.213) and agrees little with k = 4 (0.50).
- **Application 4.3.** The rules separate customers **better** than k-means: 85.4% of the regular customers order again against 36.2% of the inactive ones (49 points), compared with 83.3% and 43.5% for k-means (40 points). The rules directly use frequency and recency, which drive repurchase; k-means adds the channel and promotions, which predict almost nothing. A more sophisticated method does not predict better: it is there to **discover** profiles.
- **Application 4.4.** The monthly cohorts go from 5 to 33% at age 1 (standard deviation 7.2 points), the quarterly ones from 30 to 41% (3.6). Chance alone would give 4.9 points for a proportion of 16% on 57 customers and 3.7 points for 36% on 170: the quarterly cohorts vary as chance predicts, the monthly ones more, because their age 1 falls in very different calendar months (December versus the summer).
- **Application 4.5.** The mean (\$252 for the customers who signed up in 2023, \$240 for those of 2024) is twice the median (\$130 and \$126): 31% of registered customers bring in **nothing** in twelve months, and the top 10% bring in 40% of the total. A "typical" customer therefore brings in much less than the average (64% of customers bring in less than \$250). For a total acquisition budget, the mean is still the right basis, but in **margin**, not in revenue: about 32% of \$250, or \$80 in the first year, and bearing in mind that this amount depends on a few big customers.
- **Application 4.6.** Quintiles on the raw values give groups of 1,410, 881, 596, 1,035, and 884 customers; on the ranks, equal groups (961 or 962). Among the 257 customers at risk (7.3% of revenue), you call the biggest first (35 orders, \$4,162), but you are missing their **usual rhythm**, the reason for the silence (a failed delivery?), and their **consent** to be contacted.
- **Application 4.7.** The steady buyers have the highest lifetime value (retention of 93%, margin of \$157 per active customer, value of \$1,142) against \$198 to \$235 for the other three segments. It is **very sensitive** to retention: with 0.92 the value falls to \$1,059, with 0.95 it rises to \$1,303. The retention rates of the small segments rest on only 345 to 692 customers.
- **Application 4.8.** By device, the conversions of each source vary little, except in small cells (for example paid advertising on tablet, 4.3%, rests on 43 orders; out of eighteen cells, it is normal for one or two to stand out). In number, the organic source loses the most carts and checkouts (2,611 and 1,455); in proportion, it is social media. The two rankings differ.
