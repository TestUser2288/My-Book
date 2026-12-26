## 3.2 Factor analysis

> 💡 **Intuition.** When you take a patient's temperature with three thermometers, the three values differ a little, but they all "speak" of the **same thing**: the true temperature, which you never see directly. **Factor analysis** rests on the same idea: behind correlated observed variables, there is a small number of **hidden factors** (the quality of service, a taste for the products…). Each observed variable is an **imperfect thermometer** of a factor: it contains a share of the factor and a share that is its own (measurement noise, the effect of how the question is worded). PCA **summarizes** variables; factor analysis **models** the way they were generated.

### 3.2.1 Worked by hand: three thermometers, one factor

Three questions about the service, standardized (mean 0, variance 1). Their correlations are $r_{12}=0.72$, $r_{13}=0.63$ and $r_{23}=0.56$. Suppose that a single factor $f$ (with variance 1) explains everything:

$$x_i=\ell_i\,f+\varepsilon_i,\qquad \operatorname{Var}(\varepsilon_i)=\psi_i,\qquad \varepsilon_i\text{ independent of each other and of }f.$$

The $\ell_i$ are called the **loadings**, and $\psi_i$ is the **uniqueness** of variable $i$. Since $x_i$ is standardized, $1=\operatorname{Var}(x_i)=\ell_i^2+\psi_i$. And for two different variables, since the noises are independent:

$$r_{ij}=\operatorname{Cov}(x_i,x_j)=\ell_i\,\ell_j.$$

So we have three equations for three unknowns: $\ell_1\ell_2=0.72$, $\ell_1\ell_3=0.63$, $\ell_2\ell_3=0.56$. Multiply the first two and divide by the third:

$$\ell_1^2=\frac{r_{12}\,r_{13}}{r_{23}}=\frac{0.72\times0.63}{0.56}=0.81,\qquad\text{so }\ell_1=0.9,\ \ \ell_2=\frac{0.72}{0.9}=0.8,\ \ \ell_3=\frac{0.63}{0.9}=0.7.$$

The **communality** $h_i^2=\ell_i^2$ is the share of the variable's variance explained by the common factor: $0.81$, $0.64$, $0.49$. The **uniquenesses** are the complements to 1: $\psi=(0.19,\ 0.36,\ 0.51)$. The first question is therefore an excellent thermometer of the factor (81% of its variance comes from it), the third a mediocre one (49%).

```python hide
import numpy as np
import pandas as pd

r12, r13, r23 = 0.72, 0.63, 0.56
l1 = np.sqrt(r12 * r13 / r23)
l = np.array([l1, r12 / l1, r13 / l1])
print("loadings     :", l.round(2))
print("communalities:", (l**2).round(2))
print("uniquenesses :", (1 - l**2).round(2))
# check: rebuild the correlations
print("r12, r13, r23 rebuilt:", (l[0]*l[1]).round(2), (l[0]*l[2]).round(2), (l[1]*l[2]).round(2))
```
<!--output-->
```text
loadings     : [0.9 0.8 0.7]
communalities: [0.81 0.64 0.49]
uniquenesses : [0.19 0.36 0.51]
r12, r13, r23 rebuilt: 0.72 0.63 0.56
```

> 💡 **Why at least three variables?** With two variables, we have one equation ($\ell_1\ell_2=r_{12}$) for two unknowns: infinitely many solutions. With three, the one-factor model is exactly identified. With four or more, it becomes **testable**: it places constraints on the correlations (such as $r_{12}r_{34}=r_{13}r_{24}$), which may be true or false. This is what sets factor analysis apart from PCA: it is a **model**, which the data can contradict.

### 3.2.2 The general model

With $p$ variables and $k$ factors, we write, for a centered vector of observations $\mathbf x\in\mathbb R^p$:

$$\mathbf x=\Lambda\,\mathbf f+\boldsymbol\varepsilon,\qquad \mathbb E[\mathbf f]=0,\ \operatorname{Var}(\mathbf f)=I_k,\qquad \mathbb E[\boldsymbol\varepsilon]=0,\ \operatorname{Var}(\boldsymbol\varepsilon)=\Psi\ (\text{diagonal}),\qquad \mathbf f\perp\boldsymbol\varepsilon.$$

$\Lambda$ is the $p\times k$ matrix of loadings. The covariance matrix of $\mathbf x$ follows immediately:

$$\boxed{\Sigma=\Lambda\Lambda^\top+\Psi.}$$

Everything is there: the model says that the **covariances** (the off-diagonal terms of $\Sigma$) come **only** from the common factors; the diagonal terms are the sum of a common part $\sum_j\ell_{ij}^2=h_i^2$ and a unique part $\psi_i$.

> 📐 **Rotational indeterminacy.** Let $T$ be a $k\times k$ orthogonal matrix ($TT^\top=I$). Replace $\Lambda$ with $\Lambda^*=\Lambda T$. Then $\Lambda^*\Lambda^{*\top}=\Lambda TT^\top\Lambda^\top=\Lambda\Lambda^\top$: **the same matrix $\Sigma$**, hence exactly the same fit to the data. The loadings are therefore defined only **up to a rotation**; the communalities $h_i^2=\sum_j\ell_{ij}^2$, on the other hand, do not change (a rotation preserves the norm of each row). This freedom is not a flaw but an opportunity: among all the equivalent solutions, we will choose the one that is **easiest to interpret** (section 3.2.5).

A numerical example. Take a two-factor model for four questions and rotate the axes by $0.7$ radian:

| Question | Loadings before $(F_1,\,F_2)$ | Loadings after $(F_1,\,F_2)$ | Communality (before **and** after) |
|---|---|---|---|
| $q_1$ | $(0.80,\,0.10)$ | $(0.68,\,-0.44)$ | $0.65$ |
| $q_2$ | $(0.70,\,0.20)$ | $(0.66,\,-0.30)$ | $0.53$ |
| $q_3$ | $(0.10,\,0.90)$ | $(0.66,\,0.62)$ | $0.82$ |
| $q_4$ | $(0.20,\,0.70)$ | $(0.60,\,0.41)$ | $0.53$ |

The loadings have changed dramatically, but the rebuilt matrix $\Sigma=\Lambda\Lambda^\top+\Psi$ is **exactly** the same (a numerical check confirms it to machine precision) and the communalities have not moved.

```python hide
rng = np.random.default_rng(0)
Lam = np.array([[0.8, 0.1], [0.7, 0.2], [0.1, 0.9], [0.2, 0.7]])      # loadings of a 2-factor model
Psi = np.diag(1 - (Lam**2).sum(axis=1))
Sigma = Lam @ Lam.T + Psi

angle = 0.7                                                          # rotation of 0.7 radian
T = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
Lam_rot = Lam @ T
Sigma_rot = Lam_rot @ Lam_rot.T + Psi
print("same Sigma matrix:", np.allclose(Sigma, Sigma_rot))
print("communalities before:", (Lam**2).sum(axis=1).round(3))
print("communalities after :", (Lam_rot**2).sum(axis=1).round(3))
print("loadings before:\n", Lam.round(2))
print("loadings after:\n", Lam_rot.round(2))
```
<!--output-->
```text
same Sigma matrix: True
communalities before: [0.65 0.53 0.82 0.53]
communalities after : [0.65 0.53 0.82 0.53]
loadings before:
 [[0.8 0.1]
 [0.7 0.2]
 [0.1 0.9]
 [0.2 0.7]]
loadings after:
 [[ 0.68 -0.44]
 [ 0.66 -0.3 ]
 [ 0.66  0.62]
 [ 0.6   0.41]]
```

> ⚠️ **How many parameters, how many constraints?** The model has $pk$ loadings and $p$ uniquenesses, from which we must subtract $k(k-1)/2$ to remove the rotational indeterminacy. The matrix $\Sigma$ has $p(p+1)/2$ free parameters. Compared with an unconstrained $\Sigma$, the model therefore saves
>
> $$\mathrm{df}=\frac{(p-k)^2-(p+k)}{2}$$
>
> degrees of freedom. For $p=8$ questions: $20$ degrees of freedom with $k=1$ factor, $13$ with $k=2$, $7$ with $k=3$. This is the number that lets us **test** the fit (section 3.2.4).

### 3.2.3 Estimating the loadings

There are two main families of methods.

**1. Iterated principal axes** (the "reduced correlation matrix" method). If the model is exact, $R-\Psi=\Lambda\Lambda^\top$ is a matrix of rank $k$: we should be able to rebuild it from its first $k$ eigenvalues. The algorithm alternates:

1. start from an estimate of the communalities (for example $h_i^2=$ the $R^2$ of the regression of variable $i$ on all the others);
2. replace the diagonal of $R$ with these communalities, extract the first $k$ eigenvalues and eigenvectors: $\Lambda=V_k\sqrt{D_k}$;
3. recompute the communalities $h_i^2=\sum_j\ell_{ij}^2$; repeat until they stabilize.

It is **PCA applied to a matrix whose diagonal has been corrected** to keep only the common variance. The algorithm takes about fifteen lines of NumPy (not reproduced here); on the questionnaire, with $k=2$ factors, it converges in about forty iterations.

```python hide
q = pd.read_csv("data/satisfaction_survey.csv")
items = [f"q{j}" for j in range(1, 9)]
Q = q[items]
Zq = ((Q - Q.mean()) / Q.std()).to_numpy()
R = np.corrcoef(Zq, rowvar=False)
n, p = Zq.shape

def principal_axes(R, k, iterations=200, tol=1e-9):
    """Iterated principal axes: returns the (unrotated) loadings and the communalities."""
    h2 = 1 - 1 / np.diag(np.linalg.inv(R))              # start: R² of each variable on the others
    for _ in range(iterations):
        Rr = R.copy()
        np.fill_diagonal(Rr, h2)                        # "reduced" correlation
        w, V = np.linalg.eigh(Rr)
        o = np.argsort(w)[::-1][:k]
        L = V[:, o] * np.sqrt(np.maximum(w[o], 0))
        h2_new = (L**2).sum(axis=1)
        if np.abs(h2_new - h2).max() < tol:
            break
        h2 = h2_new
    return L, h2_new

L_paf, h2_paf = principal_axes(R, k=2)
print("communalities (principal axes):", h2_paf.round(3))
```
<!--output-->
```text
communalities (principal axes): [0.57  0.413 0.447 0.277 0.571 0.418 0.522 0.408]
```

**2. Maximum likelihood.** We assume $\mathbf x\sim\mathcal N(0,\Sigma)$ with $\Sigma=\Lambda\Lambda^\top+\Psi$ and maximize the likelihood (Volume I, section 3.2.5) over $\Lambda$ and $\Psi$. There is no closed formula: we use an iterative algorithm. The decisive advantage is that we get a **goodness-of-fit test** (section 3.2.4). We use the `scikit-learn` implementation and compare the two methods, question by question:

```python hide-code
from sklearn.decomposition import FactorAnalysis

fa_ml = FactorAnalysis(n_components=2, rotation=None, random_state=0).fit(Zq)
L_ml = fa_ml.components_.T                       # p x k
L_ml = L_ml * np.sign(L_ml.sum(axis=0))          # arbitrary sign: we make the sum of each column positive
h2_ml = (L_ml**2).sum(axis=1)

comparison = pd.DataFrame({"principal axes": h2_paf, "maximum likelihood": h2_ml}, index=items)
print(comparison.round(3).to_string())

# the loadings depend on the rotation, but the reproduced matrix Lambda Lambda' does not
gap = np.abs(L_paf @ L_paf.T - L_ml @ L_ml.T).max()
print("largest gap between the two reproduced correlation matrices:", gap.round(3))
```
<!--output-->
```text
    principal axes  maximum likelihood
q1           0.570               0.564
q2           0.413               0.414
q3           0.447               0.448
q4           0.277               0.279
q5           0.571               0.572
q6           0.418               0.413
q7           0.522               0.526
q8           0.408               0.405
largest gap between the two reproduced correlation matrices: 0.005
```

The two methods give almost identical communalities (the gaps never exceed $0.006$), and the correlation matrices they reproduce differ by less than 0.01. The communalities are modest: between 0.28 and 0.57. Each question is a noisy thermometer of its factor, which is typical of a questionnaire with only four questions per dimension. Question `q4` is the "noisiest" (0.28): 72% of its variance is its own.

### 3.2.4 How many factors?

The same question as in PCA, but with more rigor available, since we have a model.

- **Scree plot, Kaiser, parallel analysis**: the three tools of section 3.1.6 apply to the eigenvalues of $R$. They led to **two** components.
- **The likelihood ratio test.** We test $H_0$: "$k$ factors are enough" against "$\Sigma$ is an arbitrary matrix". With Bartlett's correction, the statistic is

$$\chi^2=\Bigl(n-1-\tfrac{2p+5}{6}-\tfrac{2k}{3}\Bigr)\,\Bigl[\ln|\hat\Sigma|-\ln|R|+\operatorname{tr}(\hat\Sigma^{-1}R)-p\Bigr],\qquad \hat\Sigma=\hat\Lambda\hat\Lambda^\top+\hat\Psi,$$

and under $H_0$ it approximately follows a $\chi^2$ distribution with $\mathrm{df}=\frac{(p-k)^2-(p+k)}{2}$ degrees of freedom. A **small** p-value signals that $k$ factors are **not enough**.

- **Information criteria.** We compare $\chi^2-\mathrm{df}\times\ln n$ (a BIC-type criterion): the model that minimizes it offers the best compromise between fit and complexity.

Let us compute all this for $k=1,2,3$:

```python hide-code
from scipy import stats

def fit_test(R, k, n):
    fa = FactorAnalysis(n_components=k, rotation=None, random_state=0).fit(Zq)
    L = fa.components_.T
    Sigma_hat = L @ L.T + np.diag(fa.noise_variance_)
    p = R.shape[0]
    F = np.linalg.slogdet(Sigma_hat)[1] - np.linalg.slogdet(R)[1] + np.trace(np.linalg.solve(Sigma_hat, R)) - p
    chi2 = (n - 1 - (2 * p + 5) / 6 - 2 * k / 3) * F
    df = ((p - k) ** 2 - (p + k)) / 2
    return chi2, df, stats.chi2.sf(chi2, df), chi2 - df * np.log(n)

rows = []
for k in (1, 2, 3):
    chi2, df, pval, bic = fit_test(R, k, n)
    rows.append({"k": k, "chi2": chi2, "df": int(df), "p-value": pval, "chi2 - df*ln(n)": bic})
print(pd.DataFrame(rows).set_index("k").round(3).to_string())
```
<!--output-->
```text
      chi2  df  p-value  chi2 - df*ln(n)
k                                       
1  947.357  20    0.000          805.357
2   18.443  13    0.141          -73.857
3    8.749   7    0.271          -40.951
```

Reading the table:

- **With a single factor**, $\chi^2\approx947$ for 20 degrees of freedom: the p-value is zero to three decimals. A single factor is **massively rejected**: the eight questions do not form a single dimension.
- **With two factors**, $\chi^2\approx18.4$ for 13 degrees of freedom, so $p\approx0.14$: we **do not reject** the model. Remember that here, "not rejecting" is the good news: the two-factor model is compatible with the data (Volume I, section 3.4.1: not rejecting is not proving, but it is all we can hope for).
- **With three factors**, the model is of course still compatible ($p\approx0.27$), but the BIC-type criterion goes back up (from $-73.9$ to $-41.0$): the third factor does not improve the fit enough to justify its extra parameters.

The three tools (scree plot and parallel analysis, goodness-of-fit test, BIC) agree: **two factors**.

### 3.2.5 Rotation: making the factors readable

Let us look at the "raw" loadings of the two-factor model:

```python hide-code
raw = pd.DataFrame(L_ml, index=items, columns=["F1", "F2"])
print(raw.round(2).to_string())
```
<!--output-->
```text
      F1    F2
q1  0.48  0.58
q2  0.42  0.49
q3  0.47  0.47
q4  0.36  0.38
q5  0.67 -0.35
q6  0.58 -0.27
q7  0.63 -0.37
q8  0.56 -0.30
```

The raw loadings look very much like those of the PCA: a first "general" axis (all the questions on the same side) and a second axis that **contrasts** products and service. This is no accident: the algorithm picks the solution in which the first factor captures as much common variance as possible, which produces a general factor. But, as we showed in 3.2.2, **any rotation of these axes explains the data just as well**. So we can rotate the axes until each question is close to **a single** factor: this is called **simple structure** (Thurstone).

The **varimax rotation** (Kaiser, 1958) looks for the orthogonal rotation that **maximizes the variance of the squared loadings** within each column. The intuition: the variance of the squares is large when some loadings are close to 1 and the others close to 0, that is, when the loadings are "clear-cut". An iterative algorithm (Kaiser's, which can be written in ten lines thanks to the SVD) finds this rotation. After varimax, the loadings come close to a table of "large" and "almost zero" values:

```python hide
def varimax(L, gamma=1.0, iterations=100, tol=1e-9):
    """Orthogonal varimax rotation (Kaiser's algorithm, SVD version). Returns the rotated L and the rotation."""
    p, k = L.shape
    T = np.eye(k)
    criterion = 0.0
    for _ in range(iterations):
        Lr = L @ T
        u, s, vt = np.linalg.svd(L.T @ (Lr**3 - (gamma / p) * Lr @ np.diag((Lr**2).sum(axis=0))))
        T = u @ vt
        if s.sum() < criterion * (1 + tol):
            break
        criterion = s.sum()
    return L @ T, T

L_vm, T_vm = varimax(L_ml)

def align(M):
    """Column 1 = the block of questions q1-q4; sign convention: the largest loading of each column is positive."""
    M = M[:, np.argsort(-np.abs(M[:4]).mean(axis=0))]
    return M * np.sign(M[np.abs(M).argmax(axis=0), [0, 1]])

rotated = pd.DataFrame(align(L_vm), index=items, columns=["F1 (products)", "F2 (service)"])
assert np.allclose((L_vm**2).sum(axis=1), h2_ml)          # the communalities are unchanged

# comparison with scikit-learn's varimax rotation
L_sk = FactorAnalysis(n_components=2, rotation="varimax", random_state=0).fit(Zq).components_.T
assert np.abs(align(L_vm) - align(L_sk)).max() < 0.01   # same solution as scikit-learn
```

```python hide-code
print(rotated.round(2).to_string())
```
<!--output-->
```text
    F1 (products)  F2 (service)
q1           0.75          0.07
q2           0.64          0.07
q3           0.66          0.12
q4           0.52          0.08
q5           0.09          0.75
q6           0.11          0.63
q7           0.05          0.72
q8           0.07          0.63
```

Libraries do all this in one line:

```python
from sklearn.decomposition import FactorAnalysis

fa = FactorAnalysis(n_components=2, rotation="varimax").fit(Zq)      # Zq: the standardized ratings
print(fa.components_.T.round(2))
```
<!--output-->
```text
[[-0.07 -0.75]
 [-0.07 -0.64]
 [-0.12 -0.66]
 [-0.08 -0.52]
 [-0.75 -0.09]
 [-0.63 -0.11]
 [-0.72 -0.05]
 [-0.63 -0.07]]
```

The library gives the same solution as the table above, up to the order and sign of the columns: here, the "service" factor comes first and the loadings have the opposite sign. This order and this sign are arbitrary and vary from one library to another, as with the axes of a PCA. A numerical check confirms that our own implementation of varimax matches this one to within $0.01$ and that the communalities have not moved.

![The eight questions in the plane of the two factors: before rotation (left) and after varimax rotation (right). The rotation turns the axes without changing the relative position of the points; after rotation, each question is close to a single axis.](figures/ch03-fa-rotation.png)

The figure shows what the rotation does: **the points do not move** (their relative positions are identical); it is the **axes** that turn. On the left, the two groups of questions sit away from the axes, which makes them hard to read; on the right, each group lines up along one axis. After rotation, the loadings are easy to read: $F_1$ for one group of questions, $F_2$ for the other.

> 💡 **Orthogonal or oblique rotation?** Varimax forces the factors to be **uncorrelated** (the rotation is orthogonal). In reality, though, "taste for the products" and "appreciation of the service" are often somewhat correlated: a customer who is happy overall will tend to rate both highly. **Oblique** rotations (promax, oblimin) allow correlated factors and often produce a cleaner structure, at the price of a slightly more delicate interpretation (two tables of loadings: the "structure" matrix and the "pattern" matrix). We will come back to this point in section 3.2.7.

### 3.2.6 PCA versus factor analysis: which should you choose?

The two methods often give similar results, but they do not answer the same question.

| | **PCA** | **Factor analysis** |
|---|---|---|
| Goal | **Summarize** the variables | **Explain** the correlations by factors |
| Model | None: an exact transformation | $\Sigma=\Lambda\Lambda^\top+\Psi$ (testable) |
| Variance explained | Total (diagonal of $R$ equal to 1) | **Common** only ($\Psi$ absorbs the rest) |
| The components are… | **Combinations** of the variables | Assumed **causes** of the variables |
| Uniqueness of the solution | Unique (up to sign) | **Up to a rotation** |
| Goodness-of-fit test | No | Yes (maximum likelihood) |
| When? | Compress, visualize, preprocess | Build a **measurement scale** (questionnaires), test a theory |

Let us compare, on our data, how each of the two methods "sees" the quality of representation of each question:

```python hide-code
w, V = np.linalg.eigh(R)
o = np.argsort(w)[::-1]
w, V = w[o], V[:, o]
L_pca = V[:, :2] * np.sqrt(w[:2])
h2_pca = (L_pca**2).sum(axis=1)

tab = pd.DataFrame({"share of variance (PCA, 2 comp.)": h2_pca, "communality (FA, 2 factors)": h2_ml}, index=items)
tab.loc["mean"] = tab.mean()
print(tab.round(2).to_string())
```
<!--output-->
```text
      share of variance (PCA, 2 comp.)  communality (FA, 2 factors)
q1                                0.66                         0.56
q2                                0.57                         0.41
q3                                0.59                         0.45
q4                                0.45                         0.28
q5                                0.66                         0.57
q6                                0.57                         0.41
q7                                0.64                         0.53
q8                                0.56                         0.41
mean                              0.59                         0.45
```

Over the eight questions, the share of variance captured averages $0.59$ for the two-component PCA and $0.45$ for the two-factor analysis. PCA attributes **more** variance to its components than factor analysis does to its factors: PCA treats all the variance of a question as "to be explained", whereas factor analysis accepts that part of it is noise specific to the question (the uniqueness). When the variables are highly correlated, the gap is small; when they are not, as here (the within-group correlations are around 0.4 to 0.5), it is noticeable.

### 3.2.7 The reveal: what had been programmed?

The data are simulated. Here is the truth: two latent factors (the quality of the products, the quality of the service) with a correlation of **0.30**, and true loadings of $(0.80,\ 0.70,\ 0.75,\ 0.60)$ for `q1` to `q4` on the first factor and $(0.80,\ 0.70,\ 0.75,\ 0.65)$ for `q5` to `q8` on the second. Each rating was then **rounded and clipped** between 1 and 5, as in a real questionnaire. Let us compare with what the method estimated:

```python hide-code
true_loadings = np.array([0.80, 0.70, 0.75, 0.60, 0.80, 0.70, 0.75, 0.65])
main = pd.concat([rotated.iloc[:4, 0], rotated.iloc[4:, 1]])          # loading on the "right" factor
cross = pd.concat([rotated.iloc[:4, 1], rotated.iloc[4:, 0]]).abs()    # loading on the other factor
review = pd.DataFrame({"true": true_loadings, "estimated (varimax)": main, "cross-loading": cross})
print(review.round(2).to_string())
print("mean absolute error on the main loadings:", np.abs(review["true"] - review["estimated (varimax)"]).mean().round(3))
```
<!--output-->
```text
    true  estimated (varimax)  cross-loading
q1  0.80                 0.75           0.07
q2  0.70                 0.64           0.07
q3  0.75                 0.66           0.12
q4  0.60                 0.52           0.08
q5  0.80                 0.75           0.09
q6  0.70                 0.63           0.11
q7  0.75                 0.72           0.05
q8  0.65                 0.63           0.07
mean absolute error on the main loadings: 0.055
```

> ⚠️ **Why the estimate is not exact.** Three reasons. (1) The **sample** is finite (1,212 respondents): every estimate fluctuates. (2) The ratings were **rounded** to integers from 1 to 5, which weakens the correlations and therefore the loadings (rounding is a form of measurement noise). (3) The true factors are **correlated** (0.30), whereas varimax forces them to be orthogonal: it compensates by giving small **cross-loadings** to the questions of the other group, which explains the nonzero values in the last column.

### 3.2.8 Building two measurement scales

The practical goal of a factor analysis of a questionnaire is to **build scales**: a "products" score and a "service" score, each the mean of the questions in its group. We must then check that the questions of a group form a **consistent** set. The classic indicator is **Cronbach's alpha**:

$$\alpha=\frac{k}{k-1}\Bigl(1-\frac{\sum_{i=1}^k\operatorname{Var}(x_i)}{\operatorname{Var}\bigl(\sum_{i=1}^kx_i\bigr)}\Bigr).$$

It is 0 if the questions are uncorrelated and tends to 1 if they are all perfectly correlated; above 0.7, consistency is called acceptable (a common convention, not a universal law).

```python hide
def cronbach_alpha(D):
    D = np.asarray(D, dtype=float)
    k = D.shape[1]
    return k / (k - 1) * (1 - D.var(axis=0, ddof=1).sum() / D.sum(axis=1).var(ddof=1))

products = Q[["q1", "q2", "q3", "q4"]]
service = Q[["q5", "q6", "q7", "q8"]]
print("alpha, products scale:", round(cronbach_alpha(products), 3))
print("alpha, service scale :", round(cronbach_alpha(service), 3))
print("alpha of the 8 questions together:", round(cronbach_alpha(Q), 3))

scores = pd.DataFrame({"customer_id": q["customer_id"], "product_score": products.mean(axis=1), "service_score": service.mean(axis=1)})
print("correlation between the two scales:", round(scores["product_score"].corr(scores["service_score"]), 3))
```
<!--output-->
```text
alpha, products scale: 0.741
alpha, service scale : 0.784
alpha of the 8 questions together: 0.732
correlation between the two scales: 0.19
```

Both scales are **consistent** ($\alpha=0.74$ and $0.78$, above the 0.7 benchmark). Their correlation, $0.19$, is weaker than the **true** correlation of $0.30$ between the factors: this is the classic effect of **attenuation by measurement error** (each score contains noise specific to its questions, which dilutes the correlation between the underlying factors). Notice that the alpha of the eight questions together is still respectable ($0.73$), but it would be misleading to conclude that there is "a single dimension": a high alpha is compatible with **several** correlated dimensions. It is factor analysis, not alpha, that answers the question "how many dimensions?".

The underlying question remains: are these two scores related to customer behavior? We join them to the customer file (application 3.2 of the workbook details the steps) and look, among the customers who have placed an order, at their correlations with a few variables:

| | average order value | tenure | number of orders | age |
|---|---:|---:|---:|---:|
| "products" score | 0.24 | 0.04 | 0.20 | 0.03 |
| "service" score | 0.09 | 0.16 | 0.16 | −0.00 |

```python hide
c = pd.read_csv("data/customers.csv")
f = scores.merge(c[["customer_id", "repurchase_12m", "average_order", "tenure_months", "orders_per_year", "age"]], on="customer_id")
f = f[f["average_order"] > 0]                     # customers who have placed an order
print(f[["product_score", "service_score", "average_order", "tenure_months", "orders_per_year", "age"]].corr().round(2)
       .loc[["product_score", "service_score"], ["average_order", "tenure_months", "orders_per_year", "age"]].to_string())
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

The two scales are **not redundant**: they are associated with different behaviors. The "products" score is the one more correlated with the **average order value** ($0.24$ versus $0.09$ for the "service" score), while the "service" score is the one more correlated with **tenure** ($0.16$ versus $0.04$). Both are related to the number of orders ($0.20$ and $0.16$), and customers who buy again are more satisfied on both counts. (Among the customers who bought again within twelve months, the average "products" score is $3.80$ versus $3.46$ for the others, and the "service" score is $3.68$ versus $3.41$.)

> 🧪 **The reveal.** This is exactly what had been programmed: the "products" factor mainly drives the order value (and the number of orders), the "service" factor drives tenure, and both increase the probability of repurchase. Note that factor analysis **knew nothing** about these links: it simply separated two dimensions, and their meaning appears when we then compare them with behavior.

> ⚠️ **What we can say, and what we cannot.** These correlations are **modest** (0.24 at most) and prove no causality: a satisfied customer may buy again for reasons that also influence the answers to the questionnaire. But the owner now has two reliable indicators, each summarizing four questions, to follow over time, and a clear working hypothesis: the **product** makes the order value, the **service** makes the loyalty. To check the share of each once the other factors are controlled for, we will need a regression model (chapters 1 and 2) or, for tenure, a survival model (chapter 5).

> ✅ **Key takeaways (factor analysis).**
>
> - The factor model writes $\Sigma=\Lambda\Lambda^\top+\Psi$: the covariances come from **common factors**, the rest is **uniqueness**. The **communality** of a variable is the share of its variance explained by the factors.
> - The loadings are defined only **up to an orthogonal rotation**: we choose the most readable rotation (**varimax** = simple structure; **oblique** if the factors are correlated).
> - We estimate by **principal axes** or **maximum likelihood**; the latter provides a **goodness-of-fit test** and lets us compare models with different $k$.
> - **PCA** = summarize; **factor analysis** = model hidden causes. They differ in the variance they explain (total versus common) and in the status of the axes.
> - For a questionnaire: build **scales**, measure their consistency (**Cronbach's alpha**), and do not confuse a high alpha with a single dimension.

> 📒 **Practice.** Workbook, chapter 3: application 3.2, exercises 3.6 to 3.8.
