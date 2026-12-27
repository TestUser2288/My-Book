# Chapter 3: Unsupervised Learning and Dimensionality Reduction — exercises and applications

> 🧭 This workbook chapter goes with chapter 3 of the book. The **applications** go through the studies of the book (segmenting, validating, reducing, drawing), step by step and with the code; the **exercises** are first worked by hand, then checked by computer. Data: the shop's 12,000 simulated customers (`data/customers_ml.csv`) and the handwritten digits of `scikit-learn` (a **real** dataset, built in). Prerequisites: chapter 3 of the book; Python with NumPy, pandas, scikit-learn.

## Applications

### Common setup

Run this once: it loads the customers, prepares the seven behavioral features (the logarithm of spend, then standardization) and imports the tools. All the applications reuse it. Run the cells in order: application 3.6 reuses the sample of 3.3, and applications 3.7 and 3.8 reuse the imports and the digits of 3.4.

```python
import warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import (silhouette_score, calinski_harabasz_score, davies_bouldin_score,
                             adjusted_rand_score, normalized_mutual_info_score)

c = pd.read_csv("data/customers_ml.csv")
cols = ["age", "orders_12m", "spend_12m", "recency_days",
        "promo_share", "email_open_rate", "promos_received_12m"]
X = c[cols].copy()
X["spend_12m"] = np.log1p(X["spend_12m"])          # very skewed amount: logarithm
Z = StandardScaler().fit_transform(X)
print(Z.shape, "| means ~ 0:", Z.mean(0).round(2).max(), "| standard deviations = 1:", Z.std(0).round(2).min())
```
<!--output-->
```text
(12000, 7) | means ~ 0: -0.0 | standard deviations = 1: 1.0
```

### Application 3.1 — Segmenting the customers from end to end (sections 3.1.1 to 3.1.7)

**Context.** The owner wants groups of customers so as to adapt her mailings. **Goal.** Go from the raw table to a justified segmentation: choice of $k$ with several criteria, stability, profiles, usefulness.

**Step 1 — Sweep $k$ with three internal criteria.** For each $k$ from 2 to 8, we fit k-means and compute the silhouette (on 4,000 customers), Calinski–Harabasz and Davies–Bouldin.

```python
rows, models = [], {}
for k in range(2, 9):
    km = KMeans(k, n_init=10, random_state=0).fit(Z)
    models[k] = km
    rows.append({"k": k, "silhouette": round(silhouette_score(Z, km.labels_, sample_size=4000, random_state=0), 3),
                 "CH": round(calinski_harabasz_score(Z, km.labels_)), "DB": round(davies_bouldin_score(Z, km.labels_), 3)})
criteria = pd.DataFrame(rows)
print(criteria.to_string(index=False))
```
<!--output-->
```text
 k  silhouette   CH    DB
 2       0.304 4041 1.193
 3       0.331 5040 1.118
 4       0.284 5135 1.271
 5       0.261 4678 1.311
 6       0.244 4241 1.321
 7       0.231 3825 1.428
 8       0.226 3520 1.334
```

**Reading.** The silhouette and Davies–Bouldin prefer $k=3$ ($0.331$ and $1.118$); Calinski–Harabasz peaks at $k=4$ ($5{,}135$). No criterion decides alone: keep a range ($3$ to $5$) and choose within it using stability and usefulness.

**Step 2 — Stability.** We draw 15 subsamples of 80%, refit, and compare with the reference model using the ARI.

```python
def stability(A, k, B=15):
    r = np.random.default_rng(0)
    ref = KMeans(k, n_init=10, random_state=0).fit(A)
    sc = []
    for b in range(B):
        idx = r.choice(len(A), int(0.8 * len(A)), replace=False)
        km = KMeans(k, n_init=5, random_state=b).fit(A[idx])
        sc.append(adjusted_rand_score(ref.predict(A[idx]), km.labels_))
    return round(float(np.mean(sc)), 3), round(float(np.std(sc)), 3)
print({k: stability(Z, k) for k in (3, 4, 5, 6)})
```
<!--output-->
```text
{3: (0.996, 0.004), 4: (0.986, 0.007), 5: (0.981, 0.016), 6: (0.964, 0.029)}
```

**Step 3 — Profiles and usefulness.** We keep $k=4$ and look, for each cluster, at its size, three behavioral features and its 90-day churn (which the segmentation has not seen).

```python
c["cluster"] = models[4].labels_
profile = c.groupby("cluster").agg(share=("age", lambda s: len(s) / len(c)), orders=("orders_12m", "mean"),
                                   recency=("recency_days", "mean"), promo_share=("promo_share", "mean"),
                                   churn=("churn_90d", "mean"), spend_6m=("spend_6m", "mean")).round(3)
print(profile.to_string())
```
<!--output-->
```text
         share  orders  recency  promo_share  churn  spend_6m
cluster                                                      
0        0.186   4.283   62.151        0.746  0.198    52.372
1        0.296   7.305   39.021        0.191  0.010   168.239
2        0.145   0.108  363.855        0.187  0.413    22.161
3        0.374   2.276   91.661        0.158  0.110    57.801
```

**Reading.** Four clear profiles. Cluster 1 (30% of the customers) gathers the loyal customers: $7.3$ orders, a recency of $39$ days, a churn of $1.0\%$, a 6-month spend of \$168. Cluster 2 (14.5%) gathers the dormant customers: $0.11$ orders, a recency of $364$ days, a churn of $41.3\%$. Cluster 0 is that of the bargain hunters ($74.6\%$ of purchases on promotion) and cluster 3, the largest ($37.4\%$), that of the regular occasional customers. Stability (step 2): the mean ARI is $0.996$, $0.986$, $0.981$ and $0.964$ for $k=3,\dots,6$: all these partitions are reproducible, so stability does not decide between $3$, $4$, $5$ and $6$.

**Going further.** Redo step 1 with `random_state=1`: do the criteria and the chosen $k$ change? Start again with only `age`, `recency_days` and `orders_12m`: what happens to the profiles?

### Application 3.2 — Validating against the hidden truth: initialization, scaling, transformation (sections 3.1.5 and 3.1.6)

**Goal.** Measure, with `true_segment`, what changes the ARI: the randomness of the initialization, the scaling, the transformation of spend.

**Step 1 — The randomness of the initialization.** Twenty seeds, with a single initialization per fit (`n_init=1`), then five seeds with ten initializations.

```python
def ari_seeds(A, n_init, seeds=range(20)):
    out = [adjusted_rand_score(c["true_segment"], KMeans(4, n_init=n_init, random_state=s).fit_predict(A)) for s in seeds]
    return round(float(np.mean(out)), 3), round(float(np.min(out)), 3), round(float(np.max(out)), 3)
print("n_init=1  (mean, min, max):", ari_seeds(Z, 1))
print("n_init=10 (mean, min, max):", ari_seeds(Z, 10, range(5)))
```
<!--output-->
```text
n_init=1  (mean, min, max): (0.486, 0.482, 0.489)
n_init=10 (mean, min, max): (0.487, 0.486, 0.489)
```

**Reading.** A surprise: on these well-structured data, the initialization matters **very little**: with a single initialization, the mean ARI is $0.486$ (from $0.482$ to $0.489$ over 20 seeds); with ten, $0.487$. Do not generalize: on messier data, `n_init=1` gives far more scattered results. Keep `n_init=10` (it is cheap insurance).

**Step 2 — Scaling and transformation.** We compare four preparations of the same features.

```python
from sklearn.preprocessing import RobustScaler, MinMaxScaler
raw = c[cols].to_numpy(dtype=float)
preparations = {"standardization (log of spend)": Z,
                "min-max (log of spend)": MinMaxScaler().fit_transform(X),
                "robust (log of spend)": RobustScaler().fit_transform(X),
                "standardization, raw spend": StandardScaler().fit_transform(raw)}
for name, A in preparations.items():
    lab = KMeans(4, n_init=10, random_state=0).fit_predict(A)
    print(f"{name:36s} ARI = {adjusted_rand_score(c['true_segment'], lab):.3f}   NMI = {normalized_mutual_info_score(c['true_segment'], lab):.3f}")
```
<!--output-->
```text
standardization (log of spend)       ARI = 0.487   NMI = 0.535
min-max (log of spend)               ARI = 0.502   NMI = 0.545
robust (log of spend)                ARI = 0.397   NMI = 0.498
standardization, raw spend           ARI = 0.354   NMI = 0.490
```

**Reading.** Scaling weighs much more than initialization: the ARI ranges from $0.354$ (raw spend) to $0.502$ (min-max). Standardization ($0.487$) is not the best here: min-max does slightly better ($0.502$) and **robust** scaling clearly worse ($0.397$), because it does not tame the extreme values of `promos_received_12m` and `orders_12m`. There is no universal scaling: **try several preparations** and judge them with the tests of 3.1.

### Application 3.3 — The gap statistic, written by hand (section 3.1.3)

**Goal.** Program the gap statistic and compare two references. To limit the computing time, we work on 3,000 customers drawn at random.

**Step 1 — The function.** For each $k$ from 1 to 8, we compute $\log W_k$ on the data, then on $B$ reference datasets; the gap is the mean over the references minus the value on the data, and Tibshirani's rule chooses the smallest $k$ such that $\mathrm{Gap}(k)\ge\mathrm{Gap}(k+1)-s_{k+1}$.

```python
def log_w(A, k):
    return np.log(KMeans(k, n_init=3, random_state=0).fit(A).inertia_)

def gap_statistic(A, reference, ks=range(1, 9), B=10, seed=0):
    r = np.random.default_rng(seed)
    lw = np.array([log_w(A, k) for k in ks])
    ref = np.array([[log_w(reference(A, r), k) for k in ks] for _ in range(B)])
    gap, s = ref.mean(0) - lw, ref.std(0) * np.sqrt(1 + 1 / B)
    ks = list(ks)
    choice = next((k for i, k in enumerate(ks[:-1]) if gap[i] >= gap[i + 1] - s[i + 1]), ks[-1])
    return gap.round(3), choice
```

**Step 2 — Two references.** Permuting the columns keeps the marginal distributions; the uniform box does not.

```python
subset = Z[np.random.default_rng(0).choice(len(Z), 3000, replace=False)]
perm = lambda A, r: np.column_stack([r.permutation(A[:, j]) for j in range(A.shape[1])])
unif = lambda A, r: r.uniform(A.min(0), A.max(0), A.shape)
for name, ref in (("permutation", perm), ("uniform box", unif)):
    gap, choice = gap_statistic(subset, ref)
    print(f"{name:15s} gap = {gap}  -> k selected: {choice}")
```
<!--output-->
```text
permutation     gap = [0.    0.17  0.374 0.486 0.503 0.484 0.447 0.44 ]  -> k selected: 5
uniform box     gap = [0.838 0.806 1.011 1.122 1.177 1.207 1.2   1.217]  -> k selected: 1
```

**Reading.** With the permutation, the gap increases then flattens out: it peaks at $k=5$ ($0.503$) and the rule selects $5$. With the uniform box, the gap is already $0.838$ for **a single cluster** and shows no clear maximum; here the rule stops at $k=1$ (in the book, with other reference draws, it stops at $k=6$: the choice **is not stable**). This proves that this reference is unsuited to skewed and correlated features.

**Going further.** Write a third reference: draw uniform points in the box that encloses the data **after rotation by PCA** (Tibshirani's variant), then rotate back. Does it change the $k$ selected?

### Application 3.4 — Reducing the handwritten digits: PCA, kernel, NMF, random projection (sections 3.2.2 to 3.2.6)

**Goal.** Compare five reductions with the same number of dimensions, through the accuracy of a classifier (5 nearest neighbors) in cross-validation. **Precaution**: the reduction is part of the model; we therefore put it **inside** a `Pipeline`, so that it is refitted on each training fold.

```python
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA, KernelPCA, NMF, TruncatedSVD
from sklearn.random_projection import GaussianRandomProjection
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import cross_val_score
d = load_digits(); Xd, yd = d.data / 16.0, d.target
reductions = {"PCA": lambda m: PCA(m), "truncated SVD": lambda m: TruncatedSVD(m, random_state=0),
              "kernel PCA (rbf, gamma=0.02)": lambda m: KernelPCA(m, kernel="rbf", gamma=0.02),
              "NMF": lambda m: NMF(m, init="nndsvda", random_state=0, max_iter=400),
              "random projection": lambda m: GaussianRandomProjection(m, random_state=0)}
rows = []
for name, f in reductions.items():
    row = {"method": name}
    for m in (5, 10, 20, 40):
        row[f"m={m}"] = round(cross_val_score(make_pipeline(f(m), KNeighborsClassifier(5)), Xd, yd, cv=5).mean(), 3)
    rows.append(row)
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
                      method   m=5  m=10  m=20  m=40
                         PCA 0.884 0.940 0.958 0.962
               truncated SVD 0.844 0.935 0.959 0.962
kernel PCA (rbf, gamma=0.02) 0.883 0.943 0.957 0.962
                         NMF 0.795 0.824 0.843 0.851
           random projection 0.586 0.757 0.905 0.934
```

**Reading.** At $m=40$, PCA, truncated SVD and kernel PCA reach the same accuracy ($0.962$); for $m=5$, PCA ($0.884$) and kernel PCA ($0.883$) are ahead of truncated SVD ($0.844$), which wastes one direction on the mean. **NMF** levels off at $0.851$: its positivity constraint makes the components readable, at the price of less well preserved information. The **random projection** is the weakest in low dimension ($0.586$ at $m=5$) but catches up as $m$ grows ($0.934$ at $40$): in line with Johnson–Lindenstrauss, which asks for many dimensions.

**Going further.** Vary the `gamma` of kernel PCA ($0.002$, $0.02$, $0.2$): from what value does the method deteriorate, and why?

### Application 3.5 — When clusters are not balls: DBSCAN and linkages (sections 3.3.1 and 3.3.2)

**Goal.** Explore the $(\varepsilon, m)$ grid of DBSCAN on two classic shapes, and compare with the hierarchical linkages.

```python
from sklearn.datasets import make_moons, make_circles
from sklearn.cluster import DBSCAN, AgglomerativeClustering
shapes = {"moons": make_moons(600, noise=0.07, random_state=0), "circles": make_circles(600, factor=0.4, noise=0.05, random_state=0)}
for name, (A, y) in shapes.items():
    print(name, "| k-means:", round(adjusted_rand_score(y, KMeans(2, n_init=10, random_state=0).fit_predict(A)), 3))
    for eps in (0.08, 0.12, 0.18, 0.25):
        row = [round(adjusted_rand_score(y, DBSCAN(eps=eps, min_samples=m).fit_predict(A)), 2) for m in (3, 5, 10, 20)]
        print(f"   epsilon = {eps:4.2f}  ARI for min_samples = 3, 5, 10, 20:", row)
```
<!--output-->
```text
moons | k-means: 0.252
   epsilon = 0.08  ARI for min_samples = 3, 5, 10, 20: [0.73, 0.54, 0.07, 0.0]
   epsilon = 0.12  ARI for min_samples = 3, 5, 10, 20: [1.0, 1.0, 0.97, 0.08]
   epsilon = 0.18  ARI for min_samples = 3, 5, 10, 20: [1.0, 1.0, 1.0, 0.99]
   epsilon = 0.25  ARI for min_samples = 3, 5, 10, 20: [1.0, 1.0, 1.0, 1.0]
circles | k-means: -0.001
   epsilon = 0.08  ARI for min_samples = 3, 5, 10, 20: [0.55, 0.52, 0.97, 0.01]
   epsilon = 0.12  ARI for min_samples = 3, 5, 10, 20: [0.99, 0.99, 0.54, 1.0]
   epsilon = 0.18  ARI for min_samples = 3, 5, 10, 20: [1.0, 1.0, 1.0, 0.88]
   epsilon = 0.25  ARI for min_samples = 3, 5, 10, 20: [1.0, 1.0, 1.0, 1.0]
```

**Reading.** On the moons as on the circles, k-means fails ($0.252$ and $-0.001$). DBSCAN succeeds (ARI $\approx1$) as soon as $\varepsilon$ is large enough, but the right value depends on `min_samples`: on the moons, $\varepsilon=0.12$ works for $m\le10$ but collapses at $m=20$ ($0.08$); on the circles, $\varepsilon=0.08$ with $m=10$ gives $0.97$ whereas $m=20$ gives $0.01$. Asking too much of the neighborhood makes the core points disappear: the larger $m$ is, the larger $\varepsilon$ must be.

```python
for name, (A, y) in shapes.items():
    res = {l: round(adjusted_rand_score(y, AgglomerativeClustering(2, linkage=l).fit_predict(A)), 3) for l in ("single", "complete", "average", "ward")}
    print(name, res)
```
<!--output-->
```text
moons {'single': 1.0, 'complete': 0.426, 'average': 0.557, 'ward': 0.557}
circles {'single': 1.0, 'complete': 0.236, 'average': 0.115, 'ward': 0.001}
```

**Reading.** **Single** linkage recovers both shapes perfectly ($1.0$ in both cases); the others fail, especially on the circles, where Ward linkage gives $0.001$. Single linkage follows chains of nearby points; it would be ruined by a little noise connecting the two shapes (try it by adding 20 random points).

### Application 3.6 — The EM algorithm, from pencil to library (section 3.3.3)

**Goal.** Write EM for a mixture of two normal distributions in dimension 1, check that the likelihood never goes down, then compare with `GaussianMixture`.

**Step 1 — Data and algorithm.** One hundred values drawn from $\mathcal N(0,\,1)$ (40%) and $\mathcal N(4,\,1.5^2)$ (60%).

```python
from scipy.stats import norm
r = np.random.default_rng(1)
x = np.concatenate([r.normal(0, 1, 40), r.normal(4, 1.5, 60)])
def em(x, mu, sd, pi, iterations=40):
    ll = []
    for _ in range(iterations):
        dens = pi * norm.pdf(x[:, None], mu, sd)                       # E step
        ll.append(np.log(dens.sum(1)).sum()); g = dens / dens.sum(1, keepdims=True)
        N = g.sum(0); mu = (g * x[:, None]).sum(0) / N                  # M step
        sd = np.sqrt((g * (x[:, None] - mu) ** 2).sum(0) / N); pi = N / len(x)
    return mu, sd, pi, np.array(ll)
mu, sd, pi, ll = em(x, np.array([1.0, 3.0]), np.array([1.0, 1.0]), np.array([0.5, 0.5]))
print("mu =", mu.round(3), "sd =", sd.round(3), "pi =", pi.round(3), "| the likelihood never goes down:", bool(np.all(np.diff(ll) >= -1e-9)))
```
<!--output-->
```text
mu = [0.358 4.135] sd = [1.166 0.933] pi = [0.489 0.511] | the likelihood never goes down: True
```

**Step 2 — Comparison with the library.**

```python
from sklearn.mixture import GaussianMixture
g = GaussianMixture(2, n_init=5, random_state=0).fit(x.reshape(-1, 1))
o = np.argsort(g.means_.ravel())
print("sklearn (default tol=1e-3, %d iterations): mu =" % g.n_iter_, g.means_.ravel()[o].round(3), "sd =", np.sqrt(g.covariances_.ravel())[o].round(3), "pi =", g.weights_[o].round(3))
g = GaussianMixture(2, n_init=5, random_state=0, tol=1e-9, max_iter=2000).fit(x.reshape(-1, 1)); o = np.argsort(g.means_.ravel())
print("sklearn (tol=1e-9, %d iterations)      : mu =" % g.n_iter_, g.means_.ravel()[o].round(3), "sd =", np.sqrt(g.covariances_.ravel())[o].round(3), "pi =", g.weights_[o].round(3))
print("EM written by hand, 2,000 iterations    : mu =", em(x, np.array([1.0, 3.0]), np.array([1.0, 1.0]), np.array([0.5, 0.5]), 2000)[0].round(3))
```
<!--output-->
```text
sklearn (default tol=1e-3, 3 iterations): mu = [0.331 4.115] sd = [1.147 0.947] pi = [0.483 0.517]
sklearn (tol=1e-9, 132 iterations)      : mu = [0.386 4.157] sd = [1.186 0.917] pi = [0.495 0.505]
EM written by hand, 2,000 iterations    : mu = [0.387 4.157]
```

**Reading.** After 40 iterations, the EM written by hand gives $\mu=(0.358,\ 4.135)$ and the likelihood never goes down, as the theory guarantees. The library gives $(0.331,\ 4.115)$ with its default tolerance (it stops after three iterations, as soon as the improvement drops below $10^{-3}$); with `tol=1e-9`, it converges to $\mu=(0.386,\ 4.157)$, **which is, to within a thousandth, what our EM gives after 2,000 iterations** $(0.387,\ 4.157)$. The true means were $0$ and $4$: the estimate is reasonable, with the error to be expected from a sample of 100 points. As for the BIC on the customers (step 3), the fall is steep from $k=3$ to $k=4$ ($31{,}244\to28{,}484$), then slow; the minimum is reached at $k=7$ ($27{,}577$) on this subsample of 3,000 customers: the BIC does not point to the same number as the criteria of 3.1, which illustrates once again that **a criterion is not a truth**.

**Step 3 — BIC on the customers.** We fit full-covariance mixtures, with 1 to 8 components, on the 3,000 customers of application 3.3.

```python
for k in range(1, 9):
    gm = GaussianMixture(k, n_init=3, random_state=0).fit(subset)
    print(k, round(gm.bic(subset)))
```
<!--output-->
```text
1 52124
2 45583
3 31244
4 28484
5 28113
6 27944
7 27577
8 27620
```

### Application 3.7 — t-SNE and UMAP: perplexity, neighbors, trustworthiness (sections 3.4.1 to 3.4.4)

**Goal.** Measure the effect of the hyperparameters on trustworthiness and on the accuracy of a classifier trained on the coordinates of the drawing. We work on 600 digits to keep the calculation short.

```python
from sklearn.manifold import TSNE, trustworthiness
import umap
idx = np.random.default_rng(0).choice(len(Xd), 600, replace=False)
Xs, ys = Xd[idx], yd[idx]
def assess(E):
    return round(trustworthiness(Xs, E, n_neighbors=10), 3), round(cross_val_score(KNeighborsClassifier(5), E, ys, cv=5).mean(), 3)
rows = []
for perp in (5, 30, 60):
    rows.append({"method": f"t-SNE, perplexity {perp}", "trustworthiness, accuracy": assess(TSNE(2, perplexity=perp, random_state=0, init="pca").fit_transform(Xs))})
for nv in (5, 15, 40):
    rows.append({"method": f"UMAP, {nv} neighbors", "trustworthiness, accuracy": assess(umap.UMAP(n_neighbors=nv, random_state=0).fit_transform(Xs))})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
              method trustworthiness, accuracy
 t-SNE, perplexity 5            (0.984, 0.985)
t-SNE, perplexity 30             (0.985, 0.97)
t-SNE, perplexity 60            (0.984, 0.975)
   UMAP, 5 neighbors            (0.982, 0.982)
  UMAP, 15 neighbors            (0.983, 0.968)
  UMAP, 40 neighbors            (0.983, 0.962)
```

**Reading.** Trustworthiness is almost identical everywhere ($0.982$ to $0.985$): all the settings preserve the neighborhoods well. Accuracy, on the other hand, is highest for the smallest neighborhoods ($0.985$ for t-SNE at perplexity $5$ against $0.970$ at $30$ and $0.975$ at $60$; $0.982$ for UMAP with $5$ neighbors, then $0.968$ and $0.962$ with $15$ and $40$): a small neighborhood separates the classes better **on the drawing**, even if the global structure is less well rendered. Remember: these accuracies are optimistic (transductive embedding).

**A word of caution.** The accuracy of a classifier on the coordinates of a drawing is **optimistic**: the embedding has seen **all** the data, including those of the test fold (it is a *transductive* embedding). For an honest measurement, fit UMAP on the training fold only and project the test fold with `transform`.

### Application 3.8 — Reducing before clustering: a pipeline on the customers (section 3.2.8)

**Goal.** Measure the effect of the number of components kept on the segmentation, with three tests: the silhouette in the reduced space, the ARI with the hidden truth and the **separation of churn** between clusters (usefulness).

```python
from sklearn.pipeline import make_pipeline
rows = []
for m in (2, 3, 4, 5, 7):
    pipe = make_pipeline(PCA(m), KMeans(4, n_init=10, random_state=0)).fit(Z)
    lab = pipe.predict(Z); R = pipe[0].transform(Z)
    churn = c.groupby(lab)["churn_90d"].mean()
    rows.append({"components": m, "variance kept": round(pipe[0].explained_variance_ratio_.sum(), 3),
                 "silhouette": round(silhouette_score(R, lab, sample_size=4000, random_state=0), 3),
                 "ARI": round(adjusted_rand_score(c["true_segment"], lab), 3),
                 "churn min - max": f"{churn.min():.3f} - {churn.max():.3f}"})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 components  variance kept  silhouette   ARI churn min - max
          2          0.641       0.467 0.480   0.009 - 0.418
          3          0.762       0.381 0.489   0.013 - 0.409
          4          0.857       0.342 0.502   0.012 - 0.414
          5          0.932       0.312 0.479   0.010 - 0.412
          7          1.000       0.284 0.487   0.010 - 0.413
```

**Reading.** Keeping $4$ components ($85.7\%$ of the variance) gives the best ARI ($0.502$); $2$ components are almost enough ($0.480$). The separation of churn between clusters remains **stable** whatever $m$ (from about $1\%$ to about $41\%$): for the decision, the reduction costs nothing. Be careful with the `silhouette` column: it **decreases** with $m$ ($0.467\to0.284$), not because the clusters deteriorate, but because distances get closer to one another in higher dimension (3.2.1): we do not compare silhouettes computed in spaces of different dimensions.

## Exercises

### Exercise 3.1 ⭐ — Silhouette by hand (section 3.1.2)

Five points on a line: $1,\ 3,\ 7,\ 9,\ 11$, split into $A=\{1,3\}$ and $B=\{7,9,11\}$. Compute the silhouette of each point and the average silhouette.

### Exercise 3.2 ⭐⭐ — Calinski–Harabasz and Davies–Bouldin by hand (section 3.1.2)

For the same partition as in exercise 3.1, compute the within-cluster dispersion $W$, the between-cluster dispersion $B$, the Calinski–Harabasz index and the Davies–Bouldin index (with the average distance to the center as $s_j$).

### Exercise 3.3 ⭐⭐ — The adjusted Rand index from a cross table (section 3.1.5)

An algorithm sorts 70 customers into three clusters, while the truth has three classes. The cross table (rows: clusters found; columns: true classes) is

$$\begin{pmatrix}20&5&0\\3&15&2\\0&4&21\end{pmatrix}.$$

Compute the ARI and the purity.

### Exercise 3.4 ⭐⭐ — Inertia can only decrease (section 3.1.1)

Show that the minimal inertia $W_k^*$ of k-means satisfies $W_{k+1}^*\le W_k^*$, then explain why this monotonicity forbids choosing $k$ by minimizing the inertia. Check it numerically on the customers.

### Exercise 3.5 ⭐⭐ — Applying Tibshirani's rule (section 3.1.3)

A gap statistic gave, for $k=1,\dots,6$:
$\mathrm{Gap}=(0,\ 0.30,\ 0.62,\ 0.75,\ 0.77,\ 0.74)$ and $s=(0.01,\ 0.01,\ 0.01,\ 0.02,\ 0.04,\ 0.02)$.
Which $k$ does the rule "smallest $k$ such that $\mathrm{Gap}(k)\ge\mathrm{Gap}(k+1)-s_{k+1}$" select? What is the argmax of the gap? Why do the two differ?

### Exercise 3.6 ⭐ — Share of variance and reconstruction error (section 3.2.2)

The eigenvalues of the covariance matrix of six variables are $4.2,\ 2.1,\ 0.9,\ 0.5,\ 0.2,\ 0.1$. What share of the variance do $1$, $2$ and $3$ components keep? How many components does it take to keep at least $90\%$? What is the relative reconstruction error with $2$ components?

### Exercise 3.7 ⭐⭐ — The Johnson–Lindenstrauss lemma in numbers (section 3.2.6)

We have $n=10{,}000$ observations described by $p=50{,}000$ features. According to the bound in the book, what dimension $k$ guarantees that squared distances are preserved to within $\pm\varepsilon$ for $\varepsilon=0.25$, then for $\varepsilon=0.1$? Comment on the result in relation to $p$ and $n$.

### Exercise 3.8 ⭐⭐⭐ — The concentration of distances, proved (section 3.2.1)

Let $\mathbf X,\mathbf Y$ be two independent points, uniform in $[0,1]^d$. (a) Compute the expected value and the variance of $D^2=\|\mathbf X-\mathbf Y\|^2$. (b) Show that $\sqrt{\operatorname{Var}(D^2)}/\mathbb E[D^2]=\sqrt{1.4/d}$. (c) Deduce, by the delta method, the relative spread of $D$, and compare it with that of the book in dimensions 50 and 1,000.

### Exercise 3.9 ⭐⭐ — DBSCAN by hand in dimension 2 (section 3.3.1)

Nine points: $P_1(0,0)$, $P_2(1,0)$, $P_3(0,1)$, $P_4(1,1)$, $P_5(2,\,1.5)$, $P_6(5,5)$, $P_7(5.5,\,5)$, $P_8(5,\,5.5)$, $P_9(10,0)$. With $\varepsilon=1.2$ and $m=3$ (a point counts in its own neighborhood), classify each point (core, border, noise) and give the clusters.

### Exercise 3.10 ⭐⭐ — One EM iteration (section 3.3.3)

Four values $0,\ 2,\ 3,\ 6$, a mixture of two normal distributions with the same standard deviation $1$ and equal weights, with initial means $\mu_1=0$ and $\mu_2=6$. Compute the responsibilities, then the new means and weights after one iteration.

### Exercise 3.11 ⭐⭐ — Counting parameters, computing a BIC (section 3.3.3)

(a) How many free parameters does a Gaussian mixture with full covariances have, with $K$ components in dimension $p$? Evaluate for $p=7$, $K=4$, then $K=5$. (b) With $n=12{,}000$, $\ln\hat L_4=-52{,}500$ and $\ln\hat L_5=-51{,}300$, which $K$ minimizes the BIC? (c) By how much, at least, should the log-likelihood increase from $K=4$ to $K=5$ for the BIC to prefer $K=5$?

### Exercise 3.12 ⭐⭐ — The perplexity of t-SNE (section 3.4.1)

The probabilities of choosing each of the four neighbors of a point are $(0.5,\ 0.25,\ 0.125,\ 0.125)$. (a) Compute the entropy in bits, then the perplexity. (b) What is the perplexity of a uniform distribution over $m$ neighbors? (c) Interpret: what does "choosing perplexity $30$" mean?

## Solutions

### Solution 3.1

- Point $1$: $a=|1-3|=2$; $b=(6+8+10)/3=8$; $s=1-2/8=0.75$.
- Point $3$: $a=2$; $b=(4+6+8)/3=6$; $s=1-2/6\approx0.667$.
- Point $7$: $a=(|7-9|+|7-11|)/2=(2+4)/2=3$; $b=(|7-1|+|7-3|)/2=(6+4)/2=5$; $s=1-3/5=0.4$.
- Point $9$: $a=(2+2)/2=2$; $b=(8+6)/2=7$; $s=1-2/7\approx0.714$.
- Point $11$: $a=(4+2)/2=3$; $b=(10+8)/2=9$; $s=1-3/9\approx0.667$.

Average silhouette: $(0.75+0.667+0.4+0.714+0.667)/5\approx0.640$. Check:

```python
from sklearn.metrics import silhouette_samples
pts = np.array([[1.], [3.], [7.], [9.], [11.]]); lab = np.array([0, 0, 1, 1, 1])
print(silhouette_samples(pts, lab).round(3), silhouette_samples(pts, lab).mean().round(3))
```
<!--output-->
```text
[0.75  0.667 0.4   0.714 0.667] 0.64
```

### Solution 3.2

The means are $2$ (cluster $A$) and $9$ (cluster $B$); the overall mean is $31/5=6.2$.
$W=(1+1)+(4+0+4)=10$; $B=2(2-6.2)^2+3(9-6.2)^2=35.28+23.52=58.8$ (we check that $W+B=68.8=\sum(x_i-6.2)^2$).
$\mathrm{CH}=\dfrac{58.8/(2-1)}{10/(5-2)}=17.64$. Average distances to the center: $s_A=1$, $s_B=(2+0+2)/3\approx1.333$; distance between centers: $7$; $\mathrm{DB}=(1+1.333)/7\approx0.333$.

```python
print(round(calinski_harabasz_score(pts, lab), 2), round(davies_bouldin_score(pts, lab), 3))
```
<!--output-->
```text
17.64 0.333
```

### Solution 3.3

$\sum_{ij}\binom{n_{ij}}2=\binom{20}2+\binom52+\binom32+\binom{15}2+\binom22+\binom42+\binom{21}2=190+10+3+105+1+6+210=525$.
Row totals $25,20,25$: $\sum_i\binom{a_i}2=300+190+300=790$. Column totals $23,24,23$: $\sum_j\binom{b_j}2=253+276+253=782$. $\binom{70}2=2{,}415$.
Value expected by chance: $790\times782/2{,}415\approx255.8$; maximum: $(790+782)/2=786$.
$\mathrm{ARI}=\dfrac{525-255.8}{786-255.8}\approx0.508$. Purity: $(20+15+21)/70=0.8$: the purity (80%) looks much better than the ARI, which removes the part due to chance.

```python
M = np.array([[20, 5, 0], [3, 15, 2], [0, 4, 21]])
row, col = np.indices((3, 3))
found, true = np.repeat(row.ravel(), M.ravel()), np.repeat(col.ravel(), M.ravel())   # one row per customer
print(round(adjusted_rand_score(true, found), 3), M.max(axis=1).sum() / M.sum())
```
<!--output-->
```text
0.508 0.8
```

(Careful: purity takes the maximum of each **row**; here $20,15,21$.)

### Solution 3.4

*Proof.* Let $(C_1,\dots,C_k;\boldsymbol\mu_1,\dots,\boldsymbol\mu_k)$ be an optimal solution with $k$ clusters, of inertia $W_k^*$. If no cluster contains two distinct points, $W_k^*=0$ and there is nothing to prove. Otherwise, take a cluster $j$ with at least two distinct points and remove a point $\mathbf x$ from it to make a cluster of its own, with center $\mathbf x$: the inertia of this point becomes $0$, and that of cluster $j$, recomputed with its new mean, cannot increase (the mean minimizes the sum of squares). We obtain a partition into $k+1$ clusters of inertia $\le W_k^*$, so $W_{k+1}^*\le W_k^*$. In the extreme case ($k=n$), the inertia is zero. *Consequence*: minimizing the inertia over $k$ would always lead to the largest possible $k$; it can only be used to spot an **elbow**, or must be replaced by a criterion that penalizes $k$.

```python
print([round(KMeans(k, n_init=5, random_state=0).fit(Z).inertia_) for k in range(1, 9)])
```
<!--output-->
```text
[84000, 62970, 45645, 36775, 32812, 30349, 28889, 27542]
```

### Solution 3.5

Rule: $k=1$: $0\ge0.30-0.01$? no. $k=2$: $0.30\ge0.62-0.01$? no. $k=3$: $0.62\ge0.75-0.02=0.73$? no. $k=4$: $0.75\ge0.77-0.04=0.73$? **yes**: the rule selects $k=4$. The argmax is $k=5$ ($0.77$). The two differ because the rule accepts a smaller $k$ as soon as the next gain ($0.02$) is below the uncertainty of the estimate ($s_5=0.04$): it prefers the simpler model when the gain is statistically indistinguishable.

### Solution 3.6

Sum of the eigenvalues: $8$ (the total variance). Share of variance: $1$ component: $4.2/8=52.5\%$; $2$: $6.3/8=78.75\%$; $3$: $7.2/8=90\%$. So it takes **3** components to keep at least $90\%$. Relative reconstruction error with $2$ components: $1-0.7875=0.2125$, that is, $21.25\%$ (Eckart–Young theorem).

```python
ev = np.array([4.2, 2.1, 0.9, 0.5, 0.2, 0.1]); print(np.cumsum(ev) / ev.sum())
```
<!--output-->
```text
[0.525  0.7875 0.9    0.9625 0.9875 1.    ]
```

### Solution 3.7

$k\ge4\ln n/(\varepsilon^2/2-\varepsilon^3/3)$ with $\ln10{,}000\approx9.21$. For $\varepsilon=0.25$: denominator $0.03125-0.00521=0.02604$, so $k\ge1{,}415$ (the library gives $1{,}414$, because it truncates). For $\varepsilon=0.1$: $0.005-0.00033=0.00467$, so $k\ge7{,}895$ (the library gives $7{,}894$). We go from $50{,}000$ features to about $1{,}400$ (a reduction by a factor of 35) for $\pm25\%$ on the squared distances, but to $7{,}900$ (a factor of 6) for $\pm10\%$. The bound does not depend on $p$, and only logarithmically on $n$: it is precious when $p$ is huge, but it becomes **worse than trivial** when $\varepsilon$ is very small (it then asks for more than $p$ dimensions).

```python
from sklearn.random_projection import johnson_lindenstrauss_min_dim
print(johnson_lindenstrauss_min_dim(10_000, eps=0.25), johnson_lindenstrauss_min_dim(10_000, eps=0.1))
```
<!--output-->
```text
1414 7894
```

### Solution 3.8

(a) For one coordinate, $U=X_j-Y_j$ is triangular on $[-1,1]$: $\mathbb E[U^2]=\mathbb E[X^2]-2\mathbb E[X]\mathbb E[Y]+\mathbb E[Y^2]=\tfrac13-\tfrac12+\tfrac13=\tfrac16$ and $\mathbb E[U^4]=\tfrac1{15}$ (integral against the triangular density). Hence $\operatorname{Var}(U^2)=\tfrac1{15}-\tfrac1{36}=\tfrac7{180}$. Since the coordinates are independent, $\mathbb E[D^2]=d/6$ and $\operatorname{Var}(D^2)=7d/180$.
(b) $\dfrac{\sqrt{7d/180}}{d/6}=\sqrt{\dfrac{7\times36}{180\,d}}=\sqrt{\dfrac{1.4}{d}}$.
(c) By the delta method, the relative spread of $D=\sqrt{D^2}$ is half as large: $\approx0.5\sqrt{1.4/d}\approx0.5916/\sqrt d$. For $d=50$: $0.0837$; for $d=1{,}000$: $0.0187$. The book measures $0.086$ and $0.018$ (table of 3.2.1): the agreement is good.

```python
for d in (50, 1000): print(d, round(0.5 * np.sqrt(1.4 / d), 4))
```
<!--output-->
```text
50 0.0837
1000 0.0187
```

### Solution 3.9

Useful distances: $P_1P_2=P_1P_3=P_2P_4=P_3P_4=1$; $P_2P_3=P_1P_4=\sqrt2\approx1.414>1.2$; $P_4P_5=\sqrt{1+0.25}\approx1.118\le1.2$; $P_6P_7=P_6P_8=0.5$; $P_7P_8\approx0.707$.
Neighborhoods (including the point itself): $P_1:\{P_1,P_2,P_3\}$ (3, **core**); $P_2:\{P_2,P_1,P_4\}$ (3, core); $P_3:\{P_3,P_1,P_4\}$ (3, core); $P_4:\{P_4,P_2,P_3,P_5\}$ (4, core); $P_5:\{P_5,P_4\}$ (2, not a core point, but a neighbor of the core point $P_4$: **border**); $P_6,P_7,P_8$: each has 3 points: **core**; $P_9$: alone, **noise**. Clusters: $\{P_1,\dots,P_5\}$ and $\{P_6,P_7,P_8\}$; noise: $P_9$.

```python
P = np.array([[0, 0], [1, 0], [0, 1], [1, 1], [2, 1.5], [5, 5], [5.5, 5], [5, 5.5], [10, 0]])
db = DBSCAN(eps=1.2, min_samples=3).fit(P); print(db.labels_, [int(i) + 1 for i in sorted(db.core_sample_indices_)])
```
<!--output-->
```text
[ 0  0  0  0  0  1  1  1 -1] [1, 2, 3, 4, 6, 7, 8]
```

### Solution 3.10

Responsibility of cluster 1: $\gamma_1(x)=1/\big(1+e^{-[(x-6)^2-x^2]/2}\big)$. $x=0$: $(36-0)/2=18$, $\gamma_1\approx1$; $x=2$: $(16-4)/2=6$, $\gamma_1=1/(1+e^{-6})\approx0.9975$; $x=3$: $(9-9)/2=0$, $\gamma_1=0.5$; $x=6$: $(0-36)/2=-18$, $\gamma_1\approx0$.
New means: $\mu_1=\dfrac{0\times1+2\times0.9975+3\times0.5}{1+0.9975+0.5}\approx1.399$; with $\gamma_2=1-\gamma_1$: $\mu_2=\dfrac{2\times0.0025+3\times0.5+6\times1}{0+0.0025+0.5+1}\approx4.995$. Weights: $\pi_1=2.4975/4\approx0.624$ and $\pi_2\approx0.376$.

```python
xx = np.array([0.0, 2.0, 3.0, 6.0]); g = 1 / (1 + np.exp(-((xx - 6) ** 2 - xx ** 2) / 2)); G = np.column_stack([g, 1 - g])
print(g.round(4), (G * xx[:, None]).sum(0) / G.sum(0), G.sum(0) / 4)
```
<!--output-->
```text
[1.     0.9975 0.5    0.    ] [1.39940602 4.99506283] [0.62438184 0.37561816]
```

### Solution 3.11

(a) $q=Kp+K\dfrac{p(p+1)}2+(K-1)$: $p=7$ gives $K\times(7+28)+(K-1)=35K+K-1=36K-1$: $q=143$ for $K=4$, $q=179$ for $K=5$. (b) $\ln n=\ln12{,}000\approx9.393$. $\mathrm{BIC}_4=105{,}000+143\times9.393\approx106{,}343$; $\mathrm{BIC}_5=102{,}600+179\times9.393\approx104{,}281$: the BIC selects $K=5$. (c) We need $2\Delta\ln\hat L>(179-143)\ln n$, that is, $\Delta\ln\hat L>36\times9.393/2\approx169$: going to $K=5$ must gain **at least 169 units** of log-likelihood. Here, the gain is $1{,}200$: far beyond the threshold.

```python
n = 12000
print(round(105000 + 143 * np.log(n)), round(102600 + 179 * np.log(n)), round(36 * np.log(n) / 2, 1))
```
<!--output-->
```text
106343 104281 169.1
```

### Solution 3.12

(a) $H=-\sum p\log_2p=0.5\times1+0.25\times2+2\times0.125\times3=0.5+0.5+0.75=1.75$ bits; perplexity $2^{1.75}\approx3.36$. (b) For the uniform distribution over $m$ neighbors, $H=\log_2m$, so the perplexity is exactly $m$. (c) Choosing perplexity $30$ amounts to setting, for **each** point, the width $\sigma_i$ so that its neighborhood distribution has the same entropy as a uniform distribution over about $30$ neighbors: it is an **effective** number of neighbors, which adapts to the local density.

```python
p = np.array([0.5, 0.25, 0.125, 0.125]); print(2 ** (-(p * np.log2(p)).sum()))
```
<!--output-->
```text
3.363585661014858
```
