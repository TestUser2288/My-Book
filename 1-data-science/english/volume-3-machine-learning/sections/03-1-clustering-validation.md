## 3.1 Clustering and validation

> 💡 **Intuition.** A cartographer draws borders between regions, with no signpost to show where they run. The borders may be **useful** or **arbitrary**, and nothing in the drawing itself says which of the two they are. Clustering is this cartographer's work applied to customers: we want groups, and we have to learn to tell a cluster that **exists** from a cluster that the algorithm **manufactured**.

This section answers four questions, in this order: *how do we measure the quality of a partition when there is no right answer* (3.1.2), *does this partition do better than chance* (3.1.3), *does it hold if we change the sample* (3.1.4), and *what is it worth against a known truth, when we have one* (3.1.5). The last two subsections deal with what decides the result before the algorithm even starts (scaling and the choice of features, 3.1.6) and with how to use the clusters in a decision (3.1.7).

### 3.1.1 The problem: customers, no labels

The owner of the shop would like to **segment** her customers so as to adapt her mailings: not to offer the same thing to someone who orders every month and to someone who has not come back for a year. She has no "type of customer" label; all she has, for each customer, are the seven behavioral features presented in the introduction, standardized.

Volume II (section 3.3) presented the standard tool, **k-means**: we fix a number of clusters $k$ and look for the partition that minimizes the variance inside the clusters (the **inertia**). This tool immediately raises the question of this chapter: *which $k$*? And, more fundamentally: *are the clusters we found real?* Inertia cannot answer, since it **always decreases** when $k$ increases (in the extreme case, each customer forms their own cluster, and the inertia is zero). We need criteria that penalize complexity.

> 📐 **Three families of evidence.** To judge an unsupervised partition, we have three families of tests, which complement one another:
> 1. **internal** criteria: is the partition both *compact* (the points of a cluster are close together) and *separated* (the clusters are far apart)? They use nothing but the data;
> 2. **stability**: if we perturb the data a little (remove 20% of them, resample them), do we find the same clusters? A partition that changes with every draw describes the randomness of the sample, not the customers;
> 3. **external** criteria: does the partition recover a structure known from elsewhere? They require a truth, so they are only useful in the laboratory or, in real life, with a partial label or a **measured usefulness** (do the clusters predict which customers leave?).

### 3.1.2 Internal criteria: compactness and separation

Let $C_1,\dots,C_k$ be the clusters, $\boldsymbol\mu_j$ their centers, $\bar{\mathbf x}$ the overall center, $n$ the number of points. Two quantities describe any partition:

$$W=\sum_{j=1}^k\sum_{i\in C_j}\|\mathbf x_i-\boldsymbol\mu_j\|^2\ \text{(within clusters)},\qquad B=\sum_{j=1}^k n_j\,\|\boldsymbol\mu_j-\bar{\mathbf x}\|^2\ \text{(between clusters)}.$$

$W$ measures **compactness**; $B$ measures the **separation** of the centers. We always have $W+B=T$, the total dispersion, which does not depend on the partition. Three criteria follow from this.

**The silhouette score** (Rousseeuw, 1987) is computed point by point. For a point $i$ of cluster $C$:

- $a(i)$ is the **average distance** from $i$ to the other points of its cluster;
- $b(i)$ is the average distance from $i$ to the points of the **nearest cluster** (other than its own);
- $s(i)=\dfrac{b(i)-a(i)}{\max\{a(i),b(i)\}}$.

A silhouette close to $1$ means "well placed" ($a\ll b$); close to $0$, "on the border"; negative, "probably in the wrong cluster". We summarize the partition by the **average silhouette**.

**An example entirely by hand.** Let us take again the six average order values (in tens of dollars) of Volume II: $1,2,4,9,11,12$, split into $\{1,2,4\}$ and $\{9,11,12\}$.

- Point $4$: distances to the other points of its cluster, $3$ and $2$, so $a=2.5$. Distances to the points of the other cluster, $5$, $7$ and $8$, so $b=20/3\approx6.67$. Silhouette: $1-2.5/6.67=0.625$.
- Point $1$: $a=(1+3)/2=2$, $b=(8+10+11)/3\approx9.67$, $s\approx0.793$. Point $2$: $a=1.5$, $b=26/3\approx8.67$, $s\approx0.827$.
- By symmetry, points $12$, $11$ and $9$ have the same silhouettes as $1$, $2$ and $4$. The average silhouette is $(0.793+0.827+0.625)/3\approx0.748$.

**The Calinski–Harabasz index** compares separation with compactness, taking the number of parameters into account:

$$\mathrm{CH}(k)=\frac{B/(k-1)}{W/(n-k)}.$$

The **larger** it is, the better the partition. On the example: the means are $7/3$ and $32/3$, the overall mean is $6.5$, so $W=4.67+4.67=9.33$ and $B=3\,(7/3-6.5)^2+3\,(32/3-6.5)^2\approx104.2$, hence $\mathrm{CH}=\dfrac{104.2/1}{9.33/4}\approx44.6$.

**The Davies–Bouldin index** measures, for each cluster, its worst "neighbor": with $s_j$ the average distance from the points of cluster $j$ to its center,

$$\mathrm{DB}=\frac1k\sum_{j=1}^k\max_{l\ne j}\frac{s_j+s_l}{d(\boldsymbol\mu_j,\boldsymbol\mu_l)}.$$

The **smaller**, the better. On the example, $s_1=s_2\approx1.11$ and the distance between the centers is $8.33$: $\mathrm{DB}=2.22/8.33\approx0.267$.

```python hide
import numpy as np
from sklearn.metrics import silhouette_samples, calinski_harabasz_score, davies_bouldin_score
pts = np.array([[1.], [2.], [4.], [9.], [11.], [12.]])
lab = np.array([0, 0, 0, 1, 1, 1])
print("silhouettes:", silhouette_samples(pts, lab).round(3), "| average:", silhouette_samples(pts, lab).mean().round(3))
mu = np.array([pts[lab == j].mean() for j in (0, 1)])
W = sum(((pts[lab == j] - mu[j]) ** 2).sum() for j in (0, 1)); B = sum((lab == j).sum() * (mu[j] - pts.mean()) ** 2 for j in (0, 1))
print("W =", round(W, 3), "| B =", round(B, 2), "| CH by hand =", round((B / 1) / (W / 4), 2), "| CH sklearn =", round(calinski_harabasz_score(pts, lab), 2))
s = np.array([np.abs(pts[lab == j] - mu[j]).mean() for j in (0, 1)])
print("s_j =", s.round(3), "| distance between centers =", round(abs(mu[0] - mu[1]), 3), "| DB by hand =", round((s.sum()) / abs(mu[0] - mu[1]), 3), "| DB sklearn =", round(davies_bouldin_score(pts, lab), 3))
```
<!--output-->
```text
silhouettes: [0.793 0.827 0.625 0.625 0.827 0.793] | average: 0.748
W = 9.333 | B = 104.17 | CH by hand = 44.64 | CH sklearn = 44.64
s_j = [1.111 1.111] | distance between centers = 8.333 | DB by hand = 0.267 | DB sklearn = 0.267
```

These formulas are those of `scikit-learn` (the three results obtained by hand match the library). Let us see what they say about the 12,000 customers, for $k$ from 2 to 8. Note that we use the library's version, which estimates the silhouette on a sample of 4,000 customers (the exact calculation costs $n^2$ distances).

```python hide
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score, adjusted_rand_score, normalized_mutual_info_score
rows = []
models = {}
for k in range(2, 9):
    km = KMeans(k, n_init=10, random_state=0).fit(Z)
    models[k] = km
    rows.append({"k": k, "inertia": round(km.inertia_), "silhouette": round(silhouette_score(Z, km.labels_, sample_size=4000, random_state=0), 3),
                 "CH": round(calinski_harabasz_score(Z, km.labels_)), "DB": round(davies_bouldin_score(Z, km.labels_), 3),
                 "ARI_true": round(adjusted_rand_score(c["true_segment"], km.labels_), 3), "NMI_true": round(normalized_mutual_info_score(c["true_segment"], km.labels_), 3)})
criteria = pd.DataFrame(rows)
print(criteria[["k", "inertia", "silhouette", "CH", "DB"]].to_string(index=False))
fig, ax = plt.subplots(1, 4, figsize=(11.5, 2.9))
for a, col, title, color in zip(ax, ["inertia", "silhouette", "CH", "DB"], ["Inertia $W$ (lower is better,\nbut it always decreases)", "Average silhouette\n(higher is better)", "Calinski–Harabasz\n(higher is better)", "Davies–Bouldin\n(lower is better)"], [BLUE, ORANGE, AQUA, VIOLET]):
    a.plot(criteria["k"], criteria[col], "o-", color=color, lw=1.8)
    a.set_title(title, fontsize=8.5); a.set_xlabel("number of clusters $k$")
    a.set_xticks(range(2, 9))
plt.tight_layout(); save(fig, "ch03-criteria.png")
```
<!--output-->
```text
 k  inertia  silhouette   CH    DB
 2    62835       0.304 4041 1.193
 3    45645       0.331 5040 1.118
 4    36775       0.284 5135 1.271
 5    32812       0.261 4678 1.311
 6    30347       0.244 4241 1.321
 7    28830       0.231 3825 1.428
 8    27500       0.226 3520 1.334
figure: ch03-criteria.png
```

```python hide-code
print(criteria[["k", "inertia", "silhouette", "CH", "DB"]].to_string(index=False))
```
<!--output-->
```text
 k  inertia  silhouette   CH    DB
 2    62835       0.304 4041 1.193
 3    45645       0.331 5040 1.118
 4    36775       0.284 5135 1.271
 5    32812       0.261 4678 1.311
 6    30347       0.244 4241 1.321
 7    28830       0.231 3825 1.428
 8    27500       0.226 3520 1.334
```

![Four internal criteria as a function of the number of clusters $k$ for the 12,000 customers. Inertia always decreases; the other three criteria do not point to the same $k$.](figures/ch03-criteria.png)

**The criteria do not agree, and that is normal.** Inertia, as we said, decreases everywhere, with no clear elbow. The silhouette and the Davies–Bouldin index prefer $k=3$ (silhouette $0.331$, DB $1.118$), while the Calinski–Harabasz index is highest at $k=4$ ($5{,}135$, against $5{,}040$ at $k=3$). Each criterion encodes a different idea of what "good" separation means; none of them holds the truth. The sensible practice is to keep **a range** of plausible values ($k=3$ to $5$ here) and to decide between them with the tests that follow.

> ⚠️ **Pitfall: taking the maximum of a criterion for an answer.** A criterion that peaks at $k=3$ only says that, *under this definition of separation*, three clusters do better than two or four. It does not say that three clusters exist. The data may form a continuum that any partition slices arbitrarily: the silhouette will still have a maximum. That is the subject of the next subsection.

### 3.1.3 Are there any clusters at all? The structureless reference

Is a silhouette of $0.33$ "good"? It depends on what we would get **without any cluster structure**. The idea is to manufacture data of the same kind but **without clusters**, to run them through the same algorithm, and to compare. Two recipes are classic:

- **the permutation reference**: we shuffle each column independently. Each feature keeps its distribution (skewness, extreme values), but the links between features disappear;
- **the uniform reference**: we draw points uniformly in the box that encloses the data.

```python hide
rng = np.random.default_rng(0)
perm = np.column_stack([rng.permutation(Z[:, j]) for j in range(Z.shape[1])])
unif = rng.uniform(Z.min(0), Z.max(0), Z.shape)
res = []
for k in (2, 3, 4, 5):
    s_real = silhouette_score(Z, models[k].labels_, sample_size=4000, random_state=0)
    s_perm = silhouette_score(perm, KMeans(k, n_init=10, random_state=0).fit_predict(perm), sample_size=4000, random_state=0)
    s_unif = silhouette_score(unif, KMeans(k, n_init=10, random_state=0).fit_predict(unif), sample_size=4000, random_state=0)
    res.append({"k": k, "real data": round(s_real, 3), "permuted columns": round(s_perm, 3), "uniform box": round(s_unif, 3)})
ref_sil = pd.DataFrame(res)
print(ref_sil.to_string(index=False))
```
<!--output-->
```text
 k  real data  permuted columns  uniform box
 2      0.304             0.180        0.225
 3      0.331             0.190        0.182
 4      0.284             0.193        0.158
 5      0.261             0.191        0.147
```

```python hide-code
print(ref_sil.to_string(index=False))
```
<!--output-->
```text
 k  real data  permuted columns  uniform box
 2      0.304             0.180        0.225
 3      0.331             0.190        0.182
 4      0.284             0.193        0.158
 5      0.261             0.191        0.147
```

On data **with no cluster structure at all**, k-means still returns clusters, with a silhouette that is not zero: around $0.18$ to $0.19$ for the permuted columns. The real customers do better (from $0.26$ to $0.33$ depending on $k$), which is a first sign of structure. But the margin is not overwhelming: an "honest" silhouette is read **relative to its reference**, never in absolute terms.

**The gap statistic** (Tibshirani, Walther and Hastie, 2001) makes this idea systematic. For each $k$, we compare the logarithm of the observed within-cluster dispersion with its expected value under the reference:

$$\mathrm{Gap}(k)=\mathbb E^{*}\!\left[\log W_k\right]-\log W_k,$$

where the expected value $\mathbb E^*$ is estimated from a small number $B$ of reference datasets. We keep the smallest $k$ such that $\mathrm{Gap}(k)\ge\mathrm{Gap}(k+1)-s_{k+1}$, where $s_{k+1}$ is the standard deviation of the $\log W_{k+1}^*$ corrected by $\sqrt{1+1/B}$. The idea: we stop when one more cluster no longer brings, beyond the noise, more than chance would.

```python hide
idx3 = rng.choice(len(Z), 3000, replace=False)
Zs = Z[idx3]
ks = list(range(1, 9))
def log_w(A, k):
    return np.log(KMeans(k, n_init=3, random_state=0).fit(A).inertia_)
lw = np.array([log_w(Zs, k) for k in ks])
B_ref = 10
def gap_statistic(generator):
    ref = np.zeros((B_ref, len(ks)))
    for b in range(B_ref):
        A = generator()
        ref[b] = [log_w(A, k) for k in ks]
    g = ref.mean(0) - lw
    s = ref.std(0) * np.sqrt(1 + 1 / B_ref)
    choice = next((k for i, k in enumerate(ks[:-1]) if g[i] >= g[i + 1] - s[i + 1]), ks[-1])
    return g, s, choice
gap_perm, s_perm_, choice_perm = gap_statistic(lambda: np.column_stack([rng.permutation(Zs[:, j]) for j in range(Zs.shape[1])]))
gap_unif, s_unif_, choice_unif = gap_statistic(lambda: rng.uniform(Zs.min(0), Zs.max(0), Zs.shape))
tab_gap = pd.DataFrame({"k": ks, "gap (permutation)": gap_perm.round(3), "gap (uniform)": gap_unif.round(3)})
print(tab_gap.to_string(index=False)); print("choice by Tibshirani's rule: permutation", choice_perm, "| uniform", choice_unif)
fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.1))
ax[0].bar(np.arange(4) - 0.27, ref_sil["real data"], 0.27, color=BLUE, label="real data")
ax[0].bar(np.arange(4), ref_sil["permuted columns"], 0.27, color=ORANGE, label="permuted columns")
ax[0].bar(np.arange(4) + 0.27, ref_sil["uniform box"], 0.27, color=MUTED, label="uniform box")
ax[0].set_xticks(range(4)); ax[0].set_xticklabels([f"$k={k}$" for k in (2, 3, 4, 5)]); ax[0].set_ylabel("average silhouette"); ax[0].set_ylim(0, 0.46); ax[0].legend(frameon=False, fontsize=8)
ax[0].set_title("A silhouette is read relative to its reference", fontsize=9)
ax[1].plot(ks, gap_perm, "o-", color=ORANGE, label="reference: permuted columns")
ax[1].plot(ks, gap_unif, "s-", color=MUTED, label="reference: uniform box")
ax[1].set_xlabel("number of clusters $k$"); ax[1].set_ylabel("gap statistic"); ax[1].legend(frameon=False, fontsize=8)
ax[1].set_title("Gap statistic for each reference", fontsize=9)
plt.tight_layout(); save(fig, "ch03-reference-gap.png")
```
<!--output-->
```text
 k  gap (permutation)  gap (uniform)
 1              0.000          0.775
 2              0.176          0.818
 3              0.359          0.991
 4              0.488          1.119
 5              0.500          1.171
 6              0.494          1.197
 7              0.459          1.198
 8              0.454          1.212
choice by Tibshirani's rule: permutation 5 | uniform 6
figure: ch03-reference-gap.png
```

```python hide-code
print(tab_gap.to_string(index=False))
print("choice (Tibshirani's rule): permutation =", choice_perm, "| uniform =", choice_unif)
```
<!--output-->
```text
 k  gap (permutation)  gap (uniform)
 1              0.000          0.775
 2              0.176          0.818
 3              0.359          0.991
 4              0.488          1.119
 5              0.500          1.171
 6              0.494          1.197
 7              0.459          1.198
 8              0.454          1.212
choice (Tibshirani's rule): permutation = 5 | uniform = 6
```

![Left: average silhouette of the real data compared with that of two structureless references. Right: gap statistic for each choice of reference; with the uniform box, it shows no maximum.](figures/ch03-reference-gap.png)

With the permutation reference, the gap peaks at $k=5$ ($0.500$, just ahead of $0.494$ for $k=6$ and $0.488$ for $k=4$) and Tibshirani's rule selects $k=5$: the gain is clear up to $k=4$ or $5$, then flattens out. With the **uniform** reference, the gap is already $0.775$ for a single cluster and **keeps growing** up to $k=8$ ($1.212$): there is no maximum, and the rule stops at $k=6$ only because the curve flattens in places, which has nothing to do with any structure. Almost any partition "beats" a uniform cloud, because our features are **skewed and correlated**, which the uniform cloud does not reproduce. The choice of reference is therefore an **assumption**: a reference that is too naive makes any partition look impressive.

### 3.1.4 Stability: the same clusters if we change the sample?

A solid partition must survive a reasonable perturbation of the data. The protocol is simple and applies to any method:

1. we fit the reference model on **all** the customers;
2. we draw $B$ subsamples of 80% of the customers (without replacement);
3. on each one, we fit the algorithm again and compare, on the customers of the subsample, the resulting partition with that of the reference model, using the **adjusted Rand index** (ARI, defined in 3.1.5);
4. we take the average: a mean ARI close to $1$ means that the partition is **reproducible**.

```python hide
def stability(A, k, B=15, seed=0):
    r = np.random.default_rng(seed)
    ref = KMeans(k, n_init=10, random_state=0).fit(A)
    sc = []
    for b in range(B):
        idx = r.choice(len(A), int(0.8 * len(A)), replace=False)
        km = KMeans(k, n_init=5, random_state=b).fit(A[idx])
        sc.append(adjusted_rand_score(ref.predict(A[idx]), km.labels_))
    return np.mean(sc), np.std(sc)
stab = pd.DataFrame([{"k": k, "mean ARI": round(m, 3), "std deviation": round(s, 3)} for k in range(2, 8) for m, s in [stability(Z, k)]])
print(stab.to_string(index=False))
fig, ax = plt.subplots(figsize=(5.2, 3.0))
ax.errorbar(stab["k"], stab["mean ARI"], yerr=stab["std deviation"], fmt="o-", color=BLUE, capsize=4, lw=1.8)
ax.axhline(1, color=MUTED, lw=0.8, ls=":"); ax.set_xlabel("number of clusters $k$"); ax.set_ylabel("ARI, subsamples vs. reference")
ax.set_title("Stability of k-means for each $k$ (15 subsamples of 80%)", fontsize=9)
plt.tight_layout(); save(fig, "ch03-stability.png")
```
<!--output-->
```text
 k  mean ARI  std deviation
 2     0.729          0.318
 3     0.996          0.004
 4     0.986          0.007
 5     0.981          0.016
 6     0.964          0.029
 7     0.782          0.120
figure: ch03-stability.png
```

```python hide-code
print(stab.to_string(index=False))
```
<!--output-->
```text
 k  mean ARI  std deviation
 2     0.729          0.318
 3     0.996          0.004
 4     0.986          0.007
 5     0.981          0.016
 6     0.964          0.029
 7     0.782          0.120
```

![Stability of k-means: mean ARI between the reference partition and those of 80% subsamples, with its standard deviation, for $k$ from 2 to 7.](figures/ch03-stability.png)

The result is instructive. **From $k=3$ to $k=6$, the partitions are remarkably stable** (mean ARI of $0.996$, $0.986$, $0.981$, then $0.964$); stability collapses at $k=7$ ($0.782$, with a standard deviation of $0.120$), a sign that k-means is "choosing" between several equivalent partitions. The case $k=2$ is the most curious: a mean ARI of $0.729$ with a very large standard deviation ($0.318$). Depending on the subsample, the algorithm lands on **two different partitions into two clusters**, and neither prevails. Stability therefore agrees with the internal criteria on one point: it rules out $k=2$ (and $k\ge7$), but it **is not enough to choose** between $3$, $4$, $5$ and $6$.

> 💡 **Stable does not mean true.** A partition can be perfectly reproducible and still arbitrary (cutting a uniform cloud into two halves, always in the same place). Stability is a **necessary** condition for validity, not a sufficient one: it is combined with the comparison to a reference (3.1.3) and with usefulness (3.1.7).

### 3.1.5 External validation: comparing the clusters with a known truth

Here, simulation offers us a luxury: we know the latent class that generated each customer (`true_segment`). We can therefore measure how well each partition recovers it. Three measures, all computed from the **cross table** of the clusters found and the true groups ($n_{ij}$ is the number of customers in found cluster $i$ and true group $j$, $a_i$ and $b_j$ are the row and column totals):

- **purity**: the share of customers who belong to the majority class of their cluster; easy to read, but it **increases mechanically with $k$** (at $k=n$, it equals $1$);
- **normalized mutual information** (NMI): $I(U;V)$ divided by the mean of the entropies of the two partitions; it is $0$ for two independent partitions and $1$ for two identical ones;
- the **adjusted Rand index** (ARI): it counts the **pairs of customers** treated in the same way by the two partitions (together or apart), corrected for the value expected **by chance**:

$$\mathrm{ARI}=\frac{\sum_{ij}\binom{n_{ij}}2-\Big[\sum_i\binom{a_i}2\sum_j\binom{b_j}2\Big]\Big/\binom n2}{\tfrac12\Big[\sum_i\binom{a_i}2+\sum_j\binom{b_j}2\Big]-\Big[\sum_i\binom{a_i}2\sum_j\binom{b_j}2\Big]\Big/\binom n2}.$$

The ARI is $1$ for perfect agreement, **about $0$ for a random partition** (whatever $k$), and it can be negative.

**An example by hand.** Ten customers, two true groups of five; the algorithm puts four of the first group and one of the second in its cluster 1, and the reverse in its cluster 2: $n_{11}=4$, $n_{12}=1$, $n_{21}=1$, $n_{22}=4$. Then $\sum_{ij}\binom{n_{ij}}2=6+0+0+6=12$, $\sum_i\binom{a_i}2=\sum_j\binom{b_j}2=10+10=20$, $\binom{10}2=45$. The value expected by chance is $20\times20/45\approx8.89$, the maximum is $20$, hence $\mathrm{ARI}=\dfrac{12-8.89}{20-8.89}\approx0.28$: an agreement that looks good (8 customers out of 10 correctly placed) but that the correction brings down to a modest value, because with two balanced groups chance alone would already place half of the customers correctly.

```python hide
from sklearn.metrics import adjusted_rand_score
true = np.array([0] * 5 + [1] * 5); found = np.array([0] * 4 + [1] + [0] + [1] * 4)
print("ARI of the example by hand:", round(adjusted_rand_score(true, found), 3))
```
<!--output-->
```text
ARI of the example by hand: 0.28
```

Let us apply these measures to the partitions of 3.1.2.

```python hide-code
print(criteria[["k", "ARI_true", "NMI_true"]].rename(columns={"ARI_true": "ARI", "NMI_true": "NMI"}).to_string(index=False))
ct = pd.crosstab(models[4].labels_, c["true_segment"])
print("purity at k = 4:", round(ct.max(axis=1).sum() / len(c), 3))
```
<!--output-->
```text
 k   ARI   NMI
 2 0.022 0.121
 3 0.288 0.462
 4 0.487 0.535
 5 0.417 0.496
 6 0.397 0.473
 7 0.355 0.458
 8 0.352 0.470
purity at k = 4: 0.799
```

The ARI is highest at $k=4$, the number of true segments ($0.487$); it falls to $0.288$ for $k=3$ and to $0.022$ for $k=2$, a partition that recovers almost nothing of the true one. Notice how much more this external measure favors $k=4$ than the silhouette did, which preferred $3$: **the silhouette rewards geometric separation, not faithfulness to a structure that matters for decisions**. But even at the best $k$, the agreement is only moderate (ARI $0.487$, purity $0.799$). Let us see why.

```python hide
ct = pd.crosstab(models[4].labels_, c["true_segment"])
ct.index = [f"cluster {i}" for i in ct.index]; ct.columns = [f"true {j}" for j in ct.columns]
print(ct.to_string())
```
<!--output-->
```text
           true 0  true 1  true 2  true 3
cluster 0       5      22    2197       2
cluster 1      84    2879      23     567
cluster 2    1405      66     107     161
cluster 3    3112     590      20     760
```

```python hide-code
print(ct.to_string())
```
<!--output-->
```text
           true 0  true 1  true 2  true 3
cluster 0       5      22    2197       2
cluster 1      84    2879      23     567
cluster 2    1405      66     107     161
cluster 3    3112     590      20     760
```

The cross table shows three things. The "bargain hunters" (true segment 2) are recovered almost intact: $2{,}197$ out of $2{,}347$ in cluster 0. The "loyal customers" (true 1) are well grouped ($2{,}879$ out of $3{,}557$ in cluster 1), but $590$ of them end up in cluster 3. Above all, the "occasional customers" (true 0) and the "big spenders" (true 3) are not separated: cluster 3 alone mixes $3{,}112$ occasional customers, $760$ big spenders and $590$ loyal customers, because, as measured by these seven features, these customers look the same: a "big spender" who seldom orders resembles an occasional customer. No algorithm and no $k$ will solve this; the problem lies in the **features**, not in the method.

> ⚠️ **Pitfall: believing that an ARI of $0.5$ is a failure of the algorithm.** A moderate ARI measures the gap between *two* partitions: the true one, and the one that can be deduced from the available features. When the classes overlap in feature space, even a perfect algorithm cannot separate them. In a real situation, this is precisely the gap to expect: the clusters you find describe what the **data allow you to distinguish**, not what the world contains.

### 3.1.6 Features and scaling decide the clusters

Before we even choose $k$, two decisions weigh more than the algorithm.

**Scaling.** k-means relies on Euclidean distance: a feature in thousands of dollars crushes a feature between 0 and 1. Let us compare three ways of preparing the same customers.

```python hide
Xraw = c[cols].to_numpy(dtype=float)
res_scale = []
for name, A in [("standardized features (log of spend)", Z), ("log of spend, not standardized", X.to_numpy()), ("raw spend, not standardized", Xraw)]:
    lab = KMeans(4, n_init=10, random_state=0).fit_predict(A)
    res_scale.append({"preparation": name, "ARI with the truth": round(adjusted_rand_score(c["true_segment"], lab), 3)})
Znoise = np.column_stack([Z, np.random.default_rng(5).normal(size=(len(Z), 5))])
lab = KMeans(4, n_init=10, random_state=0).fit_predict(Znoise)
res_scale.append({"preparation": "standardized + 5 pure noise features", "ARI with the truth": round(adjusted_rand_score(c["true_segment"], lab), 3)})
tab_scale = pd.DataFrame(res_scale); print(tab_scale.to_string(index=False))
```
<!--output-->
```text
                         preparation  ARI with the truth
standardized features (log of spend)               0.487
      log of spend, not standardized               0.081
         raw spend, not standardized               0.110
standardized + 5 pure noise features               0.485
```

```python hide-code
print(tab_scale.to_string(index=False))
```
<!--output-->
```text
                         preparation  ARI with the truth
standardized features (log of spend)               0.487
      log of spend, not standardized               0.081
         raw spend, not standardized               0.110
standardized + 5 pure noise features               0.485
```

Without standardization, the ARI collapses (from $0.487$ to $0.081$ with the logarithm of spend, $0.110$ with raw spend): the feature `recency_days`, whose scale runs from 0 to 365, imposes its geometry on all the others (with raw spend, it shares this role with `spend_12m`, which goes above \$3,000). Standardizing is not a technical detail, it is a **modeling decision**: we are stating that all the features count equally.

**The choice of features.** Adding five features of pure noise does almost no damage here (ARI of $0.485$): with seven informative features, the signal remains dominant. This is not a general rule. When the number of useless features grows, the distances become **blurred** (we will see why in 3.2.1) and the clusters dissolve. The practical advice is to choose the features **for a business reason** (what distinguishes the behaviors we want to treat differently), rather than to pour in "everything we have".

### 3.1.7 Reading the clusters: from the partition to the decision

A partition is only worth what we can **do with it**. The final step is therefore to **profile** the clusters (feature means, size) and, above all, to compare them on a measure of **usefulness** that the algorithm has not seen. Here, churn at 90 days (`churn_90d`) plays this role: it was used neither to build nor to choose the clusters.

```python hide
c["cluster"] = models[4].labels_
profile = c.groupby("cluster").agg(share=("age", lambda s: len(s) / len(c)), age=("age", "mean"), orders=("orders_12m", "mean"), spend=("spend_12m", "mean"),
                                   recency=("recency_days", "mean"), promo_share=("promo_share", "mean"), open_rate=("email_open_rate", "mean"),
                                   churn=("churn_90d", "mean"), spend_6m=("spend_6m", "mean")).round(2)
print(profile.to_string())
print("overall churn:", round(c["churn_90d"].mean(), 3), "| average spend over 6 months:", round(c["spend_6m"].mean(), 1))
prof_z = (c.groupby("cluster")[cols].mean() - c[cols].mean()) / c[cols].std()
fig, ax = plt.subplots(figsize=(6.4, 2.9))
im = ax.imshow(prof_z.to_numpy(), cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
ax.set_xticks(range(len(cols))); ax.set_xticklabels(["age", "orders", "spend", "recency", "promo share", "email opening", "promos received"], rotation=30, ha="right", fontsize=8)
ax.set_yticks(range(4)); ax.set_yticklabels([f"cluster {g} ({profile.loc[g, 'share']:.0%})" for g in range(4)], fontsize=8)
for i in range(4):
    for j in range(len(cols)):
        ax.text(j, i, f"{prof_z.iloc[i, j]:+.1f}", ha="center", va="center", fontsize=7.5, color="white" if abs(prof_z.iloc[i, j]) > 1.2 else "black")
ax.set_title("Profile of the four clusters (gaps to the mean, in standard deviations)", fontsize=9)
ax.grid(False); fig.colorbar(im, ax=ax, fraction=0.03); plt.tight_layout(); save(fig, "ch03-profiles.png")
```
<!--output-->
```text
         share    age  orders   spend  recency  promo_share  open_rate  churn  spend_6m
cluster                                                                                
0         0.19  29.59    4.28  124.03    62.15         0.75       0.57   0.20     52.37
1         0.30  43.58    7.30  372.64    39.02         0.19       0.56   0.01    168.24
2         0.14  35.34    0.11    3.49   363.85         0.19       0.29   0.41     22.16
3         0.37  36.29    2.28  121.05    91.66         0.16       0.28   0.11     57.80
overall churn: 0.14 | average spend over 6 months: 84.3
figure: ch03-profiles.png
```

```python hide-code
print(profile.to_string())
print("overall churn:", round(c["churn_90d"].mean(), 3))
```
<!--output-->
```text
         share    age  orders   spend  recency  promo_share  open_rate  churn  spend_6m
cluster                                                                                
0         0.19  29.59    4.28  124.03    62.15         0.75       0.57   0.20     52.37
1         0.30  43.58    7.30  372.64    39.02         0.19       0.56   0.01    168.24
2         0.14  35.34    0.11    3.49   363.85         0.19       0.29   0.41     22.16
3         0.37  36.29    2.28  121.05    91.66         0.16       0.28   0.11     57.80
overall churn: 0.14
```

![Profile of the four k-means clusters: gap between each mean and the overall mean, in standard deviations.](figures/ch03-profiles.png)

The clusters are easy to read. **Cluster 1** (about 30% of the customers) gathers the **loyal customers**: 7.3 orders a year, an annual spend of \$373, a recency of 39 days, and a 90-day churn of only 1%. **Cluster 2** (about 14%) gathers the **dormant customers**: barely 0.11 orders a year, 364 days since the last one, and a churn of 41%, three times the average of 14%. **Cluster 0** (about 19%) is that of the **bargain hunters**: 75% of purchases on promotion, nine promotions received, and a churn of 20%. **Cluster 3** (about 37%) brings together the **regular occasional customers**, with average behavior and 11% churn.

This is what "a useful partition" means: churn, which the algorithm never saw, **varies from 1% to 41% depending on the cluster**. It is a third kind of validation, **by usefulness**, which counts more than any silhouette: if the owner sends a win-back offer to cluster 2 only, she targets the customers whose risk of leaving is 41%. (To *predict* churn customer by customer, we would rather use a supervised model, chapter 2; clustering serves here to **understand and to target**, not to predict.)

> ✅ **Key takeaways (validating a clustering)**
> - An algorithm always returns clusters: we do not judge a partition in absolute terms, but **relative to a structureless reference** (silhouettes compared, gap statistic with a carefully chosen reference).
> - The **internal criteria** (silhouette, Calinski–Harabasz, Davies–Bouldin) do not always point to the same $k$: we keep a range, not a single number.
> - **Stability** by subsampling rules out the partitions that describe the randomness of the sample; it is necessary, not sufficient.
> - With a known truth (laboratory), the **ARI** corrects for agreement due to chance; without a truth, **usefulness** decides (do the clusters explain a behavior that was not used to build them?).
> - **Scaling** and the **choice of features** weigh more than the algorithm.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.3, exercises 3.1 to 3.5.
