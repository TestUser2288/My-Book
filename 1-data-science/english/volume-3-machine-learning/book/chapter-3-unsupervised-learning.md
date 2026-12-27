# Chapter 3: Unsupervised Learning and Dimensionality Reduction

> "A clustering algorithm always returns clusters. The real question is not *how many*, it is *do they exist*?"

So far in this volume, every observation carried a **label**: the customer left or stayed, the order is fraudulent or not. We could therefore **check** a model by comparing its answers with the right answer. This chapter gives up that comfort. All we have are **features** describing the customers, and we ask the machine to **discover structure**: groups that look alike, directions that summarize the data, shorter representations.

The difficulty changes in nature. When there is no right answer to check against, how do we know that a result is **good**? This question runs through the whole chapter, and the answer comes down to one idea: we do not check an unsupervised result against the truth, we **put it through several tests** (internal consistency, comparison with structureless randomness, stability when the data are perturbed, usefulness for a decision) and see whether they agree.

> 🧭 **What Volume II already covered.** Principal component analysis (Volume II, section 3.1), factor analysis (section 3.2), k-means and hierarchical clustering (section 3.3) are presented there with their foundations: distance, Lloyd's algorithm, choosing the number of clusters with the elbow and the silhouette, and the warning "a method always returns clusters". We **will not redo them**: we go further, towards the rigorous **validation** of clusters, towards reduction methods that are not linear, and towards clustering methods that do not look for balls.

## The path through this chapter

- **3.1 Clustering and validation**: internal criteria (inertia, silhouette, Calinski–Harabasz, Davies–Bouldin, gap statistic), stability by resampling, external validation against a hidden truth, the role of scaling and of the choice of features, reading the clusters to make a decision.
- **3.2 Dimensionality reduction**: why reduce (the curse of dimensionality), a reminder of PCA and reconstruction, kernel PCA, truncated SVD, non-negative factorization, random projections and the Johnson–Lindenstrauss lemma, how many dimensions to keep.
- ➕ **3.3 DBSCAN, hierarchical clustering, Gaussian mixtures**: clusters that are not balls, "soft" clusters, the EM algorithm.
- ➕ **3.4 t-SNE and UMAP**: drawing high-dimensional data, and what these drawings have no right to say.

> 📒 **Practice.** The workbook chapter offers eight guided applications (end-to-end segmentation, the gap statistic, reducing handwritten digits, EM written by hand, t-SNE and UMAP…) and twelve exercises with solutions.

## The data of this chapter

Two datasets, of opposite kinds, run through the chapter.

- **The shop's customers** (`data/customers_ml.csv`, 12,000 customers, **simulated**). We keep seven behavioral features: `age`, `orders_12m`, `spend_12m` (as a logarithm, because it is very skewed), `recency_days`, `promo_share`, `email_open_rate` and `promos_received_12m`. The file also contains a variable `true_segment`: the **latent class** used to generate the behaviors (four types: occasional customers, loyal customers, bargain hunters, big spenders). We keep it **aside**, the way an examiner keeps the answer key: it will be used to judge the methods in 3.1.5, but no method sees it. In real life, this truth does not exist; here, it lets us measure what our criteria are worth.
- **The handwritten digits** (`load_digits` from scikit-learn, **real**, built into the library: 1,797 images of 8 × 8 pixels, hence 64 features, showing the digits 0 to 9 written by hand). It is a classic dataset for reduction methods, because we can **see** the observations and know which digit they represent.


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


These formulas are those of `scikit-learn` (the three results obtained by hand match the library). Let us see what they say about the 12,000 customers, for $k$ from 2 to 8. Note that we use the library's version, which estimates the silhouette on a sample of 4,000 customers (the exact calculation costs $n^2$ distances).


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


Let us apply these measures to the partitions of 3.1.2.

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


## 3.2 Dimensionality reduction

> 💡 **Intuition.** A photograph of $64$ pixels does not need $64$ independent numbers to be recognized: neighboring pixels look alike, strokes repeat. Dimensionality reduction looks for **the short description** hidden behind long data: fewer features, almost the same information. It helps to **understand** (can we draw the data?), to **compress**, to **remove noise** and to **speed up** the models that follow.

Volume II presented the most famous of these methods, PCA (section 3.1). This section starts by explaining *why* reducing is often essential (the "curse of dimensionality"), recalls PCA in one page to measure what it keeps, then presents the methods that take over from PCA when its assumptions fail: data that are not linear, positive data to be interpreted in "parts", data so numerous that we can no longer center them, or so wide that we prefer a random projection.

### 3.2.1 Why reduce: the curse of dimensionality

When we add features, we expect to describe the customers *better*. Geometry says the opposite as soon as we reason with **distances**, the basis of many methods (k-nearest neighbors, k-means, kernels). Let us draw points uniformly in a cube of dimension $d$, and look at the distances between pairs of points.

For two points $\mathbf x$ and $\mathbf y$ whose coordinates are independent and identically distributed, the squared distance $\|\mathbf x-\mathbf y\|^2=\sum_{j=1}^d(x_j-y_j)^2$ is a sum of $d$ independent terms: its expected value grows like $d$ and its standard deviation like $\sqrt d$. The **relative spread** of the distances therefore decreases like $1/\sqrt d$: when $d$ grows, **all the distances become almost equal**, and the notion of "nearest neighbor" loses its meaning.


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


```text
accuracy of a threshold on the 1st component: {'PCA': 0.498, 'kernel PCA': 1.0}
```

![Two concentric circles: the data, their projection by linear PCA, then by Gaussian kernel PCA, which separates the two circles along the first component.](figures/ch03-kpca.png)

A simple threshold on the first component separates the circles with an accuracy of $0.498$ with PCA (pure chance) and $1.0$ with kernel PCA. Two words of caution: the kernel parameter $\gamma$ **decides** what the method sees (too large, each point is isolated; too small, the kernel becomes almost linear) and it is tuned by validation, like any hyperparameter (section 1.5); and, unlike with PCA, **reconstruction** is not direct (going back from a position in the transformed space to a point of the original space is an approximate "pre-image" problem).

### 3.2.4 Truncated SVD: when we cannot center

PCA requires **centering** the data, which destroys **sparsity**: a matrix of $100{,}000$ documents and $50{,}000$ words, almost entirely made of zeros, becomes dense once centered, and therefore impossible to store. **Truncated SVD** (`TruncatedSVD`) applies the same singular value decomposition **without centering**; it preserves sparsity and stays computable. When the columns are already centered, it coincides with PCA. Applied to tables of word counts, it is called **latent semantic analysis** (LSA).


```text
variance explained by 10 components: truncated SVD 0.732 | PCA 0.738
```

On the digits, whose pixels are not centered, the two methods give almost the same share of variance explained by $10$ components ($0.732$ against $0.738$): the tiny difference comes from the lack of centering.

### 3.2.5 Non-negative factorization: describing by parts

Principal components have positive and negative coefficients: an image is described as a mixture in which some directions *subtract* information, which makes the components hard to read ("half of one digit, minus another"). When the data are **positive** (pixels, counts, amounts), we can demand a **purely additive** description.

**Non-negative matrix factorization** (NMF, Lee and Seung, 1999) approximates the data matrix $V\ (n\times p)$ by a product of two matrices whose entries are positive or zero:

$$V\approx WH,\qquad W\ge0\ (n\times m),\quad H\ge0\ (m\times p),$$

by minimizing $\|V-WH\|_F^2$. Each row of $H$ is a "part" (a basic pattern); each observation is a **sum** of parts weighted by its row of $W$. Lee and Seung's multiplicative updates, $H\leftarrow H\circ\dfrac{W^\top V}{W^\top WH}$ and $W\leftarrow W\circ\dfrac{VH^\top}{WHH^\top}$ (products and quotients taken *entry by entry*), preserve positivity and never increase the error.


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


![The Swiss roll in 3 dimensions, its projection by PCA (the layers overlap) and its unrolling by Isomap (the color, which marks the position along the roll, varies smoothly).](figures/ch03-swiss-roll.png)

### 3.2.8 Reducing before clustering: on the shop's customers

Back to the 12,000 customers. A common practice is to **reduce** the seven features by PCA before running k-means. Is it neutral?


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


## 3.4 ➕ Going further: t-SNE and UMAP

> 🧭 **Optional section.** It presents the two most widely used methods for **drawing** high-dimensional data. Above all, it explains what these drawings allow us to conclude, and what they do **not**: this is the most important part, and the one that quick tutorials forget.

PCA projects onto a plane and keeps the directions of large variance: it is excellent for understanding the overall structure, but it crushes fine groups when they differ by *local* details. The handwritten digits are an example: on a PCA plane, the ten digits overlap widely. The **nonlinear embedding** methods have another goal: that **two points that are neighbors in the original space remain neighbors on the drawing**. They rest on the manifold hypothesis seen in 3.2.7.

### 3.4.1 t-SNE: preserving neighborhoods

**t-SNE** (van der Maaten and Hinton, 2008) works in two stages.

**(1) Measuring the neighborhoods in the original space.** For each point $\mathbf x_i$, we define the probability that $\mathbf x_j$ is "chosen as a neighbor" of $\mathbf x_i$ by a Gaussian curve centered at $\mathbf x_i$:

$$p_{j\mid i}=\frac{\exp\!\big(-\|\mathbf x_i-\mathbf x_j\|^2/2\sigma_i^2\big)}{\sum_{l\ne i}\exp\!\big(-\|\mathbf x_i-\mathbf x_l\|^2/2\sigma_i^2\big)},\qquad p_{ij}=\frac{p_{j\mid i}+p_{i\mid j}}{2n}.$$

The width $\sigma_i$ is chosen **point by point** so that the distribution $p_{\cdot\mid i}$ has a given **perplexity**, $2^{H(p_{\cdot\mid i})}$, where $H$ is the Shannon entropy: the perplexity reads as the **effective number of neighbors** of each point (5 to 50 in practice). A point in a dense region gets a small $\sigma_i$, an isolated point a large $\sigma_i$: each always has "roughly the same number of neighbors".

**(2) Recovering these neighborhoods on a drawing.** We place each point at a position $\mathbf y_i$ of the plane, with similarities

$$q_{ij}=\frac{(1+\|\mathbf y_i-\mathbf y_j\|^2)^{-1}}{\sum_{k\ne l}(1+\|\mathbf y_k-\mathbf y_l\|^2)^{-1}},$$

which use a Student distribution with one degree of freedom (a Cauchy distribution) instead of a Gaussian: its **heavy tails** leave room for the groups, on a drawing where space is scarce (this is the "crowding problem", which the Gaussian handles badly). We look for the positions that bring $q$ close to $p$, by minimizing the **Kullback–Leibler divergence**

$$\mathrm{KL}(P\,\|\,Q)=\sum_{i\ne j}p_{ij}\ln\frac{p_{ij}}{q_{ij}}$$

by gradient descent, and the gradient has a simple form:

$$\frac{\partial\,\mathrm{KL}}{\partial\mathbf y_i}=4\sum_{j}(p_{ij}-q_{ij})\,(\mathbf y_i-\mathbf y_j)\,(1+\|\mathbf y_i-\mathbf y_j\|^2)^{-1}.$$

Each point is **attracted** by its true neighbors ($p_{ij}>q_{ij}$) and **repelled** by the false ones ($q_{ij}>p_{ij}$). The problem is not convex: the result depends on the initialization and on chance.

### 3.4.2 UMAP: a neighbor graph, then a drawing

**UMAP** (McInnes, Healy and Melville, 2018) follows the same logic with other tools, borrowed from topology. We first build a **weighted nearest-neighbor graph**: each point is connected to its $n_{\text{neighbors}}$ nearest neighbors with a weight that decreases with distance, **rescaled by the distance to the nearest neighbor** (so each point is strongly connected to at least one other, whatever the local density); the graph is made symmetric by a "fuzzy" union. We then look for positions in the plane whose similarity graph resembles this graph, by minimizing a **cross-entropy** by stochastic gradient descent, with a sampling of distant pairs for the repulsion. There are two main parameters: `n_neighbors` (size of the local neighborhood; small = fine details, large = overall view) and `min_dist` (how tightly the points of a group may be packed on the drawing).

Compared with t-SNE, UMAP is **faster** (especially beyond a few thousand points) and can **project a new point** onto an existing drawing (`transform` method), which t-SNE cannot do.

### 3.4.3 The handwritten digits, seen by three methods

To measure the quality of an embedding objectively, we use its **trustworthiness**: for each point, we look at its $k$ nearest neighbors **on the drawing** and penalize those that were not among its $k$ nearest neighbors in the original space, all the more so if their original rank is distant:

$$T(k)=1-\frac{2}{nk(2n-3k-1)}\sum_{i=1}^n\ \sum_{j\in U_i(k)}\big(r(i,j)-k\big),$$

where $U_i(k)$ is the set of "false neighbors" of point $i$ and $r(i,j)$ the rank of $j$ among the neighbors of $i$ in the original space. It equals $1$ for an embedding that creates no false neighbor. We work on a sample of 800 digits (the methods are slow) and take $k=10$.


```text
               method  trustworthiness (k=10)  faithfulness of distances between digits
                  PCA                   0.827                                     0.801
  t-SNE, perplexity 5                   0.987                                     0.710
 t-SNE, perplexity 30                   0.991                                     0.819
t-SNE, perplexity 100                   0.984                                     0.836
    UMAP, 5 neighbors                   0.985                                     0.475
   UMAP, 15 neighbors                   0.987                                     0.674
   UMAP, 50 neighbors                   0.984                                     0.701
areas of the convex hull of each digit (t-SNE, perplexity 30): from 85 to 915 | class sizes from 76 to 90
```

![The 800 handwritten digits in two dimensions by PCA and by t-SNE (perplexity 5, 30 and 100). Each color is a digit; the number marks the median position of the digit.](figures/ch03-tsne.png)

![The same digits by UMAP, with 5, 15 and 50 neighbors.](figures/ch03-umap.png)

The difference with PCA is striking: on the PCA plane, the digits overlap; with t-SNE and UMAP, clear **islands** appear, one per digit for most digits (only the 1s and the 8s remain partly entangled). Trustworthiness confirms it: $0.827$ for PCA, from $0.984$ to $0.991$ for t-SNE (the best setting is perplexity $30$, with $0.991$), from $0.984$ to $0.987$ for UMAP. These methods **preserve local neighborhoods remarkably well**. But look at the right-hand column of the table.

### 3.4.4 What we have no right to read on a drawing

The last column of the table measures the **faithfulness of the distances between digits**: we compute the center of each digit in the original space, then on the drawing, and we measure how far the two rankings of the distances between centers agree (Spearman's rank correlation). Surprise: PCA, although its local neighborhoods are poorer, gets $0.801$, **almost as much as** the best t-SNEs ($0.836$ for perplexity $100$, $0.819$ for $30$) and clearly more than UMAP with 15 neighbors ($0.674$) or 5 neighbors ($0.475$). t-SNE at perplexity $5$ ($0.710$) is less faithful than PCA. **These methods preserve the local neighborhood, not the global geometry.** Hence four prohibitions.

1. **Do not read the distances between groups.** Two islands that are close on the drawing are not necessarily close in the original space; two distant islands are not necessarily farther apart than others.
2. **Do not read the size of the groups.** The algorithms expand dense regions and contract sparse ones. The areas of the convex hull of each digit on the t-SNE drawing (perplexity $30$) range from $85$ to $915$ units (a ratio of more than $10$) for classes of comparable size ($76$ to $90$ digits).
3. **Do not believe the fine shapes.** An elongated group, or a "bridge" between two islands, depends on the hyperparameters: when the perplexity goes from $5$ to $100$ (figure), the overall layout and the islands rearrange themselves.
4. **Do not forget that the result depends on chance.** The optimization is not convex. With three different random initializations, the drawings differ, even if the substance remains stable.


```text
 seed  trustworthiness  ARI of the 10 clusters with the true digits
    0            0.991                                        0.811
    1            0.990                                        0.807
    2            0.990                                        0.793
ARI between the clusters of seeds 0 and 1: 0.987 | 0 and 2: 0.923
```

![Three runs of t-SNE with different random initializations (perplexity 30): the positions of the islands change, the local neighborhoods remain.](figures/ch03-tsne-seeds.png)

The three drawings are different (the islands are not in the same places), but the **neighborhoods** remain the same: almost identical trustworthiness ($0.990$ to $0.991$) and, if we split the points of each drawing into 10 clusters with k-means, the clusters are almost the same from one seed to another (ARI of $0.987$ between seeds 0 and 1, $0.923$ between 0 and 2). The *local* structure is stable; the *global* layout is not.

> ⚠️ **Rule of use.** t-SNE and UMAP are tools for **visual exploration**: they suggest hypotheses (do these customers form a group? is this class homogeneous?) that must then be **checked with quantitative methods** (3.1). Do not cluster on the coordinates of an embedding without precautions, and never publish a drawing without stating the method, its hyperparameters and the seed. For reproducibility: fix `random_state`, prefer initialization by PCA (`init="pca"`, more stable for the global layout) and note the number of points.

### 3.4.5 One last look: the shop's customers

What does UMAP give on our customers, whose hidden truth we know?


```text
 island  customers  majority segment  share of segment  orders (mean)  90-day churn
      0        135                 0              0.83           0.00         0.378
      1        673                 1              0.42           4.23         0.064
      2        192                 2              1.00           4.20         0.193
trustworthiness of UMAP on 1,000 customers: 0.967
ARI with the truth, k-means on the 7 features: 0.491 | k-means on the UMAP plane: 0.514
```

![UMAP of 1,000 customers of the shop, colored by the true hidden segment (left) then by 90-day churn (right).](figures/ch03-umap-customers.png)

Unlike with the digits, the drawing does not show ten clear islands: it shows **two very clear ones** and a large cloud. To isolate them objectively, we group the points of the plane with DBSCAN ($\varepsilon=0.6$), which gives the table above.

- **Island 2** (192 customers) is made up $100\%$ of "bargain hunters" (true segment 2): their behavior is so particular that no other customer resembles them.
- **Island 0** (135 customers, $83\%$ of them occasional) gathers customers who placed **no order** during the year (mean of $0.00$) and of whom $37.8\%$ leave: these are the **dormant customers** spotted in 3.1.7.
- The rest (673 customers) is a **continuous cloud** in which the loyal customers make up only $42\%$ of the total, mixed with the big spenders and the occasional customers: this is precisely the area that k-means could not separate, and the embedding does not separate it either.

The embedding is faithful to the neighborhoods (trustworthiness of $0.967$), but k-means on the UMAP plane recovers the truth only slightly better than k-means on the original features (ARI of $0.514$ against $0.491$). The drawing has therefore **confirmed** what the tests of 3.1 suggested (clear-cut segments for the extreme behaviors, a continuum for the others) without revealing anything new. An attractive drawing is not proof of clusters, but it helps us understand **where** the structure exists and where it does not.

> ✅ **Key takeaways (t-SNE and UMAP)**
> - Goal: preserve the **local neighborhoods** (t-SNE: Kullback–Leibler divergence between Gaussian and Student neighborhoods; UMAP: fuzzy neighbor graph and cross-entropy).
> - **Trustworthiness** measures local quality; these methods push it very high, well beyond PCA.
> - But **the global geometry is not preserved**: we read neither the distances between groups, nor their size, nor the fine shapes; the result depends on the perplexity, the number of neighbors and the seed.
> - They are tools for **exploration**, not for proof: any hypothesis read on a drawing is checked with the tests of 3.1.

> 📒 **Practice.** Workbook, chapter 3: application 3.7, exercise 3.12.


## Chapter 3 summary

You can now:

- **judge a partition without a right answer**: internal criteria (inertia, silhouette, Calinski–Harabasz, Davies–Bouldin), comparison with a **structureless reference** (silhouettes compared, gap statistic, and why the choice of reference matters), **stability** by subsampling, **adjusted Rand index** and normalized mutual information when a truth exists, and above all the **usefulness** of the clusters for a decision;
- spot what decides the result before the algorithm does: the **scaling** of the features (an ARI of $0.49$ falls to $0.08$ without standardization) and the **choice of features**;
- explain the **curse of dimensionality** (the relative spread of the distances shrinks like $1/\sqrt d$) and choose a reduction method: **PCA** (reconstruction error = one minus the variance kept, Eckart–Young theorem), **kernel PCA** for nonlinear structure, **truncated SVD** for sparse data, **NMF** for readable parts, **random projections** and the **Johnson–Lindenstrauss** lemma;
- set the number of dimensions by **downstream usefulness**, checked by cross-validation;
- (optionally) use **DBSCAN** (dense clusters, explicit noise, a single radius $\varepsilon$), the **linkages** of hierarchical clustering (single linkage recovers elongated shapes), and **Gaussian mixtures** estimated by **EM** (probabilistic memberships, BIC);
- (optionally) draw high-dimensional data with **t-SNE** and **UMAP**, measure their **trustworthiness**, and **avoid reading** distances between groups, sizes and fine shapes.

Three messages to keep in mind. **An unsupervised result is validated by several tests that agree**, never by a single number. **A method always returns a result**: the structureless reference is your best safeguard. And **reducing is not neutral**: its effect is measured, not assumed.

Chapter 4 returns to **supervised models** from the most concrete angle: the features. Before training a model, we have to encode them, scale them, create them, select them, and deal with imbalanced classes. Many of the gains in machine learning are made there.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.8, exercises 3.1 to 3.12.
