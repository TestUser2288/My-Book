# Chapter 7: ➕ Recommender Systems

> "Show each person the few products, out of thousands, that they have a real chance of liking: here is a prediction problem whose right answer exists only in the future."

> 🧭 **Supplementary chapter.** This chapter is entirely optional: chapters 1 to 5 can be read and understood without it. It is for readers who want to see how the ideas of this volume (honest validation, baselines, factorization, evaluation) play out in a problem that is neither a classification nor a regression: **ranking products for each customer**.

When the owner opens the home page of her online shop, she would like each visitor to see first the products they are most likely to buy. She has no "customer to retain" variable to predict, as in chapter 2: she has a **purchase history** and a trickier question, "out of the 150 products in the catalog, which ones should I show to *this* customer, and in what order?".

This is the problem of **recommendation**. It is more open-ended than it looks: all we have is purchases (never a "no, this product does not interest me"), most of the cells of the customers × products table are empty, popular products crush the others, and the recommendations themselves change future purchases. The volume has given us the tools to tackle it: a rigorous way of evaluating (chapter 1), baselines to beat (section 1.4), regularization (section 2.1), and a matrix factorization (the singular value decomposition of Volume I, section 1.1.4, and the PCA of Volume II, section 3.1).

## The path through this chapter

- **7.1 Interaction data and simple baselines**: what we really observe, the interaction matrix, and two first methods that need no sophisticated learning: **popularity** and **content-based filtering**.
- **7.2 Collaborative filtering**: "people who bought what you bought also bought…". The **neighborhood** methods, between customers and between products.
- **7.3 Matrix factorization**: summarizing each customer and each product by a few **latent factors**, learned by minimizing a regularized error; the case of **implicit** purchases.
- **7.4 Evaluation and cold start**: how to measure a ranking, why a random split can mislead, what recommendations are worth for a **new customer** or a **new product**, and why recommendations alter the very data that will be used to improve them.

> 💡 **The common thread of the chapter.** At every step, the same question: *compared with what?* A "personalized" recommendation is only of interest if it does better than showing everyone the best-selling products. We will see that, on the shop's data, this very simple baseline is surprisingly hard to beat.

## The data and the protocol

We use two of the shop's files (simulated, like all those of this volume except the credit card data): `data/interactions.csv` (who bought what, and how many times) and `data/products_ml.csv` (the category and price of each product, and whether it is "new").


The table contains **3,000 customers** and **150 products**; in all, the customers made **27,687** distinct purchases (a customer-product pair counts once, however many units were bought). Of the 450,000 possible cells of the table, only **6.2%** are filled: this is what we call a **sparse** matrix.

To evaluate the methods honestly, we apply the rule of chapter 1 from the start: three datasets, separated **before** looking at anything.

- For the evaluation, we keep only the customers with at least **5 purchases**: there are **2,365** of them.
- For each one, we set aside at random about **25%** of their purchases: these are the purchases of the **test set**, which nobody will look at before the end (**6,523** purchases in all).
- Of the remaining purchases, we set aside about **20%**: this is the **validation set** (**3,987** purchases), which will be used to choose the hyperparameters.
- Everything else, **17,177** purchases, forms the **training set**. Customers with fewer than 5 purchases stay in the training set, but are not evaluated.

So a method receives the training purchases and produces, for each evaluated customer, a **ranking** of the products they have not bought yet; we then look at how far the held-out purchases show up at the top of the list. The exact metrics are defined in 7.4.1; in the meantime, remember the idea: the higher the hidden purchases climb in the ranking, the better the model.

> ⚠️ **A limitation to know from the start.** These data contain **no dates**. So we cannot separate "the past" from "the future", as we would in a real project, and we remove purchases at random, customer by customer. We will see in 7.4.3, on a simulation where time exists, how much this choice can flatter the results.

> 📒 **Practice.** Workbook, chapter 7: application 7.1 rebuilds the interaction matrix, popularity and content-based filtering step by step, and the setup of the workbook chapter presents the evaluation protocol.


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


> 💡 **Cosine, Jaccard, correlation.** You will also come across the **Jaccard** index $n_{ij}/(n_i+n_j-n_{ij})$, which gives the share of common buyers among all the buyers, and the Pearson **correlation**, which centers the vectors. For sparse binary data, cosine is the usual choice: it ignores shared zeros (a customer who bought neither of two products does not make them "alike"), which correlation does not.

### 7.1.5 The baseline: popularity

The simplest method is to recommend to everyone **the most bought products**, removing for each customer those they already have. It is not personalized (two customers who bought the same things receive the same list) and needs no learning: a simple count.

**Worked by hand.** In the small table, the numbers of buyers are $(4,3,3,4,2,1)$ for P1 to P6. Customer U1 bought P1, P2 and P4; that leaves P3 (3 buyers), P5 (2) and P6 (1). So popularity recommends P3, then P5, then P6, in that order.

Why call it a baseline? Because, in almost every catalog, the best-selling products sell well **for a reason**: many people like them. A model that cannot do better than showing these products has learned nothing personal about the customer.

Let us measure it on the shop's data, with the evaluation method described above: we recommend **10 products** to each evaluated customer, and we look at what share of their hidden purchases (validation set) is among those 10. This share is called **recall@10**. As a point of comparison, we also give the results of a list **drawn at random**.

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


On the shop's data, the available features are poor: one category out of four, and a price. The result, a recall@10 of **11.2%**, lies between chance (7.1%) and popularity (24.1%): content brings a signal, but far less than collective behavior does. Content-based filtering is not useless, though. It works **without any history from other customers**, which makes it the method of choice for a **brand-new product** (section 7.4.5), and its recommendations are easy to explain ("because you bought a product from the same category").

> ✅ **Key takeaways (7.1).**
> - Recommending means **ranking** products for each customer; the result is judged on the order, not on a score.
> - Purchases are **implicit** feedback: an empty cell is not a refusal. The customers × products matrix is **sparse**, and its "long tail" limits the information available.
> - **Cosine similarity** measures how alike two vectors are; for binary purchases, $\cos(i,j)=n_{ij}/\sqrt{n_in_j}$. The features must be on the same scale.
> - Two baselines to beat: **popularity** (very solid) and **content** (useful mostly for cold start).

> 📒 **Practice.** Workbook, chapter 7: application 7.1 (interaction matrix, popularity and content by hand), exercises 7.1 to 7.3.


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


> 💡 **Why product neighbors are often preferred.** In a shop, the catalog (150 products) is much smaller and more **stable** than the customer base (3,000 customers, who change from one week to the next): the matrix of similarities between products is small and changes slowly, so it can be computed in advance. Moreover, a customer has only a few purchases, which makes the measure of their resemblance to other customers noisy, whereas the resemblance of two products rests on all the customers who bought them. Finally, the recommendations are easy to explain: "because you bought P1".

Here is this calculation on the shop's data. A single library function is enough for the similarity, and a matrix product for the scores:


```python
from sklearn.metrics.pairwise import cosine_similarity

S = cosine_similarity(R_train.T)       # similarity between products (columns of R)
np.fill_diagonal(S, 0)
scores = R_train @ S                   # score of product j for customer u: sum of the similarities
```


### 7.2.4 Shrinkage and the choice of the neighborhood

A similarity computed on little data is unreliable. Imagine two pairs of products: pair $a$ has a cosine of 0.8 obtained on only $n_{ij}=2$ common customers; pair $b$ has a cosine of 0.6 obtained on 40 common customers. Which one should we believe? The second, rather, despite its lower value, because 0.8 on two customers may be a coincidence.

**Shrinkage** expresses this intuition: we multiply the similarity by a factor that tends to 0 when the number of co-purchases is small,
$$\operatorname{sim}'(i,j)=\operatorname{sim}(i,j)\times\frac{n_{ij}}{n_{ij}+\lambda},$$
where $\lambda>0$ is a caution parameter. With $\lambda=10$, pair $a$ becomes $0.8\times\frac{2}{12}\approx0.133$ and pair $b$ becomes $0.6\times\frac{40}{50}=0.48$: their order is **reversed**. It is the same principle as the regularization of chapter 2 (section 2.1): we pull the least reliable estimates towards zero.

Two settings remain: the **number of neighbors** $k$ (too small, we waste information; too large, we dilute the signal with neighbors that are not very similar) and the coefficient $\lambda$. These are hyperparameters: we choose them on the **validation set**, never on the test set (chapter 1, sections 1.1 and 1.5).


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


## 7.3 Matrix factorization

Neighborhood methods link two products only if they have customers **in common**. Matrix factorization does better: it summarizes each customer and each product by a small number of **latent factors**, hidden quantities that we do not observe but learn from the purchases. Two products with no buyer in common can then have similar factors, and this is what makes it possible to generalize. This principle dominated recommender systems for a decade; it rests on the ideas of the singular value decomposition (Volume I, section 1.1.4) and of regularization (section 2.1).

### 7.3.1 The idea: latent factors

Let us associate with each customer $u$ a vector $p_u\in\mathbb R^k$ and with each product $i$ a vector $q_i\in\mathbb R^k$, with $k$ small (from a few units to a few dozen). The predicted **affinity** between the customer and the product is their dot product:
$$\hat r_{ui}=p_u^\top q_i=\sum_{f=1}^kp_{uf}\,q_{if}.$$
We can imagine that each coordinate $f$ is a "taste": product $i$ has more or less of this trait (value $q_{if}$), the customer is more or less sensitive to it (value $p_{uf}$), and the affinity adds up the matches between the two. Nothing requires us to name these tastes: we let them emerge.

In matrix notation, the matrix $R$ ($n$ customers $\times$ $m$ products) is approximated by a product of two smaller matrices, $R\approx P\,Q^\top$, where $P$ is $n\times k$ and $Q$ is $m\times k$.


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


A single factor is not enough to represent this table (two groups of customers with opposite tastes: customers 1 and 2 rate P4 low, customers 3 and 4 rate it high); what happens with two factors and almost no regularization ($\lambda=0.1$)? The error on the known ratings falls to **0.06**, against 1.42 with a single factor: the model has **copied** the eleven ratings. But one of its predictions for the empty cells is absurd: it predicts **5.87** for customer 3 and product P3, a rating above the maximum possible of 5. This is overfitting in miniature: eleven observations for sixteen parameters. Regularizing (and validating!) is not optional.

### 7.3.5 Implicit feedback: giving the empty cells a low weight

For purchases, the situation is different: the matrix contains only 1s (purchases) and empty cells. If we sum only over the observed purchases, the model learns to predict 1 everywhere and learns nothing. If we treat all the empty cells as 0s with the same weight as the purchases, we teach the model that products not bought are rejected, which is false (7.1.2). The solution of **Hu, Koren and Volinsky** (2008) is a compromise: we keep **all** the cells, but weight each one by the **confidence** we have in the observation.

For each pair $(u,i)$, let $x_{ui}=1$ if the customer bought the product and $0$ otherwise, and give it the confidence
$$c_{ui}=1+\alpha\,R_{ui}.$$
An empty cell has the minimum confidence, 1; a purchase has confidence $1+\alpha$, with $\alpha$ of the order of a few units. The objective becomes
$$\min_{P,Q}\ \sum_{u,i}c_{ui}\bigl(x_{ui}-p_u^\top q_i\bigr)^2+\lambda\Bigl(\sum_u\|p_u\|^2+\sum_i\|q_i\|^2\Bigr),$$
with, for a customer, the ALS solution $p_u=\bigl(Q^\top C_uQ+\lambda I\bigr)^{-1}Q^\top C_ux_u$, where $C_u$ is the diagonal matrix of the confidences of $u$. The calculation looks heavy (it involves all the products), but a trick makes it fast: $Q^\top C_uQ=Q^\top Q+\alpha\,Q_u^\top Q_u$, where $Q^\top Q$ is computed once for all customers and $Q_u$ contains only the products **bought** by $u$.

**Worked by hand.** A single factor ($k=1$), three products whose factors are $q=(1;\ 0.5;\ 2)$, a customer who bought P1 and P3, $\alpha=4$ (confidence 5 on the purchases) and $\lambda=1$. The numerator is $\sum c\,x\,q=5\times1+5\times2=15$; the denominator is $\sum c\,q^2+\lambda=5\times1+1\times0.25+5\times4+1=26.25$. So $p_u=15/26.25\approx0.571$: the empty cells do weigh in the denominator, but only lightly.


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


![NDCG@10 on the validation set by number of factors, for implicit ALS with four levels of regularization and for truncated SVD. The dashed line is popularity.](figures/ch07-factorization-tuning.png)

The table and the figure can be read in four points.

- **The best setting is $k=6$ factors and $\lambda=100$**: NDCG@10 of **0.168** (recall@10 of 27.6%), against 0.165 for the best customer neighbors, 0.158 for product neighbors and 0.143 for popularity. The gain over popularity is real, but modest: 2.5 points of NDCG.
- **More factors call for more regularization.** With $\lambda=20$, the NDCG reaches 0.154 for $k=4$, then falls to 0.125 for $k=12$: this is overfitting. With $\lambda=100$, it stays stable at 0.168 from $k=6$ to $k=12$: in practice, the penalty holds the effective complexity of the model steady, whatever $k$ is.
- **Too much regularization crushes everything.** With $\lambda=150$, the NDCG is 0.142 or 0.143 for **all** values of $k$: that of popularity. The personalization factors are shrunk to almost nothing, and only the "popular product" direction remains. The best setting therefore lies **near a cliff**, a reminder that we must explore a grid wide enough to see the other side of the optimum (the scale of $\lambda$ also depends on $\alpha$ and on the size of the data).
- **Truncated SVD does no better than popularity.** Its best NDCG (0.143, with $k=4$) is that of popularity, then it falls to 0.090 for $k=20$: with neither weighting nor regularization, it mostly learns noise.

What are the factors themselves worth? Let us project the product vectors learned by the best model onto their two principal directions (the PCA of Volume II, section 3.1).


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


## 7.4 Evaluation and cold start

The three previous sections compared methods on the validation set, with metrics that were announced but not yet defined. This last section does the careful work that, since chapter 1, has been the common thread of the volume: defining precisely what we measure, comparing the methods **honestly** on the test set, asking what these figures do not say, and looking at what happens when the customer or the product is **new**.

### 7.4.1 Evaluating a ranking

For a given customer, a system produces an ordered list of $k$ products (here $k=10$). We have the set of **relevant** products for this customer: those they actually bought and that we had set aside (test set). Five complementary metrics compare the list with this set.

- **Precision@k**: the share of the $k$ recommended products that are relevant. It answers: "how much of my display is useful?".
- **Recall@k**: the share of the relevant products that appear in the list. It answers: "what share of what the customer wanted did I find?".
- **Hit rate@k**: the share of customers for whom **at least one** relevant product appears in the list.
- **MAP@k** (*mean average precision*): for each customer, we average the precision at the ranks where a relevant product appears, then we average over the customers. It rewards **placing the right products high**.
- **NDCG@k** (*normalized discounted cumulative gain*): we give each relevant product a gain of $1/\log_2(\text{rank}+1)$, which decreases with the rank; we add up (DCG), then divide by the maximum possible value (IDCG) to get a number between 0 and 1.

**Worked by hand.** A list of $k=5$ products, the second and fourth of which are relevant; the customer had **3** relevant products in all in the test set (the third was not recommended).

| Rank | 1 | 2 | 3 | 4 | 5 |
|---|:-:|:-:|:-:|:-:|:-:|
| Relevant? | no | **yes** | no | **yes** | no |

- Precision@5 $=2/5=0.4$; recall@5 $=2/3\approx0.667$; hit@5 $=1$.
- Precision at the ranks of the hits: $1/2$ at rank 2, $2/4$ at rank 4. The average precision (AP) is the sum of these precisions divided by the number of relevant products (capped at $k$), that is, $(0.5+0.5)/3\approx0.333$.
- DCG $=\dfrac1{\log_23}+\dfrac1{\log_25}=0.631+0.431=1.062$. The best possible ranking would place the 3 relevant products at ranks 1, 2 and 3: IDCG $=1+0.631+0.5=2.131$. So NDCG@5 $=1.062/2.131\approx0.498$.


> 💡 **Which metric should you choose?** It depends on the use. If we display a long list that the customer scrolls through, **recall** counts. If the display shows only three products, **precision** and position (**NDCG**, **MAP**) count. None of them replaces the final business measure (order value, conversion): they are only offline indicators. In what follows, we use **NDCG@10** as the main metric and **recall@10** as the easy-to-read one.

> ⚠️ **The "false negative" of the evaluation.** A recommended product that the customer did not buy counts as a mistake, even though it may be an excellent choice they had not seen. Evaluating on hidden purchases therefore **underestimates** the real quality of any system, and penalizes more heavily those that recommend little-known products (7.4.4).

### 7.4.2 An honest protocol, and comparisons with uncertainty

Here is the final comparison. It follows the discipline of chapter 1:

1. the hyperparameters were chosen on the **validation set** (sections 7.2 and 7.3);
2. each method is now **retrained on the training and validation sets together** (everything except the test set);
3. it is evaluated **only once** on the test set, which was not used for any choice;
4. each metric comes with a **confidence interval** obtained by bootstrap over the customers (Volume I, section 3.3.5).


```text
            method  recall@10      CI recall  NDCG@10        CI NDCG
            Random      0.070 [0.063, 0.077]    0.044 [0.039, 0.048]
        Popularity      0.244 [0.232, 0.256]    0.174 [0.165, 0.182]
           Content      0.122 [0.113, 0.130]    0.075 [0.069, 0.080]
 Product neighbors      0.270 [0.258, 0.282]    0.199 [0.189, 0.208]
Customer neighbors      0.288 [0.275, 0.300]    0.209 [0.200, 0.218]
     Truncated SVD      0.255 [0.243, 0.267]    0.179 [0.171, 0.188]
      Implicit ALS      0.295 [0.282, 0.307]    0.216 [0.206, 0.225]
```

```text
                       comparison  NDCG@10 gap          95% CI
        Implicit ALS − Popularity       0.0420  [0.036, 0.048]
  Customer neighbors − Popularity       0.0352  [0.030, 0.041]
   Product neighbors − Popularity       0.0250  [0.018, 0.031]
Implicit ALS − Customer neighbors       0.0068  [0.002, 0.011]
 Implicit ALS − Product neighbors       0.0169  [0.011, 0.022]
       Truncated SVD − Popularity       0.0053 [-0.005, 0.015]
customers: ALS better 0.391 | tie 0.446 of which both at zero 0.362 | ALS worse 0.163
```


![Performance of the seven methods on the test set (2,365 customers): NDCG@10 on the left, recall@10 on the right, with the 95% confidence interval obtained by bootstrap over the customers.](figures/ch07-model-comparison.png)

Four things can be read here.

- **All the collaborative methods beat chance and popularity, except truncated SVD**, which only beats chance (NDCG of 0.179 against 0.174 for popularity: the gap is not significant, see below).
- **Implicit ALS is the best**: NDCG@10 of **0.216** (confidence interval [0.206, 0.225]) and recall@10 of **29.5%**. On average, 0.84 of the ten recommended products matches a hidden purchase (precision@10 of 0.084), and almost three hidden purchases out of ten are found. Customer neighbors (0.209) and product neighbors (0.199) follow; popularity reaches 0.174 (recall of 24.4%). The gain of the best method over the baseline is therefore **4 points of NDCG** and **5 points of recall**: real, but not a revolution.
- **Content alone is far behind** (0.075), well above chance (0.044) but below popularity.
- **The levels on the test set cannot be compared with those on the validation set** (0.216 against 0.168 for ALS): the test set hides more purchases per customer (6,523 in all against 3,987), which makes the task easier, and the models are retrained with 23% more purchases. Only comparisons between methods **on the same set** make sense.

The confidence intervals of two methods can overlap even though their **difference** is significant: the two methods are evaluated on the **same customers**, and the comparison is **paired** (chapter 1, section 1.4). So we compute, customer by customer, the difference between their NDCGs, then a confidence interval for the mean of this difference.

The gaps read as follows:

- **ALS clearly beats popularity**: $+0.042$ of NDCG, with an interval of [0.036, 0.048], far from zero.
- **ALS also beats customer neighbors**, narrowly: $+0.0068$, interval [0.002, 0.011]. The interval excludes zero, so on these data factorization is very probably a little better; we must qualify this, however, because the result rests on **a single dataset** and **a single initialization** of ALS. On the validation set, we had not been able to separate the two methods; the test set, which is larger, just about allows it.
- **Truncated SVD cannot be told apart from popularity**: $+0.005$, interval [−0.005, 0.015], which contains zero.
- **The average advantage hides very unequal situations.** ALS does better than popularity for **39.1%** of customers, worse for **16.3%**, and **ties** with it for 44.6%, including 36.2 points where neither finds any purchase. The average gain is the fruit of a clear advantage on a minority of customers.

### 7.4.3 Why a random split can mislead

We evaluated by removing purchases **at random**, customer by customer. In a real project, purchases have dates, and this split raises a problem: the training set contains purchases made **after** some of the purchases in the test set. The model "sees the future": for example, it knows how popular a product will be at the moment we ask it to predict this. Chapter 1 (section 1.1) said so for supervised models; it is even clearer in recommendation, where tastes and catalogs change.

Our data have no dates: we cannot measure the gap. So let us simulate a world where time exists. 2,000 customers and 100 products, two periods; between the two, the popularity of **30 products** changes sharply (some rise, others fall). The goal is to predict the purchases of the **second** period, among the products the customer had not bought in the first. Two protocols:

- **random split**: we mix the two periods, remove 25% of each customer's purchases at random, and train on the rest;
- **time split**: we train on the first period and test on the second.


```text
                   random split  time split
method                                     
Popularity                0.328       0.221
Product neighbors         0.397       0.259
Implicit ALS              0.398       0.260
```

![Recall@10 of three methods in a simulated world where the popularity of 30 products changes between two periods, evaluated with a random split or with a time split.](figures/ch07-random-vs-time.png)

The random split **inflates every performance**: the recall@10 of popularity goes from 0.22 (time split) to 0.33 (random split), that is, **48% more**; that of product neighbors from 0.26 to 0.40 (+53%) and that of ALS from 0.26 to 0.40 (+53%). The model trained on a mixture of the two periods already knows the products that became popular during the second one, which the model "of the past" could not guess. And the random split **also exaggerates the value of personalization**: ALS outdoes popularity by 0.07 of recall in the random evaluation, by only 0.04 in the time-based one. The ranking of the methods stays the same (hyperparameters set without tuning in this simulation, and a single simulation).

> ⚠️ **Practical consequence.** With dated data, **always split in time**: train on the past, validate on the next period, test on the most recent one. It is the same principle as the validation of time series (Volume II, section 4.3). On this dataset without dates, our evaluation by random removal is therefore the best option available, but its figures are **optimistic in absolute terms**; the comparisons between methods are more reliable than the levels.

### 7.4.4 Beyond accuracy: coverage, novelty, popularity bias

A method that always recommends the same ten products can have a good recall and still disappoint the owner: most of the catalog gets no exposure, and customers discover nothing. Three indicators complement accuracy.

- **Coverage**: the share of the 150 products that appear at least once in a list of ten.
- **Novelty**: the average "degree of surprise" of the recommended products, measured by $-\log_2$ of their share of popularity; the higher it is, the more little-known products are recommended.
- The **diversity** of a list: the share of pairs of products in the same list that belong to different categories.


```text
            method  NDCG@10  coverage  novelty (bits)  share of the 10 most popular  diversity
            Random    0.044     1.000           7.695                         0.058      0.748
        Popularity    0.174     0.160           5.711                         0.827      0.801
           Content    0.075     1.000           7.741                         0.048      0.115
 Product neighbors    0.199     0.480           6.016                         0.433      0.614
Customer neighbors    0.209     0.433           5.909                         0.536      0.704
     Truncated SVD    0.179     0.380           6.176                         0.356      0.577
      Implicit ALS    0.216     0.340           5.903                         0.517      0.686
```

These figures call for a few remarks.

- **Popularity covers the catalog least**: only **24 products out of 150** (16%) appear in the lists, **83%** of the slots are taken by the ten best-selling products, and novelty is the lowest (5.7 bits).
- **Among the collaborative methods, coverage is 48%** for product neighbors, 43% for customer neighbors, 38% for SVD and **34% for ALS**. The one with the best accuracy is therefore the one that covers the catalog least in this group: 52% of its slots are taken by the ten most popular products, against 43% for product neighbors.
- **Content covers the whole catalog** (100%) with the highest novelty (7.7 bits, comparable to chance), but its **diversity** is 0.12: its lists come almost entirely from **the same category**, and the customer is locked into what they have already bought. This is the "filter bubble".
- **Chance has perfect coverage and is useless** (NDCG of 0.044): an indicator of variety says nothing about quality when it is read alone.

> 💡 **The accuracy-discovery tradeoff.** These indicators rarely move in the same direction as accuracy. A system that improves coverage and novelty helps the products of the long tail, but takes more risk on each individual recommendation. The right setting depends on a business choice (sell more today, or broaden tomorrow's purchases) that the data alone cannot settle.

### 7.4.5 Cold start

All the previous methods need **history**. What can we do with a customer who has not bought anything yet, or a product that nobody has bought yet? This is the **cold start** problem.

**A new customer.** Let us consider a customer of whom we know only $m$ purchases. We take the customers with at least 11 purchases, set a quarter of them aside as "new", train the models on the others, and reveal only $m$ purchases of each new customer (0, 1, 2, 3, 5 or 8): the goal is to find all the others. For ALS, the factor of a new customer is computed in **a single step** of section 7.3 (*fold-in*), without retraining the model. At $m=0$, no personalized method has anything to work with: they all fall back on popularity.


```text
                 Popularity  Product neighbors  Implicit ALS
known purchases                                             
0                     0.198              0.198         0.198
1                     0.201              0.197         0.210
2                     0.208              0.237         0.240
3                     0.209              0.259         0.248
5                     0.216              0.269         0.274
8                     0.224              0.293         0.294
```

**A new product.** The problem is even harder: a product with no buyer has **no column** that collaborative filtering, or popularity, can use. Only the **content** (category, price) can speak. To measure this, we remove the **26 recent products** (`is_new = 1`) from the training set; for each customer who bought any of them, we rank the 26 recent products from their **other purchases** and look at whether the ones they really bought come out on top. A random list would find on average 5/26 $\approx19.2$% of the purchases among its first five choices.


```text
                    recall@5 among the 26 new  AUC per customer
Random                                  0.195             0.498
Category only                           0.296             0.617
Category and price                      0.290             0.592
```


![Left: recall@10 by number of known purchases of a new customer, for three methods. Right: recall@5 among the 26 recent products, with the line for chance.](figures/ch07-cold-start.png)

**For a new customer**, the curve on the left reads in three stages.

- With no known purchase, **all the methods are level** (recall@10 of 19.8%): by construction, they are popularity recommendations.
- With **a single purchase**, ALS (21.0%) is barely ahead of popularity (20.1%), and product neighbors (19.7%) do slightly worse than it; on 250 new customers, such gaps cannot be measured.
- From **two purchases** on, the gap becomes clear (24.0% for ALS and 23.7% for product neighbors, against 20.8%), and it reaches 7 points at eight purchases (29.4% and 29.3% against 22.4%). Popularity improves a little too, because the products already known are removed from the list, which frees up slots.

In practice, two or three purchases are enough for personalization to take off: hence the value of a welcome process that quickly collects a few preferences.

**For a new product**, content does better than chance: by ranking the 26 recent products by how well their category matches the customer's purchases, we find **29.6%** of their purchases in the first five choices (AUC of 0.62), against 19.5% for a list drawn at random (the expected value is 5/26, that is, 19.2%). Adding the price **brings nothing** (29.0%; AUC of 0.59): in these simulated data, the price is indeed not linked to any taste. The gain is real but modest: a product with no history remains hard to recommend, and this is a reason to **organize its launch** (deliberate promotion, exploration) rather than wait for sales to push it up.

### 7.4.6 Recommendations change the data

The deepest limitation remains. The purchases we learn from did not fall from the sky: they were **influenced by what the site displayed**. A product on display is bought more often *because it is on display*. A model trained on these purchases learns, in part, what the previous model was showing. This is a **feedback loop**.

Let us simulate it. 1,500 customers, 60 products whose real appeal is known (we program it). In each round, the display shows 5 products to each customer; they buy each of them with a probability that depends on their **real taste**; the display of the next round is recomputed from the observed purchases. Four display policies:

1. **the best-selling products** (the popularity ranking of 7.1.5);
2. the best-selling products, with **20% exploration** (one slot in five is drawn at random);
3. ranking by **purchase rate** (purchases divided by exposures, smoothed), with 20% exploration;
4. ranking by purchase rate, without exploration.


```text
                            share of 5 products  products bought (of 60)  correlation with real appeal  best products displayed (of 5)
sales only                                 0.96                    47.25                          0.78                            0.50
sales + 20% random                         0.78                    59.62                          0.82                            0.50
purchase rate + 20% random                 0.83                    59.62                          0.94                            4.62
purchase rate only                         0.80                    45.88                          0.99                            4.88
```

![Feedback loop simulated over 40 rounds (average of 8 simulations) for four display policies: correlation between the observed purchases and the real appeal of the products (left) and number of the five best products on display (right).](figures/ch07-feedback-loop.png)

The table and the curves show a clear result.

- **With ranking by sales alone, the loop closes in on itself**: 96% of the purchases are concentrated on five products, only 47 products out of 60 are bought at least once in the last round, and **the display contains on average only 0.5 of the five truly best products**. Sales measure what we showed, not what customers like.
- **Adding 20% exploration is not enough**: almost all the products are then bought (59.6 out of 60), the correlation with real appeal goes from 0.78 to 0.82, but the display still contains only 0.5 of the five best. The problem is not only to show more products, it is to **read** the sales **correctly**.
- **Ranking by purchase rate** (purchases per exposure) corrects this reading: the correlation rises to 0.94 with exploration and 0.99 without, and the display contains **4.6 to 4.9 of the five best products**.
- **Without explicit exploration, the method still discovers**, but slowly: smoothing gives an optimistic rate to a product that has never been shown, so that unconvincing products leave the display. The blue curve shows about ten rounds during which the display contains almost no good product, before it tips over; and in the last round, only 46 products out of 60 are bought.

> ⚠️ **What this implies in practice.**
> - A recommendation model evaluated **offline** (as here) measures its ability to predict purchases *influenced by the previous system*. Only a **test under real conditions** (A/B test, Volume II, chapter 7) measures the *causal* effect of the recommendations on purchases.
> - We must **set aside some exploration**: from time to time, show products that the model would not have chosen, to learn what we do not know.
> - A recommended product is not always an **extra** product: it may simply have been bought instead of another one (cannibalization). A good indicator is total revenue, not the share of sales that goes through the recommendations.

> ✅ **Key takeaways (7.4).**
> - We evaluate a **ranking**: precision@k, recall@k, hit rate@k, MAP@k, NDCG@k; none replaces the business measure.
> - Protocol: hyperparameters chosen on the validation set, retraining on everything except the test set, a **single** evaluation on the test set, **confidence intervals** and **paired** comparisons.
> - With dated data, **split in time**: a random split lets the model see the future and inflates performance.
> - Coverage, novelty and diversity complement accuracy; popularity is a bias to watch.
> - **Cold start**: with no history, everything falls back on popularity; content is the only recourse for a new product.
> - Recommendations alter future purchases: plan for exploration, and validate with real tests.

> 📒 **Practice.** Workbook, chapter 7: applications 7.5 (metrics and confidence intervals), 7.6 (cold start), 7.7 (random versus time split), 7.8 (feedback loop) and 7.9 (mixing methods and diversity), exercises 7.10 to 7.12.


## Chapter 7 summary

You can now:

- **frame** a recommendation problem as a **ranking** problem (and not as rating prediction), tell **explicit** from **implicit** feedback, and avoid mistaking an empty cell for a refusal;
- work with the **sparse interaction matrix** and **cosine similarity** (for binary purchases, $\cos(i,j)=n_{ij}/\sqrt{n_in_j}$);
- build two **baselines** to beat, **popularity** and **content-based filtering**, and explain why the first is so hard to outdo;
- write a **neighborhood collaborative filter** (customers or products), **center** it when ratings are available, protect it with **shrinkage** and tune its neighborhood on the validation set;
- explain **matrix factorization** $R\approx PQ^\top$, its **regularized** least squares objective, the **SGD** and **ALS** algorithms, the **confidence weighting** of implicit feedback and the place of **truncated SVD** as a baseline;
- **evaluate a ranking** with precision@k, recall@k, hit rate@k, MAP@k and NDCG@k, compare methods with **paired confidence intervals**, and look beyond accuracy (**coverage**, **novelty**, **diversity**);
- recognize the pitfalls specific to recommendation: the **random split**, which inflates the results when the data are dated, the **cold start** (new customer, new product) and the **feedback loop** between recommendations and purchases.

One message to remember: **on this catalog, a very simple method (popularity) already does almost everything, and personalization adds only a few points**, measurable only with a rigorous protocol. Most of the time, the bulk of the work on a recommender system is not the algorithm, but the quality of the evaluation, the handling of cold start, and the exploration that sustains the data it feeds on.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.9 and exercises 7.1 to 7.12.

The next chapter of the volume (chapter 8, also optional) turns the problem around: when **labels** are missing or expensive to obtain, how do we learn from few labeled examples, and which ones should we ask for first?
