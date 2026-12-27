## 2.5 ➕ Going further: SVM and kernels, k-nearest neighbors, naive Bayes

> 🧭 **Optional section.** Three classic families, which you will still meet often and which each illustrate a useful idea: the **margin** and the **kernel** trick (SVM), **resemblance** (k-nearest neighbors), the **independence assumption** (naive Bayes). On medium-sized tabular data, boosting generally beats them; they keep their teaching value and, for some problems (little data, text, images, highly structured data), their practical value.

### 2.5.1 Support vector machines (SVM)

**The idea of the margin.** Among all the lines that separate two classes, which one should we choose? The one that leaves **the most room** on either side: the line that maximizes the **margin**, the distance between it and the closest customers. A line pressed against some customers is fragile; a line in the middle of an empty zone is less so. The customers who touch the margin are the **support vectors**: they are the **only** ones that determine the solution (moving a customer far from the margin changes nothing).

When the classes overlap (as they do in almost all real data), we allow violations of the margin, at a penalty. The problem, for a score $f(x)=w^\top x+b$, fits exactly into the framework of section 2.1:

$$\min_{w,b}\ \frac12\|w\|^2+C\sum_{i=1}^n\max\bigl(0,\,1-y_if(x_i)\bigr),$$

that is, the **hinge loss** (section 2.1.1) plus an $\ell_2$ penalty. The parameter $C$ sets the tradeoff: with a large $C$, violations are punished hard (narrow margin, risk of overfitting); with a small $C$, they are tolerated (wide margin, simpler model).

**The kernel trick.** A linear score does not always separate the classes. The trick is to **transform the features** to make the classes separable, then look for a linear boundary there. A tiny example, in dimension 1: seven customers located by a feature $x$, where class 1 is that of the customers close to zero.

| $x$ | −3 | −2 | −1 | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|---|---|
| class | 0 | 0 | 1 | 1 | 1 | 0 | 0 |

On the real line, no threshold separates the 1s from the 0s (the 1s are in the middle). But if we map each $x$ to the point $\varphi(x)=(x,\,x^2)$, the customers of class 1 have $x^2\le1$ and those of class 0 have $x^2\ge4$: the horizontal line $x^2=2.5$ separates them. A **linear boundary in the transformed space** corresponds to a **nonlinear** boundary in the original space.

The miracle is that we never need to compute $\varphi$: the algorithm uses the customers only through their **dot products** $\varphi(x)^\top\varphi(x')$, and a **kernel** $k(x,x')$ computes them directly. For example, the polynomial kernel of degree 2, $k(x,x')=(xx'+1)^2$, corresponds to $\varphi(x)=(x^2,\sqrt2\,x,\,1)$: for $x=2$ and $x'=3$, $k=(6+1)^2=49$ and $\varphi(x)^\top\varphi(x')=36+12+1=49$. The most widely used kernel, the **Gaussian** (RBF) kernel, $k(x,x')=\exp\bigl(-\gamma\|x-x'\|^2\bigr)$, corresponds to a space of *infinite* dimension; it measures the **resemblance** of two customers, close to 1 if they are neighbors and to 0 if they are far apart. The parameter $\gamma$ sets the reach: when it is large, each customer influences only their immediate neighborhood (a very tortuous boundary); when it is small, the boundary is smooth.

```python hide
from sklearn.datasets import make_moons
from sklearn.svm import SVC, LinearSVC
a_, b_ = 2.0, 3.0
NUM("poly_kernel", (a_ * b_ + 1) ** 2); NUM("phi_dot_product", a_ ** 2 * b_ ** 2 + 2 * a_ * b_ + 1)
Pm, cm = make_moons(300, noise=0.28, random_state=0)
Pm_tr, Pm_te, cm_tr, cm_te = train_test_split(Pm, cm, test_size=0.4, random_state=0, stratify=cm)
svm_lin, svm_rbf = SVC(kernel="linear", C=1.0).fit(Pm_tr, cm_tr), SVC(kernel="rbf", C=1.0, gamma=1.0).fit(Pm_tr, cm_tr)
NUM("acc_lin_moons", svm_lin.score(Pm_te, cm_te)); NUM("acc_rbf_moons", svm_rbf.score(Pm_te, cm_te))
NUM("nsv_lin", len(svm_lin.support_)); NUM("nsv_rbf", len(svm_rbf.support_)); NUM("n_moons_tr", len(Pm_tr))
g1, g2 = np.meshgrid(np.linspace(-2, 3, 260), np.linspace(-1.6, 2.1, 260)); Gm = np.c_[g1.ravel(), g2.ravel()]
fig, axs = plt.subplots(1, 2, figsize=(10.0, 4.2), sharey=True)
for ax, mod, title in ((axs[0], svm_lin, "Linear kernel: a line"), (axs[1], svm_rbf, "Gaussian kernel: a curved boundary")):
    Z = mod.decision_function(Gm).reshape(g1.shape)
    ax.contourf(g1, g2, Z, levels=[-99, 0, 99], colors=["#c9dffa", "#fbd5c7"], alpha=0.8); ax.contour(g1, g2, Z, levels=[-1, 0, 1], colors=["#52514e"], linestyles=["--", "-", "--"], linewidths=[0.9, 1.6, 0.9])
    ax.scatter(Pm_tr[cm_tr == 0, 0], Pm_tr[cm_tr == 0, 1], s=14, color=BLUE); ax.scatter(Pm_tr[cm_tr == 1, 0], Pm_tr[cm_tr == 1, 1], s=14, color=ORANGE)
    ax.scatter(*mod.support_vectors_.T, s=60, facecolors="none", edgecolors="#0b0b0b", linewidths=0.7)
    ax.set_title(title, fontsize=10.5); ax.set_xlabel("feature 1")
axs[0].set_ylabel("feature 2")
style.save(fig, "ch02-svm-kernels.png")
```
<!--output-->
```text
NUM poly_kernel 49.0
NUM phi_dot_product 49.0
NUM acc_lin_moons 0.7583333333333333
NUM acc_rbf_moons 0.9
NUM nsv_lin 61
NUM nsv_rbf 54
NUM n_moons_tr 180
figure: ch02-svm-kernels.png
```

![Two SVMs on data shaped like two crescents. Left, a line and its margins (dashed): it separates badly. Right, with a Gaussian kernel, the boundary follows the shape of the data. The circled points are the support vectors.](figures/ch02-svm-kernels.png)

On these data in two intertwined crescents, the linear SVM classifies 76% of the test points correctly, the Gaussian kernel SVM 90%. The first rests on 61 support vectors, the second on 54 (out of 180 training points).

On churn, the SVM requires something that boosting ignores: **scaled** features (the Gaussian kernel rests on distances). It does not provide probabilities directly (only a score, which grows with the signed distance to the boundary and can be calibrated, section 5.2), and its training cost grows roughly like the **square** of the number of customers: beyond a few tens of thousands of rows, it becomes slow.

```python
from sklearn.svm import SVC

svm = make_pipeline(pre_lin, SVC(kernel="rbf", C=1.0, gamma="scale"))
svm.fit(Xtr, ytr)
print(round(roc_auc_score(yte, svm.decision_function(Xte)), 4))
```
<!--output-->
```text
0.8492
```

```python hide
from sklearn.pipeline import Pipeline
sc_svm = svm.decision_function(Xte)
NUM("auc_svm_rbf", roc_auc_score(yte, sc_svm))
lin_svm = make_pipeline(pre_lin, LinearSVC(C=0.05, max_iter=5000)).fit(Xtr, ytr)
NUM("auc_svm_lin", roc_auc_score(yte, lin_svm.decision_function(Xte)))
pre_unscaled = ColumnTransformer([("num", SimpleImputer(strategy="median", add_indicator=True), num), ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
svm_raw = make_pipeline(pre_unscaled, SVC(kernel="rbf", C=1.0, gamma="scale")).fit(Xtr, ytr)
NUM("auc_svm_unscaled", roc_auc_score(yte, svm_raw.decision_function(Xte)))
```
<!--output-->
```text
NUM auc_svm_rbf 0.8492483138523373
NUM auc_svm_lin 0.8616774072330968
NUM auc_svm_unscaled 0.7571155293209635
```

On our customers, the Gaussian kernel SVM reaches a test AUC of 0.849 and the linear SVM 0.862 (to be compared with 0.866 for logistic regression: same family of functions, different loss, similar results). Without scaling the features, the same Gaussian kernel SVM drops to 0.757: the features with large values, such as recency in days, crush all the rest in the calculation of distances.

### 2.5.2 k-nearest neighbors (k-NN)

The most intuitive model there is: to predict a new customer, we look in the training data for the **$k$ customers who resemble them the most** and take the vote of their classes. There is no "training": the model **is** the data. Everything rests on two choices: the **distance** (generally Euclidean, on standardized features) and $k$, which sets the bias-variance tradeoff of chapter 1: $k=1$ sticks to the data (maximum variance, a confetti-like boundary), a very large $k$ smooths everything out (high bias).

**The curse of dimensionality.** k-NN assumes that **being close** means something. But as the number of features $d$ grows, distances **concentrate**: all the points become roughly as far from one another. For points drawn uniformly in a cube, the ratio between the distance to the nearest neighbor and the distance to the farthest neighbor tends to 1 as $d$ grows: the notion of "nearest neighbor" loses its meaning.

```python hide
rng = np.random.default_rng(1)
dims = [1, 2, 5, 10, 20, 50, 100, 200, 500]
ratios = []
for d in dims:
    pts = rng.random((600, d)); q = rng.random((60, d))
    dist = np.sqrt(((q[:, None, :] - pts[None, :, :]) ** 2).sum(-1))
    ratios.append(float((dist.min(1) / dist.max(1)).mean()))
NUM("ratio_d2", ratios[1]); NUM("ratio_d10", ratios[3]); NUM("ratio_d500", ratios[-1])
fig, ax = plt.subplots(figsize=(6.6, 3.7))
ax.plot(dims, ratios, color=BLUE, lw=2.2, marker="o", ms=5); ax.set_xscale("log"); ax.set_ylim(0, 1.02)
ax.set_xlabel("number of features $d$ (log scale)"); ax.set_ylabel("nearest distance ÷ farthest distance")
ax.set_title('The curse of dimensionality: all points become "equidistant"')
style.save(fig, "ch02-curse-of-dimensionality.png")

from sklearn.neighbors import KNeighborsClassifier
ks = [1, 3, 5, 15, 50, 150, 400]
cvk = [cross_val_score(make_pipeline(pre_lin, KNeighborsClassifier(k)), Xtr, ytr, cv=cv5, scoring="roc_auc").mean() for k in ks]
k_opt = ks[int(np.argmax(cvk))]
knn = make_pipeline(pre_lin, KNeighborsClassifier(k_opt)).fit(Xtr, ytr)
NUM("k_opt", k_opt); NUM("auc_cv_knn", max(cvk)); NUM("auc_cv_k1", cvk[0]); NUM("auc_knn", roc_auc_score(yte, knn.predict_proba(Xte)[:, 1]))
knn_raw = make_pipeline(pre_unscaled, KNeighborsClassifier(k_opt)).fit(Xtr, ytr)
NUM("auc_knn_unscaled", roc_auc_score(yte, knn_raw.predict_proba(Xte)[:, 1]))
```
<!--output-->
```text
NUM ratio_d2 0.017059328844282483
NUM ratio_d10 0.2829508721942074
NUM ratio_d500 0.8597545981739804
figure: ch02-curse-of-dimensionality.png
NUM k_opt 150
NUM auc_cv_knn 0.849272721351247
NUM auc_cv_k1 0.6434880726574652
NUM auc_knn 0.8578791426089953
NUM auc_knn_unscaled 0.8391461641119254
```

![Ratio between the distance to the nearest neighbor and the distance to the farthest one for points drawn at random, as a function of the number of features: it tends to 1.](figures/ch02-curse-of-dimensionality.png)

The mean ratio is 0.02 in dimension 2, 0.28 in dimension 10 and 0.86 in dimension 500: in that last case, the "nearest" neighbor is almost as far away as the farthest one. For k-NN, adding **useless** features drowns the useful ones.

On churn (49 columns after encoding), cross-validation selects $k=150$ (AUC 0.849; with $k=1$, only 0.643: variance). On the test set, the AUC is 0.858, and 0.839 without scaling. k-NN does less well than the trees, forests and boosting here: too many uninformative features, and slow prediction (the customer must be compared with *all* the others).

### 2.5.3 Naive Bayes

The **naive Bayes** classifier applies Bayes' rule (Volume I, section 2.1) with a brutal assumption: **the features are independent of one another, once the class is known**. For a class $k$ (left, stayed) and features $x_1,\dots,x_p$:

$$P(k\mid x)\ \propto\ P(k)\prod_{j=1}^pP(x_j\mid k).$$

So we only need to estimate distributions of **one variable**, which is easy, even with little data. A numerical example: twelve customers, 4 of whom left. Among the 4 who left, 1 had opened the last email and 3 had opened a support ticket; among the 8 who stayed, 6 had opened the email and 2 a ticket. A new customer **did not open** the email and **did open** a ticket:

- "left" score: $\frac4{12}\times\frac34\times\frac34=0.1875$;
- "stayed" score: $\frac8{12}\times\frac28\times\frac28=0.0417$;
- probability of churn: $\dfrac{0.1875}{0.1875+0.0417}\approx\mathbf{0.818}$.

```python hide
sp = 4 / 12 * 3 / 4 * 3 / 4; sr = 8 / 12 * 2 / 8 * 2 / 8
NUM("nb_score_left", sp); NUM("nb_score_stayed", sr); NUM("nb_proba", sp / (sp + sr))
from sklearn.naive_bayes import GaussianNB
cols_num = [c_ for c_ in num]
nb = make_pipeline(SimpleImputer(strategy="median"), GaussianNB()).fit(Xtr[cols_num], ytr)
p_nb = nb.predict_proba(Xte[cols_num])[:, 1]
NUM("auc_nb", roc_auc_score(yte, p_nb)); NUM("logloss_nb", log_loss(yte, np.clip(p_nb, 1e-4, 1 - 1e-4)))
p_lr_ = test_p["logistic regression"]; yt_ = yte.to_numpy()
for name_, pp in (("nb", p_nb), ("lr", p_lr_)):
    h = pp > 0.9
    NUM(f"n_{name_}_high", int(h.sum())); NUM(f"pred_{name_}_high", pp[h].mean() if h.any() else 0); NUM(f"obs_{name_}_high", yt_[h].mean() if h.any() else 0)
```
<!--output-->
```text
NUM nb_score_left 0.1875
NUM nb_score_stayed 0.041666666666666664
NUM nb_proba 0.8181818181818182
NUM auc_nb 0.8395491080433134
NUM logloss_nb 0.7438849366830594
NUM n_nb_high 570
NUM pred_nb_high 0.9687122937916571
NUM obs_nb_high 0.4263157894736842
NUM n_lr_high 3
NUM pred_lr_high 0.9100568337519582
NUM obs_lr_high 1.0
```

The independence assumption is almost always **false** (recency and the number of orders are linked) but, for **classifying**, it is often tolerable: the ranking stays reasonable even when the probabilities are wrong. On our data, a Gaussian naive Bayes (on the numeric features only) gets an AUC of 0.840. Its **probabilities**, however, are poor: by counting the same information several times, it becomes **wrongly sure of itself**. When it announces a churn risk above 90% (570 customers of the test set), it predicts 97% on average, while only 43% of these customers leave. By comparison, logistic regression announces more than 90% for 3 customers, with 91% predicted and 100% observed. The logistic loss of naive Bayes is 0.74 (against 0.28 for logistic regression). This is a perfect example of a model that **ranks well but is poorly calibrated** (section 5.2).

### 2.5.4 How do you choose among them?

```python hide-code
print(pd.DataFrame({"model": ["logistic regression", "linear SVM", "Gaussian SVM", "k-NN", "Gaussian naive Bayes", "gradient boosting"],
                    "test AUC": [roc_auc_score(yte, test_p["logistic regression"]), roc_auc_score(yte, lin_svm.decision_function(Xte)), roc_auc_score(yte, sc_svm),
                                 roc_auc_score(yte, knn.predict_proba(Xte)[:, 1]), roc_auc_score(yte, p_nb), roc_auc_score(yte, test_p["gradient boosting"])]}).round(4).to_string(index=False))
```
<!--output-->
```text
               model  test AUC
 logistic regression    0.8659
          linear SVM    0.8617
        Gaussian SVM    0.8492
                k-NN    0.8579
Gaussian naive Bayes    0.8395
   gradient boosting    0.9025
```

| Model | Implicit assumption | Strengths | Weaknesses |
|---|---|---|---|
| Kernel SVM | the resemblance (the kernel) is well chosen | little data, high dimension, good boundary | requires scaled features; slow beyond a few tens of thousands of rows; no direct probabilities |
| k-NN | neighbors resemble each other | no training, very simple, naturally nonlinear | curse of dimensionality; slow prediction; sensitive to scale |
| Naive Bayes | features independent of one another given the class | fast, little data, text | poorly calibrated probabilities; ignores interactions |

The table above it sums up the test AUCs: on these data, boosting stays ahead. But these three models have a virtue: they make us think in terms of **distance**, **margin** and **independence**, three ideas that come back everywhere in machine learning.

> ✅ **Key takeaways.**
> - The **SVM** looks for the **maximum margin** line; it minimizes the hinge loss plus an $\ell_2$ penalty. With a **kernel** (Gaussian, polynomial), it draws nonlinear boundaries without computing the transformed features. Scaling is mandatory.
> - **k-NN** predicts by the vote of the $k$ nearest neighbors: $k$ sets the bias-variance tradeoff; the **curse of dimensionality** makes it fragile when there are many features.
> - **Naive Bayes** assumes that the features are independent given the class: fast and robust for classifying, **poorly calibrated** for estimating probabilities.

> 📒 **Practice.** Workbook, chapter 2: application 2.9 (k-NN against boosting, and the curse of dimensionality), exercise 2.11 (naive Bayes by hand).
