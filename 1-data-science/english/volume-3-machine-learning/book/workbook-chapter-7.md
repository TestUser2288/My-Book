# Chapter 7: ➕ Recommender Systems — exercises and applications

> 🧭 This workbook chapter goes with chapter 7 of the book. The **applications** go through, step by step and with the code, what the book only summarized: the interaction matrix, the neighbors, ALS written by hand, the factorization of the ratings, the metrics, cold start, the time split, the feedback loop and the diversity tradeoffs. The **exercises** are worked by hand first, then checked by computation. Data: `interactions.csv` and `products_ml.csv` (simulated shop). Prerequisites: chapter 7 of the book and section 1.1 on splitting the data.

## Setup

A single cell loads the libraries and the files; the applications that follow use them. The **evaluation protocol** (splitting the purchases into training, validation and test sets, computing the metrics) and the simulators come from the script `build/tools_ch07.py`, as in the book.

| Function | Role |
|---|---|
| `load()` | reads the files and returns the interactions, the products and the binary customers × products matrix |
| `split(R, seed)` | removes ~25% of each customer's purchases (test), then ~20% of the rest (validation) |
| `evaluate(S, R_known, target, users, k)` | computes precision, recall, AP, NDCG and hit @k for each customer |
| `summary(df)`, `bootstrap_ci(v)` | means, bootstrap confidence interval |
| `*_scores` | methods of the book (popularity, content, neighbors, SVD, ALS), for comparison |
| `drifting_world()`, `feedback_loop()` | simulators of sections 7.4.3 and 7.4.6 |

```python
import sys
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
import scipy.sparse as sp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tools_ch07 import *

inter, prod, R = load()                         # R: binary customers x products matrix (sparse)
d = split(R, seed=7)                            # same sets as in the book
Rt, Rv, users = d["R_train"], d["val"], d["users"]
print(R.shape, int(R.nnz), "| customers evaluated:", len(users), "| training/validation/test purchases:", Rt.nnz, int(Rv.nnz), int(d["test"].nnz))

def mean_ndcg(S):                               # shortcut: mean NDCG@10 on the validation set
    return evaluate(S, Rt, Rv, users)["ndcg"].mean()
```
<!--output-->
```text
(3000, 150) 27687 | customers evaluated: 2365 | training/validation/test purchases: 17177 3987 6523
```

## Applications

### Application 7.1 — The interaction matrix, popularity and content by hand

*Sections 7.1.3 to 7.1.6 of the book.* **Goal**: build the matrix from the purchase file, measure the long tail, write popularity and content-based filtering ourselves, and see what happens when we forget to put the price on the same scale as the categories.

**Step 1: from the "one purchase per row" table to the matrix.**

```python
M = inter.groupby(["customer_id", "product_id"]).size().unstack(fill_value=0)
M = M.reindex(index=range(1, 3001), columns=range(1, 151), fill_value=0)       # customers with no purchase included
print("identical to the sparse matrix:", np.array_equal((M.values > 0).astype(float), R.toarray()))
print("filled cells:", int(R.nnz), "out of", R.shape[0] * R.shape[1], "| density:", round(R.nnz / (R.shape[0] * R.shape[1]), 4))
per_product = np.sort(np.asarray(R.sum(axis=0)).ravel())[::-1]
print("share of the 10 most bought products:", round(per_product[:10].sum() / R.nnz, 3), "| of the top 50:", round(per_product[:50].sum() / R.nnz, 3))
```
<!--output-->
```text
identical to the sparse matrix: True
filled cells: 27687 out of 450000 | density: 0.0615
share of the 10 most bought products: 0.211 | of the top 50: 0.629
```

**Reading.** The "one purchase per row" table and the sparse matrix contain exactly the same information. The 10 most bought products account for 21.1% of the purchases and the top 50 for 62.9%: this is the long tail of the book, seen from another angle.

**Step 2: popularity written by hand.** A simple count of the training purchases.

```python
purchases = np.asarray(Rt.sum(axis=0)).ravel()
top = np.argsort(-purchases)[:10]
print("10 most bought products (id):", top + 1, "| buyers:", purchases[top].astype(int))
print("categories:", "".join(prod.category.values[top]))
r_pop = evaluate(popularity_scores(Rt), Rt, Rv, users)
print("recall@10:", round(r_pop.recall.mean(), 4), "| NDCG@10:", round(r_pop.ndcg.mean(), 4))
print("list for customer", users[0] + 1, ":", np.array(r_pop.recommended.iloc[0]) + 1)
```
<!--output-->
```text
10 most bought products (id): [ 29  48 121  69 116  50  15 137  11  44] | buyers: [652 509 396 390 339 312 290 287 277 271]
categories: CBDCABADAC
recall@10: 0.2409 | NDCG@10: 0.1431
list for customer 1 : [121  69 116  15 137  11  44  10  23  60]
```

**Reading.** The ten most bought products have between 271 and 652 buyers and cover all four categories. The list of the first evaluated customer does not contain products 29, 48 and 50: they have already bought them, and we recommend only what they do not have yet. The recall@10 (24.1%) and the NDCG@10 (0.143) are those of the book.

**Step 3: content, with and without scaling the price.**

```python
def content(R_, scaled_price=True, with_price=True):
    F = pd.get_dummies(prod.category, dtype=float).to_numpy()
    if with_price:
        p = np.log(prod.price.to_numpy()) if scaled_price else prod.price.to_numpy()       # otherwise: raw price in dollars
        p = (p - p.mean()) / p.std() if scaled_price else p
        F = np.hstack([F, p[:, None]])
    n = np.asarray(R_.sum(axis=1)).ravel(); n[n == 0] = 1
    P = (R_ @ F) / n[:, None]                                          # profile: mean of the products bought
    P = P / np.maximum(np.linalg.norm(P, axis=1, keepdims=True), 1e-12)
    return P @ (F / np.linalg.norm(F, axis=1, keepdims=True)).T         # cosine profile / product

print("same scores as the book:", np.allclose(content(Rt), content_scores(Rt, prod)))
print(f"average price of the catalog: ${prod.price.mean():.2f} | price-popularity correlation:", round(np.corrcoef(prod.price, purchases)[0, 1], 3))
for name, S in (("category only", content(Rt, with_price=False)), ("category + standardized price", content(Rt)), ("category + raw price (in dollars)", content(Rt, scaled_price=False))):
    r = evaluate(S, Rt, Rv, users)
    print(f"{name:34s} NDCG@10 = {r.ndcg.mean():.4f} | average price of the recommended products: ${prod.price.values[np.vstack(r.recommended.values)].mean():.1f}")
```
<!--output-->
```text
same scores as the book: True
average price of the catalog: $30.44 | price-popularity correlation: 0.085
category only                      NDCG@10 = 0.0538 | average price of the recommended products: $29.3
category + standardized price      NDCG@10 = 0.0588 | average price of the recommended products: $31.4
category + raw price (in dollars)  NDCG@10 = 0.0658 | average price of the recommended products: $52.8
```

**Reading.** The three variants have similar NDCGs (0.054, 0.059 and 0.066), a long way from popularity (0.143). The surprising result is that the "badly scaled" variant, with the raw price in dollars, gets the **best** score. The explanation can be read in the last column: dominated by the price, the cosine recommends mostly **expensive** products (\$52.8 on average, against \$30.4 for the catalog), and since expensive products are bought very slightly more than the others (price-popularity correlation of 0.085), the score benefits. So this is not a better understanding of tastes but an **indirect popularity effect**. Two lessons: never judge a content model by its score alone, also look at **what it recommends**; and these gaps, of the order of one hundredth and given without a confidence interval, should be read with caution.

**Going further.** Replace the mean of the product vectors with a mean weighted by `purchases` (a column of `interactions.csv`): does the profile change much?

### Application 7.2 — Product and customer neighbors written by hand

*Sections 7.2.2 to 7.2.5 of the book.* **Goal**: recover cosine similarity from the co-purchases, write the neighborhood score with shrinkage, and explore a variant of the similarity.

**Step 1: co-purchases and cosine.**

```python
co = (Rt.T @ Rt).toarray()                     # co[i, j]: number of customers who bought i and j
n = np.diag(co).copy()
S = co / np.sqrt(np.outer(n, n)); np.fill_diagonal(S, 0)
from sklearn.metrics.pairwise import cosine_similarity
S2 = cosine_similarity(Rt.T); np.fill_diagonal(S2, 0)
i, j = np.unravel_index(S.argmax(), S.shape)
print("identical to scikit-learn:", np.allclose(S, S2), "| closest pair:", i + 1, j + 1, "cosine", round(S.max(), 3), "co-purchases", int(co[i, j]))
iu = np.triu_indices(150, 1)
print("co-purchases per pair: median", int(np.median(co[iu])), "| maximum", int(co[iu].max()), "| pairs with fewer than 5 co-purchases:", round((co[iu] < 5).mean(), 3))
```
<!--output-->
```text
identical to scikit-learn: True | closest pair: 29 48 cosine 0.231 co-purchases 133
co-purchases per pair: median 3 | maximum 133 | pairs with fewer than 5 co-purchases: 0.646
```

**Reading.** Our cosine is identical to that of scikit-learn. The closest pair of products is (29, 48), the two most bought products (133 co-purchases), with a cosine of only 0.231. Co-purchases are rare: a median of 3 per pair, and 64.6% of pairs have fewer than 5. This is what makes each similarity noisy on its own, and justifies shrinkage.

**Step 2: the neighborhood score with shrinkage.**

```python
def product_neighbors(R_, k=149, lam=0.0):
    co = (R_.T @ R_).toarray(); n = np.diag(co)
    S = co / np.sqrt(np.outer(n, n))
    if lam > 0:
        S = S * co / (co + lam)                                 # shrinkage n_ij / (n_ij + lambda)
    np.fill_diagonal(S, 0)
    if k < 149:
        threshold = -np.sort(-S, axis=1)[:, k - 1][:, None]; S = np.where(S >= threshold, S, 0)
    return np.asarray(R_ @ S)

print("same scores as the book:", np.allclose(product_neighbors(Rt, 20, 10), item_neighbor_scores(Rt, 20, 10)))
grid = pd.DataFrame({f"k = {k}": {f"λ = {lam}": mean_ndcg(product_neighbors(Rt, k, lam)) for lam in (0, 5, 20, 100)} for k in (5, 10, 50, 149)})
print(grid.round(4).to_string())
```
<!--output-->
```text
same scores as the book: True
          k = 5  k = 10  k = 50  k = 149
λ = 0    0.1406  0.1526  0.1564   0.1584
λ = 5    0.1478  0.1534  0.1560   0.1576
λ = 20   0.1478  0.1534  0.1567   0.1570
λ = 100  0.1477  0.1508  0.1547   0.1547
```

**Reading.** With 5 neighbors, a shrinkage of $\lambda=5$ takes the NDCG from 0.141 to 0.148; with all the neighbors, it brings nothing (0.158 with or without $\lambda=5$), and a strong shrinkage ($\lambda=100$) even loses a little (0.155). A $\lambda$ of 5 to 20 is therefore cheap insurance: it helps when the neighborhood is narrow and costs almost nothing when it is wide.

**Step 3: a variant, the asymmetric cosine.** We replace $\sqrt{n_in_j}$ by $n_i^\alpha n_j^{1-\alpha}$; $\alpha=0.5$ gives back the cosine.

```python
def alpha_neighbors(R_, alpha):
    co = (R_.T @ R_).toarray(); n = np.diag(co)
    S = co / np.outer(n ** alpha, n ** (1 - alpha)); np.fill_diagonal(S, 0)
    return np.asarray(R_ @ S)

print({a: round(float(mean_ndcg(alpha_neighbors(Rt, a))), 4) for a in (0.0, 0.25, 0.5, 0.75, 1.0)})
print("customer neighbors, k = 30, 100, 300, 1000:", [round(float(mean_ndcg(user_neighbor_scores(Rt, k))), 4) for k in (30, 100, 300, 1000)])
```
<!--output-->
```text
{0.0: 0.0333, 0.25: 0.115, 0.5: 0.1584, 0.75: 0.1604, 1.0: 0.1579}
customer neighbors, k = 30, 100, 300, 1000: [0.1337, 0.1587, 0.1646, 0.1567]
```

**Reading.** The asymmetric cosine with $\alpha=0.75$ gets 0.160 against 0.158 for the cosine ($\alpha=0.5$): a gap that the validation set cannot tell from noise; $\alpha=1$ is just as good (0.158). On the other hand, $\alpha=0$ is disastrous (0.033): we then divide by the full number of buyers $n_j$ of the candidate product, which pushes rare products to the top of the list. For customer neighbors, we recover the values of the book: 0.134 ($k=30$), 0.159 (100), **0.165** (300) and 0.157 (1,000).

### Application 7.3 — Implicit ALS written by hand

*Sections 7.3.3 to 7.3.7 of the book.* **Goal**: program alternating least squares with confidence, check that the objective only ever goes down, then explore the effect of the confidence $\alpha$ and of the number of iterations, and look at the learned factors.

**Step 1: the update step, then the loop.**

```python
def als_step(A, F, lam=100.0, alpha=8.0):
    """Factors of the rows of A (sparse, binary), with the factors F of the other side held fixed."""
    k = F.shape[1]; FtF = F.T @ F + lam * np.eye(k)
    X = np.zeros((A.shape[0], k))
    for i in range(A.shape[0]):
        idx = A.indices[A.indptr[i]:A.indptr[i + 1]]                  # products bought by row i
        if len(idx):
            Fi = F[idx]
            X[i] = np.linalg.solve(FtF + alpha * Fi.T @ Fi, (1 + alpha) * Fi.sum(axis=0))
    return X

def objective(U, V, A, lam=100.0, alpha=8.0):
    X = A.toarray(); C = 1 + alpha * X
    return (C * (X - U @ V.T) ** 2).sum() + lam * ((U ** 2).sum() + (V ** 2).sum())
```

```python
rng = np.random.default_rng(0); k = 6
U = 0.1 * rng.standard_normal((Rt.shape[0], k)); V = 0.1 * rng.standard_normal((Rt.shape[1], k))
Rtt = Rt.T.tocsr(); history = []
for it in range(10):
    U = als_step(Rt, V); V = als_step(Rtt, U)
    history.append(objective(U, V, Rt))
print("objective after each iteration:", np.round(history, 0))
print("it only goes down:", bool(np.all(np.diff(history) <= 1e-6)))
print("same scores as the book:", np.allclose(U @ V.T, als_scores(Rt, k=6, lam=100.0, alpha=8.0, n_iter=10, seed=0)))
```
<!--output-->
```text
objective after each iteration: [153830. 130128. 124731. 124472. 124308. 124212. 124156. 124122. 124102.
 124092.]
it only goes down: True
same scores as the book: True
```

**Reading.** The objective goes from 153,830 to 124,092 in ten iterations and **only ever goes down**, as the method guarantees; the first three iterations do most of the work (124,731 at the third). Our scores are identical to those of the book.

**Step 2: the confidence $\alpha$ and the number of iterations.**

```python
print("confidence α:", {a: round(float(mean_ndcg(als_scores(Rt, k=6, lam=100.0, alpha=a, n_iter=10))), 4) for a in (1, 4, 8, 16, 32)})
print("iterations  :", {t: round(float(mean_ndcg(als_scores(Rt, k=6, lam=100.0, alpha=8.0, n_iter=t))), 4) for t in (1, 2, 3, 5, 10, 20)})
```
<!--output-->
```text
confidence α: {1: 0.1397, 4: 0.1402, 8: 0.1681, 16: 0.1636, 32: 0.1529}
iterations  : {1: 0.0991, 2: 0.1431, 3: 0.1494, 5: 0.1575, 10: 0.1681, 20: 0.1685}
```

**Reading.** The confidence $\alpha$ interacts with the regularization. With $\lambda=100$ fixed, $\alpha=8$ is the best (0.168); with $\alpha=1$ or 4, the regularization crushes the factors and the NDCG falls back to around the level of popularity (0.140); with $\alpha=32$, the model gives too much weight to the purchases and overfits (0.153). As for iterations, one is not enough (0.099), two give 0.143, five 0.158, ten 0.168, and twenty bring almost nothing more (0.1685): convergence is reached at around ten.

**Step 3: the neighbors of a product in the factor space.**

```python
Vf = V / np.linalg.norm(V, axis=1, keepdims=True)
sim_lat = Vf @ Vf.T; np.fill_diagonal(sim_lat, -1)
neighbors = np.argsort(-sim_lat[0])[:5]
print("product 1, category", prod.category[0], "| its 5 neighbors:", neighbors + 1, "categories", "".join(prod.category.values[neighbors]))
same = np.mean([(prod.category.values[np.argsort(-sim_lat[i])[:5]] == prod.category[i]).mean() for i in range(150)])
print("share of the 5 nearest neighbors from the same category, on average:", round(same, 3), "| expected by chance:", round(((prod.category.value_counts() / 150) ** 2).sum(), 3))
```
<!--output-->
```text
product 1, category A | its 5 neighbors: [  5 103  31  43  21] categories ABBBB
share of the 5 nearest neighbors from the same category, on average: 0.86 | expected by chance: 0.258
```

**Reading.** In the full space of the six factors, on average **86%** of a product's five nearest neighbors are from its category, against 26% expected by chance: the factors have recovered the organization of the catalog without being given it. Product 1 is an instructive exception (only one of its five neighbors is from category A): the factors reflect the **purchases**, not the labels, and a product may well be bought by the same public as those of another category.

**Going further.** The book treated purchases as a binary signal. Replace the confidence $1+\alpha R_{ui}$ with $1+\alpha\ln(1+n_{ui})$, where $n_{ui}$ is the `purchases` column of the file `interactions.csv` (a third of the purchases involve several units): does the quantity bought improve the NDCG? For this you need to build a sparse confidence matrix and adapt `als_step`.

### Application 7.4 — Factorizing the explicit ratings with SGD

*Sections 7.3.2 and 7.3.3 of the book.* **Goal**: predict the **ratings** (a quarter of the purchases have one) with a model made of biases and factors, learned by stochastic gradient descent, and compare it with baselines. Here the goal is no longer a ranking but a prediction error (RMSE).

**Step 1: training set, test set, baselines.**

```python
ratings = inter.dropna(subset=["rating"])[["customer_id", "product_id", "rating"]].reset_index(drop=True)
mask = np.random.default_rng(4).random(len(ratings)) < 0.8
tr, te = ratings[mask], ratings[~mask]
mu = tr.rating.mean()
rmse = lambda pred: float(np.sqrt(np.mean((te.rating.values - pred) ** 2)))
bi = tr.assign(e=tr.rating - mu).groupby("product_id").e.agg(lambda s: s.sum() / (len(s) + 10))          # shrunken product bias
bu = tr.assign(e=tr.rating - mu - tr.product_id.map(bi)).groupby("customer_id").e.agg(lambda s: s.sum() / (len(s) + 10))
pred_bias = mu + te.product_id.map(bi).fillna(0).values + te.customer_id.map(bu).fillna(0).values
print(len(ratings), "ratings, of which", len(te), "in the test set | mean", round(mu, 3))
print("RMSE of the overall mean:", round(rmse(mu), 3), "| bias model:", round(rmse(pred_bias), 3))
```
<!--output-->
```text
6883 ratings, of which 1384 in the test set | mean 3.996
RMSE of the overall mean: 1.023 | bias model: 0.97
```

**Reading.** We have 6,883 ratings, of which 1,384 are kept for testing. Predicting the overall mean (3.996) gives an RMSE of 1.023; the simple bias model (product and customer, shrunken) brings it down to 0.970, that is, 5% less.

**Step 2: SGD with biases and factors.**

```python
def sgd_mf(k=8, lam=0.05, gamma=0.01, epochs=30, seed=0):
    rng = np.random.default_rng(seed)
    P = 0.1 * rng.standard_normal((3001, k)); Q = 0.1 * rng.standard_normal((151, k)); bu_ = np.zeros(3001); bi_ = np.zeros(151)
    u, i, r = tr.customer_id.values, tr.product_id.values, tr.rating.values
    history = []
    for ep in range(epochs):
        for t in rng.permutation(len(r)):
            a, b = u[t], i[t]
            e = r[t] - (mu + bu_[a] + bi_[b] + P[a] @ Q[b])
            bu_[a] += gamma * (e - lam * bu_[a]); bi_[b] += gamma * (e - lam * bi_[b])
            P[a], Q[b] = P[a] + gamma * (e * Q[b] - lam * P[a]), Q[b] + gamma * (e * P[a] - lam * Q[b])
        pred = np.clip(mu + bu_[te.customer_id.values] + bi_[te.product_id.values] + (P[te.customer_id.values] * Q[te.product_id.values]).sum(axis=1), 1, 5)
        history.append(rmse(pred))
    return history

h = sgd_mf()
print("test RMSE after 1, 5, 10, 20, 30 epochs:", [round(h[e - 1], 3) for e in (1, 5, 10, 20, 30)])
```
<!--output-->
```text
test RMSE after 1, 5, 10, 20, 30 epochs: [0.998, 0.977, 0.971, 0.972, 0.982]
```

**Reading.** The test RMSE goes down from 0.998 (one epoch) to 0.971 (ten epochs), then **goes back up** (0.972 at twenty, 0.982 at thirty): the model starts to learn the noise of the training ratings. This is overfitting, visible on a curve, and the reason why we stop the training based on the validation set (early stopping).

**Step 3: regularization.**

```python
for lam in (0.0, 0.05, 0.2, 0.5):
    h = sgd_mf(lam=lam, epochs=25)
    print(f"λ = {lam:4}: best test RMSE {min(h):.3f} (epoch {int(np.argmin(h)) + 1}) | at epoch 25: {h[-1]:.3f}")
```
<!--output-->
```text
λ =  0.0: best test RMSE 0.971 (epoch 12) | at epoch 25: 0.984
λ = 0.05: best test RMSE 0.970 (epoch 13) | at epoch 25: 0.976
λ =  0.2: best test RMSE 0.968 (epoch 16) | at epoch 25: 0.971
λ =  0.5: best test RMSE 0.970 (epoch 16) | at epoch 25: 0.971
```

**Reading.** Without regularization, the best RMSE is 0.971 (epoch 12), but it then gets worse (0.984 at epoch 25); with $\lambda=0.2$, it reaches 0.968 and **stays** at 0.971. Regularization stabilizes the learning. But the main result is **negative**: the best factorization (0.968) is level with the bias model alone (0.970). With about 5,500 training ratings for 3,000 customers, the factors bring nothing measurable on top of the biases. This is not a failure of the method: on the **purchases**, where we have 27,687 observations against 6,883 ratings (more than four times as many), the factors clearly help.

> ⚠️ **We read the best epoch and compared the values of $\lambda$ on the test set itself**, to keep the exercise short. This slightly flatters the factorization: in a real project, these choices are made on a separate validation set (section 7.4 of the book). Here it only strengthens the conclusion: even with this advantage, the factors do not clearly beat the biases.

### Application 7.5 — The metrics and their confidence intervals, written by hand

*Sections 7.4.1 and 7.4.2 of the book.* **Goal**: write the ranking metrics for one list, check the result on the example of the book, then compare two methods on the **test set** with a paired confidence interval.

**Step 1: the metrics for one list.**

```python
def list_metrics(recommended, relevant, k=10):
    hits = np.isin(recommended[:k], list(relevant)).astype(float)
    ranks = np.arange(1, k + 1)
    n_rel = len(relevant)
    ap = (hits * np.cumsum(hits) / ranks).sum() / min(n_rel, k)
    dcg = (hits / np.log2(ranks + 1)).sum()
    idcg = (1 / np.log2(np.arange(1, min(n_rel, k) + 1) + 1)).sum()
    return hits.sum() / k, hits.sum() / n_rel, ap, dcg / idcg

print("example of the book (precision, recall, AP, NDCG):", np.round(list_metrics(np.array([7, 3, 9, 1, 4]), {3, 1, 12}, k=5), 4))
r = evaluate(popularity_scores(Rt), Rt, Rv, users)
targets = [set(Rv.indices[Rv.indptr[u]:Rv.indptr[u + 1]]) for u in users[:200]]
mm = np.mean([list_metrics(np.array(l), c) for l, c in zip(r.recommended.iloc[:200], targets)], axis=0)
print("mean of our functions over 200 customers:", mm.round(4))
print("mean of evaluate() over the same ones   :", r.iloc[:200][["precision", "recall", "ap", "ndcg"]].mean().values.round(4))
```
<!--output-->
```text
example of the book (precision, recall, AP, NDCG): [0.4    0.6667 0.3333 0.4982]
mean of our functions over 200 customers: [0.0395 0.2492 0.0934 0.1434]
mean of evaluate() over the same ones   : [0.0395 0.2492 0.0934 0.1434]
```

**Reading.** Our functions reproduce the example of the book (precision 0.4, recall 0.667, AP 0.333, NDCG 0.498) and the same mean as `evaluate()` over 200 customers (precision 0.0395, recall 0.2492, AP 0.0934, NDCG 0.1434).

**Step 2: comparison on the test set with a paired confidence interval.** The models are retrained on the training **and** validation sets, with the hyperparameters chosen on the validation set.

```python
Rtv, T = d["R_trainval"], d["test"]
res_als = evaluate(als_scores(Rtv, k=6, lam=100.0, alpha=8.0, n_iter=10), Rtv, T, users)
res_cust = evaluate(user_neighbor_scores(Rtv, 300), Rtv, T, users)
res_pop = evaluate(popularity_scores(Rtv), Rtv, T, users)
def paired_ci(a, b, col="ndcg"):
    delta = a[col].values - b[col].values
    return round(delta.mean(), 4), np.round(bootstrap_ci(delta), 4)
print("ALS − customer neighbors:", [round(float(v), 4) for v in (paired_ci(res_als, res_cust)[0], *paired_ci(res_als, res_cust)[1])], "(gap, lower bound, upper bound)")
print("ALS − popularity        :", [round(float(v), 4) for v in (paired_ci(res_als, res_pop)[0], *paired_ci(res_als, res_pop)[1])])
print("recall@10: ALS", round(res_als.recall.mean(), 3), "| customer neighbors", round(res_cust.recall.mean(), 3), "| popularity", round(res_pop.recall.mean(), 3))
```
<!--output-->
```text
ALS − customer neighbors: [0.0068, 0.0022, 0.011] (gap, lower bound, upper bound)
ALS − popularity        : [0.042, 0.0357, 0.0481]
recall@10: ALS 0.295 | customer neighbors 0.288 | popularity 0.244
```

**Reading.** On the test set, ALS outdoes popularity by 0.042 of NDCG (interval [0.036, 0.048]) and customer neighbors by 0.0068 (interval [0.002, 0.011], which only just excludes zero), as in the book.

**Step 3: the choice of $k$ for the evaluation.**

```python
S_als, S_pop = als_scores(Rtv, k=6, lam=100.0, alpha=8.0, n_iter=10), popularity_scores(Rtv)
for k_eval in (1, 3, 5, 10, 20):
    a = summary(evaluate(S_als, Rtv, T, users, k=k_eval)); p = summary(evaluate(S_pop, Rtv, T, users, k=k_eval))
    print(f"@{k_eval:<3d} recall ALS {a.recall:.3f} vs popularity {p.recall:.3f} | NDCG ALS {a.ndcg:.3f} vs popularity {p.ndcg:.3f}")
```
<!--output-->
```text
@1   recall ALS 0.060 vs popularity 0.047 | NDCG ALS 0.176 vs popularity 0.142
@3   recall ALS 0.132 vs popularity 0.109 | NDCG ALS 0.155 vs popularity 0.124
@5   recall ALS 0.186 vs popularity 0.153 | NDCG ALS 0.171 vs popularity 0.137
@10  recall ALS 0.295 vs popularity 0.244 | NDCG ALS 0.216 vs popularity 0.174
@20  recall ALS 0.437 vs popularity 0.394 | NDCG ALS 0.265 vs popularity 0.225
```

**Reading.** The **relative** advantage of ALS over popularity melts away as the list gets longer: the ratio of the recalls is 1.28 for $k=1$ (0.060 against 0.047), 1.21 for $k=10$ and 1.11 for $k=20$ (0.437 against 0.394). With a long list, every method ends up finding the popular products. The $k$ of the evaluation should therefore reflect the real use (a banner, a display of five, a scrolling page).

### Application 7.6 — Cold start

*Section 7.4.5 of the book.* **Goal**: redo the new-customer experiment with a "fold-in", add a hybrid that mixes popularity and personalization as long as few purchases are known, then explore variants of the content for a new product.

**Step 1: setting up, "cold" customers and models trained without them.**

```python
rng = np.random.default_rng(21)
Rc = R.tocsr(); n_bought = np.asarray(Rc.sum(axis=1)).ravel()
eligible = np.where(n_bought >= 11)[0]
cold = np.sort(rng.choice(eligible, len(eligible) // 4, replace=False))
R_tr = Rc.tolil(); R_tr[cold, :] = 0; R_tr = R_tr.tocsr(); R_tr.eliminate_zeros()
S_it = cosine_columns(R_tr)                                            # similarities between products
U_f, V_f = implicit_als(R_tr, k=6, lam=100.0, alpha=8.0, n_iter=10, seed=0)
pop_tr = popularity_scores(R_tr)[0]
print(len(eligible), "customers with 11 purchases or more;", len(cold), "simulated as new")
```
<!--output-->
```text
1000 customers with 11 purchases or more; 250 simulated as new
```

**Step 2: the curve, with a hybrid.** We mix the normalized scores: $(1-w)\,\text{popularity}+w\,\text{personalized}$, with $w=m/(m+c)$, which grows with the number $m$ of known purchases ($c=3$).

```python
def normalize(S):
    return S / np.maximum(S.max(axis=1, keepdims=True), 1e-12)

def curve(m, rng_loc):
    L_r, C_r, L_c, C_c = [], [], [], []
    S_p, S_i, S_a, S_h = (np.zeros((3000, 150)) for _ in range(4))
    for u in cold:
        items = rng_loc.permutation(Rc.indices[Rc.indptr[u]:Rc.indptr[u + 1]])
        seen, hidden = items[:m], items[m:]
        L_r += [u] * len(seen); C_r += list(seen); L_c += [u] * len(hidden); C_c += list(hidden)
        S_p[u] = pop_tr
        S_i[u] = S_it[seen].sum(axis=0) if m else pop_tr
        S_a[u] = customer_vector(V_f, seen, lam=100.0, alpha=8.0) @ V_f.T if m else pop_tr
        w = m / (m + 3)
        S_h[u] = (1 - w) * normalize(pop_tr[None, :])[0] + w * normalize(S_a[u][None, :])[0]
    A = sp.csr_matrix((np.ones(len(C_r)), (L_r, C_r)), shape=(3000, 150)); B = sp.csr_matrix((np.ones(len(C_c)), (L_c, C_c)), shape=(3000, 150))
    return [evaluate(S, A, B, cold)["recall"].mean() for S in (S_p, S_i, S_a, S_h)]

res = pd.DataFrame({m: curve(m, np.random.default_rng(100 + m)) for m in (0, 1, 2, 3, 5, 8)}, index=["popularity", "product neighbors", "ALS (fold-in)", "hybrid"]).T
print(res.round(3).to_string())
```
<!--output-->
```text
   popularity  product neighbors  ALS (fold-in)  hybrid
0       0.198              0.198          0.198   0.198
1       0.203              0.204          0.212   0.221
2       0.203              0.226          0.232   0.227
3       0.213              0.259          0.259   0.248
5       0.214              0.259          0.268   0.254
8       0.223              0.290          0.285   0.269
```

**Reading.** With no known purchase, the four methods are level (19.8%). With **one** purchase, the hybrid (22.1%) is ahead of ALS (21.2%) and popularity (20.3%); from **two** purchases on, ALS takes the lead again (23.2% against 22.7%), and at eight purchases it is clearly better than the hybrid (28.5% against 26.9%). The weight $w=m/(m+3)$ is too cautious: it is useful only at the very beginning. These figures differ slightly from those of the book (for example 23.2% instead of 24.0% for ALS at two purchases) because the revealed purchases are drawn with other seeds: with 250 customers, gaps of one point are within the noise.

**Step 3: a new product, which content?** The 26 recent products are removed; we rank them for each customer who bought any of them, from their other purchases.

```python
new_p = np.where(prod.is_new.values == 1)[0]; old_p = np.where(prod.is_new.values == 0)[0]
cat = pd.get_dummies(prod.category, dtype=float).to_numpy()
lp = np.log(prod.price.values); price_z = ((lp - lp.mean()) / lp.std())[:, None]
Rn = Rc[:, new_p].toarray() > 0; Ra = Rc[:, old_p]
targets_u = np.where(Rn.sum(axis=1) >= 1)[0]; Y = Rn[targets_u]

def new_product_scores(F):
    n = np.asarray(Ra.sum(axis=1)).ravel(); n[n == 0] = 1
    P = (Ra @ F[old_p]) / n[:, None]
    P = P / np.maximum(np.linalg.norm(P, axis=1, keepdims=True), 1e-12)
    Fn = F[new_p] / np.maximum(np.linalg.norm(F[new_p], axis=1, keepdims=True), 1e-12)
    return (P @ Fn.T)[targets_u]
```

We then measure, for each customer, the **recall@5** among the 26 recent products and the **AUC** (the probability that a product really bought is ranked above one that was not), and compare four sets of features.

```python
def recall_auc(S, Y, k=5):
    rec, auc = [], []
    for s, y in zip(S, Y):
        rec.append(y[np.argsort(-s, kind="stable")[:k]].sum() / y.sum())
        pos, neg = s[y], s[~y]
        auc.append((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean() if len(neg) else np.nan)
    return round(np.mean(rec), 3), round(np.nanmean(auc), 3)

variants = {"category only": cat, "price only": price_z, "category + price": np.hstack([cat, price_z]), "category × 2 + price": np.hstack([2 * cat, price_z])}
for name, F in variants.items():
    rec_, auc_ = recall_auc(new_product_scores(F), Y)
    print(f"{name:22s} recall@5 = {float(rec_):.3f} | AUC = {float(auc_):.3f}")
print("chance: recall@5 =", round(5 / 26, 3), "| AUC = 0.5")
```
<!--output-->
```text
category only          recall@5 = 0.296 | AUC = 0.617
price only             recall@5 = 0.150 | AUC = 0.493
category + price       recall@5 = 0.290 | AUC = 0.592
category × 2 + price   recall@5 = 0.307 | AUC = 0.613
chance: recall@5 = 0.192 | AUC = 0.5
```

**Reading.** The category alone finds 29.6% of the purchases (AUC of 0.617) against 19.2% for chance. The **price alone** is worthless: 15.0% (AUC of 0.493), below chance, which is consistent with data where the price is not linked to any taste. Giving more weight to the category (30.7%) improves things slightly, by one point that we could not tell from noise.

### Application 7.7 — Random split versus time split

*Section 7.4.3 of the book.* **Goal**: redo the simulation of the book while varying **the number of products whose popularity changes** between the two periods, and measure how much the random split inflates the results.

```python
def inflation(n_moving, seed=11):
    R1, R2 = drifting_world(n_moving=n_moving, seed=seed)
    Rall = ((R1 + R2) > 0).astype(float).tocsr()
    ds = split(Rall, seed=3, test_share=0.25, val_share=0.0001)
    T2 = (R2 - R2.multiply(R1)).tocsr(); T2.eliminate_zeros()
    us2 = np.where(np.asarray(T2.sum(axis=1)).ravel() >= 1)[0]
    out = {}
    for name, f in (("popularity", popularity_scores), ("ALS", lambda X: als_scores(X, k=4, lam=30.0, alpha=8.0, n_iter=8))):
        rand = summary(evaluate(f(ds["R_trainval"]), ds["R_trainval"], ds["test"], ds["users"])).recall
        time_ = summary(evaluate(f(R1.tocsr()), R1.tocsr(), T2, us2)).recall
        out[name] = (rand, time_, rand / time_)
    return out

rows = []
for nb_ in (0, 10, 30, 60):
    o = inflation(nb_)
    rows.append({"products that change": nb_, **{f"{name} {c}": v for name, t in o.items() for c, v in zip(("random", "time", "ratio"), t)}})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
 products that change  popularity random  popularity time  popularity ratio  ALS random  ALS time  ALS ratio
                    0              0.288            0.263             1.097       0.355     0.301      1.182
                   10              0.306            0.216             1.417       0.371     0.281      1.318
                   30              0.328            0.221             1.483       0.398     0.260      1.531
                   60              0.353            0.248             1.425       0.412     0.251      1.644
```

**Reading.** Even **without any change** in popularity, the random split gives results that are higher by 10% (popularity, 0.288 against 0.263) to 18% (ALS, 0.355 against 0.301): this gap does not come from the drift but from the very definition of the two protocols (see solution 7.12). When popularity changes, the ratio climbs to between 1.3 and 1.6: 1.42, 1.48 and 1.43 for popularity with 10, 30 and 60 products that change; 1.32, 1.53 and 1.64 for ALS, which is more sensitive from 30 products on. The ratio for popularity is not monotonic: this is a single simulation, to be read as an order of magnitude.

**Going further.** The "random / time" ratio stays above 1 even without any change in popularity: why? (Hint: in the time split, we test only on products that are **new to the customer**; in the random split, a customer may have, in the training set, purchases from the second period.)

### Application 7.8 — The feedback loop

*Section 7.4.6 of the book.* **Goal**: explore the simulator: how much exploration, what display size, which ranking rule?

**Step 1: exploration and ranking rule.**

```python
def final(eps, rate, display=5, seeds=range(4)):
    mean = np.mean([feedback_loop(eps, rate, display=display, seed=s).iloc[-1][["top5_share", "products_bought", "true_correlation", "best_displayed"]].astype(float).values for s in seeds], axis=0)
    return mean

rows = []
for rate in (False, True):
    for eps in (0.0, 0.05, 0.1, 0.2, 0.5):
        m = final(eps, rate)
        rows.append({"ranking": "purchase rate" if rate else "sales", "exploration": eps, "top 5 share": m[0], "products bought": m[1], "correlation": m[2], "best displayed": m[3]})
print(pd.DataFrame(rows).round(2).to_string(index=False))
```
<!--output-->
```text
      ranking  exploration  top 5 share  products bought  correlation  best displayed
        sales         0.00         0.96            48.00         0.78            0.25
        sales         0.05         0.91            55.75         0.80            0.25
        sales         0.10         0.87            59.25         0.80            0.25
        sales         0.20         0.78            60.00         0.81            0.25
        sales         0.50         0.53            60.00         0.84            0.50
purchase rate         0.00         0.79            46.25         0.99            5.00
purchase rate         0.05         0.83            55.75         0.97            4.75
purchase rate         0.10         0.85            59.25         0.94            5.00
purchase rate         0.20         0.82            60.00         0.95            4.50
purchase rate         0.50         0.66            60.00         0.98            5.00
```

**Reading.** With ranking by **sales**, the display almost never contains the right products (0.25 of the 5 best, 0.5 with 50% exploration) and the correlation with real appeal stays between 0.78 and 0.84; exploration, for its part, spreads the purchases (48 products bought in the last round without exploration, 60 with 20%) and makes the concentration fall (from 96% to 53% of the purchases on five products). With ranking by **purchase rate**, the display contains 4.5 to 5 of the 5 best products and the correlation is 0.94 to 0.99, whatever the exploration. Exploration spreads the sales; it is the **ranking rule** that restores a correct reading of tastes.

**Step 2: the size of the display.**

```python
for v in (3, 5, 10):
    for name, (e, t) in {"sales only": (0.0, False), "purchase rate + 20% random": (0.2, True)}.items():
        m = final(e, t, display=v)
        print(f"display of {v:2d} products, {name:27s}: correlation {float(m[2]):.2f} | best products among the top 5 of the ranking {float(m[3]):.2f}")
```
<!--output-->
```text
display of  3 products, sales only                 : correlation 0.88 | best products among the top 5 of the ranking 2.25
display of  3 products, purchase rate + 20% random : correlation 0.96 | best products among the top 5 of the ranking 4.00
display of  5 products, sales only                 : correlation 0.78 | best products among the top 5 of the ranking 0.25
display of  5 products, purchase rate + 20% random : correlation 0.95 | best products among the top 5 of the ranking 4.50
display of 10 products, sales only                 : correlation 0.65 | best products among the top 5 of the ranking 0.75
display of 10 products, purchase rate + 20% random : correlation 0.96 | best products among the top 5 of the ranking 5.00
```

**Reading.** The larger the display, the more biased the reading of the sales: the correlation with real appeal goes from 0.88 (3 products) to 0.78 (5) then 0.65 (10), because more products benefit from the exposure. Ranking by purchase rate, on the other hand, stays at 0.95 or 0.96 and finds the five best products with a display of ten.

### Application 7.9 — Mixing methods, and diversifying

*Section 7.4.4 of the book.* **Goal**: mix popularity and ALS, then reorder the lists to increase the diversity of the categories, and measure what we gain and what we lose.

**Step 1: mixing the scores.**

```python
def coverage(df):
    return len(np.unique(np.vstack(df["recommended"].values))) / 150

S_pop, S_als = normalize(popularity_scores(Rt)), normalize(als_scores(Rt, k=6, lam=100.0, alpha=8.0, n_iter=10))
rows = []
for w in (0.0, 0.25, 0.5, 0.75, 1.0):
    r = evaluate((1 - w) * S_pop + w * S_als, Rt, Rv, users)
    rows.append({"weight of ALS": w, "NDCG@10": r.ndcg.mean(), "recall@10": r.recall.mean(), "coverage": coverage(r)})
print(pd.DataFrame(rows).round(4).to_string(index=False))
```
<!--output-->
```text
 weight of ALS  NDCG@10  recall@10  coverage
          0.00   0.1431     0.2409    0.1400
          0.25   0.1508     0.2551    0.1467
          0.50   0.1571     0.2658    0.2000
          0.75   0.1645     0.2732    0.2533
          1.00   0.1681     0.2761    0.2800
```

**Reading.** The NDCG increases steadily with the weight of ALS (from 0.143 for popularity to 0.168 for ALS alone), and so does the coverage (from 14% to 28%). On this dataset, **no mixture does better than ALS alone**: the hybrid brings nothing. It would be useful if the personalized model were unstable, for example with very little data.

**Step 2: reordering for diversity.** We build each list greedily from the 30 best candidates: at each step, we subtract $\mu$ from the score of a candidate for each product **already chosen from the same category**.

```python
cat_ = prod.category.values
def diversify(S, mu):
    S2 = np.full_like(S, -1.0)
    for u in users:
        cand = list(np.argsort(-np.where(np.asarray(Rt[u].todense()).ravel() > 0, -np.inf, S[u]))[:30])
        chosen = []
        for rank in range(10):
            pen = [S[u, c] - mu * sum(cat_[c] == cat_[x] for x in chosen) for c in cand]
            c = cand.pop(int(np.argmax(pen))); chosen.append(c); S2[u, c] = 100 - rank
    return S2

S_base = 0.5 * S_pop + 0.5 * S_als
rows = []
for mu in (0.0, 0.05, 0.1, 0.2):
    r = evaluate(diversify(S_base, mu), Rt, Rv, users)
    L = np.vstack(r.recommended.values)
    div = np.mean([np.mean([cat_[a] != cat_[b] for ia, a in enumerate(row) for b in row[ia + 1:]]) for row in L])
    rows.append({"penalty μ": mu, "NDCG@10": r.ndcg.mean(), "recall@10": r.recall.mean(), "diversity": div, "coverage": coverage(r)})
print(pd.DataFrame(rows).round(4).to_string(index=False))
```
<!--output-->
```text
 penalty μ  NDCG@10  recall@10  diversity  coverage
      0.00   0.1571     0.2658     0.7879    0.2000
      0.05   0.1556     0.2641     0.8166    0.1933
      0.10   0.1551     0.2627     0.8208    0.2000
      0.20   0.1543     0.2625     0.8221    0.2000
```

**Reading.** Penalizing repeated categories takes the diversity from 0.788 to 0.822 (+0.034) for a loss of 0.003 of NDCG (0.157 to 0.154) and 0.003 of recall: a low cost for a modest gain. The coverage does not move (0.20), because we reorder only the 30 best candidates: to cover more products, we would have to widen the set of candidates.

## Exercises

### Exercise 7.1 ⭐ — Cosine and Jaccard by hand (section 7.1.4)

We go back to the matrix of 5 customers and 6 products of the book (U1: P1, P2, P4; U2: P1, P3, P4; U3: P2, P3, P4, P5; U4: P1, P2, P6; U5: P1, P3, P4, P5). (a) Compute the cosine and the Jaccard index of products P1 and P2. (b) Among products P1 to P5, which pair has the highest cosine? (c) Why is the cosine of P5 and P6 equal to 0, and what would their Pearson correlation be?

### Exercise 7.2 ⭐ — Popularity and content for a small customer (sections 7.1.5 and 7.1.6)

(a) In the same matrix, which products does popularity recommend to customer U4, and in what order? (b) Four products have the features (cat. A, cat. B, price in tens of dollars): P1 $=(1,0,2)$, P2 $=(1,0,3)$, P3 $=(0,1,2.5)$, P4 $=(1,0,2.5)$. A customer bought P1 and P2. Scale the price (centered and standardized over these four products) and recompute the cosines with P3 and P4. What do you notice compared with the book?

### Exercise 7.3 ⭐⭐ — Why store in sparse format (section 7.1.3)

The shop's matrix has 3,000 rows, 150 columns and 27,687 filled cells. (a) How much memory does it take as a dense array of 8-byte floats, and in sparse CSR format (8 bytes per value, 4 per column index, 4 per row pointer)? (b) Same question for a site with 1 million customers and 10,000 products, with 10 purchases per customer on average.

### Exercise 7.4 ⭐ — Product neighbors for U4 (section 7.2.3)

Still on the same matrix: compute by hand the neighborhood score $\hat s_{uj}=\sum_{i\in I_u}\cos(i,j)$ of customer U4 (who bought P1, P2 and P6) for the candidates P3, P4 and P5. What ranking do you get? Is it identical to that of popularity?

### Exercise 7.5 ⭐⭐ — Shrinkage reverses a ranking (section 7.2.4)

Three pairs of products have as (cosine; co-purchases): $a=(0.9\ ;\ 3)$, $b=(0.5\ ;\ 30)$, $c=(0.7\ ;\ 12)$. (a) Rank them before shrinkage. (b) Apply $\operatorname{sim}'=\operatorname{sim}\times n_{ij}/(n_{ij}+\lambda)$ with $\lambda=10$ and rank them again. (c) For what value of $\lambda$ do pairs $b$ and $c$ swap ranks?

### Exercise 7.6 ⭐⭐ — Predicting a rating with the neighbors (section 7.2.2)

With the ratings table of the book (customers $u_1$ to $u_4$, products A to D), predict the rating of $u_1$ for D keeping only the neighbors with a **positive similarity**. Compare with the prediction obtained with the three neighbors (4.43).

### Exercise 7.7 ⭐⭐ — One ALS step by hand (section 7.3.4)

In the $4\times4$ example of section 7.3.4, we found after the product step $q\approx(1.652\ ;\ 0.715\ ;\ 1.724\ ;\ 1.249)$. With $\lambda=1$, recompute by hand the factor of customer 2 (who rated P1 $=4$ and P4 $=1$), then the factor of customer 1 (P1 $=5$, P2 $=3$, P4 $=1$).

### Exercise 7.8 ⭐⭐⭐ — The computing trick of implicit ALS (section 7.3.5)

Let $C_u$ be the diagonal confidence matrix of customer $u$, with coefficients $c_{ui}=1+\alpha R_{ui}$. (a) Show that $Q^\top C_uQ=Q^\top Q+\alpha\,Q_u^\top Q_u$, where $Q_u$ gathers the rows of $Q$ of the products bought by $u$. (b) Compare the number of operations of the direct calculation and of the trick, as a function of the number of products $m$, the number $d_u$ of purchases of the customer and the number of factors $k$.

### Exercise 7.9 ⭐⭐ — One step of stochastic gradient descent (section 7.3.3)

We have $p_u=(0.5\ ;\ 0.2)$, $q_i=(0.4\ ;\ 0.6)$, a rating $r_{ui}=4$, a learning rate $\gamma=0.1$ and $\lambda=0.02$. Compute the error, then the new values of $p_u$ and $q_i$ (using the old values for both updates), and the new prediction. Did the error go down?

### Exercise 7.10 ⭐ — The five metrics for a list of ten (section 7.4.1)

A list of $k=10$ products has relevance $(1,0,0,1,0,0,0,1,0,0)$; the customer had 4 relevant products in all in the test set. Compute precision@10, recall@10, hit@10, AP@10 and NDCG@10.

### Exercise 7.11 ⭐⭐ — When the metrics disagree (section 7.4.1)

A customer has 3 relevant products. List A of 5 products has relevance $(1,0,0,0,0)$; list B has $(0,0,1,1,1)$. For each one, compute precision@5, recall@5, AP@5 and NDCG@5, as well as "is the first product relevant?". Which list is better? For what use would you choose the other one?

### Exercise 7.12 ⭐⭐⭐ — Without drift, is the random split innocent? (sections 7.4.3 and 7.4.6)

(a) With `drifting_world(n_moving=0)`, compare the recall@10 of popularity under a random split and under a time split. Is the ratio equal to 1? (b) Explain in two sentences the mechanism that remains. (c) In the feedback loop, why does "sales + 20% exploration" not change the number of best products on display?

## Solutions

### Solution 7.1

(a) P1 was bought by U1, U2, U4, U5 ($n_1=4$); P2 by U1, U3, U4 ($n_2=3$); both by U1 and U4 ($n_{12}=2$). Cosine: $2/\sqrt{4\times3}=2/\sqrt{12}\approx0.577$; Jaccard: $2/(4+3-2)=0.4$. (b) We compute all the cosines with $n_{ij}/\sqrt{n_in_j}$; the highest is that of **P3 and P4** ($n_3=3$, $n_4=4$, $n_{34}=3$: $3/\sqrt{12}\approx0.866$). (c) P5 and P6 have no buyer in common, so the dot product is zero. The Pearson correlation, which centers the vectors on their mean, is instead $-0.41$: it reads the absence of common purchases as an **opposition** (the two products are never bought together, although each is bought by other customers). Cosine says "no link", correlation says "negative link"; for recommending, "no link" is the useful reading.

```python
M = np.array([[1, 1, 0, 1, 0, 0], [1, 0, 1, 1, 0, 0], [0, 1, 1, 1, 1, 0], [1, 1, 0, 0, 0, 1], [1, 0, 1, 1, 1, 0]], float)
n = M.sum(axis=0); cos = (M.T @ M) / np.sqrt(np.outer(n, n)); np.fill_diagonal(cos, 0)
print("cos(P1,P2) =", cos[0, 1].round(3), "| Jaccard =", (M[:, 0] @ M[:, 1]) / (n[0] + n[1] - M[:, 0] @ M[:, 1]))
i, j = np.unravel_index(cos[:5, :5].argmax(), (5, 5)); print("closest pair among P1..P5:", i + 1, j + 1, cos[i, j].round(3))
print("Pearson correlation P5-P6:", np.corrcoef(M[:, 4], M[:, 5])[0, 1].round(3))
```
<!--output-->
```text
cos(P1,P2) = 0.577 | Jaccard = 0.4
closest pair among P1..P5: 3 4 0.866
Pearson correlation P5-P6: -0.408
```

### Solution 7.2

(a) U4 bought P1, P2, P6; that leaves P3 (3 buyers), P4 (4) and P5 (2). So popularity recommends **P4, then P3, then P5**. (b) Prices in tens of dollars: $(2;\,3;\,2.5;\,2.5)$, mean $2.5$, variance $(0.25+0.25+0+0)/4=0.125$ and standard deviation $\sqrt{0.125}\approx0.354$; standardized prices: $(-1.414;\ +1.414;\ 0;\ 0)$. The vectors become P1 $=(1,0,-1.414)$, P2 $=(1,0,+1.414)$, P3 $=(0,1,0)$, P4 $=(1,0,0)$. Customer profile: $(1,0,0)$. Cosine with P4: $1$; with P3: $0$. **Scaling has restored the hierarchy**: without it, P3 got 0.862 (the price dominated); with it, a product from another category no longer has any resemblance to the profile.

```python
price = np.array([2, 3, 2.5, 2.5]); z = (price - price.mean()) / price.std()
F = np.array([[1, 0, z[0]], [1, 0, z[1]], [0, 1, z[2]], [1, 0, z[3]]]); profile = F[:2].mean(axis=0)
c = lambda a, b: a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
print("standardized prices:", z.round(3), "| profile:", profile.round(3), "| cos P3 =", round(c(profile, F[2]), 3), "| cos P4 =", round(c(profile, F[3]), 3))
```
<!--output-->
```text
standardized prices: [-1.414  1.414  0.     0.   ] | profile: [1. 0. 0.] | cos P3 = 0.0 | cos P4 = 1.0
```

### Solution 7.3

(a) Dense: $3{,}000\times150\times8=3.6$ MB. CSR: $27{,}687\times(8+4)+3{,}001\times4\approx344$ kB, that is, about **10 times less**. (b) Dense: $10^6\times10^4\times8=80$ GB (impossible to keep in memory). Sparse: $10^7$ purchases $\times12$ bytes $\approx124$ MB (with the row pointers), a ratio of **more than 600**. The gain grows with the **sparsity** of the matrix: with 0.1% of the cells filled, we store only what exists.

```python
dense = 3000 * 150 * 8; sparse = 27687 * 12 + 3001 * 4
print("shop: dense", dense / 1e6, "MB | sparse", round(sparse / 1e3), "kB | ratio", round(dense / sparse, 1))
dense2 = 1e6 * 1e4 * 8; sparse2 = 1e6 * 10 * 12 + (1e6 + 1) * 4
print("large site: dense", dense2 / 1e9, "GB | sparse", round(sparse2 / 1e6), "MB | ratio", round(dense2 / sparse2))
```
<!--output-->
```text
shop: dense 3.6 MB | sparse 344 kB | ratio 10.5
large site: dense 80.0 GB | sparse 124 MB | ratio 645
```

### Solution 7.4

U4 bought P1, P2, P6. With the cosines of the book: for **P3**, $\cos(\text{P3},\text{P1})=2/\sqrt{12}=0.577$, $\cos(\text{P3},\text{P2})=1/\sqrt9=0.333$, $\cos(\text{P3},\text{P6})=0$: score $0.911$. For **P4**: $\cos(\text{P4},\text{P1})=3/\sqrt{16}=0.75$, $\cos(\text{P4},\text{P2})=2/\sqrt{12}=0.577$, $\cos(\text{P4},\text{P6})=0$: score $1.327$. For **P5**: $1/\sqrt8=0.354$, $1/\sqrt6=0.408$, $0$: score $0.762$. The ranking is **P4, P3, P5**, identical to that of popularity on this small table (personalization shows only on more varied histories).

```python
S = (M.T @ M) / np.sqrt(np.outer(M.sum(axis=0), M.sum(axis=0))); np.fill_diagonal(S, 0)
sc = M[3] @ S
print("scores of U4 for P3, P4, P5:", sc[[2, 3, 4]].round(3))
```
<!--output-->
```text
scores of U4 for P3, P4, P5: [0.911 1.327 0.762]
```

### Solution 7.5

(a) Before shrinkage: $a\,(0.9)>c\,(0.7)>b\,(0.5)$. (b) With $\lambda=10$: $a'=0.9\times\frac3{13}\approx0.208$; $b'=0.5\times\frac{30}{40}=0.375$; $c'=0.7\times\frac{12}{22}\approx0.382$. New ranking: $c>b>a$: pair $a$, based on 3 co-purchases, goes **from first to last** place. (c) $b$ and $c$ swap ranks when $0.5\,\frac{30}{30+\lambda}=0.7\,\frac{12}{12+\lambda}$, that is, $15(12+\lambda)=8.4(30+\lambda)$, so $6.6\,\lambda=72$ and $\lambda\approx10.9$: for $\lambda<10.9$ it is $c$ that is ahead, beyond that it is $b$ (the more reliable one).

```python
pairs = {"a": (0.9, 3), "b": (0.5, 30), "c": (0.7, 12)}
for lam in (0, 10, 10.909, 20):
    print(f"λ = {lam:6}:", {k: round(s * n / (n + lam), 3) for k, (s, n) in pairs.items()})
```
<!--output-->
```text
λ =      0: {'a': 0.9, 'b': 0.5, 'c': 0.7}
λ =     10: {'a': 0.208, 'b': 0.375, 'c': 0.382}
λ = 10.909: {'a': 0.194, 'b': 0.367, 'c': 0.367}
λ =     20: {'a': 0.117, 'b': 0.3, 'c': 0.262}
```

### Solution 7.6

The neighbors with a positive similarity are $u_2$ ($0.653$, gap $+0.25$) and $u_4$ ($0.816$, gap $+0.5$). Prediction: $4+\dfrac{0.653\times0.25+0.816\times0.5}{0.653+0.816}=4+\dfrac{0.571}{1.469}\approx4.39$, against 4.43 with the neighbor of negative similarity. The difference is small here, but the reasoning is safer: we do not use the fragile assumption "they don't like what I like, so I will like what they hate".

```python
ratings = np.array([[5, 3, 4, np.nan], [4, 2, 5, 4], [2, 5, 1, 2], [5, 4, 4, 5]]); means = np.nanmean(ratings, axis=1); cent = ratings - means[:, None]
sims = np.array([cent[0, :3] @ cent[v, :3] / (np.linalg.norm(cent[0, :3]) * np.linalg.norm(cent[v, :3])) for v in (1, 2, 3)])
gaps = cent[1:, 3]; pos = sims > 0
print("similarities:", sims.round(3), "| prediction (3 neighbors):", round(means[0] + (sims * gaps).sum() / np.abs(sims).sum(), 3), "| (positive neighbors):", round(means[0] + (sims[pos] * gaps[pos]).sum() / sims[pos].sum(), 3))
```
<!--output-->
```text
similarities: [ 0.653 -0.717  0.816] | prediction (3 neighbors): 4.425 | (positive neighbors): 4.389
```

### Solution 7.7

Customer 2: $p_2=\dfrac{4\times1.652+1\times1.249}{1.652^2+1.249^2+1}=\dfrac{7.857}{5.289}\approx1.486$.

Customer 1: $p_1=\dfrac{5\times1.652+3\times0.715+1\times1.249}{1.652^2+0.715^2+1.249^2+1}=\dfrac{11.654}{5.800}\approx2.009$. We recover exactly the values of the second pass in the book.

```python
q = np.array([1.652, 0.715, 1.724, 1.249])
print("customer 2:", round((4 * q[0] + 1 * q[3]) / (q[0] ** 2 + q[3] ** 2 + 1), 3), "| customer 1:", round((5 * q[0] + 3 * q[1] + 1 * q[3]) / (q[0] ** 2 + q[1] ** 2 + q[3] ** 2 + 1), 3))
```
<!--output-->
```text
customer 2: 1.486 | customer 1: 2.009
```

### Solution 7.8

(a) $C_u=I+\alpha\,\operatorname{diag}(R_u)$, where $\operatorname{diag}(R_u)$ is the diagonal matrix of the customer's purchases. So $Q^\top C_uQ=Q^\top Q+\alpha\,Q^\top\operatorname{diag}(R_u)\,Q$. Now $\operatorname{diag}(R_u)$ keeps only the rows of $Q$ that correspond to the products bought: $Q^\top\operatorname{diag}(R_u)Q=Q_u^\top Q_u$. Hence the result. (b) The direct calculation of $Q^\top C_uQ$ costs $O(mk^2)$ for each customer. The trick computes $Q^\top Q$ **once for all** customers ($O(mk^2)$ in total) and adds $\alpha Q_u^\top Q_u$, which costs $O(d_uk^2)$; it remains to solve a $k\times k$ system ($O(k^3)$). The cost per customer goes from $O(mk^2+k^3)$ to $O(d_uk^2+k^3)$: with $m=150$, $d_u\approx9$ and $k=6$, this is a factor of about 17 on the first term, and much more with a large catalog.

```python
rng = np.random.default_rng(0); Q = rng.standard_normal((150, 6)); bought = rng.random(150) < 0.06; alpha = 8.0
direct = Q.T @ np.diag(1 + alpha * bought) @ Q
trick = Q.T @ Q + alpha * Q[bought].T @ Q[bought]
print("identical:", np.allclose(direct, trick), "| products bought:", int(bought.sum()))
```
<!--output-->
```text
identical: True | products bought: 8
```

### Solution 7.9

Prediction: $\hat r=0.5\times0.4+0.2\times0.6=0.32$; error $e=4-0.32=3.68$. Updates (with the old values):

- $p_1=0.5+0.1\,(3.68\times0.4-0.02\times0.5)=0.6462$;
- $p_2=0.2+0.1\,(3.68\times0.6-0.02\times0.2)=0.4204$;
- $q_1=0.4+0.1\,(3.68\times0.5-0.02\times0.4)=0.5832$;
- $q_2=0.6+0.1\,(3.68\times0.2-0.02\times0.6)=0.6724$.

New prediction: $0.6462\times0.5832+0.4204\times0.6724\approx0.660$, that is, an error of $3.34$: **it went down** (from 3.68 to 3.34), as gradient descent intends.

```python
p = np.array([0.5, 0.2]); q = np.array([0.4, 0.6]); r, g, lam = 4.0, 0.1, 0.02
e = r - p @ q; p2 = p + g * (e * q - lam * p); q2 = q + g * (e * p - lam * q)
print("error", round(e, 3), "| p", p2.round(4), "| q", q2.round(4), "| new prediction", round(p2 @ q2, 4), "| new error", round(r - p2 @ q2, 3))
```
<!--output-->
```text
error 3.68 | p [0.6462 0.4204] | q [0.5832 0.6724] | new prediction 0.6595 | new error 3.34
```

### Solution 7.10

Positions of the hits: ranks 1, 4 and 8. Precision@10 $=3/10=0.3$; recall@10 $=3/4=0.75$; hit@10 $=1$. AP@10 $=\dfrac{1/1+2/4+3/8}{\min(4,10)}=\dfrac{1.875}{4}\approx0.469$. DCG $=1+\dfrac1{\log_25}+\dfrac1{\log_29}=1+0.431+0.315=1.746$; IDCG (4 relevant products at ranks 1 to 4) $=1+0.631+0.5+0.431=2.562$; NDCG $\approx0.682$.

```python
print(np.round(list_metrics(np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]), {0, 3, 7, 100}, k=10), 4))
```
<!--output-->
```text
[0.3    0.75   0.4688 0.6817]
```

### Solution 7.11

| | Precision@5 | Recall@5 | AP@5 | NDCG@5 | 1st product relevant? |
|---|---|---|---|---|---|
| List A $(1,0,0,0,0)$ | 0.2 | 0.333 | 0.333 | 0.469 | **yes** |
| List B $(0,0,1,1,1)$ | 0.6 | 1 | 0.478 | 0.618 | no |

List B is better on the four "list" metrics: it finds everything the customer wanted. List A is better only on "is the first product relevant?". If we show only **one** product (a banner), A is preferable; if we show a display of five, B is better. The choice of metric must therefore follow the use.

```python
rg = np.arange(1, 6); idcg = (1 / np.log2(np.arange(1, 4) + 1)).sum()
for name, rel in (("A", [1, 0, 0, 0, 0]), ("B", [0, 0, 1, 1, 1])):
    hits = np.array(rel, float)
    ap = (hits * np.cumsum(hits) / rg).sum() / 3; ndcg = (hits / np.log2(rg + 1)).sum() / idcg
    print(name, "precision", hits.sum() / 5, "| recall", round(hits.sum() / 3, 3), "| AP", round(ap, 3), "| NDCG", round(ndcg, 3))
```
<!--output-->
```text
A precision 0.2 | recall 0.333 | AP 0.333 | NDCG 0.469
B precision 0.6 | recall 1.0 | AP 0.478 | NDCG 0.618
```

### Solution 7.12

(a) **No**: without any change in popularity, the ratio is about **1.10** for popularity (0.288 against 0.263) and **1.18** for ALS (0.355 against 0.301). (b) The two protocols do not ask the same question. In the time split, we test only on products **that the customer had not bought** in the first period: this is a harder task. In the random split, the customer keeps in their training set purchases from the same period as those we hide, and a product bought in both periods can be "found". The drift adds to this gap in definition and takes it from 1.1 to about 1.5. (c) Adding exploration (20% of products drawn at random) uncovers more products (60 products bought in the last round instead of 48), but the number of best products on display stays at 0.25 out of 5: ranking by **sales** still confuses "bought" with "shown", and the products that happened to be displayed more keep an advantage. Only a ranking that divides by the **exposures** (the purchase rate) corrects the reading.

```python
o = inflation(0)
for name, t in o.items():
    print(f"{name:11s} random {float(t[0]):.3f} | time {float(t[1]):.3f} | ratio {float(t[2]):.2f}")
```
<!--output-->
```text
popularity  random 0.288 | time 0.263 | ratio 1.10
ALS         random 0.355 | time 0.301 | ratio 1.18
```
