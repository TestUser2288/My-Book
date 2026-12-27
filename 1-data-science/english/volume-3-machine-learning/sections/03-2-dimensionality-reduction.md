## 3.2 Dimensionality reduction

> 💡 **Intuition.** A photograph of $64$ pixels does not need $64$ independent numbers to be recognized: neighboring pixels look alike, strokes repeat. Dimensionality reduction looks for **the short description** hidden behind long data: fewer features, almost the same information. It helps to **understand** (can we draw the data?), to **compress**, to **remove noise** and to **speed up** the models that follow.

Volume II presented the most famous of these methods, PCA (section 3.1). This section starts by explaining *why* reducing is often essential (the "curse of dimensionality"), recalls PCA in one page to measure what it keeps, then presents the methods that take over from PCA when its assumptions fail: data that are not linear, positive data to be interpreted in "parts", data so numerous that we can no longer center them, or so wide that we prefer a random projection.

### 3.2.1 Why reduce: the curse of dimensionality

When we add features, we expect to describe the customers *better*. Geometry says the opposite as soon as we reason with **distances**, the basis of many methods (k-nearest neighbors, k-means, kernels). Let us draw points uniformly in a cube of dimension $d$, and look at the distances between pairs of points.

For two points $\mathbf x$ and $\mathbf y$ whose coordinates are independent and identically distributed, the squared distance $\|\mathbf x-\mathbf y\|^2=\sum_{j=1}^d(x_j-y_j)^2$ is a sum of $d$ independent terms: its expected value grows like $d$ and its standard deviation like $\sqrt d$. The **relative spread** of the distances therefore decreases like $1/\sqrt d$: when $d$ grows, **all the distances become almost equal**, and the notion of "nearest neighbor" loses its meaning.

```python hide
from sklearn.metrics import pairwise_distances
rg = np.random.default_rng(1)
rows = []
for dim in (2, 5, 10, 50, 200, 1000):
    A = rg.uniform(size=(500, dim))
    D = pairwise_distances(A)[np.triu_indices(500, 1)]
    rows.append({"dimension": dim, "max/min ratio": round(D.max() / D.min(), 2), "std deviation / mean": round(D.std() / D.mean(), 3)})
conc = pd.DataFrame(rows)
print(conc.to_string(index=False))
fig, ax = plt.subplots(1, 2, figsize=(8.6, 2.9))
ax[0].plot(conc["dimension"], conc["max/min ratio"], "o-", color=BLUE, lw=1.8); ax[0].set_xscale("log"); ax[0].set_yscale("log")
ax[0].set_xlabel("dimension $d$"); ax[0].set_ylabel("largest / smallest distance"); ax[0].set_title("Distances get closer to one another", fontsize=9)
ax[1].plot(conc["dimension"], conc["std deviation / mean"], "o-", color=ORANGE, lw=1.8)
ax[1].plot(conc["dimension"], conc["std deviation / mean"].iloc[0] * np.sqrt(2 / conc["dimension"]), "--", color=MUTED, label="decrease in $1/\\sqrt{d}$ (guide)")
ax[1].set_xscale("log"); ax[1].set_xlabel("dimension $d$"); ax[1].set_ylabel("relative spread of distances"); ax[1].legend(frameon=False, fontsize=8)
ax[1].set_title("Relative spread of the distances", fontsize=9)
plt.tight_layout(); save(fig, "ch03-curse.png")
```
<!--output-->
```text
 dimension  max/min ratio  std deviation / mean
         2        1429.48                 0.475
         5          32.82                 0.283
        10           7.32                 0.193
        50           2.11                 0.086
       200           1.42                 0.042
      1000           1.18                 0.018
figure: ch03-curse.png
```

```python hide-code
print(conc.to_string(index=False))
```
<!--output-->
```text
 dimension  max/min ratio  std deviation / mean
         2        1429.48                 0.475
         5          32.82                 0.283
        10           7.32                 0.193
        50           2.11                 0.086
       200           1.42                 0.042
      1000           1.18                 0.018
```

![Distances between 500 points drawn uniformly in a cube of dimension $d$: the ratio of the largest to the smallest distance and the relative spread of the distances both decrease with $d$.](figures/ch03-curse.png)

In dimension 2, the largest distance is about $1{,}400$ times the smallest; in dimension 50, this ratio falls to $2.1$; in dimension 1,000, to $1.18$: every point is roughly at the same distance from every other. A k-means or a nearest-neighbor method that relies on these distances can no longer tell near from far.

> ⚠️ **An important nuance.** The curse is at its worst when the features are **independent** and **all relevant**. Real data almost always have a much poorer structure than their number of columns: the handwritten digits have 64 pixels but occupy a tiny portion of the space of possible images. This is what makes dimensionality reduction **possible**: we do not compress the whole space, only the small region where the data live.

### 3.2.2 PCA in one page, and what it keeps

Let us recall the essentials (Volume II, sections 3.1.3 and 3.1.4). For centered data $\mathbf X$ with $n$ rows and $p$ columns, PCA looks for the orthogonal directions of maximum variance; they are the eigenvectors of the covariance matrix, and the variance carried by the $j$-th direction is the eigenvalue $\lambda_j$. Keeping the first $m$ components amounts to projecting each observation onto the subspace of dimension $m$ that is closest to the data.

What we **lose** has an exact expression. By the **Eckart–Young** theorem, the best rank-$m$ approximation of $\mathbf X$ (in the sense of the sum of squared errors) is given by the truncated SVD, and the squared reconstruction error equals the sum of the **discarded** eigenvalues:

$$\sum_{i}\|\mathbf x_i-\hat{\mathbf x}_i\|^2=(n-1)\sum_{j>m}\lambda_j,\qquad\text{or, as a proportion: }\ 1-\frac{\lambda_1+\dots+\lambda_m}{\lambda_1+\dots+\lambda_p}.$$

The *relative* reconstruction error is therefore exactly **one minus the share of variance explained**: this is what makes the dashboard of PCA (the cumulative plot of the eigenvalues) so useful. Let us apply it to the 1,797 handwritten digits ($p=64$).

```python hide
from sklearn.decomposition import PCA
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import cross_val_score
Xd = digits.data / 16.0
yd = digits.target
pca_d = PCA().fit(Xd)
cum = np.cumsum(pca_d.explained_variance_ratio_)
print("variance of the first 5 components:", pca_d.explained_variance_ratio_[:5].round(3))
print("dimensions for 80 / 90 / 95 / 99%:", [int(np.searchsorted(cum, t) + 1) for t in (0.8, 0.9, 0.95, 0.99)])
rows = []
for m in (2, 5, 10, 20, 30, 40):
    pm = PCA(m).fit(Xd)
    R = pm.inverse_transform(pm.transform(Xd))
    err = ((Xd - R) ** 2).sum() / ((Xd - Xd.mean(0)) ** 2).sum()
    acc = cross_val_score(KNeighborsClassifier(5), pm.transform(Xd), yd, cv=5).mean()
    rows.append({"components": m, "variance kept": round(cum[m - 1], 3), "relative error": round(err, 3), "5-NN accuracy": round(acc, 3)})
tab_pca = pd.DataFrame(rows)
acc_raw = cross_val_score(KNeighborsClassifier(5), Xd, yd, cv=5).mean()
print(tab_pca.to_string(index=False)); print("5-NN accuracy on the 64 raw pixels:", round(acc_raw, 3))
fig, ax = plt.subplots(1, 2, figsize=(10, 3.0))
ax[0].plot(range(1, 65), cum, color=BLUE, lw=1.8)
for t, m in zip((0.8, 0.9, 0.95, 0.99), (13, 21, 29, 41)):
    ax[0].plot([m], [t], "o", color=ORANGE, ms=5); ax[0].text(m + 1.5, t - 0.045, f"{int(t * 100)}%: {m}", fontsize=8, color=INK2)
ax[0].set_xlabel("number of components"); ax[0].set_ylabel("cumulative variance"); ax[0].set_title("Handwritten digits: variance kept", fontsize=9)
ax[1].plot(tab_pca["components"], tab_pca["5-NN accuracy"], "o-", color=AQUA, lw=1.8, label="5-NN accuracy (cross-validation)")
ax[1].axhline(acc_raw, color=MUTED, ls="--", lw=1, label="64 raw pixels")
ax[1].set_xlabel("number of components"); ax[1].set_ylabel("accuracy"); ax[1].legend(frameon=False, fontsize=8, loc="lower right"); ax[1].set_title("Recognizing a digit with few dimensions", fontsize=9)
plt.tight_layout(); save(fig, "ch03-digits-pca.png")
fig, ax = plt.subplots(4, 6, figsize=(7.4, 5.0))
indices = [3, 8, 20, 29, 45, 77]
for col, i in enumerate(indices):
    ax[0, col].imshow(Xd[i].reshape(8, 8), cmap="gray_r"); ax[0, col].set_title(f"digit {yd[i]}", fontsize=8)
    for row, m in enumerate((2, 10, 30), start=1):
        pm = PCA(m).fit(Xd); r = pm.inverse_transform(pm.transform(Xd[i:i + 1]))[0]
        ax[row, col].imshow(r.reshape(8, 8), cmap="gray_r")
        if col == 0: ax[row, col].set_ylabel(f"{m} components", fontsize=8)
for a in ax.ravel(): a.set_xticks([]); a.set_yticks([]); a.grid(False)
ax[0, 0].set_ylabel("original", fontsize=8)
plt.tight_layout(); save(fig, "ch03-digits-reconstruction.png")
```
<!--output-->
```text
variance of the first 5 components: [0.149 0.136 0.118 0.084 0.058]
dimensions for 80 / 90 / 95 / 99%: [13, 21, 29, 41]
 components  variance kept  relative error  5-NN accuracy
          2          0.285           0.715          0.603
          5          0.545           0.455          0.888
         10          0.738           0.262          0.937
         20          0.894           0.106          0.959
         30          0.959           0.041          0.962
         40          0.988           0.012          0.961
5-NN accuracy on the 64 raw pixels: 0.963
figure: ch03-digits-pca.png
figure: ch03-digits-reconstruction.png
```

```python hide-code
print(tab_pca.to_string(index=False))
print("5-NN accuracy on the 64 raw pixels:", round(acc_raw, 3))
```
<!--output-->
```text
 components  variance kept  relative error  5-NN accuracy
          2          0.285           0.715          0.603
          5          0.545           0.455          0.888
         10          0.738           0.262          0.937
         20          0.894           0.106          0.959
         30          0.959           0.041          0.962
         40          0.988           0.012          0.961
5-NN accuracy on the 64 raw pixels: 0.963
```

![Left: cumulative variance of the principal components of the handwritten digits and number of components needed for 80, 90, 95 and 99%. Right: accuracy of a 5-nearest-neighbors classifier for each number of components kept, compared with the 64 raw pixels.](figures/ch03-digits-pca.png)

![Four rows: six original digits, then their reconstruction with 2, 10 and 30 principal components.](figures/ch03-digits-reconstruction.png)

Three readings. **(i)** It takes $13$ components to keep $80\%$ of the variance, $21$ for $90\%$, $29$ for $95\%$ and $41$ for $99\%$: a threefold compression with no visible loss. **(ii)** The relative reconstruction error does match "one minus the variance kept" (with $10$ components: $0.738$ of variance kept and $0.262$ of error, as Eckart–Young says). **(iii)** Above all, **the information needed to recognize a digit survives the compression**: with $20$ components, the accuracy of a 5-nearest-neighbors classifier is $0.959$ against $0.963$ on the $64$ raw pixels, whereas with $2$ components it falls to $0.603$. The reconstruction figure shows it: with $2$ components we can barely guess the shape, with $10$ we can read the digit, with $30$ we no longer see the difference.

### 3.2.3 When the structure is not linear: kernel PCA

PCA only finds **linear** directions. On two concentric circles, no straight line separates the inner circle from the outer one: the first principal component, which is a direction, mixes them.

**Kernel PCA** (Schölkopf et al., 1998) gets around this limit with a remarkable idea: instead of projecting the data themselves, we first send them into a space of very high dimension where they become separable, then run a PCA there, **without ever computing** this space **explicitly**. All we need are the **dot products** between points in this space, and these are supplied by a function called a **kernel**, for example the Gaussian kernel:

$$k(\mathbf x,\mathbf y)=\exp\!\big(-\gamma\,\|\mathbf x-\mathbf y\|^2\big).$$

The method has four steps: (1) compute the Gram matrix $K_{ij}=k(\mathbf x_i,\mathbf x_j)$; (2) **center** it in the transformed space, $\tilde K=K-\mathbf 1K-K\mathbf 1+\mathbf 1K\mathbf 1$ where $\mathbf 1$ is the $n\times n$ matrix whose entries all equal $1/n$; (3) compute its eigenvalues $\lambda_j$ and eigenvectors $\mathbf v_j$; (4) the coordinates of point $i$ on the $j$-th component are $\sqrt{\lambda_j}\,v_{j,i}$.

```python hide
from sklearn.datasets import make_circles
from sklearn.decomposition import KernelPCA
from sklearn.linear_model import LogisticRegression
Xc, yc = make_circles(600, factor=0.3, noise=0.05, random_state=0)
pca_c = PCA(2).fit_transform(Xc)
kpca = KernelPCA(2, kernel="rbf", gamma=2).fit_transform(Xc)
sep = {name: round(LogisticRegression().fit(Zc[:, :1], yc).score(Zc[:, :1], yc), 3) for name, Zc in [("PCA", pca_c), ("kernel PCA", kpca)]}
print("accuracy of a threshold on the 1st component:", sep)
fig, ax = plt.subplots(1, 3, figsize=(10, 3.0))
for a, M, title in zip(ax, (Xc, pca_c, kpca), ("Data: two circles", "PCA: the 1st component mixes everything", "Kernel PCA (Gaussian, $\\gamma=2$)")):
    a.scatter(M[:, 0], M[:, 1], c=np.where(yc == 0, ORANGE, BLUE), s=8, alpha=0.8); a.set_title(title, fontsize=9); a.grid(False)
plt.tight_layout(); save(fig, "ch03-kpca.png")
```
<!--output-->
```text
accuracy of a threshold on the 1st component: {'PCA': 0.498, 'kernel PCA': 1.0}
figure: ch03-kpca.png
```

```python hide-code
print("accuracy of a threshold on the 1st component:", sep)
```
<!--output-->
```text
accuracy of a threshold on the 1st component: {'PCA': 0.498, 'kernel PCA': 1.0}
```

![Two concentric circles: the data, their projection by linear PCA, then by Gaussian kernel PCA, which separates the two circles along the first component.](figures/ch03-kpca.png)

A simple threshold on the first component separates the circles with an accuracy of $0.498$ with PCA (pure chance) and $1.0$ with kernel PCA. Two words of caution: the kernel parameter $\gamma$ **decides** what the method sees (too large, each point is isolated; too small, the kernel becomes almost linear) and it is tuned by validation, like any hyperparameter (section 1.5); and, unlike with PCA, **reconstruction** is not direct (going back from a position in the transformed space to a point of the original space is an approximate "pre-image" problem).

### 3.2.4 Truncated SVD: when we cannot center

PCA requires **centering** the data, which destroys **sparsity**: a matrix of $100{,}000$ documents and $50{,}000$ words, almost entirely made of zeros, becomes dense once centered, and therefore impossible to store. **Truncated SVD** (`TruncatedSVD`) applies the same singular value decomposition **without centering**; it preserves sparsity and stays computable. When the columns are already centered, it coincides with PCA. Applied to tables of word counts, it is called **latent semantic analysis** (LSA).

```python hide
from sklearn.decomposition import TruncatedSVD, NMF
sv = TruncatedSVD(10, random_state=0).fit(Xd)
print("variance explained by 10 components: truncated SVD", round(sv.explained_variance_ratio_.sum(), 3), "| PCA", round(PCA(10).fit(Xd).explained_variance_ratio_.sum(), 3))
```
<!--output-->
```text
variance explained by 10 components: truncated SVD 0.732 | PCA 0.738
```

```python hide-code
print("variance explained by 10 components: truncated SVD", round(sv.explained_variance_ratio_.sum(), 3), "| PCA", round(PCA(10).fit(Xd).explained_variance_ratio_.sum(), 3))
```
<!--output-->
```text
variance explained by 10 components: truncated SVD 0.732 | PCA 0.738
```

On the digits, whose pixels are not centered, the two methods give almost the same share of variance explained by $10$ components ($0.732$ against $0.738$): the tiny difference comes from the lack of centering.

### 3.2.5 Non-negative factorization: describing by parts

Principal components have positive and negative coefficients: an image is described as a mixture in which some directions *subtract* information, which makes the components hard to read ("half of one digit, minus another"). When the data are **positive** (pixels, counts, amounts), we can demand a **purely additive** description.

**Non-negative matrix factorization** (NMF, Lee and Seung, 1999) approximates the data matrix $V\ (n\times p)$ by a product of two matrices whose entries are positive or zero:

$$V\approx WH,\qquad W\ge0\ (n\times m),\quad H\ge0\ (m\times p),$$

by minimizing $\|V-WH\|_F^2$. Each row of $H$ is a "part" (a basic pattern); each observation is a **sum** of parts weighted by its row of $W$. Lee and Seung's multiplicative updates, $H\leftarrow H\circ\dfrac{W^\top V}{W^\top WH}$ and $W\leftarrow W\circ\dfrac{VH^\top}{WHH^\top}$ (products and quotients taken *entry by entry*), preserve positivity and never increase the error.

```python hide
nmf = NMF(10, init="nndsvda", random_state=0, max_iter=400).fit(Xd)
acc_nmf = cross_val_score(KNeighborsClassifier(5), nmf.transform(Xd), yd, cv=5).mean()
acc_pca10 = cross_val_score(KNeighborsClassifier(5), PCA(10).fit_transform(Xd), yd, cv=5).mean()
print("NMF 10 components: reconstruction error", round(nmf.reconstruction_err_, 2), "| 5-NN accuracy", round(acc_nmf, 3), "| PCA 10 components", round(acc_pca10, 3))
fig, ax = plt.subplots(2, 5, figsize=(7.4, 3.2))
for a, comp, k in zip(ax.ravel(), nmf.components_, range(10)):
    a.imshow(comp.reshape(8, 8), cmap="gray_r"); a.set_title(f"part {k + 1}", fontsize=8); a.set_xticks([]); a.set_yticks([]); a.grid(False)
plt.tight_layout(); save(fig, "ch03-nmf.png")
```
<!--output-->
```text
NMF 10 components: reconstruction error 53.96 | 5-NN accuracy 0.84 | PCA 10 components 0.937
figure: ch03-nmf.png
```

```python hide-code
print("NMF, 10 components: 5-NN accuracy", round(acc_nmf, 3), "| PCA, 10 components:", round(acc_pca10, 3))
```
<!--output-->
```text
NMF, 10 components: 5-NN accuracy 0.84 | PCA, 10 components: 0.937
```

![The ten "parts" learned by non-negative factorization on the handwritten digits: each one is a pattern of strokes to be added up.](figures/ch03-nmf.png)

The ten parts are **patterns of strokes** that can be added together to compose a digit: this is the readability we are after. It comes at a price: with $10$ components, a 5-nearest-neighbors classifier reaches $0.840$ on the NMF against $0.937$ on the PCA. NMF is therefore **not** a better compression; it is a **more readable representation**. It is useful when we want to interpret (topics of a corpus, purchase profiles, spectra).

### 3.2.6 Random projections and the Johnson–Lindenstrauss lemma

One last idea, a surprising one: to reduce the dimension, **we can project at random**. Let us choose a matrix $R$ with $k$ rows and $p$ columns whose entries are independent draws from a $\mathcal N(0,1/k)$ distribution, and replace each observation $\mathbf x$ with $R\mathbf x$. It sounds absurd (no information about the data went into building $R$), and yet:

> 📐 **Johnson–Lindenstrauss lemma (1984).** For every $0<\varepsilon<1$ and every set of $n$ points of $\mathbb R^p$, there exists a linear map to $\mathbb R^k$ with
> $$k\ \ge\ \frac{4\ln n}{\varepsilon^2/2-\varepsilon^3/3}$$
> that preserves all the squared distances up to a factor: $(1-\varepsilon)\|\mathbf x-\mathbf y\|^2\le\|f(\mathbf x)-f(\mathbf y)\|^2\le(1+\varepsilon)\|\mathbf x-\mathbf y\|^2$ for all pairs. Moreover, a random Gaussian projection works with high probability.

*Idea of the proof.* For a fixed vector $\mathbf u$ and a Gaussian $R$, $\|R\mathbf u\|^2/\|\mathbf u\|^2$ follows the $\chi^2_k/k$ distribution, with expected value $1$ and variance $2/k$: it **concentrates** around $1$ as $k$ grows, with an exponential tail. We then apply a **union bound** to the $n(n-1)/2$ differences $\mathbf x_i-\mathbf x_j$: if the probability of error of each one is of the order of $n^{-2}$, the probability that even one of them fails stays low, which requires $k$ of the order of $\ln n/\varepsilon^2$.

Two disconcerting remarks. The result is **independent of $p$**: only the number of points $n$ counts (logarithmically). And the bound is **pessimistic**: it guarantees *all* the pairs. Let us measure what really happens on our 1,797 digits ($p=64$).

```python hide
from sklearn.random_projection import GaussianRandomProjection, johnson_lindenstrauss_min_dim
D0 = pairwise_distances(Xd); iu = np.triu_indices(len(Xd), 1); d0 = D0[iu]
rows = []; ratios = {}
for k in (5, 10, 20, 40, 64, 100, 200):
    gr = GaussianRandomProjection(k, random_state=0).fit(Xd)
    r = pairwise_distances(gr.transform(Xd))[iu] / d0
    ratios[k] = r
    rows.append({"k": k, "mean ratio": round(r.mean(), 3), "std deviation": round(r.std(), 3), "5% - 95%": f"{np.quantile(r, .05):.2f} - {np.quantile(r, .95):.2f}", "pairs within ±20%": f"{np.mean(np.abs(r - 1) < 0.2):.1%}"})
tab_jl = pd.DataFrame(rows)
print(tab_jl.to_string(index=False))
print("library bounds (n = 1797): epsilon 0.5 ->", johnson_lindenstrauss_min_dim(1797, eps=0.5), "| epsilon 0.2 ->", johnson_lindenstrauss_min_dim(1797, eps=0.2))
fig, ax = plt.subplots(figsize=(6.0, 3.1))
ax.boxplot([ratios[k] for k in ratios], positions=range(len(ratios)), widths=0.6, showfliers=False, boxprops=dict(color=BLUE), medianprops=dict(color=ORANGE), whiskerprops=dict(color=MUTED), capprops=dict(color=MUTED))
ax.axhline(1, color=RED, lw=0.9, ls="--"); ax.set_xticks(range(len(ratios))); ax.set_xticklabels(list(ratios))
ax.set_xlabel("dimension $k$ of the random projection"); ax.set_ylabel("distance after / before"); ax.set_title("Handwritten digits: how well distances are preserved", fontsize=9)
plt.tight_layout(); save(fig, "ch03-jl.png")
```
<!--output-->
```text
  k  mean ratio  std deviation    5% - 95% pairs within ±20%
  5       0.944          0.286 0.49 - 1.43             48.9%
 10       0.978          0.202 0.65 - 1.32             66.7%
 20       0.978          0.148 0.74 - 1.23             81.7%
 40       0.963          0.096 0.81 - 1.12             95.0%
 64       0.968          0.075 0.85 - 1.09             98.7%
100       0.970          0.062 0.87 - 1.07             99.7%
200       0.965          0.046 0.89 - 1.04            100.0%
library bounds (n = 1797): epsilon 0.5 -> 359 | epsilon 0.2 -> 1729
figure: ch03-jl.png
```

```python hide-code
print(tab_jl.to_string(index=False))
print("library bounds (n = 1797): epsilon 0.5 ->", johnson_lindenstrauss_min_dim(1797, eps=0.5), "| epsilon 0.2 ->", johnson_lindenstrauss_min_dim(1797, eps=0.2))
```
<!--output-->
```text
  k  mean ratio  std deviation    5% - 95% pairs within ±20%
  5       0.944          0.286 0.49 - 1.43             48.9%
 10       0.978          0.202 0.65 - 1.32             66.7%
 20       0.978          0.148 0.74 - 1.23             81.7%
 40       0.963          0.096 0.81 - 1.12             95.0%
 64       0.968          0.075 0.85 - 1.09             98.7%
100       0.970          0.062 0.87 - 1.07             99.7%
200       0.965          0.046 0.89 - 1.04            100.0%
library bounds (n = 1797): epsilon 0.5 -> 359 | epsilon 0.2 -> 1729
```

![Ratio of the distance after random projection to the distance before, for 1,797 digits and projections of dimension $k$ from 5 to 200: the boxes tighten around 1 as $k$ increases.](figures/ch03-jl.png)

The theoretical bound requires $k\ge359$ for $\varepsilon=0.5$ and $k\ge1{,}729$ for $\varepsilon=0.2$, that is, **more than the 64 original pixels**: it is only useful in very high dimension. In practice, distances are preserved much better than that: with $k=40$, $95.0\%$ of the distances are preserved to within $\pm20\%$, with $k=64$, $98.7\%$, and with $k=200$, practically all of them. The mean of the ratios is slightly below $1$ (between $0.94$ and $0.98$ depending on $k$), for two reasons. We measure the distance, not its square, and Jensen's inequality gives $\mathbb E\sqrt X\le\sqrt{\mathbb EX}$; this effect, of about $1/(4k)$, only counts for small $k$. The rest is chance: all the pairs share the same matrix $R$, so their ratios deviate together, and another draw of $R$ can give a mean above $1$.

> 💡 **When are random projections useful?** When $p$ is huge (tens of thousands of columns), because they are **instantaneous**, depend on no data (a new point can be projected without refitting), and preserve the distances that neighborhood methods need. To understand data of moderate dimension, PCA remains preferable: it chooses the directions **that matter**.

### 3.2.7 How many dimensions should we keep? And the idea of a manifold

There is no universal rule; we combine three clues.

1. **The variance kept**: a threshold (80%, 90%, 95%) or an elbow on the cumulative plot. Quick, but the threshold is arbitrary.
2. **Reconstruction**: the relative reconstruction error equals one minus the variance kept (Eckart–Young); we compare it with what we can tolerate.
3. **Downstream usefulness**: we measure the performance of the final task (the accuracy of a classifier, the quality of a clustering) as a function of the number of dimensions, **by cross-validation** (section 1.2), and we stop when it levels off. On the digits, accuracy levels off at around $20$ components: this is the criterion that counts, because it measures what we want to do with the data.

Volume II (section 3.1.6) also mentions parallel analysis, which compares the eigenvalues with those of structureless data: it is the same "structureless reference" logic as in 3.1.3.

**The manifold hypothesis.** Why is compression possible at all? Because real data often live near a **manifold** of low dimension: a surface (curved, folded) embedded in a space of high dimension. The famous "Swiss roll" illustrates this: points on a rolled-up sheet, in a 3-dimensional space, although the sheet itself has dimension 2. PCA, which can only project onto a plane, **crushes the layers of the roll onto one another**; a method that respects the **distances along the surface** (Isomap, which unrolls the manifold from the nearest-neighbor graph) unfolds it. The t-SNE and UMAP methods (section 3.4) rest on this same hypothesis.

```python hide
from sklearn.datasets import make_swiss_roll
from sklearn.manifold import Isomap
S, tt = make_swiss_roll(1000, noise=0.05, random_state=0)
p2 = PCA(2).fit_transform(S); iso = Isomap(n_neighbors=10).fit_transform(S)
fig = plt.figure(figsize=(10, 3.2))
a3 = fig.add_subplot(1, 3, 1, projection="3d"); a3.scatter(S[:, 0], S[:, 1], S[:, 2], c=tt, cmap="viridis", s=5); a3.set_title("Swiss roll (3 dimensions)", fontsize=9)
a3.view_init(elev=10, azim=-70)
for k, (M, title) in enumerate(((p2, "PCA: layers crushed together"), (iso, "Isomap: manifold unrolled")), start=2):
    a = fig.add_subplot(1, 3, k); a.scatter(M[:, 0], M[:, 1], c=tt, cmap="viridis", s=5); a.set_title(title, fontsize=9); a.grid(False)
plt.tight_layout(); save(fig, "ch03-swiss-roll.png")
```
<!--output-->
```text
figure: ch03-swiss-roll.png
```

![The Swiss roll in 3 dimensions, its projection by PCA (the layers overlap) and its unrolling by Isomap (the color, which marks the position along the roll, varies smoothly).](figures/ch03-swiss-roll.png)

### 3.2.8 Reducing before clustering: on the shop's customers

Back to the 12,000 customers. A common practice is to **reduce** the seven features by PCA before running k-means. Is it neutral?

```python hide
p7 = PCA().fit(Z)
print("variance per component:", p7.explained_variance_ratio_.round(3))
load = pd.DataFrame(p7.components_[:3].T, index=["age", "orders", "spend (log)", "recency", "promo share", "email opening", "promos received"], columns=["PC1", "PC2", "PC3"]).round(2)
print(load.to_string())
rows = []
for m in (2, 3, 4, 5, 7):
    A = p7.transform(Z)[:, :m]
    rows.append({"components kept": m, "variance kept": round(p7.explained_variance_ratio_[:m].sum(), 3), "ARI with the truth (k=4)": round(adjusted_rand_score(c["true_segment"], KMeans(4, n_init=10, random_state=0).fit_predict(A)), 3)})
tab_cl = pd.DataFrame(rows)
print(tab_cl.to_string(index=False))
fig, ax = plt.subplots(figsize=(4.6, 4.2))
for j in range(7):
    ax.arrow(0, 0, p7.components_[0, j] * 2.2, p7.components_[1, j] * 2.2, color=BLUE, head_width=0.05, length_includes_head=True, lw=1.2)
    shift = {"promo share": (0.38, 0.0), "promos received": (-0.42, 0.0), "recency": (0.0, 0.10), "email opening": (0.0, 0.10), "orders": (0.05, 0.16), "spend (log)": (0.12, -0.14)}.get(load.index[j], (0.0, 0.0))
    ax.text(p7.components_[0, j] * 2.45 + shift[0], p7.components_[1, j] * 2.45 + shift[1], load.index[j], fontsize=8, ha="center", va="center", color=INK2)
ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6); ax.set_xlabel(f"PC1 ({p7.explained_variance_ratio_[0]:.0%})"); ax.set_ylabel(f"PC2 ({p7.explained_variance_ratio_[1]:.0%})")
ax.set_title("Customers: directions of the features in the PC1-PC2 plane", fontsize=9); ax.set_aspect("equal")
plt.tight_layout(); save(fig, "ch03-shop-pca.png")
```
<!--output-->
```text
variance per component: [0.373 0.268 0.121 0.096 0.075 0.045 0.023]
                  PC1   PC2   PC3
age              0.04 -0.43  0.80
orders           0.47 -0.20 -0.10
spend (log)      0.52 -0.27 -0.22
recency         -0.50  0.15  0.22
promo share      0.25  0.58  0.13
email opening    0.39  0.16  0.46
promos received  0.21  0.57  0.14
 components kept  variance kept  ARI with the truth (k=4)
               2          0.641                     0.480
               3          0.762                     0.489
               4          0.857                     0.502
               5          0.932                     0.479
               7          1.000                     0.487
figure: ch03-shop-pca.png
```

```python hide-code
print(tab_cl.to_string(index=False))
print(load.to_string())
```
<!--output-->
```text
 components kept  variance kept  ARI with the truth (k=4)
               2          0.641                     0.480
               3          0.762                     0.489
               4          0.857                     0.502
               5          0.932                     0.479
               7          1.000                     0.487
                  PC1   PC2   PC3
age              0.04 -0.43  0.80
orders           0.47 -0.20 -0.10
spend (log)      0.52 -0.27 -0.22
recency         -0.50  0.15  0.22
promo share      0.25  0.58  0.13
email opening    0.39  0.16  0.46
promos received  0.21  0.57  0.14
```

![Directions of the seven behavioral features in the plane of the first two principal components: the first sets recency against activity, the second groups the features related to promotions.](figures/ch03-shop-pca.png)

The first component ($37\%$ of the variance) sets **recency** against **activity** (number of orders, spend, email opening): it is an "active customer versus dormant customer" axis. The second ($27\%$) groups `promo_share` and `promos_received_12m`: a "sensitivity to promotions" axis. Keeping $4$ components ($85.7\%$ of the variance) gives an ARI of $0.502$ with the hidden truth, against $0.487$ with the $7$ features: the reduction **does not destroy** the structure, and even removes a little noise. With only $2$ components, we fall back to $0.480$. The lesson: reduction is not neutral, and its effect must be **measured**, with the same tests as clustering (3.1), rather than assumed.

> ✅ **Key takeaways (dimensionality reduction)**
> - In high dimension, distances get closer to one another (relative spread in $1/\sqrt d$): neighborhood methods suffer, hence the value of reducing.
> - PCA keeps the variance, and the relative reconstruction error equals **one minus the variance kept** (Eckart–Young); the right number of components is chosen by **downstream usefulness**, checked by cross-validation.
> - **Kernel PCA** captures nonlinear structures; **truncated SVD** avoids centering (sparse data); **NMF** gives **additive, readable** components; **random projections** preserve distances (Johnson–Lindenstrauss) at low cost when $p$ is huge.
> - Real data often live near a **manifold** of low dimension: this is what makes reduction possible, and what t-SNE and UMAP try to unfold.

> 📒 **Practice.** Workbook, chapter 3: applications 3.4 and 3.8, exercises 3.6 to 3.8.
