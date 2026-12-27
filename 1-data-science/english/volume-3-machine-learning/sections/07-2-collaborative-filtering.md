## 7.2 Collaborative filtering: neighborhood methods

Content-based filtering looks at the **products**. **Collaborative filtering** looks at **collective behavior**: it recommends to a customer what similar customers have bought, or products similar to those they have already bought, without ever needing to know what a product is. This section presents the most direct methods, known as **neighborhood** methods, which have no parameters to fit in the sense of chapter 2: everything comes down to the definition of similarity and the number of neighbors kept.

### 7.2.1 Collective intelligence

The idea fits in one sentence: *people who liked the same things in the past will probably like the same things in the future*. It comes in two symmetric versions.

- **Customer neighbors** (*user-user*): to recommend to customer $u$, we look for the $k$ customers whose history most resembles theirs, and we suggest what those customers bought and $u$ has not bought yet.
- **Product neighbors** (*item-item*): for each candidate product, we measure how much it resembles the products $u$ has already bought. Two products are alike if they are **bought by the same customers**.

In both cases, the resemblance is the cosine similarity of section 7.1.4, applied either to the rows of the matrix $R$ (the customers) or to its columns (the products).

### 7.2.2 Customer neighbors

**Implicit feedback.** For binary purchases, we take for each customer $u$ the set $N_k(u)$ of their $k$ nearest neighbors (in the cosine sense), then give each product $i$ the score
$$\hat s_{ui}=\sum_{v\in N_k(u)}\operatorname{sim}(u,v)\,R_{vi}.$$
A product ranks high if many neighbors bought it, and all the more so if those neighbors are very similar to $u$. We rank only the products that $u$ has not already bought.

**Explicit feedback.** With ratings, a difficulty appears: some customers always rate high, others always rate low. We correct this bias by **centering** the ratings on each customer's mean, $\bar r_u$, and we predict
$$\hat r_{ui}=\bar r_u+\frac{\sum_{v\in N(u)}\operatorname{sim}(u,v)\,(r_{vi}-\bar r_v)}{\sum_{v\in N(u)}|\operatorname{sim}(u,v)|}.$$
The predicted rating is the customer's mean plus the **weighted** average of how far the neighbors' ratings are from their own means.

**Worked by hand.** Four customers rated four products (A to D); we want to predict the rating of $u_1$ for product D.

| Customer | A | B | C | D | Mean $\bar r$ |
|---|:-:|:-:|:-:|:-:|:-:|
| $u_1$ (target) | 5 | 3 | 4 | ? | 4.00 |
| $u_2$ | 4 | 2 | 5 | 4 | 3.75 |
| $u_3$ | 2 | 5 | 1 | 2 | 2.50 |
| $u_4$ | 5 | 4 | 4 | 5 | 4.50 |

We measure similarity on the products rated by both customers (A, B, C), after centering. The centered vector of $u_1$ is $(1,-1,0)$, with norm $\sqrt2\approx1.414$. For $u_2$: $(0.25,-1.75,1.25)$, with norm $\approx2.165$, and the dot product with $u_1$ is $0.25+1.75=2$, hence $\operatorname{sim}(u_1,u_2)=\dfrac{2}{1.414\times2.165}\approx0.653$. In the same way, $\operatorname{sim}(u_1,u_3)\approx-0.717$ (opposite tastes) and $\operatorname{sim}(u_1,u_4)\approx0.816$.

Each of them rated product D; the gap between their rating and their mean is $+0.25$ for $u_2$, $-0.5$ for $u_3$ and $+0.5$ for $u_4$. The prediction is therefore
$$\hat r_{1D}=4+\frac{0.653\times0.25+(-0.717)\times(-0.5)+0.816\times0.5}{0.653+0.717+0.816}=4+\frac{0.930}{2.187}\approx4.43.$$

```python hide
ratings = np.array([[5, 3, 4, np.nan], [4, 2, 5, 4], [2, 5, 1, 2], [5, 4, 4, 5]])
means = np.nanmean(ratings, axis=1)
cent = ratings - means[:, None]
sims = []
for v in (1, 2, 3):
    a, b = cent[0, :3], cent[v, :3]
    sims.append(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
sims = np.array(sims)
gaps = cent[1:, 3]
pred = means[0] + (sims * gaps).sum() / np.abs(sims).sum()
print("means", means.round(3), "| similarities", sims.round(3), "| gaps", gaps, "| numerator", round((sims * gaps).sum(), 3), "| denominator", round(np.abs(sims).sum(), 3), "| prediction", round(pred, 3))
```
<!--output-->
```text
means [4.   3.75 2.5  4.5 ] | similarities [ 0.653 -0.717  0.816] | gaps [ 0.25 -0.5   0.5 ] | numerator 0.93 | denominator 2.187 | prediction 4.425
```

Notice the role of $u_3$: their tastes are opposite to those of $u_1$ (negative similarity) and they rated D poorly; the negative sign of the similarity turns this poor rating into an argument **in favor** of D. In practice, neighbors with a negative similarity are often dropped, because this inference ("they don't like what I like, so I will like what they hate") is fragile.

### 7.2.3 Product neighbors

The symmetric approach works on the **columns**. Let $I_u$ be the set of products bought by $u$. The score of a candidate product $j$ is the sum of its similarities to the products of $I_u$:
$$\hat s_{uj}=\sum_{i\in I_u}\operatorname{sim}(i,j).$$
We can keep, for each product $i$ of $I_u$, only its $k$ closest products (its **neighbors**); the other similarities are set to zero. In matrix form, writing $S$ for the matrix of similarities between products (with a zero diagonal), the whole calculation is a matrix product: $\hat S=R\,S$.

**Worked by hand.** Let us go back to the small table of 7.1.3 (5 customers, 6 products) and compute the similarities we need with $\cos(i,j)=n_{ij}/\sqrt{n_in_j}$. The numbers of buyers are $(4,3,3,4,2,1)$. Customer U1, who bought P1, P2 and P4, has three candidate products:

- **P3**: $\cos(\text{P3},\text{P1})=\dfrac{2}{\sqrt{12}}=0.577$, $\cos(\text{P3},\text{P2})=\dfrac{1}{\sqrt9}=0.333$, $\cos(\text{P3},\text{P4})=\dfrac{3}{\sqrt{12}}=0.866$. Score: $1.777$.
- **P5**: $\dfrac{1}{\sqrt8}=0.354$, $\dfrac{1}{\sqrt6}=0.408$, $\dfrac{2}{\sqrt8}=0.707$. Score: $1.469$.
- **P6**: $\dfrac{1}{\sqrt4}=0.5$, $\dfrac{1}{\sqrt3}=0.577$, $0$. Score: $1.077$.

The ranking is P3, P5, P6. Here it coincides with that of popularity; personalization only becomes visible on more varied histories, like those of the shop.

```python hide
def sim_items(M):
    n = M.sum(axis=0); co = M.T @ M
    S = co / np.sqrt(np.outer(n, n)); np.fill_diagonal(S, 0); return S
S5 = sim_items(M)
u1 = M[0]
sc = u1 @ S5
print("U1 scores (P3, P5, P6):", sc[[2, 4, 5]].round(3), "| detail P3:", S5[2, [0, 1, 3]].round(3), "| P5:", S5[4, [0, 1, 3]].round(3), "| P6:", S5[5, [0, 1, 3]].round(3))
```
<!--output-->
```text
U1 scores (P3, P5, P6): [1.777 1.469 1.077] | detail P3: [0.577 0.333 0.866] | P5: [0.354 0.408 0.707] | P6: [0.5   0.577 0.   ]
```

> 💡 **Why product neighbors are often preferred.** In a shop, the catalog (150 products) is much smaller and more **stable** than the customer base (3,000 customers, who change from one week to the next): the matrix of similarities between products is small and changes slowly, so it can be computed in advance. Moreover, a customer has only a few purchases, which makes the measure of their resemblance to other customers noisy, whereas the resemblance of two products rests on all the customers who bought them. Finally, the recommendations are easy to explain: "because you bought P1".

Here is this calculation on the shop's data. A single library function is enough for the similarity, and a matrix product for the scores:

```python hide
R_train = d["R_train"]
```

```python
from sklearn.metrics.pairwise import cosine_similarity

S = cosine_similarity(R_train.T)       # similarity between products (columns of R)
np.fill_diagonal(S, 0)
scores = R_train @ S                   # score of product j for customer u: sum of the similarities
```

```python hide
from sklearn.metrics.pairwise import cosine_similarity
S = cosine_similarity(R_train.T)
np.fill_diagonal(S, 0)
scores = np.asarray(R_train @ S)
print("same result as the function of the chapter:", np.allclose(scores, item_neighbor_scores(R_train, k=149, shrink=0)))
```
<!--output-->
```text
same result as the function of the chapter: True
```

### 7.2.4 Shrinkage and the choice of the neighborhood

A similarity computed on little data is unreliable. Imagine two pairs of products: pair $a$ has a cosine of 0.8 obtained on only $n_{ij}=2$ common customers; pair $b$ has a cosine of 0.6 obtained on 40 common customers. Which one should we believe? The second, rather, despite its lower value, because 0.8 on two customers may be a coincidence.

**Shrinkage** expresses this intuition: we multiply the similarity by a factor that tends to 0 when the number of co-purchases is small,
$$\operatorname{sim}'(i,j)=\operatorname{sim}(i,j)\times\frac{n_{ij}}{n_{ij}+\lambda},$$
where $\lambda>0$ is a caution parameter. With $\lambda=10$, pair $a$ becomes $0.8\times\frac{2}{12}\approx0.133$ and pair $b$ becomes $0.6\times\frac{40}{50}=0.48$: their order is **reversed**. It is the same principle as the regularization of chapter 2 (section 2.1): we pull the least reliable estimates towards zero.

Two settings remain: the **number of neighbors** $k$ (too small, we waste information; too large, we dilute the signal with neighbors that are not very similar) and the coefficient $\lambda$. These are hyperparameters: we choose them on the **validation set**, never on the test set (chapter 1, sections 1.1 and 1.5).

```python hide
k_item = [5, 10, 20, 50, 149]
shr = [0, 10, 50]
k_user = [10, 30, 100, 300, 500, 1000]
Rt, Rv = d["R_train"], d["val"]
rows = []
for sh in shr:
    for k in k_item:
        m = summary(evaluate(item_neighbor_scores(Rt, k, sh), Rt, Rv, d["users"]))
        rows.append({"method": "products", "k": k, "shrinkage": sh, "recall@10": m.recall, "NDCG@10": m.ndcg})
for k in k_user:
    m = summary(evaluate(user_neighbor_scores(Rt, k), Rt, Rv, d["users"]))
    rows.append({"method": "customers", "k": k, "shrinkage": 0, "recall@10": m.recall, "NDCG@10": m.ndcg})
neighbor_grid = pd.DataFrame(rows)
ref_pop = summary(evaluate(popularity_scores(Rt), Rt, Rv, d["users"]))
best_item = neighbor_grid[neighbor_grid["method"] == "products"].sort_values("NDCG@10", ascending=False).iloc[0]
best_user = neighbor_grid[neighbor_grid["method"] == "customers"].sort_values("NDCG@10", ascending=False).iloc[0]
choice = {"item": (int(best_item["k"]), int(best_item["shrinkage"])), "user": int(best_user["k"])}
co = (Rt.T @ Rt).toarray(); iu = np.triu_indices(150, 1)
print("co-purchases per pair of products: median", int(np.median(co[iu])), ", minimum", int(co[iu].min()), ", share of pairs with fewer than 10 co-purchases", round((co[iu] < 10).mean(), 3))
print("popularity: recall", round(ref_pop.recall, 4), "NDCG", round(ref_pop.ndcg, 4))
print(neighbor_grid.round(4).to_string(index=False))
print("best:", choice, "| NDCG item", round(best_item["NDCG@10"], 4), "user", round(best_user["NDCG@10"], 4))
```
<!--output-->
```text
co-purchases per pair of products: median 3 , minimum 0 , share of pairs with fewer than 10 co-purchases 0.845
popularity: recall 0.2409 NDCG 0.1431
   method    k  shrinkage  recall@10  NDCG@10
 products    5          0     0.2204   0.1406
 products   10          0     0.2401   0.1526
 products   20          0     0.2498   0.1557
 products   50          0     0.2554   0.1564
 products  149          0     0.2583   0.1584
 products    5         10     0.2357   0.1483
 products   10         10     0.2456   0.1531
 products   20         10     0.2514   0.1559
 products   50         10     0.2515   0.1560
 products  149         10     0.2563   0.1578
 products    5         50     0.2343   0.1466
 products   10         50     0.2426   0.1516
 products   20         50     0.2525   0.1559
 products   50         50     0.2521   0.1557
 products  149         50     0.2538   0.1563
customers   10          0     0.1651   0.0990
customers   30          0     0.2147   0.1337
customers  100          0     0.2589   0.1587
customers  300          0     0.2715   0.1646
customers  500          0     0.2654   0.1614
customers 1000          0     0.2604   0.1567
best: {'item': (149, 0), 'user': 300} | NDCG item 0.1584 user 0.1646
```

```python hide
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.8), sharey=True)
for sh, col in zip(shr, (BLUE, ORANGE, AQUA)):
    g = neighbor_grid[(neighbor_grid["method"] == "products") & (neighbor_grid["shrinkage"] == sh)]
    ax[0].plot(g["k"], g["NDCG@10"], "o-", color=col, label=f"shrinkage {sh}")
g = neighbor_grid[neighbor_grid["method"] == "customers"]
ax[1].plot(g["k"], g["NDCG@10"], "o-", color=VIOLET, label="customer neighbors")
for a in ax:
    a.axhline(ref_pop.ndcg, color=MUTED, ls="--", lw=1.2)
    a.set_xscale("log"); a.set_xlabel("number of neighbors k (log scale)")
    a.legend(frameon=False, loc="lower right", fontsize=9)
ax[0].text(40, ref_pop.ndcg - 0.0045, "popularity (baseline)", color=MUTED, fontsize=9)
ax[0].set_ylabel("NDCG@10 on the validation set"); ax[0].set_title("Product neighbors"); ax[1].set_title("Customer neighbors")
plt.tight_layout(); plt.savefig("figures/ch07-neighbor-tuning.png", dpi=200, bbox_inches="tight"); plt.close()
```

![NDCG@10 on the validation set by number of neighbors kept. Left, product neighbors for three values of the shrinkage; right, customer neighbors. The dashed line is popularity.](figures/ch07-neighbor-tuning.png)

### 7.2.5 First results and limitations

The figure and the grid teach us several things.

- **Popularity is beaten, but not by much.** It gets an NDCG@10 of 0.143 (recall@10 of 24.1%). Product neighbors, well tuned, reach 0.158 (recall of 25.8%) and customer neighbors 0.165 (recall of 27.1%).
- **Too narrow a neighborhood hurts.** With only 5 neighboring products, product neighbors drop to 0.141: **below popularity**. With 10 customer neighbors, we drop to 0.099. The best setting keeps all the products (149 neighbors) or 300 neighboring customers: with a catalog of 150 products, restricting the neighborhood throws information away.
- **Shrinkage helps when the neighborhood is narrow, not when it is wide.** With $k=5$ product neighbors, going from $\lambda=0$ to $\lambda=10$ takes the NDCG from 0.141 to 0.148; with all the neighbors, it no longer brings anything (0.158 in both cases). Pairs of products have indeed **few co-purchases** in the training set (a median of 3, and 84.5% of pairs have fewer than 10): each similarity is noisy, but the noise averages out when we add up the similarities to all the customer's products.
- **Beyond 300 customer neighbors, we dilute**: the NDCG falls back to 0.157 for 1,000 neighbors.
- **The gap between the two methods is small** (0.006 of NDCG): the validation set has 2,365 customers, which is not enough to say which one is better. We will wait for the confidence interval of 7.4.2.

> ⚠️ **Choose a hyperparameter on the validation set, then judge it on the test set.** The figures above are those of the **validation set**, used to choose $k$ and $\lambda$: they are slightly optimistic (we kept the best of several tries). The honest comparison of all the methods will come in 7.4.2, on the test set, with models retrained on the training **and** validation sets.

**The cost of the calculation.** Product neighbors need the matrix of similarities between products: for $m$ products, $m(m-1)/2$ pairs, that is, 11,175 here, an instant calculation. Customer neighbors need the similarities between customers: for $n$ customers, $n(n-1)/2$ pairs, that is, about 4.5 million here (3,000 customers). For a site with several million customers, this matrix no longer fits in memory: we turn to **approximate nearest neighbor** methods or, more often, to the factorization of section 7.3. The number of operations for a sparse matrix depends on the sum of the squares of the history sizes, $\sum_u d_u^2$ for product neighbors, where $d_u$ is the number of purchases of customer $u$: a very active customer weighs far more than an ordinary one.

**The limitations.** Neighborhood methods are simple, interpretable and hard to beat, but they do not **generalize**: two products are linked only if they have customers in common, so that a product that is rarely bought, or a customer with no history, is left without recommendations. They also follow popularity (heavily bought products have many neighbors): we will measure this bias in 7.4.4. Matrix factorization answers some of these limitations by summarizing each customer and each product with a few latent factors.

> ✅ **Key takeaways (7.2).**
> - Collaborative filtering recommends from **collective behavior**: customer neighbors (rows of $R$) or product neighbors (columns of $R$), with cosine similarity.
> - For binary purchases, $\hat s_{uj}=\sum_{i\in I_u}\operatorname{sim}(i,j)$; with ratings, we **center** by the customer's mean.
> - **Shrinkage** $n_{ij}/(n_{ij}+\lambda)$ protects against similarities computed on few co-purchases; $k$ and $\lambda$ are chosen on the **validation set**.
> - Product neighbors are more stable and easier to explain; neither approach recommends anything without co-purchases.

> 📒 **Practice.** Workbook, chapter 7: application 7.2 (neighbors written by hand, shrinkage), exercises 7.4 to 7.6.
