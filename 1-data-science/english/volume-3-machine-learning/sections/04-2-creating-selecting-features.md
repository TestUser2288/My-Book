## 4.2 Creating and selecting features

The previous section taught us how to **present** the features we already have. This one teaches us how to **build** new ones and decide which to keep. This is often where most of the performance is won: a model knows how to combine features, but it does not always guess the **notions** that you know from the business ("a customer who no longer comes back", "a promotion that attracts bargain hunters").

### 4.2.1 Thinking like the business: features that mean something

A new feature is a **calculation on the existing columns** that expresses an idea. The most useful families are the following.

**Ratios and rates.** A raw count can rarely be compared from one customer to another: 3 returns is a lot for 4 orders, very little for 40. The **return rate** (returns divided by orders) and the **support tickets per order**, on the other hand, can be compared. A **monthly frequency** (orders divided by tenure, capped at 12 months) corrects the "recent customer" effect.

**RFM profiles.** In retail, three quantities sum up a customer: **recency** (how long ago did they order?), **frequency** (how many times?) and **monetary value** (how much did they spend?). Our data already contain them; we combine them to bring out profiles ("big but dormant", "small but regular").

**Situation indicators.** A 0/1 that encodes a business fact: *never ordered*, *inactive for more than five months*, *contacted support at least three times*. They make explicit the **thresholds** that linear models cannot learn on their own.

**Interactions.** The product or the combination of two features: a customer who is dissatisfied **and** inactive is far more at risk than the sum of the two risks. A linear model only sees *additive* effects; the interaction has to be given to it.

**Time components.** A date breaks down into day of the week, month, hour, time elapsed since an event. An hour raises a particular problem, treated further on (4.2.4).

> 💡 **Where do ideas come from?** (1) Ask the people who know the business: *what makes a customer leave?* (2) Look at the mistakes of the baseline model: which customers does it get wrong, and what do they have in common? (3) Look at trees: their first questions suggest useful thresholds (4.2.2). A created feature is a **hypothesis**; it is tested on the validation data.

### 4.2.2 Discovering thresholds from the data

In which range of recency does the risk of churn take off? Rather than guess, let us look at the churn rate observed **on the training set** (never on the test set: choosing a threshold by looking at the test would be a leak), crossing recency with satisfaction.

```python hide
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier

train = customers.loc[tr].copy()
train["churn"] = ytr
train["recency_class"] = pd.cut(train["recency_days"], [-1, 30, 60, 120, 160, 200, 365],
                                labels=["≤30", "31-60", "61-120", "121-160", "161-200", "201-365"])
train["satisfaction_class"] = pd.cut(train["average_satisfaction"], [0, 3.15, 5], labels=["< 3.15", "≥ 3.15"])
train["satisfaction_class"] = train["satisfaction_class"].cat.add_categories("not given").fillna("not given")
crossed = train.pivot_table(index="recency_class", columns="satisfaction_class", values="churn", aggfunc="mean", observed=True)
rec_rate = train.groupby("recency_class", observed=True)["churn"].agg(["mean", "size"])
print("churn rate by recency class (training):")
print(rec_rate.round(3).to_string())
print()
print(crossed.round(3).to_string())

fig, ax = plt.subplots(figsize=(6.4, 3.8))
columns = ["< 3.15", "≥ 3.15", "not given"]
width = 0.27
for k, (col, color) in enumerate(zip(columns, [RED, BLUE, MUTED])):
    ax.bar(np.arange(6) + (k - 1) * width, crossed[col].values * 100, width=width, color=color, label=f"satisfaction {col}")
ax.set_xticks(np.arange(6))
ax.set_xticklabels(crossed.index)
ax.set_xlabel("days since the last order")
ax.set_ylabel("customers who left within 90 days (%)")
ax.set_title("The risk explodes when high recency and low satisfaction combine", fontsize=10)
ax.legend(frameon=False, fontsize=8, loc="upper left")
plt.tight_layout()
plt.savefig("figures/ch04-recency-thresholds.png", dpi=200, bbox_inches="tight")
plt.close()
```
<!--output-->
```text
churn rate by recency class (training):
                mean  size
recency_class             
≤30            0.059  3089
31-60          0.070  1728
61-120         0.093  1543
121-160        0.129   521
161-200        0.284   299
201-365        0.365  1820

satisfaction_class  < 3.15  ≥ 3.15  not given
recency_class                                
≤30                  0.115   0.051      0.047
31-60                0.117   0.058      0.082
61-120               0.112   0.086      0.106
121-160              0.226   0.107      0.074
161-200              0.671   0.148      0.098
201-365              0.729   0.240      0.238
```

![Churn rate (in %) by recency, split by satisfaction: the risk is moderate up to about 160 days, then explodes, especially among dissatisfied customers.](figures/ch04-recency-thresholds.png)

Two facts stand out. The risk of churn is **low and almost flat** up to 120 days of recency (from 5.9% to 9.3%), then it **rises**: 12.9% between 121 and 160 days, 28.4% between 161 and 200, 36.5% beyond that. And the rise is **much steeper when satisfaction is low**: between 161 and 200 days, the churn rate reaches **67%** among dissatisfied customers (below 3.15) against **15%** among the others. The same number of days without an order does not mean the same thing for a happy customer and for an unhappy one. This is an **interaction with a threshold**, exactly what a linear model cannot represent with the raw features.

To find the thresholds precisely, we can let a **shallow tree** suggest them. Its first questions are, by construction, those that best separate the churners from the others.

```python hide
Xa = customers[NUM].loc[tr].copy()
Xa["return_rate"] = (customers["returns_12m"] / customers["orders_12m"].replace(0, np.nan)).fillna(0).loc[tr]
for col in ["average_satisfaction", "average_order", "average_delivery_days"]:
    Xa[col] = Xa[col].fillna(-1)                   # missing values coded -1: the thresholds stay easy to read
tree = DecisionTreeClassifier(max_depth=3, min_samples_leaf=100, random_state=0).fit(Xa, ytr)
t = tree.tree_
rows = []
for node in range(t.node_count):
    if t.children_left[node] != -1:
        rows.append((node, Xa.columns[t.feature[node]], round(float(t.threshold[node]), 2)))
root = rows[0]
print("thresholds suggested by the tree of depth 3 (training only):")
for n, f, s in rows:
    print(f"  node {n}: {f} <= {s}")
```
<!--output-->
```text
thresholds suggested by the tree of depth 3 (training only):
  node 0: recency_days <= 160.5
  node 1: age <= 20.5
  node 2: spend_12m <= 134.73
  node 5: promo_share <= 0.6
  node 8: average_satisfaction <= 3.15
  node 9: average_satisfaction <= 0.1
  node 12: age <= 28.5
```

```python hide-code
print("thresholds suggested by the tree of depth 3 (training only):")
for n, f, s in rows:
    if f in ("recency_days", "average_satisfaction", "promo_share", "age") and s > 0.5:      # drop the threshold of the "missing" code (-1)
        print(f"  {f} <= {s}")
```
<!--output-->
```text
thresholds suggested by the tree of depth 3 (training only):
  recency_days <= 160.5
  age <= 20.5
  promo_share <= 0.6
  average_satisfaction <= 3.15
  age <= 28.5
```

The tree puts **recency around 160 days** at the top, then, in the branch of inactive customers, **satisfaction around 3.15**; it also isolates a threshold of **promotion share close to 0.60** and two age thresholds that single out the youngest customers (20 or younger among active customers, 28 or younger among the inactive ones who are not dissatisfied). These values are **candidates**: we turn them into features and measure whether they help.

### 4.2.3 Build, then measure

A rule indicator is written in one line:

```python
inactive_and_unhappy = ((customers["recency_days"] > 160) & (customers["average_satisfaction"] < 3.15)).astype(int)
print("share of customers concerned:", round(inactive_and_unhappy.mean(), 3))
```
<!--output-->
```text
share of customers concerned: 0.062
```

Let us build an enriched set of features, in three stages: the raw features, then **generic** features (ratios, frequencies, logs), then **rule indicators** built with the thresholds discovered in the previous step.

```python hide
base = customers[NUM].copy()
generic = base.copy()
generic["monthly_frequency"] = customers["orders_12m"] / np.minimum(customers["tenure_months"], 12)
generic["return_rate"] = (customers["returns_12m"] / customers["orders_12m"].replace(0, np.nan)).fillna(0)
generic["tickets_per_order"] = customers["support_tickets_12m"] / (customers["orders_12m"] + 1)
generic["never_ordered"] = (customers["orders_12m"] == 0).astype(int)
generic["log_recency"] = np.log1p(customers["recency_days"])
generic["squared_age_gap"] = (customers["age"] - customers.loc[tr, "age"].mean()) ** 2
rules = generic.copy()
rules["inactive_and_unhappy"] = ((customers["recency_days"] > 160) & (customers["average_satisfaction"] < 3.15)).astype(int)
rules["promo_without_loyalty"] = ((customers["promo_share"] > 0.60) & (customers["loyalty_program"] == 0)).astype(int)
rules["tickets_and_returns"] = ((customers["support_tickets_12m"] >= 3) & (rules["return_rate"] > 0.2)).astype(int)
# third rule: suggested by a cross table computed on the training set only
tr_df = pd.DataFrame({"churn": ytr, "tickets3": (customers.loc[tr, "support_tickets_12m"] >= 3),
                      "returns": (rules.loc[tr, "return_rate"] > 0.2)})
crossed_tr = tr_df.pivot_table(index="tickets3", columns="returns", values="churn", aggfunc=["mean", "size"])
print("churn by (at least 3 tickets) x (return rate > 20%), training:")
print(crossed_tr.round(3).to_string())
stages = pd.DataFrame({
    "features": ["14 raw features", "+ 6 generic features", "+ 3 rule indicators"],
    "number of columns": [base.shape[1], generic.shape[1], rules.shape[1]],
    "logistic AUC": [auc_logit(base), auc_logit(generic), auc_logit(rules)],
    "boosting AUC": [auc_gbm(base), auc_gbm(generic), auc_gbm(rules)],
})
print(stages.to_string(index=False))
```
<!--output-->
```text
churn by (at least 3 tickets) x (return rate > 20%), training:
           mean         size      
returns   False  True  False True 
tickets3                          
False     0.139  0.098  7591  1099
True      0.303  0.615   284    26
            features  number of columns  logistic AUC  boosting AUC
     14 raw features                 14         0.858         0.892
+ 6 generic features                 20         0.871         0.893
 + 3 rule indicators                 23         0.900         0.900
```

```python hide-code
print(crossed_tr.round(3).to_string())
print()
print(stages.to_string(index=False))
```
<!--output-->
```text
           mean         size      
returns   False  True  False True 
tickets3                          
False     0.139  0.098  7591  1099
True      0.303  0.615   284    26

            features  number of columns  logistic AUC  boosting AUC
     14 raw features                 14         0.858         0.892
+ 6 generic features                 20         0.871         0.893
 + 3 rule indicators                 23         0.900         0.900
```

The third rule comes from a cross table computed on the training set: among the 26 customers who combine at least three support tickets with more than 20% of returns, **61.5%** leave, against 13.9% of the customers who have neither (and 30.3% of those who only have the tickets). The group is small, but the gap is clear.

The table has a lot to teach.

- The **generic features** earn the logistic regression 0.013 of AUC (from 0.858 to 0.871) and change almost nothing for boosting (0.892 then 0.893).
- The **rule indicators**, on the other hand, take the logistic regression to **0.900**: a gain of 0.042 over the raw features, which puts it **level with boosting** (0.900), even though logistic regression remains a simple, fast and interpretable model. Boosting, which already discovered these thresholds and interactions on its own, gains little (0.008), less than the uncertainty of an AUC on 3,000 customers (about 0.011, section 4.1).

> 💡 **Feature engineering and model choice are two ways to get the same thing.** A flexible model (trees, boosting) learns thresholds and interactions by itself; a simple model needs to be **given** them. When both reach the same level, the simple model often wins on readability. Conversely, do not expect the same features to help a boosting model.

> ⚠️ **Thresholds discovered on the training set, evaluated on the test set.** The thresholds (160 days, 3.15, 0.60, as well as "at least 3 tickets and more than 20% of returns") were read on the training set. Had we chosen them by looking at the test set, the gain on display would have been inflated: this is the discreet form of data leakage. Business rules known in advance do not raise this problem; those found in the data do.

### 4.2.4 Cyclical features: the example of the hour

An order placed at 11 p.m. and another at 1 a.m. are **close** in the day, but their values (23 and 1) are **far apart** on the number line. For a linear model or a distance, the hour as an integer is misleading: the "end" of the day is glued to its "beginning". The solution is to place the hour on a **circle**, by replacing it with two coordinates:

$$\text{hour}\ \mapsto\ \Bigl(\sin\frac{2\pi\,h}{24},\ \cos\frac{2\pi\,h}{24}\Bigr).$$

Midnight and 11 p.m. become two neighboring points on the circle, while midnight and noon are opposite points. The same idea applies to the day of the week (period 7) and to the month (period 12).

Let us see its effect on the frauds of `transactions.csv`, which are concentrated at night.

```python hide
from sklearn.metrics import average_precision_score
from sklearn.model_selection import train_test_split

trans = pd.read_csv("data/transactions.csv")
yt = trans["fraud"]
others = ["amount", "known_device", "billing_shipping_distance_km", "orders_24h", "account_age_days",
          "foreign_ip", "items"]
Xt_raw = trans[others + ["hour"]].copy()
Xt_cycle = trans[others].copy()
Xt_cycle["hour_sin"] = np.sin(2 * np.pi * trans["hour"] / 24)
Xt_cycle["hour_cos"] = np.cos(2 * np.pi * trans["hour"] / 24)
Xt_night = trans[others].copy()
Xt_night["night"] = trans["hour"].isin([23, 0, 1, 2, 3, 4]).astype(int)
ia, ib = train_test_split(trans.index, test_size=0.3, random_state=0, stratify=yt)
rows = []
for name, Xh in [("hour as an integer (0 to 23)", Xt_raw), ("hour as sine and cosine", Xt_cycle), ('"night" indicator (23 to 4)', Xt_night)]:
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)).fit(Xh.loc[ia], yt[ia])
    p = m.predict_proba(Xh.loc[ib])[:, 1]
    rows.append({"encoding of the hour": name, "AUC": roc_auc_score(yt[ib], p), "average precision (PR-AUC)": average_precision_score(yt[ib], p)})
tab_hour = pd.DataFrame(rows).round(3)
by_hour = trans.loc[ia].groupby("hour")["fraud"].mean()
night_rate = trans.loc[ia].groupby(trans.loc[ia, "hour"].isin([23, 0, 1, 2, 3, 4]))["fraud"].mean().round(4)
print("fraud rate (training), by hour, in %:")
print((by_hour * 100).round(1).to_dict())
print("fraud rate (training) outside the night / at night:", night_rate.to_dict())
print(tab_hour.to_string(index=False))
```
<!--output-->
```text
fraud rate (training), by hour, in %:
{0: 4.6, 1: 4.1, 2: 4.7, 3: 6.3, 4: 5.4, 5: 0.3, 6: 0.4, 7: 0.8, 8: 0.8, 9: 0.4, 10: 0.4, 11: 0.3, 12: 0.6, 13: 0.7, 14: 0.8, 15: 0.5, 16: 0.8, 17: 0.6, 18: 0.8, 19: 0.5, 20: 0.8, 21: 0.7, 22: 0.8, 23: 1.6}
fraud rate (training) outside the night / at night: {False: 0.0061, True: 0.0406}
        encoding of the hour   AUC  average precision (PR-AUC)
hour as an integer (0 to 23) 0.920                       0.254
     hour as sine and cosine 0.928                       0.262
 "night" indicator (23 to 4) 0.935                       0.284
```

```python hide-code
print(tab_hour.to_string(index=False))
```
<!--output-->
```text
        encoding of the hour   AUC  average precision (PR-AUC)
hour as an integer (0 to 23) 0.920                       0.254
     hour as sine and cosine 0.928                       0.262
 "night" indicator (23 to 4) 0.935                       0.284
```

On the training set, 4.1% of the orders placed between 11 p.m. and 4 a.m. (hours 23 to 4) are fraudulent, against 0.6% the rest of the time: the concentration at night can be read directly in the hourly rates. The encoding of the hour matters, but **modestly**: the AUC goes from 0.920 (hour as an integer) to 0.928 (sine and cosine) then 0.935 ("night" indicator), and the average precision from 0.254 to 0.262 then 0.284. The differences agree with the theory, but with 146 test frauds they remain fragile (4.3.6). The indicator is the most economical and the most telling, **provided you know the useful zone** (here, read on the training set); the sine/cosine pair is the general choice when you do not know in advance where it lies.

### 4.2.5 Aggregating: from several rows to one row per customer

Many datasets contain **several rows per entity**: all the orders of a customer, all the runs of a machine. The model expects **one row per customer**. So we **aggregate**, with functions that summarize each entity: the number of orders, the total, mean and maximum amount, the standard deviation, the date of the last order, the share of orders on promotion… The features `orders_12m`, `spend_12m`, `average_order` and `recency_days` of our customer file are precisely aggregates of an order history.

An example worked by hand: a customer placed four orders of \$30, \$45, \$45 and \$120, the last one 12 days ago. Their aggregated features are: count $=4$, total $=240$, mean $=60$, maximum $=120$, median $=45$, recency $=12$ days. Each aggregate is a **hypothesis about what matters**: the mean hides an isolated large purchase, the maximum reveals it.

> ⚠️ **Aggregating over time means choosing a date.** The aggregates of a customer must only use orders placed **before the prediction date**. Including an order placed after the reference date is a data leak, the most common one in practice (see below).

### 4.2.6 Redundancy, zero variance and leakage

Before feeding the model, three common-sense checks.

**Nearly constant features** bring nothing (a column in which 99.9% of the values are equal). We drop them without regret.

**Redundant features** carry the same information: `spend_12m` is roughly the number of orders multiplied by the average order value, and the share of purchases on promotion is linked to the number of promotions received. They do not harm a tree, but they make the coefficients of a linear model unstable (Volume II, section 1.3, multicollinearity).

```python hide
corr = customers[NUM].corr().abs()
pairs = corr.where(np.triu(np.ones(corr.shape), 1).astype(bool)).stack().sort_values(ascending=False).head(4)
print("most correlated pairs of features (absolute value):")
print(pairs.round(2).to_string())
```
<!--output-->
```text
most correlated pairs of features (absolute value):
orders_12m           spend_12m        0.74
promos_received_12m  promo_share      0.67
spend_12m            average_order    0.50
orders_12m           returns_12m      0.49
```

```python hide-code
print(pairs.round(2).to_string())
```
<!--output-->
```text
orders_12m           spend_12m        0.74
promos_received_12m  promo_share      0.67
spend_12m            average_order    0.50
orders_12m           returns_12m      0.49
```

**Data leakage** is the most important check. Our file deliberately contains a trap feature, `orders_after_target`, which counts the orders of the **following three months**. It belongs to the future: we do not know it at prediction time. How can we spot it?

```python hide
univar = []
for col in NUM + ["orders_after_target"]:
    v = customers[col].fillna(customers[col].median())
    a = roc_auc_score(y, v)
    univar.append((col, max(a, 1 - a)))
univar = pd.DataFrame(univar, columns=["feature", "AUC alone"]).sort_values("AUC alone", ascending=False).head(5).round(3)
print(univar.to_string(index=False))
with_leak = customers[NUM].assign(orders_after_target=customers["orders_after_target"])
print("boosting without the leaking feature:", auc_gbm(customers[NUM]), "| with it:", auc_gbm(with_leak))
```
<!--output-->
```text
            feature  AUC alone
          spend_12m      0.780
orders_after_target      0.760
         orders_12m      0.752
       recency_days      0.740
                age      0.717
boosting without the leaking feature: 0.892 | with it: 0.928
```

```python hide-code
print(univar.to_string(index=False))
```
<!--output-->
```text
            feature  AUC alone
          spend_12m      0.780
orders_after_target      0.760
         orders_12m      0.752
       recency_days      0.740
                age      0.717
```

The first idea is to look at the **quality of each feature taken alone** (univariate AUC). It fails here: the leaking feature reaches 0.760, **less** than the spend of the last 12 months (0.780), a perfectly legitimate feature. This leak is **insidious** because it is noisy: a number of future orders is random, and only the customers who will never come back systematically have zero. On the other hand, it **adds** information that the other features do not have: with it, boosting goes from 0.892 to 0.928, a gain of 0.036 that no business idea can explain.

So no automatic test replaces the **common-sense question** to ask of every feature: *on what date is this value known, compared with the date on which I want to predict?* For `orders_after_target`, the answer is "three months **later**", and the feature is excluded. The other warning signs are a gain that is "too good" after adding a single feature, an outsized importance for a feature whose name suggests an **outcome** ("after", "cancellation", "final balance"), and a performance that **collapses** in production (chapter 1, section 1.1). A feature that makes the model much better than the business would lead you to hope is suspicious before it is precious.

> ✅ **Key takeaways (creating and selecting).** Build features that express business ideas (ratios, rates, situation indicators, interactions); find thresholds on the training set; give a simple model what a flexible model discovers on its own. Encode cyclical features on a circle. Drop constant and redundant features, and **hunt down leakage**: a feature that is too good to be true is suspicious.

> 📒 **Practice.** Workbook, chapter 4: application 4.4 (creating RFM features and measuring what they bring), exercises 4.6 to 4.8.
