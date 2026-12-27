## 3.3 ➕ Going further: DBSCAN, hierarchical clustering, Gaussian mixtures

> 🧭 **Optional section.** It extends 3.1 with three methods, each of which lifts an assumption of k-means: that clusters are **balls** (DBSCAN and the hierarchical linkages), that they are **clear-cut** (Gaussian mixtures give "soft" memberships). You can skip it without losing the thread of the chapter.

k-means assumes, without saying so, that each cluster is a **convex** and roughly **spherical** region around its center: it cuts space into Voronoi cells. When clusters are elongated, curved or intertwined, this assumption betrays the data. The textbook case is that of the **two moons**: two interlocking crescents. A human sees two groups at once; k-means, which has to cut space with a straight line, mixes them.

### 3.3.1 DBSCAN: clusters as dense regions

**DBSCAN** (Ester et al., 1996) defines a cluster as a **dense region** separated from other dense regions by empty areas. It does not need to know the number of clusters, it accepts any shape, and above all it has a natural answer for the points that belong to no cluster: they are **noise**.

It has only two parameters: a radius $\varepsilon$ and a minimum count $m$ (`min_samples`). For a point $\mathbf x$, its **neighborhood** is the set of points at a distance of at most $\varepsilon$ from it (itself included). The points then fall into three types:

- a **core** point has at least $m$ points in its neighborhood;
- a **border** point is not a core point, but lies in the neighborhood of one;
- a **noise** point is neither.

A cluster is the set of points obtained by starting from a core point and **moving step by step from one neighboring core point to the next** (two core points are connected if they are at a distance $\le\varepsilon$), to which we add their border points.

**An example by hand, in dimension 1.** Nine values: $1;\ 1.2;\ 1.4;\ 1.85;\ 2.5;\ 5;\ 5.1;\ 5.3;\ 9$, with $\varepsilon=0.5$ and $m=3$.

- The neighborhood of $1$ is $\{1;\ 1.2;\ 1.4\}$: three points, so it is a **core** point. The same goes for $1.2$ (neighborhood $\{1;\ 1.2;\ 1.4\}$) and for $1.4$ (neighborhood $\{1;\ 1.2;\ 1.4;\ 1.85\}$).
- The point $1.85$ has only two points in its neighborhood ($1.4$ and itself): it is not a core point; but it is at $0.45$ from the core point $1.4$, so it is a **border** point: it joins the first cluster.
- The point $2.5$ is at $0.65$ from the nearest point: neither a core point nor the neighbor of one, it is **noise**.
- $5$, $5.1$ and $5.3$ form a second cluster, each of them being a core point. Finally, $9$ is noise.

```python hide
from sklearn.cluster import DBSCAN, AgglomerativeClustering
x1 = np.array([1, 1.2, 1.4, 1.85, 2.5, 5, 5.1, 5.3, 9]).reshape(-1, 1)
db = DBSCAN(eps=0.5, min_samples=3).fit(x1)
type_pt = ["core" if i in db.core_sample_indices_ else ("noise" if db.labels_[i] == -1 else "border") for i in range(len(x1))]
print(pd.DataFrame({"value": x1.ravel(), "type": type_pt, "cluster": db.labels_}).to_string(index=False))
```
<!--output-->
```text
 value   type  cluster
  1.00   core        0
  1.20   core        0
  1.40   core        0
  1.85 border        0
  2.50  noise       -1
  5.00   core        1
  5.10   core        1
  5.30   core        1
  9.00  noise       -1
```

```python hide-code
print(pd.DataFrame({"value": x1.ravel(), "type": type_pt, "cluster": db.labels_}).to_string(index=False))
```
<!--output-->
```text
 value   type  cluster
  1.00   core        0
  1.20   core        0
  1.40   core        0
  1.85 border        0
  2.50  noise       -1
  5.00   core        1
  5.10   core        1
  5.30   core        1
  9.00  noise       -1
```

The library's table confirms the reasoning: two clusters (labels $0$ and $1$), six core points, one border point and two noise points (label $-1$).

**Choosing $\varepsilon$ and $m$.** The minimum count $m$ is usually set to $2p$ ($p$ being the dimension), or more when the data are noisy. The radius $\varepsilon$ is read on the **$k$-distance plot**: for each point, we compute the distance to its $m$-th nearest neighbor (the point itself counting as the first, as in the neighborhood), we sort these distances, and we look for the "elbow" of the curve, beyond which the distances climb sharply (the isolated points). On the two moons, with $m=5$, the distance to the 5th neighbor is at most $0.057$ for half of the points and at most $0.128$ for $99\%$ of them.

```python hide
from sklearn.datasets import make_moons
from sklearn.neighbors import NearestNeighbors
Xm, ym = make_moons(600, noise=0.07, random_state=0)
nn = NearestNeighbors(n_neighbors=5).fit(Xm)
kd = np.sort(nn.kneighbors(Xm)[0][:, -1])
print("distance to the 5th neighbor, quantiles 50 / 90 / 95 / 99%:", np.quantile(kd, [.5, .9, .95, .99]).round(3))
rows = []
for eps in (0.05, 0.1, 0.15, 0.2, 0.3):
    lab = DBSCAN(eps=eps, min_samples=5).fit_predict(Xm)
    rows.append({"epsilon": eps, "clusters": len(set(lab)) - (1 if -1 in lab else 0), "noise points": int((lab == -1).sum()), "ARI": round(adjusted_rand_score(ym, lab), 3)})
tab_eps = pd.DataFrame(rows); print(tab_eps.to_string(index=False))
lab_km = KMeans(2, n_init=10, random_state=0).fit_predict(Xm)
lab_db = DBSCAN(eps=0.15, min_samples=5).fit_predict(Xm)
linkages = {}
for linkage in ("single", "complete", "average", "ward"):
    linkages[linkage] = AgglomerativeClustering(2, linkage=linkage).fit_predict(Xm)
link_name = {"single": "single", "complete": "complete", "average": "average", "ward": "Ward"}
tab_link = pd.DataFrame([{"method": "k-means (k=2)", "ARI": round(adjusted_rand_score(ym, lab_km), 3)}, {"method": "DBSCAN (epsilon=0.15)", "ARI": round(adjusted_rand_score(ym, lab_db), 3)}] +
                        [{"method": f"hierarchical, {link_name[l]} linkage", "ARI": round(adjusted_rand_score(ym, linkages[l]), 3)} for l in linkages])
print(tab_link.to_string(index=False))
fig, ax = plt.subplots(1, 4, figsize=(11, 2.9))
for a, lab, title in zip(ax, (lab_km, lab_db, linkages["single"], linkages["ward"]), ("k-means ($k=2$)", "DBSCAN ($\\varepsilon=0.15$)", "Hierarchical, single linkage", "Hierarchical, Ward linkage")):
    cl = np.where(lab == -1, 2, lab); colors = [BLUE, ORANGE, MUTED]
    a.scatter(Xm[:, 0], Xm[:, 1], c=[colors[v] for v in cl], s=7); a.set_title(title, fontsize=9); a.grid(False); a.set_xticks([]); a.set_yticks([])
plt.tight_layout(); save(fig, "ch03-moons.png")
fig, ax = plt.subplots(figsize=(4.8, 3.0))
ax.plot(np.arange(len(kd)), kd, color=BLUE, lw=1.8)
for e, col in ((0.05, RED), (0.15, AQUA)): ax.axhline(e, color=col, ls="--", lw=1); ax.text(10, e + 0.004, f"$\\varepsilon={e}$", fontsize=8, color=col)
ax.set_xlabel("sorted points"); ax.set_ylabel("distance to the 5th nearest neighbor"); ax.set_title("$k$-distance plot (two moons)", fontsize=9)
plt.tight_layout(); save(fig, "ch03-kdistances.png")
```
<!--output-->
```text
distance to the 5th neighbor, quantiles 50 / 90 / 95 / 99%: [0.057 0.091 0.107 0.128]
 epsilon  clusters  noise points   ARI
    0.05        35           266 0.021
    0.10         2             4 0.987
    0.15         2             0 1.000
    0.20         2             0 1.000
    0.30         1             0 0.000
                        method   ARI
                 k-means (k=2) 0.252
         DBSCAN (epsilon=0.15) 1.000
  hierarchical, single linkage 1.000
hierarchical, complete linkage 0.426
 hierarchical, average linkage 0.557
    hierarchical, Ward linkage 0.557
figure: ch03-moons.png
figure: ch03-kdistances.png
```

```python hide-code
print(tab_eps.to_string(index=False))
```
<!--output-->
```text
 epsilon  clusters  noise points   ARI
    0.05        35           266 0.021
    0.10         2             4 0.987
    0.15         2             0 1.000
    0.20         2             0 1.000
    0.30         1             0 0.000
```

![Two interlocking moons: k-means, DBSCAN with $\varepsilon=0.15$, hierarchical clustering with single linkage and with Ward linkage. Gray points would be noise.](figures/ch03-moons.png)

![$k$-distance plot of the two moons (distance to the 5th neighbor, sorted) with two of the values of $\varepsilon$ tested.](figures/ch03-kdistances.png)

The sensitivity to $\varepsilon$ is clear. Too small ($0.05$), it **fragments** the moons into 35 tiny clusters and declares 266 points "noise" (ARI $0.021$). In the interval from $0.1$ to $0.2$, it recovers the two moons (ARI $0.987$ to $1.0$). Too large ($0.3$), the two moons **merge** into a single cluster (zero ARI). This is the main limitation of DBSCAN: one radius for the whole population, hence a **single density**. When the clusters have very different densities, no $\varepsilon$ is right.

> ⚠️ **DBSCAN does not work everywhere.** On the shop's customers, it fails: the distributions are skewed and the cloud forms a **continuum** of varying densities. With $m=14$ ($=2p$), $\varepsilon=0.8$ gives 3 clusters but **16.5%** noise and an ARI of $0.214$ with the truth (against $0.487$ for k-means); $\varepsilon=0.5$ declares 86% of the points noise; $\varepsilon=1.2$ merges almost everything. The method excels on well-separated geometric shapes, not on behavioral profiles with blurry borders.

```python hide
nn14 = NearestNeighbors(n_neighbors=14).fit(Z)
d14 = nn14.kneighbors(Z)[0][:, -1]
rows = []
for eps in (0.5, 0.8, 1.2):
    lab = DBSCAN(eps=eps, min_samples=14).fit_predict(Z)
    rows.append({"epsilon": eps, "clusters": len(set(lab)) - (1 if -1 in lab else 0), "share of noise": round((lab == -1).mean(), 3), "ARI": round(adjusted_rand_score(c["true_segment"], lab), 3)})
tab_db_shop = pd.DataFrame(rows); print(tab_db_shop.to_string(index=False))
```
<!--output-->
```text
 epsilon  clusters  share of noise    ARI
     0.5         7           0.860 -0.016
     0.8         3           0.165  0.214
     1.2         2           0.008 -0.002
```

```python hide-code
print(tab_db_shop.to_string(index=False))
```
<!--output-->
```text
 epsilon  clusters  share of noise    ARI
     0.5         7           0.860 -0.016
     0.8         3           0.165  0.214
     1.2         2           0.008 -0.002
```

### 3.3.2 Hierarchical clustering, revisited through its linkages

Volume II (section 3.3.4) presented agglomerative hierarchical clustering: we start from $n$ clusters of one point and merge, at each step, the two closest clusters, which produces a **dendrogram** that we cut at the desired height. What remains is to define the distance between **two clusters**: this is the **linkage**.

- **Single linkage**: the smallest distance between a point of one cluster and a point of the other. It follows the "chains" of nearby points, so it recovers elongated shapes, but it is prone to **chaining** (a bridge of a few points merges two distinct clusters).
- **Complete linkage**: the largest distance. It produces compact clusters of limited diameter.
- **Average linkage**: the average distance over all pairs.
- **Ward linkage**: we merge the two clusters whose merger **increases the within-cluster variance** $W$ **the least**; it is the hierarchical counterpart of k-means, and it gives ball-shaped clusters.

On the two moons, the effect of the linkage is spectacular (see the table: single linkage recovers the crescents perfectly, the ARI of Ward linkage is modest).

```python hide-code
print(tab_link.to_string(index=False))
```
<!--output-->
```text
                        method   ARI
                 k-means (k=2) 0.252
         DBSCAN (epsilon=0.15) 1.000
  hierarchical, single linkage 1.000
hierarchical, complete linkage 0.426
 hierarchical, average linkage 0.557
    hierarchical, Ward linkage 0.557
```

Single linkage reaches an ARI of $1.0$; average linkage and Ward linkage, $0.557$; complete linkage, $0.426$; k-means, $0.252$. **No linkage is "the right one"**: each encodes an idea of the shape of a cluster. They share one practical limitation: hierarchical clustering generally has to store the distances between all pairs, a memory cost of the order of $n^2$: painless for a few thousand points, already heavy for our 12,000 customers (72 million distances), impossible for a few hundred thousand.

### 3.3.3 Gaussian mixtures: "soft" memberships

k-means assigns each customer to **one** cluster, with no middle ground. Yet a customer halfway between loyal and occasional does not really belong to either. **Gaussian mixture models** (GMM) capture this by assuming that the data are drawn from a **mixture of normal distributions**:

$$p(\mathbf x)=\sum_{k=1}^K\pi_k\,\mathcal N(\mathbf x\mid\boldsymbol\mu_k,\Sigma_k),\qquad \pi_k\ge0,\ \sum_k\pi_k=1.$$

Each cluster $k$ has its center $\boldsymbol\mu_k$, its **shape** (the covariance matrix $\Sigma_k$: a ball, an ellipse, a tilted ellipse) and its **weight** $\pi_k$. The big difference: for a customer $\mathbf x_i$, the model does not say "cluster 2", it gives the **membership probabilities** (or *responsibilities*)

$$\gamma_{ik}=\frac{\pi_k\,\mathcal N(\mathbf x_i\mid\boldsymbol\mu_k,\Sigma_k)}{\sum_{l=1}^K\pi_l\,\mathcal N(\mathbf x_i\mid\boldsymbol\mu_l,\Sigma_l)}.$$

The parameters are chosen by maximizing the likelihood, but the sum inside the logarithm makes a direct calculation impossible. We get around this with the **EM** algorithm (*Expectation–Maximization*, Dempster, Laird and Rubin, 1977), which alternates two simple steps:

- **E step** (expectation): with the current parameters, compute the responsibilities $\gamma_{ik}$;
- **M step** (maximization): update the parameters, treating the $\gamma_{ik}$ as weights:
$$N_k=\sum_i\gamma_{ik},\qquad \boldsymbol\mu_k=\frac1{N_k}\sum_i\gamma_{ik}\,\mathbf x_i,\qquad \Sigma_k=\frac1{N_k}\sum_i\gamma_{ik}(\mathbf x_i-\boldsymbol\mu_k)(\mathbf x_i-\boldsymbol\mu_k)^\top,\qquad \pi_k=\frac{N_k}n.$$

> 📐 **Where do these formulas come from?** Let us derive the update of $\boldsymbol\mu_k$. The log-likelihood is $\ell=\sum_i\ln\sum_k\pi_k\mathcal N(\mathbf x_i\mid\boldsymbol\mu_k,\Sigma_k)$. Since $\partial_{\boldsymbol\mu_k}\mathcal N(\mathbf x\mid\boldsymbol\mu_k,\Sigma_k)=\mathcal N\,\Sigma_k^{-1}(\mathbf x-\boldsymbol\mu_k)$, we get
> $$\frac{\partial\ell}{\partial\boldsymbol\mu_k}=\sum_i\underbrace{\frac{\pi_k\mathcal N(\mathbf x_i\mid\boldsymbol\mu_k,\Sigma_k)}{\sum_l\pi_l\mathcal N(\mathbf x_i\mid\boldsymbol\mu_l,\Sigma_l)}}_{\gamma_{ik}}\Sigma_k^{-1}(\mathbf x_i-\boldsymbol\mu_k).$$
> Setting this gradient to zero gives $\sum_i\gamma_{ik}(\mathbf x_i-\boldsymbol\mu_k)=0$, that is, $\boldsymbol\mu_k=\sum_i\gamma_{ik}\mathbf x_i/N_k$: **a mean weighted by the responsibilities**. The other formulas are proved in the same way (with a Lagrange multiplier for the constraint $\sum_k\pi_k=1$). One then shows (by Jensen's inequality, which provides a lower bound on $\ell$ that the E step makes exact at the current point) that **an EM iteration can never lower the likelihood**; the algorithm therefore converges to a **local** maximum, which means that, as with k-means, it has to be restarted several times.

> 💡 **k-means is a limiting case of EM.** If all the clusters are balls with the same variance $\sigma^2$ and the same weight, and we let $\sigma\to0$, the responsibilities become $0$s or $1$s (the nearest cluster wins): the E step becomes Lloyd's assignment, the M step becomes the update of the centers. A Gaussian mixture is a k-means "with nuances".

**One EM iteration by hand.** Four values, $0;\ 1;\ 4;\ 6$, two clusters. To keep the calculation manageable by hand, we simplify: both clusters have the same variance $\sigma^2=1$ and the same weight $1/2$, and **only the means** are to be estimated; we start from $\mu_1=0$ and $\mu_2=3$. The responsibility of cluster 1 for a value $x$ is $\gamma_1(x)=1/\big(1+e^{-[(x-\mu_2)^2-(x-\mu_1)^2]/2}\big)$.

- $x=0$: $(9-0)/2=4.5$, so $\gamma_1=1/(1+e^{-4.5})\approx0.989$.
- $x=1$: $(4-1)/2=1.5$, so $\gamma_1\approx0.818$.
- $x=4$: $(1-16)/2=-7.5$, so $\gamma_1\approx0.0006$; $x=6$: $\gamma_1\approx0$.

M step: $\mu_1=\dfrac{0\times0.989+1\times0.818+4\times0.0006}{0.989+0.818+0.0006}\approx0.454$ and, with $\gamma_2=1-\gamma_1$, $\mu_2=\dfrac{1\times0.182+4\times0.9994+6\times1}{0.011+0.182+0.9994+1}\approx4.642$. The two centers have moved close to their final values; two or three iterations are enough.

```python hide
from scipy.stats import norm
xe = np.array([0.0, 1.0, 4.0, 6.0]); mu = np.array([0.0, 3.0]); history = [mu.copy()]
g1 = None
for it in range(4):
    g = 1 / (1 + np.exp(-((xe - mu[1]) ** 2 - (xe - mu[0]) ** 2) / 2)); G = np.column_stack([g, 1 - g])
    if it == 0: g1 = g.copy()
    mu = (G * xe[:, None]).sum(0) / G.sum(0); history.append(mu.copy())
print("responsibilities of cluster 1 at iteration 1:", g1.round(4))
for it, m in enumerate(history): print("iteration", it, ": mu =", m.round(3))
# full EM (means, variances, weights) on 6 values, for the figure
xs = np.array([1.0, 1.5, 2.0, 5.0, 6.0, 6.5]); m_ = np.array([2.0, 4.0]); s_ = np.array([1.0, 1.0]); p_ = np.array([0.5, 0.5]); path = [(m_.copy(), s_.copy(), p_.copy())]
for it in range(6):
    r = p_ * norm.pdf(xs[:, None], m_, s_); r /= r.sum(1, keepdims=True); N = r.sum(0)
    m_ = (r * xs[:, None]).sum(0) / N; s_ = np.sqrt((r * (xs[:, None] - m_) ** 2).sum(0) / N); p_ = N / len(xs); path.append((m_.copy(), s_.copy(), p_.copy()))
ll = lambda m, s, p: np.log((p * norm.pdf(xs[:, None], m, s)).sum(1)).sum()
print("log-likelihood at iterations 0, 1, 2, 6:", [round(ll(*path[i]), 3) for i in (0, 1, 2, 6)])
print("final parameters: means", m_.round(3), "standard deviations", s_.round(3), "weights", p_.round(3))
grid = np.linspace(-1, 9, 400)
fig, ax = plt.subplots(1, 3, figsize=(10, 2.7), sharey=True)
for a, i in zip(ax, (0, 1, 6)):
    m, s, p = path[i]
    a.plot(grid, (p * norm.pdf(grid[:, None], m, s)).sum(1), color=BLUE, lw=2)
    for k, col in enumerate((ORANGE, AQUA)): a.plot(grid, p[k] * norm.pdf(grid, m[k], s[k]), color=col, lw=1.2, ls="--")
    a.plot(xs, np.zeros_like(xs) - 0.01, "|", color=INK2, ms=14); a.set_title(f"iteration {i}: $\\ell = {ll(m, s, p):.2f}$", fontsize=9)
ax[0].set_ylabel("density of the mixture")
plt.tight_layout(); save(fig, "ch03-em.png")
```
<!--output-->
```text
responsibilities of cluster 1 at iteration 1: [9.890e-01 8.176e-01 6.000e-04 0.000e+00]
iteration 0 : mu = [0. 3.]
iteration 1 : mu = [0.454 4.642]
iteration 2 : mu = [0.504 4.998]
iteration 3 : mu = [0.506 5.001]
iteration 4 : mu = [0.506 5.001]
log-likelihood at iterations 0, 1, 2, 6: [np.float64(-15.707), np.float64(-9.521), np.float64(-8.572), np.float64(-8.568)]
final parameters: means [1.5   5.833] standard deviations [0.408 0.624] weights [0.5 0.5]
figure: ch03-em.png
```

```python hide-code
print("responsibilities of cluster 1 at iteration 1:", g1.round(4))
for it, m in enumerate(history[:4]): print("iteration", it, ": mu =", m.round(3))
```
<!--output-->
```text
responsibilities of cluster 1 at iteration 1: [9.890e-01 8.176e-01 6.000e-04 0.000e+00]
iteration 0 : mu = [0. 3.]
iteration 1 : mu = [0.454 4.642]
iteration 2 : mu = [0.504 4.998]
iteration 3 : mu = [0.506 5.001]
```

![Three stages of the EM algorithm on six values: the mixture (blue) and its two components (dashed) at the start, after one iteration, then at convergence; the log-likelihood $\ell$ increases.](figures/ch03-em.png)

The program confirms the numbers found by hand: after one iteration, $\mu=(0.454;\ 4.642)$. The figure shows a **full** EM (means, standard deviations and weights) on six values: the likelihood increases at each iteration, as the theory guarantees.

**Choosing the number of components: the BIC criterion.** Unlike k-means, a GMM has a **likelihood**, and therefore a model selection criterion: the **BIC** (*Bayesian Information Criterion*), $\mathrm{BIC}=-2\ln\hat L+q\ln n$, where $q$ is the number of free parameters. It rewards the fit and penalizes complexity (lower is better). On the customers, with $p=7$ features and a full covariance, each component costs $7+28=35$ parameters (plus a weight).

```python hide
from sklearn.mixture import GaussianMixture
rows = []
for k in range(1, 9):
    g = GaussianMixture(k, covariance_type="full", n_init=3, random_state=0).fit(Z)
    rows.append({"k": k, "BIC": round(g.bic(Z)), "ARI with the truth": round(adjusted_rand_score(c["true_segment"], g.predict(Z)), 3)})
tab_bic = pd.DataFrame(rows); print(tab_bic.to_string(index=False))
rows = []
for ct in ("full", "diag", "spherical", "tied"):
    g = GaussianMixture(4, covariance_type=ct, n_init=3, random_state=0).fit(Z)
    rows.append({"covariance": ct, "BIC": round(g.bic(Z)), "ARI with the truth": round(adjusted_rand_score(c["true_segment"], g.predict(Z)), 3)})
tab_cov = pd.DataFrame(rows); print(tab_cov.to_string(index=False))
g4 = GaussianMixture(4, covariance_type="full", n_init=3, random_state=0).fit(Z)
pmax = g4.predict_proba(Z).max(axis=1)
print("share of customers whose highest membership probability is < 0.7:", round((pmax < 0.7).mean(), 3), "| < 0.9:", round((pmax < 0.9).mean(), 3))
fig, ax = plt.subplots(1, 2, figsize=(8.6, 2.9))
ax[0].plot(tab_bic["k"], tab_bic["BIC"] / 1000, "o-", color=BLUE, lw=1.8); ax[0].set_xlabel("number of components $k$"); ax[0].set_ylabel("BIC (thousands)"); ax[0].set_title("BIC: the fall slows down after $k=4$", fontsize=9)
ax[1].plot(tab_bic["k"], tab_bic["ARI with the truth"], "o-", color=ORANGE, lw=1.8); ax[1].set_xlabel("number of components $k$"); ax[1].set_ylabel("ARI with the hidden truth"); ax[1].set_title("Faithfulness to the truth (laboratory only)", fontsize=9)
plt.tight_layout(); save(fig, "ch03-bic.png")
```
<!--output-->
```text
 k    BIC  ARI with the truth
 1 207243               0.000
 2 180819               0.336
 3 117562               0.276
 4 106300               0.503
 5 104420               0.469
 6 102459               0.407
 7 101505               0.358
 8 101462               0.358
covariance    BIC  ARI with the truth
      full 106300               0.503
      diag 114379               0.477
 spherical 197934               0.497
      tied 181073               0.506
share of customers whose highest membership probability is < 0.7: 0.07 | < 0.9: 0.168
figure: ch03-bic.png
```

```python hide-code
print(tab_bic.to_string(index=False))
print(tab_cov.to_string(index=False))
print("share of customers with highest probability < 0.7:", round((pmax < 0.7).mean(), 3))
```
<!--output-->
```text
 k    BIC  ARI with the truth
 1 207243               0.000
 2 180819               0.336
 3 117562               0.276
 4 106300               0.503
 5 104420               0.469
 6 102459               0.407
 7 101505               0.358
 8 101462               0.358
covariance    BIC  ARI with the truth
      full 106300               0.503
      diag 114379               0.477
 spherical 197934               0.497
      tied 181073               0.506
share of customers with highest probability < 0.7: 0.07
```

![BIC of a Gaussian mixture with full covariance for each number of components (left) and ARI with the hidden truth (right).](figures/ch03-bic.png)

The BIC plunges until $k=4$ (from $117{,}562$ to $106{,}300$ between $k=3$ and $k=4$), then gains only small amounts ($104{,}420$ at $k=5$, $102{,}459$ at $k=6$, and barely $43$ from $k=7$ to $k=8$): the elbow is at $4$. Yet the BIC keeps decreasing slowly, because the features (counts, amounts) are **not exactly Gaussian**: small additional components serve to follow the skewness. At $k=4$, the full-covariance mixture reaches an ARI of $0.503$, slightly better than k-means ($0.487$).

The table of covariance types is a warning. The **spherical** covariance (balls, like k-means) has a very poor BIC ($197{,}934$) but an almost identical ARI ($0.497$); the **full** covariance has the best BIC ($106{,}300$). The BIC judges **the quality of the density fit**, the ARI judges **the quality of the partition**: these are two different goals, which do not always rank the models in the same way.

Finally, the special benefit of the mixture: **$7.0\%$** of the customers have a highest membership probability below $0.7$ (and $16.8\%$ below $0.9$), which means that they really are "between two clusters". This uncertainty, which a clear-cut k-means hides, is useful information: we can reserve the most targeted messages for the customers whose membership is certain.

> ✅ **Key takeaways (methods beyond k-means)**
> - **DBSCAN**: clusters = dense regions, any shape, explicit noise; but a single radius $\varepsilon$ (a single density), and unsuited to data that form a continuum.
> - **Hierarchical clustering**: the **linkage** (single, complete, average, Ward) defines the shape of the clusters; memory cost in $n^2$.
> - **Gaussian mixtures**: **probabilistic** memberships, elliptical shapes, estimation by **EM** (the likelihood never goes down, local optimum); the **BIC** guides the choice of $K$.
> - No method is superior in itself: we choose according to the likely shape of the clusters, then **validate** with the tests of 3.1.

> 📒 **Practice.** Workbook, chapter 3: applications 3.5 and 3.6, exercises 3.9 to 3.11.
