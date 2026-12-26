## 1.1 The linear model and least squares

> 💡 **Intuition.** You have a cloud of points and you want to lay **the best-fitting line** through it. But "best" is vague: a line can pass through some points and miss others. The **least squares** criterion settles the matter: we measure the vertical gap between each point and the line, we **square each gap** (so that positive and negative gaps do not cancel out, and to punish large gaps more severely), we add everything up, and we choose the line that makes this sum **as small as possible**. This whole chapter is the study of that idea, with one or several explanatory variables.

### 1.1.1 A tiny example, entirely by hand

For four orders, the owner wrote down the **number of items** and the **total amount** in \$:

| Order | Items $x$ | Amount $y$ (\$) |
|---|---|---|
| A | 1 | 22 |
| B | 2 | 41 |
| C | 3 | 66 |
| D | 4 | 79 |

She is looking for a line $y=\beta_0+\beta_1x$: $\beta_0$ would be a fixed cost (packaging, delivery) and $\beta_1$ the average price of one more item. Each order gives one equation, and we stack them in **matrix form** (volume I, section 1.1.2):

$$\underbrace{\begin{pmatrix}22\\41\\66\\79\end{pmatrix}}_{\mathbf y}\;\approx\;\underbrace{\begin{pmatrix}1&1\\1&2\\1&3\\1&4\end{pmatrix}}_{\mathbf X}\underbrace{\begin{pmatrix}\beta_0\\\beta_1\end{pmatrix}}_{\boldsymbol\beta}$$

The first column of $\mathbf X$ contains only 1s: it is there to carry the constant $\beta_0$. We will prove later (1.1.3) that the best line in the least squares sense is given by the formula

$$\hat{\boldsymbol\beta}=(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\mathbf y .$$

Let us compute it by hand. First, the two matrix products:

$$\mathbf X^\top\mathbf X=\begin{pmatrix}4&10\\10&30\end{pmatrix},\qquad \mathbf X^\top\mathbf y=\begin{pmatrix}22+41+66+79\\ 22\cdot1+41\cdot2+66\cdot3+79\cdot4\end{pmatrix}=\begin{pmatrix}208\\618\end{pmatrix}.$$

The determinant of $\mathbf X^\top\mathbf X$ is $4\times30-10\times10=20$. The inverse of a $2\times2$ matrix is obtained by swapping the diagonal terms, changing the sign of the other two and dividing by the determinant:

$$(\mathbf X^\top\mathbf X)^{-1}=\frac1{20}\begin{pmatrix}30&-10\\-10&4\end{pmatrix},\qquad
\hat{\boldsymbol\beta}=\frac1{20}\begin{pmatrix}30\cdot208-10\cdot618\\-10\cdot208+4\cdot618\end{pmatrix}=\frac1{20}\begin{pmatrix}60\\392\end{pmatrix}=\begin{pmatrix}3\\19.6\end{pmatrix}.$$

So the best line is $\hat y=3+19.6\,x$: a fixed cost of \$3, plus \$19.60 per item. The fitted values are $22.6;\ 42.2;\ 61.8;\ 81.4$, and the **residuals** (gaps between the actual and the fitted values) are $-0.6;\ -1.2;\ +4.2;\ -2.4$. They sum to zero, and the sum of their squares is $0.36+1.44+17.64+5.76=25.2$. A computer calculation confirms these values.

```python hide
import numpy as np

x = np.array([1, 2, 3, 4])
y = np.array([22, 41, 66, 79])
X = np.column_stack([np.ones(4), x])          # the column of 1s, then x

XtX = X.T @ X
Xty = X.T @ y
beta = np.linalg.solve(XtX, Xty)              # solves (X'X) beta = X'y

print("X'X =\n", XtX)
print("X'y =", Xty)
print("beta hat =", beta)

fitted = X @ beta
residuals = y - fitted
print("fitted values:", fitted)
print("residuals    :", residuals.round(2))
print("sum of the residuals    :", round(residuals.sum(), 10))
print("sum of the squares (RSS):", round((residuals**2).sum(), 2))
```
<!--output-->
```text
X'X =
 [[ 4. 10.]
 [10. 30.]]
X'y = [208. 618.]
beta hat = [ 3.  19.6]
fitted values: [22.6 42.2 61.8 81.4]
residuals    : [-0.6 -1.2  4.2 -2.4]
sum of the residuals    : 0.0
sum of the squares (RSS): 25.2
```

In practice, software does not compute the inverse of $\mathbf X^\top\mathbf X$: it **solves** the system $\mathbf X^\top\mathbf X\,\boldsymbol\beta=\mathbf X^\top\mathbf y$, which is faster and above all **more accurate** (this is the lesson of section 1.5.4 of volume I on conditioning). Here is the result as a picture.

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, INK, MUTED = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#898781"
STYLE = {"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e1e0d9",
         "grid.linewidth": 0.6, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
         "savefig.facecolor": "#fcfcfb", "font.size": 10, "axes.edgecolor": "#c3c2b7"}
plt.rcParams.update(STYLE)

fig, ax = plt.subplots(figsize=(6.4, 4.2))
xs = np.linspace(0.6, 4.4, 50)
ax.plot(xs, beta[0] + beta[1] * xs, color=BLUE, lw=2)
ax.scatter(x, y, color=INK, zorder=3, s=40)
for xi, yi, fi in zip(x, y, fitted):
    ax.plot([xi, xi], [yi, fi], color=ORANGE, lw=2)             # the residual: a vertical segment
for xi, yi, name in zip(x, y, "ABCD"):
    ax.annotate(name, (xi, yi), textcoords="offset points", xytext=(-12, 4), color=INK)
ax.text(2.45, 30, "least squares line\nŷ = 3 + 19.6 x", color=BLUE)
ax.text(3.08, 60, "residual", color=ORANGE)
ax.set_xlabel("number of items")
ax.set_ylabel("order amount ($)")
ax.set_xlim(0.5, 4.6)
ax.set_ylim(10, 95)
plt.savefig("figures/ch01-line-4-points.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Four orders, the least squares line and the residuals (vertical segments). The line is the one that minimizes the sum of the squares of these segments.](figures/ch01-line-4-points.png)

> 🧪 **Two properties worth noticing.** (1) The residuals sum to zero (up to rounding errors). (2) The product $\mathbf X^\top\mathbf e$ is zero, where $\mathbf e$ is the vector of residuals: the residuals are *orthogonal* to each column of $\mathbf X$. We prove both in 1.1.3, and they will play a central role.

```python hide
print("X' e =", (X.T @ residuals).round(10))
```
<!--output-->
```text
X' e = [ 0. -0.]
```

### 1.1.2 The linear model: what we assume

Let us move from four points to a real statistical model. We observe $n$ individuals. For individual $i$, we have a variable to be explained $y_i$ (the **response**) and $p-1$ explanatory variables $x_{i1},\dots,x_{i,p-1}$ (the **predictors**, or *covariates*). The **linear regression model** states that

$$y_i=\beta_0+\beta_1x_{i1}+\dots+\beta_{p-1}x_{i,p-1}+\varepsilon_i,\qquad\text{that is}\qquad \mathbf y=\mathbf X\boldsymbol\beta+\boldsymbol\varepsilon .$$

Here $\mathbf X$ is the **design matrix**, of size $n\times p$ (first column of 1s), $\boldsymbol\beta$ is the vector of the $p$ unknown coefficients, and $\boldsymbol\varepsilon$ is the vector of **errors**: everything the model does not explain (forgotten variables, chance, measurement errors). The errors are never observed; what we compute are **residuals** $\hat\varepsilon_i=y_i-\hat y_i$, which approximate them.

For the formulas that follow to have a statistical meaning, we make some **assumptions**. We number them, because we will come back to them throughout the chapter:

| | Assumption | What it says | What it is for |
|---|---|---|---|
| **H1** | **Linearity** | $\mathbb E[y_i\mid x_i]$ is a linear combination of the **parameters** $\beta_j$ | the expected value of $\mathbf y$ is $\mathbf X\boldsymbol\beta$ |
| **H2** | **Full rank** | the columns of $\mathbf X$ are linearly independent ($\operatorname{rank}\mathbf X=p$, so $n\ge p$) | $\mathbf X^\top\mathbf X$ is invertible: $\hat{\boldsymbol\beta}$ exists and is unique |
| **H3** | **Exogeneity** | $\mathbb E[\boldsymbol\varepsilon\mid\mathbf X]=\mathbf 0$: the errors are "neutral" with respect to the predictors | $\hat{\boldsymbol\beta}$ is **unbiased** |
| **H4** | **Spherical errors** | $\operatorname{Var}(\boldsymbol\varepsilon\mid\mathbf X)=\sigma^2\mathbf I_n$: **constant** variance (homoscedasticity) and **uncorrelated** errors | variance formula of $\hat{\boldsymbol\beta}$, Gauss-Markov theorem |
| **H5** | **Normality** | $\boldsymbol\varepsilon\sim\mathcal N(\mathbf 0,\sigma^2\mathbf I_n)$ | **exact** $t$ and $F$ tests, confidence intervals |

> ⚠️ **"Linear" means linear in the parameters, not in the variables.** The model $y=\beta_0+\beta_1x+\beta_2x^2+\varepsilon$ is a linear model (it is a linear combination of $\beta_0,\beta_1,\beta_2$; the column $x^2$ is simply one more column in $\mathbf X$). So is $\log y=\beta_0+\beta_1\log x+\varepsilon$. On the other hand, $y=\beta_0e^{\beta_1x}+\varepsilon$ is not linear: $\beta_1$ sits inside the exponential. This is what allows linear regression to fit curves, and not only straight lines.

> 💡 **The role of each assumption.** Not every conclusion needs all of them. H1 to H3 are enough to guarantee that the coefficients are right on average (no bias). We also need H4 to know **what precision** we reach and to compare estimators (Gauss-Markov). We need H5 for exact tests and confidence intervals when $n$ is small (when $n$ is large, the central limit theorem, volume I section 2.4.3, makes H5 less important). Section 1.3 will show how to **check** these assumptions.

### 1.1.3 The normal equations: proof

**Goal.** Find the vector $\boldsymbol\beta$ that minimizes the sum of the squared residuals

$$S(\boldsymbol\beta)=\|\mathbf y-\mathbf X\boldsymbol\beta\|^2=(\mathbf y-\mathbf X\boldsymbol\beta)^\top(\mathbf y-\mathbf X\boldsymbol\beta).$$

> 📐 **Proof.** Expand the product (remembering that $\boldsymbol\beta^\top\mathbf X^\top\mathbf y$ is a number, and therefore equal to its transpose $\mathbf y^\top\mathbf X\boldsymbol\beta$):
> $$S(\boldsymbol\beta)=\mathbf y^\top\mathbf y-2\,\boldsymbol\beta^\top\mathbf X^\top\mathbf y+\boldsymbol\beta^\top\mathbf X^\top\mathbf X\boldsymbol\beta .$$
> **Gradient** (volume I, section 1.2.2): the rules $\nabla_{\boldsymbol\beta}(\mathbf a^\top\boldsymbol\beta)=\mathbf a$ and $\nabla_{\boldsymbol\beta}(\boldsymbol\beta^\top\mathbf A\boldsymbol\beta)=2\mathbf A\boldsymbol\beta$ (for symmetric $\mathbf A$) give
> $$\nabla S(\boldsymbol\beta)=-2\,\mathbf X^\top\mathbf y+2\,\mathbf X^\top\mathbf X\,\boldsymbol\beta .$$
> At a minimum the gradient is zero, hence the **normal equations**:
> $$\boxed{\;\mathbf X^\top\mathbf X\,\hat{\boldsymbol\beta}=\mathbf X^\top\mathbf y\;}$$
> **It is indeed a minimum, and it is unique.** The Hessian matrix of $S$ is $2\mathbf X^\top\mathbf X$. For any vector $\mathbf v\neq\mathbf 0$, $\mathbf v^\top\mathbf X^\top\mathbf X\mathbf v=\|\mathbf X\mathbf v\|^2\ge0$, and this quantity is **strictly positive** if $\mathbf X\mathbf v\neq\mathbf 0$, which H2 guarantees (independent columns). So the Hessian is positive definite: $S$ is **strictly convex** (volume I, section 1.3.2), it has a single critical point, and that point is its global minimum. Under H2, $\mathbf X^\top\mathbf X$ is invertible and $\hat{\boldsymbol\beta}=(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\mathbf y$. $\square$

Two immediate consequences. The $j$-th normal equation reads $\mathbf x_j^\top(\mathbf y-\mathbf X\hat{\boldsymbol\beta})=0$, that is

$$\mathbf X^\top\hat{\boldsymbol\varepsilon}=\mathbf 0 :$$

**the residuals are orthogonal to each column of $\mathbf X$**. In particular, since the first column is made of 1s, $\sum_i\hat\varepsilon_i=0$: *as long as the model contains a constant*, the residuals sum to zero. We observed both facts in 1.1.1.

**Another road to the same solution: gradient descent.** In volume I (section 1.3.3), we learned to walk down a slope step by step. The function to minimize here is $S$, with gradient $-2\mathbf X^\top(\mathbf y-\mathbf X\boldsymbol\beta)$: by descending it (after **centering** $x$, which speeds up convergence), we find the same solution, $(3,\ 19.6)$ for our four orders, in a few dozen steps (workbook, application 1.1).


In practice, software uses neither the inverse nor gradient descent for ordinary linear regression, but a **QR factorization** of $\mathbf X$ (or an SVD, volume I section 1.1.4), which is numerically far more stable. Gradient descent comes into its own again with very large datasets and with models that have no closed formula: the logistic regression of chapter 2, for example, is fitted by an iterative algorithm from the same family.

### 1.1.4 The geometry of least squares: a projection

The normal equations hide a very powerful geometric picture. Let us see the $n$ observations $\mathbf y$ as **a single point** (a vector) in the space $\mathbb R^n$. The columns of $\mathbf X$ span a subspace of dimension $p$ (here, a plane if $p=2$). The values $\mathbf X\boldsymbol\beta$ that the model can produce are exactly the points of this subspace. Looking for the $\boldsymbol\beta$ that minimizes $\|\mathbf y-\mathbf X\boldsymbol\beta\|$ means **looking for the point of the subspace closest to $\mathbf y$**, and geometry tells us that this is the **orthogonal projection** of $\mathbf y$ onto the subspace.

```python hide
fig, ax = plt.subplots(figsize=(6.4, 4.2))
ax.set_xlim(-0.3, 6.6); ax.set_ylim(-0.9, 3.9); ax.set_aspect("equal"); ax.axis("off")
ax.plot([0, 6.2], [0, 1.24], color=MUTED, lw=4, alpha=0.45, solid_capstyle="round")
ax.text(0.1, -0.5, "subspace spanned by the columns of X", color=MUTED)
yv = np.array([4.0, 3.2])
d = np.array([5.0, 1.0]) / np.linalg.norm([5.0, 1.0])                  # direction of the subspace
pv = (yv @ d) * d                                                       # orthogonal projection of y
ax.annotate("", xy=yv, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=2))
ax.annotate("", xy=pv, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=2))
ax.plot([yv[0], pv[0]], [yv[1], pv[1]], color=ORANGE, lw=2, ls="--")
n = np.array([-d[1], d[0]])                                             # small square: right angle at ŷ
c = 0.22
ax.plot([pv[0] + c * d[0] * -1, pv[0] - c * d[0] + c * n[0], pv[0] + c * n[0]],
        [pv[1] + c * d[1] * -1, pv[1] - c * d[1] + c * n[1], pv[1] + c * n[1]], color=ORANGE, lw=1.2)
ax.text(yv[0] + 0.12, yv[1] + 0.05, "y  (the data)", color=INK)
ax.text(pv[0] + 0.15, pv[1] - 0.55, "ŷ = Xβ̂\n(best point of the model)", color=BLUE)
ax.text(pv[0] + 0.25, 2.0, "residual ε̂\n(perpendicular)", color=ORANGE)
plt.savefig("figures/ch01-projection.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Least squares as a projection: ŷ is the point of the subspace closest to y, and the residual is perpendicular to the subspace.](figures/ch01-projection.png)

> 📐 **The hat matrix.** Since $\hat{\mathbf y}=\mathbf X\hat{\boldsymbol\beta}=\mathbf X(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\mathbf y$, we have $\hat{\mathbf y}=\mathbf H\mathbf y$ with
> $$\mathbf H=\mathbf X(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\qquad(\text{the "hat matrix", because it puts a hat on }\mathbf y).$$
> It is **symmetric** ($\mathbf H^\top=\mathbf H$, because $(\mathbf X^\top\mathbf X)^{-1}$ is symmetric) and **idempotent**:
> $$\mathbf H^2=\mathbf X(\mathbf X^\top\mathbf X)^{-1}\underbrace{\mathbf X^\top\mathbf X(\mathbf X^\top\mathbf X)^{-1}}_{=\mathbf I}\mathbf X^\top=\mathbf H .$$
> This is what characterizes an **orthogonal projection**: projecting twice is the same as projecting once. The residual is $\hat{\boldsymbol\varepsilon}=\mathbf y-\mathbf H\mathbf y=(\mathbf I-\mathbf H)\mathbf y$, and $\mathbf I-\mathbf H$ is the projection onto the **orthogonal** subspace. Finally, the trace of a projection is the dimension of its image:
> $$\operatorname{tr}(\mathbf H)=p,\qquad\operatorname{tr}(\mathbf I-\mathbf H)=n-p .$$
> (Indeed $\operatorname{tr}(\mathbf X(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top)=\operatorname{tr}((\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\mathbf X)=\operatorname{tr}(\mathbf I_p)=p$, because the trace does not change under circular permutation.)
> **Pythagoras** then applies: $\|\mathbf y\|^2=\|\hat{\mathbf y}\|^2+\|\hat{\boldsymbol\varepsilon}\|^2$.

For our four orders, a computer calculation gives the matrix

$$\mathbf H\approx\begin{pmatrix}0.7&0.4&0.1&-0.2\\0.4&0.3&0.2&0.1\\0.1&0.2&0.3&0.4\\-0.2&0.1&0.4&0.7\end{pmatrix},$$

which is indeed symmetric and idempotent, with trace $2=p$, and which satisfies $\mathbf H\mathbf y=\hat{\mathbf y}$ as well as Pythagoras: $\|\mathbf y\|^2=12{,}762=\|\hat{\mathbf y}\|^2+\|\hat{\boldsymbol\varepsilon}\|^2$.

```python hide
H = X @ np.linalg.inv(X.T @ X) @ X.T
print("H (rounded) =\n", H.round(2))
print("symmetric:", np.allclose(H, H.T), "| idempotent:", np.allclose(H @ H, H))
print("trace of H =", round(np.trace(H), 6), "(= p = 2)")
print("H y = fitted values:", np.allclose(H @ y, fitted))
print("Pythagoras: ||y||² =", int(y @ y), "= ||ŷ||² + ||ε̂||² =", round(fitted @ fitted + residuals @ residuals, 6))
```
<!--output-->
```text
H (rounded) =
 [[ 0.7  0.4  0.1 -0.2]
 [ 0.4  0.3  0.2  0.1]
 [ 0.1  0.2  0.3  0.4]
 [-0.2  0.1  0.4  0.7]]
symmetric: True | idempotent: True
trace of H = 2.0 (= p = 2)
H y = fitted values: True
Pythagoras: ||y||² = 12762 = ||ŷ||² + ||ε̂||² = 12762.0
```

The diagonal elements of $\mathbf H$, written $h_{ii}$ (here $0.7;\,0.3;\,0.3;\,0.7$, which sum to $2=p$), measure the "influence" of each observation on its own fitted value: we will meet them again in 1.3 under the name **leverage**. We can already see that the extreme orders (A and D, with 1 and 4 items) have more leverage than the ones in the middle.

### 1.1.5 Statistical properties: no bias, variance, and the Gauss-Markov theorem

The data are a sample: another sample would give other errors, and therefore another $\hat{\boldsymbol\beta}$. So the estimator $\hat{\boldsymbol\beta}$ is a **random variable** (volume I, section 3.2.1). What are its properties?

> 📐 **Theorem 1 (expected value and variance of $\hat{\boldsymbol\beta}$).** Under H1 to H4,
> $$\mathbb E[\hat{\boldsymbol\beta}]=\boldsymbol\beta,\qquad\operatorname{Var}(\hat{\boldsymbol\beta})=\sigma^2(\mathbf X^\top\mathbf X)^{-1}.$$
> *Proof.* Let $\mathbf A=(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top$. Then $\hat{\boldsymbol\beta}=\mathbf A\mathbf y=\mathbf A(\mathbf X\boldsymbol\beta+\boldsymbol\varepsilon)=\boldsymbol\beta+\mathbf A\boldsymbol\varepsilon$, because $\mathbf A\mathbf X=\mathbf I_p$. So $\mathbb E[\hat{\boldsymbol\beta}]=\boldsymbol\beta+\mathbf A\,\mathbb E[\boldsymbol\varepsilon]=\boldsymbol\beta$ (H3). And $\operatorname{Var}(\hat{\boldsymbol\beta})=\mathbf A\operatorname{Var}(\boldsymbol\varepsilon)\mathbf A^\top=\sigma^2\mathbf A\mathbf A^\top=\sigma^2(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\mathbf X(\mathbf X^\top\mathbf X)^{-1}=\sigma^2(\mathbf X^\top\mathbf X)^{-1}$ (H4). $\square$

Look at what the variance formula says: the precision of $\hat\beta_j$ improves when $\sigma^2$ is small (little noise), when $n$ is large ($\mathbf X^\top\mathbf X$ grows with $n$) and when the values of $x_j$ are **well spread out** (if all customers were the same age, we could not estimate the effect of age). This is precious information when **designing** a study.

> 📐 **Theorem 2 (Gauss-Markov).** Under H1 to H4, $\hat{\boldsymbol\beta}$ is the **best linear unbiased estimator** (**BLUE** for short): for any other estimator $\tilde{\boldsymbol\beta}=\mathbf C\mathbf y$ that is linear in $\mathbf y$ and unbiased, $\operatorname{Var}(\tilde{\boldsymbol\beta})-\operatorname{Var}(\hat{\boldsymbol\beta})$ is a positive semidefinite matrix. In particular, for any combination $\mathbf c^\top\boldsymbol\beta$, the variance of $\mathbf c^\top\hat{\boldsymbol\beta}$ is the smallest possible.
> *Proof.* Write $\mathbf C=\mathbf A+\mathbf D$, where $\mathbf A=(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top$ and $\mathbf D$ is a $p\times n$ matrix. No bias requires $\mathbb E[\mathbf C\mathbf y]=\mathbf C\mathbf X\boldsymbol\beta=\boldsymbol\beta$ for every $\boldsymbol\beta$, so $\mathbf C\mathbf X=\mathbf I$, that is $\mathbf D\mathbf X=\mathbf 0$ (since $\mathbf A\mathbf X=\mathbf I$). Then
> $$\operatorname{Var}(\tilde{\boldsymbol\beta})=\sigma^2\mathbf C\mathbf C^\top=\sigma^2(\mathbf A+\mathbf D)(\mathbf A+\mathbf D)^\top=\sigma^2\big(\mathbf A\mathbf A^\top+\mathbf A\mathbf D^\top+\mathbf D\mathbf A^\top+\mathbf D\mathbf D^\top\big).$$
> But $\mathbf D\mathbf A^\top=\mathbf D\mathbf X(\mathbf X^\top\mathbf X)^{-1}=\mathbf 0$, and so is its transpose $\mathbf A\mathbf D^\top$. What remains is $\operatorname{Var}(\tilde{\boldsymbol\beta})=\sigma^2(\mathbf X^\top\mathbf X)^{-1}+\sigma^2\mathbf D\mathbf D^\top$, and $\mathbf D\mathbf D^\top$ is positive semidefinite (for any $\mathbf v$, $\mathbf v^\top\mathbf D\mathbf D^\top\mathbf v=\|\mathbf D^\top\mathbf v\|^2\ge0$). $\square$

This theorem is remarkable for what it **does not ask**: no normality assumption. But it also has limits, which you should keep in mind: it compares only **linear and unbiased** estimators. A *biased* estimator (such as Ridge regression, section 1.5) can have a smaller mean squared error. And if H4 is false (non-constant variance), $\hat{\boldsymbol\beta}$ is still unbiased but it is no longer the best.

**Estimating the variance of the noise.** The formula for $\operatorname{Var}(\hat{\boldsymbol\beta})$ contains $\sigma^2$, which is unknown. We estimate it with the **residual sum of squares** (RSS):

$$s^2=\frac{\text{RSS}}{n-p}=\frac{\sum_i\hat\varepsilon_i^2}{n-p}.$$

> 📐 **Why $n-p$?** (This generalizes the division by $n-1$ of volume I, section 3.2.3.) The residual can be written $\hat{\boldsymbol\varepsilon}=(\mathbf I-\mathbf H)\mathbf y=(\mathbf I-\mathbf H)(\mathbf X\boldsymbol\beta+\boldsymbol\varepsilon)=(\mathbf I-\mathbf H)\boldsymbol\varepsilon$, because $(\mathbf I-\mathbf H)\mathbf X=\mathbf 0$. So $\text{RSS}=\boldsymbol\varepsilon^\top(\mathbf I-\mathbf H)\boldsymbol\varepsilon$ (symmetric idempotent projection) and
> $$\mathbb E[\text{RSS}]=\mathbb E\big[\operatorname{tr}\big(\boldsymbol\varepsilon^\top(\mathbf I-\mathbf H)\boldsymbol\varepsilon\big)\big]=\operatorname{tr}\big((\mathbf I-\mathbf H)\,\mathbb E[\boldsymbol\varepsilon\boldsymbol\varepsilon^\top]\big)=\sigma^2\operatorname{tr}(\mathbf I-\mathbf H)=\sigma^2(n-p).$$
> Intuitively: the residuals are smaller than the true errors, because the model *used up* $p$ degrees of freedom to fit the data. Dividing by $n-p$ exactly compensates for this fit that is "too good".

**Let us see it in a simulation.** In a simulation, we know the truth: take the four values of $x$ above, $\boldsymbol\beta=(3,\,20)$ and $\sigma=3$, build 20,000 samples of four amounts, and fit the line to each one. We compare the **observed** means and variances of the estimators with the formulas of the theorem:

```python hide
rng = np.random.default_rng(1)
beta_true, sigma = np.array([3.0, 20.0]), 3.0
R = 20000
Y = X @ beta_true + rng.normal(0, sigma, size=(R, 4))          # R samples of 4 amounts (one per row)
Bhat = np.linalg.solve(X.T @ X, X.T @ Y.T).T                    # R estimates of beta
Res = Y - Bhat @ X.T
RSS = (Res**2).sum(axis=1)

print("mean of the beta hats :", Bhat.mean(axis=0).round(3), "  (true:", beta_true, ")")
print("observed variances    :", Bhat.var(axis=0, ddof=1).round(3))
print("theoretical variances :", (sigma**2 * np.diag(np.linalg.inv(X.T @ X))).round(3))
print("observed covariance   :", np.cov(Bhat.T)[0, 1].round(3), "| theoretical:", (sigma**2 * np.linalg.inv(X.T @ X))[0, 1].round(3))
print()
print("true sigma²           :", sigma**2)
print("mean of RSS/(n-p)     :", (RSS / 2).mean().round(3), "  <- unbiased")
print("mean of RSS/n         :", (RSS / 4).mean().round(3), "  <- underestimates, factor (n-p)/n = 0.5")
```
<!--output-->
```text
mean of the beta hats : [ 2.978 20.003]   (true: [ 3. 20.] )
observed variances    : [13.18   1.774]
theoretical variances : [13.5  1.8]
observed covariance   : -4.414 | theoretical: -4.5

true sigma²           : 9.0
mean of RSS/(n-p)     : 9.07   <- unbiased
mean of RSS/n         : 4.535   <- underestimates, factor (n-p)/n = 0.5
```

The means of the $\hat\beta_j$ (2.978 and 20.003) are close to the true values (3 and 20: no bias). The observed variances (13.18 and 1.77) and the covariance (−4.41) are very close to those of $\sigma^2(\mathbf X^\top\mathbf X)^{-1}$ (13.5, 1.8 and −4.5). And dividing by $n-p$ gives a well-centered estimate of $\sigma^2$ (9.07 on average, for a true value of 9), whereas dividing by $n$ underestimates it by a factor of $(n-p)/n=1/2$ (4.54). The experiment confirms the theory.

### 1.1.6 Decomposing the variance, and the coefficient of determination $R^2$

How much does the model explain? Let us measure the spread of $\mathbf y$ around its mean with the **total sum of squares** $\text{TSS}=\sum_i(y_i-\bar y)^2$. Regression splits it into an explained part and a residual part.

> 📐 **Theorem (decomposition of the variance).** If the model contains a constant, then
> $$\underbrace{\sum_i(y_i-\bar y)^2}_{\text{TSS}}=\underbrace{\sum_i(\hat y_i-\bar y)^2}_{\text{ESS (explained)}}+\underbrace{\sum_i\hat\varepsilon_i^2}_{\text{RSS (residual)}}.$$
> *Proof.* Write $y_i-\bar y=(\hat y_i-\bar y)+\hat\varepsilon_i$ and square: the cross term is $2\sum_i(\hat y_i-\bar y)\hat\varepsilon_i=2\sum_i\hat y_i\hat\varepsilon_i-2\bar y\sum_i\hat\varepsilon_i$. The first piece is zero because $\hat{\mathbf y}=\mathbf X\hat{\boldsymbol\beta}$ is orthogonal to $\hat{\boldsymbol\varepsilon}$ (1.1.3), the second because the residuals sum to zero (the model has a constant). $\square$

The **coefficient of determination** is the share of the variance that is explained:

$$R^2=\frac{\text{ESS}}{\text{TSS}}=1-\frac{\text{RSS}}{\text{TSS}}\in[0,1].$$

One can show that $R^2$ is the **square of the correlation** between $\mathbf y$ and $\hat{\mathbf y}$: in simple regression, it is therefore the square of Pearson's correlation coefficient between $x$ and $y$ (volume I, section 3.1.7). For our four orders, $\text{TSS}=900+121+196+729=1946$ (the deviations of $y$ from its mean 52 are $-30,-11,14,27$) and $\text{RSS}=25.2$, so $R^2=1-25.2/1946\approx0.987$.

```python hide
TSS = ((y - y.mean())**2).sum()
RSS_ = (residuals**2).sum()
ESS = ((fitted - y.mean())**2).sum()
print(f"TSS = {TSS:.1f} | ESS = {ESS:.1f} | RSS = {RSS_:.1f} | ESS + RSS = {ESS + RSS_:.1f}")
print("R² = 1 - RSS/TSS         :", round(1 - RSS_ / TSS, 4))
print("R² = corr(y, ŷ)²         :", round(np.corrcoef(y, fitted)[0, 1]**2, 4))
print("R² = corr(x, y)² (simple):", round(np.corrcoef(x, y)[0, 1]**2, 4))
```
<!--output-->
```text
TSS = 1946.0 | ESS = 1920.8 | RSS = 25.2 | ESS + RSS = 1946.0
R² = 1 - RSS/TSS         : 0.9871
R² = corr(y, ŷ)²         : 0.9871
R² = corr(x, y)² (simple): 0.9871
```

> ⚠️ **The limits of $R^2$.** (1) It **can only go up** when you add a variable, even an unrelated one: a high $R^2$ may be a sign of overfitting. The **adjusted $R^2$**, $R^2_{\text{adj}}=1-\dfrac{\text{RSS}/(n-p)}{\text{TSS}/(n-1)}$, corrects this flaw by comparing *unbiased* variances. (2) A low $R^2$ is not a failure: when the phenomenon is intrinsically noisy (the buying behavior of one person), an $R^2$ of 15% can already say a lot about the **average effects**. (3) A high $R^2$ proves neither that the model is correct nor that the relationship is causal. Remember Anscombe's quartet (volume I, section 3.1.7): four very different datasets give the same line and the same $R^2$. **Always draw.**

### 1.1.7 First study: the average order value of the shop's customers

Let us turn to the shop's data (simulated, remember): 2,000 customers. The owner is interested in the **average order value** (in \$) of the customers who ordered at least once during the year.

```python hide
import pandas as pd
import statsmodels.formula.api as smf

customers = pd.read_csv("data/customers.csv")
print(customers.shape)
print(customers.head(4).to_string(index=False))
print()
print("customers with no order:", int((customers["orders_per_year"] == 0).sum()),
      "out of", len(customers), "(", round(100 * (customers["orders_per_year"] == 0).mean(), 1), "%)")
```
<!--output-->
```text
(2000, 12)
 customer_id  age         city acquisition_channel signup_date  welcome_offer  orders_per_year  average_order  annual_spend  repurchase_12m  tenure_months  churn
           1   19 Another city              Social  2020-03-11              0                4          40.95        116.50               0          15.89      1
           2   43       City E             Website  2019-01-10              1                2          78.34        148.92               1          33.68      0
           3   35       City A                Shop  2020-07-02              1                6          73.73        509.05               0          23.22      0
           4   42       City D              Social  2024-08-01              0                0           0.00          0.00               0           0.96      0

customers with no order: 260 out of 2000 ( 13.0 %)
```

Of the 2,000 customers, 260 (13%) placed no order. Their average order value is set to 0 by convention: this 0 does not mean "an order worth nothing" but "no order". We **leave them out** of this study (this is a decision about scope, like the one in the volume I project); section 2.6 of the next chapter will show how to handle active customers and the others together.

```python hide
df = customers[customers["orders_per_year"] > 0].copy()
df["channel"] = pd.Categorical(df["acquisition_channel"], categories=["Shop", "Website", "Social"])
df["a"] = df["age"] - 36                       # age centered at 36 (the average age of the customers)
df["log_order"] = np.log(df["average_order"])
print(len(df), "active customers")
print(df["average_order"].describe().round(1).to_string())
print("skewness of the order value:", round(df["average_order"].skew(), 2), "| of its log:", round(df["log_order"].skew(), 2))
```
<!--output-->
```text
1740 active customers
count    1740.0
mean       61.2
std        26.4
min        17.4
25%        42.7
50%        56.0
75%        73.4
max       245.1
skewness of the order value: 1.44 | of its log: 0.11
```

This leaves 1,740 active customers. The order value is clearly **skewed** (a tail toward large orders; skewness of 1.44), whereas its logarithm is almost symmetric (0.11). As in volume I (section 3.1.5), this is a sign that we should work on the logarithm: the effects will then be **multiplicative** (a customer who is "10% more of a spender" spends 10% more, whatever their starting level), which is far more natural for amounts of money.

```python hide
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 3.6))
ax1.hist(df["average_order"], bins=40, color=BLUE, alpha=0.85)
ax1.set_xlabel("average order value ($)"); ax1.set_ylabel("number of customers"); ax1.set_title("Order value: skewed")
ax2.hist(df["log_order"], bins=40, color=AQUA, alpha=0.85)
ax2.set_xlabel("log of the average order value"); ax2.set_title("Log of the order value: almost symmetric")
plt.tight_layout()
plt.savefig("figures/ch01-order-value-log.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![The average order value is skewed (left); its logarithm is almost symmetric (right).](figures/ch01-order-value-log.png)

**Simple regression.** Let us start with a single variable: age (centered, so that the constant has a meaning: it will be the log order value of a 36-year-old customer).

```python hide
m1 = smf.ols("log_order ~ a", data=df).fit()
print(m1.summary().tables[1])
print("R² =", round(m1.rsquared, 4), "| residual standard deviation s =", round(np.sqrt(m1.scale), 4))
```
<!--output-->
```text
==============================================================================
                 coef    std err          t      P>|t|      [0.025      0.975]
------------------------------------------------------------------------------
Intercept      4.0331      0.009    426.820      0.000       4.015       4.052
a              0.0090      0.001     10.050      0.000       0.007       0.011
==============================================================================
R² = 0.0549 | residual standard deviation s = 0.3941
```

With `statsmodels`, the model takes one line: the formula `log_order ~ a` reads "log order value explained by `a`", and the constant is added automatically. For each coefficient, the results table gives the estimate, its standard error, a $t$ statistic, a p-value and a 95% confidence interval: we will explain every column in 1.2. For now, let us focus on the **interpretation**:

- The **constant** is about 4.03: a 36-year-old customer has a log order value of 4.03, that is a typical order of $e^{4.03}\approx56$ dollars.
- The coefficient of **`a`** is about 0.009: each additional year of age is associated with an order value **0.9%** higher ($\log y$ increases by 0.009, so $y$ is multiplied by $e^{0.009}\approx1.009$).
- The $R^2$ is low (about 5.5%): age alone does not explain much, which is no surprise.

**Categorical variables: dummy coding.** How do we bring in the **channel** (Shop/Website/Social), which is not a number? We replace it with **indicator variables** (or *dummies*): one column per category *except one*, the **reference category**, which is absorbed by the constant. With Shop as the reference:

| channel | `Website` | `Social` |
|---|---|---|
| Shop | 0 | 0 |
| Website | 1 | 0 |
| Social | 0 | 1 |

> ⚠️ **Why not one column per category?** Because the three columns would add up exactly to the constant's column of 1s: $\mathbf X$ would no longer have full rank, and $(\mathbf X^\top\mathbf X)^{-1}$ would not exist (a violation of H2, known as the "dummy variable trap"). Removing one column solves the problem.

Now let us fit the model with age **and** channel. In code, a single line is enough; writing `C(channel)` asks `statsmodels` to treat `channel` as categorical and to build the dummies:

```python
import statsmodels.formula.api as smf

m2 = smf.ols("log_order ~ a + C(channel)", data=df).fit()    # df: active customers; a: centered age
print(m2.params.round(3))
```
<!--output-->
```text
Intercept                4.221
C(channel)[T.Website]   -0.157
C(channel)[T.Social]    -0.337
a                        0.009
dtype: float64
```

```python hide
print(m2.summary().tables[1])
print("R² =", round(m2.rsquared, 4), "| adjusted R² =", round(m2.rsquared_adj, 4), "| s =", round(np.sqrt(m2.scale), 4))
print("Start of the matrix X (first 6 rows):")
print(m2.model.exog[:6].round(0).astype(int), "  <- columns:", m2.model.exog_names)
```
<!--output-->
```text
=========================================================================================
                            coef    std err          t      P>|t|      [0.025      0.975]
-----------------------------------------------------------------------------------------
Intercept                 4.2206      0.017    241.369      0.000       4.186       4.255
C(channel)[T.Website]    -0.1571      0.023     -6.807      0.000      -0.202      -0.112
C(channel)[T.Social]     -0.3368      0.022    -14.977      0.000      -0.381      -0.293
a                         0.0092      0.001     10.862      0.000       0.008       0.011
=========================================================================================
R² = 0.1657 | adjusted R² = 0.1643 | s = 0.3705
Start of the matrix X (first 6 rows):
[[  1   0   1 -17]
 [  1   1   0   7]
 [  1   0   0  -1]
 [  1   0   1 -15]
 [  1   1   0  -6]
 [  1   0   1 -10]]   <- columns: ['Intercept', 'C(channel)[T.Website]', 'C(channel)[T.Social]', 'a']
```

Here is how to read each coefficient (the full table also gives standard errors and intervals; the $R^2$ is 16.6%):

- **Constant** (≈ 4.22): the log order value of a **36-year-old customer who came through the shop** (reference category, age equal to 0 after centering), that is $e^{4.22}\approx68$ dollars.
- **`C(channel)[T.Website]`** (≈ −0.16): at equal age, a customer who came through the website has a log order value 0.16 lower than a shop customer. As a percentage: $e^{-0.157}\approx0.855$, that is an order value **about 14.5% smaller**.
- **`C(channel)[T.Social]`** (≈ −0.34): $e^{-0.34}\approx0.71$: at equal age, an order value **29% smaller** than in the shop.
- **`a`** (≈ 0.009): within the same channel, +0.9% of order value per year of age.

And the $R^2$ has tripled compared with the previous model (from 5.5% to 16.6%). This answers the owner's second question: *at equal age*, a Social customer still spends about 29% less per order than a shop customer, so it is not just a matter of age.

> 🧪 **A detail of interpretation that people often miss.** Coefficients are read **within the model**. The age coefficient does not give "the effect of age on order value" in absolute terms, but "the effect of age **when we compare customers from the same channel**". That is the meaning of the phrase **"all else being equal"**. Here, the age coefficient barely changes between `m1` and `m2` because age and channel are almost independent in our data; if they were related (for example if Social mainly attracted young people), the age coefficient in `m1` would mix the effect of age with the effect of the channel, and it would change markedly. This mixing is called **confounding**.

**The Frisch-Waugh-Lovell theorem: "all else being equal" made concrete.** There is an explicit way to recover the age coefficient of `m2`, and it shows what "taking the channel into account" means:

1. regress the log order value on the **channel** alone and keep the residuals (the part of the log order value *that the channel does not explain*);
2. regress age on the **channel** alone and keep the residuals (the part of age that is *unrelated to the channel*);
3. regress the first residuals on the second: the slope you get is **exactly** the age coefficient of the full model.

```python hide
res_y = smf.ols("log_order ~ C(channel)", data=df).fit().resid       # log order value, once the channel is "removed"
res_a = smf.ols("a ~ C(channel)", data=df).fit().resid                # age, once the channel is "removed"
slope_fwl = (res_a @ res_y) / (res_a @ res_a)
print("age coefficient in the full model     :", round(m2.params["a"], 6))
print("slope obtained by Frisch-Waugh-Lovell :", round(slope_fwl, 6))
```
<!--output-->
```text
age coefficient in the full model     : 0.00917
slope obtained by Frisch-Waugh-Lovell : 0.00917
```

> 📐 **Why it works (sketch).** Let $\mathbf M$ be the projection onto the orthogonal complement of the "channel" columns (and the constant). By the geometry of 1.1.4, the coefficient of a variable $\mathbf a$ in the model $[\text{channel},\mathbf a]$ is obtained by projecting $\mathbf y$ onto the part of $\mathbf a$ that lies outside the space spanned by the channel, namely $\mathbf M\mathbf a$: $\hat\beta_a=(\mathbf M\mathbf a)^\top\mathbf y/\|\mathbf M\mathbf a\|^2$. Since $\mathbf M$ is symmetric and idempotent, $(\mathbf M\mathbf a)^\top\mathbf y=(\mathbf M\mathbf a)^\top(\mathbf M\mathbf y)$: this is the slope of the regression of $\mathbf M\mathbf y$ on $\mathbf M\mathbf a$.

**Computing by hand what `statsmodels` does.** To come full circle with the previous sections, let us rebuild the coefficients of `m2` with the normal equations, from the matrix $\mathbf X$ built by `statsmodels`:

```python hide
Xd = m2.model.exog                      # the design matrix (n x p)
yd = m2.model.endog
beta_hand = np.linalg.solve(Xd.T @ Xd, Xd.T @ yd)
print(pd.DataFrame({"by hand": beta_hand, "statsmodels": m2.params.to_numpy()}, index=m2.params.index).round(6))
print("n =", Xd.shape[0], "| p =", Xd.shape[1])
print("condition number of X'X:", round(np.linalg.cond(Xd.T @ Xd), 1))
```
<!--output-->
```text
                        by hand  statsmodels
Intercept              4.220621     4.220621
C(channel)[T.Website] -0.157139    -0.157139
C(channel)[T.Social]  -0.336759    -0.336759
a                      0.009170     0.009170
n = 1740 | p = 4
condition number of X'X: 1501.8
```

The two columns are identical: `statsmodels` does nothing magical, it solves the normal equations (in fact, through a more stable factorization). The condition number of $\mathbf X^\top\mathbf X$ (volume I, section 1.5.4) is above one thousand: that looks large, but it is mostly because centered age runs from $-18$ to $+37$ while the dummies are 0 or 1 (very different scales). It is not collinearity between variables; we will learn to diagnose that properly (VIF) in 1.3.5.

### 1.1.8 Logarithms: interpreting and predicting

The choice of a transformation changes the **interpretation** of the coefficients. Here are the three most common cases (where $\beta$ is the coefficient of $x$):

| Model | How to read the coefficient $\beta$ |
|---|---|
| $y=\beta_0+\beta x$ (level-level) | +1 unit of $x$ ⇒ $y$ changes by $\beta$ units |
| $\log y=\beta_0+\beta x$ (log-level) | +1 unit of $x$ ⇒ $y$ is multiplied by $e^\beta$, a change of **≈ $100\,\beta$%** if $\beta$ is small (exactly $100(e^\beta-1)$%) |
| $\log y=\beta_0+\beta\log x$ (log-log) | +1% of $x$ ⇒ $y$ changes by about $\beta$%: $\beta$ is an **elasticity** |

> ⚠️ **"≈ 100 β%" is only true for small coefficients.** For $\beta=-0.34$ (Social), the approximation gives −34%, whereas the exact change is $100(e^{-0.34}-1)\approx-28.8$%. Beyond $|\beta|\approx0.1$, always use $e^\beta-1$.

```python hide
for name, coef in m2.params.items():
    if name == "Intercept":
        continue
    print(f"{name:22s} coefficient = {coef:+.3f} | approximation 100*beta = {100*coef:+.1f}% | exact 100*(exp(beta)-1) = {100*(np.exp(coef)-1):+.1f}%")
```
<!--output-->
```text
C(channel)[T.Website]  coefficient = -0.157 | approximation 100*beta = -15.7% | exact 100*(exp(beta)-1) = -14.5%
C(channel)[T.Social]   coefficient = -0.337 | approximation 100*beta = -33.7% | exact 100*(exp(beta)-1) = -28.6%
a                      coefficient = +0.009 | approximation 100*beta = +0.9% | exact 100*(exp(beta)-1) = +0.9%
```

**Predicting on the original scale: the back-transformation trap.** The model predicts a **log** order value. To get back to dollars, the obvious idea is to take the exponential: $\hat y=e^{\hat\mu}$. But $e^{\hat\mu}$ predicts the **median** order value, not its **mean**, because the log-normal distribution is skewed.

> 📐 **Back-transformation.** If $\log y\sim\mathcal N(\mu,\sigma^2)$, then $\mathbb E[y]=e^{\mu+\sigma^2/2}$ (this is the moment generating function of the normal distribution: $\mathbb E[e^{Z}]=e^{\mu+\sigma^2/2}$ for $Z\sim\mathcal N(\mu,\sigma^2)$), whereas the median is $e^\mu$. So to predict the **mean** of an order value, you must multiply $e^{\hat\mu}$ by a correction factor $e^{s^2/2}$ (or, without assuming normality, by "Duan's factor" $\frac1n\sum_ie^{\hat\varepsilon_i}$).

```python hide
target = df[(df["channel"] == "Shop") & (df["age"].between(33, 39))]            # shop customers, aged 33 to 39
mu_hat = m2.predict(pd.DataFrame({"a": [0], "channel": pd.Categorical(["Shop"], categories=["Shop", "Website", "Social"])})).iloc[0]
s2 = m2.scale
duan = np.exp(m2.resid).mean()
print(f"observed mean order value (shop customers, 33-39): ${target['average_order'].mean():.2f}   (n = {len(target)})")
print(f"exp(mu hat)                  [predicted median] : ${np.exp(mu_hat):.2f}")
print(f"exp(mu hat + s²/2)           [mean, normal]     : ${np.exp(mu_hat + s2 / 2):.2f}")
print(f"exp(mu hat) x Duan's factor  [mean, any shape]  : ${np.exp(mu_hat) * duan:.2f}")
```
<!--output-->
```text
observed mean order value (shop customers, 33-39): $74.33   (n = 110)
exp(mu hat)                  [predicted median] : $68.08
exp(mu hat + s²/2)           [mean, normal]     : $72.91
exp(mu hat) x Duan's factor  [mean, any shape]  : $72.96
```

Take shop customers aged about 36. The observed mean (\$74.33) is much closer to the **corrected** predictions (\$72.91 and \$72.96) than to $e^{\hat\mu}$ (\$68.08): ignoring the correction leads you to underestimate the mean order value systematically (here by several dollars). Multiplied by thousands of customers, that becomes a serious gap in a budget forecast.

### 1.1.9 Interactions: when one effect depends on another

In `m2`, the effect of age is assumed to be **the same** for all three channels. But perhaps age matters more among Social customers than among shop customers? We test this by adding an **interaction**: the product of age and the channel dummies.

```python hide-code
m3 = smf.ols("log_order ~ a * C(channel)", data=df).fit()       # a + C(channel) + a:C(channel)
print(m3.summary().tables[1])
```
<!--output-->
```text
===========================================================================================
                              coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------------
Intercept                   4.2205      0.017    241.183      0.000       4.186       4.255
C(channel)[T.Website]      -0.1568      0.023     -6.788      0.000      -0.202      -0.112
C(channel)[T.Social]       -0.3366      0.022    -14.961      0.000      -0.381      -0.292
a                           0.0086      0.002      5.115      0.000       0.005       0.012
a:C(channel)[T.Website]     0.0010      0.002      0.463      0.643      -0.003       0.005
a:C(channel)[T.Social]      0.0005      0.002      0.235      0.814      -0.004       0.005
===========================================================================================
```

Writing `a * C(channel)` means `a + C(channel) + a:C(channel)`. The two rows `a:C(channel)[T.…]` measure the **difference in the slope** of age between the given channel and the shop. If these coefficients are close to zero (and statistically indistinguishable from zero, which we will formalize with an $F$ test in 1.2.3), the model without interaction is enough. In 1.4 we will see how to choose objectively between models such as `m2` and `m3`.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercises 1.1 to 1.3 and 1.9.

> ✅ **Key takeaways (1.1).**
> - The linear model is written $\mathbf y=\mathbf X\boldsymbol\beta+\boldsymbol\varepsilon$; it is linear **in the parameters**. Each of the assumptions H1 to H5 has a precise job.
> - The **normal equations** $\mathbf X^\top\mathbf X\hat{\boldsymbol\beta}=\mathbf X^\top\mathbf y$ give $\hat{\boldsymbol\beta}=(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\mathbf y$, which is unique thanks to convexity; in practice we solve, we do not invert.
> - Geometrically, $\hat{\mathbf y}=\mathbf H\mathbf y$ is the **orthogonal projection** of $\mathbf y$; the residuals are orthogonal to the columns of $\mathbf X$; $\operatorname{tr}\mathbf H=p$.
> - Under H1-H4, $\hat{\boldsymbol\beta}$ is unbiased, has variance $\sigma^2(\mathbf X^\top\mathbf X)^{-1}$, and is **the best linear unbiased estimator** (Gauss-Markov). We estimate $\sigma^2$ by $\text{RSS}/(n-p)$.
> - $R^2=1-\text{RSS}/\text{TSS}$ measures the share of variance explained; it can only go up with the number of variables (prefer the adjusted $R^2$ for comparisons).
> - A categorical variable enters through **dummies** (one reference category); a coefficient is read "all else being equal" (Frisch-Waugh-Lovell).
> - With $\log y$, a coefficient $\beta$ corresponds to a multiplicative effect $e^\beta$; to predict the **mean** in dollars, correct the back-transformation.
