# Chapter 6: ➕ Anomaly and Fraud Detection — exercises and applications

> 🧭 This workbook chapter goes with chapter 6 of the book (a supplementary chapter). The **applications** go through, step by step and with the full code, what the book only summarizes: measuring a detector under extreme imbalance, distance and density scores, an isolation forest written by hand, the autoencoder and PCA, and sorting the alerts. The **exercises** are solved at the end of the chapter. Data: `data/transactions.csv` (60,000 orders, 0.8% fraud, two types). The chapter is **self-contained**: it reloads its data and redoes the training/test split of the book; but its applications build on one another (a function defined in one application is used in the following ones), so they must be run in order.

## Setup

A first cell loads the libraries and builds the ten features of the book (with the hour encoded on a circle, because 11 p.m. is next to midnight); the next one makes the training/test split (seed 0, stratified on fraud), standardizes, and prepares a reference sample of 10,000 orders for the neighborhood methods.

```python
import sys, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, roc_auc_score
sys.path.insert(0, "build"); import style; style.setup()       # figure style of the volume
warnings.filterwarnings("ignore")

t = pd.read_csv("data/transactions.csv")
X = pd.DataFrame({
    "log_amount": np.log(t["amount"]),
    "sin_hour": np.sin(2 * np.pi * t["hour"] / 24), "cos_hour": np.cos(2 * np.pi * t["hour"] / 24),
    "log_distance": np.log1p(t["billing_shipping_distance_km"]), "orders_24h": t["orders_24h"],
    "log_account_age": np.log1p(t["account_age_days"]), "foreign_ip": t["foreign_ip"],
    "unknown_device": 1 - t["known_device"], "log_hours_since": np.log1p(t["hours_since_last_order"]), "items": t["items"]})
print(X.shape, "| frauds:", int(t["fraud"].sum()), "or", round(100 * t["fraud"].mean(), 2), "%")
```
<!--output-->
```text
(60000, 10) | frauds: 486 or 0.81 %
```

```python
(X_train, X_test, y_train, y_test, type_train, type_test, amount_train, amount_test) = train_test_split(
    X, t["fraud"].values, t["fraud_type"].values, t["amount"].values, test_size=0.3, random_state=0, stratify=t["fraud"].values)
scaler = StandardScaler().fit(X_train)
Z_train, Z_test = scaler.transform(X_train), scaler.transform(X_test)
reference = np.random.default_rng(0).choice(len(Z_train), 10000, replace=False)
valid = np.setdiff1d(np.arange(len(Z_train)), reference)           # 32,000 labeled orders, to tune the methods
Z_val, y_val = Z_train[valid], y_train[valid]
budget = int(np.ceil(0.01 * len(y_test)))                          # 180 alerts: 1% of the test set
R = {}
def evaluate(name, score):
    """AUC, AP, precision at the budget, and share of the frauds of each type found among the `budget` alerts."""
    alerts = np.argsort(-score)[:budget]
    R[name] = dict(AUC=roc_auc_score(y_test, score), AP=average_precision_score(y_test, score), precision=y_test[alerts].mean(),
                   recall1=np.isin(np.where(type_test == 1)[0], alerts).mean(), recall2=np.isin(np.where(type_test == 2)[0], alerts).mean())
    return {k: round(float(v), 3) for k, v in R[name].items()}
print("training:", len(y_train), "| validation:", len(y_val), "| test:", len(y_test), "including", int(y_test.sum()), "frauds | budget:", budget)
```
<!--output-->
```text
training: 42000 | validation: 32000 | test: 18000 including 146 frauds | budget: 180
```

## Applications

### Application 6.1 — Measuring a detector under extreme imbalance (section 6.1)

**Context.** The owner has a supervised model and wants to know what it is really worth, and how many alerts it is reasonable to handle each day. **Goal.** Compute by hand the confusion matrix, precision, recall, and the AP, then find the number of alerts that minimizes the cost depending on the price of a check.

**Step 1: a supervised reference model.** A gradient boosting model with class weighting (chapter 2, section 2.4; chapter 4, section 4.3), trained on the training set:

```python
from sklearn.ensemble import HistGradientBoostingClassifier

model = HistGradientBoostingClassifier(class_weight="balanced", max_iter=150, random_state=0).fit(X_train, y_train)
score_gbm = model.predict_proba(X_test)[:, 1]
print(evaluate("Gradient boosting (supervised)", score_gbm))
```
<!--output-->
```text
{'AUC': 0.971, 'AP': 0.646, 'precision': 0.55, 'recall1': 0.716, 'recall2': 0.631}
```

**Step 2: the confusion matrix at several budgets.** For a number $n$ of alerts (the $n$ most suspicious orders), we count the true alerts ($TP$), the false alarms ($FP$), the missed frauds ($FN$), and the normal orders let through ($TN$).

```python
def measures(score, n_alerts):
    alerts = np.argsort(-score)[:n_alerts]
    tp = int(y_test[alerts].sum()); fp = n_alerts - tp; fn = int(y_test.sum()) - tp; tn = len(y_test) - n_alerts - fn
    return dict(alerts=n_alerts, TP=tp, FP=fp, FN=fn, TN=tn, accuracy=(tp + tn) / len(y_test), precision=tp / n_alerts, recall=tp / y_test.sum())

print(pd.DataFrame([measures(score_gbm, n) for n in (50, 100, 180, 300, 500)]).round(3).to_string(index=False))
```
<!--output-->
```text
 alerts  TP  FP  FN    TN  accuracy  precision  recall
     50  47   3  99 17851     0.994       0.94   0.322
    100  71  29  75 17825     0.994       0.71   0.486
    180  99  81  47 17773     0.993       0.55   0.678
    300 108 192  38 17662     0.987       0.36   0.740
    500 120 380  26 17474     0.977       0.24   0.822
```

**Reading the results.** When the budget goes from 50 to 500 alerts, precision collapses (from 94% to 24%) and recall improves (from 32% to 82%), while accuracy hardly moves (from 99.4% to 97.7%): it tells us nothing useful. No measure in the table says on its own how many alerts to handle: for that we need the costs (step 4).

**Step 3: the average precision, recomputed by hand.** If we go through the orders from the most suspicious to the least suspicious, the average precision is the mean of the precisions measured at the ranks where a fraud is found:

```python
order = np.argsort(-score_gbm)
is_fraud = y_test[order] == 1
precision_at_rank = np.cumsum(y_test[order]) / np.arange(1, len(order) + 1)    # precision after n alerts
ap_by_hand = precision_at_rank[is_fraud].mean()                                # mean over the ranks of the frauds
print("AP by hand:", round(float(ap_by_hand), 4), "| scikit-learn:", round(float(average_precision_score(y_test, score_gbm)), 4))
```
<!--output-->
```text
AP by hand: 0.6463 | scikit-learn: 0.6463
```

**Step 4: the optimal number of alerts depends on the cost of a check.** We assume that a missed fraud costs the amount of the order and that a check costs `review` dollars.

```python
def cost_curve(score, review):
    order = np.argsort(-score)
    missed = (y_test * amount_test).sum() - np.cumsum(y_test[order] * amount_test[order])
    return missed + review * np.arange(1, len(order) + 1)

cost_without = (y_test * amount_test).sum()
print(f"cost with no alert at all: ${cost_without:,.0f}")
for review in (1, 4, 10, 25):
    c = cost_curve(score_gbm, review); n_opt = int(c.argmin() + 1)
    print(f"check at ${review:<2d}: optimum at {n_opt:4d} alerts, cost ${c[n_opt - 1]:,.0f}, saving {100 * (1 - c[n_opt - 1] / cost_without):.0f}%")
```
<!--output-->
```text
cost with no alert at all: $14,404
check at $1 : optimum at 1569 alerts, cost $2,853, saving 80%
check at $4 : optimum at  461 alerts, cost $4,453, saving 69%
check at $10: optimum at  175 alerts, cost $6,260, saving 57%
check at $25: optimum at  175 alerts, cost $8,885, saving 38%
```

**Reading the results.** The more expensive the check, the fewer alerts we need, and the smaller the saving compared with having no detector: the optimum goes from 1,569 alerts (check at \$1) to 461 (at \$4), then to 175 alerts for a check at \$10 **and** at \$25 (the same number: beyond the 175th alert, frauds become too rare in the list for the decision to depend on the exact value of the cost within this range). The underlying rule is simple: **an additional alert is worth it as long as (probability that the order is a fraud) × (average amount of a fraud) is greater than the cost of a check** (exercise 6.4).

### Application 6.2 — z-score, Mahalanobis, and masking (sections 6.2.1 and 6.2.2)

**Goal.** Redo the book's calculations on the amounts of one account, compare three ways of combining the z-scores, check the Mahalanobis distance, and measure the effect of **masking** as the contamination increases.

**Step 1: a z-score masked by its own outlier.**

```python
x = np.array([12, 15, 14, 13, 16, 15, 480.])
mad = np.median(np.abs(x - np.median(x)))
print("classical z of 480:", round(float((480 - x.mean()) / x.std(ddof=1)), 2), "| robust z:", round(float((480 - np.median(x)) / (1.4826 * mad)), 1))
print("constant 1.4826: MAD of a standard normal distribution (simulation) =", round(float(np.median(np.abs(np.random.default_rng(0).normal(size=1_000_000)))), 4), "; 1/1.4826 =", round(1 / 1.4826, 4))
```
<!--output-->
```text
classical z of 480: 2.27 | robust z: 313.6
constant 1.4826: MAD of a standard normal distribution (simulation) = 0.6757 ; 1/1.4826 = 0.6745
```

**Step 2: three variants of the z-score on the six continuous variables.** Add up the absolute values of the z-scores; for the robust version, treat the zero MAD in two ways (variable ignored, or fallback to the mean absolute deviation multiplied by 1.2533).

```python
cont = ["log_amount", "log_distance", "orders_24h", "log_account_age", "log_hours_since", "items"]
mu, sd = X_train[cont].mean(), X_train[cont].std()
med = X_train[cont].median(); deviations = (X_train[cont] - med).abs(); mad = deviations.median()
fallback = pd.Series(np.where(mad > 0, 1.4826 * mad, 1.2533 * deviations.mean()), index=cont)
print("variables with zero MAD:", [c for c in cont if mad[c] == 0])
print("classical         ", evaluate("Classical z", ((X_test[cont] - mu) / sd).abs().sum(axis=1).values))
print("robust (MAD)      ", evaluate("Robust z (MAD only)", ((X_test[cont] - med) / (1.4826 * mad).replace(0, np.nan)).abs().fillna(0).sum(axis=1).values))
print("robust (fallback) ", evaluate("Robust z (fallback)", ((X_test[cont] - med) / fallback).abs().sum(axis=1).values))
```
<!--output-->
```text
variables with zero MAD: ['orders_24h']
classical          {'AUC': 0.939, 'AP': 0.433, 'precision': 0.378, 'recall1': 0.457, 'recall2': 0.477}
robust (MAD)       {'AUC': 0.89, 'AP': 0.296, 'precision': 0.317, 'recall1': 0.568, 'recall2': 0.169}
robust (fallback)  {'AUC': 0.93, 'AP': 0.331, 'precision': 0.317, 'recall1': 0.222, 'recall2': 0.6}
```

**Reading the results.** The three variants do not find the same frauds: look at the two values `recall1` and `recall2`. The variant that ignores the variable with zero MAD (the number of orders in the last 24 hours) misses most of the account takeovers (type 2), whose signature is precisely a burst of orders.

**Step 3: the Mahalanobis distance, computed twice.** By hand with the inverse of the covariance matrix, then with `scikit-learn`. The two calculations differ only in the convention for the covariance (`np.cov` divides by $n-1$, `EmpiricalCovariance` by $n$), that is, by a factor $n/(n-1)$ very close to 1:

```python
from sklearn.covariance import EmpiricalCovariance

precision_train = np.linalg.inv(np.cov(Z_train.T))
d2_by_hand = np.einsum("ij,jk,ik->i", Z_test, precision_train, Z_test)
d2_sk = EmpiricalCovariance().fit(Z_train).mahalanobis(Z_test)
print("largest gap between the two calculations:", float(np.abs(d2_by_hand - d2_sk).max()))
print(evaluate("Mahalanobis", d2_by_hand))
```
<!--output-->
```text
largest gap between the two calculations: 0.0038964685454629944
{'AUC': 0.946, 'AP': 0.382, 'precision': 0.311, 'recall1': 0.198, 'recall2': 0.615}
```

**Step 4: masking as a function of the contamination.** We simulate a normal group of 1,000 correlated points ($\rho=0.8$), to which we add contaminating points clustered far from the center, in an increasing proportion. We count the share of contaminating points detected (above the 97.5% quantile of the $\chi^2$ with 2 degrees of freedom) by the classical distance and by the robust distance (MCD).

```python
from scipy.stats import chi2
from sklearn.covariance import MinCovDet

rng = np.random.default_rng(5); rows = []
normals = rng.multivariate_normal([0, 0], [[1, 0.8], [0.8, 1]], 1000)
for rate in (0.02, 0.05, 0.10, 0.20, 0.30):
    n_c = int(1000 * rate / (1 - rate))
    contam = rng.multivariate_normal([4.5, -2.5], 0.25 * np.eye(2), n_c)
    data = np.vstack([normals, contam]); threshold = chi2.ppf(0.975, 2)
    d_c = np.einsum("ij,jk,ik->i", data - data.mean(0), np.linalg.inv(np.cov(data.T)), data - data.mean(0))
    d_r = MinCovDet(random_state=0, support_fraction=0.7).fit(data).mahalanobis(data)
    rows.append(dict(contamination=rate, contaminating_points=n_c, detected_classical=round(float((d_c[1000:] > threshold).mean()), 2), detected_robust=round(float((d_r[1000:] > threshold).mean()), 2)))
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 contamination  contaminating_points  detected_classical  detected_robust
          0.02                    20                1.00              1.0
          0.05                    52                1.00              1.0
          0.10                   111                0.75              1.0
          0.20                   250                0.00              1.0
          0.30                   428                0.00              1.0
```

**Reading the results.** Up to 5% contamination, the classical distance detects all the contaminating points; at 10%, it detects only 75% of them; at 20% and 30%, **none**: the contaminating group stretches the estimated covariance so much that it masks itself. The robust estimator (MCD, which works on 70% of the points) detects them all, even at 30%. In theory, it cannot tolerate more contamination than the share of points it excludes (here 30%): beyond that, its "clean" subset would itself contain contaminating points.

### Application 6.3 — Nearest neighbors and LOF (sections 6.2.3 and 6.2.4)

**Goal.** Choose the number of neighbors on the validation set, measure the effect of standardization and of the size of the reference sample, write the LOF "by hand" and check it, then tune the LOF.

**Step 1: choose $k$ on the validation set, with and without standardization.** For each $k$, the average precision on the validation set (used to choose) and on the test set (used to judge):

```python
from sklearn.neighbors import NearestNeighbors

def grid_knn(Z_ref, Z_v, Z_t, ks=(1, 5, 10, 30, 100)):
    nn = NearestNeighbors(n_neighbors=max(ks)).fit(Z_ref)
    dv, dt = nn.kneighbors(Z_v)[0], nn.kneighbors(Z_t)[0]
    return pd.DataFrame({"k": ks, "validation AP": [average_precision_score(y_val, dv[:, :k].mean(axis=1)) for k in ks],
                         "test AP": [average_precision_score(y_test, dt[:, :k].mean(axis=1)) for k in ks]}).round(3)

standard = grid_knn(Z_train[reference], Z_val, Z_test)
raw = grid_knn(X_train.values[reference], X_train.values[valid], X_test.values)
k_knn = int(standard.loc[standard["validation AP"].idxmax(), "k"])
print("standardized features\n", standard.to_string(index=False), "\nraw features\n", raw.to_string(index=False), "\nk chosen:", k_knn)
```
<!--output-->
```text
standardized features
   k  validation AP  test AP
  1          0.261    0.303
  5          0.350    0.411
 10          0.382    0.444
 30          0.400    0.460
100          0.399    0.448 
raw features
   k  validation AP  test AP
  1          0.279    0.402
  5          0.355    0.486
 10          0.386    0.503
 30          0.426    0.511
100          0.446    0.508 
k chosen: 30
```

**Reading the results.** The validation set selects $k=30$ (AP of 0.400; $k=100$ gives 0.399) and the test set ranks the settings in the same order. Another result: on the **raw features**, the neighbors do better for every $k$ (0.511 for $k=30$, against 0.460 with standardization). One hypothesis explains this gap: standardization multiplies the two binary features (foreign IP, unknown device), with standard deviations 0.20 and 0.30, by 5 and 3.3, whereas the other features, with standard deviations between 0.56 and 1.22, change much less. Let us check it by standardizing **only** the continuous features:

```python
binary = [list(X.columns).index(c) for c in ("foreign_ip", "unknown_device")]
Z_mixed_train, Z_mixed_test = Z_train.copy(), Z_test.copy()
Z_mixed_train[:, binary] = X_train.values[:, binary]; Z_mixed_test[:, binary] = X_test.values[:, binary]    # binary features left as 0/1
d = NearestNeighbors(n_neighbors=k_knn).fit(Z_mixed_train[reference]).kneighbors(Z_mixed_test)[0].mean(axis=1)
print("test AP, continuous features standardized and binary ones as 0/1:", round(float(average_precision_score(y_test, d)), 3))
```
<!--output-->
```text
test AP, continuous features standardized and binary ones as 0/1: 0.513
```

The result (see the output) is of the same order as that of the raw features: the hypothesis is confirmed. The moral: **mechanically standardizing every column is not always neutral**, especially with rare binary features.

**Step 2: the size of the reference sample.** Comparing each order with a larger sample takes more time; what do we gain?

```python
rng_r = np.random.default_rng(1)
for size in (500, 2000, 5000, 10000, 20000):
    idx = rng_r.choice(len(Z_train), size, replace=False)
    d = NearestNeighbors(n_neighbors=k_knn).fit(Z_train[idx]).kneighbors(Z_test)[0].mean(axis=1)
    print(f"reference of {size:6,d} orders: test AP = {average_precision_score(y_test, d):.3f}")
```
<!--output-->
```text
reference of    500 orders: test AP = 0.370
reference of  2,000 orders: test AP = 0.458
reference of  5,000 orders: test AP = 0.465
reference of 10,000 orders: test AP = 0.468
reference of 20,000 orders: test AP = 0.476
```

**Step 3: the LOF written by hand.** A function that computes the LOF for points of any dimension, with the definitions of section 6.2.4 ($k$-distance, reachability distance, local density), checked against `scikit-learn` on 60 random points.

```python
from sklearn.neighbors import LocalOutlierFactor

def lof_by_hand(P, k):
    D = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(axis=2))
    order = np.argsort(D, axis=1)
    neighbors = order[:, 1:k + 1]                                 # the k nearest neighbors (without the point itself)
    kdist = D[np.arange(len(P)), order[:, k]]                     # k-distance of each point
    reach = np.maximum(kdist[neighbors], np.take_along_axis(D, neighbors, axis=1))   # reachability distance to each neighbor
    lrd = 1 / reach.mean(axis=1)                                  # local reachability density
    return lrd[neighbors].mean(axis=1) / lrd

P = np.random.default_rng(2).normal(size=(60, 2))
gap = np.abs(lof_by_hand(P, 5) + LocalOutlierFactor(n_neighbors=5).fit(P).negative_outlier_factor_).max()
print("largest gap with scikit-learn:", float(gap))
```
<!--output-->
```text
largest gap with scikit-learn: 3.012434746096915e-10
```

**Step 4: the LOF on the transactions, tuned on the validation set.**

```python
rows = []
for k in (10, 30, 100, 300):
    lof = LocalOutlierFactor(n_neighbors=k, novelty=True).fit(Z_train[reference])
    rows.append(dict(k=k, AP_validation=average_precision_score(y_val, -lof.score_samples(Z_val)), score_test=-lof.score_samples(Z_test)))
k_lof = max(rows, key=lambda r: r["AP_validation"])["k"]
for r in rows:
    print(f"k = {r['k']:3d}: validation AP {r['AP_validation']:.3f} |", evaluate(f"LOF k={r['k']}", r["score_test"]))
print("k chosen on the validation set:", k_lof)
```
<!--output-->
```text
k =  10: validation AP 0.114 | {'AUC': 0.886, 'AP': 0.113, 'precision': 0.183, 'recall1': 0.309, 'recall2': 0.123}
k =  30: validation AP 0.243 | {'AUC': 0.945, 'AP': 0.306, 'precision': 0.322, 'recall1': 0.432, 'recall2': 0.354}
k = 100: validation AP 0.408 | {'AUC': 0.956, 'AP': 0.471, 'precision': 0.444, 'recall1': 0.58, 'recall2': 0.508}
k = 300: validation AP 0.433 | {'AUC': 0.944, 'AP': 0.492, 'precision': 0.411, 'recall1': 0.519, 'recall2': 0.492}
k chosen on the validation set: 300
```

**Reading the results.** The LOF is **extremely sensitive** to $k$: on the validation set, the average precision goes from 0.114 ($k=10$) to 0.243 ($k=30$), 0.408 ($k=100$), then 0.433 ($k=300$); the test set ranks the settings in the same order (0.113, 0.306, 0.471, 0.492). At $k=300$, the LOF finds 52% of the type 1 frauds and 49% of those of type 2, and its AP beats that of the plain neighbors (0.460). The best $k$ is at the edge of the grid: try $k=500$ or $1{,}000$ (left to the reader) and see whether the curve levels off.

### Application 6.4 — An isolation forest written by hand (section 6.3)

**Goal.** Build isolation trees with a few lines of `numpy`, assemble them into a forest, compute the score $s=2^{-E[h]/c(n)}$, and compare with `scikit-learn`.

**Step 1: an isolation tree.** At each node, we draw a variable at random, then a uniform cut between its minimum and its maximum, until the points are isolated or the maximum height is reached. A node is a quadruple (variable, cut, left child, right child); a leaf is the number of points it contains.

```python
def c_of_n(n):
    return 0.0 if n <= 1 else (1.0 if n == 2 else 2 * (np.log(n - 1) + 0.5772156649) - 2 * (n - 1) / n)

def tree(P, max_height, rng, h=0):
    if h >= max_height or len(P) <= 1:
        return len(P)                                             # leaf: number of points left
    j = rng.integers(P.shape[1]); low, high = P[:, j].min(), P[:, j].max()
    if low == high:
        return len(P)
    cut = rng.uniform(low, high); left = P[:, j] < cut
    return (j, cut, tree(P[left], max_height, rng, h + 1), tree(P[~left], max_height, rng, h + 1))
```

**Step 2: the isolation depth of each point.** For a leaf that still contains $m>1$ points (maximum height reached), we add $c(m)$, the average length expected to finish isolating them.

```python
def depths(node, P, h=0):
    if not isinstance(node, tuple):
        return np.full(len(P), h + c_of_n(node))
    j, cut, l, r = node
    mask = P[:, j] < cut; out = np.empty(len(P))
    out[mask] = depths(l, P[mask], h + 1); out[~mask] = depths(r, P[~mask], h + 1)
    return out

# small test: the 8 values of the book (section 6.3.1)
v = np.array([[2], [3], [3.5], [4], [4.5], [5], [5.5], [30.]]); rng = np.random.default_rng(0)
avg = np.mean([depths(tree(v, 8, rng), v) for _ in range(3000)], axis=0)
print("average cuts:", dict(zip([2, 3, 3.5, 4, 4.5, 5, 5.5, 30], avg.round(2))))
```
<!--output-->
```text
average cuts: {2: np.float64(3.0), 3: np.float64(4.21), 3.5: np.float64(4.68), 4: np.float64(4.77), 4.5: np.float64(4.66), 5: np.float64(4.35), 5.5: np.float64(3.54), 30: np.float64(1.13)}
```

**Step 3: the forest, the score, and the comparison with `scikit-learn`.** 100 trees of 256 points, maximum height $\lceil\log_2 256\rceil=8$.

```python
from scipy.stats import spearmanr
from sklearn.ensemble import IsolationForest

rng = np.random.default_rng(0); psi = 256
forest = [tree(Z_train[rng.choice(len(Z_train), psi, replace=False)], 8, rng) for _ in range(100)]
expected_h = np.mean([depths(a, Z_test) for a in forest], axis=0)
score_by_hand = 2 ** (-expected_h / c_of_n(psi))
score_sk = -IsolationForest(n_estimators=100, max_samples=psi, random_state=0).fit(Z_train).score_samples(Z_test)
print("my forest   :", evaluate("Isolation forest (by hand)", score_by_hand))
print("scikit-learn:", evaluate("Isolation forest (sklearn)", score_sk))
print("rank correlation between the two scores:", round(float(spearmanr(score_by_hand, score_sk)[0]), 3), "| average score of a normal order:", round(float(score_by_hand[y_test == 0].mean()), 3))
```
<!--output-->
```text
my forest   : {'AUC': 0.935, 'AP': 0.325, 'precision': 0.306, 'recall1': 0.111, 'recall2': 0.708}
scikit-learn: {'AUC': 0.924, 'AP': 0.293, 'precision': 0.278, 'recall1': 0.099, 'recall2': 0.646}
rank correlation between the two scores: 0.968 | average score of a normal order: 0.462
```

**Reading the results.** Our forest of 100 trees reaches an average precision of 0.325 and that of `scikit-learn`, also with 100 trees, 0.293: the ranks of the scores are highly correlated (0.968) but not identical, because the two forests draw different variables and cuts. The gap of 0.03 is of the order of the **random noise** of a forest of 100 trees: two forests built in the same way with different seeds do not give exactly the same detector. Both find mostly type 2 (71% and 65%) and little of type 1 (11% and 10%). The average score of a normal order is 0.462, close to the 0.5 that the theory predicts for an average point.

**Step 4: which threshold are we talking about?** By computing the score on the training set (without labels), we get the distribution of the "normal" scores; setting a contamination $c$ means taking the $1-c$ quantile of this distribution as the threshold.

```python
expected_train = np.mean([depths(a, Z_train[:10000]) for a in forest], axis=0)
score_train = 2 ** (-expected_train / c_of_n(psi))
for c in (0.005, 0.0081, 0.02, 0.05):
    threshold = np.quantile(score_train, 1 - c); flag = score_by_hand >= threshold
    print(f"contamination {c:6.4f}: threshold {threshold:.3f}, {flag.sum():5d} alerts, precision {y_test[flag].mean():.3f}, recall {y_test[flag].sum() / y_test.sum():.3f}")
```
<!--output-->
```text
contamination 0.0050: threshold 0.609,   109 alerts, precision 0.413, recall 0.308
contamination 0.0081: threshold 0.598,   158 alerts, precision 0.335, recall 0.363
contamination 0.0200: threshold 0.572,   367 alerts, precision 0.188, recall 0.473
contamination 0.0500: threshold 0.546,   910 alerts, precision 0.103, recall 0.644
```

**Reading the results.** The number of alerts follows the chosen contamination (158 alerts for 0.0081, 367 for 0.02, and 910 for 0.05, out of 18,000 orders). The more alerts we raise, the more recall increases (from 31% to 64%) and the more precision collapses (from 41% to 10%): setting the contamination means choosing a point on this curve, and therefore an alert budget.

### Application 6.5 — Autoencoder and PCA (section 6.4)

**Goal.** Check numerically that a linear autoencoder behaves like a PCA, examine the convergence of a network, test the hypothesis that the instability comes from training that is too short, and reproduce the book's **procedure for choosing on a validation set**.

**Step 1: a linear autoencoder is a one-component PCA.** An `MLPRegressor` with one hidden layer of a single neuron and an identity activation, trained to reconstruct its inputs, computes a linear projection onto a line. Its reconstruction error should therefore look like that of the one-component PCA:

```python
from sklearn.decomposition import PCA
from sklearn.neural_network import MLPRegressor

pca1 = PCA(n_components=1).fit(Z_train)
err_pca = ((Z_test - pca1.inverse_transform(pca1.transform(Z_test))) ** 2).sum(axis=1)
ae_lin = MLPRegressor(hidden_layer_sizes=(1,), activation="identity", max_iter=500, random_state=0).fit(Z_train[reference], Z_train[reference])
err_ae = ((ae_lin.predict(Z_test) - Z_test) ** 2).sum(axis=1)
print("correlation between the two reconstruction errors:", round(float(np.corrcoef(err_pca, err_ae)[0, 1]), 3))
print("PCA (1 component)     :", evaluate("PCA 1 component", err_pca))
print("linear autoencoder    :", evaluate("Linear AE (1 neuron)", err_ae))
```
<!--output-->
```text
correlation between the two reconstruction errors: 1.0
PCA (1 component)     : {'AUC': 0.946, 'AP': 0.391, 'precision': 0.311, 'recall1': 0.198, 'recall2': 0.615}
linear autoencoder    : {'AUC': 0.945, 'AP': 0.386, 'precision': 0.322, 'recall1': 0.198, 'recall2': 0.646}
```

**Reading the results.** The two reconstruction errors have a correlation above 0.999 and give the same average precision (0.39): the linear autoencoder trained by gradient descent recovers PCA, as the Eckart-Young theorem predicts (exercise 6.10).

**Step 2: convergence.** The book trains the networks for only 100 iterations; have they converged? The loss curve and the number of iterations performed give the answer:

```python
ae = MLPRegressor(hidden_layer_sizes=(6, 3, 6), activation="tanh", max_iter=100, random_state=0).fit(Z_train[reference], Z_train[reference])
fig, ax = plt.subplots(figsize=(6.5, 3.4))
ax.plot(ae.loss_curve_, color=style.BLUE); ax.set_yscale("log")
ax.set_xlabel("iteration (epoch)"); ax.set_ylabel("training loss (log scale)")
plt.tight_layout(); plt.savefig("figures/ch06-workbook-loss.png", dpi=200, bbox_inches="tight"); plt.close()
print("iterations performed:", ae.n_iter_, "out of 100 allowed | final loss:", round(float(ae.loss_curve_[-1]), 4), "| 10 iterations earlier:", round(float(ae.loss_curve_[-11]), 4))
```
<!--output-->
```text
iterations performed: 100 out of 100 allowed | final loss: 0.2699 | 10 iterations earlier: 0.271
```

![Training loss of the (6, 3, 6) autoencoder over the iterations, on a logarithmic scale.](figures/ch06-workbook-loss.png)

**Step 3: does the instability come from training that is too short?** For two architectures that are unstable in the book, we compare 100 and 400 iterations, on three seeds. *Note: this examination uses the test set to study a phenomenon, not to choose a setting.*

```python
def ap_ae(h, iters, seed):
    r = MLPRegressor(hidden_layer_sizes=h, activation="tanh", max_iter=iters, random_state=seed).fit(Z_train[reference], Z_train[reference])
    return average_precision_score(y_test, ((r.predict(Z_test) - Z_test) ** 2).sum(axis=1))

for h in ((5,), (16, 8, 16)):
    for iters in (100, 400):
        aps = [ap_ae(h, iters, g) for g in range(3)]
        print(f"{str(h):12s} {iters:3d} iterations: AP by seed {np.round(aps, 3)}, mean {np.mean(aps):.3f}")
```
<!--output-->
```text
(5,)         100 iterations: AP by seed [0.068 0.176 0.109], mean 0.117
(5,)         400 iterations: AP by seed [0.067 0.176 0.109], mean 0.117
(16, 8, 16)  100 iterations: AP by seed [0.135 0.127 0.087], mean 0.116
(16, 8, 16)  400 iterations: AP by seed [0.135 0.127 0.091], mean 0.118
```

**Reading the results.** By the end of the 100 iterations allowed, the loss of the (6, 3, 6) autoencoder is hardly decreasing any more (0.2699 against 0.2710 ten iterations earlier). And allowing 400 iterations for the two worst architectures does **not** change their average precision (0.117 in both cases for (5,); 0.116 then 0.118 for (16, 8, 16)): the instability observed in the book therefore does not come from training that is too short. Each network converges to a solution that depends on its initialization.

**Step 4: choose the architecture on the validation set.** The book's procedure in miniature: three architectures, three seeds, a committee of three networks; we choose on the validation set and judge on the test set.

```python
def committee(h, seeds=(0, 1, 2)):
    sv, st = [], []
    for g in seeds:
        r = MLPRegressor(hidden_layer_sizes=h, activation="tanh", max_iter=100, random_state=g).fit(Z_train[reference], Z_train[reference])
        ev = ((r.predict(Z_val) - Z_val) ** 2).sum(axis=1); et = ((r.predict(Z_test) - Z_test) ** 2).sum(axis=1)
        sv.append((ev - ev.mean()) / ev.std()); st.append((et - ev.mean()) / ev.std())          # scale set on the validation set
    return np.mean(sv, axis=0), np.mean(st, axis=0)

result = {h: committee(h) for h in ((3,), (6, 3, 6), (10, 5, 10))}
for h, (sv, st) in result.items():
    print(f"{str(h):10s} validation AP {average_precision_score(y_val, sv):.3f} | test AP {average_precision_score(y_test, st):.3f}")
choice = max(result, key=lambda h: average_precision_score(y_val, result[h][0]))
print("architecture chosen on the validation set:", choice)
```
<!--output-->
```text
(3,)       validation AP 0.241 | test AP 0.256
(6, 3, 6)  validation AP 0.452 | test AP 0.484
(10, 5, 10) validation AP 0.183 | test AP 0.201
architecture chosen on the validation set: (6, 3, 6)
```

**Reading the results.** The committee of three (6, 3, 6) networks clearly beats the other two architectures, both on the validation set (0.452 against 0.241 and 0.183) and on the test set (0.484 against 0.256 and 0.201): the validation set points to the right architecture.

### Application 6.6 — Sorting the alerts: combining the detectors (section 6.4.5)

**Goal.** Compare what three detectors from different families find, test some combinations, use the unsupervised scores as **features of a supervised model**, and translate the whole thing into dollars.

**Step 1: three detectors, fitted without labels on the reference sample.** The distances to the neighbors, the isolation forest, and a committee of four (6, 3, 6) autoencoders. Since none of them has seen the orders of the validation set, we can compute their scores there without bias.

```python
from sklearn.ensemble import IsolationForest

neighbors = NearestNeighbors(n_neighbors=k_knn).fit(Z_train[reference])    # k_knn: chosen in application 6.3
iso = IsolationForest(n_estimators=200, random_state=0).fit(Z_train[reference])
s_val, s_test = {}, {}
for name, Z, out in (("validation", Z_val, s_val), ("test", Z_test, s_test)):
    out["neighbors"] = neighbors.kneighbors(Z)[0].mean(axis=1)
    out["isolation"] = -iso.score_samples(Z)
sv, st = committee((6, 3, 6), seeds=(0, 1, 2, 3))
s_val["autoencoder"], s_test["autoencoder"] = sv, st
for name in s_test:
    print(f"{name:13s}", evaluate(name, s_test[name]))
```
<!--output-->
```text
neighbors     {'AUC': 0.959, 'AP': 0.46, 'precision': 0.367, 'recall1': 0.259, 'recall2': 0.692}
isolation     {'AUC': 0.935, 'AP': 0.332, 'precision': 0.289, 'recall1': 0.111, 'recall2': 0.662}
autoencoder   {'AUC': 0.962, 'AP': 0.526, 'precision': 0.478, 'recall1': 0.519, 'recall2': 0.677}
```

**Step 2: do they overlap?** If two detectors find the same orders, combining them adds nothing. We measure the overlap of their 180 alerts (Jaccard index: size of the intersection divided by the size of the union):

```python
alerts = {name: set(np.argsort(-s)[:budget]) for name, s in s_test.items()}
for a, b in (("neighbors", "isolation"), ("neighbors", "autoencoder"), ("isolation", "autoencoder")):
    inter = len(alerts[a] & alerts[b])
    print(f"{a:10s} and {b:13s}: {inter:3d} alerts in common, Jaccard = {inter / len(alerts[a] | alerts[b]):.2f}")
```
<!--output-->
```text
neighbors  and isolation    : 133 alerts in common, Jaccard = 0.59
neighbors  and autoencoder  : 119 alerts in common, Jaccard = 0.49
isolation  and autoencoder  :  85 alerts in common, Jaccard = 0.31
```

**Reading the results.** The neighbors and the isolation forest overlap a lot (133 alerts in common out of 180, Jaccard of 0.59): they largely flag the same orders, so combining them will not add much. The isolation forest and the autoencoder overlap much less (85 alerts in common, Jaccard of 0.31): they are more complementary.

**Step 3: some combinations.** The mean rank of two or three detectors, or the maximum of the ranks (an alert as soon as one detector finds the order very suspicious).

```python
from scipy.stats import rankdata
rank = {name: rankdata(s) / len(s) for name, s in s_test.items()}
combos = {"mean rank (3)": sum(rank.values()) / 3, "mean rank (neighbors + autoencoder)": (rank["neighbors"] + rank["autoencoder"]) / 2,
          "maximum rank (3)": np.maximum.reduce(list(rank.values()))}
for name, s in combos.items():
    print(f"{name:38s}", evaluate(name, s))
```
<!--output-->
```text
mean rank (3)                          {'AUC': 0.957, 'AP': 0.435, 'precision': 0.356, 'recall1': 0.259, 'recall2': 0.662}
mean rank (neighbors + autoencoder)    {'AUC': 0.962, 'AP': 0.507, 'precision': 0.439, 'recall1': 0.444, 'recall2': 0.662}
maximum rank (3)                       {'AUC': 0.96, 'AP': 0.497, 'precision': 0.439, 'recall1': 0.407, 'recall2': 0.708}
```

**Reading the results.** No combination beats the autoencoder alone (average precision of 0.526). The best one, the mean rank of the neighbors and the autoencoder (0.507), comes close; the mean of all three (0.435) is dragged down by the isolation forest, which is clearly weaker. Combining only helps if the members are of comparable quality.

**Step 4: the unsupervised scores as features of a supervised model.** We train a gradient boosting model **on the validation set** (32,000 labeled orders, which were used neither to fit the detectors nor to judge them), with the ten features alone, or with the ten features plus the three scores. With only a few hundred frauds, the tuning of the model matters, and we choose it by **5-fold cross-validation on the validation set**, without looking at the test set.

```python
from sklearn.model_selection import StratifiedKFold, cross_val_predict

X_val_df, X_test_df = X_train.iloc[valid].reset_index(drop=True), X_test.reset_index(drop=True)
plus = lambda X_, s: X_.assign(**{f"score_{k}": v for k, v in s.items()})
datasets = {"features alone": (X_val_df, X_test_df), "features + 3 scores": (plus(X_val_df, s_val), plus(X_test_df, s_test))}
settings = {"free depth": {}, "depth 3": dict(max_depth=3, learning_rate=0.05)}
cv = StratifiedKFold(5, shuffle=True, random_state=0); rows = []
for nd, (A, _) in datasets.items():
    for ns, kw in settings.items():
        m = HistGradientBoostingClassifier(class_weight="balanced", max_iter=150, random_state=0, **kw)
        p_cv = cross_val_predict(m, A, y_val, cv=cv, method="predict_proba")[:, 1]
        rows.append(dict(dataset=nd, setting=ns, cross_validated_AP=round(float(average_precision_score(y_val, p_cv)), 3)))
res_cv = pd.DataFrame(rows); print(res_cv.to_string(index=False))
```
<!--output-->
```text
            dataset    setting  cross_validated_AP
     features alone free depth               0.537
     features alone    depth 3               0.595
features + 3 scores free depth               0.426
features + 3 scores    depth 3               0.498
```

```python
best = res_cv.loc[res_cv["cross_validated_AP"].idxmax()]
A, B = datasets[best["dataset"]]
sup_chosen = HistGradientBoostingClassifier(class_weight="balanced", max_iter=150, random_state=0, **settings[best["setting"]]).fit(A, y_val)
score_sup = sup_chosen.predict_proba(B)[:, 1]
print("chosen by cross-validation:", dict(best[["dataset", "setting"]]))
print("on the test set:", evaluate("GBM chosen by cross-validation", score_sup))
```
<!--output-->
```text
chosen by cross-validation: {'dataset': 'features alone', 'setting': 'depth 3'}
on the test set: {'AUC': 0.957, 'AP': 0.655, 'precision': 0.511, 'recall1': 0.654, 'recall2': 0.6}
```

**Reading the results.** Cross-validation is clear: **the three scores do not help** the supervised model (average precision of 0.426 with the scores against 0.537 without, at free depth; 0.498 against 0.595 with trees of depth 3). We therefore keep the features alone with trees of depth 3, which reach 0.655 on the test set, as much as the book's model trained on the 42,000 orders (0.646), although this one has seen only 32,000. Why do the scores add nothing? A plausible explanation, which we have not tested, is that they are functions of the same ten features, which gradient boosting already exploits directly, and that three more features increase the risk of overfitting with only 246 frauds to learn from. Remember the **method** (tune by cross-validation before looking at the test set) more than the result.

**Step 5: in dollars.** For each method, the total cost at the budget of 180 alerts (missed frauds plus \$4 per check), and the saving as a percentage of the cost without a detector:

```python
without = (y_test * amount_test).sum()
line = lambda name, s: f"{name:34s} ${cost_curve(s, 4.0)[budget - 1]:6,.0f}  ({100 * (1 - cost_curve(s, 4.0)[budget - 1] / without):3.0f}% saved)"
for name, s_ in [("gradient boosting (training set)", score_gbm), ("GBM chosen by cross-validation", score_sup),
                 ("neighbors", s_test["neighbors"]), ("isolation forest", s_test["isolation"]), ("autoencoder (committee of 4)", s_test["autoencoder"]),
                 ("mean rank (3)", combos["mean rank (3)"])]:
    print(line(name, s_))
```
<!--output-->
```text
gradient boosting (training set)   $ 5,230  ( 64% saved)
GBM chosen by cross-validation     $ 6,018  ( 58% saved)
neighbors                          $ 8,932  ( 38% saved)
isolation forest                   $10,205  ( 29% saved)
autoencoder (committee of 4)       $ 6,572  ( 54% saved)
mean rank (3)                      $ 8,697  ( 40% saved)
```

## Exercises

### Exercise 6.1 ⭐ — Two detectors, one accuracy (section 6.1.3)

Out of 5,000 orders, 40 of which are fraudulent, detector A never raises an alert; detector B raises 60 alerts, 30 of which are real frauds. Compute the accuracy, precision, recall, and F1 score of each one. What do you notice?

### Exercise 6.2 ⭐ — Average precision by hand (section 6.1.5)

A detector ranks eight orders from the most suspicious to the least suspicious; the labels in this order are: fraud, normal, fraud, normal, normal, fraud, normal, normal (3 frauds out of 8). (a) Give the precision and the recall after 1, 3, and 6 alerts. (b) Compute the average precision (AP) as the mean of the precisions at the ranks of the frauds.

### Exercise 6.3 ⭐⭐ — Base rate and Bayes' theorem (section 6.1.3)

In a shop, 0.5% of the orders are fraudulent. A detector finds 90% of the frauds and raises a false alarm on 2% of the normal orders. (a) What is the probability that an alert is a real fraud? (b) What false alarm rate would be needed for half of the alerts to be correct (with recall unchanged)?

### Exercise 6.4 ⭐⭐ — How many alerts should we handle? (section 6.1.6)

A missed fraud costs \$70 on average; a check costs \$5. On a dataset with 100 frauds, a detector finds 40 of them in its first 100 alerts, 60 in the first 200, 70 in the first 300, 75 in the first 400, and 78 in the first 500. (a) Compute the total cost for each number of alerts. (b) Below what marginal precision does an additional alert stop being worth it? Check it on the blocks of 100 alerts.

### Exercise 6.5 ⭐ — Classical z-score versus robust z-score (section 6.2.1)

The amounts (in \$) of one account are 20, 22, 21, 19, 23, 20, 21, 22, and 95. Compute the z-score of 95 with the mean and the standard deviation, then with the median and the MAD. Which one flags the order?

### Exercise 6.6 ⭐⭐ — Mahalanobis by hand (section 6.2.2)

Two standardized variables have correlation $\rho=0.6$. Compute the squared Mahalanobis distance of the points $A=(1,1)$, $B=(1,-1)$, and $C=(2,0)$, and compare it with their squared Euclidean distance. Which ones exceed the threshold of the $\chi^2$ with 2 degrees of freedom at the 95% level (5.99)?

### Exercise 6.7 ⭐⭐ — LOF on five points (section 6.2.4)

Five points on a line are at positions $0,\ 1,\ 2.2,\ 3.5,\ 9$. With $k=2$, compute for each point its $2$-distance, its neighbors, its local reachability density, then its LOF. Which point is the most abnormal?

### Exercise 6.8 ⭐ — The constant $c(n)$ and the isolation score (section 6.3.2)

For $n=16$ points, compute $c(16)$, then the anomaly score of a point isolated in 3 cuts on average, of another isolated in 6 cuts, and of a point whose average length is $c(16)$. Which ones are considered abnormal (score above 0.5)?

### Exercise 6.9 ⭐⭐ — Contamination and threshold (section 6.3.4)

Out of 1,000 orders, 8 are fraudulent. The contamination of an isolation forest is set to 2%, which raises 20 alerts; 60% of the frauds are found among them. (a) What is the precision? (b) The contamination is now set to 5%: 50 alerts, 85% of the frauds found. Compute the precision. (c) In real life, what should guide the choice of the contamination?

### Exercise 6.10 ⭐⭐⭐ — A linear autoencoder is a PCA (section 6.4.2)

Let $X$ be a centered table with $n$ rows and $p$ columns, with singular value decomposition $X=U\Sigma V^\top$. (a) Show that the rank-$q$ approximation of $X$ in the least squares sense is $XV_qV_q^\top$, where $V_q$ contains the first $q$ columns of $V$, and that the total error is $\sum_{j>q}\sigma_j^2$. (b) Show that the reconstruction error of a row $x_i$ is $\lVert x_i\rVert^2-\lVert V_q^\top x_i\rVert^2$. (c) Check these two results numerically on a simulated table.

### Exercise 6.11 ⭐⭐ — Why limit the bottleneck? (section 6.4.3)

We have 1,000 normal points of two correlated variables ($\rho=0.9$) and 10 anomalies placed against the correlation. We train two linear autoencoders (identity activation): one with a bottleneck of one neuron, one with a bottleneck of two neurons. (a) What do you predict, **in theory**, for the average reconstruction error of the normal points and of the anomalies, in each case? (b) Check by simulation, with two optimizers: the default solver (`adam`, by gradient descent) and the `lbfgs` solver (which solves the problem to high precision). What do you observe?

### Exercise 6.12 ⭐⭐⭐ — One budget, two detectors (section 6.4.5)

With the scores of the neighbors and of the isolation forest from application 6.6, compare three ways of using the 180 alerts of the budget: (a) the top 180 of the neighbors detector; (b) the top 90 of each detector (without duplicates, topping up if needed); (c) the top 180 of the mean of their ranks. Which one finds the most frauds? Explain what this shows about complementarity.

## Solutions

### Solution 6.1

Detector A: $TP=0$, $FP=0$, $FN=40$, $TN=4{,}960$. Accuracy $4{,}960/5{,}000=99.2\%$; precision undefined (no alert); recall $0$.
Detector B: $TP=30$, $FP=30$, $FN=10$, $TN=4{,}930$. Accuracy $(30+4{,}930)/5{,}000=\mathbf{99.2\%}$; precision $30/60=50\%$; recall $30/40=75\%$; $F_1=2\times0.5\times0.75/(0.5+0.75)=0.6$.
**Both detectors have exactly the same accuracy (99.2%)**, although A is useless and B finds three quarters of the frauds. Here accuracy only measures the proportion of normal orders.

### Solution 6.2

(a) Ranks: 1 (fraud), 2 (normal), 3 (fraud), 4 and 5 (normal), 6 (fraud), 7 and 8 (normal).
After 1 alert: 1 real fraud, precision $1/1=1$, recall $1/3$. After 3: 2 frauds, precision $2/3\approx0.667$, recall $2/3$. After 6: 3 frauds, precision $3/6=0.5$, recall $3/3=1$.
(b) The precisions at the ranks of the frauds (1, 3, and 6) are $1$, $2/3$, and $1/2$: $\mathrm{AP}=(1+0.667+0.5)/3\approx\mathbf{0.722}$.

```python
print("AP by hand:", round(float(np.mean([1 / 1, 2 / 3, 3 / 6])), 4))
```
<!--output-->
```text
AP by hand: 0.7222
```

### Solution 6.3

(a) By Bayes' theorem, with $P(F)=0.005$, $P(A\mid F)=0.9$, $P(A\mid\bar F)=0.02$:
$$P(F\mid A)=\frac{0.9\times0.005}{0.9\times0.005+0.02\times0.995}=\frac{0.0045}{0.0244}\approx\mathbf{0.184}.$$
Fewer than two alerts in ten are real frauds.
(b) We want $P(F\mid A)=0.5$, that is, as many true alerts as false ones: $0.0045=0.995\,x$, hence $x\approx0.0045$: a false alarm rate of about **0.45%**, less than a quarter of the initial rate.

```python
p, rec, fpr = 0.005, 0.9, 0.02
print("precision:", round(rec * p / (rec * p + fpr * (1 - p)), 3), "| false alarm rate for 50%:", round(rec * p / (1 - p), 4))
```
<!--output-->
```text
precision: 0.184 | false alarm rate for 50%: 0.0045
```

### Solution 6.4

(a) Cost $=(100-\text{found})\times70+5\,n$:

| Alerts | Frauds found | Missed | Cost of missed frauds (\$) | Cost of checks (\$) | **Total (\$)** |
|---:|---:|---:|---:|---:|---:|
| 100 | 40 | 60 | 4,200 | 500 | **4,700** |
| 200 | 60 | 40 | 2,800 | 1,000 | **3,800** |
| 300 | 70 | 30 | 2,100 | 1,500 | **3,600** |
| 400 | 75 | 25 | 1,750 | 2,000 | **3,750** |
| 500 | 78 | 22 | 1,540 | 2,500 | **4,040** |

The minimum is at **300 alerts** (\$3,600).
(b) An additional alert brings in, on average, $p\times70$ dollars (where $p$ is the probability that it is a real fraud) and costs 5 dollars: it is worth it if $p>5/70\approx\mathbf{7.1\%}$. The blocks: from 200 to 300, 10 more frauds for 100 alerts, $p=10\%>7.1\%$: we go on; from 300 to 400, 5 more frauds, $p=5\%<7.1\%$: we stop. The optimum is indeed at 300.

### Solution 6.5

Mean: $263/9\approx29.2$; standard deviation (with $n-1$): $\approx24.7$; $z=(95-29.2)/24.7\approx\mathbf{2.66}$: **below the threshold of 3**, the order is not flagged (masking). Median: 21; absolute deviations from 21: $1,1,0,2,2,1,0,1,74$, sorted $0,0,1,1,1,1,2,2,74$, with median **1**; $\mathrm{MAD}=1$; $z^{\text{rob}}=(95-21)/(1.4826\times1)\approx\mathbf{49.9}$: the order is flagged without any ambiguity.

```python
x = np.array([20, 22, 21, 19, 23, 20, 21, 22, 95.])
print("classical z:", round(float((95 - x.mean()) / x.std(ddof=1)), 2), "| robust z:", round(float((95 - np.median(x)) / (1.4826 * np.median(np.abs(x - np.median(x))))), 1))
```
<!--output-->
```text
classical z: 2.66 | robust z: 49.9
```

### Solution 6.6

With $\rho=0.6$: $\Sigma^{-1}=\dfrac1{1-0.36}\begin{pmatrix}1&-0.6\\-0.6&1\end{pmatrix}=\dfrac1{0.64}\begin{pmatrix}1&-0.6\\-0.6&1\end{pmatrix}$. For $x=(a,b)$: $d_M^2=\dfrac{a^2-1.2ab+b^2}{0.64}$.
- $A=(1,1)$: $\dfrac{1-1.2+1}{0.64}=\dfrac{0.8}{0.64}=\mathbf{1.25}$ (squared Euclidean distance: 2);
- $B=(1,-1)$: $\dfrac{1+1.2+1}{0.64}=\dfrac{3.2}{0.64}=\mathbf{5.0}$ (squared Euclidean: 2);
- $C=(2,0)$: $\dfrac{4}{0.64}=\mathbf{6.25}$ (squared Euclidean: 4).

Only $C$ exceeds 5.99. $A$ and $B$ are at the same Euclidean distance, but $B$ goes against the positive correlation and its squared Mahalanobis distance is four times that of $A$; $B$ nevertheless stays below the threshold, and $C$, simply further from the center, crosses it.

```python
S = np.array([[1, 0.6], [0.6, 1]])
for p in [(1, 1), (1, -1), (2, 0)]:
    p = np.array(p); print(p, "Euclidean^2 =", float(p @ p), "| Mahalanobis^2 =", round(float(p @ np.linalg.inv(S) @ p), 3))
```
<!--output-->
```text
[1 1] Euclidean^2 = 2.0 | Mahalanobis^2 = 1.25
[ 1 -1] Euclidean^2 = 2.0 | Mahalanobis^2 = 5.0
[2 0] Euclidean^2 = 4.0 | Mahalanobis^2 = 6.25
```

### Solution 6.7

Distances between adjacent points: 1, 1.2, 1.3, and 5.5.

| Point | 2 neighbors | 2-distance | lrd density | LOF |
|---|---|---:|---:|---:|
| 0 | 1 and 2.2 | 2.2 | 0.588 | 0.945 |
| 1 | 0 and 2.2 | 1.2 | 0.571 | 0.988 |
| 2.2 | 1 and 3.5 | 1.3 | 0.541 | 1.015 |
| 3.5 | 2.2 and 1 | 2.5 | 0.526 | 1.056 |
| 9 | 3.5 and 2.2 | 6.8 | 0.163 | **3.281** |

(For example, for point 9, the reachability distances to 3.5 and to 2.2 are $\max\{2.5,\,5.5\}=5.5$ and $\max\{1.3,\,6.8\}=6.8$, with mean 6.15, hence $\mathrm{lrd}=1/6.15\approx0.163$; the neighbors have densities 0.526 and 0.541, and $\mathrm{LOF}=\dfrac{(0.526+0.541)/2}{0.163}\approx3.28$.) **Point 9** is the most abnormal; the other four have a LOF close to 1.

```python
from sklearn.neighbors import LocalOutlierFactor
pts = np.array([0, 1, 2.2, 3.5, 9.0]).reshape(-1, 1)
print("LOF (scikit-learn):", (-LocalOutlierFactor(n_neighbors=2).fit(pts).negative_outlier_factor_).round(3))
```
<!--output-->
```text
LOF (scikit-learn): [0.945 0.988 1.015 1.056 3.281]
```

### Solution 6.8

$c(16)=2\bigl(\ln15+0.5772\bigr)-\dfrac{2\times15}{16}=2\times3.285-1.875\approx\mathbf{4.70}$. Scores: $E[h]=3$: $2^{-3/4.70}\approx\mathbf{0.64}$; $E[h]=6$: $2^{-6/4.70}\approx\mathbf{0.41}$; $E[h]=c(16)$: $2^{-1}=\mathbf{0.5}$. Only the first point (isolated in 3 cuts on average) is considered abnormal (score > 0.5); the second, buried deeper than average, is considered very normal.

```python
c16 = 2 * (np.log(15) + 0.5772156649) - 2 * 15 / 16
print(round(float(c16), 3), [round(float(2 ** (-e / c16)), 3) for e in (3, 6, c16)])
```
<!--output-->
```text
4.696 [0.642, 0.412, 0.5]
```

### Solution 6.9

(a) 8 frauds $\times$ 60% $=4.8$ found among 20 alerts: precision $4.8/20=\mathbf{24\%}$.
(b) 8 frauds $\times$ 85% $=6.8$ found among 50 alerts: precision $6.8/50=\mathbf{13.6\%}$; recall rises from 60% to 85%, but the price is a precision almost cut in half.
(c) The contamination is not a property of the data (we do not know the true proportion of frauds): it is an **operational choice**. It should be guided by the **alert budget** we can handle and by the **cost** of a missed fraud compared with the cost of a check (section 6.1.6), ideally evaluated on a small labeled dataset.

### Solution 6.10

(a) By the Eckart-Young theorem (Volume I, section 1.1.4), the best approximation of rank $\le q$ of $X$ in the Frobenius norm is $X_q=U_q\Sigma_qV_q^\top$, with an error $\lVert X-X_q\rVert_F^2=\sum_{j>q}\sigma_j^2$. Now $XV_q=U_q\Sigma_q$ (since $V^\top V=I$), so $X_q=XV_qV_q^\top$. A linear autoencoder reconstructs $X$ by $XAB$ with $A\in\mathbb R^{p\times q}$ and $B\in\mathbb R^{q\times p}$: $AB$ has rank $\le q$, so $XAB$ does too; the best possible reconstruction is $X_q$, reached for $A=V_q$ and $B=V_q^\top$. The optimal linear autoencoder therefore projects onto the subspace of the first $q$ principal components: this is PCA.
(b) For a row $x_i$, the reconstruction is $\hat x_i=V_qV_q^\top x_i$, the orthogonal projection of $x_i$ onto the subspace spanned by $V_q$. By the Pythagorean theorem, $\lVert x_i\rVert^2=\lVert\hat x_i\rVert^2+\lVert x_i-\hat x_i\rVert^2$, and $\lVert\hat x_i\rVert^2=\lVert V_q^\top x_i\rVert^2$ (because the columns of $V_q$ are orthonormal), hence $\lVert x_i-\hat x_i\rVert^2=\lVert x_i\rVert^2-\lVert V_q^\top x_i\rVert^2$.
(c) Check:

```python
rng = np.random.default_rng(0)
A = rng.normal(size=(5, 5)); M = rng.normal(size=(300, 5)) @ A                 # a table with 5 correlated columns
M = M - M.mean(axis=0); q = 2
U, sig, Vt = np.linalg.svd(M, full_matrices=False); Vq = Vt[:q].T
total_error = ((M - M @ Vq @ Vq.T) ** 2).sum()
print("total error:", round(float(total_error), 4), "| sum of the sigma_j^2 (j > q):", round(float((sig[q:] ** 2).sum()), 4))
by_row = (M ** 2).sum(axis=1) - ((M @ Vq) ** 2).sum(axis=1)
print("largest gap on the error by row:", float(np.abs(by_row - ((M - M @ Vq @ Vq.T) ** 2).sum(axis=1)).max()))
```
<!--output-->
```text
total error: 1162.9741 | sum of the sigma_j^2 (j > q): 1162.9741
largest gap on the error by row: 1.9317880628477724e-14
```

### Solution 6.11

(a) With a bottleneck of **one neuron**, the network can only represent a line, that of the correlation: the normal points, close to this line, have a small error; the anomalies, which go against the correlation, are far from it and have a large error. With **two neurons** for two variables, the bottleneck is no longer a bottleneck: the network can represent the identity and reconstruct **all** the points, anomalies included. In theory, both errors are then **almost zero** and the anomalies are invisible.
(b) Simulation:

```python
from sklearn.neural_network import MLPRegressor
rng = np.random.default_rng(0)
normals = rng.multivariate_normal([0, 0], [[1, 0.9], [0.9, 1]], 1000)
anomalies = np.column_stack([rng.uniform(1.5, 2.5, 10), -rng.uniform(1.5, 2.5, 10)])      # against the correlation: x and y of opposite signs
for solver in ("adam", "lbfgs"):
    for q in (1, 2):
        ae = MLPRegressor(hidden_layer_sizes=(q,), activation="identity", max_iter=2000, random_state=0, solver=solver).fit(normals, normals)
        err = lambda D: ((ae.predict(D) - D) ** 2).sum(axis=1).mean()
        print(f"{solver:5s} bottleneck of {q}: error of the normal points {err(normals):.2e}, error of the anomalies {err(anomalies):.2e}")
```
<!--output-->
```text
adam  bottleneck of 1: error of the normal points 1.01e-01, error of the anomalies 7.58e+00
adam  bottleneck of 2: error of the normal points 1.59e-02, error of the anomalies 1.03e+00
lbfgs bottleneck of 1: error of the normal points 9.61e-02, error of the anomalies 7.30e+00
lbfgs bottleneck of 2: error of the normal points 1.06e-09, error of the anomalies 2.04e-08
```

**Reading the results.** With one neuron, the error of the anomalies is about 75 times that of the normal points, whatever the optimizer (7.6 against 0.10 with `adam`; 7.3 against 0.096 with `lbfgs`): the network is forced to project onto a line. With two neurons and the `lbfgs` solver, the network learns the identity: **both errors are almost zero** (of the order of $10^{-9}$ and $10^{-8}$), and the anomaly is perfectly reconstructed, hence invisible. With `adam`, on the other hand, the optimization stops before it has learned the identity: the error of the anomalies stays high (1.03 against 0.016 for the normal points) and the detector *still works*. A plausible explanation, which we have not tested, is that the direction of low variance (0.1 out of a total of 2) provides a weak gradient and is learned slowly. What is established is that **the effective capacity of a network depends on the optimization as much as on the architecture**: a bottleneck that is too wide can look harmless as long as training is insufficient, and stop being so with a better optimizer. This is one more reason to tune on a validation set.

### Solution 6.12

We reuse the scores `s_test` of application 6.6:

```python
neighbors_s, iso_s = s_test["neighbors"], s_test["isolation"]
def found(indices): return int(y_test[list(indices)].sum())
a = np.argsort(-neighbors_s)[:budget]
half = budget // 2
both = list(np.argsort(-neighbors_s)[:half])
for i in np.argsort(-iso_s):                                  # top up with the forest, without duplicates
    if len(both) >= budget: break
    if i not in both: both.append(i)
c = np.argsort(-(rankdata(neighbors_s) + rankdata(iso_s)))[:budget]
print("(a) top 180 of the neighbors            :", found(a), "frauds out of", int(y_test.sum()))
print("(b) 90 + 90 without duplicates          :", found(both))
print("(c) top 180 of the mean rank            :", found(c))
```
<!--output-->
```text
(a) top 180 of the neighbors            : 66 frauds out of 146
(b) 90 + 90 without duplicates          : 59
(c) top 180 of the mean rank            : 57
```

**Reading the results.** The top 180 alerts of the neighbors find **66** frauds out of 146, the 90 + 90 combination finds 59, and the mean rank 57: **neither combination does better than the best detector alone**. There are two reasons. First, the isolation forest is weaker than the neighbors on these data (AP of 0.33 against 0.46): giving it half of the budget takes away alerts of better quality. Second, the two detectors overlap heavily (133 alerts in common out of 180, Jaccard index of 0.59, application 6.6): the isolation forest brings few orders that the neighbors did not already have in their top 180, and combination (b) replaces ranks 91 to 180 of the neighbors with alerts from the forest, which are of lower quality. Combining requires detectors that are **comparable in quality** and **complementary** (little overlap).
