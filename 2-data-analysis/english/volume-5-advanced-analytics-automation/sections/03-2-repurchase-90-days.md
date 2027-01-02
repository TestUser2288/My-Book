```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch03 as O
import figs_ch03 as F
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.model_selection import cross_val_score, StratifiedKFold
```

### 3.2.6 Case B: who will buy again within 90 days?

The owner's second question is: "which customers will probably never come back?". Before modeling, we must **make it precise**, and that is already half the work. A model predicts a **dated event**, never an intention. "Will never come back" has no date and cannot be observed: we will never know that a customer will *never* return. So we ask a question that can be checked:

> **Among the customers who have already ordered, which ones will place at least one order in the 90 days after the cutoff date?**

The population is all the customers who ordered at least once **up to the cutoff date**; the target `y` is 1 if they order in the next 90 days, 0 otherwise. The owner wants the opposite (those who do not come back): it is the same thing, 1 − `y`. But let us beware of the meaning the owner gives to "never come back":

```python
orders = d["orders"]
cutoff = pd.Timestamp("2025-06-30")
inst_te = O.snapshot(d, "2025-06-30")                   # a "snapshot" of each customer on that date
no = inst_te.loc[inst_te["y"] == 0, "customer_id"]      # did not order within 90 days
after = orders["order_date"] > cutoff + pd.Timedelta(days=90)     # the data stop on 2025-12-31
later = orders.loc[after, "customer_id"].unique()
days = (orders["order_date"].max() - cutoff).days
print(f"{len(no):,} customers without an order within 90 days;")
print(f"{np.isin(no, later).mean():.0%} of them order between day 91 and day {days} (December 31)")
```
<!--output-->
```text
2,758 customers without an order within 90 days;
40% of them order between day 91 and day 184 (December 31)
```

```python hide
assert len(no) == 2758 and round(np.isin(no, later).mean() * 100) == 40 and days == 184
```

**Four customers out of ten** who did not order within 90 days come back in the following three months, before the end of our data. "No order within 90 days" is therefore not "lost customer": it is a customer who has **stepped back**, and whom the model will rank by probability of returning. The message to the owner must say exactly this; otherwise the letters will go to customers whom the season would have brought back anyway, or customers who will return will be given up.

We must also choose **when** to stand. A model is built on a past **cutoff date**: the features (the input variables of the model) are computed with what was known on that date, and the target with what happened next. To judge honestly, we use **two cutoffs**: one to **train** the model (June 30, 2024), a more recent one to **test** it (June 30, 2025). Both fall in the same season, which avoids confusing "the model is wrong" with "summer is not winter".

![The cutoff calendar. Each snapshot looks back 12 months for the features and 90 days ahead for the target. At the test cutoff, the 90 days of the training target are in the past: their labels are known and can be used.](figures/ch03-cutoff-calendar.png)

```python hide
F.fig_calendar()
inst_tr = O.snapshot(d, "2024-06-30")
assert (len(inst_tr), len(inst_te)) == (3605, 4409)
assert (round(inst_tr["y"].mean() * 100, 1), round(inst_te["y"].mean() * 100, 1)) == (40.8, 37.4)
```
<!--output-->
```text
figure: ch03-cutoff-calendar.png
```

The training snapshot has 3,605 customers, of whom 40.8% buy again within 90 days; the test snapshot has 4,409, of whom 37.4% do. The two 12-month windows follow each other without overlapping (a few features, such as the average order value, look at the customer's whole history), and the target window of the training set falls **inside** the feature window of the test set: this is not a leak, because on the test date, those 90 days are known.

### 3.2.7 Building the features: only the past

Each customer becomes **one row** of ten features, all computed with the orders placed up to the cutoff. Let us see it on one customer, from orders to features.

```python
pick = (inst_te["orders_total"] == 4) & (inst_te["orders_12m"] == 2) & (inst_te["orders_3m"] == 1)
cl = inst_te[pick].iloc[0]
orders_cl = orders[orders["customer_id"] == cl["customer_id"]][["order_date", "channel", "amount"]]
print(orders_cl.round(0).to_string(index=False))
print(cl[["recency", "orders_12m", "orders_3m", "amount_12m", "avg_order", "order_rate",
          "y"]].round(2).to_string())
```
<!--output-->
```text
order_date channel  amount
2023-07-07  Social    54.0
2023-07-27    Shop    56.0
2024-09-06 Website    48.0
2025-04-20 Website    92.0
2025-11-16 Website   190.0
recency        71.00
orders_12m      2.00
orders_3m       1.00
amount_12m    140.20
avg_order      62.42
order_rate      0.17
y               0.00
```

```python hide
assert int(cl["customer_id"]) == 351
```

Customer 351 has five orders in the database: **four before the cutoff** of June 30, 2025, the only ones that enter the features (two of them fall in the last twelve months, one in the last three), and a fifth, on November 16, 2025, which lies in the cutoff's future. It comes 139 days later: outside the 90-day window, so `y` is 0. Here is the table of features, with their definitions.

| Feature | Definition (at the cutoff date) | Why |
|-------------------|------------------------------|----------------------|
| `recency` | days since the last order (in logarithm) | a recent customer is more active |
| `orders_12m`, `orders_3m` | orders over the last 12 and the last 3 months (in logarithm) | the recent pace |
| `amount_12m` | amount ordered over 12 months (in logarithm) | the customer's value |
| `avg_order` | average amount of an order | the buying profile |
| `website_share` | share of orders placed on the website | the preferred channel |
| `n_categories` | number of product categories bought | the breadth of the relationship |
| `return_rate` | returns ÷ orders, up to the cutoff | possible dissatisfaction |
| `loyalty_card` | has the loyalty card (0 or 1) | declared commitment |
| `order_rate` | orders per month since the first order | the average pace, independent of the age of the account |

The **logarithm** of the counts and amounts (Volume III, section 3.1.5) prevents a few big customers (up to 74 orders) from pulling the regression. In the code, the features in logarithm carry the prefix `l_`. Notice above all what is **not there**: the total number of orders since signup, and the age of the account. There is a reason for this choice.

> ⚠️ **Pitfall: the feature that ages.** The total number of orders and the age of the account **can only grow** with the cutoff date: a customer's total in 2025 is never lower than in 2024. The model learns them in 2024 on one scale (4.6 orders on average), then finds them shifted in 2025 (6.6). Let us see what this does.

```python
V_aging = O.VARS + O.VARS_CUMULATIVE     # the 10 stable features + total orders and account age
for name, V in [("10 stable features", O.VARS), ("with the 2 that age", V_aging)]:
    p = O.log_model().fit(inst_tr[V], inst_tr["y"]).predict_proba(inst_te[V])[:, 1]
    print(f"{name:20s} AUC {roc_auc_score(inst_te['y'], p):.3f} | mean predicted {p.mean():.3f}"
          f" | observed {inst_te['y'].mean():.3f} | Brier {brier_score_loss(inst_te['y'], p):.4f}")
```
<!--output-->
```text
10 stable features   AUC 0.724 | mean predicted 0.394 | observed 0.374 | Brier 0.1986
with the 2 that age  AUC 0.737 | mean predicted 0.455 | observed 0.374 | Brier 0.2023
```

```python hide
_ = [roc_auc_score(inst_te['y'], O.log_model().fit(inst_tr[V], inst_tr['y']).predict_proba(inst_te[V])[:, 1]) for V in (O.VARS, O.VARS + O.VARS_CUMULATIVE)]
assert [round(v, 3) for v in _] == [0.724, 0.737]
assert round(inst_tr["orders_total"].mean(), 1) == 4.6 and round(inst_te["orders_total"].mean(), 1) == 6.6 and inst_te["orders_total"].max() == 74
_a, _b = O.snapshot(d, "2023-12-31"), O.snapshot(d, "2024-12-31")
_q = [O.log_model().fit(_a[V], _a["y"]).predict_proba(_b[V])[:, 1] for V in (O.VARS, V_aging)]
assert [round(q.mean() * 100, 1) for q in _q] == [36.2, 42.0] and round(_b["y"].mean() * 100, 1) == 37.9
assert [round(brier_score_loss(_b["y"], q), 3) for q in _q] == [0.201, 0.199]
```

With the two extra features, the AUC (the quality of the ranking, defined in section 3.2.10) **goes up** (0.737 against 0.724), but the model announces 45.5% of repurchases when 37.4% are observed; with the stable features, it announces 39.4%. The **Brier score** (the mean squared gap between the announced probability and what happened: the lower, the better) sides with the **leaner** model (0.1986 against 0.2023). This is the first practical lesson of the case: **a better ranking does not mean better probabilities**, and a feature that drifts over time makes the model slide without a sound. We therefore keep the ten stable features.

An honest caveat: we have just made a choice while looking at the test cutoff. On another pair of cutoffs (trained at the end of 2023, tested at the end of 2024), the slide is there again (42.0% announced with the two aging features and 36.2% without them, for 37.9% observed), but the Brier scores are almost equal (0.199 and 0.201). The argument for the lean model is the **stability of its probabilities**, not a clear win on every measure.

### 3.2.8 Splitting by time

The golden rule of prediction is **never to judge a model on rows that look too much like those that built it**. The statistician's habit is to draw 70% of the rows at random to build and 30% to test. Here, that would be unwise for two reasons: the same customer appears on several dates (and those rows look alike), and above all **the model will be used in the future**, not on customers drawn at random from the same past. So we split **by date**: the model is built on the 2024 cutoff and judged on the 2025 one.

What do we lose by drawing at random? Here, almost nothing, and it is better to say so:

```python
cv = StratifiedKFold(5, shuffle=True, random_state=0)
auc_random = cross_val_score(O.log_model(), inst_tr[O.VARS], inst_tr["y"], cv=cv,
                             scoring="roc_auc").mean()
print(f"AUC by random cross-validation (2024 cutoff): {auc_random:.3f}")
```
<!--output-->
```text
AUC by random cross-validation (2024 cutoff): 0.720
```

```python hide
assert round(auc_random, 3) == 0.720
```

The AUC by random cross-validation (0.720) is even slightly **lower** than that of the test over time (0.724): the shop's world is **stable** from one year to the next. This is not always so; when the business changes (a new offer, a price change, a crisis), the random split is too optimistic and the time split tells the truth. We adopt the second on principle, because it answers the question that matters: *will the model work tomorrow?*

### 3.2.9 Two models: logistic regression and decision tree

Two models are enough for an analyst, because they can be explained.

- **Logistic regression** (Volume III, section 3.3) combines the features into a score and turns it into a probability. It gives readable **coefficients**, handles complicated relationships poorly, and needs almost no tuning. We standardize the features first, so that the coefficients can be compared.
- The **decision tree** asks a sequence of questions about the features ("more than three orders in twelve months?") and ends in **groups** whose repurchase rate we read off. It can be read on one page, but it is unstable (a small change in the data changes the tree), and it smooths nothing: all the customers in a group get the same probability.

```python
mod_log = O.log_model().fit(inst_tr[O.VARS], inst_tr["y"])        # standardized features
mod_tree = O.tree_model(depth=3, leaf=100).fit(inst_tr[O.VARS_RAW], inst_tr["y"])
p_log = mod_log.predict_proba(inst_te[O.VARS])[:, 1]
p_tree = mod_tree.predict_proba(inst_te[O.VARS_RAW])[:, 1]
print(f"AUC on the test cutoff | logistic: {roc_auc_score(inst_te['y'], p_log):.3f}"
      f" | tree: {roc_auc_score(inst_te['y'], p_tree):.3f}")
```
<!--output-->
```text
AUC on the test cutoff | logistic: 0.724 | tree: 0.710
```

```python hide
assert (round(roc_auc_score(inst_te["y"], p_log), 3), round(roc_auc_score(inst_te["y"], p_tree), 3)) == (0.724, 0.710)
F.fig_tree(mod_tree, O.VARS_RAW)
```
<!--output-->
```text
figure: ch03-tree.png
```

![The tree of depth 3, learned on the 2024 cutoff. Each blue box asks a question; the leaves give the share of customers concerned and their repurchase rate. Customers who order at least six times in the year and more than 0.9 times per month since their first order buy again nine times out of ten.](figures/ch03-tree.png)

The tree reads like a **business rule**: a customer who ordered six times or more in the year and whose pace exceeds 0.9 orders per month since the first order (4% of customers) buys again in 90% of cases; a customer with one order or none in twelve months, and purchases in three categories at most (30% of customers), in only 21% of cases. Almost everything is decided by **the number of orders in the year**: it is the criterion at the root and in three more of the tree's seven questions.

The regression has the higher AUC (0.724 against 0.710 for the tree). Here are its coefficients, on standardized features (a coefficient is the effect on the **logarithm of the odds** of repurchase of one standard deviation of the feature).

```python
coef = pd.Series(mod_log[-1].coef_[0], index=O.VARS).sort_values(ascending=False)
print(coef.round(2).to_string())
```
<!--output-->
```text
l_orders_12m     0.78
n_categories     0.25
l_recency        0.19
order_rate       0.17
l_orders_3m      0.11
website_share    0.03
loyalty_card     0.01
avg_order        0.01
return_rate     -0.03
l_amount_12m    -0.23
```

```python hide
assert coef.index[0] == "l_orders_12m" and round(coef.iloc[0], 2) == 0.78 and coef.index[-1] == "l_amount_12m" and round(coef.iloc[-1], 2) == -0.23
assert round(coef["l_recency"], 2) == 0.19 and round(O.log_model().fit(inst_tr[["l_recency"]], inst_tr["y"])[-1].coef_[0][0], 2) == -0.40
```

### 3.2.10 Judging the model: AUC, calibration, and gain curve

A probability model is judged from **three angles**. Each answers a question.

**1. Does it rank well? The AUC.** The AUC (area under the ROC curve) is the **probability that a customer who buys again has a higher score than a customer who does not**, when we draw one customer of each kind at random. 0.5: chance; 1: a perfect ranking. Let us compute it by hand, on eight fictional customers:

| Customer | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| Model score | 0.9 | 0.7 | 0.6 | 0.3 | 0.8 | 0.5 | 0.4 | 0.2 |
| Bought again? | yes | yes | yes | yes | no | no | no | no |

There are 4 × 4 = 16 pairs (one buyer, one non-buyer). In how many does the buyer have the higher score? A beats E, F, G, H (4 pairs); B beats F, G, H but not E (3); C beats F, G, H but not E (3); D beats only H (1). That makes 11 pairs out of 16, so **AUC = 11/16 = 0.69**.

```python hide
_small = pd.DataFrame({"s": [0.9, 0.7, 0.6, 0.3, 0.8, 0.5, 0.4, 0.2], "y": [1, 1, 1, 1, 0, 0, 0, 0]})
assert abs(O.manual_auc(_small["y"], _small["s"]) - 11 / 16) < 1e-12
_g = O.gain(_small["y"], _small["s"], (0.25, 0.5))
assert [round(v, 2) for v in _g["buyers reached"]] == [0.25, 0.75]
for c in ("recency", "orders_12m"):
    assert abs(O.manual_auc(inst_te["y"], inst_te[c]) - roc_auc_score(inst_te["y"], inst_te[c])) < 1e-9
assert abs(O.manual_auc(inst_te["y"], p_log) - roc_auc_score(inst_te["y"], p_log)) < 1e-9
```

On the test cutoff, the model's AUC is **0.724**. To judge whether that is a lot, we compare it with a simple rule: ranking by **recency alone** (the most recent customers first), which gives 0.655. The model therefore brings **seven points of AUC** more than common sense. It is not an oracle, it is a tool.

**2. Does it tell the truth? Calibration.** If the model announces 70% for a hundred customers, about seventy should buy again. We group the customers into **deciles of score** and compare the average announced probability with the observed share.

**3. How much does it bring in? The gain curve.** We sort the customers by decreasing score, contact the top 20%, and look at what **share of all the buyers** we have reached. On the eight customers above: by contacting the first two (25%), we reach A and E, so one buyer out of four (25%); by contacting four (50%), we reach A, E, B, C: three buyers out of four (75%), which is **1.5 times better than chance** (the "lift").

```python
gains = O.gain(inst_te["y"], p_log, (0.1, 0.2, 0.3, 0.5))
print(gains.round(3).to_string(index=False))
same_for_all = np.full(len(inst_te), inst_tr["y"].mean())
print(f"Brier: {brier_score_loss(inst_te['y'], p_log):.4f}"
      " | Brier of the rule \"40.8% for everyone\":",
      f"{brier_score_loss(inst_te['y'], same_for_all):.4f}")
```
<!--output-->
```text
 contacted  buyers reached  lift
       0.1           0.205 2.053
       0.2           0.371 1.856
       0.3           0.493 1.643
       0.5           0.707 1.414
Brier: 0.1986 | Brier of the rule "40.8% for everyone": 0.2354
```

```python hide
assert [round(v, 3) for v in gains["buyers reached"]] == [0.205, 0.371, 0.493, 0.707]
assert round(O.gain(inst_te["y"], -inst_te["recency"].values, (0.2,))["buyers reached"].iloc[0], 2) == 0.27
assert round(brier_score_loss(inst_te["y"], p_log), 4) == 0.1986 and round(brier_score_loss(inst_te["y"], np.full(len(inst_te), inst_tr["y"].mean())), 4) == 0.2354
F.fig_calibration_gain(inst_te["y"].values, p_log, -inst_te["recency"].values, O.calibration(inst_te["y"], p_log))
```
<!--output-->
```text
figure: ch03-calibration-gain.png
```

![Left, calibration: for each decile of score, the announced probability and the observed share of repurchases, close to the diagonal. Right, the gain curve: by contacting 20% of customers, the model reaches 37% of those who buy again, against 27% when sorting by recency.](figures/ch03-calibration-gain.png)

By **contacting 20% of customers**, we reach **37% of those who buy again**, almost twice as well as chance (a lift of 1.86); by contacting half of them, we reach 71%. Sorting by recency alone, lower on the chart, is clearly less good. The model is well **calibrated**: the points follow the diagonal (with a slight overestimate in most deciles). The Brier score, which mixes ranking and calibration, is 0.1986 against 0.2354 for the rule "everyone has a 40.8% chance of buying again": the model reduces the squared error by 16%.

> ✅ **Key takeaways.** A probability model is judged from three angles: **AUC** (does it rank?), **calibration** (does it tell the truth?), **gain** (how much does it bring in, for what effort?). The third is the owner's; the second is the one people forget; the first is the one they quote.

### 3.2.11 Data leakage: one feature too many

The most insidious danger in predictive analytics is **data leakage**: a feature of the model contains, without anyone intending it, part of the answer. It gives magnificent results in testing and collapses in service, because in service the answer does not exist yet. Let us create a leak on purpose.

Imagine that we add the customer's "**number of orders**", read from the database table at the time of extraction. It looks harmless: everyone knows this variable. But the extraction is done today, **after** the cutoff: the number includes the orders placed in the very 90 days we are trying to predict.

```python
# leak="extraction" adds `orders_in_db`: the number of orders in the whole database
inst_tr_f = O.snapshot(d, "2024-06-30", leak="extraction")
inst_te_f = O.snapshot(d, "2025-06-30", leak="extraction")
V_f = O.VARS + ["orders_in_db"]
leaky = O.log_model().fit(inst_tr_f[V_f], inst_tr_f["y"])
p_f = leaky.predict_proba(inst_te_f[V_f])[:, 1]
print(f"honest AUC: {roc_auc_score(inst_te['y'], p_log):.3f}"
      f" | AUC with the one feature too many: {roc_auc_score(inst_te_f['y'], p_f):.3f}")
```
<!--output-->
```text
honest AUC: 0.724 | AUC with the one feature too many: 0.795
```

```python hide
assert round(roc_auc_score(inst_te_f["y"], p_f), 3) == 0.795
F.fig_leakage(roc_auc_score(inst_te["y"], p_log), roc_auc_score(inst_te_f["y"], p_f), roc_auc_score(inst_te["y"], -inst_te["recency"]))
```
<!--output-->
```text
figure: ch03-leakage.png
```

![A feature computed after the cutoff "gains" 7 points of AUC. In service, this gain disappears: the feature does not exist yet.](figures/ch03-leakage.png)

The AUC goes from 0.724 to **0.795**, a jump that no real progress would justify. How do you spot it? With three reflexes.

1. **Distrust results that are too good.** When a spectacular improvement appears without a clear business reason, look for the leak before you celebrate.
2. **Ask, for each feature: "could I compute it on the day of the prediction, with what I know on that day?"** If the answer is "no", or "I am not sure", the feature goes out.
3. **Look at the most influential features.** A surprising feature at the top of the list (a status, an "active" flag, a total) is often a leak in disguise.

Leaks come in many guises: a total computed over the whole database, a status updated after the fact ("unsubscribed customer", "case closed"), an average that includes the period to be predicted, a product return dated after the cutoff (here, we took care to count only earlier returns), a normalization done on all the rows (training and test) before the split. **All of them are caught by the same question.**

> ⚠️ **Pitfall.** A leak is all the more tempting when the feature is "natural": "the number of orders", "the total amount", "the status". A database table is a **photograph of the day of extraction**, not of the day of the cutoff. Rebuilding the state of a table on a past date takes discipline (dates on every row, a history); it is one of the reasons data warehouses exist (chapter 1).

### 3.2.12 From probability to action: whom to contact?

The owner does not want a probability; the real question is **whom to write to**. Going from score to action takes three ingredients that the model does not provide: a **cost** (what does one contact cost?), a **value** (what does a repurchase bring in?), and above all **the effect of the contact**. Let us set them as **assumptions** (to be replaced by the real ones):

- a contact costs \$1.50 (sending and handling);
- an order brings in on average \$30.82 of gross margin before tax (a value computed from the data);
- the effect of the message is to **raise the probability of repurchase by 10%** of its value (from 40% to 44%, for example).

With these assumptions, the expected gain of a contact, in dollars, is $0.10 \times p \times 30.82 - 1.50$. It is positive when

$$p > \frac{1.50}{0.10 \times 30.82} = 0.49.$$

So we contact only the customers whose probability is above 49%.

```python
margin, contact_cost, effect = orders["margin"].mean(), 1.5, 0.10
exp_gain = effect * p_log * margin - contact_cost        # expected gain per customer contacted
yes = exp_gain > 0
consent = inst_te["consent"].values == 1
print(f"probability threshold: {contact_cost / (effect * margin):.2f}"
      f" | customers contacted: {yes.sum():,} ({yes.mean():.0%})"
      f" | expected margin: ${exp_gain[yes].sum():.0f}")
print(f"respecting consent ({consent.mean():.0%} of customers):"
      f" {(yes & consent).sum()} contacts, ${exp_gain[yes & consent].sum():.0f}")
```
<!--output-->
```text
probability threshold: 0.49 | customers contacted: 1,322 (30%) | expected margin: $592
respecting consent (61% of customers): 806 contacts, $355
```

```python hide
assert (int(yes.sum()), round(exp_gain[yes].sum()), int((yes & consent).sum()), round(exp_gain[yes & consent].sum())) == (1322, 592, 806, 355)
F.fig_threshold(p_log, margin, contact_cost, effect, 0.03)
assert round(margin, 2) == 30.82 and round(0.03 * margin - contact_cost, 2) == -0.58
```
<!--output-->
```text
figure: ch03-threshold-cost.png
```

![Cumulative expected margin by share of customers contacted, in order of score. If the effect of the message is +10% of the probability, the maximum is reached with 30% of customers contacted; if the effect is a fixed gain of 3 points for everyone, every contact loses money.](figures/ch03-threshold-cost.png)

The numbers are instructive: **1,322 customers** (30%) are worth contacting, for an expected margin of **\$592**, and only **\$355** if we **respect the customers' consent** (61% have given it: we do not write to the others, whatever their score). That is modest, and it should be: a campaign at \$1.50 per customer does not make a fortune.

Above all, the result depends **entirely** on the assumption about the effect. If the effect were not proportional to the probability but **the same for everyone**, for example +3 points of probability, the gain of a contact would be $0.03 \times 30.82 - 1.50 = -0.58$ dollars: we would lose money on every customer, whatever the score. The model is the same, the decision is the opposite.

> 💡 **Intuition.** The score says **who will buy again**; it does not say **who will buy again because of the message**. The customers most likely to buy again (a probability of 80%) may well do so without hearing from us; those with a probability of 5% may not change their minds. Only an **experiment** (Volume III, section 2.2) answers the question of the effect: send the message to one half drawn at random, not to the other, and compare. The model then helps to **choose whom to include** in the experiment; the experiment says whether the campaign is worth it.

This is the limit of predictive analytics: it stops on the threshold of action. To cross that threshold, you need an experiment (or, failing that, explicit assumptions, like the ones above, presented **as assumptions**).

### 3.2.13 Reading a model without fooling yourself

The coefficients of a regression make you want to tell a story. The owner will ask: "What makes a customer come back?". Here is what we can say, and what we cannot.

- **What we can say**: customers who ordered often in the past year (+0.78 on the log-odds scale, per standard deviation of the logarithm of the number of orders) are clearly more likely to buy again within 90 days. This is an **association** observed on 3,605 customers, and a model built on it still ranked customers well one year later.
- **What we cannot say**: that **getting a customer to order more often** will make them come back. The model was not designed to estimate that; the number of orders mostly reflects **who the customer is** (a regular buyer), not **what was done to them**.
- **What to look at closely**: two coefficients whose sign is surprising. That of `l_amount_12m` is **negative** (−0.23), as if spending more meant buying again less. In fact, `l_orders_12m` and `l_amount_12m` are strongly related (Volume III, section 3.1.7: collinearity): once the number of orders is known, a higher amount mostly means **bigger orders**, not a more active customer. That of `l_recency` is **positive** (+0.19), as if waiting longer meant buying again more; taken alone, recency has the expected sign (−0.40): recent customers do come back more. In the full model, the counts over 3 and 12 months already carry that information. Never read one coefficient alone; read **the model**.

In reporting to the owner, honesty fits in a few sentences: "The model ranks customers by their probability of buying again within 90 days, with moderate quality (an AUC of 0.72, seven points better than sorting by recency). Customers who ordered often during the year are the most likely to come back. The model does not say what makes them come back, nor whether a message will change anything: for that, we need an experiment."

> ✅ **Key takeaways from case B.** Make the event precise (a **dated window**, not "lost"). Build the features from **the past only**, prefer **stable** features, split **by time**, judge from **three angles** (AUC, calibration, gain) against a baseline, hunt down **leakage**. Go from score to action with **costs**, **explicit assumptions** about the effect, and people's **consent**.

> 📒 **Practice.** Workbook, chapter 3: applications 3.4 and 3.5, exercises 3.6 to 3.8.
