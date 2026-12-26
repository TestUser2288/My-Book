## 1.5 ➕ Going further: regularization (Ridge, Lasso, Elastic Net)

> 🧭 **Optional section.** It follows on directly from 1.3 (multicollinearity) and 1.4 (overfitting), and serves as a bridge to machine learning (volume III). You can skip it without losing the thread of the chapter.

> 💡 **Intuition.** When a model has many variables and little data, least squares has **too much freedom**: it uses every coefficient to hug the noise, hence huge and unstable coefficients. **Regularization** puts the coefficients on a **leash**: we minimize the error *plus* a penalty that grows with the size of the coefficients. We accept a small, deliberate bias (the coefficients are "shrunk" toward 0) in exchange for a **sharp drop in variance**. It is a direct application of the bias-variance trade-off, and proof that the Gauss-Markov theorem (1.1.5) has its limits: it says nothing about **biased** estimators.

```python hide
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.linear_model import Ridge, RidgeCV, Lasso, LassoCV, ElasticNetCV, lasso_path, LinearRegression
from sklearn.preprocessing import StandardScaler
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, INK, MUTED, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#0b0b0b", "#898781", "#e34948"
STYLE = {"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e1e0d9",
         "grid.linewidth": 0.6, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
         "savefig.facecolor": "#fcfcfb", "font.size": 10, "axes.edgecolor": "#c3c2b7"}
plt.rcParams.update(STYLE)
```

### 1.5.1 Ridge regression

**The principle.** To the sum of squares we add a penalty on the **squared norm** of the coefficients (leaving out the intercept):

$$\hat{\boldsymbol\beta}_{\text{ridge}}(\lambda)=\arg\min_{\boldsymbol\beta}\ \|\mathbf y-\mathbf X\boldsymbol\beta\|^2+\lambda\|\boldsymbol\beta\|^2,\qquad\lambda\ge0 .$$

The **regularization parameter** $\lambda$ sets how tight the leash is: $\lambda=0$ gives least squares back, and $\lambda\to\infty$ crushes all the coefficients toward 0.

> 📐 **Explicit solution.** The gradient of the objective function is $-2\mathbf X^\top(\mathbf y-\mathbf X\boldsymbol\beta)+2\lambda\boldsymbol\beta$. Setting it to zero:
> $$(\mathbf X^\top\mathbf X+\lambda\mathbf I)\,\hat{\boldsymbol\beta}_{\text{ridge}}=\mathbf X^\top\mathbf y\quad\Longrightarrow\quad\hat{\boldsymbol\beta}_{\text{ridge}}=(\mathbf X^\top\mathbf X+\lambda\mathbf I)^{-1}\mathbf X^\top\mathbf y .$$
> For $\lambda>0$, $\mathbf X^\top\mathbf X+\lambda\mathbf I$ is **always invertible** (its eigenvalues are $\ge\lambda>0$), even if $\mathbf X$ does not have full rank or if $p>n$: regularization also solves the problem of perfect collinearity.

Two practical rules are essential: (1) **the intercept is not penalized** (we simply center $\mathbf y$ and the columns of $\mathbf X$); (2) **the variables must be standardized** (mean 0, standard deviation 1). Otherwise the penalty depends on the units chosen: a variable expressed in a large unit takes small values, so it needs a large coefficient and is penalized more (an income in thousands of dollars is shrunk far more than the same income in dollars).

**Seeing what the penalty does: the SVD.** Let us write the singular value decomposition of the centered $\mathbf X$: $\mathbf X=\mathbf U\mathbf D\mathbf V^\top$ (volume I, section 1.1.4), where the $d_j$ are the singular values. Then

$$\mathbf X\hat{\boldsymbol\beta}_{\text{ridge}}=\sum_{j=1}^p\mathbf u_j\,\frac{d_j^2}{d_j^2+\lambda}\,\mathbf u_j^\top\mathbf y .$$

> 📐 **Proof.** $(\mathbf X^\top\mathbf X+\lambda\mathbf I)^{-1}=\mathbf V(\mathbf D^2+\lambda\mathbf I)^{-1}\mathbf V^\top$ and $\mathbf X^\top\mathbf y=\mathbf V\mathbf D\mathbf U^\top\mathbf y$, so $\mathbf X\hat{\boldsymbol\beta}_{\text{ridge}}=\mathbf U\mathbf D(\mathbf D^2+\lambda\mathbf I)^{-1}\mathbf D\mathbf U^\top\mathbf y$, where the matrix in the middle is diagonal with entries $d_j^2/(d_j^2+\lambda)$. $\square$

Least squares corresponds to $\lambda=0$: all the factors equal 1. Ridge **shrinks** each principal direction $\mathbf u_j$ by a factor $d_j^2/(d_j^2+\lambda)\in(0,1)$: **very little** for the directions in which the data vary a lot (large $d_j$), **a lot** for those in which they vary little (small $d_j$), which are precisely the directions of **near-collinearity**, where the least squares estimate is the most unstable.

**Why a biased estimator can be better.** The mean squared error (MSE) of an estimator splits into $\text{bias}^2+\text{variance}$ (volume I, section 3.2.2). Take the simplest case, where the columns of $\mathbf X$ are orthonormal ($\mathbf X^\top\mathbf X=\mathbf I$): then $\hat\beta_j^{\text{OLS}}=\beta_j+\eta_j$ with $\operatorname{Var}\eta_j=\sigma^2$, and $\hat\beta_j^{\text{ridge}}=\hat\beta_j^{\text{OLS}}/(1+\lambda)$.

> 📐 **The MSE of Ridge is lower than that of OLS for a small $\lambda$.** For Ridge, bias $=-\dfrac{\lambda}{1+\lambda}\beta_j$ and variance $=\dfrac{\sigma^2}{(1+\lambda)^2}$, so
> $$\text{MSE}(\lambda)=\frac{\lambda^2\beta_j^2+\sigma^2}{(1+\lambda)^2}.$$
> Its derivative at $\lambda=0$ is $-2\sigma^2<0$: **the MSE decreases as soon as we move away from $\lambda=0$**, whatever $\beta_j$ is. The minimum is reached at $\lambda^\star=\sigma^2/\beta_j^2$: the right amount of regularization is all the stronger as the noise is large and the signal weak. The gain is no accident: *there is always a $\lambda>0$ for which Ridge beats least squares in MSE*.

**Let us see it by simulation.** Two highly correlated explanatory variables (correlation 0.98), $n=30$, two equal true coefficients of about 0.55 each, and $\sigma=1$. We repeat the experiment 4,000 times and measure the MSE of the estimators for several values of $\lambda$ (the code is in the workbook, application 1.8):

```python hide-code
rng = np.random.default_rng(4)
n_s, rho = 30, 0.98
cov = np.array([[1, rho], [rho, 1]])
Xs = rng.multivariate_normal([0, 0], cov, size=n_s)
Xs = (Xs - Xs.mean(axis=0)) / Xs.std(axis=0)                     # centered and standardized variables, FIXED for the whole experiment
beta_true = np.array([1.0, 1.0]) / np.sqrt(n_s) * 3              # true coefficients (small relative to the noise)
R = 4000
results = {}
for lam in [0, 0.5, 1, 2, 5, 10, 20, 50]:
    M = np.linalg.solve(Xs.T @ Xs + lam * np.eye(2), Xs.T)       # (X'X + lambda I)^-1 X'
    errors = np.empty((R, 2))
    for r in range(R):
        y_s = Xs @ beta_true + rng.normal(0, 1, n_s)
        errors[r] = M @ y_s - beta_true
    if lam == 0:
        errors_ols = errors.copy()
    results[lam] = (np.mean(np.sum(errors**2, axis=1)), np.sum(errors.mean(axis=0)**2), np.sum(errors.var(axis=0)))
table = pd.DataFrame(results, index=["total MSE", "total bias²", "total variance"]).T
table.index.name = "lambda"
print("correlation between the two variables:", round(np.corrcoef(Xs.T)[0, 1], 3))
print(table.round(4).to_string())
print("correlation between the two OLS estimates from the same sample:", round(np.corrcoef(errors_ols.T)[0, 1], 3))
```
<!--output-->
```text
correlation between the two variables: 0.984
        total MSE  total bias²  total variance
lambda                                        
0.0        2.0874       0.0002          2.0872
0.5        0.5132       0.0001          0.5131
1.0        0.2281       0.0003          0.2278
2.0        0.0899       0.0007          0.0892
5.0        0.0332       0.0038          0.0294
10.0       0.0292       0.0128          0.0164
20.0       0.0487       0.0378          0.0109
50.0       0.1310       0.1259          0.0052
correlation between the two OLS estimates from the same sample: -0.984
```

For $\lambda=0$ (least squares), the **variance** dominates: the two estimates are strongly negatively correlated with each other (if one is too high, the other is too low: see the correlation printed above), which makes each of them very unstable. As $\lambda$ increases, the **bias²** grows and the **variance** collapses; the total MSE goes through a **minimum** around $\lambda=10$ (0.029, against 2.09 for least squares: seventy times less), then climbs back up when the bias becomes excessive ($\lambda=50$: 0.13). The best estimator in terms of MSE is therefore **biased**: this does not contradict Gauss-Markov, which only spoke of **unbiased** estimators.

**By hand versus `scikit-learn`.** On the shop's data (age, channel, survey scores), the explicit formula and the `Ridge` function of `scikit-learn` give exactly the same coefficients (to five decimals); those of least squares ($\lambda=0$) are slightly larger:

```python hide
customers = pd.read_csv("data/customers.csv")
df = customers[customers["orders_per_year"] > 0].copy()
df["channel"] = pd.Categorical(df["acquisition_channel"], categories=["Shop", "Website", "Social"])
df["a"] = df["age"] - 36
df["log_order"] = np.log(df["average_order"])
survey = pd.read_csv("data/satisfaction_survey.csv")
survey["product_score"] = survey[["q1", "q2", "q3", "q4"]].mean(axis=1)
survey["service_score"] = survey[["q5", "q6", "q7", "q8"]].mean(axis=1)
dfs = df.merge(survey[["customer_id", "product_score", "service_score"]], on="customer_id").reset_index(drop=True)

# A small set of variables: age, channel, scores
Xp = pd.DataFrame({"age": dfs["a"], "Website": (dfs["channel"] == "Website").astype(float), "Social": (dfs["channel"] == "Social").astype(float),
                   "product_score": dfs["product_score"], "service_score": dfs["service_score"]})
yv = dfs["log_order"].to_numpy()
sc = StandardScaler().fit(Xp)
Z = sc.transform(Xp)
yc = yv - yv.mean()
lam = 50.0
beta_hand = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ yc)
sk = Ridge(alpha=lam).fit(Z, yv)
print(pd.DataFrame({"by hand": beta_hand, "scikit-learn": sk.coef_, "OLS (λ = 0)": LinearRegression().fit(Z, yv).coef_}, index=Xp.columns).round(5).to_string())
```
<!--output-->
```text
               by hand  scikit-learn  OLS (λ = 0)
age            0.09800       0.09800      0.10255
Website       -0.06342      -0.06342     -0.07490
Social        -0.15797      -0.15797     -0.17241
product_score  0.09827       0.09827      0.10322
service_score  0.02016       0.02016      0.02035
```

The two Ridge columns coincide: `scikit-learn` does exactly the calculation in the formula. The Ridge coefficients are **shrunk** compared with least squares, modestly here ($\lambda=50$ is small compared with $n\approx1{,}000$): about 4% for age, 15% for Website, 8% for Social. The shrinkage is strongest for the channel dummies, which are **correlated with each other** (a Website customer is not a Social customer): their directions have small singular values, exactly those that the factor $d_j^2/(d_j^2+\lambda)$ penalizes most.

### 1.5.2 The Lasso: the penalty that eliminates variables

Ridge shrinks all the coefficients, but it **never sets any of them exactly to 0**. The **Lasso** (*Least Absolute Shrinkage and Selection Operator*) replaces the square with the **absolute value**:

$$\hat{\boldsymbol\beta}_{\text{lasso}}(\alpha)=\arg\min_{\boldsymbol\beta}\ \frac1{2n}\|\mathbf y-\mathbf X\boldsymbol\beta\|^2+\alpha\sum_j|\beta_j| .$$

(The $1/(2n)$ scaling is the one used by `scikit-learn`.) This seemingly tiny change has a major consequence: the Lasso produces **sparse** solutions, in which many coefficients are **exactly zero**. It is a regression that **selects** its variables while fitting them.

> 💡 **Why zeros? The geometry.** Minimizing the sum of squares under the constraint $\sum_j\beta_j^2\le r^2$ (Ridge) or $\sum_j|\beta_j|\le r$ (Lasso) gives the same result as the penalized versions. The contour lines of the sum of squares are **ellipses** centered on the least squares solution; the constrained solution is the **first point of contact** between a growing ellipse and the feasible region. For Ridge, the region is a **disk**: the contact happens at some ordinary point of a smooth curve, where no coefficient is zero. For the Lasso, the region is a **diamond** whose **corners lie on the axes**: a growing ellipse very often touches a corner, where one coefficient is exactly zero.

```python hide
def constrained_solution(center, A, region, r, n_pts=4000):
    """Point on the boundary of the region (norm p = 1 or 2, radius r) that minimizes (b-c)'A(b-c)."""
    t = np.linspace(0, 2 * np.pi, n_pts)
    if region == 2:
        pts = r * np.column_stack([np.cos(t), np.sin(t)])
    else:
        c, s_ = np.cos(t), np.sin(t)
        pts = r * np.column_stack([c, s_]) / (np.abs(c) + np.abs(s_))[:, None]
    d = pts - center
    val = np.einsum("ij,jk,ik->i", d, A, d)
    k = np.argmin(val)
    return pts[k], val[k]

center = np.array([2.0, 0.30])                                  # least squares solution
theta = np.deg2rad(-30)
Rot = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
A = Rot @ np.diag([1.0, 3.0]) @ Rot.T                           # elongated ellipses
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
for ax, region, title in zip(axes, [2, 1], ["Ridge: disk constraint", "Lasso: diamond constraint"]):
    r = 1.15
    t = np.linspace(0, 2 * np.pi, 400)
    if region == 2:
        ax.fill(r * np.cos(t), r * np.sin(t), color=BLUE, alpha=0.18)
        ax.plot(r * np.cos(t), r * np.sin(t), color=BLUE, lw=1.8)
    else:
        corners = np.array([[r, 0], [0, r], [-r, 0], [0, -r], [r, 0]])
        ax.fill(corners[:, 0], corners[:, 1], color=BLUE, alpha=0.18)
        ax.plot(corners[:, 0], corners[:, 1], color=BLUE, lw=1.8)
    sol, val = constrained_solution(center, A, region, r)
    for level in [val * 0.25, val * 0.6, val, val * 2.4, val * 5]:           # contour ellipses
        u = np.linspace(0, 2 * np.pi, 400)
        w, V = np.linalg.eigh(A)
        el = np.sqrt(level) * (V @ np.diag(1 / np.sqrt(w)) @ np.vstack([np.cos(u), np.sin(u)])).T + center
        ax.plot(el[:, 0], el[:, 1], color=ORANGE if np.isclose(level, val) else MUTED, lw=1.6 if np.isclose(level, val) else 0.9)
    ax.scatter(*center, color=INK, zorder=5, s=30); ax.annotate("least squares", center, textcoords="offset points", xytext=(6, 6), fontsize=9)
    ax.scatter(*sol, color=RED, zorder=6, s=45); ax.annotate("penalized\nsolution", sol, textcoords="offset points", xytext=(14, -40) if region == 2 else (16, -42), color=RED, fontsize=9)
    ax.axhline(0, color=MUTED, lw=0.8); ax.axvline(0, color=MUTED, lw=0.8)
    ax.set_xlim(-1.6, 3.1); ax.set_ylim(-1.6, 1.9); ax.set_aspect("equal")
    ax.set_xlabel("coefficient β₁"); ax.set_ylabel("coefficient β₂"); ax.set_title(title, fontsize=10.5)
    print(f"{title}: solution = ({sol[0]:.3f}, {sol[1]:.3f})")
plt.tight_layout()
plt.savefig("figures/ch01-ridge-lasso-geometry.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
Ridge: disk constraint: solution = (1.071, 0.420)
Lasso: diamond constraint: solution = (1.150, 0.000)
figure saved
```

![The geometry of regularization. The ellipses are the contour lines of the sum of squares, centered on the least squares solution. On the left (Ridge), the feasible region is a disk and both coordinates of the contact point are nonzero. On the right (Lasso), the region is a diamond: the contact is at the corner, on the axis, with β₂ = 0 exactly.](figures/ch01-ridge-lasso-geometry.png)

**How is the Lasso computed?** It has no closed-form solution (the absolute value is not differentiable at 0), but there is a very simple algorithm: **coordinate descent**. We optimize one coefficient at a time, holding the others fixed, and start over until nothing moves. For standardized variables ($\tfrac1n\mathbf x_j^\top\mathbf x_j=1$), the update of coefficient $j$ is given by **soft thresholding**:

$$\beta_j\leftarrow S\big(\rho_j,\alpha\big),\qquad\rho_j=\frac1n\mathbf x_j^\top\big(\mathbf y-\textstyle\sum_{k\ne j}\mathbf x_k\beta_k\big),\qquad S(\rho,\alpha)=\operatorname{sign}(\rho)\,\max(|\rho|-\alpha,\,0).$$

> 📐 **Why soft thresholding?** Fix the other coefficients: we minimize over $\beta_j$ the function $\tfrac12(\beta_j-\rho_j)^2+\alpha|\beta_j|$ (by expanding and using $\tfrac1n\mathbf x_j^\top\mathbf x_j=1$). For $\beta_j>0$, the derivative is $\beta_j-\rho_j+\alpha$, which is zero at $\beta_j=\rho_j-\alpha$, valid if $\rho_j>\alpha$; the case $\beta_j<0$ is symmetric. If $|\rho_j|\le\alpha$, the right derivative at 0 ($-\rho_j+\alpha$) is $\ge0$ and the left derivative ($-\rho_j-\alpha$) is $\le0$: the minimum is exactly at **0**. The Lasso **sets to 0** any variable whose (partial) correlation with the residual is below the threshold $\alpha$, and **shrinks the others by $\alpha$**.

Written by hand, this coordinate descent gives exactly the coefficients of `scikit-learn`. With $\alpha=0.05$, we find 0.053 for age, −0.075 for Social, 0.055 for the product score, and **exactly zero** for `Website` and `service_score` (least squares gave 0.103, −0.172, 0.103, −0.075 and 0.020 respectively).

```python hide
def lasso_coordinate_descent(Z, y, alpha, n_iter=500):
    n_, p_ = Z.shape
    beta = np.zeros(p_)
    for _ in range(n_iter):
        for j in range(p_):
            r_partial = y - Z @ beta + Z[:, j] * beta[j]              # residual after removing the effect of every variable except j
            rho = Z[:, j] @ r_partial / n_
            beta[j] = np.sign(rho) * max(abs(rho) - alpha, 0.0)        # soft thresholding
    return beta

alpha = 0.05
b_hand = lasso_coordinate_descent(Z, yc, alpha)
b_sk = Lasso(alpha=alpha, max_iter=100000, tol=1e-12).fit(Z, yv).coef_
print(pd.DataFrame({"by hand": b_hand, "scikit-learn": b_sk, "OLS": LinearRegression().fit(Z, yv).coef_}, index=Xp.columns).round(5).to_string())
print("coefficients exactly zero (by hand):", list(Xp.columns[b_hand == 0]))
```
<!--output-->
```text
               by hand  scikit-learn      OLS
age            0.05297       0.05297  0.10255
Website       -0.00000      -0.00000 -0.07490
Social        -0.07486      -0.07486 -0.17241
product_score  0.05465       0.05465  0.10322
service_score  0.00000       0.00000  0.02035
coefficients exactly zero (by hand): ['Website', 'service_score']
```

This match validates the algorithm. But look at what this arbitrarily chosen threshold $\alpha=0.05$ does: the Lasso sets to zero `service_score`, which (in the true model) has no direct effect on the order value, but also `Website`, which **does have** a real effect (about −15%, 1.2.2), and it roughly **halves** the other coefficients. This penalty is therefore **too strong**: a badly chosen $\alpha$ removes real variables and underestimates effects. Hence the importance of choosing $\alpha$ by cross-validation, which we do now.

### 1.5.3 Elastic Net: a compromise

The Lasso has a weakness: faced with a **group of highly correlated variables**, it picks one of them almost at random and eliminates the others, in an unstable way. Ridge, on the contrary, spreads the weight among them. The **Elastic Net** combines the two penalties:

$$\frac1{2n}\|\mathbf y-\mathbf X\boldsymbol\beta\|^2+\alpha\Big(\rho\sum_j|\beta_j|+\frac{1-\rho}2\sum_j\beta_j^2\Big),\qquad\rho\in[0,1].$$

For $\rho=1$ it is the Lasso; for $\rho\to0$, Ridge. It gives **sparse** solutions while remaining **stable** when variables are correlated. Both $\alpha$ and $\rho$ are chosen by cross-validation.

### 1.5.4 Many variables, few customers: the experiment

Let us put the three methods to the test (step-by-step code in the workbook, application 1.9) in a realistic **exploratory analysis** scenario: we have **35 candidate variables** to predict a customer's log order value, and only **120 customers** to train the model. Among these 35 variables, 4 carry a real signal (age, two channel dummies, the product score), a few are **plausible but useless variables** (city, welcome offer, service score, curvature in age, interactions), and **20 are pure noise** that we add ourselves (numbers drawn at random: "variables" that have nothing to do with the customers). We test on the other 956 customers of the survey.

```python hide
rng = np.random.default_rng(31)
city = dfs["customer_id"].map(customers.set_index("customer_id")["city"])
cities = pd.get_dummies(city, prefix="city", drop_first=True, dtype=float)       # 5 dummies (Another city = reference)
F = pd.DataFrame({
    "age": dfs["a"].astype(float), "age_squared": dfs["a"].astype(float) ** 2, "age_cubed": dfs["a"].astype(float) ** 3,
    "channel_Website": (dfs["channel"] == "Website").astype(float), "channel_Social": (dfs["channel"] == "Social").astype(float),
    "welcome_offer": dfs["customer_id"].map(customers.set_index("customer_id")["welcome_offer"]).astype(float),
    "product_score": dfs["product_score"], "service_score": dfs["service_score"],
    "age_x_Website": dfs["a"] * (dfs["channel"] == "Website").astype(float), "age_x_Social": dfs["a"] * (dfs["channel"] == "Social").astype(float),
})
F = pd.concat([F, cities], axis=1)
noise = pd.DataFrame(rng.normal(size=(len(F), 20)), columns=[f"noise_{i+1:02d}" for i in range(20)])
F = pd.concat([F, noise], axis=1)
signal = ["age", "channel_Website", "channel_Social", "product_score"]         # the variables that have a REAL effect in the simulation
print("number of candidate variables:", F.shape[1], "| of which pure noise:", 20, "| customers:", len(F))

order = rng.permutation(len(F))
tr, te = order[:120], order[120:]
sc = StandardScaler().fit(F.iloc[tr])
Ztr, Zte = sc.transform(F.iloc[tr]), sc.transform(F.iloc[te])
ytr, yte = yv[tr], yv[te]
print("training:", len(tr), "customers | test:", len(te), "customers")
```
<!--output-->
```text
number of candidate variables: 35 | of which pure noise: 20 | customers: 1076
training: 120 customers | test: 956 customers
```

Let us train five models: **least squares with all 35 variables**, a **benchmark** model that contains only the true variables (out of reach in practice, since we do not know which ones are true), then **Ridge**, **Lasso** and **Elastic Net** with the penalty chosen by 10-fold cross-validation on the training sample.

```python hide-code
def rmse(y, p):
    return float(np.sqrt(np.mean((y - p) ** 2)))

names = list(F.columns)
idx_signal = [names.index(v) for v in signal]
models = {}
models["OLS, 35 variables"] = LinearRegression().fit(Ztr, ytr)
ref = LinearRegression().fit(Ztr[:, idx_signal], ytr)
ridge = RidgeCV(alphas=np.logspace(-1, 3.5, 60), cv=10).fit(Ztr, ytr)
lasso = LassoCV(alphas=100, cv=10, random_state=0, max_iter=100000).fit(Ztr, ytr)
enet = ElasticNetCV(l1_ratio=[0.2, 0.5, 0.8, 0.95], alphas=60, cv=10, random_state=0, max_iter=100000).fit(Ztr, ytr)
models.update({"Ridge (λ by CV)": ridge, "Lasso (α by CV)": lasso, "Elastic Net (CV)": enet})

rows = [{"model": "intercept only", "RMSE train": rmse(ytr, np.full(len(ytr), ytr.mean())), "RMSE test": rmse(yte, np.full(len(yte), ytr.mean())),
         "nonzero variables": 0, "of which noise": 0}]
rows.append({"model": "benchmark: 4 true variables", "RMSE train": rmse(ytr, ref.predict(Ztr[:, idx_signal])),
             "RMSE test": rmse(yte, ref.predict(Zte[:, idx_signal])), "nonzero variables": 4, "of which noise": 0})
for name, m in models.items():
    coef = m.coef_
    nonzero = np.abs(coef) > 1e-10
    rows.append({"model": name, "RMSE train": rmse(ytr, m.predict(Ztr)), "RMSE test": rmse(yte, m.predict(Zte)),
                 "nonzero variables": int(nonzero.sum()), "of which noise": int(sum(nonzero[i] for i, n in enumerate(names) if n.startswith("noise")))})
res = pd.DataFrame(rows).set_index("model")
print(res.round(4).to_string())
print()
print(f"Ridge: chosen lambda = {ridge.alpha_:.1f} | Lasso: chosen alpha = {lasso.alpha_:.4f} | Elastic Net: alpha = {enet.alpha_:.4f}, rho = {enet.l1_ratio_}")
```
<!--output-->
```text
                             RMSE train  RMSE test  nonzero variables  of which noise
model                                                                                
intercept only                   0.3803     0.4039                  0               0
benchmark: 4 true variables      0.3093     0.3612                  4               0
OLS, 35 variables                0.2728     0.4152                 35              20
Ridge (λ by CV)                  0.3200     0.3765                 35              20
Lasso (α by CV)                  0.3032     0.3609                 15               7
Elastic Net (CV)                 0.3038     0.3608                 15               7

Ridge: chosen lambda = 134.0 | Lasso: chosen alpha = 0.0250 | Elastic Net: alpha = 0.0266, rho = 0.95
```

Let us read this table, which holds almost the whole lesson:

- **Least squares with 35 variables** has the lowest training error (0.273: it fits the noise) but **the worst** test error (0.415), **worse than that of the plain intercept** (0.404): with 35 variables for 120 customers, the model predicts less well than having no model at all. This is overfitting in all its glory.
- **Ridge** corrects a good part of the problem by shrinking (test error 0.377), but it keeps all 35 variables with a nonzero coefficient (including the 20 noise variables).
- The **Lasso** and the **Elastic Net** do better still: they keep only 15 variables, and their test error (0.361) **equals** that of the **benchmark** (0.361), a model that knows the true variables in advance, which nobody ever does in practice. (The Lasso's very slight lead over the benchmark, 0.3609 against 0.3612, is within sampling noise: do not read anything into it.)
- These methods do not select perfectly: of the 15 variables kept, **7 are noise**. But they keep them with **small** coefficients.

The coefficients kept by the Lasso, compared with those of least squares, tell the same story.

```python hide
coef = pd.DataFrame({"OLS": models["OLS, 35 variables"].coef_, "Ridge": ridge.coef_, "Lasso": lasso.coef_, "Elastic Net": enet.coef_}, index=names)
shown = coef[(coef["Lasso"].abs() > 1e-10) | coef.index.isin(signal)]
print("coefficients (standardized variables) for the variables kept by the Lasso or truly useful:")
print(shown.round(3).to_string())
print()
print("noise variables: largest |coefficient| OLS =", round(coef.loc[coef.index.str.startswith("noise"), "OLS"].abs().max(), 3),
      "| Ridge =", round(coef.loc[coef.index.str.startswith("noise"), "Ridge"].abs().max(), 3),
      "| Lasso =", round(coef.loc[coef.index.str.startswith("noise"), "Lasso"].abs().max(), 3))
```
<!--output-->
```text
coefficients (standardized variables) for the variables kept by the Lasso or truly useful:
                   OLS  Ridge  Lasso  Elastic Net
age              0.165  0.033  0.050        0.050
age_squared      0.052  0.015  0.011        0.010
channel_Website -0.174 -0.033 -0.091       -0.090
channel_Social  -0.218 -0.056 -0.132       -0.131
product_score    0.106  0.053  0.096        0.095
age_x_Social    -0.005  0.022  0.026        0.026
city_City D     -0.067 -0.021 -0.013       -0.013
city_City E     -0.037  0.013  0.004        0.003
noise_01         0.073  0.024  0.025        0.024
noise_02         0.060  0.012  0.013        0.012
noise_11        -0.034 -0.016 -0.005       -0.004
noise_13        -0.052 -0.013 -0.004       -0.003
noise_14         0.020  0.020  0.021        0.021
noise_19         0.013  0.015  0.004        0.003
noise_20        -0.054 -0.021 -0.014       -0.014

noise variables: largest |coefficient| OLS = 0.073 | Ridge = 0.024 | Lasso = 0.025
```

The Lasso keeps **all four true variables** (age, Website, Social, product score), with coefficients from 0.05 to 0.13 in absolute value, and lets through 7 noise variables whose coefficients are **at most 0.025**, half the smallest coefficient of a true variable: the order of magnitude helps to tell them apart. With least squares, on the other hand, the noise variables reach 0.073, a coefficient of the same order as that of the product score (0.106): the difference can no longer be seen. Notice too how far the OLS coefficients of the true variables are from those of the Lasso (age: 0.165 against 0.050). Two things add up here: the OLS coefficients are very **unstable** (age is correlated with its square, its cube and the interactions), while those of the Lasso are deliberately **pulled toward 0**.

**Regularization paths.** To see regularization at work, we plot how each coefficient changes as the penalty varies, from very strong (all the coefficients at 0) to very weak (least squares again).

```python hide
alphas_l, coefs_l, _ = lasso_path(Ztr, ytr - ytr.mean(), alphas=80)
alphas_r = np.logspace(-1, 4, 80)
coefs_r = np.array([np.linalg.solve(Ztr.T @ Ztr + a * np.eye(Ztr.shape[1]), Ztr.T @ (ytr - ytr.mean())) for a in alphas_r]).T
colors = {"age": VIOLET, "channel_Website": AQUA, "channel_Social": ORANGE, "product_score": BLUE}
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4), sharey=True)
for ax, al, cf, title, chosen in [(ax1, alphas_r, coefs_r, "Ridge", ridge.alpha_), (ax2, alphas_l, coefs_l, "Lasso", lasso.alpha_)]:
    for i, name in enumerate(names):
        if name in colors:
            continue
        ax.plot(np.log10(al), cf[i], color=MUTED, lw=0.7, alpha=0.55)
    for i, name in enumerate(names):
        if name in colors:
            ax.plot(np.log10(al), cf[i], color=colors[name], lw=2.2, label=name.replace("_", " "))
    ax.axvline(np.log10(chosen), color=INK, ls="--", lw=1)
    ax.text(np.log10(chosen), ax.get_ylim()[1] * 0.92, " chosen by\n cross-validation", fontsize=8.5, va="top")
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.set_xlabel("penalty: log10(λ)" if title == "Ridge" else "penalty: log10(α)")
    ax.set_title(title + ": coefficients (standardized variables)", fontsize=10.5)
ax1.set_ylabel("value of the coefficient")
ax1.legend(frameon=False, fontsize=8.5, loc="lower left")
ax1.invert_xaxis(); ax2.invert_xaxis()
plt.tight_layout()
plt.savefig("figures/ch01-regularization-paths.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Regularization paths (left: Ridge; right: Lasso). The coefficients of the four true variables are in color, those of the 31 other variables in gray. The further right we go (weak penalty), the larger the coefficients. The Lasso sets the coefficients to zero one by one; Ridge shrinks them all together without ever making them zero. The dashed line marks the penalty chosen by cross-validation.](figures/ch01-regularization-paths.png)

On the left of each plot, the penalty is huge and all the coefficients are at 0 (Lasso) or close to it (Ridge); moving to the right, the penalty loosens and the coefficients spread out. With the Lasso, the variables **enter one by one**, roughly in order of predictive power: the product score, age and Social appear first; Website, although its effect is real, only appears at about the same time as the first noise variables (it is partly redundant with Social, as we saw with Ridge); the noise variables enter with small coefficients. At the value chosen by cross-validation (dashed line), we are in the zone where the signal is captured and most of the noise is still kept out. With Ridge, all the coefficients shrink **together**: the noise is not eliminated, only toned down.

### 1.5.5 Precautions

- **Always standardize** the variables (and estimate the mean and the standard deviation on the **training** sample only, never on the test data: otherwise information leaks from the test set into the model).
- Choose $\lambda$ **by cross-validation** on the training set; look at the test sample only at the very end.
- Regularized coefficients are **biased** by construction: we do not interpret them as effects ("all else being equal") with the same confidence. There are no "standard" p-values or confidence intervals: the formulas of 1.2 no longer apply, and selection by the Lasso raises precisely the problem of inference **after selection** discussed in 1.4.5.
- Regularization is aimed at **prediction**. To estimate a specific effect and describe it to the owner, we usually go back to a simpler, interpretable model, possibly **chosen** with the help of the Lasso, but **refitted** on new data.
- **Link with the Bayesian approach (chapter 6).** Ridge is equivalent to a Bayesian approach in which each coefficient has a **normal** *prior* centered on 0 (the coefficient is "probably small"), and the Lasso to a **Laplace** *prior* (more sharply peaked at 0, hence the zeros). Section 6.1 will return to this interpretation: there, $\lambda$ is the ratio between the variance of the noise and that of the prior.

> 📒 **Practice.** Workbook, chapter 1: applications 1.8 and 1.9, exercise 1.11.

> ✅ **Key takeaways (1.5).**
> - Ridge: $\hat{\boldsymbol\beta}=(\mathbf X^\top\mathbf X+\lambda\mathbf I)^{-1}\mathbf X^\top\mathbf y$; it **shrinks** the directions with little variation ($d_j^2/(d_j^2+\lambda)$), is always defined, and reduces the variance at the cost of a **bias**: the MSE improves for a small $\lambda$ (with the optimum at $\sigma^2/\beta^2$ in the orthonormal case).
> - Lasso: penalty $\sum|\beta_j|$; it produces **sparse** solutions (soft thresholding, coordinate descent) and serves as a **variable selection** tool. Elastic Net: a mix of the two, stable with correlated variables.
> - Standardize, do not penalize the intercept, choose $\lambda$ by cross-validation, evaluate on test data that have not been used.
> - Many variables for little data: least squares overfits (here, it does worse than the plain intercept); regularization catches up with the predictions of the best possible model. But its coefficients are not interpreted like those of an ordinary model.
