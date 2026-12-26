## 3.3 Clustering

> 💡 **Intuition.** The owner has nearly two thousand customers in front of her and would like to know "who is like whom". Nobody has given her any labels ("loyal customer", "passing customer"): we want **the data themselves** to suggest groups. This is **clustering**: grouping individuals so that those in the same group are more like one another than like those in the other groups. There are two families of methods, simple and complementary: **k-means** (we fix the number of groups and optimize) and **hierarchical clustering** (we build a tree of successive merges).

> ⚠️ **A warning before we start.** A clustering algorithm **always returns clusters**, even when there are none. Give it a uniform cloud and it will cut it into pieces with the same confidence. Everything we will learn in this section (choosing the number of clusters, measuring their quality, testing their stability) serves to answer the real question: *do these clusters exist, or did I draw them myself?*

### 3.3.1 Being alike means being close: the notion of distance

A cluster is a set of points that are **close** to one another. So we need to define "close". The most common distance is the **Euclidean** distance: for two customers described by $p$ variables, $\mathbf x$ and $\mathbf y$,

$$d(\mathbf x,\mathbf y)=\sqrt{\sum_{j=1}^p(x_j-y_j)^2}.$$

As in PCA (section 3.1.5), **units matter**: if the average order value is in dollars and the number of orders in units, the distance will be dominated by the order value. We therefore almost always **standardize** the variables before clustering. Another limitation: the Euclidean distance makes sense only for **numerical** variables. For mixed variables (numerical and categorical), we use suitable distances (Gower's, for example); for purely categorical variables, we can go through multiple correspondence analysis (section 3.4).

### 3.3.2 K-means

**The objective.** We want to split $n$ points into $k$ clusters $C_1,\dots,C_k$ with centers (means) $\boldsymbol\mu_1,\dots,\boldsymbol\mu_k$ so as to minimize the **within-cluster variance** (also called within-cluster inertia):

$$W(C,\boldsymbol\mu)=\sum_{j=1}^k\sum_{i\in C_j}\|\mathbf x_i-\boldsymbol\mu_j\|^2.$$

Finding the partition that minimizes $W$ is a hard problem (the number of possible partitions is astronomical); we solve it **approximately** with **Lloyd's algorithm**, which alternates two simple steps:

1. **Assignment**: each point joins the cluster whose center is closest.
2. **Update**: each center is replaced by the **mean** of the points in its cluster.

We repeat until no point changes cluster.

**Worked by hand.** Six customers described by a single variable (their average order value, in tens of dollars): $1,\ 2,\ 4,\ 9,\ 11,\ 12$. We want $k=2$ clusters and choose, at random, the initial centers $\mu_1=1$ and $\mu_2=4$.

- *Assignment 1.* Points $1$ and $2$ are closer to $\mu_1=1$; point $4$ is its own center; $9$, $11$ and $12$ are closer to $4$ than to $1$. Clusters: $\{1,2\}$ and $\{4,9,11,12\}$.
- *Update 1.* The new means are $\mu_1=1.5$ and $\mu_2=(4+9+11+12)/4=9$.
- *Assignment 2.* Point $4$ is now $2.5$ away from $\mu_1$ and $5$ away from $\mu_2$: **it changes cluster**. Clusters: $\{1,2,4\}$ and $\{9,11,12\}$.
- *Update 2.* Means: $\mu_1=7/3\approx2.33$ and $\mu_2=32/3\approx10.67$.
- *Assignment 3.* Nobody moves anymore: the algorithm stops.

Let us follow the within-cluster variance $W$. With the starting centers $(1,\ 4)$ and the clusters $\{1,2\}$ and $\{4,9,11,12\}$, $W=(0+1)+(0+25+49+64)=139$. After the first update (centers $1.5$ and $9$), $W=0.5+38=38.5$; after the second assignment, $W=19.75$; after the second update, $W=28/3\approx9.33$. **$W$ has only gone down**: $139\to38.5\to19.75\to9.33$.

A small program that tracks $W$ at each step finds exactly these numbers and stops in the third round, when the centers no longer move.

```python hide
import numpy as np
import pandas as pd

x = np.array([1.0, 2.0, 4.0, 9.0, 11.0, 12.0])
centers = np.array([1.0, 4.0])

for step in range(1, 6):
    labels = np.abs(x[:, None] - centers[None, :]).argmin(axis=1)            # assignment
    W = sum(((x[labels == j] - centers[j]) ** 2).sum() for j in range(2))    # inertia with the current centers
    new = np.array([x[labels == j].mean() for j in range(2)])                # update
    W_after = sum(((x[labels == j] - new[j]) ** 2).sum() for j in range(2))
    print(f"round {step}: clusters = {labels.tolist()}, W before update = {W:.2f}, after = {W_after:.2f}, centers = {new.round(2).tolist()}")
    if np.allclose(new, centers):
        print("convergence")
        break
    centers = new
```
<!--output-->
```text
round 1: clusters = [0, 0, 1, 1, 1, 1], W before update = 139.00, after = 38.50, centers = [1.5, 9.0]
round 2: clusters = [0, 0, 0, 1, 1, 1], W before update = 19.75, after = 9.33, centers = [2.33, 10.67]
round 3: clusters = [0, 0, 0, 1, 1, 1], W before update = 9.33, after = 9.33, centers = [2.33, 10.67]
convergence
```

> 📐 **Why the algorithm converges: $W$ can only go down.**
>
> - **The assignment step cannot increase $W$**: with the centers fixed, each point contributes its squared distance to its center; placing it in the cluster of the closest center minimizes its contribution.
> - **The update step cannot increase $W$**: with the clusters fixed, the mean is the point that minimizes the sum of squared distances to the points of the cluster. Indeed, for any point $\mathbf m$,
> $$\sum_{i\in C}\|\mathbf x_i-\mathbf m\|^2=\sum_{i\in C}\|\mathbf x_i-\bar{\mathbf x}_C\|^2+|C|\,\|\bar{\mathbf x}_C-\mathbf m\|^2,$$
> (expand after inserting $\bar{\mathbf x}_C$; the cross term vanishes because $\sum_i(\mathbf x_i-\bar{\mathbf x}_C)=0$), so the minimum is reached at $\mathbf m=\bar{\mathbf x}_C$.
>
> $W$ is therefore a **decreasing sequence bounded below by 0**. Since there is only a **finite** number of possible partitions and $W$ strictly decreases as long as the partition changes, the algorithm stops after a finite number of steps. $\square$
>
> **But be careful**: it stops at a **local minimum**, not necessarily the global one. The result depends on the starting centers.

**The starting centers: k-means++ and restarts.** Two precautions help avoid bad local minima. First, **several random starts** (we keep the solution with the smallest $W$). Second, the **k-means++** initialization: the first center is drawn at random among the points, then each following center is drawn with a probability proportional to the **squared distance** to the closest center already chosen. The starting centers are thus well spread out. The full algorithm (Lloyd, k-means++ and ten restarts) takes about twenty lines of NumPy; we write it step by step in application 3.3 of the workbook.

```python hide
def kmeans(X, k, rng, n_init=10, max_iter=100):
    """k-means (Lloyd's algorithm, k-means++ initialization, n_init restarts)."""
    best = None
    for _ in range(n_init):
        # k-means++ initialization
        centers = [X[rng.integers(len(X))]]
        for _ in range(k - 1):
            d2 = ((X[:, None, :] - np.array(centers)[None, :, :]) ** 2).sum(axis=2).min(axis=1)
            centers.append(X[rng.choice(len(X), p=d2 / d2.sum())])
        centers = np.array(centers)
        for iteration in range(max_iter):
            d = ((X[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
            labels = d.argmin(axis=1)                                                   # assignment
            new = np.array([X[labels == j].mean(axis=0) if (labels == j).any() else centers[j] for j in range(k)])
            if np.allclose(new, centers):
                break
            centers = new                                                               # update
        W = ((X - centers[labels]) ** 2).sum()
        if best is None or W < best["W"]:
            best = {"W": W, "labels": labels, "centers": centers, "iterations": iteration + 1}
    return best
```

**A dataset with real clusters.** To see the algorithm succeed, we need data that **contain** clusters. Let us simulate (with a fixed seed) 600 customers from three distinct profiles, described by their yearly number of orders and their average order value:

- the **occasional** customers (300): few orders, small order value;
- the **loyal** customers (200): many orders, medium order value;
- the **gift** customers (100): few orders but a very large order value (they are buying a valuable present).

```python hide
rng = np.random.default_rng(11)
profiles = {"occasional": (300, (1.5, 35), (0.7, 8)),
            "loyal": (200, (6.0, 50), (1.4, 10)),
            "gifts": (100, (3.0, 110), (0.9, 15))}
chunks, truth = [], []
for number, (name, (n_p, means, sds)) in enumerate(profiles.items()):
    chunks.append(rng.normal(means, sds, size=(n_p, 2)))
    truth += [number] * n_p
sim = np.vstack(chunks)
sim[:, 0] = np.clip(sim[:, 0], 0, None)
truth = np.array(truth)
Zs = (sim - sim.mean(axis=0)) / sim.std(axis=0)             # standardize

result = kmeans(Zs, 3, np.random.default_rng(0))
print("within-cluster inertia W:", round(result["W"], 1))
print("iterations of the best run:", result["iterations"])
print("sizes of the clusters found:", np.bincount(result["labels"]).tolist())

# comparison with scikit-learn
from sklearn.cluster import KMeans
km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(Zs)
print("scikit-learn inertia:", round(km.inertia_, 1))

# agreement with the true profiles (adjusted Rand index: 1 = identical partitions, 0 = chance agreement)
from sklearn.metrics import adjusted_rand_score
print("adjusted Rand index (this chapter's k-means vs true profiles):", round(adjusted_rand_score(truth, result["labels"]), 3))
```
<!--output-->
```text
within-cluster inertia W: 188.1
iterations of the best run: 6
sizes of the clusters found: [99, 191, 310]
scikit-learn inertia: 188.1
adjusted Rand index (this chapter's k-means vs true profiles): 0.941
```

Here is the `scikit-learn` call on these data (`Zs` holds the standardized variables):

```python
from sklearn.cluster import KMeans

km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(Zs)
print(round(km.inertia_, 1), np.bincount(km.labels_).tolist())
```
<!--output-->
```text
188.1 [191, 310, 99]
```

Our own implementation (the one in the workbook) finds **exactly** the same inertia (188.1). The cluster sizes ($191$, $310$ and $99$; the order of the labels is arbitrary) are close to the true ones ($200$, $300$ and $100$), and the agreement with the programmed profiles is excellent ($\mathrm{ARI}\approx0.94$). It is not perfect, and never will be: the clouds of the "occasional" and "loyal" customers overlap a little, and customers near the boundary can end up on the wrong side.

> 💡 **The adjusted Rand index (ARI).** To compare two partitions without having to number the clusters in the same way, we count **pairs of points**: a pair is "in agreement" if both partitions put its two points together, or both put them apart. The Rand index is the proportion of pairs in agreement; the **adjusted** version removes the agreement expected by chance, so that $\mathrm{ARI}=1$ means identical partitions and $\mathrm{ARI}\approx0$ means chance agreement. We will use it to measure both accuracy (against the truth, when we have it) and **stability** (between two runs).

![Lloyd's algorithm on the 600 simulated customers (standardized variables): k-means++ initialization, first updates, then the final solution. The diamonds are the centers; each point takes the color of the closest center.](figures/ch03-kmeans-iterations.png)

### 3.3.3 How many clusters?

We must choose $k$ **before** running the algorithm, and the within-cluster variance $W$ **cannot serve as a criterion**: the smallest achievable $W$ always decreases as $k$ increases (with $k=n$, each point is its own cluster and $W=0$). There are two tools.

**1. The elbow.** We plot $W(k)$ for $k=1,2,3,\dots$ and look for the point where the decrease slows down sharply: adding one more cluster no longer brings much.

**2. The silhouette.** For each point $i$, we compute:

- $a(i)$: the average distance from $i$ to the **other points of its own cluster** (is it really "at home"?);
- $b(i)$: the average distance from $i$ to the points of the **nearest neighboring cluster** (the best "plan B").

The silhouette of point $i$ is

$$s(i)=\frac{b(i)-a(i)}{\max\bigl(a(i),\,b(i)\bigr)}\in[-1,1].$$

Close to $1$: the point is well inside its cluster. Close to $0$: it is on the border. Negative: it is probably misclassified. The **average silhouette** over all points measures the overall quality of the partition; we choose the $k$ that maximizes it.

*By hand, on our six customers* ($\{1,2,4\}$ and $\{9,11,12\}$): for point $4$, $a=(|4-1|+|4-2|)/2=2.5$ and $b=(|4-9|+|4-11|+|4-12|)/3=20/3\approx6.67$, so $s(4)=(6.67-2.5)/6.67=0.625$. For the six points together, the silhouettes are $0.793$, $0.827$, $0.625$, $0.625$, $0.827$ and $0.793$, hence an average silhouette of $0.748$ (the library function gives the same number).

```python hide
def silhouette_points(X, labels):
    """Silhouette of each point (Euclidean distances)."""
    D = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(axis=2))
    n = len(X)
    s = np.zeros(n)
    for i in range(n):
        own = labels == labels[i]
        if own.sum() == 1:
            continue                                              # single-point cluster: silhouette 0 by convention
        a = D[i, own].sum() / (own.sum() - 1)                     # exclude the distance from i to itself (0)
        b = min(D[i, labels == g].mean() for g in set(labels) if g != labels[i])
        s[i] = (b - a) / max(a, b)
    return s

from sklearn.metrics import silhouette_score
x2 = x.reshape(-1, 1)
g = np.array([0, 0, 0, 1, 1, 1])
print("silhouette of each point (by hand):", silhouette_points(x2, g).round(3))
print("average silhouette (by hand)      :", silhouette_points(x2, g).mean().round(4))
print("average silhouette (scikit-learn) :", round(silhouette_score(x2, g), 4))
```
<!--output-->
```text
silhouette of each point (by hand): [0.793 0.827 0.625 0.625 0.827 0.793]
average silhouette (by hand)      : 0.7483
average silhouette (scikit-learn) : 0.7483
```

Let us apply the two tools to the **three simulated clusters**: the right number is known, it is 3. Can we find it again?

```python hide-code
rows = []
for k in range(1, 8):
    r = kmeans(Zs, k, np.random.default_rng(0))
    sil = silhouette_score(Zs, r["labels"]) if k > 1 else np.nan
    rows.append({"k": k, "W": r["W"], "average silhouette": sil})
tab_sim = pd.DataFrame(rows).set_index("k")
print(tab_sim.round(3).to_string())
```
<!--output-->
```text
          W  average silhouette
k                              
1  1200.000                 NaN
2   607.380               0.533
3   188.103               0.676
4   140.201               0.582
5   123.191               0.402
6   108.734               0.387
7    97.185               0.396
```

The two readings agree. The **within-cluster variance** collapses from $1{,}200$ to $607$ and then to $188$ as we go from $1$ to $2$ to $3$ clusters (for $k=1$, $W=n\times p=600\times2=1{,}200$ because the variables are standardized), then decreases only slowly: the **elbow** is clear at $k=3$. The **average silhouette** reaches its maximum at $k=3$ ($0.676$) and drops afterwards. Both tools find the right number of clusters. To interpret an average silhouette, conventional benchmarks are used (Kaufman and Rousseeuw): above $0.5$, the structure is real; between $0.25$ and $0.5$, it is weak; below $0.25$, we cannot say that there is any structure. These benchmarks are only **indicative**: strongly skewed variables produce high silhouettes even without any cluster, and a silhouette can be interpreted only by comparing it with that of a structureless control cloud (see exercise 3.12 in the workbook).

![Choosing the number of clusters: within-cluster variance (the elbow) and average silhouette, for the simulated customers with three true profiles and for the shop's real customers.](figures/ch03-choosing-k.png)

### 3.3.4 Hierarchical clustering

Here, we do not fix $k$ in advance: we build **a tree** of groupings. The **bottom-up** (agglomerative) algorithm is disarmingly simple:

1. at the start, each point is a cluster of its own;
2. **merge** the two closest clusters;
3. repeat until only one cluster is left.

We still have to define the **distance between two clusters**: this is the **linkage criterion**.

| Criterion | Distance between two clusters $A$ and $B$ | Typical effect |
|---|---|---|
| **Single** | $\min_{a\in A,b\in B}d(a,b)$: the two closest points | **elongated** clusters (chaining effect), sensitive to isolated points |
| **Complete** | $\max_{a\in A,b\in B}d(a,b)$: the two farthest points | **compact** clusters of comparable diameter |
| **Average** | mean of the $d(a,b)$ | a compromise |
| **Ward** | increase in $W$ caused by the merge: $\dfrac{|A||B|}{|A|+|B|}\|\bar a-\bar b\|^2$ | **spherical** clusters of similar size, comparable to k-means |

**Worked by hand, on five customers** described by one variable: $A=0,\ B=1,\ C=4,\ D=6,\ E=11$.

- *Merge 1*: the closest pair is $\{A,B\}$ (distance $1$).
- *Merge 2*: the next closest is $\{C,D\}$ (distance $2$).
- *Merge 3*: we merge $\{A,B\}$ and $\{C,D\}$. The distance between them depends on the criterion: **single** $\min=d(B,C)=3$; **complete** $\max=d(A,D)=6$.
- *Merge 4*: we attach $E$. **Single** distance $=d(D,E)=5$; **complete** distance $=d(A,E)=11$.

```python hide
from scipy.cluster.hierarchy import linkage

pts = np.array([[0.0], [1.0], [4.0], [6.0], [11.0]])
for method in ["single", "complete"]:
    Zlink = linkage(pts, method=method)
    print(f"{method} linkage: merge heights =", Zlink[:, 2].round(2).tolist())
```
<!--output-->
```text
single linkage: merge heights = [1.0, 2.0, 3.0, 5.0]
complete linkage: merge heights = [1.0, 2.0, 6.0, 11.0]
```

The merge heights confirm the calculation by hand: $1,\,2,\,3,\,5$ for single linkage and $1,\,2,\,6,\,11$ for complete linkage. The **dendrogram** draws this tree, the height of each merge being the distance at which it took place. **Cutting the tree** at a given height gives a partition: the lower the cut, the more clusters there are.

> 💡 **Reading a dendrogram.** A long vertical branch before a merge signals that two **well-separated** clusters have been forced together: that is where to cut. If all the merges happen at gradually increasing heights (no jump), the data contain no clear clusters.

Let us apply it to the 600 simulated customers (Ward's criterion, standardized variables), and compare the resulting three-cluster partition with that of k-means. (For the drawing, we show only 40 customers: a dendrogram with 600 leaves would be unreadable.)

```python hide
from scipy.cluster.hierarchy import fcluster, cophenet
from scipy.spatial.distance import pdist

L = linkage(Zs, method="ward")
hier3 = fcluster(L, t=3, criterion="maxclust") - 1
print("heights of the last 4 merges (Ward)    :", L[-4:, 2].round(1).tolist())
print("sizes of the 3 hierarchical clusters   :", np.bincount(hier3).tolist())
print("ARI hierarchical (Ward) vs true profiles:", round(adjusted_rand_score(truth, hier3), 3))
print("ARI k-means vs hierarchical             :", round(adjusted_rand_score(result["labels"], hier3), 3))
c_corr, _ = cophenet(L, pdist(Zs))
print("cophenetic correlation (faithfulness of the tree to the distances):", round(c_corr, 3))
```
<!--output-->
```text
heights of the last 4 merges (Ward)    : [6.1, 9.3, 29.1, 34.3]
sizes of the 3 hierarchical clusters   : [304, 99, 197]
ARI hierarchical (Ward) vs true profiles: 0.964
ARI k-means vs hierarchical             : 0.965
cophenetic correlation (faithfulness of the tree to the distances): 0.82
```

The **last two merges** take place at heights $29.1$ and $34.3$, versus $6.1$ and $9.3$ for the two before them: the tree makes a **big jump** before going from three clusters to two, then to one. This is the sign that there are three clusters. The three-cluster cut gives back the three profiles (ARI of $0.96$ against the true profiles) and almost coincides with k-means ($0.97$): on clusters this well separated, the two methods agree. The cophenetic correlation of $0.82$ indicates that the tree represents the distances well.

> 📐 **The cophenetic correlation.** The *cophenetic distance* between two points is the height at which they are merged in the tree. The correlation between these distances and the true distances measures **how faithful the tree is** to the data: close to 1, the tree summarizes the distances well; if it is low, the tree distorts them.

![Dendrogram of 40 simulated customers (Ward's criterion). The dashed line cuts the tree into three clusters, shown in color; notice how high the two final merges are compared with the earlier ones.](figures/ch03-dendrogram.png)

**K-means or hierarchical?** K-means scales very well (millions of points), but it requires $k$ in advance and finds only "rounded" clusters. Hierarchical clustering gives a view **at every scale** and does not depend on an initialization, but it needs to store the roughly $n^2/2$ distances (it rarely goes beyond a few tens of thousands of points), and its merges are final: an early mistake is never corrected.

### 3.3.5 An honest segmentation of the shop's customers

Let us move on to the **real** customers (those in `customers.csv`, which are simulated but **without** programmed segments, as in most real situations). We describe each customer by four variables: number of orders per year, average order value, tenure and age. We leave out annual spending (it is almost the product of two other variables) and the customers without any order (average order value of zero).

```python hide-code
c = pd.read_csv("data/customers.csv")
act = c[c["orders_per_year"] > 0].copy()
var = ["orders_per_year", "average_order", "tenure_months", "age"]
Zc = ((act[var] - act[var].mean()) / act[var].std()).to_numpy()
print("customers kept:", len(act), "of", len(c))

rows = []
for k in range(1, 9):
    r = kmeans(Zc, k, np.random.default_rng(0), n_init=5)
    sil = silhouette_score(Zc, r["labels"]) if k > 1 else np.nan
    rows.append({"k": k, "W": r["W"], "average silhouette": sil})
tab_c = pd.DataFrame(rows).set_index("k")
print(tab_c.round(3).to_string())
```
<!--output-->
```text
customers kept: 1740 of 2000
          W  average silhouette
k                              
1  6956.000                 NaN
2  5526.143               0.224
3  4607.880               0.228
4  3812.099               0.242
5  3243.262               0.246
6  3029.588               0.232
7  2826.824               0.223
8  2658.348               0.201
```

On the real customers, the within-cluster variance decreases **gradually** from $6{,}956$ to $2{,}658$, without a sharp elbow (the orange curve in the figure comes down with no clear break), and the average silhouette **never exceeds $0.25$** (maximum $0.246$ at $k=5$, similar values for all the other $k$). According to the benchmarks above, we cannot say that there is a cluster structure.

Compare with the table of the simulated customers (3.3.3): on data that contain real clusters, the silhouette reaches a **clear** maximum ($0.68$) at the right $k$; here, nothing of the kind. The data do not split naturally.

This finding does not forbid **segmenting**: for commercial use, we are entitled to cut a continuum into convenient slices, just as we cut ages into ten-year bands, provided we **do not claim** to have discovered natural types of customers. Let us take $k=4$ and describe the clusters:

```python hide-code
r4 = kmeans(Zc, 4, np.random.default_rng(0), n_init=10)
act["segment"] = r4["labels"]
profile = act.groupby("segment").agg(size=("customer_id", "size"), orders=("orders_per_year", "mean"),
                                     order_value=("average_order", "mean"), tenure=("tenure_months", "mean"), age=("age", "mean")).round(1)
profile["share"] = (100 * profile["size"] / len(act)).round(0)
print(profile.sort_values("order_value").to_string())
```
<!--output-->
```text
         size  orders  order_value  tenure   age  share
segment                                                
3         695     3.2         46.8    16.8  28.8   40.0
1         282     4.0         63.0    52.9  36.6   16.0
2         237    11.2         67.9    20.8  34.3   14.0
0         526     3.4         76.4    17.5  45.4   30.0
```

Four readable profiles emerge, as long as we name them with care:

- **Segment 3** (40% of the customers): the **youngest** (29 on average), with the **smallest order value** (\$47);
- **Segment 0** (30%): the **oldest** (45), with the **largest order value** (\$76);
- **Segment 2** (14%): the **regulars**, with 11 orders per year on average, versus 3 to 4 for the others;
- **Segment 1** (16%): the **long-standing** customers, with an average tenure of 53 months, versus 17 to 21 for the others.

These portraits are **useful** (we will not send the same message to a student and to a long-standing customer), but they describe *tendencies*, not types: each segment contains very varied customers.

It remains to test whether these segments are **stable**: if we drew other customers from the same population, would we find the same clusters? We re-estimate k-means on 30 bootstrap samples (Volume I, section 3.3.5), assign **all** the original customers to the cluster of the closest center, and compare with the reference partition using the ARI.

```python hide
def stability(X, k, ref, rng, B=30):
    ari = []
    for _ in range(B):
        idx = rng.integers(0, len(X), len(X))
        r = kmeans(X[idx], k, rng, n_init=3)
        d = ((X[:, None, :] - r["centers"][None, :, :]) ** 2).sum(axis=2)
        ari.append(adjusted_rand_score(ref, d.argmin(axis=1)))
    return np.mean(ari), np.min(ari)

m_sim, mn_sim = stability(Zs, 3, result["labels"], np.random.default_rng(1))
m_c, mn_c = stability(Zc, 4, r4["labels"], np.random.default_rng(1))
print(f"simulated customers with real clusters (k=3): mean ARI = {m_sim:.3f}, minimum = {mn_sim:.3f}")
print(f"real customers (k=4)                       : mean ARI = {m_c:.3f}, minimum = {mn_c:.3f}")
```
<!--output-->
```text
simulated customers with real clusters (k=3): mean ARI = 0.994, minimum = 0.985
real customers (k=4)                       : mean ARI = 0.864, minimum = 0.510
```

The simulated customers with real clusters give an **almost perfect** stability (mean ARI $0.994$, minimum $0.985$: we find practically the same partition whatever the sample). On the real customers, stability is **decent on average** ($0.86$), but the **worst case** is bad ($0.51$): on some samples, the split is very different from the reference.

> ⚠️ **Stability is not existence.** A partition can be reproducible without corresponding to real clusters: with 1,740 customers, k-means finds roughly the same four "slices" on most draws, like someone who always cuts a cake in the same places. Stability is a **necessary** condition (an unstable partition is surely arbitrary), never a **sufficient** one. That is why we combine it with the silhouette and the elbow.

![The shop's customers (standardized variables) projected onto the first two principal components, colored by k-means segment (k = 4). The segments touch one another: they slice up a continuous cloud.](figures/ch03-customer-segments.png)

> 🧪 **The reveal.** No segment had been programmed in these data: the variables were generated without any notion of "customer type". Yet k-means returned four clusters, just as serious-looking as the three simulated profiles. Only the **indicators** (silhouette below $0.25$, no elbow, poor stability in the worst case) could warn us that they were not real. That is why a segmentation should never be delivered without these diagnostics.

### 3.3.6 The pitfalls of clustering

> ⚠️ **1. K-means assumes "rounded" clusters.** Because it minimizes distances to centers, it cuts space into polyhedra and fails on shapes that are elongated, curved or of very unequal sizes. Hierarchical clustering with single linkage, by contrast, follows chains of neighboring points. A classic example, below: two crescent "moons". K-means cuts across them (adjusted Rand index of $0.23$ with the true partition), whereas hierarchical clustering with single linkage recovers them perfectly (index of $1.0$).

```python hide
from sklearn.datasets import make_moons
from sklearn.cluster import AgglomerativeClustering

moon, true_moon = make_moons(n_samples=300, noise=0.07, random_state=0)
km_moon = KMeans(n_clusters=2, n_init=10, random_state=0).fit_predict(moon)
single_moon = AgglomerativeClustering(n_clusters=2, linkage="single").fit_predict(moon)
print("ARI k-means       :", round(adjusted_rand_score(true_moon, km_moon), 3))
print("ARI single linkage:", round(adjusted_rand_score(true_moon, single_moon), 3))
```
<!--output-->
```text
ARI k-means       : 0.234
ARI single linkage: 1.0
```

![Two crescent moons. Left: k-means cuts each crescent in two. Right: hierarchical clustering with single linkage follows the shape of the crescents.](figures/ch03-moons.png)

> **2. The scale of the variables** decides the result: without standardization, the variable with the largest variance rules (section 3.1.5).
>
> **3. Outliers** pull a center toward them (the mean is sensitive to extremes) or form single-point clusters.
>
> **4. Dimension.** When the number of variables is large, all distances tend to look alike (the "curse of dimensionality") and the notion of "close" loses its meaning. First reduce the dimension (PCA, section 3.1), then cluster the scores.
>
> **5. The choice of $k$ is never "objective"**: the elbow is an impression, the silhouette a compromise. Document the choice, test several values, and check the stability and the **usefulness** of the split for the decision at hand.
>
> **6. No truth to compare with.** Unlike in a regression, there is no variable to predict: the quality of a clustering can be measured only by internal indicators (silhouette, stability) or by its **practical value**.

> ✅ **Key takeaways (clustering).**
>
> - Clustering means grouping points that are **close**; **standardize** first.
> - **K-means**: minimize $W=\sum_j\sum_{i\in C_j}\|\mathbf x_i-\boldsymbol\mu_j\|^2$ with Lloyd's algorithm (assignment / update); $W$ decreases at each step, but we only reach a **local minimum**: use **k-means++** initialization and several starts.
> - **$k$**: never chosen with $W$ alone; look at the **elbow**, the **silhouette** $s(i)=\frac{b-a}{\max(a,b)}$, and above all the **stability** (bootstrap + ARI).
> - **Hierarchical**: merge step by step; the **linkage criterion** (single, complete, average, Ward) determines the shape of the clusters; the **dendrogram** shows every scale.
> - A clustering algorithm **always returns clusters**: without indicators of quality and stability, we cannot know whether they exist.

> 📒 **Practice.** Workbook, chapter 3: application 3.3, exercises 3.9 to 3.12.
