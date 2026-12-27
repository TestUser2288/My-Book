# Chapter 8: ➕ Semi-Supervised and Active Learning — exercises and applications

> 🧭 This workbook chapter goes with chapter 8 of the book (semi-supervised and active learning). You will find **eight guided applications**, where you write by hand what the book only showed (learning curves, self-training, label propagation, co-training, the active loop, the committee, sampling bias, cost), then **twelve exercises** with solutions. The data are the two datasets of the book: the **handwritten digits** (real, `load_digits`) and the **customers of the shop** (simulated, `data/customers_ml.csv`).

## Setup

The loading of the two datasets (training pool and test set, standardized features for the customers) is in `build/tools_ch08.py`. The rest, that is, everything interesting, is written here, by hand.

```python
import sys
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
import tools_ch08 as o                               # load_digits_split, load_churn, draw_labels...

Xp, Xt, yp, yt = o.load_digits_split()               # digits: pool (1,347 images) and test (450)
Xc, Xct, yc, yct = o.load_churn()                    # customers: pool (9,000) and test (3,000)
print("digits", Xp.shape, Xt.shape, "| customers", Xc.shape, Xct.shape, "| churn rate", round(yc.mean(), 3))
```
<!--output-->
```text
digits (1347, 64) (450, 64) | customers (9000, 49) (3000, 49) | churn rate 0.14
```

## Applications

### Application 8.1 — The learning curve by label budget

**Goal.** Build the baseline curve of the book (section 8.1.5) and measure how misleading a single draw is.

**Step 1: a single draw of 10 labels.** Choose 10 images at random, train, measure on the test set.

```python
rng = np.random.default_rng(0)
idx = rng.choice(len(Xp), 10, replace=False)
model = LogisticRegression(max_iter=2000).fit(Xp[idx], yp[idx])
print("classes present among the 10 labels:", len(set(yp[idx])), "out of 10 | accuracy on the test set:", round(model.score(Xt, yt), 3))
```
<!--output-->
```text
classes present among the 10 labels: 8 out of 10 | accuracy on the test set: 0.398
```

**Step 2: repeat the draw.** For each budget, 10 independent draws (seeds 100 to 109). Keep the mean, the standard deviation, the minimum and the maximum.

```python
budgets = [10, 20, 50, 100, 200, 400]
rows = []
for nl in budgets:
    scores = []
    for s in range(10):
        i = np.random.default_rng(100 + s).choice(len(Xp), nl, replace=False)
        scores.append(LogisticRegression(max_iter=2000).fit(Xp[i], yp[i]).score(Xt, yt))
    rows.append((nl, np.mean(scores), np.std(scores), np.min(scores), np.max(scores)))
tab = pd.DataFrame(rows, columns=["labels", "mean", "std", "min", "max"]).round(3)
print(tab.to_string(index=False))
```
<!--output-->
```text
 labels  mean   std   min   max
     10 0.429 0.082 0.331 0.571
     20 0.577 0.056 0.489 0.651
     50 0.782 0.042 0.729 0.844
    100 0.874 0.010 0.856 0.891
    200 0.927 0.008 0.913 0.940
    400 0.947 0.009 0.933 0.960
```

**Step 3: how many draws are needed?** The standard error of the mean of $n$ draws is $\sigma/\sqrt n$. With 10 labels and the standard deviation observed, how many draws are needed to know the mean to within ± 0.01 (one standard error)?

```python
sigma10 = tab.loc[tab["labels"] == 10, "std"].iloc[0]
print("standard deviation with 10 labels:", sigma10, "| standard error of the mean of 10 draws:", round(sigma10 / np.sqrt(10), 3))
print("draws needed for a standard error of 0.01:", int(np.ceil((sigma10 / 0.01) ** 2)))
```
<!--output-->
```text
standard deviation with 10 labels: 0.082 | standard error of the mean of 10 draws: 0.026
draws needed for a standard error of 0.01: 68
```

**Going further.** Redo the curve with another model, for example the 3 nearest neighbors, and compare: does the baseline method change the shape of the curve?

```python
from sklearn.neighbors import KNeighborsClassifier
rows = []
for nl in (10, 20, 50, 100, 200):
    sc_lr, sc_knn = [], []
    for s in range(10):
        i = np.random.default_rng(100 + s).choice(len(Xp), nl, replace=False)
        sc_lr.append(LogisticRegression(max_iter=2000).fit(Xp[i], yp[i]).score(Xt, yt))
        sc_knn.append(KNeighborsClassifier(3).fit(Xp[i], yp[i]).score(Xt, yt))
    rows.append((nl, np.mean(sc_lr), np.mean(sc_knn)))
print(pd.DataFrame(rows, columns=["labels", "logistic", "3 neighbors"]).round(3).to_string(index=False))
```
<!--output-->
```text
 labels  logistic  3 neighbors
     10     0.429        0.312
     20     0.577        0.502
     50     0.782        0.764
    100     0.874        0.866
    200     0.927        0.930
```

### Application 8.2 — Self-training: write the loop, look at the pseudo-labels

**Goal.** Write the algorithm of section 8.2.1 without `SelfTrainingClassifier`, then look, round by round, at **how many** pseudo-labels are added and **what share is correct**.

**Step 1: the loop.** In each round: train on the labeled points, predict the unlabeled ones, add those whose confidence exceeds the threshold. We keep a record of the accuracy of the pseudo-labels, which we can compute because we know the true labels (`yp`): in a real study, this would be impossible.

```python
def self_training(X, y_part, y_true, threshold=0.9, rounds=10):
    y = y_part.copy()
    log = []
    for t in range(1, rounds + 1):
        lab = y != -1
        model = LogisticRegression(max_iter=2000).fit(X[lab], y[lab])
        free = np.where(~lab)[0]
        P = model.predict_proba(X[free])
        sure = P.max(axis=1) >= threshold
        if not sure.any():
            break
        added = free[sure]
        y[added] = model.classes_[P[sure].argmax(axis=1)]
        log.append((t, len(added), (y[added] == y_true[added]).mean()))
    return LogisticRegression(max_iter=2000).fit(X[y != -1], y[y != -1]), log
```

**Step 2: one draw of 50 labels, threshold 0.7.** (At the 0.9 threshold, this draw contains no point that is sure enough: the loop would add nothing. The 0.7 threshold lets us see the mechanism at work.)

```python
rng = np.random.default_rng(100)
idx = rng.choice(len(Xp), 50, replace=False)
y_part = np.full(len(Xp), -1)
y_part[idx] = yp[idx]
auto_model, log = self_training(Xp, y_part, yp, threshold=0.7)
alone = LogisticRegression(max_iter=2000).fit(Xp[idx], yp[idx])
print(pd.DataFrame(log, columns=["round", "pseudo-labels added", "share correct"]).round(3).to_string(index=False))
print("test accuracy: self-training", round(auto_model.score(Xt, yt), 3), "| supervised alone", round(alone.score(Xt, yt), 3))
```
<!--output-->
```text
 round  pseudo-labels added  share correct
     1                  216          1.000
     2                  402          0.978
     3                  234          0.889
     4                  120          0.550
     5                   80          0.338
     6                   43          0.326
     7                   20          0.650
     8                   10          0.800
     9                    9          1.000
    10                    8          0.875
test accuracy: self-training 0.802 | supervised alone 0.831
```

**Step 3: check against scikit-learn, then sweep the threshold over 10 draws.**

```python
from sklearn.semi_supervised import SelfTrainingClassifier
rows = []
for threshold in (0.7, 0.8, 0.9, 0.95):
    mine, sk, ba = [], [], []
    for s in range(10):
        i = np.random.default_rng(100 + s).choice(len(Xp), 50, replace=False)
        yp_ = np.full(len(Xp), -1); yp_[i] = yp[i]
        mine.append(self_training(Xp, yp_, yp, threshold)[0].score(Xt, yt))
        sk.append(SelfTrainingClassifier(LogisticRegression(max_iter=2000), threshold=threshold).fit(Xp, yp_).score(Xt, yt))
        ba.append(LogisticRegression(max_iter=2000).fit(Xp[i], yp[i]).score(Xt, yt))
    rows.append((threshold, np.mean(mine), np.mean(sk), np.mean(ba)))
print(pd.DataFrame(rows, columns=["threshold", "my loop", "scikit-learn", "supervised alone"]).round(3).to_string(index=False))
```
<!--output-->
```text
 threshold  my loop  scikit-learn  supervised alone
      0.70    0.698         0.698             0.782
      0.80    0.593         0.593             0.782
      0.90    0.706         0.706             0.782
      0.95    0.781         0.781             0.782
```

**Reading the results.** The log tells the story in two acts. In the **first two rounds**, the loop adds 216 then 402 pseudo-labels, **100% then 98% correct**: these are the easy cases, very far from the boundary. But from the **fourth round** on, the added points are only 55% correct, then 34% and 33% in rounds 5 and 6: the loop keeps adding points that it misclassifies, and they become training data. The final model (0.802) is **worse** than the supervised model alone (0.831). This is the confirmation bias of section 8.2.2. In the threshold sweep, **my loop and that of scikit-learn give exactly the same accuracies** (0.698, 0.593, 0.706, 0.781) and none of them beats the supervised model alone (0.782 on average): the 0.95 threshold catches up with it only because it adds almost nothing.

### Application 8.3 — Label propagation, from the graph to the closed form

**Goal.** Compute $F^*=(1-\alpha)(I-\alpha S)^{-1}Y$ (section 8.2.4) on a nearest-neighbor graph, check that it agrees with `LabelSpreading`, and **see** why too small a number of neighbors is catastrophic.

**Step 1: the closed form on a neighborhood graph.**

```python
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from sklearn.neighbors import kneighbors_graph

def propagation(X, y_part, k=7, alpha=0.2, n_classes=10):
    W = kneighbors_graph(X, k, mode="connectivity", include_self=False)
    W = ((W + W.T) > 0).astype(float)                       # symmetric graph
    d = np.asarray(W.sum(axis=1)).ravel()
    S = sp.diags(1 / np.sqrt(d)) @ W @ sp.diags(1 / np.sqrt(d))
    Y = np.zeros((len(X), n_classes))
    lab = y_part != -1
    Y[lab, y_part[lab]] = 1
    return spsolve((sp.eye(len(X)) - alpha * S).tocsc(), (1 - alpha) * Y), W
```

**Step 2: compare with scikit-learn.** Same draw of 50 labels as in the previous application.

```python
from sklearn.semi_supervised import LabelSpreading
F, W = propagation(Xp, y_part, k=7, alpha=0.2)
my_class = F.argmax(axis=1)
sk = LabelSpreading(kernel="knn", n_neighbors=7, alpha=0.2, max_iter=200).fit(Xp, y_part)
free = y_part == -1
print("accuracy on the unlabeled points: my solution", round((my_class[free] == yp[free]).mean(), 3),
      "| scikit-learn", round((sk.transduction_[free] == yp[free]).mean(), 3))
print("agreement between the two on the classes:", round((my_class == sk.transduction_).mean(), 3))
```
<!--output-->
```text
accuracy on the unlabeled points: my solution 0.928 | scikit-learn 0.925
agreement between the two on the classes: 0.932
```

**Step 3: is the graph connected?** A graph in several pieces has islands that the labels never reach. We count the connected components, and those that contain **no** label.

```python
from scipy.sparse.csgraph import connected_components
rows = []
for k in (3, 5, 7, 15):
    F_k, W_k = propagation(Xp, y_part, k=k)
    n_comp, comp = connected_components(W_k, directed=False)
    without_label = sum(1 for c in range(n_comp) if not (y_part[comp == c] != -1).any())
    acc = (F_k.argmax(axis=1)[free] == yp[free]).mean()
    rows.append((k, n_comp, without_label, int((~np.isin(comp, np.unique(comp[y_part != -1]))).sum()), acc))
print(pd.DataFrame(rows, columns=["k", "components", "without a label", "points not reached", "accuracy (unlabeled)"]).round(3).to_string(index=False))
```
<!--output-->
```text
 k  components  without a label  points not reached  accuracy (unlabeled)
 3           2                0                   0                 0.915
 5           2                0                   0                 0.922
 7           1                0                   0                 0.928
15           1                0                   0                 0.924
```

**Reading the results.** Our closed form and `LabelSpreading` agree on 93% of the classes and give similar accuracies on the unlabeled points (0.928 against 0.925). The difference comes from the **graph**: ours is symmetrized, that of scikit-learn is not (it also counts each point among its own $k$ neighbors). This changes everything for small $k$: our graph is **connected from $k=7$** (a single component), and even at $k=3$ or $k=5$ it has only two components, **both containing labels** (none without a label, no point left unreached). As a result, with 50 labels, our implementation reaches **0.915 already at $k=3$**. The collapse of `LabelSpreading` at $k=3$ (0.29 with 20 labels, section 8.2.5 of the book) is therefore due to the **directed** graph of scikit-learn, where 86% of the points receive no score, and not to a lack of neighbors in itself. **Lesson: symmetrize the graph**, or take $k\ge7$.

### Application 8.4 — Co-training: an instructive attempt

**Goal.** Test the co-training of section 8.2.3 on two "views" of a digit, the top half and the bottom half of the image, and see that the **assumptions** of the method are not met.

**Step 1: the two views, and what each is worth.** An 8 × 8 image is stored as 64 pixels; the first 32 are the 4 rows at the top, the next 32 those at the bottom. With 100 labels, what is each half worth on its own? And the two together?

```python
view1, view2 = slice(0, 32), slice(32, 64)
rng = np.random.default_rng(100)
idx = rng.choice(len(Xp), 100, replace=False)
a1 = LogisticRegression(max_iter=2000).fit(Xp[idx][:, view1], yp[idx]).score(Xt[:, view1], yt)
a2 = LogisticRegression(max_iter=2000).fit(Xp[idx][:, view2], yp[idx]).score(Xt[:, view2], yt)
a12 = LogisticRegression(max_iter=2000).fit(Xp[idx], yp[idx]).score(Xt, yt)
print("top half alone:", round(a1, 3), "| bottom half alone:", round(a2, 3), "| whole image:", round(a12, 3))
```
<!--output-->
```text
top half alone: 0.72 | bottom half alone: 0.722 | whole image: 0.864
```

**Step 2: the co-training loop.** In each round, each model labels the 10 unlabeled points it is most sure of, and these labels are added to the **shared** set. The final prediction multiplies the probabilities of the two models.

```python
def co_training(X, idx, y, rounds=10, add=10):
    labels = {int(i): int(y[i]) for i in idx}
    for _ in range(rounds):
        for v in (view1, view2):
            L = np.array(sorted(labels))
            m = LogisticRegression(max_iter=2000).fit(X[L][:, v], [labels[i] for i in L])
            U = np.array([i for i in range(len(X)) if i not in labels])
            P = m.predict_proba(X[U][:, v])
            best = np.argsort(-P.max(axis=1))[:add]
            for j in best:
                labels[int(U[j])] = int(m.classes_[P[j].argmax()])
    return labels

labels = co_training(Xp, idx[:30], yp)                # we start from 30 labels only
added = [i for i in labels if i not in set(idx[:30])]
print("pseudo-labels added:", len(added), "| share correct:", round(np.mean([labels[i] == yp[i] for i in added]), 3))
```
<!--output-->
```text
pseudo-labels added: 200 | share correct: 0.305
```

**Step 3: the final effect.**

```python
L = np.array(sorted(labels))
yl = np.array([labels[i] for i in L])
m1 = LogisticRegression(max_iter=2000).fit(Xp[L][:, view1], yl)
m2 = LogisticRegression(max_iter=2000).fit(Xp[L][:, view2], yl)
pred = m1.classes_[(m1.predict_proba(Xt[:, view1]) * m2.predict_proba(Xt[:, view2])).argmax(axis=1)]
base = LogisticRegression(max_iter=2000).fit(Xp[idx[:30]], yp[idx[:30]]).score(Xt, yt)
print("test accuracy: co-training", round((pred == yt).mean(), 3), "| supervised alone with the same 30 labels", round(base, 3))
```
<!--output-->
```text
test accuracy: co-training 0.376 | supervised alone with the same 30 labels 0.671
```

**Reading the results.** Each half of the image, with 100 labels, gives an accuracy of about **0.72**, against **0.86** for the whole image: each view is **informative but insufficient**. With only 30 labels, it is worse: the pseudo-labels added (200) are correct in only **30.5%** of cases, and co-training ends up at **0.376**, against **0.671** for the supervised model alone. Three reasons: (1) no view is **sufficient** on its own; (2) the two views are not **independent given the class**: they describe the same pen stroke, and when one is wrong, the other is often wrong in the same way, instead of correcting it; (3) 200 pseudo-labels that are 30% correct **drown** the 30 true labels. The assumptions of section 8.2.3 are conditions, not details.

### Application 8.5 — When graphs fail: what if we chose the features better?

**Goal.** Take up the diagnostic of section 8.2.6 (homophily) on the customers, and test an idea: build the graph not on the 49 features, but on **six** behavioral features.

**Step 1: homophily by set of features.**

```python
from sklearn.neighbors import NearestNeighbors
c = pd.read_csv("data/customers_ml.csv")
columns = ["recency_days", "orders_12m", "average_satisfaction", "support_tickets_12m", "returns_12m", "promo_share"]
X6 = c[columns].copy()
X6["average_satisfaction"] = X6["average_satisfaction"].fillna(X6["average_satisfaction"].median())
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
A6, B6, a6, b6 = train_test_split(X6.to_numpy(), c["churn_90d"].to_numpy(), test_size=0.25, random_state=0, stratify=c["churn_90d"])
A6 = StandardScaler().fit(A6).transform(A6)

def homophily(X, y, k=7):
    neighbors = NearestNeighbors(n_neighbors=k + 1).fit(X).kneighbors(X, return_distance=False)[:, 1:]
    return (y[neighbors] == y[:, None]).mean(), y[neighbors[y == 1]].mean()

for name, (X_, y_) in {"49 features": (Xc, yc), "6 behavioral features": (A6, a6)}.items():
    h, h1 = homophily(X_, y_)
    print(f"{name:22s} neighbors with the same label: {h:.3f} | among the churners, neighbors who churn: {h1:.3f}")
```
<!--output-->
```text
49 features            neighbors with the same label: 0.805 | among the churners, neighbors who churn: 0.269
6 behavioral features  neighbors with the same label: 0.822 | among the churners, neighbors who churn: 0.358
```

**Step 2: propagation on these two graphs.** Same protocol as in the book (labels drawn in proportion to the churn rate; AUC on the unlabeled customers reached), 6 draws.

```python
from sklearn.semi_supervised import LabelSpreading
from sklearn.metrics import roc_auc_score

def auc_propagation(X, y, nl, seeds=6):
    res = []
    for s in range(seeds):
        e = o.draw_labels(y, nl, np.random.default_rng(10 + s), stratified=True)
        y_p = np.full(len(X), -1); y_p[e] = y[e]
        D = LabelSpreading(kernel="knn", n_neighbors=10, alpha=0.2, max_iter=100).fit(X, y_p).label_distributions_
        z = D.sum(axis=1)
        ok = (y_p == -1) & (z > 0)
        sup = LogisticRegression(max_iter=2000).fit(X[e], y[e]).predict_proba(X[ok])[:, 1]
        res.append((roc_auc_score(y[ok], D[ok, 1] / z[ok]), roc_auc_score(y[ok], sup)))
    return np.mean(res, axis=0)

for nl in (100, 300):
    for name, (X_, y_) in {"49 features": (Xc, yc), "6 features": (A6, a6)}.items():
        p, s_ = auc_propagation(X_, y_, nl)
        print(f"{nl:3d} labels, graph on {name:11s}: AUC propagation {p:.3f} | AUC supervised (same points) {s_:.3f}")
```
<!--output-->
```text
100 labels, graph on 49 features: AUC propagation 0.527 | AUC supervised (same points) 0.727
100 labels, graph on 6 features : AUC propagation 0.646 | AUC supervised (same points) 0.782
300 labels, graph on 49 features: AUC propagation 0.577 | AUC supervised (same points) 0.787
300 labels, graph on 6 features : AUC propagation 0.681 | AUC supervised (same points) 0.810
```

**Reading the results.** With six behavioral features, the graph is a little "cleaner": the share of neighbors with the same label goes from 0.805 to 0.822, and above all, among the customers who churn, the share of neighbors who also churn goes from 0.269 to **0.358** (for a base rate of 0.14). Propagation benefits: its AUC goes from **0.527 to 0.646** (100 labels) and from **0.577 to 0.681** (300). **Choosing the features that matter helps a lot**, but it is not enough: the supervised model, evaluated on the same customers, reaches **0.782** and **0.810**. Here, the class depends on **thresholds** and **interactions** (a recency above a threshold *and* a low satisfaction, for example), which a proximity graph cannot express, whereas a supervised model can.

### Application 8.6 — The active learning loop, written by hand

**Goal.** Write the loop of section 8.3.1 with the margin strategy, and compare it with random drawing on the digits.

**Step 1: the loop.** It starts from `n0` labels drawn at random, then asks for `batch` labels in each round, until the budget is reached.

```python
def loop(X, y, Xtest, ytest, strategy, n0=10, batch=10, budget=100, seed=0):
    rng = np.random.default_rng(seed)
    labeled = list(rng.choice(len(X), n0, replace=False))
    curve = []
    while True:
        m = LogisticRegression(max_iter=1000).fit(X[labeled], y[labeled])
        curve.append((len(labeled), m.score(Xtest, ytest)))
        if len(labeled) >= budget:
            return np.array(curve)
        free = np.setdiff1d(np.arange(len(X)), labeled)
        if strategy == "random":
            chosen = rng.choice(free, batch, replace=False)
        else:
            P = np.zeros((len(free), 10))
            P[:, m.classes_] = m.predict_proba(X[free])        # classes never seen have probability 0
            srt = np.sort(P, axis=1)
            chosen = free[np.argsort(srt[:, -1] - srt[:, -2])[:batch]]   # small margin = strong hesitation
        labeled += [int(i) for i in chosen]
```

**Step 2: ten draws per strategy.**

```python
res = {st: np.array([loop(Xp, yp, Xt, yt, st, seed=s)[:, 1] for s in range(10)]) for st in ("random", "margin")}
budgets = list(range(10, 101, 10))
tab = pd.DataFrame({"labels": budgets, "random": res["random"].mean(axis=0), "margin": res["margin"].mean(axis=0)}).round(3)
print(tab.iloc[[1, 2, 4, 5, 9]].to_string(index=False))
d = res["margin"][:, 5] - res["random"][:, 5]
print("with 60 labels: mean difference", round(d.mean(), 3), "| draws where the margin wins:", int((d > 0).sum()), "out of 10")
```
<!--output-->
```text
 labels  random  margin
     20   0.572   0.584
     30   0.646   0.727
     50   0.786   0.833
     60   0.834   0.874
    100   0.888   0.927
with 60 labels: mean difference 0.04 | draws where the margin wins: 8 out of 10
```

**Going further: the batch size.** Asking for labels **one by one** should be the most efficient, but it is the least practical (one retraining per label). What do we lose with larger batches? (5 draws, budget 100.)

```python
rows = []
for batch in (1, 5, 10, 25):
    r = [loop(Xp, yp, Xt, yt, "margin", batch=batch, budget=100, seed=s)[-1, 1] for s in range(5)]
    rows.append((batch, np.mean(r)))
print(pd.DataFrame(rows, columns=["batch size", "accuracy with 100 labels"]).round(3).to_string(index=False))
```
<!--output-->
```text
 batch size  accuracy with 100 labels
          1                     0.928
          5                     0.928
         10                     0.926
         25                     0.931
```

**Reading the results.** Our loop finds the book's result again: the margin beats random with 30 labels (0.727 against 0.646), with 60 (0.874 against 0.834) and with 100 (0.927 against 0.888). But the **difference with 60 labels is 4 points** (the margin wins in 8 draws out of 10), against 7 points and 10 draws out of 10 in the book: here the initial set is drawn with other seeds, by the same generator as the random choices, so the 10 draws are not the same. The **direction** of the result is stable; its **size** depends on the details of the protocol, hence the value of repeating. As for the batch size, **nothing measurable**: 0.928 (batches of 1 or 5), 0.926 (10), 0.931 (25), differences much smaller than the variability between draws (only 5 draws). At this budget, you can ask for labels in large batches without losing anything.

### Application 8.7 — Committee and density

**Goal.** Write by hand the two criteria of sections 8.3.3 and 8.3.4, then run them in the same loop (`o.active_loop` is the loop of the previous application, with these criteria plugged into it).

**Step 1: the two scores.**

```python
def committee_score(Xl, yl, Xfree, n_members=5, seed=0):
    rng = np.random.default_rng(seed)
    votes = []
    for _ in range(n_members):
        b = rng.choice(len(Xl), len(Xl), replace=True)                    # resampling with replacement
        votes.append(LogisticRegression(max_iter=1000).fit(Xl[b], yl[b]).predict(Xfree))
    votes = np.array(votes)
    freq = np.stack([(votes == k).mean(axis=0) for k in range(10)], axis=1)
    return -(freq * np.log(freq + 1e-12)).sum(axis=1)                      # vote entropy

def density(X, n_ref=400, seed=0):
    ref = X[np.random.default_rng(seed).choice(len(X), n_ref, replace=False)]
    A = X / np.linalg.norm(X, axis=1, keepdims=True); B = ref / np.linalg.norm(ref, axis=1, keepdims=True)
    return (A @ B.T).mean(axis=1)                                          # mean cosine similarity

m = LogisticRegression(max_iter=1000).fit(Xp[:30], yp[:30])
print("maximum disagreement of the committee with 5 models:", round(committee_score(Xp[:30], yp[:30], Xp[30:], 5).max(), 3), "(ln 5 = 1.609)")
print("density: minimum", round(density(Xp).min(), 3), "| median", round(np.median(density(Xp)), 3), "| maximum", round(density(Xp).max(), 3))
```
<!--output-->
```text
maximum disagreement of the committee with 5 models: 1.609 (ln 5 = 1.609)
density: minimum 0.548 | median 0.689 | maximum 0.788
```

**Step 2: the effect of the number of members and of the density exponent.** (5 draws, 10 starting labels, batches of 10, budget 60.)

```python
def accuracy_at_60(strategy, **kw):
    r = []
    for s in range(5):
        idx0 = o.draw_labels(yp, 10, np.random.default_rng(500 + s))
        r.append(o.active_loop(Xp, yp, Xt, yt, strategy, idx0, 10, 60, seed=s, k=10, **kw)[-1, 1])
    return np.mean(r)

rows = [("random", accuracy_at_60("random")), ("margin", accuracy_at_60("margin"))]
for M in (3, 5, 15):
    rows.append((f"committee of {M} models", accuracy_at_60("committee", n_committee=M)))
for beta in (0.0, 1.0, 2.0):
    rows.append((f"entropy × density^{beta:g}", accuracy_at_60("density", beta=beta)))
print(pd.DataFrame(rows, columns=["strategy", "accuracy with 60 labels"]).round(3).to_string(index=False))
```
<!--output-->
```text
              strategy  accuracy with 60 labels
                random                    0.778
                margin                    0.880
 committee of 3 models                    0.828
 committee of 5 models                    0.823
committee of 15 models                    0.860
   entropy × density^0                    0.743
   entropy × density^1                    0.731
   entropy × density^2                    0.712
```

**Reading the results.** With 60 labels (5 draws): random drawing **0.778**, margin **0.880**. The committee is in between: **0.828** with 3 models, **0.823** with 5, **0.860** with 15. More members tend to help (15 against 3 or 5), at a proportional cost and with sampling noise that is not negligible over 5 draws. As for density, the exponent $\beta=0$ comes down to entropy alone (**0.743**, below random); $\beta=1$ gives 0.731 and $\beta=2$ gives 0.712: on the digits, **the more we weight by density, the worse it gets**, which confirms the book's finding (8.3.5).

### Application 8.8 — Sampling bias, cold start and cost

**Goal.** On the customers of the shop, reproduce the bias of section 8.3.6, correct it with a random sample, then put a dollar figure on the whole thing.

**Step 1: the least confidence strategy on the customers.** 5 draws, 40 starting labels, batches of 20, budget 300; the final model of each draw is kept.

```python
results = {}
for st in ("random", "uncertainty"):
    rows = []
    for s in range(5):
        idx0 = o.draw_labels(yc, 40, np.random.default_rng(700 + s), stratified=True)
        curve, labeled = o.active_loop(Xc, yc, Xct, yct, st, idx0, 20, 300, seed=s, k=2, metric="auc", return_labeled=True)
        m = LogisticRegression(max_iter=1000).fit(Xc[labeled], yc[labeled])
        rows.append((curve[-1, 1], yc[labeled].mean(), m.predict_proba(Xct)[:, 1].mean(), m, labeled))
    results[st] = rows
    print(f"{st:12s} AUC {np.mean([l[0] for l in rows]):.3f} | share of churners among the labeled {np.mean([l[1] for l in rows]):.3f} | mean predicted probability {np.mean([l[2] for l in rows]):.3f}")
print("true rate in the test set:", round(yct.mean(), 3))
```
<!--output-->
```text
random       AUC 0.813 | share of churners among the labeled 0.148 | mean predicted probability 0.142
uncertainty  AUC 0.829 | share of churners among the labeled 0.371 | mean predicted probability 0.077
true rate in the test set: 0.14
```

**Step 2: recalibrate with 200 more random labels.** We fit a one-variable logistic regression on the score of the model (Platt scaling).

```python
from sklearn.metrics import brier_score_loss
rows = []
for st, res in results.items():
    be, af, bb, ba = [], [], [], []
    for s, (_, _, _, m, labeled) in enumerate(res):
        free = np.setdiff1d(np.arange(len(Xc)), labeled)
        cal = np.random.default_rng(900 + s).choice(free, 200, replace=False)
        platt = LogisticRegression(C=1e6).fit(m.decision_function(Xc[cal]).reshape(-1, 1), yc[cal])
        p0 = m.predict_proba(Xct)[:, 1]
        p1 = platt.predict_proba(m.decision_function(Xct).reshape(-1, 1))[:, 1]
        be.append(p0.mean()); af.append(p1.mean()); bb.append(brier_score_loss(yct, p0)); ba.append(brier_score_loss(yct, p1))
    rows.append((st, np.mean(be), np.mean(af), np.mean(bb), np.mean(ba)))
print(pd.DataFrame(rows, columns=["strategy", "mean probability before", "after", "Brier before", "after"]).round(4).to_string(index=False))
```
<!--output-->
```text
   strategy  mean probability before  after  Brier before  after
     random                   0.1419 0.1394        0.1078 0.0994
uncertainty                   0.0771 0.1293        0.1079 0.0957
```

**Step 3: the cold start, in number of classes covered.** How many different digits do 10 images drawn at random contain, compared with the 10 medoids of a k-means?

```python
rng = np.random.default_rng(0)
at_random = np.mean([len(set(yp[rng.choice(len(Xp), 10, replace=False)])) for _ in range(1000)])
med = np.mean([len(set(yp[o.init_medoids(Xp, 10, seed=s)])) for s in range(10)])
print("classes covered: random drawing", round(at_random, 2), "| medoids", round(med, 2))
```
<!--output-->
```text
classes covered: random drawing 6.54 | medoids 9.2
```

**Step 4: the cost.** With \$4 per label, 200 calibration labels and savings of $s$ labels thanks to the active strategy, from what savings $s$ is the operation profitable **if you need calibrated probabilities**? And if you only want to rank?

```python
label_cost, calibration_labels = 4.0, 200
print("minimum savings to pay for the calibration:", calibration_labels, "labels ( $", label_cost * calibration_labels, ")")
print("if you only want to rank: any savings are worth taking (no calibration needed)")
```
<!--output-->
```text
minimum savings to pay for the calibration: 200 labels ( $ 800.0 )
if you only want to rank: any savings are worth taking (no calibration needed)
```

**Reading the results.** **Bias.** With 300 labels (5 draws), the AUC is 0.829 for least confidence and 0.813 for random. But the share of churners among the labeled customers is **0.371** (against 0.148 for random) and the mean predicted probability is **0.077** (against 0.142 for random) whereas the true rate is 0.14. **Recalibration.** With only 200 more random labels, the mean probability of the active model climbs back to **0.129** (not quite 0.14: 200 labels are not many; the book uses 300 and reaches 0.141), and its Brier score goes from 0.1079 to **0.0957**, better than that of the recalibrated random model (0.0994). **Cold start.** 10 random images cover 6.5 digits out of 10, 10 medoids cover 9.2. **Cost.** At \$4 per label, calibrating with 200 labels costs \$800: active selection must therefore save *more than 200 labels* to be profitable if you need reliable probabilities; if you only want to rank, calibration is unnecessary and any savings are worth taking.

## Exercises

### Exercise 8.1 ⭐ — One step of hard EM by hand (section 8.1.2)

One feature $x$, two classes A and B. Two labeled points: A at $-1$, B at $+0.4$. Six unlabeled points: $-2.2$, $-1.9$, $-1.5$, $+1.2$, $+1.6$, $+2.1$. (a) Where is the boundary "midway between the two labeled points"? (b) Provisionally label the six points, recompute the centers, then the boundary. (c) Does a second step change anything?

### Exercise 8.2 ⭐⭐ — How many draws? (section 8.1.5)

With 10 labels, the accuracy of a supervised model has a standard deviation of 0.082 from one draw to the next. (a) What is the standard error of the mean of 10 draws? (b) How many draws are needed to know the mean to within ± 0.01 (one standard error)? (c) Why does a **paired** comparison (same labels for both methods) generally require fewer draws?

### Exercise 8.3 ⭐⭐ — Which assumption is at stake? (section 8.1.3)

For each situation, say which of the four assumptions (smoothness, cluster, low density, manifold) is at stake, and whether it is plausible. (a) Classifying product photos as defective or not, with 30 labeled photos and 20,000 unlabeled ones, where the photos of defective products form a visually distinct cluster. (b) Predicting customer churn from 49 features of very different natures. (c) Recognizing hand gestures from sensors: the gestures form continuous trajectories in a high-dimensional space. (d) Separating two populations whose distributions overlap almost entirely.

### Exercise 8.4 ⭐ — Pseudo-labels and expected errors (section 8.2.1)

For five unlabeled points, a model gives the following confidences: $0.97$, $0.93$, $0.91$, $0.88$, $0.55$. (a) With a threshold of $0.9$, which points are pseudo-labeled? (b) If these confidences were true probabilities, how many errors would you expect among the points added? (c) On the digits, at the 0.8 threshold, the share of correct pseudo-labels was 0.73 (book, 8.2.1). What does this say about the calibration of the model?

### Exercise 8.5 ⭐⭐ — Propagation on four nodes (section 8.2.4)

A chain of four nodes $1-2-3-4$ (edges $1$–$2$, $2$–$3$, $3$–$4$, weights 1). Node 1 is labeled A, node 4 is labeled B. With $\alpha=0.5$: (a) compute the degrees and the matrix $S$; (b) compute the first round of the spreading for column A; (c) compute the closed form $F^*$ (by computer) and the classes; (d) explain the result.

### Exercise 8.6 ⭐⭐⭐ — Why propagation converges (section 8.2.4)

Show that the eigenvalues of $S=D^{-1/2}WD^{-1/2}$ have modulus at most 1, then that the recurrence $F^{(t+1)}=\alpha SF^{(t)}+(1-\alpha)Y$ converges to $(1-\alpha)(I-\alpha S)^{-1}Y$ for every $\alpha\in(0,1)$.

### Exercise 8.7 ⭐ — Three criteria, one ranking (section 8.3.2)

Three candidates, three classes: a $=(0.7,\ 0.2,\ 0.1)$, b $=(0.4,\ 0.4,\ 0.2)$, c $=(0.34,\ 0.33,\ 0.33)$. For each one, compute the least confidence, the gap between the two best classes and the entropy, then rank them from most useful to least useful according to each criterion.

### Exercise 8.8 ⭐⭐ — Equivalence with two classes (section 8.3.2)

For **two** classes, with $p=P(1\mid x)$, show that least confidence, the margin and entropy rank the points in the same order.

### Exercise 8.9 ⭐⭐ — Vote entropy (section 8.3.3)

A committee of 7 models votes among 3 classes. Compute the vote entropy for the splits $(7,0,0)$, $(4,2,1)$ and $(3,3,1)$ and rank them.

### Exercise 8.10 ⭐⭐ — A sign test (section 8.3.5)

Over 10 draws, the margin does better than random with 60 labels in all 10 draws (book, 8.3.5). Under the hypothesis "no difference", each draw gives the advantage to one strategy or the other with probability 1/2. What is the probability of such an extreme result (10 out of 10 in one direction or the other)? What do you conclude? What are the limits of this reasoning?

### Exercise 8.11 ⭐⭐⭐ — Correcting sampling bias with the proportions? (section 8.3.6)

A model is trained on a set where the share of positives is $\pi_s$ whereas the true share is $\pi$. (a) If the set was obtained by **oversampling** the positives, independently of the features $x$, show that the odds given by the model must be corrected by a factor $\dfrac{\pi/(1-\pi)}{\pi_s/(1-\pi_s)}$. (b) Check it by simulation on the customers. (c) Apply the same correction to the model trained by **active learning** (least confidence strategy, 400 labels, 38% positives). What do you observe? Explain.

### Exercise 8.12 ⭐⭐ — When is active learning profitable? (section 8.3.8)

Setting up an active loop costs, once, \$1,000 of engineering. Each project then saves 60 labels at \$4 each. (a) How many projects are needed to pay back the investment? (b) Same question if each label costs only \$0.40 and the savings are 50 labels. (c) What other cost must be counted if you need calibrated probabilities?

## Solutions

### Solution 8.1

(a) The boundary is midway between $-1$ and $0.4$: $\dfrac{-1+0.4}{2}=-0.3$.

(b) The three points on the left ($-2.2$, $-1.9$, $-1.5$) are to the left of $-0.3$: provisionally A. The three points on the right are B. New centers: $\bar x_A=\dfrac{-1-2.2-1.9-1.5}{4}=-1.65$ and $\bar x_B=\dfrac{0.4+1.2+1.6+2.1}{4}=1.325$. New boundary: $\dfrac{-1.65+1.325}{2}=-0.1625$.

(c) No point changes sides relative to $-0.1625$: the step is **stable**, the algorithm has converged. The boundary has moved from $-0.3$ to $-0.1625$, that is, closer to the middle of the gap (around $0$ if the classes are symmetric).

```python
a, b = -1.0, 0.4
U = np.array([-2.2, -1.9, -1.5, 1.2, 1.6, 2.1])
f = (a + b) / 2
for t in range(1, 4):
    A = [a] + [u for u in U if u < f]
    B = [b] + [u for u in U if u >= f]
    new_f = (np.mean(A) + np.mean(B)) / 2
    print(f"round {t}: centers", round(np.mean(A), 4), round(np.mean(B), 4), "| boundary", round(new_f, 4))
    f = new_f
```
<!--output-->
```text
round 1: centers -1.65 1.325 | boundary -0.1625
round 2: centers -1.65 1.325 | boundary -0.1625
round 3: centers -1.65 1.325 | boundary -0.1625
```

### Solution 8.2

(a) $0.082/\sqrt{10}\approx0.026$. (b) We want $0.082/\sqrt n\le0.01$, that is, $n\ge(0.082/0.01)^2=67.24$: **68 draws**. (c) When both methods receive the **same labels**, the variability due to the draw affects them both in the same way and **largely cancels out in the difference**: the standard deviation of the *difference* is generally much smaller than that of each accuracy, so fewer draws are enough to detect a gap.

```python
print("standard error for 10 draws:", round(0.082 / np.sqrt(10), 3), "| draws for 0.01:", int(np.ceil((0.082 / 0.01) ** 2)))
```
<!--output-->
```text
standard error for 10 draws: 0.026 | draws for 0.01: 68
```

### Solution 8.3

(a) **Cluster** (and low density): the defects form a distinct cluster, the boundary runs through the gap: plausible, semi-supervised learning has a good chance of helping. (b) **Smoothness**: "two similar customers react in the same way" is **doubtful** when the features are of very different natures and the class depends on thresholds and interactions (book, 8.2.6). Be careful. (c) **Manifold**: continuous trajectories in a large space, the neighborhood graph is suitable: plausible. (d) **None** holds: there is no gap, the shape of $p(x)$ says nothing about the boundary: semi-supervised learning will bring nothing (or may even hurt).

### Solution 8.4

(a) Those with confidence $\ge0.9$: the first three points ($0.97$, $0.93$, $0.91$). (b) If these confidences were exact, the expected errors would be $(1-0.97)+(1-0.93)+(1-0.91)=0.03+0.07+0.09=0.19$ over 3 points, that is, **6.3%**. (c) At the 0.8 threshold, the model announces **at least 80%** confidence on each pseudo-label, so it should be right at least 80% of the time. It is right in only 73% of cases: over the rounds, it has become **too sure of itself** (badly calibrated, section 5.2), which is what feeds the confirmation bias.

### Solution 8.5

(a) Degrees: $d=(1,2,2,1)$. $S_{12}=\dfrac1{\sqrt{1\cdot2}}\approx0.7071$, $S_{23}=\dfrac1{\sqrt{2\cdot2}}=0.5$, $S_{34}=\dfrac1{\sqrt{2\cdot1}}\approx0.7071$. (b) Column A, $F^{(0)}=(1,0,0,0)$: node 1: $0.5\cdot1=0.5$ (the neighborhood term is zero at the start); node 2: $0.5\cdot0.7071\cdot1\approx0.354$; nodes 3 and 4: $0$.

```python
W = np.array([[0, 1, 0, 0], [1, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1, 0]], float)
d = W.sum(axis=1)
S = W / np.sqrt(np.outer(d, d))
Y = np.zeros((4, 2)); Y[0, 0] = 1; Y[3, 1] = 1
al = 0.5
F1 = al * S @ Y + (1 - al) * Y
Fs = (1 - al) * np.linalg.inv(np.eye(4) - al * S) @ Y
print("S =\n", S.round(4)); print("round 1, column A:", F1[:, 0].round(3))
print("F* (A, B):\n", Fs.round(3)); print("classes:", np.array(list("AB"))[Fs.argmax(axis=1)])
```
<!--output-->
```text
S =
 [[0.     0.7071 0.     0.    ]
 [0.7071 0.     0.5    0.    ]
 [0.     0.5    0.     0.7071]
 [0.     0.     0.7071 0.    ]]
round 1, column A: [0.5   0.354 0.    0.   ]
F* (A, B):
 [[0.578 0.022]
 [0.22  0.063]
 [0.063 0.22 ]
 [0.022 0.578]]
classes: ['A' 'A' 'B' 'B']
```

(c) and (d): see the output above. Since the chain is **symmetric**, nodes 2 and 3 mirror each other: node 2, closer to 1, receives A; node 3, closer to 4, receives B; the boundary is exactly in the middle of the edge $2$–$3$.

### Solution 8.6

**Eigenvalues of $S$.** Let $P=D^{-1}W$: its entries are nonnegative and each row sums to 1 (a **stochastic** matrix). If $Pv=\lambda v$ and $i$ is the index of the component of $v$ with the largest modulus, then $|\lambda||v_i|=\bigl|\sum_jP_{ij}v_j\bigr|\le\sum_jP_{ij}|v_j|\le|v_i|$, so $|\lambda|\le1$. Now $S=D^{1/2}PD^{-1/2}$ is **similar** to $P$: same eigenvalues. Since $S$ is symmetric, they are real, so all those of $S$ lie in $[-1,1]$.

**Convergence.** The spectral radius of $\alpha S$ is at most $\alpha<1$, so $(\alpha S)^t\to0$. Unrolling, $F^{(t)}=(\alpha S)^tY+(1-\alpha)\sum_{s=0}^{t-1}(\alpha S)^sY$. The first term tends to 0, and the Neumann series $\sum_s(\alpha S)^s$ converges to $(I-\alpha S)^{-1}$ (because $I-\alpha S$ is invertible, its eigenvalues being $1-\alpha\lambda\ge1-\alpha>0$). Hence $F^{(t)}\to(1-\alpha)(I-\alpha S)^{-1}Y$. A numerical check on the six-node graph of the book:

```python
W6 = np.zeros((6, 6))
for i, j in [(0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (3, 5), (4, 5)]:
    W6[i, j] = W6[j, i] = 1
d6 = W6.sum(axis=1); S6 = W6 / np.sqrt(np.outer(d6, d6))
Y6 = np.zeros((6, 2)); Y6[0, 0] = 1; Y6[5, 1] = 1
F = Y6.copy()
for t in range(60):
    F = 0.5 * S6 @ F + 0.5 * Y6
Fstar = 0.5 * np.linalg.inv(np.eye(6) - 0.5 * S6) @ Y6
print("eigenvalues of S in [-1, 1]:", np.linalg.eigvalsh(S6).round(3))
print("largest gap between the iteration (60 rounds) and the closed form:", float(np.abs(F - Fstar).max()))
```
<!--output-->
```text
eigenvalues of S in [-1, 1]: [-0.629 -0.5   -0.5   -0.167  0.795  1.   ]
largest gap between the iteration (60 rounds) and the closed form: 1.1102230246251565e-16
```

### Solution 8.7

```python
cand = {"a": [0.7, 0.2, 0.1], "b": [0.4, 0.4, 0.2], "c": [0.34, 0.33, 0.33]}
rows = []
for name, p in cand.items():
    p = np.array(p)
    srt = np.sort(p)[::-1]
    rows.append((name, 1 - srt[0], srt[0] - srt[1], -(p * np.log(p)).sum()))
tab = pd.DataFrame(rows, columns=["candidate", "1 - max", "gap", "entropy"]).set_index("candidate")
print(tab.round(4).to_string())
print("ranking by least confidence:", list(tab["1 - max"].sort_values(ascending=False).index))
print("ranking by margin          :", list(tab["gap"].sort_values().index))
print("ranking by entropy         :", list(tab["entropy"].sort_values(ascending=False).index))
```
<!--output-->
```text
           1 - max   gap  entropy
candidate                        
a             0.30  0.50   0.8018
b             0.60  0.00   1.0549
c             0.66  0.01   1.0985
ranking by least confidence: ['c', 'b', 'a']
ranking by margin          : ['b', 'c', 'a']
ranking by entropy         : ['c', 'b', 'a']
```

Candidate b has two classes **exactly** tied (0.4 and 0.4): its margin is zero, so the margin criterion names it as the most uncertain. Candidate c is almost uniform over the three classes: least confidence and entropy put it first. Only the margin ranks them differently.

### Solution 8.8

For two classes, $P(1\mid x)=p$ and $P(0\mid x)=1-p$. Least confidence equals $1-\max(p,1-p)=\tfrac12-\bigl|p-\tfrac12\bigr|$; the margin (gap between the two best) equals $|2p-1|=2\bigl|p-\tfrac12\bigr|$; the entropy $H(p)=-p\ln p-(1-p)\ln(1-p)$ is a function that is **symmetric** around $\tfrac12$ and **decreasing in $|p-\tfrac12|$** (its derivative $\ln\frac{1-p}{p}$ is positive for $p<\tfrac12$). All three are therefore **monotonic** functions of the distance $|p-\tfrac12|$: they rank the points in the same order (the most uncertain being the one whose $p$ is closest to $\tfrac12$).

### Solution 8.9

```python
for votes in [(7, 0, 0), (4, 2, 1), (3, 3, 1)]:
    f = np.array(votes) / 7
    f = f[f > 0]
    print(votes, "vote entropy:", round(float(-(f * np.log(f)).sum()), 4))
```
<!--output-->
```text
(7, 0, 0) vote entropy: -0.0
(4, 2, 1) vote entropy: 0.9557
(3, 3, 1) vote entropy: 1.0042
```

The ranking, from most useful to least useful: $(3,3,1)$ (two classes tied, a third one marginal), then $(4,2,1)$, then $(7,0,0)$ (unanimity: a score of zero, nothing to learn from disagreement).

### Solution 8.10

The probability that all 10 draws give the advantage to the **same** strategy, in one direction or the other, is $2\times(1/2)^{10}=2/1024\approx0.002$: very unlikely if the two strategies were equivalent. We can therefore reject the hypothesis "no difference" with 60 labels on these data. **Limits**: the sign test ignores the **size** of the differences; the 10 draws share the same test set and the same pool, so they are not strictly independent; the result holds for **these** data, this model and this budget, not in general.

```python
from scipy.stats import binom
print("P(10 out of 10 in one direction or the other) =", round(2 * binom.pmf(10, 10, 0.5), 5))
```
<!--output-->
```text
P(10 out of 10 in one direction or the other) = 0.00195
```

### Solution 8.11

(a) If the selection of a point depends **only** on its label $y$ (not on $x$), then $P_s(x\mid y)=P(x\mid y)$ and only the class proportions change. By Bayes, $\dfrac{P_s(1\mid x)}{P_s(0\mid x)}=\dfrac{P(x\mid1)\,\pi_s}{P(x\mid0)\,(1-\pi_s)}$, whereas $\dfrac{P(1\mid x)}{P(0\mid x)}=\dfrac{P(x\mid1)\,\pi}{P(x\mid0)\,(1-\pi)}$. Hence $\text{true odds}=\text{model odds}\times\dfrac{\pi/(1-\pi)}{\pi_s/(1-\pi_s)}$.

(b) and (c): we check it on the customers, first for an oversampling of the positives independent of $x$ (case (a)), then for the set labeled by active learning.

```python
def correct(p, pi_s, pi=0.14):
    odds = p / (1 - p) * (pi / (1 - pi)) / (pi_s / (1 - pi_s))
    return odds / (1 + odds)

res_a, res_b = [], []
for s in range(10):
    rng = np.random.default_rng(1000 + s)
    pos, neg = np.where(yc == 1)[0], np.where(yc == 0)[0]
    e = np.r_[rng.choice(pos, 150, replace=False), rng.choice(neg, 250, replace=False)]      # 37.5% positives, drawn without looking at x
    p = LogisticRegression(max_iter=1000).fit(Xc[e], yc[e]).predict_proba(Xct)[:, 1]
    res_a.append((p.mean(), correct(p, yc[e].mean()).mean()))
    idx0 = o.draw_labels(yc, 40, np.random.default_rng(700 + s), stratified=True)
    _, ea = o.active_loop(Xc, yc, Xct, yct, "uncertainty", idx0, 20, 400, seed=s, k=2, metric="auc", return_labeled=True)
    pa = LogisticRegression(max_iter=1000).fit(Xc[ea], yc[ea]).predict_proba(Xct)[:, 1]
    res_b.append((pa.mean(), correct(pa, yc[ea].mean()).mean(), yc[ea].mean()))
print("random oversampling: mean probability before", round(np.mean([r[0] for r in res_a]), 3), "| after correction", round(np.mean([r[1] for r in res_a]), 3))
print("active learning    : mean probability before", round(np.mean([r[0] for r in res_b]), 3), "| after correction", round(np.mean([r[1] for r in res_b]), 3), "| share of positives", round(np.mean([r[2] for r in res_b]), 3))
print("true rate:", round(yct.mean(), 3))
```
<!--output-->
```text
random oversampling: mean probability before 0.279 | after correction 0.152
active learning    : mean probability before 0.078 | after correction 0.046 | share of positives 0.384
true rate: 0.14
```

**Results.** For a **random oversampling** of the positives (37.5% positives), the raw model **overestimates** the risk (mean probability 0.279) and the correction of question (a) brings it back to **0.152**, close to the true rate of 0.14: the correction works, as expected. For the set labeled by **active learning** (38.4% positives), it is the opposite: the raw model **underestimates** the risk (0.078) and the correction lowers it even more, to **0.046**, further from the truth. The bias of active learning is therefore **not** a simple change of class proportions. The points were chosen according to their **features** $x$ (they are close to the model's boundary), so the assumption of question (a), "selection depends only on $y$", is false; the correction by the proportions does not apply. We have not isolated the exact mechanism of the underestimation with an experiment. The proven remedy is that of the book: **recalibrate on a small random sample**.

### Solution 8.12

(a) Savings of $60\times4=240$ dollars per project: $1{,}000/240\approx4.2$, that is, **5 projects**. (b) Savings of $50\times0.40=20$ dollars per project: $1{,}000/20=50$ projects. (c) If you need **calibrated probabilities**, you must count the additional **random** labels for recalibration (book, 8.3.6: 300 labels, or \$1,200 at \$4 each), which can exceed the savings made on the choice of points; you must also count the cost of **maintaining** the system (retraining, annotation queues).

```python
import math
print("projects to break even (case a):", math.ceil(1000 / (60 * 4)), "| (case b):", math.ceil(1000 / (50 * 0.40)))
```
<!--output-->
```text
projects to break even (case a): 5 | (case b): 50
```
