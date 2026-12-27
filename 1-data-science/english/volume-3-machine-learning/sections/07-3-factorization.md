## 7.3 Matrix factorization

Neighborhood methods link two products only if they have customers **in common**. Matrix factorization does better: it summarizes each customer and each product by a small number of **latent factors**, hidden quantities that we do not observe but learn from the purchases. Two products with no buyer in common can then have similar factors, and this is what makes it possible to generalize. This principle dominated recommender systems for a decade; it rests on the ideas of the singular value decomposition (Volume I, section 1.1.4) and of regularization (section 2.1).

### 7.3.1 The idea: latent factors

Let us associate with each customer $u$ a vector $p_u\in\mathbb R^k$ and with each product $i$ a vector $q_i\in\mathbb R^k$, with $k$ small (from a few units to a few dozen). The predicted **affinity** between the customer and the product is their dot product:
$$\hat r_{ui}=p_u^\top q_i=\sum_{f=1}^kp_{uf}\,q_{if}.$$
We can imagine that each coordinate $f$ is a "taste": product $i$ has more or less of this trait (value $q_{if}$), the customer is more or less sensitive to it (value $p_{uf}$), and the affinity adds up the matches between the two. Nothing requires us to name these tastes: we let them emerge.

In matrix notation, the matrix $R$ ($n$ customers $\times$ $m$ products) is approximated by a product of two smaller matrices, $R\approx P\,Q^\top$, where $P$ is $n\times k$ and $Q$ is $m\times k$.

```python hide
fig, ax = plt.subplots(figsize=(9.2, 3.1)); ax.axis("off"); ax.set_xlim(0, 10.4); ax.set_ylim(0, 3.1)
def box(x, y, w, h, text, col):
    ax.add_patch(plt.Rectangle((x, y), w, h, fc=col, ec="white", alpha=0.85, lw=1.5))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color="white", fontsize=11, fontweight="bold")
box(0.2, 0.3, 2.4, 2.4, "R\ncustomers ×\nproducts\n(almost empty)", BLUE)
ax.text(3.0, 1.5, "≈", fontsize=26, ha="center", va="center", color=style.INK2)
box(3.4, 0.3, 0.9, 2.4, "P\ncust.\n× k", ORANGE)
ax.text(4.65, 1.5, "×", fontsize=22, ha="center", va="center", color=style.INK2)
box(5.0, 1.8, 2.4, 0.9, "Qᵀ: k × products", AQUA)
ax.text(8.5, 1.5, "n×m cells\nversus k(n+m)\nlearned numbers", fontsize=10.5, ha="center", va="center", color=style.INK2)
plt.savefig("figures/ch07-factorization-diagram.png", dpi=200, bbox_inches="tight"); plt.close()
n, m = 3000, 150
print("cells of R:", n * m, "| parameters for k = 6:", 6 * (n + m), "| for k = 20:", 20 * (n + m))
```
<!--output-->
```text
cells of R: 450000 | parameters for k = 6: 18900 | for k = 20: 63000
```

![Matrix factorization: the large purchase matrix is approximated by the product of a matrix of customer factors (one row per customer) and a matrix of product factors (one column per product).](figures/ch07-factorization-diagram.png)

The saving is immediate: instead of the 450,000 cells of the matrix, we learn $k(n+m)$ numbers, that is, **18,900** for $k=6$. Above all, these numbers are **shared**: a product has the same vector $q_i$ whoever the customer is, learned from all its buyers.

### 7.3.2 The objective: regularized least squares

To learn $P$ and $Q$ from **explicit** feedback (ratings), we minimize the reconstruction error on the **observed** cells only, denoted $\Omega$, with a penalty that keeps the vectors from becoming enormous:
$$\min_{P,Q}\ \sum_{(u,i)\in\Omega}\bigl(r_{ui}-p_u^\top q_i\bigr)^2+\lambda\Bigl(\sum_u\|p_u\|^2+\sum_i\|q_i\|^2\Bigr).$$
The two terms play their familiar roles. The first measures the error on what we have seen. The second, the **Ridge regularization** of Volume II (section 1.5), prevents overfitting: without it, with enough factors, we would reproduce the known ratings exactly and predict nonsense everywhere else (we will see an example in 7.3.4).

> 💡 **Why we use only the observed cells.** In a matrix of ratings, an empty cell is not a zero: it is an unknown rating. Penalizing the gap to zero on these cells would force the model to predict ratings of zero. So the objective sums only over $\Omega$. For purchases (implicit feedback), empty cells have a different status, which section 7.3.5 deals with.

### 7.3.3 Two algorithms

The problem is not convex in $(P,Q)$ jointly (it is a product of two unknowns), but it is convex **in each of the two separately**. Two strategies follow.

**Stochastic gradient descent (SGD).** We go through the known ratings one by one. For the rating $r_{ui}$ with error $e_{ui}=r_{ui}-p_u^\top q_i$, we move the two vectors a little in the direction that reduces the error, with a learning rate $\gamma$:
$$p_u\leftarrow p_u+\gamma\,(e_{ui}\,q_i-\lambda\,p_u),\qquad q_i\leftarrow q_i+\gamma\,(e_{ui}\,p_u-\lambda\,q_i).$$
This is the gradient descent of Volume I (section 1.3.3), applied to one example at a time.

**Alternating least squares (ALS).** We **fix** $Q$: the objective becomes, for each customer $u$, a Ridge regression of their ratings on the vectors of the products they rated. Let $Q_u$ be the matrix whose rows are the $q_i$ of the products rated by $u$, and $r_u$ the vector of their ratings; setting the gradient to zero gives the **explicit** solution
$$p_u=\bigl(Q_u^\top Q_u+\lambda I\bigr)^{-1}Q_u^\top r_u.$$
Then we fix $P$ and solve in the same way for each product. We **alternate** until things settle. Each step can only lower the objective, so its value converges; the point we reach is in practice a local minimum (which depends on the starting point).

> 📐 **Why this formula.** For a given customer, the objective in $p_u$ is $\|r_u-Q_up_u\|^2+\lambda\|p_u\|^2$: exactly a Ridge regression, whose normal equations are $(Q_u^\top Q_u+\lambda I)p_u=Q_u^\top r_u$ (Volume II, section 1.5.1). The $n$ problems (one per customer) are **independent**: they can be solved in parallel, which is the strength of ALS for large catalogs.

### 7.3.4 One iteration by hand

Take four customers, four products, eleven known ratings and five empty cells (the symbol "?").

| | P1 | P2 | P3 | P4 |
|---|:-:|:-:|:-:|:-:|
| Customer 1 | 5 | 3 | ? | 1 |
| Customer 2 | 4 | ? | ? | 1 |
| Customer 3 | 1 | 1 | ? | 5 |
| Customer 4 | ? | 1 | 5 | 4 |

With a single factor ($k=1$), each customer and each product is a single number, and the ALS formula becomes a division. Take $\lambda=1$ and initialize all the product factors at $q=(1,1,1,1)$.

**Step 1: the customers.** For customer 1, who rated P1, P2 and P4 (ratings $5,3,1$):
$$p_1=\frac{5\times1+3\times1+1\times1}{(1^2+1^2+1^2)+1}=\frac{9}{4}=2.25.$$
In the same way, $p_2=\dfrac{4+1}{2+1}=1.667$, $p_3=\dfrac{1+1+5}{3+1}=1.75$ and $p_4=\dfrac{1+5+4}{3+1}=2.5$. The $+1$ term in the denominator is the regularization: it pulls each factor towards zero.

**Step 2: the products.** We now fix $p=(2.25;\ 1.667;\ 1.75;\ 2.5)$. For product P1, rated by customers 1, 2 and 3 (ratings $5,4,1$):
$$q_1=\frac{5\times2.25+4\times1.667+1\times1.75}{2.25^2+1.667^2+1.75^2+1}=\frac{19.67}{11.90}\approx1.652.$$
Likewise we find $q_2\approx0.715$, $q_3\approx1.724$ (a single rating, that of customer 4) and $q_4\approx1.249$.

**The objective goes down.** After step 1, the sum of squared errors on the known ratings, plus the penalty, is **59.17**; after step 2, **47.93**. A second pass over the customers gives $p\approx(2.01;\ 1.49;\ 1.48;\ 2.37)$ and an objective of **46.91**. After a hundred or so alternations, it settles at **45.66**.

```python hide
R4 = np.array([[5, 3, np.nan, 1], [4, np.nan, np.nan, 1], [1, 1, np.nan, 5], [np.nan, 1, 5, 4]])
obs4 = ~np.isnan(R4); lam4 = 1.0
step_p = lambda q: np.array([R4[i, obs4[i]] @ q[obs4[i]] / (q[obs4[i]] @ q[obs4[i]] + lam4) for i in range(4)])
step_q = lambda p: np.array([R4[obs4[:, j], j] @ p[obs4[:, j]] / (p[obs4[:, j]] @ p[obs4[:, j]] + lam4) for j in range(4)])
def objective(p, q):
    e = np.where(obs4, R4 - np.outer(p, q), 0)
    return (e ** 2).sum() + lam4 * ((p ** 2).sum() + (q ** 2).sum())
q4 = np.ones(4)
p4 = step_p(q4); o1 = objective(p4, q4)
q4 = step_q(p4); o2 = objective(p4, q4)
p4 = step_p(q4); o3 = objective(p4, q4)
print("p after step 1:", step_p(np.ones(4)).round(3), "| objective", round(o1, 2))
print("q after step 2:", step_q(step_p(np.ones(4))).round(3), "| objective", round(o2, 2))
print("p after the 2nd pass:", p4.round(3), "| objective", round(o3, 2))
for _ in range(100):
    q4 = step_q(p4); p4 = step_p(q4)
print("objective after 100 alternations:", round(objective(p4, q4), 2), "| factors", p4.round(2), q4.round(2))
print("predictions for the empty cells (customer 1 P3, customer 2 P2, customer 2 P3, customer 3 P3, customer 4 P1):", np.outer(p4, q4)[~obs4].round(2))

def als_k(k, lam, it=200, seed=0):
    rng = np.random.default_rng(seed); P = rng.standard_normal((4, k)) * 0.5; Q = rng.standard_normal((4, k)) * 0.5
    for _ in range(it):
        for i in range(4):
            Qi = Q[obs4[i]]; P[i] = np.linalg.solve(Qi.T @ Qi + lam * np.eye(k), Qi.T @ R4[i, obs4[i]])
        for j in range(4):
            Pj = P[obs4[:, j]]; Q[j] = np.linalg.solve(Pj.T @ Pj + lam * np.eye(k), Pj.T @ R4[obs4[:, j], j])
    e = np.where(obs4, R4 - P @ Q.T, 0)
    return np.sqrt((e ** 2).sum() / obs4.sum()), (P @ Q.T)[~obs4]
for k in (1, 2):
    rm, pr = als_k(k, 0.1)
    print(f"k = {k}, lambda = 0.1: root mean squared error on the known ratings", round(rm, 3), "| predictions for the empty cells", pr.round(2))
```
<!--output-->
```text
p after step 1: [2.25  1.667 1.75  2.5  ] | objective 59.17
q after step 2: [1.652 0.715 1.724 1.249] | objective 47.93
p after the 2nd pass: [2.009 1.486 1.484 2.371] | objective 46.91
objective after 100 alternations: 45.66 | factors [1.74 1.3  1.26 2.15] [2.08 0.84 1.91 1.5 ]
predictions for the empty cells (customer 1 P3, customer 2 P2, customer 2 P3, customer 3 P3, customer 4 P1): [3.32 1.09 2.47 2.41 4.47]
k = 1, lambda = 0.1: root mean squared error on the known ratings 1.415 | predictions for the empty cells [4.1  1.25 3.09 2.87 4.99]
k = 2, lambda = 0.1: root mean squared error on the known ratings 0.063 | predictions for the empty cells [1.45 2.35 1.39 5.87 1.15]
```

A single factor is not enough to represent this table (two groups of customers with opposite tastes: customers 1 and 2 rate P4 low, customers 3 and 4 rate it high); what happens with two factors and almost no regularization ($\lambda=0.1$)? The error on the known ratings falls to **0.06**, against 1.42 with a single factor: the model has **copied** the eleven ratings. But one of its predictions for the empty cells is absurd: it predicts **5.87** for customer 3 and product P3, a rating above the maximum possible of 5. This is overfitting in miniature: eleven observations for sixteen parameters. Regularizing (and validating!) is not optional.

### 7.3.5 Implicit feedback: giving the empty cells a low weight

For purchases, the situation is different: the matrix contains only 1s (purchases) and empty cells. If we sum only over the observed purchases, the model learns to predict 1 everywhere and learns nothing. If we treat all the empty cells as 0s with the same weight as the purchases, we teach the model that products not bought are rejected, which is false (7.1.2). The solution of **Hu, Koren and Volinsky** (2008) is a compromise: we keep **all** the cells, but weight each one by the **confidence** we have in the observation.

For each pair $(u,i)$, let $x_{ui}=1$ if the customer bought the product and $0$ otherwise, and give it the confidence
$$c_{ui}=1+\alpha\,R_{ui}.$$
An empty cell has the minimum confidence, 1; a purchase has confidence $1+\alpha$, with $\alpha$ of the order of a few units. The objective becomes
$$\min_{P,Q}\ \sum_{u,i}c_{ui}\bigl(x_{ui}-p_u^\top q_i\bigr)^2+\lambda\Bigl(\sum_u\|p_u\|^2+\sum_i\|q_i\|^2\Bigr),$$
with, for a customer, the ALS solution $p_u=\bigl(Q^\top C_uQ+\lambda I\bigr)^{-1}Q^\top C_ux_u$, where $C_u$ is the diagonal matrix of the confidences of $u$. The calculation looks heavy (it involves all the products), but a trick makes it fast: $Q^\top C_uQ=Q^\top Q+\alpha\,Q_u^\top Q_u$, where $Q^\top Q$ is computed once for all customers and $Q_u$ contains only the products **bought** by $u$.

**Worked by hand.** A single factor ($k=1$), three products whose factors are $q=(1;\ 0.5;\ 2)$, a customer who bought P1 and P3, $\alpha=4$ (confidence 5 on the purchases) and $\lambda=1$. The numerator is $\sum c\,x\,q=5\times1+5\times2=15$; the denominator is $\sum c\,q^2+\lambda=5\times1+1\times0.25+5\times4+1=26.25$. So $p_u=15/26.25\approx0.571$: the empty cells do weigh in the denominator, but only lightly.

```python hide
qq = np.array([1.0, 0.5, 2.0]); c = np.array([5.0, 1.0, 5.0]); x = np.array([1.0, 0.0, 1.0])
print("numerator", (c * x * qq).sum(), "| denominator", (c * qq ** 2).sum() + 1, "| p_u =", round((c * x * qq).sum() / ((c * qq ** 2).sum() + 1), 4))
```
<!--output-->
```text
numerator 15.0 | denominator 26.25 | p_u = 0.5714
```

### 7.3.6 Truncated SVD as a baseline

There is a simpler version, which serves as a **baseline**: the truncated singular value decomposition (Volume I, section 1.1.4) of the purchase matrix. The **Eckart-Young** theorem states that the best rank-$k$ approximation of $R$ in the least squares sense is obtained by keeping the $k$ largest singular values. It takes one line:

```python
from sklearn.decomposition import TruncatedSVD

svd = TruncatedSVD(n_components=4, random_state=0)
Z = svd.fit_transform(R_train)         # customer factors
scores = Z @ svd.components_           # reconstruction: score of each product for each customer
```

The difference from weighted ALS is instructive: SVD treats **all the empty cells as zeros with the same weight as the purchases**, and does not regularize. So it mostly approximates popularity, and starts to overfit as soon as $k$ grows.

### 7.3.7 Choosing $k$ and $\lambda$, and what the factors are worth

It remains to set the number of factors $k$, the regularization $\lambda$ and the confidence $\alpha$ (fixed at 8 here). As for the neighbors, the choice is made on the **validation set**.

```python hide
Rt, Rv = d["R_train"], d["val"]
k_als, lam_als = [2, 4, 6, 8, 12], [20, 50, 100, 150]
k_svd = [2, 4, 6, 10, 20]
rows = []
for lam in lam_als:
    for k in k_als:
        S_als = als_scores(Rt, k=k, lam=lam, alpha=8.0, n_iter=10, seed=0)
        m = summary(evaluate(S_als, Rt, Rv, d["users"]))
        rows.append({"method": "ALS", "k": k, "lambda": lam, "recall@10": m.recall, "NDCG@10": m.ndcg})
for k in k_svd:
    m = summary(evaluate(svd_scores(Rt, k=k), Rt, Rv, d["users"]))
    rows.append({"method": "SVD", "k": k, "lambda": 0, "recall@10": m.recall, "NDCG@10": m.ndcg})
fact_grid = pd.DataFrame(rows)
b_als = fact_grid[fact_grid["method"] == "ALS"].sort_values("NDCG@10", ascending=False).iloc[0]
b_svd = fact_grid[fact_grid["method"] == "SVD"].sort_values("NDCG@10", ascending=False).iloc[0]
choice["als"] = (int(b_als["k"]), int(b_als["lambda"])); choice["svd"] = int(b_svd["k"])
print(fact_grid.round(4).to_string(index=False))
print("best:", choice, "| ALS NDCG", round(b_als["NDCG@10"], 4), "recall", round(b_als["recall@10"], 4), "| SVD NDCG", round(b_svd["NDCG@10"], 4), "recall", round(b_svd["recall@10"], 4))
```
<!--output-->
```text
method  k  lambda  recall@10  NDCG@10
   ALS  2      20     0.2638   0.1532
   ALS  4      20     0.2555   0.1545
   ALS  6      20     0.2468   0.1497
   ALS  8      20     0.2365   0.1395
   ALS 12      20     0.2106   0.1253
   ALS  2      50     0.2643   0.1564
   ALS  4      50     0.2641   0.1597
   ALS  6      50     0.2577   0.1565
   ALS  8      50     0.2497   0.1495
   ALS 12      50     0.2403   0.1412
   ALS  2     100     0.2643   0.1570
   ALS  4     100     0.2713   0.1640
   ALS  6     100     0.2761   0.1681
   ALS  8     100     0.2755   0.1678
   ALS 12     100     0.2744   0.1681
   ALS  2     150     0.2407   0.1429
   ALS  4     150     0.2388   0.1423
   ALS  6     150     0.2410   0.1431
   ALS  8     150     0.2408   0.1430
   ALS 12     150     0.2412   0.1431
   SVD  2       0     0.2289   0.1355
   SVD  4       0     0.2367   0.1427
   SVD  6       0     0.2251   0.1330
   SVD 10       0     0.2026   0.1160
   SVD 20       0     0.1654   0.0898
best: {'item': (149, 0), 'user': 300, 'als': (6, 100), 'svd': 4} | ALS NDCG 0.1681 recall 0.2761 | SVD NDCG 0.1427 recall 0.2367
```

```python hide
fig, ax = plt.subplots(figsize=(6.6, 4.0))
for lam, col in zip(lam_als, (BLUE, ORANGE, AQUA, RED)):
    g = fact_grid[(fact_grid["method"] == "ALS") & (fact_grid["lambda"] == lam)]
    ax.plot(g["k"], g["NDCG@10"], "o-", color=col, label=f"ALS, λ = {lam}")
g = fact_grid[fact_grid["method"] == "SVD"]
ax.plot(g["k"], g["NDCG@10"], "s-", color=VIOLET, label="truncated SVD")
ax.axhline(ref_pop.ndcg, color=MUTED, ls="--", lw=1.2); ax.text(13.5, ref_pop.ndcg - 0.0055, "popularity (baseline)", color=MUTED, fontsize=9)
ax.set_xlabel("number of factors k"); ax.set_ylabel("NDCG@10 on the validation set"); ax.legend(frameon=False, fontsize=9, loc="upper right")
ax.set_title("Tuning the factorization methods")
plt.tight_layout(); plt.savefig("figures/ch07-factorization-tuning.png", dpi=200, bbox_inches="tight"); plt.close()
```

![NDCG@10 on the validation set by number of factors, for implicit ALS with four levels of regularization and for truncated SVD. The dashed line is popularity.](figures/ch07-factorization-tuning.png)

The table and the figure can be read in four points.

- **The best setting is $k=6$ factors and $\lambda=100$**: NDCG@10 of **0.168** (recall@10 of 27.6%), against 0.165 for the best customer neighbors, 0.158 for product neighbors and 0.143 for popularity. The gain over popularity is real, but modest: 2.5 points of NDCG.
- **More factors call for more regularization.** With $\lambda=20$, the NDCG reaches 0.154 for $k=4$, then falls to 0.125 for $k=12$: this is overfitting. With $\lambda=100$, it stays stable at 0.168 from $k=6$ to $k=12$: in practice, the penalty holds the effective complexity of the model steady, whatever $k$ is.
- **Too much regularization crushes everything.** With $\lambda=150$, the NDCG is 0.142 or 0.143 for **all** values of $k$: that of popularity. The personalization factors are shrunk to almost nothing, and only the "popular product" direction remains. The best setting therefore lies **near a cliff**, a reminder that we must explore a grid wide enough to see the other side of the optimum (the scale of $\lambda$ also depends on $\alpha$ and on the size of the data).
- **Truncated SVD does no better than popularity.** Its best NDCG (0.143, with $k=4$) is that of popularity, then it falls to 0.090 for $k=20$: with neither weighting nor regularization, it mostly learns noise.

What are the factors themselves worth? Let us project the product vectors learned by the best model onto their two principal directions (the PCA of Volume II, section 3.1).

```python hide
from sklearn.decomposition import PCA
k_b, lam_b = choice["als"]
U_b, V_b = implicit_als(Rt, k=k_b, lam=lam_b, alpha=8.0, n_iter=10, seed=0)
Z2 = PCA(n_components=2, random_state=0).fit_transform(V_b)
fig, ax = plt.subplots(figsize=(6.0, 4.6))
for cat, col in zip("ABCD", (BLUE, ORANGE, AQUA, VIOLET)):
    mask = (prod["category"] == cat).to_numpy()
    ax.scatter(Z2[mask, 0], Z2[mask, 1], s=34, color=col, alpha=0.85, label=f"category {cat}")
ax.set_xlabel("first principal direction"); ax.set_ylabel("second principal direction")
ax.set_title("The 150 products in the factor space"); ax.legend(frameon=False, fontsize=9)
plt.tight_layout(); plt.savefig("figures/ch07-latent-space.png", dpi=200, bbox_inches="tight"); plt.close()
cent = np.array([Z2[(prod["category"] == c).to_numpy()].mean(axis=0) for c in "ABCD"])
spread_within = np.mean([np.linalg.norm(Z2[(prod["category"] == c).to_numpy()] - cent[i], axis=1).mean() for i, c in enumerate("ABCD")])
spread_between = np.mean([np.linalg.norm(cent[i] - cent[j]) for i in range(4) for j in range(i + 1, 4)])
print("mean spread within a category:", round(spread_within, 3), "| mean distance between centers:", round(spread_between, 3))
Vn = V_b / np.linalg.norm(V_b, axis=1, keepdims=True); simv = Vn @ Vn.T; np.fill_diagonal(simv, -1)
cat_arr = prod["category"].to_numpy()
same_cat = np.mean([(cat_arr[np.argsort(-simv[i])[:5]] == cat_arr[i]).mean() for i in range(150)])
chance_cat = float(((prod["category"].value_counts() / 150) ** 2).sum())
print("share of the 5 nearest neighbors (full dimension) from the same category:", round(same_cat, 3), "| by chance:", round(chance_cat, 3))
```
<!--output-->
```text
mean spread within a category: 0.403 | mean distance between centers: 0.452
share of the 5 nearest neighbors (full dimension) from the same category: 0.86 | by chance: 0.258
```

![The 150 products projected onto the first two directions of the factor space learned by ALS, colored by category. The model did not know the categories: they partly group together.](figures/ch07-latent-space.png)

The projection shows some structure: the products of category C gather at the top, those of category A at the bottom left, those of category B on the right, while category D is more scattered. Yet the groups **overlap**: the mean spread within a category (0.40) is close to the mean distance between the centers of two categories (0.45). But projecting onto two dimensions **flattens** the information: in the full space of the six factors, **86%** of a product's five nearest neighbors (in the sense of the cosine of their factors) belong to its category, against about 26% if the neighbors were drawn at random. The factors are therefore not categories: they capture tastes that largely, but not exactly, match the way the catalog is organized. (The data were made with six latent factors, partly shared by the products of a same category; the model recovers this trace without knowing either the categories or this truth.)

> ⚠️ **Do not read too much into the axes.** Latent factors are defined only **up to a rotation**: if we replace $P$ by $PA$ and $Q$ by $QA^{-\top}$ for an invertible matrix $A$, the product $PQ^\top$ is unchanged (and so is the penalty, for an orthogonal rotation). A direction of the factor space therefore has no meaning of its own; only the **distances** and the **dot products** count. Naming an axis "a taste for the traditional" is a story we tell ourselves, not a result.

> ✅ **Key takeaways (7.3).**
> - Factorization approximates $R\approx PQ^\top$: each customer and each product gets a vector of $k$ **latent factors**, and the affinity is their dot product. It **generalizes** to products with no buyers in common.
> - We minimize a **regularized** (Ridge) reconstruction error by **SGD** or by **alternating least squares** (each step is a Ridge regression).
> - For purchases, we weight by **confidence**: empty cells get a low weight, purchases a weight of $1+\alpha$.
> - Truncated SVD is a simple baseline, which treats the empty cells as zeros.
> - $k$ and $\lambda$ are tuned on the validation set; too many factors without regularization = overfitting.

> 📒 **Practice.** Workbook, chapter 7: applications 7.3 (implicit ALS written by hand) and 7.4 (factorization of the explicit ratings by SGD), exercises 7.7 to 7.9.
