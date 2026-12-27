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

```python hide
from sklearn.manifold import TSNE, trustworthiness
from sklearn.metrics import pairwise_distances
from scipy.stats import spearmanr
import umap
r = np.random.default_rng(0)
idx = r.choice(len(digits.data), 800, replace=False)
Xe = digits.data[idx] / 16.0; ye = digits.target[idx]
centers = lambda E: np.array([E[ye == k].mean(0) for k in range(10)])
D0c = pairwise_distances(centers(Xe))[np.triu_indices(10, 1)]
def evaluate(E):
    return round(trustworthiness(Xe, E, n_neighbors=10), 3), round(spearmanr(D0c, pairwise_distances(centers(E))[np.triu_indices(10, 1)])[0], 3)
embed = {"PCA": PCA(2).fit_transform(Xe)}
for perp in (5, 30, 100):
    embed[f"t-SNE, perplexity {perp}"] = TSNE(2, perplexity=perp, random_state=0, init="pca").fit_transform(Xe)
for nv in (5, 15, 50):
    embed[f"UMAP, {nv} neighbors"] = umap.UMAP(n_neighbors=nv, random_state=0).fit_transform(Xe)
from scipy.spatial import ConvexHull
from sklearn.cluster import DBSCAN
areas = [ConvexHull(embed["t-SNE, perplexity 30"][ye == k]).volume for k in range(10)]
sizes = [int((ye == k).sum()) for k in range(10)]
print("areas of the 10 digits (t-SNE, perplexity 30): min", round(min(areas)), "max", round(max(areas)), "| class sizes min", min(sizes), "max", max(sizes))
tab_emb = pd.DataFrame([{"method": name, "trustworthiness (k=10)": evaluate(E)[0], "faithfulness of distances between digits": evaluate(E)[1]} for name, E in embed.items()])
print(tab_emb.to_string(index=False))
palette = plt.get_cmap("tab10")
def draw(names, file_name, width, titles=None):
    fig, ax = plt.subplots(1, len(names), figsize=(width, 3.1))
    for a, name in zip(np.atleast_1d(ax), names):
        E = embed[name]
        a.scatter(E[:, 0], E[:, 1], c=ye, cmap="tab10", s=6, alpha=0.85); a.set_title(name, fontsize=9); a.set_xticks([]); a.set_yticks([]); a.grid(False)
        for k in range(10):
            m = np.median(E[ye == k], axis=0); a.text(m[0], m[1], str(k), fontsize=9, weight="bold", ha="center", va="center", color="black")
    plt.tight_layout(); save(fig, file_name)
draw(["PCA", "t-SNE, perplexity 5", "t-SNE, perplexity 30", "t-SNE, perplexity 100"], "ch03-tsne.png", 11)
draw(["UMAP, 5 neighbors", "UMAP, 15 neighbors", "UMAP, 50 neighbors"], "ch03-umap.png", 8.6)
```
<!--output-->
```text
areas of the 10 digits (t-SNE, perplexity 30): min 85 max 915 | class sizes min 76 max 90
               method  trustworthiness (k=10)  faithfulness of distances between digits
                  PCA                   0.827                                     0.801
  t-SNE, perplexity 5                   0.987                                     0.710
 t-SNE, perplexity 30                   0.991                                     0.819
t-SNE, perplexity 100                   0.984                                     0.836
    UMAP, 5 neighbors                   0.985                                     0.475
   UMAP, 15 neighbors                   0.987                                     0.674
   UMAP, 50 neighbors                   0.984                                     0.701
figure: ch03-tsne.png
figure: ch03-umap.png
```

```python hide-code
print(tab_emb.to_string(index=False))
print("areas of the convex hull of each digit (t-SNE, perplexity 30): from", round(min(areas)), "to", round(max(areas)), "| class sizes from", min(sizes), "to", max(sizes))
```
<!--output-->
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

```python hide
res = []
for s in range(3):
    E = TSNE(2, perplexity=30, random_state=s, init="random").fit_transform(Xe)
    res.append((E, KMeans(10, n_init=5, random_state=0).fit_predict(E)))
tab_seed = pd.DataFrame([{"seed": s, "trustworthiness": round(trustworthiness(Xe, res[s][0], n_neighbors=10), 3), "ARI of the 10 clusters with the true digits": round(adjusted_rand_score(ye, res[s][1]), 3)} for s in range(3)])
print(tab_seed.to_string(index=False))
print("ARI between the clusters of seeds 0 and 1:", round(adjusted_rand_score(res[0][1], res[1][1]), 3), "| 0 and 2:", round(adjusted_rand_score(res[0][1], res[2][1]), 3))
fig, ax = plt.subplots(1, 3, figsize=(9.4, 3.0))
for s, a in enumerate(ax):
    a.scatter(res[s][0][:, 0], res[s][0][:, 1], c=ye, cmap="tab10", s=6, alpha=0.85); a.set_title(f"t-SNE, seed {s}", fontsize=9); a.set_xticks([]); a.set_yticks([]); a.grid(False)
plt.tight_layout(); save(fig, "ch03-tsne-seeds.png")
```
<!--output-->
```text
 seed  trustworthiness  ARI of the 10 clusters with the true digits
    0            0.991                                        0.811
    1            0.990                                        0.807
    2            0.990                                        0.793
ARI between the clusters of seeds 0 and 1: 0.987 | 0 and 2: 0.923
figure: ch03-tsne-seeds.png
```

```python hide-code
print(tab_seed.to_string(index=False))
print("ARI between the clusters of seeds 0 and 1:", round(adjusted_rand_score(res[0][1], res[1][1]), 3), "| 0 and 2:", round(adjusted_rand_score(res[0][1], res[2][1]), 3))
```
<!--output-->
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

```python hide
sub = np.random.default_rng(3).choice(len(Z), 1000, replace=False)
Eu = umap.UMAP(n_neighbors=15, random_state=0).fit_transform(Z[sub])
lab_u = KMeans(4, n_init=10, random_state=0).fit_predict(Eu)
lab_z = KMeans(4, n_init=10, random_state=0).fit_predict(Z[sub])
print("trustworthiness of UMAP on 1,000 customers:", round(trustworthiness(Z[sub], Eu, n_neighbors=10), 3))
print("ARI with the truth, k-means on the 7 features:", round(adjusted_rand_score(c["true_segment"].to_numpy()[sub], lab_z), 3), "| k-means on the UMAP plane:", round(adjusted_rand_score(c["true_segment"].to_numpy()[sub], lab_u), 3))
islands = DBSCAN(eps=0.6, min_samples=10).fit_predict(Eu)
sub_c = c.iloc[sub].assign(island=islands)
rows = []
for g in sorted(set(islands)):
    d_ = sub_c[sub_c["island"] == g]
    rows.append({"island": "noise" if g == -1 else g, "customers": len(d_), "majority segment": int(d_["true_segment"].mode()[0]), "share of segment": round((d_["true_segment"] == d_["true_segment"].mode()[0]).mean(), 2),
                 "orders (mean)": round(d_["orders_12m"].mean(), 2), "90-day churn": round(d_["churn_90d"].mean(), 3)})
tab_islands = pd.DataFrame(rows); print(tab_islands.to_string(index=False))
fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.2))
colors = [BLUE, ORANGE, AQUA, VIOLET]; seg_names = ["occasional customers", "loyal customers", "bargain hunters", "big spenders"]
for k in range(4):
    m = c["true_segment"].to_numpy()[sub] == k
    ax[0].scatter(Eu[m, 0], Eu[m, 1], s=7, color=colors[k], alpha=0.8, label=seg_names[k])
ax[0].legend(frameon=False, fontsize=7, markerscale=1.5); ax[0].set_title("True segments (hidden)", fontsize=9)
sc = ax[1].scatter(Eu[:, 0], Eu[:, 1], s=7, c=c["churn_90d"].to_numpy()[sub], cmap="coolwarm", alpha=0.8); ax[1].set_title("90-day churn (not used)", fontsize=9)
for a in ax: a.set_xticks([]); a.set_yticks([]); a.grid(False)
plt.tight_layout(); save(fig, "ch03-umap-customers.png")
```
<!--output-->
```text
trustworthiness of UMAP on 1,000 customers: 0.967
ARI with the truth, k-means on the 7 features: 0.491 | k-means on the UMAP plane: 0.514
 island  customers  majority segment  share of segment  orders (mean)  90-day churn
      0        135                 0              0.83           0.00         0.378
      1        673                 1              0.42           4.23         0.064
      2        192                 2              1.00           4.20         0.193
figure: ch03-umap-customers.png
```

```python hide-code
print(tab_islands.to_string(index=False))
print("trustworthiness of UMAP on 1,000 customers:", round(trustworthiness(Z[sub], Eu, n_neighbors=10), 3))
print("ARI with the truth, k-means on the 7 features:", round(adjusted_rand_score(c["true_segment"].to_numpy()[sub], lab_z), 3), "| k-means on the UMAP plane:", round(adjusted_rand_score(c["true_segment"].to_numpy()[sub], lab_u), 3))
```
<!--output-->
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
