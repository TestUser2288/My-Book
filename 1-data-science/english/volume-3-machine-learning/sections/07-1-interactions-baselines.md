## 7.1 Interaction data and simple baselines

Before trying to do anything "tailor-made", we need to understand what a shop's data contain, and to give ourselves **baselines**: methods so simple that any sophisticated model will have to beat them to justify its existence. This section sets out the vocabulary, the matrix on which the whole chapter rests, and two first methods: popularity and content-based filtering.

### 7.1.1 What we recommend, and to whom

We call **users** the customers to whom we recommend, and **items** the things we recommend: here, products. A recommender system can pursue two different tasks, which are often confused.

- **Predicting a rating**: "what rating would this customer give this product?". This is a regression problem on a quantity observed from time to time.
- **Ranking**: "which ten products should we display first for this customer?". What matters is not the exact value of a score, but the **order**: a product placed tenth and another placed first do not bring in the same thing.

The second task is the owner's. A rating of 3.9 instead of 4.1 does not matter at all if the two products are ranked correctly relative to each other, whereas a list that leaves out the product the customer would have bought is a failure. The chapter is therefore organized around **ranking**; rating prediction appears only in a few small examples, and on the shop's data in the workbook.

The business goal is never a score: it is a higher conversion rate, a larger order, or the **discovery** of products that the customer would not have found alone. We will see in 7.4 that these goals are not all measured by the same metric.

### 7.1.2 Explicit and implicit feedback

The signals available to us are of two kinds.

- **Explicit** feedback is an expressed opinion: a rating from 1 to 5, a "like". It is precious, but rare: in the shop's data, only one purchase in four comes with a rating.
- **Implicit** feedback is a behavior: a purchase, a click, a page view. It is plentiful, but ambiguous: buying a product does not prove that you liked it (perhaps it was a gift), and not buying it does not prove that you would not like it.

> ⚠️ **Absence is not a "no".** In the purchase matrix, an empty cell means "the customer has not bought this product", which mixes three situations: they have never seen it, they have seen it and do not want it, or they will buy it tomorrow. Treating empty cells as refusals is the most common mistake. It has two consequences that we will meet again: in 7.3, we give the empty cells a **low weight** rather than the same weight as the purchases; in 7.4, we keep in mind that a recommended product the customer did not buy **is not necessarily a mistake**: evaluating on hidden purchases underestimates the real value of a good ranking.

In the shop's data, the `purchases` column counts the units bought: **about one purchase in three** (33%) involves more than one unit. We will ignore this from now on (a customer "has bought" or "has not bought" the product), which amounts to using a binary signal; the end of application 7.3 of the workbook suggests using the quantity as a measure of confidence.

### 7.1.3 The interaction matrix

Let $R$ be the matrix whose row $u$ corresponds to customer $u$, whose column $i$ corresponds to product $i$, and whose entry is $R_{ui}=1$ if the customer bought the product, $0$ otherwise. Here is a tiny example, which we will keep for all the calculations by hand of this section: 5 customers and 6 products.

| Customer | P1 | P2 | P3 | P4 | P5 | P6 |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| U1 | 1 | 1 | 0 | 1 | 0 | 0 |
| U2 | 1 | 0 | 1 | 1 | 0 | 0 |
| U3 | 0 | 1 | 1 | 1 | 1 | 0 |
| U4 | 1 | 1 | 0 | 0 | 0 | 1 |
| U5 | 1 | 0 | 1 | 1 | 1 | 0 |

Read the matrix by rows (what each customer bought) or by columns (who bought each product). Customer U1 bought P1, P2 and P4. Product P4 was bought by U1, U2, U3 and U5. Here more than half of the cells are filled (17 out of 30); in real life, this is almost never the case.

```python hide
M = np.array([[1, 1, 0, 1, 0, 0], [1, 0, 1, 1, 0, 0], [0, 1, 1, 1, 1, 0], [1, 1, 0, 0, 0, 1], [1, 0, 1, 1, 1, 0]], float)
print("purchases per product:", M.sum(axis=0).astype(int).tolist(), "| purchases per customer:", M.sum(axis=1).astype(int).tolist(), "| density:", M.mean())
```
<!--output-->
```text
purchases per product: [4, 3, 3, 4, 2, 1] | purchases per customer: [3, 3, 4, 3, 4] | density: 0.5666666666666667
```

On the shop's data, the same matrix has 3,000 rows and 150 columns. We never store it as a large table full of zeros, but in **sparse format**: we keep only the positions of the filled cells. The purchase file happens to be a "one row per purchase" table, which we convert like this:

```python
from scipy.sparse import csr_matrix

R = csr_matrix((np.ones(len(inter)), (inter.customer_id - 1, inter.product_id - 1)), shape=(3000, 150))
print(R.shape, R.nnz)   # number of filled cells
```
<!--output-->
```text
(3000, 150) 27687
```

Two regularities stand out immediately when we look at the margins of the matrix.

```python hide
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.8))
ranked = np.sort(n_per_product)[::-1]
ax[0].bar(range(1, 151), ranked, color=BLUE, width=1.0)
ax[0].set_xlabel("products, from most to least bought"); ax[0].set_ylabel("number of customers who bought it")
ax[0].set_title("A few products crush the others")
ax[1].hist(n_per_customer[n_per_customer > 0], bins=np.arange(0.5, 44.5, 1), color=ORANGE)
ax[1].set_xlabel("number of products bought per customer"); ax[1].set_ylabel("number of customers")
ax[1].set_title("Most customers have bought little")
plt.tight_layout(); plt.savefig("figures/ch07-long-tail.png", dpi=200, bbox_inches="tight"); plt.close()
share10 = np.sort(n_per_product)[::-1][:10].sum() / R.nnz
print("share of the 10 most bought products:", round(share10, 3), "| most bought:", int(n_per_product.max()), "| least bought:", int(n_per_product.min()))
print("purchases per customer (active customers): median", np.median(n_per_customer[n_per_customer > 0]), ", mean", round(n_per_customer[n_per_customer > 0].mean(), 2), ", max", int(n_per_customer.max()))
print("products with fewer than 50 buyers:", int((n_per_product < 50).sum()))
```
<!--output-->
```text
share of the 10 most bought products: 0.211 | most bought: 1020 | least bought: 20
purchases per customer (active customers): median 8.0 , mean 9.29 , max 43
products with fewer than 50 buyers: 12
```

![Left: number of customers who bought each product, from most to least bought (the most bought was purchased by more than a thousand customers, the least bought by about twenty). Right: number of distinct products bought per customer.](figures/ch07-long-tail.png)

The most bought product was purchased by **1,020** customers, the least bought by **20**: a ratio of more than fifty between the two. The top ten products alone account for **21%** of purchases. On the customer side, the median is **8** products bought, with a long tail (**43** at most). This asymmetry is typical: we speak of a **long tail**. It has two consequences: a customer offers little history from which to learn their tastes, and a product that is rarely bought offers little data for recommending it wisely.

### 7.1.4 Cosine similarity

Almost all the methods of this section and the next rest on the same question: **how alike are two vectors?** Two customers are close if they bought the same products; two products are close if they were bought by the same customers. We need a measure.

The **cosine similarity** between two vectors $a$ and $b$ is the cosine of the angle between them:
$$\cos(a,b)=\frac{a\cdot b}{\|a\|\,\|b\|}=\frac{\sum_k a_kb_k}{\sqrt{\sum_k a_k^2}\ \sqrt{\sum_k b_k^2}}.$$
It equals 1 if the two vectors point in the same direction, 0 if they are orthogonal. For purchase vectors (0s and 1s), the calculation gets simpler: if $n_i$ and $n_j$ are the numbers of customers who bought products $i$ and $j$, and $n_{ij}$ the number of those who bought **both**,
$$\cos(i,j)=\frac{n_{ij}}{\sqrt{n_i\,n_j}}.$$

> 📐 **Why this formula.** The dot product of two binary vectors counts the positions where both equal 1, that is, $n_{ij}$. The squared norm of a binary vector is its number of 1s, that is, $n_i$. The numerator measures the purchases in common; the denominator, $\sqrt{n_in_j}$, is the geometric mean of the sizes: it **normalizes**, so that a best-selling product is not automatically "close to everything".

**Worked by hand.** Let us go back to the small table. Products P3 and P5 were bought by $n_3=3$ customers (U2, U3, U5) and $n_5=2$ customers (U3, U5) respectively, with $n_{35}=2$ in common. So
$$\cos(\text{P3},\text{P5})=\frac{2}{\sqrt{3\times2}}=\frac{2}{\sqrt6}\approx0.816.$$
Conversely, P5 and P6 have no buyer in common: $n_{56}=0$ and the similarity is 0.

```python hide
def cos_bin(M, i, j):
    return M[:, i] @ M[:, j] / np.sqrt(M[:, i].sum() * M[:, j].sum())
print("cos(P3,P5) =", round(cos_bin(M, 2, 4), 4), "| cos(P5,P6) =", round(cos_bin(M, 4, 5), 4), "| cos(P1,P4) =", round(cos_bin(M, 0, 3), 4), "| cos(P1,P2) =", round(cos_bin(M, 0, 1), 4))
```
<!--output-->
```text
cos(P3,P5) = 0.8165 | cos(P5,P6) = 0.0 | cos(P1,P4) = 0.75 | cos(P1,P2) = 0.5774
```

> 💡 **Cosine, Jaccard, correlation.** You will also come across the **Jaccard** index $n_{ij}/(n_i+n_j-n_{ij})$, which gives the share of common buyers among all the buyers, and the Pearson **correlation**, which centers the vectors. For sparse binary data, cosine is the usual choice: it ignores shared zeros (a customer who bought neither of two products does not make them "alike"), which correlation does not.

### 7.1.5 The baseline: popularity

The simplest method is to recommend to everyone **the most bought products**, removing for each customer those they already have. It is not personalized (two customers who bought the same things receive the same list) and needs no learning: a simple count.

**Worked by hand.** In the small table, the numbers of buyers are $(4,3,3,4,2,1)$ for P1 to P6. Customer U1 bought P1, P2 and P4; that leaves P3 (3 buyers), P5 (2) and P6 (1). So popularity recommends P3, then P5, then P6, in that order.

Why call it a baseline? Because, in almost every catalog, the best-selling products sell well **for a reason**: many people like them. A model that cannot do better than showing these products has learned nothing personal about the customer.

Let us measure it on the shop's data, with the evaluation method described above: we recommend **10 products** to each evaluated customer, and we look at what share of their hidden purchases (validation set) is among those 10. This share is called **recall@10**. As a point of comparison, we also give the results of a list **drawn at random**.

```python hide-code
Rt, Rv = d["R_train"], d["val"]
refs = {}
for name, S in (("random", random_scores(Rt)), ("popularity", popularity_scores(Rt)), ("content", content_scores(Rt, prod))):
    refs[name] = summary(evaluate(S, Rt, Rv, d["users"]))
tab_refs = pd.DataFrame(refs).T.rename(columns={"precision": "precision@10", "recall": "recall@10", "ap": "MAP@10", "ndcg": "NDCG@10", "hit": "at least one hit"})
print(tab_refs.round(3).to_string())
```
<!--output-->
```text
            precision@10  recall@10  MAP@10  NDCG@10  at least one hit
random             0.012      0.071   0.024    0.040             0.119
popularity         0.039      0.241   0.094    0.143             0.352
content            0.020      0.112   0.033    0.059             0.184
```

A list drawn at random finds **7.1%** of the hidden purchases in its ten products; popularity finds **24.1%** of them, **more than three times as many**. In other words, on this catalog, a large part of the useful information fits in a simple count. Whatever personalization can bring comes on top of this foundation.

### 7.1.6 Content-based filtering

**Content-based filtering** recommends to a customer products that **resemble those they have already bought**, relying on the characteristics of the products (category, price, description…) and not on the behavior of other customers.

It is built in three steps. We describe each product by a feature vector; we summarize each customer by a **profile**, the mean of the vectors of their products; we rank the products by their similarity (cosine) to this profile.

**Worked by hand, with a warning.** Let us describe four products by a vector (category A, category B, price), with the price in tens of dollars: P1 $=(1,0,2)$, P2 $=(1,0,3)$ and two candidates, P3 $=(0,1,2.5)$ and P4 $=(1,0,2.5)$. A customer bought P1 and P2; their profile is the mean, $(1,0,2.5)$. Candidate P4 (same category, same average price) has a cosine of 1, which is reassuring. But candidate P3, from **another category**, gets
$$\cos=\frac{0\times1+1\times0+2.5\times2.5}{\sqrt{1+6.25}\ \sqrt{1+6.25}}=\frac{6.25}{7.25}\approx0.862.$$
This is almost as high as for the good candidate: the price, which is not on the same scale as the category dummies, **dominates the calculation**.

> ⚠️ **Scales matter.** Cosine (like any distance) is sensitive to the scale of the variables. Before comparing products, we must **put the features on the same scale**: here, center and standardize the logarithm of the price. This is the same idea as the standardization of chapter 4 (section 4.1) and of PCA (Volume II, section 3.1).

```python hide
a = np.array([[1, 0, 2.0], [1, 0, 3.0]]); profile = a.mean(axis=0)
c = lambda x, y: x @ y / (np.linalg.norm(x) * np.linalg.norm(y))
print("profile", profile, "| cos P4 =", round(c(profile, np.array([1, 0, 2.5])), 3), "| cos P3 =", round(c(profile, np.array([0, 1, 2.5])), 3), "| cos P5(0,1,0.5) =", round(c(profile, np.array([0, 1, 0.5])), 3))
```
<!--output-->
```text
profile [1.  0.  2.5] | cos P4 = 1.0 | cos P3 = 0.862 | cos P5(0,1,0.5) = 0.415
```

On the shop's data, the available features are poor: one category out of four, and a price. The result, a recall@10 of **11.2%**, lies between chance (7.1%) and popularity (24.1%): content brings a signal, but far less than collective behavior does. Content-based filtering is not useless, though. It works **without any history from other customers**, which makes it the method of choice for a **brand-new product** (section 7.4.5), and its recommendations are easy to explain ("because you bought a product from the same category").

> ✅ **Key takeaways (7.1).**
> - Recommending means **ranking** products for each customer; the result is judged on the order, not on a score.
> - Purchases are **implicit** feedback: an empty cell is not a refusal. The customers × products matrix is **sparse**, and its "long tail" limits the information available.
> - **Cosine similarity** measures how alike two vectors are; for binary purchases, $\cos(i,j)=n_{ij}/\sqrt{n_in_j}$. The features must be on the same scale.
> - Two baselines to beat: **popularity** (very solid) and **content** (useful mostly for cold start).

> 📒 **Practice.** Workbook, chapter 7: application 7.1 (interaction matrix, popularity and content by hand), exercises 7.1 to 7.3.
