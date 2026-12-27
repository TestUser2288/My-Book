# Chapter 6: ➕ Anomaly and Fraud Detection

> "Looking for a needle in a haystack, without knowing what the needle looks like."

> 🧭 **Supplementary chapter.** This chapter is entirely optional: chapters 1 to 5 can be read and understood without it. It is for readers who want to see how machine learning applies to one particular and very common problem: spotting what is out of the ordinary.

An online shop receives hundreds of orders every day. The vast majority are normal. A few, about one in a hundred, are fraudulent: a stolen card, a hacked account, a throwaway delivery address. Each fraud costs the amount of the order (the shop refunds the victim and loses the goods); each manual check costs time. The owner cannot look at every order; she can examine a few dozen a day. **Which ones?**

This is the problem of **anomaly detection**: ranking the observations from the most suspicious to the least suspicious, so that by looking at the first ones, we find far more frauds than by chance. Three features set it apart from the classification problems of chapter 2:

- **the interesting cases are extremely rare** (fewer than one order in a hundred), which changes the way we judge a model;
- **we do not always know what a fraud looks like**: fraudsters change their methods, and what has never been seen does not appear in any label;
- **mistakes are expensive in both directions**: missing a fraud costs the order, casting the net too wide costs checking time and bothers honest customers.

## The path through this chapter

- **6.1 The problem and its evaluation**: what an anomaly is, why supervised learning is not always enough, and above all how to **measure** a detector when 99% of the cases are normal (accuracy no longer means anything).
- **6.2 Statistical methods, distances, and densities**: the z-score and its robust version, the Mahalanobis distance, the nearest neighbors, and the *Local Outlier Factor* (LOF). The oldest ideas, and often the most solid.
- **6.3 The isolation forest**: isolating a point with random cuts, and the reason why anomalies are isolated quickly.
- **6.4 Autoencoders**: learning to reconstruct normal data, and measuring the reconstruction error. Followed by an **honest comparison** of all the methods of the chapter.
- **Chapter summary** and pointers to the workbook.

> 📒 **Practice.** Each section of this chapter ends with a pointer to chapter 6 of the volume's **workbook** of exercises and applications.

## The data and the protocol

We work on the file `data/transactions.csv`: **60,000 online orders** of the shop, with, for each one, the amount, the hour, the channel, the payment method, and a few behavioral clues.

| Variable | Meaning |
|---|---|
| `amount` | amount of the order, in \$ |
| `hour`, `weekday` | when the order was placed |
| `known_device` | 1 if the device has already been used to order on this account |
| `billing_shipping_distance_km` | distance between the billing address and the delivery address |
| `orders_24h` | number of orders placed by the account in the previous 24 hours |
| `account_age_days` | age of the account, in days |
| `foreign_ip` | 1 if the country of the IP address differs from the billing country |
| `hours_since_last_order` | hours elapsed since the account's last order |
| `items`, `payment_method`, `channel` | size of the order, means of payment, channel |
| `fraud`, `fraud_type` | **the label** (0/1) and the type of fraud (0: none; 1: new account; 2: account takeover) |

The data are **simulated** (fixed seed): the shop and its customers are fictitious, and we know how the frauds were made. The file contains **486 frauds** out of 60,000 orders, or **0.81%**, of two types:

- **type 1, "new account"**: an account created only recently places a large order, often at night, with a delivery address far from the billing address;
- **type 2, "account takeover"**: an old account is hacked; the fraudster orders from an unknown device, from an IP address in another country, in rapid bursts.

Real frauds disguise themselves: none of the clues above is infallible, and many **normal** orders look like frauds (a customer on a trip, a new account buying a gift). This is deliberate.

> 💡 **The protocol of the whole chapter.** We set aside 30% of the orders (18,000, including 146 frauds) as a **test set**, used only to **judge**. The **unsupervised** methods are fitted on the remaining 70% **without ever seeing the label**; so they have no advantage over real life, where the fraud is not known in advance. Among these 42,000 training orders, 10,000 form a **reference sample** (used to fit the neighborhood methods and the autoencoders) and the other 32,000 a **labeled validation set** (246 frauds), used to **choose the settings** (the number of neighbors, the architecture of a network, and so on). Choosing a setting on the test set would make it useless for judging: this is the rigorous evaluation of chapter 1 (sections 1.1 and 1.4). As for the training data, they contain frauds themselves (0.8%): a real unsupervised detector is also trained on "contaminated" data.

```python hide
import sys, time, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, average_precision_score, precision_recall_curve, roc_curve

sys.path.insert(0, "build")
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, MUTED
style.setup()
warnings.filterwarnings("ignore")

t = pd.read_csv("data/transactions.csv")

def features(t):
    """Ten numerical features; the hour is encoded on a circle (sin, cos) because 11 p.m. is next to midnight."""
    return pd.DataFrame({
        "log_amount": np.log(t["amount"]),
        "sin_hour": np.sin(2 * np.pi * t["hour"] / 24), "cos_hour": np.cos(2 * np.pi * t["hour"] / 24),
        "log_distance": np.log1p(t["billing_shipping_distance_km"]),
        "orders_24h": t["orders_24h"], "log_account_age": np.log1p(t["account_age_days"]),
        "foreign_ip": t["foreign_ip"], "unknown_device": 1 - t["known_device"],
        "log_hours_since": np.log1p(t["hours_since_last_order"]), "items": t["items"]})

X = features(t)
(X_train, X_test, y_train, y_test, type_train, type_test, amount_train, amount_test) = train_test_split(
    X, t["fraud"].values, t["fraud_type"].values, t["amount"].values,
    test_size=0.3, random_state=0, stratify=t["fraud"].values)
scaler = StandardScaler().fit(X_train)
Z_train, Z_test = scaler.transform(X_train), scaler.transform(X_test)
reference = np.random.default_rng(0).choice(len(Z_train), 10000, replace=False)   # reference sample for the neighborhood methods
valid = np.setdiff1d(np.arange(len(Z_train)), reference)     # 32,000 training orders outside the reference sample: VALIDATION set
Z_val, y_val = Z_train[valid], y_train[valid]
budget = int(np.ceil(0.01 * len(y_test)))      # only 1% of the test orders can be examined: 180 alerts
R, S = {}, {}                                  # results and scores of each method

def evaluate(name, score):
    """Measures of a detector: the higher the score, the more suspicious the order."""
    order = np.argsort(-score)
    alerts, k = order[:budget], int(y_test.sum())
    R[name] = dict(AUC=roc_auc_score(y_test, score), AP=average_precision_score(y_test, score),
                   Pk=y_test[order[:k]].mean(), precision=y_test[alerts].mean(),
                   recall1=np.isin(np.where(type_test == 1)[0], alerts).mean(),
                   recall2=np.isin(np.where(type_test == 2)[0], alerts).mean(),
                   recall=y_test[alerts].sum() / k)
    S[name] = score
    return R[name]

print("frauds in total:", int(t["fraud"].sum()), "out of", len(t), "or", round(100 * t["fraud"].mean(), 2), "%")
print("training:", len(y_train), "including", int(y_train.sum()), "frauds; test:", len(y_test), "including", int(y_test.sum()), "frauds")
print("test frauds by type:", {int(k): int(v) for k, v in zip(*np.unique(type_test[type_test > 0], return_counts=True))})
print("alert budget (1% of the test set):", budget)
print("average amount: normal", round(amount_test[y_test == 0].mean(), 1), "| type 1", round(amount_test[type_test == 1].mean(), 1), "| type 2", round(amount_test[type_test == 2].mean(), 1))
```
<!--output-->
```text
frauds in total: 486 out of 60000 or 0.81 %
training: 42000 including 340 frauds; test: 18000 including 146 frauds
test frauds by type: {1: 81, 2: 65}
alert budget (1% of the test set): 180
average amount: normal 61.4 | type 1 123.2 | type 2 68.1
```
