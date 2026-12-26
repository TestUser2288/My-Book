# Chapter 3: Multivariate Analysis — exercises and applications

> 🧭 This workbook chapter goes with chapter 3 of the book (PCA, factor analysis, clustering, and the optional sections on correspondence analysis and discriminant analysis). The **applications** go through, with the full code, the studies that the book summarizes; the **exercises** (14, from ⭐ to ⭐⭐⭐) have solutions at the end. The data are `satisfaction_survey.csv` and `customers.csv` from the `data/` folder, entirely simulated. Each application reloads its data. Run the code in order the first time: the imports are made only once, and solutions 3.4, 3.10 and 3.12 reuse variables from solutions 3.3 and 3.9.

## Applications

> 🧭 The applications go step by step, with the full code, through the studies that the book only summarizes. The functions written in one application may be reused later in the workbook.

### Application 3.1 — A satisfaction index for each respondent

*Section 3.1 of the book.*

**Context.** The owner wanted "one or two numbers per customer" instead of the eight ratings of the questionnaire. The first two components of a PCA are those numbers. It remains to check that they say something about buying behavior.

**Step 1: the PCA on the eight standardized ratings.** We impose a sign convention (the largest loading of each axis is positive), so that a "high score" means a "more satisfied customer".

```python
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

q = pd.read_csv("data/satisfaction_survey.csv")
c = pd.read_csv("data/customers.csv")
items = [f"q{j}" for j in range(1, 9)]
Z = (q[items] - q[items].mean()) / q[items].std()

pca = PCA(n_components=2).fit(Z)
sign = np.sign(pca.components_[np.arange(2), np.abs(pca.components_).argmax(axis=1)])
V = pca.components_.T * sign                       # directions, with the sign imposed
scores = pd.DataFrame(Z.to_numpy() @ V, columns=["PC1", "PC2"])
print("shares of variance:", pca.explained_variance_ratio_.round(3))
```
<!--output-->
```text
shares of variance: [0.35  0.237]
```

**Step 2: read the axes.** For standardized variables, the correlation of a question with a component is $v_{ij}\sqrt{\lambda_j}$.

```python
loadings = pd.DataFrame(V * np.sqrt(pca.explained_variance_), index=items, columns=["PC1", "PC2"])
print(loadings.round(2).T.to_string())
```
<!--output-->
```text
       q1    q2    q3    q4    q5    q6    q7    q8
PC1  0.56  0.52  0.57  0.48  0.68  0.64  0.64  0.61
PC2  0.58  0.54  0.51  0.47 -0.45 -0.39 -0.48 -0.44
```

**Step 3: link the scores to behavior.** We join the scores to the customer file and compare the mean scores of the customers who bought again and of those who did not.

```python
scores["customer_id"] = q["customer_id"].to_numpy()
merged = scores.merge(c[["customer_id", "repurchase_12m", "tenure_months", "average_order"]], on="customer_id")
print(merged.groupby("repurchase_12m")[["PC1", "PC2"]].mean().round(2).to_string())
print()
print(merged[["PC1", "PC2", "tenure_months", "average_order"]].corr().round(2).loc[["PC1", "PC2"]].to_string())
```
<!--output-->
```text
                 PC1   PC2
repurchase_12m            
0              -0.47 -0.11
1               0.46  0.10

     PC1  PC2  tenure_months  average_order
PC1  1.0 -0.0           0.14           0.21
PC2 -0.0  1.0          -0.09           0.13
```

**Reading the results.** The first component is an **overall satisfaction**: all the questions have the same sign on it. Its mean score is clearly higher among the customers who buy again. The second contrasts products and service. It barely separates the repurchases (a gap of about 0.2 for a standard deviation of 1.4), but its correlations with the average order value (weakly positive) and with tenure (weakly negative) have opposite signs. The two dimensions therefore seem to play distinct roles, which factor analysis (application 3.2) will help to untangle.

> **Going further.** Redo step 3 with the "products" and "service" parts computed as the means of `q1`–`q4` and of `q5`–`q8`: do you find the same tendencies as with PC1 and PC2?

### Application 3.2 — Two measurement scales and their link with behavior

*Section 3.2 of the book.*

**Context.** The practical goal of a factor analysis of a questionnaire is to build **scales**: a "products" score and a "service" score, each the mean of the questions in its group. We must then check that they are consistent (Cronbach's alpha) and see what they are good for.

**Step 1: Cronbach's alpha.** For $k$ questions, $\alpha=\frac{k}{k-1}\bigl(1-\frac{\sum\operatorname{Var}(x_i)}{\operatorname{Var}(\sum x_i)}\bigr)$.

```python
q = pd.read_csv("data/satisfaction_survey.csv")
c = pd.read_csv("data/customers.csv")

def cronbach_alpha(D):
    D = np.asarray(D, dtype=float)
    k = D.shape[1]
    return k / (k - 1) * (1 - D.var(axis=0, ddof=1).sum() / D.sum(axis=1).var(ddof=1))

products, service = q[["q1", "q2", "q3", "q4"]], q[["q5", "q6", "q7", "q8"]]
print("alpha, products scale   :", round(cronbach_alpha(products), 3))
print("alpha, service scale    :", round(cronbach_alpha(service), 3))
print("alpha of the 8 questions:", round(cronbach_alpha(q[[f"q{j}" for j in range(1, 9)]]), 3))
```
<!--output-->
```text
alpha, products scale   : 0.741
alpha, service scale    : 0.784
alpha of the 8 questions: 0.732
```

**Step 2: build the two scores and measure their correlation.**

```python
scores = pd.DataFrame({"customer_id": q["customer_id"], "product_score": products.mean(axis=1),
                       "service_score": service.mean(axis=1)})
print("correlation between the two scales:", round(scores["product_score"].corr(scores["service_score"]), 3))
```
<!--output-->
```text
correlation between the two scales: 0.19
```

**Step 3: link the scales to the behavior** of the customers who have placed an order.

```python
f = scores.merge(c[["customer_id", "repurchase_12m", "average_order", "tenure_months", "orders_per_year", "age"]], on="customer_id")
f = f[f["average_order"] > 0]
target = ["average_order", "tenure_months", "orders_per_year", "age"]
print(f[["product_score", "service_score"] + target].corr().round(2).loc[["product_score", "service_score"], target].to_string())
print()
print(f.groupby("repurchase_12m")[["product_score", "service_score"]].mean().round(2).to_string())
```
<!--output-->
```text
               average_order  tenure_months  orders_per_year   age
product_score           0.24           0.04             0.20  0.03
service_score           0.09           0.16             0.16 -0.00

                product_score  service_score
repurchase_12m                              
0                        3.46           3.41
1                        3.80           3.68
```

**Reading the results.** Both scales are consistent (alphas of 0.74 and 0.78, above the 0.7 benchmark). Their correlation (0.19) is weaker than that of the underlying factors (0.30): this is **attenuation by measurement error**. The "products" score is the one more correlated with the average order value, the "service" score with tenure; the customers who buy again are more satisfied on both counts. These correlations are modest (0.24 at most) and prove no causality.

> **Going further.** Alpha increases with the number of questions: compute the alpha of the "products" scale after removing each question in turn. Which one is the least useful?

### Application 3.3 — Segmenting the customers: k-means written by hand, choice of k, stability

*Section 3.3 of the book.*

**Context.** The owner would like to know whether her customers form "families". We write the k-means algorithm, check that it finds clusters that really exist, then run it on the real customers and ask honestly whether their clusters exist.

**Step 1: the full algorithm** (Lloyd, k-means++ initialization, several restarts).

```python
def kmeans(X, k, rng, n_init=10, max_iter=100):
    best = None
    for _ in range(n_init):
        centers = [X[rng.integers(len(X))]]                                   # k-means++
        for _ in range(k - 1):
            d2 = ((X[:, None, :] - np.array(centers)[None, :, :]) ** 2).sum(axis=2).min(axis=1)
            centers.append(X[rng.choice(len(X), p=d2 / d2.sum())])
        centers = np.array(centers)
        for iteration in range(max_iter):
            d = ((X[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
            labels = d.argmin(axis=1)                                         # assignment
            new = np.array([X[labels == j].mean(axis=0) if (labels == j).any() else centers[j]
                            for j in range(k)])
            if np.allclose(new, centers):
                break
            centers = new                                                     # update
        W = ((X - centers[labels]) ** 2).sum()
        if best is None or W < best["W"]:
            best = {"W": W, "labels": labels, "centers": centers}
    return best
```

**Step 2: a dataset with real clusters.** Three simulated profiles (occasional, loyal, gifts), described by the number of orders and the average order value.

```python
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

rng = np.random.default_rng(11)
profiles = {"occasional": (300, (1.5, 35), (0.7, 8)), "loyal": (200, (6.0, 50), (1.4, 10)),
            "gifts": (100, (3.0, 110), (0.9, 15))}
chunks, truth = [], []
for number, (name, (n_p, means, sds)) in enumerate(profiles.items()):
    chunks.append(rng.normal(means, sds, size=(n_p, 2)))
    truth += [number] * n_p
sim = np.vstack(chunks)
sim[:, 0] = np.clip(sim[:, 0], 0, None)
truth = np.array(truth)
Zs = (sim - sim.mean(axis=0)) / sim.std(axis=0)

result = kmeans(Zs, 3, np.random.default_rng(0))
km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(Zs)
print("inertia: my k-means =", round(result["W"], 1), "| scikit-learn =", round(km.inertia_, 1))
print("adjusted Rand index against the true profiles:", round(adjusted_rand_score(truth, result["labels"]), 3))
```
<!--output-->
```text
inertia: my k-means = 188.1 | scikit-learn = 188.1
adjusted Rand index against the true profiles: 0.941
```

**Step 3: choose k.** For each $k$, the within-cluster variance $W$ (the elbow) and the average silhouette.

```python
rows = []
for k in range(1, 8):
    r = kmeans(Zs, k, np.random.default_rng(0))
    sil = silhouette_score(Zs, r["labels"]) if k > 1 else np.nan
    rows.append({"k": k, "W": r["W"], "average silhouette": sil})
print(pd.DataFrame(rows).set_index("k").round(3).to_string())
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

**Step 4: the real customers.** We keep the customers who have placed an order, described by four standardized variables.

```python
c = pd.read_csv("data/customers.csv")
act = c[c["orders_per_year"] > 0].copy()
var = ["orders_per_year", "average_order", "tenure_months", "age"]
Zc = ((act[var] - act[var].mean()) / act[var].std()).to_numpy()

rows = []
for k in range(1, 9):
    r = kmeans(Zc, k, np.random.default_rng(0), n_init=5)
    sil = silhouette_score(Zc, r["labels"]) if k > 1 else np.nan
    rows.append({"k": k, "W": r["W"], "average silhouette": sil})
print("customers kept:", len(act), "of", len(c))
print(pd.DataFrame(rows).set_index("k").round(3).to_string())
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

**Step 5: describe four segments, then test their stability.**

```python
r4 = kmeans(Zc, 4, np.random.default_rng(0), n_init=10)
act["segment"] = r4["labels"]
profile = act.groupby("segment").agg(size=("customer_id", "size"), orders=("orders_per_year", "mean"),
                                     order_value=("average_order", "mean"), tenure=("tenure_months", "mean"),
                                     age=("age", "mean")).round(1)
print(profile.sort_values("order_value").to_string())
```
<!--output-->
```text
         size  orders  order_value  tenure   age
segment                                         
3         695     3.2         46.8    16.8  28.8
1         282     4.0         63.0    52.9  36.6
2         237    11.2         67.9    20.8  34.3
0         526     3.4         76.4    17.5  45.4
```

```python
def stability(X, k, ref, rng, B=30):
    ari = []
    for _ in range(B):
        idx = rng.integers(0, len(X), len(X))                                  # bootstrap sample
        r = kmeans(X[idx], k, rng, n_init=3)
        d = ((X[:, None, :] - r["centers"][None, :, :]) ** 2).sum(axis=2)       # assign ALL the customers
        ari.append(adjusted_rand_score(ref, d.argmin(axis=1)))
    return np.mean(ari), np.min(ari)

print("simulated customers (k = 3): mean and minimum ARI =", np.round(stability(Zs, 3, result["labels"], np.random.default_rng(1)), 3))
print("real customers (k = 4)     : mean and minimum ARI =", np.round(stability(Zc, 4, r4["labels"], np.random.default_rng(1)), 3))
```
<!--output-->
```text
simulated customers (k = 3): mean and minimum ARI = [0.994 0.985]
real customers (k = 4)     : mean and minimum ARI = [0.864 0.51 ]
```

**Reading the results.** On the simulated customers, the elbow and the silhouette (highest at $k=3$) find the right number of clusters, and stability is almost perfect. On the real customers, there is neither an elbow nor a silhouette above 0.25: the segments obtained (young with small orders, older with large orders, regulars, long-standing customers) are **convenient slices** of a continuous cloud. They are useful for choosing a message, but they are not "types" of customers. Nor does their stability (good on average, bad in the worst case) prove that these clusters exist.

> **Going further.** Redo step 4 with only two variables (number of orders and average order value): compare the silhouette with that of a cloud without clusters (exercise 3.12).

### Application 3.4 — Mapping associations: CA and MCA

*Section 3.4 of the book.*

**Context.** How do you "draw" the link between categorical variables (channel, order tier, city…)? Correspondence analysis (CA) turns a contingency table into a map; MCA extends the idea to several variables. We write the method (an SVD of the standardized residuals), then apply it to a real link and to a nonexistent one.

**Step 1: the channel × order tier contingency table.**

```python
from scipy import stats

c = pd.read_csv("data/customers.csv")
a = c[c["orders_per_year"] > 0].copy()
a["order_tier"] = pd.qcut(a["average_order"], 4, labels=["T1 very small", "T2 small", "T3 large", "T4 very large"])
a["age_group"] = pd.cut(a["age"], [0, 29, 39, 200], labels=["under 30", "30-39", "40 and over"])

N = pd.crosstab(a["acquisition_channel"], a["order_tier"])
chi2, p, df, _ = stats.chi2_contingency(N, correction=False)
print(N.to_string())
print(f"chi-squared = {chi2:.1f}, df = {df}, chi-squared / n = {chi2 / N.values.sum():.4f}")
```
<!--output-->
```text
order_tier           T1 very small  T2 small  T3 large  T4 very large
acquisition_channel                                                  
Shop                            46        93       126            184
Social                         258       184       158             87
Website                        132       157       152            163
chi-squared = 180.7, df = 6, chi-squared / n = 0.1038
```

**Step 2: the method.** The squared norm of the standardized residuals $S_{ij}=(p_{ij}-r_ic_j)/\sqrt{r_ic_j}$ is $\chi^2/n$; their SVD gives the axes.

```python
def correspondence_analysis(N):
    N = np.asarray(N, dtype=float)
    P = N / N.sum()
    r, cc = P.sum(axis=1), P.sum(axis=0)
    S = (P - np.outer(r, cc)) / np.sqrt(np.outer(r, cc))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    F = (U / np.sqrt(r)[:, None]) * sv             # principal coordinates of the rows
    G = (Vt.T / np.sqrt(cc)[:, None]) * sv         # principal coordinates of the columns
    return {"inertia": sv**2, "F": F, "G": G}

print("2x2 example:", correspondence_analysis([[30, 10], [10, 30]])["inertia"].round(4))
ca = correspondence_analysis(N.values)
print("inertia per axis:", ca["inertia"].round(4), "| sum:", ca["inertia"].sum().round(4))
```
<!--output-->
```text
2x2 example: [0.25 0.  ]
inertia per axis: [0.1031 0.0007 0.    ] | sum: 0.1038
```

**Step 3: read the map.** Coordinates of the channels, then of the tiers, on the first two axes.

```python
row_points = pd.DataFrame(ca["F"][:, :2], index=N.index, columns=["axis 1", "axis 2"])
col_points = pd.DataFrame(ca["G"][:, :2], index=N.columns, columns=["axis 1", "axis 2"])
print(pd.concat([row_points, col_points]).round(3).to_string())
```
<!--output-->
```text
               axis 1  axis 2
Shop            0.448  -0.026
Social         -0.354  -0.015
Website         0.070   0.036
T1 very small  -0.440  -0.024
T2 small       -0.090   0.046
T3 large        0.079  -0.010
T4 very large   0.452  -0.012
```

**Step 4: the opposite experiment**, with two variables that have no link at all (channel and city): a map always looks as if it is saying something.

```python
N2 = pd.crosstab(a["acquisition_channel"], a["city"])
chi2_b, p_b, df_b, _ = stats.chi2_contingency(N2, correction=False)
ca2 = correspondence_analysis(N2.values)
print(f"channel x city: chi-squared = {chi2_b:.1f}, df = {df_b}, p = {p_b:.2f}")
print("total inertia:", round(chi2_b / N2.values.sum(), 4), "| share of axis 1:", f"{100 * ca2['inertia'][0] / ca2['inertia'].sum():.0f}%")
```
<!--output-->
```text
channel x city: chi-squared = 8.1, df = 10, p = 0.62
total inertia: 0.0047 | share of axis 1: 74%
```

**Step 5: the MCA** on six categorical variables (complete indicator matrix), with Benzécri's correction.

```python
cols = ["acquisition_channel", "city", "age_group", "order_tier", "welcome_offer", "repurchase_12m"]
D = pd.get_dummies(a[cols].astype(str), dtype=float)
Q_, J = len(cols), D.shape[1]
mca = correspondence_analysis(D.values)
lam = mca["inertia"]
kept = lam[lam > 1 / Q_]
corrected = (Q_ / (Q_ - 1)) ** 2 * (kept - 1 / Q_) ** 2
print("total inertia =", lam.sum().round(4), "| (J - Q) / Q =", round((J - Q_) / Q_, 4))
print("raw shares of the first two axes (%):", (100 * lam[:2] / lam.sum()).round(1))
print("corrected shares, Benzécri (%)      :", (100 * corrected[:2] / corrected.sum()).round(1))
```
<!--output-->
```text
total inertia = 2.3333 | (J - Q) / Q = 2.3333
raw shares of the first two axes (%): [10.1  8.4]
corrected shares, Benzécri (%)      : [77.7 15.1]
```

**Reading the results.** The channel–order value link is massively significant ($\chi^2/n\approx0.10$) and lies almost entirely on the first axis: Social on one side with the small orders, the shop on the other with the large ones. No channel–city link is detected (p = 0.62), and yet the map gives "74%" to axis 1: a percentage of inertia never proves anything; look at the total inertia and the test first. In MCA, the total inertia is always $(J-Q)/Q$ ($2.33$ here) and the raw percentages are low by construction; Benzécri's correction gives a more realistic picture.

> **Going further.** Compute the contributions of each variable to the axes of the MCA (that of category $j$ to axis $k$ is $c_j G_{jk}^2/\sigma_k^2$): which variable builds axis 2?

### Application 3.5 — Predicting repurchase with discriminant analysis

*Section 3.5 of the book.*

**Context.** We know the groups (repurchase or not) and want to classify new customers from their satisfaction scores and their age. We write LDA, compare it with `scikit-learn` and with QDA on test data, then with logistic regression.

**Step 1: prepare the data** and set aside 362 respondents for the test.

```python
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis, QuadraticDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score

q = pd.read_csv("data/satisfaction_survey.csv")
c = pd.read_csv("data/customers.csv")
q["product_score"] = q[["q1", "q2", "q3", "q4"]].mean(axis=1)
q["service_score"] = q[["q5", "q6", "q7", "q8"]].mean(axis=1)
d = q[["customer_id", "product_score", "service_score"]].merge(c[["customer_id", "age", "repurchase_12m"]], on="customer_id")

X = d[["product_score", "service_score", "age"]].to_numpy()
y = d["repurchase_12m"].to_numpy()
order = np.random.default_rng(5).permutation(len(d))
train, test = order[:850], order[850:]
print("training:", len(train), "| test:", len(test))
```
<!--output-->
```text
training: 850 | test: 362
```

**Step 2: LDA in three functions.** Estimate (priors, means, pooled within-group covariance), compute the scores $\delta_k$, deduce the probabilities.

```python
def lda_fit(X, y):
    classes = np.unique(y)
    n, K = len(X), len(classes)
    pi = np.array([(y == k).mean() for k in classes])
    mu = np.array([X[y == k].mean(axis=0) for k in classes])
    Sw = sum((X[y == k] - mu[i]).T @ (X[y == k] - mu[i]) for i, k in enumerate(classes)) / (n - K)
    return classes, pi, mu, Sw

def lda_scores(X, model):
    classes, pi, mu, Sw = model
    Sinv = np.linalg.inv(Sw)
    return np.column_stack([X @ Sinv @ mu[i] - 0.5 * mu[i] @ Sinv @ mu[i] + np.log(pi[i])
                            for i in range(len(classes))])

def lda_probs(X, model):
    s = lda_scores(X, model)
    e = np.exp(s - s.max(axis=1, keepdims=True))          # stabilized softmax
    return e / e.sum(axis=1, keepdims=True)

model = lda_fit(X[train], y[train])
classes, pi, mu, Sw = model
print("priors:", pi.round(3))
print(pd.DataFrame(mu, index=["no repurchase", "repurchase"], columns=["product_score", "service_score", "age"]).round(2).to_string())
```
<!--output-->
```text
priors: [0.499 0.501]
               product_score  service_score    age
no repurchase           3.46           3.42  36.82
repurchase              3.78           3.68  35.60
```

**Step 3: evaluate on the test data**, and compare with the library and with QDA.

```python
proba = lda_probs(X[test], model)
pred = classes[proba.argmax(axis=1)]
lda_sk = LinearDiscriminantAnalysis().fit(X[train], y[train])
qda_sk = QuadraticDiscriminantAnalysis().fit(X[train], y[train])
print("same predictions as scikit-learn:", np.array_equal(pred, lda_sk.predict(X[test])))
print("largest gap between the probabilities:", np.abs(proba[:, 1] - lda_sk.predict_proba(X[test])[:, 1]).max().round(4))
tab = pd.DataFrame({"accuracy (test)": [accuracy_score(y[test], pred), accuracy_score(y[test], qda_sk.predict(X[test]))],
                    "AUC (test)": [roc_auc_score(y[test], proba[:, 1]), roc_auc_score(y[test], qda_sk.predict_proba(X[test])[:, 1])]},
                   index=["LDA", "QDA"])
print(tab.round(3).to_string())
print(pd.crosstab(pd.Series(y[test], name="actual"), pd.Series(pred, name="predicted")).to_string())
```
<!--output-->
```text
same predictions as scikit-learn: True
largest gap between the probabilities: 0.0005
     accuracy (test)  AUC (test)
LDA            0.657       0.705
QDA            0.638       0.708
predicted    0    1
actual             
0          121   55
1           69  117
```

**Step 4: LDA and logistic regression, same boundary, two routes.** The log-odds of LDA are linear, with coefficients $\boldsymbol\beta=\Sigma^{-1}(\boldsymbol\mu_1-\boldsymbol\mu_0)$.

```python
beta = np.linalg.solve(Sw, mu[1] - mu[0])
beta0 = np.log(pi[1] / pi[0]) - 0.5 * (mu[1] + mu[0]) @ beta
logit = LogisticRegression(C=1e6, max_iter=1000).fit(X[train], y[train])       # very large C: no regularization
coef = pd.DataFrame({"LDA (formula)": np.r_[beta0, beta],
                     "LDA (scikit-learn)": np.r_[lda_sk.intercept_, lda_sk.coef_.ravel()],
                     "logistic regression": np.r_[logit.intercept_, logit.coef_.ravel()]},
                    index=["intercept", "product_score", "service_score", "age"])
print(coef.round(3).to_string())
```
<!--output-->
```text
               LDA (formula)  LDA (scikit-learn)  logistic regression
intercept             -3.345              -3.353               -3.341
product_score          0.663               0.664                0.663
service_score          0.401               0.402                0.399
age                   -0.013              -0.013               -0.013
```

**Reading the results.** The rule written by hand reproduces the library's. The accuracy (about two out of three) is better than chance but far from a reliable prediction: repurchase is inherently uncertain and satisfaction is only one of its determinants. QDA does no better than LDA. The three sets of coefficients are almost identical: the same form, estimated differently (generative versus discriminative model).

> **Going further.** Change the prior probabilities (for example 0.7 / 0.3) and watch how the boundary and the confusion matrix move (see the example worked by hand in the book).

## Exercises

> 🧭 Try by hand first (or on paper), then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis. Exercises 3.13 and 3.14 cover the optional sections 3.5 and 3.4 of the book.

### Exercise 3.1 ⭐ — PCA by hand (section 3.1)

Five customers placed $4,\,5,\,6,\,7,\,8$ orders in the year, with average order values of $4,\,3,\,6,\,7,\,5$ tens of dollars respectively. (a) Center the data and compute the covariance matrix. (b) Find its eigenvalues and its unit eigenvectors. (c) What share of the variance does the first component explain? (d) Compute the scores of the five customers on this component. (e) Check with code.

### Exercise 3.2 ⭐ — Reading a scree plot (section 3.1)

A standardized PCA on 5 variables gave the eigenvalues $2.6,\ 1.1,\ 0.7,\ 0.4,\ 0.2$. (a) What is the total variance? (b) Compute the share of variance of each component and the cumulative shares. (c) How many components does the Kaiser rule keep? How many are needed to reach 80% of the variance? (d) Why do the two criteria not give the same answer, and which one do you prefer?

### Exercise 3.3 ⭐ — Units (section 3.1)

In the `customers.csv` table, annual spending is expressed in **cents** instead of dollars. (a) What happens to the share of variance of the first component in a **non-standardized** PCA? (b) And in a **standardized** PCA? Justify, then check with code.

### Exercise 3.4 ⭐⭐ — Properties of the scores (section 3.1)

Let $Z$ be a table of standardized variables, $R$ its correlation matrix, $\lambda_j$ and $\mathbf v_j$ its eigenvalues and eigenvectors, and $\mathbf t_j=Z\mathbf v_j$ the scores. (a) Prove that $\operatorname{Var}(\mathbf t_j)=\lambda_j$ and that $\operatorname{Cov}(\mathbf t_i,\mathbf t_j)=0$ for $i\neq j$. (b) Prove that the correlation between the variable $z_i$ and the score $\mathbf t_j$ is $v_{ij}\sqrt{\lambda_j}$. (c) Check both properties numerically on the five standardized numerical variables of `customers.csv`.

### Exercise 3.5 ⭐⭐ — Reconstruction (section 3.1)

On the eight standardized questions of the questionnaire: (a) how many components are needed to capture at least 80% of the variance? (b) Compute the root mean squared error per cell (RMSE) of the reconstruction with 2 components, and compare it with the error of a **trivial** reconstruction by the mean (that is, with 0 components). (c) Check that the total error is $(n-1)\sum_{j>k}\lambda_j$.

### Exercise 3.6 ⭐⭐ — A one-factor model (section 3.2)

Three questions about delivery speed have the correlations $r_{12}=0.48$, $r_{13}=0.40$, $r_{23}=0.30$. (a) Compute the loadings of a one-factor model, the communalities and the uniquenesses. (b) Which question is the best indicator of the factor? (c) What would happen if $r_{23}$ were $0.15$? What does this mean for the model?

### Exercise 3.7 ⭐⭐ — Invariance under rotation (section 3.2)

The loadings of a two-factor model for four questions are

$$\Lambda=\begin{pmatrix}0.7&0.3\\0.6&0.4\\0.2&0.8\\0.3&0.7\end{pmatrix}.$$

(a) Compute the communalities. (b) We apply a rotation of angle $\theta=30^\circ$: $\Lambda^*=\Lambda T$ with $T=\begin{pmatrix}\cos\theta&-\sin\theta\\\sin\theta&\cos\theta\end{pmatrix}$. Compute $\Lambda^*$ and check that the communalities and the matrix $\Lambda\Lambda^\top$ are unchanged. (c) Why does this prevent us from speaking of "the true value" of a loading?

### Exercise 3.8 ⭐⭐ — Cronbach's alpha (section 3.2)

A scale of three standardized questions has an average correlation of $0.5$ between questions. (a) Compute the variance of the sum of the three questions, then Cronbach's alpha. (b) How many questions with the same average correlation are needed to reach $\alpha\geq0.9$? Recall the Spearman–Brown formula: for standardized questions, $\alpha=\dfrac{k\,\bar r}{1+(k-1)\bar r}$.

### Exercise 3.9 ⭐⭐ — K-means: the local minimum trap (section 3.3)

Six order values (in tens of dollars): $2,\ 3,\ 4,\ 10,\ 12,\ 20$. We look for $k=2$ clusters. (a) Run Lloyd's algorithm from the centers $(2,\,20)$ and compute the final within-cluster variance $W$. (b) Start again from the centers $(2,\,10)$. (c) Compare the two solutions: what do you conclude about the algorithm?

### Exercise 3.10 ⭐⭐ — Silhouette (section 3.3)

For the partition $\{2,3,4\}$ and $\{10,12,20\}$ of exercise 3.9, compute by hand the silhouette of points $4$, $10$ and $20$, then the average silhouette (with code). Which point is the least well classified?

### Exercise 3.11 ⭐⭐ — Linkage criteria (section 3.3)

Four customers $A,B,C,D$ have the following pairwise distances: $AB=2$, $AC=5$, $AD=9$, $BC=3$, $BD=7$, $CD=4.5$. Build by hand the hierarchical clustering tree for **single**, **complete** and **average** linkage, giving the successive merges and their heights. Check with `scipy`.

### Exercise 3.12 ⭐⭐⭐ — Segments, or not? (section 3.3)

The owner wants customer segments based on only two criteria: the number of orders per year and the average order value (customers who have placed an order, standardized variables). (a) Compute the average silhouette of k-means for $k=2,\dots,6$. (b) Assess the stability of the split into $k=3$ (adjusted Rand index between the reference partition and those re-estimated on bootstrap samples). (c) What do you advise the owner? Write her a few sentences, without jargon.

### Exercise 3.13 ⭐⭐ — Discriminant analysis (section 3.5)

"Small" orders average \$40 and "large" orders \$55, with a standard deviation of \$10 in each group, and large orders make up 20% of all orders. (a) Above what amount does Bayes' rule (LDA with one variable) classify an order as "large"? (b) What is the posterior probability that a \$55 order is a large order? (c) Comment: is an order of \$55, equal to the mean of the "large" group, classified in that group?

### Exercise 3.14 ⭐⭐⭐ — Correspondence analysis (section 3.4)

A table crosses the channel (Social, Shop) with three classes of delivery time (short, medium, long):

| | short | medium | long |
|---|---|---|---|
| Social | 40 | 30 | 10 |
| Shop | 10 | 30 | 30 |

(a) Compute $\chi^2$ and the total inertia $\chi^2/n$. (b) How many nontrivial axes will the CA have? (c) Check with code that the sum of the inertias of the axes equals $\chi^2/n$, and say which class of delivery time is most associated with Social.

## Solutions

### Solution 3.1

(a) Means: $\bar x=6$, $\bar y=5$. Deviations: $x_c=(-2,-1,0,1,2)$ and $y_c=(-1,-2,1,2,0)$. Variances: $s_{xx}=10/4=2.5$, $s_{yy}=(1+4+1+4+0)/4=2.5$; covariance: $s_{xy}=(2+2+0+2+0)/4=1.5$. So $S=\begin{pmatrix}2.5&1.5\\1.5&2.5\end{pmatrix}$.

(b) $\det(S-\lambda I)=(2.5-\lambda)^2-1.5^2=0$ gives $\lambda=2.5\pm1.5$, that is, $\lambda_1=4$ and $\lambda_2=1$. For $\lambda_1=4$: $-1.5v_1+1.5v_2=0$, so $\mathbf v_1=(1,1)/\sqrt2$. For $\lambda_2=1$: $\mathbf v_2=(1,-1)/\sqrt2$.

(c) Total variance $=5$; the first component explains $4/5=80\%$ of it.

(d) $t_{i1}=(x_{c,i}+y_{c,i})/\sqrt2$: the sums $x_c+y_c$ are $(-3,-3,1,3,2)$, so the scores are

$$(-3,-3,1,3,2)/\sqrt2\approx(-2.12,\,-2.12,\,0.71,\,2.12,\,1.41).$$

Their variance is indeed $(9+9+1+9+4)/(2\times4)=32/8=4=\lambda_1$ ✓.

```python
import numpy as np
X = np.array([[4, 4], [5, 3], [6, 6], [7, 7], [8, 5]], dtype=float)
Xc = X - X.mean(axis=0)
S = np.cov(Xc, rowvar=False)
w, V = np.linalg.eigh(S)
o = np.argsort(w)[::-1]
w, V = w[o], V[:, o]
print("S =", S.tolist())
print("eigenvalues:", w.round(3), "| shares:", (w / w.sum()).round(3))
print("scores on PC1 (absolute values):", np.abs(Xc @ V[:, 0]).round(2))
```
<!--output-->
```text
S = [[2.5, 1.5], [1.5, 2.5]]
eigenvalues: [4. 1.] | shares: [0.8 0.2]
scores on PC1 (absolute values): [2.12 2.12 0.71 2.12 1.41]
```

### Solution 3.2

(a) For a standardized PCA, the total variance is the number of variables: $5$ (and it is indeed the sum $2.6+1.1+0.7+0.4+0.2=5$). (b) Shares: $52\%$, $22\%$, $14\%$, $8\%$, $4\%$; cumulative: $52,\ 74,\ 88,\ 96,\ 100\%$. (c) Kaiser keeps the eigenvalues $>1$: **two** components ($2.6$ and $1.1$). To reach 80%, **three** are needed (74% with two, 88% with three). (d) The two criteria answer different questions: Kaiser compares each component with "one original variable"; the 80% rule sets a target for how much variance to capture. Here the second component ($1.1$) is only just above the threshold of 1: this is where **parallel analysis** is useful, because it compares with what noise would do (noise often exceeds 1 for the second eigenvalue, as in 3.1.6).

```python
w = np.array([2.6, 1.1, 0.7, 0.4, 0.2])
print("total variance:", w.sum())
print("shares (%)    :", (100 * w / w.sum()).round(0))
print("cumulative (%):", (100 * w.cumsum() / w.sum()).round(0))
print("Kaiser (> 1)  :", int((w > 1).sum()), "| components for 80%:", int(np.argmax(w.cumsum() / w.sum() >= 0.8)) + 1)
```
<!--output-->
```text
total variance: 5.000000000000001
shares (%)    : [52. 22. 14.  8.  4.]
cumulative (%): [ 52.  74.  88.  96. 100.]
Kaiser (> 1)  : 2 | components for 80%: 3
```

### Solution 3.3

(a) Multiplying a variable by 100 multiplies its variance by $10{,}000$: spending, which already dominated, **crushes** everything else. The first component, which already explained $98.8\%$ of the variance in dollars, now explains practically $100\%$ (the code rounds to $1.0$) and points at spending. (b) With standardization, each variable is divided by its standard deviation: **changing the unit changes nothing** (the standardized variable is the same). The shares of variance are identical to those of 3.1.5.

```python
import pandas as pd
c = pd.read_csv("data/customers.csv")
cols = ["age", "orders_per_year", "average_order", "annual_spend", "tenure_months"]
X0 = c[cols].copy()
X1 = X0.copy(); X1["annual_spend"] = X1["annual_spend"] * 100        # in cents

def shares(M, standardize):
    M = (M - M.mean()) / M.std() if standardize else M - M.mean()
    w = np.sort(np.linalg.eigvalsh(np.cov(M.to_numpy(), rowvar=False)))[::-1]
    return w / w.sum()

print("not standardized, dollars:", shares(X0, False)[0].round(5))
print("not standardized, cents  :", shares(X1, False)[0].round(5))
print("standardized, dollars    :", shares(X0, True).round(3))
print("standardized, cents      :", shares(X1, True).round(3))
```
<!--output-->
```text
not standardized, dollars: 0.98789
not standardized, cents  : 1.0
standardized, dollars    : [0.442 0.214 0.194 0.125 0.025]
standardized, cents      : [0.442 0.214 0.194 0.125 0.025]
```

### Solution 3.4

(a) The columns of $Z$ are centered, so

$$\operatorname{Cov}(\mathbf t_i,\mathbf t_j)=\frac1{n-1}\mathbf v_i^\top Z^\top Z\,\mathbf v_j=\mathbf v_i^\top R\,\mathbf v_j=\lambda_j\,\mathbf v_i^\top\mathbf v_j$$

(because $R\mathbf v_j=\lambda_j\mathbf v_j$). The eigenvectors of a symmetric matrix can be chosen orthonormal: $\mathbf v_i^\top\mathbf v_j=\delta_{ij}$. Hence $\operatorname{Cov}(\mathbf t_i,\mathbf t_j)=\lambda_j\delta_{ij}$.

(b) $\operatorname{Cov}(\mathbf z_i,\mathbf t_j)=\frac1{n-1}\mathbf z_i^\top Z\mathbf v_j=(R\mathbf v_j)_i=\lambda_jv_{ij}$. Since $\operatorname{Var}(\mathbf z_i)=1$ and $\operatorname{Var}(\mathbf t_j)=\lambda_j$, the correlation is $\dfrac{\lambda_jv_{ij}}{1\times\sqrt{\lambda_j}}=v_{ij}\sqrt{\lambda_j}$.

(c)

```python
Z = ((X0 - X0.mean()) / X0.std()).to_numpy()
R = np.corrcoef(Z, rowvar=False)
w, V = np.linalg.eigh(R)
o = np.argsort(w)[::-1]
w, V = w[o], V[:, o]
T = Z @ V
print("variances of the scores:", T.var(axis=0, ddof=1).round(4))
print("eigenvalues            :", w.round(4))
corr_scores = np.corrcoef(T, rowvar=False)
print("largest correlation between two different scores:", np.abs(corr_scores - np.eye(5)).max().round(10))
cor_var_comp = np.array([[np.corrcoef(Z[:, i], T[:, j])[0, 1] for j in range(5)] for i in range(5)])
print("cor(variable, component) = v * sqrt(lambda)?", np.allclose(cor_var_comp, V * np.sqrt(w)))
```
<!--output-->
```text
variances of the scores: [2.2115 1.0702 0.9684 0.6256 0.1242]
eigenvalues            : [2.2115 1.0702 0.9684 0.6256 0.1242]
largest correlation between two different scores: 0.0
cor(variable, component) = v * sqrt(lambda)? True
```

### Solution 3.5

(a) We read the cumulative shares: $0.748$ with four components, $0.818$ with five: **five** are needed. That is a lot for eight questions, and it is instructive: here the 80% rule keeps far more components than Kaiser and parallel analysis, which keep two. The questionnaire contains two clear dimensions, but each question also has a large share of variance of its own (3.2). (b) The reconstruction with $k$ components has an error of $(n-1)\sum_{j>k}\lambda_j$; the RMSE per cell is $\sqrt{\text{error}/(np)}$. With $0$ components, we rebuild each cell as $0$ (the mean of the standardized variables) and the error is the total variance $(n-1)p$; the RMSE is then almost exactly $1$ (the standard deviation of the standardized variables). (c) Check with code: with two components, the RMSE falls from $1.000$ to $0.643$, and the total error ($4{,}007.5$) matches the formula exactly.

```python
q = pd.read_csv("data/satisfaction_survey.csv")
Q = q[[f"q{j}" for j in range(1, 9)]]
Zq = ((Q - Q.mean()) / Q.std()).to_numpy()
n, p = Zq.shape
w, V = np.linalg.eigh(np.corrcoef(Zq, rowvar=False))
o = np.argsort(w)[::-1]
w, V = w[o], V[:, o]

cumulative = (w / w.sum()).cumsum()
print("components for at least 80%:", int(np.argmax(cumulative >= 0.8)) + 1, "(cumulative shares:", cumulative.round(3).tolist(), ")")

for k in (0, 2):
    Vk = V[:, :k]
    error = ((Zq - Zq @ Vk @ Vk.T) ** 2).sum()
    print(f"k = {k}: total error = {error:.1f}, theory (n-1) x sum(discarded eigenvalues) = {(n - 1) * w[k:].sum():.1f}, RMSE per cell = {np.sqrt(error / (n * p)):.3f}")
```
<!--output-->
```text
components for at least 80%: 5 (cumulative shares: [0.35, 0.586, 0.675, 0.748, 0.818, 0.887, 0.946, 1.0] )
k = 0: total error = 9688.0, theory (n-1) x sum(discarded eigenvalues) = 9688.0, RMSE per cell = 1.000
k = 2: total error = 4007.5, theory (n-1) x sum(discarded eigenvalues) = 4007.5, RMSE per cell = 0.643
```

### Solution 3.6

(a) $\ell_1^2=\dfrac{r_{12}r_{13}}{r_{23}}=\dfrac{0.48\times0.40}{0.30}=0.64$, so $\ell_1=0.8$; $\ell_2=0.48/0.8=0.6$; $\ell_3=0.40/0.8=0.5$. Communalities: $0.64,\ 0.36,\ 0.25$. Uniquenesses: $0.36,\ 0.64,\ 0.75$. Check: $\ell_2\ell_3=0.30=r_{23}$ ✓. (b) Question 1: the highest loading ($0.8$) and the lowest uniqueness. (c) With $r_{23}=0.15$: $\ell_1^2=0.48\times0.40/0.15=1.28>1$. A communality greater than 1 is **impossible** (it would exceed the variance of the variable, giving a negative uniqueness $1-1.28=-0.28$): this is a **Heywood case**. It signals that the one-factor model is incompatible with these correlations (question 1 is too correlated with the other two, given how weakly they are correlated with each other), or that the sample is too small.

```python
for r23 in (0.30, 0.15):
    l1_squared = 0.48 * 0.40 / r23
    print(f"r23 = {r23}: l1^2 = {l1_squared:.2f}", "-> impossible (Heywood case)" if l1_squared > 1 else f"-> l1 = {np.sqrt(l1_squared):.2f}")
```
<!--output-->
```text
r23 = 0.3: l1^2 = 0.64 -> l1 = 0.80
r23 = 0.15: l1^2 = 1.28 -> impossible (Heywood case)
```

### Solution 3.7

(a) Communalities: $0.49+0.09=0.58$; $0.36+0.16=0.52$; $0.04+0.64=0.68$; $0.09+0.49=0.58$. (b) See the code: $\Lambda^*$ differs from $\Lambda$, but the communalities and $\Lambda\Lambda^\top$ are identical, since $\Lambda^*\Lambda^{*\top}=\Lambda TT^\top\Lambda^\top=\Lambda\Lambda^\top$. (c) Since the fit is strictly the same for every angle, the data **cannot choose** between "the loading of question 1 on factor 1 is $0.70$" and "it is $0.76$": only the rotation convention (varimax, etc.) fixes a value.

```python
Lam = np.array([[0.7, 0.3], [0.6, 0.4], [0.2, 0.8], [0.3, 0.7]])
th = np.deg2rad(30)
T = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
Lam2 = Lam @ T
print("communalities before:", (Lam**2).sum(axis=1).round(3))
print("communalities after :", (Lam2**2).sum(axis=1).round(3))
print("Lambda* =\n", Lam2.round(3))
print("same Lambda Lambda':", np.allclose(Lam @ Lam.T, Lam2 @ Lam2.T))
```
<!--output-->
```text
communalities before: [0.58 0.52 0.68 0.58]
communalities after : [0.58 0.52 0.68 0.58]
Lambda* =
 [[ 0.756 -0.09 ]
 [ 0.72   0.046]
 [ 0.573  0.593]
 [ 0.61   0.456]]
same Lambda Lambda': True
```

### Solution 3.8

(a) The variance of the sum of $k=3$ variables with variance 1 and covariance $0.5$ is $3+3\times2\times0.5=6$. Alpha: $\dfrac{3}{2}\Bigl(1-\dfrac36\Bigr)=0.75$. This agrees with Spearman–Brown: $\dfrac{3\times0.5}{1+2\times0.5}=0.75$ ✓. (b) Solve $\dfrac{0.5k}{1+0.5(k-1)}=0.9$, that is, $0.5k=0.9\,(0.5+0.5k)=0.45+0.45k$, so $0.05k=0.45$ and $k=9$. It takes **nine** questions with an average correlation of $0.5$ to reach $\alpha=0.9$: alpha increases with the length of the scale, which makes any comparison between scales of different lengths delicate.

```python
def alpha_std(k, r): return k * r / (1 + (k - 1) * r)
print("alpha, k = 3:", alpha_std(3, 0.5))
print("k for alpha >= 0.9:", next(k for k in range(2, 50) if alpha_std(k, 0.5) >= 0.9), "| alpha(k = 9) =", round(alpha_std(9, 0.5), 3))
```
<!--output-->
```text
alpha, k = 3: 0.75
k for alpha >= 0.9: 9 | alpha(k = 9) = 0.9
```

### Solution 3.9

(a) Centers $(2,\,20)$. *Assignment*: $2,3,4$ go with $2$; $10$ is $8$ away from $2$ and $10$ away from $20$: it goes with $2$; $12$ is $10$ away from $2$ and $8$ away from $20$: it goes with $20$. Clusters $\{2,3,4,10\}$ and $\{12,20\}$. *Update*: centers $4.75$ and $16$. *Assignment*: $10$ is $5.25$ away from $4.75$ and $6$ away from $16$; $12$ is $7.25$ and $4$ away: nothing changes. The end. The within-cluster variance is

$$W=(2.75^2+1.75^2+0.75^2+5.25^2)+(4^2+4^2)=38.75+32=70.75.$$

(b) Centers $(2,\,10)$: clusters $\{2,3,4\}$ and $\{10,12,20\}$; centers $3$ and $14$; nothing changes after that. $W=(1+0+1)+(16+4+36)=58$. (c) Both runs **converge**, but to two different solutions ($70.75$ and $58$): the second is better. Lloyd's algorithm finds only a **local minimum**, which depends on the initialization: hence the multiple restarts and k-means++.

```python
pts = np.array([2, 3, 4, 10, 12, 20.0])
for init in ([2.0, 20.0], [2.0, 10.0]):
    centers = np.array(init)
    while True:
        g = np.abs(pts[:, None] - centers[None, :]).argmin(axis=1)
        new = np.array([pts[g == j].mean() for j in range(2)])
        if np.allclose(new, centers):
            break
        centers = new
    W = sum(((pts[g == j] - centers[j]) ** 2).sum() for j in range(2))
    print(f"start {init} -> clusters {g.tolist()}, centers {centers.round(2).tolist()}, W = {W:.2f}")
```
<!--output-->
```text
start [2.0, 20.0] -> clusters [0, 0, 0, 0, 1, 1], centers [4.75, 16.0], W = 70.75
start [2.0, 10.0] -> clusters [0, 0, 0, 1, 1, 1], centers [3.0, 14.0], W = 58.00
```

### Solution 3.10

*Point 4* (cluster $\{2,3,4\}$): $a=(2+1)/2=1.5$; $b=(6+8+16)/3=10$; $s=(10-1.5)/10=0.85$. *Point 10* (cluster $\{10,12,20\}$): $a=(2+10)/2=6$; $b=(8+7+6)/3=7$; $s=(7-6)/7\approx0.143$. *Point 20*: $a=(10+8)/2=9$; $b=(18+17+16)/3=17$; $s=(17-9)/17\approx0.471$. Point **10** is the least well classified: it is almost equally far from the two clusters (its own cluster is stretched by the extreme point 20).

```python
from sklearn.metrics import silhouette_samples
s = silhouette_samples(pts.reshape(-1, 1), np.array([0, 0, 0, 1, 1, 1]))
print("silhouettes:", dict(zip(pts.astype(int).tolist(), s.round(3).tolist())))
print("average silhouette:", s.mean().round(3))
```
<!--output-->
```text
silhouettes: {2: 0.875, 3: 0.909, 4: 0.85, 10: 0.143, 12: 0.444, 20: 0.471}
average silhouette: 0.615
```

### Solution 3.11

*Single linkage* (smallest distance between clusters): merge $\{A,B\}$ at $2$; then $\{A,B\}$–$C$ is $\min(5,3)=3$, $\{A,B\}$–$D$ is $\min(9,7)=7$, $C$–$D$ is $4.5$: we merge $C$ with $\{A,B\}$ at height $3$; finally $D$ at height $\min(9,7,4.5)=4.5$. Heights: $2,\,3,\,4.5$ (a **chaining** effect: $A,B,C,D$ link up one after another).

*Complete linkage* (largest distance): $\{A,B\}$ at $2$; then $\{A,B\}$–$C$ is $\max(5,3)=5$, $\{A,B\}$–$D$ is $9$, $C$–$D$ is $4.5$: we merge $\{C,D\}$ at $4.5$; finally $\{A,B\}$–$\{C,D\}$ is $\max(5,9,3,7)=9$. Heights: $2,\,4.5,\,9$.

*Average linkage*: $\{A,B\}$ at $2$; $\{A,B\}$–$C$ is $(5+3)/2=4$, $\{A,B\}$–$D$ is $8$, $C$–$D$ is $4.5$: we merge $C$ with $\{A,B\}$ at $4$; then $D$ at $(9+7+4.5)/3\approx6.83$. Heights: $2,\,4,\,6.83$.

The **three trees differ**: single and average linkage attach $C$ to $\{A,B\}$ (at different heights), while complete linkage prefers to form $\{C,D\}$.

```python
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import squareform
D = np.array([[0, 2, 5, 9], [2, 0, 3, 7], [5, 3, 0, 4.5], [9, 7, 4.5, 0]], dtype=float)
for m in ["single", "complete", "average"]:
    L = linkage(squareform(D), method=m)
    print(f"{m:9s}: merges (indices) = {L[:, :2].astype(int).tolist()}, heights = {L[:, 2].round(3).tolist()}")
```
<!--output-->
```text
single   : merges (indices) = [[0, 1], [2, 4], [3, 5]], heights = [2.0, 3.0, 4.5]
complete : merges (indices) = [[0, 1], [2, 3], [4, 5]], heights = [2.0, 4.5, 9.0]
average  : merges (indices) = [[0, 1], [2, 4], [3, 5]], heights = [2.0, 4.0, 6.833]
```

### Solution 3.12

Parts (a) and (b) are done with code, along with an indispensable point of comparison: the silhouette that a cloud **without any cluster** would obtain, with the same size and strong right skew (log-normal variables, skewed like the number of orders and the average order value). For (c), see the discussion below the code.

```python
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

act = c[c["orders_per_year"] > 0]
Z2 = ((act[["orders_per_year", "average_order"]] - act[["orders_per_year", "average_order"]].mean())
      / act[["orders_per_year", "average_order"]].std()).to_numpy()

# control cloud: same size, skewed (log-normal) and correlated variables, but NO clusters
rng = np.random.default_rng(0)
control = np.exp(rng.multivariate_normal([0, 0], [[0.4, 0.15], [0.15, 0.3]], len(Z2)))
control = (control - control.mean(axis=0)) / control.std(axis=0)

rows = []
for k in range(2, 7):
    sil_real = silhouette_score(Z2, KMeans(n_clusters=k, n_init=10, random_state=0).fit(Z2).labels_)
    sil_control = silhouette_score(control, KMeans(n_clusters=k, n_init=10, random_state=0).fit(control).labels_)
    rows.append({"k": k, "silhouette (customers)": sil_real, "silhouette (cloud without clusters)": sil_control})
print(pd.DataFrame(rows).set_index("k").round(3).to_string())
```
<!--output-->
```text
   silhouette (customers)  silhouette (cloud without clusters)
k                                                             
2                   0.422                                0.511
3                   0.450                                0.496
4                   0.392                                0.420
5                   0.375                                0.416
6                   0.358                                0.390
```

Then the stability of the split into three clusters:

```python
ref = KMeans(n_clusters=3, n_init=10, random_state=0).fit(Z2)
rng = np.random.default_rng(4)
ari = []
for _ in range(30):
    idx = rng.integers(0, len(Z2), len(Z2))
    km = KMeans(n_clusters=3, n_init=3, random_state=int(rng.integers(10**6))).fit(Z2[idx])
    ari.append(adjusted_rand_score(ref.labels_, km.predict(Z2)))
print(f"stability (k = 3): mean ARI = {np.mean(ari):.3f}, minimum = {np.min(ari):.3f}")
```
<!--output-->
```text
stability (k = 3): mean ARI = 0.920, minimum = 0.824
```

(a) The average silhouette of the customers is highest at $k=3$ ($0.450$). This value falls in the "weak structure" zone ($0.25$ to $0.50$), and we might be tempted to conclude that there are three families. But the **control cloud**, which contains **no** clusters, gets a **higher silhouette at every $k$** ($0.511$ at $k=2$, $0.496$ at $k=3$). The explanation: strongly **skewed** variables (a long tail toward large values) lead k-means to cut the cloud into "dense core" / "tail" slices, and the silhouette rewards this split. **The moral: never read a silhouette on its own; you need a comparison value obtained on structureless data.** Here, the customers show no cluster structure beyond what simple skewness produces.

(b) The stability of the split into three clusters is good (mean ARI $0.92$, minimum $0.82$): the partition is reproducible. As in 3.3.5, **stability is not existence**: these are reproducible slices of a continuous cloud.

(c) *Advice to the owner:* "Your customers do not form distinct families based on their number of orders and order value: they are spread along a continuum, with many small customers and a few very big ones. For your follow-ups, you can still use three practical bands (low activity, regular, very active), as long as you see them as convenient markers, not as types of customers that really exist."

### Solution 3.13

(a) The threshold, in dollars, is

$$\frac{40+55}{2}+\frac{10^2}{55-40}\ln\frac{0.8}{0.2}=47.5+6.667\times1.386\approx56.74.$$

(b) The posterior probability, computed by the code, is about $0.435$:

$$\mathbb P(\text{large}\mid55)=\dfrac{0.2\,f_{55}(55)}{0.8\,f_{40}(55)+0.2\,f_{55}(55)}\approx0.435.$$

(c) **No**: although its amount equals the mean of the "large" group, the order is classified as "small" ($0.435<0.5$). Since large orders are four times rarer, it takes a higher amount (above \$56.74) to tip the decision: this is the effect of the prior probability (3.5.1).

```python
from scipy.stats import norm
mu0, mu1, sig, pi0 = 40, 55, 10, 0.8
threshold = (mu0 + mu1) / 2 + sig**2 / (mu1 - mu0) * np.log(pi0 / (1 - pi0))
print(f"decision threshold: ${threshold:.2f}")
for x in (50, 55, 60):
    a = pi0 * norm.pdf(x, mu0, sig); b = (1 - pi0) * norm.pdf(x, mu1, sig)
    print(f"order of ${x}: P(large order | x) = {b / (a + b):.3f}")
```
<!--output-->
```text
decision threshold: $56.74
order of $50: P(large order | x) = 0.267
order of $55: P(large order | x) = 0.435
order of $60: P(large order | x) = 0.620
```

### Solution 3.14

(a) $n=150$; row margins $80$ and $70$; column margins $50$, $60$, $40$. Expected counts: $\frac{80\times50}{150}\approx26.67$, $\frac{80\times60}{150}=32$, $\frac{80\times40}{150}\approx21.33$ for Social, and $23.33$, $28$, $18.67$ for the shop. Then

$$\chi^2=\frac{13.33^2}{26.67}+\frac{2^2}{32}+\frac{11.33^2}{21.33}+\frac{13.33^2}{23.33}+\frac{2^2}{28}+\frac{11.33^2}{18.67}$$

$$\approx6.67+0.13+6.02+7.62+0.14+6.88\approx27.5,$$

and the total inertia is $\chi^2/n\approx0.183$. (b) A $2\times3$ table has $\min(2,3)-1=1$ nontrivial axis. (c) See the code; the class of delivery time closest to the Social channel on the axis is "short" (Social has $50\%$ short delivery times, versus $14\%$ for the shop).

```python
from scipy import stats
N = np.array([[40, 30, 10], [10, 30, 30]], dtype=float)
chi2 = stats.chi2_contingency(N, correction=False)[0]
P = N / N.sum(); r, cc = P.sum(axis=1), P.sum(axis=0)
S = (P - np.outer(r, cc)) / np.sqrt(np.outer(r, cc))
U, sv, Vt = np.linalg.svd(S, full_matrices=False)
F = (U / np.sqrt(r)[:, None]) * sv
G = (Vt.T / np.sqrt(cc)[:, None]) * sv
print("chi-squared =", round(chi2, 2), "| chi-squared / n =", round(chi2 / N.sum(), 4))
print("inertias of the axes:", (sv**2).round(4), "| sum:", (sv**2).sum().round(4))
print("axis 1, rows   :", pd.Series(F[:, 0], index=["Social", "Shop"]).round(3).to_dict())
print("axis 1, columns:", pd.Series(G[:, 0], index=["short", "medium", "long"]).round(3).to_dict())
```
<!--output-->
```text
chi-squared = 27.46 | chi-squared / n = 0.183
inertias of the axes: [0.183 0.   ] | sum: 0.183
axis 1, rows   : {'Social': -0.4, 'Shop': 0.457}
axis 1, columns: {'short': -0.535, 'medium': 0.067, 'long': 0.568}
```
