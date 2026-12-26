## 3.5 ➕ Going further: discriminant analysis

> 🧭 **Optional section.** It bridges this chapter (where we look for unknown groups) and chapter 2 (where we predict a category from variables). It assumes you know the logistic regression of section 2.2, and uses Bayes' theorem and the normal distribution from Volume I (sections 2.1 and 2.2); the **multivariate** normal distribution is recalled in 3.5.1.

> 💡 **Intuition.** So far, we have looked for groups **without knowing** what they look like. Here, we **know** the groups (the customers who bought again, those who did not) and we want two things: (1) **classify** a new customer into the right group, (2) **describe** what best separates the groups. The idea of **discriminant analysis** is elegant: we assume that, **within each group**, the variables follow a normal distribution, and we apply Bayes' theorem to compute the probability of belonging to each group given what we observe.

### 3.5.1 Bayes' rule with Gaussian groups

Take $K$ groups with prior probabilities $\pi_1,\dots,\pi_K$ (the share of each group in the population). Suppose that within group $k$, the vector of variables $\mathbf x\in\mathbb R^p$ follows a normal distribution $\mathcal N(\boldsymbol\mu_k,\Sigma_k)$, with density $f_k$. As a reminder, the density of a multivariate normal distribution is

$$f(\mathbf x)=(2\pi)^{-p/2}\,|\Sigma|^{-1/2}\exp\bigl(-\tfrac12(\mathbf x-\boldsymbol\mu)^\top\Sigma^{-1}(\mathbf x-\boldsymbol\mu)\bigr);$$

with $p=1$, we get back the usual normal distribution with mean $\mu$ and variance $\Sigma=\sigma^2$. Bayes' theorem gives

$$\mathbb P(G=k\mid\mathbf x)=\frac{\pi_k\,f_k(\mathbf x)}{\sum_l\pi_l\,f_l(\mathbf x)}.$$

The most natural classification rule is to **choose the group with the largest posterior probability**, that is, the largest $\pi_kf_k(\mathbf x)$. Taking the logarithm (which preserves the order):

$$\ln\bigl(\pi_kf_k(\mathbf x)\bigr)=\ln\pi_k-\tfrac12\ln|\Sigma_k|-\tfrac12(\mathbf x-\boldsymbol\mu_k)^\top\Sigma_k^{-1}(\mathbf x-\boldsymbol\mu_k)+\text{constant}.$$

> 📐 **The special case of a common covariance (LDA).** Suppose that **all the groups have the same covariance matrix**: $\Sigma_k=\Sigma$. The terms $-\tfrac12\ln|\Sigma|$ and $-\tfrac12\mathbf x^\top\Sigma^{-1}\mathbf x$ are then identical for all the groups: they do not change the classification. Expanding the square, what remains is the **linear discriminant function**
>
> $$\boxed{\delta_k(\mathbf x)=\mathbf x^\top\Sigma^{-1}\boldsymbol\mu_k-\tfrac12\boldsymbol\mu_k^\top\Sigma^{-1}\boldsymbol\mu_k+\ln\pi_k}$$
>
> and we classify $\mathbf x$ into the group with the largest $\delta_k$. The boundary between two groups $k$ and $l$ is the set of $\mathbf x$ where $\delta_k=\delta_l$: this is a **first-degree** equation in $\mathbf x$, hence a **hyperplane**. That is where the name **linear discriminant analysis** (LDA) comes from. If we drop the assumption $\Sigma_k=\Sigma$, the quadratic terms no longer cancel and the boundary is a quadric: this is **quadratic discriminant analysis** (QDA).

**Worked by hand, with a single variable.** The owner records the satisfaction (from 1 to 5) of each customer. Among those who did **not** buy again, the mean satisfaction is $\mu_0=3$; among those who did, $\mu_1=4$. In both groups, the standard deviation is $\sigma=0.8$. For two groups and one variable, the rule "$\delta_1(x)>\delta_0(x)$" is equivalent to

$$x>\frac{\mu_0+\mu_1}{2}+\frac{\sigma^2}{\mu_1-\mu_0}\ln\frac{\pi_0}{\pi_1}.$$

- **Groups of equal size** ($\pi_0=\pi_1=0.5$): the logarithm is zero, and the threshold is the **midpoint** of the two means, $3.5$. Above $3.5$, we predict "buys again".
- **Many customers who do not buy again** ($\pi_0=0.7$, $\pi_1=0.3$): the threshold becomes $3.5+\dfrac{0.64}{1}\ln\dfrac{0.7}{0.3}\approx3.5+0.64\times0.847\approx4.04$. Since most of the population does not buy again, the rule becomes **more demanding** before predicting "buys again": the threshold has moved toward the rare group.

```python hide
import numpy as np
import pandas as pd

mu0, mu1, sigma = 3.0, 4.0, 0.8
for pi0 in (0.5, 0.7):
    threshold = (mu0 + mu1) / 2 + sigma**2 / (mu1 - mu0) * np.log(pi0 / (1 - pi0))
    print(f"prior pi0 = {pi0}: decision threshold = {threshold:.3f}")

# check: at the threshold, the two posterior probabilities are equal
from scipy.stats import norm
pi0 = 0.7
threshold = (mu0 + mu1) / 2 + sigma**2 / (mu1 - mu0) * np.log(pi0 / (1 - pi0))
p0 = pi0 * norm.pdf(threshold, mu0, sigma)
p1 = (1 - pi0) * norm.pdf(threshold, mu1, sigma)
print("posterior probabilities at the threshold:", round(p0 / (p0 + p1), 3), "versus", round(p1 / (p0 + p1), 3))
```
<!--output-->
```text
prior pi0 = 0.5: decision threshold = 3.500
prior pi0 = 0.7: decision threshold = 4.042
posterior probabilities at the threshold: 0.5 versus 0.5
```

### 3.5.2 Estimating the model

In practice, the parameters are unknown: we replace them with their estimates on a training sample:

- $\hat\pi_k=n_k/n$, the proportion of each group;
- $\hat{\boldsymbol\mu}_k$: the mean of the observations in group $k$;
- the **pooled within-group covariance** (for LDA), a weighted mean of the covariances of the groups, with the divisor $n-K$ (the same argument as in Volume I, section 3.2.3, for the unbiased variance):

$$\hat\Sigma=\frac{1}{n-K}\sum_k\sum_{i\in G_k}(\mathbf x_i-\hat{\boldsymbol\mu}_k)(\mathbf x_i-\hat{\boldsymbol\mu}_k)^\top.$$

> ⚠️ **The number of parameters.** LDA estimates $Kp$ means and $p(p+1)/2$ covariances (a single matrix); QDA estimates $Kp$ means and $K\,p(p+1)/2$ covariances (one matrix per group). For $p=3$ variables and $K=2$ groups: $6+6=12$ parameters (plus the proportions) for LDA, versus $6+12=18$ for QDA. With $p=30$ variables, the difference becomes huge (465 covariance parameters versus 930). QDA is more **flexible** but more **variable**: with little data, the simpler LDA is often better even when its assumptions are not quite true. This is the bias–variance trade-off of Volume I.

**An example on the data: predicting repurchase.** Let us go back to the satisfaction questionnaire (section 3.2.8). Each respondent has two scores (products, service) and an age, and we know whether they **bought again within 12 months** (`repurchase_12m`). We set aside 362 respondents to **test** the rule on data it has never seen (evaluation on test data is studied in depth in Volume III); the rest (850) are used to fit it.

```python hide
q = pd.read_csv("data/satisfaction_survey.csv")
c = pd.read_csv("data/customers.csv")
q["product_score"] = q[["q1", "q2", "q3", "q4"]].mean(axis=1)
q["service_score"] = q[["q5", "q6", "q7", "q8"]].mean(axis=1)
d = q[["customer_id", "product_score", "service_score"]].merge(c[["customer_id", "age", "repurchase_12m"]], on="customer_id")

X = d[["product_score", "service_score", "age"]].to_numpy()
y = d["repurchase_12m"].to_numpy()
rng = np.random.default_rng(5)
order = rng.permutation(len(d))
train, test = order[:850], order[850:]
print("respondents:", len(d), "| training:", len(train), "| test:", len(test))
print("share of repurchase in the sample:", round(y.mean(), 3))
```
<!--output-->
```text
respondents: 1212 | training: 850 | test: 362
share of repurchase in the sample: 0.505
```

Written by hand (three small functions: estimate, compute the scores $\delta_k$, deduce the probabilities; see application 3.5 in the workbook), LDA estimates, on the 850 training respondents, prior probabilities of $0.499$ and $0.501$ and the following means:

| | product score | service score | age |
|---|---:|---:|---:|
| no repurchase | 3.46 | 3.42 | 36.82 |
| repurchase | 3.78 | 3.68 | 35.60 |

```python hide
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
    return np.column_stack([X @ Sinv @ mu[i] - 0.5 * mu[i] @ Sinv @ mu[i] + np.log(pi[i]) for i in range(len(classes))])

def lda_probs(X, model):
    s = lda_scores(X, model)
    s = s - s.max(axis=1, keepdims=True)                   # numerical stability of the softmax
    e = np.exp(s)
    return e / e.sum(axis=1, keepdims=True)

model = lda_fit(X[train], y[train])
classes, pi, mu, Sw = model
print("prior probabilities:", pi.round(3))
print("means (products, service, age):")
print(pd.DataFrame(mu, index=["no repurchase", "repurchase"], columns=["product_score", "service_score", "age"]).round(2).to_string())
```
<!--output-->
```text
prior probabilities: [0.499 0.501]
means (products, service, age):
               product_score  service_score    age
no repurchase           3.46           3.42  36.82
repurchase              3.78           3.68  35.60
```

Let us now evaluate the rule on the 362 test respondents, and compare it with the library (`scikit-learn`) and with QDA:

| | accuracy (test) | AUC (test) |
|---|---:|---:|
| LDA | 0.657 | 0.705 |
| QDA | 0.638 | 0.708 |

```python hide
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis, QuadraticDiscriminantAnalysis
from sklearn.metrics import accuracy_score, roc_auc_score

p_hand = lda_probs(X[test], model)[:, 1]
pred_hand = classes[lda_probs(X[test], model).argmax(axis=1)]
lda_sk = LinearDiscriminantAnalysis().fit(X[train], y[train])
qda_sk = QuadraticDiscriminantAnalysis().fit(X[train], y[train])

print("LDA by hand: same predictions as scikit-learn?", np.array_equal(pred_hand, lda_sk.predict(X[test])))
print("largest gap between the probabilities:", np.abs(p_hand - lda_sk.predict_proba(X[test])[:, 1]).max().round(4))
tab = pd.DataFrame({
    "accuracy (test)": [accuracy_score(y[test], pred_hand), accuracy_score(y[test], qda_sk.predict(X[test]))],
    "AUC (test)": [roc_auc_score(y[test], p_hand), roc_auc_score(y[test], qda_sk.predict_proba(X[test])[:, 1])]},
    index=["LDA", "QDA"])
print(tab.round(3).to_string())
print()
print(pd.crosstab(pd.Series(y[test], name="actual"), pd.Series(pred_hand, name="predicted")).to_string())
```
<!--output-->
```text
LDA by hand: same predictions as scikit-learn? True
largest gap between the probabilities: 0.0005
     accuracy (test)  AUC (test)
LDA            0.657       0.705
QDA            0.638       0.708

predicted    0    1
actual             
0          121   55
1           69  117
```

> 💡 **Reading accuracy and AUC.** **Accuracy** is the proportion of correct predictions. The **AUC** (area under the ROC curve) measures the model's ability to **rank** individuals: it is the probability that a customer who buys again receives a higher score than a customer who does not (0.5: chance; 1: perfect). These two measures and their pitfalls are covered in Volume III; for now, simply remember that we compute them **on test data**, never on the data used for fitting.

The rule written by hand reproduces the library's (same predictions, probabilities identical to within $0.0005$). The result is modest: the confusion matrix shows $121+117=238$ correct predictions out of 362, about two out of three ($65.7\%$). This is better than chance (tossing a coin would give an accuracy of $50\%$) but far from a reliable prediction: 55 customers who did not buy again are predicted to do so, and 69 who did buy again go unnoticed. This is normal: measured satisfaction is only **one** determinant of repurchase among others, and repurchase is inherently uncertain. Notice also that **QDA does no better** than LDA ($63.8\%$ versus $65.7\%$ accuracy, almost identical AUCs): its 6 extra covariance parameters bring nothing. The gap of 2 points is of the order of the noise in a test sample of 362 people, so we should conclude nothing more than "it does no better". This suggests that the common covariance assumption is reasonable here.

### 3.5.3 LDA and logistic regression: two routes to the same boundary

Let us compute the **logarithm of the ratio of the posterior probabilities** (the "log-odds") of two groups, with the common covariance:

$$\ln\frac{\mathbb P(G=1\mid\mathbf x)}{\mathbb P(G=0\mid\mathbf x)}=\delta_1(\mathbf x)-\delta_0(\mathbf x)=\underbrace{\ln\frac{\pi_1}{\pi_0}-\tfrac12(\boldsymbol\mu_1+\boldsymbol\mu_0)^\top\boldsymbol\beta}_{\beta_0}+\boldsymbol\beta^\top\mathbf x,\qquad \boldsymbol\beta=\Sigma^{-1}(\boldsymbol\mu_1-\boldsymbol\mu_0).$$

(We used the identity below, which you can check by expanding.)

$$\tfrac12(\boldsymbol\mu_0^\top\Sigma^{-1}\boldsymbol\mu_0-\boldsymbol\mu_1^\top\Sigma^{-1}\boldsymbol\mu_1)=-\tfrac12(\boldsymbol\mu_1+\boldsymbol\mu_0)^\top\Sigma^{-1}(\boldsymbol\mu_1-\boldsymbol\mu_0).$$

The log-odds are therefore **linear in $\mathbf x$**: this is precisely the form of the logistic regression model of section 2.2, $\ln\frac{p}{1-p}=\beta_0+\boldsymbol\beta^\top\mathbf x$.

The two methods thus have **the same form**, but they do **not compute** the coefficients in the same way:

- **LDA** estimates the means and the covariance, then deduces $\boldsymbol\beta=\hat\Sigma^{-1}(\hat{\boldsymbol\mu}_1-\hat{\boldsymbol\mu}_0)$: it models **how the $\mathbf x$ are distributed in each group** (a *generative* model);
- **logistic regression** directly maximizes the likelihood of $P(G\mid\mathbf x)$ (a *discriminative* model) and says nothing about the distribution of the $\mathbf x$.

Let us compare the coefficients of the three calculations on our data:

```python hide-code
from sklearn.linear_model import LogisticRegression

beta = np.linalg.solve(Sw, mu[1] - mu[0])
beta0 = np.log(pi[1] / pi[0]) - 0.5 * (mu[1] + mu[0]) @ beta
logit = LogisticRegression(C=1e6, max_iter=1000).fit(X[train], y[train])     # very large C: no regularization

coef = pd.DataFrame({"LDA (formula)": np.r_[beta0, beta],
                     "LDA (scikit-learn)": np.r_[lda_sk.intercept_, lda_sk.coef_.ravel()],
                     "logistic regression": np.r_[logit.intercept_, logit.coef_.ravel()]},
                    index=["intercept", "product_score", "service_score", "age"])
print(coef.round(3).to_string())
print("AUC of the logistic regression (test):", round(roc_auc_score(y[test], logit.predict_proba(X[test])[:, 1]), 3))
```
<!--output-->
```text
               LDA (formula)  LDA (scikit-learn)  logistic regression
intercept             -3.345              -3.353               -3.341
product_score          0.663               0.664                0.663
service_score          0.401               0.402                0.399
age                   -0.013              -0.013               -0.013
AUC of the logistic regression (test): 0.705
```

The three columns are almost identical. When the data really are Gaussian with a common covariance, LDA is slightly **more efficient** (it exploits the assumption about the shape); when they are not, logistic regression is more **robust** (it makes no assumption about the distribution of the $\mathbf x$). In practice, with variables that are not Gaussian (a 0/1 variable such as the welcome offer, for example), **logistic regression** is preferable (section 2.2).

> 🧪 **The reveal.** In the simulation, the log-odds of repurchase change by $+0.45$ per unit of the latent "products" factor, by $+0.35$ per unit of the "service" factor, and by $-0.015$ per year of age (plus the effects of the welcome offer and of the shop channel, which we did not include here). The coefficients of the **scores** are not directly comparable with those of the **factors**: a latent factor has a standard deviation of 1, while a score is a mean of ratings from 1 to 5 whose standard deviation is smaller (about 0.7), so that one unit of score corresponds to more than one unit of factor. What we can compare is the **sign** and the **order**: the "products" score weighs more than the "service" score, just like the factors, and age has a negative effect of about $-0.013$ per year, very close to the programmed $-0.015$ (age, for its part, is measured without error).

### 3.5.4 Fisher: the projection that best separates the groups

There is another, geometric way to arrive at LDA, due to R. A. Fisher. Instead of a probability model, we look for **the direction $\mathbf a$ onto which to project the data** so that the groups are as far apart as possible, that is, so as to maximize the ratio

$$J(\mathbf a)=\frac{\mathbf a^\top B\,\mathbf a}{\mathbf a^\top W\,\mathbf a}=\frac{\text{variance between the groups}}{\text{variance within the groups}},$$

where $B$ is the **between**-group covariance (the spread of the group means around the overall mean) and $W$ the **within**-group covariance (the matrix $\hat\Sigma$ above). Setting the gradient to zero leads to a **generalized eigenvalue problem** (as in PCA, section 3.1.3): $W^{-1}B\,\mathbf a=\lambda\mathbf a$. With $K$ groups, the matrix $B$ has rank at most $K-1$: there are **at most $K-1$ useful discriminant axes**. LDA then becomes a technique for **supervised dimension reduction**: unlike PCA, which looks for the direction of largest **total** variance, it looks for the direction that **separates the known groups**.

Let us illustrate this with the **600 simulated customers** of section 3.3, whose three profiles are known (occasional, loyal, gifts). The variables are their two standardized characteristics.

```python hide
Sb_n = np.zeros((2, 2))
overall_mean = Zs.mean(axis=0)
Sw_n = np.zeros((2, 2))
for k in range(3):
    Zk = Zs[truth == k]
    mk = Zk.mean(axis=0)
    Sb_n += len(Zk) * np.outer(mk - overall_mean, mk - overall_mean)
    Sw_n += (Zk - mk).T @ (Zk - mk)
values, vectors = np.linalg.eig(np.linalg.solve(Sw_n, Sb_n))
values = np.sort(values.real)[::-1]
print("eigenvalues of W^-1 B:", values.round(3))
print("share of the discriminating power (by hand)     :", (values / values.sum()).round(3))

lda3 = LinearDiscriminantAnalysis().fit(Zs, truth)
print("share of the discriminating power (scikit-learn):", lda3.explained_variance_ratio_.round(3))
print("accuracy on the training data: LDA =", round(lda3.score(Zs, truth), 3),
      " QDA =", round(QuadraticDiscriminantAnalysis().fit(Zs, truth).score(Zs, truth), 3))
```
<!--output-->
```text
eigenvalues of W^-1 B: [6.982 3.679]
share of the discriminating power (by hand)     : [0.655 0.345]
share of the discriminating power (scikit-learn): [0.655 0.345]
accuracy on the training data: LDA = 0.983  QDA = 0.992
```

With three groups and two variables, there are two discriminant axes (at most $K-1=2$). The first carries two thirds of the separating power ($65.5\%$), the second the remaining third ($34.5\%$): both axes are useful, which is natural since the three profiles spread out in both directions of the plane. Both methods classify very well (more than $98\%$ of the 600 customers). QDA does **slightly better** ($99.2\%$ versus $98.3\%$, that is, five more customers correctly classified): the three profiles do not have the same spread (the "gift" customers have a much more variable order value than the others), so the common covariance assumption is false, and curved boundaries fit a little better. A word of caution: this is the accuracy on the **training** data (see pitfall 5), and the gap is small.

![Decision boundaries of LDA (left, straight) and QDA (right, curved) on the 600 simulated customers of section 3.3. Each point is colored by its true profile; the background color is the predicted class.](figures/ch03-lda-boundaries.png)

### 3.5.5 The pitfalls of discriminant analysis

> ⚠️ **1. The Gaussian assumption.** Within a group, the variables must be roughly normal. This is violated by binary variables, counts and strongly skewed variables (amounts): transform them (for example with a logarithm, Volume I, section 3.1.5) or use logistic regression (section 2.2).
>
> **2. The common covariance.** Check it (compare the covariances of the groups): if it is false and you have plenty of data, prefer QDA; otherwise, LDA is more stable.
>
> **3. The prior probabilities.** They move the boundary (see the example worked by hand). By default, we take the proportions of the training sample: this assumes that future individuals will come in the same proportions. If you classify customers whose mix differs from that of the sample, you must change them.
>
> **4. Many variables, few individuals.** $\hat\Sigma$ becomes unstable, then impossible to invert when $p>n-K$. We regularize (methods of Volume III) or first reduce the dimension with PCA.
>
> **5. Evaluation on the training data is misleading.** A rule fitted to a sample almost always classifies that sample better than new data: evaluate on a test sample or by cross-validation (Volume III).

> ✅ **Key takeaways (discriminant analysis).**
>
> - With Gaussian groups, **Bayes' rule** classifies an individual into the group with the largest posterior probability.
> - **LDA** (common covariance): discriminant function $\delta_k(\mathbf x)=\mathbf x^\top\Sigma^{-1}\boldsymbol\mu_k-\frac12\boldsymbol\mu_k^\top\Sigma^{-1}\boldsymbol\mu_k+\ln\pi_k$, **linear boundaries**; **QDA** (one covariance per group): **quadratic** boundaries, more flexible but more variable.
> - The log-odds of LDA are **linear**: the same form as **logistic regression** (section 2.2), estimated differently (generative versus discriminative model).
> - **Fisher**: LDA maximizes the ratio of between-group to within-group variance; with $K$ groups, there are at most $K-1$ discriminant axes.
> - The prior probabilities move the threshold; always evaluate on test data.

> 📒 **Practice.** Workbook, chapter 3: application 3.5, exercise 3.13.
