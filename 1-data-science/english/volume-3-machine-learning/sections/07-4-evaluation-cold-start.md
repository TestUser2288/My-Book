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

```python hide
rel = np.array([0, 1, 0, 1, 0]); n_rel = 3; k = 5
ranks = np.arange(1, k + 1); gain = 1 / np.log2(ranks + 1)
dcg = (rel * gain).sum(); idcg = gain[:min(n_rel, k)].sum()
ap = (rel * np.cumsum(rel) / ranks).sum() / min(n_rel, k)
print("precision", rel.sum() / k, "| recall", round(rel.sum() / n_rel, 4), "| AP", round(ap, 4), "| DCG", round(dcg, 4), "| IDCG", round(idcg, 4), "| NDCG", round(dcg / idcg, 4))
print("gains at ranks 1 to 5:", gain.round(4))
```
<!--output-->
```text
precision 0.4 | recall 0.6667 | AP 0.3333 | DCG 1.0616 | IDCG 2.1309 | NDCG 0.4982
gains at ranks 1 to 5: [1.     0.6309 0.5    0.4307 0.3869]
```

> 💡 **Which metric should you choose?** It depends on the use. If we display a long list that the customer scrolls through, **recall** counts. If the display shows only three products, **precision** and position (**NDCG**, **MAP**) count. None of them replaces the final business measure (order value, conversion): they are only offline indicators. In what follows, we use **NDCG@10** as the main metric and **recall@10** as the easy-to-read one.

> ⚠️ **The "false negative" of the evaluation.** A recommended product that the customer did not buy counts as a mistake, even though it may be an excellent choice they had not seen. Evaluating on hidden purchases therefore **underestimates** the real quality of any system, and penalizes more heavily those that recommend little-known products (7.4.4).

### 7.4.2 An honest protocol, and comparisons with uncertainty

Here is the final comparison. It follows the discipline of chapter 1:

1. the hyperparameters were chosen on the **validation set** (sections 7.2 and 7.3);
2. each method is now **retrained on the training and validation sets together** (everything except the test set);
3. it is evaluated **only once** on the test set, which was not used for any choice;
4. each metric comes with a **confidence interval** obtained by bootstrap over the customers (Volume I, section 3.3.5).

```python hide
Rtv, Tt, users = d["R_trainval"], d["test"], d["users"]
k_a, sh_a = choice["item"]; k_c = choice["user"]; k_f, lam_f = choice["als"]; k_s = choice["svd"]
models = {
    "Random": random_scores(Rtv),
    "Popularity": popularity_scores(Rtv),
    "Content": content_scores(Rtv, prod),
    "Product neighbors": item_neighbor_scores(Rtv, k_a, sh_a),
    "Customer neighbors": user_neighbor_scores(Rtv, k_c),
    "Truncated SVD": svd_scores(Rtv, k=k_s),
    "Implicit ALS": als_scores(Rtv, k=k_f, lam=lam_f, alpha=8.0, n_iter=10, seed=0),
}
by_customer = {name: evaluate(S, Rtv, Tt, users) for name, S in models.items()}
rows = []
for name, df in by_customer.items():
    m = summary(df)
    ci_n = bootstrap_ci(df["ndcg"].values); ci_r = bootstrap_ci(df["recall"].values)
    rows.append({"method": name, "precision@10": m.precision, "recall@10": m.recall, "CI recall": f"[{ci_r[0]:.3f}, {ci_r[1]:.3f}]",
                 "NDCG@10": m.ndcg, "CI NDCG": f"[{ci_n[0]:.3f}, {ci_n[1]:.3f}]", "MAP@10": m.ap})
tab_test = pd.DataFrame(rows)
print(tab_test.round(3).to_string(index=False))
print("customers evaluated:", len(users), "| test purchases:", int(Tt.nnz))
```
<!--output-->
```text
            method  precision@10  recall@10      CI recall  NDCG@10        CI NDCG  MAP@10
            Random         0.020      0.070 [0.063, 0.077]    0.044 [0.039, 0.048]   0.022
        Popularity         0.066      0.244 [0.232, 0.256]    0.174 [0.165, 0.182]   0.103
           Content         0.036      0.122 [0.113, 0.130]    0.075 [0.069, 0.080]   0.038
 Product neighbors         0.079      0.270 [0.258, 0.282]    0.199 [0.189, 0.208]   0.122
Customer neighbors         0.083      0.288 [0.275, 0.300]    0.209 [0.200, 0.218]   0.128
     Truncated SVD         0.074      0.255 [0.243, 0.267]    0.179 [0.171, 0.188]   0.106
      Implicit ALS         0.084      0.295 [0.282, 0.307]    0.216 [0.206, 0.225]   0.133
customers evaluated: 2365 | test purchases: 6523
```

```python hide-code
print(tab_test[["method", "recall@10", "CI recall", "NDCG@10", "CI NDCG"]].round(3).to_string(index=False))
```
<!--output-->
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

```python hide-code
def diff_ci(a, b, col="ndcg", B=2000, seed=0):
    dd = by_customer[a][col].values - by_customer[b][col].values
    lo, hi = bootstrap_ci(dd, B=B, seed=seed)
    return dd.mean(), lo, hi
pairs = [("Implicit ALS", "Popularity"), ("Customer neighbors", "Popularity"), ("Product neighbors", "Popularity"),
         ("Implicit ALS", "Customer neighbors"), ("Implicit ALS", "Product neighbors"), ("Truncated SVD", "Popularity")]
tab_diff = pd.DataFrame([{"comparison": f"{a} − {b}", "NDCG@10 gap": diff_ci(a, b)[0], "95% CI": f"[{diff_ci(a, b)[1]:.3f}, {diff_ci(a, b)[2]:.3f}]"} for a, b in pairs])
print(tab_diff.round(4).to_string(index=False))
a_, p_ = by_customer["Implicit ALS"]["ndcg"].values, by_customer["Popularity"]["ndcg"].values
print("customers: ALS better", round((a_ > p_).mean(), 3), "| tie", round((a_ == p_).mean(), 3), "of which both at zero", round(((a_ == p_) & (a_ == 0)).mean(), 3), "| ALS worse", round((a_ < p_).mean(), 3))
```
<!--output-->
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

```python hide
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.9), sharey=True)
order = list(by_customer)
for a, (col, title) in zip(ax, (("ndcg", "NDCG@10"), ("recall", "recall@10"))):
    means = np.array([by_customer[n][col].mean() for n in order])
    ci = np.array([bootstrap_ci(by_customer[n][col].values) for n in order])
    colors = [MUTED, ORANGE, AQUA, BLUE, BLUE, VIOLET, RED]
    a.barh(range(len(order)), means, xerr=[means - ci[:, 0], ci[:, 1] - means], color=colors, capsize=3, ecolor=style.INK2)
    a.set_yticks(range(len(order))); a.set_yticklabels(order); a.invert_yaxis(); a.set_xlabel(title + " on the test set (with 95% CI)")
    for i, v in enumerate(means):
        a.text(ci[i, 1] + 0.004, i, f"{v:.3f}", va="center", fontsize=9, color=style.INK2)
    a.set_xlim(0, means.max() * 1.35)
plt.tight_layout(); plt.savefig("figures/ch07-model-comparison.png", dpi=200, bbox_inches="tight"); plt.close()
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

```python hide
R1, R2 = drifting_world()
Rall = ((R1 + R2) > 0).astype(float).tocsr()
d_s = split(Rall, seed=3, test_share=0.25, val_share=0.0001)
T2 = (R2 - R2.multiply(R1)).tocsr(); T2.eliminate_zeros()
us2 = np.where(np.asarray(T2.sum(axis=1)).ravel() >= 1)[0]
mods = {"Popularity": popularity_scores, "Product neighbors": lambda R: item_neighbor_scores(R, 20, 10), "Implicit ALS": lambda R: als_scores(R, k=4, lam=30, alpha=8.0, n_iter=8)}
res_drift = {}
for name, f in mods.items():
    a = summary(evaluate(f(d_s["R_trainval"]), d_s["R_trainval"], d_s["test"], d_s["users"]))
    b = summary(evaluate(f(R1.tocsr()), R1.tocsr(), T2, us2))
    res_drift[name] = (a.recall, b.recall)
tab_drift = pd.DataFrame(res_drift, index=["random split", "time split"]).T.rename_axis("method")
print(tab_drift.round(3).to_string())
print("purchases in period 1:", int(R1.nnz), "| period 2:", int(R2.nnz), "| customers evaluated (random):", len(d_s["users"]), "| (time):", len(us2))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
x = np.arange(3); w = 0.36
ax.bar(x - w / 2, tab_drift["random split"], w, color=ORANGE, label="random split")
ax.bar(x + w / 2, tab_drift["time split"], w, color=BLUE, label="time split")
for xi, (a_, b_) in zip(x, tab_drift.values):
    ax.text(xi - w / 2, a_ + 0.006, f"{a_:.2f}", ha="center", fontsize=9); ax.text(xi + w / 2, b_ + 0.006, f"{b_:.2f}", ha="center", fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(tab_drift.index); ax.set_ylabel("recall@10"); ax.set_ylim(0, 0.5); ax.legend(frameon=False, loc="upper left")
ax.set_title("A changing world: what the random split hides")
plt.tight_layout(); plt.savefig("figures/ch07-random-vs-time.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
                   random split  time split
method                                     
Popularity                0.328       0.221
Product neighbors         0.397       0.259
Implicit ALS              0.398       0.260
purchases in period 1: 11406 | period 2: 14992 | customers evaluated (random): 1986 | (time): 2000
```

```python hide-code
print(tab_drift.round(3).to_string())
```
<!--output-->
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

```python hide
cat = prod["category"].to_numpy()
pop_share = np.asarray(Rtv.sum(axis=0)).ravel(); pop_share = pop_share / pop_share.sum()
top10_pop = set(np.argsort(-pop_share)[:10])
rows = []
for name, df in by_customer.items():
    L = np.vstack(df["recommended"].values)
    cover = len(np.unique(L)) / 150
    novel = (-np.log2(pop_share[L])).mean()
    share_top = np.mean([[i in top10_pop for i in row] for row in L])
    div = np.mean([np.mean([cat[a] != cat[b] for ia, a in enumerate(row) for b in row[ia + 1:]]) for row in L])
    rows.append({"method": name, "NDCG@10": df["ndcg"].mean(), "coverage": cover, "novelty (bits)": novel, "share of the 10 most popular": share_top, "diversity": div})
tab_beyond = pd.DataFrame(rows)
print(tab_beyond.round(3).to_string(index=False))
```
<!--output-->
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

```python hide-code
print(tab_beyond.round(3).to_string(index=False))
```
<!--output-->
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

```python hide
rng7 = np.random.default_rng(21)
Rc = R.tocsr(); n_bought = np.asarray(Rc.sum(axis=1)).ravel()
eligible = np.where(n_bought >= 11)[0]
cold = np.sort(rng7.choice(eligible, len(eligible) // 4, replace=False))
R_tr = Rc.tolil(); R_tr[cold, :] = 0; R_tr = R_tr.tocsr(); R_tr.eliminate_zeros()
S_it = cosine_columns(R_tr)
U_f, V_f = implicit_als(R_tr, k=k_f, lam=lam_f, alpha=8.0, n_iter=10, seed=0)
pop_tr = popularity_scores(R_tr)[0]
revealed = {m: [] for m in (0, 1, 2, 3, 5, 8)}
res_cold = {name: [] for name in ("Popularity", "Product neighbors", "Implicit ALS")}
for m in revealed:
    L_r, C_r, L_c, C_c = [], [], [], []
    S_p = np.zeros((3000, 150)); S_i = np.zeros((3000, 150)); S_a = np.zeros((3000, 150))
    for u in cold:
        items = rng7.permutation(Rc.indices[Rc.indptr[u]:Rc.indptr[u + 1]])
        seen, targets = items[:m], items[m:]
        L_r += [u] * len(seen); C_r += list(seen); L_c += [u] * len(targets); C_c += list(targets)
        S_p[u] = pop_tr
        if m == 0:
            S_i[u] = pop_tr; S_a[u] = pop_tr
        else:
            S_i[u] = S_it[seen].sum(axis=0); S_a[u] = customer_vector(V_f, seen, lam=lam_f, alpha=8.0) @ V_f.T
    Rv_ = sp.csr_matrix((np.ones(len(C_r)), (L_r, C_r)), shape=(3000, 150)); Cb = sp.csr_matrix((np.ones(len(C_c)), (L_c, C_c)), shape=(3000, 150))
    for name, S_ in (("Popularity", S_p), ("Product neighbors", S_i), ("Implicit ALS", S_a)):
        res_cold[name].append(evaluate(S_, Rv_, Cb, cold)["recall"].mean())
tab_cold = pd.DataFrame(res_cold, index=list(revealed)).rename_axis("known purchases")
print(tab_cold.round(3).to_string())
print("eligible customers:", len(eligible), "| simulated new customers:", len(cold))
```
<!--output-->
```text
                 Popularity  Product neighbors  Implicit ALS
known purchases                                             
0                     0.198              0.198         0.198
1                     0.201              0.197         0.210
2                     0.208              0.237         0.240
3                     0.209              0.259         0.248
5                     0.216              0.269         0.274
8                     0.224              0.293         0.294
eligible customers: 1000 | simulated new customers: 250
```

```python hide-code
print(tab_cold.round(3).to_string())
```
<!--output-->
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

```python hide
new_p = np.where(prod["is_new"].to_numpy() == 1)[0]; old_p = np.where(prod["is_new"].to_numpy() == 0)[0]
F_cat = pd.get_dummies(prod["category"], dtype=float).to_numpy()
lp = np.log(prod["price"].to_numpy()); F_full = np.hstack([F_cat, ((lp - lp.mean()) / lp.std())[:, None]])
Ra = Rc[:, old_p]; Rn = Rc[:, new_p].toarray() > 0
targets_u = np.where(Rn.sum(axis=1) >= 1)[0]
def make_profile(F, R_):
    n = np.asarray(R_.sum(axis=1)).ravel(); n[n == 0] = 1
    P = (R_ @ F[old_p]) / n[:, None]
    return P
def cos_scores(P, F):
    nP = np.linalg.norm(P, axis=1, keepdims=True); nP[nP == 0] = 1
    nF = np.linalg.norm(F, axis=1, keepdims=True); nF[nF == 0] = 1
    return (P / nP) @ (F / nF).T
S_content = cos_scores(make_profile(F_full, Ra), F_full[new_p])[targets_u]
S_cat = cos_scores(make_profile(F_cat, Ra), F_cat[new_p])[targets_u]
rng8 = np.random.default_rng(8)
S_rand = rng8.random(S_content.shape)
Y = Rn[targets_u]
def new_product_metrics(S, Y, k=5):
    rec, aucs = [], []
    for s, y in zip(S, Y):
        order = np.argsort(-s, kind="stable")[:k]
        rec.append(y[order].sum() / y.sum())
        pos, neg = s[y], s[~y]
        aucs.append(((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()) if len(neg) else np.nan)
    return np.mean(rec), np.nanmean(aucs)
res_new = {name: new_product_metrics(S_, Y) for name, S_ in (("Random", S_rand), ("Category only", S_cat), ("Category and price", S_content))}
tab_new = pd.DataFrame(res_new, index=["recall@5 among the 26 new", "AUC per customer"]).T
print(tab_new.round(3).to_string())
print("customers who bought at least one recent product:", len(targets_u), "| purchases of recent products:", int(Y.sum()), "| mean per customer", round(Y.sum() / len(targets_u), 2))
```
<!--output-->
```text
                    recall@5 among the 26 new  AUC per customer
Random                                  0.195             0.498
Category only                           0.296             0.617
Category and price                      0.290             0.592
customers who bought at least one recent product: 2348 | purchases of recent products: 5503 | mean per customer 2.34
```

```python hide-code
print(tab_new.round(3).to_string())
```
<!--output-->
```text
                    recall@5 among the 26 new  AUC per customer
Random                                  0.195             0.498
Category only                           0.296             0.617
Category and price                      0.290             0.592
```

```python hide
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.9))
for name, col in (("Popularity", MUTED), ("Product neighbors", BLUE), ("Implicit ALS", RED)):
    ax[0].plot(tab_cold.index, tab_cold[name], "o-", color=col, label=name)
ax[0].set_xlabel("number of known purchases of the new customer"); ax[0].set_ylabel("recall@10"); ax[0].legend(frameon=False, loc="upper left", fontsize=9)
ax[0].set_title("New customer")
names_n = list(tab_new.index); vals = tab_new.iloc[:, 0].values
ax[1].bar(range(3), vals, color=[MUTED, AQUA, VIOLET]); ax[1].set_xticks(range(3)); ax[1].set_xticklabels(names_n)
ax[1].axhline(5 / 26, color=RED, ls="--", lw=1.2, label="expected value by chance: 5/26")
for i, v in enumerate(vals):
    ax[1].text(i, v + 0.006, f"{v:.3f}", ha="center", fontsize=9)
ax[1].set_ylabel("recall@5 among the 26 recent products"); ax[1].set_ylim(0, max(vals) * 1.3); ax[1].legend(frameon=False, loc="upper left", fontsize=9); ax[1].set_title("New product")
plt.tight_layout(); plt.savefig("figures/ch07-cold-start.png", dpi=200, bbox_inches="tight"); plt.close()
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

```python hide
policies = {"sales only": (0.0, False), "sales + 20% random": (0.2, False), "purchase rate + 20% random": (0.2, True), "purchase rate only": (0.0, True)}
seeds = range(8)
tracking = {name: pd.concat([feedback_loop(e, t, seed=s) for s in seeds]).groupby("round").mean() for name, (e, t) in policies.items()}
final = pd.DataFrame({name: df.iloc[-1] for name, df in tracking.items()}).T[["top5_share", "products_bought", "true_correlation", "best_displayed"]]
final.columns = ["share of 5 products", "products bought (of 60)", "correlation with real appeal", "best products displayed (of 5)"]
print(final.round(2).to_string())
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.9))
for (name, df), col, ls, lw in zip(tracking.items(), (RED, ORANGE, AQUA, BLUE), ("-", "--", "-", "-"), (3.2, 1.8, 2.0, 2.0)):
    ax[0].plot(df.index, df["true_correlation"], color=col, ls=ls, lw=lw, label=name)
    ax[1].plot(df.index, df["best_displayed"], color=col, ls=ls, lw=lw, label=name)
ax[0].set_ylabel("correlation of sales and real appeal"); ax[1].set_ylabel("number of the 5 best products displayed")
for a in ax: a.set_xlabel("round")
ax[1].legend(frameon=False, fontsize=9, loc="center right")
ax[0].set_title("What the system learns"); ax[1].set_title("What it puts on display")
plt.tight_layout(); plt.savefig("figures/ch07-feedback-loop.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
                            share of 5 products  products bought (of 60)  correlation with real appeal  best products displayed (of 5)
sales only                                 0.96                    47.25                          0.78                            0.50
sales + 20% random                         0.78                    59.62                          0.82                            0.50
purchase rate + 20% random                 0.83                    59.62                          0.94                            4.62
purchase rate only                         0.80                    45.88                          0.99                            4.88
```

```python hide-code
print(final.round(2).to_string())
```
<!--output-->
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
